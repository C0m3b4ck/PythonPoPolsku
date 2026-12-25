"""Core implementation of import.

This module is NOT meant to be directly imported! It has been designed such
that it can be bootstrapped into Python as the implementation of import. As
such it requires the injection of specific modules and attributes in order to
work. One should use importlib as the public-facing version of this module.

"""
#
# IMPORTANT: Whenever making changes to this module, be sure to run a top-level
# `make regen-importlib` followed by `make` in order to get the frozen version
# of the module updated. Not doing so will result in the Makefile to fail for
# all others who don't have a ./python around to freeze the module
# in the early stages of compilation.
#

# See importlib._setup() for what is injected into the global namespace.

# When editing this code be aware that code executed at import time CANNOT
# reference any injected objects! This includes not only global code but also
# anything specified at the class level.

definiuj _object_name(obj):
    spróbuj:
        zwróć obj.__qualname__
    wyjąwszy BłądAtrybutu:
        zwróć rodzaj(obj).__qualname__

# Bootstrap-related code ######################################################

# Modules injected manually by _setup()
_thread = Nic
_warnings = Nic
_weakref = Nic

# Import done by _install_external_importers()
_bootstrap_external = Nic


definiuj _wrap(new, old):
    """Simple substitute for functools.update_wrapper."""
    dla replace wewnątrz ['__module__', '__name__', '__qualname__', '__doc__']:
        jeśli ma_atrybut(old, replace):
            ustaw_atrybut(new, replace, pobierz_atrybut(old, replace))
    new.__dict__.update(old.__dict__)


definiuj _new_module(name):
    zwróć rodzaj(sys)(name)


# Module-level locking ########################################################

# For a list that can have a weakref to it.
klasa _List(lista):
    __slots__ = ("__weakref__",)


# Copied from weakref.py with some simplifications and modifications unique to
# bootstrapping importlib. Many methods were simply deleting for simplicity, so if they
# are needed in the future they may work if simply copied back in.
klasa _WeakValueDictionary:

    definiuj __init__(self):
        self_weakref = _weakref.ref(self)

        # Inlined to avoid issues with inheriting from _weakref.ref before _weakref is
        # set by _setup(). Since there's only one instance of this class, this is
        # not expensive.
        klasa KeyedRef(_weakref.ref):

            __slots__ = "key",

            definiuj __new__(type, ob, key):
                self = nadklasa().__new__(type, ob, type.remove)
                self.key = key
                zwróć self

            definiuj __init__(self, ob, key):
                nadklasa().__init__(ob, self.remove)

            @metoda_statyczna
            definiuj remove(wr):
                nielokalnie self_weakref

                self = self_weakref()
                jeśli self jest nie Nic:
                    jeśli self._iterating:
                        self._pending_removals.append(wr.key)
                    inaczej:
                        _weakref._remove_dead_weakref(self.data, wr.key)

        self._KeyedRef = KeyedRef
        self.clear()

    definiuj clear(self):
        self._pending_removals = []
        self._iterating = zbiór()
        self.data = {}

    definiuj _commit_removals(self):
        pop = self._pending_removals.pop
        d = self.data
        dopóki Prawda:
            spróbuj:
                key = pop()
            wyjąwszy BłądIndeksu:
                zwróć
            _weakref._remove_dead_weakref(d, key)

    definiuj get(self, key, default=Nic):
        jeśli self._pending_removals:
            self._commit_removals()
        spróbuj:
            wr = self.data[key]
        wyjąwszy BłądKlucza:
            zwróć default
        inaczej:
            jeśli (o := wr()) jest Nic:
                zwróć default
            inaczej:
                zwróć o

    definiuj setdefault(self, key, default=Nic):
        spróbuj:
            o = self.data[key]()
        wyjąwszy BłądKlucza:
            o = Nic
        jeśli o jest Nic:
            jeśli self._pending_removals:
                self._commit_removals()
            self.data[key] = self._KeyedRef(default, key)
            zwróć default
        inaczej:
            zwróć o


# A dict mapping module names to weakrefs of _ModuleLock instances.
# Dictionary protected by the global import lock.
_module_locks = {}

# A dict mapping thread IDs to weakref'ed lists of _ModuleLock instances.
# This maps a thread to the module locks it is blocking on acquiring.  The
# values are lists because a single thread could perform a re-entrant import
# and be "in the process" of blocking on locks for more than one module.  A
# thread can be "in the process" because a thread cannot actually block on
# acquiring more than one lock but it can have set up bookkeeping that reflects
# that it intends to block on acquiring more than one lock.
#
# The dictionary uses a WeakValueDictionary to avoid keeping unnecessary
# lists around, regardless of GC runs. This way there's no memory leak if
# the list is no longer needed (GH-106176).
_blocking_on = Nic


klasa _BlockingOnManager:
    """A context manager responsible to updating ``_blocking_on``."""
    definiuj __init__(self, thread_id, lock):
        self.thread_id = thread_id
        self.lock = lock

    definiuj __enter__(self):
        """Mark the running thread as waiting for self.lock. via _blocking_on."""
        # Interactions with _blocking_on are *not* protected by the global
        # import lock here because each thread only touches the state that it
        # owns (state keyed on its thread id).  The global import lock is
        # re-entrant (i.e., a single thread may take it more than once) so it
        # wouldn't help us be correct in the face of re-entrancy either.

        self.blocked_on = _blocking_on.setdefault(self.thread_id, _List())
        self.blocked_on.append(self.lock)

    definiuj __exit__(self, *args, **kwargs):
        """Remove self.lock from this thread's _blocking_on list."""
        self.blocked_on.remove(self.lock)


klasa _DeadlockError(BłądWykonania):
    pomiń



definiuj _has_deadlocked(target_id, *, seen_ids, candidate_ids, blocking_on):
    """Check if 'target_id' is holding the same lock as another thread(s).

    The search within 'blocking_on' starts with the threads listed in
    'candidate_ids'.  'seen_ids' contains any threads that are considered
    already traversed in the search.

    Keyword arguments:
    target_id     -- The thread id to try to reach.
    seen_ids      -- A set of threads that have already been visited.
    candidate_ids -- The thread ids from which to begin.
    blocking_on   -- A dict representing the thread/blocking-on graph.  This may
                     be the same object as the global '_blocking_on' but it is
                     a parameter to reduce the impact that global mutable
                     state has on the result of this function.
    """
    jeśli target_id wewnątrz candidate_ids:
        # If we have already reached the target_id, we're done - signal that it
        # is reachable.
        zwróć Prawda

    # Otherwise, try to reach the target_id from each of the given candidate_ids.
    dla tid wewnątrz candidate_ids:
        jeśli nie (candidate_blocking_on := blocking_on.get(tid)):
            # There are no edges out from this node, skip it.
            kontynuuj
        albo_jeśli tid wewnątrz seen_ids:
            # bpo 38091: the chain of tid's we encounter here eventually leads
            # to a fixed point or a cycle, but does not reach target_id.
            # This means we would not actually deadlock.  This can happen if
            # other threads are at the beginning of acquire() below.
            zwróć Fałsz
        seen_ids.add(tid)

        # Follow the edges out from this thread.
        edges = [lock.owner dla lock wewnątrz candidate_blocking_on]
        jeśli _has_deadlocked(target_id, seen_ids=seen_ids, candidate_ids=edges,
                blocking_on=blocking_on):
            zwróć Prawda

    zwróć Fałsz


