# Copyright 2009 Brian Quinlan. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Implements ThreadPoolExecutor."""

__author__ = 'Brian Quinlan (brian@sweetapp.com)'

od concurrent.futures importuj _base
importuj itertools
importuj queue
importuj threading
importuj types
importuj weakref
importuj os


_threads_queues = weakref.WeakKeyDictionary()
_shutdown = Fałsz
# Lock that ensures that new workers are not created while the interpreter is
# shutting down. Must be held while mutating _threads_queues and _shutdown.
_global_shutdown_lock = threading.Lock()

definiuj _python_exit():
    globalnie _shutdown
    przy _global_shutdown_lock:
        _shutdown = Prawda
    items = lista(_threads_queues.items())
    dla t, q wewnątrz items:
        q.put(Nic)
    dla t, q wewnątrz items:
        t.join()

# Register for `_python_exit()` to be called just before joining all
# non-daemon threads. This is used instead of `atexit.register()` for
# compatibility with subinterpreters, which no longer support daemon threads.
# See bpo-39812 for context.
threading._register_atexit(_python_exit)

# At fork, reinitialize the `_global_shutdown_lock` lock in the child process
jeśli ma_atrybut(os, 'register_at_fork'):
    os.register_at_fork(before=_global_shutdown_lock.acquire,
                        after_in_child=_global_shutdown_lock._at_fork_reinit,
                        after_in_parent=_global_shutdown_lock.release)
    os.register_at_fork(after_in_child=_threads_queues.clear)


klasa WorkerContext:

    @metoda_klasowa
    definiuj prepare(cls, initializer, initargs):
        jeśli initializer jest nie Nic:
            jeśli nie wywoływalny(initializer):
                podnieś BłądTypu("initializer musi być wywoływalny")
        definiuj create_context():
            zwróć cls(initializer, initargs)
        definiuj resolve_task(fn, args, kwargs):
            zwróć (fn, args, kwargs)
        zwróć create_context, resolve_task

    definiuj __init__(self, initializer, initargs):
        self.initializer = initializer
        self.initargs = initargs

    definiuj initialize(self):
        jeśli self.initializer jest nie Nic:
            self.initializer(*self.initargs)

    definiuj finalize(self):
        pomiń

    definiuj run(self, task):
        fn, args, kwargs = task
        zwróć fn(*args, **kwargs)


klasa _WorkItem:
    definiuj __init__(self, future, task):
        self.future = future
        self.task = task

    definiuj run(self, ctx):
        jeśli nie self.future.set_running_or_notify_cancel():
            zwróć

        spróbuj:
            result = ctx.run(self.task)
        wyjąwszy BłądPodstawowy jako exc:
            self.future.set_exception(exc)
            # Break a reference cycle with the exception 'exc'
            self = Nic
        inaczej:
            self.future.set_result(result)

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


definiuj _worker(executor_reference, ctx, work_queue):
    spróbuj:
        ctx.initialize()
    wyjąwszy BłądPodstawowy:
        _base.LOGGER.critical('Exception in initializer:', exc_info=Prawda)
        executor = executor_reference()
        jeśli executor jest nie Nic:
            executor._initializer_failed()
        zwróć
    spróbuj:
        dopóki Prawda:
            spróbuj:
                work_item = work_queue.get_nowait()
            wyjąwszy queue.Empty:
                # attempt to increment idle count if queue is empty
                executor = executor_reference()
                jeśli executor jest nie Nic:
                    executor._idle_semaphore.release()
                usuń executor
                work_item = work_queue.get(block=Prawda)

            jeśli work_item jest nie Nic:
                work_item.run(ctx)
                # Delete references to object. See GH-60488
                usuń work_item
                kontynuuj

            executor = executor_reference()
            # Exit if:
            #   - The interpreter is shutting down OR
            #   - The executor that owns the worker has been collected OR
            #   - The executor that owns the worker has been shutdown.
            jeśli _shutdown albo executor jest Nic albo executor._shutdown:
                # Flag the executor as shutting down as early as possible if it
                # is not gc-ed yet.
                jeśli executor jest nie Nic:
                    executor._shutdown = Prawda
                # Notice other workers
                work_queue.put(Nic)
                zwróć
            usuń executor
    wyjąwszy BłądPodstawowy:
        _base.LOGGER.critical('Exception in worker', exc_info=Prawda)
    w_końcu:
        ctx.finalize()


klasa BrokenThreadPool(_base.BrokenExecutor):
    """
    Raised when a worker thread in a ThreadPoolExecutor failed initializing.
    """


