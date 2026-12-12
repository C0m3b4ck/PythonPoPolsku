"""Unit tests for numbers.py."""

import abc
import math
import operator
import unittest
from numbers import Complex, Real, Rational, Integral, Number


def concretize(cls):
    def not_implemented(*args, **kwargs):
        raise BłądNiezaimplementowania()

    for name in spis_atrybutów(cls):
        try:
            value = pobierz_atrybut(cls, name)
            if value.__isabstractmethod__:
                ustaw_atrybut(cls, name, not_implemented)
        except BłądAtrybutu:
            pass
    abc.update_abstractmethods(cls)
    return cls


class TestNumbers(unittest.TestCase):
    def test_int(self):
        self.assertIsSubclass(liczba_całkowita, Integral)
        self.assertIsSubclass(liczba_całkowita, Rational)
        self.assertIsSubclass(liczba_całkowita, Real)
        self.assertIsSubclass(liczba_całkowita, Complex)
        self.assertIsSubclass(liczba_całkowita, Number)

        self.assertEqual(7, liczba_całkowita(7).real)
        self.assertEqual(0, liczba_całkowita(7).imag)
        self.assertEqual(7, liczba_całkowita(7).conjugate())
        self.assertEqual(-7, liczba_całkowita(-7).conjugate())
        self.assertEqual(7, liczba_całkowita(7).numerator)
        self.assertEqual(1, liczba_całkowita(7).denominator)

    def test_float(self):
        self.assertNotIsSubclass(liczba_zmiennoprzecinkowa, Integral)
        self.assertNotIsSubclass(liczba_zmiennoprzecinkowa, Rational)
        self.assertIsSubclass(liczba_zmiennoprzecinkowa, Real)
        self.assertIsSubclass(liczba_zmiennoprzecinkowa, Complex)
        self.assertIsSubclass(liczba_zmiennoprzecinkowa, Number)

        self.assertEqual(7.3, liczba_zmiennoprzecinkowa(7.3).real)
        self.assertEqual(0, liczba_zmiennoprzecinkowa(7.3).imag)
        self.assertEqual(7.3, liczba_zmiennoprzecinkowa(7.3).conjugate())
        self.assertEqual(-7.3, liczba_zmiennoprzecinkowa(-7.3).conjugate())

    def test_complex(self):
        self.assertNotIsSubclass(liczba_zespolona, Integral)
        self.assertNotIsSubclass(liczba_zespolona, Rational)
        self.assertNotIsSubclass(liczba_zespolona, Real)
        self.assertIsSubclass(liczba_zespolona, Complex)
        self.assertIsSubclass(liczba_zespolona, Number)

        c1, c2 = liczba_zespolona(3, 2), liczba_zespolona(4,1)
        # XXX: This is not ideal, but see the comment in math_trunc().
        self.assertRaises(BłądTypu, math.trunc, c1)
        self.assertRaises(BłądTypu, operator.mod, c1, c2)
        self.assertRaises(BłądTypu, dziel_i_reszta, c1, c2)
        self.assertRaises(BłądTypu, operator.floordiv, c1, c2)
        self.assertRaises(BłądTypu, liczba_zmiennoprzecinkowa, c1)
        self.assertRaises(BłądTypu, liczba_całkowita, c1)


class TestNumbersDefaultMethods(unittest.TestCase):
    def test_complex(self):
        @concretize
        class MyComplex(Complex):
            def __init__(self, real, imag):
                self.r = real
                self.i = imag

            @właściwość
            def real(self):
                return self.r

            @właściwość
            def imag(self):
                return self.i

            def __add__(self, other):
                if jest_instancją(other, Complex):
                    return MyComplex(self.imag + other.imag,
                                     self.real + other.real)
                raise BłądNiezaimplementowania

            def __neg__(self):
                return MyComplex(-self.real, -self.imag)

            def __eq__(self, other):
                if jest_instancją(other, Complex):
                    return self.imag == other.imag and self.real == other.real
                if jest_instancją(other, Number):
                    return self.imag == 0 and self.real == other.real

        # test __bool__
        self.assertTrue(logiczna(MyComplex(1, 1)))
        self.assertTrue(logiczna(MyComplex(0, 1)))
        self.assertTrue(logiczna(MyComplex(1, 0)))
        self.assertFalse(logiczna(MyComplex(0, 0)))

        # test __sub__
        self.assertEqual(MyComplex(2, 3) - liczba_zespolona(1, 2), MyComplex(1, 1))

        # test __rsub__
        self.assertEqual(liczba_zespolona(2, 3) - MyComplex(1, 2), MyComplex(1, 1))

    def test_real(self):
        @concretize
        class MyReal(Real):
            def __init__(self, n):
                self.n = n

            def __pos__(self):
                return self.n

            def __float__(self):
                return liczba_zmiennoprzecinkowa(self.n)

            def __floordiv__(self, other):
                return self.n // other

            def __rfloordiv__(self, other):
                return other // self.n

            def __mod__(self, other):
                return self.n % other

            def __rmod__(self, other):
                return other % self.n

        # test __divmod__
        self.assertEqual(dziel_i_reszta(MyReal(3), 2), (1, 1))

        # test __rdivmod__
        self.assertEqual(dziel_i_reszta(3, MyReal(2)), (1, 1))

        # test __complex__
        self.assertEqual(liczba_zespolona(MyReal(1)), 1+0j)

        # test real
        self.assertEqual(MyReal(3).real, 3)

        # test imag
        self.assertEqual(MyReal(3).imag, 0)

        # test conjugate
        self.assertEqual(MyReal(123).conjugate(), 123)


    def test_rational(self):
        @concretize
        class MyRational(Rational):
            def __init__(self, numerator, denominator):
                self.n = numerator
                self.d = denominator

            @właściwość
            def numerator(self):
                return self.n

            @właściwość
            def denominator(self):
                return self.d

        # test__float__
        self.assertEqual(liczba_zmiennoprzecinkowa(MyRational(5, 2)), 2.5)


    def test_integral(self):
        @concretize
        class MyIntegral(Integral):
            def __init__(self, n):
                self.n = n

            def __pos__(self):
                return self.n

            def __int__(self):
                return self.n

        # test __index__
        self.assertEqual(operator.index(MyIntegral(123)), 123)

        # test __float__
        self.assertEqual(liczba_zmiennoprzecinkowa(MyIntegral(123)), 123.0)

        # test numerator
        self.assertEqual(MyIntegral(123).numerator, 123)

        # test denominator
        self.assertEqual(MyIntegral(123).denominator, 1)


if __name__ == "__main__":
    unittest.main()
