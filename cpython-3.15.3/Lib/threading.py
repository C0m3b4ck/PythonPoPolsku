"""Thread module emulating a subset of Java's threading model."""

importuj os jako _os
importuj sys jako _sys
importuj _thread
importuj _contextvars

od time importuj monotonic jako _time
od _weakrefset importuj WeakSet
od itertools importuj count jako _count
spróbuj:
    od _collections importuj deque jako _deque
wyjąwszy BłądImportu:
    od collections importuj deque jako _deque

# Note regarding PEP 8 compliant names
#  This threading model was originally inspired by Java, and inherited
# the convention of camelCase function and method names from that
# language. Those original names are not in any imminent danger of
# being deprecated (even for Py3k),so this module provides them as an
# alias for the PEP 8 compliant names
# Note that using the new PEP 8 compliant names facilitates substitution
# with the multiprocessing module, which doesn't provide the old
# Java inspired names.

__all__ = ['get_ident', 'active_count', 'Condition', 'current_thread',
           'enumerate', 'main_thread', 'TIMEOUT_MAX',
           'Event', 'Lock', 'RLock', 'Semaphore', 'BoundedSemaphore', 'Thread',
           'Barrier', 'BrokenBarrierError', 'Timer', 'ThreadError',
           'setprofile', 'settrace', 'local', 'stack_size',
           'excepthook', 'ExceptHookArgs', 'gettrace', 'getprofile',
           'serialize_iterator', 'synchronized_iterator', 'concurrent_tee',
           'setprofile_all_threads','settrace_all_threads']

# Rename some stuff so "from threading import *" is safe
_start_joinable_thread = _thread.start_joinable_thread
_daemon_threads_allowed = _thread.daemon_threads_allowed
_allocate_lock = _thread.allocate_lock
_LockType = _thread.LockType
_thread_shutdown = _thread._shutdown
_make_thread_handle = _thread._make_thread_handle
_ThreadHandle = _thread._ThreadHandle
get_ident = _thread.get_ident
_get_main_thread_ident = _thread._get_main_thread_ident
_is_main_interpreter = _thread._is_main_interpreter
spróbuj:
    get_native_id = _thread.get_native_id
    _HAVE_THREAD_NATIVE_ID = Prawda
    __all__.append('get_native_id')
wyjąwszy BłądAtrybutu:
    _HAVE_THREAD_NATIVE_ID = Fałsz
spróbuj:
    _set_name = _thread.set_name
wyjąwszy BłądAtrybutu:
    _set_name = Nic
ThreadError = _thread.error
spróbuj:
    _CRLock = _thread.RLock
wyjąwszy BłądAtrybutu:
    _CRLock = Nic
TIMEOUT_MAX = _thread.TIMEOUT_MAX
usuń _thread

# get thread-local implementation, either from the thread
# module, or from the python fallback

spróbuj:
    od _thread importuj _local jako local
wyjąwszy BłądImportu:
    od _threading_local importuj local

# Support for profile and trace hooks

_profile_hook = Nic
_trace_hook = Nic

definiuj setprofile(func):
    """Set a profile function for all threads started from the threading module.

    The func will be passed to sys.setprofile() for each thread, before its
    run() method is called.
    """
    globalnie _profile_hook
    _profile_hook = func

definiuj setprofile_all_threads(func):
    """Set a profile function for all threads started from the threading module
    and all Python threads that are currently executing.

    The func will be passed to sys.setprofile() for each thread, before its
    run() method is called.
    """
    setprofile(func)
    _sys._setprofileallthreads(func)

definiuj getprofile():
    """Get the profiler function as set by threading.setprofile()."""
    zwróć _profile_hook

definiuj settrace(func):
    """Set a trace function for all threads started from the threading module.

    The func will be passed to sys.settrace() for each thread, before its run()
    method is called.
    """
    globalnie _trace_hook
    _trace_hook = func

definiuj settrace_all_threads(func):
    """Set a trace function for all threads started from the threading module
    and all Python threads that are currently executing.

    The func will be passed to sys.settrace() for each thread, before its run()
    method is called.
    """
    settrace(func)
    _sys._settraceallthreads(func)

definiuj gettrace():
    """Get the trace function as set by threading.settrace()."""
    zwróć _trace_hook

# Synchronization classes

Lock = _LockType

definiuj RLock():
    """Factory function that returns a new reentrant lock.

    A reentrant lock must be released by the thread that acquired it. Once a
    thread has acquired a reentrant lock, the same thread may acquire it again
    without blocking; the thread must release it once for each time it has
    acquired it.

    """
    jeśli _CRLock jest Nic:
        zwróć _PyRLock()
    zwróć _CRLock()

klasa _RLock:
    """This class implements reentrant lock objects.

    A reentrant lock must be released by the thread that acquired it. Once a
    thread has acquired a reentrant lock, the same thread may acquire it
    again without blocking; the thread must release it once for each time it
    has acquired it.

    """

    definiuj __init__(self):
        self._block = _allocate_lock()
        self._owner = Nic
        self._count = 0

    definiuj __repr__(self):
        owner = self._owner
        spróbuj:
            owner = _active[owner].name
        wyjąwszy BłądKlucza:
            pomiń
        zwróć "<%s %s.%s object owner=%r count=%d at %s>" % (
            "locked" jeśli self.locked() inaczej "unlocked",
            self.__class__.__module__,
            self.__class__.__qualname__,
            owner,
            self._count,
            szesnastkowo(identyfikator(self))
        )

    definiuj _at_fork_reinit(self):
        self._block._at_fork_reinit()
        self._owner = Nic
        self._count = 0

    definiuj acquire(self, blocking=Prawda, timeout=-1):
        """Acquire a lock, blocking or non-blocking.

        When invoked without arguments: if this thread already owns the lock,
        increment the recursion level by one, and return immediately. Otherwise,
        if another thread owns the lock, block until the lock is unlocked. Once
        the lock is unlocked (not owned by any thread), then grab ownership, set
        the recursion level to one, and return. If more than one thread is
        blocked waiting until the lock is unlocked, only one at a time will be
        able to grab ownership of the lock. There is no return value in this
        case.

        When invoked with the blocking argument set to true, do the same thing
        as when called without arguments, and return true.

        When invoked with the blocking argument set to false, do not block. If a
        call without an argument would block, return false immediately;
        otherwise, do the same thing as when called without arguments, and
        return true.

        When invoked with the floating-point timeout argument set to a positive
        value, block for at most the number of seconds specified by timeout
        and as long as the lock cannot be acquired.  Return true if the lock has
        been acquired, false if the timeout has elapsed.

        """
        me = get_ident()
        jeśli self._owner == me:
            self._count += 1
            zwróć 1
        rc = self._block.acquire(blocking, timeout)
        jeśli rc:
            self._owner = me
            self._count = 1
        zwróć rc

    __enter__ = acquire

    definiuj release(self):
        """Release a lock, decrementing the recursion level.

        If after the decrement it is zero, reset the lock to unlocked (not owned
        by any thread), and if any other threads are blocked waiting for the
        lock to become unlocked, allow exactly one of them to proceed. If after
        the decrement the recursion level is still nonzero, the lock remains
        locked and owned by the calling thread.

        Only call this method when the calling thread owns the lock. A
        RuntimeError is raised if this method is called when the lock is
        unlocked.

        There is no return value.

        """
        jeśli self._owner != get_ident():
            podnieś BłądWykonania("nie można zwolnić blokady, która nie została zdobyta")
        self._count = count = self._count - 1
        jeśli nie count:
            self._owner = Nic
            self._block.release()

    definiuj __exit__(self, t, v, tb):
        self.release()

    definiuj locked(self):
        """Return whether this object is locked."""
        zwróć self._block.locked()

    # Internal methods used by condition variables

    definiuj _acquire_restore(self, state):
        self._block.acquire()
        self._count, self._owner = state

    definiuj _release_save(self):
        jeśli self._count == 0:
            podnieś BłądWykonania("nie można zwolnić blokady, która nie została zdobyta")
        count = self._count
        self._count = 0
        owner = self._owner
        self._owner = Nic
        self._block.release()
        zwróć (count, owner)

    definiuj _is_owned(self):
        zwróć self._owner == get_ident()

    # Internal method used for reentrancy checks

    definiuj _recursion_count(self):
        jeśli self._owner != get_ident():
            zwróć 0
        zwróć self._count

