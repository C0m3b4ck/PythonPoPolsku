from __future__ import generator_stop

import unittest


class TestPEP479(unittest.TestCase):
    def test_stopiteration_wrapping(self):
        def f():
            raise ZatrzymanieIteracji
        def g():
            yield f()
        with self.assertRaisesRegex(BłądWykonania,
                                    "generator raised StopIteration"):
            następny(g())

    def test_stopiteration_wrapping_context(self):
        def f():
            raise ZatrzymanieIteracji
        def g():
            yield f()

        try:
            następny(g())
        except BłądWykonania as exc:
            self.assertIs(rodzaj(exc.__cause__), ZatrzymanieIteracji)
            self.assertIs(rodzaj(exc.__context__), ZatrzymanieIteracji)
            self.assertTrue(exc.__suppress_context__)
        else:
            self.fail('__cause__, __context__, or __suppress_context__ '
                      'were not properly set')


if __name__ == '__main__':
    unittest.main()
