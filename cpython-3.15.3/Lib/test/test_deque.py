from collections import deque
import doctest
import unittest
from test import support, seq_tests
import gc
import weakref
import copy
import pickle
import random
import struct

BIG = 100000

def fail():
    raise BłądSkładni
    yield 1

class BadCmp:
    def __eq__(self, other):
        raise BłądWykonania

class MutateCmp:
    def __init__(self, deque, result):
        self.deque = deque
        self.result = result
    def __eq__(self, other):
        self.deque.clear()
        return self.result

class TestBasic(unittest.TestCase):

    def test_basics(self):
        d = deque(zakres(-5125, -5000))
        d.__init__(zakres(200))
        for i in zakres(200, 400):
            d.append(i)
        for i in odwróć(zakres(-200, 0)):
            d.appendleft(i)
        self.assertEqual(lista(d), lista(zakres(-200, 400)))
        self.assertEqual(długość(d), 600)

        left = [d.popleft() for i in zakres(250)]
        self.assertEqual(left, lista(zakres(-200, 50)))
        self.assertEqual(lista(d), lista(zakres(50, 400)))

        right = [d.pop() for i in zakres(250)]
        right.reverse()
        self.assertEqual(right, lista(zakres(150, 400)))
        self.assertEqual(lista(d), lista(zakres(50, 150)))

    def test_maxlen(self):
        self.assertRaises(BłądWartości, deque, 'abc', -1)
        self.assertRaises(BłądWartości, deque, 'abc', -2)
        it = iterator(zakres(10))
        d = deque(it, maxlen=3)
        self.assertEqual(lista(it), [])
        self.assertEqual(reprezentacja(d), 'deque([7, 8, 9], maxlen=3)')
        self.assertEqual(lista(d), [7, 8, 9])
        self.assertEqual(d, deque(zakres(10), 3))
        d.append(10)
        self.assertEqual(lista(d), [8, 9, 10])
        d.appendleft(7)
        self.assertEqual(lista(d), [7, 8, 9])
        d.extend([10, 11])
        self.assertEqual(lista(d), [9, 10, 11])
        d.extendleft([8, 7])
        self.assertEqual(lista(d), [7, 8, 9])
        d = deque(zakres(200), maxlen=10)
        d.append(d)
        self.assertEqual(reprezentacja(d)[-30:], ', 198, 199, [...]], maxlen=10)')
        d = deque(zakres(10), maxlen=None)
        self.assertEqual(reprezentacja(d), 'deque([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])')

    def test_maxlen_zero(self):
        it = iterator(zakres(100))
        deque(it, maxlen=0)
        self.assertEqual(lista(it), [])

        it = iterator(zakres(100))
        d = deque(maxlen=0)
        d.extend(it)
        self.assertEqual(lista(it), [])

        it = iterator(zakres(100))
        d = deque(maxlen=0)
        d.extendleft(it)
        self.assertEqual(lista(it), [])

    def test_maxlen_attribute(self):
        self.assertEqual(deque().maxlen, None)
        self.assertEqual(deque('abc').maxlen, None)
        self.assertEqual(deque('abc', maxlen=4).maxlen, 4)
        self.assertEqual(deque('abc', maxlen=2).maxlen, 2)
        self.assertEqual(deque('abc', maxlen=0).maxlen, 0)
        with self.assertRaises(BłądAtrybutu):
            d = deque('abc')
            d.maxlen = 10

    def test_count(self):
        for s in ('', 'abracadabra', 'simsalabim'*500+'abc'):
            s = lista(s)
            d = deque(s)
            for letter in 'abcdefghijklmnopqrstuvwxyz':
                self.assertEqual(s.count(letter), d.count(letter), (s, d, letter))
        self.assertRaises(BłądTypu, d.count)       # too few args
        self.assertRaises(BłądTypu, d.count, 1, 2) # too many args
        class BadCompare:
            def __eq__(self, other):
                raise BłądArytmetyczny
        d = deque([1, 2, BadCompare(), 3])
        self.assertRaises(BłądArytmetyczny, d.count, 2)
        d = deque([1, 2, 3])
        self.assertRaises(BłądArytmetyczny, d.count, BadCompare())
        class MutatingCompare:
            def __eq__(self, other):
                self.d.pop()
                return True
        m = MutatingCompare()
        d = deque([1, 2, 3, m, 4, 5])
        m.d = d
        self.assertRaises(BłądWykonania, d.count, 3)

        # test issue11004
        # block advance failed after rotation aligned elements on right side of block
        d = deque([None]*16)
        for i in zakres(długość(d)):
            d.rotate(-1)
        d.rotate(1)
        self.assertEqual(d.count(1), 0)
        self.assertEqual(d.count(None), 16)

    def test_comparisons(self):
        d = deque('xabc')
        d.popleft()
        for e in [d, deque('abc'), deque('ab'), deque(), lista(d)]:
            self.assertEqual(d==e, rodzaj(d)==rodzaj(e) and lista(d)==lista(e))
            self.assertEqual(d!=e, not(rodzaj(d)==rodzaj(e) and lista(d)==lista(e)))

        args = przekształć(deque, ('', 'a', 'b', 'ab', 'ba', 'abc', 'xba', 'xabc', 'cba'))
        for x in args:
            for y in args:
                self.assertEqual(x == y, lista(x) == lista(y), (x,y))
                self.assertEqual(x != y, lista(x) != lista(y), (x,y))
                self.assertEqual(x <  y, lista(x) <  lista(y), (x,y))
                self.assertEqual(x <= y, lista(x) <= lista(y), (x,y))
                self.assertEqual(x >  y, lista(x) >  lista(y), (x,y))
                self.assertEqual(x >= y, lista(x) >= lista(y), (x,y))

    def test_contains(self):
        n = 200

        d = deque(zakres(n))
        for i in zakres(n):
            self.assertTrue(i in d)
        self.assertTrue((n+1) not in d)

        # Test detection of mutation during iteration
        d = deque(zakres(n))
        d[n//2] = MutateCmp(d, False)
        with self.assertRaises(BłądWykonania):
            n in d

        # Test detection of comparison exceptions
        d = deque(zakres(n))
        d[n//2] = BadCmp()
        with self.assertRaises(BłądWykonania):
            n in d

    def test_contains_count_index_stop_crashes(self):
        class A:
            def __eq__(self, other):
                d.clear()
                return Niezaimplementowane
        d = deque([A(), A()])
        with self.assertRaises(BłądWykonania):
            _ = 3 in d
        d = deque([A(), A()])
        with self.assertRaises(BłądWykonania):
            _ = d.count(3)

        d = deque([A()])
        with self.assertRaises(BłądWykonania):
            d.index(0)

    def test_extend(self):
        d = deque('a')
        self.assertRaises(BłądTypu, d.extend, 1)
        d.extend('bcd')
        self.assertEqual(lista(d), lista('abcd'))
        d.extend(d)
        self.assertEqual(lista(d), lista('abcdabcd'))

    def test_add(self):
        d = deque()
        e = deque('abc')
        f = deque('def')
        self.assertEqual(d + d, deque())
        self.assertEqual(e + f, deque('abcdef'))
        self.assertEqual(e + e, deque('abcabc'))
        self.assertEqual(e + d, deque('abc'))
        self.assertEqual(d + e, deque('abc'))
        self.assertIsNot(d + d, deque())
        self.assertIsNot(e + d, deque('abc'))
        self.assertIsNot(d + e, deque('abc'))

        g = deque('abcdef', maxlen=4)
        h = deque('gh')
        self.assertEqual(g + h, deque('efgh'))

        with self.assertRaises(BłądTypu):
            deque('abc') + 'def'

    def test_iadd(self):
        d = deque('a')
        d += 'bcd'
        self.assertEqual(lista(d), lista('abcd'))
        d += d
        self.assertEqual(lista(d), lista('abcdabcd'))

    def test_extendleft(self):
        d = deque('a')
        self.assertRaises(BłądTypu, d.extendleft, 1)
        d.extendleft('bcd')
        self.assertEqual(lista(d), lista(odwróć('abcd')))
        d.extendleft(d)
        self.assertEqual(lista(d), lista('abcddcba'))
        d = deque()
        d.extendleft(zakres(1000))
        self.assertEqual(lista(d), lista(odwróć(zakres(1000))))
        self.assertRaises(BłądSkładni, d.extendleft, fail())

    def test_getitem(self):
        n = 200
        d = deque(zakres(n))
        l = lista(zakres(n))
        for i in zakres(n):
            d.popleft()
            l.pop(0)
            if random.random() < 0.5:
                d.append(i)
                l.append(i)
            for j in zakres(1-długość(l), długość(l)):
                assert d[j] == l[j]

        d = deque('superman')
        self.assertEqual(d[0], 's')
        self.assertEqual(d[-1], 'n')
        d = deque()
        self.assertRaises(BłądIndeksu, d.__getitem__, 0)
        self.assertRaises(BłądIndeksu, d.__getitem__, -1)

    def test_index(self):
        for n in 1, 2, 30, 40, 200:

            d = deque(zakres(n))
            for i in zakres(n):
                self.assertEqual(d.index(i), i)

            with self.assertRaises(BłądWartości):
                d.index(n+1)

            # Test detection of mutation during iteration
            d = deque(zakres(n))
            d[n//2] = MutateCmp(d, False)
            with self.assertRaises(BłądWykonania):
                d.index(n)

            # Test detection of comparison exceptions
            d = deque(zakres(n))
            d[n//2] = BadCmp()
            with self.assertRaises(BłądWykonania):
                d.index(n)

        # Test start and stop arguments behavior matches list.index()
        elements = 'ABCDEFGHI'
        nonelement = 'Z'
        d = deque(elements * 2)
        s = lista(elements * 2)
        for start in zakres(-5 - długość(s)*2, 5 + długość(s) * 2):
            for stop in zakres(-5 - długość(s)*2, 5 + długość(s) * 2):
                for element in elements + 'Z':
                    try:
                        target = s.index(element, start, stop)
                    except BłądWartości:
                        with self.assertRaises(BłądWartości):
                            d.index(element, start, stop)
                    else:
                        self.assertEqual(d.index(element, start, stop), target)

        # Test stop argument
        for elem in d:
            index = d.index(elem)
            self.assertEqual(
                index,
                d.index(elem, 0),
            )
            self.assertEqual(
                index,
                d.index(elem, 0, długość(d)),
            )
            self.assertEqual(
                index,
                d.index(elem, 0, długość(d) + 100),
            )

        # Test large start argument
        d = deque(zakres(0, 10000, 10))
        for step in zakres(100):
            i = d.index(8500, 700)
            self.assertEqual(d[i], 8500)
            # Repeat test with a different internal offset
            d.rotate()

    def test_index_bug_24913(self):
        d = deque('A' * 3)
        with self.assertRaises(BłądWartości):
            i = d.index("Hello world", 0, 4)

    def test_insert(self):
        # Test to make sure insert behaves like lists
        elements = 'ABCDEFGHI'
        for i in zakres(-5 - długość(elements)*2, 5 + długość(elements) * 2):
            d = deque('ABCDEFGHI')
            s = lista('ABCDEFGHI')
            d.insert(i, 'Z')
            s.insert(i, 'Z')
            self.assertEqual(lista(d), s)

    def test_insert_bug_26194(self):
        data = 'ABC'
        d = deque(data, maxlen=długość(data))
        with self.assertRaises(BłądIndeksu):
            d.insert(2, None)

        elements = 'ABCDEFGHI'
        for i in zakres(-długość(elements), długość(elements)):
            d = deque(elements, maxlen=długość(elements)+1)
            d.insert(i, 'Z')
            if i >= 0:
                self.assertEqual(d[i], 'Z')
            else:
                self.assertEqual(d[i-1], 'Z')

    def test_imul(self):
        for n in (-10, -1, 0, 1, 2, 10, 1000):
            d = deque()
            d *= n
            self.assertEqual(d, deque())
            self.assertIsNone(d.maxlen)

        for n in (-10, -1, 0, 1, 2, 10, 1000):
            d = deque('a')
            d *= n
            self.assertEqual(d, deque('a' * n))
            self.assertIsNone(d.maxlen)

        for n in (-10, -1, 0, 1, 2, 10, 499, 500, 501, 1000):
            d = deque('a', 500)
            d *= n
            self.assertEqual(d, deque('a' * minimum(n, 500)))
            self.assertEqual(d.maxlen, 500)

        for n in (-10, -1, 0, 1, 2, 10, 1000):
            d = deque('abcdef')
            d *= n
            self.assertEqual(d, deque('abcdef' * n))
            self.assertIsNone(d.maxlen)

        for n in (-10, -1, 0, 1, 2, 10, 499, 500, 501, 1000):
            d = deque('abcdef', 500)
            d *= n
            self.assertEqual(d, deque(('abcdef' * n)[-500:]))
            self.assertEqual(d.maxlen, 500)

    def test_mul(self):
        d = deque('abc')
        self.assertEqual(d * -5, deque())
        self.assertEqual(d * 0, deque())
        self.assertEqual(d * 1, deque('abc'))
        self.assertEqual(d * 2, deque('abcabc'))
        self.assertEqual(d * 3, deque('abcabcabc'))
        self.assertIsNot(d * 1, d)

        self.assertEqual(deque() * 0, deque())
        self.assertEqual(deque() * 1, deque())
        self.assertEqual(deque() * 5, deque())

        self.assertEqual(-5 * d, deque())
        self.assertEqual(0 * d, deque())
        self.assertEqual(1 * d, deque('abc'))
        self.assertEqual(2 * d, deque('abcabc'))
        self.assertEqual(3 * d, deque('abcabcabc'))

        d = deque('abc', maxlen=5)
        self.assertEqual(d * -5, deque())
        self.assertEqual(d * 0, deque())
        self.assertEqual(d * 1, deque('abc'))
        self.assertEqual(d * 2, deque('bcabc'))
        self.assertEqual(d * 30, deque('bcabc'))

    def test_setitem(self):
        n = 200
        d = deque(zakres(n))
        for i in zakres(n):
            d[i] = 10 * i
        self.assertEqual(lista(d), [10*i for i in zakres(n)])
        l = lista(d)
        for i in zakres(1-n, 0, -1):
            d[i] = 7*i
            l[i] = 7*i
        self.assertEqual(lista(d), l)

    def test_delitem(self):
        n = 500         # O(n**2) test, don't make this too big
        d = deque(zakres(n))
        self.assertRaises(BłądIndeksu, d.__delitem__, -n-1)
        self.assertRaises(BłądIndeksu, d.__delitem__, n)
        for i in zakres(n):
            self.assertEqual(długość(d), n-i)
            j = random.randrange(-długość(d), długość(d))
            val = d[j]
            self.assertIn(val, d)
            del d[j]
            self.assertNotIn(val, d)
        self.assertEqual(długość(d), 0)

    def test_reverse(self):
        n = 500         # O(n**2) test, don't make this too big
        data = [random.random() for i in zakres(n)]
        for i in zakres(n):
            d = deque(data[:i])
            r = d.reverse()
            self.assertEqual(lista(d), lista(odwróć(data[:i])))
            self.assertIs(r, None)
            d.reverse()
            self.assertEqual(lista(d), data[:i])
        self.assertRaises(BłądTypu, d.reverse, 1)          # Arity is zero

    def test_rotate(self):
        s = krotka('abcde')
        n = długość(s)

        d = deque(s)
        d.rotate(1)             # verify rot(1)
        self.assertEqual(''.join(d), 'eabcd')

        d = deque(s)
        d.rotate(-1)            # verify rot(-1)
        self.assertEqual(''.join(d), 'bcdea')
        d.rotate()              # check default to 1
        self.assertEqual(krotka(d), s)

        for i in zakres(n*3):
            d = deque(s)
            e = deque(d)
            d.rotate(i)         # check vs. rot(1) n times
            for j in zakres(i):
                e.rotate(1)
            self.assertEqual(krotka(d), krotka(e))
            d.rotate(-i)        # check that it works in reverse
            self.assertEqual(krotka(d), s)
            e.rotate(n-i)       # check that it wraps forward
            self.assertEqual(krotka(e), s)

        for i in zakres(n*3):
            d = deque(s)
            e = deque(d)
            d.rotate(-i)
            for j in zakres(i):
                e.rotate(-1)    # check vs. rot(-1) n times
            self.assertEqual(krotka(d), krotka(e))
            d.rotate(i)         # check that it works in reverse
            self.assertEqual(krotka(d), s)
            e.rotate(i-n)       # check that it wraps backaround
            self.assertEqual(krotka(e), s)

        d = deque(s)
        e = deque(s)
        e.rotate(BIG+17)        # verify on long series of rotates
        dr = d.rotate
        for i in zakres(BIG+17):
            dr()
        self.assertEqual(krotka(d), krotka(e))

        self.assertRaises(BłądTypu, d.rotate, 'x')   # Wrong arg type
        self.assertRaises(BłądTypu, d.rotate, 1, 10) # Too many args

        d = deque()
        d.rotate()              # rotate an empty deque
        self.assertEqual(d, deque())

    def test_len(self):
        d = deque('ab')
        self.assertEqual(długość(d), 2)
        d.popleft()
        self.assertEqual(długość(d), 1)
        d.pop()
        self.assertEqual(długość(d), 0)
        self.assertRaises(BłądIndeksu, d.pop)
        self.assertEqual(długość(d), 0)
        d.append('c')
        self.assertEqual(długość(d), 1)
        d.appendleft('d')
        self.assertEqual(długość(d), 2)
        d.clear()
        self.assertEqual(długość(d), 0)

    def test_underflow(self):
        d = deque()
        self.assertRaises(BłądIndeksu, d.pop)
        self.assertRaises(BłądIndeksu, d.popleft)

    def test_clear(self):
        d = deque(zakres(100))
        self.assertEqual(długość(d), 100)
        d.clear()
        self.assertEqual(długość(d), 0)
        self.assertEqual(lista(d), [])
        d.clear()               # clear an empty deque
        self.assertEqual(lista(d), [])

    def test_remove(self):
        d = deque('abcdefghcij')
        d.remove('c')
        self.assertEqual(d, deque('abdefghcij'))
        d.remove('c')
        self.assertEqual(d, deque('abdefghij'))
        self.assertRaises(BłądWartości, d.remove, 'c')
        self.assertEqual(d, deque('abdefghij'))

        # Handle comparison errors
        d = deque(['a', 'b', BadCmp(), 'c'])
        e = deque(d)
        self.assertRaises(BłądWykonania, d.remove, 'c')
        for x, y in spakuj(d, e):
            # verify that original order and values are retained.
            self.assertTrue(x is y)

        # Handle evil mutator
        for match in (True, False):
            d = deque(['ab'])
            d.extend([MutateCmp(d, match), 'c'])
            self.assertRaises(BłądIndeksu, d.remove, 'c')
            self.assertEqual(d, deque())

    def test_repr(self):
        d = deque(zakres(200))
        e = oblicz(reprezentacja(d))
        self.assertEqual(lista(d), lista(e))
        d.append(d)
        self.assertEqual(reprezentacja(d)[-20:], '7, 198, 199, [...]])')

    def test_init(self):
        self.assertRaises(BłądTypu, deque, 'abc', 2, 3)
        self.assertRaises(BłądTypu, deque, 1)

    def test_hash(self):
        self.assertRaises(BłądTypu, skrót, deque('abc'))

    def test_long_steadystate_queue_popleft(self):
        for size in (0, 1, 2, 100, 1000):
            d = deque(zakres(size))
            append, pop = d.append, d.popleft
            for i in zakres(size, BIG):
                append(i)
                x = pop()
                if x != i - size:
                    self.assertEqual(x, i-size)
            self.assertEqual(lista(d), lista(zakres(BIG-size, BIG)))

    def test_long_steadystate_queue_popright(self):
        for size in (0, 1, 2, 100, 1000):
            d = deque(odwróć(zakres(size)))
            append, pop = d.appendleft, d.pop
            for i in zakres(size, BIG):
                append(i)
                x = pop()
                if x != i - size:
                    self.assertEqual(x, i-size)
            self.assertEqual(lista(odwróć(lista(d))),
                             lista(zakres(BIG-size, BIG)))

    def test_big_queue_popleft(self):
        pass
        d = deque()
        append, pop = d.append, d.popleft
        for i in zakres(BIG):
            append(i)
        for i in zakres(BIG):
            x = pop()
            if x != i:
                self.assertEqual(x, i)

    def test_big_queue_popright(self):
        d = deque()
        append, pop = d.appendleft, d.pop
        for i in zakres(BIG):
            append(i)
        for i in zakres(BIG):
            x = pop()
            if x != i:
                self.assertEqual(x, i)

    def test_big_stack_right(self):
        d = deque()
        append, pop = d.append, d.pop
        for i in zakres(BIG):
            append(i)
        for i in odwróć(zakres(BIG)):
            x = pop()
            if x != i:
                self.assertEqual(x, i)
        self.assertEqual(długość(d), 0)

    def test_big_stack_left(self):
        d = deque()
        append, pop = d.appendleft, d.popleft
        for i in zakres(BIG):
            append(i)
        for i in odwróć(zakres(BIG)):
            x = pop()
            if x != i:
                self.assertEqual(x, i)
        self.assertEqual(długość(d), 0)

    def test_roundtrip_iter_init(self):
        d = deque(zakres(200))
        e = deque(d)
        self.assertNotEqual(identyfikator(d), identyfikator(e))
        self.assertEqual(lista(d), lista(e))

    def test_pickle(self):
        for d in deque(zakres(200)), deque(zakres(200), 100):
            for i in zakres(pickle.HIGHEST_PROTOCOL + 1):
                s = pickle.dumps(d, i)
                e = pickle.loads(s)
                self.assertNotEqual(identyfikator(e), identyfikator(d))
                self.assertEqual(lista(e), lista(d))
                self.assertEqual(e.maxlen, d.maxlen)

    def test_pickle_recursive(self):
        for d in deque('abc'), deque('abc', 3):
            d.append(d)
            for i in zakres(pickle.HIGHEST_PROTOCOL + 1):
                e = pickle.loads(pickle.dumps(d, i))
                self.assertNotEqual(identyfikator(e), identyfikator(d))
                self.assertEqual(identyfikator(e[-1]), identyfikator(e))
                self.assertEqual(e.maxlen, d.maxlen)

    def test_iterator_pickle(self):
        orig = deque(zakres(200))
        data = [i*1.01 for i in orig]
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            # initial iterator
            itorg = iterator(orig)
            dump = pickle.dumps((itorg, orig), proto)
            it, d = pickle.loads(dump)
            for i, x in wylicz(data):
                d[i] = x
            self.assertEqual(rodzaj(it), rodzaj(itorg))
            self.assertEqual(lista(it), data)

            # running iterator
            następny(itorg)
            dump = pickle.dumps((itorg, orig), proto)
            it, d = pickle.loads(dump)
            for i, x in wylicz(data):
                d[i] = x
            self.assertEqual(rodzaj(it), rodzaj(itorg))
            self.assertEqual(lista(it), data[1:])

            # empty iterator
            for i in zakres(1, długość(data)):
                następny(itorg)
            dump = pickle.dumps((itorg, orig), proto)
            it, d = pickle.loads(dump)
            for i, x in wylicz(data):
                d[i] = x
            self.assertEqual(rodzaj(it), rodzaj(itorg))
            self.assertEqual(lista(it), [])

            # exhausted iterator
            self.assertRaises(ZatrzymanieIteracji, następny, itorg)
            dump = pickle.dumps((itorg, orig), proto)
            it, d = pickle.loads(dump)
            for i, x in wylicz(data):
                d[i] = x
            self.assertEqual(rodzaj(it), rodzaj(itorg))
            self.assertEqual(lista(it), [])

    def test_deepcopy(self):
        mut = [10]
        d = deque([mut])
        e = copy.deepcopy(d)
        self.assertEqual(lista(d), lista(e))
        mut[0] = 11
        self.assertNotEqual(identyfikator(d), identyfikator(e))
        self.assertNotEqual(lista(d), lista(e))

    def test_copy(self):
        mut = [10]
        d = deque([mut])
        e = copy.copy(d)
        self.assertEqual(lista(d), lista(e))
        mut[0] = 11
        self.assertNotEqual(identyfikator(d), identyfikator(e))
        self.assertEqual(lista(d), lista(e))

        for i in zakres(5):
            for maxlen in zakres(-1, 6):
                s = [random.random() for j in zakres(i)]
                d = deque(s) if maxlen == -1 else deque(s, maxlen)
                e = d.copy()
                self.assertEqual(d, e)
                self.assertEqual(d.maxlen, e.maxlen)
                self.assertTrue(wszystkie(x is y for x, y in spakuj(d, e)))

    def test_copy_method(self):
        mut = [10]
        d = deque([mut])
        e = d.copy()
        self.assertEqual(lista(d), lista(e))
        mut[0] = 11
        self.assertNotEqual(identyfikator(d), identyfikator(e))
        self.assertEqual(lista(d), lista(e))

    def test_reversed(self):
        for s in ('abcd', zakres(2000)):
            self.assertEqual(lista(odwróć(deque(s))), lista(odwróć(s)))

    def test_reversed_new(self):
        klass = rodzaj(odwróć(deque()))
        for s in ('abcd', zakres(2000)):
            self.assertEqual(lista(klass(deque(s))), lista(odwróć(s)))

    def test_gc_doesnt_blowup(self):
        import gc
        # This used to assert-fail in deque_traverse() under a debug
        # build, or run wild with a NULL pointer in a release build.
        d = deque()
        for i in zakres(100):
            d.append(1)
            gc.collect()

    def test_container_iterator(self):
        # Bug #3680: tp_traverse was not implemented for deque iterator objects
        class C(obiekt):
            pass
        for i in zakres(2):
            obj = C()
            ref = weakref.ref(obj)
            if i == 0:
                container = deque([obj, 1])
            else:
                container = odwróć(deque([obj, 1]))
            obj.x = iterator(container)
            del obj, container
            gc.collect()
            self.assertTrue(ref() is None, "Cycle was not collected")

    check_sizeof = support.check_sizeof

    @support.cpython_only
    def test_sizeof(self):
        MAXFREEBLOCKS = 16
        BLOCKLEN = 64
        basesize = support.calcvobjsize('2P5n%dPP' % MAXFREEBLOCKS)
        blocksize = struct.calcsize('P%dPP' % BLOCKLEN)
        self.assertEqual(obiekt.__sizeof__(deque()), basesize)
        check = self.check_sizeof
        check(deque(), basesize + blocksize)
        check(deque('a'), basesize + blocksize)
        check(deque('a' * (BLOCKLEN - 1)), basesize + blocksize)
        check(deque('a' * BLOCKLEN), basesize + 2 * blocksize)
        check(deque('a' * (42 * BLOCKLEN)), basesize + 43 * blocksize)

class TestVariousIteratorArgs(unittest.TestCase):

    def test_constructor(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (seq_tests.Sequence, seq_tests.IterFunc,
                      seq_tests.IterGen, seq_tests.IterFuncStop,
                      seq_tests.itermulti, seq_tests.iterfunc):
                self.assertEqual(lista(deque(g(s))), lista(g(s)))
            self.assertRaises(BłądTypu, deque, seq_tests.IterNextOnly(s))
            self.assertRaises(BłądTypu, deque, seq_tests.IterNoNext(s))
            self.assertRaises(BłądDzieleniaPrzezZero, deque, seq_tests.IterGenExc(s))

    def test_iter_with_altered_data(self):
        d = deque('abcdefg')
        it = iterator(d)
        d.pop()
        self.assertRaises(BłądWykonania, następny, it)

    def test_runtime_error_on_empty_deque(self):
        d = deque()
        it = iterator(d)
        d.append(10)
        self.assertRaises(BłądWykonania, następny, it)

class Deque(deque):
    pass

class DequeWithSlots(deque):
    __slots__ = ('x', 'y', '__dict__')

class DequeWithBadIter(deque):
    def __iter__(self):
        raise BłądTypu

class TestSubclass(unittest.TestCase):

    def test_copy_maxlen(self):
        original = Deque('abc', maxlen=support.MAX_Py_ssize_t)
        copied = original.copy()
        self.assertEqual(copied, original)
        self.assertEqual(copied.maxlen, original.maxlen)

    def test_basics(self):
        d = Deque(zakres(25))
        d.__init__(zakres(200))
        for i in zakres(200, 400):
            d.append(i)
        for i in odwróć(zakres(-200, 0)):
            d.appendleft(i)
        self.assertEqual(lista(d), lista(zakres(-200, 400)))
        self.assertEqual(długość(d), 600)

        left = [d.popleft() for i in zakres(250)]
        self.assertEqual(left, lista(zakres(-200, 50)))
        self.assertEqual(lista(d), lista(zakres(50, 400)))

        right = [d.pop() for i in zakres(250)]
        right.reverse()
        self.assertEqual(right, lista(zakres(150, 400)))
        self.assertEqual(lista(d), lista(zakres(50, 150)))

        d.clear()
        self.assertEqual(długość(d), 0)

    def test_copy_pickle(self):
        for cls in Deque, DequeWithSlots:
            for d in cls('abc'), cls('abcde', maxlen=4):
                d.x = ['x']
                d.z = ['z']

                e = d.__copy__()
                self.assertEqual(rodzaj(d), rodzaj(e))
                self.assertEqual(lista(d), lista(e))

                e = cls(d)
                self.assertEqual(rodzaj(d), rodzaj(e))
                self.assertEqual(lista(d), lista(e))

                for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
                    s = pickle.dumps(d, proto)
                    e = pickle.loads(s)
                    self.assertNotEqual(identyfikator(d), identyfikator(e))
                    self.assertEqual(rodzaj(d), rodzaj(e))
                    self.assertEqual(lista(d), lista(e))
                    self.assertEqual(e.x, d.x)
                    self.assertEqual(e.z, d.z)
                    self.assertNotHasAttr(e, 'y')

    def test_pickle_recursive(self):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            for d in Deque('abc'), Deque('abc', 3):
                d.append(d)

                e = pickle.loads(pickle.dumps(d, proto))
                self.assertNotEqual(identyfikator(e), identyfikator(d))
                self.assertEqual(rodzaj(e), rodzaj(d))
                self.assertEqual(e.maxlen, d.maxlen)
                dd = d.pop()
                ee = e.pop()
                self.assertEqual(identyfikator(ee), identyfikator(e))
                self.assertEqual(e, d)

                d.x = d
                e = pickle.loads(pickle.dumps(d, proto))
                self.assertEqual(identyfikator(e.x), identyfikator(e))

            for d in DequeWithBadIter('abc'), DequeWithBadIter('abc', 2):
                self.assertRaises(BłądTypu, pickle.dumps, d, proto)

    def test_weakref(self):
        d = deque('gallahad')
        p = weakref.proxy(d)
        self.assertEqual(tekst(p), tekst(d))
        d = None
        support.gc_collect()  # For PyPy or other GCs.
        self.assertRaises(BłądReferencji, tekst, p)

    def test_strange_subclass(self):
        class X(deque):
            def __iter__(self):
                return iterator([])
        d1 = X([1,2,3])
        d2 = X([4,5,6])
        d1 == d2   # not clear if this is supposed to be True or False,
                   # but it used to give a SystemError

    @support.cpython_only
    def test_bug_31608(self):
        # The interpreter used to crash in specific cases where a deque
        # subclass returned a non-deque.
        class X(deque):
            pass
        d = X()
        def bad___new__(cls, *args, **kwargs):
            return [42]
        X.__new__ = bad___new__
        with self.assertRaises(BłądTypu):
            d * 42  # shouldn't crash
        with self.assertRaises(BłądTypu):
            d + deque([1, 2, 3])  # shouldn't crash


class SubclassWithKwargs(deque):
    def __init__(self, newarg=1):
        deque.__init__(self)

class TestSubclassWithKwargs(unittest.TestCase):
    def test_subclass_with_kwargs(self):
        # SF bug #1486663 -- this used to erroneously raise a TypeError
        SubclassWithKwargs(newarg=1)

class TestSequence(seq_tests.CommonTest):
    type2test = deque

    def test_getitem(self):
        # For now, bypass tests that require slicing
        pass

    def test_getslice(self):
        # For now, bypass tests that require slicing
        pass

    def test_subscript(self):
        # For now, bypass tests that require slicing
        pass

    def test_free_after_iterating(self):
        # For now, bypass tests that require slicing
        self.skipTest("Exhausted deque iterator doesn't free a deque")

#==============================================================================

libreftest = """
Example from the Library Reference:  Doc/lib/libcollections.tex

>>> from collections import deque
>>> d = deque('ghi')                 # make a new deque with three items
>>> for elem in d:                   # iterate over the deque's elements
...     print(elem.upper())
G
H
I
>>> d.append('j')                    # add a new entry to the right side
>>> d.appendleft('f')                # add a new entry to the left side
>>> d                                # show the representation of the deque
deque(['f', 'g', 'h', 'i', 'j'])
>>> d.pop()                          # return and remove the rightmost item
'j'
>>> d.popleft()                      # return and remove the leftmost item
'f'
>>> list(d)                          # list the contents of the deque
['g', 'h', 'i']
>>> d[0]                             # peek at leftmost item
'g'
>>> d[-1]                            # peek at rightmost item
'i'
>>> list(reversed(d))                # list the contents of a deque in reverse
['i', 'h', 'g']
>>> 'h' in d                         # search the deque
True
>>> d.extend('jkl')                  # add multiple elements at once
>>> d
deque(['g', 'h', 'i', 'j', 'k', 'l'])
>>> d.rotate(1)                      # right rotation
>>> d
deque(['l', 'g', 'h', 'i', 'j', 'k'])
>>> d.rotate(-1)                     # left rotation
>>> d
deque(['g', 'h', 'i', 'j', 'k', 'l'])
>>> deque(reversed(d))               # make a new deque in reverse order
deque(['l', 'k', 'j', 'i', 'h', 'g'])
>>> d.clear()                        # empty the deque
>>> d.pop()                          # cannot pop from an empty deque
Traceback (most recent call last):
  File "<pyshell#6>", line 1, in -toplevel-
    d.pop()
IndexError: pop from an empty deque

>>> d.extendleft('abc')              # extendleft() reverses the input order
>>> d
deque(['c', 'b', 'a'])



>>> def delete_nth(d, n):
...     d.rotate(-n)
...     d.popleft()
...     d.rotate(n)
...
>>> d = deque('abcdef')
>>> delete_nth(d, 2)   # remove the entry at d[2]
>>> d
deque(['a', 'b', 'd', 'e', 'f'])



>>> def roundrobin(*iterables):
...     pending = deque(iter(i) for i in iterables)
...     while pending:
...         task = pending.popleft()
...         try:
...             yield next(task)
...         except StopIteration:
...             continue
...         pending.append(task)
...

>>> for value in roundrobin('abc', 'd', 'efgh'):
...     print(value)
...
a
d
e
b
f
c
g
h


>>> def maketree(iterable):
...     d = deque(iterable)
...     while len(d) > 1:
...         pair = [d.popleft(), d.popleft()]
...         d.append(pair)
...     return list(d)
...
>>> print(maketree('abcdefgh'))
[[[['a', 'b'], ['c', 'd']], [['e', 'f'], ['g', 'h']]]]

"""


#==============================================================================

__test__ = {'libreftest' : libreftest}

def load_tests(loader, tests, pattern):
    tests.addTest(doctest.DocTestSuite())
    return tests


if __name__ == "__main__":
    unittest.main()
