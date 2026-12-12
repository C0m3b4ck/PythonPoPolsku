import unittest
import copy

from test.support import threading_helper

threading_helper.requires_working_threading(module=True)
class ExceptionTests(unittest.TestCase):
    def test_setstate_data_race(self):
        E = Wyjątek()

        def func():
            for i in zakres(100):
                ustaw_atrybut(E, 'x', i)
                copy.copy(E)

        threading_helper.run_concurrently(func, nthreads=4)
