# Adapted with permission from the EdgeDB project;
# license: PSFL.


__all__ = ("TaskGroup",)

od . importuj events
od . importuj exceptions
od . importuj futures
od . importuj tasks


klasa TaskGroup:
    """Asynchronous context manager for managing groups of tasks.

    Example use:

        async with asyncio.TaskGroup() as group:
            task1 = group.create_task(some_coroutine(...))
            task2 = group.create_task(other_coroutine(...))
        print("Both tasks have completed now.")

    All tasks are awaited when the context manager exits.

    Any exceptions other than `asyncio.CancelledError` raised within
    a task will cancel all remaining tasks and wait for them to exit.
    The exceptions are then combined and raised as an `ExceptionGroup`.
    """
    definiuj __init__(self):
        self._entered = Fałsz
        self._exiting = Fałsz
        self._aborting = Fałsz
        self._loop = Nic
        self._parent_task = Nic
        self._parent_cancel_requested = Fałsz
        self._tasks = zbiór()
        self._errors = []
        self._base_error = Nic
        self._on_completed_fut = Nic
        self._cancel_on_enter = Fałsz

    definiuj __repr__(self):
        info = ['']
        jeśli self._tasks:
            info.append(f'tasks={długość(self._tasks)}')
        jeśli self._errors:
            info.append(f'errors={długość(self._errors)}')
        jeśli self._aborting:
            info.append('cancelling')
        albo_jeśli self._entered:
            info.append('entered')

        info_str = ' '.join(info)
        zwróć f'<TaskGroup{info_str}>'

    asynchronicznie definiuj __aenter__(self):
        jeśli self._entered:
            podnieś BłądWykonania(
                f"TaskGroup {self!r} został już otwarty")
        jeśli self._loop jest Nic:
            self._loop = events.get_running_loop()
        self._parent_task = tasks.current_task(self._loop)
        jeśli self._parent_task jest Nic:
            podnieś BłądWykonania(
                f'TaskGroup {self!r} nie może określić zadania nadrzędnego')
        self._entered = Prawda
        jeśli self._cancel_on_enter:
            self.cancel()

        zwróć self

    asynchronicznie definiuj __aexit__(self, et, exc, tb):
        tb = Nic
        spróbuj:
            zwróć czekaj self._aexit(et, exc)
        w_końcu:
            # Exceptions are heavy objects that can have object
            # cycles (bad for GC); let's not keep a reference to
            # a bunch of them. It would be nicer to use a try/finally
            # in __aexit__ directly but that introduced some diff noise
            self._parent_task = Nic
            self._errors = Nic
            self._base_error = Nic
            exc = Nic

    asynchronicznie definiuj _aexit(self, et, exc):
        self._exiting = Prawda

        jeśli (exc jest nie Nic oraz
                self._is_base_error(exc) oraz
                self._base_error jest Nic):
            self._base_error = exc

        jeśli et jest nie Nic oraz jest_podklasą(et, exceptions.CancelledError):
            propagate_cancellation_error = exc
        inaczej:
            propagate_cancellation_error = Nic

        jeśli et jest nie Nic:
            jeśli nie self._aborting:
                # Our parent task is being cancelled:
                #
                #    async with TaskGroup() as g:
                #        g.create_task(...)
                #        await ...  # <- CancelledError
                #
                # or there's an exception in "async with":
                #
                #    async with TaskGroup() as g:
                #        g.create_task(...)
                #        1 / 0
                #
                self._abort()

        # We use while-loop here because "self._on_completed_fut"
        # can be cancelled multiple times if our parent task
        # is being cancelled repeatedly (or even once, when
        # our own cancellation is already in progress)
        pending_cancellation_error = Nic
        dopóki self._tasks:
            jeśli self._on_completed_fut jest Nic:
                self._on_completed_fut = self._loop.create_future()

            spróbuj:
                czekaj self._on_completed_fut
            wyjąwszy exceptions.CancelledError jako ex:
                pending_cancellation_error = ex
                jeśli nie self._aborting:
                    # Our parent task is being cancelled:
                    #
                    #    async def wrapper():
                    #        async with TaskGroup() as g:
                    #            g.create_task(foo)
                    #
                    # "wrapper" is being cancelled while "foo" is
                    # still running.
                    propagate_cancellation_error = ex
                    self._abort()

            self._on_completed_fut = Nic

        zapewnij nie self._tasks

        jeśli self._base_error jest nie Nic:
            spróbuj:
                podnieś self._base_error
            w_końcu:
                exc = Nic

        jeśli self._parent_cancel_requested:
            # If this flag is set we *must* call uncancel().
            jeśli self._parent_task.uncancel() == 0:
                # If there are no pending cancellations left,
                # don't propagate CancelledError.
                propagate_cancellation_error = Nic
            albo_jeśli propagate_cancellation_error jest Nic:
                # gh-155433: the remaining cancellation is not ours, don't drop it
                propagate_cancellation_error = pending_cancellation_error

        # Propagate CancelledError if there is one, except if there
        # are other errors -- those have priority.
        spróbuj:
            jeśli propagate_cancellation_error jest nie Nic oraz nie self._errors:
                spróbuj:
                    podnieś propagate_cancellation_error
                w_końcu:
                    exc = Nic
        w_końcu:
            propagate_cancellation_error = Nic

        jeśli et jest nie Nic oraz nie jest_podklasą(et, exceptions.CancelledError):
            self._errors.append(exc)

        jeśli self._errors:
            # If the parent task is being cancelled from the outside
            # of the taskgroup, un-cancel and re-cancel the parent task,
            # which will keep the cancel count stable.
            jeśli self._parent_task.cancelling():
                self._parent_task.uncancel()
                self._parent_task.cancel()
            spróbuj:
                # If the *only* error is a GeneratorExit from the body
                # of the group, then instead of raising an
                # ExceptionGroup we raise GeneratorExit. This ensures
                # that async generators that use TaskGroup properly
                # swallow the exception on `aclose()` while ensuring
                # that no exceptions from subtasks are swallowed.
                jeśli (
                    et jest nie Nic
                    oraz jest_podklasą(et, WyjścieGeneratora)
                    oraz długość(self._errors) == 1
                ):
                    podnieś exc
                inaczej:
                    podnieś GrupaBłędówPodstawowych(
                        'nieobsłużone błędy w TaskGroup',
                        self._errors,
                    ) od Nic
            w_końcu:
                exc = Nic

        # Suppress any remaining exception (exceptions deserving to be raised
        # were raised above).
        zwróć Prawda

    definiuj create_task(self, coro, **kwargs):
        """Create a new task in this group and return it.

        Similar to `asyncio.create_task`.
        """
        jeśli nie self._entered:
            coro.close()
            podnieś BłądWykonania(f"TaskGroup {self!r} nie został otwarty")
        jeśli self._exiting oraz nie self._tasks:
            coro.close()
            podnieś BłądWykonania(f"TaskGroup {self!r} jest zakończony")
        jeśli self._aborting:
            coro.close()
            podnieś BłądWykonania(f"TaskGroup {self!r} jest zamykany")
        task = self._loop.create_task(coro, **kwargs)

        futures.future_add_to_awaited_by(task, self._parent_task)

        # Always schedule the done callback even if the task is
        # already done (e.g. if the coro was able to complete eagerly),
        # otherwise if the task completes with an exception then it will cancel
        # the current task too early. gh-128550, gh-128588
        self._tasks.add(task)
        task.add_done_callback(self._on_task_done)
        # gh-155418: an eager task can cancel the group before joining _tasks
        jeśli self._aborting oraz nie task.done():
            task.cancel()
        spróbuj:
            zwróć task
        w_końcu:
            # gh-128552: prevent a refcycle of
            # task.exception().__traceback__->TaskGroup.create_task->task
            usuń task

    # Since Python 3.8 Tasks propagate all exceptions correctly,
    # except for KeyboardInterrupt and SystemExit which are
    # still considered special.

    definiuj _is_base_error(self, exc: BłądPodstawowy) -> logiczna:
        zapewnij jest_instancją(exc, BłądPodstawowy)
        zwróć jest_instancją(exc, (WyjścieSystemowe, PrzerwanieKlawiatury))

    definiuj _abort(self):
        self._aborting = Prawda

        dla t wewnątrz self._tasks:
            jeśli nie t.done():
                t.cancel()

    definiuj _on_task_done(self, task):
        self._tasks.discard(task)

        futures.future_discard_from_awaited_by(task, self._parent_task)

        jeśli self._on_completed_fut jest nie Nic oraz nie self._tasks:
            jeśli nie self._on_completed_fut.done():
                self._on_completed_fut.set_result(Prawda)

        jeśli task.cancelled():
            zwróć

        exc = task.exception()
        jeśli exc jest Nic:
            zwróć

        self._errors.append(exc)
        jeśli self._is_base_error(exc) oraz self._base_error jest Nic:
            self._base_error = exc

        jeśli self._parent_task.done():
            # Not sure if this case is possible, but we want to handle
            # it anyways.
            self._loop.call_exception_handler({
                'message': f'Task {task!r} has errored out but its parent '
                           f'task {self._parent_task} is already completed',
                'exception': exc,
                'task': task,
            })
            zwróć

        jeśli nie self._aborting oraz nie self._parent_cancel_requested:
            # If parent task *is not* being cancelled, it means that we want
            # to manually cancel it to abort whatever is being run right now
            # in the TaskGroup.  But we want to mark parent task as
            # "not cancelled" later in __aexit__.  Example situation that
            # we need to handle:
            #
            #    async def foo():
            #        try:
            #            async with TaskGroup() as g:
            #                g.create_task(crash_soon())
            #                await something  # <- this needs to be canceled
            #                                 #    by the TaskGroup, e.g.
            #                                 #    foo() needs to be cancelled
            #        except Exception:
            #            # Ignore any exceptions raised in the TaskGroup
            #            pass
            #        await something_else     # this line has to be called
            #                                 # after TaskGroup is finished.
            self._abort()
            self._parent_cancel_requested = Prawda
            self._parent_task.cancel()

    definiuj cancel(self):
        """Cancel the task group

        `cancel()` will be called on any tasks in the group that aren't yet
        done, as well as the parent (body) of the group.  This will cause
        the task group context manager to exit *without*
        `asyncio.CancelledError` being raised.

        If `cancel()` is called before entering the task group, the group
        will be cancelled upon entry.  This is useful for patterns where
        one piece of code passes an unused TaskGroup instance to another in
        order to have the ability to cancel anything run within the group.

        `cancel()` is idempotent and may be called after the task group has
        already exited.
        """
        jeśli nie self._entered:
            self._cancel_on_enter = Prawda
            zwróć
        jeśli self._exiting oraz nie self._tasks:
            zwróć
        jeśli nie self._aborting:
            self._abort()
            jeśli self._parent_task oraz nie self._parent_cancel_requested:
                self._parent_cancel_requested = Prawda
                self._parent_task.cancel()