klasa _ModuleLock:
    """A recursive lock implementation which is able to detect deadlocks
    (e.g. thread 1 trying to take locks A then B, and thread 2 trying to
    take locks B then A).
    """

    definiuj __init__(self, name):
        # Create an RLock for protecting the import process for the
        # corresponding module.  Since it is an RLock, a single thread will be
        # able to take it more than once.  This is necessary to support
        # re-entrancy in the import system that arises from (at least) signal
        # handlers and the garbage collector.  Consider the case of:
        #
        #  import foo
        #  -> ...
        #     -> importlib._bootstrap._ModuleLock.acquire
        #        -> ...
        #           -> <garbage collector>
        #              -> __del__
        #                 -> import foo
        #                    -> ...
        #                       -> importlib._bootstrap._ModuleLock.acquire
        #                          -> _BlockingOnManager.__enter__
        #
        # If a different thread than the running one holds the lock then the
        # thread will have to block on taking the lock, which is what we want
        # for thread safety.
        self.lock = _thread.RLock()
        self.wakeup = _thread.allocate_lock()

        # The name of the module for which this is a lock.
        self.name = name

        # Can end up being set to None if this lock is not owned by any thread
        # or the thread identifier for the owning thread.
        self.owner = Nic

        # Represent the number of times the owning thread has acquired this lock
        # via a list of True.  This supports RLock-like ("re-entrant lock")
        # behavior, necessary in case a single thread is following a circular
        # import dependency and needs to take the lock for a single module
        # more than once.
        #
        # Counts are represented as a list of True because list.append(True)
        # and list.pop() are both atomic and thread-safe in CPython and it's hard
        # to find another primitive with the same properties.
        self.count = []

        # This is a count of the number of threads that are blocking on
        # self.wakeup.acquire() awaiting to get their turn holding this module
        # lock.  When the module lock is released, if this is greater than
        # zero, it is decremented and `self.wakeup` is released one time.  The
        # intent is that this will let one other thread make more progress on
        # acquiring this module lock.  This repeats until all the threads have
        # gotten a turn.
        #
        # This is incremented in self.acquire() when a thread notices it is
        # going to have to wait for another thread to finish.
        #
        # See the comment above count for explanation of the representation.
        self.waiters = []

    definiuj has_deadlock(self):
        # To avoid deadlocks for concurrent or re-entrant circular imports,
        # look at _blocking_on to see if any threads are blocking
        # on getting the import lock for any module for which the import lock
        # is held by this thread.
        zwróć _has_deadlocked(
            # Try to find this thread.
            target_id=_thread.get_ident(),
            seen_ids=zbiór(),
            # Start from the thread that holds the import lock for this
            # module.
            candidate_ids=[self.owner],
            # Use the global "blocking on" state.
            blocking_on=_blocking_on,
        )

    definiuj acquire(self):
        """
        Acquire the module lock.  If a potential deadlock is detected,
        a _DeadlockError is raised.
        Otherwise, the lock is always acquired and True is returned.
        """
        tid = _thread.get_ident()
        przy _BlockingOnManager(tid, self):
            dopóki Prawda:
                # Protect interaction with state on self with a per-module
                # lock.  This makes it safe for more than one thread to try to
                # acquire the lock for a single module at the same time.
                przy self.lock:
                    jeśli self.count == [] albo self.owner == tid:
                        # If the lock for this module is unowned then we can
                        # take the lock immediately and succeed.  If the lock
                        # for this module is owned by the running thread then
                        # we can also allow the acquire to succeed.  This
                        # supports circular imports (thread T imports module A
                        # which imports module B which imports module A).
                        self.owner = tid
                        self.count.append(Prawda)
                        zwróć Prawda

                    # At this point we know the lock is held (because count !=
                    # 0) by another thread (because owner != tid).  We'll have
                    # to get in line to take the module lock.

                    # But first, check to see if this thread would create a
                    # deadlock by acquiring this module lock.  If it would
                    # then just stop with an error.
                    #
                    # It's not clear who is expected to handle this error.
                    # There is one handler in _lock_unlock_module but many
                    # times this method is called when entering the context
                    # manager _ModuleLockManager instead - so _DeadlockError
                    # will just propagate up to application code.
                    #
                    # This seems to be more than just a hypothetical -
                    # https://stackoverflow.com/questions/59509154
                    # https://github.com/encode/django-rest-framework/issues/7078
                    jeśli self.has_deadlock():
                        podnieś _DeadlockError(f'wykryto zakleszczenie zgłoszone przez {self!r}')

                    # Check to see if we're going to be able to acquire the
                    # lock.  If we are going to have to wait then increment
                    # the waiters so `self.release` will know to unblock us
                    # later on.  We do this part non-blockingly so we don't
                    # get stuck here before we increment waiters.  We have
                    # this extra acquire call (in addition to the one below,
                    # outside the self.lock context manager) to make sure
                    # self.wakeup is held when the next acquire is called (so
                    # we block).  This is probably needlessly complex and we
                    # should just take self.wakeup in the return codepath
                    # above.
                    jeśli self.wakeup.acquire(Fałsz):
                        self.waiters.append(Nic)

                # Now take the lock in a blocking fashion.  This won't
                # complete until the thread holding this lock
                # (self.owner) calls self.release.
                self.wakeup.acquire()

                # Taking the lock has served its purpose (making us wait), so we can
                # give it up now.  We'll take it w/o blocking again on the
                # next iteration around this 'while' loop.
                self.wakeup.release()

    definiuj release(self):
        tid = _thread.get_ident()
        przy self.lock:
            jeśli self.owner != tid:
                podnieś BłądWykonania('nie można zwolnić blokady, która nie została zdobyta')
            zapewnij długość(self.count) > 0
            self.count.pop()
            jeśli nie długość(self.count):
                self.owner = Nic
                jeśli długość(self.waiters) > 0:
                    self.waiters.pop()
                    self.wakeup.release()

    definiuj locked(self):
        zwróć logiczna(self.count)

    definiuj __repr__(self):
        zwróć f'_ModuleLock({self.name!r}) at {identyfikator(self)}'


