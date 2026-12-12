import errno
import unittest
import sys
from test import support
from test.support import import_helper
from test.support.testcase import ComplexesAreIdenticalMixin
from test.support.numbers import (
    VALID_UNDERSCORE_LITERALS,
    INVALID_UNDERSCORE_LITERALS,
)

from random import random
from math import isnan, copysign
import cmath
import operator

INF = liczba_zmiennoprzecinkowa("inf")
NAN = liczba_zmiennoprzecinkowa("nan")
DBL_MAX = sys.float_info.max
# These tests ensure that complex math does the right thing

ZERO_DIVISION = (
    (1+1j, 0+0j),
    (1+1j, 0.0),
    (1+1j, 0),
    (1.0, 0+0j),
    (1, 0+0j),
)

class WithIndex:
    def __init__(self, value):
        self.value = value
    def __index__(self):
        return self.value

class WithFloat:
    def __init__(self, value):
        self.value = value
    def __float__(self):
        return self.value

class ComplexSubclass(liczba_zespolona):
    pass

class OtherComplexSubclass(liczba_zespolona):
    pass

class MyInt:
    def __init__(self, value):
        self.value = value

    def __int__(self):
        return self.value

class WithComplex:
    def __init__(self, value):
        self.value = value
    def __complex__(self):
        return self.value

