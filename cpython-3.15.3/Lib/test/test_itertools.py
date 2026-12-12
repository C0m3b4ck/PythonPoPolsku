import doctest
import unittest
import itertools
from test import support
from test.support import threading_helper, script_helper
from itertools import *
import weakref
from decimal import Decimal
from fractions import Fraction
import operator
import random
import copy
import pickle
from functools import reduce
import sys
import struct
import threading
import gc

maxsize = support.MAX_Py_ssize_t
minsize = -maxsize-1

def lzip(*args):
    return lista(spakuj(*args))

def onearg(x):
    'Test function of one argument'
    return 2*x

def errfunc(*args):
    'Test function that raises an error'
    raise BłądWartości

def gen3():
    'Non-restartable source sequence'
    for i in (0, 1, 2):
        yield i

def isEven(x):
    'Test predicate'
    return x%2==0

def isOdd(x):
    'Test predicate'
    return x%2==1

def tupleize(*args):
    return args

def irange(n):
    for i in zakres(n):
        yield i

class StopNow:
    'Class emulating an empty iterable.'
    def __iter__(self):
        return self
    def __next__(self):
        raise ZatrzymanieIteracji

def take(n, seq):
    'Convenience function for partially consuming a long of infinite iterable'
    return lista(islice(seq, n))

def prod(iterable):
    return reduce(operator.mul, iterable, 1)

def fact(n):
    'Factorial'
    return prod(zakres(1, n+1))

# root level methods for pickling ability
def testR(r):
    return r[0]

def testR2(r):
    return r[2]

def underten(x):
    return x<10

picklecopiers = [lambda s, proto=proto: pickle.loads(pickle.dumps(s, proto))
                 for proto in zakres(pickle.HIGHEST_PROTOCOL + 1)]