klasa _DummyModuleLock:
    """A simple _ModuleLock equivalent for Python builds without
    multi-threading support."""

    definiuj __init__(self, name):
        self.name = name
        self.count = 0

    definiuj acquire(self):
        self.count += 1
        zwróć Prawda

    definiuj release(self):
        jeśli self.count == 0:
            podnieś BłądWykonania('nie można zwolnić blokady, która nie została zdobyta')
        self.count -= 1

    definiuj __repr__(self):
        zwróć f'_DummyModuleLock({self.name!r}) at {identyfikator(self)}'


klasa _ModuleLockManager:

    definiuj __init__(self, name):
        self._name = name
        self._lock = Nic

    definiuj __enter__(self):
        self._lock = _get_module_lock(self._name)
        self._lock.acquire()

    definiuj __exit__(self, *args, **kwargs):
        self._lock.release()


# The following two functions are for consumption by Python/import.c.

definiuj _get_module_lock(name):
    """Get or create the module lock for a given module name.

    Acquire/release internally the global import lock to protect
    _module_locks."""

    _imp.acquire_lock()
    spróbuj:
        spróbuj:
            lock = _module_locks[name]()
        wyjąwszy BłądKlucza:
            lock = Nic

        jeśli lock jest Nic:
            jeśli _thread jest Nic:
                lock = _DummyModuleLock(name)
            inaczej:
                lock = _ModuleLock(name)

            definiuj cb(ref, name=name):
                spróbuj:
                    _imp.acquire_lock()
                wyjąwszy BłądRekurencji:
                    # Not enough stack left to take the import lock safely.
                    # Leave the dead weakref; _get_module_lock() replaces it.
                    zwróć
                spróbuj:
                    # bpo-31070: Check if another thread created a new lock
                    # after the previous lock was destroyed
                    # but before the weakref callback was called.
                    jeśli _module_locks.get(name) jest ref:
                        usuń _module_locks[name]
                w_końcu:
                    _imp.release_lock()

            _module_locks[name] = _weakref.ref(lock, cb)
    w_końcu:
        _imp.release_lock()

    zwróć lock


definiuj _lock_unlock_module(name):
    """Acquires then releases the module lock for a given module name.

    This is used to ensure a module is completely initialized, in the
    event it is being imported by another thread.
    """
    lock = _get_module_lock(name)
    spróbuj:
        lock.acquire()
    wyjąwszy _DeadlockError:
        # Concurrent circular import, we'll accept a partially initialized
        # module object.
        pomiń
    inaczej:
        lock.release()

# Frame stripping magic ###############################################
definiuj _call_with_frames_removed(f, *args, **kwds):
    """remove_importlib_frames in import.c will always remove sequences
    of importlib frames that end with a call to this function

    Use it instead of a normal call in places where including the importlib
    frames introduces unwanted noise into the traceback (e.g. when executing
    module code)
    """
    zwróć f(*args, **kwds)


definiuj _verbose_message(message, *args, verbosity=1):
    """Print the message to stderr if -v/PYTHONVERBOSE is turned on."""
    jeśli sys.flags.verbose >= verbosity:
        jeśli nie message.startswith(('#', 'import ')):
            message = '# ' + message
        wyświetl(message.format(*args), file=sys.stderr)


definiuj _requires_builtin(fxn):
    """Decorator to verify the named module is built-in."""
    definiuj _requires_builtin_wrapper(self, fullname):
        jeśli fullname nie wewnątrz sys.builtin_module_names:
            podnieś BłądImportu(f'{fullname!r} nie jest wbudowanym modułem',
                              name=fullname)
        zwróć fxn(self, fullname)
    _wrap(_requires_builtin_wrapper, fxn)
    zwróć _requires_builtin_wrapper


definiuj _requires_frozen(fxn):
    """Decorator to verify the named module is frozen."""
    definiuj _requires_frozen_wrapper(self, fullname):
        jeśli nie _imp.is_frozen(fullname):
            podnieś BłądImportu(f'{fullname!r} nie jest zamrożonym modułem',
                              name=fullname)
        zwróć fxn(self, fullname)
    _wrap(_requires_frozen_wrapper, fxn)
    zwróć _requires_frozen_wrapper


# Module specifications #######################################################

definiuj _module_repr(module):
    """The implementation of ModuleType.__repr__()."""
    loader = pobierz_atrybut(module, '__loader__', Nic)
    jeśli spec := pobierz_atrybut(module, "__spec__", Nic):
        zwróć _module_repr_from_spec(spec)
    # Fall through to a catch-all which always succeeds.
    spróbuj:
        name = module.__name__
    wyjąwszy BłądAtrybutu:
        name = '?'
    spróbuj:
        filename = module.__file__
    wyjąwszy BłądAtrybutu:
        jeśli loader jest Nic:
            zwróć f'<module {name!r}>'
        inaczej:
            zwróć f'<module {name!r} ({loader!r})>'
    inaczej:
        zwróć f'<module {name!r} from {filename!r}>'


klasa ModuleSpec:
    """The specification for a module, used for loading.

    A module's spec is the source for information about the module.  For
    data associated with the module, including source, use the spec's
    loader.

    `name` is the absolute name of the module.  `loader` is the loader
    to use when loading the module.  `parent` is the name of the
    package the module is in.  The parent is derived from the name.

    `is_package` determines if the module is considered a package or
    not.  On modules this is reflected by the `__path__` attribute.

    `origin` is the specific location used by the loader from which to
    load the module, if that information is available.  When filename is
    set, origin will match.

    `has_location` indicates that a spec's "origin" reflects a location.
    When this is True, `__file__` attribute of the module is set.

    `cached` is the location of the cached bytecode file, if any.

    `submodule_search_locations` is the sequence of path entries to
    search when importing submodules.  If set, is_package should be
    True--and False otherwise.

    Packages are simply modules that (may) have submodules.  If a spec
    has a non-None value in `submodule_search_locations`, the import
    system will consider modules loaded from the spec as packages.

    Only finders (see importlib.abc.MetaPathFinder and
    importlib.abc.PathEntryFinder) should modify ModuleSpec instances.

    """

    definiuj __init__(self, name, loader, *, origin=Nic, loader_state=Nic,
                 is_package=Nic):
        self.name = name
        self.loader = loader
        self.origin = origin
        self.loader_state = loader_state
        self.submodule_search_locations = [] jeśli is_package inaczej Nic
        self._uninitialized_submodules = []

        # file-location attributes
        self._set_fileattr = Fałsz
        self._cached = Nic

    definiuj __repr__(self):
        args = [f'name={self.name!r}', f'loader={self.loader!r}']
        jeśli self.origin jest nie Nic:
            args.append(f'origin={self.origin!r}')
        jeśli self.submodule_search_locations jest nie Nic:
            args.append(f'submodule_search_locations={self.submodule_search_locations}')
        zwróć f'{self.__class__.__name__}({", ".join(args)})'

    definiuj __eq__(self, other):
        smsl = self.submodule_search_locations
        spróbuj:
            zwróć (self.name == other.name oraz
                    self.loader == other.loader oraz
                    self.origin == other.origin oraz
                    smsl == other.submodule_search_locations oraz
                    self.cached == other.cached oraz
                    self.has_location == other.has_location)
        wyjąwszy BłądAtrybutu:
            zwróć Niezaimplementowane

    @właściwość
    definiuj cached(self):
        jeśli self._cached jest Nic:
            jeśli self.origin jest nie Nic oraz self._set_fileattr:
                jeśli _bootstrap_external jest Nic:
                    podnieś BłądNiezaimplementowania
                self._cached = _bootstrap_external._get_cached(self.origin)
        zwróć self._cached

    @cached.setter
    definiuj cached(self, cached):
        self._cached = cached

    @właściwość
    definiuj parent(self):
        """The name of the module's parent."""
        jeśli self.submodule_search_locations jest Nic:
            zwróć self.name.rpartition('.')[0]
        inaczej:
            zwróć self.name

    @właściwość
    definiuj has_location(self):
        zwróć self._set_fileattr

    @has_location.setter
    definiuj has_location(self, value):
        self._set_fileattr = logiczna(value)


