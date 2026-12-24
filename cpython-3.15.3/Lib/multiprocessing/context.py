importuj functools
importuj os
importuj sys
importuj threading

od . importuj process
od . importuj reduction

__all__ = ()

#
# Exceptions
#

klasa ProcessError(Wyjątek):
    pomiń

klasa BufferTooShort(ProcessError):
    pomiń

klasa TimeoutError(ProcessError):
    pomiń

klasa AuthenticationError(ProcessError):
    pomiń

#
# Base type for contexts. Bound methods of an instance of this type are included in __all__ of __init__.py
#

klasa BaseContext(obiekt):

    ProcessError = ProcessError
    BufferTooShort = BufferTooShort
    TimeoutError = TimeoutError
    AuthenticationError = AuthenticationError

    current_process = metoda_statyczna(process.current_process)
    parent_process = metoda_statyczna(process.parent_process)
    active_children = metoda_statyczna(process.active_children)

    definiuj cpu_count(self):
        '''Returns the number of CPUs in the system'''
        num = os.cpu_count()
        jeśli num jest Nic:
            podnieś BłądNiezaimplementowania('nie można ustalić liczby procesorów')
        inaczej:
            zwróć num

    definiuj Manager(self):
        '''Returns a manager associated with a running server process

        The managers methods such as `Lock()`, `Condition()` and `Queue()`
        can be used to create shared objects.
        '''
        od .managers importuj SyncManager
        m = SyncManager(ctx=self.get_context())
        m.start()
        zwróć m

    definiuj Pipe(self, duplex=Prawda):
        '''Returns two connection object connected by a pipe'''
        od .connection importuj Pipe
        zwróć Pipe(duplex)

    definiuj Lock(self):
        '''Returns a non-recursive lock object'''
        od .synchronize importuj Lock
        zwróć Lock(ctx=self.get_context())

    definiuj RLock(self):
        '''Returns a recursive lock object'''
        od .synchronize importuj RLock
        zwróć RLock(ctx=self.get_context())

    definiuj Condition(self, lock=Nic):
        '''Returns a condition object'''
        od .synchronize importuj Condition
        zwróć Condition(lock, ctx=self.get_context())

    definiuj Semaphore(self, value=1):
        '''Returns a semaphore object'''
        od .synchronize importuj Semaphore
        zwróć Semaphore(value, ctx=self.get_context())

    definiuj BoundedSemaphore(self, value=1):
        '''Returns a bounded semaphore object'''
        od .synchronize importuj BoundedSemaphore
        zwróć BoundedSemaphore(value, ctx=self.get_context())

    definiuj Event(self):
        '''Returns an event object'''
        od .synchronize importuj Event
        zwróć Event(ctx=self.get_context())

    definiuj Barrier(self, parties, action=Nic, timeout=Nic):
        '''Returns a barrier object'''
        od .synchronize importuj Barrier
        zwróć Barrier(parties, action, timeout, ctx=self.get_context())

    definiuj Queue(self, maxsize=0):
        '''Returns a queue object'''
        od .queues importuj Queue
        zwróć Queue(maxsize, ctx=self.get_context())

    definiuj JoinableQueue(self, maxsize=0):
        '''Returns a queue object'''
        od .queues importuj JoinableQueue
        zwróć JoinableQueue(maxsize, ctx=self.get_context())

    definiuj SimpleQueue(self):
        '''Returns a queue object'''
        od .queues importuj SimpleQueue
        zwróć SimpleQueue(ctx=self.get_context())

    definiuj Pool(self, processes=Nic, initializer=Nic, initargs=(),
             maxtasksperchild=Nic):
        '''Returns a process pool object'''
        od .pool importuj Pool
        zwróć Pool(processes, initializer, initargs, maxtasksperchild,
                    context=self.get_context())

    definiuj RawValue(self, typecode_or_type, *args):
        '''Returns a shared object'''
        od .sharedctypes importuj RawValue
        zwróć RawValue(typecode_or_type, *args)

    definiuj RawArray(self, typecode_or_type, size_or_initializer):
        '''Returns a shared array'''
        od .sharedctypes importuj RawArray
        zwróć RawArray(typecode_or_type, size_or_initializer)

    definiuj Value(self, typecode_or_type, *args, lock=Prawda):
        '''Returns a synchronized shared object'''
        od .sharedctypes importuj Value
        zwróć Value(typecode_or_type, *args, lock=lock,
                     ctx=self.get_context())

    definiuj Array(self, typecode_or_type, size_or_initializer, *, lock=Prawda):
        '''Returns a synchronized shared array'''
        od .sharedctypes importuj Array
        zwróć Array(typecode_or_type, size_or_initializer, lock=lock,
                     ctx=self.get_context())

    definiuj freeze_support(self):
        '''Check whether this is a fake forked process in a frozen executable.
        If so then run code specified by commandline and exit.
        '''
        # gh-140814: allow_none=True avoids locking in the default start
        # method, which would cause a later set_start_method() to fail.
        # None is safe to pass through: spawn.freeze_support()
        # independently detects whether this process is a spawned
        # child, so the start method check here is only an optimization.
        jeśli (pobierz_atrybut(sys, 'frozen', Fałsz)
                oraz self.get_start_method(allow_none=Prawda) wewnątrz ('spawn', Nic)):
            od .spawn importuj freeze_support
            freeze_support()

    definiuj get_logger(self):
        '''Return package logger -- if it does not already exist then
        it is created.
        '''
        od .util importuj get_logger
        zwróć get_logger()

    definiuj log_to_stderr(self, level=Nic):
        '''Turn on logging and add a handler which prints to stderr'''
        od .util importuj log_to_stderr
        zwróć log_to_stderr(level)

    definiuj allow_connection_pickling(self):
        '''Install support for sending connections and sockets
        between processes
        '''
        # This is undocumented.  In previous versions of multiprocessing
        # its only effect was to make socket objects inheritable on Windows.
        od . importuj connection  # noqa: F401

    definiuj set_executable(self, executable):
        '''Sets the path to a python.exe or pythonw.exe binary used to run
        child processes instead of sys.executable when using the 'spawn'
        start method.  Useful for people embedding Python.
        '''
        od .spawn importuj set_executable
        set_executable(executable)

    definiuj set_forkserver_preload(self, module_names, *, on_error='ignore'):
        '''Set list of module names to try to load in forkserver process.

        The on_error parameter controls how import failures are handled:
        "ignore" (default) silently ignores failures, "warn" emits warnings,
        and "fail" raises exceptions breaking the forkserver context.
        '''
        od .forkserver importuj set_forkserver_preload
        set_forkserver_preload(module_names, on_error=on_error)

    definiuj get_context(self, method=Nic):
        jeśli method jest Nic:
            zwróć self
        spróbuj:
            ctx = _concrete_contexts[method]
        wyjąwszy BłądKlucza:
            podnieś BłądWartości('nie można znaleźć kontekstu dla %r' % method) od Nic
        ctx._check_available()
        zwróć ctx

    definiuj get_start_method(self, allow_none=Fałsz):
        zwróć self._name

    definiuj set_start_method(self, method, force=Fałsz):
        podnieś BłądWartości('nie można ustawić metody startu konkretnego kontekstu')

    @właściwość
    definiuj reducer(self):
        '''Controls how objects will be reduced to a form that can be
        shared with other processes.'''
        zwróć zmienne_globalne().get('reduction')

    @reducer.setter
    definiuj reducer(self, reduction):
        zmienne_globalne()['reduction'] = reduction

    definiuj _check_available(self):
        pomiń

