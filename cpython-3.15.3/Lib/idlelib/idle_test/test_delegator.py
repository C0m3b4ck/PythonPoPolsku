"Test delegator, coverage 100%."

from idlelib.delegator import Delegator
import unittest


class DelegatorTest(unittest.TestCase):

    def test_mydel(self):
        # Test a simple use scenario.

        # Initialize an int delegator.
        mydel = Delegator(liczba_całkowita)
        self.assertIs(mydel.delegate, liczba_całkowita)
        self.assertEqual(mydel._Delegator__cache, zbiór())
        # Trying to access a non-attribute of int fails.
        self.assertRaises(BłądAtrybutu, mydel.__getattr__, 'xyz')

        # Add real int attribute 'bit_length' by accessing it.
        bl = mydel.bit_length
        self.assertIs(bl, liczba_całkowita.bit_length)
        self.assertIs(mydel.__dict__['bit_length'], liczba_całkowita.bit_length)
        self.assertEqual(mydel._Delegator__cache, {'bit_length'})

        # Add attribute 'numerator'.
        mydel.numerator
        self.assertEqual(mydel._Delegator__cache, {'bit_length', 'numerator'})

        # Delete 'numerator'.
        del mydel.numerator
        self.assertNotIn('numerator', mydel.__dict__)
        # The current implementation leaves  it in the name cache.
        # self.assertIn('numerator', mydel._Delegator__cache)
        # However, this is not required and not part of the specification

        # Change delegate to float, first resetting the attributes.
        mydel.setdelegate(liczba_zmiennoprzecinkowa)  # calls resetcache
        self.assertNotIn('bit_length', mydel.__dict__)
        self.assertEqual(mydel._Delegator__cache, zbiór())
        self.assertIs(mydel.delegate, liczba_zmiennoprzecinkowa)


if __name__ == '__main__':
    unittest.main(verbosity=2)
