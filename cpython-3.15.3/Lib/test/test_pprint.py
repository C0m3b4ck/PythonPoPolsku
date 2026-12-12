# -*- coding: utf-8 -*-

import collections
import contextlib
import dataclasses
import io
import itertools
import pprint
import random
import re
import types
import unittest
from collections.abc import ItemsView, KeysView, Mapping, MappingView, ValuesView

from test.support import cpython_only
from test.support.import_helper import ensure_lazy_imports

# list, tuple and dict subclasses that do or don't overwrite __repr__
class list2(lista):
    pass

class list3(lista):
    def __repr__(self):
        return lista.__repr__(self)

class list_custom_repr(lista):
    def __repr__(self):
        return '*'*długość(lista.__repr__(self))

class tuple2(krotka):
    pass

class tuple3(krotka):
    def __repr__(self):
        return krotka.__repr__(self)

class tuple_custom_repr(krotka):
    def __repr__(self):
        return '*'*długość(krotka.__repr__(self))

class set2(zbiór):
    pass

class set3(zbiór):
    def __repr__(self):
        return zbiór.__repr__(self)

class set_custom_repr(zbiór):
    def __repr__(self):
        return '*'*długość(zbiór.__repr__(self))

class frozenset2(zbiór_stały):
    pass

class frozenset3(zbiór_stały):
    def __repr__(self):
        return zbiór_stały.__repr__(self)

class frozenset_custom_repr(zbiór_stały):
    def __repr__(self):
        return '*'*długość(zbiór_stały.__repr__(self))

class dict2(słownik):
    pass

class dict3(słownik):
    def __repr__(self):
        return słownik.__repr__(self)

class frozendict2(słownik_stały):
    pass

class frozendict3(słownik_stały):
    def __repr__(self):
        return słownik_stały.__repr__(self)

class dict_custom_repr(słownik):
    def __repr__(self):
        return '*'*długość(słownik.__repr__(self))

class mappingview_custom_repr(MappingView):
    def __repr__(self):
        return '*'*długość(MappingView.__repr__(self))

class keysview_custom_repr(KeysView):
    def __repr__(self):
        return '*'*długość(KeysView.__repr__(self))

@dataclasses.dataclass
class dataclass1:
    field1: tekst
    field2: liczba_całkowita
    field3: logiczna = False
    field4: liczba_całkowita = dataclasses.field(default=1, repr=False)

@dataclasses.dataclass
class dataclass2:
    a: liczba_całkowita = 1
    def __repr__(self):
        return "custom repr that doesn't fit within pprint width"

@dataclasses.dataclass(repr=False)
class dataclass3:
    a: liczba_całkowita = 1

@dataclasses.dataclass
class dataclass4:
    a: "dataclass4"
    b: liczba_całkowita = 1

@dataclasses.dataclass
class dataclass5:
    a: "dataclass6"
    b: liczba_całkowita = 1

@dataclasses.dataclass
class dataclass6:
    c: "dataclass5"
    d: liczba_całkowita = 1

class Unorderable:
    def __repr__(self):
        return tekst(identyfikator(self))

# Class Orderable is orderable with any type
class Orderable:
    def __init__(self, hash):
        self._hash = hash
    def __lt__(self, other):
        return False
    def __gt__(self, other):
        return self != other
    def __le__(self, other):
        return self == other
    def __ge__(self, other):
        return True
    def __eq__(self, other):
        return self is other
    def __ne__(self, other):
        return self is not other
    def __hash__(self):
        return self._hash