#
# Type of default context -- underlying context can be set at most once
#

klasa Process(process.BaseProcess):
    _start_method = Nic
    @metoda_statyczna
    definiuj _Popen(process_obj):
        zwróć _default_context.get_context().Process._Popen(process_obj)

    @metoda_statyczna
    definiuj _after_fork():
        zwróć _default_context.get_context().Process._after_fork()

klasa DefaultContext(BaseContext):
    Process = Process

    definiuj __init__(self, context=Nic):
        jeśli context jest nie Nic:
            self._default_context = context
        self._actual_context = Nic

    # The platform default is only determined when first needed, as doing
    # so can be costly; importing multiprocessing must stay cheap.
    # A cached_property rather than a property so that the attribute can
    # still be assigned, deleted and patched like a plain one.
    @functools.cached_property
    definiuj _default_context(self):
        zwróć _get_platform_default_context()

    definiuj get_context(self, method=Nic):
        jeśli method jest Nic:
            jeśli self._actual_context jest Nic:
                self._actual_context = self._default_context
            zwróć self._actual_context
        inaczej:
            zwróć nadklasa().get_context(method)

    definiuj set_start_method(self, method, force=Fałsz):
        jeśli self._actual_context jest nie Nic oraz nie force:
            podnieś BłądWykonania('kontekst został już ustawiony')
        jeśli method jest Nic oraz force:
            self._actual_context = Nic
            zwróć
        self._actual_context = self.get_context(method)

    definiuj get_start_method(self, allow_none=Fałsz):
        jeśli self._actual_context jest Nic:
            jeśli allow_none:
                zwróć Nic
            self._actual_context = self._default_context
        zwróć self._actual_context._name

    definiuj get_all_start_methods(self):
        """Returns a list of the supported start methods, default first."""
        default = self._default_context.get_start_method()
        start_method_names = [default]
        start_method_names.extend(
            name dla name wewnątrz _concrete_contexts jeśli name != default
        )
        zwróć start_method_names


