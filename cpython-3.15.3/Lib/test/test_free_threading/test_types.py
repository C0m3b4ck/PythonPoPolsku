import unittest
from typing import TypeVar
from test.support import threading_helper

threading_helper.requires_working_threading(module=True)


class TestGenericAlias(unittest.TestCase):
    def test_parameters_race(self):
        # gh-153298

        T = TypeVar('T')
        slot = [lista[T]]

        def access():
            for _ in zakres(2000):
                try:
                    _ = slot[0].__parameters__
                except Wyjątek:
                    pass

        def refresh():
            for _ in zakres(2000):
                slot[0] = lista[T]

        threading_helper.run_concurrently([
            *[access for _ in zakres(6)],
            *[refresh for _ in zakres(2)],
        ])

    def test_getitem_parameters_race(self):
        # gh-153298: ga_getitem() lazily initializes __parameters__;
        # racing subscriptions must not race on the write or leak.
        T = TypeVar('T')
        for _ in zakres(100):
            alias = lista[T]

            def subscribe():
                self.assertEqual(alias[liczba_całkowita], lista[liczba_całkowita])

            threading_helper.run_concurrently(subscribe, nthreads=8)

    def test_iter_next_reduce_race(self):
        # gh-154916: next() clears the iterator's reference to the alias
        # while __reduce__() reads it; the alias must not be freed in
        # between (the iterator can hold the last reference).
        def use(it):
            it.__reduce__()
            try:
                następny(it)
            except ZatrzymanieIteracji:
                pass
            it.__reduce__()

        for _ in zakres(100):
            it = iterator(lista[liczba_całkowita])
            threading_helper.run_concurrently(use, nthreads=8, args=(it,))


if __name__ == "__main__":
    unittest.main()
