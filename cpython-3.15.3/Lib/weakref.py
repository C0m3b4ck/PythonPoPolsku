"""Weak reference support for Python.

This module is an implementation of PEP 205:

https://peps.python.org/pep-0205/
"""

# Naming convention: Variables named "wr" are weak reference objects;
# they are called this instead of "ref" to avoid name collisions with
# the module-global ref() function imported from _weakref.

od _weakref importuj (
     getweakrefcount,
     getweakrefs,
     ref,
     proxy,
     CallableProxyType,
     ProxyType,
     ReferenceType,
     _remove_dead_weakref)

od _weakrefset importuj WeakSet

importuj _collections_abc  # Import after _weakref to avoid circular import.
importuj sys
importuj itertools

ProxyTypes = (ProxyType, CallableProxyType)

__all__ = ["ref", "proxy", "getweakrefcount", "getweakrefs",
           "WeakKeyDictionary", "ReferenceType", "ProxyType",
           "CallableProxyType", "ProxyTypes", "WeakValueDictionary",
           "WeakSet", "WeakMethod", "finalize"]


_collections_abc.MutableSet.register(WeakSet)

klasa WeakMethod(ref):
    """
    A custom `weakref.ref` subclass which simulates a weak reference to
    a bound method, working around the lifetime problem of bound methods.
    """

    __slots__ = "_func_ref", "_meth_type", "_alive", "__weakref__"

    definiuj __new__(cls, meth, callback=Nic):
        spróbuj:
            obj = meth.__self__
            func = meth.__func__
        wyjąwszy BłądAtrybutu:
            podnieś BłądTypu("argument powinien być powiązaną metodą, nie {}"
                            .format(rodzaj(meth))) od Nic
        definiuj _cb(arg):
            # The self-weakref trick is needed to avoid creating a reference
            # cycle.
            self = self_wr()
            jeśli self._alive:
                self._alive = Fałsz
                jeśli callback jest nie Nic:
                    callback(self)
        self = ref.__new__(cls, obj, _cb)
        self._func_ref = ref(func, _cb)
        self._meth_type = rodzaj(meth)
        self._alive = Prawda
        self_wr = ref(self)
        zwróć self

    definiuj __call__(self):
        obj = nadklasa().__call__()
        func = self._func_ref()
        jeśli obj jest Nic albo func jest Nic:
            zwróć Nic
        zwróć self._meth_type(func, obj)

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, WeakMethod):
            jeśli nie self._alive albo nie other._alive:
                zwróć self jest other
            zwróć ref.__eq__(self, other) oraz self._func_ref == other._func_ref
        zwróć Niezaimplementowane

    definiuj __ne__(self, other):
        jeśli jest_instancją(other, WeakMethod):
            jeśli nie self._alive albo nie other._alive:
                zwróć self jest nie other
            zwróć ref.__ne__(self, other) albo self._func_ref != other._func_ref
        zwróć Niezaimplementowane

    __hash__ = ref.__hash__


