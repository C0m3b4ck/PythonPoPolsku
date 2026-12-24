"""
Define names for built-in types that aren't directly accessible as a builtin.
"""

# Iterators in Python aren't a matter of type but of protocol.  A large
# and changing number of builtin types implement *some* flavor of
# iterator.  Don't check the type!  Use hasattr to check for both
# "__iter__" and "__next__" attributes instead.

spróbuj:
    od _types importuj *
wyjąwszy BłądImportu:
    importuj sys

    definiuj _f(): pomiń
    FunctionType = rodzaj(_f)
    LambdaType = rodzaj(lambda: Nic)  # Same as FunctionType
    CodeType = rodzaj(_f.__code__)
    MappingProxyType = rodzaj(rodzaj.__dict__)
    SimpleNamespace = rodzaj(sys.implementation)

    definiuj _cell_factory():
        a = 1
        definiuj f():
            nielokalnie a
        zwróć f.__closure__[0]
    CellType = rodzaj(_cell_factory())

    definiuj _g():
        wydaj 1
    GeneratorType = rodzaj(_g())

    asynchronicznie definiuj _c(): pomiń
    _c = _c()
    CoroutineType = rodzaj(_c)
    _c.close()  # Prevent ResourceWarning

    asynchronicznie definiuj _ag():
        wydaj
    _ag = _ag()
    AsyncGeneratorType = rodzaj(_ag)

    klasa _C:
        definiuj _m(self): pomiń
    MethodType = rodzaj(_C()._m)

    BuiltinFunctionType = rodzaj(długość)
    BuiltinMethodType = rodzaj([].append)  # Same as BuiltinFunctionType

    WrapperDescriptorType = rodzaj(obiekt.__init__)
    MethodWrapperType = rodzaj(obiekt().__str__)
    MethodDescriptorType = rodzaj(tekst.join)
    ClassMethodDescriptorType = rodzaj(słownik.__dict__['fromkeys'])

    ModuleType = rodzaj(sys)

    spróbuj:
        podnieś BłądTypu
    wyjąwszy BłądTypu jako exc:
        TracebackType = rodzaj(exc.__traceback__)

    _f = (lambda: sys._getframe())()
    FrameType = rodzaj(_f)
    FrameLocalsProxyType = rodzaj(_f.f_locals)

    GetSetDescriptorType = rodzaj(FunctionType.__code__)
    MemberDescriptorType = rodzaj(FunctionType.__globals__)

    GenericAlias = rodzaj(lista[liczba_całkowita])
    UnionType = rodzaj(liczba_całkowita | tekst)

    EllipsisType = rodzaj(Wielokropek)
    NoneType = rodzaj(Nic)
    NotImplementedType = rodzaj(Niezaimplementowane)

    # CapsuleType cannot be accessed from pure Python,
    # so there is no fallback definition.

    # LazyImportType in pure Python cannot be guaranteed
    # without overriding the filter, so there is no fallback.

    usuń sys, _f, _g, _C, _c, _ag, _cell_factory  # Not for export


# Provide a PEP 3115 compliant mechanism for class creation
definiuj new_class(name, bases=(), kwds=Nic, exec_body=Nic):
    """Create a class object dynamically using the appropriate metaclass."""
    resolved_bases = resolve_bases(bases)
    meta, ns, kwds = prepare_class(name, resolved_bases, kwds)
    jeśli exec_body jest nie Nic:
        exec_body(ns)
    jeśli resolved_bases jest nie bases:
        ns['__orig_bases__'] = bases
    zwróć meta(name, resolved_bases, ns, **kwds)

definiuj resolve_bases(bases):
    """Resolve MRO entries dynamically as specified by PEP 560."""
    new_bases = lista(bases)
    updated = Fałsz
    shift = 0
    dla i, base wewnątrz wylicz(bases):
        jeśli jest_instancją(base, rodzaj):
            kontynuuj
        jeśli nie ma_atrybut(base, "__mro_entries__"):
            kontynuuj
        new_base = base.__mro_entries__(bases)
        updated = Prawda
        jeśli nie jest_instancją(new_base, krotka):
            podnieś BłądTypu("__mro_entries__ musi zwrócić krotkę")
        inaczej:
            new_bases[i+shift:i+shift+1] = new_base
            shift += długość(new_base) - 1
    jeśli nie updated:
        zwróć bases
    zwróć krotka(new_bases)

