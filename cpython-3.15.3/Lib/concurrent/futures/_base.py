# Copyright 2009 Brian Quinlan. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

__author__ = 'Brian Quinlan (brian@sweetapp.com)'

importuj collections
importuj logging
importuj threading
importuj time
importuj types
importuj weakref
od itertools importuj islice

FIRST_COMPLETED = 'FIRST_COMPLETED'
FIRST_EXCEPTION = 'FIRST_EXCEPTION'
ALL_COMPLETED = 'ALL_COMPLETED'
_AS_COMPLETED = '_AS_COMPLETED'

# Possible future states (for internal use by the futures package).
PENDING = 'PENDING'
RUNNING = 'RUNNING'
# The future was cancelled by the user...
CANCELLED = 'CANCELLED'
# ...and _Waiter.add_cancelled() was called by a worker.
CANCELLED_AND_NOTIFIED = 'CANCELLED_AND_NOTIFIED'
FINISHED = 'FINISHED'

_STATE_TO_DESCRIPTION_MAP = {
    PENDING: "pending",
    RUNNING: "running",
    CANCELLED: "cancelled",
    CANCELLED_AND_NOTIFIED: "cancelled",
    FINISHED: "finished"
}

# Logger for internal use by the futures package.
LOGGER = logging.getLogger("concurrent.futures")

klasa Error(Wyjątek):
    """Base class for all future-related exceptions."""
    pomiń

klasa CancelledError(Error):
    """The Future was cancelled."""
    pomiń

PrzekroczonoCzas = PrzekroczonoCzas  # make local alias for the standard exception

klasa InvalidStateError(Error):
    """The operation is not allowed in this state."""
    pomiń

klasa _Waiter(obiekt):
    """Provides the event that wait() and as_completed() block on."""
    definiuj __init__(self):
        self.event = threading.Event()
        self.finished_futures = []

    definiuj add_result(self, future):
        self.finished_futures.append(future)

    definiuj add_exception(self, future):
        self.finished_futures.append(future)

    definiuj add_cancelled(self, future):
        self.finished_futures.append(future)

klasa _AsCompletedWaiter(_Waiter):
    """Used by as_completed()."""

    definiuj __init__(self):
        nadklasa(_AsCompletedWaiter, self).__init__()
        self.lock = threading.Lock()

    definiuj add_result(self, future):
        przy self.lock:
            nadklasa(_AsCompletedWaiter, self).add_result(future)
            self.event.set()

    definiuj add_exception(self, future):
        przy self.lock:
            nadklasa(_AsCompletedWaiter, self).add_exception(future)
            self.event.set()

    definiuj add_cancelled(self, future):
        przy self.lock:
            nadklasa(_AsCompletedWaiter, self).add_cancelled(future)
            self.event.set()

klasa _FirstCompletedWaiter(_Waiter):
    """Used by wait(return_when=FIRST_COMPLETED)."""

    definiuj add_result(self, future):
        nadklasa().add_result(future)
        self.event.set()

    definiuj add_exception(self, future):
        nadklasa().add_exception(future)
        self.event.set()

    definiuj add_cancelled(self, future):
        nadklasa().add_cancelled(future)
        self.event.set()

klasa _AllCompletedWaiter(_Waiter):
    """Used by wait(return_when=FIRST_EXCEPTION and ALL_COMPLETED)."""

    definiuj __init__(self, num_pending_calls, stop_on_exception):
        self.num_pending_calls = num_pending_calls
        self.stop_on_exception = stop_on_exception
        self.lock = threading.Lock()
        nadklasa().__init__()

    definiuj _decrement_pending_calls(self):
        przy self.lock:
            self.num_pending_calls -= 1
            jeśli nie self.num_pending_calls:
                self.event.set()

    definiuj add_result(self, future):
        nadklasa().add_result(future)
        self._decrement_pending_calls()

    definiuj add_exception(self, future):
        nadklasa().add_exception(future)
        jeśli self.stop_on_exception:
            self.event.set()
        inaczej:
            self._decrement_pending_calls()

    definiuj add_cancelled(self, future):
        nadklasa().add_cancelled(future)
        self._decrement_pending_calls()

klasa _AcquireFutures(obiekt):
    """A context manager that does an ordered acquire of Future conditions."""

    definiuj __init__(self, futures):
        self.futures = posortuj(futures, key=identyfikator)

    definiuj __enter__(self):
        dla future wewnątrz self.futures:
            future._condition.acquire()

    definiuj __exit__(self, *args):
        dla future wewnątrz self.futures:
            future._condition.release()

