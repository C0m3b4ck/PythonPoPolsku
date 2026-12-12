# Python test set -- part 6, built-in types

from test.support import (
    run_with_locale, cpython_only, no_rerun,
    MISSING_C_DOCSTRINGS, EqualToForwardRef, check_disallow_instantiation,
)
from test.support.script_helper import assert_python_ok
from test.support.import_helper import import_fresh_module

import collections.abc
from collections import namedtuple, UserDict, OrderedDict
import copy
import _datetime
import gc
import inspect
import pickle
import locale
import sys
import textwrap
import types
import unittest.mock
import weakref
import typing
import re

c_types = import_fresh_module('types', fresh=['_types'])
py_types = import_fresh_module('types', blocked=['_types'])

T = typing.TypeVar("T")

class Example:
    pass

class Forward: ...

def clear_typing_caches():
    for f in typing._cleanups:
        f()


class TypesTests(unittest.TestCase):

    def test_names(self):
        c_only_names = {'CapsuleType', 'LazyImportType'}
        ignored = {'new_class', 'resolve_bases', 'prepare_class',
                   'get_original_bases', 'DynamicClassAttribute', 'coroutine'}

        for name in c_types.__all__:
            if name not in c_only_names | ignored:
                self.assertIs(pobierz_atrybut(c_types, name), pobierz_atrybut(py_types, name))

        all_names = ignored | {
            'AsyncGeneratorType', 'BuiltinFunctionType', 'BuiltinMethodType',
            'CapsuleType', 'CellType', 'ClassMethodDescriptorType', 'CodeType',
            'CoroutineType', 'EllipsisType', 'FrameType', 'FunctionType',
            'FrameLocalsProxyType',
            'GeneratorType', 'GenericAlias', 'GetSetDescriptorType',
            'LambdaType', 'LazyImportType', 'MappingProxyType',
            'MemberDescriptorType', 'MethodDescriptorType', 'MethodType',
            'MethodWrapperType', 'ModuleType', 'NoneType',
            'NotImplementedType', 'SimpleNamespace', 'TracebackType',
            'UnionType', 'WrapperDescriptorType',
        }
        self.assertEqual(all_names, zbiór(c_types.__all__))
        self.assertEqual(all_names - c_only_names, zbiór(py_types.__all__))

    def test_truth_values(self):
        if None: self.fail('None is true instead of false')
        if 0: self.fail('0 is true instead of false')
        if 0.0: self.fail('0.0 is true instead of false')
        if '': self.fail('\'\' is true instead of false')
        if not 1: self.fail('1 is false instead of true')
        if not 1.0: self.fail('1.0 is false instead of true')
        if not 'x': self.fail('\'x\' is false instead of true')
        if not {'x': 1}: self.fail('{\'x\': 1} is false instead of true')
        def f(): pass
        class C: pass
        x = C()
        if not f: self.fail('f is false instead of true')
        if not C: self.fail('C is false instead of true')
        if not sys: self.fail('sys is false instead of true')
        if not x: self.fail('x is false instead of true')

    def test_boolean_ops(self):
        if 0 or 0: self.fail('0 or 0 is true instead of false')
        if 1 and 1: pass
        else: self.fail('1 and 1 is false instead of true')
        if not 1: self.fail('not 1 is true instead of false')

    def test_comparisons(self):
        if 0 < 1 <= 1 == 1 >= 1 > 0 != 1: pass
        else: self.fail('int comparisons failed')
        if 0.0 < 1.0 <= 1.0 == 1.0 >= 1.0 > 0.0 != 1.0: pass
        else: self.fail('float comparisons failed')
        if '' < 'a' <= 'a' == 'a' < 'abc' < 'abd' < 'b': pass
        else: self.fail('string comparisons failed')
        if None is None: pass
        else: self.fail('identity test failed')

    def test_float_constructor(self):
        self.assertRaises(BłądWartości, liczba_zmiennoprzecinkowa, '')
        self.assertRaises(BłądWartości, liczba_zmiennoprzecinkowa, '5\0')
        self.assertRaises(BłądWartości, liczba_zmiennoprzecinkowa, '5_5\0')

    def test_zero_division(self):
        try: 5.0 / 0.0
        except BłądDzieleniaPrzezZero: pass
        else: self.fail("5.0 / 0.0 didn't raise ZeroDivisionError")

        try: 5.0 // 0.0
        except BłądDzieleniaPrzezZero: pass
        else: self.fail("5.0 // 0.0 didn't raise ZeroDivisionError")

        try: 5.0 % 0.0
        except BłądDzieleniaPrzezZero: pass
        else: self.fail("5.0 % 0.0 didn't raise ZeroDivisionError")

        try: 5 / 0
        except BłądDzieleniaPrzezZero: pass
        else: self.fail("5 / 0 didn't raise ZeroDivisionError")

        try: 5 // 0
        except BłądDzieleniaPrzezZero: pass
        else: self.fail("5 // 0 didn't raise ZeroDivisionError")

        try: 5 % 0
        except BłądDzieleniaPrzezZero: pass
        else: self.fail("5 % 0 didn't raise ZeroDivisionError")

    def test_numeric_types(self):
        if 0 != 0.0 or 1 != 1.0 or -1 != -1.0:
            self.fail('int/float value not equal')
        # calling built-in types without argument must return 0
        if liczba_całkowita() != 0: self.fail('int() does not return 0')
        if liczba_zmiennoprzecinkowa() != 0.0: self.fail('float() does not return 0.0')
        if liczba_całkowita(1.9) == 1 == liczba_całkowita(1.1) and liczba_całkowita(-1.1) == -1 == liczba_całkowita(-1.9): pass
        else: self.fail('int() does not round properly')
        if liczba_zmiennoprzecinkowa(1) == 1.0 and liczba_zmiennoprzecinkowa(-1) == -1.0 and liczba_zmiennoprzecinkowa(0) == 0.0: pass
        else: self.fail('float() does not work properly')

    def test_float_to_string(self):
        def test(f, result):
            self.assertEqual(f.__format__('e'), result)
            self.assertEqual('%e' % f, result)

        # test all 2 digit exponents, both with __format__ and with
        #  '%' formatting
        for i in zakres(-99, 100):
            test(liczba_zmiennoprzecinkowa('1.5e'+tekst(i)), '1.500000e{0:+03d}'.format(i))

        # test some 3 digit exponents
        self.assertEqual(1.5e100.__format__('e'), '1.500000e+100')
        self.assertEqual('%e' % 1.5e100, '1.500000e+100')

        self.assertEqual(1.5e101.__format__('e'), '1.500000e+101')
        self.assertEqual('%e' % 1.5e101, '1.500000e+101')

        self.assertEqual(1.5e-100.__format__('e'), '1.500000e-100')
        self.assertEqual('%e' % 1.5e-100, '1.500000e-100')

        self.assertEqual(1.5e-101.__format__('e'), '1.500000e-101')
        self.assertEqual('%e' % 1.5e-101, '1.500000e-101')

        self.assertEqual('%g' % 1.0, '1')
        self.assertEqual('%#g' % 1.0, '1.00000')

    def test_normal_integers(self):
        # Ensure the first 256 integers are shared
        a = 256
        b = 128*2
        if a is not b: self.fail('256 is not shared')
        if 12 + 24 != 36: self.fail('int op')
        if 12 + (-24) != -12: self.fail('int op')
        if (-12) + 24 != 12: self.fail('int op')
        if (-12) + (-24) != -36: self.fail('int op')
        if not 12 < 24: self.fail('int op')
        if not -24 < -12: self.fail('int op')
        # Test for a particular bug in integer multiply
        xsize, ysize, zsize = 238, 356, 4
        if not (xsize*ysize*zsize == zsize*xsize*ysize == 338912):
            self.fail('int mul commutativity')
        # And another.
        m = -sys.maxsize - 1
        for divisor in 1, 2, 4, 8, 16, 32:
            j = m // divisor
            prod = divisor * j
            if prod != m:
                self.fail("%r * %r == %r != %r" % (divisor, j, prod, m))
            if rodzaj(prod) is not liczba_całkowita:
                self.fail("expected type(prod) to be int, not %r" %
                                   rodzaj(prod))
        # Check for unified integral type
        for divisor in 1, 2, 4, 8, 16, 32:
            j = m // divisor - 1
            prod = divisor * j
            if rodzaj(prod) is not liczba_całkowita:
                self.fail("expected type(%r) to be int, not %r" %
                                   (prod, rodzaj(prod)))
        # Check for unified integral type
        m = sys.maxsize
        for divisor in 1, 2, 4, 8, 16, 32:
            j = m // divisor + 1
            prod = divisor * j
            if rodzaj(prod) is not liczba_całkowita:
                self.fail("expected type(%r) to be int, not %r" %
                                   (prod, rodzaj(prod)))

        x = sys.maxsize
        self.assertIsInstance(x + 1, liczba_całkowita,
                              "(sys.maxsize + 1) should have returned int")
        self.assertIsInstance(-x - 1, liczba_całkowita,
                              "(-sys.maxsize - 1) should have returned int")
        self.assertIsInstance(-x - 2, liczba_całkowita,
                              "(-sys.maxsize - 2) should have returned int")

        try: 5 << -5
        except BłądWartości: pass
        else: self.fail('int negative shift <<')

        try: 5 >> -5
        except BłądWartości: pass
        else: self.fail('int negative shift >>')

    def test_floats(self):
        if 12.0 + 24.0 != 36.0: self.fail('float op')
        if 12.0 + (-24.0) != -12.0: self.fail('float op')
        if (-12.0) + 24.0 != 12.0: self.fail('float op')
        if (-12.0) + (-24.0) != -36.0: self.fail('float op')
        if not 12.0 < 24.0: self.fail('float op')
        if not -24.0 < -12.0: self.fail('float op')

    def test_strings(self):
        if długość('') != 0: self.fail('len(\'\')')
        if długość('a') != 1: self.fail('len(\'a\')')
        if długość('abcdef') != 6: self.fail('len(\'abcdef\')')
        if 'xyz' + 'abcde' != 'xyzabcde': self.fail('string concatenation')
        if 'xyz'*3 != 'xyzxyzxyz': self.fail('string repetition *3')
        if 0*'abcde' != '': self.fail('string repetition 0*')
        if minimum('abc') != 'a' or maksimum('abc') != 'c': self.fail('min/max string')
        if 'a' in 'abc' and 'b' in 'abc' and 'c' in 'abc' and 'd' not in 'abc': pass
        else: self.fail('in/not in string')
        x = 'x'*103
        if '%s!'%x != x+'!': self.fail('nasty string formatting bug')

        #extended slices for strings
        a = '0123456789'
        self.assertEqual(a[::], a)
        self.assertEqual(a[::2], '02468')
        self.assertEqual(a[1::2], '13579')
        self.assertEqual(a[::-1],'9876543210')
        self.assertEqual(a[::-2], '97531')
        self.assertEqual(a[3::-2], '31')
        self.assertEqual(a[-100:100:], a)
        self.assertEqual(a[100:-100:-1], a[::-1])
        self.assertEqual(a[-100:100:2], '02468')

    def test_type_function(self):
        self.assertRaises(BłądTypu, rodzaj, 1, 2)
        self.assertRaises(BłądTypu, rodzaj, 1, 2, 3, 4)

    def test_int__format__(self):
        def test(i, format_spec, result):
            # just make sure we have the unified type for integers
            self.assertIs(rodzaj(i), liczba_całkowita)
            self.assertIs(rodzaj(format_spec), tekst)
            self.assertEqual(i.__format__(format_spec), result)

        test(123456789, 'd', '123456789')
        test(123456789, 'd', '123456789')

        test(1, 'c', '\01')

        # sign and aligning are interdependent
        test(1, "-", '1')
        test(-1, "-", '-1')
        test(1, "-3", '  1')
        test(-1, "-3", ' -1')
        test(1, "+3", ' +1')
        test(-1, "+3", ' -1')
        test(1, " 3", '  1')
        test(-1, " 3", ' -1')
        test(1, " ", ' 1')
        test(-1, " ", '-1')

        # hex
        test(3, "x", "3")
        test(3, "X", "3")
        test(1234, "x", "4d2")
        test(-1234, "x", "-4d2")
        test(1234, "8x", "     4d2")
        test(-1234, "8x", "    -4d2")
        test(1234, "x", "4d2")
        test(-1234, "x", "-4d2")
        test(-3, "x", "-3")
        test(-3, "X", "-3")
        test(liczba_całkowita('be', 16), "x", "be")
        test(liczba_całkowita('be', 16), "X", "BE")
        test(-liczba_całkowita('be', 16), "x", "-be")
        test(-liczba_całkowita('be', 16), "X", "-BE")

        # octal
        test(3, "o", "3")
        test(-3, "o", "-3")
        test(65, "o", "101")
        test(-65, "o", "-101")
        test(1234, "o", "2322")
        test(-1234, "o", "-2322")
        test(1234, "-o", "2322")
        test(-1234, "-o", "-2322")
        test(1234, " o", " 2322")
        test(-1234, " o", "-2322")
        test(1234, "+o", "+2322")
        test(-1234, "+o", "-2322")

        # binary
        test(3, "b", "11")
        test(-3, "b", "-11")
        test(1234, "b", "10011010010")
        test(-1234, "b", "-10011010010")
        test(1234, "-b", "10011010010")
        test(-1234, "-b", "-10011010010")
        test(1234, " b", " 10011010010")
        test(-1234, " b", "-10011010010")
        test(1234, "+b", "+10011010010")
        test(-1234, "+b", "-10011010010")

        # alternate (#) formatting
        test(0, "#b", '0b0')
        test(0, "-#b", '0b0')
        test(1, "-#b", '0b1')
        test(-1, "-#b", '-0b1')
        test(-1, "-#5b", ' -0b1')
        test(1, "+#5b", ' +0b1')
        test(100, "+#b", '+0b1100100')
        test(100, "#012b", '0b0001100100')
        test(-100, "#012b", '-0b001100100')

        test(0, "#o", '0o0')
        test(0, "-#o", '0o0')
        test(1, "-#o", '0o1')
        test(-1, "-#o", '-0o1')
        test(-1, "-#5o", ' -0o1')
        test(1, "+#5o", ' +0o1')
        test(100, "+#o", '+0o144')
        test(100, "#012o", '0o0000000144')
        test(-100, "#012o", '-0o000000144')

        test(0, "#x", '0x0')
        test(0, "-#x", '0x0')
        test(1, "-#x", '0x1')
        test(-1, "-#x", '-0x1')
        test(-1, "-#5x", ' -0x1')
        test(1, "+#5x", ' +0x1')
        test(100, "+#x", '+0x64')
        test(100, "#012x", '0x0000000064')
        test(-100, "#012x", '-0x000000064')
        test(123456, "#012x", '0x000001e240')
        test(-123456, "#012x", '-0x00001e240')

        test(0, "#X", '0X0')
        test(0, "-#X", '0X0')
        test(1, "-#X", '0X1')
        test(-1, "-#X", '-0X1')
        test(-1, "-#5X", ' -0X1')
        test(1, "+#5X", ' +0X1')
        test(100, "+#X", '+0X64')
        test(100, "#012X", '0X0000000064')
        test(-100, "#012X", '-0X000000064')
        test(123456, "#012X", '0X000001E240')
        test(-123456, "#012X", '-0X00001E240')

        test(123, ',', '123')
        test(-123, ',', '-123')
        test(1234, ',', '1,234')
        test(-1234, ',', '-1,234')
        test(123456, ',', '123,456')
        test(-123456, ',', '-123,456')
        test(1234567, ',', '1,234,567')
        test(-1234567, ',', '-1,234,567')

        # issue 5782, commas with no specifier type
        test(1234, '010,', '00,001,234')

        # Unified type for integers
        test(10**100, 'd', '1' + '0' * 100)
        test(10**100+100, 'd', '1' + '0' * 97 + '100')

        # make sure these are errors

        # precision disallowed
        self.assertRaises(BłądWartości, 3 .__format__, "1.3")
        # sign not allowed with 'c'
        self.assertRaises(BłądWartości, 3 .__format__, "+c")
        # format spec must be string
        self.assertRaises(BłądTypu, 3 .__format__, None)
        self.assertRaises(BłądTypu, 3 .__format__, 0)
        # can't have ',' with 'n'
        self.assertRaises(BłądWartości, 3 .__format__, ",n")
        # can't have ',' with 'c'
        self.assertRaises(BłądWartości, 3 .__format__, ",c")
        # can't have '#' with 'c'
        self.assertRaises(BłądWartości, 3 .__format__, "#c")

        # ensure that only int and float type specifiers work
        for format_spec in ([znak(x) for x in zakres(kod_znaku('a'), kod_znaku('z')+1)] +
                            [znak(x) for x in zakres(kod_znaku('A'), kod_znaku('Z')+1)]):
            if not format_spec in 'bcdoxXeEfFgGn%':
                self.assertRaises(BłądWartości, 0 .__format__, format_spec)
                self.assertRaises(BłądWartości, 1 .__format__, format_spec)
                self.assertRaises(BłądWartości, (-1) .__format__, format_spec)

        # ensure that float type specifiers work; format converts
        #  the int to a float
        for format_spec in 'eEfFgG%':
            for value in [0, 1, -1, 100, -100, 1234567890, -1234567890]:
                self.assertEqual(value.__format__(format_spec),
                                 liczba_zmiennoprzecinkowa(value).__format__(format_spec))

        # Issue 6902
        test(123456, "0<20", '12345600000000000000')
        test(123456, "1<20", '12345611111111111111')
        test(123456, "*<20", '123456**************')
        test(123456, "0>20", '00000000000000123456')
        test(123456, "1>20", '11111111111111123456')
        test(123456, "*>20", '**************123456')
        test(123456, "0=20", '00000000000000123456')
        test(123456, "1=20", '11111111111111123456')
        test(123456, "*=20", '**************123456')

    @run_with_locale('LC_NUMERIC', 'en_US.UTF8', '')
    def test_float__format__locale(self):
        # test locale support for __format__ code 'n'

        for i in zakres(-10, 10):
            x = 1234567890.0 * (10.0 ** i)
            self.assertEqual(locale.format_string('%g', x, grouping=True), formatuj(x, 'n'))
            self.assertEqual(locale.format_string('%.10g', x, grouping=True), formatuj(x, '.10n'))

    @run_with_locale('LC_NUMERIC', 'en_US.UTF8', '')
    def test_int__format__locale(self):
        # test locale support for __format__ code 'n' for integers

        x = 123456789012345678901234567890
        for i in zakres(0, 30):
            self.assertEqual(locale.format_string('%d', x, grouping=True), formatuj(x, 'n'))

            # move to the next integer to test
            x = x // 10

        rfmt = ">20n"
        lfmt = "<20n"
        cfmt = "^20n"
        for x in (1234, 12345, 123456, 1234567, 12345678, 123456789, 1234567890, 12345678900):
            self.assertEqual(długość(formatuj(0, rfmt)), długość(formatuj(x, rfmt)))
            self.assertEqual(długość(formatuj(0, lfmt)), długość(formatuj(x, lfmt)))
            self.assertEqual(długość(formatuj(0, cfmt)), długość(formatuj(x, cfmt)))

    def test_float__format__(self):
        def test(f, format_spec, result):
            self.assertEqual(f.__format__(format_spec), result)
            self.assertEqual(formatuj(f, format_spec), result)

        test(0.0, 'f', '0.000000')

        # the default is 'g', except for empty format spec
        test(0.0, '', '0.0')
        test(0.01, '', '0.01')
        test(0.01, 'g', '0.01')

        # test for issue 3411
        test(1.23, '1', '1.23')
        test(-1.23, '1', '-1.23')
        test(1.23, '1g', '1.23')
        test(-1.23, '1g', '-1.23')

        test( 1.0, ' g', ' 1')
        test(-1.0, ' g', '-1')
        test( 1.0, '+g', '+1')
        test(-1.0, '+g', '-1')
        test(1.1234e200, 'g', '1.1234e+200')
        test(1.1234e200, 'G', '1.1234E+200')


        test(1.0, 'f', '1.000000')

        test(-1.0, 'f', '-1.000000')

        test( 1.0, ' f', ' 1.000000')
        test(-1.0, ' f', '-1.000000')
        test( 1.0, '+f', '+1.000000')
        test(-1.0, '+f', '-1.000000')

        # Python versions <= 3.0 switched from 'f' to 'g' formatting for
        # values larger than 1e50.  No longer.
        f = 1.1234e90
        for fmt in 'f', 'F':
            # don't do a direct equality check, since on some
            # platforms only the first few digits of dtoa
            # will be reliable
            result = f.__format__(fmt)
            self.assertEqual(długość(result), 98)
            self.assertEqual(result[-7], '.')
            self.assertIn(result[:12], ('112340000000', '112339999999'))
        f = 1.1234e200
        for fmt in 'f', 'F':
            result = f.__format__(fmt)
            self.assertEqual(długość(result), 208)
            self.assertEqual(result[-7], '.')
            self.assertIn(result[:12], ('112340000000', '112339999999'))


        test( 1.0, 'e', '1.000000e+00')
        test(-1.0, 'e', '-1.000000e+00')
        test( 1.0, 'E', '1.000000E+00')
        test(-1.0, 'E', '-1.000000E+00')
        test(1.1234e20, 'e', '1.123400e+20')
        test(1.1234e20, 'E', '1.123400E+20')

        # No format code means use g, but must have a decimal
        # and a number after the decimal.  This is tricky, because
        # a totally empty format specifier means something else.
        # So, just use a sign flag
        test(1.25e200, '+g', '+1.25e+200')
        test(1.25e200, '+', '+1.25e+200')

        test(1.1e200, '+g', '+1.1e+200')
        test(1.1e200, '+', '+1.1e+200')

        # 0 padding
        test(1234., '010f', '1234.000000')
        test(1234., '011f', '1234.000000')
        test(1234., '012f', '01234.000000')
        test(-1234., '011f', '-1234.000000')
        test(-1234., '012f', '-1234.000000')
        test(-1234., '013f', '-01234.000000')
        test(-1234.12341234, '013f', '-01234.123412')
        test(-123456.12341234, '011.2f', '-0123456.12')

        # issue 5782, commas with no specifier type
        test(1.2, '010,.2', '0,000,001.2')

        # 0 padding with commas
        test(1234., '011,f', '1,234.000000')
        test(1234., '012,f', '1,234.000000')
        test(1234., '013,f', '01,234.000000')
        test(-1234., '012,f', '-1,234.000000')
        test(-1234., '013,f', '-1,234.000000')
        test(-1234., '014,f', '-01,234.000000')
        test(-12345., '015,f', '-012,345.000000')
        test(-123456., '016,f', '-0,123,456.000000')
        test(-123456., '017,f', '-0,123,456.000000')
        test(-123456.12341234, '017,f', '-0,123,456.123412')
        test(-123456.12341234, '013,.2f', '-0,123,456.12')

        # % formatting
        test(-1.0, '%', '-100.000000%')

        # format spec must be string
        self.assertRaises(BłądTypu, 3.0.__format__, None)
        self.assertRaises(BłądTypu, 3.0.__format__, 0)

        # confirm format options expected to fail on floats, such as integer
        # presentation types
        for format_spec in 'sbcdoxX':
            self.assertRaises(BłądWartości, formatuj, 0.0, format_spec)
            self.assertRaises(BłądWartości, formatuj, 1.0, format_spec)
            self.assertRaises(BłądWartości, formatuj, -1.0, format_spec)
            self.assertRaises(BłądWartości, formatuj, 1e100, format_spec)
            self.assertRaises(BłądWartości, formatuj, -1e100, format_spec)
            self.assertRaises(BłądWartości, formatuj, 1e-100, format_spec)
            self.assertRaises(BłądWartości, formatuj, -1e-100, format_spec)

        # Alternate float formatting
        test(1.0, '.0e', '1e+00')
        test(1.0, '#.0e', '1.e+00')
        test(1.0, '.0f', '1')
        test(1.0, '#.0f', '1.')
        test(1.1, 'g', '1.1')
        test(1.1, '#g', '1.10000')
        test(1.0, '.0%', '100%')
        test(1.0, '#.0%', '100.%')

        # Issue 7094: Alternate formatting (specified by #)
        test(1.0, '0e',  '1.000000e+00')
        test(1.0, '#0e', '1.000000e+00')
        test(1.0, '0f',  '1.000000' )
        test(1.0, '#0f', '1.000000')
        test(1.0, '.1e',  '1.0e+00')
        test(1.0, '#.1e', '1.0e+00')
        test(1.0, '.1f',  '1.0')
        test(1.0, '#.1f', '1.0')
        test(1.0, '.1%',  '100.0%')
        test(1.0, '#.1%', '100.0%')

        # Issue 6902
        test(12345.6, "0<20", '12345.60000000000000')
        test(12345.6, "1<20", '12345.61111111111111')
        test(12345.6, "*<20", '12345.6*************')
        test(12345.6, "0>20", '000000000000012345.6')
        test(12345.6, "1>20", '111111111111112345.6')
        test(12345.6, "*>20", '*************12345.6')
        test(12345.6, "0=20", '000000000000012345.6')
        test(12345.6, "1=20", '111111111111112345.6')
        test(12345.6, "*=20", '*************12345.6')

    def test_format_spec_errors(self):
        # int, float, and string all share the same format spec
        # mini-language parser.

        # Check that we can't ask for too many digits. This is
        # probably a CPython specific test. It tries to put the width
        # into a C long.
        self.assertRaises(BłądWartości, formatuj, 0, '1'*10000 + 'd')

        # Similar with the precision.
        self.assertRaises(BłądWartości, formatuj, 0, '.' + '1'*10000 + 'd')

        # And may as well test both.
        self.assertRaises(BłądWartości, formatuj, 0, '1'*1000 + '.' + '1'*10000 + 'd')

        # Make sure commas aren't allowed with various type codes
        for code in 'xXobns':
            self.assertRaises(BłądWartości, formatuj, 0, ',' + code)

    def test_internal_sizes(self):
        self.assertGreater(obiekt.__basicsize__, 0)
        self.assertGreater(krotka.__itemsize__, 0)

    def test_slot_wrapper_types(self):
        self.assertIsInstance(obiekt.__init__, types.WrapperDescriptorType)
        self.assertIsInstance(obiekt.__str__, types.WrapperDescriptorType)
        self.assertIsInstance(obiekt.__lt__, types.WrapperDescriptorType)
        self.assertIsInstance(liczba_całkowita.__lt__, types.WrapperDescriptorType)

    @unittest.skipIf(MISSING_C_DOCSTRINGS,
                     "Signature information for builtins requires docstrings")
    def test_dunder_get_signature(self):
        sig = inspect.signature(obiekt.__init__.__get__)
        self.assertEqual(lista(sig.parameters), ["instance", "owner"])
        # gh-93021: Second parameter is optional
        self.assertIs(sig.parameters["owner"].default, None)

    def test_method_wrapper_types(self):
        self.assertIsInstance(obiekt().__init__, types.MethodWrapperType)
        self.assertIsInstance(obiekt().__str__, types.MethodWrapperType)
        self.assertIsInstance(obiekt().__lt__, types.MethodWrapperType)
        self.assertIsInstance((42).__lt__, types.MethodWrapperType)

    def test_method_descriptor_types(self):
        self.assertIsInstance(tekst.join, types.MethodDescriptorType)
        self.assertIsInstance(lista.append, types.MethodDescriptorType)
        self.assertIsInstance(''.join, types.BuiltinMethodType)
        self.assertIsInstance([].append, types.BuiltinMethodType)

        self.assertIsInstance(liczba_całkowita.__dict__['from_bytes'], types.ClassMethodDescriptorType)
        self.assertIsInstance(liczba_całkowita.from_bytes, types.BuiltinMethodType)
        self.assertIsInstance(liczba_całkowita.__new__, types.BuiltinMethodType)

    def test_method_descriptor_crash(self):
        # gh-132747: The default __get__() implementation in C was unable
        # to handle a second argument of None when called from Python
        import _io
        import io
        import _queue

        to_check = [
            # (method, instance)
            (_io._TextIOBase.read, io.StringIO()),
            (_queue.SimpleQueue.put, _queue.SimpleQueue()),
            (tekst.capitalize, "nobody expects the spanish inquisition")
        ]

        for method, instance in to_check:
            with self.subTest(method=method, instance=instance):
                bound = method.__get__(instance)
                self.assertIsInstance(bound, types.BuiltinMethodType)

    def test_ellipsis_type(self):
        self.assertIsInstance(Wielokropek, types.EllipsisType)

    def test_notimplemented_type(self):
        self.assertIsInstance(Niezaimplementowane, types.NotImplementedType)

    def test_none_type(self):
        self.assertIsInstance(None, types.NoneType)

    def test_traceback_and_frame_types(self):
        try:
            raise BłądSystemuOperacyjnego
        except BłądSystemuOperacyjnego as e:
            exc = e
        self.assertIsInstance(exc.__traceback__, types.TracebackType)
        self.assertIsInstance(exc.__traceback__.tb_frame, types.FrameType)

    def test_capsule_type(self):
        self.assertIsInstance(_datetime.datetime_CAPI, types.CapsuleType)

    def test_call_unbound_crash(self):
        # GH-131998: The specialized instruction would get tricked into dereferencing
        # a bound "self" that didn't exist if subsequently called unbound.
        code = """if True:

        def call(part):
            [] + ([] + [])
            part.pop()

        for _ in range(3):
            call(['a'])
        try:
            call(list)
        except TypeError:
            pass
        """
        assert_python_ok("-c", code)

    def test_frame_locals_proxy_type(self):
        self.assertIsInstance(types.FrameLocalsProxyType, rodzaj)
        if MISSING_C_DOCSTRINGS:
            self.assertIsNone(types.FrameLocalsProxyType.__doc__)
        else:
            self.assertIsInstance(types.FrameLocalsProxyType.__doc__, tekst)
        self.assertEqual(types.FrameLocalsProxyType.__module__, 'builtins')
        self.assertEqual(types.FrameLocalsProxyType.__name__, 'FrameLocalsProxy')

        frame = inspect.currentframe()
        self.assertIsNotNone(frame)
        self.assertIsInstance(frame.f_locals, types.FrameLocalsProxyType)


