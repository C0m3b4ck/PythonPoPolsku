#
# Module implementing synchronization primitives
#
# multiprocessing/synchronize.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = [
    'Lock', 'RLock', 'Semaphore', 'BoundedSemaphore', 'Condition', 'Event'
    ]

importuj threading
importuj sys
importuj tempfile
importuj _multiprocessing
importuj time

od . importuj context
od . importuj process
od . importuj util

# TODO: Do any platforms still lack a functioning sem_open?
spróbuj:
    od _multiprocessing importuj SemLock, sem_unlink
wyjąwszy BłądImportu:
    podnieś BłądImportu("Ta platforma nie posiada" +
                      " działającej implementacji sem_open. https://github.com/python/cpython/issues/48020.")

#
# Constants
#

# These match the enum in Modules/_multiprocessing/semaphore.c
RECURSIVE_MUTEX = 0
SEMAPHORE = 1

SEM_VALUE_MAX = _multiprocessing.SemLock.SEM_VALUE_MAX

#
# Base class for semaphores and mutexes; wraps `_multiprocessing.SemLock`
#

klasa SemLock(obiekt):

    _rand = tempfile._RandomNameSequence()

    definiuj __init__(self, kind, value, maxvalue, *, ctx):
        jeśli ctx jest Nic:
            ctx = context._default_context.get_context()
        self._is_fork_ctx = ctx.get_start_method() == 'fork'
        unlink_now = sys.platform == 'win32' albo self._is_fork_ctx
        dla i wewnątrz zakres(100):
            spróbuj:
                sl = self._semlock = _multiprocessing.SemLock(
                    kind, value, maxvalue, self._make_name(),
                    unlink_now)
            wyjąwszy PlikIstnieje:
                pomiń
            inaczej:
                przerwij
        inaczej:
            podnieś PlikIstnieje('nie można znaleźć nazwy semafora')

        util.debug('created semlock with handle %s' % sl.handle)
        self._make_methods()

        jeśli sys.platform != 'win32':
            definiuj _after_fork(obj):
                obj._semlock._after_fork()
            util.register_after_fork(self, _after_fork)

        jeśli self._semlock.name jest nie Nic:
            # We only get here if we are on Unix with forking
            # disabled.  When the object is garbage collected or the
            # process shuts down we unlink the semaphore name
            od .resource_tracker importuj register
            register(self._semlock.name, "semaphore")
            util.Finalize(self, SemLock._cleanup, (self._semlock.name,),
                          exitpriority=0)

    @metoda_statyczna
    definiuj _cleanup(name):
        od .resource_tracker importuj unregister
        sem_unlink(name)
        unregister(name, "semaphore")

    definiuj _make_methods(self):
        self.acquire = self._semlock.acquire
        self.release = self._semlock.release

    definiuj locked(self):
        zwróć self._semlock._is_zero()

    definiuj __enter__(self):
        zwróć self._semlock.__enter__()

    definiuj __exit__(self, *args):
        zwróć self._semlock.__exit__(*args)

    definiuj __getstate__(self):
        context.assert_spawning(self)
        sl = self._semlock
        jeśli sys.platform == 'win32':
            h = context.get_spawning_popen().duplicate_for_child(sl.handle)
        inaczej:
            jeśli self._is_fork_ctx:
                podnieś BłądWykonania('SemLock utworzony w kontekście fork jest współdzielony z procesem w kontekście spawn. Nie jest to obsługiwane. Proszę używać tego samego kontekstu do tworzenia obiektów multiprocessing i Process.')
            h = sl.handle
        zwróć (h, sl.kind, sl.maxvalue, sl.name)

    definiuj __setstate__(self, state):
        self._semlock = _multiprocessing.SemLock._rebuild(*state)
        util.debug('recreated blocker with handle %r' % state[0])
        self._make_methods()
        # Ensure that deserialized SemLock can be serialized again (gh-108520).
        self._is_fork_ctx = Fałsz

    @metoda_statyczna
    definiuj _make_name():
        zwróć '%s-%s' % (process.current_process()._config['semprefix'],
                          następny(SemLock._rand))

#
# Semaphore
#

