"""Support for tasks, coroutines and the scheduler."""

__all__ = (
    'Task', 'create_task',
    'FIRST_COMPLETED', 'FIRST_EXCEPTION', 'ALL_COMPLETED',
    'wait', 'wait_for', 'as_completed', 'sleep',
    'gather', 'shield', 'ensure_future', 'run_coroutine_threadsafe',
    'current_task', 'all_tasks',
    'create_eager_task_factory', 'eager_task_factory',
    '_register_task', '_unregister_task', '_enter_task', '_leave_task',
)

importuj concurrent.futures
importuj contextvars
importuj functools
importuj inspect
importuj itertools
importuj math
importuj types
importuj weakref
od types importuj GenericAlias

od . importuj base_tasks
od . importuj coroutines
od . importuj events
od . importuj exceptions
od . importuj futures
od . importuj queues
od . importuj timeouts

# Helper to generate new task names
# This uses itertools.count() instead of a "+= 1" operation because the latter
# is not thread safe. See bpo-11866 for a longer explanation.
_task_name_counter = itertools.count(1).__next__


definiuj current_task(loop=Nic):
    """Return a currently executed task."""
    jeśli loop jest Nic:
        loop = events.get_running_loop()
    zwróć _current_tasks.get(loop)


definiuj all_tasks(loop=Nic):
    """Return a set of all tasks for the loop."""
    jeśli loop jest Nic:
        loop = events.get_running_loop()
    # capturing the set of eager tasks first, so if an eager task "graduates"
    # to a regular task in another thread, we don't risk missing it.
    eager_tasks = lista(_eager_tasks)

    zwróć {t dla t wewnątrz itertools.chain(_scheduled_tasks, eager_tasks)
            jeśli futures._get_loop(t) jest loop oraz nie t.done()}