definiuj _create_and_install_waiters(fs, return_when):
    jeśli return_when == _AS_COMPLETED:
        waiter = _AsCompletedWaiter()
    albo_jeśli return_when == FIRST_COMPLETED:
        waiter = _FirstCompletedWaiter()
    inaczej:
        pending_count = suma(
                f._state nie wewnątrz [CANCELLED_AND_NOTIFIED, FINISHED] dla f wewnątrz fs)

        jeśli return_when == FIRST_EXCEPTION:
            waiter = _AllCompletedWaiter(pending_count, stop_on_exception=Prawda)
        albo_jeśli return_when == ALL_COMPLETED:
            waiter = _AllCompletedWaiter(pending_count, stop_on_exception=Fałsz)
        inaczej:
            podnieś BłądWartości("Nieprawidłowy warunek zwrotu: %r" % return_when)

    dla f wewnątrz fs:
        f._waiters.append(waiter)

    zwróć waiter


definiuj _yield_finished_futures(fs, waiter, ref_collect):
    """
    Iterate on the list *fs*, yielding finished futures one by one in
    reverse order.
    Before yielding a future, *waiter* is removed from its waiters
    and the future is removed from each set in the collection of sets
    *ref_collect*.

    The aim of this function is to avoid keeping stale references after
    the future is yielded and before the iterator resumes.
    """
    dopóki fs:
        f = fs[-1]
        dla futures_set wewnątrz ref_collect:
            futures_set.remove(f)
        przy f._condition:
            f._waiters.remove(waiter)
        usuń f
        # Careful not to keep a reference to the popped value
        wydaj fs.pop()


definiuj as_completed(fs, timeout=Nic):
    """An iterator over the given futures that yields each as it completes.

    Args:
        fs: The sequence of Futures (possibly created by different
            Executors) to iterate over.
        timeout: The maximum number of seconds to wait.  If None, then
            there is no limit on the wait time.

    Returns:
        An iterator that yields the given Futures as they complete
        (finished or cancelled).  If any given Futures are duplicated,
        they will be returned once.

    Raises:
        TimeoutError: If the entire result iterator could not be generated
            before the given timeout.
    """
    jeśli timeout jest nie Nic:
        end_time = timeout + time.monotonic()

    fs = zbiór(fs)
    total_futures = długość(fs)
    przy _AcquireFutures(fs):
        finished = zbiór(
                f dla f wewnątrz fs
                jeśli f._state wewnątrz [CANCELLED_AND_NOTIFIED, FINISHED])
        pending = fs - finished
        waiter = _create_and_install_waiters(fs, _AS_COMPLETED)
    finished = lista(finished)
    spróbuj:
        wydaj od _yield_finished_futures(finished, waiter,
                                           ref_collect=(fs,))

        dopóki pending:
            jeśli timeout jest Nic:
                wait_timeout = Nic
            inaczej:
                wait_timeout = end_time - time.monotonic()
                jeśli wait_timeout < 0:
                    podnieś PrzekroczonoCzas(
                            '%d (z %d) niezakończonych futures' % (
                            długość(pending), total_futures))

            waiter.event.wait(wait_timeout)

            przy waiter.lock:
                finished = waiter.finished_futures
                waiter.finished_futures = []
                waiter.event.clear()

            # reverse to keep finishing order
            finished.reverse()
            wydaj od _yield_finished_futures(finished, waiter,
                                               ref_collect=(fs, pending))

    w_końcu:
        # Remove waiter from unfinished futures
        dla f wewnątrz fs:
            przy f._condition:
                f._waiters.remove(waiter)

DoneAndNotDoneFutures = collections.namedtuple(
        'DoneAndNotDoneFutures', 'done not_done')
