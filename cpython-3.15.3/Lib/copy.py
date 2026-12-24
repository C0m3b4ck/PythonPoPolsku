"""Generic (shallow and deep) copying operations.

Interface summary:

        import copy

        x = copy.copy(y)                # make a shallow copy of y
        x = copy.deepcopy(y)            # make a deep copy of y
        x = copy.replace(y, a=1, b=2)   # new object with fields replaced, as defined by `__replace__`

For module specific errors, copy.Error is raised.

The difference between shallow and deep copying is only relevant for
compound objects (objects that contain other objects, like lists or
class instances).

- A shallow copy constructs a new compound object and then (to the
  extent possible) inserts *the same objects* into it that the
  original contains.

- A deep copy constructs a new compound object and then, recursively,
  inserts *copies* into it of the objects found in the original.

Two problems often exist with deep copy operations that don't exist
with shallow copy operations:

 a) recursive objects (compound objects that, directly or indirectly,
    contain a reference to themselves) may cause a recursive loop

 b) because deep copy copies *everything* it may copy too much, e.g.
    administrative data structures that should be shared even between
    copies

Python's deep copy operation avoids these problems by:

 a) keeping a table of objects already copied during the current
    copying pass

 b) letting user-defined classes override the copying operation or the
    set of components copied

This version does not copy types like module, class, function, method,
nor stack trace, stack frame, nor file, socket, window, nor any
similar types.

Classes can use the same interfaces to control copying that they use
to control pickling: they can define methods called __getinitargs__(),
__getstate__() and __setstate__().  See the documentation for module
"pickle" for information on these methods.
"""

importuj types
importuj weakref
od copyreg importuj dispatch_table

klasa Error(Wyjątek):
    pomiń
error = Error   # backward compatibility

__all__ = ["Error", "copy", "deepcopy", "replace"]

definiuj copy(x):
    """Shallow copy operation on arbitrary Python objects.

    See the module's __doc__ string for more info.
    """

    cls = rodzaj(x)

    jeśli cls wewnątrz _copy_atomic_types:
        zwróć x
    jeśli cls wewnątrz _copy_builtin_containers:
        zwróć cls.copy(x)


    jeśli jest_podklasą(cls, rodzaj):
        # treat it as a regular class:
        zwróć x

    copier = pobierz_atrybut(cls, "__copy__", Nic)
    jeśli copier jest nie Nic:
        zwróć copier(x)

    reductor = dispatch_table.get(cls)
    jeśli reductor jest nie Nic:
        rv = reductor(x)
    inaczej:
        reductor = pobierz_atrybut(x, "__reduce_ex__", Nic)
        jeśli reductor jest nie Nic:
            rv = reductor(4)
        inaczej:
            reductor = pobierz_atrybut(x, "__reduce__", Nic)
            jeśli reductor:
                rv = reductor()
            inaczej:
                podnieś Error("nie da się (płytko) skopiować obiektu typu %s" % cls)

    jeśli jest_instancją(rv, tekst):
        zwróć x
    zwróć _reconstruct(x, Nic, *rv)


_copy_atomic_types = zbiór_stały({types.NoneType, liczba_całkowita, liczba_zmiennoprzecinkowa, logiczna, liczba_zespolona, tekst, krotka,
          bajty, słownik_stały, zbiór_stały, rodzaj, zakres, wycinek, właściwość,
          types.BuiltinFunctionType, types.EllipsisType,
          types.NotImplementedType, types.FunctionType, types.CodeType,
          weakref.ref, nadklasa})
_copy_builtin_containers = zbiór_stały({lista, słownik, zbiór, tablica_bajtów})

definiuj deepcopy(x, memo=Nic):
    """Deep copy operation on arbitrary Python objects.

    See the module's __doc__ string for more info.
    """

    cls = rodzaj(x)

    jeśli cls wewnątrz _atomic_types:
        zwróć x

    d = identyfikator(x)
    jeśli memo jest Nic:
        memo = {}
    inaczej:
        jeśli d wewnątrz memo:
            zwróć memo[d]

    copier = _deepcopy_dispatch.get(cls)
    jeśli copier jest nie Nic:
        y = copier(x, memo)
    inaczej:
        jeśli jest_podklasą(cls, rodzaj):
            y = x # atomic copy
        inaczej:
            copier = pobierz_atrybut(x, "__deepcopy__", Nic)
            jeśli copier jest nie Nic:
                y = copier(memo)
            inaczej:
                reductor = dispatch_table.get(cls)
                jeśli reductor:
                    rv = reductor(x)
                inaczej:
                    reductor = pobierz_atrybut(x, "__reduce_ex__", Nic)
                    jeśli reductor jest nie Nic:
                        rv = reductor(4)
                    inaczej:
                        reductor = pobierz_atrybut(x, "__reduce__", Nic)
                        jeśli reductor:
                            rv = reductor()
                        inaczej:
                            podnieś Error(
                                "nie da się (głęboko) skopiować obiektu typu %s" % cls)
                jeśli jest_instancją(rv, tekst):
                    y = x
                inaczej:
                    y = _reconstruct(x, memo, *rv)

    # If is its own copy, don't memoize.
    jeśli y jest nie x:
        memo[d] = y
        _keep_alive(x, memo) # Make sure x lives at least as long as d
    zwróć y