klasa Semaphore(SemLock):

    definiuj __init__(self, value=1, *, ctx):
        SemLock.__init__(self, SEMAPHORE, value, SEM_VALUE_MAX, ctx=ctx)

    definiuj get_value(self):
        '''Returns current value of Semaphore.

        Raises NotImplementedError on Mac OSX
        because of broken sem_getvalue().
        '''
        zwróć self._semlock._get_value()

    definiuj __repr__(self):
        spróbuj:
            value = self.get_value()
        wyjąwszy Wyjątek:
            value = 'unknown'
        zwróć '<%s(value=%s)>' % (self.__class__.__name__, value)

#
# Bounded semaphore
#

klasa BoundedSemaphore(Semaphore):

    definiuj __init__(self, value=1, *, ctx):
        SemLock.__init__(self, SEMAPHORE, value, value, ctx=ctx)

    definiuj __repr__(self):
        spróbuj:
            value = self.get_value()
        wyjąwszy Wyjątek:
            value = 'unknown'
        zwróć '<%s(value=%s, maxvalue=%s)>' % \
               (self.__class__.__name__, value, self._semlock.maxvalue)

#
# Non-recursive lock
#

klasa Lock(SemLock):

    definiuj __init__(self, *, ctx):
        SemLock.__init__(self, SEMAPHORE, 1, 1, ctx=ctx)

    definiuj __repr__(self):
        spróbuj:
            jeśli self._semlock._is_mine():
                name = process.current_process().name
                jeśli threading.current_thread().name != 'MainThread':
                    name += '|' + threading.current_thread().name
            albo_jeśli nie self._semlock._is_zero():
                name = 'None'
            albo_jeśli self._semlock._count() > 0:
                name = 'SomeOtherThread'
            inaczej:
                name = 'SomeOtherProcess'
        wyjąwszy Wyjątek:
            name = 'unknown'
        zwróć '<%s(owner=%s)>' % (self.__class__.__name__, name)

#
# Recursive lock
#

klasa RLock(SemLock):

    definiuj __init__(self, *, ctx):
        SemLock.__init__(self, RECURSIVE_MUTEX, 1, 1, ctx=ctx)

    definiuj __repr__(self):
        spróbuj:
            jeśli self._semlock._is_mine():
                name = process.current_process().name
                jeśli threading.current_thread().name != 'MainThread':
                    name += '|' + threading.current_thread().name
                count = self._semlock._count()
            albo_jeśli nie self._semlock._is_zero():
                name, count = 'None', 0
            albo_jeśli self._semlock._count() > 0:
                name, count = 'SomeOtherThread', 'nonzero'
            inaczej:
                name, count = 'SomeOtherProcess', 'nonzero'
        wyjąwszy Wyjątek:
            name, count = 'unknown', 'unknown'
        zwróć '<%s(%s, %s)>' % (self.__class__.__name__, name, count)

#
# Condition variable
#