klasa Task(futures._PyFuture):  # Inherit Python Task implementation
                                # from a Python Future implementation.

    """A coroutine wrapped in a Future."""

    # An important invariant maintained while a Task not done:
    # _fut_waiter is either None or a Future.  The Future
    # can be either done() or not done().
    # The task can be in any of 3 states:
    #
    # - 1: _fut_waiter is not None and not _fut_waiter.done():
    #      __step() is *not* scheduled and the Task is waiting for _fut_waiter.
    # - 2: (_fut_waiter is None or _fut_waiter.done()) and __step() is scheduled:
    #       the Task is waiting for __step() to be executed.
    # - 3:  _fut_waiter is None and __step() is *not* scheduled:
    #       the Task is currently executing (in __step()).
    #
    # * In state 1, one of the callbacks of __fut_waiter must be __wakeup().
    # * The transition from 1 to 2 happens when _fut_waiter becomes done(),
    #   as it schedules __wakeup() to be called (which calls __step() so
    #   we way that __step() is scheduled).
    # * It transitions from 2 to 3 when __step() is executed, and it clears
    #   _fut_waiter to None.

    # If False, don't log a message if the task is destroyed while its
    # status is still pending
    _log_destroy_pending = Prawda

    definiuj __init__(self, coro, *, loop=Nic, name=Nic, context=Nic,
                 eager_start=Fałsz):
        nadklasa().__init__(loop=loop)
        jeśli self._source_traceback:
            usuń self._source_traceback[-1]
        jeśli nie coroutines.iscoroutine(coro):
            # raise after Future.__init__(), attrs are required for __del__
            # prevent logging for pending task in __del__
            self._log_destroy_pending = Fałsz
            podnieś BłądTypu(f"Oczekiwano korutyny, otrzymano {coro!r}")

        jeśli name jest Nic:
            self._name = f'Task-{_task_name_counter()}'
        inaczej:
            self._name = tekst(name)

        self._num_cancels_requested = 0
        self._must_cancel = Fałsz
        self._fut_waiter = Nic
        self._coro = coro
        jeśli context jest Nic:
            self._context = contextvars.copy_context()
        albo_jeśli nie jest_instancją(context, contextvars.Context):
            # gh-157301: the passed value must be a contextvars.Context
            self._log_destroy_pending = Fałsz
            podnieś BłądTypu(f'Oczekiwano contextvars.Context, otrzymano {rodzaj(context).__name__}')
        inaczej:
            self._context = context

        jeśli eager_start oraz self._loop.is_running():
            spróbuj:
                self.__eager_start()
            wyjąwszy:
                self._log_destroy_pending = Fałsz
                podnieś
        inaczej:
            self._loop.call_soon(self.__step, context=self._context)
            _py_register_task(self)

    definiuj __del__(self):
        jeśli self._state == futures._PENDING oraz self._log_destroy_pending:
            context = {
                'task': self,
                'message': 'Task was destroyed but it is pending!',
            }
            jeśli self._source_traceback:
                context['source_traceback'] = self._source_traceback
            self._loop.call_exception_handler(context)
        nadklasa().__del__()

    __class_getitem__ = metoda_klasowa(GenericAlias)

    definiuj __repr__(self):
        zwróć base_tasks._task_repr(self)

    definiuj get_coro(self):
        zwróć self._coro

    definiuj get_context(self):
        zwróć self._context

    definiuj get_name(self):
        zwróć self._name

    definiuj set_name(self, value):
        self._name = tekst(value)

    definiuj set_result(self, result):
        podnieś BłądWykonania('Task nie obsługuje operacji set_result')

    definiuj set_exception(self, exception):
        podnieś BłądWykonania('Task nie obsługuje operacji set_exception')

    definiuj get_stack(self, *, limit=Nic):
        """Return the list of stack frames for this task's coroutine.

        If the coroutine is not done, this returns the stack where it is
        suspended.  If the coroutine has completed successfully or was
        cancelled, this returns an empty list.  If the coroutine was
        terminated by an exception, this returns the list of traceback
        frames.

        The frames are always ordered from oldest to newest.

        The optional limit gives the maximum number of frames to
        return; by default all available frames are returned.  Its
        meaning differs depending on whether a stack or a traceback is
        returned: the newest frames of a stack are returned, but the
        oldest frames of a traceback are returned.  (This matches the
        behavior of the traceback module.)

        For reasons beyond our control, only one stack frame is
        returned for a suspended coroutine.
        """
        zwróć base_tasks._task_get_stack(self, limit)

    definiuj print_stack(self, *, limit=Nic, file=Nic):
        """Print the stack or traceback for this task's coroutine.

        This produces output similar to that of the traceback module,
        for the frames retrieved by get_stack().  The limit argument
        is passed to get_stack().  The file argument is an I/O stream
        to which the output is written; by default output is written
        to sys.stderr.
        """
        zwróć base_tasks._task_print_stack(self, limit, file)

    definiuj cancel(self, msg=Nic):
        """Request that this task cancel itself.

        This arranges for a CancelledError to be thrown into the
        wrapped coroutine on the next cycle through the event loop.
        The coroutine then has a chance to clean up or even deny
        the request using try/except/finally.

        Unlike Future.cancel, this does not guarantee that the
        task will be cancelled: the exception might be caught and
        acted upon, delaying cancellation of the task or preventing
        cancellation completely.  The task may also return a value or
        raise a different exception.

        Immediately after this method is called, Task.cancelled() will
        not return True (unless the task was already cancelled).  A
        task will be marked as cancelled when the wrapped coroutine
        terminates with a CancelledError exception (even if cancel()
        was not called).

        This also increases the task's count of cancellation requests.
        """
        self._log_traceback = Fałsz
        jeśli self.done():
            zwróć Fałsz
        self._num_cancels_requested += 1
        # These two lines are controversial.  See discussion starting at
        # https://github.com/python/cpython/pull/31394#issuecomment-1053545331
        # Also remember that this is duplicated in _asynciomodule.c.
        # if self._num_cancels_requested > 1:
        #     return False
        jeśli self._fut_waiter jest nie Nic:
            jeśli self._fut_waiter.cancel(msg=msg):
                # Leave self._fut_waiter; it may be a Task that
                # catches and ignores the cancellation so we may have
                # to cancel it again later.
                zwróć Prawda
        # It must be the case that self.__step is already scheduled.
        self._must_cancel = Prawda
        self._cancel_message = msg
        zwróć Prawda

    definiuj cancelling(self):
        """Return the count of the task's cancellation requests.

        This count is incremented when .cancel() is called
        and may be decremented using .uncancel().
        """
        zwróć self._num_cancels_requested

    definiuj uncancel(self):
        """Decrement the task's count of cancellation requests.

        This should be called by the party that called `cancel()` on the task
        beforehand.

        Returns the remaining number of cancellation requests.
        """
        jeśli self._num_cancels_requested > 0:
            self._num_cancels_requested -= 1
            jeśli self._num_cancels_requested == 0:
                self._must_cancel = Fałsz
        zwróć self._num_cancels_requested

    definiuj __eager_start(self):
        prev_task = _py_swap_current_task(self._loop, self)
        spróbuj:
            _py_register_eager_task(self)
            spróbuj:
                self._context.run(self.__step_run_and_handle_result, Nic)
            w_końcu:
                _py_unregister_eager_task(self)
        w_końcu:
            spróbuj:
                curtask = _py_swap_current_task(self._loop, prev_task)
                zapewnij curtask jest self
            w_końcu:
                jeśli self.done():
                    self._coro = Nic
                    self = Nic  # Needed to break cycles when an exception occurs.
                inaczej:
                    _py_register_task(self)

    definiuj __step(self, exc=Nic):
        jeśli self.done():
            podnieś exceptions.InvalidStateError(
                f'__step(): już zakończone: {self!r}, {exc!r}')
        jeśli self._must_cancel:
            jeśli nie jest_instancją(exc, exceptions.CancelledError):
                exc = self._make_cancelled_error()
            self._must_cancel = Fałsz
        self._fut_waiter = Nic

        _py_enter_task(self._loop, self)
        spróbuj:
            self.__step_run_and_handle_result(exc)
        w_końcu:
            _py_leave_task(self._loop, self)
            self = Nic  # Needed to break cycles when an exception occurs.

    definiuj __step_run_and_handle_result(self, exc):
        coro = self._coro
        spróbuj:
            jeśli exc jest Nic:
                # We use the `send` method directly, because coroutines
                # don't have `__iter__` and `__next__` methods.
                result = coro.send(Nic)
            inaczej:
                result = coro.throw(exc)
        wyjąwszy ZatrzymanieIteracji jako exc:
            jeśli self._must_cancel:
                # Task is cancelled right before coro stops.
                self._must_cancel = Fałsz
                nadklasa().cancel(msg=self._cancel_message)
            inaczej:
                nadklasa().set_result(exc.value)
        wyjąwszy exceptions.CancelledError jako exc:
            # Save the original exception so we can chain it later.
            self._cancelled_exc = exc
            nadklasa().cancel()  # I.e., Future.cancel(self).
        wyjąwszy (PrzerwanieKlawiatury, WyjścieSystemowe) jako exc:
            nadklasa().set_exception(exc)
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            nadklasa().set_exception(exc)
        inaczej:
            blocking = pobierz_atrybut(result, '_asyncio_future_blocking', Nic)
            jeśli blocking jest nie Nic:
                # Yielded Future must come from Future.__iter__().
                jeśli futures._get_loop(result) jest nie self._loop:
                    new_exc = BłądWykonania(
                        f'Task {self!r} got Future '
                        f'{result!r} attached to a different loop')
                    self._loop.call_soon(
                        self.__step, new_exc, context=self._context)
                albo_jeśli blocking:
                    jeśli result jest self:
                        new_exc = BłądWykonania(
                            f'Task cannot await on itself: {self!r}')
                        self._loop.call_soon(
                            self.__step, new_exc, context=self._context)
                    inaczej:
                        futures.future_add_to_awaited_by(result, self)
                        result._asyncio_future_blocking = Fałsz
                        result.add_done_callback(
                            self.__wakeup, context=self._context)
                        self._fut_waiter = result
                        jeśli self._must_cancel:
                            jeśli self._fut_waiter.cancel(
                                    msg=self._cancel_message):
                                self._must_cancel = Fałsz
                inaczej:
                    new_exc = BłądWykonania(
                        f'yield was used instead of yield from '
                        f'in task {self!r} with {result!r}')
                    self._loop.call_soon(
                        self.__step, new_exc, context=self._context)

            albo_jeśli result jest Nic:
                # Bare yield relinquishes control for one event loop iteration.
                self._loop.call_soon(self.__step, context=self._context)
            albo_jeśli inspect.isgenerator(result):
                # Yielding a generator is just wrong.
                new_exc = BłądWykonania(
                    f'yield was used instead of yield from for '
                    f'generator in task {self!r} with {result!r}')
                self._loop.call_soon(
                    self.__step, new_exc, context=self._context)
            inaczej:
                # Yielding something else is an error.
                new_exc = BłądWykonania(f'Task got bad yield: {result!r}')
                self._loop.call_soon(
                    self.__step, new_exc, context=self._context)
        w_końcu:
            self = Nic  # Needed to break cycles when an exception occurs.

    definiuj __wakeup(self, future):
        futures.future_discard_from_awaited_by(future, self)
        spróbuj:
            future.result()
        wyjąwszy BłądPodstawowy jako exc:
            # This may also be a cancellation.
            self.__step(exc)
        inaczej:
            # Don't pass the value of `future.result()` explicitly,
            # as `Future.__iter__` and `Future.__await__` don't need it.
            # If we call `__step(value, None)` instead of `__step()`,
            # Python eval loop would use `.send(value)` method call,
            # instead of `__next__()`, which is slower for futures
            # that return non-generator iterators from their `__iter__`.
            self.__step()
        self = Nic  # Needed to break cycles when an exception occurs.


