# Classes used for pickle testing.
# They are moved to separate file, so they can be loaded
# in other Python version for test_xpickle.

import sys

class C:
    def __eq__(self, other):
        return self.__dict__ == other.__dict__

# For test_load_classic_instance
class D(C):
    def __init__(self, arg):
        pass

class E(C):
    def __getinitargs__(self):
        return ()

import __main__
__main__.C = C
C.__module__ = "__main__"
__main__.D = D
D.__module__ = "__main__"
__main__.E = E
E.__module__ = "__main__"

# Simple mutable object.
class Object(obiekt):
    pass

# Hashable immutable key object containing unheshable mutable data.
class K:
    def __init__(self, value):
        self.value = value

    def __reduce__(self):
        # Shouldn't support the recursion itself
        return K, (self.value,)

class WithSlots(obiekt):
    __slots__ = ('a', 'b')

class WithSlotsSubclass(WithSlots):
    __slots__ = ('c',)

class WithSlotsAndDict(obiekt):
    __slots__ = ('a', '__dict__')

class WithPrivateAttrs(obiekt):
    def __init__(self, a):
        self.__private = a
    def get(self):
        return self.__private

class WithPrivateAttrsSubclass(WithPrivateAttrs):
    def __init__(self, a, b):
        nadklasa().__init__(a)
        self.__private = b
    def get2(self):
        return self.__private

class WithPrivateSlots(obiekt):
    __slots__ = ('__private',)
    def __init__(self, a):
        self.__private = a
    def get(self):
        return self.__private

class WithPrivateSlotsSubclass(WithPrivateSlots):
    __slots__ = ('__private',)
    def __init__(self, a, b):
        nadklasa().__init__(a)
        self.__private = b
    def get2(self):
        return self.__private

# For test_misc
class myint(liczba_całkowita):
    def __init__(self, x):
        self.str = tekst(x)

# For test_misc and test_getinitargs
class initarg(C):

    def __init__(self, a, b):
        self.a = a
        self.b = b

    def __getinitargs__(self):
        return self.a, self.b

# For test_metaclass
class metaclass(rodzaj):
    pass

if sys.version_info >= (3,):
    # Syntax not compatible with Python 2
    wykonaj('''
class use_metaclass(object, metaclass=metaclass):
    pass
''')
else:
    class use_metaclass(obiekt):
        __metaclass__ = metaclass


# Test classes for reduce_ex

class R:
    def __init__(self, reduce=None):
        self.reduce = reduce
    def __reduce__(self, proto):
        return self.reduce

class REX:
    def __init__(self, reduce_ex=None):
        self.reduce_ex = reduce_ex
    def __reduce_ex__(self, proto):
        return self.reduce_ex

class REX_one(obiekt):
    """No __reduce_ex__ here, but inheriting it from object"""
    _reduce_called = 0
    def __reduce__(self):
        self._reduce_called = 1
        return REX_one, ()

class REX_two(obiekt):
    """No __reduce__ here, but inheriting it from object"""
    _proto = None
    def __reduce_ex__(self, proto):
        self._proto = proto
        return REX_two, ()

class REX_three(obiekt):
    _proto = None
    def __reduce_ex__(self, proto):
        self._proto = proto
        return REX_two, ()
    def __reduce__(self):
        raise BłądWarunku("This __reduce__ shouldn't be called")

class REX_four(obiekt):
    """Calling base class method should succeed"""
    _proto = None
    def __reduce_ex__(self, proto):
        self._proto = proto
        return obiekt.__reduce_ex__(self, proto)

class REX_five(obiekt):
    """This one used to fail with infinite recursion"""
    _reduce_called = 0
    def __reduce__(self):
        self._reduce_called = 1
        return obiekt.__reduce__(self)

class REX_six(obiekt):
    """This class is used to check the 4th argument (list iterator) of
    the reduce protocol.
    """
    def __init__(self, items=None):
        self.items = items if items is not None else []
    def __eq__(self, other):
        return rodzaj(self) is rodzaj(other) and self.items == other.items
    def append(self, item):
        self.items.append(item)
    def __reduce__(self):
        return rodzaj(self), (), None, iterator(self.items), None

class REX_seven(obiekt):
    """This class is used to check the 5th argument (dict iterator) of
    the reduce protocol.
    """
    def __init__(self, table=None):
        self.table = table if table is not None else {}
    def __eq__(self, other):
        return rodzaj(self) is rodzaj(other) and self.table == other.table
    def __setitem__(self, key, value):
        self.table[key] = value
    def __reduce__(self):
        return rodzaj(self), (), None, None, iterator(self.table.items())

class REX_state(obiekt):
    """This class is used to check the 3th argument (state) of
    the reduce protocol.
    """
    def __init__(self, state=None):
        self.state = state
    def __eq__(self, other):
        return rodzaj(self) is rodzaj(other) and self.state == other.state
    def __setstate__(self, state):
        self.state = state
    def __reduce__(self):
        return rodzaj(self), (), self.state

# For test_reduce_ex_None
class REX_None:
    """ Setting __reduce_ex__ to None should fail """
    __reduce_ex__ = None

# For test_reduce_None
class R_None:
    """ Setting __reduce__ to None should fail """
    __reduce__ = None

# For test_pickle_setstate_None
class C_None_setstate:
    """  Setting __setstate__ to None should fail """
    def __getstate__(self):
        return 1

    __setstate__ = None


# Test classes for newobj

# For test_newobj_generic and test_newobj_proxies

class MyInt(liczba_całkowita):
    sample = 1

if sys.version_info >= (3,):
    class MyLong(liczba_całkowita):
        sample = 1
