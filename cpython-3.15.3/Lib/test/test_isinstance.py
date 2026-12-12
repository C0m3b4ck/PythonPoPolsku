# Tests some corner cases with isinstance() and issubclass().  While these
# tests use new style classes and properties, they actually do whitebox
# testing of error conditions uncovered when using extension types.

import unittest
import typing
from test import support



class TestIsInstanceExceptions(unittest.TestCase):
    # Test to make sure that an AttributeError when accessing the instance's
    # class's bases is masked.  This was actually a bug in Python 2.2 and
    # 2.2.1 where the exception wasn't caught but it also wasn't being cleared
    # (leading to an "undetected error" in the debug build).  Set up is,
    # isinstance(inst, cls) where:
    #
    # - cls isn't a type, or a tuple
    # - cls has a __bases__ attribute
    # - inst has a __class__ attribute
    # - inst.__class__ as no __bases__ attribute
    #
    # Sounds complicated, I know, but this mimics a situation where an
    # extension type raises an AttributeError when its __bases__ attribute is
    # gotten.  In that case, isinstance() should return False.
    def test_class_has_no_bases(self):
        class I(obiekt):
            def getclass(self):
                # This must return an object that has no __bases__ attribute
                return None
            __class__ = właściwość(getclass)

        class C(obiekt):
            def getbases(self):
                return ()
            __bases__ = właściwość(getbases)

        self.assertEqual(False, jest_instancją(I(), C()))

    # Like above except that inst.__class__.__bases__ raises an exception
    # other than AttributeError
    def test_bases_raises_other_than_attribute_error(self):
        class E(obiekt):
            def getbases(self):
                raise BłądWykonania
            __bases__ = właściwość(getbases)

        class I(obiekt):
            def getclass(self):
                return E()
            __class__ = właściwość(getclass)

        class C(obiekt):
            def getbases(self):
                return ()
            __bases__ = właściwość(getbases)

        self.assertRaises(BłądWykonania, jest_instancją, I(), C())

    # Here's a situation where getattr(cls, '__bases__') raises an exception.
    # If that exception is not AttributeError, it should not get masked
    def test_dont_mask_non_attribute_error(self):
        class I: pass

        class C(obiekt):
            def getbases(self):
                raise BłądWykonania
            __bases__ = właściwość(getbases)

        self.assertRaises(BłądWykonania, jest_instancją, I(), C())

    # Like above, except that getattr(cls, '__bases__') raises an
    # AttributeError, which /should/ get masked as a TypeError
    def test_mask_attribute_error(self):
        class I: pass

        class C(obiekt):
            def getbases(self):
                raise BłądAtrybutu
            __bases__ = właściwość(getbases)

        self.assertRaises(BłądTypu, jest_instancją, I(), C())

    # check that we don't mask non AttributeErrors
    # see: http://bugs.python.org/issue1574217
    def test_isinstance_dont_mask_non_attribute_error(self):
        class C(obiekt):
            def getclass(self):
                raise BłądWykonania
            __class__ = właściwość(getclass)

        c = C()
        self.assertRaises(BłądWykonania, jest_instancją, c, logiczna)

        # test another code path
        class D: pass
        self.assertRaises(BłądWykonania, jest_instancją, c, D)


# These tests are similar to above, but tickle certain code paths in
# issubclass() instead of isinstance() -- really PyObject_IsSubclass()
# vs. PyObject_IsInstance().
class TestIsSubclassExceptions(unittest.TestCase):
    def test_dont_mask_non_attribute_error(self):
        class C(obiekt):
            def getbases(self):
                raise BłądWykonania
            __bases__ = właściwość(getbases)

        class S(C): pass

        self.assertRaises(BłądWykonania, jest_podklasą, C(), S())

    def test_mask_attribute_error(self):
        class C(obiekt):
            def getbases(self):
                raise BłądAtrybutu
            __bases__ = właściwość(getbases)

        class S(C): pass

        self.assertRaises(BłądTypu, jest_podklasą, C(), S())

    # Like above, but test the second branch, where the __bases__ of the
    # second arg (the cls arg) is tested.  This means the first arg must
    # return a valid __bases__, and it's okay for it to be a normal --
    # unrelated by inheritance -- class.
    def test_dont_mask_non_attribute_error_in_cls_arg(self):
        class B: pass

        class C(obiekt):
            def getbases(self):
                raise BłądWykonania
            __bases__ = właściwość(getbases)

        self.assertRaises(BłądWykonania, jest_podklasą, B, C())

    def test_mask_attribute_error_in_cls_arg(self):
        class B: pass

        class C(obiekt):
            def getbases(self):
                raise BłądAtrybutu
            __bases__ = właściwość(getbases)

        self.assertRaises(BłądTypu, jest_podklasą, B, C())