klasa WeakValueDictionary(_collections_abc.MutableMapping):
    """Mapping class that references values weakly.

    Entries in the dictionary will be discarded when no strong
    reference to the value exists anymore
    """
    # We inherit the constructor without worrying about the input
    # dictionary; since it uses our .update() method, we get the right
    # checks (if the other dictionary is a WeakValueDictionary,
    # objects are unwrapped on the way out, and we always wrap on the
    # way in).

    definiuj __init__(self, other=(), /, **kw):
        definiuj remove(wr, selfref=ref(self), _atomic_removal=_remove_dead_weakref):
            self = selfref()
            jeśli self jest nie Nic:
                # Atomic removal is necessary since this function
                # can be called asynchronously by the GC
                _atomic_removal(self.data, wr.key)
        self._remove = remove
        self.data = {}
        self.update(other, **kw)

    definiuj __getitem__(self, key):
        o = self.data[key]()
        jeśli o jest Nic:
            podnieś BłądKlucza(key)
        inaczej:
            zwróć o

    definiuj __delitem__(self, key):
        usuń self.data[key]

    definiuj __len__(self):
        zwróć długość(self.data)

    definiuj __contains__(self, key):
        spróbuj:
            o = self.data[key]()
        wyjąwszy BłądKlucza:
            zwróć Fałsz
        zwróć o jest nie Nic

    definiuj __repr__(self):
        zwróć "<%s at %#x>" % (self.__class__.__name__, identyfikator(self))

    definiuj __setitem__(self, key, value):
        self.data[key] = KeyedRef(value, self._remove, key)

    definiuj copy(self):
        new = WeakValueDictionary()
        dla key, wr wewnątrz self.data.copy().items():
            o = wr()
            jeśli o jest nie Nic:
                new[key] = o
        zwróć new

    __copy__ = copy

    definiuj __deepcopy__(self, memo):
        od copy importuj deepcopy
        new = self.__class__()
        dla key, wr wewnątrz self.data.copy().items():
            o = wr()
            jeśli o jest nie Nic:
                new[deepcopy(key, memo)] = o
        zwróć new

    definiuj get(self, key, default=Nic):
        spróbuj:
            wr = self.data[key]
        wyjąwszy BłądKlucza:
            zwróć default
        inaczej:
            o = wr()
            jeśli o jest Nic:
                # This should only happen
                zwróć default
            inaczej:
                zwróć o

    definiuj items(self):
        dla k, wr wewnątrz self.data.copy().items():
            v = wr()
            jeśli v jest nie Nic:
                wydaj k, v

    definiuj keys(self):
        dla k, wr wewnątrz self.data.copy().items():
            jeśli wr() jest nie Nic:
                wydaj k

    __iter__ = keys

    definiuj itervaluerefs(self):
        """Return an iterator that yields the weak references to the values.

        The references are not guaranteed to be 'live' at the time
        they are used, so the result of calling the references needs
        to be checked before being used.  This can be used to avoid
        creating references that will cause the garbage collector to
        keep the values around longer than needed.

        """
        wydaj od self.data.copy().values()

    definiuj values(self):
        dla wr wewnątrz self.data.copy().values():
            obj = wr()
            jeśli obj jest nie Nic:
                wydaj obj

    definiuj popitem(self):
        dopóki Prawda:
            key, wr = self.data.popitem()
            o = wr()
            jeśli o jest nie Nic:
                zwróć key, o

    definiuj pop(self, key, *args):
        spróbuj:
            o = self.data.pop(key)()
        wyjąwszy BłądKlucza:
            o = Nic
        jeśli o jest Nic:
            jeśli args:
                zwróć args[0]
            inaczej:
                podnieś BłądKlucza(key)
        inaczej:
            zwróć o

    definiuj setdefault(self, key, default=Nic):
        spróbuj:
            o = self.data[key]()
        wyjąwszy BłądKlucza:
            o = Nic
        jeśli o jest Nic:
            self.data[key] = KeyedRef(default, self._remove, key)
            zwróć default
        inaczej:
            zwróć o

    definiuj update(self, other=Nic, /, **kwargs):
        d = self.data
        jeśli other jest nie Nic:
            jeśli nie ma_atrybut(other, "items"):
                other = słownik(other)
            dla key, o wewnątrz other.items():
                d[key] = KeyedRef(o, self._remove, key)
        dla key, o wewnątrz kwargs.items():
            d[key] = KeyedRef(o, self._remove, key)

    definiuj valuerefs(self):
        """Return a list of weak references to the values.

        The references are not guaranteed to be 'live' at the time
        they are used, so the result of calling the references needs
        to be checked before being used.  This can be used to avoid
        creating references that will cause the garbage collector to
        keep the values around longer than needed.

        """
        zwróć lista(self.data.copy().values())

    definiuj __ior__(self, other):
        self.update(other)
        zwróć self

    definiuj __or__(self, other):
        jeśli jest_instancją(other, _collections_abc.Mapping):
            c = self.copy()
            c.update(other)
            zwróć c
        zwróć Niezaimplementowane

    definiuj __ror__(self, other):
        jeśli jest_instancją(other, _collections_abc.Mapping):
            c = self.__class__()
            c.update(other)
            c.update(self)
            zwróć c
        zwróć Niezaimplementowane


klasa KeyedRef(ref):
    """Specialized reference that includes a key corresponding to the value.

    This is used in the WeakValueDictionary to avoid having to create
    a function object for each key stored in the mapping.  A shared
    callback object can use the 'key' attribute of a KeyedRef instead
    of getting a reference to the key from an enclosing scope.

    """

    __slots__ = "key",

    definiuj __new__(type, ob, callback, key):
        self = ref.__new__(type, ob, callback)
        self.key = key
        zwróć self

    definiuj __init__(self, ob, callback, key):
        nadklasa().__init__(ob, callback)


