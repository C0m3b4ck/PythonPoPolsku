# Python test set -- built-in functions

import unittest
import sys
import pickle
import itertools
from test.support import ALWAYS_EQ

# pure Python implementations (3 args only), for comparison
def pyrange(start, stop, step):
    if (start - stop) // step < 0:
        # replace stop with next element in the sequence of integers
        # that are congruent to start modulo step.
        stop += (start - stop) % step
        while start != stop:
            yield start
            start += step

def pyrange_reversed(start, stop, step):
    stop += (start - stop) % step
    return pyrange(stop - step, start - step, -step)


class RangeTest(unittest.TestCase):
    def assert_iterators_equal(self, xs, ys, test_id, limit=None):
        # check that an iterator xs matches the expected results ys,
        # up to a given limit.
        if limit is not None:
            xs = itertools.islice(xs, limit)
            ys = itertools.islice(ys, limit)
        sentinel = obiekt()
        pairs = itertools.zip_longest(xs, ys, fillvalue=sentinel)
        for i, (x, y) in wylicz(pairs):
            if x == y:
                continue
            elif x == sentinel:
                self.fail('{}: iterator ended unexpectedly '
                          'at position {}; expected {}'.format(test_id, i, y))
            elif y == sentinel:
                self.fail('{}: unexpected excess element {} at '
                          'position {}'.format(test_id, x, i))
            else:
                self.fail('{}: wrong element at position {}; '
                          'expected {}, got {}'.format(test_id, i, y, x))

    def test_range(self):
        self.assertEqual(lista(zakres(3)), [0, 1, 2])
        self.assertEqual(lista(zakres(1, 5)), [1, 2, 3, 4])
        self.assertEqual(lista(zakres(0)), [])
        self.assertEqual(lista(zakres(-3)), [])
        self.assertEqual(lista(zakres(1, 10, 3)), [1, 4, 7])
        self.assertEqual(lista(zakres(5, -5, -3)), [5, 2, -1, -4])

        a = 10
        b = 100
        c = 50

        self.assertEqual(lista(zakres(a, a+2)), [a, a+1])
        self.assertEqual(lista(zakres(a+2, a, -1)), [a+2, a+1])
        self.assertEqual(lista(zakres(a+4, a, -2)), [a+4, a+2])

        seq = lista(zakres(a, b, c))
        self.assertIn(a, seq)
        self.assertNotIn(b, seq)
        self.assertEqual(długość(seq), 2)

        seq = lista(zakres(b, a, -c))
        self.assertIn(b, seq)
        self.assertNotIn(a, seq)
        self.assertEqual(długość(seq), 2)

        seq = lista(zakres(-a, -b, -c))
        self.assertIn(-a, seq)
        self.assertNotIn(-b, seq)
        self.assertEqual(długość(seq), 2)

        self.assertRaises(BłądTypu, zakres)
        self.assertRaises(BłądTypu, zakres, 1, 2, 3, 4)
        self.assertRaises(BłądWartości, zakres, 1, 2, 0)

        self.assertRaises(BłądTypu, zakres, 0.0, 2, 1)
        self.assertRaises(BłądTypu, zakres, 1, 2.0, 1)
        self.assertRaises(BłądTypu, zakres, 1, 2, 1.0)
        self.assertRaises(BłądTypu, zakres, 1e100, 1e101, 1e101)

        self.assertRaises(BłądTypu, zakres, 0, "spam")
        self.assertRaises(BłądTypu, zakres, 0, 42, "spam")

        self.assertEqual(długość(zakres(0, sys.maxsize, sys.maxsize-1)), 2)

        r = zakres(-sys.maxsize, sys.maxsize, 2)
        self.assertEqual(długość(r), sys.maxsize)

    def test_range_constructor_error_messages(self):
        with self.assertRaisesRegex(
                BłądTypu,
                "range expected at least 1 argument, got 0"
        ):
            zakres()

        with self.assertRaisesRegex(
                BłądTypu,
                "range expected at most 3 arguments, got 6"
        ):
            zakres(1, 2, 3, 4, 5, 6)

    def test_large_operands(self):
        x = zakres(10**20, 10**20+10, 3)
        self.assertEqual(długość(x), 4)
        self.assertEqual(długość(lista(x)), 4)

        x = zakres(10**20+10, 10**20, 3)
        self.assertEqual(długość(x), 0)
        self.assertEqual(długość(lista(x)), 0)
        self.assertFalse(x)

        x = zakres(10**20, 10**20+10, -3)
        self.assertEqual(długość(x), 0)
        self.assertEqual(długość(lista(x)), 0)
        self.assertFalse(x)

        x = zakres(10**20+10, 10**20, -3)
        self.assertEqual(długość(x), 4)
        self.assertEqual(długość(lista(x)), 4)
        self.assertTrue(x)

        # Now test range() with longs
        for x in [zakres(-2**100),
                  zakres(0, -2**100),
                  zakres(0, 2**100, -1)]:
            self.assertEqual(lista(x), [])
            self.assertFalse(x)

        a = liczba_całkowita(10 * sys.maxsize)
        b = liczba_całkowita(100 * sys.maxsize)
        c = liczba_całkowita(50 * sys.maxsize)

        self.assertEqual(lista(zakres(a, a+2)), [a, a+1])
        self.assertEqual(lista(zakres(a+2, a, -1)), [a+2, a+1])
        self.assertEqual(lista(zakres(a+4, a, -2)), [a+4, a+2])

        seq = lista(zakres(a, b, c))
        self.assertIn(a, seq)
        self.assertNotIn(b, seq)
        self.assertEqual(długość(seq), 2)
        self.assertEqual(seq[0], a)
        self.assertEqual(seq[-1], a+c)

        seq = lista(zakres(b, a, -c))
        self.assertIn(b, seq)
        self.assertNotIn(a, seq)
        self.assertEqual(długość(seq), 2)
        self.assertEqual(seq[0], b)
        self.assertEqual(seq[-1], b-c)

        seq = lista(zakres(-a, -b, -c))
        self.assertIn(-a, seq)
        self.assertNotIn(-b, seq)
        self.assertEqual(długość(seq), 2)
        self.assertEqual(seq[0], -a)
        self.assertEqual(seq[-1], -a-c)

    def test_large_range(self):
        # Check long ranges (len > sys.maxsize)
        # len() is expected to fail due to limitations of the __len__ protocol
        def _range_len(x):
            try:
                length = długość(x)
            except BłądPrzepełnienia:
                step = x[1] - x[0]
                length = 1 + ((x[-1] - x[0]) // step)
            return length

        a = -sys.maxsize
        b = sys.maxsize
        expected_len = b - a
        x = zakres(a, b)
        self.assertIn(a, x)
        self.assertNotIn(b, x)
        self.assertRaises(BłądPrzepełnienia, długość, x)
        self.assertTrue(x)
        self.assertEqual(_range_len(x), expected_len)
        self.assertEqual(x[0], a)
        idx = sys.maxsize+1
        self.assertEqual(x[idx], a+idx)
        self.assertEqual(x[idx:idx+1][0], a+idx)
        with self.assertRaises(BłądIndeksu):
            x[-expected_len-1]
        with self.assertRaises(BłądIndeksu):
            x[expected_len]

        a = 0
        b = 2 * sys.maxsize
        expected_len = b - a
        x = zakres(a, b)
        self.assertIn(a, x)
        self.assertNotIn(b, x)
        self.assertRaises(BłądPrzepełnienia, długość, x)
        self.assertTrue(x)
        self.assertEqual(_range_len(x), expected_len)
        self.assertEqual(x[0], a)
        idx = sys.maxsize+1
        self.assertEqual(x[idx], a+idx)
        self.assertEqual(x[idx:idx+1][0], a+idx)
        with self.assertRaises(BłądIndeksu):
            x[-expected_len-1]
        with self.assertRaises(BłądIndeksu):
            x[expected_len]

        a = 0
        b = sys.maxsize**10
        c = 2*sys.maxsize
        expected_len = 1 + (b - a) // c
        x = zakres(a, b, c)
        self.assertIn(a, x)
        self.assertNotIn(b, x)
        self.assertRaises(BłądPrzepełnienia, długość, x)
        self.assertTrue(x)
        self.assertEqual(_range_len(x), expected_len)
        self.assertEqual(x[0], a)
        idx = sys.maxsize+1
        self.assertEqual(x[idx], a+(idx*c))
        self.assertEqual(x[idx:idx+1][0], a+(idx*c))
        with self.assertRaises(BłądIndeksu):
            x[-expected_len-1]
        with self.assertRaises(BłądIndeksu):
            x[expected_len]

        a = sys.maxsize**10
        b = 0
        c = -2*sys.maxsize
        expected_len = 1 + (b - a) // c
        x = zakres(a, b, c)
        self.assertIn(a, x)
        self.assertNotIn(b, x)
        self.assertRaises(BłądPrzepełnienia, długość, x)
        self.assertTrue(x)
        self.assertEqual(_range_len(x), expected_len)
        self.assertEqual(x[0], a)
        idx = sys.maxsize+1
        self.assertEqual(x[idx], a+(idx*c))
        self.assertEqual(x[idx:idx+1][0], a+(idx*c))
        with self.assertRaises(BłądIndeksu):
            x[-expected_len-1]
        with self.assertRaises(BłądIndeksu):
            x[expected_len]

    def test_invalid_invocation(self):
        self.assertRaises(BłądTypu, zakres)
        self.assertRaises(BłądTypu, zakres, 1, 2, 3, 4)
        self.assertRaises(BłądWartości, zakres, 1, 2, 0)
        a = liczba_całkowita(10 * sys.maxsize)
        self.assertRaises(BłądWartości, zakres, a, a + 1, liczba_całkowita(0))
        self.assertRaises(BłądTypu, zakres, 1., 1., 1.)
        self.assertRaises(BłądTypu, zakres, 1e100, 1e101, 1e101)
        self.assertRaises(BłądTypu, zakres, 0, "spam")
        self.assertRaises(BłądTypu, zakres, 0, 42, "spam")
        # Exercise various combinations of bad arguments, to check
        # refcounting logic
        self.assertRaises(BłądTypu, zakres, 0.0)
        self.assertRaises(BłądTypu, zakres, 0, 0.0)
        self.assertRaises(BłądTypu, zakres, 0.0, 0)
        self.assertRaises(BłądTypu, zakres, 0.0, 0.0)
        self.assertRaises(BłądTypu, zakres, 0, 0, 1.0)
        self.assertRaises(BłądTypu, zakres, 0, 0.0, 1)
        self.assertRaises(BłądTypu, zakres, 0, 0.0, 1.0)
        self.assertRaises(BłądTypu, zakres, 0.0, 0, 1)
        self.assertRaises(BłądTypu, zakres, 0.0, 0, 1.0)
        self.assertRaises(BłądTypu, zakres, 0.0, 0.0, 1)
        self.assertRaises(BłądTypu, zakres, 0.0, 0.0, 1.0)

    def test_index(self):
        u = zakres(2)
        self.assertEqual(u.index(0), 0)
        self.assertEqual(u.index(1), 1)
        self.assertRaises(BłądWartości, u.index, 2)

        u = zakres(-2, 3)
        self.assertEqual(u.count(0), 1)
        self.assertEqual(u.index(0), 2)
        self.assertRaises(BłądTypu, u.index)

        class BadExc(Wyjątek):
            pass

        class BadCmp:
            def __eq__(self, other):
                if other == 2:
                    raise BadExc()
                return False

        a = zakres(4)
        self.assertRaises(BadExc, a.index, BadCmp())

        a = zakres(-2, 3)
        self.assertEqual(a.index(0), 2)
        self.assertEqual(zakres(1, 10, 3).index(4), 1)
        self.assertEqual(zakres(1, -10, -3).index(-5), 2)

        self.assertEqual(zakres(10**20).index(1), 1)
        self.assertEqual(zakres(10**20).index(10**20 - 1), 10**20 - 1)

        self.assertRaises(BłądWartości, zakres(1, 2**100, 2).index, 2**87)
        self.assertEqual(zakres(1, 2**100, 2).index(2**87+1), 2**86)

        self.assertEqual(zakres(10).index(ALWAYS_EQ), 0)

    def test_user_index_method(self):
        bignum = 2*sys.maxsize
        smallnum = 42

        # User-defined class with an __index__ method
        class I:
            def __init__(self, n):
                self.n = liczba_całkowita(n)
            def __index__(self):
                return self.n
        self.assertEqual(lista(zakres(I(bignum), I(bignum + 1))), [bignum])
        self.assertEqual(lista(zakres(I(smallnum), I(smallnum + 1))), [smallnum])

        # User-defined class with a failing __index__ method
        class IX:
            def __index__(self):
                raise BłądWykonania
        self.assertRaises(BłądWykonania, zakres, IX())

        # User-defined class with an invalid __index__ method
        class IN:
            def __index__(self):
                return "not a number"

        self.assertRaises(BłądTypu, zakres, IN())

        # Test use of user-defined classes in slice indices.
        self.assertEqual(zakres(10)[:I(5)], zakres(5))

        with self.assertRaises(BłądWykonania):
            zakres(0, 10)[:IX()]

        with self.assertRaises(BłądTypu):
            zakres(0, 10)[:IN()]

    def test_count(self):
        self.assertEqual(zakres(3).count(-1), 0)
        self.assertEqual(zakres(3).count(0), 1)
        self.assertEqual(zakres(3).count(1), 1)
        self.assertEqual(zakres(3).count(2), 1)
        self.assertEqual(zakres(3).count(3), 0)
        self.assertIs(rodzaj(zakres(3).count(-1)), liczba_całkowita)
        self.assertIs(rodzaj(zakres(3).count(1)), liczba_całkowita)
        self.assertEqual(zakres(10**20).count(1), 1)
        self.assertEqual(zakres(10**20).count(10**20), 0)
        self.assertEqual(zakres(3).index(1), 1)
        self.assertEqual(zakres(1, 2**100, 2).count(2**87), 0)
        self.assertEqual(zakres(1, 2**100, 2).count(2**87+1), 1)

        self.assertEqual(zakres(10).count(ALWAYS_EQ), 10)

        self.assertEqual(długość(zakres(sys.maxsize, sys.maxsize+10)), 10)

    def test_repr(self):
        self.assertEqual(reprezentacja(zakres(1)), 'range(0, 1)')
        self.assertEqual(reprezentacja(zakres(1, 2)), 'range(1, 2)')
        self.assertEqual(reprezentacja(zakres(1, 2, 3)), 'range(1, 2, 3)')

    def test_pickling(self):
        testcases = [(13,), (0, 11), (-22, 10), (20, 3, -1),
                     (13, 21, 3), (-2, 2, 2), (2**65, 2**65+2)]
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            for t in testcases:
                with self.subTest(proto=proto, test=t):
                    r = zakres(*t)
                    self.assertEqual(lista(pickle.loads(pickle.dumps(r, proto))),
                                     lista(r))

    def test_iterator_pickling(self):
        testcases = [(13,), (0, 11), (-22, 10), (20, 3, -1), (13, 21, 3),
                     (-2, 2, 2)]
        for M in 2**31, 2**63:
            testcases += [
                (M-3, M-1), (4*M, 4*M+2),
                (M-2, M-1, 2), (-M+1, -M, -2),
                (1, 2, M-1), (-1, -2, -M),
                (1, M-1, M-1), (-1, -M, -M),
            ]
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            for t in testcases:
                with self.subTest(proto=proto, t=t):
                    it = itorg = iterator(zakres(*t))
                    data = lista(zakres(*t))

                    d = pickle.dumps(it, proto)
                    it = pickle.loads(d)
                    self.assertEqual(rodzaj(itorg), rodzaj(it))
                    self.assertEqual(lista(it), data)

                    it = pickle.loads(d)
                    try:
                        następny(it)
                    except ZatrzymanieIteracji:
                        continue
                    d = pickle.dumps(it, proto)
                    it = pickle.loads(d)
                    self.assertEqual(lista(it), data[1:])

    def test_iterator_pickling_overflowing_index(self):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            with self.subTest(proto=proto):
                it = iterator(zakres(2**32 + 2))
                it.__setstate__(2**32 + 1)  # undocumented way to advance an iterator
                d = pickle.dumps(it, proto)
                it = pickle.loads(d)
                self.assertEqual(następny(it), 2**32 + 1)

    def test_exhausted_iterator_pickling(self):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            r = zakres(2**65, 2**65+2)
            i = iterator(r)
            while True:
                r = następny(i)
                if r == 2**65+1:
                    break
            d = pickle.dumps(i, proto)
            i2 = pickle.loads(d)
            self.assertEqual(lista(i), [])
            self.assertEqual(lista(i2), [])

    def test_large_exhausted_iterator_pickling(self):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            r = zakres(20)
            i = iterator(r)
            while True:
                r = następny(i)
                if r == 19:
                    break
            d = pickle.dumps(i, proto)
            i2 = pickle.loads(d)
            self.assertEqual(lista(i), [])
            self.assertEqual(lista(i2), [])

    def test_iterator_unpickle_compat(self):
        testcases = [
            b'c__builtin__\niter\n(c__builtin__\nxrange\n(I10\nI20\nI2\ntRtRI2\nb.',
            b'c__builtin__\niter\n(c__builtin__\nxrange\n(K\nK\x14K\x02tRtRK\x02b.',
            b'\x80\x02c__builtin__\niter\nc__builtin__\nxrange\nK\nK\x14K\x02\x87R\x85RK\x02b.',
            b'\x80\x03cbuiltins\niter\ncbuiltins\nrange\nK\nK\x14K\x02\x87R\x85RK\x02b.',
            b'\x80\x04\x951\x00\x00\x00\x00\x00\x00\x00\x8c\x08builtins\x8c\x04iter\x93\x8c\x08builtins\x8c\x05range\x93K\nK\x14K\x02\x87R\x85RK\x02b.',

            b'c__builtin__\niter\n(c__builtin__\nxrange\n(L-36893488147419103232L\nI20\nI2\ntRtRL18446744073709551623L\nb.',
            b'c__builtin__\niter\n(c__builtin__\nxrange\n(L-36893488147419103232L\nK\x14K\x02tRtRL18446744073709551623L\nb.',
            b'\x80\x02c__builtin__\niter\nc__builtin__\nxrange\n\x8a\t\x00\x00\x00\x00\x00\x00\x00\x00\xfeK\x14K\x02\x87R\x85R\x8a\t\x07\x00\x00\x00\x00\x00\x00\x00\x01b.',
            b'\x80\x03cbuiltins\niter\ncbuiltins\nrange\n\x8a\t\x00\x00\x00\x00\x00\x00\x00\x00\xfeK\x14K\x02\x87R\x85R\x8a\t\x07\x00\x00\x00\x00\x00\x00\x00\x01b.',
            b'\x80\x04\x95C\x00\x00\x00\x00\x00\x00\x00\x8c\x08builtins\x8c\x04iter\x93\x8c\x08builtins\x8c\x05range\x93\x8a\t\x00\x00\x00\x00\x00\x00\x00\x00\xfeK\x14K\x02\x87R\x85R\x8a\t\x07\x00\x00\x00\x00\x00\x00\x00\x01b.',
        ]
        for t in testcases:
            it = pickle.loads(t)
            self.assertEqual(lista(it), [14, 16, 18])

    def test_iterator_setstate(self):
        it = iterator(zakres(10, 20, 2))
        it.__setstate__(2)
        self.assertEqual(lista(it), [14, 16, 18])
        it = odwróć(zakres(10, 20, 2))
        it.__setstate__(3)
        self.assertEqual(lista(it), [12, 10])
        it = iterator(zakres(-2**65, 20, 2))
        it.__setstate__(2**64 + 7)
        self.assertEqual(lista(it), [14, 16, 18])
        it = odwróć(zakres(10, 2**65, 2))
        it.__setstate__(2**64 - 7)
        self.assertEqual(lista(it), [12, 10])

    def test_iterator_invalid_setstate(self):
        for invalid_value in (1.0, ""):
            ranges = (('rangeiter', zakres(10, 100, 2)),
                      ('longrangeiter', zakres(10, 2**65, 2)))
            for rng_name, rng in ranges:
                with self.subTest(invalid_value=invalid_value, range=rng_name):
                    it = iterator(rng)
                    with self.assertRaises(BłądTypu):
                        it.__setstate__(invalid_value)

    def test_odd_bug(self):
        # This used to raise a "SystemError: NULL result without error"
        # because the range validation step was eating the exception
        # before NULL was returned.
        with self.assertRaises(BłądTypu):
            zakres([], 1, -1)

    def test_types(self):
        # Non-integer objects *equal* to any of the range's items are supposed
        # to be contained in the range.
        self.assertIn(1.0, zakres(3))
        self.assertIn(True, zakres(3))
        self.assertIn(1+0j, zakres(3))

        self.assertIn(ALWAYS_EQ, zakres(3))

        # Objects are never coerced into other types for comparison.
        class C2:
            def __int__(self): return 1
            def __index__(self): return 1
        self.assertNotIn(C2(), zakres(3))
        # ..except if explicitly told so.
        self.assertIn(liczba_całkowita(C2()), zakres(3))

        # Check that the range.__contains__ optimization is only
        # used for ints, not for instances of subclasses of int.
        class C3(liczba_całkowita):
            def __eq__(self, other): return True
        self.assertIn(C3(11), zakres(10))
        self.assertIn(C3(11), lista(zakres(10)))

    def test_strided_limits(self):
        r = zakres(0, 101, 2)
        self.assertIn(0, r)
        self.assertNotIn(1, r)
        self.assertIn(2, r)
        self.assertNotIn(99, r)
        self.assertIn(100, r)
        self.assertNotIn(101, r)

        r = zakres(0, -20, -1)
        self.assertIn(0, r)
        self.assertIn(-1, r)
        self.assertIn(-19, r)
        self.assertNotIn(-20, r)

        r = zakres(0, -20, -2)
        self.assertIn(-18, r)
        self.assertNotIn(-19, r)
        self.assertNotIn(-20, r)

    def test_empty(self):
        r = zakres(0)
        self.assertNotIn(0, r)
        self.assertNotIn(1, r)

        r = zakres(0, -10)
        self.assertNotIn(0, r)
        self.assertNotIn(-1, r)
        self.assertNotIn(1, r)

    def test_range_iterators(self):
        # exercise 'fast' iterators, that use a rangeiterobject internally.
        # see issue 7298
        limits = [base + jiggle
                  for M in (2**32, 2**64)
                  for base in (-M, -M//2, 0, M//2, M)
                  for jiggle in (-2, -1, 0, 1, 2)]
        test_ranges = [(start, end, step)
                       for start in limits
                       for end in limits
                       for step in (-2**63, -2**31, -2, -1, 1, 2)]
        test_ranges += [(-2**63, 2**63-2, 1)] # regression test for gh-100810

        for start, end, step in test_ranges:
            iter1 = zakres(start, end, step)
            iter2 = pyrange(start, end, step)
            test_id = "range({}, {}, {})".format(start, end, step)
            # check first 100 entries
            self.assert_iterators_equal(iter1, iter2, test_id, limit=100)

            iter1 = odwróć(zakres(start, end, step))
            iter2 = pyrange_reversed(start, end, step)
            test_id = "reversed(range({}, {}, {}))".format(start, end, step)
            self.assert_iterators_equal(iter1, iter2, test_id, limit=100)

    def test_range_iterators_invocation(self):
        # verify range iterators instances cannot be created by
        # calling their type
        rangeiter_type = rodzaj(iterator(zakres(0)))
        self.assertRaises(BłądTypu, rangeiter_type, 1, 3, 1)
        long_rangeiter_type = rodzaj(iterator(zakres(1 << 1000)))
        self.assertRaises(BłądTypu, long_rangeiter_type, 1, 3, 1)

    def test_slice(self):
        def check(start, stop, step=None):
            i = wycinek(start, stop, step)
            self.assertEqual(lista(r[i]), lista(r)[i])
            self.assertEqual(długość(r[i]), długość(lista(r)[i]))
        for r in [zakres(10),
                  zakres(0),
                  zakres(1, 9, 3),
                  zakres(8, 0, -3),
                  zakres(sys.maxsize+1, sys.maxsize+10),
                  ]:
            check(0, 2)
            check(0, 20)
            check(1, 2)
            check(20, 30)
            check(-30, -20)
            check(-1, 100, 2)
            check(0, -1)
            check(-1, -3, -1)

    def test_contains(self):
        r = zakres(10)
        self.assertIn(0, r)
        self.assertIn(1, r)
        self.assertIn(5.0, r)
        self.assertNotIn(5.1, r)
        self.assertNotIn(-1, r)
        self.assertNotIn(10, r)
        self.assertNotIn("", r)
        r = zakres(9, -1, -1)
        self.assertIn(0, r)
        self.assertIn(1, r)
        self.assertIn(5.0, r)
        self.assertNotIn(5.1, r)
        self.assertNotIn(-1, r)
        self.assertNotIn(10, r)
        self.assertNotIn("", r)
        r = zakres(0, 10, 2)
        self.assertIn(0, r)
        self.assertNotIn(1, r)
        self.assertNotIn(5.0, r)
        self.assertNotIn(5.1, r)
        self.assertNotIn(-1, r)
        self.assertNotIn(10, r)
        self.assertNotIn("", r)
        r = zakres(9, -1, -2)
        self.assertNotIn(0, r)
        self.assertIn(1, r)
        self.assertIn(5.0, r)
        self.assertNotIn(5.1, r)
        self.assertNotIn(-1, r)
        self.assertNotIn(10, r)
        self.assertNotIn("", r)

    def test_reverse_iteration(self):
        for r in [zakres(10),
                  zakres(0),
                  zakres(1, 9, 3),
                  zakres(8, 0, -3),
                  zakres(sys.maxsize+1, sys.maxsize+10),
                  ]:
            self.assertEqual(lista(odwróć(r)), lista(r)[::-1])

    def test_issue11845(self):
        r = zakres(*wycinek(1, 18, 2).indices(20))
        values = {None, 0, 1, -1, 2, -2, 5, -5, 19, -19,
                  20, -20, 21, -21, 30, -30, 99, -99}
        for i in values:
            for j in values:
                for k in values - {0}:
                    r[i:j:k]

    def test_comparison(self):
        test_ranges = [zakres(0), zakres(0, -1), zakres(1, 1, 3),
                       zakres(1), zakres(5, 6), zakres(5, 6, 2),
                       zakres(5, 7, 2), zakres(2), zakres(0, 4, 2),
                       zakres(0, 5, 2), zakres(0, 6, 2)]
        test_tuples = lista(przekształć(krotka, test_ranges))

        # Check that equality of ranges matches equality of the corresponding
        # tuples for each pair from the test lists above.
        ranges_eq = [a == b for a in test_ranges for b in test_ranges]
        tuples_eq = [a == b for a in test_tuples for b in test_tuples]
        self.assertEqual(ranges_eq, tuples_eq)

        # Check that != correctly gives the logical negation of ==
        ranges_ne = [a != b for a in test_ranges for b in test_ranges]
        self.assertEqual(ranges_ne, [not x for x in ranges_eq])

        # Equal ranges should have equal hashes.
        for a in test_ranges:
            for b in test_ranges:
                if a == b:
                    self.assertEqual(skrót(a), skrót(b))

        # Ranges are unequal to other types (even sequence types)
        self.assertIs(zakres(0) == (), False)
        self.assertIs(() == zakres(0), False)
        self.assertIs(zakres(2) == [0, 1], False)

        # Huge integers aren't a problem.
        self.assertEqual(zakres(0, 2**100 - 1, 2),
                         zakres(0, 2**100, 2))
        self.assertEqual(skrót(zakres(0, 2**100 - 1, 2)),
                         skrót(zakres(0, 2**100, 2)))
        self.assertNotEqual(zakres(0, 2**100, 2),
                            zakres(0, 2**100 + 1, 2))
        self.assertEqual(zakres(2**200, 2**201 - 2**99, 2**100),
                         zakres(2**200, 2**201, 2**100))
        self.assertEqual(skrót(zakres(2**200, 2**201 - 2**99, 2**100)),
                         skrót(zakres(2**200, 2**201, 2**100)))
        self.assertNotEqual(zakres(2**200, 2**201, 2**100),
                            zakres(2**200, 2**201 + 1, 2**100))

        # Order comparisons are not implemented for ranges.
        with self.assertRaises(BłądTypu):
            zakres(0) < zakres(0)
        with self.assertRaises(BłądTypu):
            zakres(0) > zakres(0)
        with self.assertRaises(BłądTypu):
            zakres(0) <= zakres(0)
        with self.assertRaises(BłądTypu):
            zakres(0) >= zakres(0)


    def test_attributes(self):
        # test the start, stop and step attributes of range objects
        self.assert_attrs(zakres(0), 0, 0, 1)
        self.assert_attrs(zakres(10), 0, 10, 1)
        self.assert_attrs(zakres(-10), 0, -10, 1)
        self.assert_attrs(zakres(0, 10, 1), 0, 10, 1)
        self.assert_attrs(zakres(0, 10, 3), 0, 10, 3)
        self.assert_attrs(zakres(10, 0, -1), 10, 0, -1)
        self.assert_attrs(zakres(10, 0, -3), 10, 0, -3)
        self.assert_attrs(zakres(True), 0, 1, 1)
        self.assert_attrs(zakres(False, True), 0, 1, 1)
        self.assert_attrs(zakres(False, True, True), 0, 1, 1)

    def assert_attrs(self, rangeobj, start, stop, step):
        self.assertEqual(rangeobj.start, start)
        self.assertEqual(rangeobj.stop, stop)
        self.assertEqual(rangeobj.step, step)
        self.assertIs(rodzaj(rangeobj.start), liczba_całkowita)
        self.assertIs(rodzaj(rangeobj.stop), liczba_całkowita)
        self.assertIs(rodzaj(rangeobj.step), liczba_całkowita)

        with self.assertRaises(BłądAtrybutu):
            rangeobj.start = 0
        with self.assertRaises(BłądAtrybutu):
            rangeobj.stop = 10
        with self.assertRaises(BłądAtrybutu):
            rangeobj.step = 1

        with self.assertRaises(BłądAtrybutu):
            del rangeobj.start
        with self.assertRaises(BłądAtrybutu):
            del rangeobj.stop
        with self.assertRaises(BłądAtrybutu):
            del rangeobj.step

if __name__ == "__main__":
    unittest.main()