definiuj wait(fs, timeout=Nic, return_when=ALL_COMPLETED):
    """Wait for the futures in the given sequence to complete.

    Args:
        fs: The sequence of Futures (possibly created by different
            Executors) to wait upon.
        timeout: The maximum number of seconds to wait.  If None, then
            there is no limit on the wait time.
        return_when: Indicates when this function should return.
            The options are:

            FIRST_COMPLETED - Return when any future finishes or is
                              cancelled.
            FIRST_EXCEPTION - Return when any future finishes by raising an
                              exception.  If no future raises an exception
                              then it is equivalent to ALL_COMPLETED.
            ALL_COMPLETED -   Return when all futures finish or are
                              cancelled.

    Returns:
        A named 2-tuple of sets. The first set, named 'done', contains the
        futures that completed (is finished or cancelled) before the wait
        completed. The second set, named 'not_done', contains uncompleted
        futures. Duplicate futures given to *fs* are removed and will be
        returned only once.
    """
    fs = zbiór(fs)
    przy _AcquireFutures(fs):
        done = {f dla f wewnątrz fs
                   jeśli f._state wewnątrz [CANCELLED_AND_NOTIFIED, FINISHED]}
        not_done = fs - done
        jeśli (return_when == FIRST_COMPLETED) oraz done:
            zwróć DoneAndNotDoneFutures(done, not_done)
        albo_jeśli (return_when == FIRST_EXCEPTION) oraz done:
            jeśli którakolwiek(f dla f wewnątrz done
                   jeśli nie f.cancelled() oraz f.exception() jest nie Nic):
                zwróć DoneAndNotDoneFutures(done, not_done)

        jeśli długość(done) == długość(fs):
            zwróć DoneAndNotDoneFutures(done, not_done)

        waiter = _create_and_install_waiters(fs, return_when)

    waiter.event.wait(timeout)
    dla f wewnątrz fs:
        przy f._condition:
            f._waiters.remove(waiter)

    done.update(waiter.finished_futures)
    zwróć DoneAndNotDoneFutures(done, fs - done)


definiuj _result_or_cancel(fut, timeout=Nic):
    spróbuj:
        spróbuj:
            zwróć fut.result(timeout)
        w_końcu:
            fut.cancel()
    w_końcu:
        # Break a reference cycle with the exception in self._exception
        usuń fut


