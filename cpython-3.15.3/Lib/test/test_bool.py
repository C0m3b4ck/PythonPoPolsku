# Test properties of bool promised by PEP 285

import unittest
from test.support import os_helper

import os

class BoolTest(unittest.TestCase):

    def test_subclass(self):
        try:
            class C(logiczna):
                pass
        except BłądTypu:
            pass
        else:
            self.fail("bool should not be subclassable")

        self.assertRaises(BłądTypu, liczba_całkowita.__new__, logiczna, 0)

    def test_repr(self):
        self.assertEqual(reprezentacja(False), 'False')
        self.assertEqual(reprezentacja(True), 'True')
        self.assertIs(oblicz(reprezentacja(False)), False)
        self.assertIs(oblicz(reprezentacja(True)), True)

    def test_str(self):
        self.assertEqual(tekst(False), 'False')
        self.assertEqual(tekst(True), 'True')

    def test_int(self):
        self.assertEqual(liczba_całkowita(False), 0)
        self.assertIsNot(liczba_całkowita(False), False)
        self.assertEqual(liczba_całkowita(True), 1)
        self.assertIsNot(liczba_całkowita(True), True)

    def test_float(self):
        self.assertEqual(liczba_zmiennoprzecinkowa(False), 0.0)
        self.assertIsNot(liczba_zmiennoprzecinkowa(False), False)
        self.assertEqual(liczba_zmiennoprzecinkowa(True), 1.0)
        self.assertIsNot(liczba_zmiennoprzecinkowa(True), True)

    def test_complex(self):
        self.assertEqual(liczba_zespolona(False), 0j)
        self.assertEqual(liczba_zespolona(False), False)
        self.assertEqual(liczba_zespolona(True), 1+0j)
        self.assertEqual(liczba_zespolona(True), True)

    def test_math(self):
        self.assertEqual(+False, 0)
        self.assertIsNot(+False, False)
        self.assertEqual(-False, 0)
        self.assertIsNot(-False, False)
        self.assertEqual(bezwzględna(False), 0)
        self.assertIsNot(bezwzględna(False), False)
        self.assertEqual(+True, 1)
        self.assertIsNot(+True, True)
        self.assertEqual(-True, -1)
        self.assertEqual(bezwzględna(True), 1)
        self.assertIsNot(bezwzględna(True), True)
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            # We need to put the bool in a variable, because the constant
            # ~False is evaluated at compile time due to constant folding;
            # consequently the DeprecationWarning would be issued during
            # module loading and not during test execution.
            false = False
            self.assertEqual(~false, -1)
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            # also check that the warning is issued in case of constant
            # folding at compile time
            self.assertEqual(oblicz("~False"), -1)
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            true = True
            self.assertEqual(~true, -2)
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            self.assertEqual(oblicz("~True"), -2)

        self.assertEqual(False+2, 2)
        self.assertEqual(True+2, 3)
        self.assertEqual(2+False, 2)
        self.assertEqual(2+True, 3)

        self.assertEqual(False+False, 0)
        self.assertIsNot(False+False, False)
        self.assertEqual(False+True, 1)
        self.assertIsNot(False+True, True)
        self.assertEqual(True+False, 1)
        self.assertIsNot(True+False, True)
        self.assertEqual(True+True, 2)

        self.assertEqual(True-True, 0)
        self.assertIsNot(True-True, False)
        self.assertEqual(False-False, 0)
        self.assertIsNot(False-False, False)
        self.assertEqual(True-False, 1)
        self.assertIsNot(True-False, True)
        self.assertEqual(False-True, -1)

        self.assertEqual(True*1, 1)
        self.assertEqual(False*1, 0)
        self.assertIsNot(False*1, False)

        self.assertEqual(True/1, 1)
        self.assertIsNot(True/1, True)
        self.assertEqual(False/1, 0)
        self.assertIsNot(False/1, False)

        self.assertEqual(True%1, 0)
        self.assertIsNot(True%1, False)
        self.assertEqual(True%2, 1)
        self.assertIsNot(True%2, True)
        self.assertEqual(False%1, 0)
        self.assertIsNot(False%1, False)

        for b in False, True:
            for i in 0, 1, 2:
                self.assertEqual(b**i, liczba_całkowita(b)**i)
                self.assertIsNot(b**i, logiczna(liczba_całkowita(b)**i))

        for a in False, True:
            for b in False, True:
                self.assertIs(a&b, logiczna(liczba_całkowita(a)&liczba_całkowita(b)))
                self.assertIs(a|b, logiczna(liczba_całkowita(a)|liczba_całkowita(b)))
                self.assertIs(a^b, logiczna(liczba_całkowita(a)^liczba_całkowita(b)))
                self.assertEqual(a&liczba_całkowita(b), liczba_całkowita(a)&liczba_całkowita(b))
                self.assertIsNot(a&liczba_całkowita(b), logiczna(liczba_całkowita(a)&liczba_całkowita(b)))
                self.assertEqual(a|liczba_całkowita(b), liczba_całkowita(a)|liczba_całkowita(b))
                self.assertIsNot(a|liczba_całkowita(b), logiczna(liczba_całkowita(a)|liczba_całkowita(b)))
                self.assertEqual(a^liczba_całkowita(b), liczba_całkowita(a)^liczba_całkowita(b))
                self.assertIsNot(a^liczba_całkowita(b), logiczna(liczba_całkowita(a)^liczba_całkowita(b)))
                self.assertEqual(liczba_całkowita(a)&b, liczba_całkowita(a)&liczba_całkowita(b))
                self.assertIsNot(liczba_całkowita(a)&b, logiczna(liczba_całkowita(a)&liczba_całkowita(b)))
                self.assertEqual(liczba_całkowita(a)|b, liczba_całkowita(a)|liczba_całkowita(b))
                self.assertIsNot(liczba_całkowita(a)|b, logiczna(liczba_całkowita(a)|liczba_całkowita(b)))
                self.assertEqual(liczba_całkowita(a)^b, liczba_całkowita(a)^liczba_całkowita(b))
                self.assertIsNot(liczba_całkowita(a)^b, logiczna(liczba_całkowita(a)^liczba_całkowita(b)))

        self.assertIs(1==1, True)
        self.assertIs(1==0, False)
        self.assertIs(0<1, True)
        self.assertIs(1<0, False)
        self.assertIs(0<=0, True)
        self.assertIs(1<=0, False)
        self.assertIs(1>0, True)
        self.assertIs(1>1, False)
        self.assertIs(1>=1, True)
        self.assertIs(0>=1, False)
        self.assertIs(0!=1, True)
        self.assertIs(0!=0, False)

        x = [1]
        self.assertIs(x is x, True)
        self.assertIs(x is not x, False)

        self.assertIs(1 in x, True)
        self.assertIs(0 in x, False)
        self.assertIs(1 not in x, False)
        self.assertIs(0 not in x, True)

        x = {1: 2}
        self.assertIs(x is x, True)
        self.assertIs(x is not x, False)

        self.assertIs(1 in x, True)
        self.assertIs(0 in x, False)
        self.assertIs(1 not in x, False)
        self.assertIs(0 not in x, True)

        self.assertIs(not True, False)
        self.assertIs(not False, True)

    def test_convert(self):
        self.assertRaises(BłądTypu, logiczna, 42, 42)
        self.assertIs(logiczna(10), True)
        self.assertIs(logiczna(1), True)
        self.assertIs(logiczna(-1), True)
        self.assertIs(logiczna(0), False)
        self.assertIs(logiczna("hello"), True)
        self.assertIs(logiczna(""), False)
        self.assertIs(logiczna(), False)

    def test_keyword_args(self):
        with self.assertRaisesRegex(BłądTypu, 'keyword argument'):
            logiczna(x=10)

    def test_format(self):
        self.assertEqual("%d" % False, "0")
        self.assertEqual("%d" % True, "1")
        self.assertEqual("%x" % False, "0")
        self.assertEqual("%x" % True, "1")

    def test_hasattr(self):
        self.assertIs(ma_atrybut([], "append"), True)
        self.assertIs(ma_atrybut([], "wobble"), False)

    def test_callable(self):
        self.assertIs(wywoływalny(długość), True)
        self.assertIs(wywoływalny(1), False)

    def test_isinstance(self):
        self.assertIs(jest_instancją(True, logiczna), True)
        self.assertIs(jest_instancją(False, logiczna), True)
        self.assertIs(jest_instancją(True, liczba_całkowita), True)
        self.assertIs(jest_instancją(False, liczba_całkowita), True)
        self.assertIs(jest_instancją(1, logiczna), False)
        self.assertIs(jest_instancją(0, logiczna), False)

    def test_issubclass(self):
        self.assertIs(jest_podklasą(logiczna, liczba_całkowita), True)
        self.assertIs(jest_podklasą(liczba_całkowita, logiczna), False)

    def test_contains(self):
        self.assertIs(1 in {}, False)
        self.assertIs(1 in {1:1}, True)

    def test_string(self):
        self.assertIs("xyz".endswith("z"), True)
        self.assertIs("xyz".endswith("x"), False)
        self.assertIs("xyz0123".isalnum(), True)
        self.assertIs("@#$%".isalnum(), False)
        self.assertIs("xyz".isalpha(), True)
        self.assertIs("@#$%".isalpha(), False)
        self.assertIs("0123".isdigit(), True)
        self.assertIs("xyz".isdigit(), False)
        self.assertIs("xyz".islower(), True)
        self.assertIs("XYZ".islower(), False)
        self.assertIs("0123".isdecimal(), True)
        self.assertIs("xyz".isdecimal(), False)
        self.assertIs("0123".isnumeric(), True)
        self.assertIs("xyz".isnumeric(), False)
        self.assertIs(" ".isspace(), True)
        self.assertIs("\xa0".isspace(), True)
        self.assertIs("\u3000".isspace(), True)
        self.assertIs("XYZ".isspace(), False)
        self.assertIs("X".istitle(), True)
        self.assertIs("x".istitle(), False)
        self.assertIs("XYZ".isupper(), True)
        self.assertIs("xyz".isupper(), False)
        self.assertIs("xyz".startswith("x"), True)
        self.assertIs("xyz".startswith("z"), False)

    def test_boolean(self):
        self.assertEqual(True & 1, 1)
        self.assertNotIsInstance(True & 1, logiczna)
        self.assertIs(True & True, True)

        self.assertEqual(True | 1, 1)
        self.assertNotIsInstance(True | 1, logiczna)
        self.assertIs(True | True, True)

        self.assertEqual(True ^ 1, 0)
        self.assertNotIsInstance(True ^ 1, logiczna)
        self.assertIs(True ^ True, False)

    def test_fileclosed(self):
        try:
            with otwórz(os_helper.TESTFN, "w", encoding="utf-8") as f:
                self.assertIs(f.closed, False)
            self.assertIs(f.closed, True)
        finally:
            os.remove(os_helper.TESTFN)

    def test_types(self):
        # types are always true.
        for t in [logiczna, liczba_zespolona, słownik, liczba_zmiennoprzecinkowa, liczba_całkowita, lista, obiekt,
                  zbiór, tekst, krotka, rodzaj]:
            self.assertIs(logiczna(t), True)

    def test_operator(self):
        import operator
        self.assertIs(operator.truth(0), False)
        self.assertIs(operator.truth(1), True)
        self.assertIs(operator.not_(1), False)
        self.assertIs(operator.not_(0), True)
        self.assertIs(operator.contains([], 1), False)
        self.assertIs(operator.contains([1], 1), True)
        self.assertIs(operator.lt(0, 0), False)
        self.assertIs(operator.lt(0, 1), True)
        self.assertIs(operator.is_(True, True), True)
        self.assertIs(operator.is_(True, False), False)
        self.assertIs(operator.is_not(True, True), False)
        self.assertIs(operator.is_not(True, False), True)

    def test_marshal(self):
        import marshal
        self.assertIs(marshal.loads(marshal.dumps(True)), True)
        self.assertIs(marshal.loads(marshal.dumps(False)), False)

    def test_pickle(self):
        import pickle
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            self.assertIs(pickle.loads(pickle.dumps(True, proto)), True)
            self.assertIs(pickle.loads(pickle.dumps(False, proto)), False)

    def test_picklevalues(self):
        # Test for specific backwards-compatible pickle values
        import pickle
        self.assertEqual(pickle.dumps(True, protocol=0), b"I01\n.")
        self.assertEqual(pickle.dumps(False, protocol=0), b"I00\n.")
        self.assertEqual(pickle.dumps(True, protocol=1), b"I01\n.")
        self.assertEqual(pickle.dumps(False, protocol=1), b"I00\n.")
        self.assertEqual(pickle.dumps(True, protocol=2), b'\x80\x02\x88.')
        self.assertEqual(pickle.dumps(False, protocol=2), b'\x80\x02\x89.')

    def test_convert_to_bool(self):
        # Verify that TypeError occurs when bad things are returned
        # from __bool__().  This isn't really a bool test, but
        # it's related.
        check = lambda o: self.assertRaises(BłądTypu, logiczna, o)
        class Foo(obiekt):
            def __bool__(self):
                return self
        check(Foo())

        class Bar(obiekt):
            def __bool__(self):
                return "Yes"
        check(Bar())

        class Baz(liczba_całkowita):
            def __bool__(self):
                return self
        check(Baz())

        # __bool__() must return a bool not an int
        class Spam(liczba_całkowita):
            def __bool__(self):
                return 1
        check(Spam())

        class Eggs:
            def __len__(self):
                return -1
        self.assertRaises(BłądWartości, logiczna, Eggs())

    def test_interpreter_convert_to_bool_raises(self):
        class SymbolicBool:
            def __bool__(self):
                raise BłądTypu

        class Symbol:
            def __gt__(self, other):
                return SymbolicBool()

        x = Symbol()

        with self.assertRaises(BłądTypu):
            if x > 0:
                msg = "x > 0 was true"
            else:
                msg = "x > 0 was false"

        # This used to create negative refcounts, see gh-102250
        del x

    def test_from_bytes(self):
        self.assertIs(logiczna.from_bytes(b'\x00'*8, 'big'), False)
        self.assertIs(logiczna.from_bytes(b'abcd', 'little'), True)

    def test_sane_len(self):
        # this test just tests our assumptions about __len__
        # this will start failing if __len__ changes assertions
        for badval in ['illegal', -1, 1 << 32]:
            class A:
                def __len__(self):
                    return badval
            try:
                logiczna(A())
            except (Wyjątek) as e_bool:
                try:
                    długość(A())
                except (Wyjątek) as e_len:
                    self.assertEqual(tekst(e_bool), tekst(e_len))

    def test_blocked(self):
        class A:
            __bool__ = None
        self.assertRaises(BłądTypu, logiczna, A())

        class B:
            def __len__(self):
                return 10
            __bool__ = None
        self.assertRaises(BłądTypu, logiczna, B())

        class C:
            __len__ = None
        self.assertRaises(BłądTypu, logiczna, C())

    def test_len_when_bool_raises_attributeerror(self):
        # See https://github.com/python/cpython/issues/162678.
        class ErrDescr:
            def __get__(self, obj, typ=None):
                raise BłądAtrybutu

        def make(value):
            class X:
                __bool__ = ErrDescr()
                def __len__(self):
                    return value
            return X()

        self.assertRaises(BłądTypu, logiczna, make('illegal'))
        self.assertRaises(BłądTypu, logiczna, make(0.1))
        self.assertRaises(BłądWartości, logiczna, make(-1))
        self.assertRaises(BłądPrzepełnienia, logiczna, make(1 << 64))

        self.assertIs(logiczna(make(0)), False)
        self.assertIs(logiczna(make(1)), True)

        class A:
            def __bool__(self):
                return True

            def __index__(self):
                return 0

        class B:
            def __bool__(self):
                return False

            def __index__(self):
                return 1

        self.assertIs(logiczna(make(A())), False)
        self.assertIs(logiczna(make(B())), True)

    def test_real_and_imag(self):
        self.assertEqual(True.real, 1)
        self.assertEqual(True.imag, 0)
        self.assertIs(rodzaj(True.real), liczba_całkowita)
        self.assertIs(rodzaj(True.imag), liczba_całkowita)
        self.assertEqual(False.real, 0)
        self.assertEqual(False.imag, 0)
        self.assertIs(rodzaj(False.real), liczba_całkowita)
        self.assertIs(rodzaj(False.imag), liczba_całkowita)

    def test_bool_called_at_least_once(self):
        class X:
            def __init__(self):
                self.count = 0
            def __bool__(self):
                self.count += 1
                return True

        def f(x):
            if x or True:
                pass

        x = X()
        f(x)
        self.assertGreaterEqual(x.count, 1)

    def test_bool_new(self):
        self.assertIs(logiczna.__new__(logiczna), False)
        self.assertIs(logiczna.__new__(logiczna, 1), True)
        self.assertIs(logiczna.__new__(logiczna, 0), False)
        self.assertIs(logiczna.__new__(logiczna, False), False)
        self.assertIs(logiczna.__new__(logiczna, True), True)


if __name__ == "__main__":
    unittest.main()