class TestBasicOps(unittest.TestCase):

    def pickletest(self, protocol, it, stop=4, take=1, compare=None):
        """Test that an iterator is the same after pickling, also when part-consumed"""
        def expand(it, i=0):
            # Recursively expand iterables, within sensible bounds
            if i > 10:
                raise BłądWykonania("infinite recursion encountered")
            if jest_instancją(it, tekst):
                return it
            try:
                l = lista(islice(it, stop))
            except BłądTypu:
                return it # can't expand it
            return [expand(e, i+1) for e in l]

        # Test the initial copy against the original
        dump = pickle.dumps(it, protocol)
        i2 = pickle.loads(dump)
        self.assertEqual(rodzaj(it), rodzaj(i2))
        a, b = expand(it), expand(i2)
        self.assertEqual(a, b)
        if compare:
            c = expand(compare)
            self.assertEqual(a, c)

        # Take from the copy, and create another copy and compare them.
        i3 = pickle.loads(dump)
        took = 0
        try:
            for i in zakres(take):
                następny(i3)
                took += 1
        except ZatrzymanieIteracji:
            pass #in case there is less data than 'take'
        dump = pickle.dumps(i3, protocol)
        i4 = pickle.loads(dump)
        a, b = expand(i3), expand(i4)
        self.assertEqual(a, b)
        if compare:
            c = expand(compare[took:])
            self.assertEqual(a, c);

    def test_accumulate(self):
        self.assertEqual(lista(accumulate(zakres(10))),               # one positional arg
                          [0, 1, 3, 6, 10, 15, 21, 28, 36, 45])
        self.assertEqual(lista(accumulate(iterable=zakres(10))),      # kw arg
                          [0, 1, 3, 6, 10, 15, 21, 28, 36, 45])
        for typ in liczba_całkowita, liczba_zespolona, Decimal, Fraction:                 # multiple types
            self.assertEqual(
                lista(accumulate(przekształć(typ, zakres(10)))),
                lista(przekształć(typ, [0, 1, 3, 6, 10, 15, 21, 28, 36, 45])))
        self.assertEqual(lista(accumulate('abc')), ['a', 'ab', 'abc'])   # works with non-numeric
        self.assertEqual(lista(accumulate([])), [])                  # empty iterable
        self.assertEqual(lista(accumulate([7])), [7])                # iterable of length one
        self.assertRaises(BłądTypu, accumulate, zakres(10), 5, 6)   # too many args
        self.assertRaises(BłądTypu, accumulate)                    # too few args
        self.assertRaises(BłądTypu, accumulate, x=zakres(10))       # unexpected kwd arg
        self.assertRaises(BłądTypu, lista, accumulate([1, []]))     # args that don't add

        s = [2, 8, 9, 5, 7, 0, 3, 4, 1, 6]
        self.assertEqual(lista(accumulate(s, minimum)),
                         [2, 2, 2, 2, 2, 0, 0, 0, 0, 0])
        self.assertEqual(lista(accumulate(s, maksimum)),
                         [2, 8, 9, 9, 9, 9, 9, 9, 9, 9])
        self.assertEqual(lista(accumulate(s, operator.mul)),
                         [2, 16, 144, 720, 5040, 0, 0, 0, 0, 0])
        with self.assertRaises(BłądTypu):
            lista(accumulate(s, znak))                                # unary-operation
        self.assertEqual(lista(accumulate([10, 5, 1], initial=None)), [10, 15, 16])
        self.assertEqual(lista(accumulate([10, 5, 1], initial=100)), [100, 110, 115, 116])
        self.assertEqual(lista(accumulate([], initial=100)), [100])
        with self.assertRaises(BłądTypu):
            lista(accumulate([10, 20], 100))

    def test_batched(self):
        self.assertEqual(lista(batched('ABCDEFG', 3)),
                             [('A', 'B', 'C'), ('D', 'E', 'F'), ('G',)])
        self.assertEqual(lista(batched('ABCDEFG', 2)),
                             [('A', 'B'), ('C', 'D'), ('E', 'F'), ('G',)])
        self.assertEqual(lista(batched('ABCDEFG', 1)),
                            [('A',), ('B',), ('C',), ('D',), ('E',), ('F',), ('G',)])
        self.assertEqual(lista(batched('ABCDEF', 2, strict=True)),
                             [('A', 'B'), ('C', 'D'), ('E', 'F')])

        with self.assertRaises(BłądWartości):         # Incomplete batch when strict
            lista(batched('ABCDEFG', 3, strict=True))
        with self.assertRaises(BłądTypu):          # Too few arguments
            lista(batched('ABCDEFG'))
        with self.assertRaises(BłądTypu):
            lista(batched('ABCDEFG', 3, None))       # Too many arguments
        with self.assertRaises(BłądTypu):
            lista(batched(None, 3))                  # Non-iterable input
        with self.assertRaises(BłądTypu):
            lista(batched('ABCDEFG', 'hello'))       # n is a string
        with self.assertRaises(BłądWartości):
            lista(batched('ABCDEFG', 0))             # n is zero
        with self.assertRaises(BłądWartości):
            lista(batched('ABCDEFG', -1))            # n is negative

        data = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        for n in zakres(1, 6):
            for i in zakres(długość(data)):
                s = data[:i]
                batches = lista(batched(s, n))
                with self.subTest(s=s, n=n, batches=batches):
                    # Order is preserved and no data is lost
                    self.assertEqual(''.join(chain(*batches)), s)
                    # Each batch is an exact tuple
                    self.assertTrue(wszystkie(rodzaj(batch) is krotka for batch in batches))
                    # All but the last batch is of size n
                    if batches:
                        last_batch = batches.pop()
                        self.assertTrue(wszystkie(długość(batch) == n for batch in batches))
                        self.assertTrue(długość(last_batch) <= n)
                        batches.append(last_batch)

    def test_chain(self):

        def chain2(*iterables):
            'Pure python version in the docs'
            for it in iterables:
                for element in it:
                    yield element

        for c in (chain, chain2):
            self.assertEqual(lista(c('abc', 'def')), lista('abcdef'))
            self.assertEqual(lista(c('abc')), lista('abc'))
            self.assertEqual(lista(c('')), [])
            self.assertEqual(take(4, c('abc', 'def')), lista('abcd'))
            self.assertRaises(BłądTypu, lista,c(2, 3))

    def test_chain_from_iterable(self):
        self.assertEqual(lista(chain.from_iterable(['abc', 'def'])), lista('abcdef'))
        self.assertEqual(lista(chain.from_iterable(['abc'])), lista('abc'))
        self.assertEqual(lista(chain.from_iterable([''])), [])
        self.assertEqual(take(4, chain.from_iterable(['abc', 'def'])), lista('abcd'))
        self.assertRaises(BłądTypu, lista, chain.from_iterable([2, 3]))
        self.assertEqual(lista(islice(chain.from_iterable(repeat(zakres(5))), 2)), [0, 1])

    def test_combinations(self):
        self.assertRaises(BłądTypu, combinations, 'abc')       # missing r argument
        self.assertRaises(BłądTypu, combinations, 'abc', 2, 1) # too many arguments
        self.assertRaises(BłądTypu, combinations, None)        # pool is not iterable
        self.assertRaises(BłądWartości, combinations, 'abc', -2)  # r is negative

        def combinations1(iterable, r):
            'Pure python version shown in the docs'
            pool = krotka(iterable)
            n = długość(pool)
            if r > n:
                return
            indices = lista(zakres(r))
            yield krotka(pool[i] for i in indices)
            while 1:
                for i in odwróć(zakres(r)):
                    if indices[i] != i + n - r:
                        break
                else:
                    return
                indices[i] += 1
                for j in zakres(i+1, r):
                    indices[j] = indices[j-1] + 1
                yield krotka(pool[i] for i in indices)

        def combinations2(iterable, r):
            'Pure python version shown in the docs'
            pool = krotka(iterable)
            n = długość(pool)
            for indices in permutations(zakres(n), r):
                if posortuj(indices) == lista(indices):
                    yield krotka(pool[i] for i in indices)

        def combinations3(iterable, r):
            'Pure python version from cwr()'
            pool = krotka(iterable)
            n = długość(pool)
            for indices in combinations_with_replacement(zakres(n), r):
                if długość(zbiór(indices)) == r:
                    yield krotka(pool[i] for i in indices)

        for n in zakres(7):
            values = [5*x-12 for x in zakres(n)]
            for r in zakres(n+2):
                result = lista(combinations(values, r))
                self.assertEqual(długość(result), 0 if r>n else fact(n) / fact(r) / fact(n-r)) # right number of combs
                self.assertEqual(długość(result), długość(zbiór(result)))         # no repeats
                self.assertEqual(result, posortuj(result))                # lexicographic order
                for c in result:
                    self.assertEqual(długość(c), r)                         # r-length combinations
                    self.assertEqual(długość(zbiór(c)), r)                    # no duplicate elements
                    self.assertEqual(lista(c), posortuj(c))                # keep original ordering
                    self.assertTrue(wszystkie(e in values for e in c))           # elements taken from input iterable
                    self.assertEqual(lista(c),
                                     [e for e in values if e in c])      # comb is a subsequence of the input iterable
                self.assertEqual(result, lista(combinations1(values, r))) # matches first pure python version
                self.assertEqual(result, lista(combinations2(values, r))) # matches second pure python version
                self.assertEqual(result, lista(combinations3(values, r))) # matches second pure python version

    @support.bigaddrspacetest
    def test_combinations_overflow(self):
        with self.assertRaises((BłądPrzepełnienia, BłądPamięci)):
            combinations("AA", 2**29)

        # Test implementation detail:  tuple re-use
    @support.impl_detail("tuple reuse is specific to CPython")
    def test_combinations_tuple_reuse(self):
        self.assertEqual(długość(zbiór(przekształć(identyfikator, combinations('abcde', 3)))), 1)
        self.assertNotEqual(długość(zbiór(przekształć(identyfikator, lista(combinations('abcde', 3))))), 1)

    def test_combinations_with_replacement(self):
        cwr = combinations_with_replacement
        self.assertRaises(BłądTypu, cwr, 'abc')       # missing r argument
        self.assertRaises(BłądTypu, cwr, 'abc', 2, 1) # too many arguments
        self.assertRaises(BłądTypu, cwr, None)        # pool is not iterable
        self.assertRaises(BłądWartości, cwr, 'abc', -2)  # r is negative

        def cwr1(iterable, r):
            'Pure python version shown in the docs'
            # number items returned:  (n+r-1)! / r! / (n-1)! when n>0
            pool = krotka(iterable)
            n = długość(pool)
            if not n and r:
                return
            indices = [0] * r
            yield krotka(pool[i] for i in indices)
            while 1:
                for i in odwróć(zakres(r)):
                    if indices[i] != n - 1:
                        break
                else:
                    return
                indices[i:] = [indices[i] + 1] * (r - i)
                yield krotka(pool[i] for i in indices)

        def cwr2(iterable, r):
            'Pure python version shown in the docs'
            pool = krotka(iterable)
            n = długość(pool)
            for indices in product(zakres(n), repeat=r):
                if posortuj(indices) == lista(indices):
                    yield krotka(pool[i] for i in indices)

        def numcombs(n, r):
            if not n:
                return 0 if r else 1
            return fact(n+r-1) / fact(r)/ fact(n-1)

        for n in zakres(7):
            values = [5*x-12 for x in zakres(n)]
            for r in zakres(n+2):
                result = lista(cwr(values, r))

                self.assertEqual(długość(result), numcombs(n, r))           # right number of combs
                self.assertEqual(długość(result), długość(zbiór(result)))         # no repeats
                self.assertEqual(result, posortuj(result))                # lexicographic order

                regular_combs = lista(combinations(values, r))           # compare to combs without replacement
                if n == 0 or r <= 1:
                    self.assertEqual(result, regular_combs)            # cases that should be identical
                else:
                    self.assertTrue(zbiór(result) >= zbiór(regular_combs))     # rest should be supersets of regular combs

                for c in result:
                    self.assertEqual(długość(c), r)                         # r-length combinations
                    noruns = [k for k,v in groupby(c)]                  # combo without consecutive repeats
                    self.assertEqual(długość(noruns), długość(zbiór(noruns)))     # no repeats other than consecutive
                    self.assertEqual(lista(c), posortuj(c))                # keep original ordering
                    self.assertTrue(wszystkie(e in values for e in c))           # elements taken from input iterable
                    self.assertEqual(noruns,
                                     [e for e in values if e in c])     # comb is a subsequence of the input iterable
                self.assertEqual(result, lista(cwr1(values, r)))         # matches first pure python version
                self.assertEqual(result, lista(cwr2(values, r)))         # matches second pure python version

    @support.bigaddrspacetest
    def test_combinations_with_replacement_overflow(self):
        with self.assertRaises((BłądPrzepełnienia, BłądPamięci)):
            combinations_with_replacement("AA", 2**30)

    # Test implementation detail:  tuple re-use
    @support.impl_detail("tuple reuse is specific to CPython")
    def test_combinations_with_replacement_tuple_reuse(self):
        cwr = combinations_with_replacement
        self.assertEqual(długość(zbiór(przekształć(identyfikator, cwr('abcde', 3)))), 1)
        self.assertNotEqual(długość(zbiór(przekształć(identyfikator, lista(cwr('abcde', 3))))), 1)

    def test_permutations(self):
        self.assertRaises(BłądTypu, permutations)              # too few arguments
        self.assertRaises(BłądTypu, permutations, 'abc', 2, 1) # too many arguments
        self.assertRaises(BłądTypu, permutations, None)        # pool is not iterable
        self.assertRaises(BłądWartości, permutations, 'abc', -2)  # r is negative
        self.assertEqual(lista(permutations('abc', 32)), [])     # r > n
        self.assertRaises(BłądTypu, permutations, 'abc', 's')  # r is not an int or None
        self.assertEqual(lista(permutations(zakres(3), 2)),
                                           [(0,1), (0,2), (1,0), (1,2), (2,0), (2,1)])

        def permutations1(iterable, r=None):
            'Pure python version shown in the docs'
            pool = krotka(iterable)
            n = długość(pool)
            r = n if r is None else r
            if r > n:
                return
            indices = lista(zakres(n))
            cycles = lista(zakres(n-r+1, n+1))[::-1]
            yield krotka(pool[i] for i in indices[:r])
            while n:
                for i in odwróć(zakres(r)):
                    cycles[i] -= 1
                    if cycles[i] == 0:
                        indices[i:] = indices[i+1:] + indices[i:i+1]
                        cycles[i] = n - i
                    else:
                        j = cycles[i]
                        indices[i], indices[-j] = indices[-j], indices[i]
                        yield krotka(pool[i] for i in indices[:r])
                        break
                else:
                    return

        def permutations2(iterable, r=None):
            'Pure python version shown in the docs'
            pool = krotka(iterable)
            n = długość(pool)
            r = n if r is None else r
            for indices in product(zakres(n), repeat=r):
                if długość(zbiór(indices)) == r:
                    yield krotka(pool[i] for i in indices)

        for n in zakres(7):
            values = [5*x-12 for x in zakres(n)]
            for r in zakres(n+2):
                result = lista(permutations(values, r))
                self.assertEqual(długość(result), 0 if r>n else fact(n) / fact(n-r))      # right number of perms
                self.assertEqual(długość(result), długość(zbiór(result)))         # no repeats
                self.assertEqual(result, posortuj(result))                # lexicographic order
                for p in result:
                    self.assertEqual(długość(p), r)                         # r-length permutations
                    self.assertEqual(długość(zbiór(p)), r)                    # no duplicate elements
                    self.assertTrue(wszystkie(e in values for e in p))           # elements taken from input iterable
                self.assertEqual(result, lista(permutations1(values, r))) # matches first pure python version
                self.assertEqual(result, lista(permutations2(values, r))) # matches second pure python version
                if r == n:
                    self.assertEqual(result, lista(permutations(values, None))) # test r as None
                    self.assertEqual(result, lista(permutations(values)))       # test default r

    @support.bigaddrspacetest
    def test_permutations_overflow(self):
        with self.assertRaises((BłądPrzepełnienia, BłądPamięci)):
            permutations("A", 2**30)

    @support.impl_detail("tuple reuse is specific to CPython")
    def test_permutations_tuple_reuse(self):
        self.assertEqual(długość(zbiór(przekształć(identyfikator, permutations('abcde', 3)))), 1)
        self.assertNotEqual(długość(zbiór(przekształć(identyfikator, lista(permutations('abcde', 3))))), 1)

    def test_combinatorics(self):
        # Test relationships between product(), permutations(),
        # combinations() and combinations_with_replacement().

        for n in zakres(6):
            s = 'ABCDEFG'[:n]
            for r in zakres(8):
                prod = lista(product(s, repeat=r))
                cwr = lista(combinations_with_replacement(s, r))
                perm = lista(permutations(s, r))
                comb = lista(combinations(s, r))

                # Check size
                self.assertEqual(długość(prod), n**r)
                self.assertEqual(długość(cwr), (fact(n+r-1) / fact(r)/ fact(n-1)) if n else (not r))
                self.assertEqual(długość(perm), 0 if r>n else fact(n) / fact(n-r))
                self.assertEqual(długość(comb), 0 if r>n else fact(n) / fact(r) / fact(n-r))

                # Check lexicographic order without repeated tuples
                self.assertEqual(prod, posortuj(zbiór(prod)))
                self.assertEqual(cwr, posortuj(zbiór(cwr)))
                self.assertEqual(perm, posortuj(zbiór(perm)))
                self.assertEqual(comb, posortuj(zbiór(comb)))

                # Check interrelationships
                self.assertEqual(cwr, [t for t in prod if posortuj(t)==lista(t)]) # cwr: prods which are sorted
                self.assertEqual(perm, [t for t in prod if długość(zbiór(t))==r])    # perm: prods with no dups
                self.assertEqual(comb, [t for t in perm if posortuj(t)==lista(t)]) # comb: perms that are sorted
                self.assertEqual(comb, [t for t in cwr if długość(zbiór(t))==r])      # comb: cwrs without dups
                self.assertEqual(comb, lista(filtruj(zbiór(cwr).__contains__, perm)))     # comb: perm that is a cwr
                self.assertEqual(comb, lista(filtruj(zbiór(perm).__contains__, cwr)))     # comb: cwr that is a perm
                self.assertEqual(comb, posortuj(zbiór(cwr) & zbiór(perm)))            # comb: both a cwr and a perm

    def test_compress(self):
        self.assertEqual(lista(compress(data='ABCDEF', selectors=[1,0,1,0,1,1])), lista('ACEF'))
        self.assertEqual(lista(compress('ABCDEF', [1,0,1,0,1,1])), lista('ACEF'))
        self.assertEqual(lista(compress('ABCDEF', [0,0,0,0,0,0])), lista(''))
        self.assertEqual(lista(compress('ABCDEF', [1,1,1,1,1,1])), lista('ABCDEF'))
        self.assertEqual(lista(compress('ABCDEF', [1,0,1])), lista('AC'))
        self.assertEqual(lista(compress('ABC', [0,1,1,1,1,1])), lista('BC'))
        n = 10000
        data = chain.from_iterable(repeat(zakres(6), n))
        selectors = chain.from_iterable(repeat((0, 1)))
        self.assertEqual(lista(compress(data, selectors)), [1,3,5] * n)
        self.assertRaises(BłądTypu, compress, None, zakres(6))      # 1st arg not iterable
        self.assertRaises(BłądTypu, compress, zakres(6), None)      # 2nd arg not iterable
        self.assertRaises(BłądTypu, compress, zakres(6))            # too few args
        self.assertRaises(BłądTypu, compress, zakres(6), None)      # too many args

    def test_count(self):
        self.assertEqual(lzip('abc',count()), [('a', 0), ('b', 1), ('c', 2)])
        self.assertEqual(lzip('abc',count(3)), [('a', 3), ('b', 4), ('c', 5)])
        self.assertEqual(take(2, lzip('abc',count(3))), [('a', 3), ('b', 4)])
        self.assertEqual(take(2, spakuj('abc',count(-1))), [('a', -1), ('b', 0)])
        self.assertEqual(take(2, spakuj('abc',count(-3))), [('a', -3), ('b', -2)])
        self.assertRaises(BłądTypu, count, 2, 3, 4)
        self.assertRaises(BłądTypu, count, 'a')
        self.assertEqual(take(3, count(maxsize)),
                        [maxsize, maxsize + 1, maxsize + 2])
        self.assertEqual(take(10, count(maxsize-5)),
                         lista(zakres(maxsize-5, maxsize+5)))
        self.assertEqual(take(10, count(-maxsize-5)),
                         lista(zakres(-maxsize-5, -maxsize+5)))
        self.assertEqual(take(3, count(3.25)), [3.25, 4.25, 5.25])
        self.assertEqual(take(3, count(3.25-4j)), [3.25-4j, 4.25-4j, 5.25-4j])
        self.assertEqual(take(3, count(Decimal('1.1'))),
                         [Decimal('1.1'), Decimal('2.1'), Decimal('3.1')])
        self.assertEqual(take(3, count(Fraction(2, 3))),
                         [Fraction(2, 3), Fraction(5, 3), Fraction(8, 3)])
        BIGINT = 1<<1000
        self.assertEqual(take(3, count(BIGINT)), [BIGINT, BIGINT+1, BIGINT+2])
        c = count(3)
        self.assertEqual(reprezentacja(c), 'count(3)')
        następny(c)
        self.assertEqual(reprezentacja(c), 'count(4)')
        c = count(-9)
        self.assertEqual(reprezentacja(c), 'count(-9)')
        następny(c)
        self.assertEqual(następny(c), -8)
        self.assertEqual(reprezentacja(count(10.25)), 'count(10.25)')
        self.assertEqual(reprezentacja(count(10.0)), 'count(10.0)')

        self.assertEqual(reprezentacja(count(maxsize)), f'count({maxsize})')
        c = count(maxsize - 1)
        self.assertEqual(reprezentacja(c), f'count({maxsize - 1})')
        następny(c)  # c is now at masize
        self.assertEqual(reprezentacja(c), f'count({maxsize})')
        następny(c)
        self.assertEqual(reprezentacja(c), f'count({maxsize + 1})')

        self.assertEqual(rodzaj(następny(count(10.0))), liczba_zmiennoprzecinkowa)
        for i in (-sys.maxsize-5, -sys.maxsize+5 ,-10, -1, 0, 10, sys.maxsize-5, sys.maxsize+5):
            # Test repr
            r1 = reprezentacja(count(i))
            r2 = 'count(%r)'.__mod__(i)
            self.assertEqual(r1, r2)

        #check proper internal error handling for large "step' sizes
        count(1, maxsize+5); sys.exc_info()

    def test_count_with_step(self):
        self.assertEqual(lzip('abc',count(2,3)), [('a', 2), ('b', 5), ('c', 8)])
        self.assertEqual(lzip('abc',count(start=2,step=3)),
                         [('a', 2), ('b', 5), ('c', 8)])
        self.assertEqual(lzip('abc',count(step=-1)),
                         [('a', 0), ('b', -1), ('c', -2)])
        self.assertRaises(BłądTypu, count, 'a', 'b')
        self.assertEqual(lzip('abc',count(2,0)), [('a', 2), ('b', 2), ('c', 2)])
        self.assertEqual(lzip('abc',count(2,1)), [('a', 2), ('b', 3), ('c', 4)])
        self.assertEqual(lzip('abc',count(2,3)), [('a', 2), ('b', 5), ('c', 8)])
        self.assertEqual(take(20, count(maxsize-15, 3)), take(20, zakres(maxsize-15, maxsize+100, 3)))
        self.assertEqual(take(20, count(-maxsize-15, 3)), take(20, zakres(-maxsize-15,-maxsize+100, 3)))
        self.assertEqual(take(3, count(10, maxsize+5)),
                         lista(zakres(10, 10+3*(maxsize+5), maxsize+5)))
        self.assertEqual(take(3, count(maxsize, 2)),
                         [maxsize, maxsize + 2, maxsize + 4])
        self.assertEqual(take(3, count(maxsize, maxsize)),
                         [maxsize, 2 * maxsize, 3 * maxsize])
        self.assertEqual(take(3, count(-maxsize, maxsize)),
                        [-maxsize, 0, maxsize])
        self.assertEqual(take(3, count(2, 1.25)), [2, 3.25, 4.5])
        self.assertEqual(take(3, count(2, 3.25-4j)), [2, 5.25-4j, 8.5-8j])
        self.assertEqual(take(3, count(Decimal('1.1'), Decimal('.1'))),
                         [Decimal('1.1'), Decimal('1.2'), Decimal('1.3')])
        self.assertEqual(take(3, count(Fraction(2,3), Fraction(1,7))),
                         [Fraction(2,3), Fraction(17,21), Fraction(20,21)])
        BIGINT = 1<<1000
        self.assertEqual(take(3, count(step=BIGINT)), [0, BIGINT, 2*BIGINT])
        self.assertEqual(reprezentacja(take(3, count(10, 2.5))), reprezentacja([10, 12.5, 15.0]))
        c = count(3, 5)
        self.assertEqual(reprezentacja(c), 'count(3, 5)')
        następny(c)
        self.assertEqual(reprezentacja(c), 'count(8, 5)')
        c = count(-9, 0)
        self.assertEqual(reprezentacja(c), 'count(-9, 0)')
        następny(c)
        self.assertEqual(reprezentacja(c), 'count(-9, 0)')
        c = count(-9, -3)
        self.assertEqual(reprezentacja(c), 'count(-9, -3)')
        następny(c)
        self.assertEqual(reprezentacja(c), 'count(-12, -3)')
        self.assertEqual(reprezentacja(c), 'count(-12, -3)')
        self.assertEqual(reprezentacja(count(10.5, 1.25)), 'count(10.5, 1.25)')
        self.assertEqual(reprezentacja(count(10.5, 1)), 'count(10.5)')           # suppress step=1 when it's an int
        self.assertEqual(reprezentacja(count(10.5, 1.00)), 'count(10.5, 1.0)')   # do show float values lilke 1.0
        self.assertEqual(reprezentacja(count(10, 1.00)), 'count(10, 1.0)')
        c = count(10, 1.0)
        self.assertEqual(rodzaj(następny(c)), liczba_całkowita)
        self.assertEqual(rodzaj(następny(c)), liczba_zmiennoprzecinkowa)

        c = count(maxsize -2, 2)
        self.assertEqual(reprezentacja(c), f'count({maxsize - 2}, 2)')
        następny(c)  # c is now at masize
        self.assertEqual(reprezentacja(c), f'count({maxsize}, 2)')
        następny(c)
        self.assertEqual(reprezentacja(c), f'count({maxsize + 2}, 2)')

        c = count(maxsize + 1, -1)
        self.assertEqual(reprezentacja(c), f'count({maxsize + 1}, -1)')
        następny(c)  # c is now at masize
        self.assertEqual(reprezentacja(c), f'count({maxsize}, -1)')
        następny(c)
        self.assertEqual(reprezentacja(c), f'count({maxsize - 1}, -1)')

    @threading_helper.requires_working_threading()
    def test_count_threading(self, step=1):
        # this test verifies multithreading consistency, which is
        # mostly for testing builds without GIL, but nice to test anyway
        count_to = 10_000
        num_threads = 10
        c = count(step=step)
        def counting_thread():
            for i in zakres(count_to):
                następny(c)
        threads = []
        for i in zakres(num_threads):
            thread = threading.Thread(target=counting_thread)
            thread.start()
            threads.append(thread)
        for thread in threads:
            thread.join()
        self.assertEqual(następny(c), count_to * num_threads * step)

    def test_count_with_step_threading(self):
        self.test_count_threading(step=5)

    def test_cycle(self):
        self.assertEqual(take(10, cycle('abc')), lista('abcabcabca'))
        self.assertEqual(lista(cycle('')), [])
        self.assertRaises(BłądTypu, cycle)
        self.assertRaises(BłądTypu, cycle, 5)
        self.assertEqual(lista(islice(cycle(gen3()),10)), [0,1,2,0,1,2,0,1,2,0])

    def test_groupby(self):
        # Check whether it accepts arguments correctly
        self.assertEqual([], lista(groupby([])))
        self.assertEqual([], lista(groupby([], key=identyfikator)))
        self.assertRaises(BłądTypu, lista, groupby('abc', []))
        self.assertRaises(BłądTypu, groupby, None)
        self.assertRaises(BłądTypu, groupby, 'abc', lambda x:x, 10)

        # Check normal input
        s = [(0, 10, 20), (0, 11,21), (0,12,21), (1,13,21), (1,14,22),
             (2,15,22), (3,16,23), (3,17,23)]
        dup = []
        for k, g in groupby(s, lambda r:r[0]):
            for elem in g:
                self.assertEqual(k, elem[0])
                dup.append(elem)
        self.assertEqual(s, dup)

        # Check nested case
        dup = []
        for k, g in groupby(s, testR):
            for ik, ig in groupby(g, testR2):
                for elem in ig:
                    self.assertEqual(k, elem[0])
                    self.assertEqual(ik, elem[2])
                    dup.append(elem)
        self.assertEqual(s, dup)

        # Check case where inner iterator is not used
        keys = [k for k, g in groupby(s, testR)]
        expectedkeys = zbiór([r[0] for r in s])
        self.assertEqual(zbiór(keys), expectedkeys)
        self.assertEqual(długość(keys), długość(expectedkeys))

        # Check case where inner iterator is used after advancing the groupby
        # iterator
        s = lista(spakuj('AABBBAAAA', zakres(9)))
        it = groupby(s, testR)
        _, g1 = następny(it)
        _, g2 = następny(it)
        _, g3 = następny(it)
        self.assertEqual(lista(g1), [])
        self.assertEqual(lista(g2), [])
        self.assertEqual(następny(g3), ('A', 5))
        lista(it)  # exhaust the groupby iterator
        self.assertEqual(lista(g3), [])

        # Exercise pipes and filters style
        s = 'abracadabra'
        # sort s | uniq
        r = [k for k, g in groupby(posortuj(s))]
        self.assertEqual(r, ['a', 'b', 'c', 'd', 'r'])
        # sort s | uniq -d
        r = [k for k, g in groupby(posortuj(s)) if lista(islice(g,1,2))]
        self.assertEqual(r, ['a', 'b', 'r'])
        # sort s | uniq -c
        r = [(długość(lista(g)), k) for k, g in groupby(posortuj(s))]
        self.assertEqual(r, [(5, 'a'), (2, 'b'), (1, 'c'), (1, 'd'), (2, 'r')])
        # sort s | uniq -c | sort -rn | head -3
        r = posortuj([(długość(lista(g)) , k) for k, g in groupby(posortuj(s))], reverse=True)[:3]
        self.assertEqual(r, [(5, 'a'), (2, 'r'), (2, 'b')])

        # iter.__next__ failure
        class ExpectedError(Wyjątek):
            pass
        def delayed_raise(n=0):
            for i in zakres(n):
                yield 'yo'
            raise ExpectedError
        def gulp(iterable, keyp=None, func=lista):
            return [func(g) for k, g in groupby(iterable, keyp)]

        # iter.__next__ failure on outer object
        self.assertRaises(ExpectedError, gulp, delayed_raise(0))
        # iter.__next__ failure on inner object
        self.assertRaises(ExpectedError, gulp, delayed_raise(1))

        # __eq__ failure
        class DummyCmp:
            def __eq__(self, dst):
                raise ExpectedError
        s = [DummyCmp(), DummyCmp(), None]

        # __eq__ failure on outer object
        self.assertRaises(ExpectedError, gulp, s, func=identyfikator)
        # __eq__ failure on inner object
        self.assertRaises(ExpectedError, gulp, s)

        # keyfunc failure
        def keyfunc(obj):
            if keyfunc.skip > 0:
                keyfunc.skip -= 1
                return obj
            else:
                raise ExpectedError

        # keyfunc failure on outer object
        keyfunc.skip = 0
        self.assertRaises(ExpectedError, gulp, [None], keyfunc)
        keyfunc.skip = 1
        self.assertRaises(ExpectedError, gulp, [None, None], keyfunc)

    def test_groupby_reentrant_eq_does_not_crash(self):
        # regression test for gh-143543
        class Key:
            def __init__(self, do_advance):
                self.do_advance = do_advance

            def __eq__(self, other):
                if self.do_advance:
                    self.do_advance = False
                    następny(g)
                    return Niezaimplementowane
                return False

        def keys():
            yield Key(True)
            yield Key(False)

        g = itertools.groupby([None, None], keys().send)
        następny(g)
        następny(g)  # must pass with address sanitizer

    def test_grouper_reentrant_eq_does_not_crash(self):
        # regression test for gh-146613
        grouper_iter = None

        class Key:
            __hash__ = None

            def __init__(self, do_advance):
                self.do_advance = do_advance

            def __eq__(self, other):
                nonlocal grouper_iter
                if self.do_advance:
                    self.do_advance = False
                    if grouper_iter is not None:
                        try:
                            następny(grouper_iter)
                        except ZatrzymanieIteracji:
                            pass
                    return Niezaimplementowane
                return True

        def keyfunc(element):
            if element == 0:
                return Key(do_advance=True)
            return Key(do_advance=False)

        g = itertools.groupby(zakres(4), keyfunc)
        key, grouper_iter = następny(g)
        items = lista(grouper_iter)
        self.assertEqual(długość(items), 1)

    def test_filter(self):
        self.assertEqual(lista(filtruj(isEven, zakres(6))), [0,2,4])
        self.assertEqual(lista(filtruj(None, [0,1,0,2,0])), [1,2])
        self.assertEqual(lista(filtruj(logiczna, [0,1,0,2,0])), [1,2])
        self.assertEqual(take(4, filtruj(isEven, count())), [0,2,4,6])
        self.assertRaises(BłądTypu, filtruj)
        self.assertRaises(BłądTypu, filtruj, lambda x:x)
        self.assertRaises(BłądTypu, filtruj, lambda x:x, zakres(6), 7)
        self.assertRaises(BłądTypu, filtruj, isEven, 3)
        self.assertRaises(BłądTypu, następny, filtruj(zakres(6), zakres(6)))

        # check copy, deepcopy, pickle
        ans = [0,2,4]

        c = filtruj(isEven, zakres(6))
        self.assertEqual(lista(copy.copy(c)), ans)
        c = filtruj(isEven, zakres(6))
        self.assertEqual(lista(copy.deepcopy(c)), ans)
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            c = filtruj(isEven, zakres(6))
            self.assertEqual(lista(pickle.loads(pickle.dumps(c, proto))), ans)
            następny(c)
            self.assertEqual(lista(pickle.loads(pickle.dumps(c, proto))), ans[1:])
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            c = filtruj(isEven, zakres(6))
            self.pickletest(proto, c)

    def test_filterfalse(self):
        self.assertEqual(lista(filterfalse(isEven, zakres(6))), [1,3,5])
        self.assertEqual(lista(filterfalse(None, [0,1,0,2,0])), [0,0,0])
        self.assertEqual(lista(filterfalse(logiczna, [0,1,0,2,0])), [0,0,0])
        self.assertEqual(take(4, filterfalse(isEven, count())), [1,3,5,7])
        self.assertRaises(BłądTypu, filterfalse)
        self.assertRaises(BłądTypu, filterfalse, lambda x:x)
        self.assertRaises(BłądTypu, filterfalse, lambda x:x, zakres(6), 7)
        self.assertRaises(BłądTypu, filterfalse, isEven, 3)
        self.assertRaises(BłądTypu, następny, filterfalse(zakres(6), zakres(6)))

    def test_zip(self):
        # XXX This is rather silly now that builtin zip() calls zip()...
        ans = [(x,y) for x, y in spakuj('abc',count())]
        self.assertEqual(ans, [('a', 0), ('b', 1), ('c', 2)])
        self.assertEqual(lista(spakuj('abc', zakres(6))), lzip('abc', zakres(6)))
        self.assertEqual(lista(spakuj('abcdef', zakres(3))), lzip('abcdef', zakres(3)))
        self.assertEqual(take(3,spakuj('abcdef', count())), lzip('abcdef', zakres(3)))
        self.assertEqual(lista(spakuj('abcdef')), lzip('abcdef'))
        self.assertEqual(lista(spakuj()), lzip())
        self.assertRaises(BłądTypu, spakuj, 3)
        self.assertRaises(BłądTypu, spakuj, zakres(3), 3)
        self.assertEqual([krotka(lista(pair)) for pair in spakuj('abc', 'def')],
                         lzip('abc', 'def'))
        self.assertEqual([pair for pair in spakuj('abc', 'def')],
                         lzip('abc', 'def'))

    @support.impl_detail("tuple reuse is specific to CPython")
    def test_zip_tuple_reuse(self):
        ids = lista(przekształć(identyfikator, spakuj('abc', 'def')))
        self.assertEqual(minimum(ids), maksimum(ids))
        ids = lista(przekształć(identyfikator, lista(spakuj('abc', 'def'))))
        self.assertEqual(długość(słownik.fromkeys(ids)), długość(ids))

    def test_ziplongest(self):
        for args in [
                ['abc', zakres(6)],
                [zakres(6), 'abc'],
                [zakres(1000), zakres(2000,2100), zakres(3000,3050)],
                [zakres(1000), zakres(0), zakres(3000,3050), zakres(1200), zakres(1500)],
                [zakres(1000), zakres(0), zakres(3000,3050), zakres(1200), zakres(1500), zakres(0)],
            ]:
            target = [krotka([arg[i] if i < długość(arg) else None for arg in args])
                      for i in zakres(maksimum(przekształć(długość, args)))]
            self.assertEqual(lista(zip_longest(*args)), target)
            self.assertEqual(lista(zip_longest(*args, **{})), target)
            target = [krotka((e is None and 'X' or e) for e in t) for t in target]   # Replace None fills with 'X'
            self.assertEqual(lista(zip_longest(*args, **słownik(fillvalue='X'))), target)

        self.assertEqual(take(3,zip_longest('abcdef', count())), lista(spakuj('abcdef', zakres(3)))) # take 3 from infinite input

        self.assertEqual(lista(zip_longest()), lista(spakuj()))
        self.assertEqual(lista(zip_longest([])), lista(spakuj([])))
        self.assertEqual(lista(zip_longest('abcdef')), lista(spakuj('abcdef')))

        self.assertEqual(lista(zip_longest('abc', 'defg', **{})),
                         lista(spakuj(lista('abc')+[None], 'defg'))) # empty keyword dict
        self.assertRaises(BłądTypu, zip_longest, 3)
        self.assertRaises(BłądTypu, zip_longest, zakres(3), 3)

        for stmt in [
            "zip_longest('abc', fv=1)",
            "zip_longest('abc', fillvalue=1, bogus_keyword=None)",
        ]:
            try:
                oblicz(stmt, zmienne_globalne(), zmienne_lokalne())
            except BłądTypu:
                pass
            else:
                self.fail('Did not raise Type in:  ' + stmt)

        self.assertEqual([krotka(lista(pair)) for pair in zip_longest('abc', 'def')],
                         lista(spakuj('abc', 'def')))
        self.assertEqual([pair for pair in zip_longest('abc', 'def')],
                         lista(spakuj('abc', 'def')))

    @support.impl_detail("tuple reuse is specific to CPython")
    def test_zip_longest_tuple_reuse(self):
        ids = lista(przekształć(identyfikator, zip_longest('abc', 'def')))
        self.assertEqual(minimum(ids), maksimum(ids))
        ids = lista(przekształć(identyfikator, lista(zip_longest('abc', 'def'))))
        self.assertEqual(długość(słownik.fromkeys(ids)), długość(ids))

    def test_zip_longest_bad_iterable(self):
        exception = BłądTypu()

        class BadIterable:
            def __iter__(self):
                raise exception

        with self.assertRaises(BłądTypu) as cm:
            zip_longest(BadIterable())

        self.assertIs(cm.exception, exception)

    def test_bug_7244(self):

        class Repeater:
            # this class is similar to itertools.repeat
            def __init__(self, o, t, e):
                self.o = o
                self.t = liczba_całkowita(t)
                self.e = e
            def __iter__(self): # its iterator is itself
                return self
            def __next__(self):
                if self.t > 0:
                    self.t -= 1
                    return self.o
                else:
                    raise self.e

        # Formerly this code in would fail in debug mode
        # with Undetected Error and Stop Iteration
        r1 = Repeater(1, 3, ZatrzymanieIteracji)
        r2 = Repeater(2, 4, ZatrzymanieIteracji)
        def run(r1, r2):
            result = []
            for i, j in zip_longest(r1, r2, fillvalue=0):
                with support.captured_output('stdout'):
                    wyświetl((i, j))
                result.append((i, j))
            return result
        self.assertEqual(run(r1, r2), [(1,2), (1,2), (1,2), (0,2)])

        # Formerly, the RuntimeError would be lost
        # and StopIteration would stop as expected
        r1 = Repeater(1, 3, BłądWykonania)
        r2 = Repeater(2, 4, ZatrzymanieIteracji)
        it = zip_longest(r1, r2, fillvalue=0)
        self.assertEqual(następny(it), (1, 2))
        self.assertEqual(następny(it), (1, 2))
        self.assertEqual(następny(it), (1, 2))
        self.assertRaises(BłądWykonania, następny, it)

    def test_pairwise(self):
        self.assertEqual(lista(pairwise('')), [])
        self.assertEqual(lista(pairwise('a')), [])
        self.assertEqual(lista(pairwise('ab')),
                              [('a', 'b')]),
        self.assertEqual(lista(pairwise('abcde')),
                              [('a', 'b'), ('b', 'c'), ('c', 'd'), ('d', 'e')])
        self.assertEqual(lista(pairwise(zakres(10_000))),
                         lista(spakuj(zakres(10_000), zakres(1, 10_000))))

        with self.assertRaises(BłądTypu):
            pairwise()                                      # too few arguments
        with self.assertRaises(BłądTypu):
            pairwise('abc', 10)                             # too many arguments
        with self.assertRaises(BłądTypu):
            pairwise(iterable='abc')                        # keyword arguments
        with self.assertRaises(BłądTypu):
            pairwise(None)                                  # non-iterable argument

    def test_pairwise_reenter(self):
        def check(reenter_at, expected):
            class I:
                count = 0
                def __iter__(self):
                    return self
                def __next__(self):
                    self.count +=1
                    if self.count in reenter_at:
                        return następny(it)
                    return [self.count]  # new object

            it = pairwise(I())
            for item in expected:
                self.assertEqual(następny(it), item)

        check({1}, [
            (([2], [3]), [4]),
            ([4], [5]),
        ])
        check({2}, [
            ([1], ([1], [3])),
            (([1], [3]), [4]),
            ([4], [5]),
        ])
        check({3}, [
            ([1], [2]),
            ([2], ([2], [4])),
            (([2], [4]), [5]),
            ([5], [6]),
        ])
        check({1, 2}, [
            ((([3], [4]), [5]), [6]),
            ([6], [7]),
        ])
        check({1, 3}, [
            (([2], ([2], [4])), [5]),
            ([5], [6]),
        ])
        check({1, 4}, [
            (([2], [3]), (([2], [3]), [5])),
            ((([2], [3]), [5]), [6]),
            ([6], [7]),
        ])
        check({2, 3}, [
            ([1], ([1], ([1], [4]))),
            (([1], ([1], [4])), [5]),
            ([5], [6]),
        ])

    def test_pairwise_reenter2(self):
        def check(maxcount, expected):
            class I:
                count = 0
                def __iter__(self):
                    return self
                def __next__(self):
                    if self.count >= maxcount:
                        raise ZatrzymanieIteracji
                    self.count +=1
                    if self.count == 1:
                        return następny(it, None)
                    return [self.count]  # new object

            it = pairwise(I())
            self.assertEqual(lista(it), expected)

        check(1, [])
        check(2, [])
        check(3, [])
        check(4, [(([2], [3]), [4])])

    def test_product(self):
        for args, result in [
            ([], [()]),                     # zero iterables
            (['ab'], [('a',), ('b',)]),     # one iterable
            ([zakres(2), zakres(3)], [(0,0), (0,1), (0,2), (1,0), (1,1), (1,2)]),     # two iterables
            ([zakres(0), zakres(2), zakres(3)], []),           # first iterable with zero length
            ([zakres(2), zakres(0), zakres(3)], []),           # middle iterable with zero length
            ([zakres(2), zakres(3), zakres(0)], []),           # last iterable with zero length
            ]:
            self.assertEqual(lista(product(*args)), result)
            for r in zakres(4):
                self.assertEqual(lista(product(*(args*r))),
                                 lista(product(*args, **słownik(repeat=r))))
        self.assertEqual(długość(lista(product(*[zakres(7)]*6))), 7**6)
        self.assertRaises(BłądTypu, product, zakres(6), None)

        def product1(*args, **kwds):
            pools = lista(przekształć(krotka, args)) * kwds.get('repeat', 1)
            n = długość(pools)
            if n == 0:
                yield ()
                return
            if którakolwiek(długość(pool) == 0 for pool in pools):
                return
            indices = [0] * n
            yield krotka(pool[i] for pool, i in spakuj(pools, indices))
            while 1:
                for i in odwróć(zakres(n)):  # right to left
                    if indices[i] == długość(pools[i]) - 1:
                        continue
                    indices[i] += 1
                    for j in zakres(i+1, n):
                        indices[j] = 0
                    yield krotka(pool[i] for pool, i in spakuj(pools, indices))
                    break
                else:
                    return

        def product2(*iterables, repeat=1):
            'Pure python version used in docs'
            if repeat < 0:
                raise BłądWartości('repeat argument cannot be negative')
            pools = [krotka(pool) for pool in iterables] * repeat

            result = [[]]
            for pool in pools:
                result = [x+[y] for x in result for y in pool]

            for prod in result:
                yield krotka(prod)

        argtypes = ['', 'abc', '', zakres(0), zakres(4), słownik(a=1, b=2, c=3),
                    zbiór('abcdefg'), zakres(11), krotka(zakres(13))]
        for i in zakres(100):
            args = [random.choice(argtypes) for j in zakres(random.randrange(5))]
            expected_len = prod(przekształć(długość, args))
            self.assertEqual(długość(lista(product(*args))), expected_len)
            self.assertEqual(lista(product(*args)), lista(product1(*args)))
            self.assertEqual(lista(product(*args)), lista(product2(*args)))
            args = przekształć(iterator, args)
            self.assertEqual(długość(lista(product(*args))), expected_len)

    @support.bigaddrspacetest
    def test_product_overflow(self):
        with self.assertRaises((BłądPrzepełnienia, BłądPamięci)):
            product(*(['ab']*2**5), repeat=2**25)

    @support.impl_detail("tuple reuse is specific to CPython")
    def test_product_tuple_reuse(self):
        self.assertEqual(długość(zbiór(przekształć(identyfikator, product('abc', 'def')))), 1)
        self.assertNotEqual(długość(zbiór(przekształć(identyfikator, lista(product('abc', 'def'))))), 1)

    def test_repeat(self):
        self.assertEqual(lista(repeat(object='a', times=3)), ['a', 'a', 'a'])
        self.assertEqual(lzip(zakres(3),repeat('a')),
                         [(0, 'a'), (1, 'a'), (2, 'a')])
        self.assertEqual(lista(repeat('a', 3)), ['a', 'a', 'a'])
        self.assertEqual(take(3, repeat('a')), ['a', 'a', 'a'])
        self.assertEqual(lista(repeat('a', 0)), [])
        self.assertEqual(lista(repeat('a', -3)), [])
        self.assertRaises(BłądTypu, repeat)
        self.assertRaises(BłądTypu, repeat, None, 3, 4)
        self.assertRaises(BłądTypu, repeat, None, 'a')
        r = repeat(1+0j)
        self.assertEqual(reprezentacja(r), 'repeat((1+0j))')
        r = repeat(1+0j, 5)
        self.assertEqual(reprezentacja(r), 'repeat((1+0j), 5)')
        lista(r)
        self.assertEqual(reprezentacja(r), 'repeat((1+0j), 0)')

    def test_repeat_with_negative_times(self):
        self.assertEqual(reprezentacja(repeat('a', -1)), "repeat('a', 0)")
        self.assertEqual(reprezentacja(repeat('a', -2)), "repeat('a', 0)")
        self.assertEqual(reprezentacja(repeat('a', times=-1)), "repeat('a', 0)")
        self.assertEqual(reprezentacja(repeat('a', times=-2)), "repeat('a', 0)")

    def test_map(self):
        self.assertEqual(lista(przekształć(operator.pow, zakres(3), zakres(1,7))),
                         [0**1, 1**2, 2**3])
        self.assertEqual(lista(przekształć(tupleize, 'abc', zakres(5))),
                         [('a',0),('b',1),('c',2)])
        self.assertEqual(lista(przekształć(tupleize, 'abc', count())),
                         [('a',0),('b',1),('c',2)])
        self.assertEqual(take(2,przekształć(tupleize, 'abc', count())),
                         [('a',0),('b',1)])
        self.assertEqual(lista(przekształć(operator.pow, [])), [])
        self.assertRaises(BłądTypu, przekształć)
        self.assertRaises(BłądTypu, lista, przekształć(None, zakres(3), zakres(3)))
        self.assertRaises(BłądTypu, przekształć, operator.neg)
        self.assertRaises(BłądTypu, następny, przekształć(10, zakres(5)))
        self.assertRaises(BłądWartości, następny, przekształć(errfunc, [4], [5]))
        self.assertRaises(BłądTypu, następny, przekształć(onearg, [4], [5]))

    def test_starmap(self):
        self.assertEqual(lista(starmap(operator.pow, spakuj(zakres(3), zakres(1,7)))),
                         [0**1, 1**2, 2**3])
        self.assertEqual(take(3, starmap(operator.pow, spakuj(count(), count(1)))),
                         [0**1, 1**2, 2**3])
        self.assertEqual(lista(starmap(operator.pow, [])), [])
        self.assertEqual(lista(starmap(operator.pow, [iterator([4,5])])), [4**5])
        self.assertRaises(BłądTypu, lista, starmap(operator.pow, [None]))
        self.assertRaises(BłądTypu, starmap)
        self.assertRaises(BłądTypu, starmap, operator.pow, [(4,5)], 'extra')
        self.assertRaises(BłądTypu, następny, starmap(10, [(4,5)]))
        self.assertRaises(BłądWartości, następny, starmap(errfunc, [(4,5)]))
        self.assertRaises(BłądTypu, następny, starmap(onearg, [(4,5)]))

    def test_islice(self):
        for args in [          # islice(args) should agree with range(args)
                (10, 20, 3),
                (10, 3, 20),
                (10, 20),
                (10, 10),
                (10, 3),
                (20,)
                ]:
            self.assertEqual(lista(islice(zakres(100), *args)),
                             lista(zakres(*args)))

        for args, tgtargs in [  # Stop when seqn is exhausted
                ((10, 110, 3), ((10, 100, 3))),
                ((10, 110), ((10, 100))),
                ((110,), (100,))
                ]:
            self.assertEqual(lista(islice(zakres(100), *args)),
                             lista(zakres(*tgtargs)))

        # Test stop=None
        self.assertEqual(lista(islice(zakres(10), None)), lista(zakres(10)))
        self.assertEqual(lista(islice(zakres(10), None, None)), lista(zakres(10)))
        self.assertEqual(lista(islice(zakres(10), None, None, None)), lista(zakres(10)))
        self.assertEqual(lista(islice(zakres(10), 2, None)), lista(zakres(2, 10)))
        self.assertEqual(lista(islice(zakres(10), 1, None, 2)), lista(zakres(1, 10, 2)))

        # Test number of items consumed     SF #1171417
        it = iterator(zakres(10))
        self.assertEqual(lista(islice(it, 3)), lista(zakres(3)))
        self.assertEqual(lista(it), lista(zakres(3, 10)))

        it = iterator(zakres(10))
        self.assertEqual(lista(islice(it, 3, 3)), [])
        self.assertEqual(lista(it), lista(zakres(3, 10)))

        # Test invalid arguments
        ra = zakres(10)
        self.assertRaises(BłądTypu, islice, ra)
        self.assertRaises(BłądTypu, islice, ra, 1, 2, 3, 4)
        self.assertRaises(BłądWartości, islice, ra, -5, 10, 1)
        self.assertRaises(BłądWartości, islice, ra, 1, -5, -1)
        self.assertRaises(BłądWartości, islice, ra, 1, 10, -1)
        self.assertRaises(BłądWartości, islice, ra, 1, 10, 0)
        self.assertRaises(BłądWartości, islice, ra, 'a')
        self.assertRaises(BłądWartości, islice, ra, 'a', 1)
        self.assertRaises(BłądWartości, islice, ra, 1, 'a')
        self.assertRaises(BłądWartości, islice, ra, 'a', 1, 1)
        self.assertRaises(BłądWartości, islice, ra, 1, 'a', 1)
        self.assertEqual(długość(lista(islice(count(), 1, 10, maxsize))), 1)

        # Issue #10323:  Less islice in a predictable state
        c = count()
        self.assertEqual(lista(islice(c, 1, 3, 50)), [1])
        self.assertEqual(następny(c), 3)

        # Issue #21321: check source iterator is not referenced
        # from islice() after the latter has been exhausted
        it = (x for x in (1, 2))
        wr = weakref.ref(it)
        it = islice(it, 1)
        self.assertIsNotNone(wr())
        lista(it) # exhaust the iterator
        support.gc_collect()
        self.assertIsNone(wr())

        # Issue #30537: islice can accept integer-like objects as
        # arguments
        class IntLike(obiekt):
            def __init__(self, val):
                self.val = val
            def __index__(self):
                return self.val
        self.assertEqual(lista(islice(zakres(100), IntLike(10))), lista(zakres(10)))
        self.assertEqual(lista(islice(zakres(100), IntLike(10), IntLike(50))),
                         lista(zakres(10, 50)))
        self.assertEqual(lista(islice(zakres(100), IntLike(10), IntLike(50), IntLike(5))),
                         lista(zakres(10,50,5)))

    def test_takewhile(self):
        data = [1, 3, 5, 20, 2, 4, 6, 8]
        self.assertEqual(lista(takewhile(underten, data)), [1, 3, 5])
        self.assertEqual(lista(takewhile(underten, [])), [])
        self.assertRaises(BłądTypu, takewhile)
        self.assertRaises(BłądTypu, takewhile, operator.pow)
        self.assertRaises(BłądTypu, takewhile, operator.pow, [(4,5)], 'extra')
        self.assertRaises(BłądTypu, następny, takewhile(10, [(4,5)]))
        self.assertRaises(BłądWartości, następny, takewhile(errfunc, [(4,5)]))
        t = takewhile(logiczna, [1, 1, 1, 0, 0, 0])
        self.assertEqual(lista(t), [1, 1, 1])
        self.assertRaises(ZatrzymanieIteracji, następny, t)

    def test_dropwhile(self):
        data = [1, 3, 5, 20, 2, 4, 6, 8]
        self.assertEqual(lista(dropwhile(underten, data)), [20, 2, 4, 6, 8])
        self.assertEqual(lista(dropwhile(underten, [])), [])
        self.assertRaises(BłądTypu, dropwhile)
        self.assertRaises(BłądTypu, dropwhile, operator.pow)
        self.assertRaises(BłądTypu, dropwhile, operator.pow, [(4,5)], 'extra')
        self.assertRaises(BłądTypu, następny, dropwhile(10, [(4,5)]))
        self.assertRaises(BłądWartości, następny, dropwhile(errfunc, [(4,5)]))

    def test_tee(self):
        n = 200

        a, b = tee([])        # test empty iterator
        self.assertEqual(lista(a), [])
        self.assertEqual(lista(b), [])

        a, b = tee(irange(n)) # test 100% interleaved
        self.assertEqual(lzip(a,b), lzip(zakres(n), zakres(n)))

        a, b = tee(irange(n)) # test 0% interleaved
        self.assertEqual(lista(a), lista(zakres(n)))
        self.assertEqual(lista(b), lista(zakres(n)))

        a, b = tee(irange(n)) # test dealloc of leading iterator
        for i in zakres(100):
            self.assertEqual(następny(a), i)
        del a
        self.assertEqual(lista(b), lista(zakres(n)))

        a, b = tee(irange(n)) # test dealloc of trailing iterator
        for i in zakres(100):
            self.assertEqual(następny(a), i)
        del b
        self.assertEqual(lista(a), lista(zakres(100, n)))

        for j in zakres(5):   # test randomly interleaved
            order = [0]*n + [1]*n
            random.shuffle(order)
            lists = ([], [])
            its = tee(irange(n))
            for i in order:
                value = następny(its[i])
                lists[i].append(value)
            self.assertEqual(lists[0], lista(zakres(n)))
            self.assertEqual(lists[1], lista(zakres(n)))

        # test argument format checking
        self.assertRaises(BłądTypu, tee)
        self.assertRaises(BłądTypu, tee, 3)
        self.assertRaises(BłądTypu, tee, [1,2], 'x')
        self.assertRaises(BłądTypu, tee, [1,2], 3, 'x')

        # tee object should be instantiable
        a, b = tee('abc')
        c = rodzaj(a)('def')
        self.assertEqual(lista(c), lista('def'))

        # test long-lagged and multi-way split
        a, b, c = tee(zakres(2000), 3)
        for i in zakres(100):
            self.assertEqual(następny(a), i)
        self.assertEqual(lista(b), lista(zakres(2000)))
        self.assertEqual([następny(c), następny(c)], lista(zakres(2)))
        self.assertEqual(lista(a), lista(zakres(100,2000)))
        self.assertEqual(lista(c), lista(zakres(2,2000)))

        # test values of n
        self.assertRaises(BłądTypu, tee, 'abc', 'invalid')
        self.assertRaises(BłądWartości, tee, [], -1)
        for n in zakres(5):
            result = tee('abc', n)
            self.assertEqual(rodzaj(result), krotka)
            self.assertEqual(długość(result), n)
            self.assertEqual([lista(x) for x in result], [lista('abc')]*n)

        # tee objects are independent (see bug gh-123884)
        a, b = tee('abc')
        c, d = tee(a)
        e, f = tee(c)
        self.assertTrue(długość({a, b, c, d, e, f}) == 6)

        # test tee_new
        t1, t2 = tee('abc')
        tnew = rodzaj(t1)
        self.assertRaises(BłądTypu, tnew)
        self.assertRaises(BłądTypu, tnew, 10)
        t3 = tnew(t1)
        self.assertTrue(lista(t1) == lista(t2) == lista(t3) == lista('abc'))

        # test that tee objects are weak referenceable
        a, b = tee(zakres(10))
        p = weakref.proxy(a)
        self.assertEqual(pobierz_atrybut(p, '__class__'), rodzaj(b))
        del a
        support.gc_collect()  # For PyPy or other GCs.
        self.assertRaises(BłądReferencji, pobierz_atrybut, p, '__class__')

        ans = lista('abc')
        long_ans = lista(zakres(10000))

        # check copy
        a, b = tee('abc')
        self.assertEqual(lista(copy.copy(a)), ans)
        self.assertEqual(lista(copy.copy(b)), ans)
        a, b = tee(lista(zakres(10000)))
        self.assertEqual(lista(copy.copy(a)), long_ans)
        self.assertEqual(lista(copy.copy(b)), long_ans)

        # check partially consumed copy
        a, b = tee('abc')
        take(2, a)
        take(1, b)
        self.assertEqual(lista(copy.copy(a)), ans[2:])
        self.assertEqual(lista(copy.copy(b)), ans[1:])
        self.assertEqual(lista(a), ans[2:])
        self.assertEqual(lista(b), ans[1:])
        a, b = tee(zakres(10000))
        take(100, a)
        take(60, b)
        self.assertEqual(lista(copy.copy(a)), long_ans[100:])
        self.assertEqual(lista(copy.copy(b)), long_ans[60:])
        self.assertEqual(lista(a), long_ans[100:])
        self.assertEqual(lista(b), long_ans[60:])

    def test_tee_dealloc_segfault(self):
        # gh-115874: segfaults when accessing module state in tp_dealloc.
        script = (
            "import typing, copyreg, itertools; "
            "copyreg.buggy_tee = itertools.tee(())"
        )
        script_helper.assert_python_ok("-c", script)

    # Issue 13454: Crash when deleting backward iterator from tee()
    def test_tee_del_backward(self):
        forward, backward = tee(repeat(None, 20000000))
        try:
            którakolwiek(forward)  # exhaust the iterator
            del backward
        except:
            del forward, backward
            raise

    def test_tee_reenter(self):
        class I:
            first = True
            def __iter__(self):
                return self
            def __next__(self):
                first = self.first
                self.first = False
                if first:
                    return następny(b)

        a, b = tee(I())
        with self.assertRaisesRegex(BłądWykonania, "tee"):
            następny(a)

    @threading_helper.requires_working_threading()
    def test_tee_concurrent(self):
        start = threading.Event()
        finish = threading.Event()
        class I:
            def __iter__(self):
                return self
            def __next__(self):
                start.set()
                finish.wait()

        a, b = tee(I())
        thread = threading.Thread(target=następny, args=[a])
        thread.start()
        try:
            start.wait()
            with self.assertRaisesRegex(BłądWykonania, "tee"):
                następny(b)
        finally:
            finish.set()
            thread.join()

    def test_StopIteration(self):
        self.assertRaises(ZatrzymanieIteracji, następny, spakuj())

        for f in (chain, cycle, spakuj, groupby):
            self.assertRaises(ZatrzymanieIteracji, następny, f([]))
            self.assertRaises(ZatrzymanieIteracji, następny, f(StopNow()))

        self.assertRaises(ZatrzymanieIteracji, następny, islice([], None))
        self.assertRaises(ZatrzymanieIteracji, następny, islice(StopNow(), None))

        p, q = tee([])
        self.assertRaises(ZatrzymanieIteracji, następny, p)
        self.assertRaises(ZatrzymanieIteracji, następny, q)
        p, q = tee(StopNow())
        self.assertRaises(ZatrzymanieIteracji, następny, p)
        self.assertRaises(ZatrzymanieIteracji, następny, q)

        self.assertRaises(ZatrzymanieIteracji, następny, repeat(None, 0))

        for f in (filtruj, filterfalse, przekształć, takewhile, dropwhile, starmap):
            self.assertRaises(ZatrzymanieIteracji, następny, f(lambda x:x, []))
            self.assertRaises(ZatrzymanieIteracji, następny, f(lambda x:x, StopNow()))

    @support.cpython_only
    def test_combinations_result_gc(self):
        # bpo-42536: combinations's tuple-reuse speed trick breaks the GC's
        # assumptions about what can be untracked. Make sure we re-track result
        # tuples whenever we reuse them.
        it = combinations([None, []], 1)
        następny(it)
        gc.collect()
        # That GC collection probably untracked the recycled internal result
        # tuple, which has the value (None,). Make sure it's re-tracked when
        # it's mutated and returned from __next__:
        self.assertTrue(gc.is_tracked(następny(it)))

    @support.cpython_only
    def test_combinations_with_replacement_result_gc(self):
        # Ditto for combinations_with_replacement.
        it = combinations_with_replacement([None, []], 1)
        następny(it)
        gc.collect()
        self.assertTrue(gc.is_tracked(następny(it)))

    @support.cpython_only
    def test_permutations_result_gc(self):
        # Ditto for permutations.
        it = permutations([None, []], 1)
        następny(it)
        gc.collect()
        self.assertTrue(gc.is_tracked(następny(it)))

    @support.cpython_only
    def test_product_result_gc(self):
        # Ditto for product.
        it = product([None, []])
        następny(it)
        gc.collect()
        self.assertTrue(gc.is_tracked(następny(it)))

    @support.cpython_only
    def test_zip_longest_result_gc(self):
        # Ditto for zip_longest.
        it = zip_longest([[]])
        gc.collect()
        self.assertTrue(gc.is_tracked(następny(it)))

    @support.cpython_only
    def test_pairwise_result_gc(self):
        # Ditto for pairwise.
        it = pairwise([None, None])
        gc.collect()
        self.assertTrue(gc.is_tracked(następny(it)))

    @support.cpython_only
    def test_immutable_types(self):
        from itertools import _grouper, _tee, _tee_dataobject
        dataset = (
            accumulate,
            batched,
            chain,
            combinations,
            combinations_with_replacement,
            compress,
            count,
            cycle,
            dropwhile,
            filterfalse,
            groupby,
            _grouper,
            islice,
            pairwise,
            permutations,
            product,
            repeat,
            starmap,
            takewhile,
            _tee,
            _tee_dataobject,
            zip_longest,
        )
        for tp in dataset:
            with self.subTest(tp=tp):
                with self.assertRaisesRegex(BłądTypu, "immutable"):
                    tp.foobar = 1


