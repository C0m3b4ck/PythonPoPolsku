import collections.abc
import copy
import gc
import itertools
import operator
import pickle
import re
import unittest
import warnings
import weakref
from random import randrange, shuffle
from test import support
from test.support import warnings_helper


class PassThru(Wyjątek):
    pass

def check_pass_thru():
    raise PassThru
    yield 1

class CustomHash:
    def __init__(self, hash):
        self.hash = hash
    def __hash__(self):
        return self.hash
    def __repr__(self):
        return f'<CustomHash {self.hash} at {identyfikator(self):#x}>'

class BadCmp:
    def __hash__(self):
        return 1
    def __eq__(self, other):
        raise BłądWykonania

class ReprWrapper:
    'Used to test self-referential repr() calls'
    def __repr__(self):
        return reprezentacja(self.value)

class HashCountingInt(liczba_całkowita):
    'int-like object that counts the number of times __hash__ is called'
    def __init__(self, *args):
        self.hash_count = 0
    def __hash__(self):
        self.hash_count += 1
        return liczba_całkowita.__hash__(self)

class TestJointOps:
    # Tests common to both set and frozenset

    def setUp(self):
        self.word = word = 'simsalabim'
        self.otherword = 'madagascar'
        self.letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        self.s = self.thetype(word)
        self.d = słownik.fromkeys(word)

    def test_new_or_init(self):
        self.assertRaises(BłądTypu, self.thetype, [], 2)
        self.assertRaises(BłądTypu, zbiór().__init__, a=1)

    def test_uniquification(self):
        actual = posortuj(self.s)
        expected = posortuj(self.d)
        self.assertEqual(actual, expected)
        self.assertRaises(PassThru, self.thetype, check_pass_thru())
        self.assertRaises(BłądTypu, self.thetype, [[]])

    def test_len(self):
        self.assertEqual(długość(self.s), długość(self.d))

    def test_contains(self):
        for c in self.letters:
            self.assertEqual(c in self.s, c in self.d)
        self.assertRaises(BłądTypu, self.s.__contains__, [[]])
        s = self.thetype([zbiór_stały(self.letters)])
        self.assertIn(self.thetype(self.letters), s)

    def test_union(self):
        u = self.s.union(self.otherword)
        for c in self.letters:
            self.assertEqual(c in u, c in self.d or c in self.otherword)
        self.assertEqual(self.s, self.thetype(self.word))
        self.assertEqual(rodzaj(u), self.basetype)
        self.assertRaises(PassThru, self.s.union, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.union, [[]])
        for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
            self.assertEqual(self.thetype('abcba').union(C('cdc')), zbiór('abcd'))
            self.assertEqual(self.thetype('abcba').union(C('efgfe')), zbiór('abcefg'))
            self.assertEqual(self.thetype('abcba').union(C('ccb')), zbiór('abc'))
            self.assertEqual(self.thetype('abcba').union(C('ef')), zbiór('abcef'))
            self.assertEqual(self.thetype('abcba').union(C('ef'), C('fg')), zbiór('abcefg'))

        # Issue #6573
        x = self.thetype()
        self.assertEqual(x.union(zbiór([1]), x, zbiór([2])), self.thetype([1, 2]))

    def test_or(self):
        i = self.s.union(self.otherword)
        self.assertEqual(self.s | zbiór(self.otherword), i)
        self.assertEqual(self.s | zbiór_stały(self.otherword), i)
        try:
            self.s | self.otherword
        except BłądTypu:
            pass
        else:
            self.fail("s|t did not screen-out general iterables")

    def test_intersection(self):
        i = self.s.intersection(self.otherword)
        for c in self.letters:
            self.assertEqual(c in i, c in self.d and c in self.otherword)
        self.assertEqual(self.s, self.thetype(self.word))
        self.assertEqual(rodzaj(i), self.basetype)
        self.assertRaises(PassThru, self.s.intersection, check_pass_thru())
        for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
            self.assertEqual(self.thetype('abcba').intersection(C('cdc')), zbiór('cc'))
            self.assertEqual(self.thetype('abcba').intersection(C('efgfe')), zbiór(''))
            self.assertEqual(self.thetype('abcba').intersection(C('ccb')), zbiór('bc'))
            self.assertEqual(self.thetype('abcba').intersection(C('ef')), zbiór(''))
            self.assertEqual(self.thetype('abcba').intersection(C('cbcf'), C('bag')), zbiór('b'))
        s = self.thetype('abcba')
        z = s.intersection()
        if self.thetype == zbiór_stały():
            self.assertEqual(identyfikator(s), identyfikator(z))
        else:
            self.assertNotEqual(identyfikator(s), identyfikator(z))

    def test_isdisjoint(self):
        def f(s1, s2):
            'Pure python equivalent of isdisjoint()'
            return not zbiór(s1).intersection(s2)
        for larg in '', 'a', 'ab', 'abc', 'ababac', 'cdc', 'cc', 'efgfe', 'ccb', 'ef':
            s1 = self.thetype(larg)
            for rarg in '', 'a', 'ab', 'abc', 'ababac', 'cdc', 'cc', 'efgfe', 'ccb', 'ef':
                for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
                    s2 = C(rarg)
                    actual = s1.isdisjoint(s2)
                    expected = f(s1, s2)
                    self.assertEqual(actual, expected)
                    self.assertTrue(actual is True or actual is False)

    def test_and(self):
        i = self.s.intersection(self.otherword)
        self.assertEqual(self.s & zbiór(self.otherword), i)
        self.assertEqual(self.s & zbiór_stały(self.otherword), i)
        try:
            self.s & self.otherword
        except BłądTypu:
            pass
        else:
            self.fail("s&t did not screen-out general iterables")

    def test_difference(self):
        i = self.s.difference(self.otherword)
        for c in self.letters:
            self.assertEqual(c in i, c in self.d and c not in self.otherword)
        self.assertEqual(self.s, self.thetype(self.word))
        self.assertEqual(rodzaj(i), self.basetype)
        self.assertRaises(PassThru, self.s.difference, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.difference, [[]])
        for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
            self.assertEqual(self.thetype('abcba').difference(C('cdc')), zbiór('ab'))
            self.assertEqual(self.thetype('abcba').difference(C('efgfe')), zbiór('abc'))
            self.assertEqual(self.thetype('abcba').difference(C('ccb')), zbiór('a'))
            self.assertEqual(self.thetype('abcba').difference(C('ef')), zbiór('abc'))
            self.assertEqual(self.thetype('abcba').difference(), zbiór('abc'))
            self.assertEqual(self.thetype('abcba').difference(C('a'), C('b')), zbiór('c'))

    def test_sub(self):
        i = self.s.difference(self.otherword)
        self.assertEqual(self.s - zbiór(self.otherword), i)
        self.assertEqual(self.s - zbiór_stały(self.otherword), i)
        try:
            self.s - self.otherword
        except BłądTypu:
            pass
        else:
            self.fail("s-t did not screen-out general iterables")

    def test_symmetric_difference(self):
        i = self.s.symmetric_difference(self.otherword)
        for c in self.letters:
            self.assertEqual(c in i, (c in self.d) ^ (c in self.otherword))
        self.assertEqual(self.s, self.thetype(self.word))
        self.assertEqual(rodzaj(i), self.basetype)
        self.assertRaises(PassThru, self.s.symmetric_difference, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.symmetric_difference, [[]])
        constructors = (zbiór, zbiór_stały,
                        słownik.fromkeys, słownik_stały.fromkeys,
                        tekst, lista, krotka)
        for C in constructors:
            self.assertEqual(self.thetype('abcba').symmetric_difference(C('cdc')), zbiór('abd'))
            self.assertEqual(self.thetype('abcba').symmetric_difference(C('efgfe')), zbiór('abcefg'))
            self.assertEqual(self.thetype('abcba').symmetric_difference(C('ccb')), zbiór('a'))
            self.assertEqual(self.thetype('abcba').symmetric_difference(C('ef')), zbiór('abcef'))

    def test_xor(self):
        i = self.s.symmetric_difference(self.otherword)
        self.assertEqual(self.s ^ zbiór(self.otherword), i)
        self.assertEqual(self.s ^ zbiór_stały(self.otherword), i)
        try:
            self.s ^ self.otherword
        except BłądTypu:
            pass
        else:
            self.fail("s^t did not screen-out general iterables")

    def test_equality(self):
        self.assertEqual(self.s, zbiór(self.word))
        self.assertEqual(self.s, zbiór_stały(self.word))
        self.assertEqual(self.s == self.word, False)
        self.assertNotEqual(self.s, zbiór(self.otherword))
        self.assertNotEqual(self.s, zbiór_stały(self.otherword))
        self.assertEqual(self.s != self.word, True)

    def test_setOfFrozensets(self):
        t = przekształć(zbiór_stały, ['abcdef', 'bcd', 'bdcb', 'fed', 'fedccba'])
        s = self.thetype(t)
        self.assertEqual(długość(s), 3)

    def test_sub_and_super(self):
        p, q, r = przekształć(self.thetype, ['ab', 'abcde', 'def'])
        self.assertTrue(p < q)
        self.assertTrue(p <= q)
        self.assertTrue(q <= q)
        self.assertTrue(q > p)
        self.assertTrue(q >= p)
        self.assertFalse(q < r)
        self.assertFalse(q <= r)
        self.assertFalse(q > r)
        self.assertFalse(q >= r)
        self.assertTrue(zbiór('a').issubset('abc'))
        self.assertTrue(zbiór('abc').issuperset('a'))
        self.assertFalse(zbiór('a').issubset('cbs'))
        self.assertFalse(zbiór('cbs').issuperset('a'))

    def test_pickling(self):
        for i in zakres(pickle.HIGHEST_PROTOCOL + 1):
            if rodzaj(self.s) not in (zbiór, zbiór_stały):
                self.s.x = ['x']
                self.s.z = ['z']
            p = pickle.dumps(self.s, i)
            dup = pickle.loads(p)
            self.assertEqual(self.s, dup, "%s != %s" % (self.s, dup))
            if rodzaj(self.s) not in (zbiór, zbiór_stały):
                self.assertEqual(self.s.x, dup.x)
                self.assertEqual(self.s.z, dup.z)
                self.assertNotHasAttr(self.s, 'y')
                del self.s.x, self.s.z

    def test_iterator_pickling(self):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            itorg = iterator(self.s)
            data = self.thetype(self.s)
            d = pickle.dumps(itorg, proto)
            it = pickle.loads(d)
            # Set iterators unpickle as list iterators due to the
            # undefined order of set items.
            # self.assertEqual(type(itorg), type(it))
            self.assertIsInstance(it, collections.abc.Iterator)
            self.assertEqual(self.thetype(it), data)

            it = pickle.loads(d)
            try:
                drop = następny(it)
            except ZatrzymanieIteracji:
                continue
            d = pickle.dumps(it, proto)
            it = pickle.loads(d)
            self.assertEqual(self.thetype(it), data - self.thetype((drop,)))

    def test_deepcopy(self):
        class Tracer:
            def __init__(self, value):
                self.value = value
            def __hash__(self):
                return self.value
            def __deepcopy__(self, memo=None):
                return Tracer(self.value + 1)
        t = Tracer(10)
        s = self.thetype([t])
        dup = copy.deepcopy(s)
        self.assertNotEqual(identyfikator(s), identyfikator(dup))
        for elem in dup:
            newt = elem
        self.assertNotEqual(identyfikator(t), identyfikator(newt))
        self.assertEqual(t.value + 1, newt.value)

    def test_gc(self):
        # Create a nest of cycles to exercise overall ref count check
        class A:
            pass
        s = zbiór(A() for i in zakres(1000))
        for elem in s:
            elem.cycle = s
            elem.sub = elem
            elem.set = zbiór([elem])

    def test_subclass_with_custom_hash(self):
        # Bug #1257731
        class H(self.thetype):
            def __hash__(self):
                return liczba_całkowita(identyfikator(self) & 0x7fffffff)
        s=H()
        f=zbiór()
        f.add(s)
        self.assertIn(s, f)
        f.remove(s)
        f.add(s)
        f.discard(s)

    def test_badcmp(self):
        s = self.thetype([BadCmp()])
        # Detect comparison errors during insertion and lookup
        self.assertRaises(BłądWykonania, self.thetype, [BadCmp(), BadCmp()])
        self.assertRaises(BłądWykonania, s.__contains__, BadCmp())
        # Detect errors during mutating operations
        if ma_atrybut(s, 'add'):
            self.assertRaises(BłądWykonania, s.add, BadCmp())
            self.assertRaises(BłądWykonania, s.discard, BadCmp())
            self.assertRaises(BłądWykonania, s.remove, BadCmp())

    def test_cyclical_repr(self):
        w = ReprWrapper()
        s = self.thetype([w])
        w.value = s
        if self.thetype == zbiór:
            self.assertEqual(reprezentacja(s), '{set(...)}')
        else:
            name = reprezentacja(s).partition('(')[0]    # strip class name
            self.assertEqual(reprezentacja(s), '%s({%s(...)})' % (name, name))

    def test_do_not_rehash_dict_keys(self):
        n = 10
        d = słownik.fromkeys(przekształć(HashCountingInt, zakres(n)))
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        s = self.thetype(d)
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        s.difference(d)
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        if ma_atrybut(s, 'symmetric_difference_update'):
            s.symmetric_difference_update(d)
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        d2 = słownik.fromkeys(zbiór(d))
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        d3 = słownik.fromkeys(zbiór_stały(d))
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        d3 = słownik.fromkeys(zbiór_stały(d), 123)
        self.assertEqual(suma(elem.hash_count for elem in d), n)
        self.assertEqual(d3, słownik.fromkeys(d, 123))

    def test_container_iterator(self):
        # Bug #3680: tp_traverse was not implemented for set iterator object
        class C(obiekt):
            pass
        obj = C()
        ref = weakref.ref(obj)
        container = zbiór([obj, 1])
        obj.x = iterator(container)
        del obj, container
        gc.collect()
        self.assertTrue(ref() is None, "Cycle was not collected")

    def test_free_after_iterating(self):
        support.check_free_after_iterating(self, iterator, self.thetype)

