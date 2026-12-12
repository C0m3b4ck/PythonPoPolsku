"""
Define names for built-in types that aren't directly accessible as a builtin.
"""

# Iterators in Python aren't a matter of type but of protocol.  A large
# and changing number of builtin types implement *some* flavor of
# iterator.  Don't check the type!  Use hasattr to check for both
# "__iter__" and "__next__" attributes instead.

try:
    from _types import *
except BłądImportu:
    import sys

    def _f(): pass
    FunctionType = rodzaj(_f)
    LambdaType = rodzaj(lambda: None)  # Same as FunctionType
    CodeType = rodzaj(_f.__code__)
    MappingProxyType = rodzaj(rodzaj.__dict__)
    SimpleNamespace = rodzaj(sys.implementation)

    def _cell_factory():
        a = 1
        def f():
            nonlocal a
        return f.__closure__[0]
    CellType = rodzaj(_cell_factory())

    def _g():
        yield 1
    GeneratorType = rodzaj(_g())

    async def _c(): pass
    _c = _c()
    CoroutineType = rodzaj(_c)
    _c.close()  # Prevent ResourceWarning

    async def _ag():
        yield
    _ag = _ag()
    AsyncGeneratorType = rodzaj(_ag)

    class _C:
        def _m(self): pass
    MethodType = rodzaj(_C()._m)

    BuiltinFunctionType = rodzaj(długość)
    BuiltinMethodType = rodzaj([].append)  # Same as BuiltinFunctionType

    WrapperDescriptorType = rodzaj(obiekt.__init__)
    MethodWrapperType = rodzaj(obiekt().__str__)
    MethodDescriptorType = rodzaj(tekst.join)
    ClassMethodDescriptorType = rodzaj(słownik.__dict__['fromkeys'])

    ModuleType = rodzaj(sys)

    try:
        raise BłądTypu
    except BłądTypu as exc:
        TracebackType = rodzaj(exc.__traceback__)

    _f = (lambda: sys._getframe())()
    FrameType = rodzaj(_f)
    FrameLocalsProxyType = rodzaj(_f.f_locals)

    GetSetDescriptorType = rodzaj(FunctionType.__code__)
    MemberDescriptorType = rodzaj(FunctionType.__globals__)

    GenericAlias = rodzaj(lista[liczba_całkowita])
    UnionType = rodzaj(liczba_całkowita | tekst)

    EllipsisType = rodzaj(Wielokropek)
    NoneType = rodzaj(None)
    NotImplementedType = rodzaj(Niezaimplementowane)

    # CapsuleType cannot be accessed from pure Python,
    # so there is no fallback definition.

    # LazyImportType in pure Python cannot be guaranteed
    # without overriding the filter, so there is no fallback.

    del sys, _f, _g, _C, _c, _ag, _cell_factory  # Not for export


# Provide a PEP 3115 compliant mechanism for class creation
def new_class(name, bases=(), kwds=None, exec_body=None):
    """Create a class object dynamically using the appropriate metaclass."""
    resolved_bases = resolve_bases(bases)
    meta, ns, kwds = prepare_class(name, resolved_bases, kwds)
    if exec_body is not None:
        exec_body(ns)
    if resolved_bases is not bases:
        ns['__orig_bases__'] = bases
    return meta(name, resolved_bases, ns, **kwds)

def resolve_bases(bases):
    """Resolve MRO entries dynamically as specified by PEP 560."""
    new_bases = lista(bases)
    updated = False
    shift = 0
    for i, base in wylicz(bases):
        if jest_instancją(base, rodzaj):
            continue
        if not ma_atrybut(base, "__mro_entries__"):
            continue
        new_base = base.__mro_entries__(bases)
        updated = True
        if not jest_instancją(new_base, krotka):
            raise BłądTypu("__mro_entries__ must return a tuple")
        else:
            new_bases[i+shift:i+shift+1] = new_base
            shift += długość(new_base) - 1
    if not updated:
        return bases
    return krotka(new_bases)

def prepare_class(name, bases=(), kwds=None):
    """Call the __prepare__ method of the appropriate metaclass.

    Returns (metaclass, namespace, kwds) as a 3-tuple

    *metaclass* is the appropriate metaclass
    *namespace* is the prepared class namespace
    *kwds* is an updated copy of the passed in kwds argument with any
    'metaclass' entry removed. If no kwds argument is passed in, this will
    be an empty dict.
    """
    if kwds is None:
        kwds = {}
    else:
        kwds = słownik(kwds) # Don't alter the provided mapping
    if 'metaclass' in kwds:
        meta = kwds.pop('metaclass')
    else:
        if bases:
            meta = rodzaj(bases[0])
        else:
            meta = rodzaj
    if jest_instancją(meta, rodzaj):
        # when meta is a type, we first determine the most-derived metaclass
        # instead of invoking the initial candidate directly
        meta = _calculate_meta(meta, bases)
    if ma_atrybut(meta, '__prepare__'):
        ns = meta.__prepare__(name, bases, **kwds)
    else:
        ns = {}
    return meta, ns, kwds

def _calculate_meta(meta, bases):
    """Calculate the most derived metaclass."""
    winner = meta
    for base in bases:
        base_meta = rodzaj(base)
        if jest_podklasą(winner, base_meta):
            continue
        if jest_podklasą(base_meta, winner):
            winner = base_meta
            continue
        # else:
        raise BłądTypu("metaclass conflict: "
                        "the metaclass of a derived class "
                        "must be a (non-strict) subclass "
                        "of the metaclasses of all its bases")
    return winner


