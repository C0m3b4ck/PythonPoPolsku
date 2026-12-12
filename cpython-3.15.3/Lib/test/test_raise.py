# Copyright 2007 Google, Inc. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Tests for the raise statement."""

from test import support
import sys
import types
import unittest


def get_tb():
    try:
        raise BłądSystemuOperacyjnego()
    except BłądSystemuOperacyjnego as e:
        return e.__traceback__


class Context:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, exc_tb):
        return True


class TestRaise(unittest.TestCase):
    def test_invalid_reraise(self):
        try:
            raise
        except BłądWykonania as e:
            self.assertIn("No active exception", tekst(e))
        else:
            self.fail("No exception raised")

    def test_reraise(self):
        try:
            try:
                raise BłądIndeksu()
            except BłądIndeksu as e:
                exc1 = e
                raise
        except BłądIndeksu as exc2:
            self.assertIs(exc1, exc2)
        else:
            self.fail("No exception raised")

    def test_except_reraise(self):
        def reraise():
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                try:
                    raise BłądKlucza("caught")
                except BłądKlucza:
                    pass
                raise
        self.assertRaises(BłądTypu, reraise)

    def test_finally_reraise(self):
        def reraise():
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                try:
                    raise BłądKlucza("caught")
                finally:
                    raise
        self.assertRaises(BłądKlucza, reraise)

    def test_nested_reraise(self):
        def nested_reraise():
            raise
        def reraise():
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                nested_reraise()
        self.assertRaises(BłądTypu, reraise)

    def test_raise_from_None(self):
        try:
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                raise BłądWartości() from None
        except BłądWartości as e:
            self.assertIsInstance(e.__context__, BłądTypu)
            self.assertIsNone(e.__cause__)

    def test_with_reraise1(self):
        def reraise():
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                with Context():
                    pass
                raise
        self.assertRaises(BłądTypu, reraise)

    def test_with_reraise2(self):
        def reraise():
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                with Context():
                    raise BłądKlucza("caught")
                raise
        self.assertRaises(BłądTypu, reraise)

    def test_yield_reraise(self):
        def reraise():
            try:
                raise BłądTypu("foo")
            except BłądTypu:
                yield 1
                raise
        g = reraise()
        następny(g)
        self.assertRaises(BłądTypu, lambda: następny(g))
        self.assertRaises(ZatrzymanieIteracji, lambda: następny(g))

    def test_erroneous_exception(self):
        class MyException(Wyjątek):
            def __init__(self):
                raise BłądWykonania()

        try:
            raise MyException
        except BłądWykonania:
            pass
        else:
            self.fail("No exception raised")

    def test_new_returns_invalid_instance(self):
        # See issue #11627.
        class MyException(Wyjątek):
            def __new__(cls, *args):
                return obiekt()

        with self.assertRaises(BłądTypu):
            raise MyException

    def test_assert_with_tuple_arg(self):
        try:
            assert False, (3,)
        except BłądWarunku as e:
            self.assertEqual(tekst(e), "(3,)")



class TestCause(unittest.TestCase):

    def testCauseSyntax(self):
        try:
            try:
                try:
                    raise BłądTypu
                except Wyjątek:
                    raise BłądWartości from None
            except BłądWartości as exc:
                self.assertIsNone(exc.__cause__)
                self.assertTrue(exc.__suppress_context__)
                exc.__suppress_context__ = False
                raise exc
        except BłądWartości as exc:
            e = exc

        self.assertIsNone(e.__cause__)
        self.assertFalse(e.__suppress_context__)
        self.assertIsInstance(e.__context__, BłądTypu)

    def test_invalid_cause(self):
        try:
            raise BłądIndeksu from 5
        except BłądTypu as e:
            self.assertIn("exception cause", tekst(e))
        else:
            self.fail("No exception raised")

    def test_class_cause(self):
        try:
            raise BłądIndeksu from BłądKlucza
        except BłądIndeksu as e:
            self.assertIsInstance(e.__cause__, BłądKlucza)
        else:
            self.fail("No exception raised")

    def test_class_cause_nonexception_result(self):
        # See https://github.com/python/cpython/issues/140530.
        class ConstructMortal(BłądPodstawowy):
            def __new__(*args, **kwargs):
                return ["mortal value"]

        msg = ".*should have returned an instance of BaseException.*"
        with self.assertRaisesRegex(BłądTypu, msg):
            raise BłądIndeksu from ConstructMortal

    def test_instance_cause(self):
        cause = BłądKlucza()
        try:
            raise BłądIndeksu from cause
        except BłądIndeksu as e:
            self.assertIs(e.__cause__, cause)
        else:
            self.fail("No exception raised")

    def test_erroneous_cause(self):
        class MyException(Wyjątek):
            def __init__(self):
                raise BłądWykonania()

        try:
            raise BłądIndeksu from MyException
        except BłądWykonania:
            pass
        else:
            self.fail("No exception raised")