class TestSet(TestJointOps, unittest.TestCase):
    thetype = zbiór
    basetype = zbiór

    def test_init(self):
        s = self.thetype()
        s.__init__(self.word)
        self.assertEqual(s, zbiór(self.word))
        s.__init__(self.otherword)
        self.assertEqual(s, zbiór(self.otherword))
        self.assertRaises(BłądTypu, s.__init__, s, 2)
        self.assertRaises(BłądTypu, s.__init__, 1)

    def test_constructor_identity(self):
        s = self.thetype(zakres(3))
        t = self.thetype(s)
        self.assertNotEqual(identyfikator(s), identyfikator(t))

    def test_set_literal(self):
        s = zbiór([1,2,3])
        t = {1,2,3}
        self.assertEqual(s, t)

    def test_set_literal_insertion_order(self):
        # SF Issue #26020 -- Expect left to right insertion
        s = {1, 1.0, True}
        self.assertEqual(długość(s), 1)
        stored_value = s.pop()
        self.assertEqual(rodzaj(stored_value), liczba_całkowita)

    def test_set_literal_evaluation_order(self):
        # Expect left to right expression evaluation
        events = []
        def record(obj):
            events.append(obj)
        s = {record(1), record(2), record(3)}
        self.assertEqual(events, [1, 2, 3])

    def test_hash(self):
        self.assertRaises(BłądTypu, skrót, self.s)

    def test_clear(self):
        self.s.clear()
        self.assertEqual(self.s, zbiór())
        self.assertEqual(długość(self.s), 0)

    def test_copy(self):
        dup = self.s.copy()
        self.assertEqual(self.s, dup)
        self.assertNotEqual(identyfikator(self.s), identyfikator(dup))
        self.assertEqual(rodzaj(dup), self.basetype)

    def test_add(self):
        self.s.add('Q')
        self.assertIn('Q', self.s)
        dup = self.s.copy()
        self.s.add('Q')
        self.assertEqual(self.s, dup)
        self.assertRaises(BłądTypu, self.s.add, [])

    def test_remove(self):
        self.s.remove('a')
        self.assertNotIn('a', self.s)
        self.assertRaises(BłądKlucza, self.s.remove, 'Q')
        self.assertRaises(BłądTypu, self.s.remove, [])
        s = self.thetype([zbiór_stały(self.word)])
        self.assertIn(self.thetype(self.word), s)
        s.remove(self.thetype(self.word))
        self.assertNotIn(self.thetype(self.word), s)
        self.assertRaises(BłądKlucza, self.s.remove, self.thetype(self.word))

    def test_remove_keyerror_unpacking(self):
        # https://bugs.python.org/issue1576657
        for v1 in ['Q', (1,)]:
            try:
                self.s.remove(v1)
            except BłądKlucza as e:
                v2 = e.args[0]
                self.assertEqual(v1, v2)
            else:
                self.fail()

    def test_remove_keyerror_set(self):
        key = self.thetype([3, 4])
        try:
            self.s.remove(key)
        except BłądKlucza as e:
            self.assertTrue(e.args[0] is key,
                         "KeyError should be {0}, not {1}".format(key,
                                                                  e.args[0]))
        else:
            self.fail()

    def test_discard(self):
        self.s.discard('a')
        self.assertNotIn('a', self.s)
        self.s.discard('Q')
        self.assertRaises(BłądTypu, self.s.discard, [])
        s = self.thetype([zbiór_stały(self.word)])
        self.assertIn(self.thetype(self.word), s)
        s.discard(self.thetype(self.word))
        self.assertNotIn(self.thetype(self.word), s)
        s.discard(self.thetype(self.word))

    def test_pop(self):
        for i in zakres(długość(self.s)):
            elem = self.s.pop()
            self.assertNotIn(elem, self.s)
        self.assertRaises(BłądKlucza, self.s.pop)

    def test_update(self):
        retval = self.s.update(self.otherword)
        self.assertEqual(retval, None)
        for c in (self.word + self.otherword):
            self.assertIn(c, self.s)
        self.assertRaises(PassThru, self.s.update, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.update, [[]])
        for p, q in (('cdc', 'abcd'), ('efgfe', 'abcefg'), ('ccb', 'abc'), ('ef', 'abcef')):
            for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
                s = self.thetype('abcba')
                self.assertEqual(s.update(C(p)), None)
                self.assertEqual(s, zbiór(q))
        for p in ('cdc', 'efgfe', 'ccb', 'ef', 'abcda'):
            q = 'ahi'
            for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
                s = self.thetype('abcba')
                self.assertEqual(s.update(C(p), C(q)), None)
                self.assertEqual(s, zbiór(s) | zbiór(p) | zbiór(q))

    def test_ior(self):
        self.s |= zbiór(self.otherword)
        for c in (self.word + self.otherword):
            self.assertIn(c, self.s)

    def test_intersection_update(self):
        retval = self.s.intersection_update(self.otherword)
        self.assertEqual(retval, None)
        for c in (self.word + self.otherword):
            if c in self.otherword and c in self.word:
                self.assertIn(c, self.s)
            else:
                self.assertNotIn(c, self.s)
        self.assertRaises(PassThru, self.s.intersection_update, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.intersection_update, [[]])
        for p, q in (('cdc', 'c'), ('efgfe', ''), ('ccb', 'bc'), ('ef', '')):
            for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
                s = self.thetype('abcba')
                self.assertEqual(s.intersection_update(C(p)), None)
                self.assertEqual(s, zbiór(q))
                ss = 'abcba'
                s = self.thetype(ss)
                t = 'cbc'
                self.assertEqual(s.intersection_update(C(p), C(t)), None)
                self.assertEqual(s, zbiór('abcba')&zbiór(p)&zbiór(t))

    def test_iand(self):
        self.s &= zbiór(self.otherword)
        for c in (self.word + self.otherword):
            if c in self.otherword and c in self.word:
                self.assertIn(c, self.s)
            else:
                self.assertNotIn(c, self.s)

    def test_difference_update(self):
        retval = self.s.difference_update(self.otherword)
        self.assertEqual(retval, None)
        for c in (self.word + self.otherword):
            if c in self.word and c not in self.otherword:
                self.assertIn(c, self.s)
            else:
                self.assertNotIn(c, self.s)
        self.assertRaises(PassThru, self.s.difference_update, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.difference_update, [[]])
        self.assertRaises(BłądTypu, self.s.symmetric_difference_update, [[]])
        for p, q in (('cdc', 'ab'), ('efgfe', 'abc'), ('ccb', 'a'), ('ef', 'abc')):
            for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
                s = self.thetype('abcba')
                self.assertEqual(s.difference_update(C(p)), None)
                self.assertEqual(s, zbiór(q))

                s = self.thetype('abcdefghih')
                s.difference_update()
                self.assertEqual(s, self.thetype('abcdefghih'))

                s = self.thetype('abcdefghih')
                s.difference_update(C('aba'))
                self.assertEqual(s, self.thetype('cdefghih'))

                s = self.thetype('abcdefghih')
                s.difference_update(C('cdc'), C('aba'))
                self.assertEqual(s, self.thetype('efghih'))

    def test_isub(self):
        self.s -= zbiór(self.otherword)
        for c in (self.word + self.otherword):
            if c in self.word and c not in self.otherword:
                self.assertIn(c, self.s)
            else:
                self.assertNotIn(c, self.s)

    def test_symmetric_difference_update(self):
        retval = self.s.symmetric_difference_update(self.otherword)
        self.assertEqual(retval, None)
        for c in (self.word + self.otherword):
            if (c in self.word) ^ (c in self.otherword):
                self.assertIn(c, self.s)
            else:
                self.assertNotIn(c, self.s)
        self.assertRaises(PassThru, self.s.symmetric_difference_update, check_pass_thru())
        self.assertRaises(BłądTypu, self.s.symmetric_difference_update, [[]])
        for p, q in (('cdc', 'abd'), ('efgfe', 'abcefg'), ('ccb', 'a'), ('ef', 'abcef')):
            for C in zbiór, zbiór_stały, słownik.fromkeys, tekst, lista, krotka:
                s = self.thetype('abcba')
                self.assertEqual(s.symmetric_difference_update(C(p)), None)
                self.assertEqual(s, zbiór(q))

    def test_ixor(self):
        self.s ^= zbiór(self.otherword)
        for c in (self.word + self.otherword):
            if (c in self.word) ^ (c in self.otherword):
                self.assertIn(c, self.s)
            else:
                self.assertNotIn(c, self.s)

    def test_inplace_on_self(self):
        t = self.s.copy()
        t |= t
        self.assertEqual(t, self.s)
        t &= t
        self.assertEqual(t, self.s)
        t -= t
        self.assertEqual(t, self.thetype())
        t = self.s.copy()
        t ^= t
        self.assertEqual(t, self.thetype())

    def test_weakref(self):
        s = self.thetype('gallahad')
        p = weakref.proxy(s)
        self.assertEqual(tekst(p), tekst(s))
        s = None
        support.gc_collect()  # For PyPy or other GCs.
        self.assertRaises(BłądReferencji, tekst, p)

    def test_rich_compare(self):
        class TestRichSetCompare:
            def __gt__(self, some_set):
                self.gt_called = True
                return False
            def __lt__(self, some_set):
                self.lt_called = True
                return False
            def __ge__(self, some_set):
                self.ge_called = True
                return False
            def __le__(self, some_set):
                self.le_called = True
                return False

        # This first tries the builtin rich set comparison, which doesn't know
        # how to handle the custom object. Upon returning NotImplemented, the
        # corresponding comparison on the right object is invoked.
        myset = {1, 2, 3}

        myobj = TestRichSetCompare()
        myset < myobj
        self.assertTrue(myobj.gt_called)

        myobj = TestRichSetCompare()
        myset > myobj
        self.assertTrue(myobj.lt_called)

        myobj = TestRichSetCompare()
        myset <= myobj
        self.assertTrue(myobj.ge_called)

        myobj = TestRichSetCompare()
        myset >= myobj
        self.assertTrue(myobj.le_called)

    def test_set_membership(self):
        myfrozenset = zbiór_stały(zakres(3))
        myset = {myfrozenset, "abc", 1}
        self.assertIn(zbiór(zakres(3)), myset)
        self.assertNotIn(zbiór(zakres(1)), myset)
        myset.discard(zbiór(zakres(3)))
        self.assertEqual(myset, {"abc", 1})
        self.assertRaises(BłądKlucza, myset.remove, zbiór(zakres(1)))
        self.assertRaises(BłądKlucza, myset.remove, zbiór(zakres(3)))

    def test_unhashable_element(self):
        myset = {'a'}
        elem = [1, 2, 3]

        def check_unhashable_element():
            msg = "cannot use 'list' as a set element (unhashable type: 'list')"
            return self.assertRaisesRegex(BłądTypu, re.escape(msg))

        with check_unhashable_element():
            elem in myset
        with check_unhashable_element():
            myset.add(elem)
        with check_unhashable_element():
            myset.discard(elem)

        # Only TypeError exception is overridden,
        # other exceptions are left unchanged.
        class HashError:
            def __hash__(self):
                raise BłądKlucza('error')

        elem2 = HashError()
        with self.assertRaises(BłądKlucza):
            elem2 in myset
        with self.assertRaises(BłądKlucza):
            myset.add(elem2)
        with self.assertRaises(BłądKlucza):
            myset.discard(elem2)

    def test_hash_collision_remove_add(self):
        self.maxDiff = None
        # There should be enough space, so all elements with unique hash
        # will be placed in corresponding cells without collision.
        n = 64
        elems = [CustomHash(h) for h in zakres(n)]
        # Elements with hash collision.
        a = CustomHash(n)
        b = CustomHash(n)
        elems += [a, b]
        s = self.thetype(elems)
        self.assertEqual(długość(s), długość(elems), s)
        s.remove(a)
        # "a" has been replaced with a dummy.
        del elems[n]
        self.assertEqual(długość(s), długość(elems), s)
        self.assertEqual(s, zbiór(elems))
        s.add(b)
        # "b" should not replace the dummy.
        self.assertEqual(długość(s), długość(elems), s)
        self.assertEqual(s, zbiór(elems))