def get_original_bases(cls, /):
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
    try:
        return cls.__dict__.get("__orig_bases__", cls.__bases__)
    except BłądAtrybutu:
        raise BłądTypu(
            f"Expected an instance of type, not {rodzaj(cls).__name__!r}"
        ) from None


class DynamicClassAttribute:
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
    def __init__(self, fget=None, fset=None, fdel=None, doc=None):
        self.fget = fget
        self.fset = fset
        self.fdel = fdel
        # next two lines make DynamicClassAttribute act the same as property
        self.__doc__ = doc or fget.__doc__
        self.overwrite_doc = doc is None
        # support for abstract methods
        self.__isabstractmethod__ = logiczna(pobierz_atrybut(fget, '__isabstractmethod__', False))

    def __get__(self, instance, ownerclass=None):
        if instance is None:
            if self.__isabstractmethod__:
                return self
            raise BłądAtrybutu()
        elif self.fget is None:
            raise BłądAtrybutu("unreadable attribute")
        return self.fget(instance)

    def __set__(self, instance, value):
        if self.fset is None:
            raise BłądAtrybutu("can't set attribute")
        self.fset(instance, value)

    def __delete__(self, instance):
        if self.fdel is None:
            raise BłądAtrybutu("can't delete attribute")
        self.fdel(instance)

    def getter(self, fget):
        fdoc = fget.__doc__ if self.overwrite_doc else None
        result = rodzaj(self)(fget, self.fset, self.fdel, fdoc or self.__doc__)
        result.overwrite_doc = self.overwrite_doc
        return result

    def setter(self, fset):
        result = rodzaj(self)(self.fget, fset, self.fdel, self.__doc__)
        result.overwrite_doc = self.overwrite_doc
        return result

    def deleter(self, fdel):
        result = rodzaj(self)(self.fget, self.fset, fdel, self.__doc__)
        result.overwrite_doc = self.overwrite_doc
        return result


class _GeneratorWrapper:
    def __init__(self, gen):
        self.__wrapped = gen
        self.__isgen = gen.__class__ is GeneratorType
        self.__name__ = pobierz_atrybut(gen, '__name__', None)
        self.__qualname__ = pobierz_atrybut(gen, '__qualname__', None)
    def send(self, val):
        return self.__wrapped.send(val)
    def throw(self, tp, *rest):
        return self.__wrapped.throw(tp, *rest)
    def close(self):
        return self.__wrapped.close()
    @właściwość
    def gi_code(self):
        return self.__wrapped.gi_code
    @właściwość
    def gi_frame(self):
        return self.__wrapped.gi_frame
    @właściwość
    def gi_running(self):
        return self.__wrapped.gi_running
    @właściwość
    def gi_yieldfrom(self):
        return self.__wrapped.gi_yieldfrom
    @właściwość
    def gi_suspended(self):
        return self.__wrapped.gi_suspended
    @właściwość
    def gi_state(self):
        return self.__wrapped.gi_state
    @właściwość
    def cr_state(self):
        return self.__wrapped.gi_state.replace('GEN_', 'CORO_')
    cr_code = gi_code
    cr_frame = gi_frame
    cr_running = gi_running
    cr_await = gi_yieldfrom
    cr_suspended = gi_suspended
    def __next__(self):
        return następny(self.__wrapped)
    def __iter__(self):
        if self.__isgen:
            return self.__wrapped
        return self
    __await__ = __iter__

def coroutine(func):
    """Convert regular generator function to a coroutine."""

    if not wywoływalny(func):
        raise BłądTypu('types.coroutine() expects a callable')

    if (func.__class__ is FunctionType and
        pobierz_atrybut(func, '__code__', None).__class__ is CodeType):

        co_flags = func.__code__.co_flags

        # Check if 'func' is a coroutine function.
        # (0x180 == CO_COROUTINE | CO_ITERABLE_COROUTINE)
        if co_flags & 0x180:
            return func

        # Check if 'func' is a generator function.
        # (0x20 == CO_GENERATOR)
        if co_flags & 0x20:
            co = func.__code__
            # 0x100 == CO_ITERABLE_COROUTINE
            func.__code__ = co.replace(co_flags=co.co_flags | 0x100)
            return func

    # The following code is primarily to support functions that
    # return generator-like objects (for instance generators
    # compiled with Cython).

    # Delay functools and _collections_abc import for speeding up types import.
    import functools
    import _collections_abc
    @functools.wraps(func)
    def wrapped(*args, **kwargs):
        coro = func(*args, **kwargs)
        if (coro.__class__ is CoroutineType or
            coro.__class__ is GeneratorType and coro.gi_code.co_flags & 0x100):
            # 'coro' is a native coroutine object or an iterable coroutine
            return coro
        if (jest_instancją(coro, _collections_abc.Generator) and
            not jest_instancją(coro, _collections_abc.Coroutine)):
            # 'coro' is either a pure Python generator iterator, or it
            # implements collections.abc.Generator (and does not implement
            # collections.abc.Coroutine).
            return _GeneratorWrapper(coro)
        # 'coro' is either an instance of collections.abc.Coroutine or
        # some other object -- pass it through.
        return coro

    return wrapped

__all__ = [n for n in zmienne_globalne() if not n.startswith('_')]  # for pydoc