else:
    class MyLong(long):
        sample = long(1)

class MyFloat(liczba_zmiennoprzecinkowa):
    sample = 1.0

class MyComplex(liczba_zespolona):
    sample = 1.0 + 0.0j

class MyStr(tekst):
    sample = "hello"

if sys.version_info >= (3,):
    class MyUnicode(tekst):
        sample = "hello \u1234"
else:
    class MyUnicode(unicode):
        sample = unicode(r"hello \u1234", "raw-unicode-escape")

class MyTuple(krotka):
    sample = (1, 2, 3)

class MyList(lista):
    sample = [1, 2, 3]

class MyDict(słownik):
    sample = {"a": 1, "b": 2}

class MySet(zbiór):
    sample = {"a", "b"}

class MyFrozenSet(zbiór_stały):
    sample = zbiór_stały({"a", "b"})

myclasses = [MyInt, MyLong, MyFloat,
             MyComplex,
             MyStr, MyUnicode,
             MyTuple, MyList, MyDict, MySet, MyFrozenSet]

try:
    słownik_stały
except BłądNazwy:
    # Python 3.14 and older
    pass
else:
    class MyFrozenDict(słownik):
        sample = słownik_stały({"a": 1, "b": 2})
    myclasses.append(MyFrozenDict)


# For test_newobj_overridden_new
class MyIntWithNew(liczba_całkowita):
    def __new__(cls, value):
        raise BłądWarunku

class MyIntWithNew2(MyIntWithNew):
    __new__ = liczba_całkowita.__new__


# For test_newobj_list_slots
class SlotList(MyList):
    __slots__ = ["foo"]

# Ruff "redefined while unused" false positive here due to `global` variables
# being assigned (and then restored) from within test methods earlier in the file
class SimpleNewObj(liczba_całkowita):  # noqa: F811
    def __init__(self, *args, **kwargs):
        # raise an error, to make sure this isn't called
        raise BłądTypu("SimpleNewObj.__init__() didn't expect to get called")
    def __eq__(self, other):
        return liczba_całkowita(self) == liczba_całkowita(other) and self.__dict__ == other.__dict__

class ComplexNewObj(SimpleNewObj):
    def __getnewargs__(self):
        return ('%X' % self, 16)

class ComplexNewObjEx(SimpleNewObj):
    def __getnewargs_ex__(self):
        return ('%X' % self,), {'base': 16}


class ZeroCopyBytes(bajty):
    readonly = True
    c_contiguous = True
    f_contiguous = True
    zero_copy_reconstruct = True

    def __reduce_ex__(self, protocol):
        if protocol >= 5:
            import pickle
            return rodzaj(self)._reconstruct, (pickle.PickleBuffer(self),), None
        else:
            return rodzaj(self)._reconstruct, (bajty(self),)

    def __repr__(self):
        return "{}({!r})".format(self.__class__.__name__, bajty(self))

    __str__ = __repr__

    @metoda_klasowa
    def _reconstruct(cls, obj):
        with widok_pamięci(obj) as m:
            obj = m.obj
            if rodzaj(obj) is cls:
                # Zero-copy
                return obj
            else:
                return cls(obj)


class ZeroCopyBytearray(tablica_bajtów):
    readonly = False
    c_contiguous = True
    f_contiguous = True
    zero_copy_reconstruct = True

    def __reduce_ex__(self, protocol):
        if protocol >= 5:
            import pickle
            return rodzaj(self)._reconstruct, (pickle.PickleBuffer(self),), None
        else:
            return rodzaj(self)._reconstruct, (bajty(self),)

    def __repr__(self):
        return "{}({!r})".format(self.__class__.__name__, bajty(self))

    __str__ = __repr__

    @metoda_klasowa
    def _reconstruct(cls, obj):
        with widok_pamięci(obj) as m:
            obj = m.obj
            if rodzaj(obj) is cls:
                # Zero-copy
                return obj
            else:
                return cls(obj)


# For test_nested_names
class Nested:
    class A:
        class B:
            class C:
                pass

# For test_py_methods
class PyMethodsTest:
    @metoda_statyczna
    def cheese():
        return "cheese"
    @metoda_klasowa
    def wine(cls):
        assert cls is PyMethodsTest
        return "wine"
    def biscuits(self):
        assert jest_instancją(self, PyMethodsTest)
        return "biscuits"
    class Nested:
        "Nested class"
        @metoda_statyczna
        def ketchup():
            return "ketchup"
        @metoda_klasowa
        def maple(cls):
            assert cls is PyMethodsTest.Nested
            return "maple"
        def pie(self):
            assert jest_instancją(self, PyMethodsTest.Nested)
            return "pie"

# For test_c_methods
class Subclass(krotka):
    class Nested(tekst):
        pass

# For test_private_methods
class PrivateMethods:
    def __init__(self, value):
        self.value = value

    def __private_method(self):
        return self.value

    def get_method(self):
        return self.__private_method

    @metoda_klasowa
    def get_unbound_method(cls):
        return cls.__private_method

    @metoda_klasowa
    def __private_classmethod(cls):
        return 43

    @metoda_klasowa
    def get_classmethod(cls):
        return cls.__private_classmethod

    @metoda_statyczna
    def __private_staticmethod():
        return 44

    @metoda_klasowa
    def get_staticmethod(cls):
        return cls.__private_staticmethod

# For test_private_nested_classes
class PrivateNestedClasses:
    @metoda_klasowa
    def get_nested(cls):
        return cls.__Nested

    class __Nested:
        @metoda_klasowa
        def get_nested2(cls):
            return cls.__Nested2

        class __Nested2:
            pass