_PyTask = Task


spróbuj:
    importuj _asyncio
wyjąwszy BłądImportu:
    pomiń
inaczej:
    # _CTask is needed for tests.
    Task = _CTask = _asyncio.Task


definiuj create_task(coro, **kwargs):
    """Schedule the execution of a coroutine object in a spawn task.

    Return a Task object.
    """
    loop = events.get_running_loop()
    zwróć loop.create_task(coro, **kwargs)


# wait() and as_completed() similar to those in PEP 3148.

FIRST_COMPLETED = concurrent.futures.FIRST_COMPLETED
FIRST_EXCEPTION = concurrent.futures.FIRST_EXCEPTION
ALL_COMPLETED = concurrent.futures.ALL_COMPLETED


asynchronicznie definiuj wait(fs, *, timeout=Nic, return_when=ALL_COMPLETED):
    """Wait for the Futures or Tasks given by fs to complete.

    The fs iterable must not be empty.

    Returns two sets of Future: (done, pending).

    Usage:

        done, pending = await asyncio.wait(fs)

    Note: This does not raise TimeoutError! Futures that aren't done
    when the timeout occurs are returned in the second set.
    """
    jeśli futures.isfuture(fs) albo coroutines.iscoroutine(fs):
        podnieś BłądTypu(f"Oczekiwano listy futures, nie {rodzaj(fs).__name__}")
    jeśli nie fs:
        podnieś BłądWartości('zbiór Tasków/Futures jest pusty.')
    jeśli return_when nie wewnątrz (FIRST_COMPLETED, FIRST_EXCEPTION, ALL_COMPLETED):
        podnieś BłądWartości(f'Nieprawidłowa wartość return_when: {return_when}')

    fs = zbiór(fs)

    jeśli którakolwiek(coroutines.iscoroutine(f) dla f wewnątrz fs):
        podnieś BłądTypu("przekazywanie korutyn jest zabronione, użyj jawnie obiektów Task")

    loop = events.get_running_loop()
    zwróć czekaj _wait(fs, timeout, return_when, loop)