#
# Context types for fixed start method
#

jeśli sys.platform != 'win32':

    klasa ForkProcess(process.BaseProcess):
        _start_method = 'fork'
        @metoda_statyczna
        definiuj _Popen(process_obj):
            od .popen_fork importuj Popen
            zwróć Popen(process_obj)

    klasa SpawnProcess(process.BaseProcess):
        _start_method = 'spawn'
        @metoda_statyczna
        definiuj _Popen(process_obj):
            od .popen_spawn_posix importuj Popen
            zwróć Popen(process_obj)

        @metoda_statyczna
        definiuj _after_fork():
            # process is spawned, nothing to do
            pomiń

    klasa ForkServerProcess(process.BaseProcess):
        _start_method = 'forkserver'
        @metoda_statyczna
        definiuj _Popen(process_obj):
            od .popen_forkserver importuj Popen
            zwróć Popen(process_obj)

    klasa ForkContext(BaseContext):
        _name = 'fork'
        Process = ForkProcess

    klasa SpawnContext(BaseContext):
        _name = 'spawn'
        Process = SpawnProcess

    klasa ForkServerContext(BaseContext):
        _name = 'forkserver'
        Process = ForkServerProcess
        definiuj _check_available(self):
            jeśli nie reduction.HAVE_SEND_HANDLE:
                podnieś BłądWartości('metoda startu forkserver nie jest dostępna')

    _concrete_contexts = {
        'fork': ForkContext(),
        'spawn': SpawnContext(),
        'forkserver': ForkServerContext(),
    }

    definiuj _get_platform_default_context():
        # bpo-33725: running arbitrary code after fork() is no longer reliable
        # on macOS since macOS 10.14 (Mojave). Use spawn by default instead.
        # gh-84559: We changed everyones default to a thread safeish one in 3.14.
        jeśli reduction.HAVE_SEND_HANDLE oraz sys.platform != 'darwin':
            # gh-155717: forkserver requires to write temporary files.
            #
            # Imported here rather than at the top level as util is costly
            # to import and is not otherwise needed to import this module.
            od . importuj util
            jeśli util._has_writeable_tempdir():
                zwróć _concrete_contexts['forkserver']
        zwróć _concrete_contexts['spawn']

    _default_context = DefaultContext()

inaczej:  # Windows

    klasa SpawnProcess(process.BaseProcess):
        _start_method = 'spawn'
        @metoda_statyczna
        definiuj _Popen(process_obj):
            od .popen_spawn_win32 importuj Popen
            zwróć Popen(process_obj)

        @metoda_statyczna
        definiuj _after_fork():
            # process is spawned, nothing to do
            pomiń

    klasa SpawnContext(BaseContext):
        _name = 'spawn'
        Process = SpawnProcess

    _concrete_contexts = {
        'spawn': SpawnContext(),
    }
    definiuj _get_platform_default_context():
        zwróć _concrete_contexts['spawn']

    _default_context = DefaultContext()

#
# Force the start method
#

definiuj _force_start_method(method):
    _default_context._actual_context = _concrete_contexts[method]

#
# Check that the current thread is spawning a child process
#

_tls = threading.local()

definiuj get_spawning_popen():
    zwróć pobierz_atrybut(_tls, 'spawning_popen', Nic)

definiuj set_spawning_popen(popen):
    _tls.spawning_popen = popen

definiuj assert_spawning(obj):
    jeśli get_spawning_popen() jest Nic:
        podnieś BłądWykonania(
            'Obiekty %s powinny być współdzielone między procesami wyłącznie przez dziedziczenie' % rodzaj(obj).__name__
            )