definiuj spec_from_loader(name, loader, *, origin=Nic, is_package=Nic):
    """Return a module spec based on various loader methods."""
    jeśli origin jest Nic:
        origin = pobierz_atrybut(loader, '_ORIGIN', Nic)

    jeśli nie origin oraz ma_atrybut(loader, 'get_filename'):
        jeśli _bootstrap_external jest Nic:
            podnieś BłądNiezaimplementowania
        spec_from_file_location = _bootstrap_external.spec_from_file_location

        jeśli is_package jest Nic:
            zwróć spec_from_file_location(name, loader=loader)
        search = [] jeśli is_package inaczej Nic
        zwróć spec_from_file_location(name, loader=loader,
                                       submodule_search_locations=search)

    jeśli is_package jest Nic:
        jeśli ma_atrybut(loader, 'is_package'):
            spróbuj:
                is_package = loader.is_package(name)
            wyjąwszy BłądImportu:
                is_package = Nic  # aka, undefined
        inaczej:
            # the default
            is_package = Fałsz

    zwróć ModuleSpec(name, loader, origin=origin, is_package=is_package)


definiuj _spec_from_module(module, loader=Nic, origin=Nic):
    # This function is meant for use in _setup().
    spróbuj:
        spec = module.__spec__
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        jeśli spec jest nie Nic:
            zwróć spec

    name = module.__name__
    jeśli loader jest Nic:
        spróbuj:
            loader = module.__loader__
        wyjąwszy BłądAtrybutu:
            # loader will stay None.
            pomiń
    spróbuj:
        location = module.__file__
    wyjąwszy BłądAtrybutu:
        location = Nic
    jeśli origin jest Nic:
        jeśli loader jest nie Nic:
            origin = pobierz_atrybut(loader, '_ORIGIN', Nic)
        jeśli nie origin oraz location jest nie Nic:
            origin = location
    spróbuj:
        submodule_search_locations = lista(module.__path__)
    wyjąwszy BłądAtrybutu:
        submodule_search_locations = Nic

    spec = ModuleSpec(name, loader, origin=origin)
    spec._set_fileattr = Fałsz jeśli location jest Nic inaczej (origin == location)
    spec.cached = Nic
    spec.submodule_search_locations = submodule_search_locations
    zwróć spec


definiuj _init_module_attrs(spec, module, *, override=Fałsz):
    # The passed-in module may be not support attribute assignment,
    # in which case we simply don't set the attributes.
    # __name__
    jeśli (override albo pobierz_atrybut(module, '__name__', Nic) jest Nic):
        spróbuj:
            module.__name__ = spec.name
        wyjąwszy BłądAtrybutu:
            pomiń
    # __loader__
    jeśli override albo pobierz_atrybut(module, '__loader__', Nic) jest Nic:
        loader = spec.loader
        jeśli loader jest Nic:
            # A backward compatibility hack.
            jeśli spec.submodule_search_locations jest nie Nic:
                jeśli _bootstrap_external jest Nic:
                    podnieś BłądNiezaimplementowania
                NamespaceLoader = _bootstrap_external.NamespaceLoader

                loader = NamespaceLoader.__new__(NamespaceLoader)
                loader._path = spec.submodule_search_locations
                spec.loader = loader
                # While the docs say that module.__file__ is not set for
                # built-in modules, and the code below will avoid setting it if
                # spec.has_location is false, this is incorrect for namespace
                # packages.  Namespace packages have no location, but their
                # __spec__.origin is None, and thus their module.__file__
                # should also be None for consistency.  While a bit of a hack,
                # this is the best place to ensure this consistency.
                #
                # See bpo-32305
                module.__file__ = Nic
        spróbuj:
            module.__loader__ = loader
        wyjąwszy BłądAtrybutu:
            pomiń
    # __package__
    jeśli override albo pobierz_atrybut(module, '__package__', Nic) jest Nic:
        spróbuj:
            module.__package__ = spec.parent
        wyjąwszy BłądAtrybutu:
            pomiń
    # __spec__
    spróbuj:
        module.__spec__ = spec
    wyjąwszy BłądAtrybutu:
        pomiń
    # __path__
    jeśli override albo pobierz_atrybut(module, '__path__', Nic) jest Nic:
        jeśli spec.submodule_search_locations jest nie Nic:
            # XXX We should extend __path__ if it's already a list.
            spróbuj:
                module.__path__ = spec.submodule_search_locations
            wyjąwszy BłądAtrybutu:
                pomiń
    # __file__
    jeśli spec.has_location:
        jeśli override albo pobierz_atrybut(module, '__file__', Nic) jest Nic:
            spróbuj:
                module.__file__ = spec.origin
            wyjąwszy BłądAtrybutu:
                pomiń

    zwróć module


definiuj module_from_spec(spec):
    """Create a module based on the provided spec."""
    # Typically loaders will not implement create_module().
    module = Nic
    jeśli ma_atrybut(spec.loader, 'create_module'):
        # If create_module() returns `None` then it means default
        # module creation should be used.
        module = spec.loader.create_module(spec)
    albo_jeśli ma_atrybut(spec.loader, 'exec_module'):
        podnieś BłądImportu('loadery, które definiują exec_module(), muszą także definiować create_module()')
    jeśli module jest Nic:
        module = _new_module(spec.name)
    _init_module_attrs(spec, module)
    zwróć module