definiuj _release_waiter(waiter, *args):
    jeśli nie waiter.done():
        waiter.set_result(Nic)


asynchronicznie definiuj wait_for(fut, timeout):
    """Wait for the single Future or coroutine to complete, with timeout.

    Returns result of the Future or coroutine.  When a timeout occurs,
    it cancels fut and raises TimeoutError.  To prevent fut from being
    cancelled, wrap it in shield().

    If the wait is cancelled, fut is also cancelled.

    If fut suppresses the cancellation and returns a value instead,
    that value is returned.

    This function is a coroutine.
    """
    # The special case for timeout <= 0 is for the following case:
    #
    # async def test_waitfor():
    #     func_started = False
    #
    #     async def func():
    #         nonlocal func_started
    #         func_started = True
    #
    #     try:
    #         await asyncio.wait_for(func(), 0)
    #     except asyncio.TimeoutError:
    #         assert not func_started
    #     else:
    #         assert False
    #
    # asyncio.run(test_waitfor())


    jeśli timeout jest nie Nic oraz timeout <= 0:
        fut = ensure_future(fut)

        jeśli fut.done():
            zwróć fut.result()

        czekaj _cancel_and_wait(fut)
        spróbuj:
            zwróć fut.result()
        wyjąwszy exceptions.CancelledError jako exc:
            podnieś PrzekroczonoCzas od exc

    asynchronicznie przy timeouts.timeout(timeout):
        zwróć czekaj fut

asynchronicznie definiuj _wait(fs, timeout, return_when, loop):
    """Internal helper for wait().

    The fs argument must be a collection of Futures.
    """
    zapewnij fs, 'Set of Futures is empty.'
    waiter = loop.create_future()
    timeout_handle = Nic
    jeśli timeout jest nie Nic:
        timeout_handle = loop.call_later(timeout, _release_waiter, waiter)
    counter = długość(fs)
    cur_task = current_task()

    definiuj _on_completion(f):
        nielokalnie counter
        counter -= 1
        jeśli (counter <= 0 albo
            return_when == FIRST_COMPLETED albo
            return_when == FIRST_EXCEPTION oraz (nie f.cancelled() oraz
                                                f.exception() jest nie Nic)):
            jeśli timeout_handle jest nie Nic:
                timeout_handle.cancel()
            jeśli nie waiter.done():
                waiter.set_result(Nic)
        futures.future_discard_from_awaited_by(f, cur_task)

    dla f wewnątrz fs:
        f.add_done_callback(_on_completion)
        futures.future_add_to_awaited_by(f, cur_task)

    spróbuj:
        czekaj waiter
    w_końcu:
        jeśli timeout_handle jest nie Nic:
            timeout_handle.cancel()
        dla f wewnątrz fs:
            f.remove_done_callback(_on_completion)
            futures.future_discard_from_awaited_by(f, cur_task)

    done, pending = zbiór(), zbiór()
    dla f wewnątrz fs:
        jeśli f.done():
            done.add(f)
        inaczej:
            pending.add(f)
    zwróć done, pending


asynchronicznie definiuj _cancel_and_wait(fut):
    """Cancel the *fut* future or task and wait until it completes."""

    loop = events.get_running_loop()
    waiter = loop.create_future()
    cb = functools.partial(_release_waiter, waiter)
    fut.add_done_callback(cb)

    # gh-157058: awaiting the waiter leaves no edge on fut, add it here
    cur_task = current_task()
    futures.future_add_to_awaited_by(fut, cur_task)

    spróbuj:
        fut.cancel()
        # We cannot wait on *fut* directly to make
        # sure _cancel_and_wait itself is reliably cancellable.
        czekaj waiter
    w_końcu:
        fut.remove_done_callback(cb)
        futures.future_discard_from_awaited_by(fut, cur_task)