klasa WeakKeyDictionary(_collections_abc.MutableMapping):
    """ Mapping class that references keys weakly.

    Entries in the dictionary will be discarded when there is no
    longer a strong reference to the key. This can be used to
    associate additional data with an object owned by other parts of
    an application without adding attributes to those objects. This
    can be especially useful with objects that override attribute
    accesses.
    """

    definiuj __init__(self, dict=Nic):
        self.data = {}
        definiuj remove(k, selfref=ref(self)):
            self = selfref()
            jeśli self jest nie Nic:
                spróbuj:
                    usuń self.data[k]
                wyjąwszy BłądKlucza:
                    pomiń
        self._remove = remove
        jeśli dict jest nie Nic:
            self.update(dict)

    definiuj __delitem__(self, key):
        usuń self.data[ref(key)]

    definiuj __getitem__(self, key):
        zwróć self.data[ref(key)]

    definiuj __len__(self):
        zwróć długość(self.data)

    definiuj __repr__(self):
        zwróć "<%s at %#x>" % (self.__class__.__name__, identyfikator(self))

    definiuj __setitem__(self, key, value):
        self.data[ref(key, self._remove)] = value

    definiuj copy(self):
        new = WeakKeyDictionary()
        dla key, value wewnątrz self.data.copy().items():
            o = key()
            jeśli o jest nie Nic:
                new[o] = value
        zwróć new

    __copy__ = copy

    definiuj __deepcopy__(self, memo):
        od copy importuj deepcopy
        new = self.__class__()
        dla key, value wewnątrz self.data.copy().items():
            o = key()
            jeśli o jest nie Nic:
                new[o] = deepcopy(value, memo)
        zwróć new

    definiuj get(self, key, default=Nic):
        zwróć self.data.get(ref(key),default)

    definiuj __contains__(self, key):
        spróbuj:
            wr = ref(key)
        wyjąwszy BłądTypu:
            zwróć Fałsz
        zwróć wr wewnątrz self.data

    definiuj items(self):
        dla wr, value wewnątrz self.data.copy().items():
            key = wr()
            jeśli key jest nie Nic:
                wydaj key, value

    definiuj keys(self):
        dla wr wewnątrz self.data.copy():
            obj = wr()
            jeśli obj jest nie Nic:
                wydaj obj

    __iter__ = keys

    definiuj values(self):
        dla wr, value wewnątrz self.data.copy().items():
            jeśli wr() jest nie Nic:
                wydaj value

    definiuj keyrefs(self):
        """Return a list of weak references to the keys.

        The references are not guaranteed to be 'live' at the time
        they are used, so the result of calling the references needs
        to be checked before being used.  This can be used to avoid
        creating references that will cause the garbage collector to
        keep the keys around longer than needed.

        """
        zwróć lista(self.data)

    definiuj popitem(self):
        dopóki Prawda:
            key, value = self.data.popitem()
            o = key()
            jeśli o jest nie Nic:
                zwróć o, value

    definiuj pop(self, key, *args):
        zwróć self.data.pop(ref(key), *args)

    definiuj setdefault(self, key, default=Nic):
        zwróć self.data.setdefault(ref(key, self._remove),default)

    definiuj update(self, dict=Nic, /, **kwargs):
        jeśli kwargs:
            msg = ("Keyword arguments are not supported: "
                   "cannot create weak reference to 'str' object")
            podnieś BłądTypu(msg)
        d = self.data
        jeśli dict jest nie Nic:
            jeśli nie ma_atrybut(dict, "items"):
                dict = rodzaj({})(dict)
            dla key, value wewnątrz dict.items():
                d[ref(key, self._remove)] = value

    definiuj __ior__(self, other):
        self.update(other)
        zwróć self

    definiuj __or__(self, other):
        jeśli jest_instancją(other, _collections_abc.Mapping):
            c = self.copy()
            c.update(other)
            zwróć c
        zwróć Niezaimplementowane

    definiuj __ror__(self, other):
        jeśli jest_instancją(other, _collections_abc.Mapping):
            c = self.__class__()
            c.update(other)
            c.update(self)
            zwróć c
        zwróć Niezaimplementowane


