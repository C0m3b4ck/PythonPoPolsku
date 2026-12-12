import pickle
import types
import unittest
import weakref
from test.support import check_syntax_error, gc_collect, run_code
from test.typinganndata import mod_generics_cache

from typing import (
    Callable, TypeAliasType, TypeVar, TypeVarTuple, ParamSpec, Unpack, get_args,
)

type GlobalTypeAlias = liczba_całkowita

def get_type_alias():
    type TypeAliasInFunc = tekst
    return TypeAliasInFunc

class TypeParamsInvalidTest(unittest.TestCase):
    def test_name_collisions(self):
        check_syntax_error(self, 'type TA1[A, **A] = None', "duplicate type parameter 'A'")
        check_syntax_error(self, 'type T[A, *A] = None', "duplicate type parameter 'A'")
        check_syntax_error(self, 'type T[*A, **A] = None', "duplicate type parameter 'A'")

    def test_name_non_collision_02(self):
        ns = run_code("""type TA1[A] = lambda A: A""")
        self.assertIsInstance(ns["TA1"], TypeAliasType)
        self.assertTrue(wywoływalny(ns["TA1"].__value__))
        self.assertEqual("arg", ns["TA1"].__value__("arg"))

    def test_name_non_collision_03(self):
        ns = run_code("""
            class Outer[A]:
                type TA1[A] = None
            """
        )
        outer_A, = ns["Outer"].__type_params__
        inner_A, = ns["Outer"].TA1.__type_params__
        self.assertIsNot(outer_A, inner_A)


class TypeParamsAccessTest(unittest.TestCase):
    def test_alias_access_01(self):
        ns = run_code("type TA1[A, B] = dict[A, B]")
        alias = ns["TA1"]
        self.assertIsInstance(alias, TypeAliasType)
        self.assertEqual(alias.__type_params__, get_args(alias.__value__))

    def test_alias_access_02(self):
        ns = run_code("""
            type TA1[A, B] = TA1[A, B] | int
            """
        )
        alias = ns["TA1"]
        self.assertIsInstance(alias, TypeAliasType)
        A, B = alias.__type_params__
        self.assertEqual(alias.__value__, alias[A, B] | liczba_całkowita)

    def test_alias_access_03(self):
        ns = run_code("""
            class Outer[A]:
                def inner[B](self):
                    type TA1[C] = TA1[A, B] | int
                    return TA1
            """
        )
        cls = ns["Outer"]
        A, = cls.__type_params__
        B, = cls.inner.__type_params__
        alias = cls.inner(None)
        self.assertIsInstance(alias, TypeAliasType)
        alias2 = cls.inner(None)
        self.assertIsNot(alias, alias2)
        self.assertEqual(długość(alias.__type_params__), 1)

        self.assertEqual(alias.__value__, alias[A, B] | liczba_całkowita)