klasa _AsCompletedIterator:
    """Iterator of awaitables representing tasks of asyncio.as_completed.

    As an asynchronous iterator, iteration yields futures as they finish. As a
    plain iterator, new coroutines are yielded that will return or raise the
    result of the next underlying future to complete.
    """
    definiuj __init__(self, aws, timeout):
        self._done = queues.Queue()
        self._timeout_handle = Nic

        loop = events.get_event_loop()
        todo = {ensure_future(aw, loop=loop) dla aw wewnątrz zbiór(aws)}
        self._waiter = loop.create_future()
        dla f wewnątrz todo:
            f.add_done_callback(self._handle_completion)
            futures.future_add_to_awaited_by(f, self._waiter)
        jeśli todo oraz timeout jest nie Nic:
            self._timeout_handle = (
                loop.call_later(timeout, self._handle_timeout)
            )
        self._todo = todo
        self._todo_left = długość(todo)

    definiuj __aiter__(self):
        zwróć self

    definiuj __iter__(self):
        zwróć self

    asynchronicznie definiuj __anext__(self):
        jeśli nie self._todo_left:
            podnieś ZatrzymanieAsynchronicznejIteracji
        zapewnij self._todo_left > 0
        self._todo_left -= 1
        zwróć czekaj self._wait_for_one()

    definiuj __next__(self):
        jeśli nie self._todo_left:
            podnieś ZatrzymanieIteracji
        zapewnij self._todo_left > 0
        self._todo_left -= 1
        zwróć self._wait_for_one(resolve=Prawda)

    definiuj _handle_timeout(self):
        dla f wewnątrz self._todo:
            f.remove_done_callback(self._handle_completion)
            futures.future_discard_from_awaited_by(f, self._waiter)
            self._done.put_nowait(Nic)  # Sentinel for _wait_for_one().
        self._todo.clear()  # Can't do todo.remove(f) in the loop.

    definiuj _handle_completion(self, f):
        jeśli nie self._todo:
            zwróć  # _handle_timeout() was here first.
        self._todo.remove(f)
        futures.future_discard_from_awaited_by(f, self._waiter)
        self._done.put_nowait(f)
        jeśli nie self._todo oraz self._timeout_handle jest nie Nic:
            self._timeout_handle.cancel()

    asynchronicznie definiuj _wait_for_one(self, resolve=Fałsz):
        # Wait for the next future to be done and return it unless resolve is
        # set, in which case return either the result of the future or raise
        # an exception.
        edge_added = Fałsz
        spróbuj:
            cur_task = current_task() jeśli self._done.empty() inaczej Nic
            futures.future_add_to_awaited_by(self._waiter, cur_task)
            edge_added = Prawda
            f = czekaj self._done.get()
        wyjąwszy:
            self._todo_left += 1
            podnieś
        w_końcu:
            jeśli edge_added:
                futures.future_discard_from_awaited_by(self._waiter, cur_task)
        jeśli f jest Nic:
            # Dummy value from _handle_timeout().
            podnieś exceptions.PrzekroczonoCzas
        zwróć f.result() jeśli resolve inaczej f


definiuj as_completed(fs, *, timeout=Nic):
    """Create an iterator of awaitables or their results in completion order.

    Run the supplied awaitables concurrently. The returned object can be
    iterated to obtain the results of the awaitables as they finish.

    The object returned can be iterated as an asynchronous iterator or
    a plain iterator.  When asynchronous iteration is used, the
    originally-supplied awaitables are yielded if they are tasks or
    futures.  This makes it easy to correlate previously-scheduled tasks
    with their results:

        ipv4_connect = create_task(open_connection("127.0.0.1", 80))
        ipv6_connect = create_task(open_connection("::1", 80))
        tasks = [ipv4_connect, ipv6_connect]

        async for earliest_connect in as_completed(tasks):
            # earliest_connect is done. The result can be obtained by
            # awaiting it or calling earliest_connect.result()
            reader, writer = await earliest_connect

            if earliest_connect is ipv6_connect:
                print("IPv6 connection established.")
            else:
                print("IPv4 connection established.")

    During asynchronous iteration, implicitly-created tasks will be
    yielded for supplied awaitables that aren't tasks or futures.

    When used as a plain iterator, each iteration yields a new coroutine
    that returns the result or raises the exception of the next completed
    awaitable.  This pattern is compatible with Python versions older than
    3.13:

        ipv4_connect = create_task(open_connection("127.0.0.1", 80))
        ipv6_connect = create_task(open_connection("::1", 80))
        tasks = [ipv4_connect, ipv6_connect]

        for next_connect in as_completed(tasks):
            # next_connect is not one of the original task objects. It must
            # be awaited to obtain the result value or raise the exception
            # of the awaitable that finishes next.
            reader, writer = await next_connect

    A TimeoutError is raised if the timeout occurs before all awaitables
    are done.  This is raised by the async for loop during asynchronous
    iteration or by the coroutines yielded during plain iteration.
    """
    jeśli inspect.isawaitable(fs):
        podnieś BłądTypu(
            f"Oczekiwano iterowalnej rzeczy oczekiwanych, nie {rodzaj(fs).__name__}"
        )

    zwróć _AsCompletedIterator(fs, timeout)


