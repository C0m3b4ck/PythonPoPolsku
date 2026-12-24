#
# Module providing the `Pool` class for managing a process pool
#
# multiprocessing/pool.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = ['Pool', 'ThreadPool']

#
# Imports
#

importuj collections
importuj itertools
importuj os
importuj queue
importuj threading
importuj time
importuj traceback
importuj types
importuj warnings

# If threading is available then ThreadPool should be provided.  Therefore
# we avoid top-level imports which are liable to fail on some systems.
od . importuj util
od . importuj get_context, TimeoutError
od .connection importuj wait

#
# Constants representing the state of a pool
#

INIT = "INIT"
RUN = "RUN"
CLOSE = "CLOSE"
TERMINATE = "TERMINATE"

#
# Miscellaneous
#

job_counter = itertools.count()

definiuj mapstar(args):
    zwróć lista(przekształć(*args))

definiuj starmapstar(args):
    zwróć lista(itertools.starmap(args[0], args[1]))

#
# Hack to embed stringification of remote traceback in local traceback
#

klasa RemoteTraceback(Wyjątek):
    definiuj __init__(self, tb):
        self.tb = tb
    definiuj __str__(self):
        zwróć self.tb

klasa ExceptionWithTraceback:
    definiuj __init__(self, exc, tb):
        tb = traceback.format_exception(rodzaj(exc), exc, tb)
        tb = ''.join(tb)
        self.exc = exc
        self.tb = '\n"""\n%s"""' % tb
    definiuj __reduce__(self):
        zwróć rebuild_exc, (self.exc, self.tb)

definiuj rebuild_exc(exc, tb):
    exc.__cause__ = RemoteTraceback(tb)
    zwróć exc

#
# Code run by worker processes
#

klasa MaybeEncodingError(Wyjątek):
    """Wraps possible unpickleable errors, so they can be
    safely sent through the socket."""

    definiuj __init__(self, exc, value):
        self.exc = reprezentacja(exc)
        self.value = reprezentacja(value)
        nadklasa(MaybeEncodingError, self).__init__(self.exc, self.value)

    definiuj __str__(self):
        zwróć "Error sending result: '%s'. Reason: '%s'" % (self.value,
                                                             self.exc)

    definiuj __repr__(self):
        zwróć "<%s: %s>" % (self.__class__.__name__, self)


definiuj worker(inqueue, outqueue, initializer=Nic, initargs=(), maxtasks=Nic,
           wrap_exception=Fałsz):
    jeśli (maxtasks jest nie Nic) oraz nie (jest_instancją(maxtasks, liczba_całkowita)
                                       oraz maxtasks >= 1):
        podnieś BłądWarunku("Maxtasks {!r} jest nieprawidłowe".format(maxtasks))
    put = outqueue.put
    get = inqueue.get
    jeśli ma_atrybut(inqueue, '_writer'):
        inqueue._writer.close()
        outqueue._reader.close()

    jeśli initializer jest nie Nic:
        initializer(*initargs)

    completed = 0
    dopóki maxtasks jest Nic albo (maxtasks oraz completed < maxtasks):
        spróbuj:
            task = get()
        wyjąwszy (BłądKońcaPliku, BłądSystemuOperacyjnego):
            util.debug('worker got EOFError or OSError -- exiting')
            przerwij

        jeśli task jest Nic:
            util.debug('worker got sentinel -- exiting')
            przerwij

        job, i, func, args, kwds = task
        spróbuj:
            result = (Prawda, func(*args, **kwds))
        wyjąwszy Wyjątek jako e:
            jeśli wrap_exception oraz func jest nie _helper_reraises_exception:
                e = ExceptionWithTraceback(e, e.__traceback__)
            result = (Fałsz, e)
        spróbuj:
            put((job, i, result))
        wyjąwszy Wyjątek jako e:
            wrapped = MaybeEncodingError(e, result[1])
            util.debug("Possible encoding error while sending result: %s" % (
                wrapped))
            put((job, i, (Fałsz, wrapped)))

        task = job = result = func = args = kwds = Nic
        completed += 1
    util.debug('worker exiting after %d tasks' % completed)