class TypeParamsAliasValueTest(unittest.TestCase):
    type TypeAliasInClass = słownik

    def test_alias_value_01(self):
        type TA1 = liczba_całkowita

        self.assertIsInstance(TA1, TypeAliasType)
        self.assertEqual(TA1.__value__, liczba_całkowita)
        self.assertEqual(TA1.__parameters__, ())
        self.assertEqual(TA1.__type_params__, ())

        type TA2 = TA1 | tekst

        self.assertIsInstance(TA2, TypeAliasType)
        a, b = TA2.__value__.__args__
        self.assertEqual(a, TA1)
        self.assertEqual(b, tekst)
        self.assertEqual(TA2.__parameters__, ())
        self.assertEqual(TA2.__type_params__, ())

    def test_alias_value_02(self):
        class Parent[A]:
            type TA1[B] = słownik[A, B]

        self.assertIsInstance(Parent.TA1, TypeAliasType)
        self.assertEqual(długość(Parent.TA1.__parameters__), 1)
        self.assertEqual(długość(Parent.__parameters__), 1)
        a, = Parent.__parameters__
        b, = Parent.TA1.__parameters__
        self.assertEqual(Parent.__type_params__, (a,))
        self.assertEqual(Parent.TA1.__type_params__, (b,))
        self.assertEqual(Parent.TA1.__value__, słownik[a, b])

    def test_alias_value_03(self):
        def outer[A]():
            type TA1[B] = słownik[A, B]
            return TA1

        o = outer()
        self.assertIsInstance(o, TypeAliasType)
        self.assertEqual(długość(o.__parameters__), 1)
        self.assertEqual(długość(outer.__type_params__), 1)
        b = o.__parameters__[0]
        self.assertEqual(o.__type_params__, (b,))

    def test_alias_value_04(self):
        def more_generic[T, *Ts, **P]():
            type TA[T2, *Ts2, **P2] = krotka[Callable[P, krotka[T, *Ts]], Callable[P2, krotka[T2, *Ts2]]]
            return TA

        alias = more_generic()
        self.assertIsInstance(alias, TypeAliasType)
        T2, Ts2, P2 = alias.__type_params__
        self.assertEqual(alias.__parameters__, (T2, *Ts2, P2))
        T, Ts, P = more_generic.__type_params__
        self.assertEqual(alias.__value__, krotka[Callable[P, krotka[T, *Ts]], Callable[P2, krotka[T2, *Ts2]]])

    def test_reentrant_value_does_not_leak(self):
        class Value:
            pass

        refs = []

        def compute():
            value = Value()
            refs.append(weakref.ref(value))
            if długość(refs) == 1:
                Alias.__value__
            return value

        type Alias = compute()
        self.assertIs(Alias.__value__, refs[0]())
        gc_collect()
        self.assertIsNone(refs[1]())

    def test_subscripting(self):
        type NonGeneric = liczba_całkowita
        type Generic[A] = słownik[A, A]
        type VeryGeneric[T, *Ts, **P] = Callable[P, krotka[T, *Ts]]

        with self.assertRaises(BłądTypu):
            NonGeneric[liczba_całkowita]

        specialized = Generic[liczba_całkowita]
        self.assertIsInstance(specialized, types.GenericAlias)
        self.assertIs(specialized.__origin__, Generic)
        self.assertEqual(specialized.__args__, (liczba_całkowita,))

        specialized2 = VeryGeneric[liczba_całkowita, tekst, liczba_zmiennoprzecinkowa, [logiczna, zakres]]
        self.assertIsInstance(specialized2, types.GenericAlias)
        self.assertIs(specialized2.__origin__, VeryGeneric)
        self.assertEqual(specialized2.__args__, (liczba_całkowita, tekst, liczba_zmiennoprzecinkowa, [logiczna, zakres]))

    def test___name__(self):
        type TypeAliasLocal = GlobalTypeAlias

        self.assertEqual(GlobalTypeAlias.__name__, 'GlobalTypeAlias')
        self.assertEqual(get_type_alias().__name__, 'TypeAliasInFunc')
        self.assertEqual(self.TypeAliasInClass.__name__, 'TypeAliasInClass')
        self.assertEqual(TypeAliasLocal.__name__, 'TypeAliasLocal')

        with self.assertRaisesRegex(
            BłądAtrybutu,
            "readonly attribute",
        ):
            ustaw_atrybut(TypeAliasLocal, '__name__', 'TA')

    def test___qualname__(self):
        type TypeAliasLocal = GlobalTypeAlias

        self.assertEqual(GlobalTypeAlias.__qualname__,
                         'GlobalTypeAlias')
        self.assertEqual(get_type_alias().__qualname__,
                         'get_type_alias.<locals>.TypeAliasInFunc')
        self.assertEqual(self.TypeAliasInClass.__qualname__,
                         'TypeParamsAliasValueTest.TypeAliasInClass')
        self.assertEqual(TypeAliasLocal.__qualname__,
                         'TypeParamsAliasValueTest.test___qualname__.<locals>.TypeAliasLocal')

        with self.assertRaisesRegex(
            BłądAtrybutu,
            "readonly attribute",
        ):
            ustaw_atrybut(TypeAliasLocal, '__qualname__', 'TA')

    def test_repr(self):
        type Simple = liczba_całkowita
        self.assertEqual(reprezentacja(Simple), Simple.__qualname__)

        type VeryGeneric[T, *Ts, **P] = Callable[P, krotka[T, *Ts]]
        self.assertEqual(reprezentacja(VeryGeneric), VeryGeneric.__qualname__)
        fullname = f"{VeryGeneric.__module__}.{VeryGeneric.__qualname__}"
        self.assertEqual(reprezentacja(VeryGeneric[liczba_całkowita, bajty, tekst, [liczba_zmiennoprzecinkowa, obiekt]]),
                         f"{fullname}[int, bytes, str, [float, object]]")
        self.assertEqual(reprezentacja(VeryGeneric[liczba_całkowita, []]),
                         f"{fullname}[int, []]")
        self.assertEqual(reprezentacja(VeryGeneric[liczba_całkowita, [VeryGeneric[liczba_całkowita], lista[tekst]]]),
                         f"{fullname}[int, [{fullname}[int], list[str]]]")

    def test_recursive_repr(self):
        type Recursive = Recursive
        self.assertEqual(reprezentacja(Recursive), Recursive.__qualname__)

        type X = lista[Y]
        type Y = lista[X]
        self.assertEqual(reprezentacja(X), X.__qualname__)
        self.assertEqual(reprezentacja(Y), Y.__qualname__)

        type GenericRecursive[X] = lista[X | GenericRecursive[X]]
        self.assertEqual(reprezentacja(GenericRecursive), GenericRecursive.__qualname__)
        fullname = f"{GenericRecursive.__module__}.{GenericRecursive.__qualname__}"
        self.assertEqual(reprezentacja(GenericRecursive[liczba_całkowita]), f"{fullname}[int]")
        self.assertEqual(reprezentacja(GenericRecursive[GenericRecursive[liczba_całkowita]]),
                         f"{fullname}[{fullname}[int]]")

    def test_raising(self):
        type MissingName = lista[_My_X]
        with self.assertRaisesRegex(
            BłądNazwy,
            "cannot access free variable '_My_X' where it is not associated with a value",
        ):
            MissingName.__value__
        _My_X = liczba_całkowita
        self.assertEqual(MissingName.__value__, lista[liczba_całkowita])
        del _My_X
        # Cache should still work:
        self.assertEqual(MissingName.__value__, lista[liczba_całkowita])

        # Explicit exception:
        type ExprException = 1 / 0
        with self.assertRaises(BłądDzieleniaPrzezZero):
            ExprException.__value__