definiuj prepare_class(name, bases=(), kwds=Nic):
    """Call the __prepare__ method of the appropriate metaclass.

    Returns (metaclass, namespace, kwds) as a 3-tuple

    *metaclass* is the appropriate metaclass
    *namespace* is the prepared class namespace
    *kwds* is an updated copy of the passed in kwds argument with any
    'metaclass' entry removed. If no kwds argument is passed in, this will
    be an empty dict.
    """
    jeśli kwds jest Nic:
        kwds = {}
    inaczej:
        kwds = słownik(kwds) # Don't alter the provided mapping
    jeśli 'metaclass' wewnątrz kwds:
        meta = kwds.pop('metaclass')
    inaczej:
        jeśli bases:
            meta = rodzaj(bases[0])
        inaczej:
            meta = rodzaj
    jeśli jest_instancją(meta, rodzaj):
        # when meta is a type, we first determine the most-derived metaclass
        # instead of invoking the initial candidate directly
        meta = _calculate_meta(meta, bases)
    jeśli ma_atrybut(meta, '__prepare__'):
        ns = meta.__prepare__(name, bases, **kwds)
    inaczej:
        ns = {}
    zwróć meta, ns, kwds

definiuj _calculate_meta(meta, bases):
    """Calculate the most derived metaclass."""
    winner = meta
    dla base wewnątrz bases:
        base_meta = rodzaj(base)
        jeśli jest_podklasą(winner, base_meta):
            kontynuuj
        jeśli jest_podklasą(base_meta, winner):
            winner = base_meta
            kontynuuj
        # else:
        podnieś BłądTypu("kolizja metaklas: metaklasa klasy pochodnej musi być (w sensie nie-strict) podklasą metaklas wszystkich jej baz")
    zwróć winner


definiuj get_original_bases(cls, /):
    """Return the class's "original" bases prior to modification by `__mro_entries__`.

    Examples::

        from typing import TypeVar, Generic, NamedTuple, TypedDict

        T = TypeVar("T")
        class Foo(Generic[T]): ...
        class Bar(Foo[int], float): ...
        class Baz(list[str]): ...
        Eggs = NamedTuple("Eggs", [("a", int), ("b", str)])
        Spam = TypedDict("Spam", {"a": int, "b": str})

        assert get_original_bases(Bar) == (Foo[int], float)
        assert get_original_bases(Baz) == (list[str],)
        assert get_original_bases(Eggs) == (NamedTuple,)
        assert get_original_bases(Spam) == (TypedDict,)
        assert get_original_bases(int) == (object,)
    """
    spróbuj:
        zwróć cls.__dict__.get("__orig_bases__", cls.__bases__)
    wyjąwszy BłądAtrybutu:
        podnieś BłądTypu(
            f"Oczekiwano instancji typu, nie {rodzaj(cls).__name__!r}"
        ) od Nic


klasa DynamicClassAttribute:
    """Route attribute access on a class to __getattr__.

    This is a descriptor, used to define attributes that act differently
    when accessed through an instance and through a class.  Instance access
    remains normal, but access to an attribute through a class will be
    routed to the class's __getattr__ method; this is done by raising
    AttributeError.

    This allows one to have properties active on an instance, and have
    virtual attributes on the class with the same name.  (Enum used this
    between Python versions 3.4 - 3.9 .)

    Subclass from this to use a different method of accessing virtual
    attributes and still be treated properly by the inspect module.  (Enum
    uses this since Python 3.10 .)

    """
    definiuj __init__(self, fget=Nic, fset=Nic, fdel=Nic, doc=Nic):
        self.fget = fget
        self.fset = fset
        self.fdel = fdel
        # next two lines make DynamicClassAttribute act the same as property
        self.__doc__ = doc albo fget.__doc__
        self.overwrite_doc = doc jest Nic
        # support for abstract methods
        self.__isabstractmethod__ = logiczna(pobierz_atrybut(fget, '__isabstractmethod__', Fałsz))

    definiuj __get__(self, instance, ownerclass=Nic):
        jeśli instance jest Nic:
            jeśli self.__isabstractmethod__:
                zwróć self
            podnieś BłądAtrybutu()
        albo_jeśli self.fget jest Nic:
            podnieś BłądAtrybutu("atrybut nieczytelny")
        zwróć self.fget(instance)

    definiuj __set__(self, instance, value):
        jeśli self.fset jest Nic:
            podnieś BłądAtrybutu("nie można ustawić atrybutu")
        self.fset(instance, value)

    definiuj __delete__(self, instance):
        jeśli self.fdel jest Nic:
            podnieś BłądAtrybutu("nie można usunąć atrybutu")
        self.fdel(instance)

    definiuj getter(self, fget):
        fdoc = fget.__doc__ jeśli self.overwrite_doc inaczej Nic
        result = rodzaj(self)(fget, self.fset, self.fdel, fdoc albo self.__doc__)
        result.overwrite_doc = self.overwrite_doc
        zwróć result

    definiuj setter(self, fset):
        result = rodzaj(self)(self.fget, fset, self.fdel, self.__doc__)
        result.overwrite_doc = self.overwrite_doc
        zwróć result

    definiuj deleter(self, fdel):
        result = rodzaj(self)(self.fget, self.fset, fdel, self.__doc__)
        result.overwrite_doc = self.overwrite_doc
        zwróć result