definiuj _helper_reraises_exception(ex):
    'Pickle-able helper function for use by _guarded_task_generation.'
    podnieś ex

#
# Class representing a process pool
#

klasa _PoolCache(słownik):
    """
    Class that implements a cache for the Pool class that will notify
    the pool management threads every time the cache is emptied. The
    notification is done by the use of a queue that is provided when
    instantiating the cache.
    """
    definiuj __init__(self, /, *args, notifier=Nic, **kwds):
        self.notifier = notifier
        nadklasa().__init__(*args, **kwds)

    definiuj __delitem__(self, item):
        nadklasa().__delitem__(item)

        # Notify that the cache is empty. This is important because the
        # pool keeps maintaining workers until the cache gets drained. This
        # eliminates a race condition in which a task is finished after the
        # the pool's _handle_workers method has enter another iteration of the
        # loop. In this situation, the only event that can wake up the pool
        # is the cache to be emptied (no more tasks available).
        jeśli nie self:
            self.notifier.put(Nic)

klasa Pool(obiekt):
    '''
    Class which supports an async version of applying functions to arguments.
    '''
    _wrap_exception = Prawda

    @metoda_statyczna
    definiuj Process(ctx, *args, **kwds):
        zwróć ctx.Process(*args, **kwds)

    definiuj __init__(self, processes=Nic, initializer=Nic, initargs=(),
                 maxtasksperchild=Nic, context=Nic):
        # Attributes initialized early to make sure that they exist in
        # __del__() if __init__() raises an exception
        self._pool = []
        self._state = INIT

        self._ctx = context albo get_context()
        self._setup_queues()
        self._taskqueue = queue.SimpleQueue()
        # The _change_notifier queue exist to wake up self._handle_workers()
        # when the cache (self._cache) is empty or when there is a change in
        # the _state variable of the thread that runs _handle_workers.
        self._change_notifier = self._ctx.SimpleQueue()
        self._cache = _PoolCache(notifier=self._change_notifier)
        self._maxtasksperchild = maxtasksperchild
        self._initializer = initializer
        self._initargs = initargs

        jeśli processes jest Nic:
            processes = os.process_cpu_count() albo 1
        jeśli processes < 1:
            podnieś BłądWartości("liczba procesów musi wynosić co najmniej 1")
        jeśli maxtasksperchild jest nie Nic:
            jeśli nie jest_instancją(maxtasksperchild, liczba_całkowita) albo maxtasksperchild <= 0:
                podnieś BłądWartości("maxtasksperchild musi być dodatnią liczbą całkowitą lub None")

        jeśli initializer jest nie Nic oraz nie wywoływalny(initializer):
            podnieś BłądTypu('initializer musi być wywoływalny')

        self._processes = processes
        spróbuj:
            self._repopulate_pool()
        wyjąwszy Wyjątek:
            dla p wewnątrz self._pool:
                jeśli p.exitcode jest Nic:
                    p.terminate()
            dla p wewnątrz self._pool:
                p.join()
            podnieś

        sentinels = self._get_sentinels()

        self._worker_handler = threading.Thread(
            target=Pool._handle_workers,
            args=(self._cache, self._taskqueue, self._ctx, self.Process,
                  self._processes, self._pool, self._inqueue, self._outqueue,
                  self._initializer, self._initargs, self._maxtasksperchild,
                  self._wrap_exception, sentinels, self._change_notifier)
            )
        self._worker_handler.daemon = Prawda
        self._worker_handler._state = RUN
        self._worker_handler.start()


        self._task_handler = threading.Thread(
            target=Pool._handle_tasks,
            args=(self._taskqueue, self._quick_put, self._outqueue,
                  self._pool, self._cache)
            )
        self._task_handler.daemon = Prawda
        self._task_handler._state = RUN
        self._task_handler.start()

        self._result_handler = threading.Thread(
            target=Pool._handle_results,
            args=(self._outqueue, self._quick_get, self._cache)
            )
        self._result_handler.daemon = Prawda
        self._result_handler._state = RUN
        self._result_handler.start()

        self._terminate = util.Finalize(
            self, self._terminate_pool,
            args=(self._taskqueue, self._inqueue, self._outqueue, self._pool,
                  self._change_notifier, self._worker_handler, self._task_handler,
                  self._result_handler, self._cache),
            exitpriority=15
            )
        self._state = RUN

    # Copy globals as function locals to make sure that they are available
    # during Python shutdown when the Pool is destroyed.
    definiuj __del__(self, _warn=warnings.warn, RUN=RUN):
        jeśli self._state == RUN:
            _warn(f"unclosed running multiprocessing pool {self!r}",
                  OstrzeżenieZasobów, source=self)
            jeśli pobierz_atrybut(self, '_change_notifier', Nic) jest nie Nic:
                self._change_notifier.put(Nic)

    definiuj __repr__(self):
        cls = self.__class__
        zwróć (f'<{cls.__module__}.{cls.__qualname__} '
                f'state={self._state} '
                f'pool_size={długość(self._pool)}>')

    definiuj _get_sentinels(self):
        task_queue_sentinels = [self._outqueue._reader]
        self_notifier_sentinels = [self._change_notifier._reader]
        zwróć [*task_queue_sentinels, *self_notifier_sentinels]

    @metoda_statyczna
    definiuj _get_worker_sentinels(workers):
        zwróć [worker.sentinel dla worker wewnątrz
                workers jeśli ma_atrybut(worker, "sentinel")]

    @metoda_statyczna
    definiuj _join_exited_workers(pool):
        """Cleanup after any worker processes which have exited due to reaching
        their specified lifetime.  Returns True if any workers were cleaned up.
        """
        cleaned = Fałsz
        dla i wewnątrz odwróć(zakres(długość(pool))):
            worker = pool[i]
            jeśli worker.exitcode jest nie Nic:
                # worker exited
                util.debug('cleaning up worker %d' % i)
                worker.join()
                cleaned = Prawda
                usuń pool[i]
        zwróć cleaned

    definiuj _repopulate_pool(self):
        zwróć self._repopulate_pool_static(self._ctx, self.Process,
                                            self._processes,
                                            self._pool, self._inqueue,
                                            self._outqueue, self._initializer,
                                            self._initargs,
                                            self._maxtasksperchild,
                                            self._wrap_exception)

    @metoda_statyczna
    definiuj _repopulate_pool_static(ctx, Process, processes, pool, inqueue,
                                outqueue, initializer, initargs,
                                maxtasksperchild, wrap_exception):
        """Bring the number of pool processes up to the specified number,
        for use after reaping workers which have exited.
        """
        dla i wewnątrz zakres(processes - długość(pool)):
            w = Process(ctx, target=worker,
                        args=(inqueue, outqueue,
                              initializer,
                              initargs, maxtasksperchild,
                              wrap_exception))
            w.name = w.name.replace('Process', 'PoolWorker')
            w.daemon = Prawda
            w.start()
            pool.append(w)
            util.debug('added worker')

    @metoda_statyczna
    definiuj _maintain_pool(ctx, Process, processes, pool, inqueue, outqueue,
                       initializer, initargs, maxtasksperchild,
                       wrap_exception):
        """Clean up any exited workers and start replacements for them.
        """
        jeśli Pool._join_exited_workers(pool):
            Pool._repopulate_pool_static(ctx, Process, processes, pool,
                                         inqueue, outqueue, initializer,
                                         initargs, maxtasksperchild,
                                         wrap_exception)

    definiuj _setup_queues(self):
        self._inqueue = self._ctx.SimpleQueue()
        self._outqueue = self._ctx.SimpleQueue()
        self._quick_put = self._inqueue._writer.send
        self._quick_get = self._outqueue._reader.recv

    definiuj _check_running(self):
        jeśli self._state != RUN:
            podnieś BłądWartości("Pool nie działa")

    definiuj apply(self, func, args=(), kwds={}):
        '''
        Equivalent of `func(*args, **kwds)`.
        Pool must be running.
        '''
        zwróć self.apply_async(func, args, kwds).get()

    definiuj map(self, func, iterable, chunksize=Nic):
        '''
        Apply `func` to each element in `iterable`, collecting the results
        in a list that is returned.
        '''
        zwróć self._map_async(func, iterable, mapstar, chunksize).get()

    definiuj starmap(self, func, iterable, chunksize=Nic):
        '''
        Like `map()` method but the elements of the `iterable` are expected to
        be iterables as well and will be unpacked as arguments. Hence
        `func` and (a, b) becomes func(a, b).
        '''
        zwróć self._map_async(func, iterable, starmapstar, chunksize).get()

    definiuj starmap_async(self, func, iterable, chunksize=Nic, callback=Nic,
            error_callback=Nic):
        '''
        Asynchronous version of `starmap()` method.
        '''
        zwróć self._map_async(func, iterable, starmapstar, chunksize,
                               callback, error_callback)

    definiuj _guarded_task_generation(self, result_job, func, iterable):
        '''Provides a generator of tasks for imap and imap_unordered with
        appropriate handling for iterables which throw exceptions during
        iteration.'''
        spróbuj:
            i = -1
            dla i, x wewnątrz wylicz(iterable):
                wydaj (result_job, i, func, (x,), {})
        wyjąwszy Wyjątek jako e:
            wydaj (result_job, i+1, _helper_reraises_exception, (e,), {})

    definiuj imap(self, func, iterable, chunksize=1):
        '''
        Equivalent of `map()` -- can be MUCH slower than `Pool.map()`.
        '''
        self._check_running()
        jeśli chunksize == 1:
            result = IMapIterator(self)
            self._taskqueue.put(
                (
                    self._guarded_task_generation(result._job, func, iterable),
                    result._set_length
                ))
            zwróć result
        inaczej:
            jeśli chunksize < 1:
                podnieś BłądWartości(
                    "Chunksize musi być ≥1, a nie {0:n}".format(
                        chunksize))
            task_batches = Pool._get_tasks(func, iterable, chunksize)
            result = IMapIterator(self)
            self._taskqueue.put(
                (
                    self._guarded_task_generation(result._job,
                                                  mapstar,
                                                  task_batches),
                    result._set_length
                ))
            zwróć (item dla chunk wewnątrz result dla item wewnątrz chunk)

    definiuj imap_unordered(self, func, iterable, chunksize=1):
        '''
        Like `imap()` method but ordering of results is arbitrary.
        '''
        self._check_running()
        jeśli chunksize == 1:
            result = IMapUnorderedIterator(self)
            self._taskqueue.put(
                (
                    self._guarded_task_generation(result._job, func, iterable),
                    result._set_length
                ))
            zwróć result
        inaczej:
            jeśli chunksize < 1:
                podnieś BłądWartości(
                    "Chunksize musi być ≥1, a nie {0!r}".format(chunksize))
            task_batches = Pool._get_tasks(func, iterable, chunksize)
            result = IMapUnorderedIterator(self)
            self._taskqueue.put(
                (
                    self._guarded_task_generation(result._job,
                                                  mapstar,
                                                  task_batches),
                    result._set_length
                ))
            zwróć (item dla chunk wewnątrz result dla item wewnątrz chunk)

    definiuj apply_async(self, func, args=(), kwds={}, callback=Nic,
            error_callback=Nic):
        '''
        Asynchronous version of `apply()` method.
        '''
        self._check_running()
        result = ApplyResult(self, callback, error_callback)
        self._taskqueue.put(([(result._job, 0, func, args, kwds)], Nic))
        zwróć result

    definiuj map_async(self, func, iterable, chunksize=Nic, callback=Nic,
            error_callback=Nic):
        '''
        Asynchronous version of `map()` method.
        '''
        zwróć self._map_async(func, iterable, mapstar, chunksize, callback,
            error_callback)

    definiuj _map_async(self, func, iterable, mapper, chunksize=Nic, callback=Nic,
            error_callback=Nic):
        '''
        Helper function to implement map, starmap and their async counterparts.
        '''
        self._check_running()
        jeśli nie ma_atrybut(iterable, '__len__'):
            iterable = lista(iterable)

        jeśli chunksize jest Nic:
            chunksize, extra = dziel_i_reszta(długość(iterable), długość(self._pool) * 4)
            jeśli extra:
                chunksize += 1
        jeśli długość(iterable) == 0:
            chunksize = 0

        task_batches = Pool._get_tasks(func, iterable, chunksize)
        result = MapResult(self, chunksize, długość(iterable), callback,
                           error_callback=error_callback)
        self._taskqueue.put(
            (
                self._guarded_task_generation(result._job,
                                              mapper,
                                              task_batches),
                Nic
            )
        )
        zwróć result

    @metoda_statyczna
    definiuj _wait_for_updates(sentinels, change_notifier, timeout=Nic):
        wait(sentinels, timeout=timeout)
        dopóki nie change_notifier.empty():
            change_notifier.get()

    @metoda_klasowa
    definiuj _handle_workers(cls, cache, taskqueue, ctx, Process, processes,
                        pool, inqueue, outqueue, initializer, initargs,
                        maxtasksperchild, wrap_exception, sentinels,
                        change_notifier):
        thread = threading.current_thread()

        # Keep maintaining workers until the cache gets drained, unless the pool
        # is terminated.
        dopóki thread._state == RUN albo (cache oraz thread._state != TERMINATE):
            cls._maintain_pool(ctx, Process, processes, pool, inqueue,
                               outqueue, initializer, initargs,
                               maxtasksperchild, wrap_exception)

            current_sentinels = [*cls._get_worker_sentinels(pool), *sentinels]

            cls._wait_for_updates(current_sentinels, change_notifier)
        # send sentinel to stop workers
        taskqueue.put(Nic)
        util.debug('worker handler exiting')

    @metoda_statyczna
    definiuj _handle_tasks(taskqueue, put, outqueue, pool, cache):
        thread = threading.current_thread()

        dla taskseq, set_length wewnątrz iterator(taskqueue.get, Nic):
            task = Nic
            spróbuj:
                # iterating taskseq cannot fail
                dla task wewnątrz taskseq:
                    jeśli thread._state != RUN:
                        util.debug('task handler found thread._state != RUN')
                        przerwij
                    spróbuj:
                        put(task)
                    wyjąwszy Wyjątek jako e:
                        job, idx = task[:2]
                        spróbuj:
                            cache[job]._set(idx, (Fałsz, e))
                        wyjąwszy BłądKlucza:
                            pomiń
                inaczej:
                    jeśli set_length:
                        util.debug('doing set_length()')
                        idx = task[1] jeśli task inaczej -1
                        set_length(idx + 1)
                    kontynuuj
                przerwij
            w_końcu:
                task = taskseq = job = Nic
        inaczej:
            util.debug('task handler got sentinel')

        spróbuj:
            # tell result handler to finish when cache is empty
            util.debug('task handler sending sentinel to result handler')
            outqueue.put(Nic)

            # tell workers there is no more work
            util.debug('task handler sending sentinel to workers')
            dla p wewnątrz pool:
                put(Nic)
        wyjąwszy BłądSystemuOperacyjnego:
            util.debug('task handler got OSError when sending sentinels')

        util.debug('task handler exiting')

    @metoda_statyczna
    definiuj _handle_results(outqueue, get, cache):
        thread = threading.current_thread()

        dopóki 1:
            spróbuj:
                task = get()
            wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku):
                util.debug('result handler got EOFError/OSError -- exiting')
                zwróć

            jeśli thread._state != RUN:
                zapewnij thread._state == TERMINATE, "Thread not in TERMINATE"
                util.debug('result handler found thread._state=TERMINATE')
                przerwij

            jeśli task jest Nic:
                util.debug('result handler got sentinel')
                przerwij

            job, i, obj = task
            spróbuj:
                cache[job]._set(i, obj)
            wyjąwszy BłądKlucza:
                pomiń
            task = job = obj = Nic

        dopóki cache oraz thread._state != TERMINATE:
            spróbuj:
                task = get()
            wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku):
                util.debug('result handler got EOFError/OSError -- exiting')
                zwróć

            jeśli task jest Nic:
                util.debug('result handler ignoring extra sentinel')
                kontynuuj
            job, i, obj = task
            spróbuj:
                cache[job]._set(i, obj)
            wyjąwszy BłądKlucza:
                pomiń
            task = job = obj = Nic

        jeśli ma_atrybut(outqueue, '_reader'):
            util.debug('ensuring that outqueue is not full')
            # If we don't make room available in outqueue then
            # attempts to add the sentinel (None) to outqueue may
            # block.  There is guaranteed to be no more than 2 sentinels.
            spróbuj:
                dla i wewnątrz zakres(10):
                    jeśli nie outqueue._reader.poll():
                        przerwij
                    get()
            wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku):
                pomiń

        util.debug('result handler exiting: len(cache)=%s, thread._state=%s',
              długość(cache), thread._state)

    @metoda_statyczna
    definiuj _get_tasks(func, it, size):
        it = iterator(it)
        dopóki 1:
            x = krotka(itertools.islice(it, size))
            jeśli nie x:
                zwróć
            wydaj (func, x)

    definiuj __reduce__(self):
        podnieś BłądNiezaimplementowania(
              'obiekty pool nie mogą być przekazywane między procesami ani picklowane'
              )

    definiuj close(self):
        util.debug('closing pool')
        jeśli self._state == RUN:
            self._state = CLOSE
            self._worker_handler._state = CLOSE
            self._change_notifier.put(Nic)

    definiuj terminate(self):
        util.debug('terminating pool')
        self._state = TERMINATE
        self._terminate()

    definiuj join(self):
        util.debug('joining pool')
        jeśli self._state == RUN:
            podnieś BłądWartości("Pool nadal działa")
        albo_jeśli self._state nie wewnątrz (CLOSE, TERMINATE):
            podnieś BłądWartości("nieznany stan")
        self._worker_handler.join()
        self._task_handler.join()
        self._result_handler.join()
        dla p wewnątrz self._pool:
            p.join()

    @metoda_statyczna
    definiuj _help_stuff_finish(inqueue, task_handler, size):
        # task_handler may be blocked trying to put items on inqueue
        util.debug('removing tasks from inqueue until task handler finished')
        inqueue._rlock.acquire()
        dopóki task_handler.is_alive() oraz inqueue._reader.poll():
            inqueue._reader.recv()
            time.sleep(0)

    @metoda_klasowa
    definiuj _terminate_pool(cls, taskqueue, inqueue, outqueue, pool, change_notifier,
                        worker_handler, task_handler, result_handler, cache):
        # this is guaranteed to only be called once
        util.debug('finalizing pool')

        # Notify that the worker_handler state has been changed so the
        # _handle_workers loop can be unblocked (and exited) in order to
        # send the finalization sentinel all the workers.
        worker_handler._state = TERMINATE
        change_notifier.put(Nic)

        task_handler._state = TERMINATE

        util.debug('helping task handler/workers to finish')
        cls._help_stuff_finish(inqueue, task_handler, długość(pool))

        jeśli (nie result_handler.is_alive()) oraz (długość(cache) != 0):
            podnieś BłądWarunku(
                "nie można mieć pamięci podręcznej z nieaktywnym result_handler")

        result_handler._state = TERMINATE
        change_notifier.put(Nic)
        outqueue.put(Nic)                  # sentinel

        # We must wait for the worker handler to exit before terminating
        # workers because we don't want workers to be restarted behind our back.
        util.debug('joining worker handler')
        jeśli threading.current_thread() jest nie worker_handler:
            worker_handler.join()

        # Terminate workers which haven't already finished.
        jeśli pool oraz ma_atrybut(pool[0], 'terminate'):
            util.debug('terminating workers')
            dla p wewnątrz pool:
                jeśli p.exitcode jest Nic:
                    p.terminate()

        util.debug('joining task handler')
        jeśli threading.current_thread() jest nie task_handler:
            task_handler.join()

        util.debug('joining result handler')
        jeśli threading.current_thread() jest nie result_handler:
            result_handler.join()

        jeśli pool oraz ma_atrybut(pool[0], 'terminate'):
            util.debug('joining pool workers')
            dla p wewnątrz pool:
                jeśli p.is_alive():
                    # worker has not yet exited
                    util.debug('cleaning up worker %d' % p.pid)
                    p.join()

    definiuj __enter__(self):
        self._check_running()
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        self.terminate()

