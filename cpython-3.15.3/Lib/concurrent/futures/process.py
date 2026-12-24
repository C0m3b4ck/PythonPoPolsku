# Copyright 2009 Brian Quinlan. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Implements ProcessPoolExecutor.

The following diagram and text describe the data-flow through the system:

|======================= In-process =====================|== Out-of-process ==|

+----------+     +----------+       +--------+     +-----------+    +---------+
|          |  => | Work Ids |       |        |     | Call Q    |    | Process |
|          |     +----------+       |        |     +-----------+    |  Pool   |
|          |     | ...      |       |        |     | ...       |    +---------+
|          |     | 6        |    => |        |  => | 5, call() | => |         |
|          |     | 7        |       |        |     | ...       |    |         |
| Process  |     | ...      |       | Local  |     +-----------+    | Process |
|  Pool    |     +----------+       | Worker |                      |  #1..n  |
| Executor |                        | Thread |                      |         |
|          |     +----------- +     |        |     +-----------+    |         |
|          | <=> | Work Items | <=> |        | <=  | Result Q  | <= |         |
|          |     +------------+     |        |     +-----------+    |         |
|          |     | 6: call()  |     |        |     | ...       |    |         |
|          |     |    future  |     |        |     | 4, result |    |         |
|          |     | ...        |     |        |     | 3, except |    |         |
+----------+     +------------+     +--------+     +-----------+    +---------+

Executor.submit() called:
- creates a uniquely numbered _WorkItem and adds it to the "Work Items" dict
- adds the id of the _WorkItem to the "Work Ids" queue

Local worker thread:
- reads work ids from the "Work Ids" queue and looks up the corresponding
  WorkItem from the "Work Items" dict: if the work item has been cancelled then
  it is simply removed from the dict, otherwise it is repackaged as a
  _CallItem and put in the "Call Q". New _CallItems are put in the "Call Q"
  until "Call Q" is full. NOTE: the size of the "Call Q" is kept small because
  calls placed in the "Call Q" can no longer be cancelled with Future.cancel().
- reads _ResultItems from "Result Q", updates the future stored in the
  "Work Items" dict and deletes the dict entry

Process #1..n:
- reads _CallItems from "Call Q", executes the calls, and puts the resulting
  _ResultItems in "Result Q"