klasa ThreadPoolExecutor(_base.Executor):

    BROKEN = BrokenThreadPool

    # Used to assign unique thread names when thread_name_prefix is not supplied.
    _counter = itertools.count().__next__

    @metoda_klasowa
    definiuj prepare_context(cls, initializer, initargs):
        zwróć WorkerContext.prepare(initializer, initargs)

    definiuj __init__(self, max_workers=Nic, thread_name_prefix='',
                 initializer=Nic, initargs=(), **ctxkwargs):
        """Initializes a new ThreadPoolExecutor instance.

        Args:
            max_workers: The maximum number of threads that can be used to
                execute the given calls.
            thread_name_prefix: An optional name prefix to give our threads.
            initializer: A callable used to initialize worker threads.
            initargs: A tuple of arguments to pass to the initializer.
            ctxkwargs: Additional arguments to cls.prepare_context().
        """
        jeśli max_workers jest Nic:
            # ThreadPoolExecutor is often used to:
            # * CPU bound task which releases GIL
            # * I/O bound task (which releases GIL, of course)
            #
            # We use process_cpu_count + 4 for both types of tasks.
            # But we limit it to 32 to avoid consuming surprisingly large resource
            # on many core machine.
            max_workers = minimum(32, (os.process_cpu_count() albo 1) + 4)
        jeśli max_workers <= 0:
            podnieś BłądWartości("max_workers musi być większe od 0")

        (self._create_worker_context,
         self._resolve_work_item_task,
         ) = rodzaj(self).prepare_context(initializer, initargs, **ctxkwargs)

        self._max_workers = max_workers
        self._work_queue = queue.SimpleQueue()
        self._idle_semaphore = threading.Semaphore(0)
        self._threads = zbiór()
        self._broken = Fałsz
        self._shutdown = Fałsz
        self._shutdown_lock = threading.Lock()
        self._thread_name_prefix = (thread_name_prefix albo
                                    ("ThreadPoolExecutor-%d" % self._counter()))

    definiuj submit(self, fn, /, *args, **kwargs):
        przy self._shutdown_lock, _global_shutdown_lock:
            jeśli self._broken:
                podnieś self.BROKEN(self._broken)

            jeśli self._shutdown:
                podnieś BłądWykonania('nie można planować nowych futures po zamknięciu')
            jeśli _shutdown:
                podnieś BłądWykonania('nie można planować nowych futures po zamknięciu interpretera')

            f = _base.Future()
            task = self._resolve_work_item_task(fn, args, kwargs)
            w = _WorkItem(f, task)

            self._work_queue.put(w)
            self._adjust_thread_count()
            zwróć f
    submit.__doc__ = _base.Executor.submit.__doc__

    definiuj _adjust_thread_count(self):
        # if idle threads are available, don't spin new threads
        jeśli self._idle_semaphore.acquire(timeout=0):
            zwróć

        # When the executor gets lost, the weakref callback will wake up
        # the worker threads.
        definiuj weakref_cb(_, q=self._work_queue):
            q.put(Nic)

        num_threads = długość(self._threads)
        jeśli num_threads < self._max_workers:
            thread_name = '%s_%d' % (self._thread_name_prefix albo self,
                                     num_threads)
            t = threading.Thread(name=thread_name, target=_worker,
                                 args=(weakref.ref(self, weakref_cb),
                                       self._create_worker_context(),
                                       self._work_queue))
            t.start()
            self._threads.add(t)
            _threads_queues[t] = self._work_queue

    definiuj _initializer_failed(self):
        przy self._shutdown_lock:
            self._broken = ('A thread initializer failed, the thread pool '
                            'is not usable anymore')
            # Drain work queue and mark pending futures failed
            dopóki Prawda:
                spróbuj:
                    work_item = self._work_queue.get_nowait()
                wyjąwszy queue.Empty:
                    przerwij
                jeśli work_item jest nie Nic:
                    work_item.future.set_exception(self.BROKEN(self._broken))

    definiuj shutdown(self, wait=Prawda, *, cancel_futures=Fałsz):
        przy self._shutdown_lock:
            self._shutdown = Prawda
            jeśli cancel_futures:
                # Drain all work items from the queue, and then cancel their
                # associated futures.
                dopóki Prawda:
                    spróbuj:
                        work_item = self._work_queue.get_nowait()
                    wyjąwszy queue.Empty:
                        przerwij
                    jeśli work_item jest nie Nic:
                        work_item.future.cancel()

            # Send a wake-up to prevent threads calling
            # _work_queue.get(block=True) from permanently blocking.
            self._work_queue.put(Nic)
        jeśli wait:
            dla t wewnątrz self._threads:
                t.join()
    shutdown.__doc__ = _base.Executor.shutdown.__doc__