#
# Class whose instances are returned by `Pool.apply_async()`
#

klasa ApplyResult(obiekt):

    definiuj __init__(self, pool, callback, error_callback):
        self._pool = pool
        self._event = threading.Event()
        self._job = następny(job_counter)
        self._cache = pool._cache
        self._callback = callback
        self._error_callback = error_callback
        self._cache[self._job] = self

    definiuj ready(self):
        zwróć self._event.is_set()

    definiuj successful(self):
        jeśli nie self.ready():
            podnieś BłądWartości("{0!r} nie jest gotowe".format(self))
        zwróć self._success

    definiuj wait(self, timeout=Nic):
        self._event.wait(timeout)

    definiuj get(self, timeout=Nic):
        self.wait(timeout)
        jeśli nie self.ready():
            podnieś TimeoutError
        jeśli self._success:
            zwróć self._value
        inaczej:
            podnieś self._value

    definiuj _set(self, i, obj):
        self._success, self._value = obj
        jeśli self._callback oraz self._success:
            self._callback(self._value)
        jeśli self._error_callback oraz nie self._success:
            self._error_callback(self._value)
        self._event.set()
        usuń self._cache[self._job]
        self._pool = Nic

    __class_getitem__ = metoda_klasowa(types.GenericAlias)

AsyncResult = ApplyResult       # create alias -- see #17805

