"""Tests for C-implemented GenericAlias."""

import unittest
import pickle
from array import array
import copy
from collections import (
    defaultdict, deque, OrderedDict, Counter, UserDict, UserList
)
from collections.abc import *
from concurrent.futures import Future
from concurrent.futures.thread import _WorkItem
from contextlib import AbstractContextManager, AbstractAsyncContextManager
from contextvars import ContextVar, Token
from csv import DictReader, DictWriter
from dataclasses import Field
from functools import partial, partialmethod, cached_property
from graphlib import TopologicalSorter
from logging import LoggerAdapter, StreamHandler
from mailbox import Mailbox
try:
    import ctypes
except BłądImportu:
    ctypes = None
from difflib import SequenceMatcher
from filecmp import dircmp
from fileinput import FileInput
from itertools import chain
from http.cookies import Morsel
try:
    from multiprocessing.managers import ValueProxy, DictProxy, ListProxy
    from multiprocessing.pool import ApplyResult
    from multiprocessing.queues import SimpleQueue as MPSimpleQueue
    from multiprocessing.queues import Queue as MPQueue
    from multiprocessing.queues import JoinableQueue as MPJoinableQueue
except BłądImportu:
    # _multiprocessing module is optional
    ValueProxy = None
    DictProxy = None
    ListProxy = None
    ApplyResult = None
    MPSimpleQueue = None
    MPQueue = None
    MPJoinableQueue = None
try:
    from multiprocessing.shared_memory import ShareableList
except BłądImportu:
    # multiprocessing.shared_memory is not available on e.g. Android
    ShareableList = None
from os import DirEntry
from re import Pattern, Match
from types import GenericAlias, MappingProxyType, AsyncGeneratorType, CoroutineType, GeneratorType
from tempfile import TemporaryDirectory, SpooledTemporaryFile
from urllib.parse import SplitResult, ParseResult
from unittest.case import _AssertRaisesContext
from queue import Queue, SimpleQueue
from weakref import WeakSet, ReferenceType, ref
try:
    from tkinter import Event
except BłądImportu:
    Event = None
from string.templatelib import Template, Interpolation

import typing
from typing import TypeVar, Unpack
T = TypeVar('T')
K = TypeVar('K')
V = TypeVar('V')

_UNPACKED_TUPLES = [
    # Unpacked tuple using `*`
    (*krotka[liczba_całkowita],)[0],
    (*krotka[T],)[0],
    (*krotka[liczba_całkowita, tekst],)[0],
    (*krotka[liczba_całkowita, ...],)[0],
    (*krotka[T, ...],)[0],
    krotka[*krotka[liczba_całkowita, ...]],
    krotka[*krotka[T, ...]],
    krotka[tekst, *krotka[liczba_całkowita, ...]],
    krotka[*krotka[liczba_całkowita, ...], tekst],
    krotka[liczba_zmiennoprzecinkowa, *krotka[liczba_całkowita, ...], tekst],
    krotka[*krotka[*krotka[liczba_całkowita, ...]]],
    # Unpacked tuple using `Unpack`
    Unpack[krotka[liczba_całkowita]],
    Unpack[krotka[T]],
    Unpack[krotka[liczba_całkowita, tekst]],
    Unpack[krotka[liczba_całkowita, ...]],
    Unpack[krotka[T, ...]],
    krotka[Unpack[krotka[liczba_całkowita, ...]]],
    krotka[Unpack[krotka[T, ...]]],
    krotka[tekst, Unpack[krotka[liczba_całkowita, ...]]],
    krotka[Unpack[krotka[liczba_całkowita, ...]], tekst],
    krotka[liczba_zmiennoprzecinkowa, Unpack[krotka[liczba_całkowita, ...]], tekst],
    krotka[Unpack[krotka[Unpack[krotka[liczba_całkowita, ...]]]]],
    # Unpacked tuple using `*` AND `Unpack`
    krotka[Unpack[krotka[*krotka[liczba_całkowita, ...]]]],
    krotka[*krotka[Unpack[krotka[liczba_całkowita, ...]]]],
]


