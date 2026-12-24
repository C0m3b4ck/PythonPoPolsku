"""Synchronization primitives."""

__all__ = ('Lock', 'Event', 'Condition', 'Semaphore',
           'BoundedSemaphore', 'Barrier')

importuj collections
importuj enum

od . importuj exceptions
od . importuj mixins

klasa _ContextManagerMixin:
    asynchronicznie definiuj __aenter__(self):
        czekaj self.acquire()
        # We have no use for the "as ..."  clause in the with
        # statement for locks.
        zwróć Nic

    asynchronicznie definiuj __aexit__(self, exc_type, exc, tb):
        self.release()


klasa Lock(_ContextManagerMixin, mixins._LoopBoundMixin):
    """Primitive lock objects.

    A primitive lock is a synchronization primitive that is not owned
    by a particular task when locked.  A primitive lock is in one
    of two states, 'locked' or 'unlocked'.

    It is created in the unlocked state.  It has two basic methods,
    acquire() and release().  When the state is unlocked, acquire()
    changes the state to locked and returns immediately.  When the
    state is locked, acquire() blocks until a call to release() in
    another task changes it to unlocked, then the acquire() call
    resets it to locked and returns.  The release() method should only
    be called in the locked state; it changes the state to unlocked
    and returns immediately.  If an attempt is made to release an
    unlocked lock, a RuntimeError will be raised.

    When more than one task is blocked in acquire() waiting for
    the state to turn to unlocked, only one task proceeds when a
    release() call resets the state to unlocked; successive release()
    calls will unblock tasks in FIFO order.

    Locks also support the asynchronous context management protocol.
    'async with lock' statement should be used.

    Usage:

        lock = Lock()
        ...
        await lock.acquire()
        try:
            ...
        finally:
            lock.release()

    Context manager usage:

        lock = Lock()
        ...
        async with lock:
             ...

    Lock objects can be tested for locking state:

        if not lock.locked():
           await lock.acquire()
        else:
           # lock is acquired
           ...

    """

    definiuj __init__(self):
        self._waiters = Nic
        self._locked = Fałsz

    definiuj __repr__(self):
        res = nadklasa().__repr__()
        extra = 'locked' jeśli self._locked inaczej 'unlocked'
        jeśli self._waiters:
            extra = f'{extra}, waiters:{długość(self._waiters)}'
        zwróć f'<{res[1:-1]} [{extra}]>'

    definiuj locked(self):
        """Return True if lock is acquired."""
        zwróć self._locked

    asynchronicznie definiuj acquire(self):
        """Acquire a lock.

        This method blocks until the lock is unlocked, then sets it to
        locked and returns True.
        """
        # Implement fair scheduling, where thread always waits
        # its turn. Jumping the queue if all are cancelled is an optimization.
        jeśli (nie self._locked oraz (self._waiters jest Nic albo
                wszystkie(w.cancelled() dla w wewnątrz self._waiters))):
            self._locked = Prawda
            zwróć Prawda

        jeśli self._waiters jest Nic:
            self._waiters = collections.deque()
        fut = self._get_loop().create_future()
        self._waiters.append(fut)

        spróbuj:
            spróbuj:
                czekaj fut
            w_końcu:
                self._waiters.remove(fut)
        wyjąwszy exceptions.CancelledError:
            # Currently the only exception designed be able to occur here.

            # Ensure the lock invariant: If lock is not claimed (or about
            # to be claimed by us) and there is a Task in waiters,
            # ensure that the Task at the head will run.
            jeśli nie self._locked:
                self._wake_up_first()
            podnieś

        # assert self._locked is False
        self._locked = Prawda
        zwróć Prawda

    definiuj release(self):
        """Release a lock.

        When the lock is locked, reset it to unlocked, and return.
        If any other tasks are blocked waiting for the lock to become
        unlocked, allow exactly one of them to proceed.

        When invoked on an unlocked lock, a RuntimeError is raised.

        There is no return value.
        """
        jeśli self._locked:
            self._locked = Fałsz
            self._wake_up_first()
        inaczej:
            podnieś BłądWykonania('blokada nie została zdobyta.')

    definiuj _wake_up_first(self):
        """Ensure that the first waiter will wake up."""
        jeśli nie self._waiters:
            zwróć
        spróbuj:
            fut = następny(iterator(self._waiters))
        wyjąwszy ZatrzymanieIteracji:
            zwróć

        # .done() means that the waiter is already set to wake up.
        jeśli nie fut.done():
            fut.set_result(Prawda)