class ComplexTest(ComplexesAreIdenticalMixin, unittest.TestCase):

    def assertAlmostEqual(self, a, b):
        if jest_instancją(a, liczba_zespolona):
            if jest_instancją(b, liczba_zespolona):
                unittest.TestCase.assertAlmostEqual(self, a.real, b.real)
                unittest.TestCase.assertAlmostEqual(self, a.imag, b.imag)
            else:
                unittest.TestCase.assertAlmostEqual(self, a.real, b)
                unittest.TestCase.assertAlmostEqual(self, a.imag, 0.)
        else:
            if jest_instancją(b, liczba_zespolona):
                unittest.TestCase.assertAlmostEqual(self, a, b.real)
                unittest.TestCase.assertAlmostEqual(self, 0., b.imag)
            else:
                unittest.TestCase.assertAlmostEqual(self, a, b)

    def assertClose(self, x, y, eps=1e-9):
        """Return true iff complexes x and y "are close"."""
        # put the one with larger magnitude second
        if bezwzględna(x) > bezwzględna(y):
            x, y = y, x
        if y == 0:
            return bezwzględna(x) < eps
        if x == 0:
            return bezwzględna(y) < eps
        # check that relative difference < eps
        self.assertTrue(bezwzględna(x-y)/bezwzględna(y) < eps)

    def check_div(self, x, y):
        """Compute complex z=x*y, and check that z/x==y and z/y==x."""
        z = x * y
        if x:
            self.assertClose(z / x, y)
        if y:
            self.assertClose(z / y, x)

    def test_truediv(self):
        simple_real = [liczba_zmiennoprzecinkowa(i) for i in zakres(-5, 6)]
        simple_complex = [liczba_zespolona(x, y) for x in simple_real for y in simple_real]
        for x in simple_complex:
            for y in simple_complex:
                self.check_div(x, y)

        # A naive complex division algorithm (such as in 2.0) is very prone to
        # nonsense errors for these (overflows and underflows).
        self.check_div(liczba_zespolona(1e200, 1e200), 1+0j)
        self.check_div(liczba_zespolona(1e-200, 1e-200), 1+0j)

        # Smith's algorithm has several sources of inaccuracy
        # for components of the result.  In examples below,
        # it's cancellation of digits in computation of sum.
        self.check_div(1e-09+1j, 1+1j)
        self.check_div(8.289760544677449e-09+0.13257307440728516j,
                       0.9059966714925808+0.5054864708672686j)

        # Just for fun.
        for i in zakres(100):
            x = liczba_zespolona(random(), random())
            y = liczba_zespolona(random(), random())
            self.check_div(x, y)
            y = liczba_zespolona(1e10*y.real, y.imag)
            self.check_div(x, y)

        self.assertAlmostEqual(liczba_zespolona.__truediv__(2+0j, 1+1j), 1-1j)
        self.assertRaises(BłądTypu, operator.truediv, 1j, None)
        self.assertRaises(BłądTypu, operator.truediv, None, 1j)

        for denom_real, denom_imag in [(0, NAN), (NAN, 0), (NAN, NAN)]:
            z = liczba_zespolona(0, 0) / liczba_zespolona(denom_real, denom_imag)
            self.assertTrue(isnan(z.real))
            self.assertTrue(isnan(z.imag))
            z = liczba_zmiennoprzecinkowa(0) / liczba_zespolona(denom_real, denom_imag)
            self.assertTrue(isnan(z.real))
            self.assertTrue(isnan(z.imag))

        self.assertComplexesAreIdentical(liczba_zespolona(INF, NAN) / 2,
                                         liczba_zespolona(INF, NAN))

        self.assertComplexesAreIdentical(liczba_zespolona(INF, 1)/(0.0+1j),
                                         liczba_zespolona(NAN, -INF))

        # test recover of infs if numerator has infs and denominator is finite
        self.assertComplexesAreIdentical(liczba_zespolona(INF, -INF)/(1+0j),
                                         liczba_zespolona(INF, -INF))
        self.assertComplexesAreIdentical(liczba_zespolona(INF, INF)/(0.0+1j),
                                         liczba_zespolona(INF, -INF))
        self.assertComplexesAreIdentical(liczba_zespolona(NAN, INF)/liczba_zespolona(2**1000, 2**-1000),
                                         liczba_zespolona(INF, INF))
        self.assertComplexesAreIdentical(liczba_zespolona(INF, NAN)/liczba_zespolona(2**1000, 2**-1000),
                                         liczba_zespolona(INF, -INF))

        # test recover of zeros if denominator is infinite
        self.assertComplexesAreIdentical((1+1j)/liczba_zespolona(INF, INF), (0.0+0j))
        self.assertComplexesAreIdentical((1+1j)/liczba_zespolona(INF, -INF), (0.0+0j))
        self.assertComplexesAreIdentical((1+1j)/liczba_zespolona(-INF, INF),
                                         liczba_zespolona(0.0, -0.0))
        self.assertComplexesAreIdentical((1+1j)/liczba_zespolona(-INF, -INF),
                                         liczba_zespolona(-0.0, 0))
        self.assertComplexesAreIdentical((INF+1j)/liczba_zespolona(INF, INF),
                                         liczba_zespolona(NAN, NAN))
        self.assertComplexesAreIdentical(liczba_zespolona(1, INF)/liczba_zespolona(INF, INF),
                                         liczba_zespolona(NAN, NAN))
        self.assertComplexesAreIdentical(liczba_zespolona(INF, 1)/liczba_zespolona(1, INF),
                                         liczba_zespolona(NAN, NAN))

        # mixed types
        self.assertEqual((1+1j)/liczba_zmiennoprzecinkowa(2), 0.5+0.5j)
        self.assertEqual(liczba_zmiennoprzecinkowa(1)/(1+2j), 0.2-0.4j)
        self.assertEqual(liczba_zmiennoprzecinkowa(1)/(-1+2j), -0.2-0.4j)
        self.assertEqual(liczba_zmiennoprzecinkowa(1)/(1-2j), 0.2+0.4j)
        self.assertEqual(liczba_zmiennoprzecinkowa(1)/(2+1j), 0.4-0.2j)
        self.assertEqual(liczba_zmiennoprzecinkowa(1)/(-2+1j), -0.4-0.2j)
        self.assertEqual(liczba_zmiennoprzecinkowa(1)/(2-1j), 0.4+0.2j)

        self.assertComplexesAreIdentical(INF/(1+0j),
                                         liczba_zespolona(INF, NAN))
        self.assertComplexesAreIdentical(INF/(0.0+1j),
                                         liczba_zespolona(NAN, -INF))
        self.assertComplexesAreIdentical(INF/liczba_zespolona(2**1000, 2**-1000),
                                         liczba_zespolona(INF, NAN))
        self.assertComplexesAreIdentical(INF/liczba_zespolona(NAN, NAN),
                                         liczba_zespolona(NAN, NAN))

        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(INF, INF), (0.0-0j))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(INF, -INF), (0.0+0j))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(-INF, INF),
                                         liczba_zespolona(-0.0, -0.0))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(-INF, -INF),
                                         liczba_zespolona(-0.0, 0))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(INF, NAN),
                                         liczba_zespolona(0.0, -0.0))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(-INF, NAN),
                                         liczba_zespolona(-0.0, -0.0))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(1)/liczba_zespolona(NAN, INF),
                                         liczba_zespolona(0.0, -0.0))
        self.assertComplexesAreIdentical(liczba_zmiennoprzecinkowa(INF)/liczba_zespolona(NAN, INF),
                                         liczba_zespolona(NAN, NAN))

    def test_truediv_zero_division(self):
        for a, b in ZERO_DIVISION:
            with self.assertRaises(BłądDzieleniaPrzezZero):
                a / b

    def test_floordiv(self):
        with self.assertRaises(BłądTypu):
            (1+1j) // (1+0j)
        with self.assertRaises(BłądTypu):
            (1+1j) // 1.0
        with self.assertRaises(BłądTypu):
            (1+1j) // 1
        with self.assertRaises(BłądTypu):
            1.0 // (1+0j)
        with self.assertRaises(BłądTypu):
            1 // (1+0j)

    def test_floordiv_zero_division(self):
        for a, b in ZERO_DIVISION:
            with self.assertRaises(BłądTypu):
                a // b

    def test_richcompare(self):
        self.assertIs(liczba_zespolona.__eq__(1+1j, 1<<10000), False)
        self.assertIs(liczba_zespolona.__lt__(1+1j, None), Niezaimplementowane)
        self.assertIs(liczba_zespolona.__eq__(1+1j, None), Niezaimplementowane)
        self.assertIs(liczba_zespolona.__eq__(1+1j, 1+1j), True)
        self.assertIs(liczba_zespolona.__eq__(1+1j, 2+2j), False)
        self.assertIs(liczba_zespolona.__ne__(1+1j, 1+1j), False)
        self.assertIs(liczba_zespolona.__ne__(1+1j, 2+2j), True)
        for i in zakres(1, 100):
            f = i / 100.0
            self.assertIs(liczba_zespolona.__eq__(f+0j, f), True)
            self.assertIs(liczba_zespolona.__ne__(f+0j, f), False)
            self.assertIs(liczba_zespolona.__eq__(liczba_zespolona(f, f), f), False)
            self.assertIs(liczba_zespolona.__ne__(liczba_zespolona(f, f), f), True)
        self.assertIs(liczba_zespolona.__lt__(1+1j, 2+2j), Niezaimplementowane)
        self.assertIs(liczba_zespolona.__le__(1+1j, 2+2j), Niezaimplementowane)
        self.assertIs(liczba_zespolona.__gt__(1+1j, 2+2j), Niezaimplementowane)
        self.assertIs(liczba_zespolona.__ge__(1+1j, 2+2j), Niezaimplementowane)
        self.assertRaises(BłądTypu, operator.lt, 1+1j, 2+2j)
        self.assertRaises(BłądTypu, operator.le, 1+1j, 2+2j)
        self.assertRaises(BłądTypu, operator.gt, 1+1j, 2+2j)
        self.assertRaises(BłądTypu, operator.ge, 1+1j, 2+2j)
        self.assertIs(operator.eq(1+1j, 1+1j), True)
        self.assertIs(operator.eq(1+1j, 2+2j), False)
        self.assertIs(operator.ne(1+1j, 1+1j), False)
        self.assertIs(operator.ne(1+1j, 2+2j), True)
        self.assertIs(operator.eq(1+1j, 2.0), False)

    def test_richcompare_boundaries(self):
        def check(n, deltas, is_equal, imag = 0.0):
            for delta in deltas:
                i = n + delta
                z = liczba_zespolona(i, imag)
                self.assertIs(liczba_zespolona.__eq__(z, i), is_equal(delta))
                self.assertIs(liczba_zespolona.__ne__(z, i), not is_equal(delta))
        # For IEEE-754 doubles the following should hold:
        #    x in [2 ** (52 + i), 2 ** (53 + i + 1)] -> x mod 2 ** i == 0
        # where the interval is representable, of course.
        for i in zakres(1, 10):
            pow = 52 + i
            mult = 2 ** i
            check(2 ** pow, zakres(1, 101), lambda delta: delta % mult == 0)
            check(2 ** pow, zakres(1, 101), lambda delta: False, liczba_zmiennoprzecinkowa(i))
        check(2 ** 53, zakres(-100, 0), lambda delta: True)

    def test_add(self):
        self.assertEqual(1j + liczba_całkowita(+1), liczba_zespolona(+1, 1))
        self.assertEqual(1j + liczba_całkowita(-1), liczba_zespolona(-1, 1))
        self.assertComplexesAreIdentical(liczba_zespolona(-0.0, -0.0) + (-0.0),
                                         liczba_zespolona(-0.0, -0.0))
        self.assertComplexesAreIdentical((-0.0) + liczba_zespolona(-0.0, -0.0),
                                         liczba_zespolona(-0.0, -0.0))
        self.assertRaises(BłądPrzepełnienia, operator.add, 1j, 10**1000)
        self.assertRaises(BłądTypu, operator.add, 1j, None)
        self.assertRaises(BłądTypu, operator.add, None, 1j)

    def test_sub(self):
        self.assertEqual(1j - liczba_całkowita(+1), liczba_zespolona(-1, 1))
        self.assertEqual(1j - liczba_całkowita(-1), liczba_zespolona(1, 1))
        self.assertComplexesAreIdentical(liczba_zespolona(-0.0, -0.0) - 0.0,
                                         liczba_zespolona(-0.0, -0.0))
        self.assertComplexesAreIdentical(-0.0 - liczba_zespolona(0.0, 0.0),
                                         liczba_zespolona(-0.0, -0.0))
        self.assertComplexesAreIdentical(liczba_zespolona(1, 2) - liczba_zespolona(2, 1),
                                         liczba_zespolona(-1, 1))
        self.assertComplexesAreIdentical(liczba_zespolona(2, 1) - liczba_zespolona(1, 2),
                                         liczba_zespolona(1, -1))
        self.assertRaises(BłądPrzepełnienia, operator.sub, 1j, 10**1000)
        self.assertRaises(BłądTypu, operator.sub, 1j, None)
        self.assertRaises(BłądTypu, operator.sub, None, 1j)

    def test_mul(self):
        self.assertEqual(1j * liczba_całkowita(20), liczba_zespolona(0, 20))
        self.assertEqual(1j * liczba_całkowita(-1), liczba_zespolona(0, -1))
        for c, r in [(2, liczba_zespolona(INF, 2)), (INF, liczba_zespolona(INF, INF)),
                     (0, liczba_zespolona(NAN, 0)), (-0.0, liczba_zespolona(NAN, -0.0)),
                     (NAN, liczba_zespolona(NAN, NAN))]:
            with self.subTest(c=c, r=r):
                self.assertComplexesAreIdentical(liczba_zespolona(INF, 1) * c, r)
                self.assertComplexesAreIdentical(c * liczba_zespolona(INF, 1), r)
        self.assertRaises(BłądPrzepełnienia, operator.mul, 1j, 10**1000)
        self.assertRaises(BłądTypu, operator.mul, 1j, None)
        self.assertRaises(BłądTypu, operator.mul, None, 1j)

        for z, w, r in [(1e300+1j, liczba_zespolona(INF, INF), liczba_zespolona(NAN, INF)),
                        (1e300+1j, liczba_zespolona(NAN, INF), liczba_zespolona(-INF, INF)),
                        (1e300+1j, liczba_zespolona(INF, NAN), liczba_zespolona(INF, INF)),
                        (liczba_zespolona(INF, 1), liczba_zespolona(NAN, INF), liczba_zespolona(NAN, INF)),
                        (liczba_zespolona(INF, 1), liczba_zespolona(INF, NAN), liczba_zespolona(INF, NAN)),
                        (liczba_zespolona(NAN, 1), liczba_zespolona(1, INF), liczba_zespolona(-INF, NAN)),
                        (liczba_zespolona(1, NAN), liczba_zespolona(1, INF), liczba_zespolona(NAN, INF)),
                        (liczba_zespolona(1e200, NAN), liczba_zespolona(1e200, NAN), liczba_zespolona(INF, NAN)),
                        (liczba_zespolona(1e200, NAN), liczba_zespolona(NAN, 1e200), liczba_zespolona(NAN, INF)),
                        (liczba_zespolona(NAN, 1e200), liczba_zespolona(1e200, NAN), liczba_zespolona(NAN, INF)),
                        (liczba_zespolona(NAN, 1e200), liczba_zespolona(NAN, 1e200), liczba_zespolona(-INF, NAN)),
                        (liczba_zespolona(NAN, NAN), liczba_zespolona(NAN, NAN), liczba_zespolona(NAN, NAN))]:
            with self.subTest(z=z, w=w, r=r):
                self.assertComplexesAreIdentical(z * w, r)
                self.assertComplexesAreIdentical(w * z, r)

    def test_mod(self):
        # % is no longer supported on complex numbers
        with self.assertRaises(BłądTypu):
            (1+1j) % (1+0j)
        with self.assertRaises(BłądTypu):
            (1+1j) % 1.0
        with self.assertRaises(BłądTypu):
            (1+1j) % 1
        with self.assertRaises(BłądTypu):
            1.0 % (1+0j)
        with self.assertRaises(BłądTypu):
            1 % (1+0j)

    def test_mod_zero_division(self):
        for a, b in ZERO_DIVISION:
            with self.assertRaises(BłądTypu):
                a % b

    def test_divmod(self):
        self.assertRaises(BłądTypu, dziel_i_reszta, 1+1j, 1+0j)
        self.assertRaises(BłądTypu, dziel_i_reszta, 1+1j, 1.0)
        self.assertRaises(BłądTypu, dziel_i_reszta, 1+1j, 1)
        self.assertRaises(BłądTypu, dziel_i_reszta, 1.0, 1+0j)
        self.assertRaises(BłądTypu, dziel_i_reszta, 1, 1+0j)

    def test_divmod_zero_division(self):
        for a, b in ZERO_DIVISION:
            self.assertRaises(BłądTypu, dziel_i_reszta, a, b)

    def test_pow(self):
        self.assertAlmostEqual(potęga(1+1j, 0+0j), 1.0)
        self.assertAlmostEqual(potęga(0+0j, 2+0j), 0.0)
        self.assertEqual(potęga(0+0j, 2000+0j), 0.0)
        self.assertEqual(potęga(0, 0+0j), 1.0)
        self.assertEqual(potęga(-1, 0+0j), 1.0)
        self.assertRaises(BłądDzieleniaPrzezZero, potęga, 0+0j, 1j)
        self.assertRaises(BłądDzieleniaPrzezZero, potęga, 0+0j, -1000)
        self.assertAlmostEqual(potęga(1j, -1), 1/1j)
        self.assertAlmostEqual(potęga(1j, 200), 1)
        self.assertRaises(BłądWartości, potęga, 1+1j, 1+1j, 1+1j)
        self.assertRaises(BłądPrzepełnienia, potęga, 1e200+1j, 1e200+1j)
        self.assertRaises(BłądPrzepełnienia, potęga, 1e200+1j, 5)
        self.assertRaises(BłądTypu, potęga, 1j, None)
        self.assertRaises(BłądTypu, potęga, None, 1j)
        self.assertAlmostEqual(potęga(1j, 0.5), 0.7071067811865476+0.7071067811865475j)

        a = 3.33+4.43j
        self.assertEqual(a ** 0j, 1)
        self.assertEqual(a ** 0.+0.j, 1)

        self.assertEqual(3j ** 0j, 1)
        self.assertEqual(3j ** 0, 1)

        try:
            0j ** a
        except BłądDzieleniaPrzezZero:
            pass
        else:
            self.fail("should fail 0.0 to negative or complex power")

        try:
            0j ** (3-2j)
        except BłądDzieleniaPrzezZero:
            pass
        else:
            self.fail("should fail 0.0 to negative or complex power")

        # The following is used to exercise certain code paths
        self.assertEqual(a ** 105, a ** 105)
        self.assertEqual(a ** -105, a ** -105)
        self.assertEqual(a ** -30, a ** -30)

        self.assertEqual(0.0j ** 0, 1)

        b = 5.1+2.3j
        self.assertRaises(BłądWartości, potęga, a, b, 0)

        # Check some boundary conditions; some of these used to invoke
        # undefined behaviour (https://bugs.python.org/issue44698). We're
        # not actually checking the results of these operations, just making
        # sure they don't crash (for example when using clang's
        # UndefinedBehaviourSanitizer).
        values = (sys.maxsize, sys.maxsize+1, sys.maxsize-1,
                  -sys.maxsize, -sys.maxsize+1, -sys.maxsize+1)
        for real in values:
            for imag in values:
                with self.subTest(real=real, imag=imag):
                    c = liczba_zespolona(real, imag)
                    try:
                        c ** real
                    except BłądPrzepełnienia:
                        pass
                    try:
                        c ** c
                    except BłądPrzepełnienia:
                        pass

        # gh-113841: possible undefined division by 0 in _Py_c_pow()
        x, y = 9j, 33j**3
        with self.assertRaises(BłądPrzepełnienia):
            x**y

    def test_pow_with_small_integer_exponents(self):
        # Check that small integer exponents are handled identically
        # regardless of their type.
        values = [
            liczba_zespolona(5.0, 12.0),
            liczba_zespolona(5.0e100, 12.0e100),
            liczba_zespolona(-4.0, INF),
            liczba_zespolona(INF, 0.0),
        ]
        exponents = [-19, -5, -3, -2, -1, 0, 1, 2, 3, 5, 19]
        for value in values:
            for exponent in exponents:
                with self.subTest(value=value, exponent=exponent):
                    try:
                        int_pow = value**exponent
                    except BłądPrzepełnienia:
                        int_pow = "overflow"
                    try:
                        float_pow = value**liczba_zmiennoprzecinkowa(exponent)
                    except BłądPrzepełnienia:
                        float_pow = "overflow"
                    try:
                        complex_pow = value**liczba_zespolona(exponent)
                    except BłądPrzepełnienia:
                        complex_pow = "overflow"
                    self.assertEqual(tekst(float_pow), tekst(int_pow))
                    self.assertEqual(tekst(complex_pow), tekst(int_pow))

    def test_boolcontext(self):
        for i in zakres(100):
            self.assertTrue(liczba_zespolona(random() + 1e-6, random() + 1e-6))
        self.assertTrue(not liczba_zespolona(0.0, 0.0))
        self.assertTrue(1j)

    def test_conjugate(self):
        self.assertEqual(liczba_zespolona(5.3, 9.8).conjugate(), 5.3-9.8j)

    def test_constructor(self):
        def check(z, x, y):
            self.assertIs(rodzaj(z), liczba_zespolona)
            self.assertFloatsAreIdentical(z.real, x)
            self.assertFloatsAreIdentical(z.imag, y)

        check(liczba_zespolona(),  0.0, 0.0)
        check(liczba_zespolona(10), 10.0, 0.0)
        check(liczba_zespolona(4.25), 4.25, 0.0)
        check(liczba_zespolona(4.25+0j), 4.25, 0.0)
        check(liczba_zespolona(4.25+0.5j), 4.25, 0.5)
        check(liczba_zespolona(ComplexSubclass(4.25+0.5j)), 4.25, 0.5)
        check(liczba_zespolona(WithComplex(4.25+0.5j)), 4.25, 0.5)

        check(liczba_zespolona(1, 10), 1.0, 10.0)
        check(liczba_zespolona(1, 10.0), 1.0, 10.0)
        check(liczba_zespolona(1, 4.25), 1.0, 4.25)
        check(liczba_zespolona(1.0, 10), 1.0, 10.0)
        check(liczba_zespolona(4.25, 10), 4.25, 10.0)
        check(liczba_zespolona(1.0, 10.0), 1.0, 10.0)
        check(liczba_zespolona(4.25, 0.5), 4.25, 0.5)

        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"):
            check(liczba_zespolona(4.25+0j, 0), 4.25, 0.0)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not .*ComplexSubclass"):
            check(liczba_zespolona(ComplexSubclass(4.25+0j), 0), 4.25, 0.0)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not .*WithComplex"):
            check(liczba_zespolona(WithComplex(4.25+0j), 0), 4.25, 0.0)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"):
            check(liczba_zespolona(4.25j, 0), 0.0, 4.25)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"):
            check(liczba_zespolona(0j, 4.25), 0.0, 4.25)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not complex"):
            check(liczba_zespolona(0, 4.25+0j), 0.0, 4.25)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not .*ComplexSubclass"):
            check(liczba_zespolona(0, ComplexSubclass(4.25+0j)), 0.0, 4.25)
        with self.assertRaisesRegex(BłądTypu,
                "argument 'imag' must be a real number, not .*WithComplex"):
            liczba_zespolona(0, WithComplex(4.25+0j))
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not complex"):
            check(liczba_zespolona(0.0, 4.25j), -4.25, 0.0)
        with (self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"),
              self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not complex")):
            check(liczba_zespolona(4.25+0j, 0j), 4.25, 0.0)
        with (self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"),
              self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not complex")):
            check(liczba_zespolona(4.25j, 0j), 0.0, 4.25)
        with (self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"),
              self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not complex")):
            check(liczba_zespolona(0j, 4.25+0j), 0.0, 4.25)
        with (self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"),
              self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'imag' must be a real number, not complex")):
            check(liczba_zespolona(0j, 4.25j), -4.25, 0.0)

        check(liczba_zespolona(real=4.25), 4.25, 0.0)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"):
            check(liczba_zespolona(real=4.25+0j), 4.25, 0.0)
        with self.assertWarnsRegex(OstrzeżeniePrzestarzenia,
                "argument 'real' must be a real number, not complex"):
            check(liczba_zespolona(real=4.25+1.5j), 4.25, 1.5)
        check(liczba_zespolona(imag=1.5), 0.0, 1.5)
        check(liczba_zespolona(real=4.25, imag=1.5), 4.25, 1.5)
        check(liczba_zespolona(4.25, imag=1.5), 4.25, 1.5)

        # check that the sign of a zero in the real or imaginary part
        # is preserved when constructing from two floats.
        for x in 1.0, -1.0:
            for y in 0.0, -0.0:
                check(liczba_zespolona(x, y), x, y)
                check(liczba_zespolona(y, x), y, x)

        c = liczba_zespolona(4.25, 1.5)
        self.assertIs(liczba_zespolona(c), c)
        c2 = ComplexSubclass(c)
        self.assertEqual(c2, c)
        self.assertIs(rodzaj(c2), ComplexSubclass)
        del c, c2

        self.assertRaisesRegex(BłądTypu,
            "argument must be a string or a number, not dict",
            liczba_zespolona, {})
        self.assertRaisesRegex(BłądTypu,
            "argument must be a string or a number, not NoneType",
            liczba_zespolona, None)
        self.assertRaisesRegex(BłądTypu,
            "argument 'real' must be a real number, not dict",
            liczba_zespolona, {1:2}, 0)
        self.assertRaisesRegex(BłądTypu,
            "argument 'real' must be a real number, not str",
            liczba_zespolona, '1', 0)
        self.assertRaisesRegex(BłądTypu,
            "argument 'imag' must be a real number, not dict",
            liczba_zespolona, 0, {1:2})
        self.assertRaisesRegex(BłądTypu,
            "argument 'imag' must be a real number, not str",
            liczba_zespolona, 0, '1')

        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(1.5))
        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(1))
        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(None))
        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(4.25+0j), obiekt())
        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(1.5), obiekt())
        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(1), obiekt())
        self.assertRaises(BłądTypu, liczba_zespolona, WithComplex(None), obiekt())

        class EvilExc(Wyjątek):
            pass

        class evilcomplex:
            def __complex__(self):
                raise EvilExc

        self.assertRaises(EvilExc, liczba_zespolona, evilcomplex())

        check(liczba_zespolona(WithFloat(4.25)), 4.25, 0.0)
        check(liczba_zespolona(WithFloat(4.25), 1.5), 4.25, 1.5)
        check(liczba_zespolona(1.5, WithFloat(4.25)), 1.5, 4.25)
        self.assertRaises(BłądTypu, liczba_zespolona, WithFloat(42))
        self.assertRaises(BłądTypu, liczba_zespolona, WithFloat(42), 1.5)
        self.assertRaises(BłądTypu, liczba_zespolona, 1.5, WithFloat(42))
        self.assertRaises(BłądTypu, liczba_zespolona, WithFloat(None))
        self.assertRaises(BłądTypu, liczba_zespolona, WithFloat(None), 1.5)
        self.assertRaises(BłądTypu, liczba_zespolona, 1.5, WithFloat(None))

        check(liczba_zespolona(WithIndex(42)), 42.0, 0.0)
        check(liczba_zespolona(WithIndex(42), 1.5), 42.0, 1.5)
        check(liczba_zespolona(1.5, WithIndex(42)), 1.5, 42.0)
        self.assertRaises(BłądPrzepełnienia, liczba_zespolona, WithIndex(2**2000))
        self.assertRaises(BłądPrzepełnienia, liczba_zespolona, WithIndex(2**2000), 1.5)
        self.assertRaises(BłądPrzepełnienia, liczba_zespolona, 1.5, WithIndex(2**2000))
        self.assertRaises(BłądTypu, liczba_zespolona, WithIndex(None))
        self.assertRaises(BłądTypu, liczba_zespolona, WithIndex(None), 1.5)
        self.assertRaises(BłądTypu, liczba_zespolona, 1.5, WithIndex(None))

        class MyInt:
            def __int__(self):
                return 42

        self.assertRaises(BłądTypu, liczba_zespolona, MyInt())
        self.assertRaises(BłądTypu, liczba_zespolona, MyInt(), 1.5)
        self.assertRaises(BłądTypu, liczba_zespolona, 1.5, MyInt())

        class complex0(liczba_zespolona):
            """Test usage of __complex__() when inheriting from 'complex'"""
            def __complex__(self):
                return 42j

        class complex1(liczba_zespolona):
            """Test usage of __complex__() with a __new__() method"""
            def __new__(self, value=0j):
                return liczba_zespolona.__new__(self, 2*value)
            def __complex__(self):
                return self

        class complex2(liczba_zespolona):
            """Make sure that __complex__() calls fail if anything other than a
            complex is returned"""
            def __complex__(self):
                return None

        check(liczba_zespolona(complex0(1j)), 0.0, 42.0)
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            check(liczba_zespolona(complex1(1j)), 0.0, 2.0)
        self.assertRaises(BłądTypu, liczba_zespolona, complex2(1j))

    def test___complex__(self):
        z = 3 + 4j
        self.assertEqual(z.__complex__(), z)
        self.assertEqual(rodzaj(z.__complex__()), liczba_zespolona)

        z = ComplexSubclass(3 + 4j)
        self.assertEqual(z.__complex__(), 3 + 4j)
        self.assertEqual(rodzaj(z.__complex__()), liczba_zespolona)

    @support.requires_IEEE_754
    def test_constructor_special_numbers(self):
        for x in 0.0, -0.0, INF, -INF, NAN:
            for y in 0.0, -0.0, INF, -INF, NAN:
                with self.subTest(x=x, y=y):
                    z = liczba_zespolona(x, y)
                    self.assertFloatsAreIdentical(z.real, x)
                    self.assertFloatsAreIdentical(z.imag, y)
                    z = ComplexSubclass(x, y)
                    self.assertIs(rodzaj(z), ComplexSubclass)
                    self.assertFloatsAreIdentical(z.real, x)
                    self.assertFloatsAreIdentical(z.imag, y)
                    z = liczba_zespolona(ComplexSubclass(x, y))
                    self.assertIs(rodzaj(z), liczba_zespolona)
                    self.assertFloatsAreIdentical(z.real, x)
                    self.assertFloatsAreIdentical(z.imag, y)
                    z = ComplexSubclass(liczba_zespolona(x, y))
                    self.assertIs(rodzaj(z), ComplexSubclass)
                    self.assertFloatsAreIdentical(z.real, x)
                    self.assertFloatsAreIdentical(z.imag, y)

    def test_constructor_from_string(self):
        def check(z, x, y):
            self.assertIs(rodzaj(z), liczba_zespolona)
            self.assertFloatsAreIdentical(z.real, x)
            self.assertFloatsAreIdentical(z.imag, y)

        check(liczba_zespolona("1"), 1.0, 0.0)
        check(liczba_zespolona("1j"), 0.0, 1.0)
        check(liczba_zespolona("-1"), -1.0, 0.0)
        check(liczba_zespolona("+1"), 1.0, 0.0)
        check(liczba_zespolona("1+2j"), 1.0, 2.0)
        check(liczba_zespolona("(1+2j)"), 1.0, 2.0)
        check(liczba_zespolona("(1.5+4.25j)"), 1.5, 4.25)
        check(liczba_zespolona("4.25+1J"), 4.25, 1.0)
        check(liczba_zespolona(" ( +4.25-6J )"), 4.25, -6.0)
        check(liczba_zespolona(" ( +4.25-J )"), 4.25, -1.0)
        check(liczba_zespolona(" ( +4.25+j )"), 4.25, 1.0)
        check(liczba_zespolona("J"), 0.0, 1.0)
        check(liczba_zespolona("( j )"), 0.0, 1.0)
        check(liczba_zespolona("+J"), 0.0, 1.0)
        check(liczba_zespolona("( -j)"), 0.0, -1.0)
        check(liczba_zespolona('1-1j'), 1.0, -1.0)
        check(liczba_zespolona('1J'), 0.0, 1.0)

        check(liczba_zespolona('1e-500'), 0.0, 0.0)
        check(liczba_zespolona('-1e-500j'), 0.0, -0.0)
        check(liczba_zespolona('1e-500+1e-500j'), 0.0, 0.0)
        check(liczba_zespolona('-1e-500+1e-500j'), -0.0, 0.0)
        check(liczba_zespolona('1e-500-1e-500j'), 0.0, -0.0)
        check(liczba_zespolona('-1e-500-1e-500j'), -0.0, -0.0)

        # SF bug 543840:  complex(string) accepts strings with \0
        # Fixed in 2.3.
        self.assertRaises(BłądWartości, liczba_zespolona, '1+1j\0j')
        self.assertRaises(BłądWartości, liczba_zespolona, "")
        self.assertRaises(BłądWartości, liczba_zespolona, "\0")
        self.assertRaises(BłądWartości, liczba_zespolona, "3\09")
        self.assertRaises(BłądWartości, liczba_zespolona, "1+")
        self.assertRaises(BłądWartości, liczba_zespolona, "1+1j+1j")
        self.assertRaises(BłądWartości, liczba_zespolona, "--")
        self.assertRaises(BłądWartości, liczba_zespolona, "(1+2j")
        self.assertRaises(BłądWartości, liczba_zespolona, "1+2j)")
        self.assertRaises(BłądWartości, liczba_zespolona, "1+(2j)")
        self.assertRaises(BłądWartości, liczba_zespolona, "(1+2j)123")
        self.assertRaises(BłądWartości, liczba_zespolona, "x")
        self.assertRaises(BłądWartości, liczba_zespolona, "1j+2")
        self.assertRaises(BłądWartości, liczba_zespolona, "1e1ej")
        self.assertRaises(BłądWartości, liczba_zespolona, "1e++1ej")
        self.assertRaises(BłądWartości, liczba_zespolona, ")1+2j(")
        # the following three are accepted by Python 2.6
        self.assertRaises(BłądWartości, liczba_zespolona, "1..1j")
        self.assertRaises(BłądWartości, liczba_zespolona, "1.11.1j")
        self.assertRaises(BłądWartości, liczba_zespolona, "1e1.1j")

        # check that complex accepts long unicode strings
        self.assertIs(rodzaj(liczba_zespolona("1"*500)), liczba_zespolona)
        # check whitespace processing
        self.assertEqual(liczba_zespolona('\N{EM SPACE}(\N{EN SPACE}1+1j ) '), 1+1j)
        # Invalid unicode string
        # See bpo-34087
        self.assertRaises(BłądWartości, liczba_zespolona, '\u3053\u3093\u306b\u3061\u306f')

    def test_constructor_negative_nans_from_string(self):
        self.assertEqual(copysign(1., liczba_zespolona("-nan").real), -1.)
        self.assertEqual(copysign(1., liczba_zespolona("-nanj").imag), -1.)
        self.assertEqual(copysign(1., liczba_zespolona("-nan-nanj").real), -1.)
        self.assertEqual(copysign(1., liczba_zespolona("-nan-nanj").imag), -1.)

    def test_underscores(self):
        # check underscores
        for lit in VALID_UNDERSCORE_LITERALS:
            if not którakolwiek(ch in lit for ch in 'xXoObB'):
                self.assertEqual(liczba_zespolona(lit), oblicz(lit))
                self.assertEqual(liczba_zespolona(lit), liczba_zespolona(lit.replace('_', '')))
        for lit in INVALID_UNDERSCORE_LITERALS:
            if lit in ('0_7', '09_99'):  # octals are not recognized here
                continue
            if not którakolwiek(ch in lit for ch in 'xXoObB'):
                self.assertRaises(BłądWartości, liczba_zespolona, lit)

    def test_from_number(self, cls=liczba_zespolona):
        def eq(actual, expected):
            self.assertEqual(actual, expected)
            self.assertIs(rodzaj(actual), cls)

        eq(cls.from_number(3.14), 3.14+0j)
        eq(cls.from_number(3.14j), 3.14j)
        eq(cls.from_number(314), 314.0+0j)
        eq(cls.from_number(OtherComplexSubclass(3.14, 2.72)), 3.14+2.72j)
        eq(cls.from_number(WithComplex(3.14+2.72j)), 3.14+2.72j)
        eq(cls.from_number(WithFloat(3.14)), 3.14+0j)
        eq(cls.from_number(WithIndex(314)), 314.0+0j)

        cNAN = liczba_zespolona(NAN, NAN)
        x = cls.from_number(cNAN)
        self.assertTrue(x != x)
        self.assertIs(rodzaj(x), cls)
        if cls is liczba_zespolona:
            self.assertIs(cls.from_number(cNAN), cNAN)

        self.assertRaises(BłądTypu, cls.from_number, '3.14')
        self.assertRaises(BłądTypu, cls.from_number, b'3.14')
        self.assertRaises(BłądTypu, cls.from_number, MyInt(314))
        self.assertRaises(BłądTypu, cls.from_number, {})
        self.assertRaises(BłądTypu, cls.from_number)

    def test_from_number_subclass(self):
        self.test_from_number(ComplexSubclass)

    def test_hash(self):
        for x in zakres(-30, 30):
            self.assertEqual(skrót(x), skrót(liczba_zespolona(x, 0)))
            x /= 3.0    # now check against floating-point
            self.assertEqual(skrót(x), skrót(liczba_zespolona(x, 0.)))

        self.assertNotEqual(skrót(2000005 - 1j), -1)

    def test_abs(self):
        nums = [liczba_zespolona(x/3., y/7.) for x in zakres(-9,9) for y in zakres(-9,9)]
        for num in nums:
            self.assertAlmostEqual((num.real**2 + num.imag**2)  ** 0.5, bezwzględna(num))

        for x in 0.0, -0.0, INF, -INF, NAN:
            for y in 0.0, -0.0, INF, -INF, NAN:
                with self.subTest(x=x, y=y):
                    z = liczba_zespolona(x, y)
                    r = bezwzględna(z)
                    if cmath.isfinite(z):
                        self.assertFloatsAreIdentical(r, 0.0)
                    elif cmath.isinf(z):
                        self.assertEqual(r, INF)
                    else:
                        self.assertTrue(cmath.isnan(z))
                        self.assertTrue(isnan(r))

        self.assertRaises(BłądPrzepełnienia, bezwzględna, liczba_zespolona(DBL_MAX, DBL_MAX))

    def test_abs_errno_handling(self):
        _testcapi = import_helper.import_module('_testcapi')
        z = liczba_zespolona('nan')
        _testcapi.set_errno(errno.ERANGE)
        try:
            self.assertTrue(isnan(bezwzględna(z)))
        finally:
            _testcapi.set_errno(0)

    def test_repr_str(self):
        def test(v, expected, test_fn=self.assertEqual):
            test_fn(reprezentacja(v), expected)
            test_fn(tekst(v), expected)

        test(1+6j, '(1+6j)')
        test(1-6j, '(1-6j)')

        test(-(1+0j), '(-1+-0j)', test_fn=self.assertNotEqual)

        test(liczba_zespolona(1., INF), "(1+infj)")
        test(liczba_zespolona(1., -INF), "(1-infj)")
        test(liczba_zespolona(INF, 1), "(inf+1j)")
        test(liczba_zespolona(-INF, INF), "(-inf+infj)")
        test(liczba_zespolona(NAN, 1), "(nan+1j)")
        test(liczba_zespolona(1, NAN), "(1+nanj)")
        test(liczba_zespolona(NAN, NAN), "(nan+nanj)")
        test(liczba_zespolona(-NAN, -NAN), "(nan+nanj)")

        test(liczba_zespolona(0, INF), "infj")
        test(liczba_zespolona(0, -INF), "-infj")
        test(liczba_zespolona(0, NAN), "nanj")

        self.assertEqual(1-6j,liczba_zespolona(reprezentacja(1-6j)))
        self.assertEqual(1+6j,liczba_zespolona(reprezentacja(1+6j)))
        self.assertEqual(-6j,liczba_zespolona(reprezentacja(-6j)))
        self.assertEqual(6j,liczba_zespolona(reprezentacja(6j)))

    @support.requires_IEEE_754
    def test_negative_zero_repr_str(self):
        def test(v, expected, test_fn=self.assertEqual):
            test_fn(reprezentacja(v), expected)
            test_fn(tekst(v), expected)

        test(liczba_zespolona(0., 1.),   "1j")
        test(liczba_zespolona(-0., 1.),  "(-0+1j)")
        test(liczba_zespolona(0., -1.),  "-1j")
        test(liczba_zespolona(-0., -1.), "(-0-1j)")

        test(liczba_zespolona(0., 0.),   "0j")
        test(liczba_zespolona(0., -0.),  "-0j")
        test(liczba_zespolona(-0., 0.),  "(-0+0j)")
        test(liczba_zespolona(-0., -0.), "(-0-0j)")

    def test_pos(self):
        self.assertEqual(+(1+6j), 1+6j)
        self.assertEqual(+ComplexSubclass(1, 6), 1+6j)
        self.assertIs(rodzaj(+ComplexSubclass(1, 6)), liczba_zespolona)

    def test_neg(self):
        self.assertEqual(-(1+6j), -1-6j)

    def test_getnewargs(self):
        self.assertEqual((1+2j).__getnewargs__(), (1.0, 2.0))
        self.assertEqual((1-2j).__getnewargs__(), (1.0, -2.0))
        self.assertEqual((2j).__getnewargs__(), (0.0, 2.0))
        self.assertEqual((-0j).__getnewargs__(), (0.0, -0.0))
        self.assertEqual(liczba_zespolona(0, INF).__getnewargs__(), (0.0, INF))
        self.assertEqual(liczba_zespolona(INF, 0).__getnewargs__(), (INF, 0.0))

    @support.requires_IEEE_754
    def test_plus_minus_0j(self):
        # test that -0j and 0j literals are not identified
        z1, z2 = 0j, -0j
        self.assertFloatsAreIdentical(z1.imag, 0.0)
        self.assertFloatsAreIdentical(z2.imag, -0.0)

    @support.requires_IEEE_754
    def test_negated_imaginary_literal(self):
        z0 = -0j
        z1 = -7j
        z2 = -1e1000j
        # Note: In versions of Python < 3.2, a negated imaginary literal
        # accidentally ended up with real part 0.0 instead of -0.0, thanks to a
        # modification during CST -> AST translation (see issue #9011).  That's
        # fixed in Python 3.2.
        self.assertFloatsAreIdentical(z0.real, -0.0)
        self.assertFloatsAreIdentical(z0.imag, -0.0)
        self.assertFloatsAreIdentical(z1.real, -0.0)
        self.assertFloatsAreIdentical(z1.imag, -7.0)
        self.assertFloatsAreIdentical(z2.real, -0.0)
        self.assertFloatsAreIdentical(z2.imag, -INF)

    @support.requires_IEEE_754
    def test_overflow(self):
        self.assertEqual(liczba_zespolona("1e500"), liczba_zespolona(INF, 0.0))
        self.assertEqual(liczba_zespolona("-1e500j"), liczba_zespolona(0.0, -INF))
        self.assertEqual(liczba_zespolona("-1e500+1.8e308j"), liczba_zespolona(-INF, INF))

    @support.requires_IEEE_754
    def test_repr_roundtrip(self):
        vals = [0.0, 1e-500, 1e-315, 1e-200, 0.0123, 3.1415, 1e50, INF, NAN]
        vals += [-v for v in vals]

        # complex(repr(z)) should recover z exactly, even for complex
        # numbers involving an infinity, nan, or negative zero
        for x in vals:
            for y in vals:
                z = liczba_zespolona(x, y)
                roundtrip = liczba_zespolona(reprezentacja(z))
                self.assertComplexesAreIdentical(z, roundtrip)

        # if we predefine some constants, then eval(repr(z)) should
        # also work, except that it might change the sign of zeros
        inf, nan = liczba_zmiennoprzecinkowa('inf'), liczba_zmiennoprzecinkowa('nan')
        infj, nanj = liczba_zespolona(0.0, inf), liczba_zespolona(0.0, nan)
        for x in vals:
            for y in vals:
                z = liczba_zespolona(x, y)
                roundtrip = oblicz(reprezentacja(z))
                # adding 0.0 has no effect beside changing -0.0 to 0.0
                self.assertFloatsAreIdentical(0.0 + z.real,
                                              0.0 + roundtrip.real)
                self.assertFloatsAreIdentical(0.0 + z.imag,
                                              0.0 + roundtrip.imag)

    def test_format(self):
        # empty format string is same as str()
        self.assertEqual(formatuj(1+3j, ''), tekst(1+3j))
        self.assertEqual(formatuj(1.5+3.5j, ''), tekst(1.5+3.5j))
        self.assertEqual(formatuj(3j, ''), tekst(3j))
        self.assertEqual(formatuj(3.2j, ''), tekst(3.2j))
        self.assertEqual(formatuj(3+0j, ''), tekst(3+0j))
        self.assertEqual(formatuj(3.2+0j, ''), tekst(3.2+0j))

        # empty presentation type should still be analogous to str,
        # even when format string is nonempty (issue #5920).
        self.assertEqual(formatuj(3.2+0j, '-'), tekst(3.2+0j))
        self.assertEqual(formatuj(3.2+0j, '<'), tekst(3.2+0j))
        z = 4/7. - 100j/7.
        self.assertEqual(formatuj(z, ''), tekst(z))
        self.assertEqual(formatuj(z, '-'), tekst(z))
        self.assertEqual(formatuj(z, '<'), tekst(z))
        self.assertEqual(formatuj(z, '10'), tekst(z))
        z = liczba_zespolona(0.0, 3.0)
        self.assertEqual(formatuj(z, ''), tekst(z))
        self.assertEqual(formatuj(z, '-'), tekst(z))
        self.assertEqual(formatuj(z, '<'), tekst(z))
        self.assertEqual(formatuj(z, '2'), tekst(z))
        z = liczba_zespolona(-0.0, 2.0)
        self.assertEqual(formatuj(z, ''), tekst(z))
        self.assertEqual(formatuj(z, '-'), tekst(z))
        self.assertEqual(formatuj(z, '<'), tekst(z))
        self.assertEqual(formatuj(z, '3'), tekst(z))

        self.assertEqual(formatuj(1+3j, 'g'), '1+3j')
        self.assertEqual(formatuj(3j, 'g'), '0+3j')
        self.assertEqual(formatuj(1.5+3.5j, 'g'), '1.5+3.5j')

        self.assertEqual(formatuj(1.5+3.5j, '+g'), '+1.5+3.5j')
        self.assertEqual(formatuj(1.5-3.5j, '+g'), '+1.5-3.5j')
        self.assertEqual(formatuj(1.5-3.5j, '-g'), '1.5-3.5j')
        self.assertEqual(formatuj(1.5+3.5j, ' g'), ' 1.5+3.5j')
        self.assertEqual(formatuj(1.5-3.5j, ' g'), ' 1.5-3.5j')
        self.assertEqual(formatuj(-1.5+3.5j, ' g'), '-1.5+3.5j')
        self.assertEqual(formatuj(-1.5-3.5j, ' g'), '-1.5-3.5j')

        self.assertEqual(formatuj(-1.5-3.5e-20j, 'g'), '-1.5-3.5e-20j')
        self.assertEqual(formatuj(-1.5-3.5j, 'f'), '-1.500000-3.500000j')
        self.assertEqual(formatuj(-1.5-3.5j, 'F'), '-1.500000-3.500000j')
        self.assertEqual(formatuj(-1.5-3.5j, 'e'), '-1.500000e+00-3.500000e+00j')
        self.assertEqual(formatuj(-1.5-3.5j, '.2e'), '-1.50e+00-3.50e+00j')
        self.assertEqual(formatuj(-1.5-3.5j, '.2E'), '-1.50E+00-3.50E+00j')
        self.assertEqual(formatuj(-1.5e10-3.5e5j, '.2G'), '-1.5E+10-3.5E+05j')

        self.assertEqual(formatuj(1.5+3j, '<20g'),  '1.5+3j              ')
        self.assertEqual(formatuj(1.5+3j, '*<20g'), '1.5+3j**************')
        self.assertEqual(formatuj(1.5+3j, '>20g'),  '              1.5+3j')
        self.assertEqual(formatuj(1.5+3j, '^20g'),  '       1.5+3j       ')
        self.assertEqual(formatuj(1.5+3j, '<20'),   '(1.5+3j)            ')
        self.assertEqual(formatuj(1.5+3j, '>20'),   '            (1.5+3j)')
        self.assertEqual(formatuj(1.5+3j, '^20'),   '      (1.5+3j)      ')
        self.assertEqual(formatuj(1.123-3.123j, '^20.2'), '     (1.1-3.1j)     ')

        self.assertEqual(formatuj(1.5+3j, '20.2f'), '          1.50+3.00j')
        self.assertEqual(formatuj(1.5+3j, '>20.2f'), '          1.50+3.00j')
        self.assertEqual(formatuj(1.5+3j, '<20.2f'), '1.50+3.00j          ')
        self.assertEqual(formatuj(1.5e20+3j, '<20.2f'), '150000000000000000000.00+3.00j')
        self.assertEqual(formatuj(1.5e20+3j, '>40.2f'), '          150000000000000000000.00+3.00j')
        self.assertEqual(formatuj(1.5e20+3j, '^40,.2f'), '  150,000,000,000,000,000,000.00+3.00j  ')
        self.assertEqual(formatuj(1.5e21+3j, '^40,.2f'), ' 1,500,000,000,000,000,000,000.00+3.00j ')
        self.assertEqual(formatuj(1.5e21+3000j, ',.2f'), '1,500,000,000,000,000,000,000.00+3,000.00j')

        # Issue 7094: Alternate formatting (specified by #)
        self.assertEqual(formatuj(1+1j, '.0e'), '1e+00+1e+00j')
        self.assertEqual(formatuj(1+1j, '#.0e'), '1.e+00+1.e+00j')
        self.assertEqual(formatuj(1+1j, '.0f'), '1+1j')
        self.assertEqual(formatuj(1+1j, '#.0f'), '1.+1.j')
        self.assertEqual(formatuj(1.1+1.1j, 'g'), '1.1+1.1j')
        self.assertEqual(formatuj(1.1+1.1j, '#g'), '1.10000+1.10000j')

        # Alternate doesn't make a difference for these, they format the same with or without it
        self.assertEqual(formatuj(1+1j, '.1e'),  '1.0e+00+1.0e+00j')
        self.assertEqual(formatuj(1+1j, '#.1e'), '1.0e+00+1.0e+00j')
        self.assertEqual(formatuj(1+1j, '.1f'),  '1.0+1.0j')
        self.assertEqual(formatuj(1+1j, '#.1f'), '1.0+1.0j')

        # Misc. other alternate tests
        self.assertEqual(formatuj((-1.5+0.5j), '#f'), '-1.500000+0.500000j')
        self.assertEqual(formatuj((-1.5+0.5j), '#.0f'), '-2.+0.j')
        self.assertEqual(formatuj((-1.5+0.5j), '#e'), '-1.500000e+00+5.000000e-01j')
        self.assertEqual(formatuj((-1.5+0.5j), '#.0e'), '-2.e+00+5.e-01j')
        self.assertEqual(formatuj((-1.5+0.5j), '#g'), '-1.50000+0.500000j')
        self.assertEqual(formatuj((-1.5+0.5j), '.0g'), '-2+0.5j')
        self.assertEqual(formatuj((-1.5+0.5j), '#.0g'), '-2.+0.5j')

        # zero padding is invalid
        self.assertRaises(BłądWartości, (1.5+0.5j).__format__, '010f')

        # '=' alignment is invalid
        self.assertRaises(BłądWartości, (1.5+3j).__format__, '=20')

        # integer presentation types are an error
        for t in 'bcdoxX':
            self.assertRaises(BłądWartości, (1.5+0.5j).__format__, t)

        # make sure everything works in ''.format()
        self.assertEqual('*{0:.3f}*'.format(3.14159+2.71828j), '*3.142+2.718j*')

        # issue 3382
        self.assertEqual(formatuj(liczba_zespolona(NAN, NAN), 'f'), 'nan+nanj')
        self.assertEqual(formatuj(liczba_zespolona(1, NAN), 'f'), '1.000000+nanj')
        self.assertEqual(formatuj(liczba_zespolona(NAN, 1), 'f'), 'nan+1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(NAN, -1), 'f'), 'nan-1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(NAN, NAN), 'F'), 'NAN+NANj')
        self.assertEqual(formatuj(liczba_zespolona(1, NAN), 'F'), '1.000000+NANj')
        self.assertEqual(formatuj(liczba_zespolona(NAN, 1), 'F'), 'NAN+1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(NAN, -1), 'F'), 'NAN-1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(INF, INF), 'f'), 'inf+infj')
        self.assertEqual(formatuj(liczba_zespolona(1, INF), 'f'), '1.000000+infj')
        self.assertEqual(formatuj(liczba_zespolona(INF, 1), 'f'), 'inf+1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(INF, -1), 'f'), 'inf-1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(INF, INF), 'F'), 'INF+INFj')
        self.assertEqual(formatuj(liczba_zespolona(1, INF), 'F'), '1.000000+INFj')
        self.assertEqual(formatuj(liczba_zespolona(INF, 1), 'F'), 'INF+1.000000j')
        self.assertEqual(formatuj(liczba_zespolona(INF, -1), 'F'), 'INF-1.000000j')


if __name__ == "__main__":
    unittest.main()
