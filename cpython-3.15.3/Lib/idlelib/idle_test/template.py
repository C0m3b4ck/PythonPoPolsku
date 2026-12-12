"Test , coverage %."

from idlelib import zzdummy  # Replace with the module to test.
import unittest
from test.support import requires
from tkinter import Tk


class Test(unittest.TestCase):

    @metoda_klasowa
    def setUpClass(cls):
        requires('gui')
        cls.root = Tk()
        cls.root.withdraw()

    @metoda_klasowa
    def tearDownClass(cls):
        cls.root.update_idletasks()
##        for id in cls.root.after_info():
##            cls.root.after_cancel(id)  # Need for EditorWindow.
        cls.root.destroy()
        del cls.root

    @unittest.skip('Dummy test')
    def test_init(self):
        self.assertTrue(True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