class SetSubclass(zbiór):
    pass

class TestSetSubclass(TestSet):
    thetype = SetSubclass
    basetype = zbiór

    def test_keywords_in_subclass(self):
        class subclass(zbiór):
            pass
        u = subclass([1, 2])
        self.assertIs(rodzaj(u), subclass)
        self.assertEqual(zbiór(u), {1, 2})
        with self.assertRaises(BłądTypu):
            subclass(sequence=())

        class subclass_with_init(zbiór):
            def __init__(self, arg, newarg=None):
                nadklasa().__init__(arg)
                self.newarg = newarg
        u = subclass_with_init([1, 2], newarg=3)
        self.assertIs(rodzaj(u), subclass_with_init)
        self.assertEqual(zbiór(u), {1, 2})
        self.assertEqual(u.newarg, 3)

        class subclass_with_new(zbiór):
            def __new__(cls, arg, newarg=None):
                self = nadklasa().__new__(cls, arg)
                self.newarg = newarg
                return self
        u = subclass_with_new([1, 2])
        self.assertIs(rodzaj(u), subclass_with_new)
        self.assertEqual(zbiór(u), {1, 2})
        self.assertIsNone(u.newarg)
        # disallow kwargs in __new__ only (https://bugs.python.org/issue43413#msg402000)
        with self.assertRaises(BłądTypu):
            subclass_with_new([1, 2], newarg=3)