"""

__author__ = 'Brian Quinlan (brian@sweetapp.com)'

importuj os
od concurrent.futures importuj _base
importuj queue
importuj multiprocessing jako mp
# This import is required to load the multiprocessing.connection submodule
# so that it can be accessed later as `mp.connection`
importuj multiprocessing.connection
od multiprocessing.queues importuj Queue
importuj threading
importuj weakref
od functools importuj partial
importuj itertools
importuj sys
od traceback importuj format_exception


_threads_wakeups = weakref.WeakKeyDictionary()
_global_shutdown = Fałsz


klasa _ThreadWakeup:
    definiuj __init__(self):
        self._closed = Fałsz
        self._lock = threading.Lock()
        self._reader, self._writer = mp.Pipe(duplex=Fałsz)

    definiuj close(self):
        # Please note that we do not take the self._lock when
        # calling clear() (to avoid deadlocking) so this method can
        # only be called safely from the same thread as all calls to
        # clear() even if you hold the lock. Otherwise we
        # might try to read from the closed pipe.
        przy self._lock:
            jeśli nie self._closed:
                self._closed = Prawda
                self._writer.close()
                self._reader.close()

    definiuj wakeup(self):
        przy self._lock:
            jeśli nie self._closed:
                self._writer.send_bytes(b"")

    definiuj clear(self):
        jeśli self._closed:
            podnieś BłądWykonania('operacja na zamkniętym _ThreadWakeup')
        dopóki self._reader.poll():
            self._reader.recv_bytes()


definiuj _python_exit():
    globalnie _global_shutdown
    _global_shutdown = Prawda
    items = lista(_threads_wakeups.items())
    dla _, thread_wakeup wewnątrz items:
        # call not protected by ProcessPoolExecutor._shutdown_lock
        thread_wakeup.wakeup()
    dla t, _ wewnątrz items:
        t.join()

# Register for `_python_exit()` to be called just before joining all
# non-daemon threads. This is used instead of `atexit.register()` for
# compatibility with subinterpreters, which no longer support daemon threads.
# See bpo-39812 for context.
threading._register_atexit(_python_exit)

# Controls how many more calls than processes will be queued in the call queue.
# A smaller number will mean that processes spend more time idle waiting for
# work while a larger number will make Future.cancel() succeed less frequently
# (Futures in the call queue cannot be cancelled).
EXTRA_QUEUED_CALLS = 1


# On Windows, WaitForMultipleObjects is used to wait for processes to finish.
# It can wait on, at most, 64 objects. There is an overhead of three objects:
# - the result queue reader
# - the thread wakeup reader
# - the SIGINT handler
_MAX_WINDOWS_WORKERS = 64 - 3

# Hack to embed stringification of remote traceback in local traceback

klasa _RemoteTraceback(Wyjątek):
    definiuj __init__(self, tb):
        self.tb = tb
    definiuj __str__(self):
        zwróć self.tb

klasa _ExceptionWithTraceback:
    definiuj __init__(self, exc, tb):
        tb = ''.join(format_exception(rodzaj(exc), exc, tb))
        self.exc = exc
        # Traceback object needs to be garbage-collected as its frames
        # contain references to all the objects in the exception scope
        self.exc.__traceback__ = Nic
        self.tb = '\n"""\n%s"""' % tb
    definiuj __reduce__(self):
        zwróć _rebuild_exc, (self.exc, self.tb)

definiuj _rebuild_exc(exc, tb):
    exc.__cause__ = _RemoteTraceback(tb)
    zwróć exc

klasa _WorkItem(obiekt):
    definiuj __init__(self, future, fn, args, kwargs):
        self.future = future
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

klasa _ResultItem(obiekt):
    definiuj __init__(self, work_id, exception=Nic, result=Nic, exit_pid=Nic):
        self.work_id = work_id
        self.exception = exception
        self.result = result
        self.exit_pid = exit_pid

klasa _CallItem(obiekt):
    definiuj __init__(self, work_id, fn, args, kwargs):
        self.work_id = work_id
        self.fn = fn
        self.args = args
        self.kwargs = kwargs


klasa _SafeQueue(Queue):
    """Safe Queue set exception to the future object linked to a job"""
    definiuj __init__(self, max_size=0, *, ctx, pending_work_items, thread_wakeup):
        self.pending_work_items = pending_work_items
        self.thread_wakeup = thread_wakeup
        nadklasa().__init__(max_size, ctx=ctx)

    definiuj _on_queue_feeder_error(self, e, obj):
        jeśli jest_instancją(obj, _CallItem):
            tb = format_exception(rodzaj(e), e, e.__traceback__)
            e.__cause__ = _RemoteTraceback('\n"""\n{}"""'.format(''.join(tb)))
            work_item = self.pending_work_items.pop(obj.work_id, Nic)
            self.thread_wakeup.wakeup()
            # work_item can be None if another process terminated. In this
            # case, the executor_manager_thread fails all work_items
            # with BrokenProcessPool
            jeśli work_item jest nie Nic:
                work_item.future.set_exception(e)
        inaczej:
            nadklasa()._on_queue_feeder_error(e, obj)


definiuj _process_chunk(fn, chunk):
    """ Processes a chunk of an iterable passed to map.

    Runs the function passed to map() on a chunk of the
    iterable passed to map.

    This function is run in a separate process.

    """
    zwróć [fn(*args) dla args wewnątrz chunk]


definiuj _sendback_result(result_queue, work_id, result=Nic, exception=Nic,
                     exit_pid=Nic):
    """Safely send back the given result or exception"""
    spróbuj:
        result_queue.put(_ResultItem(work_id, result=result,
                                     exception=exception, exit_pid=exit_pid))
    wyjąwszy BłądPodstawowy jako e:
        exc = _ExceptionWithTraceback(e, e.__traceback__)
        result_queue.put(_ResultItem(work_id, exception=exc,
                                     exit_pid=exit_pid))


definiuj _process_worker(call_queue, result_queue, initializer, initargs, max_tasks=Nic):
    """Evaluates calls from call_queue and places the results in result_queue.

    This worker is run in a separate process.

    Args:
        call_queue: A ctx.Queue of _CallItems that will be read and
            evaluated by the worker.
        result_queue: A ctx.Queue of _ResultItems that will written
            to by the worker.
        initializer: A callable initializer, or None
        initargs: A tuple of args for the initializer
    """
    jeśli initializer jest nie Nic:
        spróbuj:
            initializer(*initargs)
        wyjąwszy BłądPodstawowy:
            _base.LOGGER.critical('Exception in initializer:', exc_info=Prawda)
            # The parent will notice that the process stopped and
            # mark the pool broken
            zwróć
    num_tasks = 0
    exit_pid = Nic
    dopóki Prawda:
        call_item = call_queue.get(block=Prawda)
        jeśli call_item jest Nic:
            # Wake up queue management thread
            result_queue.put(os.getpid())
            zwróć

        jeśli max_tasks jest nie Nic:
            num_tasks += 1
            jeśli num_tasks >= max_tasks:
                exit_pid = os.getpid()

        spróbuj:
            r = call_item.fn(*call_item.args, **call_item.kwargs)
        wyjąwszy BłądPodstawowy jako e:
            exc = _ExceptionWithTraceback(e, e.__traceback__)
            _sendback_result(result_queue, call_item.work_id, exception=exc,
                             exit_pid=exit_pid)
        inaczej:
            _sendback_result(result_queue, call_item.work_id, result=r,
                             exit_pid=exit_pid)
            usuń r

        # Liberate the resource as soon as possible, to avoid holding onto
        # open files or shared memory that is not needed anymore
        usuń call_item

        jeśli exit_pid jest nie Nic:
            zwróć


definiuj _spawn_worker(mp_context, call_queue, result_queue, initializer,
                  initargs, max_tasks_per_child, processes):
    """Start one worker process and record it in *processes* by pid."""
    p = mp_context.Process(
        target=_process_worker,
        args=(call_queue,
              result_queue,
              initializer,
              initargs,
              max_tasks_per_child))
    p.start()
    processes[p.pid] = p


klasa _ExecutorManagerThread(threading.Thread):
    """Manages the communication between this process and the worker processes.

    The manager is run in a local thread.

    Args:
        executor: A reference to the ProcessPoolExecutor that owns
            this thread. A weakref will be own by the manager as well as
            references to internal objects used to introspect the state of
            the executor.
    """

    definiuj __init__(self, executor):
        # Store references to necessary internals of the executor.

        # A _ThreadWakeup to allow waking up the queue_manager_thread from the
        # main Thread and avoid deadlocks caused by permanently locked queues.
        self.thread_wakeup = executor._executor_manager_thread_wakeup
        self.shutdown_lock = executor._shutdown_lock

        # A weakref.ref to the ProcessPoolExecutor that owns this thread. Used
        # to determine if the ProcessPoolExecutor has been garbage collected
        # and that the manager can exit.
        # When the executor gets garbage collected, the weakref callback
        # will wake up the queue management thread so that it can terminate
        # if there is no pending work item.
        definiuj weakref_cb(_,
                       thread_wakeup=self.thread_wakeup,
                       mp_util_debug=mp.util.debug):
            mp_util_debug('Executor collected: triggering callback for'
                          ' QueueManager wakeup')
            thread_wakeup.wakeup()

        self.executor_reference = weakref.ref(executor, weakref_cb)

        # A list of the ctx.Process instances used as workers.
        self.processes = executor._processes

        # A ctx.Queue that will be filled with _CallItems derived from
        # _WorkItems for processing by the process workers.
        self.call_queue = executor._call_queue

        # A ctx.SimpleQueue of _ResultItems generated by the process workers.
        self.result_queue = executor._result_queue

        # A queue.Queue of work ids e.g. Queue([5, 6, ...]).
        self.work_ids_queue = executor._work_ids

        # Maximum number of tasks a worker process can execute before
        # exiting safely
        self.max_tasks_per_child = executor._max_tasks_per_child

        # gh-119592: Needed to size worker replacement, and immutable, so
        # keep a copy rather than reading it back through the executor
        # weakref.  The rest of the spawn configuration is deliberately NOT
        # copied here: holding user-provided objects (initializer,
        # initargs, mp_context) in this always-reachable running thread
        # could keep the executor itself reachable through them, breaking
        # garbage-collection-triggered shutdown.
        self.max_workers = executor._max_workers

        # A dict mapping work ids to _WorkItems e.g.
        #     {5: <_WorkItem...>, 6: <_WorkItem...>, ...}
        self.pending_work_items = executor._pending_work_items

        nadklasa().__init__()

    definiuj run(self):
        # Main loop for the executor manager thread.

        dopóki Prawda:
            # gh-109047: During Python finalization, self.call_queue.put()
            # creation of a thread can fail with RuntimeError.
            spróbuj:
                self.add_call_item_to_queue()
            wyjąwszy BłądPodstawowy jako exc:
                cause = format_exception(exc)
                self.terminate_broken(cause)
                zwróć

            result_item, is_broken, cause = self.wait_result_broken_or_wakeup()

            jeśli is_broken:
                self.terminate_broken(cause)
                zwróć
            jeśli result_item jest nie Nic:
                self.process_result_item(result_item)

                process_exited = result_item.exit_pid jest nie Nic
                jeśli process_exited:
                    p = self.processes.pop(result_item.exit_pid)
                    p.join()

                # Delete reference to result_item to avoid keeping references
                # while waiting on new results.
                usuń result_item

                jeśli process_exited:
                    przy self.shutdown_lock:
                        broken = self._replace_dead_worker()
                    jeśli broken jest nie Nic:
                        self.terminate_broken(*broken)
                        zwróć
                albo_jeśli executor := self.executor_reference():
                    executor._idle_worker_semaphore.release()
                    usuń executor

            jeśli self.is_shutting_down():
                self.flag_executor_shutting_down()

                # When only canceled futures remain in pending_work_items, our
                # next call to wait_result_broken_or_wakeup would hang forever.
                # This makes sure we have some running futures or none at all.
                self.add_call_item_to_queue()

                # Since no new work items can be added, it is safe to shutdown
                # this thread if there are no pending work items.
                jeśli nie self.pending_work_items:
                    self.join_executor_internals()
                    zwróć

    definiuj _replace_dead_worker(self):
        """Spawn a replacement for a worker that exited at its
        max_tasks_per_child limit.  Called under self.shutdown_lock.

        Returns None while the pool can still make progress, otherwise a
        (cause, message) tuple describing why the remaining work items can
        never run, so that run() can fail their futures.
        """
        zapewnij self.shutdown_lock.locked()
        cause = Nic
        message = Nic
        executor = self.executor_reference()
        jeśli executor jest Nic:
            # gh-152967: The executor was garbage collected; nothing can
            # spawn a replacement worker for it anymore.
            message = ("The ProcessPoolExecutor was garbage collected with "
                       "work pending after its last worker process exited "
                       "upon reaching max_tasks_per_child; the pending work "
                       "can never be run.")
        albo_jeśli executor._force_shutting_down:
            # terminate_workers()/kill_workers() is tearing the pool down;
            # a replacement worker would escape the kill and run work
            # items that were enqueued before it.
            message = ("A worker process exited while the pool was being "
                       "forcefully shut down; work that was still enqueued "
                       "will not be run.")
        albo_jeśli self.pending_work_items albo nie self.is_shutting_down():
            # gh-115634: Do not consult the executor's
            # _idle_worker_semaphore here: it counts task completions, not
            # idle workers, so it can hold a stale token released by the
            # now-dead worker.  Trusting such a token would leave the pool
            # a worker short, deadlocking once all workers reach their
            # task limit.  Spawning from this (manager) thread is safe
            # despite gh-90622 because max_tasks_per_child is rejected for
            # the "fork" start method.
            jeśli długość(self.processes) < self.max_workers:
                # gh-119592: Spawn using state owned by this thread and
                # configuration read through the live weakref (which
                # shutdown() never clears), not the executor state that
                # shutdown(wait=False) clears concurrently.
                spróbuj:
                    _spawn_worker(executor._mp_context, self.call_queue,
                                  self.result_queue, executor._initializer,
                                  executor._initargs,
                                  self.max_tasks_per_child, self.processes)
                wyjąwszy Wyjątek jako exc:
                    # While other workers remain the pool has merely lost
                    # capacity and they keep draining the queue; with none
                    # left the failure is reported below.
                    cause = format_exception(exc)
                    message = ("A replacement worker process could not be "
                               "started, leaving the pool without workers "
                               "to run the remaining work.")
        usuń executor

        jeśli nie self.processes oraz (self.pending_work_items
                                   albo cause jest nie Nic):
            # No worker processes remain and no replacement can be
            # spawned: any remaining work items can never run.  A spawn
            # failure breaks the pool even with nothing pending; leaving
            # a zero-worker pool alive would hang a later submit() on a
            # stale _idle_worker_semaphore token instead of raising.
            zwróć (cause, message)
        zwróć Nic

    definiuj add_call_item_to_queue(self):
        # Fills call_queue with _WorkItems from pending_work_items.
        # This function never blocks.
        dopóki Prawda:
            jeśli self.call_queue.full():
                zwróć
            spróbuj:
                work_id = self.work_ids_queue.get(block=Fałsz)
            wyjąwszy queue.Empty:
                zwróć
            inaczej:
                work_item = self.pending_work_items[work_id]

                jeśli work_item.future.set_running_or_notify_cancel():
                    self.call_queue.put(_CallItem(work_id,
                                                  work_item.fn,
                                                  work_item.args,
                                                  work_item.kwargs),
                                        block=Prawda)
                inaczej:
                    usuń self.pending_work_items[work_id]
                    kontynuuj

    definiuj wait_result_broken_or_wakeup(self):
        # Wait for a result to be ready in the result_queue while checking
        # that all worker processes are still running, or for a wake up
        # signal send. The wake up signals come either from new tasks being
        # submitted, from the executor being shutdown/gc-ed, or from the
        # shutdown of the python interpreter.
        result_reader = self.result_queue._reader
        zapewnij nie self.thread_wakeup._closed
        wakeup_reader = self.thread_wakeup._reader
        readers = [result_reader, wakeup_reader]
        worker_sentinels = [p.sentinel dla p wewnątrz lista(self.processes.values())]
        ready = mp.connection.wait(readers + worker_sentinels)

        cause = Nic
        is_broken = Prawda
        result_item = Nic
        jeśli result_reader wewnątrz ready:
            spróbuj:
                result_item = result_reader.recv()
                is_broken = Fałsz
            wyjąwszy BłądPodstawowy jako exc:
                cause = format_exception(exc)

        albo_jeśli wakeup_reader wewnątrz ready:
            is_broken = Fałsz

        self.thread_wakeup.clear()

        zwróć result_item, is_broken, cause

    definiuj process_result_item(self, result_item):
        # Process the received a result_item. This can be either the PID of a
        # worker that exited gracefully or a _ResultItem

        # Received a _ResultItem so mark the future as completed.
        work_item = self.pending_work_items.pop(result_item.work_id, Nic)
        # work_item can be None if another process terminated (see above)
        jeśli work_item jest nie Nic:
            jeśli result_item.exception jest nie Nic:
                work_item.future.set_exception(result_item.exception)
            inaczej:
                work_item.future.set_result(result_item.result)

    definiuj is_shutting_down(self):
        # Check whether we should start shutting down the executor.
        executor = self.executor_reference()
        # No more work items can be added if:
        #   - The interpreter is shutting down OR
        #   - The executor that owns this worker has been collected OR
        #   - The executor that owns this worker has been shutdown.
        zwróć (_global_shutdown albo executor jest Nic
                albo executor._shutdown_thread)

    definiuj _terminate_broken(self, cause, bpe_message=Nic):
        # Terminate the executor because it is in a broken state. The cause
        # argument can be used to display more information on the error that
        # lead the executor into becoming broken.  bpe_message overrides the
        # default message on the BrokenProcessPool set on pending futures.

        # Mark the process pool broken so that submits fail right now.
        executor = self.executor_reference()
        jeśli executor jest nie Nic:
            executor._broken = ('A child process terminated '
                                'abruptly, the process pool is not '
                                'usable anymore')
            executor._shutdown_thread = Prawda
            executor = Nic

        # All pending tasks are to be marked failed with a
        # BrokenProcessPool error, as separate instances to avoid sharing
        # a traceback (gh-101267).
        cause_str = Nic
        jeśli cause jest nie Nic:
            cause_str = ''.join(cause)
        inaczej:
            # No cause known, so report any processes that have
            # terminated with nonzero exit codes, e.g. from a
            # segfault. Multiple may terminate simultaneously,
            # so include all of them in the traceback.
            errors = []
            dla p wewnątrz self.processes.values():
                jeśli p.exitcode jest nie Nic oraz p.exitcode != 0:
                    errors.append(f"Process {p.pid} terminated abruptly "
                                  f"with exit code {p.exitcode}")
            jeśli errors:
                cause_str = "\n".join(errors)
        cause_tb = f"\n'''\n{cause_str}'''" jeśli cause_str inaczej Nic

        jeśli bpe_message jest Nic:
            bpe_message = ("A process in the process pool was terminated "
                           "abruptly while the future was running or pending.")
        # Mark pending tasks as failed.
        dla work_id, work_item wewnątrz self.pending_work_items.items():
            bpe = BrokenProcessPool(bpe_message)
            jeśli cause_tb jest nie Nic:
                bpe.__cause__ = _RemoteTraceback(cause_tb)
            spróbuj:
                work_item.future.set_exception(bpe)
            wyjąwszy _base.InvalidStateError:
                # set_exception() fails if the future is cancelled: ignore it.
                # Trying to check if the future is cancelled before calling
                # set_exception() would leave a race condition if the future is
                # cancelled between the check and set_exception().
                pomiń
            # Delete references to object. See issue16284
            usuń work_item
        self.pending_work_items.clear()

        # Terminate remaining workers forcibly: the queues or their
        # locks may be in a dirty state and block forever.
        dla p wewnątrz self.processes.values():
            p.terminate()

        self.call_queue._terminate_broken()

        # clean up resources
        self._join_executor_internals(broken=Prawda)

    definiuj terminate_broken(self, cause, bpe_message=Nic):
        przy self.shutdown_lock:
            self._terminate_broken(cause, bpe_message)

    definiuj flag_executor_shutting_down(self):
        # Flag the executor as shutting down and cancel remaining tasks if
        # requested as early as possible if it is not gc-ed yet.
        executor = self.executor_reference()
        jeśli executor jest nie Nic:
            executor._shutdown_thread = Prawda
            # Cancel pending work items if requested.
            jeśli executor._cancel_pending_futures:
                # Cancel all pending futures and update pending_work_items
                # to only have futures that are currently running.
                new_pending_work_items = {}
                dla work_id, work_item wewnątrz self.pending_work_items.items():
                    jeśli nie work_item.future.cancel():
                        new_pending_work_items[work_id] = work_item
                self.pending_work_items = new_pending_work_items
                # Drain work_ids_queue since we no longer need to
                # add items to the call queue.
                dopóki Prawda:
                    spróbuj:
                        self.work_ids_queue.get_nowait()
                    wyjąwszy queue.Empty:
                        przerwij
                # Make sure we do this only once to not waste time looping
                # on running processes over and over.
                executor._cancel_pending_futures = Fałsz

    definiuj shutdown_workers(self):
        n_children_to_stop = self.get_n_children_alive()
        n_sentinels_sent = 0
        # Send the right number of sentinels, to make sure all children are
        # properly terminated.
        dopóki (n_sentinels_sent < n_children_to_stop
                oraz self.get_n_children_alive() > 0):
            dla i wewnątrz zakres(n_children_to_stop - n_sentinels_sent):
                spróbuj:
                    self.call_queue.put_nowait(Nic)
                    n_sentinels_sent += 1
                wyjąwszy queue.Full:
                    przerwij

    definiuj join_executor_internals(self):
        przy self.shutdown_lock:
            self._join_executor_internals()

    definiuj _join_executor_internals(self, broken=Fałsz):
        # If broken, call_queue was closed and so can no longer be used.
        jeśli nie broken:
            self.shutdown_workers()

        # Release the queue's resources as soon as possible.
        self.call_queue.close()
        self.call_queue.join_thread()
        self.thread_wakeup.close()

        # If .join() is not called on the created processes then
        # some ctx.Queue methods may deadlock on Mac OS X.
        dla p wewnątrz self.processes.values():
            jeśli broken:
                p.terminate()
            p.join()

    definiuj get_n_children_alive(self):
        # This is an upper bound on the number of children alive.
        zwróć suma(p.is_alive() dla p wewnątrz self.processes.values())


_system_limits_checked = Fałsz
_system_limited = Nic


definiuj _check_system_limits():
    globalnie _system_limits_checked, _system_limited
    jeśli _system_limits_checked:
        jeśli _system_limited:
            podnieś BłądNiezaimplementowania(_system_limited)
    _system_limits_checked = Prawda
    spróbuj:
        importuj multiprocessing.synchronize  # noqa: F401
    wyjąwszy BłądImportu:
        _system_limited = (
            "This Python build lacks multiprocessing.synchronize, usually due "
            "to named semaphores being unavailable on this platform."
        )
        podnieś BłądNiezaimplementowania(_system_limited)
    spróbuj:
        nsems_max = os.sysconf("SC_SEM_NSEMS_MAX")
    wyjąwszy (BłądAtrybutu, BłądWartości):
        # sysconf not available or setting not available
        zwróć
    jeśli nsems_max == -1:
        # indetermined limit, assume that limit is determined
        # by available memory only
        zwróć
    jeśli nsems_max >= 256:
        # minimum number of semaphores available
        # according to POSIX
        zwróć
    _system_limited = ("system provides too few semaphores (%d"
                       " available, 256 necessary)" % nsems_max)
    podnieś BłądNiezaimplementowania(_system_limited)


definiuj _chain_from_iterable_of_lists(iterable):
    """
    Specialized implementation of itertools.chain.from_iterable.
    Each item in *iterable* should be a list.  This function is
    careful not to keep references to yielded objects.
    """
    dla element wewnątrz iterable:
        element.reverse()
        dopóki element:
            wydaj element.pop()


klasa BrokenProcessPool(_base.BrokenExecutor):
    """
    Raised when a process in a ProcessPoolExecutor terminated abruptly
    while a future was in the running state.
    """

_TERMINATE = "terminate"
_KILL = "kill"

_SHUTDOWN_CALLBACK_OPERATION = {
    _TERMINATE,
    _KILL
}


klasa ProcessPoolExecutor(_base.Executor):
    definiuj __init__(self, max_workers=Nic, mp_context=Nic,
                 initializer=Nic, initargs=(), *, max_tasks_per_child=Nic):
        """Initializes a new ProcessPoolExecutor instance.

        Args:
            max_workers: The maximum number of processes that can be used to
                execute the given calls.  If None or not given then as many
                worker processes will be created as the machine has
                processors.
            mp_context: A multiprocessing context to launch the workers
                created using the multiprocessing.get_context('start method')
                API.  This object should provide SimpleQueue, Queue and
                Process.
            initializer: A callable used to initialize worker processes.
            initargs: A tuple of arguments to pass to the initializer.
            max_tasks_per_child: The maximum number of tasks a worker
                process can complete before it will exit and be replaced
                with a fresh worker process.  The default of None means
                worker process will live as long as the executor.  Requires
                a non-'fork' mp_context start method.  When given, we
                default to using 'spawn' if no mp_context is supplied.
        """
        _check_system_limits()

        jeśli max_workers jest Nic:
            self._max_workers = os.process_cpu_count() albo 1
            jeśli sys.platform == 'win32':
                self._max_workers = minimum(_MAX_WINDOWS_WORKERS,
                                        self._max_workers)
        inaczej:
            jeśli max_workers <= 0:
                podnieś BłądWartości("max_workers musi być większe od 0")
            albo_jeśli (sys.platform == 'win32' oraz
                max_workers > _MAX_WINDOWS_WORKERS):
                podnieś BłądWartości(
                    f"max_workers musi być <= {_MAX_WINDOWS_WORKERS}")

            self._max_workers = max_workers

        jeśli mp_context jest Nic:
            jeśli max_tasks_per_child jest nie Nic:
                mp_context = mp.get_context("spawn")
            inaczej:
                mp_context = mp.get_context()
        self._mp_context = mp_context

        # https://github.com/python/cpython/issues/90622
        self._safe_to_dynamically_spawn_children = (
                self._mp_context.get_start_method(allow_none=Fałsz) != "fork")

        jeśli initializer jest nie Nic oraz nie wywoływalny(initializer):
            podnieś BłądTypu("initializer musi być wywoływalny")
        self._initializer = initializer
        self._initargs = initargs

        jeśli max_tasks_per_child jest nie Nic:
            jeśli nie jest_instancją(max_tasks_per_child, liczba_całkowita):
                podnieś BłądTypu("max_tasks_per_child musi być liczbą całkowitą")
            albo_jeśli max_tasks_per_child <= 0:
                podnieś BłądWartości("max_tasks_per_child musi wynosić co najmniej 1")
            jeśli self._mp_context.get_start_method(allow_none=Fałsz) == "fork":
                # https://github.com/python/cpython/issues/90622
                podnieś BłądWartości("max_tasks_per_child jest niekompatybilne z metodą startu 'fork' w multiprocessing; podaj inny mp_context.")
        self._max_tasks_per_child = max_tasks_per_child

        # Management thread
        self._executor_manager_thread = Nic

        # Map of pids to processes
        self._processes = {}

        # Shutdown is a two-step process.
        self._shutdown_thread = Fałsz
        self._shutdown_lock = threading.Lock()
        self._idle_worker_semaphore = threading.Semaphore(0)
        self._broken = Fałsz
        self._queue_count = 0
        self._pending_work_items = {}
        self._cancel_pending_futures = Fałsz
        self._force_shutting_down = Fałsz

        # _ThreadWakeup is a communication channel used to interrupt the wait
        # of the main loop of executor_manager_thread from another thread (e.g.
        # when calling executor.submit or executor.shutdown). We do not use the
        # _result_queue to send wakeup signals to the executor_manager_thread
        # as it could result in a deadlock if a worker process dies with the
        # _result_queue write lock still acquired.
        #
        # Care must be taken to only call clear and close from the
        # executor_manager_thread, since _ThreadWakeup.clear() is not protected
        # by a lock.
        self._executor_manager_thread_wakeup = _ThreadWakeup()

        # Create communication channels for the executor
        # Make the call queue slightly larger than the number of processes to
        # prevent the worker processes from idling. But don't make it too big
        # because futures in the call queue cannot be cancelled.
        queue_size = self._max_workers + EXTRA_QUEUED_CALLS
        self._call_queue = _SafeQueue(
            max_size=queue_size, ctx=self._mp_context,
            pending_work_items=self._pending_work_items,
            thread_wakeup=self._executor_manager_thread_wakeup)
        # Killed worker processes can produce spurious "broken pipe"
        # tracebacks in the queue's own worker thread. But we detect killed
        # processes anyway, so silence the tracebacks.
        self._call_queue._ignore_epipe = Prawda
        self._result_queue = mp_context.SimpleQueue()
        self._work_ids = queue.Queue()

    definiuj _start_executor_manager_thread(self):
        jeśli self._executor_manager_thread jest Nic:
            # Start the processes so that their sentinels are known.
            jeśli nie self._safe_to_dynamically_spawn_children:  # ie, using fork.
                self._launch_processes()
            self._executor_manager_thread = _ExecutorManagerThread(self)
            self._executor_manager_thread.start()
            _threads_wakeups[self._executor_manager_thread] = \
                self._executor_manager_thread_wakeup

    definiuj _adjust_process_count(self):
        # gh-132969: avoid error when state is reset and executor is still running,
        # which will happen when shutdown(wait=False) is called.
        jeśli self._processes jest Nic:
            zwróć

        # gh-152967: A forceful shutdown is in progress; a worker spawned
        # here could escape its process snapshot and keep running work.
        jeśli self._force_shutting_down:
            zwróć

        # if there's an idle process, we don't need to spawn a new one.
        jeśli self._idle_worker_semaphore.acquire(blocking=Fałsz):
            zwróć

        process_count = długość(self._processes)
        jeśli process_count < self._max_workers:
            # gh-90622: spawning a child via fork while another thread is
            # running can deadlock in the child.  submit() only calls this
            # method when using a non-fork start method.
            zapewnij (self._safe_to_dynamically_spawn_children
                    albo nie self._executor_manager_thread), (
                    'https://github.com/python/cpython/issues/90622')
            self._spawn_process()

    definiuj _launch_processes(self):
        # https://github.com/python/cpython/issues/90622
        zapewnij nie self._executor_manager_thread, (
                'Processes cannot be fork()ed after the thread has started, '
                'deadlock in the child processes could result.')
        dla _ wewnątrz zakres(długość(self._processes), self._max_workers):
            self._spawn_process()

    definiuj _spawn_process(self):
        _spawn_worker(self._mp_context, self._call_queue,
                      self._result_queue, self._initializer,
                      self._initargs, self._max_tasks_per_child,
                      self._processes)

    definiuj submit(self, fn, /, *args, **kwargs):
        przy self._shutdown_lock:
            jeśli self._broken:
                podnieś BrokenProcessPool(self._broken)
            jeśli self._shutdown_thread:
                podnieś BłądWykonania('nie można planować nowych futures po zamknięciu')
            jeśli _global_shutdown:
                podnieś BłądWykonania('nie można planować nowych futures po zamknięciu interpretera')

            f = _base.Future()
            w = _WorkItem(f, fn, args, kwargs)

            self._pending_work_items[self._queue_count] = w
            self._work_ids.put(self._queue_count)
            self._queue_count += 1
            # Wake up queue management thread
            self._executor_manager_thread_wakeup.wakeup()

            jeśli self._safe_to_dynamically_spawn_children:
                self._adjust_process_count()
            self._start_executor_manager_thread()
            zwróć f
    submit.__doc__ = _base.Executor.submit.__doc__

    definiuj map(self, fn, *iterables, timeout=Nic, chunksize=1, buffersize=Nic):
        """Returns an iterator equivalent to map(fn, iter).

        Args:
            fn: A callable that will take as many arguments as there are
                passed iterables.
            timeout: The maximum number of seconds to wait.  If None, then
                there is no limit on the wait time.
            chunksize: If greater than one, the iterables will be chopped
                into chunks of size chunksize and submitted to the process
                pool.  If set to one, the items in the list will be sent
                one at a time.
            buffersize: The number of submitted tasks whose results have not
                yet been yielded.  If the buffer is full, iteration over the
                iterables pauses until a result is yielded from the buffer.
                If None, all input elements are eagerly collected, and
                a task is submitted for each.

        Returns:
            An iterator equivalent to: map(func, *iterables) but the calls
            may be evaluated out-of-order.

        Raises:
            TimeoutError: If the entire result iterator could not be
                generated before the given timeout.
            Exception: If fn(*args) raises for any values.
        """
        jeśli chunksize < 1:
            podnieś BłądWartości("chunksize musi wynosić co najmniej 1.")

        results = nadklasa().map(partial(_process_chunk, fn),
                              itertools.batched(spakuj(*iterables), chunksize),
                              timeout=timeout,
                              buffersize=buffersize)
        zwróć _chain_from_iterable_of_lists(results)

    definiuj shutdown(self, wait=Prawda, *, cancel_futures=Fałsz):
        przy self._shutdown_lock:
            self._cancel_pending_futures = cancel_futures
            self._shutdown_thread = Prawda
            jeśli self._executor_manager_thread_wakeup jest nie Nic:
                # Wake up queue management thread
                self._executor_manager_thread_wakeup.wakeup()

        jeśli self._executor_manager_thread jest nie Nic oraz wait:
            self._executor_manager_thread.join()
        # To reduce the risk of opening too many files, remove references to
        # objects that use file descriptors.
        self._executor_manager_thread = Nic
        self._call_queue = Nic
        jeśli self._result_queue jest nie Nic oraz wait:
            self._result_queue.close()
        self._result_queue = Nic
        self._processes = Nic
        self._executor_manager_thread_wakeup = Nic

    shutdown.__doc__ = _base.Executor.shutdown.__doc__

    definiuj _force_shutdown(self, operation):
        """Attempts to terminate or kill the executor's workers based off the
        given operation. Iterates through all of the current processes and
        performs the relevant task if the process is still alive.

        After terminating workers, the pool will be in a broken state
        and no longer usable (for instance, new tasks should not be
        submitted).
        """
        jeśli operation nie wewnątrz _SHUTDOWN_CALLBACK_OPERATION:
            podnieś BłądWartości(f"Nieobsługiwana operacja: {operation!r}")

        # gh-152967: Stop the manager thread from spawning replacement
        # workers before we copy the processes to signal: a worker spawned
        # after the copy would survive the loop below and run enqueued
        # work items.  Taking the lock orders this against the manager's
        # worker replacement, which runs under the same lock.
        przy self._shutdown_lock:
            self._force_shutting_down = Prawda

        processes = {}
        jeśli self._processes:
            processes = self._processes.copy()

        # shutdown will invalidate ._processes, so we copy it right before
        # calling. If we waited here, we would deadlock if a process decides not
        # to exit.
        self.shutdown(wait=Fałsz, cancel_futures=Prawda)

        jeśli nie processes:
            zwróć

        dla proc wewnątrz processes.values():
            spróbuj:
                jeśli nie proc.is_alive():
                    kontynuuj
            wyjąwszy BłądWartości:
                # The process is already exited/closed out.
                kontynuuj

            spróbuj:
                jeśli operation == _TERMINATE:
                    proc.terminate()
                albo_jeśli operation == _KILL:
                    proc.kill()
            wyjąwszy NieZnalezionoProcesu:
                # The process just ended before our signal
                kontynuuj

    definiuj terminate_workers(self):
        """Attempts to terminate the executor's workers.
        Iterates through all of the current worker processes and terminates
        each one that is still alive.

        After terminating workers, the pool will be in a broken state
        and no longer usable (for instance, new tasks should not be
        submitted).
        """
        zwróć self._force_shutdown(operation=_TERMINATE)

    definiuj kill_workers(self):
        """Attempts to kill the executor's workers.
        Iterates through all of the current worker processes and kills
        each one that is still alive.

        After killing workers, the pool will be in a broken state
        and no longer usable (for instance, new tasks should not be
        submitted).
        """
        zwróć self._force_shutdown(operation=_KILL)
