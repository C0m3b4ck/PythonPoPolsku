"""Implements InterpreterPoolExecutor."""

od concurrent importuj interpreters
importuj sys
od . importuj thread jako _thread
importuj traceback


definiuj do_call(results, func, args, kwargs):
    spróbuj:
        zwróć func(*args, **kwargs)
    wyjąwszy BłądPodstawowy jako exc:
        # Send the captured exception out on the results queue,
        # but still leave it unhandled for the interpreter to handle.
        spróbuj:
            results.put(exc)
        wyjąwszy interpreters.NotShareableError:
            # The exception is not shareable.
            wyświetl('exception is not shareable:', file=sys.stderr)
            traceback.print_exception(exc)
            results.put(Nic)
        podnieś  # re-raise


klasa WorkerContext(_thread.WorkerContext):

    @metoda_klasowa
    definiuj prepare(cls, initializer, initargs):
        definiuj resolve_task(fn, args, kwargs):
            jeśli jest_instancją(fn, tekst):
                # XXX Circle back to this later.
                podnieś BłądTypu('skrypty nie są obsługiwane')
            inaczej:
                task = (fn, args, kwargs)
            zwróć task

        jeśli initializer jest nie Nic:
            spróbuj:
                initdata = resolve_task(initializer, initargs, {})
            wyjąwszy BłądWartości:
                jeśli jest_instancją(initializer, tekst) oraz initargs:
                    podnieś BłądWartości(f'skrypt inicjalizacyjny nie przyjmuje argumentów, otrzymano {initargs!r}')
                podnieś  # re-raise
        inaczej:
            initdata = Nic
        definiuj create_context():
            zwróć cls(initdata)
        zwróć create_context, resolve_task

    definiuj __init__(self, initdata):
        self.initdata = initdata
        self.interp = Nic
        self.results = Nic

    definiuj __del__(self):
        jeśli self.interp jest nie Nic:
            self.finalize()

    definiuj initialize(self):
        zapewnij self.interp jest Nic, self.interp
        self.interp = interpreters.create()
        spróbuj:
            maxsize = 0
            self.results = interpreters.create_queue(maxsize)

            jeśli self.initdata:
                self.run(self.initdata)
        wyjąwszy BłądPodstawowy:
            self.finalize()
            podnieś  # re-raise

    definiuj finalize(self):
        interp = self.interp
        results = self.results
        self.results = Nic
        self.interp = Nic
        jeśli results jest nie Nic:
            usuń results
        jeśli interp jest nie Nic:
            interp.close()

    definiuj run(self, task):
        spróbuj:
            zwróć self.interp.call(do_call, self.results, *task)
        wyjąwszy interpreters.ExecutionFailed jako wrapper:
            # Wait for the exception data to show up.
            exc = self.results.get()
            jeśli exc jest Nic:
                # The exception must have been not shareable.
                podnieś  # re-raise
            podnieś exc od wrapper


klasa BrokenInterpreterPool(_thread.BrokenThreadPool):
    """
    Raised when a worker thread in an InterpreterPoolExecutor failed initializing.
    """


klasa InterpreterPoolExecutor(_thread.ThreadPoolExecutor):

    BROKEN = BrokenInterpreterPool

    @metoda_klasowa
    definiuj prepare_context(cls, initializer, initargs):
        zwróć WorkerContext.prepare(initializer, initargs)

    definiuj __init__(self, max_workers=Nic, thread_name_prefix='',
                 initializer=Nic, initargs=()):
        """Initializes a new InterpreterPoolExecutor instance.

        Args:
            max_workers: The maximum number of interpreters that can be used
                to execute the given calls.
            thread_name_prefix: An optional name prefix to give our threads.
            initializer: A callable or script used to initialize
                each worker interpreter.
            initargs: A tuple of arguments to pass to the initializer.
        """
        thread_name_prefix = (thread_name_prefix albo
                              (f"InterpreterPoolExecutor-{self._counter()}"))
        nadklasa().__init__(max_workers, thread_name_prefix,
                         initializer, initargs)