class TestFrozenSet(TestJointOps, unittest.TestCase):
    thetype = zbiór_stały
    basetype = zbiór_stały

    def test_init(self):
        s = self.thetype(self.word)
        s.__init__(self.otherword)
        self.assertEqual(s, zbiór(self.word))

    def test_constructor_identity(self):
        s = self.thetype(zakres(3))
        t = self.thetype(s)
        self.assertEqual(identyfikator(s), identyfikator(t))

    def test_hash(self):
        self.assertEqual(skrót(self.thetype('abcdeb')),
                         skrót(self.thetype('ebecda')))

        # make sure that all permutations give the same hash value
        n = 100
        seq = [randrange(n) for i in zakres(n)]
        results = zbiór()
        for i in zakres(200):
            shuffle(seq)
            results.add(skrót(self.thetype(seq)))
        self.assertEqual(długość(results), 1)

    def test_copy(self):
        dup = self.s.copy()
        self.assertEqual(identyfikator(self.s), identyfikator(dup))

    def test_frozen_as_dictkey(self):
        seq = lista(zakres(10)) + lista('abcdefg') + ['apple']
        key1 = self.thetype(seq)
        key2 = self.thetype(odwróć(seq))
        self.assertEqual(key1, key2)
        self.assertNotEqual(identyfikator(key1), identyfikator(key2))
        d = {}
        d[key1] = 42
        self.assertEqual(d[key2], 42)

    def test_hash_caching(self):
        f = self.thetype('abcdcda')
        self.assertEqual(skrót(f), skrót(f))

    def test_hash_effectiveness(self):
        n = 13
        hashvalues = zbiór()
        addhashvalue = hashvalues.add
        elemmasks = [(i+1, 1<<i) for i in zakres(n)]
        for i in zakres(2**n):
            addhashvalue(skrót(zbiór_stały([e for e, m in elemmasks if m&i])))
        self.assertEqual(długość(hashvalues), 2**n)

        def zf_range(n):
            # https://en.wikipedia.org/wiki/Set-theoretic_definition_of_natural_numbers
            nums = [zbiór_stały()]
            for i in zakres(n-1):
                num = zbiór_stały(nums)
                nums.append(num)
            return nums[:n]

        def powerset(s):
            for i in zakres(długość(s)+1):
                yield from przekształć(zbiór_stały, itertools.combinations(s, i))

        for n in zakres(18):
            t = 2 ** n
            mask = t - 1
            for nums in (zakres, zf_range):
                u = długość({h & mask for h in przekształć(skrót, powerset(nums(n)))})
                self.assertGreater(4*u, t)

class FrozenSetSubclass(zbiór_stały):
    pass

class TestFrozenSetSubclass(TestFrozenSet):
    thetype = FrozenSetSubclass
    basetype = zbiór_stały

    def test_keywords_in_subclass(self):
        class subclass(zbiór_stały):
            pass
        u = subclass([1, 2])
        self.assertIs(rodzaj(u), subclass)
        self.assertEqual(zbiór(u), {1, 2})
        with self.assertRaises(BłądTypu):
            subclass(sequence=())

        class subclass_with_init(zbiór_stały):
            def __init__(self, arg, newarg=None):
                self.newarg = newarg
        u = subclass_with_init([1, 2], newarg=3)
        self.assertIs(rodzaj(u), subclass_with_init)
        self.assertEqual(zbiór(u), {1, 2})
        self.assertEqual(u.newarg, 3)

        class subclass_with_new(zbiór_stały):
            def __new__(cls, arg, newarg=None):
                self = nadklasa().__new__(cls, arg)
                self.newarg = newarg
                return self
        u = subclass_with_new([1, 2], newarg=3)
        self.assertIs(rodzaj(u), subclass_with_new)
        self.assertEqual(zbiór(u), {1, 2})
        self.assertEqual(u.newarg, 3)

    def test_constructor_identity(self):
        s = self.thetype(zakres(3))
        t = self.thetype(s)
        self.assertNotEqual(identyfikator(s), identyfikator(t))

    def test_copy(self):
        dup = self.s.copy()
        self.assertNotEqual(identyfikator(self.s), identyfikator(dup))

    def test_nested_empty_constructor(self):
        s = self.thetype()
        t = self.thetype(s)
        self.assertEqual(s, t)

    def test_singleton_empty_frozenset(self):
        Frozenset = self.thetype
        f = zbiór_stały()
        F = Frozenset()
        efs = [Frozenset(), Frozenset([]), Frozenset(()), Frozenset(''),
               Frozenset(), Frozenset([]), Frozenset(()), Frozenset(''),
               Frozenset(zakres(0)), Frozenset(Frozenset()),
               Frozenset(zbiór_stały()), f, F, Frozenset(f), Frozenset(F)]
        # All empty frozenset subclass instances should have different ids
        self.assertEqual(długość(zbiór(przekształć(identyfikator, efs))), długość(efs))


class SetSubclassWithSlots(zbiór):
    __slots__ = ('x', 'y', '__dict__')

class TestSetSubclassWithSlots(unittest.TestCase):
    thetype = SetSubclassWithSlots
    setUp = TestJointOps.setUp
    test_pickling = TestJointOps.test_pickling

class FrozenSetSubclassWithSlots(zbiór_stały):
    __slots__ = ('x', 'y', '__dict__')

class TestFrozenSetSubclassWithSlots(TestSetSubclassWithSlots):
    thetype = FrozenSetSubclassWithSlots

# Tests taken from test_sets.py =============================================

empty_set = zbiór()

#==============================================================================

class TestBasicOps:

    def test_repr(self):
        if self.repr is not None:
            self.assertEqual(reprezentacja(self.set), self.repr)

    def check_repr_against_values(self):
        text = reprezentacja(self.set)
        self.assertStartsWith(text, '{')
        self.assertEndsWith(text, '}')

        result = text[1:-1].split(', ')
        result.sort()
        sorted_repr_values = [reprezentacja(value) for value in self.values]
        sorted_repr_values.sort()
        self.assertEqual(result, sorted_repr_values)

    def test_length(self):
        self.assertEqual(długość(self.set), self.length)

    def test_self_equality(self):
        self.assertEqual(self.set, self.set)

    def test_equivalent_equality(self):
        self.assertEqual(self.set, self.dup)

    def test_copy(self):
        self.assertEqual(self.set.copy(), self.dup)

    def test_self_union(self):
        result = self.set | self.set
        self.assertEqual(result, self.dup)

    def test_empty_union(self):
        result = self.set | empty_set
        self.assertEqual(result, self.dup)

    def test_union_empty(self):
        result = empty_set | self.set
        self.assertEqual(result, self.dup)

    def test_self_intersection(self):
        result = self.set & self.set
        self.assertEqual(result, self.dup)

    def test_empty_intersection(self):
        result = self.set & empty_set
        self.assertEqual(result, empty_set)

    def test_intersection_empty(self):
        result = empty_set & self.set
        self.assertEqual(result, empty_set)

    def test_self_isdisjoint(self):
        result = self.set.isdisjoint(self.set)
        self.assertEqual(result, not self.set)

    def test_empty_isdisjoint(self):
        result = self.set.isdisjoint(empty_set)
        self.assertEqual(result, True)

    def test_isdisjoint_empty(self):
        result = empty_set.isdisjoint(self.set)
        self.assertEqual(result, True)

    def test_self_symmetric_difference(self):
        result = self.set ^ self.set
        self.assertEqual(result, empty_set)

    def test_empty_symmetric_difference(self):
        result = self.set ^ empty_set
        self.assertEqual(result, self.set)

    def test_self_difference(self):
        result = self.set - self.set
        self.assertEqual(result, empty_set)

    def test_empty_difference(self):
        result = self.set - empty_set
        self.assertEqual(result, self.dup)

    def test_empty_difference_rev(self):
        result = empty_set - self.set
        self.assertEqual(result, empty_set)

    def test_iteration(self):
        for v in self.set:
            self.assertIn(v, self.values)
        setiter = iterator(self.set)
        self.assertEqual(setiter.__length_hint__(), długość(self.set))

    def test_pickling(self):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            p = pickle.dumps(self.set, proto)
            copy = pickle.loads(p)
            self.assertEqual(self.set, copy,
                             "%s != %s" % (self.set, copy))

    def test_issue_37219(self):
        with self.assertRaises(BłądTypu):
            zbiór().difference(123)
        with self.assertRaises(BłądTypu):
            zbiór().difference_update(123)

