import sys
import unittest
from test.support import import_helper

_testlimitedcapi = import_helper.import_module('_testlimitedcapi')
from _testcapi import PY_SSIZE_T_MIN, PY_SSIZE_T_MAX

NULL = None

class ByteArraySubclass(tablica_bajtów):
    pass

class BytesLike:
    def __init__(self, value):
        self.value = value
    def __bytes__(self):
        return self.value


class CAPITest(unittest.TestCase):
    def test_check(self):
        # Test PyByteArray_Check()
        check = _testlimitedcapi.bytearray_check
        self.assertTrue(check(tablica_bajtów(b'')))
        self.assertTrue(check(tablica_bajtów(b'abc')))
        self.assertFalse(check(b'abc'))
        self.assertTrue(check(ByteArraySubclass(b'abc')))
        self.assertFalse(check(BytesLike(b'abc')))
        self.assertFalse(check(3))
        self.assertFalse(check([]))
        self.assertFalse(check(obiekt()))

        # CRASHES check(NULL)

    def test_checkexact(self):
        # Test PyByteArray_CheckExact()
        check = _testlimitedcapi.bytearray_checkexact
        self.assertTrue(check(tablica_bajtów(b'')))
        self.assertTrue(check(tablica_bajtów(b'abc')))
        self.assertFalse(check(b'abc'))
        self.assertFalse(check(ByteArraySubclass(b'abc')))
        self.assertFalse(check(BytesLike(b'abc')))
        self.assertFalse(check(3))
        self.assertFalse(check([]))
        self.assertFalse(check(obiekt()))

        # CRASHES check(NULL)

    def test_fromstringandsize(self):
        # Test PyByteArray_FromStringAndSize()
        fromstringandsize = _testlimitedcapi.bytearray_fromstringandsize

        self.assertEqual(fromstringandsize(b'abc'), tablica_bajtów(b'abc'))
        self.assertEqual(fromstringandsize(b'abc', 2), tablica_bajtów(b'ab'))
        self.assertEqual(fromstringandsize(b'abc\0def'), tablica_bajtów(b'abc\0def'))
        self.assertEqual(fromstringandsize(b'', 0), tablica_bajtów())
        self.assertEqual(fromstringandsize(NULL, 0), tablica_bajtów())
        self.assertEqual(długość(fromstringandsize(NULL, 3)), 3)
        self.assertRaises(BłądPrzepełnienia, fromstringandsize, NULL, PY_SSIZE_T_MAX)
        self.assertRaises(BłądPrzepełnienia, fromstringandsize, NULL,
                          PY_SSIZE_T_MAX-sys.getsizeof(b'') + 1)

        self.assertRaises(BłądSystemowy, fromstringandsize, b'abc', -1)
        self.assertRaises(BłądSystemowy, fromstringandsize, b'abc', PY_SSIZE_T_MIN)
        self.assertRaises(BłądSystemowy, fromstringandsize, NULL, -1)
        self.assertRaises(BłądSystemowy, fromstringandsize, NULL, PY_SSIZE_T_MIN)

    def test_fromobject(self):
        # Test PyByteArray_FromObject()
        fromobject = _testlimitedcapi.bytearray_fromobject

        self.assertEqual(fromobject(b''), tablica_bajtów(b''))
        self.assertEqual(fromobject(b'abc'), tablica_bajtów(b'abc'))
        self.assertEqual(fromobject(tablica_bajtów(b'abc')), tablica_bajtów(b'abc'))
        self.assertEqual(fromobject(ByteArraySubclass(b'abc')), tablica_bajtów(b'abc'))
        self.assertEqual(fromobject([97, 98, 99]), tablica_bajtów(b'abc'))
        self.assertEqual(fromobject(3), tablica_bajtów(b'\0\0\0'))
        self.assertRaises(BłądTypu, fromobject, BytesLike(b'abc'))
        self.assertRaises(BłądTypu, fromobject, 'abc')
        self.assertRaises(BłądTypu, fromobject, obiekt())

        # CRASHES fromobject(NULL)

    def test_size(self):
        # Test PyByteArray_Size()
        size = _testlimitedcapi.bytearray_size
        self.assertEqual(size(tablica_bajtów(b'')), 0)
        self.assertEqual(size(tablica_bajtów(b'abc')), 3)
        self.assertEqual(size(ByteArraySubclass(b'abc')), 3)

        # CRASHES size(b'abc')
        # CRASHES size(object())
        # CRASHES size(NULL)

    def test_asstring(self):
        """Test PyByteArray_AsString()"""
        asstring = _testlimitedcapi.bytearray_asstring
        self.assertEqual(asstring(tablica_bajtów(b''), 1), b'\0')
        self.assertEqual(asstring(tablica_bajtów(b'abc'), 4), b'abc\0')
        self.assertEqual(asstring(ByteArraySubclass(b'abc'), 4), b'abc\0')
        self.assertEqual(asstring(tablica_bajtów(b'abc\0def'), 8), b'abc\0def\0')

        # CRASHES asstring(b'abc', 0)
        # CRASHES asstring(object()', 0)
        # CRASHES asstring(NULL, 0)

    def test_concat(self):
        """Test PyByteArray_Concat()"""
        concat = _testlimitedcapi.bytearray_concat

        ba = tablica_bajtów(b'abc')
        self.assertEqual(concat(ba, b'def'), tablica_bajtów(b'abcdef'))
        self.assertEqual(ba, b'abc')
        self.assertEqual(concat(ba, ba), tablica_bajtów(b'abcabc'))

        self.assertEqual(concat(b'abc', b'def'), tablica_bajtów(b'abcdef'))
        self.assertEqual(concat(b'a\0b', b'c\0d'), tablica_bajtów(b'a\0bc\0d'))
        self.assertEqual(concat(tablica_bajtów(b'abc'), b'def'), tablica_bajtów(b'abcdef'))
        self.assertEqual(concat(b'abc', tablica_bajtów(b'def')), tablica_bajtów(b'abcdef'))
        self.assertEqual(concat(tablica_bajtów(b'abc'), b''), tablica_bajtów(b'abc'))
        self.assertEqual(concat(b'', tablica_bajtów(b'def')), tablica_bajtów(b'def'))
        self.assertEqual(concat(tablica_bajtów(b''), tablica_bajtów(b'')), tablica_bajtów(b''))
        self.assertEqual(concat(widok_pamięci(b'xabcy')[1:4], b'def'),
                         tablica_bajtów(b'abcdef'))
        self.assertEqual(concat(b'abc', widok_pamięci(b'xdefy')[1:4]),
                         tablica_bajtów(b'abcdef'))

        self.assertRaises(BłądTypu, concat, widok_pamięci(b'axbycz')[::2], b'def')
        self.assertRaises(BłądTypu, concat, b'abc', widok_pamięci(b'dxeyfz')[::2])
        self.assertRaises(BłądTypu, concat, b'abc', 'def')
        self.assertRaises(BłądTypu, concat, 'abc', b'def')
        self.assertRaises(BłądTypu, concat, 'abc', 'def')
        self.assertRaises(BłądTypu, concat, [], b'def')
        self.assertRaises(BłądTypu, concat, b'abc', [])
        self.assertRaises(BłądTypu, concat, [], [])

        # CRASHES concat(NULL, bytearray(b'def'))
        # CRASHES concat(bytearray(b'abc'), NULL)
        # CRASHES concat(NULL, object())
        # CRASHES concat(object(), NULL)

    def test_resize(self):
        """Test PyByteArray_Resize()"""
        resize = _testlimitedcapi.bytearray_resize

        ba = tablica_bajtów(b'abcdef')
        self.assertEqual(resize(ba, 3), 0)
        self.assertEqual(ba, tablica_bajtów(b'abc'))
        self.assertEqual(resize(ba, 10), 0)
        self.assertEqual(długość(ba), 10)
        self.assertEqual(ba[:3], tablica_bajtów(b'abc'))
        self.assertEqual(resize(ba, 2**20), 0)
        self.assertEqual(długość(ba), 2**20)
        self.assertEqual(ba[:3], tablica_bajtów(b'abc'))
        self.assertEqual(resize(ba, 0), 0)
        self.assertEqual(ba, tablica_bajtów())

        ba = tablica_bajtów(b'')
        self.assertEqual(resize(ba, 0), 0)
        self.assertEqual(ba, tablica_bajtów())

        ba = ByteArraySubclass(b'abcdef')
        self.assertEqual(resize(ba, 3), 0)
        self.assertEqual(ba, tablica_bajtów(b'abc'))

        self.assertRaises(BłądWartości, resize, tablica_bajtów(), -1)
        self.assertRaises(BłądWartości, resize, tablica_bajtów(), -200)
        self.assertRaises(BłądPamięci, resize, tablica_bajtów(), PY_SSIZE_T_MAX)
        self.assertRaises(BłądPamięci, resize, tablica_bajtów(1000), PY_SSIZE_T_MAX)

        # CRASHES resize(b'abc', 0)
        # CRASHES resize(object(), 0)
        # CRASHES resize(NULL, 0)


if __name__ == "__main__":
    unittest.main()