klasa Event(mixins._LoopBoundMixin):
    """Asynchronous equivalent to threading.Event.

    Class implementing event objects.  An event manages a flag that can be
    set to true with the set() method and reset to false with the clear()
    method.  The wait() method blocks until the flag is true.  The flag is
    initially false.
    """

    definiuj __init__(self):
        self._waiters = collections.deque()
        self._value = Fałsz

    definiuj __repr__(self):
        res = nadklasa().__repr__()
        extra = 'set' jeśli self._value inaczej 'unset'
        jeśli self._waiters:
            extra = f'{extra}, waiters:{długość(self._waiters)}'
        zwróć f'<{res[1:-1]} [{extra}]>'

    definiuj is_set(self):
        """Return True if and only if the internal flag is true."""
        zwróć self._value

    definiuj set(self):
        """Set the internal flag to true. All tasks waiting for it to
        become true are awakened. Tasks that call wait() once the flag is
        true will not block at all.
        """
        jeśli nie self._value:
            self._value = Prawda

            dla fut wewnątrz self._waiters:
                jeśli nie fut.done():
                    fut.set_result(Prawda)

    definiuj clear(self):
        """Reset the internal flag to false. Subsequently, tasks calling
        wait() will block until set() is called to set the internal flag
        to true again."""
        self._value = Fałsz

    asynchronicznie definiuj wait(self):
        """Block until the internal flag is true.

        If the internal flag is true on entry, return True
        immediately.  Otherwise, block until another task calls
        set() to set the flag to true, then return True.
        """
        jeśli self._value:
            zwróć Prawda

        fut = self._get_loop().create_future()
        self._waiters.append(fut)
        spróbuj:
            czekaj fut
            zwróć Prawda
        w_końcu:
            self._waiters.remove(fut)


klasa Condition(_ContextManagerMixin, mixins._LoopBoundMixin):
    """Asynchronous equivalent to threading.Condition.

    This class implements condition variable objects. A condition variable
    allows one or more tasks to wait until they are notified by another
    task.

    A new Lock object is created and used as the underlying lock.
    """

    definiuj __init__(self, lock=Nic):
        jeśli lock jest Nic:
            lock = Lock()

        self._lock = lock
        # Export the lock's locked(), acquire() and release() methods.
        self.locked = lock.locked
        self.acquire = lock.acquire
        self.release = lock.release

        self._waiters = collections.deque()

    definiuj __repr__(self):
        res = nadklasa().__repr__()
        extra = 'locked' jeśli self.locked() inaczej 'unlocked'
        jeśli self._waiters:
            extra = f'{extra}, waiters:{długość(self._waiters)}'
        zwróć f'<{res[1:-1]} [{extra}]>'

    asynchronicznie definiuj wait(self):
        """Wait until notified.

        If the calling task has not acquired the lock when this
        method is called, a RuntimeError is raised.

        This method releases the underlying lock, and then blocks
        until it is awakened by a notify() or notify_all() call for
        the same condition variable in another task.  Once
        awakened, it re-acquires the lock and returns True.

        This method may return spuriously,
        which is why the caller should always
        re-check the state and be prepared to wait() again.
        """
        jeśli nie self.locked():
            podnieś BłądWykonania('nie można czekać, gdy blokada nie została zdobyta')

        fut = self._get_loop().create_future()
        self.release()
        spróbuj:
            spróbuj:
                self._waiters.append(fut)
                spróbuj:
                    czekaj fut
                    zwróć Prawda
                w_końcu:
                    self._waiters.remove(fut)

            w_końcu:
                # Must re-acquire lock even if wait is cancelled.
                # We only catch CancelledError here, since we don't want any
                # other (fatal) errors with the future to cause us to spin.
                err = Nic
                dopóki Prawda:
                    spróbuj:
                        czekaj self.acquire()
                        przerwij
                    wyjąwszy exceptions.CancelledError jako e:
                        err = e

                jeśli err jest nie Nic:
                    spróbuj:
                        podnieś err  # Re-raise most recent exception instance.
                    w_końcu:
                        err = Nic  # Break reference cycles.
        wyjąwszy BłądPodstawowy:
            # Any error raised out of here _may_ have occurred after this Task
            # believed to have been successfully notified.
            # Make sure to notify another Task instead.  This may result
            # in a "spurious wakeup", which is allowed as part of the
            # Condition Variable protocol.
            self._notify(1)
            podnieś

    asynchronicznie definiuj wait_for(self, predicate):
        """Wait until a predicate becomes true.

        The predicate should be a callable whose result will be
        interpreted as a boolean value.  The method will repeatedly
        wait() until it evaluates to true.  The final predicate value is
        the return value.
        """
        result = predicate()
        dopóki nie result:
            czekaj self.wait()
            result = predicate()
        zwróć result

    definiuj notify(self, n=1):
        """By default, wake up one task waiting on this condition, if any.
        If the calling task has not acquired the lock when this method
        is called, a RuntimeError is raised.

        This method wakes up n of the tasks waiting for the condition
         variable; if fewer than n are waiting, they are all awoken.

        Note: an awakened task does not actually return from its
        wait() call until it can reacquire the lock. Since notify() does
        not release the lock, its caller should.
        """
        jeśli nie self.locked():
            podnieś BłądWykonania('nie można powiadamiać, gdy blokada nie została zdobyta')
        self._notify(n)

    definiuj _notify(self, n):
        idx = 0
        dla fut wewnątrz self._waiters:
            jeśli idx >= n:
                przerwij

            jeśli nie fut.done():
                idx += 1
                fut.set_result(Fałsz)

    definiuj notify_all(self):
        """Wake up all tasks waiting on this condition. This method acts
        like notify(), but wakes up all waiting tasks instead of one. If the
        calling task has not acquired the lock when this method is called,
        a RuntimeError is raised.
        """
        self.notify(długość(self._waiters))