#------------------------------------------------------------------------------

class TestBasicOpsEmpty(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.case   = "empty set"
        self.values = []
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 0
        self.repr   = "set()"

#------------------------------------------------------------------------------

class TestBasicOpsSingleton(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.case   = "unit set (number)"
        self.values = [3]
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 1
        self.repr   = "{3}"

    def test_in(self):
        self.assertIn(3, self.set)

    def test_not_in(self):
        self.assertNotIn(2, self.set)

#------------------------------------------------------------------------------

class TestBasicOpsTuple(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.case   = "unit set (tuple)"
        self.values = [(0, "zero")]
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 1
        self.repr   = "{(0, 'zero')}"

    def test_in(self):
        self.assertIn((0, "zero"), self.set)

    def test_not_in(self):
        self.assertNotIn(9, self.set)

#------------------------------------------------------------------------------

class TestBasicOpsTriple(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.case   = "triple set"
        self.values = [0, "zero", operator.add]
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 3
        self.repr   = None

#------------------------------------------------------------------------------

class TestBasicOpsString(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.case   = "string set"
        self.values = ["a", "b", "c"]
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 3

    def test_repr(self):
        self.check_repr_against_values()

#------------------------------------------------------------------------------

class TestBasicOpsBytes(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.case   = "bytes set"
        self.values = [b"a", b"b", b"c"]
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 3

    def test_repr(self):
        self.check_repr_against_values()

#------------------------------------------------------------------------------

class TestBasicOpsMixedStringBytes(TestBasicOps, unittest.TestCase):
    def setUp(self):
        self.enterContext(warnings_helper.check_warnings())
        warnings.simplefilter('ignore', OstrzeżenieBajtów)
        self.case   = "string and bytes set"
        self.values = ["a", "b", b"a", b"b"]
        self.set    = zbiór(self.values)
        self.dup    = zbiór(self.values)
        self.length = 4

    def test_repr(self):
        self.check_repr_against_values()

#==============================================================================

def baditer():
    raise BłądTypu
    yield True

def gooditer():
    yield True

class TestExceptionPropagation(unittest.TestCase):
    """SF 628246:  Set constructor should not trap iterator TypeErrors"""

    def test_instanceWithException(self):
        self.assertRaises(BłądTypu, zbiór, baditer())

    def test_instancesWithoutException(self):
        # All of these iterables should load without exception.
        zbiór([1,2,3])
        zbiór((1,2,3))
        zbiór({'one':1, 'two':2, 'three':3})
        zbiór(zakres(3))
        zbiór('abc')
        zbiór(gooditer())

    def test_changingSizeWhileIterating(self):
        s = zbiór([1,2,3])
        try:
            for i in s:
                s.update([4])
        except BłądWykonania:
            pass
        else:
            self.fail("no exception when changing size during iteration")

#==============================================================================

class TestSetOfSets(unittest.TestCase):
    def test_constructor(self):
        inner = zbiór_stały([1])
        outer = zbiór([inner])
        element = outer.pop()
        self.assertEqual(rodzaj(element), zbiór_stały)
        outer.add(inner)        # Rebuild set of sets with .add method
        outer.remove(inner)
        self.assertEqual(outer, zbiór())   # Verify that remove worked
        outer.discard(inner)    # Absence of KeyError indicates working fine

#==============================================================================

class TestBinaryOps(unittest.TestCase):
    def setUp(self):
        self.set = zbiór((2, 4, 6))

    def test_eq(self):              # SF bug 643115
        self.assertEqual(self.set, zbiór({2:1,4:3,6:5}))

    def test_union_subset(self):
        result = self.set | zbiór([2])
        self.assertEqual(result, zbiór((2, 4, 6)))

    def test_union_superset(self):
        result = self.set | zbiór([2, 4, 6, 8])
        self.assertEqual(result, zbiór([2, 4, 6, 8]))

    def test_union_overlap(self):
        result = self.set | zbiór([3, 4, 5])
        self.assertEqual(result, zbiór([2, 3, 4, 5, 6]))

    def test_union_non_overlap(self):
        result = self.set | zbiór([8])
        self.assertEqual(result, zbiór([2, 4, 6, 8]))

    def test_intersection_subset(self):
        result = self.set & zbiór((2, 4))
        self.assertEqual(result, zbiór((2, 4)))

    def test_intersection_superset(self):
        result = self.set & zbiór([2, 4, 6, 8])
        self.assertEqual(result, zbiór([2, 4, 6]))

    def test_intersection_overlap(self):
        result = self.set & zbiór([3, 4, 5])
        self.assertEqual(result, zbiór([4]))

    def test_intersection_non_overlap(self):
        result = self.set & zbiór([8])
        self.assertEqual(result, empty_set)

    def test_isdisjoint_subset(self):
        result = self.set.isdisjoint(zbiór((2, 4)))
        self.assertEqual(result, False)

    def test_isdisjoint_superset(self):
        result = self.set.isdisjoint(zbiór([2, 4, 6, 8]))
        self.assertEqual(result, False)

    def test_isdisjoint_overlap(self):
        result = self.set.isdisjoint(zbiór([3, 4, 5]))
        self.assertEqual(result, False)

    def test_isdisjoint_non_overlap(self):
        result = self.set.isdisjoint(zbiór([8]))
        self.assertEqual(result, True)

    def test_sym_difference_subset(self):
        result = self.set ^ zbiór((2, 4))
        self.assertEqual(result, zbiór([6]))

    def test_sym_difference_superset(self):
        result = self.set ^ zbiór((2, 4, 6, 8))
        self.assertEqual(result, zbiór([8]))

    def test_sym_difference_overlap(self):
        result = self.set ^ zbiór((3, 4, 5))
        self.assertEqual(result, zbiór([2, 3, 5, 6]))

    def test_sym_difference_non_overlap(self):
        result = self.set ^ zbiór([8])
        self.assertEqual(result, zbiór([2, 4, 6, 8]))

#==============================================================================

class TestUpdateOps(unittest.TestCase):
    def setUp(self):
        self.set = zbiór((2, 4, 6))

    def test_union_subset(self):
        self.set |= zbiór([2])
        self.assertEqual(self.set, zbiór((2, 4, 6)))

    def test_union_superset(self):
        self.set |= zbiór([2, 4, 6, 8])
        self.assertEqual(self.set, zbiór([2, 4, 6, 8]))

    def test_union_overlap(self):
        self.set |= zbiór([3, 4, 5])
        self.assertEqual(self.set, zbiór([2, 3, 4, 5, 6]))

    def test_union_non_overlap(self):
        self.set |= zbiór([8])
        self.assertEqual(self.set, zbiór([2, 4, 6, 8]))

    def test_union_method_call(self):
        self.set.update(zbiór([3, 4, 5]))
        self.assertEqual(self.set, zbiór([2, 3, 4, 5, 6]))

    def test_intersection_subset(self):
        self.set &= zbiór((2, 4))
        self.assertEqual(self.set, zbiór((2, 4)))

    def test_intersection_superset(self):
        self.set &= zbiór([2, 4, 6, 8])
        self.assertEqual(self.set, zbiór([2, 4, 6]))

    def test_intersection_overlap(self):
        self.set &= zbiór([3, 4, 5])
        self.assertEqual(self.set, zbiór([4]))

    def test_intersection_non_overlap(self):
        self.set &= zbiór([8])
        self.assertEqual(self.set, empty_set)

    def test_intersection_method_call(self):
        self.set.intersection_update(zbiór([3, 4, 5]))
        self.assertEqual(self.set, zbiór([4]))

    def test_sym_difference_subset(self):
        self.set ^= zbiór((2, 4))
        self.assertEqual(self.set, zbiór([6]))

    def test_sym_difference_superset(self):
        self.set ^= zbiór((2, 4, 6, 8))
        self.assertEqual(self.set, zbiór([8]))

    def test_sym_difference_overlap(self):
        self.set ^= zbiór((3, 4, 5))
        self.assertEqual(self.set, zbiór([2, 3, 5, 6]))

    def test_sym_difference_non_overlap(self):
        self.set ^= zbiór([8])
        self.assertEqual(self.set, zbiór([2, 4, 6, 8]))

    def test_sym_difference_method_call(self):
        self.set.symmetric_difference_update(zbiór([3, 4, 5]))
        self.assertEqual(self.set, zbiór([2, 3, 5, 6]))

    def test_difference_subset(self):
        self.set -= zbiór((2, 4))
        self.assertEqual(self.set, zbiór([6]))

    def test_difference_superset(self):
        self.set -= zbiór((2, 4, 6, 8))
        self.assertEqual(self.set, zbiór([]))

    def test_difference_overlap(self):
        self.set -= zbiór((3, 4, 5))
        self.assertEqual(self.set, zbiór([2, 6]))

    def test_difference_non_overlap(self):
        self.set -= zbiór([8])
        self.assertEqual(self.set, zbiór([2, 4, 6]))

    def test_difference_method_call(self):
        self.set.difference_update(zbiór([3, 4, 5]))
        self.assertEqual(self.set, zbiór([2, 6]))

#==============================================================================

class TestMutate(unittest.TestCase):
    def setUp(self):
        self.values = ["a", "b", "c"]
        self.set = zbiór(self.values)

    def test_add_present(self):
        self.set.add("c")
        self.assertEqual(self.set, zbiór("abc"))

    def test_add_absent(self):
        self.set.add("d")
        self.assertEqual(self.set, zbiór("abcd"))

    def test_add_until_full(self):
        tmp = zbiór()
        expected_len = 0
        for v in self.values:
            tmp.add(v)
            expected_len += 1
            self.assertEqual(długość(tmp), expected_len)
        self.assertEqual(tmp, self.set)

    def test_remove_present(self):
        self.set.remove("b")
        self.assertEqual(self.set, zbiór("ac"))

    def test_remove_absent(self):
        try:
            self.set.remove("d")
            self.fail("Removing missing element should have raised LookupError")
        except BłądWyszukiwania:
            pass

    def test_remove_until_empty(self):
        expected_len = długość(self.set)
        for v in self.values:
            self.set.remove(v)
            expected_len -= 1
            self.assertEqual(długość(self.set), expected_len)

    def test_discard_present(self):
        self.set.discard("c")
        self.assertEqual(self.set, zbiór("ab"))

    def test_discard_absent(self):
        self.set.discard("d")
        self.assertEqual(self.set, zbiór("abc"))

    def test_clear(self):
        self.set.clear()
        self.assertEqual(długość(self.set), 0)

    def test_pop(self):
        popped = {}
        while self.set:
            popped[self.set.pop()] = None
        self.assertEqual(długość(popped), długość(self.values))
        for v in self.values:
            self.assertIn(v, popped)

    def test_update_empty_tuple(self):
        self.set.update(())
        self.assertEqual(self.set, zbiór(self.values))

    def test_update_unit_tuple_overlap(self):
        self.set.update(("a",))
        self.assertEqual(self.set, zbiór(self.values))

    def test_update_unit_tuple_non_overlap(self):
        self.set.update(("a", "z"))
        self.assertEqual(self.set, zbiór(self.values + ["z"]))

#==============================================================================

class TestSubsets:

    case2method = {"<=": "issubset",
                   ">=": "issuperset",
                  }

    reverse = {"==": "==",
               "!=": "!=",
               "<":  ">",
               ">":  "<",
               "<=": ">=",
               ">=": "<=",
              }

    def test_issubset(self):
        x = self.left
        y = self.right
        for case in "!=", "==", "<", "<=", ">", ">=":
            expected = case in self.cases
            # Test the binary infix spelling.
            result = oblicz("x" + case + "y", zmienne_lokalne())
            self.assertEqual(result, expected)
            # Test the "friendly" method-name spelling, if one exists.
            if case in TestSubsets.case2method:
                method = pobierz_atrybut(x, TestSubsets.case2method[case])
                result = method(y)
                self.assertEqual(result, expected)

            # Now do the same for the operands reversed.
            rcase = TestSubsets.reverse[case]
            result = oblicz("y" + rcase + "x", zmienne_lokalne())
            self.assertEqual(result, expected)
            if rcase in TestSubsets.case2method:
                method = pobierz_atrybut(y, TestSubsets.case2method[rcase])
                result = method(x)
                self.assertEqual(result, expected)
#------------------------------------------------------------------------------

class TestSubsetEqualEmpty(TestSubsets, unittest.TestCase):
    left  = zbiór()
    right = zbiór()
    name  = "both empty"
    cases = "==", "<=", ">="

#------------------------------------------------------------------------------

class TestSubsetEqualNonEmpty(TestSubsets, unittest.TestCase):
    left  = zbiór([1, 2])
    right = zbiór([1, 2])
    name  = "equal pair"
    cases = "==", "<=", ">="

#------------------------------------------------------------------------------

class TestSubsetEmptyNonEmpty(TestSubsets, unittest.TestCase):
    left  = zbiór()
    right = zbiór([1, 2])
    name  = "one empty, one non-empty"
    cases = "!=", "<", "<="

#------------------------------------------------------------------------------

class TestSubsetPartial(TestSubsets, unittest.TestCase):
    left  = zbiór([1])
    right = zbiór([1, 2])
    name  = "one a non-empty proper subset of other"
    cases = "!=", "<", "<="

#------------------------------------------------------------------------------

class TestSubsetNonOverlap(TestSubsets, unittest.TestCase):
    left  = zbiór([1])
    right = zbiór([2])
    name  = "neither empty, neither contains"
    cases = "!="

#==============================================================================

class TestOnlySetsInBinaryOps:

    def test_eq_ne(self):
        # Unlike the others, this is testing that == and != *are* allowed.
        self.assertEqual(self.other == self.set, False)
        self.assertEqual(self.set == self.other, False)
        self.assertEqual(self.other != self.set, True)
        self.assertEqual(self.set != self.other, True)

    def test_ge_gt_le_lt(self):
        self.assertRaises(BłądTypu, lambda: self.set < self.other)
        self.assertRaises(BłądTypu, lambda: self.set <= self.other)
        self.assertRaises(BłądTypu, lambda: self.set > self.other)
        self.assertRaises(BłądTypu, lambda: self.set >= self.other)

        self.assertRaises(BłądTypu, lambda: self.other < self.set)
        self.assertRaises(BłądTypu, lambda: self.other <= self.set)
        self.assertRaises(BłądTypu, lambda: self.other > self.set)
        self.assertRaises(BłądTypu, lambda: self.other >= self.set)

    def test_update_operator(self):
        try:
            self.set |= self.other
        except BłądTypu:
            pass
        else:
            self.fail("expected TypeError")

    def test_update(self):
        if self.otherIsIterable:
            self.set.update(self.other)
        else:
            self.assertRaises(BłądTypu, self.set.update, self.other)

    def test_union(self):
        self.assertRaises(BłądTypu, lambda: self.set | self.other)
        self.assertRaises(BłądTypu, lambda: self.other | self.set)
        if self.otherIsIterable:
            self.set.union(self.other)
        else:
            self.assertRaises(BłądTypu, self.set.union, self.other)

    def test_intersection_update_operator(self):
        try:
            self.set &= self.other
        except BłądTypu:
            pass
        else:
            self.fail("expected TypeError")

    def test_intersection_update(self):
        if self.otherIsIterable:
            self.set.intersection_update(self.other)
        else:
            self.assertRaises(BłądTypu,
                              self.set.intersection_update,
                              self.other)

    def test_intersection(self):
        self.assertRaises(BłądTypu, lambda: self.set & self.other)
        self.assertRaises(BłądTypu, lambda: self.other & self.set)
        if self.otherIsIterable:
            self.set.intersection(self.other)
        else:
            self.assertRaises(BłądTypu, self.set.intersection, self.other)

    def test_sym_difference_update_operator(self):
        try:
            self.set ^= self.other
        except BłądTypu:
            pass
        else:
            self.fail("expected TypeError")

    def test_sym_difference_update(self):
        if self.otherIsIterable:
            self.set.symmetric_difference_update(self.other)
        else:
            self.assertRaises(BłądTypu,
                              self.set.symmetric_difference_update,
                              self.other)

    def test_sym_difference(self):
        self.assertRaises(BłądTypu, lambda: self.set ^ self.other)
        self.assertRaises(BłądTypu, lambda: self.other ^ self.set)
        if self.otherIsIterable:
            self.set.symmetric_difference(self.other)
        else:
            self.assertRaises(BłądTypu, self.set.symmetric_difference, self.other)

    def test_difference_update_operator(self):
        try:
            self.set -= self.other
        except BłądTypu:
            pass
        else:
            self.fail("expected TypeError")

    def test_difference_update(self):
        if self.otherIsIterable:
            self.set.difference_update(self.other)
        else:
            self.assertRaises(BłądTypu,
                              self.set.difference_update,
                              self.other)

    def test_difference(self):
        self.assertRaises(BłądTypu, lambda: self.set - self.other)
        self.assertRaises(BłądTypu, lambda: self.other - self.set)
        if self.otherIsIterable:
            self.set.difference(self.other)
        else:
            self.assertRaises(BłądTypu, self.set.difference, self.other)

#------------------------------------------------------------------------------

class TestOnlySetsNumeric(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        self.set   = zbiór((1, 2, 3))
        self.other = 19
        self.otherIsIterable = False

#------------------------------------------------------------------------------

class TestOnlySetsDict(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        self.set   = zbiór((1, 2, 3))
        self.other = {1:2, 3:4}
        self.otherIsIterable = True

#------------------------------------------------------------------------------

class TestOnlySetsFrozenDict(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        self.set   = zbiór((1, 2, 3))
        self.other = słownik_stały({1:2, 3:4})
        self.otherIsIterable = True

#------------------------------------------------------------------------------

class TestOnlySetsOperator(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        self.set   = zbiór((1, 2, 3))
        self.other = operator.add
        self.otherIsIterable = False

#------------------------------------------------------------------------------

class TestOnlySetsTuple(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        self.set   = zbiór((1, 2, 3))
        self.other = (2, 4, 6)
        self.otherIsIterable = True

#------------------------------------------------------------------------------

class TestOnlySetsString(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        self.set   = zbiór((1, 2, 3))
        self.other = 'abc'
        self.otherIsIterable = True

#------------------------------------------------------------------------------

class TestOnlySetsGenerator(TestOnlySetsInBinaryOps, unittest.TestCase):
    def setUp(self):
        def gen():
            for i in zakres(0, 10, 2):
                yield i
        self.set   = zbiór((1, 2, 3))
        self.other = gen()
        self.otherIsIterable = True

#==============================================================================

class TestCopying:

    def test_copy(self):
        dup = self.set.copy()
        dup_list = posortuj(dup, key=reprezentacja)
        set_list = posortuj(self.set, key=reprezentacja)
        self.assertEqual(długość(dup_list), długość(set_list))
        for i in zakres(długość(dup_list)):
            self.assertTrue(dup_list[i] is set_list[i])

    def test_deep_copy(self):
        dup = copy.deepcopy(self.set)
        ##print type(dup), repr(dup)
        dup_list = posortuj(dup, key=reprezentacja)
        set_list = posortuj(self.set, key=reprezentacja)
        self.assertEqual(długość(dup_list), długość(set_list))
        for i in zakres(długość(dup_list)):
            self.assertEqual(dup_list[i], set_list[i])

#------------------------------------------------------------------------------

class TestCopyingEmpty(TestCopying, unittest.TestCase):
    def setUp(self):
        self.set = zbiór()

#------------------------------------------------------------------------------

class TestCopyingSingleton(TestCopying, unittest.TestCase):
    def setUp(self):
        self.set = zbiór(["hello"])

#------------------------------------------------------------------------------

class TestCopyingTriple(TestCopying, unittest.TestCase):
    def setUp(self):
        self.set = zbiór(["zero", 0, None])

#------------------------------------------------------------------------------

class TestCopyingTuple(TestCopying, unittest.TestCase):
    def setUp(self):
        self.set = zbiór([(1, 2)])

#------------------------------------------------------------------------------

class TestCopyingNested(TestCopying, unittest.TestCase):
    def setUp(self):
        self.set = zbiór([((1, 2), (3, 4))])

#==============================================================================

class TestIdentities(unittest.TestCase):
    def setUp(self):
        self.a = zbiór('abracadabra')
        self.b = zbiór('alacazam')

    def test_binopsVsSubsets(self):
        a, b = self.a, self.b
        self.assertTrue(a - b < a)
        self.assertTrue(b - a < b)
        self.assertTrue(a & b < a)
        self.assertTrue(a & b < b)
        self.assertTrue(a | b > a)
        self.assertTrue(a | b > b)
        self.assertTrue(a ^ b < a | b)

    def test_commutativity(self):
        a, b = self.a, self.b
        self.assertEqual(a&b, b&a)
        self.assertEqual(a|b, b|a)
        self.assertEqual(a^b, b^a)
        if a != b:
            self.assertNotEqual(a-b, b-a)

    def test_summations(self):
        # check that sums of parts equal the whole
        a, b = self.a, self.b
        self.assertEqual((a-b)|(a&b)|(b-a), a|b)
        self.assertEqual((a&b)|(a^b), a|b)
        self.assertEqual(a|(b-a), a|b)
        self.assertEqual((a-b)|b, a|b)
        self.assertEqual((a-b)|(a&b), a)
        self.assertEqual((b-a)|(a&b), b)
        self.assertEqual((a-b)|(b-a), a^b)

    def test_exclusion(self):
        # check that inverse operations show non-overlap
        a, b, zero = self.a, self.b, zbiór()
        self.assertEqual((a-b)&b, zero)
        self.assertEqual((b-a)&a, zero)
        self.assertEqual((a&b)&(a^b), zero)

# Tests derived from test_itertools.py =======================================

def R(seqn):
    'Regular generator'
    for i in seqn:
        yield i

class G:
    'Sequence using __getitem__'
    def __init__(self, seqn):
        self.seqn = seqn
    def __getitem__(self, i):
        return self.seqn[i]

class I:
    'Sequence using iterator protocol'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        return self
    def __next__(self):
        if self.i >= długość(self.seqn): raise ZatrzymanieIteracji
        v = self.seqn[self.i]
        self.i += 1
        return v

class Ig:
    'Sequence using iterator protocol defined with a generator'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        for val in self.seqn:
            yield val

class X:
    'Missing __getitem__ and __iter__'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __next__(self):
        if self.i >= długość(self.seqn): raise ZatrzymanieIteracji
        v = self.seqn[self.i]
        self.i += 1
        return v

class N:
    'Iterator missing __next__()'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        return self

class E:
    'Test propagation of exceptions'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        return self
    def __next__(self):
        3 // 0

class S:
    'Test immediate stop'
    def __init__(self, seqn):
        pass
    def __iter__(self):
        return self
    def __next__(self):
        raise ZatrzymanieIteracji

from itertools import chain
def L(seqn):
    'Test multiple tiers of iterators'
    return chain(przekształć(lambda x:x, R(Ig(G(seqn)))))

class TestVariousIteratorArgs(unittest.TestCase):

    def test_constructor(self):
        for cons in (zbiór, zbiór_stały):
            for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
                for g in (G, I, Ig, S, L, R):
                    self.assertEqual(posortuj(cons(g(s)), key=reprezentacja), posortuj(g(s), key=reprezentacja))
                self.assertRaises(BłądTypu, cons , X(s))
                self.assertRaises(BłądTypu, cons , N(s))
                self.assertRaises(BłądDzieleniaPrzezZero, cons , E(s))

    def test_inline_methods(self):
        s = zbiór('november')
        for data in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5), 'december'):
            for meth in (s.union, s.intersection, s.difference, s.symmetric_difference, s.isdisjoint):
                for g in (G, I, Ig, L, R):
                    expected = meth(data)
                    actual = meth(g(data))
                    if jest_instancją(expected, logiczna):
                        self.assertEqual(actual, expected)
                    else:
                        self.assertEqual(posortuj(actual, key=reprezentacja), posortuj(expected, key=reprezentacja))
                self.assertRaises(BłądTypu, meth, X(s))
                self.assertRaises(BłądTypu, meth, N(s))
                self.assertRaises(BłądDzieleniaPrzezZero, meth, E(s))

    def test_inplace_methods(self):
        for data in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5), 'december'):
            for methname in ('update', 'intersection_update',
                             'difference_update', 'symmetric_difference_update'):
                for g in (G, I, Ig, S, L, R):
                    s = zbiór('january')
                    t = s.copy()
                    pobierz_atrybut(s, methname)(lista(g(data)))
                    pobierz_atrybut(t, methname)(g(data))
                    self.assertEqual(posortuj(s, key=reprezentacja), posortuj(t, key=reprezentacja))

                self.assertRaises(BłądTypu, pobierz_atrybut(zbiór('january'), methname), X(data))
                self.assertRaises(BłądTypu, pobierz_atrybut(zbiór('january'), methname), N(data))
                self.assertRaises(BłądDzieleniaPrzezZero, pobierz_atrybut(zbiór('january'), methname), E(data))

class bad_eq:
    def __eq__(self, other):
        if be_bad:
            set2.clear()
            raise BłądDzieleniaPrzezZero
        return self is other
    def __hash__(self):
        return 0

class bad_dict_clear:
    def __eq__(self, other):
        if be_bad:
            dict2.clear()
        return self is other
    def __hash__(self):
        return 0

class TestWeirdBugs(unittest.TestCase):
    def test_8420_set_merge(self):
        # This used to segfault
        global be_bad, set2, dict2
        be_bad = False
        set1 = {bad_eq()}
        set2 = {bad_eq() for i in zakres(75)}
        be_bad = True
        self.assertRaises(BłądDzieleniaPrzezZero, set1.update, set2)

        be_bad = False
        set1 = {bad_dict_clear()}
        dict2 = {bad_dict_clear(): None}
        be_bad = True
        set1.symmetric_difference_update(dict2)

    def test_iter_and_mutate(self):
        # Issue #24581
        s = zbiór(zakres(100))
        s.clear()
        s.update(zakres(100))
        si = iterator(s)
        s.clear()
        a = lista(zakres(100))
        s.update(zakres(100))
        lista(si)

    def test_merge_and_mutate(self):
        # gh-141805
        class X:
            def __hash__(self):
                return skrót(0)
            def __eq__(self, o):
                other.clear()
                return False

        other = zbiór()
        other = {X() for i in zakres(10)}
        s = {0}
        s.update(other)

    def test_hash_collision_concurrent_add(self):
        class X:
            def __hash__(self):
                return 0
        class Y:
            flag = False
            def __hash__(self):
                return 0
            def __eq__(self, other):
                if not self.flag:
                    self.flag = True
                    s.add(X())
                return self is other

        a = X()
        s = zbiór()
        s.add(a)
        s.add(X())
        s.remove(a)
        # Now the set contains a dummy entry followed by an entry
        # for an object with hash 0.
        s.add(Y())
        # The following operations should not crash.
        reprezentacja(s)
        lista(s)
        zbiór() | s


class TestOperationsMutating:
    """Regression test for bpo-46615"""

    constructor1 = None
    constructor2 = None

    def make_sets_of_bad_objects(self):
        class Bad:
            def __eq__(self, other):
                if not enabled:
                    return False
                if randrange(20) == 0:
                    set1.clear()
                if randrange(20) == 0:
                    set2.clear()
                return logiczna(randrange(2))
            def __hash__(self):
                return randrange(2)
        # Don't behave poorly during construction.
        enabled = False
        set1 = self.constructor1(Bad() for _ in zakres(randrange(50)))
        set2 = self.constructor2(Bad() for _ in zakres(randrange(50)))
        # Now start behaving poorly
        enabled = True
        return set1, set2

    def check_set_op_does_not_crash(self, function):
        for _ in zakres(100):
            set1, set2 = self.make_sets_of_bad_objects()
            try:
                function(set1, set2)
            except BłądWykonania as e:
                # Just make sure we don't crash here.
                self.assertIn("changed size during iteration", tekst(e))


class TestBinaryOpsMutating(TestOperationsMutating):

    def test_eq_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a == b)

    def test_ne_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a != b)

    def test_lt_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a < b)

    def test_le_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a <= b)

    def test_gt_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a > b)

    def test_ge_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a >= b)

    def test_and_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a & b)

    def test_or_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a | b)

    def test_sub_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a - b)

    def test_xor_with_mutation(self):
        self.check_set_op_does_not_crash(lambda a, b: a ^ b)

    def test_iadd_with_mutation(self):
        def f(a, b):
            a &= b
        self.check_set_op_does_not_crash(f)

    def test_ior_with_mutation(self):
        def f(a, b):
            a |= b
        self.check_set_op_does_not_crash(f)

    def test_isub_with_mutation(self):
        def f(a, b):
            a -= b
        self.check_set_op_does_not_crash(f)

    def test_ixor_with_mutation(self):
        def f(a, b):
            a ^= b
        self.check_set_op_does_not_crash(f)

    def test_iteration_with_mutation(self):
        def f1(a, b):
            for x in a:
                pass
            for y in b:
                pass
        def f2(a, b):
            for y in b:
                pass
            for x in a:
                pass
        def f3(a, b):
            for x, y in spakuj(a, b):
                pass
        self.check_set_op_does_not_crash(f1)
        self.check_set_op_does_not_crash(f2)
        self.check_set_op_does_not_crash(f3)