#
# Class whose instances are returned by `Pool.map_async()`
#

klasa MapResult(ApplyResult):

    definiuj __init__(self, pool, chunksize, length, callback, error_callback):
        ApplyResult.__init__(self, pool, callback,
                             error_callback=error_callback)
        self._success = Prawda
        self._value = [Nic] * length
        self._chunksize = chunksize
        jeśli chunksize <= 0:
            self._number_left = 0
            self._event.set()
            usuń self._cache[self._job]
        inaczej:
            self._number_left = length//chunksize + logiczna(length % chunksize)

    definiuj _set(self, i, success_result):
        self._number_left -= 1
        success, result = success_result
        jeśli success oraz self._success:
            self._value[i*self._chunksize:(i+1)*self._chunksize] = result
            jeśli self._number_left == 0:
                jeśli self._callback:
                    self._callback(self._value)
                usuń self._cache[self._job]
                self._event.set()
                self._pool = Nic
        inaczej:
            jeśli nie success oraz self._success:
                # only store first exception
                self._success = Fałsz
                self._value = result
            jeśli self._number_left == 0:
                # only consider the result ready once all jobs are done
                jeśli self._error_callback:
                    self._error_callback(self._value)
                usuń self._cache[self._job]
                self._event.set()
                self._pool = Nic