klasa Semaphore(_ContextManagerMixin, mixins._LoopBoundMixin):
    """A Semaphore implementation.

    A semaphore manages an internal counter which is decremented by each
    acquire() call and incremented by each release() call.  The counter
    can never go below zero; when acquire() finds that it is zero, it
    blocks, waiting until some other thread calls release().

    Semaphores also support the context management protocol.

    The optional argument gives the initial value for the internal
    counter; it defaults to 1. If the value given is less than 0,
    ValueError is raised.
    """

    definiuj __init__(self, value=1):
        jeśli value < 0:
            podnieś BłądWartości("wartość początkowa Semaphore musi wynosić >= 0")
        self._waiters = Nic
        self._value = value

    definiuj __repr__(self):
        res = nadklasa().__repr__()
        extra = 'locked' jeśli self.locked() inaczej f'unlocked, value:{self._value}'
        jeśli self._waiters:
            extra = f'{extra}, waiters:{długość(self._waiters)}'
        zwróć f'<{res[1:-1]} [{extra}]>'

    definiuj locked(self):
        """Returns True if semaphore cannot be acquired immediately."""
        # Due to state, or FIFO rules (must allow others to run first).
        zwróć self._value == 0 albo (
            którakolwiek(nie w.cancelled() dla w wewnątrz (self._waiters albo ())))

    asynchronicznie definiuj acquire(self):
        """Acquire a semaphore.

        If the internal counter is larger than zero on entry,
        decrement it by one and return True immediately.  If it is
        zero on entry, block, waiting until some other task has
        called release() to make it larger than 0, and then return
        True.
        """
        jeśli nie self.locked():
            # Maintain FIFO, wait for others to start even if _value > 0.
            self._value -= 1
            zwróć Prawda

        jeśli self._waiters jest Nic:
            self._waiters = collections.deque()
        fut = self._get_loop().create_future()
        self._waiters.append(fut)

        spróbuj:
            spróbuj:
                czekaj fut
            w_końcu:
                self._waiters.remove(fut)
        wyjąwszy exceptions.CancelledError:
            # Currently the only exception designed be able to occur here.
            jeśli fut.done() oraz nie fut.cancelled():
                # Our Future was successfully set to True via _wake_up_next(),
                # but we are not about to successfully acquire(). Therefore we
                # must undo the bookkeeping already done and attempt to wake
                # up someone else.
                self._value += 1
            podnieś

        w_końcu:
            # New waiters may have arrived but had to wait due to FIFO.
            # Wake up as many as are allowed.
            dopóki self._value > 0:
                jeśli nie self._wake_up_next():
                    przerwij  # There was no-one to wake up.
        zwróć Prawda

    definiuj release(self):
        """Release a semaphore, incrementing the internal counter by one.

        When it was zero on entry and another task is waiting for it to
        become larger than zero again, wake up that task.
        """
        self._value += 1
        self._wake_up_next()

    definiuj _wake_up_next(self):
        """Wake up the first waiter that isn't done."""
        jeśli nie self._waiters:
            zwróć Fałsz

        dla fut wewnątrz self._waiters:
            jeśli nie fut.done():
                self._value -= 1
                fut.set_result(Prawda)
                # `fut` is now `done()` and not `cancelled()`.
                zwróć Prawda
        zwróć Fałsz


klasa BoundedSemaphore(Semaphore):
    """A bounded semaphore implementation.

    This raises ValueError in release() if it would increase the value
    above the initial value.
    """

    definiuj __init__(self, value=1):
        self._bound_value = value
        nadklasa().__init__(value)

    definiuj release(self):
        jeśli self._value >= self._bound_value:
            podnieś BłądWartości('BoundedSemaphore zwolniony zbyt wiele razy')
        nadklasa().release()



klasa _BarrierState(enum.Enum):
    FILLING = 'filling'
    DRAINING = 'draining'
    RESETTING = 'resetting'
    BROKEN = 'broken'