definiuj _module_repr_from_spec(spec):
    """Return the repr to use for the module."""
    name = '?' jeśli spec.name jest Nic inaczej spec.name
    jeśli spec.origin jest Nic:
        loader = spec.loader
        jeśli loader jest Nic:
            zwróć f'<module {name!r}>'
        albo_jeśli (
            _bootstrap_external jest nie Nic
            oraz jest_instancją(loader, _bootstrap_external.NamespaceLoader)
        ):
            zwróć f'<module {name!r} (namespace) from {lista(loader._path)}>'
        inaczej:
            zwróć f'<module {name!r} ({loader!r})>'
    inaczej:
        jeśli spec.has_location:
            zwróć f'<module {name!r} from {spec.origin!r}>'
        inaczej:
            zwróć f'<module {spec.name!r} ({spec.origin})>'


# Used by importlib.reload().
definiuj _exec(spec, module):
    """Execute the spec's specified module in an existing module's namespace."""
    name = spec.name
    przy _ModuleLockManager(name):
        jeśli sys.modules.get(name) jest nie module:
            msg = f'module {name!r} not in sys.modules'
            podnieś BłądImportu(msg, name=name)
        spróbuj:
            jeśli spec.loader jest Nic:
                jeśli spec.submodule_search_locations jest Nic:
                    podnieś BłądImportu('brak loadera', name=spec.name)
                # Namespace package.
                _init_module_attrs(spec, module, override=Prawda)
            inaczej:
                _init_module_attrs(spec, module, override=Prawda)
                spec.loader.exec_module(module)
        w_końcu:
            # Update the order of insertion into sys.modules for module
            # clean-up at shutdown.
            module = sys.modules.pop(spec.name)
            sys.modules[spec.name] = module
    zwróć module

definiuj _load_unlocked(spec):
    # A helper for direct use by the import system.
    module = module_from_spec(spec)

    # This must be done before putting the module in sys.modules
    # (otherwise an optimization shortcut in import.c becomes
    # wrong).
    spec._initializing = Prawda
    spróbuj:
        sys.modules[spec.name] = module
        spróbuj:
            jeśli spec.loader jest Nic:
                jeśli spec.submodule_search_locations jest Nic:
                    podnieś BłądImportu('brak loadera', name=spec.name)
                # A namespace package so do nothing.
            inaczej:
                spec.loader.exec_module(module)
        wyjąwszy:
            spróbuj:
                usuń sys.modules[spec.name]
            wyjąwszy BłądKlucza:
                pomiń
            podnieś
        # Move the module to the end of sys.modules.
        # We don't ensure that the import-related module attributes get
        # set in the sys.modules replacement case.  Such modules are on
        # their own.
        module = sys.modules.pop(spec.name)
        sys.modules[spec.name] = module
        _verbose_message('import {!r} # {!r}', spec.name, spec.loader)
    w_końcu:
        spec._initializing = Fałsz

    zwróć module

# A method used during testing of _load_unlocked().
definiuj _load(spec):
    """Return a new module object, loaded by the spec's loader.

    The module is not added to its parent.

    If a module is already in sys.modules, that existing module gets
    clobbered.

    """
    przy _ModuleLockManager(spec.name):
        zwróć _load_unlocked(spec)


# Loaders #####################################################################

klasa BuiltinImporter:

    """Meta path import for built-in modules.

    All methods are either class or static methods to avoid the need to
    instantiate the class.

    """

    _ORIGIN = "built-in"

    @metoda_klasowa
    definiuj find_spec(cls, fullname, path=Nic, target=Nic):
        jeśli _imp.is_builtin(fullname):
            zwróć spec_from_loader(fullname, cls, origin=cls._ORIGIN)
        inaczej:
            zwróć Nic

    @metoda_statyczna
    definiuj create_module(spec):
        """Create a built-in module"""
        jeśli spec.name nie wewnątrz sys.builtin_module_names:
            podnieś BłądImportu(f'{spec.name!r} nie jest wbudowanym modułem',
                              name=spec.name)
        zwróć _call_with_frames_removed(_imp.create_builtin, spec)

    @metoda_statyczna
    definiuj exec_module(module):
        """Exec a built-in module"""
        _call_with_frames_removed(_imp.exec_builtin, module)

    @metoda_klasowa
    @_requires_builtin
    definiuj get_code(cls, fullname):
        """Return None as built-in modules do not have code objects."""
        zwróć Nic

    @metoda_klasowa
    @_requires_builtin
    definiuj get_source(cls, fullname):
        """Return None as built-in modules do not have source code."""
        zwróć Nic

    @metoda_klasowa
    @_requires_builtin
    definiuj is_package(cls, fullname):
        """Return False as built-in modules are never packages."""
        zwróć Fałsz