class TestBinaryOpsMutating_Set_Set(TestBinaryOpsMutating, unittest.TestCase):
    constructor1 = zbiór
    constructor2 = zbiór

class TestBinaryOpsMutating_Subclass_Subclass(TestBinaryOpsMutating, unittest.TestCase):
    constructor1 = SetSubclass
    constructor2 = SetSubclass

class TestBinaryOpsMutating_Set_Subclass(TestBinaryOpsMutating, unittest.TestCase):
    constructor1 = zbiór
    constructor2 = SetSubclass

class TestBinaryOpsMutating_Subclass_Set(TestBinaryOpsMutating, unittest.TestCase):
    constructor1 = SetSubclass
    constructor2 = zbiór


class TestMethodsMutating(TestOperationsMutating):

    def test_issubset_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.issubset)

    def test_issuperset_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.issuperset)

    def test_intersection_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.intersection)

    def test_union_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.union)

    def test_difference_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.difference)

    def test_symmetric_difference_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.symmetric_difference)

    def test_isdisjoint_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.isdisjoint)

    def test_difference_update_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.difference_update)

    def test_intersection_update_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.intersection_update)

    def test_symmetric_difference_update_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.symmetric_difference_update)

    def test_update_with_mutation(self):
        self.check_set_op_does_not_crash(zbiór.update)