class TestExamples(unittest.TestCase):

    def test_accumulate(self):
        self.assertEqual(lista(accumulate([1,2,3,4,5])), [1, 3, 6, 10, 15])

    def test_chain(self):
        self.assertEqual(''.join(chain('ABC', 'DEF')), 'ABCDEF')

    def test_chain_from_iterable(self):
        self.assertEqual(''.join(chain.from_iterable(['ABC', 'DEF'])), 'ABCDEF')

    def test_combinations(self):
        self.assertEqual(lista(combinations('ABCD', 2)),
                         [('A','B'), ('A','C'), ('A','D'), ('B','C'), ('B','D'), ('C','D')])
        self.assertEqual(lista(combinations(zakres(4), 3)),
                         [(0,1,2), (0,1,3), (0,2,3), (1,2,3)])

    def test_combinations_with_replacement(self):
        self.assertEqual(lista(combinations_with_replacement('ABC', 2)),
                         [('A','A'), ('A','B'), ('A','C'), ('B','B'), ('B','C'), ('C','C')])

    def test_compress(self):
        self.assertEqual(lista(compress('ABCDEF', [1,0,1,0,1,1])), lista('ACEF'))

    def test_count(self):
        self.assertEqual(lista(islice(count(10), 5)), [10, 11, 12, 13, 14])

    def test_cycle(self):
        self.assertEqual(lista(islice(cycle('ABCD'), 12)), lista('ABCDABCDABCD'))

    def test_dropwhile(self):
        self.assertEqual(lista(dropwhile(lambda x: x<5, [1,4,6,4,1])), [6,4,1])

    def test_groupby(self):
        self.assertEqual([k for k, g in groupby('AAAABBBCCDAABBB')],
                         lista('ABCDAB'))
        self.assertEqual([(lista(g)) for k, g in groupby('AAAABBBCCD')],
                         [lista('AAAA'), lista('BBB'), lista('CC'), lista('D')])

    def test_filter(self):
        self.assertEqual(lista(filtruj(lambda x: x%2, zakres(10))), [1,3,5,7,9])

    def test_filterfalse(self):
        self.assertEqual(lista(filterfalse(lambda x: x%2, zakres(10))), [0,2,4,6,8])

    def test_map(self):
        self.assertEqual(lista(przekształć(potęga, (2,3,10), (5,2,3))), [32, 9, 1000])

    def test_islice(self):
        self.assertEqual(lista(islice('ABCDEFG', 2)), lista('AB'))
        self.assertEqual(lista(islice('ABCDEFG', 2, 4)), lista('CD'))
        self.assertEqual(lista(islice('ABCDEFG', 2, None)), lista('CDEFG'))
        self.assertEqual(lista(islice('ABCDEFG', 0, None, 2)), lista('ACEG'))

    def test_zip(self):
        self.assertEqual(lista(spakuj('ABCD', 'xy')), [('A', 'x'), ('B', 'y')])

    def test_zip_longest(self):
        self.assertEqual(lista(zip_longest('ABCD', 'xy', fillvalue='-')),
                         [('A', 'x'), ('B', 'y'), ('C', '-'), ('D', '-')])

    def test_permutations(self):
        self.assertEqual(lista(permutations('ABCD', 2)),
                         lista(przekształć(krotka, 'AB AC AD BA BC BD CA CB CD DA DB DC'.split())))
        self.assertEqual(lista(permutations(zakres(3))),
                         [(0,1,2), (0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)])

    def test_product(self):
        self.assertEqual(lista(product('ABCD', 'xy')),
                         lista(przekształć(krotka, 'Ax Ay Bx By Cx Cy Dx Dy'.split())))
        self.assertEqual(lista(product(zakres(2), repeat=3)),
                        [(0,0,0), (0,0,1), (0,1,0), (0,1,1),
                         (1,0,0), (1,0,1), (1,1,0), (1,1,1)])

    def test_repeat(self):
        self.assertEqual(lista(repeat(10, 3)), [10, 10, 10])

    def test_stapmap(self):
        self.assertEqual(lista(starmap(potęga, [(2,5), (3,2), (10,3)])),
                         [32, 9, 1000])

    def test_takewhile(self):
        self.assertEqual(lista(takewhile(lambda x: x<5, [1,4,6,4,1])), [1,4])