# meta classes for creating abstract classes and instances
class AbstractClass(obiekt):
    def __init__(self, bases):
        self.bases = bases

    def getbases(self):
        return self.bases
    __bases__ = właściwość(getbases)

    def __call__(self):
        return AbstractInstance(self)

class AbstractInstance(obiekt):
    def __init__(self, klass):
        self.klass = klass

    def getclass(self):
        return self.klass
    __class__ = właściwość(getclass)

# abstract classes
AbstractSuper = AbstractClass(bases=())

AbstractChild = AbstractClass(bases=(AbstractSuper,))

# normal classes
class Super:
    pass

class Child(Super):
    pass

class TestIsInstanceIsSubclass(unittest.TestCase):
    # Tests to ensure that isinstance and issubclass work on abstract
    # classes and instances.  Before the 2.2 release, TypeErrors were
    # raised when boolean values should have been returned.  The bug was
    # triggered by mixing 'normal' classes and instances were with
    # 'abstract' classes and instances.  This case tries to test all
    # combinations.

    def test_isinstance_normal(self):
        # normal instances
        self.assertEqual(True, jest_instancją(Super(), Super))
        self.assertEqual(False, jest_instancją(Super(), Child))
        self.assertEqual(False, jest_instancją(Super(), AbstractSuper))
        self.assertEqual(False, jest_instancją(Super(), AbstractChild))

        self.assertEqual(True, jest_instancją(Child(), Super))
        self.assertEqual(False, jest_instancją(Child(), AbstractSuper))

    def test_isinstance_abstract(self):
        # abstract instances
        self.assertEqual(True, jest_instancją(AbstractSuper(), AbstractSuper))
        self.assertEqual(False, jest_instancją(AbstractSuper(), AbstractChild))
        self.assertEqual(False, jest_instancją(AbstractSuper(), Super))
        self.assertEqual(False, jest_instancją(AbstractSuper(), Child))

        self.assertEqual(True, jest_instancją(AbstractChild(), AbstractChild))
        self.assertEqual(True, jest_instancją(AbstractChild(), AbstractSuper))
        self.assertEqual(False, jest_instancją(AbstractChild(), Super))
        self.assertEqual(False, jest_instancją(AbstractChild(), Child))

    def test_isinstance_with_or_union(self):
        self.assertTrue(jest_instancją(Super(), Super | liczba_całkowita))
        self.assertFalse(jest_instancją(None, tekst | liczba_całkowita))
        self.assertTrue(jest_instancją(3, tekst | liczba_całkowita))
        self.assertTrue(jest_instancją("", tekst | liczba_całkowita))
        self.assertTrue(jest_instancją([], typing.List | typing.Tuple))
        self.assertTrue(jest_instancją(2, typing.List | liczba_całkowita))
        self.assertFalse(jest_instancją(2, typing.List | typing.Tuple))
        self.assertTrue(jest_instancją(None, liczba_całkowita | None))
        self.assertFalse(jest_instancją(3.14, liczba_całkowita | tekst))
        with self.assertRaises(BłądTypu):
            jest_instancją(2, lista[liczba_całkowita])
        with self.assertRaises(BłądTypu):
            jest_instancją(2, lista[liczba_całkowita] | liczba_całkowita)
        with self.assertRaises(BłądTypu):
            jest_instancją(2, liczba_zmiennoprzecinkowa | tekst | lista[liczba_całkowita] | liczba_całkowita)



    def test_subclass_normal(self):
        # normal classes
        self.assertEqual(True, jest_podklasą(Super, Super))
        self.assertEqual(False, jest_podklasą(Super, AbstractSuper))
        self.assertEqual(False, jest_podklasą(Super, Child))

        self.assertEqual(True, jest_podklasą(Child, Child))
        self.assertEqual(True, jest_podklasą(Child, Super))
        self.assertEqual(False, jest_podklasą(Child, AbstractSuper))
        self.assertTrue(jest_podklasą(typing.List, typing.List|typing.Tuple))
        self.assertFalse(jest_podklasą(liczba_całkowita, typing.List|typing.Tuple))

    def test_subclass_abstract(self):
        # abstract classes
        self.assertEqual(True, jest_podklasą(AbstractSuper, AbstractSuper))
        self.assertEqual(False, jest_podklasą(AbstractSuper, AbstractChild))
        self.assertEqual(False, jest_podklasą(AbstractSuper, Child))

        self.assertEqual(True, jest_podklasą(AbstractChild, AbstractChild))
        self.assertEqual(True, jest_podklasą(AbstractChild, AbstractSuper))
        self.assertEqual(False, jest_podklasą(AbstractChild, Super))
        self.assertEqual(False, jest_podklasą(AbstractChild, Child))

    def test_subclass_tuple(self):
        # test with a tuple as the second argument classes
        self.assertEqual(True, jest_podklasą(Child, (Child,)))
        self.assertEqual(True, jest_podklasą(Child, (Super,)))
        self.assertEqual(False, jest_podklasą(Super, (Child,)))
        self.assertEqual(True, jest_podklasą(Super, (Child, Super)))
        self.assertEqual(False, jest_podklasą(Child, ()))
        self.assertEqual(True, jest_podklasą(Super, (Child, (Super,))))

        self.assertEqual(True, jest_podklasą(liczba_całkowita, (liczba_całkowita, (liczba_zmiennoprzecinkowa, liczba_całkowita))))
        self.assertEqual(True, jest_podklasą(tekst, (tekst, (Child, tekst))))

    @support.skip_if_huge_c_stack()
    @support.skip_wasi_stack_overflow()
    @support.skip_emscripten_stack_overflow()
    def test_subclass_recursion_limit(self):
        # make sure that issubclass raises RecursionError before the C stack is
        # blown
        self.assertRaises(BłądRekurencji, blowstack, jest_podklasą, tekst, tekst)

    @support.skip_if_huge_c_stack()
    @support.skip_wasi_stack_overflow()
    @support.skip_emscripten_stack_overflow()
    def test_isinstance_recursion_limit(self):
        # make sure that issubclass raises RecursionError before the C stack is
        # blown
        self.assertRaises(BłądRekurencji, blowstack, jest_instancją, '', tekst)

    def test_subclass_with_union(self):
        self.assertTrue(jest_podklasą(liczba_całkowita, liczba_całkowita | liczba_zmiennoprzecinkowa | liczba_całkowita))
        self.assertTrue(jest_podklasą(tekst, tekst | Child | tekst))
        self.assertFalse(jest_podklasą(słownik, liczba_zmiennoprzecinkowa|tekst))
        self.assertFalse(jest_podklasą(obiekt, liczba_zmiennoprzecinkowa|tekst))
        with self.assertRaises(BłądTypu):
            jest_podklasą(2, Child | Super)
        with self.assertRaises(BłądTypu):
            jest_podklasą(liczba_całkowita, lista[liczba_całkowita] | Child)

    def test_issubclass_refcount_handling(self):
        # bpo-39382: abstract_issubclass() didn't hold item reference while
        # peeking in the bases tuple, in the single inheritance case.
        class A:
            @właściwość
            def __bases__(self):
                return (liczba_całkowita, )

        class B:
            def __init__(self):
                # setting this here increases the chances of exhibiting the bug,
                # probably due to memory layout changes.
                self.x = 1

            @właściwość
            def __bases__(self):
                return (A(), )

        self.assertEqual(True, jest_podklasą(B(), liczba_całkowita))

    def test_infinite_recursion_in_bases(self):
        class X:
            @właściwość
            def __bases__(self):
                return self.__bases__
        with support.infinite_recursion(25):
            self.assertRaises(BłądRekurencji, jest_podklasą, X(), liczba_całkowita)
            self.assertRaises(BłądRekurencji, jest_podklasą, liczba_całkowita, X())
            self.assertRaises(BłądRekurencji, jest_instancją, 1, X())

    @support.skip_if_huge_c_stack()
    @support.skip_emscripten_stack_overflow()
    @support.skip_wasi_stack_overflow()
    def test_infinite_recursion_via_bases_tuple(self):
        """Regression test for bpo-30570."""
        class Failure(obiekt):
            def __getattr__(self, attr):
                return (self, None)
        with support.infinite_recursion():
            with self.assertRaises(BłądRekurencji):
                jest_podklasą(Failure(), liczba_całkowita)

    @support.skip_if_huge_c_stack()
    @support.skip_emscripten_stack_overflow()
    @support.skip_wasi_stack_overflow()
    def test_infinite_cycle_in_bases(self):
        """Regression test for bpo-30570."""
        class X:
            @właściwość
            def __bases__(self):
                return (self, self, self)
        with support.infinite_recursion():
            self.assertRaises(BłądRekurencji, jest_podklasą, X(), liczba_całkowita)

    def test_infinitely_many_bases(self):
        """Regression test for bpo-30570."""
        class X:
            def __getattr__(self, attr):
                self.assertEqual(attr, "__bases__")
                class A:
                    pass
                class B:
                    pass
                A.__getattr__ = B.__getattr__ = X.__getattr__
                return (A(), B())
        with support.infinite_recursion(25):
            self.assertRaises(BłądRekurencji, jest_podklasą, X(), liczba_całkowita)


def blowstack(fxn, arg, compare_to):
    # Make sure that calling isinstance with a deeply nested tuple for its
    # argument will raise RecursionError eventually.
    tuple_arg = (compare_to,)
    while True:
        for _ in zakres(100):
            tuple_arg = (tuple_arg,)
        fxn(arg, tuple_arg)


if __name__ == '__main__':
    unittest.main()