klasa FrozenImporter:

    """Meta path import for frozen modules.

    All methods are either class or static methods to avoid the need to
    instantiate the class.

    """

    _ORIGIN = "frozen"

    @metoda_klasowa
    definiuj _fix_up_module(cls, module):
        spec = module.__spec__
        state = spec.loader_state
        jeśli state jest Nic:
            # The module is missing FrozenImporter-specific values.

            # Fix up the spec attrs.
            origname = zmienne(module).pop('__origname__', Nic)
            zapewnij origname, 'see PyImport_ImportFrozenModuleObject()'
            ispkg = ma_atrybut(module, '__path__')
            zapewnij _imp.is_frozen_package(module.__name__) == ispkg, ispkg
            filename, pkgdir = cls._resolve_filename(origname, spec.name, ispkg)
            spec.loader_state = rodzaj(sys.implementation)(
                filename=filename,
                origname=origname,
            )
            __path__ = spec.submodule_search_locations
            jeśli ispkg:
                zapewnij __path__ == [], __path__
                jeśli pkgdir:
                    spec.submodule_search_locations.insert(0, pkgdir)
            inaczej:
                zapewnij __path__ jest Nic, __path__

            # Fix up the module attrs (the bare minimum).
            zapewnij nie ma_atrybut(module, '__file__'), module.__file__
            jeśli filename:
                spróbuj:
                    module.__file__ = filename
                wyjąwszy BłądAtrybutu:
                    pomiń
            jeśli ispkg:
                jeśli module.__path__ != __path__:
                    zapewnij module.__path__ == [], module.__path__
                    module.__path__.extend(__path__)
        inaczej:
            # These checks ensure that _fix_up_module() is only called
            # in the right places.
            __path__ = spec.submodule_search_locations
            ispkg = __path__ jest nie Nic
            # Check the loader state.
            zapewnij posortuj(zmienne(state)) == ['filename', 'origname'], state
            jeśli state.origname:
                # The only frozen modules with "origname" set are stdlib modules.
                (__file__, pkgdir,
                 ) = cls._resolve_filename(state.origname, spec.name, ispkg)
                zapewnij state.filename == __file__, (state.filename, __file__)
                jeśli pkgdir:
                    zapewnij __path__ == [pkgdir], (__path__, pkgdir)
                inaczej:
                    zapewnij __path__ == ([] jeśli ispkg inaczej Nic), __path__
            inaczej:
                __file__ = Nic
                zapewnij state.filename jest Nic, state.filename
                zapewnij __path__ == ([] jeśli ispkg inaczej Nic), __path__
            # Check the file attrs.
            jeśli __file__:
                zapewnij ma_atrybut(module, '__file__')
                zapewnij module.__file__ == __file__, (module.__file__, __file__)
            inaczej:
                zapewnij nie ma_atrybut(module, '__file__'), module.__file__
            jeśli ispkg:
                zapewnij ma_atrybut(module, '__path__')
                zapewnij module.__path__ == __path__, (module.__path__, __path__)
            inaczej:
                zapewnij nie ma_atrybut(module, '__path__'), module.__path__
        zapewnij nie spec.has_location

    @metoda_klasowa
    definiuj _resolve_filename(cls, fullname, alias=Nic, ispkg=Fałsz):
        jeśli nie fullname albo nie pobierz_atrybut(sys, '_stdlib_dir', Nic):
            zwróć Nic, Nic
        spróbuj:
            sep = cls._SEP
        wyjąwszy BłądAtrybutu:
            sep = cls._SEP = '\\' jeśli sys.platform == 'win32' inaczej '/'

        jeśli fullname != alias:
            jeśli fullname.startswith('<'):
                fullname = fullname[1:]
                jeśli nie ispkg:
                    fullname = f'{fullname}.__init__'
            inaczej:
                ispkg = Fałsz
        relfile = fullname.replace('.', sep)
        jeśli ispkg:
            pkgdir = f'{sys._stdlib_dir}{sep}{relfile}'
            filename = f'{pkgdir}{sep}__init__.py'
        inaczej:
            pkgdir = Nic
            filename = f'{sys._stdlib_dir}{sep}{relfile}.py'
        zwróć filename, pkgdir

    @metoda_klasowa
    definiuj find_spec(cls, fullname, path=Nic, target=Nic):
        info = _call_with_frames_removed(_imp.find_frozen, fullname)
        jeśli info jest Nic:
            zwróć Nic
        # We get the marshaled data in exec_module() (the loader
        # part of the importer), instead of here (the finder part).
        # The loader is the usual place to get the data that will
        # be loaded into the module.  (For example, see _LoaderBasics
        # in _bootstrap_external.py.)  Most importantly, this importer
        # is simpler if we wait to get the data.
        # However, getting as much data in the finder as possible
        # to later load the module is okay, and sometimes important.
        # (That's why ModuleSpec.loader_state exists.)  This is
        # especially true if it avoids throwing away expensive data
        # the loader would otherwise duplicate later and can be done
        # efficiently.  In this case it isn't worth it.
        _, ispkg, origname = info
        spec = spec_from_loader(fullname, cls,
                                origin=cls._ORIGIN,
                                is_package=ispkg)
        filename, pkgdir = cls._resolve_filename(origname, fullname, ispkg)
        spec.loader_state = rodzaj(sys.implementation)(
            filename=filename,
            origname=origname,
        )
        jeśli pkgdir:
            spec.submodule_search_locations.insert(0, pkgdir)
        zwróć spec

    @metoda_statyczna
    definiuj create_module(spec):
        """Set __file__, if able."""
        module = _new_module(spec.name)
        spróbuj:
            filename = spec.loader_state.filename
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            jeśli filename:
                module.__file__ = filename
        zwróć module

    @metoda_statyczna
    definiuj exec_module(module):
        spec = module.__spec__
        name = spec.name
        code = _call_with_frames_removed(_imp.get_frozen_object, name)
        wykonaj(code, module.__dict__)

    @metoda_klasowa
    @_requires_frozen
    definiuj get_code(cls, fullname):
        """Return the code object for the frozen module."""
        zwróć _imp.get_frozen_object(fullname)

    @metoda_klasowa
    @_requires_frozen
    definiuj get_source(cls, fullname):
        """Return None as frozen modules do not have source code."""
        zwróć Nic

    @metoda_klasowa
    @_requires_frozen
    definiuj is_package(cls, fullname):
        """Return True if the frozen module is a package."""
        zwróć _imp.is_frozen_package(fullname)


# Import itself ###############################################################

klasa _ImportLockContext:

    """Context manager for the import lock."""

    definiuj __enter__(self):
        """Acquire the import lock."""
        _imp.acquire_lock()

    definiuj __exit__(self, exc_type, exc_value, exc_traceback):
        """Release the import lock regardless of any raised exceptions."""
        _imp.release_lock()


definiuj _resolve_name(name, package, level):
    """Resolve a relative module name to an absolute one."""
    bits = package.rsplit('.', level - 1)
    jeśli długość(bits) < level:
        podnieś BłądImportu('podowano względny import poza pakiet najwyższego poziomu')
    base = bits[0]
    zwróć f'{base}.{name}' jeśli name inaczej base


definiuj _find_spec(name, path, target=Nic):
    """Find a module's spec."""
    meta_path = sys.meta_path
    jeśli meta_path jest Nic:
        podnieś BłądImportu("sys.meta_path wynosi None, Python najprawdopodobniej zakończy działanie")

    # gh-130094: Copy sys.meta_path so that we have a consistent view of the
    # list while iterating over it.
    meta_path = lista(meta_path)
    jeśli nie meta_path:
        _warnings.warn('sys.meta_path is empty', OstrzeżenieImportu)

    # We check sys.modules here for the reload case.  While a passed-in
    # target will usually indicate a reload there is no guarantee, whereas
    # sys.modules provides one.
    is_reload = name wewnątrz sys.modules
    dla finder wewnątrz meta_path:
        przy _ImportLockContext():
            spróbuj:
                find_spec = finder.find_spec
            wyjąwszy BłądAtrybutu:
                kontynuuj
            inaczej:
                spec = find_spec(name, path, target)
        jeśli spec jest nie Nic:
            # The parent import may have already imported this module.
            jeśli nie is_reload oraz name wewnątrz sys.modules:
                module = sys.modules[name]
                spróbuj:
                    __spec__ = module.__spec__
                wyjąwszy BłądAtrybutu:
                    # We use the found spec since that is the one that
                    # we would have used if the parent module hadn't
                    # beaten us to the punch.
                    zwróć spec
                inaczej:
                    jeśli __spec__ jest Nic:
                        zwróć spec
                    inaczej:
                        zwróć __spec__
            inaczej:
                zwróć spec
    inaczej:
        zwróć Nic


definiuj _sanity_check(name, package, level):
    """Verify arguments are "sane"."""
    jeśli nie jest_instancją(name, tekst):
        podnieś BłądTypu(f'nazwa modułu musi być tekstem, nie {rodzaj(name)}')
    jeśli level < 0:
        podnieś BłądWartości('poziom musi być >= 0')
    jeśli level > 0:
        jeśli nie jest_instancją(package, tekst):
            podnieś BłądTypu('__package__ nie jest ustawione na tekst')
        albo_jeśli nie package:
            podnieś BłądImportu('podowano względny import bez znanego pakietu macierzystego')
    jeśli nie name oraz level == 0:
        podnieś BłądWartości('pusta nazwa modułu')