klasa Barrier(mixins._LoopBoundMixin):
    """Asyncio equivalent to threading.Barrier

    Implements a Barrier primitive.
    Useful for synchronizing a fixed number of tasks at known synchronization
    points. Tasks block on 'wait()' and are simultaneously awoken once they
    have all made their call.
    """

    definiuj __init__(self, parties):
        """Create a barrier, initialised to 'parties' tasks."""
        jeśli parties < 1:
            podnieś BłądWartości('parties musi wynosić >= 1')

        self._cond = Condition() # notify all tasks when state changes

        self._parties = parties
        self._state = _BarrierState.FILLING
        self._count = 0       # count tasks in Barrier
        # index number returned when barrier drains
        self._index = self._parties - 1

    definiuj __repr__(self):
        res = nadklasa().__repr__()
        extra = f'{self._state.value}'
        jeśli nie self.broken:
            extra += f', waiters:{self.n_waiting}/{self.parties}'
        zwróć f'<{res[1:-1]} [{extra}]>'

    asynchronicznie definiuj __aenter__(self):
        # wait for the barrier reaches the parties number
        # when start draining release and return index of waited task
        zwróć czekaj self.wait()

    asynchronicznie definiuj __aexit__(self, *args):
        pomiń

    asynchronicznie definiuj wait(self):
        """Wait for the barrier.

        When the specified number of tasks have started waiting, they are
        all simultaneously awoken.
        Returns an unique and individual index number from 0 to 'parties-1'.
        """
        asynchronicznie przy self._cond:
            czekaj self._block() # Block while the barrier drains or resets.
            spróbuj:
                self._count += 1
                jeśli self._count == self._parties:
                    # We release the barrier
                    czekaj self._release()
                inaczej:
                    czekaj self._wait()
                index = self._index
                self._index = (self._index + 1) % self._parties
                zwróć index
            w_końcu:
                self._count -= 1
                # Wake up any tasks waiting for barrier to drain.
                self._exit()

    asynchronicznie definiuj _block(self):
        # Block until the barrier is ready for us,
        # or raise an exception if it is broken.
        #
        # It is draining or resetting, wait until done
        # unless a CancelledError occurs
        czekaj self._cond.wait_for(
            lambda: self._state nie wewnątrz (
                _BarrierState.DRAINING, _BarrierState.RESETTING
            )
        )

        # see if the barrier is in a broken state
        jeśli self._state jest _BarrierState.BROKEN:
            podnieś exceptions.BrokenBarrierError("bariera przerwana")

    asynchronicznie definiuj _release(self):
        # Release the tasks waiting in the barrier.

        # Enter draining state.
        # Next waiting tasks will be blocked until the end of draining.
        self._state = _BarrierState.DRAINING
        self._cond.notify_all()

    asynchronicznie definiuj _wait(self):
        # Wait in the barrier until we are released. Raise an exception
        # if the barrier is reset or broken.

        # wait for end of filling
        # unless a CancelledError occurs
        czekaj self._cond.wait_for(lambda: self._state jest nie _BarrierState.FILLING)

        jeśli self._state wewnątrz (_BarrierState.BROKEN, _BarrierState.RESETTING):
            podnieś exceptions.BrokenBarrierError("bariera przerwana lub zresetowana")

    definiuj _exit(self):
        # If we are the last tasks to exit the barrier, signal any tasks
        # waiting for the barrier to drain.
        jeśli self._count == 0:
            jeśli self._state wewnątrz (_BarrierState.RESETTING, _BarrierState.DRAINING):
                self._state = _BarrierState.FILLING
                self._index = self._parties - 1
            self._cond.notify_all()

    asynchronicznie definiuj reset(self):
        """Reset the barrier to the initial state.

        Any tasks currently waiting will get the BrokenBarrier exception
        raised.
        """
        asynchronicznie przy self._cond:
            jeśli self._count > 0:
                jeśli self._state jest nie _BarrierState.RESETTING:
                    #reset the barrier, waking up tasks
                    self._state = _BarrierState.RESETTING
            inaczej:
                self._state = _BarrierState.FILLING
                self._index = self._parties - 1
            self._cond.notify_all()

    asynchronicznie definiuj abort(self):
        """Place the barrier into a 'broken' state.

        Useful in case of error.  Any currently waiting tasks and tasks
        attempting to 'wait()' will have BrokenBarrierError raised.
        """
        asynchronicznie przy self._cond:
            self._state = _BarrierState.BROKEN
            self._cond.notify_all()

    @właściwość
    definiuj parties(self):
        """Return the number of tasks required to trip the barrier."""
        zwróć self._parties

    @właściwość
    definiuj n_waiting(self):
        """Return the number of tasks currently waiting at the barrier."""
        jeśli self._state jest _BarrierState.FILLING:
            zwróć self._count
        zwróć 0

    @właściwość
    definiuj broken(self):
        """Return True if the barrier is in a broken state."""
        zwróć self._state jest _BarrierState.BROKEN
