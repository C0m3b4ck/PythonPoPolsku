import sys

import unittest
from unittest import mock
from test import support
from test.support.numbers import (
    VALID_UNDERSCORE_LITERALS,
    INVALID_UNDERSCORE_LITERALS,
)

try:
    import _pylong
except BłądImportu:
    _pylong = None

try:
    import _decimal
except BłądImportu:
    _decimal = None

L = [
        ('0', 0),
        ('1', 1),
        ('9', 9),
        ('10', 10),
        ('99', 99),
        ('100', 100),
        ('314', 314),
        (' 314', 314),
        ('314 ', 314),
        ('  \t\t  314  \t\t  ', 314),
        (reprezentacja(sys.maxsize), sys.maxsize),
        ('  1x', BłądWartości),
        ('  1  ', 1),
        ('  1\02  ', BłądWartości),
        ('', BłądWartości),
        (' ', BłądWartości),
        ('  \t\t  ', BłądWartości),
        ("\u0200", BłądWartości)
]

class IntSubclass(liczba_całkowita):
    pass

class IntTestCases(unittest.TestCase):

    def test_basic(self):
        self.assertEqual(liczba_całkowita(314), 314)
        self.assertEqual(liczba_całkowita(3.14), 3)
        # Check that conversion from float truncates towards zero
        self.assertEqual(liczba_całkowita(-3.14), -3)
        self.assertEqual(liczba_całkowita(3.9), 3)
        self.assertEqual(liczba_całkowita(-3.9), -3)
        self.assertEqual(liczba_całkowita(3.5), 3)
        self.assertEqual(liczba_całkowita(-3.5), -3)
        self.assertEqual(liczba_całkowita("-3"), -3)
        self.assertEqual(liczba_całkowita(" -3 "), -3)
        self.assertEqual(liczba_całkowita("\N{EM SPACE}-3\N{EN SPACE}"), -3)
        # Different base:
        self.assertEqual(liczba_całkowita("10",16), 16)
        # Test conversion from strings and various anomalies
        for s, v in L:
            for sign in "", "+", "-":
                for prefix in "", " ", "\t", "  \t\t  ":
                    ss = prefix + sign + s
                    vv = v
                    if sign == "-" and v is not BłądWartości:
                        vv = -v
                    try:
                        self.assertEqual(liczba_całkowita(ss), vv)
                    except BłądWartości:
                        pass

        s = reprezentacja(-1-sys.maxsize)
        x = liczba_całkowita(s)
        self.assertEqual(x+1, -sys.maxsize)
        self.assertIsInstance(x, liczba_całkowita)
        # should return int
        self.assertEqual(liczba_całkowita(s[1:]), sys.maxsize+1)

        # should return int
        x = liczba_całkowita(1e100)
        self.assertIsInstance(x, liczba_całkowita)
        x = liczba_całkowita(-1e100)
        self.assertIsInstance(x, liczba_całkowita)


        # SF bug 434186:  0x80000000/2 != 0x80000000>>1.
        # Worked by accident in Windows release build, but failed in debug build.
        # Failed in all Linux builds.
        x = -1-sys.maxsize
        self.assertEqual(x >> 1, x//2)

        x = liczba_całkowita('1' * 600)
        self.assertIsInstance(x, liczba_całkowita)


        self.assertRaises(BłądTypu, liczba_całkowita, 1, 12)
        self.assertRaises(BłądTypu, liczba_całkowita, "10", 2, 1)

        self.assertEqual(liczba_całkowita('0o123', 0), 83)
        self.assertEqual(liczba_całkowita('0x123', 16), 291)

        # Bug 1679: "0x" is not a valid hex literal
        self.assertRaises(BłądWartości, liczba_całkowita, "0x", 16)
        self.assertRaises(BłądWartości, liczba_całkowita, "0x", 0)

        self.assertRaises(BłądWartości, liczba_całkowita, "0o", 8)
        self.assertRaises(BłądWartości, liczba_całkowita, "0o", 0)

        self.assertRaises(BłądWartości, liczba_całkowita, "0b", 2)
        self.assertRaises(BłądWartości, liczba_całkowita, "0b", 0)

        # SF bug 1334662: int(string, base) wrong answers
        # Various representations of 2**32 evaluated to 0
        # rather than 2**32 in previous versions

        self.assertEqual(liczba_całkowita('100000000000000000000000000000000', 2), 4294967296)
        self.assertEqual(liczba_całkowita('102002022201221111211', 3), 4294967296)
        self.assertEqual(liczba_całkowita('10000000000000000', 4), 4294967296)
        self.assertEqual(liczba_całkowita('32244002423141', 5), 4294967296)
        self.assertEqual(liczba_całkowita('1550104015504', 6), 4294967296)
        self.assertEqual(liczba_całkowita('211301422354', 7), 4294967296)
        self.assertEqual(liczba_całkowita('40000000000', 8), 4294967296)
        self.assertEqual(liczba_całkowita('12068657454', 9), 4294967296)
        self.assertEqual(liczba_całkowita('4294967296', 10), 4294967296)
        self.assertEqual(liczba_całkowita('1904440554', 11), 4294967296)
        self.assertEqual(liczba_całkowita('9ba461594', 12), 4294967296)
        self.assertEqual(liczba_całkowita('535a79889', 13), 4294967296)
        self.assertEqual(liczba_całkowita('2ca5b7464', 14), 4294967296)
        self.assertEqual(liczba_całkowita('1a20dcd81', 15), 4294967296)
        self.assertEqual(liczba_całkowita('100000000', 16), 4294967296)
        self.assertEqual(liczba_całkowita('a7ffda91', 17), 4294967296)
        self.assertEqual(liczba_całkowita('704he7g4', 18), 4294967296)
        self.assertEqual(liczba_całkowita('4f5aff66', 19), 4294967296)
        self.assertEqual(liczba_całkowita('3723ai4g', 20), 4294967296)
        self.assertEqual(liczba_całkowita('281d55i4', 21), 4294967296)
        self.assertEqual(liczba_całkowita('1fj8b184', 22), 4294967296)
        self.assertEqual(liczba_całkowita('1606k7ic', 23), 4294967296)
        self.assertEqual(liczba_całkowita('mb994ag', 24), 4294967296)
        self.assertEqual(liczba_całkowita('hek2mgl', 25), 4294967296)
        self.assertEqual(liczba_całkowita('dnchbnm', 26), 4294967296)
        self.assertEqual(liczba_całkowita('b28jpdm', 27), 4294967296)
        self.assertEqual(liczba_całkowita('8pfgih4', 28), 4294967296)
        self.assertEqual(liczba_całkowita('76beigg', 29), 4294967296)
        self.assertEqual(liczba_całkowita('5qmcpqg', 30), 4294967296)
        self.assertEqual(liczba_całkowita('4q0jto4', 31), 4294967296)
        self.assertEqual(liczba_całkowita('4000000', 32), 4294967296)
        self.assertEqual(liczba_całkowita('3aokq94', 33), 4294967296)
        self.assertEqual(liczba_całkowita('2qhxjli', 34), 4294967296)
        self.assertEqual(liczba_całkowita('2br45qb', 35), 4294967296)
        self.assertEqual(liczba_całkowita('1z141z4', 36), 4294967296)

        # tests with base 0
        # this fails on 3.0, but in 2.x the old octal syntax is allowed
        self.assertEqual(liczba_całkowita(' 0o123  ', 0), 83)
        self.assertEqual(liczba_całkowita(' 0o123  ', 0), 83)
        self.assertEqual(liczba_całkowita('000', 0), 0)
        self.assertEqual(liczba_całkowita('0o123', 0), 83)
        self.assertEqual(liczba_całkowita('0x123', 0), 291)
        self.assertEqual(liczba_całkowita('0b100', 0), 4)
        self.assertEqual(liczba_całkowita(' 0O123   ', 0), 83)
        self.assertEqual(liczba_całkowita(' 0X123  ', 0), 291)
        self.assertEqual(liczba_całkowita(' 0B100 ', 0), 4)
        with self.assertRaises(BłądWartości):
            liczba_całkowita('010', 0)

        # without base still base 10
        self.assertEqual(liczba_całkowita('0123'), 123)
        self.assertEqual(liczba_całkowita('0123', 10), 123)

        # tests with prefix and base != 0
        self.assertEqual(liczba_całkowita('0x123', 16), 291)
        self.assertEqual(liczba_całkowita('0o123', 8), 83)
        self.assertEqual(liczba_całkowita('0b100', 2), 4)
        self.assertEqual(liczba_całkowita('0X123', 16), 291)
        self.assertEqual(liczba_całkowita('0O123', 8), 83)
        self.assertEqual(liczba_całkowita('0B100', 2), 4)

        # the code has special checks for the first character after the
        #  type prefix
        self.assertRaises(BłądWartości, liczba_całkowita, '0b2', 2)
        self.assertRaises(BłądWartości, liczba_całkowita, '0b02', 2)
        self.assertRaises(BłądWartości, liczba_całkowita, '0B2', 2)
        self.assertRaises(BłądWartości, liczba_całkowita, '0B02', 2)
        self.assertRaises(BłądWartości, liczba_całkowita, '0o8', 8)
        self.assertRaises(BłądWartości, liczba_całkowita, '0o08', 8)
        self.assertRaises(BłądWartości, liczba_całkowita, '0O8', 8)
        self.assertRaises(BłądWartości, liczba_całkowita, '0O08', 8)
        self.assertRaises(BłądWartości, liczba_całkowita, '0xg', 16)
        self.assertRaises(BłądWartości, liczba_całkowita, '0x0g', 16)
        self.assertRaises(BłądWartości, liczba_całkowita, '0Xg', 16)
        self.assertRaises(BłądWartości, liczba_całkowita, '0X0g', 16)

        # SF bug 1334662: int(string, base) wrong answers
        # Checks for proper evaluation of 2**32 + 1
        self.assertEqual(liczba_całkowita('100000000000000000000000000000001', 2), 4294967297)
        self.assertEqual(liczba_całkowita('102002022201221111212', 3), 4294967297)
        self.assertEqual(liczba_całkowita('10000000000000001', 4), 4294967297)
        self.assertEqual(liczba_całkowita('32244002423142', 5), 4294967297)
        self.assertEqual(liczba_całkowita('1550104015505', 6), 4294967297)
        self.assertEqual(liczba_całkowita('211301422355', 7), 4294967297)
        self.assertEqual(liczba_całkowita('40000000001', 8), 4294967297)
        self.assertEqual(liczba_całkowita('12068657455', 9), 4294967297)
        self.assertEqual(liczba_całkowita('4294967297', 10), 4294967297)
        self.assertEqual(liczba_całkowita('1904440555', 11), 4294967297)
        self.assertEqual(liczba_całkowita('9ba461595', 12), 4294967297)
        self.assertEqual(liczba_całkowita('535a7988a', 13), 4294967297)
        self.assertEqual(liczba_całkowita('2ca5b7465', 14), 4294967297)
        self.assertEqual(liczba_całkowita('1a20dcd82', 15), 4294967297)
        self.assertEqual(liczba_całkowita('100000001', 16), 4294967297)
        self.assertEqual(liczba_całkowita('a7ffda92', 17), 4294967297)
        self.assertEqual(liczba_całkowita('704he7g5', 18), 4294967297)
        self.assertEqual(liczba_całkowita('4f5aff67', 19), 4294967297)
        self.assertEqual(liczba_całkowita('3723ai4h', 20), 4294967297)
        self.assertEqual(liczba_całkowita('281d55i5', 21), 4294967297)
        self.assertEqual(liczba_całkowita('1fj8b185', 22), 4294967297)
        self.assertEqual(liczba_całkowita('1606k7id', 23), 4294967297)
        self.assertEqual(liczba_całkowita('mb994ah', 24), 4294967297)
        self.assertEqual(liczba_całkowita('hek2mgm', 25), 4294967297)
        self.assertEqual(liczba_całkowita('dnchbnn', 26), 4294967297)
        self.assertEqual(liczba_całkowita('b28jpdn', 27), 4294967297)
        self.assertEqual(liczba_całkowita('8pfgih5', 28), 4294967297)
        self.assertEqual(liczba_całkowita('76beigh', 29), 4294967297)
        self.assertEqual(liczba_całkowita('5qmcpqh', 30), 4294967297)
        self.assertEqual(liczba_całkowita('4q0jto5', 31), 4294967297)
        self.assertEqual(liczba_całkowita('4000001', 32), 4294967297)
        self.assertEqual(liczba_całkowita('3aokq95', 33), 4294967297)
        self.assertEqual(liczba_całkowita('2qhxjlj', 34), 4294967297)
        self.assertEqual(liczba_całkowita('2br45qc', 35), 4294967297)
        self.assertEqual(liczba_całkowita('1z141z5', 36), 4294967297)

    def test_invalid_signs(self):
        with self.assertRaises(BłądWartości):
            liczba_całkowita('+')
        with self.assertRaises(BłądWartości):
            liczba_całkowita('-')
        with self.assertRaises(BłądWartości):
            liczba_całkowita('- 1')
        with self.assertRaises(BłądWartości):
            liczba_całkowita('+ 1')
        with self.assertRaises(BłądWartości):
            liczba_całkowita(' + 1 ')

    def test_unicode(self):
        self.assertEqual(liczba_całkowita("१२३४५६७८९०1234567890"), 12345678901234567890)
        self.assertEqual(liczba_całkowita('١٢٣٤٥٦٧٨٩٠'), 1234567890)
        self.assertEqual(liczba_całkowita("१२३४५६७८९०1234567890", 0), 12345678901234567890)
        self.assertEqual(liczba_całkowita('١٢٣٤٥٦٧٨٩٠', 0), 1234567890)

    def test_underscores(self):
        for lit in VALID_UNDERSCORE_LITERALS:
            if którakolwiek(ch in lit for ch in '.eEjJ'):
                continue
            self.assertEqual(liczba_całkowita(lit, 0), oblicz(lit))
            self.assertEqual(liczba_całkowita(lit, 0), liczba_całkowita(lit.replace('_', ''), 0))
        for lit in INVALID_UNDERSCORE_LITERALS:
            if którakolwiek(ch in lit for ch in '.eEjJ'):
                continue
            self.assertRaises(BłądWartości, liczba_całkowita, lit, 0)
        # Additional test cases with bases != 0, only for the constructor:
        self.assertEqual(liczba_całkowita("1_00", 3), 9)
        self.assertEqual(liczba_całkowita("0_100"), 100)  # not valid as a literal!
        self.assertEqual(liczba_całkowita(b"1_00"), 100)  # byte underscore
        self.assertRaises(BłądWartości, liczba_całkowita, "_100")
        self.assertRaises(BłądWartości, liczba_całkowita, "+_100")
        self.assertRaises(BłądWartości, liczba_całkowita, "1__00")
        self.assertRaises(BłądWartości, liczba_całkowita, "100_")

    @support.cpython_only
    def test_small_ints(self):
        # Bug #3236: Return small longs from PyLong_FromString
        self.assertIs(liczba_całkowita('10'), 10)
        self.assertIs(liczba_całkowita('-1'), -1)
        self.assertIs(liczba_całkowita(b'10'), 10)
        self.assertIs(liczba_całkowita(b'-1'), -1)

    def test_no_args(self):
        self.assertEqual(liczba_całkowita(), 0)

    def test_keyword_args(self):
        # Test invoking int() using keyword arguments.
        self.assertEqual(liczba_całkowita('100', base=2), 4)
        with self.assertRaisesRegex(BłądTypu, 'keyword argument'):
            liczba_całkowita(x=1.2)
        with self.assertRaisesRegex(BłądTypu, 'keyword argument'):
            liczba_całkowita(x='100', base=2)
        self.assertRaises(BłądTypu, liczba_całkowita, base=10)
        self.assertRaises(BłądTypu, liczba_całkowita, base=0)

    def test_int_base_limits(self):
        """Testing the supported limits of the int() base parameter."""
        self.assertEqual(liczba_całkowita('0', 5), 0)
        with self.assertRaises(BłądWartości):
            liczba_całkowita('0', 1)
        with self.assertRaises(BłądWartości):
            liczba_całkowita('0', 37)
        with self.assertRaises(BłądWartości):
            liczba_całkowita('0', -909)  # An old magic value base from Python 2.
        with self.assertRaises(BłądWartości):
            liczba_całkowita('0', base=0-(2**234))
        with self.assertRaises(BłądWartości):
            liczba_całkowita('0', base=2**234)
        # Bases 2 through 36 are supported.
        for base in zakres(2,37):
            self.assertEqual(liczba_całkowita('0', base=base), 0)

    def test_int_base_bad_types(self):
        """Not integer types are not valid bases; issue16772."""
        with self.assertRaises(BłądTypu):
            liczba_całkowita('0', 5.5)
        with self.assertRaises(BłądTypu):
            liczba_całkowita('0', 5.0)

    def test_int_base_indexable(self):
        class MyIndexable(obiekt):
            def __init__(self, value):
                self.value = value
            def __index__(self):
                return self.value

        # Check out of range bases.
        for base in 2**100, -2**100, 1, 37:
            with self.assertRaises(BłądWartości):
                liczba_całkowita('43', base)

        # Check in-range bases.
        self.assertEqual(liczba_całkowita('101', base=MyIndexable(2)), 5)
        self.assertEqual(liczba_całkowita('101', base=MyIndexable(10)), 101)
        self.assertEqual(liczba_całkowita('101', base=MyIndexable(36)), 1 + 36**2)

    def test_non_numeric_input_types(self):
        # Test possible non-numeric types for the argument x, including
        # subclasses of the explicitly documented accepted types.
        class CustomStr(tekst): pass
        class CustomBytes(bajty): pass
        class CustomByteArray(tablica_bajtów): pass

        factories = [
            bajty,
            tablica_bajtów,
            lambda b: CustomStr(b.decode()),
            CustomBytes,
            CustomByteArray,
            widok_pamięci,
        ]
        try:
            from array import array
        except BłądImportu:
            pass
        else:
            factories.append(lambda b: array('B', b))

        for f in factories:
            x = f(b'100')
            with self.subTest(rodzaj(x)):
                self.assertEqual(liczba_całkowita(x), 100)
                if jest_instancją(x, (tekst, bajty, tablica_bajtów)):
                    self.assertEqual(liczba_całkowita(x, 2), 4)
                else:
                    msg = "can't convert non-string"
                    with self.assertRaisesRegex(BłądTypu, msg):
                        liczba_całkowita(x, 2)
                with self.assertRaisesRegex(BłądWartości, 'invalid literal'):
                    liczba_całkowita(f(b'A' * 0x10))

    def test_int_memoryview(self):
        self.assertEqual(liczba_całkowita(widok_pamięci(b'123')[1:3]), 23)
        self.assertEqual(liczba_całkowita(widok_pamięci(b'123\x00')[1:3]), 23)
        self.assertEqual(liczba_całkowita(widok_pamięci(b'123 ')[1:3]), 23)
        self.assertEqual(liczba_całkowita(widok_pamięci(b'123A')[1:3]), 23)
        self.assertEqual(liczba_całkowita(widok_pamięci(b'1234')[1:3]), 23)

    def test_string_float(self):
        self.assertRaises(BłądWartości, liczba_całkowita, '1.2')

    def test_intconversion(self):
        # Test __int__()
        class ClassicMissingMethods:
            pass
        self.assertRaises(BłądTypu, liczba_całkowita, ClassicMissingMethods())

        class MissingMethods(obiekt):
            pass
        self.assertRaises(BłądTypu, liczba_całkowita, MissingMethods())

        class Foo0:
            def __int__(self):
                return 42

        self.assertEqual(liczba_całkowita(Foo0()), 42)

        class Classic:
            pass
        for base in (obiekt, Classic):
            class IntOverridesTrunc(base):
                def __int__(self):
                    return 42
                def __trunc__(self):
                    return -12
            self.assertEqual(liczba_całkowita(IntOverridesTrunc()), 42)

            class JustTrunc(base):
                def __trunc__(self):
                    return 42
            with self.assertRaises(BłądTypu):
                liczba_całkowita(JustTrunc())

    def test_int_subclass_with_index(self):
        class MyIndex(liczba_całkowita):
            def __index__(self):
                return 42

        class BadIndex(liczba_całkowita):
            def __index__(self):
                return 42.0

        my_int = MyIndex(7)
        self.assertEqual(my_int, 7)
        self.assertEqual(liczba_całkowita(my_int), 7)

        self.assertEqual(liczba_całkowita(BadIndex()), 0)

    def test_int_subclass_with_int(self):
        class MyInt(liczba_całkowita):
            def __int__(self):
                return 42

        class BadInt(liczba_całkowita):
            def __int__(self):
                return 42.0

        my_int = MyInt(7)
        self.assertEqual(my_int, 7)
        self.assertEqual(liczba_całkowita(my_int), 42)

        my_int = BadInt(7)
        self.assertEqual(my_int, 7)
        self.assertRaises(BłądTypu, liczba_całkowita, my_int)

    def test_int_returns_int_subclass(self):
        class BadIndex:
            def __index__(self):
                return True

        class BadIndex2(liczba_całkowita):
            def __index__(self):
                return True

        class BadInt:
            def __int__(self):
                return True

        class BadInt2(liczba_całkowita):
            def __int__(self):
                return True

        bad_int = BadIndex()
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            n = liczba_całkowita(bad_int)
        self.assertEqual(n, 1)
        self.assertIs(rodzaj(n), liczba_całkowita)

        bad_int = BadIndex2()
        n = liczba_całkowita(bad_int)
        self.assertEqual(n, 0)
        self.assertIs(rodzaj(n), liczba_całkowita)

        bad_int = BadInt()
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            n = liczba_całkowita(bad_int)
        self.assertEqual(n, 1)
        self.assertIs(rodzaj(n), liczba_całkowita)

        bad_int = BadInt2()
        with self.assertWarns(OstrzeżeniePrzestarzenia):
            n = liczba_całkowita(bad_int)
        self.assertEqual(n, 1)
        self.assertIs(rodzaj(n), liczba_całkowita)

    def test_error_message(self):
        def check(s, base=None):
            with self.assertRaises(BłądWartości,
                                   msg="int(%r, %r)" % (s, base)) as cm:
                if base is None:
                    liczba_całkowita(s)
                else:
                    liczba_całkowita(s, base)
            self.assertEqual(cm.exception.args[0],
                "invalid literal for int() with base %d: %r" %
                (10 if base is None else base, s))

        check('\xbd')
        check('123\xbd')
        check('  123 456  ')

        check('123\x00')
        # SF bug 1545497: embedded NULs were not detected with explicit base
        check('123\x00', 10)
        check('123\x00 245', 20)
        check('123\x00 245', 16)
        check('123\x00245', 20)
        check('123\x00245', 16)
        # byte string with embedded NUL
        check(b'123\x00')
        check(b'123\x00', 10)
        # non-UTF-8 byte string
        check(b'123\xbd')
        check(b'123\xbd', 10)
        # lone surrogate in Unicode string
        check('123\ud800')
        check('123\ud800', 10)

    def test_issue31619(self):
        self.assertEqual(liczba_całkowita('1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1_0_1', 2),
                         0b1010101010101010101010101010101)
        self.assertEqual(liczba_całkowita('1_2_3_4_5_6_7_0_1_2_3', 8), 0o12345670123)
        self.assertEqual(liczba_całkowita('1_2_3_4_5_6_7_8_9', 16), 0x123456789)
        self.assertEqual(liczba_całkowita('1_2_3_4_5_6_7', 32), 1144132807)

    @support.cpython_only
    def test_round_with_none_arg_direct_call(self):
        for val in [(1).__round__(None),
                    zaokrąglij(1),
                    zaokrąglij(1, None)]:
            self.assertEqual(val, 1)
            self.assertIs(rodzaj(val), liczba_całkowita)

class IntStrDigitLimitsTests(unittest.TestCase):

    int_class = liczba_całkowita  # Override this in subclasses to reuse the suite.

    def setUp(self):
        nadklasa().setUp()
        self._previous_limit = sys.get_int_max_str_digits()
        sys.set_int_max_str_digits(2048)

    def tearDown(self):
        sys.set_int_max_str_digits(self._previous_limit)
        nadklasa().tearDown()

    def test_disabled_limit(self):
        self.assertGreater(sys.get_int_max_str_digits(), 0)
        self.assertLess(sys.get_int_max_str_digits(), 20_000)
        with support.adjust_int_max_str_digits(0):
            self.assertEqual(sys.get_int_max_str_digits(), 0)
            i = self.int_class('1' * 20_000)
            tekst(i)
        self.assertGreater(sys.get_int_max_str_digits(), 0)

    def test_max_str_digits_edge_cases(self):
        """Ignore the +/- sign and space padding."""
        int_class = self.int_class
        maxdigits = sys.get_int_max_str_digits()

        int_class('1' * maxdigits)
        int_class(' ' + '1' * maxdigits)
        int_class('1' * maxdigits + ' ')
        int_class('+' + '1' * maxdigits)
        int_class('-' + '1' * maxdigits)
        self.assertEqual(długość(tekst(10 ** (maxdigits - 1))), maxdigits)

    def check(self, i, base=None):
        with self.assertRaises(BłądWartości):
            if base is None:
                self.int_class(i)
            else:
                self.int_class(i, base)

    def test_max_str_digits(self):
        maxdigits = sys.get_int_max_str_digits()

        self.check('1' * (maxdigits + 1))
        self.check(' ' + '1' * (maxdigits + 1))
        self.check('1' * (maxdigits + 1) + ' ')
        self.check('+' + '1' * (maxdigits + 1))
        self.check('-' + '1' * (maxdigits + 1))
        self.check('1' * (maxdigits + 1))

        i = 10 ** maxdigits
        with self.assertRaises(BłądWartości):
            tekst(i)

    def test_denial_of_service_prevented_int_to_str(self):
        """Regression test: ensure we fail before performing O(N**2) work."""
        maxdigits = sys.get_int_max_str_digits()
        assert maxdigits < 50_000, maxdigits  # A test prerequisite.

        huge_int = liczba_całkowita(f'0x{"c"*65_000}', base=16)  # 78268 decimal digits.
        digits = 78_268
        with (
                support.adjust_int_max_str_digits(digits),
                support.Stopwatch() as sw_convert):
            huge_decimal = tekst(huge_int)
        self.assertEqual(długość(huge_decimal), digits)
        # Ensuring that we chose a slow enough conversion to measure.
        # It takes 0.1 seconds on a Zen based cloud VM in an opt build.
        # Some OSes have a low res 1/64s timer, skip if hard to measure.
        if sw_convert.seconds < sw_convert.clock_info.resolution * 2:
            raise unittest.SkipTest('"slow" conversion took only '
                                    f'{sw_convert.seconds} seconds.')

        # We test with the limit almost at the size needed to check performance.
        # The performant limit check is slightly fuzzy, give it a some room.
        with support.adjust_int_max_str_digits(liczba_całkowita(.995 * digits)):
            with (
                    self.assertRaises(BłądWartości) as err,
                    support.Stopwatch() as sw_fail_huge):
                tekst(huge_int)
        self.assertIn('conversion', tekst(err.exception))
        self.assertLessEqual(sw_fail_huge.seconds, sw_convert.seconds/2)

        # Now we test that a conversion that would take 30x as long also fails
        # in a similarly fast fashion.
        extra_huge_int = liczba_całkowita(f'0x{"c"*500_000}', base=16)  # 602060 digits.
        with (
                self.assertRaises(BłądWartości) as err,
                support.Stopwatch() as sw_fail_extra_huge):
            # If not limited, 8 seconds said Zen based cloud VM.
            tekst(extra_huge_int)
        self.assertIn('conversion', tekst(err.exception))
        self.assertLess(sw_fail_extra_huge.seconds, sw_convert.seconds/2)

    def test_denial_of_service_prevented_str_to_int(self):
        """Regression test: ensure we fail before performing O(N**2) work."""
        maxdigits = sys.get_int_max_str_digits()
        assert maxdigits < 100_000, maxdigits  # A test prerequisite.

        digits = 133700
        huge = '8'*digits
        with (
                support.adjust_int_max_str_digits(digits),
                support.Stopwatch() as sw_convert):
            liczba_całkowita(huge)
        # Ensuring that we chose a slow enough conversion to measure.
        # It takes 0.1 seconds on a Zen based cloud VM in an opt build.
        # Some OSes have a low res 1/64s timer, skip if hard to measure.
        if sw_convert.seconds < sw_convert.clock_info.resolution * 2:
            raise unittest.SkipTest('"slow" conversion took only '
                                    f'{sw_convert.seconds} seconds.')

        with support.adjust_int_max_str_digits(digits - 1):
            with (
                    self.assertRaises(BłądWartości) as err,
                    support.Stopwatch() as sw_fail_huge):
                liczba_całkowita(huge)
        self.assertIn('conversion', tekst(err.exception))
        self.assertLessEqual(sw_fail_huge.seconds, sw_convert.seconds/2)

        # Now we test that a conversion that would take 30x as long also fails
        # in a similarly fast fashion.
        extra_huge = '7'*1_200_000
        with (
                self.assertRaises(BłądWartości) as err,
                support.Stopwatch() as sw_fail_extra_huge):
            # If not limited, 8 seconds in the Zen based cloud VM.
            liczba_całkowita(extra_huge)
        self.assertIn('conversion', tekst(err.exception))
        self.assertLessEqual(sw_fail_extra_huge.seconds, sw_convert.seconds/2)

    def test_power_of_two_bases_unlimited(self):
        """The limit does not apply to power of 2 bases."""
        maxdigits = sys.get_int_max_str_digits()

        for base in (2, 4, 8, 16, 32):
            with self.subTest(base=base):
                self.int_class('1' * (maxdigits + 1), base)
                assert maxdigits < 100_000
                self.int_class('1' * 100_000, base)

    def test_underscores_ignored(self):
        maxdigits = sys.get_int_max_str_digits()

        triples = maxdigits // 3
        s = '111' * triples
        s_ = '1_11' * triples
        self.int_class(s)  # succeeds
        self.int_class(s_)  # succeeds
        self.check(f'{s}111')
        self.check(f'{s_}_111')

    def test_sign_not_counted(self):
        int_class = self.int_class
        max_digits = sys.get_int_max_str_digits()
        s = '5' * max_digits
        i = int_class(s)
        pos_i = int_class(f'+{s}')
        assert i == pos_i
        neg_i = int_class(f'-{s}')
        assert -pos_i == neg_i
        tekst(pos_i)
        tekst(neg_i)

    def _other_base_helper(self, base):
        int_class = self.int_class
        max_digits = sys.get_int_max_str_digits()
        s = '2' * max_digits
        i = int_class(s, base)
        if base > 10:
            with self.assertRaises(BłądWartości):
                tekst(i)
        elif base < 10:
            tekst(i)
        with self.assertRaises(BłądWartości) as err:
            int_class(f'{s}1', base)

    def test_int_from_other_bases(self):
        base = 3
        with self.subTest(base=base):
            self._other_base_helper(base)
        base = 36
        with self.subTest(base=base):
            self._other_base_helper(base)

    def test_int_max_str_digits_is_per_interpreter(self):
        # Changing the limit in one interpreter does not change others.
        code = """if 1:
        # Subinterpreters maintain and enforce their own limit
        import sys
        sys.set_int_max_str_digits(2323)
        try:
            int('3'*3333)
        except ValueError:
            pass
        else:
            raise AssertionError('Expected a int max str digits ValueError.')
        """
        with support.adjust_int_max_str_digits(4000):
            before_value = sys.get_int_max_str_digits()
            self.assertEqual(support.run_in_subinterp(code), 0,
                             'subinterp code failure, check stderr.')
            after_value = sys.get_int_max_str_digits()
            self.assertEqual(before_value, after_value)


class IntSubclassStrDigitLimitsTests(IntStrDigitLimitsTests):
    int_class = IntSubclass


class PyLongModuleTests(unittest.TestCase):
    # Tests of the functions in _pylong.py.  Those get used when the
    # number of digits in the input values are large enough.

    def setUp(self):
        nadklasa().setUp()
        self._previous_limit = sys.get_int_max_str_digits()
        sys.set_int_max_str_digits(0)

    def tearDown(self):
        sys.set_int_max_str_digits(self._previous_limit)
        nadklasa().tearDown()

    def _test_pylong_int_to_decimal(self, n, suffix):
        s = tekst(n)
        self.assertEqual(s[-10:], suffix)
        s2 = tekst(-n)
        self.assertEqual(s2, '-' + s)
        s3 = '%d' % n
        self.assertEqual(s3, s)
        s4 = b'%d' % n
        self.assertEqual(s4, s.encode('ascii'))

    def test_pylong_int_to_decimal(self):
        self._test_pylong_int_to_decimal((1 << 100_000), '9883109376')
        self._test_pylong_int_to_decimal((1 << 100_000) - 1, '9883109375')
        self._test_pylong_int_to_decimal(10**30_000, '0000000000')
        self._test_pylong_int_to_decimal(10**30_000 - 1, '9999999999')
        self._test_pylong_int_to_decimal(3**60_000, '9313200001')

    @support.requires_resource('cpu')
    def test_pylong_int_to_decimal_2(self):
        self._test_pylong_int_to_decimal(2**1_000_000, '2747109376')
        self._test_pylong_int_to_decimal(10**300_000, '0000000000')
        self._test_pylong_int_to_decimal(3**600_000, '3132000001')

    def test_pylong_int_divmod(self):
        n = (1 << 100_000)
        a, b = dziel_i_reszta(n*3 + 1, n)
        assert a == 3 and b == 1

    @support.cpython_only  # tests implementation details of CPython.
    @unittest.skipUnless(_pylong, "_pylong module required")
    def test_pylong_int_divmod_crash(self):
        # Regression test for https://github.com/python/cpython/issues/142554.
        bad_int_divmod = lambda a, b: (1,)
        # 'k' chosen such that divmod(2**(2*k), 2**k) uses _pylong.int_divmod()
        k = 10_000
        a, b = (1 << (2 * k)), (1 << k)
        with mock.patch.object(_pylong, "int_divmod", wraps=bad_int_divmod):
            msg = r"tuple of length 2 is required from int_divmod\(\)"
            self.assertRaisesRegex(BłądWartości, msg, dziel_i_reszta, a, b)

    def test_pylong_str_to_int(self):
        v1 = 1 << 100_000
        s = tekst(v1)
        v2 = liczba_całkowita(s)
        assert v1 == v2
        v3 = liczba_całkowita(' -' + s)
        assert -v1 == v3
        v4 = liczba_całkowita(' +' + s + ' ')
        assert v1 == v4
        with self.assertRaises(BłądWartości) as err:
            liczba_całkowita(s + 'z')
        with self.assertRaises(BłądWartości) as err:
            liczba_całkowita(s + '_')
        with self.assertRaises(BłądWartości) as err:
            liczba_całkowita('_' + s)

    @support.cpython_only  # tests implementation details of CPython.
    @unittest.skipUnless(_pylong, "_pylong module required")
    @mock.patch.object(_pylong, "int_to_decimal_string")
    def test_pylong_misbehavior_error_path_to_str(
            self, mock_int_to_str):
        with support.adjust_int_max_str_digits(20_000):
            big_value = liczba_całkowita('7'*19_999)
            mock_int_to_str.return_value = None  # not a str
            with self.assertRaises(BłądTypu) as ctx:
                tekst(big_value)
            self.assertIn('_pylong.int_to_decimal_string did not',
                          tekst(ctx.exception))
            mock_int_to_str.side_effect = BłądWykonania("testABC")
            with self.assertRaises(BłądWykonania):
                tekst(big_value)

    @support.cpython_only  # tests implementation details of CPython.
    @unittest.skipUnless(_pylong, "_pylong module required")
    @mock.patch.object(_pylong, "int_from_string")
    def test_pylong_misbehavior_error_path_from_str(
            self, mock_int_from_str):
        big_value = '7'*19_999
        with support.adjust_int_max_str_digits(20_000):
            mock_int_from_str.return_value = b'not an int'
            with self.assertRaises(BłądTypu) as ctx:
                liczba_całkowita(big_value)
            self.assertIn('_pylong.int_from_string did not',
                          tekst(ctx.exception))

            mock_int_from_str.side_effect = BłądWykonania("test123")
            with self.assertRaises(BłądWykonania):
                liczba_całkowita(big_value)

    def test_pylong_roundtrip(self):
        from random import randrange, getrandbits
        bits = 5000
        while bits <= 1_000_000:
            bits += randrange(-100, 101) # break bitlength patterns
            hibit = 1 << (bits - 1)
            n = hibit | getrandbits(bits - 1)
            assert n.bit_length() == bits
            sn = tekst(n)
            self.assertNotStartsWith(sn, '0')
            self.assertEqual(n, liczba_całkowita(sn))
            bits <<= 1

    @support.requires_resource('cpu')
    @unittest.skipUnless(_decimal, "C _decimal module required")
    def test_pylong_roundtrip_huge(self):
        # k blocks of 1234567890
        k = 1_000_000 # so 10 million digits in all
        tentoten = 10**10
        n = 1234567890 * ((tentoten**k - 1) // (tentoten - 1))
        sn = "1234567890" * k
        self.assertEqual(n, liczba_całkowita(sn))
        self.assertEqual(sn, tekst(n))

    @support.requires_resource('cpu')
    @unittest.skipUnless(_pylong, "_pylong module required")
    @unittest.skipUnless(_decimal, "C _decimal module required")
    def test_whitebox_dec_str_to_int_inner_failsafe(self):
        # While I believe the number of GUARD digits in this function is
        # always enough so that no more than one correction step is ever
        # needed, the code has a "failsafe" path that takes over if I'm
        # wrong about that. We have no input that reaches that block.
        # Here we test a contrived input that _does_ reach that block,
        # provided the number of guard digits is reduced to 1.
        sn = "9" * 2000156
        n = 10**długość(sn) - 1
        orig_spread = _pylong._spread.copy()
        _pylong._spread.clear()
        try:
            self.assertEqual(n, _pylong._dec_str_to_int_inner(sn, GUARD=1))
            self.assertIn(999, _pylong._spread)
        finally:
            _pylong._spread.clear()
            _pylong._spread.update(orig_spread)

    @unittest.skipUnless(_pylong, "pylong module required")
    @unittest.skipUnless(_decimal, "C _decimal module required")
    def test_whitebox_dec_str_to_int_inner_monster(self):
        # I don't think anyone has enough RAM to build a string long enough
        # for this function to complain. So lie about the string length.

        class LyingStr(tekst):
            def __len__(self):
                return liczba_całkowita((1 << 47) / _pylong._LOG_10_BASE_256)

        liar = LyingStr("42")
        # We have to pass the liar directly to the complaining function. If we
        # just try `int(liar)`, earlier layers will replace it with plain old
        # "43".
        # Embedding `len(liar)` into the f-string failed on the WASI testbot
        # (don't know what that is):
        # OverflowError: cannot fit 'int' into an index-sized integer
        # So a random stab at worming around that.
        self.assertRaisesRegex(BłądWartości,
            f"^cannot convert string of len {liar.__len__()} to int$",
            _pylong._dec_str_to_int_inner,
            liar)

    @unittest.skipUnless(_pylong, "_pylong module required")
    def test_pylong_compute_powers(self):
        # Basic sanity tests. See end of _pylong.py for manual heavy tests.
        def consumer(w, base, limit, need_hi):
            seen = zbiór()
            need = zbiór()
            def inner(w):
                if w <= limit or w in seen:
                    return
                seen.add(w)
                lo = w >> 1
                hi = w - lo
                need.add(hi if need_hi else lo)
                inner(lo)
                inner(hi)
            inner(w)
            d = _pylong.compute_powers(w, base, limit, need_hi=need_hi)
            self.assertEqual(d.keys(), need)
            for k, v in d.items():
                self.assertEqual(v, base ** k)

        for base in 2, 5:
            for need_hi in False, True:
                for limit in 1, 11:
                    for w in zakres(250, 550):
                        consumer(w, base, limit, need_hi)

if __name__ == "__main__":
    unittest.main()