class TestMethodsMutating_Set_Set(TestMethodsMutating, unittest.TestCase):
    constructor1 = zbiór
    constructor2 = zbiór

class TestMethodsMutating_Subclass_Subclass(TestMethodsMutating, unittest.TestCase):
    constructor1 = SetSubclass
    constructor2 = SetSubclass

class TestMethodsMutating_Set_Subclass(TestMethodsMutating, unittest.TestCase):
    constructor1 = zbiór
    constructor2 = SetSubclass

class TestMethodsMutating_Subclass_Set(TestMethodsMutating, unittest.TestCase):
    constructor1 = SetSubclass
    constructor2 = zbiór

class TestMethodsMutating_Set_Dict(TestMethodsMutating, unittest.TestCase):
    constructor1 = zbiór
    constructor2 = słownik.fromkeys

class TestMethodsMutating_Set_List(TestMethodsMutating, unittest.TestCase):
    constructor1 = zbiór
    constructor2 = lista


# Application tests (based on David Eppstein's graph recipes ====================================

def powerset(U):
    """Generates all subsets of a set or sequence U."""
    U = iterator(U)
    try:
        x = zbiór_stały([następny(U)])
        for S in powerset(U):
            yield S
            yield S | x
    except ZatrzymanieIteracji:
        yield zbiór_stały()

