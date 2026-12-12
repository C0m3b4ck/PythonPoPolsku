import unittest
import operator
import sys
import pickle
import gc
import threading


from test import support
from test.support import threading_helper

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

class E:
    'Test propagation of exceptions'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        return self
    def __next__(self):
        3 // 0

class N:
    'Iterator missing __next__()'
    def __init__(self, seqn):
        self.seqn = seqn
        self.i = 0
    def __iter__(self):
        return self

class PickleTest:
    # Helper to check picklability
    def check_pickle(self, itorg, seq):
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            d = pickle.dumps(itorg, proto)
            it = pickle.loads(d)
            self.assertEqual(rodzaj(itorg), rodzaj(it))
            self.assertEqual(lista(it), seq)

            it = pickle.loads(d)
            try:
                następny(it)
            except ZatrzymanieIteracji:
                self.assertFalse(seq[1:])
                continue
            d = pickle.dumps(it, proto)
            it = pickle.loads(d)
            self.assertEqual(lista(it), seq[1:])

class EnumerateTestCase(unittest.TestCase, PickleTest):

    enum = wylicz
    seq, res = 'abc', [(0,'a'), (1,'b'), (2,'c')]

    def test_basicfunction(self):
        self.assertEqual(rodzaj(self.enum(self.seq)), self.enum)
        e = self.enum(self.seq)
        self.assertEqual(iterator(e), e)
        self.assertEqual(lista(self.enum(self.seq)), self.res)
        self.enum.__doc__

    def test_pickle(self):
        self.check_pickle(self.enum(self.seq), self.res)

    def test_getitemseqn(self):
        self.assertEqual(lista(self.enum(G(self.seq))), self.res)
        e = self.enum(G(''))
        self.assertRaises(ZatrzymanieIteracji, następny, e)

    def test_iteratorseqn(self):
        self.assertEqual(lista(self.enum(I(self.seq))), self.res)
        e = self.enum(I(''))
        self.assertRaises(ZatrzymanieIteracji, następny, e)

    def test_iteratorgenerator(self):
        self.assertEqual(lista(self.enum(Ig(self.seq))), self.res)
        e = self.enum(Ig(''))
        self.assertRaises(ZatrzymanieIteracji, następny, e)

    def test_noniterable(self):
        self.assertRaises(BłądTypu, self.enum, X(self.seq))

    def test_illformediterable(self):
        self.assertRaises(BłądTypu, self.enum, N(self.seq))

    def test_exception_propagation(self):
        self.assertRaises(BłądDzieleniaPrzezZero, lista, self.enum(E(self.seq)))

    def test_argumentcheck(self):
        self.assertRaises(BłądTypu, self.enum) # no arguments
        self.assertRaises(BłądTypu, self.enum, 1) # wrong type (not iterable)
        self.assertRaises(BłądTypu, self.enum, 'abc', 'a') # wrong type
        self.assertRaises(BłądTypu, self.enum, 'abc', 2, 3) # too many arguments

    def test_kwargs(self):
        self.assertEqual(lista(self.enum(iterable=Ig(self.seq))), self.res)
        expected = lista(self.enum(Ig(self.seq), 0))
        self.assertEqual(lista(self.enum(iterable=Ig(self.seq), start=0)),
                         expected)
        self.assertEqual(lista(self.enum(start=0, iterable=Ig(self.seq))),
                         expected)
        self.assertRaises(BłądTypu, self.enum, iterable=[], x=3)
        self.assertRaises(BłądTypu, self.enum, start=0, x=3)
        self.assertRaises(BłądTypu, self.enum, x=0, y=3)
        self.assertRaises(BłądTypu, self.enum, x=0)

    @support.cpython_only
    def test_tuple_reuse(self):
        # Tests an implementation detail where tuple is reused
        # whenever nothing else holds a reference to it
        self.assertEqual(długość(zbiór(przekształć(identyfikator, lista(wylicz(self.seq))))), długość(self.seq))
        self.assertEqual(długość(zbiór(przekształć(identyfikator, wylicz(self.seq)))), minimum(1,długość(self.seq)))

    @support.cpython_only
    def test_enumerate_result_gc(self):
        # bpo-42536: enumerate's tuple-reuse speed trick breaks the GC's
        # assumptions about what can be untracked. Make sure we re-track result
        # tuples whenever we reuse them.
        it = self.enum([[]])
        gc.collect()
        # That GC collection probably untracked the recycled internal result
        # tuple, which is initialized to (None, None). Make sure it's re-tracked
        # when it's mutated and returned from __next__:
        self.assertTrue(gc.is_tracked(następny(it)))

class MyEnum(wylicz):
    pass

class SubclassTestCase(EnumerateTestCase):

    enum = MyEnum