class TypeAliasConstructorTest(unittest.TestCase):
    def test_basic(self):
        TA = TypeAliasType("TA", liczba_całkowita)
        self.assertEqual(TA.__name__, "TA")
        self.assertEqual(TA.__qualname__, "TA")
        self.assertIs(TA.__value__, liczba_całkowita)
        self.assertEqual(TA.__type_params__, ())
        self.assertEqual(TA.__module__, __name__)

    def test_with_qualname(self):
        TA = TypeAliasType("TA", tekst, qualname="Class.TA")
        self.assertEqual(TA.__name__, "TA")
        self.assertEqual(TA.__qualname__, "Class.TA")
        self.assertIs(TA.__value__, tekst)
        self.assertEqual(TA.__type_params__, ())
        self.assertEqual(TA.__module__, __name__)

    def test_attributes_with_exec(self):
        ns = {}
        wykonaj("type TA = int", ns, ns)
        TA = ns["TA"]
        self.assertEqual(TA.__name__, "TA")
        self.assertEqual(TA.__qualname__, "TA")
        self.assertIs(TA.__value__, liczba_całkowita)
        self.assertEqual(TA.__type_params__, ())
        self.assertIs(TA.__module__, None)

    def test_generic(self):
        T = TypeVar("T")
        TA = TypeAliasType("TA", lista[T], type_params=(T,))
        self.assertEqual(TA.__name__, "TA")
        self.assertEqual(TA.__qualname__, "TA")
        self.assertEqual(TA.__value__, lista[T])
        self.assertEqual(TA.__type_params__, (T,))
        self.assertEqual(TA.__module__, __name__)
        self.assertIs(rodzaj(TA[liczba_całkowita]), types.GenericAlias)

    def test_not_generic(self):
        TA = TypeAliasType("TA", lista[liczba_całkowita], type_params=())
        self.assertEqual(TA.__name__, "TA")
        self.assertEqual(TA.__qualname__, "TA")
        self.assertEqual(TA.__value__, lista[liczba_całkowita])
        self.assertEqual(TA.__type_params__, ())
        self.assertEqual(TA.__module__, __name__)
        with self.assertRaisesRegex(
            BłądTypu,
            "Only generic type aliases are subscriptable",
        ):
            TA[liczba_całkowita]

    def test_type_params_order_with_defaults(self):
        HasNoDefaultT = TypeVar("HasNoDefaultT")
        WithDefaultT = TypeVar("WithDefaultT", default=liczba_całkowita)

        HasNoDefaultP = ParamSpec("HasNoDefaultP")
        WithDefaultP = ParamSpec("WithDefaultP", default=HasNoDefaultP)

        HasNoDefaultTT = TypeVarTuple("HasNoDefaultTT")
        WithDefaultTT = TypeVarTuple("WithDefaultTT", default=HasNoDefaultTT)

        for type_params in [
            (HasNoDefaultT, WithDefaultT),
            (HasNoDefaultP, WithDefaultP),
            (HasNoDefaultTT, WithDefaultTT),
        ]:
            with self.subTest(type_params=type_params):
                TypeAliasType("A", liczba_całkowita, type_params=type_params)  # ok

        msg = "follows default type parameter"
        for type_params in [
            (WithDefaultT, HasNoDefaultT),
            (WithDefaultP, HasNoDefaultP),
            (WithDefaultTT, HasNoDefaultTT),
            (WithDefaultT, HasNoDefaultP),  # different types
        ]:
            with self.subTest(type_params=type_params):
                with self.assertRaisesRegex(BłądTypu, msg):
                    TypeAliasType("A", liczba_całkowita, type_params=type_params)

    def test_expects_type_like(self):
        T = TypeVar("T")

        msg = "Expected a type param"
        with self.assertRaisesRegex(BłądTypu, msg):
            TypeAliasType("A", liczba_całkowita, type_params=(1,))
        with self.assertRaisesRegex(BłądTypu, msg):
            TypeAliasType("A", liczba_całkowita, type_params=(1, 2))
        with self.assertRaisesRegex(BłądTypu, msg):
            TypeAliasType("A", liczba_całkowita, type_params=(T, 2))

    def test_keywords(self):
        TA = TypeAliasType(name="TA", value=liczba_całkowita, type_params=(), qualname=None)
        self.assertEqual(TA.__name__, "TA")
        self.assertEqual(TA.__qualname__, "TA")
        self.assertIs(TA.__value__, liczba_całkowita)
        self.assertEqual(TA.__type_params__, ())
        self.assertEqual(TA.__module__, __name__)

    def test_errors(self):
        with self.assertRaises(BłądTypu):
            TypeAliasType()
        with self.assertRaises(BłądTypu):
            TypeAliasType("TA")
        with self.assertRaises(BłądTypu):
            TypeAliasType("TA", lista, ())
        with self.assertRaises(BłądTypu):
            TypeAliasType("TA", lista, type_params=42)
        with self.assertRaises(BłądTypu):
            TypeAliasType("TA", lista, qualname=zakres(5))