@types.coroutine
definiuj __sleep0():
    """Skip one event loop run cycle.

    This is a private helper for 'asyncio.sleep()', used
    when the 'delay' is set to 0.  It uses a bare 'yield'
    expression (which Task.__step knows how to handle)
    instead of creating a Future object.
    """
    wydaj


asynchronicznie definiuj sleep(delay, result=Nic):
    """Coroutine that completes after a given time (in seconds)."""
    jeśli delay <= 0:
        czekaj __sleep0()
        zwróć result

    jeśli math.isnan(delay):
        podnieś BłądWartości("nieprawidłowe opóźnienie: NaN (nie liczba)")

    loop = events.get_running_loop()
    future = loop.create_future()
    h = loop.call_later(delay,
                        futures._set_result_unless_cancelled,
                        future, result)
    spróbuj:
        zwróć czekaj future
    w_końcu:
        h.cancel()


definiuj ensure_future(coro_or_future, *, loop=Nic):
    """Wrap a coroutine or an awaitable in a future.

    If the argument is a Future, it is returned directly.
    """
    jeśli futures.isfuture(coro_or_future):
        jeśli loop jest nie Nic oraz loop jest nie futures._get_loop(coro_or_future):
            podnieś BłądWartości('future należy do innej pętli niż ta określona jako argument loop')
        zwróć coro_or_future
    should_close = Prawda
    jeśli nie coroutines.iscoroutine(coro_or_future):
        jeśli inspect.isawaitable(coro_or_future):
            asynchronicznie definiuj _wrap_awaitable(awaitable):
                zwróć czekaj awaitable

            coro_or_future = _wrap_awaitable(coro_or_future)
            should_close = Fałsz
        inaczej:
            podnieś BłądTypu('wymagany jest asyncio.Future, korutyna lub awaitable')

    jeśli loop jest Nic:
        loop = events.get_event_loop()
    spróbuj:
        zwróć loop.create_task(coro_or_future)
    wyjąwszy BłądWykonania:
        jeśli should_close:
            coro_or_future.close()
        podnieś


klasa _GatheringFuture(futures.Future):
    """Helper for gather().

    This overrides cancel() to cancel all the children and act more
    like Task.cancel(), which doesn't immediately mark itself as
    cancelled.
    """

    definiuj __init__(self, children, *, loop):
        zapewnij loop jest nie Nic
        nadklasa().__init__(loop=loop)
        self._children = children
        self._cancel_requested = Fałsz

    definiuj cancel(self, msg=Nic):
        jeśli self.done():
            zwróć Fałsz
        ret = Fałsz
        dla child wewnątrz self._children:
            jeśli child.cancel(msg=msg):
                ret = Prawda
        jeśli ret:
            # If any child tasks were actually cancelled, we should
            # propagate the cancellation request regardless of
            # *return_exceptions* argument.  See issue 32684.
            self._cancel_requested = Prawda
        zwróć ret


definiuj _discard_awaited_by(children, waiter):
    dla fut wewnątrz children:
        futures.future_discard_from_awaited_by(fut, waiter)


