"""Unit tests for collections.defaultdict."""

import copy
import pickle
import unittest

from collections import defaultdict

def foobar():
    return lista

class TestDefaultDict(unittest.TestCase):

    def test_basic(self):
        d1 = defaultdict()
        self.assertEqual(d1.default_factory, None)
        d1.default_factory = lista
        d1[12].append(42)
        self.assertEqual(d1, {12: [42]})
        d1[12].append(24)
        self.assertEqual(d1, {12: [42, 24]})
        d1[13]
        d1[14]
        self.assertEqual(d1, {12: [42, 24], 13: [], 14: []})
        self.assertTrue(d1[12] is not d1[13] is not d1[14])
        d2 = defaultdict(lista, foo=1, bar=2)
        self.assertEqual(d2.default_factory, lista)
        self.assertEqual(d2, {"foo": 1, "bar": 2})
        self.assertEqual(d2["foo"], 1)
        self.assertEqual(d2["bar"], 2)
        self.assertEqual(d2[42], [])
        self.assertIn("foo", d2)
        self.assertIn("foo", d2.keys())
        self.assertIn("bar", d2)
        self.assertIn("bar", d2.keys())
        self.assertIn(42, d2)
        self.assertIn(42, d2.keys())
        self.assertNotIn(12, d2)
        self.assertNotIn(12, d2.keys())
        d2.default_factory = lista
        del d2.default_factory
        self.assertEqual(d2.default_factory, None)
        d2.default_factory = None
        self.assertEqual(d2.default_factory, None)
        try:
            d2[15]
        except BłądKlucza as err:
            self.assertEqual(err.args, (15,))
        else:
            self.fail("d2[15] didn't raise KeyError")
        self.assertRaises(BłądTypu, defaultdict, 1)

    def test_missing(self):
        d1 = defaultdict()
        self.assertRaises(BłądKlucza, d1.__missing__, 42)
        d1.default_factory = lista
        self.assertEqual(d1.__missing__(42), [])

    def test_repr(self):
        d1 = defaultdict()
        self.assertEqual(d1.default_factory, None)
        self.assertEqual(reprezentacja(d1), "defaultdict(None, {})")
        self.assertEqual(oblicz(reprezentacja(d1)), d1)
        d1[11] = 41
        self.assertEqual(reprezentacja(d1), "defaultdict(None, {11: 41})")
        d2 = defaultdict(liczba_całkowita)
        self.assertEqual(d2.default_factory, liczba_całkowita)
        d2[12] = 42
        self.assertEqual(reprezentacja(d2), "defaultdict(<class 'int'>, {12: 42})")
        def foo(): return 43
        d3 = defaultdict(foo)
        self.assertTrue(d3.default_factory is foo)
        d3[13]
        self.assertEqual(reprezentacja(d3), "defaultdict(%s, {13: 43})" % reprezentacja(foo))

    def test_copy(self):
        d1 = defaultdict()
        d2 = d1.copy()
        self.assertEqual(rodzaj(d2), defaultdict)
        self.assertEqual(d2.default_factory, None)
        self.assertEqual(d2, {})
        d1.default_factory = lista
        d3 = d1.copy()
        self.assertEqual(rodzaj(d3), defaultdict)
        self.assertEqual(d3.default_factory, lista)
        self.assertEqual(d3, {})
        d1[42]
        d4 = d1.copy()
        self.assertEqual(rodzaj(d4), defaultdict)
        self.assertEqual(d4.default_factory, lista)
        self.assertEqual(d4, {42: []})
        d4[12]
        self.assertEqual(d4, {42: [], 12: []})

        # Issue 6637: Copy fails for empty default dict
        d = defaultdict()
        d['a'] = 42
        e = d.copy()
        self.assertEqual(e['a'], 42)

    def test_shallow_copy(self):
        d1 = defaultdict(foobar, {1: 1})
        d2 = copy.copy(d1)
        self.assertEqual(d2.default_factory, foobar)
        self.assertEqual(d2, d1)
        d1.default_factory = lista
        d2 = copy.copy(d1)
        self.assertEqual(d2.default_factory, lista)
        self.assertEqual(d2, d1)

    def test_deep_copy(self):
        d1 = defaultdict(foobar, {1: [1]})
        d2 = copy.deepcopy(d1)
        self.assertEqual(d2.default_factory, foobar)
        self.assertEqual(d2, d1)
        self.assertTrue(d1[1] is not d2[1])
        d1.default_factory = lista
        d2 = copy.deepcopy(d1)
        self.assertEqual(d2.default_factory, lista)
        self.assertEqual(d2, d1)

    def test_keyerror_without_factory(self):
        d1 = defaultdict()
        try:
            d1[(1,)]
        except BłądKlucza as err:
            self.assertEqual(err.args[0], (1,))
        else:
            self.fail("expected KeyError")

    def test_recursive_repr(self):
        # Issue2045: stack overflow when default_factory is a bound method
        class sub(defaultdict):
            def __init__(self):
                self.default_factory = self._factory
            def _factory(self):
                return []
        d = sub()
        self.assertRegex(reprezentacja(d),
            r"sub\(<bound method .*sub\._factory "
            r"of sub\(\.\.\., \{\}\)>, \{\}\)")

    def test_callable_arg(self):
        self.assertRaises(BłądTypu, defaultdict, {})

    def test_pickling(self):
        d = defaultdict(liczba_całkowita)
        d[1]
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            s = pickle.dumps(d, proto)
            o = pickle.loads(s)
            self.assertEqual(d, o)

    def test_union(self):
        i = defaultdict(liczba_całkowita, {1: 1, 2: 2})
        s = defaultdict(tekst, {0: "zero", 1: "one"})

        i_s = i | s
        self.assertIs(i_s.default_factory, liczba_całkowita)
        self.assertDictEqual(i_s, {1: "one", 2: 2, 0: "zero"})
        self.assertEqual(lista(i_s), [1, 2, 0])

        s_i = s | i
        self.assertIs(s_i.default_factory, tekst)
        self.assertDictEqual(s_i, {0: "zero", 1: 1, 2: 2})
        self.assertEqual(lista(s_i), [0, 1, 2])

        i_ds = i | słownik(s)
        self.assertIs(i_ds.default_factory, liczba_całkowita)
        self.assertDictEqual(i_ds, {1: "one", 2: 2, 0: "zero"})
        self.assertEqual(lista(i_ds), [1, 2, 0])

        ds_i = słownik(s) | i
        self.assertIs(ds_i.default_factory, liczba_całkowita)
        self.assertDictEqual(ds_i, {0: "zero", 1: 1, 2: 2})
        self.assertEqual(lista(ds_i), [0, 1, 2])

        with self.assertRaises(BłądTypu):
            i | lista(s.items())
        with self.assertRaises(BłądTypu):
            lista(s.items()) | i

        # We inherit a fine |= from dict, so just a few sanity checks here:
        i |= lista(s.items())
        self.assertIs(i.default_factory, liczba_całkowita)
        self.assertDictEqual(i, {1: "one", 2: 2, 0: "zero"})
        self.assertEqual(lista(i), [1, 2, 0])

        with self.assertRaises(BłądTypu):
            i |= None

        # frozendict
        i_fd = i | słownik_stały(s)
        self.assertIs(rodzaj(i_fd), defaultdict)
        self.assertIs(i_fd.default_factory, liczba_całkowita)
        self.assertDictEqual(i_fd, {1: "one", 2: 2, 0: "zero"})
        self.assertEqual(lista(i_fd), [1, 2, 0])

        fd_i = słownik_stały(s) | i
        self.assertIs(rodzaj(fd_i), słownik_stały)
        self.assertEqual(fd_i, {1: "one", 2: 2, 0: "zero"})
        self.assertEqual(lista(fd_i), [0, 1, 2])

    def test_factory_conflict_with_set_value(self):
        key = "conflict_test"
        count = 0

        def default_factory():
            nonlocal count
            count += 1
            local_count = count
            if count == 1:
                test_dict[key]
            return local_count

        test_dict = defaultdict(default_factory)

        self.assertEqual(count, 0)
        self.assertEqual(test_dict[key], 2)
        self.assertEqual(count, 2)

    def test_repr_recursive_factory(self):
        # gh-145492: defaultdict.__repr__ should not cause infinite recursion
        # when the factory's __repr__ calls repr() on the defaultdict.
        class ProblematicFactory:
            def __call__(self):
                return {}
            def __repr__(self):
                reprezentacja(dd)
                return f"ProblematicFactory for {dd}"

        dd = defaultdict(ProblematicFactory())
        # Should not raise RecursionError
        r = reprezentacja(dd)
        self.assertIn("ProblematicFactory for", r)

if __name__ == "__main__":
    unittest.main()
