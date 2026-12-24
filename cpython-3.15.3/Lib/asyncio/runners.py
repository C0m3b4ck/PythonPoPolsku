__all__ = ('Runner', 'run')

importuj contextvars
importuj enum
importuj functools
importuj inspect
importuj threading
importuj signal
od . importuj coroutines
od . importuj events
od . importuj exceptions
od . importuj tasks
od . importuj constants

klasa _State(enum.Enum):
    CREATED = "created"
    INITIALIZED = "initialized"
    CLOSED = "closed"


klasa Runner:
    """A context manager that controls event loop life cycle.

    The context manager always creates a new event loop,
    allows to run async functions inside it,
    and properly finalizes the loop at the context manager exit.

    If debug is True, the event loop will be run in debug mode.
    If loop_factory is passed, it is used for new event loop creation.

    asyncio.run(main(), debug=True)

    is a shortcut for

    with asyncio.Runner(debug=True) as runner:
        runner.run(main())

    The run() method can be called multiple times within the runner's
    context.

    This can be useful for interactive console (e.g. IPython),
    unittest runners, console tools, -- everywhere when async code
    is called from existing sync framework and where the preferred single
    asyncio.run() call doesn't work.

    """

    # Note: the class is final, it is not intended for inheritance.

    definiuj __init__(self, *, debug=Nic, loop_factory=Nic):
        self._state = _State.CREATED
        self._debug = debug
        self._loop_factory = loop_factory
        self._loop = Nic
        self._context = Nic
        self._interrupt_count = 0
        self._set_event_loop = Fałsz

    definiuj __enter__(self):
        self._lazy_init()
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    definiuj close(self):
        """Shutdown and close event loop."""
        jeśli self._state jest nie _State.INITIALIZED:
            zwróć
        spróbuj:
            loop = self._loop
            _cancel_all_tasks(loop)
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.run_until_complete(
                loop.shutdown_default_executor(constants.THREAD_JOIN_TIMEOUT))
        w_końcu:
            jeśli self._set_event_loop:
                events.set_event_loop(Nic)
            loop.close()
            self._loop = Nic
            self._state = _State.CLOSED

    definiuj get_loop(self):
        """Return embedded event loop."""
        self._lazy_init()
        zwróć self._loop

    definiuj run(self, coro, *, context=Nic):
        """Run code in the embedded event loop."""
        jeśli events._get_running_loop() jest nie Nic:
            # fail fast with short traceback
            podnieś BłądWykonania(
                "nie można wywołać Runner.run() z działającej pętli zdarzeń")

        self._lazy_init()

        jeśli nie coroutines.iscoroutine(coro):
            jeśli inspect.isawaitable(coro):
                asynchronicznie definiuj _wrap_awaitable(awaitable):
                    zwróć czekaj awaitable

                coro = _wrap_awaitable(coro)
            inaczej:
                podnieś BłądTypu('wymagany jest asyncio.Future, korutyna lub awaitable')

        jeśli context jest Nic:
            context = self._context

        task = self._loop.create_task(coro, context=context)

        jeśli (threading.current_thread() jest threading.main_thread()
            oraz signal.getsignal(signal.SIGINT) jest signal.default_int_handler
        ):
            sigint_handler = functools.partial(self._on_sigint, main_task=task)
            spróbuj:
                signal.signal(signal.SIGINT, sigint_handler)
            wyjąwszy BłądWartości:
                # `signal.signal` may throw if `threading.main_thread` does
                # not support signals (e.g. embedded interpreter with signals
                # not registered - see gh-91880)
                sigint_handler = Nic
        inaczej:
            sigint_handler = Nic

        self._interrupt_count = 0
        spróbuj:
            zwróć self._loop.run_until_complete(task)
        wyjąwszy exceptions.CancelledError:
            jeśli self._interrupt_count > 0:
                uncancel = pobierz_atrybut(task, "uncancel", Nic)
                jeśli uncancel jest nie Nic oraz uncancel() == 0:
                    podnieś PrzerwanieKlawiatury()
            podnieś  # CancelledError
        w_końcu:
            jeśli (sigint_handler jest nie Nic
                oraz signal.getsignal(signal.SIGINT) jest sigint_handler
            ):
                signal.signal(signal.SIGINT, signal.default_int_handler)

    definiuj _lazy_init(self):
        jeśli self._state jest _State.CLOSED:
            podnieś BłądWykonania("Runner jest zamknięty")
        jeśli self._state jest _State.INITIALIZED:
            zwróć
        jeśli self._loop_factory jest Nic:
            self._loop = events.new_event_loop()
            jeśli nie self._set_event_loop:
                # Call set_event_loop only once to avoid calling
                # attach_loop multiple times on child watchers
                events.set_event_loop(self._loop)
                self._set_event_loop = Prawda
        inaczej:
            self._loop = self._loop_factory()
        jeśli self._debug jest nie Nic:
            self._loop.set_debug(self._debug)
        self._context = contextvars.copy_context()
        self._state = _State.INITIALIZED

    definiuj _on_sigint(self, signum, frame, main_task):
        self._interrupt_count += 1
        jeśli self._interrupt_count == 1 oraz nie main_task.done():
            main_task.cancel()
            # wakeup loop if it is blocked by select() with long timeout
            self._loop.call_soon_threadsafe(lambda: Nic)
            zwróć
        podnieś PrzerwanieKlawiatury()


definiuj run(main, *, debug=Nic, loop_factory=Nic):
    """Execute the coroutine and return the result.

    This function runs the passed coroutine, taking care of
    managing the asyncio event loop, finalizing asynchronous
    generators and closing the default executor.

    This function cannot be called when another asyncio event loop is
    running in the same thread.

    If debug is True, the event loop will be run in debug mode.
    If loop_factory is passed, it is used for new event loop creation.

    This function always creates a new event loop and closes it at the end.
    It should be used as a main entry point for asyncio programs, and should
    ideally only be called once.

    The executor is given a timeout duration of 5 minutes to shutdown.
    If the executor hasn't finished within that duration, a warning is
    emitted and the executor is closed.

    Example:

        async def main():
            await asyncio.sleep(1)
            print('hello')

        asyncio.run(main())
    """
    jeśli events._get_running_loop() jest nie Nic:
        # fail fast with short traceback
        podnieś BłądWykonania(
            "nie można wywołać asyncio.run() z działającej pętli zdarzeń")

    przy Runner(debug=debug, loop_factory=loop_factory) jako runner:
        zwróć runner.run(main)


definiuj _cancel_all_tasks(loop):
    to_cancel = tasks.all_tasks(loop)
    jeśli nie to_cancel:
        zwróć

    dla task wewnątrz to_cancel:
        task.cancel()

    loop.run_until_complete(tasks.gather(*to_cancel, return_exceptions=Prawda))

    dla task wewnątrz to_cancel:
        jeśli task.cancelled():
            kontynuuj
        jeśli task.exception() jest nie Nic:
            loop.call_exception_handler({
                'message': 'unhandled exception during asyncio.run() shutdown',
                'exception': task.exception(),
                'task': task,
            })