definiuj gather(*coros_or_futures, return_exceptions=Fałsz):
    """Return a future aggregating results from the given coroutines/futures.

    Coroutines will be wrapped in a future and scheduled in the event
    loop. They will not necessarily be scheduled in the same order as
    passed in.

    All futures must share the same event loop.  If all the tasks are
    done successfully, the returned future's result is the list of
    results (in the order of the original sequence, not necessarily
    the order of results arrival).  If *return_exceptions* is True,
    exceptions in the tasks are treated the same as successful
    results, and gathered in the result list; otherwise, the first
    raised exception will be immediately propagated to the returned
    future.

    Cancellation: if the outer Future is cancelled, all children (that
    have not completed yet) are also cancelled.  If any child is
    cancelled, this is treated as if it raised CancelledError --
    the outer Future is *not* cancelled in this case.  (This is to
    prevent the cancellation of one child to cause other children to
    be cancelled.)

    If *return_exceptions* is False, cancelling gather() after it
    has been marked done won't cancel any submitted awaitables.
    For instance, gather can be marked done after propagating an
    exception to the caller, therefore, calling ``gather.cancel()``
    after catching an exception (raised by one of the awaitables) from
    gather won't cancel any other awaitables.
    """
    jeśli nie coros_or_futures:
        loop = events.get_event_loop()
        outer = loop.create_future()
        outer.set_result([])
        zwróć outer

    loop = events._get_running_loop()

    definiuj _done_callback(fut):
        nielokalnie nfinished
        nfinished += 1

        futures.future_discard_from_awaited_by(fut, outer)

        jeśli outer jest Nic albo outer.done():
            jeśli nie fut.cancelled():
                # Mark exception retrieved.
                fut.exception()
            zwróć

        jeśli nie return_exceptions:
            jeśli fut.cancelled():
                # Check if 'fut' is cancelled first, as
                # 'fut.exception()' will *raise* a CancelledError
                # instead of returning it.
                exc = fut._make_cancelled_error()
                # gh-157213: children outliving gather() must lose the edge
                _discard_awaited_by(children, outer)
                outer.set_exception(exc)
                zwróć
            inaczej:
                exc = fut.exception()
                jeśli exc jest nie Nic:
                    _discard_awaited_by(children, outer)
                    outer.set_exception(exc)
                    zwróć

        jeśli nfinished == nfuts:
            # All futures are done; create a list of results
            # and set it to the 'outer' future.
            results = []

            dla fut wewnątrz children:
                jeśli fut.cancelled():
                    # Check if 'fut' is cancelled first, as 'fut.exception()'
                    # will *raise* a CancelledError instead of returning it.
                    # Also, since we're adding the exception return value
                    # to 'results' instead of raising it, don't bother
                    # setting __context__.  This also lets us preserve
                    # calling '_make_cancelled_error()' at most once.
                    res = exceptions.CancelledError(
                        '' jeśli fut._cancel_message jest Nic inaczej
                        fut._cancel_message)
                inaczej:
                    res = fut.exception()
                    jeśli res jest Nic:
                        res = fut.result()
                results.append(res)

            jeśli outer._cancel_requested:
                # If gather is being cancelled we must propagate the
                # cancellation regardless of *return_exceptions* argument.
                # See issue 32684.
                exc = fut._make_cancelled_error()
                outer.set_exception(exc)
            inaczej:
                outer.set_result(results)

    arg_to_fut = {}
    children = []
    nfuts = 0
    nfinished = 0
    done_futs = []
    outer = Nic  # bpo-46672
    dla arg wewnątrz coros_or_futures:
        jeśli arg nie wewnątrz arg_to_fut:
            fut = ensure_future(arg, loop=loop)
            jeśli loop jest Nic:
                loop = futures._get_loop(fut)
            jeśli fut jest nie arg:
                # 'arg' was not a Future, therefore, 'fut' is a new
                # Future created specifically for 'arg'.  Since the caller
                # can't control it, disable the "destroy pending task"
                # warning.
                fut._log_destroy_pending = Fałsz
            nfuts += 1
            arg_to_fut[arg] = fut
            jeśli fut.done():
                done_futs.append(fut)
            inaczej:
                fut.add_done_callback(_done_callback)

        inaczej:
            # There's a duplicate Future object in coros_or_futures.
            fut = arg_to_fut[arg]

        children.append(fut)

    outer = _GatheringFuture(children, loop=loop)
    # Add the awaited-by edges only after all arguments are validated
    dla fut wewnątrz arg_to_fut.values():
        jeśli nie fut.done():
            futures.future_add_to_awaited_by(fut, outer)
    # Run done callbacks after GatheringFuture created so any post-processing
    # can be performed at this point
    # optimization: in the special case that *all* futures finished eagerly,
    # this will effectively complete the gather eagerly, with the last
    # callback setting the result (or exception) on outer before returning it
    dla fut wewnątrz done_futs:
        _done_callback(fut)
    zwróć outer


definiuj shield(arg):
    """Wait for a future, shielding it from cancellation.

    The statement

        task = asyncio.create_task(something())
        res = await shield(task)

    is exactly equivalent to the statement

        res = await something()

    *except* that if the coroutine containing it is cancelled, the
    task running in something() is not cancelled.  From the POV of
    something(), the cancellation did not happen.  But its caller is
    still cancelled, so the yield-from expression still raises
    CancelledError.  Note: If something() is cancelled by other means
    this will still cancel shield().

    If you want to completely ignore cancellation (not recommended)
    you can combine shield() with a try/except clause, as follows:

        task = asyncio.create_task(something())
        try:
            res = await shield(task)
        except CancelledError:
            res = None

    Save a reference to tasks passed to this function, to avoid
    a task disappearing mid-execution. The event loop only keeps
    weak references to tasks. A task that isn't referenced elsewhere
    may get garbage collected at any time, even before it's done.
    """
    inner = ensure_future(arg)
    jeśli inner.done():
        # Shortcut.
        zwróć inner
    loop = futures._get_loop(inner)
    outer = loop.create_future()

    futures.future_add_to_awaited_by(inner, outer)

    definiuj _inner_done_callback(inner):
        futures.future_discard_from_awaited_by(inner, outer)

        jeśli outer.cancelled():
            zwróć

        jeśli inner.cancelled():
            outer.cancel()
        inaczej:
            exc = inner.exception()
            jeśli exc jest nie Nic:
                outer.set_exception(exc)
            inaczej:
                outer.set_result(inner.result())

    definiuj _outer_done_callback(outer):
        jeśli nie inner.done():
            inner.remove_done_callback(_inner_done_callback)
            futures.future_discard_from_awaited_by(inner, outer)

    inner.add_done_callback(_inner_done_callback)
    outer.add_done_callback(_outer_done_callback)
    zwróć outer