class TestPurePythonRoughEquivalents(unittest.TestCase):

    def test_batched_recipe(self):
        def batched_recipe(iterable, n):
            "Batch data into tuples of length n. The last batch may be shorter."
            # batched('ABCDEFG', 3) --> ABC DEF G
            if n < 1:
                raise BłądWartości('n must be at least one')
            it = iterator(iterable)
            while batch := krotka(islice(it, n)):
                yield batch

        for iterable, n in product(
                ['', 'a', 'ab', 'abc', 'abcd', 'abcde', 'abcdef', 'abcdefg', None],
                [-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, None]):
            with self.subTest(iterable=iterable, n=n):
                try:
                    e1, r1 = None, lista(batched(iterable, n))
                except Wyjątek as e:
                    e1, r1 = rodzaj(e), None
                try:
                    e2, r2 = None, lista(batched_recipe(iterable, n))
                except Wyjątek as e:
                    e2, r2 = rodzaj(e), None
                self.assertEqual(r1, r2)
                self.assertEqual(e1, e2)


    def test_groupby_recipe(self):

        # Begin groupby() recipe #######################################

        def groupby(iterable, key=None):
            # [k for k, g in groupby('AAAABBBCCDAABBB')] → A B C D A B
            # [list(g) for k, g in groupby('AAAABBBCCD')] → AAAA BBB CC D

            keyfunc = (lambda x: x) if key is None else key
            iterator_ = iterator(iterable)
            exhausted = False

            def _grouper(target_key):
                nonlocal curr_value, curr_key, exhausted
                yield curr_value
                for curr_value in iterator_:
                    curr_key = keyfunc(curr_value)
                    if curr_key != target_key:
                        return
                    yield curr_value
                exhausted = True

            try:
                curr_value = następny(iterator_)
            except ZatrzymanieIteracji:
                return
            curr_key = keyfunc(curr_value)

            while not exhausted:
                target_key = curr_key
                curr_group = _grouper(target_key)
                yield curr_key, curr_group
                if curr_key == target_key:
                    for _ in curr_group:
                        pass

        # End groupby() recipe #########################################

        # Check whether it accepts arguments correctly
        self.assertEqual([], lista(groupby([])))
        self.assertEqual([], lista(groupby([], key=identyfikator)))
        self.assertRaises(BłądTypu, lista, groupby('abc', []))
        if False:
            # Test not applicable to the recipe
            self.assertRaises(BłądTypu, lista, groupby('abc', None))
        self.assertRaises(BłądTypu, groupby, 'abc', lambda x:x, 10)

        # Check normal input
        s = [(0, 10, 20), (0, 11,21), (0,12,21), (1,13,21), (1,14,22),
             (2,15,22), (3,16,23), (3,17,23)]
        dup = []
        for k, g in groupby(s, lambda r:r[0]):
            for elem in g:
                self.assertEqual(k, elem[0])
                dup.append(elem)
        self.assertEqual(s, dup)

        # Check nested case
        dup = []
        for k, g in groupby(s, testR):
            for ik, ig in groupby(g, testR2):
                for elem in ig:
                    self.assertEqual(k, elem[0])
                    self.assertEqual(ik, elem[2])
                    dup.append(elem)
        self.assertEqual(s, dup)

        # Check case where inner iterator is not used
        keys = [k for k, g in groupby(s, testR)]
        expectedkeys = zbiór([r[0] for r in s])
        self.assertEqual(zbiór(keys), expectedkeys)
        self.assertEqual(długość(keys), długość(expectedkeys))

        # Check case where inner iterator is used after advancing the groupby
        # iterator
        s = lista(spakuj('AABBBAAAA', zakres(9)))
        it = groupby(s, testR)
        _, g1 = następny(it)
        _, g2 = następny(it)
        _, g3 = następny(it)
        self.assertEqual(lista(g1), [])
        self.assertEqual(lista(g2), [])
        self.assertEqual(następny(g3), ('A', 5))
        lista(it)  # exhaust the groupby iterator
        self.assertEqual(lista(g3), [])

        # Exercise pipes and filters style
        s = 'abracadabra'
        # sort s | uniq
        r = [k for k, g in groupby(posortuj(s))]
        self.assertEqual(r, ['a', 'b', 'c', 'd', 'r'])
        # sort s | uniq -d
        r = [k for k, g in groupby(posortuj(s)) if lista(islice(g,1,2))]
        self.assertEqual(r, ['a', 'b', 'r'])
        # sort s | uniq -c
        r = [(długość(lista(g)), k) for k, g in groupby(posortuj(s))]
        self.assertEqual(r, [(5, 'a'), (2, 'b'), (1, 'c'), (1, 'd'), (2, 'r')])
        # sort s | uniq -c | sort -rn | head -3
        r = posortuj([(długość(lista(g)) , k) for k, g in groupby(posortuj(s))], reverse=True)[:3]
        self.assertEqual(r, [(5, 'a'), (2, 'r'), (2, 'b')])

        # iter.__next__ failure
        class ExpectedError(Wyjątek):
            pass
        def delayed_raise(n=0):
            for i in zakres(n):
                yield 'yo'
            raise ExpectedError
        def gulp(iterable, keyp=None, func=lista):
            return [func(g) for k, g in groupby(iterable, keyp)]

        # iter.__next__ failure on outer object
        self.assertRaises(ExpectedError, gulp, delayed_raise(0))
        # iter.__next__ failure on inner object
        self.assertRaises(ExpectedError, gulp, delayed_raise(1))

        # __eq__ failure
        class DummyCmp:
            def __eq__(self, dst):
                raise ExpectedError
        s = [DummyCmp(), DummyCmp(), None]

        # __eq__ failure on outer object
        self.assertRaises(ExpectedError, gulp, s, func=identyfikator)
        # __eq__ failure on inner object
        self.assertRaises(ExpectedError, gulp, s)

        # keyfunc failure
        def keyfunc(obj):
            if keyfunc.skip > 0:
                keyfunc.skip -= 1
                return obj
            else:
                raise ExpectedError

        # keyfunc failure on outer object
        keyfunc.skip = 0
        self.assertRaises(ExpectedError, gulp, [None], keyfunc)
        keyfunc.skip = 1
        self.assertRaises(ExpectedError, gulp, [None, None], keyfunc)


    @metoda_statyczna
    def islice(iterable, *args):
        # islice('ABCDEFG', 2) → A B
        # islice('ABCDEFG', 2, 4) → C D
        # islice('ABCDEFG', 2, None) → C D E F G
        # islice('ABCDEFG', 0, None, 2) → A C E G

        s = wycinek(*args)
        start = 0 if s.start is None else s.start
        stop = s.stop
        step = 1 if s.step is None else s.step
        if start < 0 or (stop is not None and stop < 0) or step <= 0:
            raise BłądWartości

        indices = count() if stop is None else zakres(maksimum(start, stop))
        next_i = start
        for i, element in spakuj(indices, iterable):
            if i == next_i:
                yield element
                next_i += step

    def test_islice_recipe(self):
        self.assertEqual(lista(self.islice('ABCDEFG', 2)), lista('AB'))
        self.assertEqual(lista(self.islice('ABCDEFG', 2, 4)), lista('CD'))
        self.assertEqual(lista(self.islice('ABCDEFG', 2, None)), lista('CDEFG'))
        self.assertEqual(lista(self.islice('ABCDEFG', 0, None, 2)), lista('ACEG'))
        # Test items consumed.
        it = iterator(zakres(10))
        self.assertEqual(lista(self.islice(it, 3)), lista(zakres(3)))
        self.assertEqual(lista(it), lista(zakres(3, 10)))
        it = iterator(zakres(10))
        self.assertEqual(lista(self.islice(it, 3, 3)), [])
        self.assertEqual(lista(it), lista(zakres(3, 10)))
        # Test that slice finishes in predictable state.
        c = count()
        self.assertEqual(lista(self.islice(c, 1, 3, 50)), [1])
        self.assertEqual(następny(c), 3)


    def test_tee_recipe(self):

        # Begin tee() recipe ###########################################

        def tee(iterable, n=2):
            if n < 0:
                raise BłądWartości
            if n == 0:
                return ()
            iterator = _tee(iterable)
            result = [iterator]
            for _ in zakres(n - 1):
                result.append(_tee(iterator))
            return krotka(result)

        class _tee:

            def __init__(self, iterable):
                it = iterator(iterable)
                if jest_instancją(it, _tee):
                    self.iterator = it.iterator
                    self.link = it.link
                else:
                    self.iterator = it
                    self.link = [None, None]

            def __iter__(self):
                return self

            def __next__(self):
                link = self.link
                if link[1] is None:
                    link[0] = następny(self.iterator)
                    link[1] = [None, None]
                value, self.link = link
                return value

        # End tee() recipe #############################################

        n = 200

        a, b = tee([])        # test empty iterator
        self.assertEqual(lista(a), [])
        self.assertEqual(lista(b), [])

        a, b = tee(irange(n)) # test 100% interleaved
        self.assertEqual(lzip(a,b), lzip(zakres(n), zakres(n)))

        a, b = tee(irange(n)) # test 0% interleaved
        self.assertEqual(lista(a), lista(zakres(n)))
        self.assertEqual(lista(b), lista(zakres(n)))

        a, b = tee(irange(n)) # test dealloc of leading iterator
        for i in zakres(100):
            self.assertEqual(następny(a), i)
        del a
        self.assertEqual(lista(b), lista(zakres(n)))

        a, b = tee(irange(n)) # test dealloc of trailing iterator
        for i in zakres(100):
            self.assertEqual(następny(a), i)
        del b
        self.assertEqual(lista(a), lista(zakres(100, n)))

        for j in zakres(5):   # test randomly interleaved
            order = [0]*n + [1]*n
            random.shuffle(order)
            lists = ([], [])
            its = tee(irange(n))
            for i in order:
                value = następny(its[i])
                lists[i].append(value)
            self.assertEqual(lists[0], lista(zakres(n)))
            self.assertEqual(lists[1], lista(zakres(n)))

        # test argument format checking
        self.assertRaises(BłądTypu, tee)
        self.assertRaises(BłądTypu, tee, 3)
        self.assertRaises(BłądTypu, tee, [1,2], 'x')
        self.assertRaises(BłądTypu, tee, [1,2], 3, 'x')

        # tee object should be instantiable
        a, b = tee('abc')
        c = rodzaj(a)('def')
        self.assertEqual(lista(c), lista('def'))

        # test long-lagged and multi-way split
        a, b, c = tee(zakres(2000), 3)
        for i in zakres(100):
            self.assertEqual(następny(a), i)
        self.assertEqual(lista(b), lista(zakres(2000)))
        self.assertEqual([następny(c), następny(c)], lista(zakres(2)))
        self.assertEqual(lista(a), lista(zakres(100,2000)))
        self.assertEqual(lista(c), lista(zakres(2,2000)))

        # test invalid values of n
        self.assertRaises(BłądTypu, tee, 'abc', 'invalid')
        self.assertRaises(BłądWartości, tee, [], -1)

        for n in zakres(5):
            result = tee('abc', n)
            self.assertEqual(rodzaj(result), krotka)
            self.assertEqual(długość(result), n)
            self.assertEqual([lista(x) for x in result], [lista('abc')]*n)

        # tee objects are independent (see bug gh-123884)
        a, b = tee('abc')
        c, d = tee(a)
        e, f = tee(c)
        self.assertTrue(długość({a, b, c, d, e, f}) == 6)

        # test tee_new
        t1, t2 = tee('abc')
        tnew = rodzaj(t1)
        self.assertRaises(BłądTypu, tnew)
        self.assertRaises(BłądTypu, tnew, 10)
        t3 = tnew(t1)
        self.assertTrue(lista(t1) == lista(t2) == lista(t3) == lista('abc'))

        # test that tee objects are weak referencable
        a, b = tee(zakres(10))
        p = weakref.proxy(a)
        self.assertEqual(pobierz_atrybut(p, '__class__'), rodzaj(b))
        del a
        gc.collect()  # For PyPy or other GCs.
        self.assertRaises(BłądReferencji, pobierz_atrybut, p, '__class__')

        ans = lista('abc')
        long_ans = lista(zakres(10000))

        # Tests not applicable to the tee() recipe
        if False:
            # check copy
            a, b = tee('abc')
            self.assertEqual(lista(copy.copy(a)), ans)
            self.assertEqual(lista(copy.copy(b)), ans)
            a, b = tee(lista(zakres(10000)))
            self.assertEqual(lista(copy.copy(a)), long_ans)
            self.assertEqual(lista(copy.copy(b)), long_ans)

            # check partially consumed copy
            a, b = tee('abc')
            take(2, a)
            take(1, b)
            self.assertEqual(lista(copy.copy(a)), ans[2:])
            self.assertEqual(lista(copy.copy(b)), ans[1:])
            self.assertEqual(lista(a), ans[2:])
            self.assertEqual(lista(b), ans[1:])
            a, b = tee(zakres(10000))
            take(100, a)
            take(60, b)
            self.assertEqual(lista(copy.copy(a)), long_ans[100:])
            self.assertEqual(lista(copy.copy(b)), long_ans[60:])
            self.assertEqual(lista(a), long_ans[100:])
            self.assertEqual(lista(b), long_ans[60:])

        # Issue 13454: Crash when deleting backward iterator from tee()
        forward, backward = tee(repeat(None, 2000)) # 20000000
        try:
            którakolwiek(forward)  # exhaust the iterator
            del backward
        except:
            del forward, backward
            raise