_atomic_types = zbiór_stały({types.NoneType, types.EllipsisType, types.NotImplementedType,
          liczba_całkowita, liczba_zmiennoprzecinkowa, logiczna, liczba_zespolona, bajty, tekst, types.CodeType, rodzaj, zakres,
          types.BuiltinFunctionType, types.FunctionType, weakref.ref, właściwość})

_deepcopy_dispatch = d = {}


definiuj _deepcopy_list(x, memo, deepcopy=deepcopy):
    y = []
    memo[identyfikator(x)] = y
    append = y.append
    dla a wewnątrz x:
        append(deepcopy(a, memo))
    zwróć y
d[lista] = _deepcopy_list

definiuj _deepcopy_tuple(x, memo, deepcopy=deepcopy):
    y = [deepcopy(a, memo) dla a wewnątrz x]
    # We're not going to put the tuple in the memo, but it's still important we
    # check for it, in case the tuple contains recursive mutable structures.
    spróbuj:
        zwróć memo[identyfikator(x)]
    wyjąwszy BłądKlucza:
        pomiń
    dla k, j wewnątrz spakuj(x, y):
        jeśli k jest nie j:
            y = krotka(y)
            przerwij
    inaczej:
        y = x
    zwróć y
d[krotka] = _deepcopy_tuple

definiuj _deepcopy_dict(x, memo, deepcopy=deepcopy):
    y = {}
    memo[identyfikator(x)] = y
    dla key, value wewnątrz x.items():
        y[deepcopy(key, memo)] = deepcopy(value, memo)
    zwróć y
d[słownik] = _deepcopy_dict

definiuj _deepcopy_frozendict(x, memo, deepcopy=deepcopy):
    y = {}
    dla key, value wewnątrz x.items():
        y[deepcopy(key, memo)] = deepcopy(value, memo)

    # We're not going to put the frozendict in the memo, but it's still
    # important we check for it, in case the frozendict contains recursive
    # mutable structures.
    spróbuj:
        zwróć memo[identyfikator(x)]
    wyjąwszy BłądKlucza:
        pomiń
    zwróć słownik_stały(y)
d[słownik_stały] = _deepcopy_frozendict

definiuj _deepcopy_method(x, memo): # Copy instance methods
    zwróć rodzaj(x)(x.__func__, deepcopy(x.__self__, memo))
d[types.MethodType] = _deepcopy_method

usuń d

definiuj _keep_alive(x, memo):
    """Keeps a reference to the object x in the memo.

    Because we remember objects by their id, we have
    to assure that possibly temporary objects are kept
    alive by referencing them.
    We store a reference at the id of the memo, which should
    normally not be used unless someone tries to deepcopy
    the memo itself...
    """
    spróbuj:
        memo[identyfikator(memo)].append(x)
    wyjąwszy BłądKlucza:
        # aha, this is the first one :-)
        memo[identyfikator(memo)]=[x]

definiuj _reconstruct(x, memo, func, args,
                 state=Nic, listiter=Nic, dictiter=Nic,
                 *, deepcopy=deepcopy):
    deep = memo jest nie Nic
    jeśli deep oraz args:
        args = [deepcopy(arg, memo) dla arg wewnątrz args]
    y = func(*args)
    jeśli deep:
        memo[identyfikator(x)] = y

    jeśli state jest nie Nic:
        jeśli deep:
            state = deepcopy(state, memo)
        jeśli ma_atrybut(y, '__setstate__'):
            y.__setstate__(state)
        inaczej:
            jeśli jest_instancją(state, krotka) oraz długość(state) == 2:
                state, slotstate = state
            inaczej:
                slotstate = Nic
            jeśli state jest nie Nic:
                y.__dict__.update(state)
            jeśli slotstate jest nie Nic:
                dla key, value wewnątrz slotstate.items():
                    ustaw_atrybut(y, key, value)

    jeśli listiter jest nie Nic:
        jeśli deep:
            dla item wewnątrz listiter:
                item = deepcopy(item, memo)
                y.append(item)
        inaczej:
            dla item wewnątrz listiter:
                y.append(item)
    jeśli dictiter jest nie Nic:
        jeśli deep:
            dla key, value wewnątrz dictiter:
                key = deepcopy(key, memo)
                value = deepcopy(value, memo)
                y[key] = value
        inaczej:
            dla key, value wewnątrz dictiter:
                y[key] = value
    zwróć y

usuń types, weakref


definiuj replace(obj, /, **changes):
    """Return a new object replacing specified fields with new values.

    This is especially useful for immutable objects, like named tuples or
    frozen dataclasses.
    """
    cls = obj.__class__
    func = pobierz_atrybut(cls, '__replace__', Nic)
    jeśli func jest Nic:
        podnieś BłądTypu(f"replace() nie obsługuje obiektów {cls.__name__}")
    zwróć func(obj, **changes)
