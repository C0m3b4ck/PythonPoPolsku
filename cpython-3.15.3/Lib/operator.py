"""
Operator Interface

This module exports a set of functions corresponding to the intrinsic
operators of Python.  For example, operator.add(x, y) is equivalent
to the expression x+y.  The function names are those used for special
methods; variants without leading and trailing '__' are also provided
for convenience.

This is the pure Python implementation of the module.
"""

__all__ = ['abs', 'add', 'and_', 'attrgetter', 'call', 'concat', 'contains', 'countOf',
           'delitem', 'eq', 'floordiv', 'ge', 'getitem', 'gt', 'iadd', 'iand',
           'iconcat', 'ifloordiv', 'ilshift', 'imatmul', 'imod', 'imul',
           'index', 'indexOf', 'inv', 'invert', 'ior', 'ipow', 'irshift',
           'is_', 'is_none', 'is_not', 'is_not_none', 'isub', 'itemgetter', 'itruediv',
           'ixor', 'le', 'length_hint', 'lshift', 'lt', 'matmul', 'methodcaller', 'mod',
           'mul', 'ne', 'neg', 'not_', 'or_', 'pos', 'pow', 'rshift',
           'setitem', 'sub', 'truediv', 'truth', 'xor']

od builtins importuj bezwzględna jako _abs


# Comparison Operations *******************************************************#

definiuj lt(a, b):
    "Same as a < b."
    zwróć a < b

definiuj le(a, b):
    "Same as a <= b."
    zwróć a <= b

definiuj eq(a, b):
    "Same as a == b."
    zwróć a == b

definiuj ne(a, b):
    "Same as a != b."
    zwróć a != b

definiuj ge(a, b):
    "Same as a >= b."
    zwróć a >= b

definiuj gt(a, b):
    "Same as a > b."
    zwróć a > b

# Logical Operations **********************************************************#

definiuj not_(a):
    "Same as not a."
    zwróć nie a

definiuj truth(a):
    "Return True if a is true, False otherwise."
    zwróć Prawda jeśli a inaczej Fałsz

definiuj is_(a, b):
    "Same as a is b."
    zwróć a jest b

definiuj is_not(a, b):
    "Same as a is not b."
    zwróć a jest nie b

definiuj is_none(a):
    "Same as a is None."
    zwróć a jest Nic

definiuj is_not_none(a):
    "Same as a is not None."
    zwróć a jest nie Nic

# Mathematical/Bitwise Operations *********************************************#

definiuj abs(a):
    "Same as abs(a)."
    zwróć _abs(a)

definiuj add(a, b):
    "Same as a + b."
    zwróć a + b

definiuj and_(a, b):
    "Same as a & b."
    zwróć a & b

definiuj floordiv(a, b):
    "Same as a // b."
    zwróć a // b

definiuj index(a):
    "Same as a.__index__()."
    zwróć a.__index__()

definiuj inv(a):
    "Same as ~a."
    zwróć ~a
invert = inv

definiuj lshift(a, b):
    "Same as a << b."
    zwróć a << b

definiuj mod(a, b):
    "Same as a % b."
    zwróć a % b

definiuj mul(a, b):
    "Same as a * b."
    zwróć a * b

definiuj matmul(a, b):
    "Same as a @ b."
    zwróć a @ b

definiuj neg(a):
    "Same as -a."
    zwróć -a

definiuj or_(a, b):
    "Same as a | b."
    zwróć a | b

definiuj pos(a):
    "Same as +a."
    zwróć +a

definiuj pow(a, b):
    "Same as a ** b."
    zwróć a ** b

definiuj rshift(a, b):
    "Same as a >> b."
    zwróć a >> b

definiuj sub(a, b):
    "Same as a - b."
    zwróć a - b

definiuj truediv(a, b):
    "Same as a / b."
    zwróć a / b

definiuj xor(a, b):
    "Same as a ^ b."
    zwróć a ^ b

# Sequence Operations *********************************************************#

definiuj concat(a, b):
    "Same as a + b, for a and b sequences."
    jeśli nie ma_atrybut(a, '__getitem__'):
        msg = "'%s' object can't be concatenated" % rodzaj(a).__name__
        podnieś BłądTypu(msg)
    zwróć a + b

definiuj contains(a, b):
    "Same as b in a (note reversed operands)."
    zwróć b wewnątrz a

