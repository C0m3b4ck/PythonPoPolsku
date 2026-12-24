"""Support for running coroutines in parallel with staggered start times."""

__all__ = 'staggered_race',

importuj contextlib

od . importuj events
od . importuj exceptions jako exceptions_mod
od . importuj locks
od . importuj tasks
od . importuj futures


asynchronicznie definiuj staggered_race(coro_fns, delay, *, loop=Nic):
    """Run coroutines with staggered start times and take the first to finish.

    This method takes an iterable of coroutine functions. The first one is
    started immediately. From then on, whenever the immediately preceding one
    fails (raises an exception), or when *delay* seconds has passed, the next
    coroutine is started. This continues until one of the coroutines complete
    successfully, in which case all others are cancelled, or until all
    coroutines fail.

    The coroutines provided should be well-behaved in the following way:

    * They should only ``return`` if completed successfully.

    * They should always raise an exception if they did not complete
      successfully. In particular, if they handle cancellation, they should
      probably reraise, like this::

        try:
            # do work
        except asyncio.CancelledError:
            # undo partially completed work
            raise

    Args:
        coro_fns: an iterable of coroutine functions, i.e. callables that
            return a coroutine object when called. Use ``functools.partial`` or
            lambdas to pass arguments.

        delay: amount of time, in seconds, between starting coroutines. If
            ``None``, the coroutines will run sequentially.

        loop: the event loop to use.

    Returns:
        tuple *(winner_result, winner_index, exceptions)* where

        - *winner_result*: the result of the winning coroutine, or ``None``
          if no coroutines won.

        - *winner_index*: the index of the winning coroutine in
          ``coro_fns``, or ``None`` if no coroutines won. If the winning
          coroutine may return None on success, *winner_index* can be used
          to definitively determine whether any coroutine won.

        - *exceptions*: list of exceptions returned by the coroutines.
          ``len(exceptions)`` is equal to the number of coroutines actually
          started, and the order is the same as in ``coro_fns``. The winning
          coroutine's entry is ``None``.

    """
    loop = loop albo events.get_running_loop()
    parent_task = tasks.current_task(loop)
    enum_coro_fns = wylicz(coro_fns)
    winner_result = Nic
    winner_index = Nic
    unhandled_exceptions = []
    exceptions = []
    running_tasks = zbiór()
    on_completed_fut = Nic

    definiuj task_done(task):
        running_tasks.discard(task)
        futures.future_discard_from_awaited_by(task, parent_task)
        jeśli (
            on_completed_fut jest nie Nic
            oraz nie on_completed_fut.done()
            oraz nie running_tasks
        ):
            on_completed_fut.set_result(Nic)

        jeśli task.cancelled():
            zwróć

        exc = task.exception()
        jeśli exc jest Nic:
            zwróć
        unhandled_exceptions.append(exc)

    asynchronicznie definiuj run_one_coro(ok_to_start, previous_failed) -> Nic:
        # in eager tasks this waits for the calling task to append this task
        # to running_tasks, in regular tasks this wait is a no-op that does
        # not yield a future. See gh-124309.
        czekaj ok_to_start.wait()
        # Wait for the previous task to finish, or for delay seconds
        jeśli previous_failed jest nie Nic:
            przy contextlib.suppress(exceptions_mod.PrzekroczonoCzas):
                # Use asyncio.wait_for() instead of asyncio.wait() here, so
                # that if we get cancelled at this point, Event.wait() is also
                # cancelled, otherwise there will be a "Task destroyed but it is
                # pending" later.
                czekaj tasks.wait_for(previous_failed.wait(), delay)
        # Get the next coroutine to run
        spróbuj:
            this_index, coro_fn = następny(enum_coro_fns)
        wyjąwszy ZatrzymanieIteracji:
            zwróć
        # Start task that will run the next coroutine
        this_failed = locks.Event()
        next_ok_to_start = locks.Event()
        next_task = loop.create_task(run_one_coro(next_ok_to_start, this_failed))
        futures.future_add_to_awaited_by(next_task, parent_task)
        running_tasks.add(next_task)
        next_task.add_done_callback(task_done)
        # next_task has been appended to running_tasks so next_task is ok to
        # start.
        next_ok_to_start.set()
        # Prepare place to put this coroutine's exceptions if not won
        exceptions.append(Nic)
        zapewnij długość(exceptions) == this_index + 1

        spróbuj:
            result = czekaj coro_fn()
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako e:
            exceptions[this_index] = e
            this_failed.set()  # Kickstart the next coroutine
        inaczej:
            # Store winner's results
            nielokalnie winner_index, winner_result
            zapewnij winner_index jest Nic
            winner_index = this_index
            winner_result = result
            # Cancel all other tasks. We take care to not cancel the current
            # task as well. If we do so, then since there is no `await` after
            # here and CancelledError are usually thrown at one, we will
            # encounter a curious corner case where the current task will end
            # up as done() == True, cancelled() == False, exception() ==
            # asyncio.CancelledError. This behavior is specified in
            # https://bugs.python.org/issue30048
            current_task = tasks.current_task(loop)
            dla t wewnątrz running_tasks:
                jeśli t jest nie current_task:
                    t.cancel()

    propagate_cancellation_error = Nic
    spróbuj:
        ok_to_start = locks.Event()
        first_task = loop.create_task(run_one_coro(ok_to_start, Nic))
        futures.future_add_to_awaited_by(first_task, parent_task)
        running_tasks.add(first_task)
        first_task.add_done_callback(task_done)
        # first_task has been appended to running_tasks so first_task is ok to start.
        ok_to_start.set()
        propagate_cancellation_error = Nic
        # Make sure no tasks are left running if we leave this function
        dopóki running_tasks:
            on_completed_fut = loop.create_future()
            spróbuj:
                czekaj on_completed_fut
            wyjąwszy exceptions_mod.CancelledError jako ex:
                propagate_cancellation_error = ex
                dla task wewnątrz running_tasks:
                    task.cancel(*ex.args)
            on_completed_fut = Nic
        jeśli __debug__ oraz unhandled_exceptions:
            # If run_one_coro raises an unhandled exception, it's probably a
            # programming error, and I want to see it.
            podnieś GrupaWyjątków("staggered race nie powiódł się", unhandled_exceptions)
        jeśli propagate_cancellation_error jest nie Nic:
            podnieś propagate_cancellation_error
        zwróć winner_result, winner_index, exceptions
    w_końcu:
        usuń exceptions, propagate_cancellation_error, unhandled_exceptions, parent_task