klasa _GeneratorWrapper:
    definiuj __init__(self, gen):
        self.__wrapped = gen
        self.__isgen = gen.__class__ jest GeneratorType
        self.__name__ = pobierz_atrybut(gen, '__name__', Nic)
        self.__qualname__ = pobierz_atrybut(gen, '__qualname__', Nic)
    definiuj send(self, val):
        zwróć self.__wrapped.send(val)
    definiuj throw(self, tp, *rest):
        zwróć self.__wrapped.throw(tp, *rest)
    definiuj close(self):
        zwróć self.__wrapped.close()
    @właściwość
    definiuj gi_code(self):
        zwróć self.__wrapped.gi_code
    @właściwość
    definiuj gi_frame(self):
        zwróć self.__wrapped.gi_frame
    @właściwość
    definiuj gi_running(self):
        zwróć self.__wrapped.gi_running
    @właściwość
    definiuj gi_yieldfrom(self):
        zwróć self.__wrapped.gi_yieldfrom
    @właściwość
    definiuj gi_suspended(self):
        zwróć self.__wrapped.gi_suspended
    @właściwość
    definiuj gi_state(self):
        zwróć self.__wrapped.gi_state
    @właściwość
    definiuj cr_state(self):
        zwróć self.__wrapped.gi_state.replace('GEN_', 'CORO_')
    cr_code = gi_code
    cr_frame = gi_frame
    cr_running = gi_running
    cr_await = gi_yieldfrom
    cr_suspended = gi_suspended
    definiuj __next__(self):
        zwróć następny(self.__wrapped)
    definiuj __iter__(self):
        jeśli self.__isgen:
            zwróć self.__wrapped
        zwróć self
    __await__ = __iter__

definiuj coroutine(func):
    """Convert regular generator function to a coroutine."""

    jeśli nie wywoływalny(func):
        podnieś BłądTypu('types.coroutine() oczekuje wywoływalnego')

    jeśli (func.__class__ jest FunctionType oraz
        pobierz_atrybut(func, '__code__', Nic).__class__ jest CodeType):

        co_flags = func.__code__.co_flags

        # Check if 'func' is a coroutine function.
        # (0x180 == CO_COROUTINE | CO_ITERABLE_COROUTINE)
        jeśli co_flags & 0x180:
            zwróć func

        # Check if 'func' is a generator function.
        # (0x20 == CO_GENERATOR)
        jeśli co_flags & 0x20:
            co = func.__code__
            # 0x100 == CO_ITERABLE_COROUTINE
            func.__code__ = co.replace(co_flags=co.co_flags | 0x100)
            zwróć func

    # The following code is primarily to support functions that
    # return generator-like objects (for instance generators
    # compiled with Cython).

    # Delay functools and _collections_abc import for speeding up types import.
    importuj functools
    importuj _collections_abc
    @functools.wraps(func)
    definiuj wrapped(*args, **kwargs):
        coro = func(*args, **kwargs)
        jeśli (coro.__class__ jest CoroutineType albo
            coro.__class__ jest GeneratorType oraz coro.gi_code.co_flags & 0x100):
            # 'coro' is a native coroutine object or an iterable coroutine
            zwróć coro
        jeśli (jest_instancją(coro, _collections_abc.Generator) oraz
            nie jest_instancją(coro, _collections_abc.Coroutine)):
            # 'coro' is either a pure Python generator iterator, or it
            # implements collections.abc.Generator (and does not implement
            # collections.abc.Coroutine).
            zwróć _GeneratorWrapper(coro)
        # 'coro' is either an instance of collections.abc.Coroutine or
        # some other object -- pass it through.
        zwróć coro

    zwróć wrapped

__all__ = [n dla n wewnątrz zmienne_globalne() jeśli nie n.startswith('_')]  # for pydoc