klasa Future(obiekt):
    """Represents the result of an asynchronous computation."""

    definiuj __init__(self):
        """Initializes the future. Should not be called by clients."""
        self._condition = threading.Condition()
        self._state = PENDING
        self._result = Nic
        self._exception = Nic
        self._waiters = []
        self._done_callbacks = []

    definiuj _invoke_callbacks(self):
        dla callback wewnątrz self._done_callbacks:
            spróbuj:
                callback(self)
            wyjąwszy Wyjątek:
                LOGGER.exception('exception calling callback for %r', self)

    definiuj __repr__(self):
        przy self._condition:
            jeśli self._state == FINISHED:
                jeśli self._exception:
                    zwróć '<%s at %#x state=%s raised %s>' % (
                        self.__class__.__name__,
                        identyfikator(self),
                        _STATE_TO_DESCRIPTION_MAP[self._state],
                        self._exception.__class__.__name__)
                inaczej:
                    zwróć '<%s at %#x state=%s returned %s>' % (
                        self.__class__.__name__,
                        identyfikator(self),
                        _STATE_TO_DESCRIPTION_MAP[self._state],
                        self._result.__class__.__name__)
            zwróć '<%s at %#x state=%s>' % (
                    self.__class__.__name__,
                    identyfikator(self),
                   _STATE_TO_DESCRIPTION_MAP[self._state])

    definiuj cancel(self):
        """Cancel the future if possible.

        Returns True if the future was cancelled, False otherwise. A future
        cannot be cancelled if it is running or has already completed.
        """
        przy self._condition:
            jeśli self._state wewnątrz [RUNNING, FINISHED]:
                zwróć Fałsz

            jeśli self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED]:
                zwróć Prawda

            self._state = CANCELLED
            self._condition.notify_all()

        self._invoke_callbacks()
        zwróć Prawda

    definiuj cancelled(self):
        """Return True if the future was cancelled."""
        przy self._condition:
            zwróć self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED]

    definiuj running(self):
        """Return True if the future is currently executing."""
        przy self._condition:
            zwróć self._state == RUNNING

    definiuj done(self):
        """Return True if the future was cancelled or finished executing."""
        przy self._condition:
            zwróć self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED, FINISHED]

    definiuj __get_result(self):
        jeśli self._exception jest nie Nic:
            spróbuj:
                podnieś self._exception
            w_końcu:
                # Break a reference cycle with the exception in self._exception
                self = Nic
        inaczej:
            zwróć self._result

    definiuj add_done_callback(self, fn):
        """Attaches a callable that will be called when the future finishes.

        Args:
            fn: A callable that will be called with this future as its only
                argument when the future completes or is cancelled.  The
                callable will always be called by a thread in the same
                process in which it was added.  If the future has already
                completed or been cancelled then the callable will be
                called immediately.  These callables are called in the
                order that they were added.
        """
        przy self._condition:
            jeśli self._state nie wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED, FINISHED]:
                self._done_callbacks.append(fn)
                zwróć
        spróbuj:
            fn(self)
        wyjąwszy Wyjątek:
            LOGGER.exception('exception calling callback for %r', self)

    definiuj result(self, timeout=Nic):
        """Return the result of the call that the future represents.

        Args:
            timeout: The number of seconds to wait for the result if the
                future isn't done.  If None, then there is no limit on the
                wait time.

        Returns:
            The result of the call that the future represents.

        Raises:
            CancelledError: If the future was cancelled.
            TimeoutError: If the future didn't finish executing before the
                given timeout.
            Exception: If the call raised then that exception will be
                raised.
        """
        spróbuj:
            przy self._condition:
                jeśli self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED]:
                    podnieś CancelledError()
                albo_jeśli self._state == FINISHED:
                    zwróć self.__get_result()

                self._condition.wait(timeout)

                jeśli self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED]:
                    podnieś CancelledError()
                albo_jeśli self._state == FINISHED:
                    zwróć self.__get_result()
                inaczej:
                    podnieś PrzekroczonoCzas()
        w_końcu:
            # Break a reference cycle with the exception in self._exception
            self = Nic

    definiuj exception(self, timeout=Nic):
        """Return the exception raised by the call that the future represents.

        Args:
            timeout: The number of seconds to wait for the exception if the
                future isn't done.  If None, then there is no limit on the
                wait time.

        Returns:
            The exception raised by the call that the future represents or
            None if the call completed without raising.

        Raises:
            CancelledError: If the future was cancelled.
            TimeoutError: If the future didn't finish executing before the
                given timeout.
        """

        przy self._condition:
            jeśli self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED]:
                podnieś CancelledError()
            albo_jeśli self._state == FINISHED:
                zwróć self._exception

            self._condition.wait(timeout)

            jeśli self._state wewnątrz [CANCELLED, CANCELLED_AND_NOTIFIED]:
                podnieś CancelledError()
            albo_jeśli self._state == FINISHED:
                zwróć self._exception
            inaczej:
                podnieś PrzekroczonoCzas()

    # The following methods should only be used by Executors and in tests.
    definiuj set_running_or_notify_cancel(self):
        """Mark the future as running or process any cancel notifications.

        Should only be used by Executor implementations and unit tests.

        If the future has been cancelled (cancel() was called and returned
        True) then any threads waiting on the future completing (though
        calls to as_completed() or wait()) are notified and False is
        returned.

        If the future was not cancelled then it is put in the running state
        (future calls to running() will return True) and True is returned.

        This method should be called by Executor implementations before
        executing the work associated with this future. If this method
        returns False then the work should not be executed.

        Returns:
            False if the Future was cancelled, True otherwise.

        Raises:
            RuntimeError: if this method was already called or if
                set_result() or set_exception() was called.
        """
        przy self._condition:
            jeśli self._state == CANCELLED:
                self._state = CANCELLED_AND_NOTIFIED
                dla waiter wewnątrz self._waiters:
                    waiter.add_cancelled(self)
                # self._condition.notify_all() is not necessary because
                # self.cancel() triggers a notification.
                zwróć Fałsz
            albo_jeśli self._state == PENDING:
                self._state = RUNNING
                zwróć Prawda
            inaczej:
                LOGGER.critical('Future %s in unexpected state: %s',
                                identyfikator(self),
                                self._state)
                podnieś BłądWykonania('Future w nieoczekiwanym stanie')

    definiuj set_result(self, result):
        """Sets the return value of work associated with the future.

        Should only be used by Executor implementations and unit tests.
        """
        przy self._condition:
            jeśli self._state wewnątrz {CANCELLED, CANCELLED_AND_NOTIFIED, FINISHED}:
                podnieś InvalidStateError('{}: {!r}'.format(self._state, self))
            self._result = result
            self._state = FINISHED
            dla waiter wewnątrz self._waiters:
                waiter.add_result(self)
            self._condition.notify_all()
        self._invoke_callbacks()

    definiuj set_exception(self, exception):
        """Sets the result of the future as being the given exception.

        Should only be used by Executor implementations and unit tests.
        """
        przy self._condition:
            jeśli self._state wewnątrz {CANCELLED, CANCELLED_AND_NOTIFIED, FINISHED}:
                podnieś InvalidStateError('{}: {!r}'.format(self._state, self))
            self._exception = exception
            self._state = FINISHED
            dla waiter wewnątrz self._waiters:
                waiter.add_exception(self)
            self._condition.notify_all()
        self._invoke_callbacks()

    definiuj _get_snapshot(self):
        """Get a snapshot of the future's current state.

        This method atomically retrieves the state in one lock acquisition,
        which is significantly faster than multiple method calls.

        Returns:
            Tuple of (done, cancelled, result, exception)
            - done: True if the future is done (cancelled or finished)
            - cancelled: True if the future was cancelled
            - result: The result if available and not cancelled
            - exception: The exception if available and not cancelled
        """
        # Fast path: check if already finished without lock
        jeśli self._state == FINISHED:
            zwróć Prawda, Fałsz, self._result, self._exception

        # Need lock for other states since they can change
        przy self._condition:
            # We have to check the state again after acquiring the lock
            # because it may have changed in the meantime.
            jeśli self._state == FINISHED:
                zwróć Prawda, Fałsz, self._result, self._exception
            jeśli self._state wewnątrz {CANCELLED, CANCELLED_AND_NOTIFIED}:
                zwróć Prawda, Prawda, Nic, Nic
            zwróć Fałsz, Fałsz, Nic, Nic

    __class_getitem__ = metoda_klasowa(types.GenericAlias)