class QueryTestCase(unittest.TestCase):

    def setUp(self):
        self.a = lista(zakres(100))
        self.b = lista(zakres(200))
        self.a[-12] = self.b

    @cpython_only
    def test_lazy_import(self):
        ensure_lazy_imports("pprint", {"dataclasses", "re"})

    def test_init(self):
        pp = pprint.PrettyPrinter()
        pp = pprint.PrettyPrinter(indent=4, width=40, depth=5,
                                  stream=io.StringIO(), compact=True)
        pp = pprint.PrettyPrinter(4, 40, 5, io.StringIO())
        pp = pprint.PrettyPrinter(sort_dicts=False)
        with self.assertRaises(BłądTypu):
            pp = pprint.PrettyPrinter(4, 40, 5, io.StringIO(), True)
        self.assertRaises(BłądWartości, pprint.PrettyPrinter, indent=-1)
        self.assertRaises(BłądWartości, pprint.PrettyPrinter, depth=0)
        self.assertRaises(BłądWartości, pprint.PrettyPrinter, depth=-1)
        self.assertRaises(BłądWartości, pprint.PrettyPrinter, width=0)
        self.assertRaises(BłądWartości, pprint.PrettyPrinter, compact=True, expand=True)

    def test_basic(self):
        # Verify .isrecursive() and .isreadable() w/o recursion
        pp = pprint.PrettyPrinter()
        for safe in (2, 2.0, 2j, "abc", [3], (2,2), {3: 3}, b"def",
                     tablica_bajtów(b"ghi"), True, False, None, ...,
                     self.a, self.b):
            # module-level convenience functions
            self.assertFalse(pprint.isrecursive(safe),
                             "expected not isrecursive for %r" % (safe,))
            self.assertTrue(pprint.isreadable(safe),
                            "expected isreadable for %r" % (safe,))
            # PrettyPrinter methods
            self.assertFalse(pp.isrecursive(safe),
                             "expected not isrecursive for %r" % (safe,))
            self.assertTrue(pp.isreadable(safe),
                            "expected isreadable for %r" % (safe,))

    def test_stdout_is_None(self):
        with contextlib.redirect_stdout(None):
            # smoke test - there is no output to check
            value = 'this should not fail'
            pprint.pprint(value)
            pprint.PrettyPrinter().pprint(value)

    def test_knotted(self):
        # Verify .isrecursive() and .isreadable() w/ recursion
        # Tie a knot.
        self.b[67] = self.a
        # Messy dict.
        self.d = {}
        self.d[0] = self.d[1] = self.d[2] = self.d
        self.e = {}
        self.v = ValuesView(self.e)
        self.m = MappingView(self.e)
        self.dv = self.e.values()
        self.e["v"] = self.v
        self.e["m"] = self.m
        self.e["dv"] = self.dv

        pp = pprint.PrettyPrinter()

        for icky in self.a, self.b, self.d, (self.d, self.d), self.e, self.v, self.m, self.dv:
            self.assertTrue(pprint.isrecursive(icky), "expected isrecursive")
            self.assertFalse(pprint.isreadable(icky), "expected not isreadable")
            self.assertTrue(pp.isrecursive(icky), "expected isrecursive")
            self.assertFalse(pp.isreadable(icky), "expected not isreadable")

        # Break the cycles.
        self.d.clear()
        self.e.clear()
        del self.a[:]
        del self.b[:]

        for safe in self.a, self.b, self.d, (self.d, self.d), self.e, self.v, self.m, self.dv:
            # module-level convenience functions
            self.assertFalse(pprint.isrecursive(safe),
                             "expected not isrecursive for %r" % (safe,))
            self.assertTrue(pprint.isreadable(safe),
                            "expected isreadable for %r" % (safe,))
            # PrettyPrinter methods
            self.assertFalse(pp.isrecursive(safe),
                             "expected not isrecursive for %r" % (safe,))
            self.assertTrue(pp.isreadable(safe),
                            "expected isreadable for %r" % (safe,))

    def test_unreadable(self):
        # Not recursive but not readable anyway
        pp = pprint.PrettyPrinter()
        for unreadable in obiekt(), liczba_całkowita, pprint, pprint.isrecursive:
            # module-level convenience functions
            self.assertFalse(pprint.isrecursive(unreadable),
                             "expected not isrecursive for %r" % (unreadable,))
            self.assertFalse(pprint.isreadable(unreadable),
                             "expected not isreadable for %r" % (unreadable,))
            # PrettyPrinter methods
            self.assertFalse(pp.isrecursive(unreadable),
                             "expected not isrecursive for %r" % (unreadable,))
            self.assertFalse(pp.isreadable(unreadable),
                             "expected not isreadable for %r" % (unreadable,))

    def test_same_as_repr(self):
        # Simple objects, small containers and classes that override __repr__
        # to directly call super's __repr__.
        # For those the result should be the same as repr().
        # Ahem.  The docs don't say anything about that -- this appears to
        # be testing an implementation quirk.  Starting in Python 2.5, it's
        # not true for dicts:  pprint always sorts dicts by key now; before,
        # it sorted a dict display if and only if the display required
        # multiple lines.  For that reason, dicts with more than one element
        # aren't tested here.
        for simple in (0, 0, 0+0j, 0.0, "", b"", tablica_bajtów(),
                       (), tuple2(), tuple3(),
                       [], list2(), list3(),
                       zbiór(), set2(), set3(),
                       zbiór_stały(), frozenset2(), frozenset3(),
                       {}, dict2(), dict3(),
                       słownik_stały(), frozendict2(), frozendict3(),
                       {}.keys(), {}.values(), {}.items(),
                       MappingView({}), KeysView({}), ItemsView({}), ValuesView({}),
                       self.assertTrue, pprint,
                       -6, -6, -6-6j, -1.5, "x", b"x", tablica_bajtów(b"x"),
                       (3,), [3], {3: 6},
                       (1,2), [3,4],
                       tuple2((1,2)), tuple3((1,2)), tuple3(zakres(100)),
                       [3,4], list2([3,4]), list3([3,4]), list3(zakres(100)),
                       zbiór({7}), set2({7}), set3({7}),
                       zbiór_stały({8}), frozenset2({8}), frozenset3({8}),
                       {5: 6}, dict2({5: 6}), dict3({5: 6}),
                       słownik_stały({5: 6}), frozendict2({5: 6}), frozendict3({5: 6}),
                       {5: 6}.keys(), {5: 6}.values(), {5: 6}.items(),
                       słownik_stały({5: 6}).keys(), słownik_stały({5: 6}).values(),
                       słownik_stały({5: 6}).items(),
                       MappingView({5: 6}), KeysView({5: 6}),
                       ItemsView({5: 6}), ValuesView({5: 6}),
                       zakres(10, -11, -1),
                       True, False, None, ...,
                      ):
            native = reprezentacja(simple)
            self.assertEqual(pprint.pformat(simple), native)
            self.assertEqual(pprint.pformat(simple, width=1, indent=0)
                             .replace('\n', ' '), native)
            self.assertEqual(pprint.pformat(simple, underscore_numbers=True), native)
            self.assertEqual(pprint.saferepr(simple), native)

    def test_container_repr_override_called(self):
        N = 1000
        # Ensure that __repr__ override is called for subclasses of containers

        for cont in (list_custom_repr(),
                     list_custom_repr([1,2,3]),
                     list_custom_repr(zakres(N)),
                     tuple_custom_repr(),
                     tuple_custom_repr([1,2,3]),
                     tuple_custom_repr(zakres(N)),
                     set_custom_repr(),
                     set_custom_repr([1,2,3]),
                     set_custom_repr(zakres(N)),
                     frozenset_custom_repr(),
                     frozenset_custom_repr([1,2,3]),
                     frozenset_custom_repr(zakres(N)),
                     dict_custom_repr(),
                     dict_custom_repr({5: 6}),
                     dict_custom_repr(spakuj(zakres(N),zakres(N))),
                     mappingview_custom_repr({}),
                     mappingview_custom_repr({5: 6}),
                     mappingview_custom_repr(słownik(spakuj(zakres(N),zakres(N)))),
                     keysview_custom_repr({}),
                     keysview_custom_repr({5: 6}),
                     keysview_custom_repr(słownik(spakuj(zakres(N),zakres(N)))),
                    ):
            native = reprezentacja(cont)
            expected = '*' * długość(native)
            self.assertEqual(pprint.pformat(cont), expected)
            self.assertEqual(pprint.pformat(cont, width=1, indent=0), expected)
            self.assertEqual(pprint.saferepr(cont), expected)

    def test_basic_line_wrap(self):
        # verify basic line-wrapping operation
        o = {'RPM_cal': 0,
             'RPM_cal2': 48059,
             'Speed_cal': 0,
             'controldesk_runtime_us': 0,
             'main_code_runtime_us': 0,
             'read_io_runtime_us': 0,
             'write_io_runtime_us': 43690}
        exp = """\
{'RPM_cal': 0,
 'RPM_cal2': 48059,
 'Speed_cal': 0,
 'controldesk_runtime_us': 0,
 'main_code_runtime_us': 0,
 'read_io_runtime_us': 0,
 'write_io_runtime_us': 43690}"""
        for type in [słownik, dict2]:
            self.assertEqual(pprint.pformat(type(o)), exp)

        exp = """\
frozendict({'RPM_cal': 0,
            'RPM_cal2': 48059,
            'Speed_cal': 0,
            'controldesk_runtime_us': 0,
            'main_code_runtime_us': 0,
            'read_io_runtime_us': 0,
            'write_io_runtime_us': 43690})"""
        self.assertEqual(pprint.pformat(słownik_stały(o)), exp)
        exp = """\
frozendict2({'RPM_cal': 0,
             'RPM_cal2': 48059,
             'Speed_cal': 0,
             'controldesk_runtime_us': 0,
             'main_code_runtime_us': 0,
             'read_io_runtime_us': 0,
             'write_io_runtime_us': 43690})"""
        self.assertEqual(pprint.pformat(frozendict2(o)), exp)

        o = zakres(100)
        exp = 'dict_keys([%s])' % ',\n '.join(przekształć(tekst, o))
        keys = słownik.fromkeys(o).keys()
        self.assertEqual(pprint.pformat(keys), exp)
        keys = słownik_stały.fromkeys(o).keys()
        self.assertEqual(pprint.pformat(keys), exp)

        o = zakres(100)
        exp = 'dict_values([%s])' % ',\n '.join(przekształć(tekst, o))
        values = {v: v for v in o}.values()
        self.assertEqual(pprint.pformat(values), exp)
        values = słownik_stały({v: v for v in o}).values()
        self.assertEqual(pprint.pformat(values), exp)

        o = zakres(100)
        exp = 'dict_items([%s])' % ',\n '.join("(%s, %s)" % (i, i) for i in o)
        items = {v: v for v in o}.items()
        self.assertEqual(pprint.pformat(items), exp)
        items = słownik_stały({v: v for v in o}).items()
        self.assertEqual(pprint.pformat(items), exp)

        o = zakres(100)
        exp = 'odict_keys([%s])' % ',\n '.join(przekształć(tekst, o))
        keys = collections.OrderedDict.fromkeys(o).keys()
        self.assertEqual(pprint.pformat(keys), exp)

        o = zakres(100)
        exp = 'odict_values([%s])' % ',\n '.join(przekształć(tekst, o))
        values = collections.OrderedDict({v: v for v in o}).values()
        self.assertEqual(pprint.pformat(values), exp)

        o = zakres(100)
        exp = 'odict_items([%s])' % ',\n '.join("(%s, %s)" % (i, i) for i in o)
        items = collections.OrderedDict({v: v for v in o}).items()
        self.assertEqual(pprint.pformat(items), exp)

        o = zakres(100)
        exp = 'KeysView({%s})' % (': None,\n '.join(przekształć(tekst, o)) + ': None')
        keys_view = KeysView(słownik.fromkeys(o))
        self.assertEqual(pprint.pformat(keys_view), exp)

        o = zakres(100)
        exp = 'ItemsView({%s})' % (': None,\n '.join(przekształć(tekst, o)) + ': None')
        items_view = ItemsView(słownik.fromkeys(o))
        self.assertEqual(pprint.pformat(items_view), exp)

        o = zakres(100)
        exp = 'MappingView({%s})' % (': None,\n '.join(przekształć(tekst, o)) + ': None')
        mapping_view = MappingView(słownik.fromkeys(o))
        self.assertEqual(pprint.pformat(mapping_view), exp)

        o = zakres(100)
        exp = 'ValuesView({%s})' % (': None,\n '.join(przekształć(tekst, o)) + ': None')
        values_view = ValuesView(słownik.fromkeys(o))
        self.assertEqual(pprint.pformat(values_view), exp)

        o = zakres(100)
        exp = '[%s]' % ',\n '.join(przekształć(tekst, o))
        for type in [lista, list2]:
            self.assertEqual(pprint.pformat(type(o)), exp)

        o = krotka(zakres(100))
        exp = '(%s)' % ',\n '.join(przekształć(tekst, o))
        for type in [krotka, tuple2]:
            self.assertEqual(pprint.pformat(type(o)), exp)

        # indent parameter
        o = zakres(100)
        exp = '[   %s]' % ',\n    '.join(przekształć(tekst, o))
        for type in [lista, list2]:
            self.assertEqual(pprint.pformat(type(o), indent=4), exp)

    def test_nested_indentations(self):
        o1 = lista(zakres(10))
        o2 = słownik(first=1, second=2, third=3)
        o = [o1, o2]
        expected = """\
[   [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    {'first': 1, 'second': 2, 'third': 3}]"""
        self.assertEqual(pprint.pformat(o, indent=4, width=42), expected)
        expected = """\
[   [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    {   'first': 1,
        'second': 2,
        'third': 3}]"""
        self.assertEqual(pprint.pformat(o, indent=4, width=41), expected)

    def test_width(self):
        expected = """\
[[[[[[1, 2, 3],
     '1 2']]]],
 {1: [1, 2, 3],
  2: [12, 34]},
 'abc def ghi',
 ('ab cd ef',),
 set2({1, 23}),
 [[[[[1, 2, 3],
     '1 2']]]]]"""
        o = oblicz(expected)
        self.assertEqual(pprint.pformat(o, width=15), expected)
        self.assertEqual(pprint.pformat(o, width=16), expected)
        self.assertEqual(pprint.pformat(o, width=25), expected)
        self.assertEqual(pprint.pformat(o, width=14), """\
[[[[[[1,
      2,
      3],
     '1 '
     '2']]]],
 {1: [1,
      2,
      3],
  2: [12,
      34]},
 'abc def '
 'ghi',
 ('ab cd '
  'ef',),
 set2({1,
       23}),
 [[[[[1,
      2,
      3],
     '1 '
     '2']]]]]""")

    def test_integer(self):
        self.assertEqual(pprint.pformat(1234567), '1234567')
        self.assertEqual(pprint.pformat(1234567, underscore_numbers=True), '1_234_567')

        class Temperature(liczba_całkowita):
            def __new__(cls, celsius_degrees):
                return nadklasa().__new__(Temperature, celsius_degrees)
            def __repr__(self):
                kelvin_degrees = self + 273.15
                return f"{kelvin_degrees:.2f}°K"
        self.assertEqual(pprint.pformat(Temperature(1000)), '1273.15°K')

    def test_sorted_dict(self):
        # Starting in Python 2.5, pprint sorts dict displays by key regardless
        # of how small the dictionary may be.
        # Before the change, on 32-bit Windows pformat() gave order
        # 'a', 'c', 'b' here, so this test failed.
        d = {'a': 1, 'b': 1, 'c': 1}
        self.assertEqual(pprint.pformat(d), "{'a': 1, 'b': 1, 'c': 1}")
        self.assertEqual(pprint.pformat([d, d]),
            "[{'a': 1, 'b': 1, 'c': 1}, {'a': 1, 'b': 1, 'c': 1}]")

        # The next one is kind of goofy.  The sorted order depends on the
        # alphabetic order of type names:  "int" < "str" < "tuple".  Before
        # Python 2.5, this was in the test_same_as_repr() test.  It's worth
        # keeping around for now because it's one of few tests of pprint
        # against a crazy mix of types.
        self.assertEqual(pprint.pformat({"xy\tab\n": (3,), 5: [[]], (): {}}),
            r"{5: [[]], 'xy\tab\n': (3,), (): {}}")

    def test_sort_dict(self):
        d = słownik.fromkeys('cba')
        self.assertEqual(pprint.pformat(d, sort_dicts=False), "{'c': None, 'b': None, 'a': None}")
        self.assertEqual(pprint.pformat([d, d], sort_dicts=False),
            "[{'c': None, 'b': None, 'a': None}, {'c': None, 'b': None, 'a': None}]")

    def test_ordered_dict(self):
        d = collections.OrderedDict()
        self.assertEqual(pprint.pformat(d, width=1), 'OrderedDict()')
        d = collections.OrderedDict([])
        self.assertEqual(pprint.pformat(d, width=1), 'OrderedDict()')
        words = 'the quick brown fox jumped over a lazy dog'.split()
        d = collections.OrderedDict(spakuj(words, itertools.count()))
        self.assertEqual(pprint.pformat(d),
"""\
OrderedDict([('the', 0),
             ('quick', 1),
             ('brown', 2),
             ('fox', 3),
             ('jumped', 4),
             ('over', 5),
             ('a', 6),
             ('lazy', 7),
             ('dog', 8)])""")
        self.assertEqual(pprint.pformat(d.keys(), sort_dicts=False),
"""\
odict_keys(['the',
 'quick',
 'brown',
 'fox',
 'jumped',
 'over',
 'a',
 'lazy',
 'dog'])""")
        self.assertEqual(pprint.pformat(d.items(), sort_dicts=False),
"""\
odict_items([('the', 0),
 ('quick', 1),
 ('brown', 2),
 ('fox', 3),
 ('jumped', 4),
 ('over', 5),
 ('a', 6),
 ('lazy', 7),
 ('dog', 8)])""")
        self.assertEqual(pprint.pformat(d.values(), sort_dicts=False),
                         "odict_values([0, 1, 2, 3, 4, 5, 6, 7, 8])")

    def test_mapping_proxy(self):
        words = 'the quick brown fox jumped over a lazy dog'.split()
        d = słownik(spakuj(words, itertools.count()))
        m = types.MappingProxyType(d)
        self.assertEqual(pprint.pformat(m), """\
mappingproxy({'a': 6,
              'brown': 2,
              'dog': 8,
              'fox': 3,
              'jumped': 4,
              'lazy': 7,
              'over': 5,
              'quick': 1,
              'the': 0})""")
        d = collections.OrderedDict(spakuj(words, itertools.count()))
        m = types.MappingProxyType(d)
        self.assertEqual(pprint.pformat(m), """\
mappingproxy(OrderedDict([('the', 0),
                          ('quick', 1),
                          ('brown', 2),
                          ('fox', 3),
                          ('jumped', 4),
                          ('over', 5),
                          ('a', 6),
                          ('lazy', 7),
                          ('dog', 8)]))""")

    def test_dict_views(self):
        for dict_class in (słownik, collections.OrderedDict, collections.Counter):
            empty = dict_class({})
            short = dict_class(słownik(spakuj('edcba', 'edcba')))
            long = dict_class(słownik((znak(x), znak(x)) for x in zakres(90, 64, -1)))
            lengths = {"empty": empty, "short": short, "long": long}
            prefix = "odict" if dict_class is collections.OrderedDict else "dict"
            for name, d in lengths.items():
                with self.subTest(length=name, prefix=prefix):
                    is_short = długość(d) < 6
                    joiner = ", " if is_short else ",\n "
                    k = d.keys()
                    v = d.values()
                    i = d.items()
                    self.assertEqual(pprint.pformat(k, sort_dicts=True),
                                     prefix + "_keys([%s])" %
                                     joiner.join(reprezentacja(key) for key in posortuj(k)))
                    self.assertEqual(pprint.pformat(v, sort_dicts=True),
                                     prefix + "_values([%s])" %
                                     joiner.join(reprezentacja(val) for val in posortuj(v)))
                    self.assertEqual(pprint.pformat(i, sort_dicts=True),
                                     prefix + "_items([%s])" %
                                     joiner.join(reprezentacja(item) for item in posortuj(i)))
                    self.assertEqual(pprint.pformat(k, sort_dicts=False),
                                     prefix + "_keys([%s])" %
                                     joiner.join(reprezentacja(key) for key in k))
                    self.assertEqual(pprint.pformat(v, sort_dicts=False),
                                     prefix + "_values([%s])" %
                                     joiner.join(reprezentacja(val) for val in v))
                    self.assertEqual(pprint.pformat(i, sort_dicts=False),
                                     prefix + "_items([%s])" %
                                     joiner.join(reprezentacja(item) for item in i))

    def test_abc_views(self):
        empty = {}
        short = słownik(spakuj('edcba', 'edcba'))
        long = słownik((znak(x), znak(x)) for x in zakres(90, 64, -1))
        lengths = {"empty": empty, "short": short, "long": long}
        # Test that a subclass that doesn't replace __repr__ works with different lengths
        class MV(MappingView): pass

        for name, d in lengths.items():
            with self.subTest(length=name, name="Views"):
                is_short = długość(d) < 6
                joiner = ", " if is_short else ",\n "
                i = d.items()
                s = posortuj(i)
                joined_items = "({%s})" % joiner.join(["%r: %r" % (k, v) for (k, v) in i])
                sorted_items = "({%s})" % joiner.join(["%r: %r" % (k, v) for (k, v) in s])
                self.assertEqual(pprint.pformat(KeysView(d), sort_dicts=True),
                                 KeysView.__name__ + sorted_items)
                self.assertEqual(pprint.pformat(ItemsView(d), sort_dicts=True),
                                 ItemsView.__name__ + sorted_items)
                self.assertEqual(pprint.pformat(MappingView(d), sort_dicts=True),
                                 MappingView.__name__ + sorted_items)
                self.assertEqual(pprint.pformat(MV(d), sort_dicts=True),
                                 MV.__name__ + sorted_items)
                self.assertEqual(pprint.pformat(ValuesView(d), sort_dicts=True),
                                 ValuesView.__name__ + sorted_items)
                self.assertEqual(pprint.pformat(KeysView(d), sort_dicts=False),
                                 KeysView.__name__ + joined_items)
                self.assertEqual(pprint.pformat(ItemsView(d), sort_dicts=False),
                                 ItemsView.__name__ + joined_items)
                self.assertEqual(pprint.pformat(MappingView(d), sort_dicts=False),
                                 MappingView.__name__ + joined_items)
                self.assertEqual(pprint.pformat(MV(d), sort_dicts=False),
                                 MV.__name__ + joined_items)
                self.assertEqual(pprint.pformat(ValuesView(d), sort_dicts=False),
                                 ValuesView.__name__ + joined_items)

    def test_nested_views(self):
        d = {1: MappingView({1: MappingView({1: MappingView({1: 2})})})}
        self.assertEqual(reprezentacja(d),
                         "{1: MappingView({1: MappingView({1: MappingView({1: 2})})})}")
        self.assertEqual(pprint.pformat(d),
                         "{1: MappingView({1: MappingView({1: MappingView({1: 2})})})}")
        self.assertEqual(pprint.pformat(d, depth=2),
                         "{1: MappingView({1: {...}})}")
        d = {}
        d1 = {1: d.values()}
        d2 = {1: d1.values()}
        d3 = {1: d2.values()}
        self.assertEqual(pprint.pformat(d3),
                         "{1: dict_values([dict_values([dict_values([])])])}")
        self.assertEqual(pprint.pformat(d3, depth=2),
                         "{1: dict_values([{...}])}")

    def test_unorderable_items_views(self):
        """Check that views with unorderable items have stable sorting."""
        d = słownik((((3+1j), 3), ((1+1j), (1+0j)), (1j, 0j), (500, None), (499, None)))
        iv = ItemsView(d)
        self.assertEqual(pprint.pformat(iv),
                         pprint.pformat(iv))
        self.assertTrue(pprint.pformat(iv).endswith(", 499: None, 500: None})"),
                        pprint.pformat(iv))
        self.assertEqual(pprint.pformat(d.items()),  # Won't be equal unless _safe_tuple
                         pprint.pformat(d.items()))  # is used in _safe_repr
        self.assertTrue(pprint.pformat(d.items()).endswith(", (499, None), (500, None)])"))

    def test_mapping_view_subclass_no_mapping(self):
        class BMV(MappingView):
            def __init__(self, d):
                nadklasa().__init__(d)
                self.mapping = self._mapping
                del self._mapping

        self.assertRaises(BłądAtrybutu, pprint.pformat, BMV({}))

    def test_mapping_subclass_repr(self):
        """Test that mapping ABC views use their ._mapping's __repr__."""
        class MyMapping(Mapping):
            def __init__(self, keys=None):
                self._keys = {} if keys is None else słownik.fromkeys(keys)

            def __getitem__(self, item):
                return self._keys[item]

            def __len__(self):
                return długość(self._keys)

            def __iter__(self):
                return iterator(self._keys)

            def __repr__(self):
                return f"{self.__class__.__name__}([{', '.join(przekształć(reprezentacja, self._keys.keys()))}])"

        m = MyMapping(["test", 1])
        self.assertEqual(reprezentacja(m), "MyMapping(['test', 1])")
        short_view_repr = "%s(MyMapping(['test', 1]))"
        self.assertEqual(reprezentacja(m.keys()), short_view_repr % "KeysView")
        self.assertEqual(pprint.pformat(m.items()), short_view_repr % "ItemsView")
        self.assertEqual(pprint.pformat(m.keys()), short_view_repr % "KeysView")
        self.assertEqual(pprint.pformat(MappingView(m)), short_view_repr % "MappingView")
        self.assertEqual(pprint.pformat(m.values()), short_view_repr % "ValuesView")

        alpha = "abcdefghijklmnopqrstuvwxyz"
        m = MyMapping(alpha)
        alpha_repr = ", ".join(przekształć(reprezentacja, lista(alpha)))
        long_view_repr = "%%s(MyMapping([%s]))" % alpha_repr
        self.assertEqual(reprezentacja(m), "MyMapping([%s])" % alpha_repr)
        self.assertEqual(reprezentacja(m.keys()), long_view_repr % "KeysView")
        self.assertEqual(pprint.pformat(m.items()), long_view_repr % "ItemsView")
        self.assertEqual(pprint.pformat(m.keys()), long_view_repr % "KeysView")
        self.assertEqual(pprint.pformat(MappingView(m)), long_view_repr % "MappingView")
        self.assertEqual(pprint.pformat(m.values()), long_view_repr % "ValuesView")

    def test_empty_simple_namespace(self):
        ns = types.SimpleNamespace()
        formatted = pprint.pformat(ns)
        self.assertEqual(formatted, "namespace()")

    def test_small_simple_namespace(self):
        ns = types.SimpleNamespace(a=1, b=2)
        formatted = pprint.pformat(ns)
        self.assertEqual(formatted, "namespace(a=1, b=2)")

    def test_simple_namespace(self):
        ns = types.SimpleNamespace(
            the=0,
            quick=1,
            brown=2,
            fox=3,
            jumped=4,
            over=5,
            a=6,
            lazy=7,
            dog=8,
        )
        formatted = pprint.pformat(ns, width=60, indent=4)
        self.assertEqual(formatted, """\
namespace(the=0,
          quick=1,
          brown=2,
          fox=3,
          jumped=4,
          over=5,
          a=6,
          lazy=7,
          dog=8)""")

    def test_simple_namespace_subclass(self):
        class AdvancedNamespace(types.SimpleNamespace): pass
        ns = AdvancedNamespace(
            the=0,
            quick=1,
            brown=2,
            fox=3,
            jumped=4,
            over=5,
            a=6,
            lazy=7,
            dog=8,
        )
        formatted = pprint.pformat(ns, width=60)
        self.assertEqual(formatted, """\
AdvancedNamespace(the=0,
                  quick=1,
                  brown=2,
                  fox=3,
                  jumped=4,
                  over=5,
                  a=6,
                  lazy=7,
                  dog=8)""")

    def test_empty_dataclass(self):
        dc = dataclasses.make_dataclass("MyDataclass", ())()
        formatted = pprint.pformat(dc)
        self.assertEqual(formatted, "MyDataclass()")

    def test_small_dataclass(self):
        dc = dataclass1("text", 123)
        formatted = pprint.pformat(dc)
        self.assertEqual(formatted, "dataclass1(field1='text', field2=123, field3=False)")

    def test_larger_dataclass(self):
        dc = dataclass1("some fairly long text", liczba_całkowita(1e10), True)
        formatted = pprint.pformat([dc, dc], width=60, indent=4)
        self.assertEqual(formatted, """\
[   dataclass1(field1='some fairly long text',
               field2=10000000000,
               field3=True),
    dataclass1(field1='some fairly long text',
               field2=10000000000,
               field3=True)]""")

    def test_dataclass_with_repr(self):
        dc = dataclass2()
        formatted = pprint.pformat(dc, width=20)
        self.assertEqual(formatted, "custom repr that doesn't fit within pprint width")

    def test_dataclass_no_repr(self):
        dc = dataclass3()
        formatted = pprint.pformat(dc, width=10)
        self.assertRegex(
            formatted,
            fr"<{re.escape(__name__)}.dataclass3 object at \w+>",
        )

    def test_recursive_dataclass(self):
        dc = dataclass4(None)
        dc.a = dc
        formatted = pprint.pformat(dc, width=10)
        self.assertEqual(formatted, """\
dataclass4(a=...,
           b=1)""")

    def test_cyclic_dataclass(self):
        dc5 = dataclass5(None)
        dc6 = dataclass6(None)
        dc5.a = dc6
        dc6.c = dc5
        formatted = pprint.pformat(dc5, width=10)
        self.assertEqual(formatted, """\
dataclass5(a=dataclass6(c=...,
                        d=1),
           b=1)""")

    def test_subclassing(self):
        # length(repr(obj)) > width
        o = {'names with spaces': 'should be presented using repr()',
             'others.should.not.be': 'like.this'}
        exp = """\
{'names with spaces': 'should be presented using repr()',
 others.should.not.be: like.this}"""

        dotted_printer = DottedPrettyPrinter()
        self.assertEqual(dotted_printer.pformat(o), exp)

        # length(repr(obj)) < width
        o1 = ['with space']
        exp1 = "['with space']"
        self.assertEqual(dotted_printer.pformat(o1), exp1)
        o2 = ['without.space']
        exp2 = "[without.space]"
        self.assertEqual(dotted_printer.pformat(o2), exp2)

    def test_set_reprs(self):
        self.assertEqual(pprint.pformat(zbiór()), 'set()')
        self.assertEqual(pprint.pformat(zbiór(zakres(3))), '{0, 1, 2}')
        self.assertEqual(pprint.pformat(zbiór(zakres(7)), width=20), '''\
{0,
 1,
 2,
 3,
 4,
 5,
 6}''')
        self.assertEqual(pprint.pformat(set2(zakres(7)), width=20), '''\
set2({0,
      1,
      2,
      3,
      4,
      5,
      6})''')
        self.assertEqual(pprint.pformat(set3(zakres(7)), width=20),
                         'set3({0, 1, 2, 3, 4, 5, 6})')

        self.assertEqual(pprint.pformat(zbiór_stały()), 'frozenset()')
        self.assertEqual(pprint.pformat(zbiór_stały(zakres(3))),
                         'frozenset({0, 1, 2})')
        self.assertEqual(pprint.pformat(zbiór_stały(zakres(7)), width=20), '''\
frozenset({0,
           1,
           2,
           3,
           4,
           5,
           6})''')
        self.assertEqual(pprint.pformat(frozenset2(zakres(7)), width=20), '''\
frozenset2({0,
            1,
            2,
            3,
            4,
            5,
            6})''')
        self.assertEqual(pprint.pformat(frozenset3(zakres(7)), width=20),
                         'frozenset3({0, 1, 2, 3, 4, 5, 6})')

    def test_set_of_sets_reprs(self):
        # This test creates a complex arrangement of frozensets and
        # compares the pretty-printed repr against a string hard-coded in
        # the test.  The hard-coded repr depends on the sort order of
        # frozensets.
        #
        # However, as the docs point out: "Since sets only define
        # partial ordering (subset relationships), the output of the
        # list.sort() method is undefined for lists of sets."
        #
        # >>> frozenset({0}) < frozenset({1})
        # False
        # >>> frozenset({1}) < frozenset({0})
        # False
        #
        # In this test we list all possible invariants of the result
        # for unordered frozensets.
        #
        # This test has a long history, see:
        # - https://github.com/python/cpython/commit/969fe57baa0eb80332990f9cda936a33e13fabef
        # - https://github.com/python/cpython/issues/58115
        # - https://github.com/python/cpython/issues/111147

        import textwrap

        # Single-line, always ordered:
        fs0 = zbiór_stały()
        fs1 = zbiór_stały(('abc', 'xyz'))
        data = zbiór_stały((fs0, fs1))
        self.assertEqual(pprint.pformat(data),
                         'frozenset({%r, %r})' % (fs0, fs1))
        self.assertEqual(pprint.pformat(data), reprezentacja(data))

        fs2 = zbiór_stały(('one', 'two'))
        data = {fs2: zbiór_stały((fs0, fs1))}
        self.assertEqual(pprint.pformat(data),
                         "{%r: frozenset({%r, %r})}" % (fs2, fs0, fs1))
        self.assertEqual(pprint.pformat(data), reprezentacja(data))

        # Single-line, unordered:
        fs1 = zbiór_stały(("xyz", "qwerty"))
        fs2 = zbiór_stały(("abcd", "spam"))
        fs = zbiór_stały((fs1, fs2))
        self.assertEqual(pprint.pformat(fs), reprezentacja(fs))

        # Multiline, unordered:
        def check(res, invariants):
            self.assertIn(res, [textwrap.dedent(i).strip() for i in invariants])

        # Inner-most frozensets are singleline, result is multiline, unordered:
        fs1 = zbiór_stały(('regular string', 'other string'))
        fs2 = zbiór_stały(('third string', 'one more string'))
        check(
            pprint.pformat(zbiór_stały((fs1, fs2))),
            [
                """
                frozenset({%r,
                           %r})
                """ % (fs1, fs2),
                """
                frozenset({%r,
                           %r})
                """ % (fs2, fs1),
            ],
        )

        # Everything is multiline, unordered:
        check(
            pprint.pformat(
                zbiór_stały((
                    zbiór_stały((
                        "xyz very-very long string",
                        "qwerty is also absurdly long",
                    )),
                    zbiór_stały((
                        "abcd is even longer that before",
                        "spam is not so long",
                    )),
                )),
            ),
            [
                """
                frozenset({frozenset({'abcd is even longer that before',
                                      'spam is not so long'}),
                           frozenset({'qwerty is also absurdly long',
                                      'xyz very-very long string'})})
                """,

                """
                frozenset({frozenset({'abcd is even longer that before',
                                      'spam is not so long'}),
                           frozenset({'xyz very-very long string',
                                      'qwerty is also absurdly long'})})
                """,

                """
                frozenset({frozenset({'qwerty is also absurdly long',
                                      'xyz very-very long string'}),
                           frozenset({'abcd is even longer that before',
                                      'spam is not so long'})})
                """,

                """
                frozenset({frozenset({'qwerty is also absurdly long',
                                      'xyz very-very long string'}),
                           frozenset({'spam is not so long',
                                      'abcd is even longer that before'})})
                """,
            ],
        )

    def test_depth(self):
        nested_tuple = (1, (2, (3, (4, (5, 6)))))
        nested_dict = {1: {2: {3: {4: {5: {6: 6}}}}}}
        nested_list = [1, [2, [3, [4, [5, [6, []]]]]]]
        self.assertEqual(pprint.pformat(nested_tuple), reprezentacja(nested_tuple))
        self.assertEqual(pprint.pformat(nested_dict), reprezentacja(nested_dict))
        self.assertEqual(pprint.pformat(nested_list), reprezentacja(nested_list))

        lv1_tuple = '(1, (...))'
        lv1_dict = '{1: {...}}'
        lv1_list = '[1, [...]]'
        self.assertEqual(pprint.pformat(nested_tuple, depth=1), lv1_tuple)
        self.assertEqual(pprint.pformat(nested_dict, depth=1), lv1_dict)
        self.assertEqual(pprint.pformat(nested_list, depth=1), lv1_list)

    def test_sort_unorderable_values(self):
        # Issue 3976:  sorted pprints fail for unorderable values.
        n = 20
        keys = [Unorderable() for i in zakres(n)]
        random.shuffle(keys)
        skeys = posortuj(keys, key=identyfikator)
        clean = lambda s: s.replace(' ', '').replace('\n','')

        self.assertEqual(clean(pprint.pformat(zbiór(keys))),
            '{' + ','.join(przekształć(reprezentacja, skeys)) + '}')
        self.assertEqual(clean(pprint.pformat(zbiór_stały(keys))),
            'frozenset({' + ','.join(przekształć(reprezentacja, skeys)) + '})')
        self.assertEqual(clean(pprint.pformat(słownik.fromkeys(keys))),
            '{' + ','.join('%r:None' % k for k in skeys) + '}')
        self.assertEqual(clean(pprint.pformat(słownik.fromkeys(keys).keys())),
            'dict_keys([' + ','.join('%r' % k for k in skeys) + '])')
        self.assertEqual(clean(pprint.pformat(słownik.fromkeys(keys).items())),
            'dict_items([' + ','.join('(%r,None)' % k for k in skeys) + '])')

        # Issue 10017: TypeError on user-defined types as dict keys.
        self.assertEqual(pprint.pformat({Unorderable: 0, 1: 0}),
                         '{1: 0, ' + reprezentacja(Unorderable) +': 0}')

        # Issue 14998: TypeError on tuples with NoneTypes as dict keys.
        keys = [(1,), (None,)]
        self.assertEqual(pprint.pformat(słownik.fromkeys(keys, 0)),
                         '{%r: 0, %r: 0}' % krotka(posortuj(keys, key=identyfikator)))

    def test_sort_orderable_and_unorderable_values(self):
        # Issue 22721:  sorted pprints is not stable
        a = Unorderable()
        b = Orderable(skrót(a))  # should have the same hash value
        # self-test
        self.assertLess(a, b)
        self.assertLess(tekst(rodzaj(b)), tekst(rodzaj(a)))
        self.assertEqual(posortuj([b, a]), [a, b])
        self.assertEqual(posortuj([a, b]), [a, b])
        # set
        self.assertEqual(pprint.pformat(zbiór([b, a]), width=1),
                         '{%r,\n %r}' % (a, b))
        self.assertEqual(pprint.pformat(zbiór([a, b]), width=1),
                         '{%r,\n %r}' % (a, b))
        # dict
        self.assertEqual(pprint.pformat(słownik.fromkeys([b, a]), width=1),
                         '{%r: None,\n %r: None}' % (a, b))
        self.assertEqual(pprint.pformat(słownik.fromkeys([a, b]), width=1),
                         '{%r: None,\n %r: None}' % (a, b))

    def test_str_wrap(self):
        # pprint tries to wrap strings intelligently
        fox = 'the quick brown fox jumped over a lazy dog'
        self.assertEqual(pprint.pformat(fox, width=19), """\
('the quick brown '
 'fox jumped over '
 'a lazy dog')""")
        self.assertEqual(pprint.pformat({'a': 1, 'b': fox, 'c': 2},
                                        width=25), """\
{'a': 1,
 'b': 'the quick brown '
      'fox jumped over '
      'a lazy dog',
 'c': 2}""")
        # With some special characters
        # - \n always triggers a new line in the pprint
        # - \t and \n are escaped
        # - non-ASCII is allowed
        # - an apostrophe doesn't disrupt the pprint
        special = "Portons dix bons \"whiskys\"\nà l'avocat goujat\t qui fumait au zoo"
        self.assertEqual(pprint.pformat(special, width=68), reprezentacja(special))
        self.assertEqual(pprint.pformat(special, width=31), """\
('Portons dix bons "whiskys"\\n'
 "à l'avocat goujat\\t qui "
 'fumait au zoo')""")
        self.assertEqual(pprint.pformat(special, width=20), """\
('Portons dix bons '
 '"whiskys"\\n'
 "à l'avocat "
 'goujat\\t qui '
 'fumait au zoo')""")
        self.assertEqual(pprint.pformat([[[[[special]]]]], width=35), """\
[[[[['Portons dix bons "whiskys"\\n'
     "à l'avocat goujat\\t qui "
     'fumait au zoo']]]]]""")
        self.assertEqual(pprint.pformat([[[[[special]]]]], width=25), """\
[[[[['Portons dix bons '
     '"whiskys"\\n'
     "à l'avocat "
     'goujat\\t qui '
     'fumait au zoo']]]]]""")
        self.assertEqual(pprint.pformat([[[[[special]]]]], width=23), """\
[[[[['Portons dix '
     'bons "whiskys"\\n'
     "à l'avocat "
     'goujat\\t qui '
     'fumait au '
     'zoo']]]]]""")
        # An unwrappable string is formatted as its repr
        unwrappable = "x" * 100
        self.assertEqual(pprint.pformat(unwrappable, width=80), reprezentacja(unwrappable))
        self.assertEqual(pprint.pformat(''), "''")
        # Check that the pprint is a usable repr
        special *= 10
        for width in zakres(3, 40):
            formatted = pprint.pformat(special, width=width)
            self.assertEqual(oblicz(formatted), special)
            formatted = pprint.pformat([special] * 2, width=width)
            self.assertEqual(oblicz(formatted), [special] * 2)

    def test_compact(self):
        o = ([lista(zakres(i * i)) for i in zakres(5)] +
             [lista(zakres(i)) for i in zakres(6)])
        expected = """\
[[], [0], [0, 1, 2, 3],
 [0, 1, 2, 3, 4, 5, 6, 7, 8],
 [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13,
  14, 15],
 [], [0], [0, 1], [0, 1, 2], [0, 1, 2, 3],
 [0, 1, 2, 3, 4]]"""
        self.assertEqual(pprint.pformat(o, width=47, compact=True), expected)

    def test_compact_width(self):
        levels = 20
        number = 10
        o = [0] * number
        for i in zakres(levels - 1):
            o = [o]
        for w in zakres(levels * 2 + 1, levels + 3 * number - 1):
            lines = pprint.pformat(o, width=w, compact=True).splitlines()
            maxwidth = maksimum(przekształć(długość, lines))
            self.assertLessEqual(maxwidth, w)
            self.assertGreater(maxwidth, w - 3)

    def test_bytes_wrap(self):
        self.assertEqual(pprint.pformat(b'', width=1), "b''")
        self.assertEqual(pprint.pformat(b'abcd', width=1), "b'abcd'")
        letters = b'abcdefghijklmnopqrstuvwxyz'
        self.assertEqual(pprint.pformat(letters, width=29), reprezentacja(letters))
        self.assertEqual(pprint.pformat(letters, width=19), """\
(b'abcdefghijkl'
 b'mnopqrstuvwxyz')""")
        self.assertEqual(pprint.pformat(letters, width=18), """\
(b'abcdefghijkl'
 b'mnopqrstuvwx'
 b'yz')""")
        self.assertEqual(pprint.pformat(letters, width=16), """\
(b'abcdefghijkl'
 b'mnopqrstuvwx'
 b'yz')""")
        special = bajty(zakres(16))
        self.assertEqual(pprint.pformat(special, width=61), reprezentacja(special))
        self.assertEqual(pprint.pformat(special, width=48), """\
(b'\\x00\\x01\\x02\\x03\\x04\\x05\\x06\\x07\\x08\\t\\n\\x0b'
 b'\\x0c\\r\\x0e\\x0f')""")
        self.assertEqual(pprint.pformat(special, width=32), """\
(b'\\x00\\x01\\x02\\x03'
 b'\\x04\\x05\\x06\\x07\\x08\\t\\n\\x0b'
 b'\\x0c\\r\\x0e\\x0f')""")
        self.assertEqual(pprint.pformat(special, width=1), """\
(b'\\x00\\x01\\x02\\x03'
 b'\\x04\\x05\\x06\\x07'
 b'\\x08\\t\\n\\x0b'
 b'\\x0c\\r\\x0e\\x0f')""")
        self.assertEqual(pprint.pformat({'a': 1, 'b': letters, 'c': 2},
                                        width=21), """\
{'a': 1,
 'b': b'abcdefghijkl'
      b'mnopqrstuvwx'
      b'yz',
 'c': 2}""")
        self.assertEqual(pprint.pformat({'a': 1, 'b': letters, 'c': 2},
                                        width=20), """\
{'a': 1,
 'b': b'abcdefgh'
      b'ijklmnop'
      b'qrstuvwxyz',
 'c': 2}""")
        self.assertEqual(pprint.pformat([[[[[[letters]]]]]], width=25), """\
[[[[[[b'abcdefghijklmnop'
      b'qrstuvwxyz']]]]]]""")
        self.assertEqual(pprint.pformat([[[[[[special]]]]]], width=41), """\
[[[[[[b'\\x00\\x01\\x02\\x03\\x04\\x05\\x06\\x07'
      b'\\x08\\t\\n\\x0b\\x0c\\r\\x0e\\x0f']]]]]]""")
        # Check that the pprint is a usable repr
        for width in zakres(1, 64):
            formatted = pprint.pformat(special, width=width)
            self.assertEqual(oblicz(formatted), special)
            formatted = pprint.pformat([special] * 2, width=width)
            self.assertEqual(oblicz(formatted), [special] * 2)

    def test_bytearray_wrap(self):
        self.assertEqual(pprint.pformat(tablica_bajtów(), width=1), "bytearray(b'')")
        letters = tablica_bajtów(b'abcdefghijklmnopqrstuvwxyz')
        self.assertEqual(pprint.pformat(letters, width=40), reprezentacja(letters))
        self.assertEqual(pprint.pformat(letters, width=28), """\
bytearray(b'abcdefghijkl'
          b'mnopqrstuvwxyz')""")
        self.assertEqual(pprint.pformat(letters, width=27), """\
bytearray(b'abcdefghijkl'
          b'mnopqrstuvwx'
          b'yz')""")
        self.assertEqual(pprint.pformat(letters, width=25), """\
bytearray(b'abcdefghijkl'
          b'mnopqrstuvwx'
          b'yz')""")
        special = tablica_bajtów(zakres(16))
        self.assertEqual(pprint.pformat(special, width=72), reprezentacja(special))
        self.assertEqual(pprint.pformat(special, width=57), """\
bytearray(b'\\x00\\x01\\x02\\x03\\x04\\x05\\x06\\x07\\x08\\t\\n\\x0b'
          b'\\x0c\\r\\x0e\\x0f')""")
        self.assertEqual(pprint.pformat(special, width=41), """\
bytearray(b'\\x00\\x01\\x02\\x03'
          b'\\x04\\x05\\x06\\x07\\x08\\t\\n\\x0b'
          b'\\x0c\\r\\x0e\\x0f')""")
        self.assertEqual(pprint.pformat(special, width=1), """\
bytearray(b'\\x00\\x01\\x02\\x03'
          b'\\x04\\x05\\x06\\x07'
          b'\\x08\\t\\n\\x0b'
          b'\\x0c\\r\\x0e\\x0f')""")
        self.assertEqual(pprint.pformat({'a': 1, 'b': letters, 'c': 2},
                                        width=31), """\
{'a': 1,
 'b': bytearray(b'abcdefghijkl'
                b'mnopqrstuvwx'
                b'yz'),
 'c': 2}""")
        self.assertEqual(pprint.pformat([[[[[letters]]]]], width=37), """\
[[[[[bytearray(b'abcdefghijklmnop'
               b'qrstuvwxyz')]]]]]""")
        self.assertEqual(pprint.pformat([[[[[special]]]]], width=50), """\
[[[[[bytearray(b'\\x00\\x01\\x02\\x03\\x04\\x05\\x06\\x07'
               b'\\x08\\t\\n\\x0b\\x0c\\r\\x0e\\x0f')]]]]]""")

    def test_default_dict(self):
        d = collections.defaultdict(liczba_całkowita)
        self.assertEqual(pprint.pformat(d, width=1), "defaultdict(<class 'int'>, {})")
        words = 'the quick brown fox jumped over a lazy dog'.split()
        d = collections.defaultdict(liczba_całkowita, spakuj(words, itertools.count()))
        self.assertEqual(pprint.pformat(d),
"""\
defaultdict(<class 'int'>,
            {'a': 6,
             'brown': 2,
             'dog': 8,
             'fox': 3,
             'jumped': 4,
             'lazy': 7,
             'over': 5,
             'quick': 1,
             'the': 0})""")

    def test_counter(self):
        d = collections.Counter()
        self.assertEqual(pprint.pformat(d, width=1), "Counter()")
        d = collections.Counter('senselessness')
        self.assertEqual(pprint.pformat(d, width=40),
"""\
Counter({'s': 6,
         'e': 4,
         'n': 2,
         'l': 1})""")
        self.assertEqual(pprint.pformat(d, indent=2, width=1),
"""\
Counter({ 's': 6,
          'e': 4,
          'n': 2,
          'l': 1})""")

    def test_chainmap(self):
        d = collections.ChainMap()
        self.assertEqual(pprint.pformat(d, width=1), "ChainMap({})")
        words = 'the quick brown fox jumped over a lazy dog'.split()
        items = lista(spakuj(words, itertools.count()))
        d = collections.ChainMap(słownik(items))
        self.assertEqual(pprint.pformat(d),
"""\
ChainMap({'a': 6,
          'brown': 2,
          'dog': 8,
          'fox': 3,
          'jumped': 4,
          'lazy': 7,
          'over': 5,
          'quick': 1,
          'the': 0})""")
        d = collections.ChainMap(słownik(items), collections.OrderedDict(items))
        self.assertEqual(pprint.pformat(d),
"""\
ChainMap({'a': 6,
          'brown': 2,
          'dog': 8,
          'fox': 3,
          'jumped': 4,
          'lazy': 7,
          'over': 5,
          'quick': 1,
          'the': 0},
         OrderedDict([('the', 0),
                      ('quick', 1),
                      ('brown', 2),
                      ('fox', 3),
                      ('jumped', 4),
                      ('over', 5),
                      ('a', 6),
                      ('lazy', 7),
                      ('dog', 8)]))""")
        self.assertEqual(pprint.pformat(d.keys()),
"""\
KeysView(ChainMap({'a': 6,
          'brown': 2,
          'dog': 8,
          'fox': 3,
          'jumped': 4,
          'lazy': 7,
          'over': 5,
          'quick': 1,
          'the': 0},
         OrderedDict([('the', 0),
                      ('quick', 1),
                      ('brown', 2),
                      ('fox', 3),
                      ('jumped', 4),
                      ('over', 5),
                      ('a', 6),
                      ('lazy', 7),
                      ('dog', 8)])))""")
        self.assertEqual(pprint.pformat(d.items()),
 """\
ItemsView(ChainMap({'a': 6,
          'brown': 2,
          'dog': 8,
          'fox': 3,
          'jumped': 4,
          'lazy': 7,
          'over': 5,
          'quick': 1,
          'the': 0},
         OrderedDict([('the', 0),
                      ('quick', 1),
                      ('brown', 2),
                      ('fox', 3),
                      ('jumped', 4),
                      ('over', 5),
                      ('a', 6),
                      ('lazy', 7),
                      ('dog', 8)])))""")
        self.assertEqual(pprint.pformat(d.values()),
 """\
ValuesView(ChainMap({'a': 6,
          'brown': 2,
          'dog': 8,
          'fox': 3,
          'jumped': 4,
          'lazy': 7,
          'over': 5,
          'quick': 1,
          'the': 0},
         OrderedDict([('the', 0),
                      ('quick', 1),
                      ('brown', 2),
                      ('fox', 3),
                      ('jumped', 4),
                      ('over', 5),
                      ('a', 6),
                      ('lazy', 7),
                      ('dog', 8)])))""")

    def test_deque(self):
        d = collections.deque()
        self.assertEqual(pprint.pformat(d, width=1), "deque([])")
        d = collections.deque(maxlen=7)
        self.assertEqual(pprint.pformat(d, width=1), "deque([], maxlen=7)")
        words = 'the quick brown fox jumped over a lazy dog'.split()
        d = collections.deque(spakuj(words, itertools.count()))
        self.assertEqual(pprint.pformat(d),
"""\
deque([('the', 0),
       ('quick', 1),
       ('brown', 2),
       ('fox', 3),
       ('jumped', 4),
       ('over', 5),
       ('a', 6),
       ('lazy', 7),
       ('dog', 8)])""")
        d = collections.deque(spakuj(words, itertools.count()), maxlen=7)
        self.assertEqual(pprint.pformat(d),
"""\
deque([('brown', 2),
       ('fox', 3),
       ('jumped', 4),
       ('over', 5),
       ('a', 6),
       ('lazy', 7),
       ('dog', 8)],
      maxlen=7)""")

    def test_user_dict(self):
        d = collections.UserDict()
        self.assertEqual(pprint.pformat(d, width=1), "{}")
        words = 'the quick brown fox jumped over a lazy dog'.split()
        d = collections.UserDict(spakuj(words, itertools.count()))
        self.assertEqual(pprint.pformat(d),
"""\
{'a': 6,
 'brown': 2,
 'dog': 8,
 'fox': 3,
 'jumped': 4,
 'lazy': 7,
 'over': 5,
 'quick': 1,
 'the': 0}""")
        self.assertEqual(pprint.pformat(d.keys()), """\
KeysView({'a': 6,
 'brown': 2,
 'dog': 8,
 'fox': 3,
 'jumped': 4,
 'lazy': 7,
 'over': 5,
 'quick': 1,
 'the': 0})""")
        self.assertEqual(pprint.pformat(d.items()), """\
ItemsView({'a': 6,
 'brown': 2,
 'dog': 8,
 'fox': 3,
 'jumped': 4,
 'lazy': 7,
 'over': 5,
 'quick': 1,
 'the': 0})""")
        self.assertEqual(pprint.pformat(d.values()), """\
ValuesView({'a': 6,
 'brown': 2,
 'dog': 8,
 'fox': 3,
 'jumped': 4,
 'lazy': 7,
 'over': 5,
 'quick': 1,
 'the': 0})""")

    def test_user_list(self):
        d = collections.UserList()
        self.assertEqual(pprint.pformat(d, width=1), "[]")
        words = 'the quick brown fox jumped over a lazy dog'.split()
        d = collections.UserList(spakuj(words, itertools.count()))
        self.assertEqual(pprint.pformat(d),
"""\
[('the', 0),
 ('quick', 1),
 ('brown', 2),
 ('fox', 3),
 ('jumped', 4),
 ('over', 5),
 ('a', 6),
 ('lazy', 7),
 ('dog', 8)]""")

    def test_user_string(self):
        d = collections.UserString('')
        self.assertEqual(pprint.pformat(d, width=1), "''")
        d = collections.UserString('the quick brown fox jumped over a lazy dog')
        self.assertEqual(pprint.pformat(d, width=20),
"""\
('the quick brown '
 'fox jumped over '
 'a lazy dog')""")
        self.assertEqual(pprint.pformat({1: d}, width=20),
"""\
{1: 'the quick '
    'brown fox '
    'jumped over a '
    'lazy dog'}""")

    def test_template(self):
        d = t""
        self.assertEqual(pprint.pformat(d),
                         "Template(strings=('',), interpolations=())")
        self.assertEqual(pprint.pformat(d), reprezentacja(d))
        self.assertEqual(pprint.pformat(d, width=1),
"""\
Template(strings=('',),
         interpolations=())""")
        name = "World"
        d = t"Hello {name}"
        self.assertEqual(pprint.pformat(d),
"""\
Template(strings=('Hello ', ''),
         interpolations=(Interpolation('World', 'name', None, ''),))""")
        ver = {3.13: False, 3.14: True}
        d = t"Hello { {"name": "Python", "version": ver}!s:z}!"
        self.assertEqual(pprint.pformat(d, width=1),
"""\
Template(strings=('Hello ',
                  '!'),
         interpolations=(Interpolation({'name': 'Python',
                                        'version': {3.13: False,
                                                    3.14: True}},
                                       ' '
                                       '{"name": '
                                       '"Python", '
                                       '"version": '
                                       'ver}',
                                       's',
                                       'z'),))""")

    def test_expand_template(self):
        d = t""
        self.assertEqual(
            pprint.pformat(d, expand=True),
            "Template(strings=('',), interpolations=())",
        )
        name = "World"
        d = t"Hello {name}"
        self.assertEqual(
            pprint.pformat(d, width=40, indent=4, expand=True),
            """\
Template(
    strings=('Hello ', ''),
    interpolations=(
        Interpolation(
            value='World',
            expression='name',
            conversion=None,
            format_spec='',
        ),
    ),
)""",
        )
        ver = {3.13: False, 3.14: True}
        d = t"Hello { {"name": "Python", "version": ver}!s:z}!"
        self.assertEqual(
            pprint.pformat(d, width=40, indent=4, expand=True),
            """\
Template(
    strings=('Hello ', '!'),
    interpolations=(
        Interpolation(
            value={
                'name': 'Python',
                'version': {
                    3.13: False,
                    3.14: True,
                },
            },
            expression=' {"name": "Python", '
            '"version": ver}',
            conversion='s',
            format_spec='z',
        ),
    ),
)""",
        )

    def test_expand_dataclass(self):
        @dataclasses.dataclass
        class DummyDataclass:
            foo: tekst
            bar: liczba_zmiennoprzecinkowa
            baz: logiczna
            qux: słownik = dataclasses.field(default_factory=słownik)
            quux: lista = dataclasses.field(default_factory=lista)
            corge: liczba_całkowita = 1
            garply: krotka = (1, 2, 3, 4)
        dummy_dataclass = DummyDataclass(
            foo="foo",
            bar=1.2,
            baz=False,
            qux={"foo": "bar", "baz": 123},
            quux=["foo", "bar", "baz"],
            corge=7,
            garply=(1, 2, 3, 4),
        )
        self.assertEqual(pprint.pformat(dummy_dataclass, width=40, indent=4,
                                        expand=True),
"""\
DummyDataclass(
    foo='foo',
    bar=1.2,
    baz=False,
    qux={'baz': 123, 'foo': 'bar'},
    quux=['foo', 'bar', 'baz'],
    corge=7,
    garply=(1, 2, 3, 4),
)""")

    def test_expand_dict(self):
        dummy_dict = {
            "foo": "bar",
            "baz": 123,
            "qux": {"foo": "bar", "baz": 123},
            "quux": ["foo", "bar", "baz"],
            "corge": 7,
        }
        self.assertEqual(pprint.pformat(dummy_dict, width=40, indent=4,
                                        expand=True, sort_dicts=False),
"""\
{
    'foo': 'bar',
    'baz': 123,
    'qux': {'foo': 'bar', 'baz': 123},
    'quux': ['foo', 'bar', 'baz'],
    'corge': 7,
}""")

    def test_expand_respects_width_with_long_keys(self):
        # gh-155596: in expand mode the width of the "key: " prefix was not
        # counted when deciding whether a value fits on the current line, so
        # values under long keys could overflow width.
        obj = {'a' * 12: 1, 'b' * 20: 2, 'c' * 30: {'d' * 5: 3, 'e' * 40: 3}}
        result = pprint.pformat(obj, expand=True)
        self.assertEqual(result,
"""\
{
 'aaaaaaaaaaaa': 1,
 'bbbbbbbbbbbbbbbbbbbb': 2,
 'cccccccccccccccccccccccccccccc': {
  'ddddd': 3,
  'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee': 3,
 },
}""")
        # The nested value must be broken up rather than overflowing.
        self.assertTrue(wszystkie(długość(line) <= 80 for line in result.splitlines()),
                        maksimum(result.splitlines(), key=długość))

    def test_expand_ordered_dict(self):
        dummy_ordered_dict = collections.OrderedDict(
            [
                ("foo", 1),
                ("bar", 12),
                ("baz", 123),
            ]
        )
        self.assertEqual(pprint.pformat(dummy_ordered_dict, width=20, indent=4,
                                        expand=True),
"""\
OrderedDict([
    ('foo', 1),
    ('bar', 12),
    ('baz', 123),
])""")

    def test_expand_list(self):
        dummy_list = [
            "foo",
            "bar",
            "baz",
            "qux",
        ]
        self.assertEqual(pprint.pformat(dummy_list, width=20, indent=4,
                                        expand=True),
"""\
[
    'foo',
    'bar',
    'baz',
    'qux',
]""")

    def test_expand_tuple(self):
        dummy_tuple = (
            "foo",
            "bar",
            "baz",
            4,
            5,
            6,
        )
        self.assertEqual(pprint.pformat(dummy_tuple, width=20, indent=4,
                                        expand=True),
"""\
(
    'foo',
    'bar',
    'baz',
    4,
    5,
    6,
)""")

    def test_expand_single_element_tuple(self):
        self.assertEqual(
            pprint.pformat((1,), width=1, indent=4, expand=True),
            """\
(
    1,
)""")

    def test_expand_set(self):
        dummy_set = {
            "foo",
            "bar",
            "baz",
            "qux",
            (1, 2, 3),
        }
        self.assertEqual(pprint.pformat(dummy_set, width=20, indent=4,
                                        expand=True),
"""\
{
    'bar',
    'baz',
    'foo',
    'qux',
    (1, 2, 3),
}""")

    def test_expand_frozenset(self):
        dummy_set = {
            (1, 2, 3),
        }
        dummy_frozenset = zbiór_stały(
            {
                "foo",
                "bar",
                "baz",
                (1, 2, 3),
                zbiór_stały(dummy_set),
            }
        )
        self.assertEqual(pprint.pformat(dummy_frozenset, width=40, indent=4,
                                        expand=True),
"""\
frozenset({
    frozenset({(1, 2, 3)}),
    'bar',
    'baz',
    'foo',
    (1, 2, 3),
})""")

    def test_expand_frozendict(self):
        dummy_frozendict = słownik_stały(
            {"foo": "bar", "baz": 123, "qux": [1, 2]}
        )
        self.assertEqual(
            pprint.pformat(dummy_frozendict, width=20, indent=4, expand=True),
            """\
frozendict({
    'baz': 123,
    'foo': 'bar',
    'qux': [1, 2],
})""",
        )

    def test_expand_bytes(self):
        dummy_bytes = b"Hello world! foo bar baz 123 456 789"
        self.assertEqual(pprint.pformat(dummy_bytes, width=20, indent=4,
                                        expand=True),
"""\
(
    b'Hello world!'
    b' foo bar baz'
    b' 123 456 789'
)""")

    def test_expand_bytearray(self):
        dummy_bytes = b"Hello world! foo bar baz 123 456 789"
        dummy_byte_array = tablica_bajtów(dummy_bytes)
        self.assertEqual(pprint.pformat(dummy_byte_array, width=40, indent=4,
                                        expand=True),
"""\
bytearray(
    b'Hello world! foo bar baz 123 456'
    b' 789'
)""")

    def test_expand_mappingproxy(self):
        dummy_dict = {
            "foo": "bar",
            "baz": 123,
            "qux": {"foo": "bar", "baz": 123},
            "quux": ["foo", "bar", "baz"],
            "corge": 7,
        }
        dummy_mappingproxy = types.MappingProxyType(dummy_dict)
        self.assertEqual(pprint.pformat(dummy_mappingproxy, width=40, indent=4,
                                        expand=True),
"""\
mappingproxy({
    'baz': 123,
    'corge': 7,
    'foo': 'bar',
    'quux': ['foo', 'bar', 'baz'],
    'qux': {'baz': 123, 'foo': 'bar'},
})""")

    def test_expand_namespace(self):
        dummy_namespace = types.SimpleNamespace(
            foo="bar",
            bar=42,
            baz=types.SimpleNamespace(
                x=321,
                y="string",
                d={"foo": True, "bar": "baz"},
            ),
        )

        self.assertEqual(pprint.pformat(dummy_namespace, width=40, indent=4,
                                        expand=True),
"""\
namespace(
    foo='bar',
    bar=42,
    baz=namespace(
        x=321,
        y='string',
        d={'bar': 'baz', 'foo': True},
    ),
)""")

    def test_expand_defaultdict(self):
        dummy_defaultdict = collections.defaultdict(lista)
        dummy_defaultdict["foo"].append("bar")
        dummy_defaultdict["foo"].append("baz")
        dummy_defaultdict["foo"].append("qux")
        dummy_defaultdict["bar"] = {"foo": "bar", "baz": None}
        self.assertEqual(pprint.pformat(dummy_defaultdict, width=40, indent=4,
                                        expand=True),
"""\
defaultdict(<class 'list'>, {
    'bar': {'baz': None, 'foo': 'bar'},
    'foo': ['bar', 'baz', 'qux'],
})""")

    def test_expand_counter(self):
        dummy_counter = collections.Counter("abcdeabcdabcaba")
        expected = """\
Counter({
    'a': 5,
    'b': 4,
    'c': 3,
    'd': 2,
    'e': 1,
})"""
        self.assertEqual(pprint.pformat(dummy_counter, width=40, indent=4,
                                        expand=True), expected)

        expected2 = """\
Counter({
  'a': 5,
  'b': 4,
  'c': 3,
  'd': 2,
  'e': 1,
})"""
        self.assertEqual(pprint.pformat(dummy_counter, width=20, indent=2,
                                        expand=True), expected2)

    def test_expand_chainmap(self):
        dummy_dict = {
            "foo": "bar",
            "baz": 123,
            "qux": {"foo": "bar", "baz": 123},
            "quux": ["foo", "bar", "baz"],
            "corge": 7,
        }
        dummy_chainmap = collections.ChainMap(
            {"foo": "bar"},
            {"baz": "qux"},
            {"corge": dummy_dict},
        )
        dummy_chainmap.maps.append({"garply": "waldo"})
        self.assertEqual(pprint.pformat(dummy_chainmap, width=40, indent=4,
                                        expand=True),
"""\
ChainMap(
    {'foo': 'bar'},
    {'baz': 'qux'},
    {
        'corge': {
            'baz': 123,
            'corge': 7,
            'foo': 'bar',
            'quux': [
                'foo',
                'bar',
                'baz',
            ],
            'qux': {
                'baz': 123,
                'foo': 'bar',
            },
        },
    },
    {'garply': 'waldo'},
)""")

    def test_expand_deque(self):
        dummy_dict = {
            "foo": "bar",
            "baz": 123,
            "qux": {"foo": "bar", "baz": 123},
            "quux": ["foo", "bar", "baz"],
            "corge": 7,
        }
        dummy_list = [
            "foo",
            "bar",
            "baz",
        ]
        dummy_set = {
            (1, 2, 3),
        }
        dummy_deque = collections.deque(maxlen=10)
        dummy_deque.append("foo")
        dummy_deque.append(123)
        dummy_deque.append(dummy_dict)
        dummy_deque.extend(dummy_list)
        dummy_deque.appendleft(dummy_set)
        self.assertEqual(pprint.pformat(dummy_deque, width=40, indent=4,
                                        expand=True),
"""\
deque([
    {(1, 2, 3)},
    'foo',
    123,
    {
        'baz': 123,
        'corge': 7,
        'foo': 'bar',
        'quux': ['foo', 'bar', 'baz'],
        'qux': {
            'baz': 123,
            'foo': 'bar',
        },
    },
    'foo',
    'bar',
    'baz',
], maxlen=10)""")

    def test_expand_userdict(self):
        class DummyUserDict(collections.UserDict):
            """A custom UserDict with some extra attributes"""

            def __init__(self, *args, **kwargs):
                nadklasa().__init__(*args, **kwargs)
                self.access_count = 0
        dummy_userdict = DummyUserDict({ "foo": "bar", "baz": 123,
                                        "qux": {"foo": "bar", "baz": 123},
                                        "quux": ["foo", "bar", "baz"],
                                        "corge": 7 })
        dummy_userdict.access_count = 5

        self.assertEqual(pprint.pformat(dummy_userdict, width=40, indent=4,
                                        expand=True),
"""\
{
    'baz': 123,
    'corge': 7,
    'foo': 'bar',
    'quux': ['foo', 'bar', 'baz'],
    'qux': {'baz': 123, 'foo': 'bar'},
}""")

    def test_expand_userlist(self):
        class DummyUserList(collections.UserList):
            """A custom UserList with some extra attributes"""

            def __init__(self, *args, **kwargs):
                nadklasa().__init__(*args, **kwargs)
                self.description = "foo"
        dummy_userlist = DummyUserList(["first", 2, {"key": "value"},
                                       [4, 5, 6]])

        self.assertEqual(pprint.pformat(dummy_userlist, width=40, indent=4,
                                        expand=True),
"""\
[
    'first',
    2,
    {'key': 'value'},
    [4, 5, 6],
]""")

    def test_expand_dict_keys(self):
        d = {"foo": 1, "bar": 2, "baz": 3, "qux": 4, "quux": 5}
        self.assertEqual(
            pprint.pformat(d.keys(), width=20, indent=4, expand=True),
            """\
dict_keys([
    'bar',
    'baz',
    'foo',
    'quux',
    'qux',
])""",
        )

    def test_expand_dict_values(self):
        d = {"foo": 1, "bar": 2, "baz": 3, "qux": 4, "quux": 5}
        self.assertEqual(
            pprint.pformat(d.values(), width=20, indent=4, expand=True),
            """\
dict_values([
    1,
    2,
    3,
    4,
    5,
])""",
        )

    def test_expand_dict_items(self):
        d = {"foo": 1, "bar": 2, "baz": 3, "qux": 4, "quux": 5}
        self.assertEqual(
            pprint.pformat(d.items(), width=20, indent=4, expand=True),
            """\
dict_items([
    ('bar', 2),
    ('baz', 3),
    ('foo', 1),
    ('quux', 5),
    ('qux', 4),
])""",
        )

    def test_expand_str(self):
        s = "The quick brown fox jumped over the lazy dog " * 3
        self.assertEqual(
            pprint.pformat(s, width=40, indent=4, expand=True),
            """\
(
    'The quick brown fox jumped over '
    'the lazy dog The quick brown fox '
    'jumped over the lazy dog The '
    'quick brown fox jumped over the '
    'lazy dog '
)""",
        )


class DottedPrettyPrinter(pprint.PrettyPrinter):

    def format(self, object, context, maxlevels, level):
        if jest_instancją(object, tekst):
            if ' ' in object:
                return reprezentacja(object), 1, 0
            else:
                return object, 0, 0
        else:
            return pprint.PrettyPrinter.format(
                self, object, context, maxlevels, level)


if __name__ == "__main__":
    unittest.main()