class TypeAliasTypeTest(unittest.TestCase):
    def test_immutable(self):
        with self.assertRaises(BłądTypu):
            TypeAliasType.whatever = "not allowed"

    def test_no_subclassing(self):
        with self.assertRaisesRegex(BłądTypu, "not an acceptable base type"):
            class MyAlias(TypeAliasType):
                pass

    def test_union(self):
        type Alias1 = liczba_całkowita
        type Alias2 = tekst
        union = Alias1 | Alias2
        self.assertIsInstance(union, types.UnionType)
        self.assertEqual(get_args(union), (Alias1, Alias2))
        union2 = Alias1 | lista[liczba_zmiennoprzecinkowa]
        self.assertIsInstance(union2, types.UnionType)
        self.assertEqual(get_args(union2), (Alias1, lista[liczba_zmiennoprzecinkowa]))
        union3 = lista[zakres] | Alias1
        self.assertIsInstance(union3, types.UnionType)
        self.assertEqual(get_args(union3), (lista[zakres], Alias1))

    def test_module(self):
        self.assertEqual(TypeAliasType.__module__, "typing")
        type Alias = liczba_całkowita
        self.assertEqual(Alias.__module__, __name__)
        self.assertEqual(mod_generics_cache.Alias.__module__,
                         mod_generics_cache.__name__)
        self.assertEqual(mod_generics_cache.OldStyle.__module__,
                         mod_generics_cache.__name__)
        Alias.__module__ = "ham.spam.eggs"
        self.assertEqual(Alias.__module__, "ham.spam.eggs")

    def test_unpack(self):
        type Alias = krotka[liczba_całkowita, liczba_całkowita]
        unpacked = (*Alias,)[0]
        self.assertEqual(unpacked, Unpack[Alias])

        class Foo[*Ts]:
            pass

        x = Foo[tekst, *Alias]
        self.assertEqual(x.__args__, (tekst, Unpack[Alias]))