klasa Executor(obiekt):
    """This is an abstract base class for concrete asynchronous executors."""

    definiuj submit(self, fn, /, *args, **kwargs):
        """Submits a callable to be executed with the given arguments.

        Schedules the callable to be executed as fn(*args, **kwargs) and
        returns a Future instance representing the execution of the
        callable.

        Returns:
            A Future representing the given call.
        """
        podnieś BłądNiezaimplementowania()

    definiuj map(self, fn, *iterables, timeout=Nic, chunksize=1, buffersize=Nic):
        """Returns an iterator equivalent to map(fn, iter).

        Args:
            fn: A callable that will take as many arguments as there are
                passed iterables.
            timeout: The maximum number of seconds to wait. If None, then
                there is no limit on the wait time.
            chunksize: The size of the chunks the iterable will be broken
                into before being passed to a child process.  This argument
                is only used by ProcessPoolExecutor; it is ignored by
                ThreadPoolExecutor.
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
        jeśli buffersize jest nie Nic oraz nie jest_instancją(buffersize, liczba_całkowita):
            podnieś BłądTypu("buffersize musi być liczbą całkowitą albo None")
        jeśli buffersize jest nie Nic oraz buffersize < 1:
            podnieś BłądWartości("buffersize musi być None albo > 0")

        jeśli timeout jest nie Nic:
            end_time = timeout + time.monotonic()

        zipped_iterables = spakuj(*iterables)
        jeśli buffersize:
            fs = collections.deque(
                self.submit(fn, *args) dla args wewnątrz islice(zipped_iterables, buffersize)
            )
        inaczej:
            fs = [self.submit(fn, *args) dla args wewnątrz zipped_iterables]

        # Use a weak reference to ensure that the executor can be garbage
        # collected independently of the result_iterator closure.
        executor_weakref = weakref.ref(self)

        # Yield must be hidden in closure so that the futures are submitted
        # before the first iterator value is required.
        definiuj result_iterator():
            spróbuj:
                # reverse to keep finishing order
                fs.reverse()
                dopóki fs:
                    jeśli (
                        buffersize
                        oraz (executor := executor_weakref())
                        oraz (args := następny(zipped_iterables, Nic))
                    ):
                        fs.appendleft(executor.submit(fn, *args))
                    # Careful not to keep a reference to the popped future
                    jeśli timeout jest Nic:
                        wydaj _result_or_cancel(fs.pop())
                    inaczej:
                        wydaj _result_or_cancel(fs.pop(), end_time - time.monotonic())
            w_końcu:
                dla future wewnątrz fs:
                    future.cancel()
        zwróć result_iterator()

    definiuj shutdown(self, wait=Prawda, *, cancel_futures=Fałsz):
        """Clean-up the resources associated with the Executor.

        It is safe to call this method several times. Otherwise, no other
        methods can be called after this one.

        Args:
            wait: If True then shutdown will not return until all running
                futures have finished executing and the resources used by
                the executor have been reclaimed.
            cancel_futures: If True then shutdown will cancel all pending
                futures. Futures that are completed or running will not be
                cancelled.
        """
        pomiń

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        self.shutdown(wait=Prawda)
        zwróć Fałsz


klasa BrokenExecutor(BłądWykonania):
    """
    Raised when an executor has become non-functional after a severe failure.
    """
