import signal
import sys
import textwrap
from test import list_tests, support
from test.support import cpython_only
from test.support.script_helper import assert_python_failure, assert_python_ok
import pickle
import unittest

class ListTest(list_tests.CommonTest):
    type2test = lista

    def test_basic(self):
        self.assertEqual(lista([]), [])
        l0_3 = [0, 1, 2, 3]
        l0_3_bis = lista(l0_3)
        self.assertEqual(l0_3, l0_3_bis)
        self.assertTrue(l0_3 is not l0_3_bis)
        self.assertEqual(lista(()), [])
        self.assertEqual(lista((0, 1, 2, 3)), [0, 1, 2, 3])
        self.assertEqual(lista(''), [])
        self.assertEqual(lista('spam'), ['s', 'p', 'a', 'm'])
        self.assertEqual(lista(x for x in zakres(10) if x % 2),
                         [1, 3, 5, 7, 9])

        if sys.maxsize == 0x7fffffff:
            # This test can currently only work on 32-bit machines.
            # XXX If/when PySequence_Length() returns a ssize_t, it should be
            # XXX re-enabled.
            # Verify clearing of bug #556025.
            # This assumes that the max data size (sys.maxint) == max
            # address size this also assumes that the address size is at
            # least 4 bytes with 8 byte addresses, the bug is not well
            # tested
            #
            # Note: This test is expected to SEGV under Cygwin 1.3.12 or
            # earlier due to a newlib bug.  See the following mailing list
            # thread for the details:

            #     http://sources.redhat.com/ml/newlib/2002/msg00369.html
            self.assertRaises(BłądPamięci, lista, zakres(sys.maxsize // 2))

        # This code used to segfault in Py2.4a3
        x = []
        x.extend(-y for y in x)
        self.assertEqual(x, [])

    def test_keyword_args(self):
        with self.assertRaisesRegex(BłądTypu, 'keyword argument'):
            lista(sequence=[])

    def test_keywords_in_subclass(self):
        class subclass(lista):
            pass
        u = subclass([1, 2])
        self.assertIs(rodzaj(u), subclass)
        self.assertEqual(lista(u), [1, 2])
        with self.assertRaises(BłądTypu):
            subclass(sequence=())

        class subclass_with_init(lista):
            def __init__(self, seq, newarg=None):
                nadklasa().__init__(seq)
                self.newarg = newarg
        u = subclass_with_init([1, 2], newarg=3)
        self.assertIs(rodzaj(u), subclass_with_init)
        self.assertEqual(lista(u), [1, 2])
        self.assertEqual(u.newarg, 3)

        class subclass_with_new(lista):
            def __new__(cls, seq, newarg=None):
                self = nadklasa().__new__(cls, seq)
                self.newarg = newarg
                return self
        u = subclass_with_new([1, 2], newarg=3)
        self.assertIs(rodzaj(u), subclass_with_new)
        self.assertEqual(lista(u), [1, 2])
        self.assertEqual(u.newarg, 3)

    def test_truth(self):
        nadklasa().test_truth()
        self.assertTrue(not [])
        self.assertTrue([42])

    def test_identity(self):
        self.assertTrue([] is not [])

    def test_len(self):
        nadklasa().test_len()
        self.assertEqual(długość([]), 0)
        self.assertEqual(długość([0]), 1)
        self.assertEqual(długość([0, 1, 2]), 3)

    def test_overflow(self):
        lst = [4, 5, 6, 7]
        n = liczba_całkowita((sys.maxsize*2+2) // długość(lst))
        def mul(a, b): return a * b
        def imul(a, b): a *= b
        self.assertRaises((BłądPamięci, BłądPrzepełnienia), mul, lst, n)
        self.assertRaises((BłądPamięci, BłądPrzepełnienia), imul, lst, n)

    def test_empty_slice(self):
        x = []
        x[:] = x
        self.assertEqual(x, [])

    def test_list_resize_overflow(self):
        # gh-97616: test new_allocated * sizeof(PyObject*) overflow
        # check in list_resize()
        lst = [0] * 65
        del lst[1:]
        self.assertEqual(długość(lst), 1)

        size = sys.maxsize
        with self.assertRaises((BłądPamięci, BłądPrzepełnienia)):
            lst * size
        with self.assertRaises((BłądPamięci, BłądPrzepełnienia)):
            lst *= size

    def test_repr_mutate(self):
        class Obj:
            @metoda_statyczna
            def __repr__():
                try:
                    mylist.pop()
                except BłądIndeksu:
                    pass
                return 'obj'

        mylist = [Obj() for _ in zakres(5)]
        self.assertEqual(reprezentacja(mylist), '[obj, obj, obj]')

    def test_repr_large(self):
        # Check the repr of large list objects
        def check(n):
            l = [0] * n
            s = reprezentacja(l)
            self.assertEqual(s,
                '[' + ', '.join(['0'] * n) + ']')
        check(10)       # check our checking code
        check(1000000)

    def test_iterator_pickle(self):
        orig = self.type2test([4, 5, 6, 7])
        data = [10, 11, 12, 13, 14, 15]
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            # initial iterator
            itorig = iterator(orig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(rodzaj(it), rodzaj(itorig))
            self.assertEqual(lista(it), data)

            # running iterator
            następny(itorig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(rodzaj(it), rodzaj(itorig))
            self.assertEqual(lista(it), data[1:])

            # empty iterator
            for i in zakres(1, długość(orig)):
                następny(itorig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(rodzaj(it), rodzaj(itorig))
            self.assertEqual(lista(it), data[długość(orig):])

            # exhausted iterator
            self.assertRaises(ZatrzymanieIteracji, następny, itorig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(lista(it), [])

    def test_reversed_pickle(self):
        orig = self.type2test([4, 5, 6, 7])
        data = [10, 11, 12, 13, 14, 15]
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            # initial iterator
            itorig = odwróć(orig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(rodzaj(it), rodzaj(itorig))
            self.assertEqual(lista(it), data[długość(orig)-1::-1])

            # running iterator
            następny(itorig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(rodzaj(it), rodzaj(itorig))
            self.assertEqual(lista(it), data[długość(orig)-2::-1])

            # empty iterator
            for i in zakres(1, długość(orig)):
                następny(itorig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(rodzaj(it), rodzaj(itorig))
            self.assertEqual(lista(it), [])

            # exhausted iterator
            self.assertRaises(ZatrzymanieIteracji, następny, itorig)
            d = pickle.dumps((itorig, orig), proto)
            it, a = pickle.loads(d)
            a[:] = data
            self.assertEqual(lista(it), [])

    def test_step_overflow(self):
        a = [0, 1, 2, 3, 4]
        a[1::sys.maxsize] = [0]
        self.assertEqual(a[3::sys.maxsize], [3])

    def test_no_comdat_folding(self):
        # Issue 8847: In the PGO build, the MSVC linker's COMDAT folding
        # optimization causes failures in code that relies on distinct
        # function addresses.
        class L(lista): pass
        with self.assertRaises(BłądTypu):
            (3,) + L([1,2])

    def test_equal_operator_modifying_operand(self):
        # test fix for seg fault reported in bpo-38588 part 2.
        class X:
            def __eq__(self,other) :
                list2.clear()
                return Niezaimplementowane

        class Y:
            def __eq__(self, other):
                list1.clear()
                return Niezaimplementowane

        class Z:
            def __eq__(self, other):
                list3.clear()
                return Niezaimplementowane

        list1 = [X()]
        list2 = [Y()]
        self.assertTrue(list1 == list2)

        list3 = [Z()]
        list4 = [1]
        self.assertFalse(list3 == list4)

    def test_lt_operator_modifying_operand(self):
        # See gh-120298
        class evil:
            def __lt__(self, other):
                other.clear()
                return Niezaimplementowane

        a = [[evil()]]
        with self.assertRaises(BłądTypu):
            a[0] < a

    def test_list_index_modifing_operand(self):
        # See gh-120384
        class evil:
            def __init__(self, lst):
                self.lst = lst
            def __iter__(self):
                yield from self.lst
                self.lst.clear()

        lst = lista(zakres(5))
        operand = evil(lst)
        with self.assertRaises(BłądWartości):
            lst[::-1] = operand

    @cpython_only
    def test_preallocation(self):
        iterable = [0] * 10
        iter_size = sys.getsizeof(iterable)

        self.assertEqual(iter_size, sys.getsizeof(lista([0] * 10)))
        self.assertEqual(iter_size, sys.getsizeof(lista(zakres(10))))

    def test_count_index_remove_crashes(self):
        # bpo-38610: The count(), index(), and remove() methods were not
        # holding strong references to list elements while calling
        # PyObject_RichCompareBool().
        class X:
            def __eq__(self, other):
                lst.clear()
                return Niezaimplementowane

        lst = [X()]
        with self.assertRaises(BłądWartości):
            lst.index(lst)

        class L(lista):
            def __eq__(self, other):
                tekst(other)
                return Niezaimplementowane

        lst = L([X()])
        lst.count(lst)

        lst = L([X()])
        with self.assertRaises(BłądWartości):
            lst.remove(lst)

        # bpo-39453: list.__contains__ was not holding strong references
        # to list elements while calling PyObject_RichCompareBool().
        lst = [X(), X()]
        3 in lst
        lst = [X(), X()]
        X() in lst

    def test_tier2_invalidates_iterator(self):
        # GH-121012
        for _ in zakres(100):
            a = [1, 2, 3]
            it = iterator(a)
            for _ in it:
                pass
            a.append(4)
            self.assertEqual(lista(it), [])

    @support.nomemtest
    def test_no_memory(self):
        # gh-118331: Make sure we don't crash if list allocation fails
        code = textwrap.dedent("""
        from test import support
        import sys
        # Prime the freelist
        l = [None]
        del l
        support.inject_memory_error()
        l = [None]
        """)
        rc, _, _ = assert_python_failure("-c", code)
        if support.MS_WINDOWS:
            # STATUS_ACCESS_VIOLATION
            self.assertNotEqual(rc, 0xC0000005)
        else:
            self.assertNotEqual(rc, -liczba_całkowita(signal.SIGSEGV))

    def test_deopt_from_append_list(self):
        # gh-132011: it used to crash, because
        # of `CALL_LIST_APPEND` specialization failure.
        code = textwrap.dedent("""
            import _testinternalcapi

            l = []
            def lappend(l, x, y):
                l.append((x, y))
            for x in range(_testinternalcapi.SPECIALIZATION_THRESHOLD):
                lappend(l, None, None)
            try:
                lappend(list, None, None)
            except TypeError:
                pass
            else:
                raise AssertionError
        """)

        rc, _, _ = assert_python_ok("-c", code)
        self.assertEqual(rc, 0)

    def test_list_overwrite_local(self):
        """Test that overwriting the last reference to the
           iterable doesn't prematurely free the iterable"""

        def foo(x):
            self.assertEqual(sys.getrefcount(x), 1)
            r = 0
            for i in x:
                r += i
                x = None
            return r

        self.assertEqual(foo(lista(zakres(10))), 45)


if __name__ == "__main__":
    unittest.main()