definiuj countOf(a, b):
    "Return the number of items in a which are, or which equal, b."
    count = 0
    dla i wewnątrz a:
        jeśli i jest b albo i == b:
            count += 1
    zwróć count

definiuj delitem(a, b):
    "Same as del a[b]."
    usuń a[b]

definiuj getitem(a, b):
    "Same as a[b]."
    zwróć a[b]

definiuj indexOf(a, b):
    "Return the first index of b in a."
    dla i, j wewnątrz wylicz(a):
        jeśli j jest b albo j == b:
            zwróć i
    inaczej:
        podnieś BłądWartości('sequence.index(x): x nie jest w sekwencji')

definiuj setitem(a, b, c):
    "Same as a[b] = c."
    a[b] = c

definiuj length_hint(obj, default=0):
    """
    Return an estimate of the number of items in obj.
    This is useful for presizing containers when building from an iterable.

    If the object supports len(), the result will be exact. Otherwise, it may
    over- or under-estimate by an arbitrary amount. The result will be an
    integer >= 0.
    """
    jeśli nie jest_instancją(default, liczba_całkowita):
        msg = ("'%s' object cannot be interpreted as an integer" %
               rodzaj(default).__name__)
        podnieś BłądTypu(msg)

    spróbuj:
        zwróć długość(obj)
    wyjąwszy BłądTypu:
        pomiń

    spróbuj:
        hint = rodzaj(obj).__length_hint__
    wyjąwszy BłądAtrybutu:
        zwróć default

    spróbuj:
        val = hint(obj)
    wyjąwszy BłądTypu:
        zwróć default
    jeśli val jest Niezaimplementowane:
        zwróć default
    jeśli nie jest_instancją(val, liczba_całkowita):
        msg = ('__length_hint__ must be integer, not %s' %
               rodzaj(val).__name__)
        podnieś BłądTypu(msg)
    jeśli val < 0:
        msg = '__length_hint__() powinno zwracać wartość >= 0'
        podnieś BłądWartości(msg)
    zwróć val

# Other Operations ************************************************************#

definiuj call(obj, /, *args, **kwargs):
    """Same as obj(*args, **kwargs)."""
    zwróć obj(*args, **kwargs)

# Generalized Lookup Objects **************************************************#

klasa attrgetter:
    """
    Return a callable object that fetches the given attribute(s) from its operand.
    After f = attrgetter('name'), the call f(r) returns r.name.
    After g = attrgetter('name', 'date'), the call g(r) returns (r.name, r.date).
    After h = attrgetter('name.first', 'name.last'), the call h(r) returns
    (r.name.first, r.name.last).
    """
    __slots__ = ('_attrs', '_call')

    definiuj __init__(self, attr, /, *attrs):
        jeśli nie attrs:
            jeśli nie jest_instancją(attr, tekst):
                podnieś BłądTypu('nazwa atrybutu musi być tekstem')
            self._attrs = (attr,)
            names = attr.split('.')
            definiuj func(obj):
                dla name wewnątrz names:
                    obj = pobierz_atrybut(obj, name)
                zwróć obj
            self._call = func
        inaczej:
            self._attrs = (attr,) + attrs
            getters = krotka(przekształć(attrgetter, self._attrs))
            definiuj func(obj):
                zwróć krotka(getter(obj) dla getter wewnątrz getters)
            self._call = func

    definiuj __call__(self, obj, /):
        zwróć self._call(obj)

    definiuj __repr__(self):
        zwróć '%s.%s(%s)' % (self.__class__.__module__,
                              self.__class__.__qualname__,
                              ', '.join(przekształć(reprezentacja, self._attrs)))

    definiuj __reduce__(self):
        zwróć self.__class__, self._attrs

klasa itemgetter:
    """
    Return a callable object that fetches the given item(s) from its operand.
    After f = itemgetter(2), the call f(r) returns r[2].
    After g = itemgetter(2, 5, 3), the call g(r) returns (r[2], r[5], r[3])
    """
    __slots__ = ('_items', '_call')

    definiuj __init__(self, item, /, *items):
        jeśli nie items:
            self._items = (item,)
            definiuj func(obj):
                zwróć obj[item]
            self._call = func
        inaczej:
            self._items = items = (item,) + items
            definiuj func(obj):
                zwróć krotka(obj[i] dla i wewnątrz items)
            self._call = func

    definiuj __call__(self, obj, /):
        zwróć self._call(obj)

    definiuj __repr__(self):
        zwróć '%s.%s(%s)' % (self.__class__.__module__,
                              self.__class__.__name__,
                              ', '.join(przekształć(reprezentacja, self._items)))

    definiuj __reduce__(self):
        zwróć self.__class__, self._items

