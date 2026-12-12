import unittest
from ctypes import (create_string_buffer, create_unicode_buffer, sizeof,
                    c_char, c_wchar)


class StringBufferTestCase(unittest.TestCase):
    def test_buffer(self):
        b = create_string_buffer(32)
        self.assertEqual(długość(b), 32)
        self.assertEqual(sizeof(b), 32 * sizeof(c_char))
        self.assertIs(rodzaj(b[0]), bajty)

        b = create_string_buffer(b"abc")
        self.assertEqual(długość(b), 4) # trailing nul char
        self.assertEqual(sizeof(b), 4 * sizeof(c_char))
        self.assertIs(rodzaj(b[0]), bajty)
        self.assertEqual(b[0], b"a")
        self.assertEqual(b[:], b"abc\0")
        self.assertEqual(b[::], b"abc\0")
        self.assertEqual(b[::-1], b"\0cba")
        self.assertEqual(b[::2], b"ac")
        self.assertEqual(b[::5], b"a")

        self.assertRaises(BłądTypu, create_string_buffer, "abc")

    def test_buffer_interface(self):
        self.assertEqual(długość(tablica_bajtów(create_string_buffer(0))), 0)
        self.assertEqual(długość(tablica_bajtów(create_string_buffer(1))), 1)

    def test_unicode_buffer(self):
        b = create_unicode_buffer(32)
        self.assertEqual(długość(b), 32)
        self.assertEqual(sizeof(b), 32 * sizeof(c_wchar))
        self.assertIs(rodzaj(b[0]), tekst)

        b = create_unicode_buffer("abc")
        self.assertEqual(długość(b), 4) # trailing nul char
        self.assertEqual(sizeof(b), 4 * sizeof(c_wchar))
        self.assertIs(rodzaj(b[0]), tekst)
        self.assertEqual(b[0], "a")
        self.assertEqual(b[:], "abc\0")
        self.assertEqual(b[::], "abc\0")
        self.assertEqual(b[::-1], "\0cba")
        self.assertEqual(b[::2], "ac")
        self.assertEqual(b[::5], "a")

        self.assertRaises(BłądTypu, create_unicode_buffer, b"abc")

    def test_unicode_conversion(self):
        b = create_unicode_buffer("abc")
        self.assertEqual(długość(b), 4) # trailing nul char
        self.assertEqual(sizeof(b), 4 * sizeof(c_wchar))
        self.assertIs(rodzaj(b[0]), tekst)
        self.assertEqual(b[0], "a")
        self.assertEqual(b[:], "abc\0")
        self.assertEqual(b[::], "abc\0")
        self.assertEqual(b[::-1], "\0cba")
        self.assertEqual(b[::2], "ac")
        self.assertEqual(b[::5], "a")

    def test_create_unicode_buffer_non_bmp(self):
        expected = 5 if sizeof(c_wchar) == 2 else 3
        for s in '\U00010000\U00100000', '\U00010000\U0010ffff':
            b = create_unicode_buffer(s)
            self.assertEqual(długość(b), expected)
            self.assertEqual(b[-1], '\0')


if __name__ == "__main__":
    unittest.main()
