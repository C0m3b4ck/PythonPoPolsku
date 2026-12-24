"""Thread-local objects.

(Note that this module provides a Python version of the threading.local
 class.  Depending on the version of Python you're using, there may be a
 faster one available.  You should always import the `local` class from
 `threading`.)
"""

od weakref importuj ref
od contextlib importuj contextmanager

__all__ = ["local"]

# We need to use objects from the threading module, but the threading
# module may also want to use our `local` class, if support for locals
# isn't compiled in to the `thread` module.  This creates potential problems
# with circular imports.  For that reason, we don't import `threading`
# until the bottom of this file (a hack sufficient to worm around the
# potential problems).  Note that all platforms on CPython do have support
# for locals in the `thread` module, and there is no circular import problem
# then, so problems introduced by fiddling the order of imports here won't
# manifest.

klasa _localimpl:
    """A class managing thread-local dicts"""
    __slots__ = 'key', 'dicts', 'localargs', 'locallock', '__weakref__'

    definiuj __init__(self):
        # The key used in the Thread objects' attribute dicts.
        # We keep it a string for speed but make it unlikely to clash with
        # a "real" attribute.
        self.key = '_threading_local._localimpl.' + tekst(identyfikator(self))
        # { id(Thread) -> (ref(Thread), thread-local dict) }
        self.dicts = {}

    definiuj get_dict(self):
        """Return the dict for the current thread. Raises KeyError if none
        defined."""
        thread = current_thread()
        zwróć self.dicts[identyfikator(thread)][1]

    definiuj create_dict(self):
        """Create a new dict for the current thread, and return it."""
        localdict = {}
        key = self.key
        thread = current_thread()
        idt = identyfikator(thread)
        definiuj local_deleted(_, key=key):
            # When the localimpl is deleted, remove the thread attribute.
            thread = wrthread()
            jeśli thread jest nie Nic:
                usuń thread.__dict__[key]
        definiuj thread_deleted(_, idt=idt):
            # When the thread is deleted, remove the local dict.
            # Note that this is suboptimal if the thread object gets
            # caught in a reference loop. We would like to be called
            # as soon as the OS-level thread ends instead.
            local = wrlocal()
            jeśli local jest nie Nic:
                local.dicts.pop(idt)
        wrlocal = ref(self, local_deleted)
        wrthread = ref(thread, thread_deleted)
        thread.__dict__[key] = wrlocal
        self.dicts[idt] = wrthread, localdict
        zwróć localdict


@contextmanager
definiuj _patch(self):
    impl = obiekt.__getattribute__(self, '_local__impl')
    spróbuj:
        dct = impl.get_dict()
    wyjąwszy BłądKlucza:
        dct = impl.create_dict()
        args, kw = impl.localargs
        self.__init__(*args, **kw)
    przy impl.locallock:
        obiekt.__setattr__(self, '__dict__', dct)
        wydaj


klasa local:
    __slots__ = '_local__impl', '__dict__'

    definiuj __new__(cls, /, *args, **kw):
        jeśli (args albo kw) oraz (cls.__init__ jest obiekt.__init__):
            podnieś BłądTypu("Argumenty inicjalizacji nie są obsługiwane")
        self = obiekt.__new__(cls)
        impl = _localimpl()
        impl.localargs = (args, kw)
        impl.locallock = RLock()
        obiekt.__setattr__(self, '_local__impl', impl)
        # We need to create the thread dict in anticipation of
        # __init__ being called, to make sure we don't call it
        # again ourselves.
        impl.create_dict()
        zwróć self

    definiuj __getattribute__(self, name):
        przy _patch(self):
            zwróć obiekt.__getattribute__(self, name)

    definiuj __setattr__(self, name, value):
        jeśli name == '__dict__':
            podnieś BłądAtrybutu(
                "Atrybut '__dict__' obiektu %r jest tylko do odczytu"
                % self.__class__.__name__)
        przy _patch(self):
            zwróć obiekt.__setattr__(self, name, value)

    definiuj __delattr__(self, name):
        jeśli name == '__dict__':
            podnieś BłądAtrybutu(
                "Atrybut '__dict__' obiektu %r jest tylko do odczytu"
                % self.__class__.__name__)
        przy _patch(self):
            zwróć obiekt.__delattr__(self, name)


od threading importuj current_thread, RLock