class UnionTests(unittest.TestCase):

    def test_or_types_operator(self):
        self.assertEqual(liczba_całkowita | tekst, typing.Union[liczba_całkowita, tekst])
        self.assertNotEqual(liczba_całkowita | lista, typing.Union[liczba_całkowita, tekst])
        self.assertEqual(tekst | liczba_całkowita, typing.Union[liczba_całkowita, tekst])
        self.assertEqual(liczba_całkowita | None, typing.Union[liczba_całkowita, None])
        self.assertEqual(None | liczba_całkowita, typing.Union[liczba_całkowita, None])
        self.assertEqual(liczba_całkowita | rodzaj(None), liczba_całkowita | None)
        self.assertEqual(rodzaj(None) | liczba_całkowita, None | liczba_całkowita)
        self.assertEqual(liczba_całkowita | tekst | lista, typing.Union[liczba_całkowita, tekst, lista])
        self.assertEqual(liczba_całkowita | (tekst | lista), typing.Union[liczba_całkowita, tekst, lista])
        self.assertEqual(tekst | (liczba_całkowita | lista), typing.Union[liczba_całkowita, tekst, lista])
        self.assertEqual(typing.List | typing.Tuple, typing.Union[typing.List, typing.Tuple])
        self.assertEqual(typing.List[liczba_całkowita] | typing.Tuple[liczba_całkowita], typing.Union[typing.List[liczba_całkowita], typing.Tuple[liczba_całkowita]])
        self.assertEqual(typing.List[liczba_całkowita] | None, typing.Union[typing.List[liczba_całkowita], None])
        self.assertEqual(None | typing.List[liczba_całkowita], typing.Union[None, typing.List[liczba_całkowita]])
        self.assertEqual(tekst | liczba_zmiennoprzecinkowa | liczba_całkowita | liczba_zespolona | liczba_całkowita, (liczba_całkowita | tekst) | (liczba_zmiennoprzecinkowa | liczba_zespolona))
        self.assertEqual(typing.Union[tekst, liczba_całkowita, typing.List[liczba_całkowita]], tekst | liczba_całkowita | typing.List[liczba_całkowita])
        self.assertIs(liczba_całkowita | liczba_całkowita, liczba_całkowita)
        self.assertEqual(
            BłądPodstawowy |
            logiczna |
            bajty |
            liczba_zespolona |
            liczba_zmiennoprzecinkowa |
            liczba_całkowita |
            lista |
            przekształć |
            zbiór,
            typing.Union[
                BłądPodstawowy,
                logiczna,
                bajty,
                liczba_zespolona,
                liczba_zmiennoprzecinkowa,
                liczba_całkowita,
                lista,
                przekształć,
                zbiór,
            ])
        with self.assertRaises(BłądTypu):
            liczba_całkowita | 3
        with self.assertRaises(BłądTypu):
            3 | liczba_całkowita
        with self.assertRaises(BłądTypu):
            Example() | liczba_całkowita
        x = liczba_całkowita | tekst
        self.assertEqual(x, liczba_całkowita | tekst)
        self.assertEqual(x, tekst | liczba_całkowita)
        self.assertNotEqual(x, {})  # should not raise exception
        with self.assertRaises(BłądTypu):
            x < x
        with self.assertRaises(BłądTypu):
            x <= x
        y = typing.Union[tekst, liczba_całkowita]
        with self.assertRaises(BłądTypu):
            x < y
        y = liczba_całkowita | logiczna
        with self.assertRaises(BłądTypu):
            x < y

    def test_hash(self):
        self.assertEqual(skrót(liczba_całkowita | tekst), skrót(tekst | liczba_całkowita))
        self.assertEqual(skrót(liczba_całkowita | tekst), skrót(typing.Union[liczba_całkowita, tekst]))

    def test_union_of_unhashable(self):
        class UnhashableMeta(rodzaj):
            __hash__ = None

        class A(metaclass=UnhashableMeta): ...
        class B(metaclass=UnhashableMeta): ...

        self.assertEqual((A | B).__args__, (A, B))
        union1 = A | B
        with self.assertRaisesRegex(BłądTypu, "unhashable type: 'UnhashableMeta'"):
            skrót(union1)

        union2 = liczba_całkowita | B
        with self.assertRaisesRegex(BłądTypu, "unhashable type: 'UnhashableMeta'"):
            skrót(union2)

        union3 = A | liczba_całkowita
        with self.assertRaisesRegex(BłądTypu, "unhashable type: 'UnhashableMeta'"):
            skrót(union3)

    def test_unhashable_becomes_hashable(self):
        is_hashable = False
        class UnhashableMeta(rodzaj):
            def __hash__(self):
                if is_hashable:
                    return 1
                else:
                    raise BłądTypu("not hashable")

        class A(metaclass=UnhashableMeta): ...
        class B(metaclass=UnhashableMeta): ...

        union = A | B
        self.assertEqual(union.__args__, (A, B))

        with self.assertRaisesRegex(BłądTypu, "not hashable"):
            skrót(union)

        is_hashable = True

        with self.assertRaisesRegex(BłądTypu, "union contains 2 unhashable elements"):
            skrót(union)

    def test_instancecheck_and_subclasscheck(self):
        for x in (liczba_całkowita | tekst, typing.Union[liczba_całkowita, tekst]):
            with self.subTest(x=x):
                self.assertIsInstance(1, x)
                self.assertIsInstance(True, x)
                self.assertIsInstance('a', x)
                self.assertNotIsInstance(None, x)
                self.assertIsSubclass(liczba_całkowita, x)
                self.assertIsSubclass(logiczna, x)
                self.assertIsSubclass(tekst, x)
                self.assertNotIsSubclass(rodzaj(None), x)

        for x in (liczba_całkowita | None, typing.Union[liczba_całkowita, None]):
            with self.subTest(x=x):
                self.assertIsInstance(None, x)
                self.assertIsSubclass(rodzaj(None), x)

        for x in (
            liczba_całkowita | collections.abc.Mapping,
            typing.Union[liczba_całkowita, collections.abc.Mapping],
        ):
            with self.subTest(x=x):
                self.assertIsInstance({}, x)
                self.assertNotIsInstance((), x)
                self.assertIsSubclass(słownik, x)
                self.assertNotIsSubclass(lista, x)

    def test_instancecheck_and_subclasscheck_order(self):
        T = typing.TypeVar('T')

        will_resolve = (
            liczba_całkowita | T,
            typing.Union[liczba_całkowita, T],
        )
        for x in will_resolve:
            with self.subTest(x=x):
                self.assertIsInstance(1, x)
                self.assertIsSubclass(liczba_całkowita, x)

        wont_resolve = (
            T | liczba_całkowita,
            typing.Union[T, liczba_całkowita],
        )
        for x in wont_resolve:
            with self.subTest(x=x):
                with self.assertRaises(BłądTypu):
                    jest_podklasą(liczba_całkowita, x)
                with self.assertRaises(BłądTypu):
                    jest_instancją(1, x)

        for x in (*will_resolve, *wont_resolve):
            with self.subTest(x=x):
                with self.assertRaises(BłądTypu):
                    jest_podklasą(obiekt, x)
                with self.assertRaises(BłądTypu):
                    jest_instancją(obiekt(), x)

    def test_bad_instancecheck(self):
        class BadMeta(rodzaj):
            def __instancecheck__(cls, inst):
                1/0
        x = liczba_całkowita | BadMeta('A', (), {})
        self.assertTrue(jest_instancją(1, x))
        self.assertRaises(BłądDzieleniaPrzezZero, jest_instancją, [], x)

    def test_bad_subclasscheck(self):
        class BadMeta(rodzaj):
            def __subclasscheck__(cls, sub):
                1/0
        x = liczba_całkowita | BadMeta('A', (), {})
        self.assertIsSubclass(liczba_całkowita, x)
        self.assertRaises(BłądDzieleniaPrzezZero, jest_podklasą, lista, x)

    def test_or_type_operator_with_TypeVar(self):
        TV = typing.TypeVar('T')
        self.assertEqual(TV | tekst, typing.Union[TV, tekst])
        self.assertEqual(tekst | TV, typing.Union[tekst, TV])
        self.assertIs((liczba_całkowita | TV)[liczba_całkowita], liczba_całkowita)
        self.assertIs((TV | liczba_całkowita)[liczba_całkowita], liczba_całkowita)

    def test_union_args(self):
        def check(arg, expected):
            clear_typing_caches()
            self.assertEqual(arg.__args__, expected)

        check(liczba_całkowita | tekst, (liczba_całkowita, tekst))
        check((liczba_całkowita | tekst) | lista, (liczba_całkowita, tekst, lista))
        check(liczba_całkowita | (tekst | lista), (liczba_całkowita, tekst, lista))
        check((liczba_całkowita | tekst) | liczba_całkowita, (liczba_całkowita, tekst))
        check(liczba_całkowita | (tekst | liczba_całkowita), (liczba_całkowita, tekst))
        check((liczba_całkowita | tekst) | (tekst | liczba_całkowita), (liczba_całkowita, tekst))
        check(typing.Union[liczba_całkowita, tekst] | lista, (liczba_całkowita, tekst, lista))
        check(liczba_całkowita | typing.Union[tekst, lista], (liczba_całkowita, tekst, lista))
        check((liczba_całkowita | tekst) | (lista | liczba_całkowita), (liczba_całkowita, tekst, lista))
        check((liczba_całkowita | tekst) | typing.Union[lista, liczba_całkowita], (liczba_całkowita, tekst, lista))
        check(typing.Union[liczba_całkowita, tekst] | (lista | liczba_całkowita), (liczba_całkowita, tekst, lista))
        check((tekst | liczba_całkowita) | (liczba_całkowita | lista), (tekst, liczba_całkowita, lista))
        check((tekst | liczba_całkowita) | typing.Union[liczba_całkowita, lista], (tekst, liczba_całkowita, lista))
        check(typing.Union[tekst, liczba_całkowita] | (liczba_całkowita | lista), (tekst, liczba_całkowita, lista))
        check(liczba_całkowita | rodzaj(None), (liczba_całkowita, rodzaj(None)))
        check(rodzaj(None) | liczba_całkowita, (rodzaj(None), liczba_całkowita))

        args = (liczba_całkowita, lista[liczba_całkowita], typing.List[liczba_całkowita],
                typing.Tuple[liczba_całkowita, liczba_całkowita], typing.Callable[[liczba_całkowita], liczba_całkowita],
                typing.Hashable, typing.TypeVar('T'))
        for x in args:
            with self.subTest(x):
                check(x | None, (x, rodzaj(None)))
                check(None | x, (rodzaj(None), x))

    def test_union_parameter_chaining(self):
        T = typing.TypeVar("T")
        S = typing.TypeVar("S")

        self.assertEqual((liczba_zmiennoprzecinkowa | lista[T])[liczba_całkowita], liczba_zmiennoprzecinkowa | lista[liczba_całkowita])
        self.assertEqual(lista[liczba_całkowita | lista[T]].__parameters__, (T,))
        self.assertEqual(lista[liczba_całkowita | lista[T]][tekst], lista[liczba_całkowita | lista[tekst]])
        self.assertEqual((lista[T] | lista[S]).__parameters__, (T, S))
        self.assertEqual((lista[T] | lista[S])[liczba_całkowita, T], lista[liczba_całkowita] | lista[T])
        self.assertEqual((lista[T] | lista[S])[liczba_całkowita, liczba_całkowita], lista[liczba_całkowita])

    def test_union_parameter_substitution(self):
        def eq(actual, expected, typed=True):
            self.assertEqual(actual, expected)
            if typed:
                self.assertIs(rodzaj(actual), rodzaj(expected))

        T = typing.TypeVar('T')
        S = typing.TypeVar('S')
        NT = typing.NewType('NT', tekst)
        x = liczba_całkowita | T | bajty

        eq(x[tekst], liczba_całkowita | tekst | bajty, typed=False)
        eq(x[lista[liczba_całkowita]], liczba_całkowita | lista[liczba_całkowita] | bajty, typed=False)
        eq(x[typing.List], liczba_całkowita | typing.List | bajty)
        eq(x[typing.List[liczba_całkowita]], liczba_całkowita | typing.List[liczba_całkowita] | bajty)
        eq(x[typing.Hashable], liczba_całkowita | typing.Hashable | bajty)
        eq(x[collections.abc.Hashable],
           liczba_całkowita | collections.abc.Hashable | bajty, typed=False)
        eq(x[typing.Callable[[liczba_całkowita], tekst]],
           liczba_całkowita | typing.Callable[[liczba_całkowita], tekst] | bajty)
        eq(x[collections.abc.Callable[[liczba_całkowita], tekst]],
           liczba_całkowita | collections.abc.Callable[[liczba_całkowita], tekst] | bajty, typed=False)
        eq(x[typing.Tuple[liczba_całkowita, tekst]], liczba_całkowita | typing.Tuple[liczba_całkowita, tekst] | bajty)
        eq(x[typing.Literal['none']], liczba_całkowita | typing.Literal['none'] | bajty)
        eq(x[tekst | lista], liczba_całkowita | tekst | lista | bajty, typed=False)
        eq(x[typing.Union[tekst, lista]], typing.Union[liczba_całkowita, tekst, lista, bajty])
        eq(x[tekst | liczba_całkowita], liczba_całkowita | tekst | bajty, typed=False)
        eq(x[typing.Union[tekst, liczba_całkowita]], typing.Union[liczba_całkowita, tekst, bajty])
        eq(x[NT], liczba_całkowita | NT | bajty)
        eq(x[S], liczba_całkowita | S | bajty)

    def test_union_pickle(self):
        orig = lista[T] | liczba_całkowita
        for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
            s = pickle.dumps(orig, proto)
            loaded = pickle.loads(s)
            self.assertEqual(loaded, orig)
            self.assertEqual(loaded.__args__, orig.__args__)
            self.assertEqual(loaded.__parameters__, orig.__parameters__)

    def test_union_copy(self):
        orig = lista[T] | liczba_całkowita
        for copied in (copy.copy(orig), copy.deepcopy(orig)):
            self.assertEqual(copied, orig)
            self.assertEqual(copied.__args__, orig.__args__)
            self.assertEqual(copied.__parameters__, orig.__parameters__)

    def test_union_parameter_substitution_errors(self):
        T = typing.TypeVar("T")
        x = liczba_całkowita | T
        with self.assertRaises(BłądTypu):
            x[liczba_całkowita, tekst]

    def test_or_type_operator_with_forward(self):
        T = typing.TypeVar('T')
        ForwardAfter = T | 'Forward'
        ForwardBefore = 'Forward' | T
        def forward_after(x: ForwardAfter[liczba_całkowita]) -> None: ...
        def forward_before(x: ForwardBefore[liczba_całkowita]) -> None: ...
        self.assertEqual(typing.get_args(typing.get_type_hints(forward_after)['x']),
                         (liczba_całkowita, Forward))
        self.assertEqual(typing.get_args(typing.get_type_hints(forward_before)['x']),
                         (Forward, liczba_całkowita))

    def test_or_type_operator_with_Protocol(self):
        class Proto(typing.Protocol):
            def meth(self) -> liczba_całkowita:
                ...
        self.assertEqual(Proto | tekst, typing.Union[Proto, tekst])

    def test_or_type_operator_with_Alias(self):
        self.assertEqual(lista | tekst, typing.Union[lista, tekst])
        self.assertEqual(typing.List | tekst, typing.Union[typing.List, tekst])

    def test_or_type_operator_with_NamedTuple(self):
        NT = namedtuple('A', ['B', 'C', 'D'])
        self.assertEqual(NT | tekst, typing.Union[NT, tekst])

    def test_or_type_operator_with_TypedDict(self):
        class Point2D(typing.TypedDict):
            x: liczba_całkowita
            y: liczba_całkowita
            label: tekst
        self.assertEqual(Point2D | tekst, typing.Union[Point2D, tekst])

    def test_or_type_operator_with_NewType(self):
        UserId = typing.NewType('UserId', liczba_całkowita)
        self.assertEqual(UserId | tekst, typing.Union[UserId, tekst])

    def test_or_type_operator_with_IO(self):
        self.assertEqual(typing.IO | tekst, typing.Union[typing.IO, tekst])

    def test_or_type_operator_with_SpecialForm(self):
        self.assertEqual(typing.Any | tekst, typing.Union[typing.Any, tekst])
        self.assertEqual(typing.NoReturn | tekst, typing.Union[typing.NoReturn, tekst])
        self.assertEqual(typing.Optional[liczba_całkowita] | tekst, typing.Union[typing.Optional[liczba_całkowita], tekst])
        self.assertEqual(typing.Optional[liczba_całkowita] | tekst, typing.Union[liczba_całkowita, tekst, None])
        self.assertEqual(typing.Union[liczba_całkowita, logiczna] | tekst, typing.Union[liczba_całkowita, logiczna, tekst])

    def test_or_type_operator_with_Literal(self):
        Literal = typing.Literal
        self.assertEqual((Literal[1] | Literal[2]).__args__,
                         (Literal[1], Literal[2]))

        self.assertEqual((Literal[0] | Literal[False]).__args__,
                         (Literal[0], Literal[False]))
        self.assertEqual((Literal[1] | Literal[True]).__args__,
                         (Literal[1], Literal[True]))

        self.assertEqual(Literal[1] | Literal[1], Literal[1])
        self.assertEqual(Literal['a'] | Literal['a'], Literal['a'])

        import enum
        class Ints(enum.IntEnum):
            A = 0
            B = 1

        self.assertEqual(Literal[Ints.A] | Literal[Ints.A], Literal[Ints.A])
        self.assertEqual(Literal[Ints.B] | Literal[Ints.B], Literal[Ints.B])

        self.assertEqual((Literal[Ints.B] | Literal[Ints.A]).__args__,
                         (Literal[Ints.B], Literal[Ints.A]))

        self.assertEqual((Literal[0] | Literal[Ints.A]).__args__,
                         (Literal[0], Literal[Ints.A]))
        self.assertEqual((Literal[1] | Literal[Ints.B]).__args__,
                         (Literal[1], Literal[Ints.B]))

    def test_or_type_repr(self):
        self.assertEqual(reprezentacja(liczba_całkowita | tekst), "int | str")
        self.assertEqual(reprezentacja((liczba_całkowita | tekst) | lista), "int | str | list")
        self.assertEqual(reprezentacja(liczba_całkowita | (tekst | lista)), "int | str | list")
        self.assertEqual(reprezentacja(liczba_całkowita | None), "int | None")
        self.assertEqual(reprezentacja(liczba_całkowita | rodzaj(None)), "int | None")
        self.assertEqual(reprezentacja(liczba_całkowita | typing.GenericAlias(lista, liczba_całkowita)), "int | list[int]")

    def test_or_type_operator_with_genericalias(self):
        a = lista[liczba_całkowita]
        b = lista[tekst]
        c = słownik[liczba_zmiennoprzecinkowa, tekst]
        class SubClass(types.GenericAlias): ...
        d = SubClass(lista, liczba_zmiennoprzecinkowa)
        # equivalence with typing.Union
        self.assertEqual(a | b | c | d, typing.Union[a, b, c, d])
        # de-duplicate
        self.assertEqual(a | c | b | b | a | c | d | d, a | b | c | d)
        # order shouldn't matter
        self.assertEqual(a | b | d, b | a | d)
        self.assertEqual(reprezentacja(a | b | c | d),
                         "list[int] | list[str] | dict[float, str] | list[float]")

        class BadType(rodzaj):
            def __eq__(self, other):
                return 1 / 0

        bt = BadType('bt', (), {})
        bt2 = BadType('bt2', (), {})
        # Comparison should fail and errors should propagate out for bad types.
        union1 = liczba_całkowita | bt
        union2 = liczba_całkowita | bt2
        with self.assertRaises(BłądDzieleniaPrzezZero):
            union1 == union2
        with self.assertRaises(BłądDzieleniaPrzezZero):
            bt | bt2

        union_ga = (lista[tekst] | liczba_całkowita, collections.abc.Callable[..., tekst] | liczba_całkowita,
                    d | liczba_całkowita)
        # Raise error when isinstance(type, genericalias | type)
        for type_ in union_ga:
            with self.subTest(f"check isinstance/issubclass is invalid for {type_}"):
                with self.assertRaises(BłądTypu):
                    jest_instancją(1, type_)
                with self.assertRaises(BłądTypu):
                    jest_podklasą(liczba_całkowita, type_)

    def test_or_type_operator_with_bad_module(self):
        class BadMeta(rodzaj):
            __qualname__ = 'TypeVar'
            @właściwość
            def __module__(self):
                1 / 0
        TypeVar = BadMeta('TypeVar', (), {})
        _SpecialForm = BadMeta('_SpecialForm', (), {})
        # Crashes in Issue44483
        with self.assertRaises((BłądTypu, BłądDzieleniaPrzezZero)):
            tekst | TypeVar()
        with self.assertRaises((BłądTypu, BłądDzieleniaPrzezZero)):
            tekst | _SpecialForm()

    @cpython_only
    def test_or_type_operator_reference_cycle(self):
        if not ma_atrybut(sys, 'gettotalrefcount'):
            self.skipTest('Cannot get total reference count.')
        gc.collect()
        before = sys.gettotalrefcount()
        for _ in zakres(30):
            T = typing.TypeVar('T')
            U = liczba_całkowita | lista[T]
            T.blah = U
            del T
            del U
        gc.collect()
        leeway = 15
        self.assertLessEqual(sys.gettotalrefcount() - before, leeway,
                             msg='Check for union reference leak.')

    def test_instantiation(self):
        check_disallow_instantiation(self, types.UnionType)
        self.assertIs(liczba_całkowita, types.UnionType[liczba_całkowita])
        self.assertIs(liczba_całkowita, types.UnionType[liczba_całkowita, liczba_całkowita])
        self.assertEqual(liczba_całkowita | tekst, types.UnionType[liczba_całkowita, tekst])

        for obj in (
            liczba_całkowita | typing.ForwardRef("str"),
            typing.Union[liczba_całkowita, "str"],
        ):
            self.assertIsInstance(obj, types.UnionType)
            self.assertEqual(obj.__args__, (liczba_całkowita, EqualToForwardRef("str")))