#
# Class whose instances are returned by `Pool.imap()`
#

klasa IMapIterator(obiekt):

    definiuj __init__(self, pool):
        self._pool = pool
        self._cond = threading.Condition(threading.Lock())
        self._job = następny(job_counter)
        self._cache = pool._cache
        self._items = collections.deque()
        self._index = 0
        self._length = Nic
        self._unsorted = {}
        self._cache[self._job] = self

    definiuj __iter__(self):
        zwróć self

    definiuj next(self, timeout=Nic):
        przy self._cond:
            spróbuj:
                item = self._items.popleft()
            wyjąwszy BłądIndeksu:
                jeśli self._index == self._length:
                    self._pool = Nic
                    podnieś ZatrzymanieIteracji od Nic
                self._cond.wait(timeout)
                spróbuj:
                    item = self._items.popleft()
                wyjąwszy BłądIndeksu:
                    jeśli self._index == self._length:
                        self._pool = Nic
                        podnieś ZatrzymanieIteracji od Nic
                    podnieś TimeoutError od Nic

        success, value = item
        jeśli success:
            zwróć value
        podnieś value

    __next__ = next                    # XXX

    definiuj _set(self, i, obj):
        przy self._cond:
            jeśli self._index == i:
                self._items.append(obj)
                self._index += 1
                dopóki self._index wewnątrz self._unsorted:
                    obj = self._unsorted.pop(self._index)
                    self._items.append(obj)
                    self._index += 1
                self._cond.notify()
            inaczej:
                self._unsorted[i] = obj

            jeśli self._index == self._length:
                usuń self._cache[self._job]
                self._pool = Nic

    definiuj _set_length(self, length):
        przy self._cond:
            self._length = length
            jeśli self._index == self._length:
                self._cond.notify()
                usuń self._cache[self._job]
                self._pool = Nic