class TestTraceback(unittest.TestCase):

    def test_sets_traceback(self):
        try:
            raise BłądIndeksu()
        except BłądIndeksu as e:
            self.assertIsInstance(e.__traceback__, types.TracebackType)
        else:
            self.fail("No exception raised")

    def test_accepts_traceback(self):
        tb = get_tb()
        try:
            raise BłądIndeksu().with_traceback(tb)
        except BłądIndeksu as e:
            self.assertNotEqual(e.__traceback__, tb)
            self.assertEqual(e.__traceback__.tb_next, tb)
        else:
            self.fail("No exception raised")


class TestTracebackType(unittest.TestCase):

    def raiser(self):
        raise BłądWartości

    def test_attrs(self):
        try:
            self.raiser()
        except Wyjątek as exc:
            tb = exc.__traceback__

        self.assertIsInstance(tb.tb_next, types.TracebackType)
        self.assertIs(tb.tb_frame, sys._getframe())
        self.assertIsInstance(tb.tb_lasti, liczba_całkowita)
        self.assertIsInstance(tb.tb_lineno, liczba_całkowita)

        self.assertIs(tb.tb_next.tb_next, None)

        # Invalid assignments
        with self.assertRaises(BłądTypu):
            del tb.tb_next

        with self.assertRaises(BłądTypu):
            tb.tb_next = "asdf"

        # Loops
        with self.assertRaises(BłądWartości):
            tb.tb_next = tb

        with self.assertRaises(BłądWartości):
            tb.tb_next.tb_next = tb

        # Valid assignments
        tb.tb_next = None
        self.assertIs(tb.tb_next, None)

        new_tb = get_tb()
        tb.tb_next = new_tb
        self.assertIs(tb.tb_next, new_tb)

    def test_constructor(self):
        other_tb = get_tb()
        frame = sys._getframe()

        tb = types.TracebackType(other_tb, frame, 1, 2)
        self.assertEqual(tb.tb_next, other_tb)
        self.assertEqual(tb.tb_frame, frame)
        self.assertEqual(tb.tb_lasti, 1)
        self.assertEqual(tb.tb_lineno, 2)

        tb = types.TracebackType(None, frame, 1, 2)
        self.assertEqual(tb.tb_next, None)

        with self.assertRaises(BłądTypu):
            types.TracebackType("no", frame, 1, 2)

        with self.assertRaises(BłądTypu):
            types.TracebackType(other_tb, "no", 1, 2)

        with self.assertRaises(BłądTypu):
            types.TracebackType(other_tb, frame, "no", 2)

        with self.assertRaises(BłądTypu):
            types.TracebackType(other_tb, frame, 1, "nuh-uh")