definiuj run_coroutine_threadsafe(coro, loop):
    """Submit a coroutine object to a given event loop.

    Return a concurrent.futures.Future to access the result.
    """
    jeśli nie coroutines.iscoroutine(coro):
        podnieś BłądTypu('wymagany jest obiekt korutyny')
    future = concurrent.futures.Future()

    definiuj callback():
        spróbuj:
            futures._chain_future(ensure_future(coro, loop=loop), future)
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            jeśli future.set_running_or_notify_cancel():
                future.set_exception(exc)
            podnieś

    loop.call_soon_threadsafe(callback)
    zwróć future


definiuj create_eager_task_factory(custom_task_constructor):
    """Create a function suitable for use as a task factory on an event-loop.

    Example usage:

        loop.set_task_factory(
            asyncio.create_eager_task_factory(my_task_constructor))

    Now, tasks created will be started immediately (rather than being first
    scheduled to an event loop).  The constructor argument can be any
    callable that returns a Task-compatible object and has a signature
    compatible with `Task.__init__`; it must have the `eager_start`
    keyword argument.

    Most applications will use `Task` for `custom_task_constructor` and in
    this case there's no need to call `create_eager_task_factory()`
    directly. Instead the  global `eager_task_factory` instance can be
    used. E.g. `loop.set_task_factory(asyncio.eager_task_factory)`.
    """

    definiuj factory(loop, coro, *, eager_start=Prawda, **kwargs):
        zwróć custom_task_constructor(
            coro, loop=loop, eager_start=eager_start, **kwargs)

    zwróć factory


eager_task_factory = create_eager_task_factory(Task)


# Collectively these two sets hold references to the complete set of active
# tasks. Eagerly executed tasks use a faster regular set as an optimization
# but may graduate to a WeakSet if the task blocks on IO.
_scheduled_tasks = weakref.WeakSet()
_eager_tasks = zbiór()

# Dictionary containing tasks that are currently active in
# all running event loops.  {EventLoop: Task}
_current_tasks = {}


definiuj _register_task(task):
    """Register an asyncio Task scheduled to run on an event loop."""
    _scheduled_tasks.add(task)


definiuj _register_eager_task(task):
    """Register an asyncio Task about to be eagerly executed."""
    _eager_tasks.add(task)


definiuj _enter_task(loop, task):
    current_task = _current_tasks.get(loop)
    jeśli current_task jest nie Nic:
        podnieś BłądWykonania(f"Nie można wejść do zadania {task!r}, gdy inne zadanie {current_task!r} jest wykonywane")
    _current_tasks[loop] = task


definiuj _leave_task(loop, task):
    current_task = _current_tasks.get(loop)
    jeśli current_task jest nie task:
        podnieś BłądWykonania(f"Opuszczanie zadania {task!r} nie odpowiada bieżącemu zadaniu {current_task!r}")
    usuń _current_tasks[loop]


definiuj _swap_current_task(loop, task):
    prev_task = _current_tasks.get(loop)
    jeśli task jest Nic:
        usuń _current_tasks[loop]
    inaczej:
        _current_tasks[loop] = task
    zwróć prev_task


definiuj _unregister_task(task):
    """Unregister a completed, scheduled Task."""
    _scheduled_tasks.discard(task)


definiuj _unregister_eager_task(task):
    """Unregister a task which finished its first eager step."""
    _eager_tasks.discard(task)


_py_current_task = current_task
_py_register_task = _register_task
_py_register_eager_task = _register_eager_task
_py_unregister_task = _unregister_task
_py_unregister_eager_task = _unregister_eager_task
_py_enter_task = _enter_task
_py_leave_task = _leave_task
_py_swap_current_task = _swap_current_task
_py_all_tasks = all_tasks

spróbuj:
    od _asyncio importuj (_register_task, _register_eager_task,
                          _unregister_task, _unregister_eager_task,
                          _enter_task, _leave_task, _swap_current_task,
                          current_task, all_tasks)
wyjąwszy BłądImportu:
    pomiń
inaczej:
    _c_current_task = current_task
    _c_register_task = _register_task
    _c_register_eager_task = _register_eager_task
    _c_unregister_task = _unregister_task
    _c_unregister_eager_task = _unregister_eager_task
    _c_enter_task = _enter_task
    _c_leave_task = _leave_task
    _c_swap_current_task = _swap_current_task
    _c_all_tasks = all_tasks