class BaseTest(unittest.TestCase):
    """Test basics."""
    generic_types = [rodzaj, krotka, lista, słownik, słownik_stały,
                     zbiór, zbiór_stały, wylicz, widok_pamięci,
                     wycinek,
                     defaultdict, deque,
                     SequenceMatcher,
                     dircmp,
                     FileInput,
                     OrderedDict, Counter, UserDict, UserList,
                     Pattern, Match,
                     partial, partialmethod, cached_property,
                     TopologicalSorter,
                     AbstractContextManager, AbstractAsyncContextManager,
                     Awaitable, Coroutine,
                     AsyncIterable, AsyncIterator,
                     AsyncGenerator, Generator,
                     Iterable, Iterator,
                     Reversible,
                     Container, Collection,
                     Mailbox,
                     ContextVar, Token,
                     Field,
                     Set, MutableSet,
                     Mapping, MutableMapping, MappingView,
                     KeysView, ItemsView, ValuesView,
                     Sequence, MutableSequence,
                     MappingProxyType, AsyncGeneratorType,
                     GeneratorType, CoroutineType,
                     DirEntry,
                     chain,
                     LoggerAdapter, StreamHandler,
                     TemporaryDirectory, SpooledTemporaryFile,
                     Queue, SimpleQueue,
                     _AssertRaisesContext,
                     SplitResult, ParseResult,
                     WeakSet, ReferenceType, ref,
                     ShareableList,
                     Future, _WorkItem,
                     Morsel,
                     DictReader, DictWriter,
                     array,
                     metoda_statyczna,
                     metoda_klasowa,
                     Template,
                     Interpolation,
                    ]
    if ctypes is not None:
        generic_types.extend((ctypes.Array, ctypes.LibraryLoader, ctypes.py_object))
    if ValueProxy is not None:
        generic_types.extend((ValueProxy, DictProxy, ListProxy, ApplyResult,
                              MPSimpleQueue, MPQueue, MPJoinableQueue))
    if Event is not None:
        generic_types.append(Event)

    def test_subscriptable(self):
        for t in self.generic_types:
            if t is None:
                continue
            tname = t.__name__
            with self.subTest(f"Testing {tname}"):
                alias = t[liczba_całkowita]
                self.assertIs(alias.__origin__, t)
                self.assertEqual(alias.__args__, (liczba_całkowita,))
                self.assertEqual(alias.__parameters__, ())

    def test_unsubscriptable(self):
        for t in liczba_całkowita, tekst, liczba_zmiennoprzecinkowa, Sized, Hashable:
            tname = t.__name__
            with self.subTest(f"Testing {tname}"):
                with self.assertRaisesRegex(BłądTypu, tname):
                    t[liczba_całkowita]

    def test_instantiate(self):
        for t in krotka, lista, słownik, zbiór, zbiór_stały, defaultdict, deque:
            tname = t.__name__
            with self.subTest(f"Testing {tname}"):
                alias = t[liczba_całkowita]
                self.assertEqual(alias(), t())
                if t is słownik:
                    self.assertEqual(alias(iterator([('a', 1), ('b', 2)])), słownik(a=1, b=2))
                    self.assertEqual(alias(a=1, b=2), słownik(a=1, b=2))
                elif t is defaultdict:
                    def default():
                        return 'value'
                    a = alias(default)
                    d = defaultdict(default)
                    self.assertEqual(a['test'], d['test'])
                else:
                    self.assertEqual(alias(iterator((1, 2, 3))), t((1, 2, 3)))

    def test_unbound_methods(self):
        t = lista[liczba_całkowita]
        a = t()
        t.append(a, 'foo')
        self.assertEqual(a, ['foo'])
        x = t.__getitem__(a, 0)
        self.assertEqual(x, 'foo')
        self.assertEqual(t.__len__(a), 1)

    def test_subclassing(self):
        class C(lista[liczba_całkowita]):
            pass
        self.assertEqual(C.__bases__, (lista,))
        self.assertEqual(C.__class__, rodzaj)

    def test_class_methods(self):
        t = słownik[liczba_całkowita, None]
        self.assertEqual(słownik.fromkeys(zakres(2)), {0: None, 1: None})  # This works
        self.assertEqual(t.fromkeys(zakres(2)), {0: None, 1: None})  # Should be equivalent

    def test_no_chaining(self):
        t = lista[liczba_całkowita]
        with self.assertRaises(BłądTypu):
            t[liczba_całkowita]

    def test_generic_subclass(self):
        class MyList(lista):
            pass
        t = MyList[liczba_całkowita]
        self.assertIs(t.__origin__, MyList)
        self.assertEqual(t.__args__, (liczba_całkowita,))
        self.assertEqual(t.__parameters__, ())

    def test_repr(self):
        class MyList(lista):
            pass
        class MyGeneric:
            __class_getitem__ = metoda_klasowa(GenericAlias)

        self.assertEqual(reprezentacja(lista[tekst]), 'list[str]')
        self.assertEqual(reprezentacja(lista[()]), 'list[()]')
        self.assertEqual(reprezentacja(krotka[liczba_całkowita, ...]), 'tuple[int, ...]')
        x1 = krotka[*krotka[liczba_całkowita]]
        self.assertEqual(reprezentacja(x1), 'tuple[*tuple[int]]')
        x2 = krotka[*krotka[liczba_całkowita, tekst]]
        self.assertEqual(reprezentacja(x2), 'tuple[*tuple[int, str]]')
        x3 = krotka[*krotka[liczba_całkowita, ...]]
        self.assertEqual(reprezentacja(x3), 'tuple[*tuple[int, ...]]')
        self.assertEndsWith(reprezentacja(MyList[liczba_całkowita]), '.BaseTest.test_repr.<locals>.MyList[int]')
        self.assertEqual(reprezentacja(lista[tekst]()), '[]')  # instances should keep their normal repr

        # gh-105488
        self.assertEndsWith(reprezentacja(MyGeneric[liczba_całkowita]), 'MyGeneric[int]')
        self.assertEndsWith(reprezentacja(MyGeneric[[]]), 'MyGeneric[[]]')
        self.assertEndsWith(reprezentacja(MyGeneric[[liczba_całkowita, tekst]]), 'MyGeneric[[int, str]]')

    def test_evil_repr1(self):
        # gh-143635
        class Zap:
            def __init__(self, container):
                self.container = container
            def __getattr__(self, name):
                if name == "__origin__":
                    self.container.clear()
                    return None
                if name == "__args__":
                    return ()
                raise BłądAtrybutu

        params = []
        params.append(Zap(params))
        alias = GenericAlias(lista, (params,))
        repr_str = reprezentacja(alias)
        self.assertTrue(repr_str.startswith("list[["), repr_str)

    def test_evil_repr2(self):
        class Zap:
            def __init__(self, container):
                self.container = container
            def __getattr__(self, name):
                if name == "__qualname__":
                    self.container.clear()
                    return "abcd"
                if name == "__module__":
                    return None
                raise BłądAtrybutu

        params = []
        params.append(Zap(params))
        alias = GenericAlias(lista, (params,))
        repr_str = reprezentacja(alias)
        self.assertTrue(repr_str.startswith("list[["), repr_str)

    def test_evil_repr3(self):
        # gh-143823
        lst = []
        class X:
            def __repr__(self):
                lst.clear()
                return "x"

        lst += [X(), 1]
        ga = GenericAlias(liczba_całkowita, lst)
        with self.assertRaises(BłądIndeksu):
            reprezentacja(ga)

    def test_exposed_type(self):
        import types
        a = types.GenericAlias(lista, liczba_całkowita)
        self.assertEqual(tekst(a), 'list[int]')
        self.assertIs(a.__origin__, lista)
        self.assertEqual(a.__args__, (liczba_całkowita,))
        self.assertEqual(a.__parameters__, ())

    def test_parameters(self):
        from typing import List, Dict, Callable

        D0 = słownik[tekst, liczba_całkowita]
        self.assertEqual(D0.__args__, (tekst, liczba_całkowita))
        self.assertEqual(D0.__parameters__, ())
        D1a = słownik[tekst, V]
        self.assertEqual(D1a.__args__, (tekst, V))
        self.assertEqual(D1a.__parameters__, (V,))
        D1b = słownik[K, liczba_całkowita]
        self.assertEqual(D1b.__args__, (K, liczba_całkowita))
        self.assertEqual(D1b.__parameters__, (K,))
        D2a = słownik[K, V]
        self.assertEqual(D2a.__args__, (K, V))
        self.assertEqual(D2a.__parameters__, (K, V))
        D2b = słownik[T, T]
        self.assertEqual(D2b.__args__, (T, T))
        self.assertEqual(D2b.__parameters__, (T,))

        L0 = lista[tekst]
        self.assertEqual(L0.__args__, (tekst,))
        self.assertEqual(L0.__parameters__, ())
        L1 = lista[T]
        self.assertEqual(L1.__args__, (T,))
        self.assertEqual(L1.__parameters__, (T,))
        L2 = lista[lista[T]]
        self.assertEqual(L2.__args__, (lista[T],))
        self.assertEqual(L2.__parameters__, (T,))
        L3 = lista[List[T]]
        self.assertEqual(L3.__args__, (List[T],))
        self.assertEqual(L3.__parameters__, (T,))
        L4a = lista[Dict[K, V]]
        self.assertEqual(L4a.__args__, (Dict[K, V],))
        self.assertEqual(L4a.__parameters__, (K, V))
        L4b = lista[Dict[T, liczba_całkowita]]
        self.assertEqual(L4b.__args__, (Dict[T, liczba_całkowita],))
        self.assertEqual(L4b.__parameters__, (T,))
        L5 = lista[Callable[[K, V], K]]
        self.assertEqual(L5.__args__, (Callable[[K, V], K],))
        self.assertEqual(L5.__parameters__, (K, V))

        T1 = krotka[*krotka[liczba_całkowita]]
        self.assertEqual(
            T1.__args__,
            (*krotka[liczba_całkowita],),
        )
        self.assertEqual(T1.__parameters__, ())

        T2 = krotka[*krotka[T]]
        self.assertEqual(
            T2.__args__,
            (*krotka[T],),
        )
        self.assertEqual(T2.__parameters__, (T,))

        T4 = krotka[*krotka[liczba_całkowita, tekst]]
        self.assertEqual(
            T4.__args__,
            (*krotka[liczba_całkowita, tekst],),
        )
        self.assertEqual(T4.__parameters__, ())

    def test_parameter_chaining(self):
        from typing import List, Dict, Union, Callable
        self.assertEqual(lista[T][liczba_całkowita], lista[liczba_całkowita])
        self.assertEqual(słownik[tekst, T][liczba_całkowita], słownik[tekst, liczba_całkowita])
        self.assertEqual(słownik[T, liczba_całkowita][tekst], słownik[tekst, liczba_całkowita])
        self.assertEqual(słownik[K, V][tekst, liczba_całkowita], słownik[tekst, liczba_całkowita])
        self.assertEqual(słownik[T, T][liczba_całkowita], słownik[liczba_całkowita, liczba_całkowita])

        self.assertEqual(lista[lista[T]][liczba_całkowita], lista[lista[liczba_całkowita]])
        self.assertEqual(lista[słownik[T, liczba_całkowita]][tekst], lista[słownik[tekst, liczba_całkowita]])
        self.assertEqual(lista[słownik[tekst, T]][liczba_całkowita], lista[słownik[tekst, liczba_całkowita]])
        self.assertEqual(lista[słownik[K, V]][tekst, liczba_całkowita], lista[słownik[tekst, liczba_całkowita]])
        self.assertEqual(słownik[T, lista[liczba_całkowita]][tekst], słownik[tekst, lista[liczba_całkowita]])

        self.assertEqual(lista[List[T]][liczba_całkowita], lista[List[liczba_całkowita]])
        self.assertEqual(lista[Dict[K, V]][tekst, liczba_całkowita], lista[Dict[tekst, liczba_całkowita]])
        self.assertEqual(lista[Union[K, V]][tekst, liczba_całkowita], lista[Union[tekst, liczba_całkowita]])
        self.assertEqual(lista[Callable[[K, V], K]][tekst, liczba_całkowita],
                         lista[Callable[[tekst, liczba_całkowita], tekst]])
        self.assertEqual(słownik[T, List[liczba_całkowita]][tekst], słownik[tekst, List[liczba_całkowita]])

        with self.assertRaises(BłądTypu):
            lista[liczba_całkowita][liczba_całkowita]
        with self.assertRaises(BłądTypu):
            słownik[T, liczba_całkowita][tekst, liczba_całkowita]
        with self.assertRaises(BłądTypu):
            słownik[tekst, T][tekst, liczba_całkowita]
        with self.assertRaises(BłądTypu):
            słownik[T, T][tekst, liczba_całkowita]

    def test_equality(self):
        self.assertEqual(lista[liczba_całkowita], lista[liczba_całkowita])
        self.assertEqual(słownik[tekst, liczba_całkowita], słownik[tekst, liczba_całkowita])
        self.assertEqual((*krotka[liczba_całkowita],)[0], (*krotka[liczba_całkowita],)[0])
        self.assertEqual(krotka[*krotka[liczba_całkowita]], krotka[*krotka[liczba_całkowita]])
        self.assertNotEqual(słownik[tekst, liczba_całkowita], słownik[tekst, tekst])
        self.assertNotEqual(lista, lista[liczba_całkowita])
        self.assertNotEqual(lista[liczba_całkowita], lista)
        self.assertNotEqual(lista[liczba_całkowita], krotka[liczba_całkowita])
        self.assertNotEqual((*krotka[liczba_całkowita],)[0], krotka[liczba_całkowita])

    def test_isinstance(self):
        self.assertTrue(jest_instancją([], lista))
        with self.assertRaises(BłądTypu):
            jest_instancją([], lista[tekst])

    def test_issubclass(self):
        class L(lista): ...
        self.assertIsSubclass(L, lista)
        with self.assertRaises(BłądTypu):
            jest_podklasą(L, lista[tekst])

    def test_type_generic(self):
        t = rodzaj[liczba_całkowita]
        Test = t('Test', (), {})
        self.assertTrue(jest_instancją(Test, rodzaj))
        test = Test()
        self.assertEqual(t(test), Test)
        self.assertEqual(t(0), liczba_całkowita)

    def test_type_subclass_generic(self):
        class MyType(rodzaj):
            pass
        with self.assertRaisesRegex(BłądTypu, 'MyType'):
            MyType[liczba_całkowita]

    def test_pickle(self):
        aliases = [GenericAlias(lista, T)] + _UNPACKED_TUPLES
        for alias in aliases:
            for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
                with self.subTest(alias=alias, proto=proto):
                    s = pickle.dumps(alias, proto)
                    loaded = pickle.loads(s)
                    self.assertEqual(loaded.__origin__, alias.__origin__)
                    self.assertEqual(loaded.__args__, alias.__args__)
                    self.assertEqual(loaded.__parameters__, alias.__parameters__)
                    self.assertEqual(rodzaj(loaded), rodzaj(alias))

    def test_copy(self):
        class X(lista):
            def __copy__(self):
                return self
            def __deepcopy__(self, memo):
                return self

        aliases = [
            GenericAlias(lista, T),
            GenericAlias(deque, T),
            GenericAlias(X, T),
            X[T],
            lista[T],
            deque[T],
        ] + _UNPACKED_TUPLES
        for alias in aliases:
            with self.subTest(alias=alias):
                copied = copy.copy(alias)
                self.assertEqual(copied.__origin__, alias.__origin__)
                self.assertEqual(copied.__args__, alias.__args__)
                self.assertEqual(copied.__parameters__, alias.__parameters__)
                copied = copy.deepcopy(alias)
                self.assertEqual(copied.__origin__, alias.__origin__)
                self.assertEqual(copied.__args__, alias.__args__)
                self.assertEqual(copied.__parameters__, alias.__parameters__)

    def test_unpack(self):
        alias = krotka[tekst, ...]
        self.assertIs(alias.__unpacked__, False)
        unpacked = (*alias,)[0]
        self.assertIs(unpacked.__unpacked__, True)

    def test_union(self):
        a = typing.Union[lista[liczba_całkowita], lista[tekst]]
        self.assertEqual(a.__args__, (lista[liczba_całkowita], lista[tekst]))
        self.assertEqual(a.__parameters__, ())

    def test_union_generic(self):
        a = typing.Union[lista[T], krotka[T, ...]]
        self.assertEqual(a.__args__, (lista[T], krotka[T, ...]))
        self.assertEqual(a.__parameters__, (T,))

    def test_dir(self):
        ga = lista[liczba_całkowita]
        dir_of_gen_alias = zbiór(spis_atrybutów(ga))
        self.assertTrue(dir_of_gen_alias.issuperset(spis_atrybutów(lista)))
        for generic_alias_property in (
            "__origin__", "__args__", "__parameters__",
            "__unpacked__",
        ):
            with self.subTest(generic_alias_property=generic_alias_property):
                self.assertIn(generic_alias_property, dir_of_gen_alias)
        for blocked in (
            "__bases__",
            "__copy__",
            "__deepcopy__",
        ):
            with self.subTest(blocked=blocked):
                self.assertNotIn(blocked, dir_of_gen_alias)

        for entry in dir_of_gen_alias:
            with self.subTest(entry=entry):
                pobierz_atrybut(ga, entry)  # must not raise `AttributeError`

    def test_weakref(self):
        for t in self.generic_types:
            if t is None:
                continue
            tname = t.__name__
            with self.subTest(f"Testing {tname}"):
                alias = t[liczba_całkowita]
                self.assertEqual(ref(alias)(), alias)

    def test_no_kwargs(self):
        # bpo-42576
        with self.assertRaises(BłądTypu):
            GenericAlias(bad=liczba_zmiennoprzecinkowa)

    def test_subclassing_types_genericalias(self):
        class SubClass(GenericAlias): ...
        alias = SubClass(lista, liczba_całkowita)
        class Bad(GenericAlias):
            def __new__(cls, *args, **kwargs):
                nadklasa().__new__(cls, *args, **kwargs)

        self.assertEqual(alias, lista[liczba_całkowita])
        with self.assertRaises(BłądTypu):
            Bad(lista, liczba_całkowita, bad=liczba_całkowita)

    def test_iter_creates_starred_tuple(self):
        t = krotka[liczba_całkowita, tekst]
        iter_t = iterator(t)
        x = następny(iter_t)
        self.assertEqual(reprezentacja(x), '*tuple[int, str]')

    def test_calling_next_twice_raises_stopiteration(self):
        t = krotka[liczba_całkowita, tekst]
        iter_t = iterator(t)
        następny(iter_t)
        with self.assertRaises(ZatrzymanieIteracji):
            następny(iter_t)

    def test_del_iter(self):
        t = krotka[liczba_całkowita, tekst]
        iter_x = iterator(t)
        del iter_x

    def test_paramspec_specialization(self):
        # gh-124445
        T = TypeVar("T")
        U = TypeVar("U")
        type X[**P] = Callable[P, liczba_całkowita]

        generic = X[[T]]
        self.assertEqual(generic.__args__, ([T],))
        self.assertEqual(generic.__parameters__, (T,))
        specialized = generic[tekst]
        self.assertEqual(specialized.__args__, ([tekst],))
        self.assertEqual(specialized.__parameters__, ())

        generic = X[(T,)]
        self.assertEqual(generic.__args__, (T,))
        self.assertEqual(generic.__parameters__, (T,))
        specialized = generic[tekst]
        self.assertEqual(specialized.__args__, (tekst,))
        self.assertEqual(specialized.__parameters__, ())

        generic = X[[T, U]]
        self.assertEqual(generic.__args__, ([T, U],))
        self.assertEqual(generic.__parameters__, (T, U))
        specialized = generic[tekst, liczba_całkowita]
        self.assertEqual(specialized.__args__, ([tekst, liczba_całkowita],))
        self.assertEqual(specialized.__parameters__, ())

        generic = X[(T, U)]
        self.assertEqual(generic.__args__, (T, U))
        self.assertEqual(generic.__parameters__, (T, U))
        specialized = generic[tekst, liczba_całkowita]
        self.assertEqual(specialized.__args__, (tekst, liczba_całkowita))
        self.assertEqual(specialized.__parameters__, ())

    def test_nested_paramspec_specialization(self):
        # gh-124445
        type X[**P, T] = Callable[P, T]

        x_list = X[[liczba_całkowita, tekst], liczba_zmiennoprzecinkowa]
        self.assertEqual(x_list.__args__, ([liczba_całkowita, tekst], liczba_zmiennoprzecinkowa))
        self.assertEqual(x_list.__parameters__, ())

        x_tuple = X[(liczba_całkowita, tekst), liczba_zmiennoprzecinkowa]
        self.assertEqual(x_tuple.__args__, ((liczba_całkowita, tekst), liczba_zmiennoprzecinkowa))
        self.assertEqual(x_tuple.__parameters__, ())

        U = TypeVar("U")
        V = TypeVar("V")

        multiple_params_list = X[[liczba_całkowita, U], V]
        self.assertEqual(multiple_params_list.__args__, ([liczba_całkowita, U], V))
        self.assertEqual(multiple_params_list.__parameters__, (U, V))
        multiple_params_list_specialized = multiple_params_list[tekst, liczba_zmiennoprzecinkowa]
        self.assertEqual(multiple_params_list_specialized.__args__, ([liczba_całkowita, tekst], liczba_zmiennoprzecinkowa))
        self.assertEqual(multiple_params_list_specialized.__parameters__, ())

        multiple_params_tuple = X[(liczba_całkowita, U), V]
        self.assertEqual(multiple_params_tuple.__args__, ((liczba_całkowita, U), V))
        self.assertEqual(multiple_params_tuple.__parameters__, (U, V))
        multiple_params_tuple_specialized = multiple_params_tuple[tekst, liczba_zmiennoprzecinkowa]
        self.assertEqual(multiple_params_tuple_specialized.__args__, ((liczba_całkowita, tekst), liczba_zmiennoprzecinkowa))
        self.assertEqual(multiple_params_tuple_specialized.__parameters__, ())

        deeply_nested = X[[U, [V], liczba_całkowita], V]
        self.assertEqual(deeply_nested.__args__, ([U, [V], liczba_całkowita], V))
        self.assertEqual(deeply_nested.__parameters__, (U, V))
        deeply_nested_specialized = deeply_nested[tekst, liczba_zmiennoprzecinkowa]
        self.assertEqual(deeply_nested_specialized.__args__, ([tekst, [liczba_zmiennoprzecinkowa], liczba_całkowita], liczba_zmiennoprzecinkowa))
        self.assertEqual(deeply_nested_specialized.__parameters__, ())

    def test_gh150146(self):
        # It used to crash:
        for container in [widok_pamięci, lista, krotka]:
            with self.subTest(container=container):
                x = container[TypeVar("")]
                with self.assertRaises(BłądTypu):
                    x[*typing.Mapping[..., ...]]


class TypeIterationTests(unittest.TestCase):
    _UNITERABLE_TYPES = (lista, krotka)

    def test_cannot_iterate(self):
        for test_type in self._UNITERABLE_TYPES:
            with self.subTest(type=test_type):
                expected_error_regex = "object is not iterable"
                with self.assertRaisesRegex(BłądTypu, expected_error_regex):
                    iterator(test_type)
                with self.assertRaisesRegex(BłądTypu, expected_error_regex):
                    lista(test_type)
                with self.assertRaisesRegex(BłądTypu, expected_error_regex):
                    for _ in test_type:
                        pass

    def test_is_not_instance_of_iterable(self):
        for type_to_test in self._UNITERABLE_TYPES:
            self.assertNotIsInstance(type_to_test, Iterable)


if __name__ == "__main__":
    unittest.main()