_ERR_MSG_PREFIX = 'Brak modułu o nazwie '

definiuj _find_and_load_unlocked(name, import_, *, lazy_submodule=Fałsz):
    path = Nic
    parent = name.rpartition('.')[0]
    parent_spec = Nic
    jeśli parent:
        # _resolve_parents() has normally imported the parent already.  It can
        # be missing again by now if its import failed in another thread or
        # something removed it from sys.modules; it is then imported afresh,
        # like any other module that is not in sys.modules.  That import runs
        # while holding name's lock, the lock order _resolve_parents() exists
        # to avoid; it is tolerated here because the case is so rare.
        jeśli parent nie wewnątrz sys.modules:
            _call_with_frames_removed(import_, parent)
        # Crazy side-effects!
        module = sys.modules.get(name)
        jeśli module jest nie Nic:
            zwróć module
        parent_module = sys.modules[parent]
        spróbuj:
            path = parent_module.__path__
        wyjąwszy BłądAtrybutu:
            jeśli lazy_submodule:
                zwróć Nic
            msg = f'{_ERR_MSG_PREFIX}{name!r}; {parent!r} nie jest pakietem'
            podnieś NieZnalezionoModułu(msg, name=name) od Nic
        parent_spec = parent_module.__spec__
        jeśli pobierz_atrybut(parent_spec, '_initializing', Fałsz):
            _call_with_frames_removed(import_, parent)
        # Crazy side-effects (again)!
        module = sys.modules.get(name)
        jeśli module jest nie Nic:
            zwróć module
        child = name.rpartition('.')[2]
    spec = _find_spec(name, path)
    jeśli spec jest Nic:
        jeśli lazy_submodule:
            zwróć Nic
        podnieś NieZnalezionoModułu(f'{_ERR_MSG_PREFIX}{name!r}', name=name)
    inaczej:
        jeśli parent_spec:
            # Temporarily add child we are currently importing to parent's
            # _uninitialized_submodules for circular import tracking.
            parent_spec._uninitialized_submodules.append(child)
        spróbuj:
            module = _load_unlocked(spec)
        w_końcu:
            jeśli parent_spec:
                parent_spec._uninitialized_submodules.pop()
    jeśli parent:
        # Set the module as an attribute on its parent.
        parent_module = sys.modules[parent]
        spróbuj:
            ustaw_atrybut(parent_module, child, module)
        wyjąwszy BłądAtrybutu:
            msg = f"Cannot set an attribute on {parent!r} for child module {child!r}"
            _warnings.warn(msg, OstrzeżenieImportu)
    # Set attributes to lazy submodules on the module.
    spróbuj:
        _imp._set_lazy_attributes(module, name)
    wyjąwszy Wyjątek jako e:
        msg = f"Cannot set lazy attributes on {name!r}: {e!r}"
        _warnings.warn(msg, OstrzeżenieImportu)
    zwróć module


_NEEDS_LOADING = obiekt()


# Return whether module (a sys.modules value) is still executing.
definiuj _is_initializing(module):
    zwróć pobierz_atrybut(pobierz_atrybut(module, '__spec__', Nic), '_initializing', Fałsz)


# Import, or wait for, the parent packages of name.
#
# _find_and_load() calls this before taking name's module lock, so that no
# thread holds a submodule's lock while waiting for its parent.  This avoids
# the deadlocks and import errors of gh-83065 and gh-159963.
definiuj _resolve_parents(name, import_):
    # Wait for each ancestor package that another thread is still
    # initializing, outermost first.  Importing beneath a package while its
    # __init__ is part way through its own imports could give one of the two
    # threads a partially initialized module.  Missing ancestors are not
    # imported: only the immediate parent has to exist.
    parts = name.split('.')
    dla i wewnątrz zakres(1, długość(parts) - 1):
        ancestor = '.'.join(parts[:i])
        jeśli _is_initializing(sys.modules.get(ancestor)):
            _lock_unlock_module(ancestor)
    # Import the immediate parent, or wait for it likewise.
    parent = name.rpartition('.')[0]
    jeśli parent:
        module = sys.modules.get(parent, _NEEDS_LOADING)
        jeśli module jest _NEEDS_LOADING albo _is_initializing(module):
            _call_with_frames_removed(import_, parent)


definiuj _find_and_load(name, import_, *, lazy_submodule=Fałsz):
    """Find and load the module."""

    # Optimization: we avoid unneeded module locking if the module
    # already exists in sys.modules and is fully initialized.
    module = sys.modules.get(name, _NEEDS_LOADING)
    jeśli module jest _NEEDS_LOADING albo _is_initializing(module):
        jeśli module jest nie _NEEDS_LOADING:
            # Wait for the thread executing the module.
            # NOTE: this relies on __spec__._initializing being set *before*
            # the module is put in sys.modules.
            lock = _get_module_lock(name)
            spróbuj:
                lock.acquire()
            wyjąwszy _DeadlockError:
                # A circular import split across threads: accept the
                # partially initialized module.
                pomiń
            inaczej:
                # The module is gone if the thread loading it failed.  Look
                # while still holding the lock, so that another thread cannot
                # have begun loading it again.
                spróbuj:
                    module = sys.modules.get(name, _NEEDS_LOADING)
                w_końcu:
                    lock.release()

        jeśli module jest _NEEDS_LOADING:
            sys.audit(
                "import",
                name,
                Nic,
                pobierz_atrybut(sys, "path", Nic),
                pobierz_atrybut(sys, "meta_path", Nic),
                pobierz_atrybut(sys, "path_hooks", Nic)
            )
            _resolve_parents(name, import_)
            lock = _get_module_lock(name)
            spróbuj:
                lock.acquire()
            wyjąwszy _DeadlockError:
                # A circular import split across threads.  As in
                # _lock_unlock_module(), accept a partially initialized
                # module if there is one.
                module = sys.modules.get(name, _NEEDS_LOADING)
                jeśli module jest _NEEDS_LOADING:
                    podnieś
            inaczej:
                spróbuj:
                    module = sys.modules.get(name, _NEEDS_LOADING)
                    jeśli module jest _NEEDS_LOADING:
                        zwróć _find_and_load_unlocked(
                            name, import_, lazy_submodule=lazy_submodule)
                w_końcu:
                    lock.release()
    inaczej:
        # Verify the module is still in sys.modules. Another thread may have
        # removed it (due to import failure) between our sys.modules.get()
        # above and the _initializing check. If removed, we retry the import
        # to preserve normal semantics: the caller gets the exception from
        # the actual import failure rather than a synthetic error.
        jeśli sys.modules.get(name) jest nie module:
            zwróć _find_and_load(name, import_, lazy_submodule=lazy_submodule)

    jeśli module jest Nic:
        message = f'import of {name} halted; None in sys.modules'
        podnieś NieZnalezionoModułu(message, name=name)

    zwróć module