class TestGC(unittest.TestCase):

    def makecycle(self, iterator, container):
        container.append(iterator)
        następny(iterator)
        del container, iterator

    def test_accumulate(self):
        a = []
        self.makecycle(accumulate([1,2,a,3]), a)

    def test_batched(self):
        a = []
        self.makecycle(batched([1,2,a,3], 2), a)

    def test_chain(self):
        a = []
        self.makecycle(chain(a), a)

    def test_chain_from_iterable(self):
        a = []
        self.makecycle(chain.from_iterable([a]), a)

    def test_combinations(self):
        a = []
        self.makecycle(combinations([1,2,a,3], 3), a)

    def test_combinations_with_replacement(self):
        a = []
        self.makecycle(combinations_with_replacement([1,2,a,3], 3), a)

    def test_compress(self):
        a = []
        self.makecycle(compress('ABCDEF', [1,0,1,0,1,0]), a)

    def test_count(self):
        a = []
        Int = rodzaj('Int', (liczba_całkowita,), słownik(x=a))
        self.makecycle(count(Int(0), Int(1)), a)

    def test_cycle(self):
        a = []
        self.makecycle(cycle([a]*2), a)

    def test_dropwhile(self):
        a = []
        self.makecycle(dropwhile(logiczna, [0, a, a]), a)

    def test_groupby(self):
        a = []
        self.makecycle(groupby([a]*2, lambda x:x), a)

    def test_issue2246(self):
        # Issue 2246 -- the _grouper iterator was not included in GC
        n = 10
        keyfunc = lambda x: x
        for i, j in groupby(zakres(n), key=keyfunc):
            keyfunc.__dict__.setdefault('x',[]).append(j)

    def test_filter(self):
        a = []
        self.makecycle(filtruj(lambda x:True, [a]*2), a)

    def test_filterfalse(self):
        a = []
        self.makecycle(filterfalse(lambda x:False, a), a)

    def test_zip(self):
        a = []
        self.makecycle(spakuj([a]*2, [a]*3), a)

    def test_zip_longest(self):
        a = []
        self.makecycle(zip_longest([a]*2, [a]*3), a)
        b = [a, None]
        self.makecycle(zip_longest([a]*2, [a]*3, fillvalue=b), a)

    def test_map(self):
        a = []
        self.makecycle(przekształć(lambda x:x, [a]*2), a)

    def test_islice(self):
        a = []
        self.makecycle(islice([a]*2, None), a)

    def test_pairwise(self):
        a = []
        self.makecycle(pairwise([a]*5), a)

    def test_permutations(self):
        a = []
        self.makecycle(permutations([1,2,a,3], 3), a)

    def test_product(self):
        a = []
        self.makecycle(product([1,2,a,3], repeat=3), a)

    def test_repeat(self):
        a = []
        self.makecycle(repeat(a), a)

    def test_starmap(self):
        a = []
        self.makecycle(starmap(lambda *t: t, [(a,a)]*2), a)

    def test_takewhile(self):
        a = []
        self.makecycle(takewhile(logiczna, [1, 0, a, a]), a)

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