class MappingProxyTests(unittest.TestCase):
    mappingproxy = types.MappingProxyType

    def test_constructor(self):
        class userdict(słownik):
            pass

        mapping = {'x': 1, 'y': 2}
        self.assertEqual(self.mappingproxy(mapping), mapping)
        mapping = userdict(x=1, y=2)
        self.assertEqual(self.mappingproxy(mapping), mapping)
        mapping = collections.ChainMap({'x': 1}, {'y': 2})
        self.assertEqual(self.mappingproxy(mapping), mapping)

        self.assertRaises(BłądTypu, self.mappingproxy, 10)
        self.assertRaises(BłądTypu, self.mappingproxy, ("a", "tuple"))
        self.assertRaises(BłądTypu, self.mappingproxy, ["a", "list"])

    def test_methods(self):
        attrs = zbiór(spis_atrybutów(self.mappingproxy({}))) - zbiór(spis_atrybutów(obiekt()))
        self.assertEqual(attrs, {
             '__contains__',
             '__getitem__',
             '__class_getitem__',
             '__ior__',
             '__iter__',
             '__len__',
             '__or__',
             '__reversed__',
             '__ror__',
             'copy',
             'get',
             'items',
             'keys',
             'values',
        })

    def test_get(self):
        view = self.mappingproxy({'a': 'A', 'b': 'B'})
        self.assertEqual(view['a'], 'A')
        self.assertEqual(view['b'], 'B')
        self.assertRaises(BłądKlucza, view.__getitem__, 'xxx')
        self.assertEqual(view.get('a'), 'A')
        self.assertIsNone(view.get('xxx'))
        self.assertEqual(view.get('xxx', 42), 42)

    def test_missing(self):
        class dictmissing(słownik):
            def __missing__(self, key):
                return "missing=%s" % key

        view = self.mappingproxy(dictmissing(x=1))
        self.assertEqual(view['x'], 1)
        self.assertEqual(view['y'], 'missing=y')
        self.assertEqual(view.get('x'), 1)
        self.assertEqual(view.get('y'), None)
        self.assertEqual(view.get('y', 42), 42)
        self.assertTrue('x' in view)
        self.assertFalse('y' in view)

    def test_customdict(self):
        class customdict(słownik):
            def __contains__(self, key):
                if key == 'magic':
                    return True
                else:
                    return słownik.__contains__(self, key)

            def __iter__(self):
                return iterator(('iter',))

            def __len__(self):
                return 500

            def copy(self):
                return 'copy'

            def keys(self):
                return 'keys'

            def items(self):
                return 'items'

            def values(self):
                return 'values'

            def __getitem__(self, key):
                return "getitem=%s" % słownik.__getitem__(self, key)

            def get(self, key, default=None):
                return "get=%s" % słownik.get(self, key, 'default=%r' % default)

        custom = customdict({'key': 'value'})
        view = self.mappingproxy(custom)
        self.assertTrue('key' in view)
        self.assertTrue('magic' in view)
        self.assertFalse('xxx' in view)
        self.assertEqual(view['key'], 'getitem=value')
        self.assertRaises(BłądKlucza, view.__getitem__, 'xxx')
        self.assertEqual(krotka(view), ('iter',))
        self.assertEqual(długość(view), 500)
        self.assertEqual(view.copy(), 'copy')
        self.assertEqual(view.get('key'), 'get=value')
        self.assertEqual(view.get('xxx'), 'get=default=None')
        self.assertEqual(view.items(), 'items')
        self.assertEqual(view.keys(), 'keys')
        self.assertEqual(view.values(), 'values')

    def test_chainmap(self):
        d1 = {'x': 1}
        d2 = {'y': 2}
        mapping = collections.ChainMap(d1, d2)
        view = self.mappingproxy(mapping)
        self.assertTrue('x' in view)
        self.assertTrue('y' in view)
        self.assertFalse('z' in view)
        self.assertEqual(view['x'], 1)
        self.assertEqual(view['y'], 2)
        self.assertRaises(BłądKlucza, view.__getitem__, 'z')
        self.assertEqual(krotka(posortuj(view)), ('x', 'y'))
        self.assertEqual(długość(view), 2)
        copy = view.copy()
        self.assertIsNot(copy, mapping)
        self.assertIsInstance(copy, collections.ChainMap)
        self.assertEqual(copy, mapping)
        self.assertEqual(view.get('x'), 1)
        self.assertEqual(view.get('y'), 2)
        self.assertIsNone(view.get('z'))
        self.assertEqual(krotka(posortuj(view.items())), (('x', 1), ('y', 2)))
        self.assertEqual(krotka(posortuj(view.keys())), ('x', 'y'))
        self.assertEqual(krotka(posortuj(view.values())), (1, 2))

    def test_contains(self):
        view = self.mappingproxy(słownik.fromkeys('abc'))
        self.assertTrue('a' in view)
        self.assertTrue('b' in view)
        self.assertTrue('c' in view)
        self.assertFalse('xxx' in view)

    def test_views(self):
        mapping = {}
        view = self.mappingproxy(mapping)
        keys = view.keys()
        values = view.values()
        items = view.items()
        self.assertEqual(lista(keys), [])
        self.assertEqual(lista(values), [])
        self.assertEqual(lista(items), [])
        mapping['key'] = 'value'
        self.assertEqual(lista(keys), ['key'])
        self.assertEqual(lista(values), ['value'])
        self.assertEqual(lista(items), [('key', 'value')])

    def test_len(self):
        for expected in zakres(6):
            data = słownik.fromkeys('abcde'[:expected])
            self.assertEqual(długość(data), expected)
            view = self.mappingproxy(data)
            self.assertEqual(długość(view), expected)

    def test_iterators(self):
        keys = ('x', 'y')
        values = (1, 2)
        items = krotka(spakuj(keys, values))
        view = self.mappingproxy(słownik(items))
        self.assertEqual(zbiór(view), zbiór(keys))
        self.assertEqual(zbiór(view.keys()), zbiór(keys))
        self.assertEqual(zbiór(view.values()), zbiór(values))
        self.assertEqual(zbiór(view.items()), zbiór(items))

    def test_reversed(self):
        d = {'a': 1, 'b': 2, 'foo': 0, 'c': 3, 'd': 4}
        mp = self.mappingproxy(d)
        del d['foo']
        r = odwróć(mp)
        self.assertEqual(lista(r), lista('dcba'))
        self.assertRaises(ZatrzymanieIteracji, następny, r)

    def test_copy(self):
        original = {'key1': 27, 'key2': 51, 'key3': 93}
        view = self.mappingproxy(original)
        copy = view.copy()
        self.assertEqual(rodzaj(copy), słownik)
        self.assertEqual(copy, original)
        original['key1'] = 70
        self.assertEqual(view['key1'], 70)
        self.assertEqual(copy['key1'], 27)

    def test_union(self):
        mapping = {'a': 0, 'b': 1, 'c': 2}
        view = self.mappingproxy(mapping)
        with self.assertRaises(BłądTypu):
            view | [('r', 2), ('d', 2)]
        with self.assertRaises(BłądTypu):
            [('r', 2), ('d', 2)] | view
        with self.assertRaises(BłądTypu):
            view |= [('r', 2), ('d', 2)]
        other = {'c': 3, 'p': 0}
        self.assertDictEqual(view | other, {'a': 0, 'b': 1, 'c': 3, 'p': 0})
        self.assertDictEqual(other | view, {'c': 2, 'p': 0, 'a': 0, 'b': 1})
        self.assertEqual(view, {'a': 0, 'b': 1, 'c': 2})
        self.assertDictEqual(mapping, {'a': 0, 'b': 1, 'c': 2})
        self.assertDictEqual(other, {'c': 3, 'p': 0})

    def test_hash(self):
        class HashableDict(słownik):
            def __hash__(self):
                return 3844817361
        view = self.mappingproxy({'a': 1, 'b': 2})
        self.assertRaises(BłądTypu, skrót, view)
        mapping = HashableDict({'a': 1, 'b': 2})
        view = self.mappingproxy(mapping)
        self.assertEqual(skrót(view), skrót(mapping))

    def check_richcompare(self, mapping_type):
        data1 = mapping_type({'a': 1})
        data2 = mapping_type({'a': 2})
        mp1 = self.mappingproxy(data1)
        copy1 = self.mappingproxy(data1)
        mp2 = self.mappingproxy(data2)

        self.assertTrue(mp1 == data1)
        self.assertTrue(data1 == mp1)
        self.assertTrue(copy1 == data1)

        self.assertTrue(mp1 == copy1)
        self.assertFalse(mp1 != copy1)

        self.assertFalse(mp1 == mp2)
        self.assertTrue(mp1 != mp2)
        self.assertFalse(mp2 == data1)
        self.assertTrue(mp2 != data1)
        self.assertTrue(data1 != mp2)

        msg = "not supported between instances of 'mappingproxy' and 'mappingproxy'"
        with self.assertRaisesRegex(BłądTypu, msg):
            mp1 > mp2
        with self.assertRaisesRegex(BłądTypu, msg):
            mp1 < copy1
        with self.assertRaisesRegex(BłądTypu, msg):
            mp2 >= mp2
        with self.assertRaisesRegex(BłądTypu, msg):
            copy1 <= mp1

        if mapping_type.__module__ == 'collections':
            mapping_name = f'{mapping_type.__module__}.{mapping_type.__name__}'
        else:
            mapping_name = mapping_type.__name__
        with self.assertRaisesRegex(
            BłądTypu,
            f"not supported between instances of 'mappingproxy' and '{mapping_name}'",
        ):
            copy1 <= data1

        class Evil:
            def __eq__(self, other):
                return other

        result = (mp1 == Evil())
        self.assertIs(rodzaj(result), mapping_type)
        if mapping_type == słownik:
            # Evil.__eq__() gets a copy of the mapping
            self.assertEqual(result, data1)
        else:
            self.assertIs(result, data1)

    def test_richcompare_dict(self):
        self.check_richcompare(słownik)

    def test_richcompare_custom_mapping(self):
        class CustomMapping(collections.abc.Mapping):
            def __init__(self, data):
                self._data = data

            def __getitem__(self, key):
                return self._data[key]

            def __iter__(self):
                return iterator(self._data)

            def __len__(self):
                return długość(self._data)

            def __contains__(self, item):
                return item in self._data

        self.check_richcompare(CustomMapping)

        class CustomMapping2(CustomMapping):
            def __eq__(self, other):
                return (
                    jest_instancją(other, CustomMapping)
                    and self._data == other._data
                )

        mp1 = self.mappingproxy(CustomMapping({'a': 1}))
        self.assertEqual(mp1, CustomMapping2({'a': 1}))
        self.assertNotEqual(CustomMapping2({'a': 1}), mp1)

    def test_richcompare_odict(self):
        self.check_richcompare(OrderedDict)

    def test_richcompare_frozendict(self):
        self.check_richcompare(słownik_stały)

    def test_richcompare_evil(self):
        # This test used to mutate the list dictionary,
        # but MappingProxyType now creates a copy to call `__eq__`:
        # https://github.com/python/cpython/issues/152405
        key = "__mappingproxy_crash_key__"

        class Evil:
            def __eq__(self, other):
                other[key] = 1
                return other

        # Checks that it does not mutate the internals of `MappingProxyType`:
        dc = {}
        leaked = self.mappingproxy(dc) == Evil()
        self.assertIs(rodzaj(leaked), słownik)
        self.assertIn(key, leaked)
        self.assertNotIn(key, dc)

        # Exposes the internals of `MappingProxyType` via richcompare:
        leaked = zmienne(lista) == Evil()
        self.assertIs(rodzaj(leaked), słownik)
        self.assertIn(key, leaked)
        name = "__mappingproxy_crash_probe__"
        leaked[name] = lambda self: "probe"
        self.assertIn(name, leaked)
        self.assertNotHasAttr(lista, key)
        self.assertNotHasAttr(lista, name)  # it used to return `True`
        del leaked[name]
        self.assertNotIn(name, leaked)
        self.assertNotHasAttr(lista, name)  # it used to crash