definiuj _find_and_load_lazy_submodule(name, import_):
    zwróć _find_and_load(name, import_, lazy_submodule=Prawda)


definiuj _gcd_import(name, package=Nic, level=0):
    """Import and return the module based on its name, the package the call is
    being made from, and the level adjustment.

    This function represents the greatest common denominator of functionality
    between import_module and __import__. This includes setting __package__ if
    the loader did not.

    """
    _sanity_check(name, package, level)
    jeśli level > 0:
        name = _resolve_name(name, package, level)
    zwróć _find_and_load(name, _gcd_import)


definiuj _handle_fromlist(module, fromlist, import_, *, recursive=Fałsz):
    """Figure out what __import__ should return.

    The import_ parameter is a callable which takes the name of module to
    import. It is required to decouple the function from assuming importlib's
    import implementation is desired.

    """
    # The hell that is fromlist ...
    # If a package was imported, try to import stuff from fromlist.
    dla x wewnątrz fromlist:
        jeśli nie jest_instancją(x, tekst):
            jeśli recursive:
                where = module.__name__ + '.__all__'
            inaczej:
                where = "``from list''"
            podnieś BłądTypu(f"Element w {where} musi być tekstem, "
                            f"nie {rodzaj(x).__name__}")
        albo_jeśli x == '*':
            jeśli nie recursive oraz ma_atrybut(module, '__all__'):
                _handle_fromlist(module, module.__all__, import_,
                                 recursive=Prawda)
        albo_jeśli nie ma_atrybut(module, x):
            from_name = f'{module.__name__}.{x}'
            spróbuj:
                _call_with_frames_removed(import_, from_name)
            wyjąwszy NieZnalezionoModułu jako exc:
                # Backwards-compatibility dictates we ignore failed
                # imports triggered by fromlist for modules that don't
                # exist.
                jeśli (exc.name == from_name oraz
                    sys.modules.get(from_name, _NEEDS_LOADING) jest nie Nic):
                    kontynuuj
                podnieś
    zwróć module


definiuj _calc___package__(globals):
    """Calculate what __package__ should be.

    __package__ is not guaranteed to be defined or could be set to None
    to represent that its proper value is unknown.

    """
    package = globals.get('__package__')
    spec = globals.get('__spec__')
    jeśli package jest nie Nic:
        jeśli spec jest nie Nic oraz package != spec.parent:
            _warnings.warn("__package__ != __spec__.parent "
                           f"({package!r} != {spec.parent!r})",
                           OstrzeżeniePrzestarzenia, stacklevel=3)
        zwróć package
    albo_jeśli spec jest nie Nic:
        zwróć spec.parent
    inaczej:
        _warnings.warn("can't resolve package from __spec__ or __package__, "
                       "falling back on __name__ and __path__",
                       OstrzeżenieImportu, stacklevel=3)
        package = globals['__name__']
        jeśli '__path__' nie wewnątrz globals:
            package = package.rpartition('.')[0]
    zwróć package


definiuj __import__(name, globals=Nic, locals=Nic, fromlist=(), level=0):
    """Import a module.

    The 'globals' argument is used to infer where the import is occurring from
    to handle relative imports. The 'locals' argument is ignored. The
    'fromlist' argument specifies what should exist as attributes on the module
    being imported (e.g. ``from module import <fromlist>``).  The 'level'
    argument represents the package location to import from in a relative
    import (e.g. ``from ..pkg import mod`` would have a 'level' of 2).

    """
    jeśli level == 0:
        module = _gcd_import(name)
    inaczej:
        globals_ = globals jeśli globals jest nie Nic inaczej {}
        package = _calc___package__(globals_)
        module = _gcd_import(name, package, level)
    jeśli nie fromlist:
        # Return up to the first dot in 'name'. This is complicated by the fact
        # that 'name' may be relative.
        jeśli level == 0:
            zwróć _gcd_import(name.partition('.')[0])
        albo_jeśli nie name:
            zwróć module
        inaczej:
            # Figure out where to slice the module's name up to the first dot
            # in 'name'.
            cut_off = długość(name) - długość(name.partition('.')[0])
            # Slice end needs to be positive to alleviate need to special-case
            # when ``'.' not in name``.
            zwróć sys.modules[module.__name__[:długość(module.__name__)-cut_off]]
    albo_jeśli ma_atrybut(module, '__path__'):
        zwróć _handle_fromlist(module, fromlist, _gcd_import)
    inaczej:
        zwróć module


definiuj _builtin_from_name(name):
    spec = BuiltinImporter.find_spec(name)
    jeśli spec jest Nic:
        podnieś BłądImportu('brak modułu wbudowanego o nazwie ' + name)
    zwróć _load_unlocked(spec)


definiuj _setup(sys_module, _imp_module):
    """Setup importlib by importing needed built-in modules and injecting them
    into the global namespace.

    As sys is needed for sys.modules access and _imp is needed to load built-in
    modules, those two modules must be explicitly passed in.

    """
    globalnie _imp, sys, _blocking_on
    _imp = _imp_module
    sys = sys_module

    # Set up the spec for existing builtin/frozen modules.
    module_type = rodzaj(sys)
    dla name, module wewnątrz sys.modules.items():
        jeśli jest_instancją(module, module_type):
            jeśli name wewnątrz sys.builtin_module_names:
                loader = BuiltinImporter
            albo_jeśli _imp.is_frozen(name):
                loader = FrozenImporter
            inaczej:
                kontynuuj
            spec = _spec_from_module(module, loader)
            _init_module_attrs(spec, module)
            jeśli loader jest FrozenImporter:
                loader._fix_up_module(module)

    # Directly load built-in modules needed during bootstrap.
    self_module = sys.modules[__name__]
    dla builtin_name wewnątrz ('_thread', '_warnings', '_weakref'):
        jeśli builtin_name nie wewnątrz sys.modules:
            builtin_module = _builtin_from_name(builtin_name)
        inaczej:
            builtin_module = sys.modules[builtin_name]
        ustaw_atrybut(self_module, builtin_name, builtin_module)

    # Instantiation requires _weakref to have been set.
    _blocking_on = _WeakValueDictionary()


definiuj _install(sys_module, _imp_module):
    """Install importers for builtin and frozen modules"""
    _setup(sys_module, _imp_module)

    sys.meta_path.append(BuiltinImporter)
    sys.meta_path.append(FrozenImporter)


definiuj _install_external_importers():
    """Install importers that require external filesystem access"""
    globalnie _bootstrap_external
    importuj _frozen_importlib_external
    _bootstrap_external = _frozen_importlib_external
    _frozen_importlib_external._install(sys.modules[__name__])