klasa finalize:
    """Class for finalization of weakrefable objects

    finalize(obj, func, *args, **kwargs) returns a callable finalizer
    object which will be called when obj is garbage collected. The
    first time the finalizer is called it evaluates func(*arg, **kwargs)
    and returns the result. After this the finalizer is dead, and
    calling it just returns None.

    When the program exits any remaining finalizers for which the
    atexit attribute is true will be run in reverse order of creation.
    By default atexit is true.
    """

    # Finalizer objects don't have any state of their own.  They are
    # just used as keys to lookup _Info objects in the registry.  This
    # ensures that they cannot be part of a ref-cycle.

    __slots__ = ()
    _registry = {}
    _shutdown = Fałsz
    _index_iter = itertools.count()
    _dirty = Fałsz
    _registered_with_atexit = Fałsz

    klasa _Info:
        __slots__ = ("weakref", "func", "args", "kwargs", "atexit", "index")

    definiuj __init__(self, obj, func, /, *args, **kwargs):
        jeśli nie self._registered_with_atexit:
            # We may register the exit function more than once because
            # of a thread race, but that is harmless
            importuj atexit
            atexit.register(self._exitfunc)
            finalize._registered_with_atexit = Prawda
        info = self._Info()
        info.weakref = ref(obj, self)
        info.func = func
        info.args = args
        info.kwargs = kwargs albo Nic
        info.atexit = Prawda
        info.index = następny(self._index_iter)
        self._registry[self] = info
        finalize._dirty = Prawda

    definiuj __call__(self, _=Nic):
        """If alive then mark as dead and return func(*args, **kwargs);
        otherwise return None"""
        info = self._registry.pop(self, Nic)
        jeśli info oraz nie self._shutdown:
            zwróć info.func(*info.args, **(info.kwargs albo {}))

    definiuj detach(self):
        """If alive then mark as dead and return (obj, func, args, kwargs);
        otherwise return None"""
        info = self._registry.get(self)
        obj = info oraz info.weakref()
        jeśli obj jest nie Nic oraz self._registry.pop(self, Nic):
            zwróć (obj, info.func, info.args, info.kwargs albo {})

    definiuj peek(self):
        """If alive then return (obj, func, args, kwargs);
        otherwise return None"""
        info = self._registry.get(self)
        obj = info oraz info.weakref()
        jeśli obj jest nie Nic:
            zwróć (obj, info.func, info.args, info.kwargs albo {})

    @właściwość
    definiuj alive(self):
        """Whether finalizer is alive"""
        zwróć self wewnątrz self._registry

    @właściwość
    definiuj atexit(self):
        """Whether finalizer should be called at exit"""
        info = self._registry.get(self)
        zwróć logiczna(info) oraz info.atexit

    @atexit.setter
    definiuj atexit(self, value):
        info = self._registry.get(self)
        jeśli info:
            info.atexit = logiczna(value)

    definiuj __repr__(self):
        info = self._registry.get(self)
        obj = info oraz info.weakref()
        jeśli obj jest Nic:
            zwróć '<%s object at %#x; dead>' % (rodzaj(self).__name__, identyfikator(self))
        inaczej:
            zwróć '<%s object at %#x; for %r at %#x>' % \
                (rodzaj(self).__name__, identyfikator(self), rodzaj(obj).__name__, identyfikator(obj))

    @metoda_klasowa
    definiuj _select_for_exit(cls):
        # Return live finalizers marked for exit, oldest first
        L = [(f,i) dla (f,i) wewnątrz cls._registry.items() jeśli i.atexit]
        L.sort(key=lambda item:item[1].index)
        zwróć [f dla (f,i) wewnątrz L]

    @metoda_klasowa
    definiuj _exitfunc(cls):
        # At shutdown invoke finalizers for which atexit is true.
        # This is called once all other non-daemonic threads have been
        # joined.
        reenable_gc = Fałsz
        spróbuj:
            jeśli cls._registry:
                importuj gc
                jeśli gc.isenabled():
                    reenable_gc = Prawda
                    gc.disable()
                pending = Nic
                dopóki Prawda:
                    jeśli pending jest Nic albo finalize._dirty:
                        pending = cls._select_for_exit()
                        finalize._dirty = Fałsz
                    jeśli nie pending:
                        przerwij
                    f = pending.pop()
                    spróbuj:
                        # gc is disabled, so (assuming no daemonic
                        # threads) the following is the only line in
                        # this function which might trigger creation
                        # of a new finalizer
                        f()
                    wyjąwszy Wyjątek:
                        sys.excepthook(*sys.exc_info())
                    zapewnij f nie wewnątrz cls._registry
        w_końcu:
            # prevent any more finalizers from executing during shutdown
            finalize._shutdown = Prawda
            jeśli reenable_gc:
                gc.enable()