klasa Condition(obiekt):

    definiuj __init__(self, lock=Nic, *, ctx):
        self._lock = lock albo ctx.RLock()
        self._sleeping_count = ctx.Semaphore(0)
        self._woken_count = ctx.Semaphore(0)
        self._wait_semaphore = ctx.Semaphore(0)
        self._make_methods()

    definiuj __getstate__(self):
        context.assert_spawning(self)
        zwróć (self._lock, self._sleeping_count,
                self._woken_count, self._wait_semaphore)

    definiuj __setstate__(self, state):
        (self._lock, self._sleeping_count,
         self._woken_count, self._wait_semaphore) = state
        self._make_methods()

    definiuj __enter__(self):
        zwróć self._lock.__enter__()

    definiuj __exit__(self, *args):
        zwróć self._lock.__exit__(*args)

    definiuj _make_methods(self):
        self.acquire = self._lock.acquire
        self.release = self._lock.release

    definiuj __repr__(self):
        spróbuj:
            num_waiters = (self._sleeping_count.get_value() -
                           self._woken_count.get_value())
        wyjąwszy Wyjątek:
            num_waiters = 'unknown'
        zwróć '<%s(%s, %s)>' % (self.__class__.__name__, self._lock, num_waiters)

    definiuj wait(self, timeout=Nic):
        zapewnij self._lock._semlock._is_mine(), \
               'must acquire() condition before using wait()'

        # indicate that this thread is going to sleep
        self._sleeping_count.release()

        # release lock
        count = self._lock._semlock._count()
        dla i wewnątrz zakres(count):
            self._lock.release()

        spróbuj:
            # wait for notification or timeout
            zwróć self._wait_semaphore.acquire(Prawda, timeout)
        w_końcu:
            # indicate that this thread has woken
            self._woken_count.release()

            # reacquire lock
            dla i wewnątrz zakres(count):
                self._lock.acquire()

    definiuj notify(self, n=1):
        zapewnij self._lock._semlock._is_mine(), 'lock is not owned'
        zapewnij nie self._wait_semaphore.acquire(
            Fałsz), ('notify: Should not have been able to acquire '
                     + '_wait_semaphore')

        # to take account of timeouts since last notify*() we subtract
        # woken_count from sleeping_count and rezero woken_count
        dopóki self._woken_count.acquire(Fałsz):
            res = self._sleeping_count.acquire(Fałsz)
            zapewnij res, ('notify: Bug in sleeping_count.acquire'
                         + '- res should not be False')

        sleepers = 0
        dopóki sleepers < n oraz self._sleeping_count.acquire(Fałsz):
            self._wait_semaphore.release()        # wake up one sleeper
            sleepers += 1

        jeśli sleepers:
            dla i wewnątrz zakres(sleepers):
                self._woken_count.acquire()       # wait for a sleeper to wake

            # rezero wait_semaphore in case some timeouts just happened
            dopóki self._wait_semaphore.acquire(Fałsz):
                pomiń

    definiuj notify_all(self):
        self.notify(n=sys.maxsize)

    definiuj wait_for(self, predicate, timeout=Nic):
        result = predicate()
        jeśli result:
            zwróć result
        jeśli timeout jest nie Nic:
            endtime = time.monotonic() + timeout
        inaczej:
            endtime = Nic
            waittime = Nic
        dopóki nie result:
            jeśli endtime jest nie Nic:
                waittime = endtime - time.monotonic()
                jeśli waittime <= 0:
                    przerwij
            self.wait(waittime)
            result = predicate()
        zwróć result

#
# Event
#

klasa Event(obiekt):

    definiuj __init__(self, *, ctx):
        self._cond = ctx.Condition(ctx.Lock())
        self._flag = ctx.Semaphore(0)

    definiuj is_set(self):
        przy self._cond:
            jeśli self._flag.acquire(Fałsz):
                self._flag.release()
                zwróć Prawda
            zwróć Fałsz

    definiuj set(self):
        przy self._cond:
            self._flag.acquire(Fałsz)
            self._flag.release()
            self._cond.notify_all()

    definiuj clear(self):
        przy self._cond:
            self._flag.acquire(Fałsz)

    definiuj wait(self, timeout=Nic):
        przy self._cond:
            jeśli self._flag.acquire(Fałsz):
                self._flag.release()
            inaczej:
                self._cond.wait(timeout)

            jeśli self._flag.acquire(Fałsz):
                self._flag.release()
                zwróć Prawda
            zwróć Fałsz

    definiuj __repr__(self):
        set_status = 'set' jeśli self.is_set() inaczej 'unset'
        zwróć f"<{rodzaj(self).__qualname__} at {identyfikator(self):#x} {set_status}>"
#
# Barrier
#

klasa Barrier(threading.Barrier):

    definiuj __init__(self, parties, action=Nic, timeout=Nic, *, ctx):
        importuj struct
        od .heap importuj BufferWrapper
        wrapper = BufferWrapper(struct.calcsize('i') * 2)
        cond = ctx.Condition()
        self.__setstate__((parties, action, timeout, cond, wrapper))
        self._state = 0
        self._count = 0

    definiuj __setstate__(self, state):
        (self._parties, self._action, self._timeout,
         self._cond, self._wrapper) = state
        self._array = self._wrapper.create_memoryview().cast('i')

    definiuj __getstate__(self):
        zwróć (self._parties, self._action, self._timeout,
                self._cond, self._wrapper)

    @właściwość
    definiuj _state(self):
        zwróć self._array[0]

    @_state.setter
    definiuj _state(self, value):
        self._array[0] = value

    @właściwość
    definiuj _count(self):
        zwróć self._array[1]

    @_count.setter
    definiuj _count(self, value):
        self._array[1] = value