#
# Class whose instances are returned by `Pool.imap_unordered()`
#

klasa IMapUnorderedIterator(IMapIterator):

    definiuj _set(self, i, obj):
        przy self._cond:
            self._items.append(obj)
            self._index += 1
            self._cond.notify()
            jeśli self._index == self._length:
                usuń self._cache[self._job]
                self._pool = Nic

#
#
#

klasa ThreadPool(Pool):
    _wrap_exception = Fałsz

    @metoda_statyczna
    definiuj Process(ctx, *args, **kwds):
        od .dummy importuj Process
        zwróć Process(*args, **kwds)

    definiuj __init__(self, processes=Nic, initializer=Nic, initargs=()):
        Pool.__init__(self, processes, initializer, initargs)

    definiuj _setup_queues(self):
        self._inqueue = queue.SimpleQueue()
        self._outqueue = queue.SimpleQueue()
        self._quick_put = self._inqueue.put
        self._quick_get = self._outqueue.get

    definiuj _get_sentinels(self):
        zwróć [self._change_notifier._reader]

    @metoda_statyczna
    definiuj _get_worker_sentinels(workers):
        zwróć []

    @metoda_statyczna
    definiuj _help_stuff_finish(inqueue, task_handler, size):
        # drain inqueue, and put sentinels at its head to make workers finish
        spróbuj:
            dopóki Prawda:
                inqueue.get(block=Fałsz)
        wyjąwszy queue.Empty:
            pomiń
        dla i wewnątrz zakres(size):
            inqueue.put(Nic)

    definiuj _wait_for_updates(self, sentinels, change_notifier, timeout):
        time.sleep(timeout)