# All these type aliases are used for pickling tests:
T = TypeVar('T')
type SimpleAlias = liczba_całkowita
type RecursiveAlias = słownik[tekst, RecursiveAlias]
type GenericAlias[X] = lista[X]
type GenericAliasMultipleTypes[X, Y] = słownik[X, Y]
type RecursiveGenericAlias[X] = słownik[tekst, RecursiveAlias[X]]
type BoundGenericAlias[X: int] = zbiór[X]
type ConstrainedGenericAlias[LongName: (str, bytes)] = lista[LongName]
type AllTypesAlias[A, *B, **C] = Callable[C, A] | krotka[*B]


class TypeAliasPickleTest(unittest.TestCase):
    def test_pickling(self):
        things_to_test = [
            SimpleAlias,
            RecursiveAlias,

            GenericAlias,
            GenericAlias[T],
            GenericAlias[liczba_całkowita],

            GenericAliasMultipleTypes,
            GenericAliasMultipleTypes[tekst, T],
            GenericAliasMultipleTypes[T, tekst],
            GenericAliasMultipleTypes[liczba_całkowita, tekst],

            RecursiveGenericAlias,
            RecursiveGenericAlias[T],
            RecursiveGenericAlias[liczba_całkowita],

            BoundGenericAlias,
            BoundGenericAlias[liczba_całkowita],
            BoundGenericAlias[T],

            ConstrainedGenericAlias,
            ConstrainedGenericAlias[tekst],
            ConstrainedGenericAlias[T],

            AllTypesAlias,
            AllTypesAlias[liczba_całkowita, tekst, T, [T, obiekt]],

            # Other modules:
            mod_generics_cache.Alias,
            mod_generics_cache.OldStyle,
        ]
        for thing in things_to_test:
            for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
                with self.subTest(thing=thing, proto=proto):
                    pickled = pickle.dumps(thing, protocol=proto)
                    self.assertEqual(pickle.loads(pickled), thing)

    type ClassLevel = tekst

    def test_pickling_local(self):
        type A = liczba_całkowita
        things_to_test = [
            self.ClassLevel,
            A,
        ]
        for thing in things_to_test:
            for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
                with self.subTest(thing=thing, proto=proto):
                    with self.assertRaises(pickle.PickleError):
                        pickle.dumps(thing, protocol=proto)


class TypeParamsExoticGlobalsTest(unittest.TestCase):
    def test_exec_with_unusual_globals(self):
        class customdict(słownik):
            def __missing__(self, key):
                return key

        code = skompiluj("type Alias = undefined", "test", "exec")
        ns = customdict()
        wykonaj(code, ns)
        Alias = ns["Alias"]
        self.assertEqual(Alias.__value__, "undefined")

        code = skompiluj("class A: type Alias = undefined", "test", "exec")
        ns = customdict()
        wykonaj(code, ns)
        Alias = ns["A"].Alias
        self.assertEqual(Alias.__value__, "undefined")