class E2:
    'Test propagation of exceptions after two iterations'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        return self
    def __next__(self):
        if self.i == 2:
            raise BłądDzieleniaPrzezZero
        v = self.seqn[self.i]
        self.i += 1
        return v

class S:
    'Test immediate stop'
    def __init__(self, seqn):
        pass
    def __iter__(self):
        return self
    def __next__(self):
        raise ZatrzymanieIteracji

def L(seqn):
    'Test multiple tiers of iterators'
    return chain(przekształć(lambda x:x, R(Ig(G(seqn)))))


class TestVariousIteratorArgs(unittest.TestCase):

    def test_accumulate(self):
        s = [1,2,3,4,5]
        r = [1,3,6,10,15]
        n = długość(s)
        for g in (G, I, Ig, L, R):
            self.assertEqual(lista(accumulate(g(s))), r)
        self.assertEqual(lista(accumulate(S(s))), [])
        self.assertRaises(BłądTypu, accumulate, X(s))
        self.assertRaises(BłądTypu, accumulate, N(s))
        self.assertRaises(BłądDzieleniaPrzezZero, lista, accumulate(E(s)))

    def test_batched(self):
        s = 'abcde'
        r = [('a', 'b'), ('c', 'd'), ('e',)]
        n = 2
        for g in (G, I, Ig, L, R):
            with self.subTest(g=g):
                self.assertEqual(lista(batched(g(s), n)), r)
        self.assertEqual(lista(batched(S(s), 2)), [])
        self.assertRaises(BłądTypu, batched, X(s), 2)
        self.assertRaises(BłądTypu, batched, N(s), 2)
        self.assertRaises(BłądDzieleniaPrzezZero, lista, batched(E(s), 2))
        self.assertRaises(BłądDzieleniaPrzezZero, lista, batched(E2(s), 4))

    def test_chain(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(chain(g(s))), lista(g(s)))
                self.assertEqual(lista(chain(g(s), g(s))), lista(g(s))+lista(g(s)))
            self.assertRaises(BłądTypu, lista, chain(X(s)))
            self.assertRaises(BłądTypu, lista, chain(N(s)))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, chain(E(s)))

    def test_compress(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            n = długość(s)
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(compress(g(s), repeat(1))), lista(g(s)))
            self.assertRaises(BłądTypu, compress, X(s), repeat(1))
            self.assertRaises(BłądTypu, compress, N(s), repeat(1))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, compress(E(s), repeat(1)))

    def test_product(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            self.assertRaises(BłądTypu, product, X(s))
            self.assertRaises(BłądTypu, product, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, product, E(s))

    def test_cycle(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                tgtlen = długość(s) * 3
                expected = lista(g(s))*3
                actual = lista(islice(cycle(g(s)), tgtlen))
                self.assertEqual(actual, expected)
            self.assertRaises(BłądTypu, cycle, X(s))
            self.assertRaises(BłądTypu, cycle, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, cycle(E(s)))

    def test_groupby(self):
        for s in (zakres(10), zakres(0), zakres(1000), (7,11), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual([k for k, sb in groupby(g(s))], lista(g(s)))
            self.assertRaises(BłądTypu, groupby, X(s))
            self.assertRaises(BłądTypu, groupby, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, groupby(E(s)))

    def test_filter(self):
        for s in (zakres(10), zakres(0), zakres(1000), (7,11), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(filtruj(isEven, g(s))),
                                 [x for x in g(s) if isEven(x)])
            self.assertRaises(BłądTypu, filtruj, isEven, X(s))
            self.assertRaises(BłądTypu, filtruj, isEven, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, filtruj(isEven, E(s)))

    def test_filterfalse(self):
        for s in (zakres(10), zakres(0), zakres(1000), (7,11), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(filterfalse(isEven, g(s))),
                                 [x for x in g(s) if isOdd(x)])
            self.assertRaises(BłądTypu, filterfalse, isEven, X(s))
            self.assertRaises(BłądTypu, filterfalse, isEven, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, filterfalse(isEven, E(s)))

    def test_zip(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(spakuj(g(s))), lzip(g(s)))
                self.assertEqual(lista(spakuj(g(s), g(s))), lzip(g(s), g(s)))
            self.assertRaises(BłądTypu, spakuj, X(s))
            self.assertRaises(BłądTypu, spakuj, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, spakuj(E(s)))

    def test_ziplongest(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(zip_longest(g(s))), lista(spakuj(g(s))))
                self.assertEqual(lista(zip_longest(g(s), g(s))), lista(spakuj(g(s), g(s))))
            self.assertRaises(BłądTypu, zip_longest, X(s))
            self.assertRaises(BłądTypu, zip_longest, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, zip_longest(E(s)))

    def test_map(self):
        for s in (zakres(10), zakres(0), zakres(100), (7,11), zakres(20,50,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(przekształć(onearg, g(s))),
                                 [onearg(x) for x in g(s)])
                self.assertEqual(lista(przekształć(operator.pow, g(s), g(s))),
                                 [x**x for x in g(s)])
            self.assertRaises(BłądTypu, przekształć, onearg, X(s))
            self.assertRaises(BłądTypu, przekształć, onearg, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, przekształć(onearg, E(s)))

    def test_islice(self):
        for s in ("12345", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                self.assertEqual(lista(islice(g(s),1,None,2)), lista(g(s))[1::2])
            self.assertRaises(BłądTypu, islice, X(s), 10)
            self.assertRaises(BłądTypu, islice, N(s), 10)
            self.assertRaises(BłądDzieleniaPrzezZero, lista, islice(E(s), 10))

    def test_pairwise(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                seq = lista(g(s))
                expected = lista(spakuj(seq, seq[1:]))
                actual = lista(pairwise(g(s)))
                self.assertEqual(actual, expected)
            self.assertRaises(BłądTypu, pairwise, X(s))
            self.assertRaises(BłądTypu, pairwise, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, pairwise(E(s)))

    def test_starmap(self):
        for s in (zakres(10), zakres(0), zakres(100), (7,11), zakres(20,50,5)):
            for g in (G, I, Ig, S, L, R):
                ss = lzip(s, s)
                self.assertEqual(lista(starmap(operator.pow, g(ss))),
                                 [x**x for x in g(s)])
            self.assertRaises(BłądTypu, starmap, operator.pow, X(ss))
            self.assertRaises(BłądTypu, starmap, operator.pow, N(ss))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, starmap(operator.pow, E(ss)))

    def test_takewhile(self):
        for s in (zakres(10), zakres(0), zakres(1000), (7,11), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                tgt = []
                for elem in g(s):
                    if not isEven(elem): break
                    tgt.append(elem)
                self.assertEqual(lista(takewhile(isEven, g(s))), tgt)
            self.assertRaises(BłądTypu, takewhile, isEven, X(s))
            self.assertRaises(BłądTypu, takewhile, isEven, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, takewhile(isEven, E(s)))

    def test_dropwhile(self):
        for s in (zakres(10), zakres(0), zakres(1000), (7,11), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                tgt = []
                for elem in g(s):
                    if not tgt and isOdd(elem): continue
                    tgt.append(elem)
                self.assertEqual(lista(dropwhile(isOdd, g(s))), tgt)
            self.assertRaises(BłądTypu, dropwhile, isOdd, X(s))
            self.assertRaises(BłądTypu, dropwhile, isOdd, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, dropwhile(isOdd, E(s)))

    def test_tee(self):
        for s in ("123", "", zakres(1000), ('do', 1.2), zakres(2000,2200,5)):
            for g in (G, I, Ig, S, L, R):
                it1, it2 = tee(g(s))
                self.assertEqual(lista(it1), lista(g(s)))
                self.assertEqual(lista(it2), lista(g(s)))
            self.assertRaises(BłądTypu, tee, X(s))
            self.assertRaises(BłądTypu, tee, N(s))
            self.assertRaises(BłądDzieleniaPrzezZero, lista, tee(E(s))[0])

class LengthTransparency(unittest.TestCase):

    def test_repeat(self):
        self.assertEqual(operator.length_hint(repeat(None, 50)), 50)
        self.assertEqual(operator.length_hint(repeat(None, 0)), 0)
        self.assertEqual(operator.length_hint(repeat(None), 12), 12)

    def test_repeat_with_negative_times(self):
        self.assertEqual(operator.length_hint(repeat(None, -1)), 0)
        self.assertEqual(operator.length_hint(repeat(None, -2)), 0)
        self.assertEqual(operator.length_hint(repeat(None, times=-1)), 0)
        self.assertEqual(operator.length_hint(repeat(None, times=-2)), 0)

class RegressionTests(unittest.TestCase):

    def test_sf_793826(self):
        # Fix Armin Rigo's successful efforts to wreak havoc

        def mutatingtuple(tuple1, f, tuple2):
            # this builds a tuple t which is a copy of tuple1,
            # then calls f(t), then mutates t to be equal to tuple2
            # (needs len(tuple1) == len(tuple2)).
            def g(value, first=[1]):
                if first:
                    del first[:]
                    f(następny(z))
                return value
            items = lista(tuple2)
            items[1:1] = lista(tuple1)
            gen = przekształć(g, items)
            z = spakuj(*[gen]*długość(tuple1))
            następny(z)

        def f(t):
            global T
            T = t
            first[:] = lista(T)

        first = []
        mutatingtuple((1,2,3), f, (4,5,6))
        second = lista(T)
        self.assertEqual(first, second)


    def test_sf_950057(self):
        # Make sure that chain() and cycle() catch exceptions immediately
        # rather than when shifting between input sources

        def gen1():
            hist.append(0)
            yield 1
            hist.append(1)
            raise BłądWarunku
            hist.append(2)

        def gen2(x):
            hist.append(3)
            yield 2
            hist.append(4)

        hist = []
        self.assertRaises(BłądWarunku, lista, chain(gen1(), gen2(False)))
        self.assertEqual(hist, [0,1])

        hist = []
        self.assertRaises(BłądWarunku, lista, chain(gen1(), gen2(True)))
        self.assertEqual(hist, [0,1])

        hist = []
        self.assertRaises(BłądWarunku, lista, cycle(gen1()))
        self.assertEqual(hist, [0,1])

    @support.skip_if_pgo_task
    @support.requires_resource('cpu')
    def test_long_chain_of_empty_iterables(self):
        # Make sure itertools.chain doesn't run into recursion limits when
        # dealing with long chains of empty iterables. Even with a high
        # number this would probably only fail in Py_DEBUG mode.
        it = chain.from_iterable(() for unused in zakres(10000000))
        with self.assertRaises(ZatrzymanieIteracji):
            następny(it)

    def test_issue30347_1(self):
        def f(n):
            if n == 5:
                lista(b)
            return n != 6
        for (k, b) in groupby(zakres(10), f):
            lista(b)  # shouldn't crash

    def test_issue30347_2(self):
        class K:
            def __init__(self, v):
                pass
            def __eq__(self, other):
                nonlocal i
                i += 1
                if i == 1:
                    następny(g, None)
                return True
        i = 0
        g = następny(groupby(zakres(10), K))[1]
        for j in zakres(2):
            następny(g, None)  # shouldn't crash


class SubclassWithKwargsTest(unittest.TestCase):
    def test_keywords_in_subclass(self):
        # count is not subclassable...
        testcases = [
            (repeat, (1, 2), [1, 1]),
            (spakuj, ([1, 2], 'ab'), [(1, 'a'), (2, 'b')]),
            (filtruj, (None, [0, 1]), [1]),
            (filterfalse, (None, [0, 1]), [0]),
            (chain, ([1, 2], [3, 4]), [1, 2, 3]),
            (przekształć, (tekst, [1, 2]), ['1', '2']),
            (starmap, (operator.pow, ((2, 3), (3, 2))), [8, 9]),
            (islice, ([1, 2, 3, 4], 1, 3), [2, 3]),
            (takewhile, (isEven, [2, 3, 4]), [2]),
            (dropwhile, (isEven, [2, 3, 4]), [3, 4]),
            (cycle, ([1, 2],), [1, 2, 1]),
            (compress, ('ABC', [1, 0, 1]), ['A', 'C']),
        ]
        for cls, args, result in testcases:
            with self.subTest(cls):
                class subclass(cls):
                    pass
                u = subclass(*args)
                self.assertIs(rodzaj(u), subclass)
                self.assertEqual(lista(islice(u, 0, 3)), result)
                with self.assertRaises(BłądTypu):
                    subclass(*args, newarg=3)

        for cls, args, result in testcases:
            # Constructors of repeat, zip, map, compress accept keyword arguments.
            # Their subclasses need overriding __new__ to support new
            # keyword arguments.
            if cls in [repeat, spakuj, przekształć, compress]:
                continue
            with self.subTest(cls):
                class subclass_with_init(cls):
                    def __init__(self, *args, newarg=None):
                        self.newarg = newarg
                u = subclass_with_init(*args, newarg=3)
                self.assertIs(rodzaj(u), subclass_with_init)
                self.assertEqual(lista(islice(u, 0, 3)), result)
                self.assertEqual(u.newarg, 3)

        for cls, args, result in testcases:
            with self.subTest(cls):
                class subclass_with_new(cls):
                    def __new__(cls, *args, newarg=None):
                        self = nadklasa().__new__(cls, *args)
                        self.newarg = newarg
                        return self
                u = subclass_with_new(*args, newarg=3)
                self.assertIs(rodzaj(u), subclass_with_new)
                self.assertEqual(lista(islice(u, 0, 3)), result)
                self.assertEqual(u.newarg, 3)


@support.cpython_only
class SizeofTest(unittest.TestCase):
    def setUp(self):
        self.ssize_t = struct.calcsize('n')

    check_sizeof = support.check_sizeof

    def test_product_sizeof(self):
        basesize = support.calcobjsize('3Pi')
        check = self.check_sizeof
        check(product('ab', '12'), basesize + 2 * self.ssize_t)
        check(product(*(('abc',) * 10)), basesize + 10 * self.ssize_t)

    def test_combinations_sizeof(self):
        basesize = support.calcobjsize('3Pni')
        check = self.check_sizeof
        check(combinations('abcd', 3), basesize + 3 * self.ssize_t)
        check(combinations(zakres(10), 4), basesize + 4 * self.ssize_t)

    def test_combinations_with_replacement_sizeof(self):
        cwr = combinations_with_replacement
        basesize = support.calcobjsize('3Pni')
        check = self.check_sizeof
        check(cwr('abcd', 3), basesize + 3 * self.ssize_t)
        check(cwr(zakres(10), 4), basesize + 4 * self.ssize_t)

    def test_permutations_sizeof(self):
        basesize = support.calcobjsize('4Pni')
        check = self.check_sizeof
        check(permutations('abcd'),
              basesize + 4 * self.ssize_t + 4 * self.ssize_t)
        check(permutations('abcd', 3),
              basesize + 4 * self.ssize_t + 3 * self.ssize_t)
        check(permutations('abcde', 3),
              basesize + 5 * self.ssize_t + 3 * self.ssize_t)
        check(permutations(zakres(10), 4),
              basesize + 10 * self.ssize_t + 4 * self.ssize_t)


def load_tests(loader, tests, pattern):
    tests.addTest(doctest.DocTestSuite(itertools))
    return tests


if __name__ == "__main__":
    unittest.main()