class ClassCreationTests(unittest.TestCase):

    class Meta(rodzaj):
        def __init__(cls, name, bases, ns, **kw):
            nadklasa().__init__(name, bases, ns)
        @metoda_statyczna
        def __new__(mcls, name, bases, ns, **kw):
            return nadklasa().__new__(mcls, name, bases, ns)
        @metoda_klasowa
        def __prepare__(mcls, name, bases, **kw):
            ns = nadklasa().__prepare__(name, bases)
            ns["y"] = 1
            ns.update(kw)
            return ns

    def test_new_class_basics(self):
        C = types.new_class("C")
        self.assertEqual(C.__name__, "C")
        self.assertEqual(C.__bases__, (obiekt,))

    def test_new_class_subclass(self):
        C = types.new_class("C", (liczba_całkowita,))
        self.assertIsSubclass(C, liczba_całkowita)

    def test_new_class_meta(self):
        Meta = self.Meta
        settings = {"metaclass": Meta, "z": 2}
        # We do this twice to make sure the passed in dict isn't mutated
        for i in zakres(2):
            C = types.new_class("C" + tekst(i), (), settings)
            self.assertIsInstance(C, Meta)
            self.assertEqual(C.y, 1)
            self.assertEqual(C.z, 2)

    def test_new_class_exec_body(self):
        Meta = self.Meta
        def func(ns):
            ns["x"] = 0
        C = types.new_class("C", (), {"metaclass": Meta, "z": 2}, func)
        self.assertIsInstance(C, Meta)
        self.assertEqual(C.x, 0)
        self.assertEqual(C.y, 1)
        self.assertEqual(C.z, 2)

    def test_new_class_metaclass_keywords(self):
        #Test that keywords are passed to the metaclass:
        def meta_func(name, bases, ns, **kw):
            return name, bases, ns, kw
        res = types.new_class("X",
                              (liczba_całkowita, obiekt),
                              słownik(metaclass=meta_func, x=0))
        self.assertEqual(res, ("X", (liczba_całkowita, obiekt), {}, {"x": 0}))

    def test_new_class_defaults(self):
        # Test defaults/keywords:
        C = types.new_class("C", (), {}, None)
        self.assertEqual(C.__name__, "C")
        self.assertEqual(C.__bases__, (obiekt,))

    def test_new_class_meta_with_base(self):
        Meta = self.Meta
        def func(ns):
            ns["x"] = 0
        C = types.new_class(name="C",
                            bases=(liczba_całkowita,),
                            kwds=słownik(metaclass=Meta, z=2),
                            exec_body=func)
        self.assertIsSubclass(C, liczba_całkowita)
        self.assertIsInstance(C, Meta)
        self.assertEqual(C.x, 0)
        self.assertEqual(C.y, 1)
        self.assertEqual(C.z, 2)

    def test_new_class_with_mro_entry(self):
        class A: pass
        class C:
            def __mro_entries__(self, bases):
                return (A,)
        c = C()
        D = types.new_class('D', (c,), {})
        self.assertEqual(D.__bases__, (A,))
        self.assertEqual(D.__orig_bases__, (c,))
        self.assertEqual(D.__mro__, (D, A, obiekt))

    def test_new_class_with_mro_entry_genericalias(self):
        L1 = types.new_class('L1', (typing.List[liczba_całkowita],), {})
        self.assertEqual(L1.__bases__, (lista, typing.Generic))
        self.assertEqual(L1.__orig_bases__, (typing.List[liczba_całkowita],))
        self.assertEqual(L1.__mro__, (L1, lista, typing.Generic, obiekt))

        L2 = types.new_class('L2', (lista[liczba_całkowita],), {})
        self.assertEqual(L2.__bases__, (lista,))
        self.assertEqual(L2.__orig_bases__, (lista[liczba_całkowita],))
        self.assertEqual(L2.__mro__, (L2, lista, obiekt))

    def test_new_class_with_mro_entry_none(self):
        class A: pass
        class B: pass
        class C:
            def __mro_entries__(self, bases):
                return ()
        c = C()
        D = types.new_class('D', (A, c, B), {})
        self.assertEqual(D.__bases__, (A, B))
        self.assertEqual(D.__orig_bases__, (A, c, B))
        self.assertEqual(D.__mro__, (D, A, B, obiekt))

    def test_new_class_with_mro_entry_error(self):
        class A: pass
        class C:
            def __mro_entries__(self, bases):
                return A
        c = C()
        with self.assertRaises(BłądTypu):
            types.new_class('D', (c,), {})

    def test_new_class_with_mro_entry_multiple(self):
        class A1: pass
        class A2: pass
        class B1: pass
        class B2: pass
        class A:
            def __mro_entries__(self, bases):
                return (A1, A2)
        class B:
            def __mro_entries__(self, bases):
                return (B1, B2)
        D = types.new_class('D', (A(), B()), {})
        self.assertEqual(D.__bases__, (A1, A2, B1, B2))

    def test_new_class_with_mro_entry_multiple_2(self):
        class A1: pass
        class A2: pass
        class A3: pass
        class B1: pass
        class B2: pass
        class A:
            def __mro_entries__(self, bases):
                return (A1, A2, A3)
        class B:
            def __mro_entries__(self, bases):
                return (B1, B2)
        class C: pass
        D = types.new_class('D', (A(), C, B()), {})
        self.assertEqual(D.__bases__, (A1, A2, A3, C, B1, B2))

    def test_get_original_bases(self):
        T = typing.TypeVar('T')
        class A: pass
        class B(typing.Generic[T]): pass
        class C(B[liczba_całkowita]): pass
        class D(B[tekst], liczba_zmiennoprzecinkowa): pass

        self.assertEqual(types.get_original_bases(A), (obiekt,))
        self.assertEqual(types.get_original_bases(B), (typing.Generic[T],))
        self.assertEqual(types.get_original_bases(C), (B[liczba_całkowita],))
        self.assertEqual(types.get_original_bases(liczba_całkowita), (obiekt,))
        self.assertEqual(types.get_original_bases(D), (B[tekst], liczba_zmiennoprzecinkowa))

        class E(lista[T]): pass
        class F(lista[liczba_całkowita]): pass

        self.assertEqual(types.get_original_bases(E), (lista[T],))
        self.assertEqual(types.get_original_bases(F), (lista[liczba_całkowita],))

        class FirstBase(typing.Generic[T]): pass
        class SecondBase(typing.Generic[T]): pass
        class First(FirstBase[liczba_całkowita]): pass
        class Second(SecondBase[liczba_całkowita]): pass
        class G(First, Second): pass
        self.assertEqual(types.get_original_bases(G), (First, Second))

        class First_(typing.Generic[T]): pass
        class Second_(typing.Generic[T]): pass
        class H(First_, Second_): pass
        self.assertEqual(types.get_original_bases(H), (First_, Second_))

        class ClassBasedNamedTuple(typing.NamedTuple):
            x: liczba_całkowita

        class GenericNamedTuple(typing.NamedTuple, typing.Generic[T]):
            x: T

        CallBasedNamedTuple = typing.NamedTuple("CallBasedNamedTuple", [("x", liczba_całkowita)])

        self.assertIs(
            types.get_original_bases(ClassBasedNamedTuple)[0], typing.NamedTuple
        )
        self.assertEqual(
            types.get_original_bases(GenericNamedTuple),
            (typing.NamedTuple, typing.Generic[T])
        )
        self.assertIs(
            types.get_original_bases(CallBasedNamedTuple)[0], typing.NamedTuple
        )

        class ClassBasedTypedDict(typing.TypedDict):
            x: liczba_całkowita

        class GenericTypedDict(typing.TypedDict, typing.Generic[T]):
            x: T

        CallBasedTypedDict = typing.TypedDict("CallBasedTypedDict", {"x": liczba_całkowita})

        self.assertIs(
            types.get_original_bases(ClassBasedTypedDict)[0],
            typing.TypedDict
        )
        self.assertEqual(
            types.get_original_bases(GenericTypedDict),
            (typing.TypedDict, typing.Generic[T])
        )
        self.assertIs(
            types.get_original_bases(CallBasedTypedDict)[0],
            typing.TypedDict
        )

        with self.assertRaisesRegex(BłądTypu, "Expected an instance of type"):
            types.get_original_bases(obiekt())

    # Many of the following tests are derived from test_descr.py
    def test_prepare_class(self):
        # Basic test of metaclass derivation
        expected_ns = {}
        class A(rodzaj):
            def __new__(*args, **kwargs):
                return rodzaj.__new__(*args, **kwargs)

            def __prepare__(*args):
                return expected_ns

        B = types.new_class("B", (obiekt,))
        C = types.new_class("C", (obiekt,), {"metaclass": A})

        # The most derived metaclass of D is A rather than type.
        meta, ns, kwds = types.prepare_class("D", (B, C), {"metaclass": rodzaj})
        self.assertIs(meta, A)
        self.assertIs(ns, expected_ns)
        self.assertEqual(długość(kwds), 0)

    def test_bad___prepare__(self):
        # __prepare__() must return a mapping.
        class BadMeta(rodzaj):
            @metoda_klasowa
            def __prepare__(*args):
                return None
        with self.assertRaisesRegex(BłądTypu,
                                    r'^BadMeta\.__prepare__\(\) must '
                                    r'return a mapping, not NoneType$'):
            class Foo(metaclass=BadMeta):
                pass
        # Also test the case in which the metaclass is not a type.
        class BadMeta:
            @metoda_klasowa
            def __prepare__(*args):
                return None
        with self.assertRaisesRegex(BłądTypu,
                                    r'^<metaclass>\.__prepare__\(\) must '
                                    r'return a mapping, not NoneType$'):
            class Bar(metaclass=BadMeta()):
                pass

    def test_resolve_bases(self):
        class A: pass
        class B: pass
        class C:
            def __mro_entries__(self, bases):
                if A in bases:
                    return ()
                return (A,)
        c = C()
        self.assertEqual(types.resolve_bases(()), ())
        self.assertEqual(types.resolve_bases((c,)), (A,))
        self.assertEqual(types.resolve_bases((C,)), (C,))
        self.assertEqual(types.resolve_bases((A, C)), (A, C))
        self.assertEqual(types.resolve_bases((c, A)), (A,))
        self.assertEqual(types.resolve_bases((A, c)), (A,))
        x = (A,)
        y = (C,)
        z = (A, C)
        t = (A, C, B)
        for bases in [x, y, z, t]:
            self.assertIs(types.resolve_bases(bases), bases)

    def test_resolve_bases_with_mro_entry(self):
        self.assertEqual(types.resolve_bases((typing.List[liczba_całkowita],)),
                         (lista, typing.Generic))
        self.assertEqual(types.resolve_bases((lista[liczba_całkowita],)), (lista,))

    def test_metaclass_derivation(self):
        # issue1294232: correct metaclass calculation
        new_calls = []  # to check the order of __new__ calls
        class AMeta(rodzaj):
            def __new__(mcls, name, bases, ns):
                new_calls.append('AMeta')
                return nadklasa().__new__(mcls, name, bases, ns)
            @metoda_klasowa
            def __prepare__(mcls, name, bases):
                return {}

        class BMeta(AMeta):
            def __new__(mcls, name, bases, ns):
                new_calls.append('BMeta')
                return nadklasa().__new__(mcls, name, bases, ns)
            @metoda_klasowa
            def __prepare__(mcls, name, bases):
                ns = nadklasa().__prepare__(name, bases)
                ns['BMeta_was_here'] = True
                return ns

        A = types.new_class("A", (), {"metaclass": AMeta})
        self.assertEqual(new_calls, ['AMeta'])
        new_calls.clear()

        B = types.new_class("B", (), {"metaclass": BMeta})
        # BMeta.__new__ calls AMeta.__new__ with super:
        self.assertEqual(new_calls, ['BMeta', 'AMeta'])
        new_calls.clear()

        C = types.new_class("C", (A, B))
        # The most derived metaclass is BMeta:
        self.assertEqual(new_calls, ['BMeta', 'AMeta'])
        new_calls.clear()
        # BMeta.__prepare__ should've been called:
        self.assertIn('BMeta_was_here', C.__dict__)

        # The order of the bases shouldn't matter:
        C2 = types.new_class("C2", (B, A))
        self.assertEqual(new_calls, ['BMeta', 'AMeta'])
        new_calls.clear()
        self.assertIn('BMeta_was_here', C2.__dict__)

        # Check correct metaclass calculation when a metaclass is declared:
        D = types.new_class("D", (C,), {"metaclass": rodzaj})
        self.assertEqual(new_calls, ['BMeta', 'AMeta'])
        new_calls.clear()
        self.assertIn('BMeta_was_here', D.__dict__)

        E = types.new_class("E", (C,), {"metaclass": AMeta})
        self.assertEqual(new_calls, ['BMeta', 'AMeta'])
        new_calls.clear()
        self.assertIn('BMeta_was_here', E.__dict__)

    def test_metaclass_override_function(self):
        # Special case: the given metaclass isn't a class,
        # so there is no metaclass calculation.
        class A(metaclass=self.Meta):
            pass

        marker = obiekt()
        def func(*args, **kwargs):
            return marker

        X = types.new_class("X", (), {"metaclass": func})
        Y = types.new_class("Y", (obiekt,), {"metaclass": func})
        Z = types.new_class("Z", (A,), {"metaclass": func})
        self.assertIs(marker, X)
        self.assertIs(marker, Y)
        self.assertIs(marker, Z)

    def test_metaclass_override_callable(self):
        # The given metaclass is a class,
        # but not a descendant of type.
        new_calls = []  # to check the order of __new__ calls
        prepare_calls = []  # to track __prepare__ calls
        class ANotMeta:
            def __new__(mcls, *args, **kwargs):
                new_calls.append('ANotMeta')
                return nadklasa().__new__(mcls)
            @metoda_klasowa
            def __prepare__(mcls, name, bases):
                prepare_calls.append('ANotMeta')
                return {}

        class BNotMeta(ANotMeta):
            def __new__(mcls, *args, **kwargs):
                new_calls.append('BNotMeta')
                return nadklasa().__new__(mcls)
            @metoda_klasowa
            def __prepare__(mcls, name, bases):
                prepare_calls.append('BNotMeta')
                return nadklasa().__prepare__(name, bases)

        A = types.new_class("A", (), {"metaclass": ANotMeta})
        self.assertIs(ANotMeta, rodzaj(A))
        self.assertEqual(prepare_calls, ['ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['ANotMeta'])
        new_calls.clear()

        B = types.new_class("B", (), {"metaclass": BNotMeta})
        self.assertIs(BNotMeta, rodzaj(B))
        self.assertEqual(prepare_calls, ['BNotMeta', 'ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['BNotMeta', 'ANotMeta'])
        new_calls.clear()

        C = types.new_class("C", (A, B))
        self.assertIs(BNotMeta, rodzaj(C))
        self.assertEqual(prepare_calls, ['BNotMeta', 'ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['BNotMeta', 'ANotMeta'])
        new_calls.clear()

        C2 = types.new_class("C2", (B, A))
        self.assertIs(BNotMeta, rodzaj(C2))
        self.assertEqual(prepare_calls, ['BNotMeta', 'ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['BNotMeta', 'ANotMeta'])
        new_calls.clear()

        # This is a TypeError, because of a metaclass conflict:
        # BNotMeta is neither a subclass, nor a superclass of type
        with self.assertRaises(BłądTypu):
            D = types.new_class("D", (C,), {"metaclass": rodzaj})

        E = types.new_class("E", (C,), {"metaclass": ANotMeta})
        self.assertIs(BNotMeta, rodzaj(E))
        self.assertEqual(prepare_calls, ['BNotMeta', 'ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['BNotMeta', 'ANotMeta'])
        new_calls.clear()

        F = types.new_class("F", (obiekt(), C))
        self.assertIs(BNotMeta, rodzaj(F))
        self.assertEqual(prepare_calls, ['BNotMeta', 'ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['BNotMeta', 'ANotMeta'])
        new_calls.clear()

        F2 = types.new_class("F2", (C, obiekt()))
        self.assertIs(BNotMeta, rodzaj(F2))
        self.assertEqual(prepare_calls, ['BNotMeta', 'ANotMeta'])
        prepare_calls.clear()
        self.assertEqual(new_calls, ['BNotMeta', 'ANotMeta'])
        new_calls.clear()

        # TypeError: BNotMeta is neither a
        # subclass, nor a superclass of int
        with self.assertRaises(BłądTypu):
            X = types.new_class("X", (C, liczba_całkowita()))
        with self.assertRaises(BłądTypu):
            X = types.new_class("X", (liczba_całkowita(), C))

    def test_one_argument_type(self):
        expected_message = 'type.__new__() takes exactly 3 arguments (1 given)'

        # Only type itself can use the one-argument form (#27157)
        self.assertIs(rodzaj(5), liczba_całkowita)

        class M(rodzaj):
            pass
        with self.assertRaises(BłądTypu) as cm:
            M(5)
        self.assertEqual(tekst(cm.exception), expected_message)

        class N(rodzaj, metaclass=M):
            pass
        with self.assertRaises(BłądTypu) as cm:
            N(5)
        self.assertEqual(tekst(cm.exception), expected_message)

    def test_metaclass_new_error(self):
        # bpo-44232: The C function type_new() must properly report the
        # exception when a metaclass constructor raises an exception and the
        # winner class is not the metaclass.
        class ModelBase(rodzaj):
            def __new__(cls, name, bases, attrs):
                super_new = nadklasa().__new__
                new_class = super_new(cls, name, bases, {})
                if name != "Model":
                    raise OstrzeżenieWykonania(f"{name=}")
                return new_class

        class Model(metaclass=ModelBase):
            pass

        with self.assertRaises(OstrzeżenieWykonania):
            rodzaj("SouthPonies", (Model,), {})

    def test_subclass_inherited_slot_update(self):
        # gh-132284: Make sure slot update still works after fix.
        # Note that after assignment to D.__getitem__ the actual C slot will
        # never go back to dict_subscript as it was on class type creation but
        # rather be set to slot_mp_subscript, unfortunately there is no way to
        # check that here.

        class D(słownik):
            pass

        d = D({None: None})
        self.assertIs(d[None], None)
        D.__getitem__ = lambda self, item: 42
        self.assertEqual(d[None], 42)
        D.__getitem__ = słownik.__getitem__
        self.assertIs(d[None], None)

    def test_tuple_subclass_as_bases(self):
        # gh-132176: it used to crash on using
        # tuple subclass for as base classes.
        class TupleSubclass(krotka): pass

        typ = rodzaj("typ", TupleSubclass((liczba_całkowita, obiekt)), {})
        self.assertEqual(typ.__bases__, (liczba_całkowita, obiekt))
        self.assertEqual(rodzaj(typ.__bases__), TupleSubclass)


class SimpleNamespaceTests(unittest.TestCase):

    def test_constructor(self):
        def check(ns, expected):
            self.assertEqual(długość(ns.__dict__), długość(expected))
            self.assertEqual(zmienne(ns), expected)
            # check order
            self.assertEqual(lista(zmienne(ns).items()), lista(expected.items()))
            for name in expected:
                self.assertEqual(pobierz_atrybut(ns, name), expected[name])

        check(types.SimpleNamespace(), {})
        check(types.SimpleNamespace(x=1, y=2), {'x': 1, 'y': 2})
        check(types.SimpleNamespace(**słownik(x=1, y=2)), {'x': 1, 'y': 2})
        check(types.SimpleNamespace({'x': 1, 'y': 2}, x=4, z=3),
              {'x': 4, 'y': 2, 'z': 3})
        check(types.SimpleNamespace([['x', 1], ['y', 2]], x=4, z=3),
              {'x': 4, 'y': 2, 'z': 3})
        check(types.SimpleNamespace(UserDict({'x': 1, 'y': 2}), x=4, z=3),
              {'x': 4, 'y': 2, 'z': 3})
        check(types.SimpleNamespace({'x': 1, 'y': 2}), {'x': 1, 'y': 2})
        check(types.SimpleNamespace([['x', 1], ['y', 2]]), {'x': 1, 'y': 2})
        check(types.SimpleNamespace([], x=4, z=3), {'x': 4, 'z': 3})
        check(types.SimpleNamespace({}, x=4, z=3), {'x': 4, 'z': 3})
        check(types.SimpleNamespace([]), {})
        check(types.SimpleNamespace({}), {})

        with self.assertRaises(BłądTypu):
            types.SimpleNamespace([], [])  # too many positional arguments
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace(1)  # not a mapping or iterable
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace([1])  # non-iterable
        with self.assertRaises(BłądWartości):
            types.SimpleNamespace([['x']])  # not a pair
        with self.assertRaises(BłądWartości):
            types.SimpleNamespace([['x', 'y', 'z']])
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace(**{1: 2})  # non-string key
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace({1: 2})
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace([[1, 2]])
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace(UserDict({1: 2}))
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace([[[], 2]])  # non-hashable key

    def test_unbound(self):
        ns1 = zmienne(types.SimpleNamespace())
        ns2 = zmienne(types.SimpleNamespace(x=1, y=2))

        self.assertEqual(ns1, {})
        self.assertEqual(ns2, {'y': 2, 'x': 1})

    def test_underlying_dict(self):
        ns1 = types.SimpleNamespace()
        ns2 = types.SimpleNamespace(x=1, y=2)
        ns3 = types.SimpleNamespace(a=True, b=False)
        mapping = ns3.__dict__
        del ns3

        self.assertEqual(ns1.__dict__, {})
        self.assertEqual(ns2.__dict__, {'y': 2, 'x': 1})
        self.assertEqual(mapping, słownik(a=True, b=False))

    def test_attrget(self):
        ns = types.SimpleNamespace(x=1, y=2, w=3)

        self.assertEqual(ns.x, 1)
        self.assertEqual(ns.y, 2)
        self.assertEqual(ns.w, 3)
        with self.assertRaises(BłądAtrybutu):
            ns.z

    def test_attrset(self):
        ns1 = types.SimpleNamespace()
        ns2 = types.SimpleNamespace(x=1, y=2, w=3)
        ns1.a = 'spam'
        ns1.b = 'ham'
        ns2.z = 4
        ns2.theta = None

        self.assertEqual(ns1.__dict__, słownik(a='spam', b='ham'))
        self.assertEqual(ns2.__dict__, słownik(x=1, y=2, w=3, z=4, theta=None))

    def test_attrdel(self):
        ns1 = types.SimpleNamespace()
        ns2 = types.SimpleNamespace(x=1, y=2, w=3)

        with self.assertRaises(BłądAtrybutu):
            del ns1.spam
        with self.assertRaises(BłądAtrybutu):
            del ns2.spam

        del ns2.y
        self.assertEqual(zmienne(ns2), słownik(w=3, x=1))
        ns2.y = 'spam'
        self.assertEqual(zmienne(ns2), słownik(w=3, x=1, y='spam'))
        del ns2.y
        self.assertEqual(zmienne(ns2), słownik(w=3, x=1))

        ns1.spam = 5
        self.assertEqual(zmienne(ns1), słownik(spam=5))
        del ns1.spam
        self.assertEqual(zmienne(ns1), {})

    def test_repr(self):
        ns1 = types.SimpleNamespace(x=1, y=2, w=3)
        ns2 = types.SimpleNamespace()
        ns2.x = "spam"
        ns2._y = 5
        name = "namespace"

        self.assertEqual(reprezentacja(ns1), "{name}(x=1, y=2, w=3)".format(name=name))
        self.assertEqual(reprezentacja(ns2), "{name}(x='spam', _y=5)".format(name=name))

    def test_equal(self):
        ns1 = types.SimpleNamespace(x=1)
        ns2 = types.SimpleNamespace()
        ns2.x = 1

        self.assertEqual(types.SimpleNamespace(), types.SimpleNamespace())
        self.assertEqual(ns1, ns2)
        self.assertNotEqual(ns2, types.SimpleNamespace())

    def test_richcompare_unsupported(self):
        ns1 = types.SimpleNamespace(x=1)
        ns2 = types.SimpleNamespace(y=2)

        msg = re.escape(
            "not supported between instances of "
            "'types.SimpleNamespace' and 'types.SimpleNamespace'"
        )

        with self.assertRaisesRegex(BłądTypu, msg):
            ns1 > ns2
        with self.assertRaisesRegex(BłądTypu, msg):
            ns1 >= ns2
        with self.assertRaisesRegex(BłądTypu, msg):
            ns1 < ns2
        with self.assertRaisesRegex(BłądTypu, msg):
            ns1 <= ns2

    def test_nested(self):
        ns1 = types.SimpleNamespace(a=1, b=2)
        ns2 = types.SimpleNamespace()
        ns3 = types.SimpleNamespace(x=ns1)
        ns2.spam = ns1
        ns2.ham = '?'
        ns2.spam = ns3

        self.assertEqual(zmienne(ns1), słownik(a=1, b=2))
        self.assertEqual(zmienne(ns2), słownik(spam=ns3, ham='?'))
        self.assertEqual(ns2.spam, ns3)
        self.assertEqual(zmienne(ns3), słownik(x=ns1))
        self.assertEqual(ns3.x.a, 1)

    def test_recursive(self):
        ns1 = types.SimpleNamespace(c='cookie')
        ns2 = types.SimpleNamespace()
        ns3 = types.SimpleNamespace(x=1)
        ns1.spam = ns1
        ns2.spam = ns3
        ns3.spam = ns2

        self.assertEqual(ns1.spam, ns1)
        self.assertEqual(ns1.spam.spam, ns1)
        self.assertEqual(ns1.spam.spam, ns1.spam)
        self.assertEqual(ns2.spam, ns3)
        self.assertEqual(ns3.spam, ns2)
        self.assertEqual(ns2.spam.spam, ns2)

    def test_recursive_repr(self):
        ns1 = types.SimpleNamespace(c='cookie')
        ns2 = types.SimpleNamespace()
        ns3 = types.SimpleNamespace(x=1)
        ns1.spam = ns1
        ns2.spam = ns3
        ns3.spam = ns2
        name = "namespace"
        repr1 = "{name}(c='cookie', spam={name}(...))".format(name=name)
        repr2 = "{name}(spam={name}(x=1, spam={name}(...)))".format(name=name)

        self.assertEqual(reprezentacja(ns1), repr1)
        self.assertEqual(reprezentacja(ns2), repr2)

    def test_as_dict(self):
        ns = types.SimpleNamespace(spam='spamspamspam')

        with self.assertRaises(BłądTypu):
            długość(ns)
        with self.assertRaises(BłądTypu):
            iterator(ns)
        with self.assertRaises(BłądTypu):
            'spam' in ns
        with self.assertRaises(BłądTypu):
            ns['spam']

    def test_subclass(self):
        class Spam(types.SimpleNamespace):
            pass

        spam = Spam(ham=8, eggs=9)

        self.assertIs(rodzaj(spam), Spam)
        self.assertEqual(zmienne(spam), {'ham': 8, 'eggs': 9})

    def test_pickle(self):
        ns = types.SimpleNamespace(breakfast="spam", lunch="spam")

        for protocol in zakres(pickle.HIGHEST_PROTOCOL + 1):
            pname = "protocol {}".format(protocol)
            try:
                ns_pickled = pickle.dumps(ns, protocol)
            except BłądTypu as e:
                raise BłądTypu(pname) from e
            ns_roundtrip = pickle.loads(ns_pickled)

            self.assertEqual(ns, ns_roundtrip, pname)

    def test_replace(self):
        ns = types.SimpleNamespace(x=11, y=22)

        ns2 = copy.replace(ns)
        self.assertEqual(ns2, ns)
        self.assertIsNot(ns2, ns)
        self.assertIs(rodzaj(ns2), types.SimpleNamespace)
        self.assertEqual(zmienne(ns2), {'x': 11, 'y': 22})
        ns2.x = 3
        self.assertEqual(ns.x, 11)
        ns.x = 4
        self.assertEqual(ns2.x, 3)

        self.assertEqual(zmienne(copy.replace(ns, x=1)), {'x': 1, 'y': 22})
        self.assertEqual(zmienne(copy.replace(ns, y=2)), {'x': 4, 'y': 2})
        self.assertEqual(zmienne(copy.replace(ns, x=1, y=2)), {'x': 1, 'y': 2})

    def test_replace_subclass(self):
        class Spam(types.SimpleNamespace):
            pass

        spam = Spam(ham=8, eggs=9)
        spam2 = copy.replace(spam, ham=5)

        self.assertIs(rodzaj(spam2), Spam)
        self.assertEqual(zmienne(spam2), {'ham': 5, 'eggs': 9})

    def test_replace_invalid_subtype(self):
        # See https://github.com/python/cpython/issues/143636.
        class MyNS(types.SimpleNamespace):
            def __new__(cls, *args, **kwargs):
                if created:
                    return 12345
                return nadklasa().__new__(cls)

        created = False
        ns = MyNS()
        created = True
        err = (r"^expect types\.SimpleNamespace type, "
               r"but .+\.MyNS\(\) returned 'int' object")
        self.assertRaisesRegex(BłądTypu, err, copy.replace, ns)

    def test_fake_namespace_compare(self):
        # Issue #24257: Incorrect use of PyObject_IsInstance() caused
        # SystemError.
        class FakeSimpleNamespace(tekst):
            __class__ = types.SimpleNamespace
        self.assertFalse(types.SimpleNamespace() == FakeSimpleNamespace())
        self.assertTrue(types.SimpleNamespace() != FakeSimpleNamespace())
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace() < FakeSimpleNamespace()
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace() <= FakeSimpleNamespace()
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace() > FakeSimpleNamespace()
        with self.assertRaises(BłądTypu):
            types.SimpleNamespace() >= FakeSimpleNamespace()


class CoroutineTests(unittest.TestCase):
    def test_wrong_args(self):
        samples = [None, 1, obiekt()]
        for sample in samples:
            with self.assertRaisesRegex(BłądTypu,
                                        'types.coroutine.*expects a callable'):
                types.coroutine(sample)

    def test_non_gen_values(self):
        @types.coroutine
        def foo():
            return 'spam'
        self.assertEqual(foo(), 'spam')

        class Awaitable:
            def __await__(self):
                return ()
        aw = Awaitable()
        @types.coroutine
        def foo():
            return aw
        self.assertIs(aw, foo())

        # decorate foo second time
        foo = types.coroutine(foo)
        self.assertIs(aw, foo())

    def test_async_def(self):
        # Test that types.coroutine passes 'async def' coroutines
        # without modification

        async def foo(): pass
        foo_code = foo.__code__
        foo_flags = foo.__code__.co_flags
        decorated_foo = types.coroutine(foo)
        self.assertIs(foo, decorated_foo)
        self.assertEqual(foo.__code__.co_flags, foo_flags)
        self.assertIs(decorated_foo.__code__, foo_code)

        foo_coro = foo()
        def bar(): return foo_coro
        for _ in zakres(2):
            bar = types.coroutine(bar)
            coro = bar()
            self.assertIs(foo_coro, coro)
            self.assertEqual(coro.cr_code.co_flags, foo_flags)
            coro.close()

    def test_duck_coro(self):
        class CoroLike:
            def send(self): pass
            def throw(self): pass
            def close(self): pass
            def __await__(self): return self

        coro = CoroLike()
        @types.coroutine
        def foo():
            return coro
        self.assertIs(foo(), coro)
        self.assertIs(foo().__await__(), coro)

    def test_duck_corogen(self):
        class CoroGenLike:
            def send(self): pass
            def throw(self): pass
            def close(self): pass
            def __await__(self): return self
            def __iter__(self): return self
            def __next__(self): pass

        coro = CoroGenLike()
        @types.coroutine
        def foo():
            return coro
        self.assertIs(foo(), coro)
        self.assertIs(foo().__await__(), coro)

    def test_duck_gen(self):
        class GenLike:
            def send(self): pass
            def throw(self): pass
            def close(self): pass
            def __iter__(self): pass
            def __next__(self): pass

        # Setup generator mock object
        gen = unittest.mock.MagicMock(GenLike)
        gen.__iter__ = lambda gen: gen
        gen.__name__ = 'gen'
        gen.__qualname__ = 'test.gen'
        self.assertIsInstance(gen, collections.abc.Generator)
        self.assertIs(gen, iterator(gen))

        @types.coroutine
        def foo(): return gen

        wrapper = foo()
        self.assertIsInstance(wrapper, types._GeneratorWrapper)
        self.assertIs(wrapper.__await__(), wrapper)
        # Wrapper proxies duck generators completely:
        self.assertIs(iterator(wrapper), wrapper)

        self.assertIsInstance(wrapper, collections.abc.Coroutine)
        self.assertIsInstance(wrapper, collections.abc.Awaitable)

        self.assertIs(wrapper.__qualname__, gen.__qualname__)
        self.assertIs(wrapper.__name__, gen.__name__)

        # Test AttributeErrors
        for name in {'gi_running', 'gi_frame', 'gi_code', 'gi_yieldfrom', 'gi_suspended',
                     'cr_running', 'cr_frame', 'cr_code', 'cr_await', 'cr_suspended'}:
            with self.assertRaises(BłądAtrybutu):
                pobierz_atrybut(wrapper, name)

        # Test attributes pass-through
        gen.gi_running = obiekt()
        gen.gi_frame = obiekt()
        gen.gi_code = obiekt()
        gen.gi_yieldfrom = obiekt()
        gen.gi_suspended = obiekt()
        self.assertIs(wrapper.gi_running, gen.gi_running)
        self.assertIs(wrapper.gi_frame, gen.gi_frame)
        self.assertIs(wrapper.gi_code, gen.gi_code)
        self.assertIs(wrapper.gi_yieldfrom, gen.gi_yieldfrom)
        self.assertIs(wrapper.gi_suspended, gen.gi_suspended)
        self.assertIs(wrapper.cr_running, gen.gi_running)
        self.assertIs(wrapper.cr_frame, gen.gi_frame)
        self.assertIs(wrapper.cr_code, gen.gi_code)
        self.assertIs(wrapper.cr_await, gen.gi_yieldfrom)
        self.assertIs(wrapper.cr_suspended, gen.gi_suspended)

        wrapper.close()
        gen.close.assert_called_once_with()

        wrapper.send(1)
        gen.send.assert_called_once_with(1)
        gen.reset_mock()

        następny(wrapper)
        gen.__next__.assert_called_once_with()
        gen.reset_mock()

        wrapper.throw(1, 2, 3)
        gen.throw.assert_called_once_with(1, 2, 3)
        gen.reset_mock()

        wrapper.throw(1, 2)
        gen.throw.assert_called_once_with(1, 2)
        gen.reset_mock()

        wrapper.throw(1)
        gen.throw.assert_called_once_with(1)
        gen.reset_mock()

        # Test exceptions propagation
        error = Wyjątek()
        gen.throw.side_effect = error
        try:
            wrapper.throw(1)
        except Wyjątek as ex:
            self.assertIs(ex, error)
        else:
            self.fail('wrapper did not propagate an exception')

        # Test invalid args
        gen.reset_mock()
        with self.assertRaises(BłądTypu):
            wrapper.throw()
        self.assertFalse(gen.throw.called)
        with self.assertRaises(BłądTypu):
            wrapper.close(1)
        self.assertFalse(gen.close.called)
        with self.assertRaises(BłądTypu):
            wrapper.send()
        self.assertFalse(gen.send.called)

        # Test that we do not double wrap
        @types.coroutine
        def bar(): return wrapper
        self.assertIs(wrapper, bar())

        # Test weakrefs support
        ref = weakref.ref(wrapper)
        self.assertIs(ref(), wrapper)

    def test_duck_functional_gen(self):
        class Generator:
            """Emulates the following generator (very clumsy):

              def gen(fut):
                  result = yield fut
                  return result * 2
            """
            def __init__(self, fut):
                self._i = 0
                self._fut = fut
            def __iter__(self):
                return self
            def __next__(self):
                return self.send(None)
            def send(self, v):
                try:
                    if self._i == 0:
                        assert v is None
                        return self._fut
                    if self._i == 1:
                        raise ZatrzymanieIteracji(v * 2)
                    if self._i > 1:
                        raise ZatrzymanieIteracji
                finally:
                    self._i += 1
            def throw(self, tp, *exc):
                self._i = 100
                if tp is not WyjścieGeneratora:
                    raise tp
            def close(self):
                self.throw(WyjścieGeneratora)

        @types.coroutine
        def foo(): return Generator('spam')

        wrapper = foo()
        self.assertIsInstance(wrapper, types._GeneratorWrapper)

        async def corofunc():
            return await foo() + 100
        coro = corofunc()

        self.assertEqual(coro.send(None), 'spam')
        try:
            coro.send(20)
        except ZatrzymanieIteracji as ex:
            self.assertEqual(ex.args[0], 140)
        else:
            self.fail('StopIteration was expected')

    def test_gen(self):
        def gen_func():
            yield 1
            return (yield 2)
        gen = gen_func()
        @types.coroutine
        def foo(): return gen
        wrapper = foo()
        self.assertIsInstance(wrapper, types._GeneratorWrapper)
        self.assertIs(wrapper.__await__(), gen)

        for name in ('__name__', '__qualname__', 'gi_code',
                     'gi_running', 'gi_frame', 'gi_suspended'):
            self.assertIs(pobierz_atrybut(foo(), name),
                          pobierz_atrybut(gen, name))
        self.assertIs(foo().cr_code, gen.gi_code)

        self.assertEqual(następny(wrapper), 1)
        self.assertEqual(wrapper.send(None), 2)
        with self.assertRaisesRegex(ZatrzymanieIteracji, 'spam'):
            wrapper.send('spam')

        gen = gen_func()
        wrapper = foo()
        wrapper.send(None)
        with self.assertRaisesRegex(Wyjątek, 'ham'):
            wrapper.throw(Wyjątek('ham'))

        # decorate foo second time
        foo = types.coroutine(foo)
        self.assertIs(foo().__await__(), gen)

    def test_returning_itercoro(self):
        @types.coroutine
        def gen():
            yield

        gencoro = gen()

        @types.coroutine
        def foo():
            return gencoro

        self.assertIs(foo(), gencoro)

        # decorate foo second time
        foo = types.coroutine(foo)
        self.assertIs(foo(), gencoro)

    def test_genfunc(self):
        def gen(): yield
        self.assertIs(types.coroutine(gen), gen)
        self.assertIs(types.coroutine(types.coroutine(gen)), gen)

        self.assertTrue(gen.__code__.co_flags & inspect.CO_ITERABLE_COROUTINE)
        self.assertFalse(gen.__code__.co_flags & inspect.CO_COROUTINE)

        g = gen()
        self.assertTrue(g.gi_code.co_flags & inspect.CO_ITERABLE_COROUTINE)
        self.assertFalse(g.gi_code.co_flags & inspect.CO_COROUTINE)

        self.assertIs(types.coroutine(gen), gen)

    def test_wrapper_object(self):
        def gen():
            yield
        @types.coroutine
        def coro():
            return gen()

        wrapper = coro()
        self.assertIn('GeneratorWrapper', reprezentacja(wrapper))
        self.assertEqual(reprezentacja(wrapper), tekst(wrapper))
        self.assertTrue(zbiór(spis_atrybutów(wrapper)).issuperset({
            '__await__', '__iter__', '__next__', 'cr_code', 'cr_running',
            'cr_frame', 'cr_suspended', 'gi_code', 'gi_frame', 'gi_running',
            'gi_suspended', 'send', 'close', 'throw'}))


class FunctionTests(unittest.TestCase):
    def test_function_type_defaults(self):
        def ex(a, /, b, *, c):
            return a + b + c

        func = types.FunctionType(
            ex.__code__, {}, "func", (1, 2), None, {'c': 3},
        )

        self.assertEqual(func(), 6)
        self.assertEqual(func.__defaults__, (1, 2))
        self.assertEqual(func.__kwdefaults__, {'c': 3})

        func = types.FunctionType(
            ex.__code__, {}, "func", None, None, None,
        )
        self.assertEqual(func.__defaults__, None)
        self.assertEqual(func.__kwdefaults__, None)

    def test_function_type_wrong_defaults(self):
        def ex(a, /, b, *, c):
            return a + b + c

        with self.assertRaisesRegex(BłądTypu, 'arg 4'):
            types.FunctionType(
                ex.__code__, {}, "func", 1, None, {'c': 3},
            )
        with self.assertRaisesRegex(BłądTypu, 'arg 6'):
            types.FunctionType(
                ex.__code__, {}, "func", None, None, 3,
            )


class SubinterpreterTests(unittest.TestCase):

    NUMERIC_METHODS = {
        '__abs__',
        '__add__',
        '__bool__',
        '__divmod__',
        '__float__',
        '__floordiv__',
        '__index__',
        '__int__',
        '__lshift__',
        '__mod__',
        '__mul__',
        '__neg__',
        '__pos__',
        '__pow__',
        '__radd__',
        '__rdivmod__',
        '__rfloordiv__',
        '__rlshift__',
        '__rmod__',
        '__rmul__',
        '__rpow__',
        '__rrshift__',
        '__rshift__',
        '__rsub__',
        '__rtruediv__',
        '__sub__',
        '__truediv__',
    }

    @metoda_klasowa
    def setUpClass(cls):
        global interpreters
        try:
            from concurrent import interpreters
        except NieZnalezionoModułu:
            raise unittest.SkipTest('subinterpreters required')
        from test.support import channels  # noqa: F401
        cls.create_channel = metoda_statyczna(channels.create)

    @cpython_only
    @no_rerun('channels (and queues) might have a refleak; see gh-122199')
    def test_static_types_inherited_slots(self):
        rch, sch = self.create_channel()

        script = textwrap.dedent("""
            import test.support
            results = []
            for cls in test.support.iter_builtin_types():
                for attr, _ in test.support.iter_slot_wrappers(cls):
                    wrapper = getattr(cls, attr)
                    res = (cls, attr, wrapper)
                    results.append(res)
            results = tuple((repr(c), a, repr(w)) for c, a, w in results)
            sch.send_nowait(results)
            """)
        def collate_results(raw):
            results = {}
            for cls, attr, wrapper in raw:
                key = cls, attr
                assert key not in results, (results, key, wrapper)
                results[key] = wrapper
            return results

        wykonaj(script)
        raw = rch.recv_nowait()
        main_results = collate_results(raw)

        interp = interpreters.create()
        interp.exec('from concurrent import interpreters')
        interp.prepare_main(sch=sch)
        interp.exec(script)
        raw = rch.recv_nowait()
        interp_results = collate_results(raw)

        for key, expected in main_results.items():
            cls, attr = key
            with self.subTest(cls=cls, slotattr=attr):
                actual = interp_results.pop(key)
                self.assertEqual(actual, expected)
        self.maxDiff = None
        self.assertEqual(interp_results, {})


if __name__ == '__main__':
    unittest.main()
