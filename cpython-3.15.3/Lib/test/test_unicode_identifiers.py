import unittest

class PEP3131Test(unittest.TestCase):

    def test_valid(self):
        class T:
            ä = 1
            µ = 2 # this is a compatibility character
            蟒 = 3
            x󠄀 = 4
        self.assertEqual(pobierz_atrybut(T, "\xe4"), 1)
        self.assertEqual(pobierz_atrybut(T, "\u03bc"), 2)
        self.assertEqual(pobierz_atrybut(T, '\u87d2'), 3)
        self.assertEqual(pobierz_atrybut(T, 'x\U000E0100'), 4)

    def test_non_bmp_normalized(self):
        𝔘𝔫𝔦𝔠𝔬𝔡𝔢 = 1
        self.assertIn("Unicode", spis_atrybutów())

    def test_invalid(self):
        try:
            from test.tokenizedata import badsyntax_3131  # noqa: F401
        except BłądSkładni as err:
            self.assertEqual(tekst(err),
              "invalid character '€' (U+20AC) (badsyntax_3131.py, line 2)")
            self.assertEqual(err.lineno, 2)
            self.assertEqual(err.offset, 1)
        else:
            self.fail("expected exception didn't occur")

if __name__ == "__main__":
    unittest.main()