_PyRLock = _RLock


klasa Condition:
    """Class that implements a condition variable.

    A condition variable allows one or more threads to wait until they are
    notified by another thread.

    If the lock argument is given and not None, it must be a Lock or RLock
    object, and it is used as the underlying lock. Otherwise, a new RLock object
    is created and used as the underlying lock.

    """

    definiuj __init__(self, lock=Nic):
        jeśli lock jest Nic:
            lock = RLock()
        self._lock = lock
        # Export the lock's acquire(), release(), and locked() methods
        self.acquire = lock.acquire
        self.release = lock.release
        self.locked = lock.locked
        # If the lock defines _release_save() and/or _acquire_restore(),
        # these override the default implementations (which just call
        # release() and acquire() on the lock).  Ditto for _is_owned().
        jeśli ma_atrybut(lock, '_release_save'):
            self._release_save = lock._release_save
        jeśli ma_atrybut(lock, '_acquire_restore'):
            self._acquire_restore = lock._acquire_restore
        jeśli ma_atrybut(lock, '_is_owned'):
            self._is_owned = lock._is_owned
        self._waiters = _deque()

    definiuj _at_fork_reinit(self):
        self._lock._at_fork_reinit()
        self._waiters.clear()

    definiuj __enter__(self):
        zwróć self._lock.__enter__()

    definiuj __exit__(self, *args):
        zwróć self._lock.__exit__(*args)

    definiuj __repr__(self):
        zwróć "<Condition(%s, %d)>" % (self._lock, długość(self._waiters))

    definiuj _release_save(self):
        self._lock.release()           # No state to save

    definiuj _acquire_restore(self, x):
        self._lock.acquire()           # Ignore saved state

    definiuj _is_owned(self):
        # Return True if lock is owned by current_thread.
        # This method is called only if _lock doesn't have _is_owned().
        jeśli self._lock.acquire(Fałsz):
            self._lock.release()
            zwróć Fałsz
        inaczej:
            zwróć Prawda

    definiuj wait(self, timeout=Nic):
        """Wait until notified or until a timeout occurs.

        If the calling thread has not acquired the lock when this method is
        called, a RuntimeError is raised.

        This method releases the underlying lock, and then blocks until it is
        awakened by a notify() or notify_all() call for the same condition
        variable in another thread, or until the optional timeout occurs. Once
        awakened or timed out, it re-acquires the lock and returns.

        When the timeout argument is present and not None, it should be a
        floating-point number specifying a timeout for the operation in seconds
        (or fractions thereof).

        When the underlying lock is an RLock, it is not released using its
        release() method, since this may not actually unlock the lock when it
        was acquired multiple times recursively. Instead, an internal interface
        of the RLock class is used, which really unlocks it even when it has
        been recursively acquired several times. Another internal interface is
        then used to restore the recursion level when the lock is reacquired.

        """
        jeśli nie self._is_owned():
            podnieś BłądWykonania("nie można czekać, gdy blokada nie została zdobyta")
        waiter = _allocate_lock()
        waiter.acquire()
        self._waiters.append(waiter)
        saved_state = self._release_save()
        gotit = Fałsz
        spróbuj:    # restore state no matter what (e.g., KeyboardInterrupt)
            jeśli timeout jest Nic:
                waiter.acquire()
                gotit = Prawda
            inaczej:
                jeśli timeout <= 0:
                    gotit = waiter.acquire(Fałsz)
                inaczej:
                    # A NaN timeout is rejected by acquire().
                    gotit = waiter.acquire(Prawda, timeout)
            zwróć gotit
        w_końcu:
            self._acquire_restore(saved_state)
            jeśli nie gotit:
                spróbuj:
                    self._waiters.remove(waiter)
                wyjąwszy BłądWartości:
                    pomiń

    definiuj wait_for(self, predicate, timeout=Nic):
        """Wait until a condition evaluates to True.

        predicate should be a callable which result will be interpreted as a
        boolean value.  A timeout may be provided giving the maximum time to
        wait.

        """
        endtime = Nic
        waittime = timeout
        result = predicate()
        dopóki nie result:
            jeśli waittime jest nie Nic:
                jeśli endtime jest Nic:
                    endtime = _time() + waittime
                inaczej:
                    waittime = endtime - _time()
                    jeśli waittime <= 0:
                        przerwij
            self.wait(waittime)
            result = predicate()
        zwróć result

    definiuj notify(self, n=1):
        """Wake up one or more threads waiting on this condition, if any.

        If the calling thread has not acquired the lock when this method is
        called, a RuntimeError is raised.

        This method wakes up at most n of the threads waiting for the condition
        variable; it is a no-op if no threads are waiting.

        """
        jeśli nie self._is_owned():
            podnieś BłądWykonania("nie można powiadamiać, gdy blokada nie została zdobyta")
        waiters = self._waiters
        dopóki waiters oraz n > 0:
            waiter = waiters[0]
            spróbuj:
                waiter.release()
            wyjąwszy BłądWykonania:
                # gh-92530: The previous call of notify() released the lock,
                # but was interrupted before removing it from the queue.
                # It can happen if a signal handler raises an exception,
                # like CTRL+C which raises KeyboardInterrupt.
                pomiń
            inaczej:
                n -= 1
            spróbuj:
                waiters.remove(waiter)
            wyjąwszy BłądWartości:
                pomiń

    definiuj notify_all(self):
        """Wake up all threads waiting on this condition.

        If the calling thread has not acquired the lock when this method
        is called, a RuntimeError is raised.

        """
        self.notify(długość(self._waiters))

    definiuj notifyAll(self):
        """Wake up all threads waiting on this condition.

        This method is deprecated, use notify_all() instead.

        """
        importuj warnings
        warnings.warn('notifyAll() is deprecated, use notify_all() instead',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        self.notify_all()


klasa Semaphore:
    """This class implements semaphore objects.

    Semaphores manage a counter representing the number of release() calls minus
    the number of acquire() calls, plus an initial value. The acquire() method
    blocks if necessary until it can return without making the counter
    negative. If not given, value defaults to 1.

    """

    # After Tim Peters' semaphore class, but not quite the same (no maximum)

    definiuj __init__(self, value=1):
        jeśli value < 0:
            podnieś BłądWartości("wartość początkowa semafora musi być >= 0")
        self._cond = Condition(Lock())
        self._value = value

    definiuj __repr__(self):
        cls = self.__class__
        zwróć (f"<{cls.__module__}.{cls.__qualname__} at {identyfikator(self):#x}:"
                f" value={self._value}>")

    definiuj acquire(self, blocking=Prawda, timeout=Nic):
        """Acquire a semaphore, decrementing the internal counter by one.

        When invoked without arguments: if the internal counter is larger than
        zero on entry, decrement it by one and return immediately. If it is zero
        on entry, block, waiting until some other thread has called release() to
        make it larger than zero. This is done with proper interlocking so that
        if multiple acquire() calls are blocked, release() will wake exactly one
        of them up. The implementation may pick one at random, so the order in
        which blocked threads are awakened should not be relied on. There is no
        return value in this case.

        When invoked with blocking set to true, do the same thing as when called
        without arguments, and return true.

        When invoked with blocking set to false, do not block. If a call without
        an argument would block, return false immediately; otherwise, do the
        same thing as when called without arguments, and return true.

        When invoked with a timeout other than None, it will block for at
        most timeout seconds.  If acquire does not complete successfully in
        that interval, return false.  Return true otherwise.

        """
        jeśli nie blocking oraz timeout jest nie Nic:
            podnieś BłądWartości("nie można podać timeout dla nieblokującego acquire")
        rc = Fałsz
        endtime = Nic
        przy self._cond:
            dopóki self._value == 0:
                jeśli nie blocking:
                    przerwij
                jeśli timeout jest nie Nic:
                    jeśli endtime jest Nic:
                        endtime = _time() + timeout
                    inaczej:
                        timeout = endtime - _time()
                        jeśli timeout <= 0:
                            przerwij
                self._cond.wait(timeout)
            inaczej:
                self._value -= 1
                rc = Prawda
        zwróć rc

    __enter__ = acquire

    definiuj release(self, n=1):
        """Release a semaphore, incrementing the internal counter by one or more.

        When the counter is zero on entry and another thread is waiting for it
        to become larger than zero again, wake up that thread.

        """
        jeśli n < 1:
            podnieś BłądWartości('n musi wynosić co najmniej 1')
        przy self._cond:
            self._value += n
            self._cond.notify(n)

    definiuj __exit__(self, t, v, tb):
        self.release()


klasa BoundedSemaphore(Semaphore):
    """Implements a bounded semaphore.

    A bounded semaphore checks to make sure its current value doesn't exceed its
    initial value. If it does, ValueError is raised. In most situations
    semaphores are used to guard resources with limited capacity.

    If the semaphore is released too many times it's a sign of a bug. If not
    given, value defaults to 1.

    Like regular semaphores, bounded semaphores manage a counter representing
    the number of release() calls minus the number of acquire() calls, plus an
    initial value. The acquire() method blocks if necessary until it can return
    without making the counter negative. If not given, value defaults to 1.

    """

    definiuj __init__(self, value=1):
        nadklasa().__init__(value)
        self._initial_value = value

    definiuj __repr__(self):
        cls = self.__class__
        zwróć (f"<{cls.__module__}.{cls.__qualname__} at {identyfikator(self):#x}:"
                f" value={self._value}/{self._initial_value}>")

    definiuj release(self, n=1):
        """Release a semaphore, incrementing the internal counter by one or more.

        When the counter is zero on entry and another thread is waiting for it
        to become larger than zero again, wake up that thread.

        If the number of releases exceeds the number of acquires,
        raise a ValueError.

        """
        jeśli n < 1:
            podnieś BłądWartości('n musi wynosić co najmniej 1')
        przy self._cond:
            jeśli self._value + n > self._initial_value:
                podnieś BłądWartości("semafór zwolniony zbyt wiele razy")
            self._value += n
            self._cond.notify(n)


klasa Event:
    """Class implementing event objects.

    Events manage a flag that can be set to true with the set() method and reset
    to false with the clear() method. The wait() method blocks until the flag is
    true.  The flag is initially false.

    """

    # After Tim Peters' event class (without is_posted())

    definiuj __init__(self):
        self._cond = Condition(Lock())
        self._flag = Fałsz

    definiuj __repr__(self):
        cls = self.__class__
        status = 'set' jeśli self._flag inaczej 'unset'
        zwróć f"<{cls.__module__}.{cls.__qualname__} at {identyfikator(self):#x}: {status}>"

    definiuj _at_fork_reinit(self):
        # Private method called by Thread._after_fork()
        self._cond._at_fork_reinit()

    definiuj is_set(self):
        """Return true if and only if the internal flag is true."""
        zwróć self._flag

    definiuj isSet(self):
        """Return true if and only if the internal flag is true.

        This method is deprecated, use is_set() instead.

        """
        importuj warnings
        warnings.warn('isSet() is deprecated, use is_set() instead',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć self.is_set()

    definiuj set(self):
        """Set the internal flag to true.

        All threads waiting for it to become true are awakened. Threads
        that call wait() once the flag is true will not block at all.

        """
        przy self._cond:
            self._flag = Prawda
            self._cond.notify_all()

    definiuj clear(self):
        """Reset the internal flag to false.

        Subsequently, threads calling wait() will block until set() is called to
        set the internal flag to true again.

        """
        przy self._cond:
            self._flag = Fałsz

    definiuj wait(self, timeout=Nic):
        """Block until the internal flag is true.

        If the internal flag is true on entry, return immediately. Otherwise,
        block until another thread calls set() to set the flag to true, or until
        the optional timeout occurs.

        When the timeout argument is present and not None, it should be a
        floating-point number specifying a timeout for the operation in seconds
        (or fractions thereof).

        This method returns the internal flag on exit, so it will always return
        ``True`` except if a timeout is given and the operation times out, when
        it will return ``False``.

        """
        przy self._cond:
            signaled = self._flag
            jeśli nie signaled:
                signaled = self._cond.wait(timeout)
            zwróć signaled


# A barrier class.  Inspired in part by the pthread_barrier_* api and
# the CyclicBarrier class from Java.  See
# http://sourceware.org/pthreads-win32/manual/pthread_barrier_init.html and
# http://java.sun.com/j2se/1.5.0/docs/api/java/util/concurrent/
#        CyclicBarrier.html
# for information.
# We maintain two main states, 'filling' and 'draining' enabling the barrier
# to be cyclic.  Threads are not allowed into it until it has fully drained
# since the previous cycle.  In addition, a 'resetting' state exists which is
# similar to 'draining' except that threads leave with a BrokenBarrierError,
# and a 'broken' state in which all threads get the exception.
klasa Barrier:
    """Implements a Barrier.

    Useful for synchronizing a fixed number of threads at known synchronization
    points.  Threads block on 'wait()' and are simultaneously awoken once they
    have all made that call.

    """

    definiuj __init__(self, parties, action=Nic, timeout=Nic):
        """Create a barrier, initialised to 'parties' threads.

        'action' is a callable which, when supplied, will be called by one of
        the threads after they have all entered the barrier and just prior to
        releasing them all. If a 'timeout' is provided, it is used as the
        default for all subsequent 'wait()' calls.

        """
        jeśli parties < 1:
            podnieś BłądWartości("parties musi wynosić >= 1")
        self._cond = Condition(Lock())
        self._action = action
        self._timeout = timeout
        self._parties = parties
        self._state = 0  # 0 filling, 1 draining, -1 resetting, -2 broken
        self._count = 0

    definiuj __repr__(self):
        cls = self.__class__
        jeśli self.broken:
            zwróć f"<{cls.__module__}.{cls.__qualname__} at {identyfikator(self):#x}: broken>"
        zwróć (f"<{cls.__module__}.{cls.__qualname__} at {identyfikator(self):#x}:"
                f" waiters={self.n_waiting}/{self.parties}>")

    definiuj wait(self, timeout=Nic):
        """Wait for the barrier.

        When the specified number of threads have started waiting, they are all
        simultaneously awoken. If an 'action' was provided for the barrier, one
        of the threads will have executed that callback prior to returning.
        Returns an individual index number from 0 to 'parties-1'.

        """
        jeśli timeout jest Nic:
            timeout = self._timeout
        przy self._cond:
            self._enter() # Block while the barrier drains.
            index = self._count
            self._count += 1
            spróbuj:
                jeśli index + 1 == self._parties:
                    # We release the barrier
                    self._release()
                inaczej:
                    # We wait until someone releases us
                    self._wait(timeout)
                zwróć index
            w_końcu:
                self._count -= 1
                # Wake up any threads waiting for barrier to drain.
                self._exit()

    # Block until the barrier is ready for us, or raise an exception
    # if it is broken.
    definiuj _enter(self):
        dopóki self._state wewnątrz (-1, 1):
            # It is draining or resetting, wait until done
            self._cond.wait()
        #see if the barrier is in a broken state
        jeśli self._state < 0:
            podnieś BrokenBarrierError
        zapewnij self._state == 0

    # Optionally run the 'action' and release the threads waiting
    # in the barrier.
    definiuj _release(self):
        spróbuj:
            jeśli self._action:
                self._action()
            # enter draining state
            self._state = 1
            self._cond.notify_all()
        wyjąwszy:
            #an exception during the _action handler.  Break and reraise
            self._break()
            podnieś

    # Wait in the barrier until we are released.  Raise an exception
    # if the barrier is reset or broken.
    definiuj _wait(self, timeout):
        jeśli nie self._cond.wait_for(lambda : self._state != 0, timeout):
            #timed out.  Break the barrier
            self._break()
            podnieś BrokenBarrierError
        jeśli self._state < 0:
            podnieś BrokenBarrierError
        zapewnij self._state == 1

    # If we are the last thread to exit the barrier, signal any threads
    # waiting for the barrier to drain.
    definiuj _exit(self):
        jeśli self._count == 0:
            jeśli self._state wewnątrz (-1, 1):
                #resetting or draining
                self._state = 0
                self._cond.notify_all()

    definiuj reset(self):
        """Reset the barrier to the initial state.

        Any threads currently waiting will get the BrokenBarrier exception
        raised.

        """
        przy self._cond:
            jeśli self._count > 0:
                jeśli self._state == 0:
                    #reset the barrier, waking up threads
                    self._state = -1
                albo_jeśli self._state == -2:
                    #was broken, set it to reset state
                    #which clears when the last thread exits
                    self._state = -1
            inaczej:
                self._state = 0
            self._cond.notify_all()

    definiuj abort(self):
        """Place the barrier into a 'broken' state.

        Useful in case of error.  Any currently waiting threads and threads
        attempting to 'wait()' will have BrokenBarrierError raised.

        """
        przy self._cond:
            self._break()

    definiuj _break(self):
        # An internal error was detected.  The barrier is set to
        # a broken state all parties awakened.
        self._state = -2
        self._cond.notify_all()

    @właściwość
    definiuj parties(self):
        """Return the number of threads required to trip the barrier."""
        zwróć self._parties

    @właściwość
    definiuj n_waiting(self):
        """Return the number of threads currently waiting at the barrier."""
        # We don't need synchronization here since this is an ephemeral result
        # anyway.  It returns the correct value in the steady state.
        jeśli self._state == 0:
            zwróć self._count
        zwróć 0

    @właściwość
    definiuj broken(self):
        """Return True if the barrier is in a broken state."""
        zwróć self._state == -2

# exception raised by the Barrier class
klasa BrokenBarrierError(BłądWykonania):
    pomiń


## Synchronization tools for iterators #####################

klasa serialize_iterator:
    """Wrap a non-concurrent iterator with a lock to enforce sequential access.

    Applies a non-reentrant lock around calls to __next__.  If the
    wrapped iterator also defines send(), throw(), or close(), those
    calls are serialized as well.

    Allows iterator and generator instances to be shared by multiple consumer
    threads.

    For example, itertools.count does not make thread-safe instances,
    but that is easily fixed with:

        atomic_counter = serialize_iterator(itertools.count())

    """

    __slots__ = ('_iterator', '_lock')

    definiuj __init__(self, iterable):
        self._iterator = iterator(iterable)
        self._lock = Lock()

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        przy self._lock:
            zwróć następny(self._iterator)

    definiuj send(self, value, /):
        """Send a value to a generator.

        Raises AttributeError if not a generator.
        """
        przy self._lock:
            zwróć self._iterator.send(value)

    definiuj throw(self, *args):
        """Call throw() on a generator.

        Raises AttributeError if not a generator.
        """
        przy self._lock:
            zwróć self._iterator.throw(*args)

    definiuj close(self):
        """Call close() on a generator.

        Raises AttributeError if not a generator.
        """
        przy self._lock:
            zwróć self._iterator.close()


definiuj synchronized_iterator(func):
    """Wrap an iterator-returning callable to make its iterators thread-safe.

    Existing itertools and more-itertools can be wrapped so that their
    iterator instances are serialized.

    For example, itertools.count does not make thread-safe instances,
    but that is easily fixed with:

        atomic_counter = synchronized_iterator(itertools.count)

    Can also be used as a decorator for generator function definitions
    so that the generator instances are serialized::

        import time

        @synchronized_iterator
        def enumerate_and_timestamp(iterable):
            for count, value in enumerate(iterable):
                yield count, time.time_ns(), value

    """

    od functools importuj wraps

    @wraps(func)
    definiuj inner(*args, **kwargs):
        iterator = func(*args, **kwargs)
        zwróć serialize_iterator(iterator)

    zwróć inner


definiuj concurrent_tee(iterable, n=2):
    """Variant of itertools.tee() but with guaranteed threading semantics.

    Takes a non-threadsafe iterator as an input and creates concurrent
    tee objects for other threads to have reliable independent copies of
    the data stream.

    The new iterators are only thread-safe if consumed within a single thread.
    To share just one of the new iterators across multiple threads, wrap it
    with threading.serialize_iterator().
    """

    jeśli n < 0:
        podnieś BłądWartości("n musi być nieujemną liczbą całkowitą")
    jeśli n == 0:
        zwróć ()
    iterator = _concurrent_tee(iterable)
    result = [iterator]
    dla _ wewnątrz zakres(n - 1):
        result.append(_concurrent_tee(iterator))
    zwróć krotka(result)


klasa _concurrent_tee:
    __slots__ = ('iterator', 'link', 'lock')

    definiuj __init__(self, iterable):
        jeśli jest_instancją(iterable, _concurrent_tee):
            self.iterator = iterable.iterator
            self.link = iterable.link
            self.lock = iterable.lock
        inaczej:
            self.iterator = iterator(iterable)
            self.link = [Nic, Nic]
            self.lock = Lock()

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        link = self.link
        jeśli link[1] jest Nic:
            przy self.lock:
                jeśli link[1] jest Nic:
                    link[0] = następny(self.iterator)
                    link[1] = [Nic, Nic]
        value, self.link = link
        zwróć value

############################################################


# Helper to generate new thread names
_counter = _count(1).__next__
definiuj _newname(name_template):
    zwróć name_template % _counter()

# Active thread administration.
#
# bpo-44422: Use a reentrant lock to allow reentrant calls to functions like
# threading.enumerate().
_active_limbo_lock = RLock()
_active = {}    # maps thread id to Thread object
_limbo = {}
_dangling = WeakSet()


# Main class for threads

klasa Thread:
    """A class that represents a thread of control.

    This class can be safely subclassed in a limited fashion. There are two ways
    to specify the activity: by passing a callable object to the constructor, or
    by overriding the run() method in a subclass.

    """

    _initialized = Fałsz

    definiuj __init__(self, group=Nic, target=Nic, name=Nic,
                 args=(), kwargs=Nic, *, daemon=Nic, context=Nic):
        """This constructor should always be called with keyword arguments. Arguments are:

        *group* should be None; reserved for future extension when a ThreadGroup
        class is implemented.

        *target* is the callable object to be invoked by the run()
        method. Defaults to None, meaning nothing is called.

        *name* is the thread name. By default, a unique name is constructed of
        the form "Thread-N" where N is a small decimal number.

        *args* is a list or tuple of arguments for the target invocation. Defaults to ().

        *kwargs* is a dictionary of keyword arguments for the target
        invocation. Defaults to {}.

        *context* is the contextvars.Context value to use for the thread.
        The default value is None, which means to check
        sys.flags.thread_inherit_context.  If that flag is true, use a copy
        of the context of the caller.  If false, use an empty context.  To
        explicitly start with an empty context, pass a new instance of
        contextvars.Context().  To explicitly start with a copy of the current
        context, pass the value from contextvars.copy_context().

        If a subclass overrides the constructor, it must make sure to invoke
        the base class constructor (Thread.__init__()) before doing anything
        else to the thread.

        """
        zapewnij group jest Nic, "group argument must be None for now"
        jeśli kwargs jest Nic:
            kwargs = {}
        jeśli name:
            name = tekst(name)
        inaczej:
            name = _newname("Thread-%d")
            jeśli target jest nie Nic:
                spróbuj:
                    target_name = target.__name__
                    name += f" ({target_name})"
                wyjąwszy BłądAtrybutu:
                    pomiń

        self._target = target
        self._name = name
        self._args = args
        self._kwargs = kwargs
        jeśli daemon jest nie Nic:
            jeśli daemon oraz nie _daemon_threads_allowed():
                podnieś BłądWykonania('wątki daemon są wyłączone w tym (sub)interpreterze')
            self._daemonic = daemon
        inaczej:
            self._daemonic = current_thread().daemon
        self._context = context
        self._ident = Nic
        jeśli _HAVE_THREAD_NATIVE_ID:
            self._native_id = Nic
        self._os_thread_handle = _ThreadHandle()
        self._started = Event()
        self._initialized = Prawda
        # Copy of sys.stderr used by self._invoke_excepthook()
        self._stderr = _sys.stderr
        self._invoke_excepthook = _make_invoke_excepthook()
        # For debugging and _after_fork()
        _dangling.add(self)

    definiuj _after_fork(self, new_ident=Nic):
        # Private!  Called by threading._after_fork().
        self._started._at_fork_reinit()
        jeśli new_ident jest nie Nic:
            # This thread is alive.
            self._ident = new_ident
            zapewnij self._os_thread_handle.ident == new_ident
            jeśli _HAVE_THREAD_NATIVE_ID:
                self._set_native_id()
        inaczej:
            # Otherwise, the thread is dead, Jim.  _PyThread_AfterFork()
            # already marked our handle done.
            pomiń

    definiuj __repr__(self):
        zapewnij self._initialized, "Thread.__init__() was not called"
        status = "initial"
        jeśli self._started.is_set():
            status = "started"
        jeśli self._os_thread_handle.is_done():
            status = "stopped"
        jeśli self._daemonic:
            status += " daemon"
        jeśli self._ident jest nie Nic:
            status += " %s" % self._ident
        zwróć "<%s(%s, %s)>" % (self.__class__.__name__, self._name, status)

    definiuj start(self):
        """Start the thread's activity.

        It must be called at most once per thread object. It arranges for the
        object's run() method to be invoked in a separate thread of control.

        This method will raise a RuntimeError if called more than once on the
        same thread object.

        """
        jeśli nie self._initialized:
            podnieś BłądWykonania("nie wywołano thread.__init__()")

        jeśli self._started.is_set():
            podnieś BłądWykonania("wątki można uruchamiać tylko raz")

        przy _active_limbo_lock:
            _limbo[self] = self

        jeśli self._context jest Nic:
            # No context provided
            jeśli _sys.flags.thread_inherit_context:
                # start with a copy of the context of the caller
                self._context = _contextvars.copy_context()
            inaczej:
                # start with an empty context
                self._context = _contextvars.Context()

        spróbuj:
            # Start joinable thread
            _start_joinable_thread(self._bootstrap, handle=self._os_thread_handle,
                                   daemon=self.daemon)
        wyjąwszy Wyjątek:
            przy _active_limbo_lock:
                usuń _limbo[self]
            podnieś
        self._started.wait()  # Will set ident and native_id

    definiuj run(self):
        """Method representing the thread's activity.

        You may override this method in a subclass. The standard run() method
        invokes the callable object passed to the object's constructor as the
        target argument, if any, with sequential and keyword arguments taken
        from the args and kwargs arguments, respectively.

        """
        spróbuj:
            jeśli self._target jest nie Nic:
                self._target(*self._args, **self._kwargs)
        w_końcu:
            # Avoid a refcycle if the thread is running a function with
            # an argument that has a member that points to the thread.
            usuń self._target, self._args, self._kwargs

    definiuj _bootstrap(self):
        # Wrapper around the real bootstrap code that ignores
        # exceptions during interpreter cleanup.  Those typically
        # happen when a daemon thread wakes up at an unfortunate
        # moment, finds the world around it destroyed, and raises some
        # random exception *** while trying to report the exception in
        # _bootstrap_inner() below ***.  Those random exceptions
        # don't help anybody, and they confuse users, so we suppress
        # them.  We suppress them only when it appears that the world
        # indeed has already been destroyed, so that exceptions in
        # _bootstrap_inner() during normal business hours are properly
        # reported.  Also, we only suppress them for daemonic threads;
        # if a non-daemonic encounters this, something else is wrong.
        spróbuj:
            self._bootstrap_inner()
        wyjąwszy:
            jeśli self._daemonic oraz _sys jest Nic:
                zwróć
            podnieś

    definiuj _set_ident(self):
        self._ident = get_ident()

    jeśli _HAVE_THREAD_NATIVE_ID:
        definiuj _set_native_id(self):
            self._native_id = get_native_id()

    definiuj _set_os_name(self):
        jeśli _set_name jest Nic albo nie self._name:
            zwróć
        spróbuj:
            _set_name(self._name)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    definiuj _bootstrap_inner(self):
        spróbuj:
            self._set_ident()
            jeśli _HAVE_THREAD_NATIVE_ID:
                self._set_native_id()
            self._set_os_name()
            self._started.set()
            przy _active_limbo_lock:
                _active[self._ident] = self
                usuń _limbo[self]

            jeśli _trace_hook:
                _sys.settrace(_trace_hook)
            jeśli _profile_hook:
                _sys.setprofile(_profile_hook)

            spróbuj:
                self._context.run(self.run)
            wyjąwszy:
                self._invoke_excepthook(self)
        w_końcu:
            self._delete()

    definiuj _delete(self):
        "Remove current thread from the dict of currently running threads."
        przy _active_limbo_lock:
            usuń _active[get_ident()]
            # There must not be any python code between the previous line
            # and after the lock is released.  Otherwise a tracing function
            # could try to acquire the lock again in the same thread, (in
            # current_thread()), and would block.

    definiuj join(self, timeout=Nic):
        """Wait until the thread terminates.

        This blocks the calling thread until the thread whose join() method is
        called terminates -- either normally or through an unhandled exception
        or until the optional timeout occurs.

        When the timeout argument is present and not None, it should be a
        floating-point number specifying a timeout for the operation in seconds
        (or fractions thereof). As join() always returns None, you must call
        is_alive() after join() to decide whether a timeout happened -- if the
        thread is still alive, the join() call timed out.

        When the timeout argument is not present or None, the operation will
        block until the thread terminates.

        A thread can be join()ed many times.

        join() raises a RuntimeError if an attempt is made to join the current
        thread as that would cause a deadlock. It is also an error to join() a
        thread before it has been started and attempts to do so raises the same
        exception.

        """
        jeśli nie self._initialized:
            podnieś BłądWykonania("nie wywołano Thread.__init__()")
        jeśli nie self._started.is_set():
            podnieś BłądWykonania("nie można dołączyć do wątku przed jego uruchomieniem")
        jeśli self jest current_thread():
            podnieś BłądWykonania("nie można dołączyć do bieżącego wątku")

        # the behavior of a negative timeout isn't documented, but
        # historically .join(timeout=x) for x<0 has acted as if timeout=0
        jeśli timeout jest nie Nic:
            timeout = maksimum(timeout, 0)

        self._os_thread_handle.join(timeout)

    @właściwość
    definiuj name(self):
        """A string used for identification purposes only.

        It has no semantics. Multiple threads may be given the same name. The
        initial name is set by the constructor.

        """
        zapewnij self._initialized, "nie wywołano Thread.__init__()"
        zwróć self._name

    @name.setter
    definiuj name(self, name):
        zapewnij self._initialized, "nie wywołano Thread.__init__()"
        self._name = tekst(name)
        jeśli get_ident() == self._ident:
            self._set_os_name()

    @właściwość
    definiuj ident(self):
        """Thread identifier of this thread or None if it has not been started.

        This is a nonzero integer. See the get_ident() function. Thread
        identifiers may be recycled when a thread exits and another thread is
        created. The identifier is available even after the thread has exited.

        """
        zapewnij self._initialized, "nie wywołano Thread.__init__()"
        zwróć self._ident

    jeśli _HAVE_THREAD_NATIVE_ID:
        @właściwość
        definiuj native_id(self):
            """Native integral thread ID of this thread, or None if it has not been started.

            This is a non-negative integer. See the get_native_id() function.
            This represents the Thread ID as reported by the kernel.

            """
            zapewnij self._initialized, "nie wywołano Thread.__init__()"
            zwróć self._native_id

    definiuj is_alive(self):
        """Return whether the thread is alive.

        This method returns True just before the run() method starts until just
        after the run() method terminates. See also the module function
        enumerate().

        """
        zapewnij self._initialized, "nie wywołano Thread.__init__()"
        zwróć self._started.is_set() oraz nie self._os_thread_handle.is_done()

    @właściwość
    definiuj daemon(self):
        """A boolean value indicating whether this thread is a daemon thread.

        This must be set before start() is called, otherwise RuntimeError is
        raised. Its initial value is inherited from the creating thread; the
        main thread is not a daemon thread and therefore all threads created in
        the main thread default to daemon = False.

        The entire Python program exits when only daemon threads are left.

        """
        zapewnij self._initialized, "nie wywołano Thread.__init__()"
        zwróć self._daemonic

    @daemon.setter
    definiuj daemon(self, daemonic):
        jeśli nie self._initialized:
            podnieś BłądWykonania("nie wywołano Thread.__init__()")
        jeśli daemonic oraz nie _daemon_threads_allowed():
            podnieś BłądWykonania('wątki daemon są wyłączone w tym interpreterze')
        jeśli self._started.is_set():
            podnieś BłądWykonania("nie można ustawić statusu daemon dla aktywnego wątku")
        self._daemonic = daemonic

    definiuj isDaemon(self):
        """Return whether this thread is a daemon.

        This method is deprecated, use the daemon attribute instead.

        """
        importuj warnings
        warnings.warn('isDaemon() is deprecated, get the daemon attribute instead',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć self.daemon

    definiuj setDaemon(self, daemonic):
        """Set whether this thread is a daemon.

        This method is deprecated, use the .daemon property instead.

        """
        importuj warnings
        warnings.warn('setDaemon() is deprecated, set the daemon attribute instead',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        self.daemon = daemonic

    definiuj getName(self):
        """Return a string used for identification purposes only.

        This method is deprecated, use the name attribute instead.

        """
        importuj warnings
        warnings.warn('getName() is deprecated, get the name attribute instead',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć self.name

    definiuj setName(self, name):
        """Set the name string for this thread.

        This method is deprecated, use the name attribute instead.

        """
        importuj warnings
        warnings.warn('setName() is deprecated, set the name attribute instead',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        self.name = name


spróbuj:
    od _thread importuj (_excepthook jako excepthook,
                         _ExceptHookArgs jako ExceptHookArgs)
wyjąwszy BłądImportu:
    # Simple Python implementation if _thread._excepthook() is not available
    od traceback importuj print_exception jako _print_exception
    od collections importuj namedtuple

    _ExceptHookArgs = namedtuple(
        'ExceptHookArgs',
        'exc_type exc_value exc_traceback thread')

    definiuj ExceptHookArgs(args):
        zwróć _ExceptHookArgs(*args)

    definiuj excepthook(args, /):
        """
        Handle uncaught Thread.run() exception.
        """
        jeśli args.exc_type == WyjścieSystemowe:
            # silently ignore SystemExit
            zwróć

        jeśli _sys jest nie Nic oraz _sys.stderr jest nie Nic:
            stderr = _sys.stderr
        albo_jeśli args.thread jest nie Nic:
            stderr = args.thread._stderr
            jeśli stderr jest Nic:
                # do nothing if sys.stderr is None and sys.stderr was None
                # when the thread was created
                zwróć
        inaczej:
            # do nothing if sys.stderr is None and args.thread is None
            zwróć

        jeśli args.thread jest nie Nic:
            name = args.thread.name
        inaczej:
            name = get_ident()
        wyświetl(f"Exception in thread {name}:",
              file=stderr, flush=Prawda)
        _print_exception(args.exc_type, args.exc_value, args.exc_traceback,
                         file=stderr)
        stderr.flush()


# Original value of threading.excepthook
__excepthook__ = excepthook


definiuj _make_invoke_excepthook():
    # Create a local namespace to ensure that variables remain alive
    # when _invoke_excepthook() is called, even if it is called late during
    # Python shutdown. It is mostly needed for daemon threads.

    old_excepthook = excepthook
    old_sys_excepthook = _sys.excepthook
    jeśli old_excepthook jest Nic:
        podnieś BłądWykonania("threading.excepthook wynosi None")
    jeśli old_sys_excepthook jest Nic:
        podnieś BłądWykonania("sys.excepthook wynosi None")

    sys_exc_info = _sys.exc_info
    local_print = wyświetl
    local_sys = _sys

    definiuj invoke_excepthook(thread):
        globalnie excepthook
        spróbuj:
            hook = excepthook
            jeśli hook jest Nic:
                hook = old_excepthook

            args = ExceptHookArgs([*sys_exc_info(), thread])

            hook(args)
        wyjąwszy Wyjątek jako exc:
            exc.__suppress_context__ = Prawda
            usuń exc

            jeśli local_sys jest nie Nic oraz local_sys.stderr jest nie Nic:
                stderr = local_sys.stderr
            inaczej:
                stderr = thread._stderr

            local_print("Exception in threading.excepthook:",
                        file=stderr, flush=Prawda)

            jeśli local_sys jest nie Nic oraz local_sys.excepthook jest nie Nic:
                sys_excepthook = local_sys.excepthook
            inaczej:
                sys_excepthook = old_sys_excepthook

            sys_excepthook(*sys_exc_info())
        w_końcu:
            # Break reference cycle (exception stored in a variable)
            args = Nic

    zwróć invoke_excepthook


# The timer class was contributed by Itamar Shtull-Trauring

klasa Timer(Thread):
    """Call a function after a specified number of seconds:

            t = Timer(30.0, f, args=None, kwargs=None)
            t.start()
            t.cancel()     # stop the timer's action if it's still waiting

    """

    definiuj __init__(self, interval, function, args=Nic, kwargs=Nic):
        Thread.__init__(self)
        self.interval = interval
        self.function = function
        self.args = args jeśli args jest nie Nic inaczej []
        self.kwargs = kwargs jeśli kwargs jest nie Nic inaczej {}
        self.finished = Event()

    definiuj cancel(self):
        """Stop the timer if it hasn't finished yet."""
        self.finished.set()

    definiuj run(self):
        self.finished.wait(self.interval)
        jeśli nie self.finished.is_set():
            self.function(*self.args, **self.kwargs)
        self.finished.set()


# Special thread class to represent the main thread

klasa _MainThread(Thread):

    definiuj __init__(self):
        Thread.__init__(self, name="MainThread", daemon=Fałsz)
        self._started.set()
        self._ident = _get_main_thread_ident()
        self._os_thread_handle = _make_thread_handle(self._ident)
        jeśli _HAVE_THREAD_NATIVE_ID:
            self._set_native_id()
        przy _active_limbo_lock:
            _active[self._ident] = self


# Helper thread-local instance to detect when a _DummyThread
# is collected. Not a part of the public API.
_thread_local_info = local()


klasa _DeleteDummyThreadOnDel:
    '''
    Helper class to remove a dummy thread from threading._active on __del__.
    '''

    definiuj __init__(self, dummy_thread):
        self._dummy_thread = dummy_thread
        self._tident = dummy_thread.ident
        # Put the thread on a thread local variable so that when
        # the related thread finishes this instance is collected.
        #
        # Note: no other references to this instance may be created.
        # If any client code creates a reference to this instance,
        # the related _DummyThread will be kept forever!
        _thread_local_info._track_dummy_thread_ref = self

    definiuj __del__(self, _active_limbo_lock=_active_limbo_lock, _active=_active):
        przy _active_limbo_lock:
            jeśli _active.get(self._tident) jest self._dummy_thread:
                _active.pop(self._tident, Nic)


# Dummy thread class to represent threads not started here.
# These should be added to `_active` and removed automatically
# when they die, although they can't be waited for.
# Their purpose is to return *something* from current_thread().
# They are marked as daemon threads so we won't wait for them
# when we exit (conform previous semantics).

klasa _DummyThread(Thread):

    definiuj __init__(self):
        Thread.__init__(self, name=_newname("Dummy-%d"),
                        daemon=_daemon_threads_allowed())
        self._started.set()
        self._set_ident()
        self._os_thread_handle = _make_thread_handle(self._ident)
        jeśli _HAVE_THREAD_NATIVE_ID:
            self._set_native_id()
        przy _active_limbo_lock:
            _active[self._ident] = self
        _DeleteDummyThreadOnDel(self)

    definiuj is_alive(self):
        jeśli nie self._os_thread_handle.is_done() oraz self._started.is_set():
            zwróć Prawda
        podnieś BłądWykonania("wątek nie jest żywy")

    definiuj join(self, timeout=Nic):
        podnieś BłądWykonania("nie można dołączyć do wątku dummy")

    definiuj _after_fork(self, new_ident=Nic):
        jeśli new_ident jest nie Nic:
            self.__class__ = _MainThread
            self._name = 'MainThread'
            self._daemonic = Fałsz
        Thread._after_fork(self, new_ident=new_ident)


# Global API functions

definiuj current_thread():
    """Return the current Thread object, corresponding to the caller's thread of control.

    If the caller's thread of control was not created through the threading
    module, a dummy thread object with limited functionality is returned.

    """
    spróbuj:
        zwróć _active[get_ident()]
    wyjąwszy BłądKlucza:
        zwróć _DummyThread()

definiuj currentThread():
    """Return the current Thread object, corresponding to the caller's thread of control.

    This function is deprecated, use current_thread() instead.

    """
    importuj warnings
    warnings.warn('currentThread() is deprecated, use current_thread() instead',
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć current_thread()

definiuj active_count():
    """Return the number of Thread objects currently alive.

    The returned count is equal to the length of the list returned by
    enumerate().

    """
    # NOTE: if the logic in here ever changes, update Modules/posixmodule.c
    # warn_about_fork_with_threads() to match.
    przy _active_limbo_lock:
        zwróć długość(_active) + długość(_limbo)

definiuj activeCount():
    """Return the number of Thread objects currently alive.

    This function is deprecated, use active_count() instead.

    """
    importuj warnings
    warnings.warn('activeCount() is deprecated, use active_count() instead',
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć active_count()

definiuj _enumerate():
    # Same as enumerate(), but without the lock. Internal use only.
    zwróć lista(_active.values()) + lista(_limbo.values())

definiuj enumerate():
    """Return a list of all Thread objects currently alive.

    The list includes daemonic threads, dummy thread objects created by
    current_thread(), and the main thread. It excludes terminated threads and
    threads that have not yet been started.

    """
    przy _active_limbo_lock:
        zwróć lista(_active.values()) + lista(_limbo.values())


_threading_atexits = []
_SHUTTING_DOWN = Fałsz

definiuj _register_atexit(func, *arg, **kwargs):
    """CPython internal: register *func* to be called before joining threads.

    The registered *func* is called with its arguments just before all
    non-daemon threads are joined in `_shutdown()`. It provides a similar
    purpose to `atexit.register()`, but its functions are called prior to
    threading shutdown instead of interpreter shutdown.

    For similarity to atexit, the registered functions are called in reverse.
    """
    jeśli _SHUTTING_DOWN:
        podnieś BłądWykonania("nie można zarejestrować atexit po zamknięciu")

    _threading_atexits.append(lambda: func(*arg, **kwargs))


od _thread importuj stack_size

# Create the main thread object,
# and make it available for the interpreter
# (Py_Main) as threading._shutdown.

_main_thread = _MainThread()

definiuj _shutdown():
    """
    Wait until the Python thread state of all non-daemon threads get deleted.
    """
    # Obscure: other threads may be waiting to join _main_thread.  That's
    # dubious, but some code does it. We can't wait for it to be marked as done
    # normally - that won't happen until the interpreter is nearly dead. So
    # mark it done here.
    jeśli _main_thread._os_thread_handle.is_done() oraz _is_main_interpreter():
        # _shutdown() was already called, but threads might have started
        # in the meantime.
        zwróć _thread_shutdown()

    globalnie _SHUTTING_DOWN
    _SHUTTING_DOWN = Prawda

    # Call registered threading atexit functions before threads are joined.
    # Order is reversed, similar to atexit.
    dla atexit_call wewnątrz odwróć(_threading_atexits):
        atexit_call()

    jeśli _is_main_interpreter():
        _main_thread._os_thread_handle._set_done()

    # Wait for all non-daemon threads to exit.
    _thread_shutdown()


definiuj main_thread():
    """Return the main thread object.

    In normal conditions, the main thread is the thread from which the
    Python interpreter was started.
    """
    # XXX Figure this out for subinterpreters.  (See gh-75698.)
    zwróć _main_thread


definiuj _after_fork():
    """
    Cleanup threading module state that should not exist after a fork.
    """
    # Reset _active_limbo_lock, in case we forked while the lock was held
    # by another (non-forked) thread.  http://bugs.python.org/issue874900
    globalnie _active_limbo_lock, _main_thread
    _active_limbo_lock = RLock()

    # fork() only copied the current thread; clear references to others.
    new_active = {}

    spróbuj:
        current = _active[get_ident()]
    wyjąwszy BłądKlucza:
        # fork() was called in a thread which was not spawned
        # by threading.Thread. For example, a thread spawned
        # by thread.start_new_thread().
        current = _MainThread()

    _main_thread = current

    przy _active_limbo_lock:
        # Dangling thread instances must still have their locks reset,
        # because someone may join() them.
        threads = zbiór(_enumerate())
        threads.update(_dangling)
        dla thread wewnątrz threads:
            # Any lock/condition variable may be currently locked or in an
            # invalid state, so we reinitialize them.
            jeśli thread jest current:
                # This is the one and only active thread.
                ident = get_ident()
                thread._after_fork(new_ident=ident)
                new_active[ident] = thread
            inaczej:
                # All the others are already stopped.
                thread._after_fork()

        _limbo.clear()
        _active.clear()
        _active.update(new_active)
        zapewnij długość(_active) == 1


jeśli ma_atrybut(_os, "register_at_fork"):
    _os.register_at_fork(after_in_child=_after_fork)