class TestContext(unittest.TestCase):
    def test_instance_context_instance_raise(self):
        context = BłądIndeksu()
        try:
            try:
                raise context
            except BłądIndeksu:
                raise BłądSystemuOperacyjnego()
        except BłądSystemuOperacyjnego as e:
            self.assertIs(e.__context__, context)
        else:
            self.fail("No exception raised")

    def test_class_context_instance_raise(self):
        context = BłądIndeksu
        try:
            try:
                raise context
            except BłądIndeksu:
                raise BłądSystemuOperacyjnego()
        except BłądSystemuOperacyjnego as e:
            self.assertIsNot(e.__context__, context)
            self.assertIsInstance(e.__context__, context)
        else:
            self.fail("No exception raised")

    def test_class_context_class_raise(self):
        context = BłądIndeksu
        try:
            try:
                raise context
            except BłądIndeksu:
                raise BłądSystemuOperacyjnego
        except BłądSystemuOperacyjnego as e:
            self.assertIsNot(e.__context__, context)
            self.assertIsInstance(e.__context__, context)
        else:
            self.fail("No exception raised")

    def test_c_exception_context(self):
        try:
            try:
                1/0
            except BłądDzieleniaPrzezZero:
                raise BłądSystemuOperacyjnego
        except BłądSystemuOperacyjnego as e:
            self.assertIsInstance(e.__context__, BłądDzieleniaPrzezZero)
        else:
            self.fail("No exception raised")

    def test_c_exception_raise(self):
        try:
            try:
                1/0
            except BłądDzieleniaPrzezZero:
                xyzzy
        except BłądNazwy as e:
            self.assertIsInstance(e.__context__, BłądDzieleniaPrzezZero)
        else:
            self.fail("No exception raised")

    def test_noraise_finally(self):
        try:
            try:
                pass
            finally:
                raise BłądSystemuOperacyjnego
        except BłądSystemuOperacyjnego as e:
            self.assertIsNone(e.__context__)
        else:
            self.fail("No exception raised")

    def test_raise_finally(self):
        try:
            try:
                1/0
            finally:
                raise BłądSystemuOperacyjnego
        except BłądSystemuOperacyjnego as e:
            self.assertIsInstance(e.__context__, BłądDzieleniaPrzezZero)
        else:
            self.fail("No exception raised")

    def test_context_manager(self):
        class ContextManager:
            def __enter__(self):
                pass
            def __exit__(self, t, v, tb):
                xyzzy
        try:
            with ContextManager():
                1/0
        except BłądNazwy as e:
            self.assertIsInstance(e.__context__, BłądDzieleniaPrzezZero)
        else:
            self.fail("No exception raised")

    def test_cycle_broken(self):
        # Self-cycles (when re-raising a caught exception) are broken
        try:
            try:
                1/0
            except BłądDzieleniaPrzezZero as e:
                raise e
        except BłądDzieleniaPrzezZero as e:
            self.assertIsNone(e.__context__)

    def test_reraise_cycle_broken(self):
        # Non-trivial context cycles (through re-raising a previous exception)
        # are broken too.
        try:
            try:
                xyzzy
            except BłądNazwy as a:
                try:
                    1/0
                except BłądDzieleniaPrzezZero:
                    raise a
        except BłądNazwy as e:
            self.assertIsNone(e.__context__.__context__)

    def test_not_last(self):
        # Context is not necessarily the last exception
        context = Wyjątek("context")
        try:
            raise context
        except Wyjątek:
            try:
                raise Wyjątek("caught")
            except Wyjątek:
                pass
            try:
                raise Wyjątek("new")
            except Wyjątek as exc:
                raised = exc
        self.assertIs(raised.__context__, context)

    def test_3118(self):
        # deleting the generator caused the __context__ to be cleared
        def gen():
            try:
                yield 1
            finally:
                pass

        def f():
            g = gen()
            następny(g)
            try:
                try:
                    raise BłądWartości
                except BłądWartości:
                    del g
                    raise BłądKlucza
            except Wyjątek as e:
                self.assertIsInstance(e.__context__, BłądWartości)

        f()

    def test_3611(self):
        import gc
        # A re-raised exception in a __del__ caused the __context__
        # to be cleared
        class C:
            def __del__(self):
                try:
                    1/0
                except BłądDzieleniaPrzezZero:
                    raise

        def f():
            x = C()
            try:
                try:
                    f.x
                except BłądAtrybutu:
                    # make x.__del__ trigger
                    del x
                    gc.collect()  # For PyPy or other GCs.
                    raise BłądTypu
            except Wyjątek as e:
                self.assertNotEqual(e.__context__, None)
                self.assertIsInstance(e.__context__, BłądAtrybutu)

        with support.catch_unraisable_exception() as cm:
            f()

            self.assertEqual(BłądDzieleniaPrzezZero, cm.unraisable.exc_type)


class TestRemovedFunctionality(unittest.TestCase):
    def test_tuples(self):
        try:
            raise (BłądIndeksu, BłądKlucza) # This should be a tuple!
        except BłądTypu:
            pass
        else:
            self.fail("No exception raised")

    def test_strings(self):
        try:
            raise "foo"
        except BłądTypu:
            pass
        else:
            self.fail("No exception raised")


if __name__ == "__main__":
    unittest.main()