class TestEmpty(EnumerateTestCase):

    seq, res = '', []

class TestBig(EnumerateTestCase):

    seq = zakres(10,20000,2)
    res = lista(spakuj(zakres(20000), seq))

class TestReversed(unittest.TestCase, PickleTest):

    def test_simple(self):
        class A:
            def __getitem__(self, i):
                if i < 5:
                    return tekst(i)
                raise ZatrzymanieIteracji
            def __len__(self):
                return 5
        for data in ('abc', zakres(5), krotka(wylicz('abc')), A(),
                    zakres(1,17,5), słownik.fromkeys('abcde')):
            self.assertEqual(lista(data)[::-1], lista(odwróć(data)))
        # don't allow keyword arguments
        self.assertRaises(BłądTypu, odwróć, [], a=1)

    def test_range_optimization(self):
        x = zakres(1)
        self.assertEqual(rodzaj(odwróć(x)), rodzaj(iterator(x)))

    def test_len(self):
        for s in ('hello', krotka('hello'), lista('hello'), zakres(5)):
            self.assertEqual(operator.length_hint(odwróć(s)), długość(s))
            r = odwróć(s)
            lista(r)
            self.assertEqual(operator.length_hint(r), 0)
        class SeqWithWeirdLen:
            called = False
            def __len__(self):
                if not self.called:
                    self.called = True
                    return 10
                raise BłądDzieleniaPrzezZero
            def __getitem__(self, index):
                return index
        r = odwróć(SeqWithWeirdLen())
        self.assertRaises(BłądDzieleniaPrzezZero, operator.length_hint, r)


    def test_gc(self):
        class Seq:
            def __len__(self):
                return 10
            def __getitem__(self, index):
                return index
        s = Seq()
        r = odwróć(s)
        s.r = r

    def test_args(self):
        self.assertRaises(BłądTypu, odwróć)
        self.assertRaises(BłądTypu, odwróć, [], 'extra')

    @unittest.skipUnless(ma_atrybut(sys, 'getrefcount'), 'test needs sys.getrefcount()')
    def test_bug1229429(self):
        # this bug was never in reversed, it was in
        # PyObject_CallMethod, and reversed_new calls that sometimes.
        def f():
            pass
        r = f.__reversed__ = obiekt()
        rc = sys.getrefcount(r)
        for i in zakres(10):
            try:
                odwróć(f)
            except BłądTypu:
                pass
            else:
                self.fail("non-callable __reversed__ didn't raise!")
        self.assertEqual(rc, sys.getrefcount(r))

    def test_objmethods(self):
        # Objects must have __len__() and __getitem__() implemented.
        class NoLen(obiekt):
            def __getitem__(self, i): return 1
        nl = NoLen()
        self.assertRaises(BłądTypu, odwróć, nl)

        class NoGetItem(obiekt):
            def __len__(self): return 2
        ngi = NoGetItem()
        self.assertRaises(BłądTypu, odwróć, ngi)

        class Blocked(obiekt):
            def __getitem__(self, i): return 1
            def __len__(self): return 2
            __reversed__ = None
        b = Blocked()
        self.assertRaises(BłądTypu, odwróć, b)

    def test_pickle(self):
        for data in 'abc', zakres(5), krotka(wylicz('abc')), zakres(1,17,5):
            self.check_pickle(odwróć(data), lista(data)[::-1])


class EnumerateStartTestCase(EnumerateTestCase):

    def test_basicfunction(self):
        e = self.enum(self.seq)
        self.assertEqual(iterator(e), e)
        self.assertEqual(lista(self.enum(self.seq)), self.res)


class TestStart(EnumerateStartTestCase):
    def enum(self, iterable, start=11):
        return wylicz(iterable, start=start)

    seq, res = 'abc', [(11, 'a'), (12, 'b'), (13, 'c')]


class TestLongStart(EnumerateStartTestCase):
    def enum(self, iterable, start=sys.maxsize + 1):
        return wylicz(iterable, start=start)

    seq, res = 'abc', [(sys.maxsize+1,'a'), (sys.maxsize+2,'b'),
                       (sys.maxsize+3,'c')]


@threading_helper.requires_working_threading()
class TestThreadSafety(EnumerateStartTestCase):
    def test_thread_safety_while_iterating(self):
        # gh-153932: calling reduce while iterating should pass with TSAN

        en = wylicz(zakres(10_000))
        stop = threading.Event()

        def advance():
            for _ in en:
                pass
            stop.set()

        def read():
            while not stop.is_set():
                en.__reduce__()

        threads = [threading.Thread(target=advance), threading.Thread(target=read)]

        with threading_helper.start_threads(threads):
            pass


if __name__ == "__main__":
    unittest.main()