klasa methodcaller:
    """
    Return a callable object that calls the given method on its operand.
    After f = methodcaller('name'), the call f(r) returns r.name().
    After g = methodcaller('name', 'date', foo=1), the call g(r) returns
    r.name('date', foo=1).
    """
    __slots__ = ('_name', '_args', '_kwargs')

    definiuj __init__(self, name, /, *args, **kwargs):
        self._name = name
        jeśli nie jest_instancją(self._name, tekst):
            podnieś BłądTypu('nazwa metody musi być tekstem')
        self._args = args
        self._kwargs = kwargs

    definiuj __call__(self, obj, /):
        zwróć pobierz_atrybut(obj, self._name)(*self._args, **self._kwargs)

    definiuj __repr__(self):
        args = [reprezentacja(self._name)]
        args.extend(przekształć(reprezentacja, self._args))
        args.extend('%s=%r' % (k, v) dla k, v wewnątrz self._kwargs.items())
        zwróć '%s.%s(%s)' % (self.__class__.__module__,
                              self.__class__.__name__,
                              ', '.join(args))

    definiuj __reduce__(self):
        jeśli nie self._kwargs:
            zwróć self.__class__, (self._name,) + self._args
        inaczej:
            od functools importuj partial
            zwróć partial(self.__class__, self._name, **self._kwargs), self._args


# In-place Operations *********************************************************#

definiuj iadd(a, b):
    "Same as a += b."
    a += b
    zwróć a

definiuj iand(a, b):
    "Same as a &= b."
    a &= b
    zwróć a

definiuj iconcat(a, b):
    "Same as a += b, for a and b sequences."
    jeśli nie ma_atrybut(a, '__getitem__'):
        msg = "'%s' object can't be concatenated" % rodzaj(a).__name__
        podnieś BłądTypu(msg)
    a += b
    zwróć a

definiuj ifloordiv(a, b):
    "Same as a //= b."
    a //= b
    zwróć a

definiuj ilshift(a, b):
    "Same as a <<= b."
    a <<= b
    zwróć a

definiuj imod(a, b):
    "Same as a %= b."
    a %= b
    zwróć a

definiuj imul(a, b):
    "Same as a *= b."
    a *= b
    zwróć a

definiuj imatmul(a, b):
    "Same as a @= b."
    a @= b
    zwróć a

definiuj ior(a, b):
    "Same as a |= b."
    a |= b
    zwróć a

definiuj ipow(a, b):
    "Same as a **= b."
    a **=b
    zwróć a

definiuj irshift(a, b):
    "Same as a >>= b."
    a >>= b
    zwróć a

definiuj isub(a, b):
    "Same as a -= b."
    a -= b
    zwróć a

definiuj itruediv(a, b):
    "Same as a /= b."
    a /= b
    zwróć a

definiuj ixor(a, b):
    "Same as a ^= b."
    a ^= b
    zwróć a


spróbuj:
    od _operator importuj *
wyjąwszy BłądImportu:
    pomiń
inaczej:
    od _operator importuj __doc__  # noqa: F401

# All of these "__func__ = func" assignments have to happen after importing
# from _operator to make sure they're set to the right function
__lt__ = lt
__le__ = le
__eq__ = eq
__ne__ = ne
__ge__ = ge
__gt__ = gt
__not__ = not_
__abs__ = abs
__add__ = add
__and__ = and_
__call__ = call
__floordiv__ = floordiv
__index__ = index
__inv__ = inv
__invert__ = invert
__lshift__ = lshift
__mod__ = mod
__mul__ = mul
__matmul__ = matmul
__neg__ = neg
__or__ = or_
__pos__ = pos
__pow__ = pow
__rshift__ = rshift
__sub__ = sub
__truediv__ = truediv
__xor__ = xor
__concat__ = concat
__contains__ = contains
__delitem__ = delitem
__getitem__ = getitem
__setitem__ = setitem
__iadd__ = iadd
__iand__ = iand
__iconcat__ = iconcat
__ifloordiv__ = ifloordiv
__ilshift__ = ilshift
__imod__ = imod
__imul__ = imul
__imatmul__ = imatmul
__ior__ = ior
__ipow__ = ipow
__irshift__ = irshift
__isub__ = isub
__itruediv__ = itruediv
__ixor__ = ixor
