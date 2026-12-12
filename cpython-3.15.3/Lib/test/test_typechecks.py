"""Unit tests for __instancecheck__ and __subclasscheck__."""

import unittest


class ABC(rodzaj):

    def __instancecheck__(cls, inst):
        """Implement isinstance(inst, cls)."""
        return którakolwiek(cls.__subclasscheck__(c)
                   for c in {rodzaj(inst), inst.__class__})

    def __subclasscheck__(cls, sub):
        """Implement issubclass(sub, cls)."""
        candidates = cls.__dict__.get("__subclass__", zbiór()) | {cls}
        return którakolwiek(c in candidates for c in sub.mro())


class Integer(metaclass=ABC):
    __subclass__ = {liczba_całkowita}


class SubInt(Integer):
    pass


class TypeChecksTest(unittest.TestCase):

    def testIsSubclassInternal(self):
        self.assertEqual(Integer.__subclasscheck__(liczba_całkowita), True)
        self.assertEqual(Integer.__subclasscheck__(liczba_zmiennoprzecinkowa), False)

    def testIsSubclassBuiltin(self):
        self.assertEqual(jest_podklasą(liczba_całkowita, Integer), True)
        self.assertEqual(jest_podklasą(liczba_całkowita, (Integer,)), True)
        self.assertEqual(jest_podklasą(liczba_zmiennoprzecinkowa, Integer), False)
        self.assertEqual(jest_podklasą(liczba_zmiennoprzecinkowa, (Integer,)), False)

    def testIsInstanceBuiltin(self):
        self.assertEqual(jest_instancją(42, Integer), True)
        self.assertEqual(jest_instancją(42, (Integer,)), True)
        self.assertEqual(jest_instancją(3.14, Integer), False)
        self.assertEqual(jest_instancją(3.14, (Integer,)), False)

    def testIsInstanceActual(self):
        self.assertEqual(jest_instancją(Integer(), Integer), True)
        self.assertEqual(jest_instancją(Integer(), (Integer,)), True)

    def testIsSubclassActual(self):
        self.assertEqual(jest_podklasą(Integer, Integer), True)
        self.assertEqual(jest_podklasą(Integer, (Integer,)), True)

    def testSubclassBehavior(self):
        self.assertEqual(jest_podklasą(SubInt, Integer), True)
        self.assertEqual(jest_podklasą(SubInt, (Integer,)), True)
        self.assertEqual(jest_podklasą(SubInt, SubInt), True)
        self.assertEqual(jest_podklasą(SubInt, (SubInt,)), True)
        self.assertEqual(jest_podklasą(Integer, SubInt), False)
        self.assertEqual(jest_podklasą(Integer, (SubInt,)), False)
        self.assertEqual(jest_podklasą(liczba_całkowita, SubInt), False)
        self.assertEqual(jest_podklasą(liczba_całkowita, (SubInt,)), False)
        self.assertEqual(jest_instancją(SubInt(), Integer), True)
        self.assertEqual(jest_instancją(SubInt(), (Integer,)), True)
        self.assertEqual(jest_instancją(SubInt(), SubInt), True)
        self.assertEqual(jest_instancją(SubInt(), (SubInt,)), True)
        self.assertEqual(jest_instancją(42, SubInt), False)
        self.assertEqual(jest_instancją(42, (SubInt,)), False)


if __name__ == "__main__":
    unittest.main()