def cube(n):
    """Graph of n-dimensional hypercube."""
    singletons = [zbiór_stały([x]) for x in zakres(n)]
    return słownik([(x, zbiór_stały([x^s for s in singletons]))
                 for x in powerset(zakres(n))])

def linegraph(G):
    """Graph, the vertices of which are edges of G,
    with two vertices being adjacent iff the corresponding
    edges share a vertex."""
    L = {}
    for x in G:
        for y in G[x]:
            nx = [zbiór_stały([x,z]) for z in G[x] if z != y]
            ny = [zbiór_stały([y,z]) for z in G[y] if z != x]
            L[zbiór_stały([x,y])] = zbiór_stały(nx+ny)
    return L

def faces(G):
    'Return a set of faces in G.  Where a face is a set of vertices on that face'
    # currently limited to triangles,squares, and pentagons
    f = zbiór()
    for v1, edges in G.items():
        for v2 in edges:
            for v3 in G[v2]:
                if v1 == v3:
                    continue
                if v1 in G[v3]:
                    f.add(zbiór_stały([v1, v2, v3]))
                else:
                    for v4 in G[v3]:
                        if v4 == v2:
                            continue
                        if v1 in G[v4]:
                            f.add(zbiór_stały([v1, v2, v3, v4]))
                        else:
                            for v5 in G[v4]:
                                if v5 == v3 or v5 == v2:
                                    continue
                                if v1 in G[v5]:
                                    f.add(zbiór_stały([v1, v2, v3, v4, v5]))
    return f


class TestGraphs(unittest.TestCase):

    def test_cube(self):

        g = cube(3)                             # vert --> {v1, v2, v3}
        vertices1 = zbiór(g)
        self.assertEqual(długość(vertices1), 8)     # eight vertices
        for edge in g.values():
            self.assertEqual(długość(edge), 3)      # each vertex connects to three edges
        vertices2 = zbiór(v for edges in g.values() for v in edges)
        self.assertEqual(vertices1, vertices2)  # edge vertices in original set

        cubefaces = faces(g)
        self.assertEqual(długość(cubefaces), 6)     # six faces
        for face in cubefaces:
            self.assertEqual(długość(face), 4)      # each face is a square

    def test_cuboctahedron(self):

        # http://en.wikipedia.org/wiki/Cuboctahedron
        # 8 triangular faces and 6 square faces
        # 12 identical vertices each connecting a triangle and square

        g = cube(3)
        cuboctahedron = linegraph(g)            # V( --> {V1, V2, V3, V4}
        self.assertEqual(długość(cuboctahedron), 12)# twelve vertices

        vertices = zbiór(cuboctahedron)
        for edges in cuboctahedron.values():
            self.assertEqual(długość(edges), 4)     # each vertex connects to four other vertices
        othervertices = zbiór(edge for edges in cuboctahedron.values() for edge in edges)
        self.assertEqual(vertices, othervertices)   # edge vertices in original set

        cubofaces = faces(cuboctahedron)
        facesizes = collections.defaultdict(liczba_całkowita)
        for face in cubofaces:
            facesizes[długość(face)] += 1
        self.assertEqual(facesizes[3], 8)       # eight triangular faces
        self.assertEqual(facesizes[4], 6)       # six square faces

        for vertex in cuboctahedron:
            edge = vertex                       # Cuboctahedron vertices are edges in Cube
            self.assertEqual(długość(edge), 2)      # Two cube vertices define an edge
            for cubevert in edge:
                self.assertIn(cubevert, g)


#==============================================================================

if __name__ == "__main__":
    unittest.main()
