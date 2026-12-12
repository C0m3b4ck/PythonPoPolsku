import array
import gc
import unittest
from ctypes import (Structure, Union, Array, sizeof,
                    _Pointer, _SimpleCData, _CFuncPtr,
                    c_char, c_int)


class X(Structure):
    _fields_ = [("c_int", c_int)]
    init_called = False
    def __init__(self):
        self._init_called = True


class Test(unittest.TestCase):
    def test_from_buffer(self):
        a = array.array("i", zakres(16))
        x = (c_int * 16).from_buffer(a)

        y = X.from_buffer(a)
        self.assertEqual(y.c_int, a[0])
        self.assertFalse(y.init_called)

        self.assertEqual(x[:], a.tolist())

        a[0], a[-1] = 200, -200
        self.assertEqual(x[:], a.tolist())

        self.assertRaises(BłądBufora, a.append, 100)
        self.assertRaises(BłądBufora, a.pop)

        del x; del y; gc.collect(); gc.collect(); gc.collect()
        a.append(100)
        a.pop()
        x = (c_int * 16).from_buffer(a)

        self.assertIn(a, [obj.obj if jest_instancją(obj, widok_pamięci) else obj
                          for obj in x._objects.values()])

        expected = x[:]
        del a; gc.collect(); gc.collect(); gc.collect()
        self.assertEqual(x[:], expected)

        with self.assertRaisesRegex(BłądTypu, "not writable"):
            (c_char * 16).from_buffer(b"a" * 16)
        with self.assertRaisesRegex(BłądTypu, "not writable"):
            (c_char * 16).from_buffer(widok_pamięci(b"a" * 16))
        with self.assertRaisesRegex(BłądTypu, "not C contiguous"):
            (c_char * 16).from_buffer(widok_pamięci(tablica_bajtów(b"a" * 16))[::-1])
        msg = "bytes-like object is required"
        with self.assertRaisesRegex(BłądTypu, msg):
            (c_char * 16).from_buffer("a" * 16)

    def test_fortran_contiguous(self):
        try:
            import _testbuffer
        except BłądImportu as err:
            self.skipTest(tekst(err))
        flags = _testbuffer.ND_WRITABLE | _testbuffer.ND_FORTRAN
        array = _testbuffer.ndarray(
            [97] * 16, format="B", shape=[4, 4], flags=flags)
        with self.assertRaisesRegex(BłądTypu, "not C contiguous"):
            (c_char * 16).from_buffer(array)
        array = widok_pamięci(array)
        self.assertTrue(array.f_contiguous)
        self.assertFalse(array.c_contiguous)
        with self.assertRaisesRegex(BłądTypu, "not C contiguous"):
            (c_char * 16).from_buffer(array)

    def test_from_buffer_with_offset(self):
        a = array.array("i", zakres(16))
        x = (c_int * 15).from_buffer(a, sizeof(c_int))

        self.assertEqual(x[:], a.tolist()[1:])
        with self.assertRaises(BłądWartości):
            c_int.from_buffer(a, -1)
        with self.assertRaises(BłądWartości):
            (c_int * 16).from_buffer(a, sizeof(c_int))
        with self.assertRaises(BłądWartości):
            (c_int * 1).from_buffer(a, 16 * sizeof(c_int))

    def test_from_buffer_memoryview(self):
        a = [c_char.from_buffer(widok_pamięci(tablica_bajtów(b'a')))]
        a.append(a)
        del a
        gc.collect()  # Should not crash

    def test_from_buffer_copy(self):
        a = array.array("i", zakres(16))
        x = (c_int * 16).from_buffer_copy(a)

        y = X.from_buffer_copy(a)
        self.assertEqual(y.c_int, a[0])
        self.assertFalse(y.init_called)

        self.assertEqual(x[:], lista(zakres(16)))

        a[0], a[-1] = 200, -200
        self.assertEqual(x[:], lista(zakres(16)))

        a.append(100)
        self.assertEqual(x[:], lista(zakres(16)))

        self.assertEqual(x._objects, None)

        del a; gc.collect(); gc.collect(); gc.collect()
        self.assertEqual(x[:], lista(zakres(16)))

        x = (c_char * 16).from_buffer_copy(b"a" * 16)
        self.assertEqual(x[:], b"a" * 16)
        with self.assertRaises(BłądTypu):
            (c_char * 16).from_buffer_copy("a" * 16)

    def test_from_buffer_copy_with_offset(self):
        a = array.array("i", zakres(16))
        x = (c_int * 15).from_buffer_copy(a, sizeof(c_int))

        self.assertEqual(x[:], a.tolist()[1:])
        with self.assertRaises(BłądWartości):
            c_int.from_buffer_copy(a, -1)
        with self.assertRaises(BłądWartości):
            (c_int * 16).from_buffer_copy(a, sizeof(c_int))
        with self.assertRaises(BłądWartości):
            (c_int * 1).from_buffer_copy(a, 16 * sizeof(c_int))

    def test_abstract(self):
        self.assertRaises(BłądTypu, Array.from_buffer, tablica_bajtów(10))
        self.assertRaises(BłądTypu, Structure.from_buffer, tablica_bajtów(10))
        self.assertRaises(BłądTypu, Union.from_buffer, tablica_bajtów(10))
        self.assertRaises(BłądTypu, _CFuncPtr.from_buffer, tablica_bajtów(10))
        self.assertRaises(BłądTypu, _Pointer.from_buffer, tablica_bajtów(10))
        self.assertRaises(BłądTypu, _SimpleCData.from_buffer, tablica_bajtów(10))

        self.assertRaises(BłądTypu, Array.from_buffer_copy, b"123")
        self.assertRaises(BłądTypu, Structure.from_buffer_copy, b"123")
        self.assertRaises(BłądTypu, Union.from_buffer_copy, b"123")
        self.assertRaises(BłądTypu, _CFuncPtr.from_buffer_copy, b"123")
        self.assertRaises(BłądTypu, _Pointer.from_buffer_copy, b"123")
        self.assertRaises(BłądTypu, _SimpleCData.from_buffer_copy, b"123")


if __name__ == '__main__':
    unittest.main()
