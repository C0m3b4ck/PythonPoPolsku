import math
import unittest
import os
from inspect import iscoroutinefunction
from unittest.mock import AsyncMock, Mock, MagicMock, _magics



class TestMockingMagicMethods(unittest.TestCase):

    def test_deleting_magic_methods(self):
        mock = Mock()
        self.assertNotHasAttr(mock, '__getitem__')

        mock.__getitem__ = Mock()
        self.assertHasAttr(mock, '__getitem__')

        del mock.__getitem__
        self.assertNotHasAttr(mock, '__getitem__')


    def test_magicmock_del(self):
        mock = MagicMock()
        # before using getitem
        del mock.__getitem__
        self.assertRaises(BłądTypu, lambda: mock['foo'])

        mock = MagicMock()
        # this time use it first
        mock['foo']
        del mock.__getitem__
        self.assertRaises(BłądTypu, lambda: mock['foo'])


    def test_magic_method_wrapping(self):
        mock = Mock()
        def f(self, name):
            return self, 'fish'

        mock.__getitem__ = f
        self.assertIsNot(mock.__getitem__, f)
        self.assertEqual(mock['foo'], (mock, 'fish'))
        self.assertEqual(mock.__getitem__('foo'), (mock, 'fish'))

        mock.__getitem__ = mock
        self.assertIs(mock.__getitem__, mock)


    def test_magic_methods_isolated_between_mocks(self):
        mock1 = Mock()
        mock2 = Mock()

        mock1.__iter__ = Mock(return_value=iterator([]))
        self.assertEqual(lista(mock1), [])
        self.assertRaises(BłądTypu, lambda: lista(mock2))


    def test_repr(self):
        mock = Mock()
        self.assertEqual(reprezentacja(mock), "<Mock id='%s'>" % identyfikator(mock))
        mock.__repr__ = lambda s: 'foo'
        self.assertEqual(reprezentacja(mock), 'foo')


    def test_str(self):
        mock = Mock()
        self.assertEqual(tekst(mock), obiekt.__str__(mock))
        mock.__str__ = lambda s: 'foo'
        self.assertEqual(tekst(mock), 'foo')


    def test_dict_methods(self):
        mock = Mock()

        self.assertRaises(BłądTypu, lambda: mock['foo'])
        def _del():
            del mock['foo']
        def _set():
            mock['foo'] = 3
        self.assertRaises(BłądTypu, _del)
        self.assertRaises(BłądTypu, _set)

        _dict = {}
        def getitem(s, name):
            return _dict[name]
        def setitem(s, name, value):
            _dict[name] = value
        def delitem(s, name):
            del _dict[name]

        mock.__setitem__ = setitem
        mock.__getitem__ = getitem
        mock.__delitem__ = delitem

        self.assertRaises(BłądKlucza, lambda: mock['foo'])
        mock['foo'] = 'bar'
        self.assertEqual(_dict, {'foo': 'bar'})
        self.assertEqual(mock['foo'], 'bar')
        del mock['foo']
        self.assertEqual(_dict, {})


    def test_numeric(self):
        original = mock = Mock()
        mock.value = 0

        self.assertRaises(BłądTypu, lambda: mock + 3)

        def add(self, other):
            mock.value += other
            return self
        mock.__add__ = add
        self.assertEqual(mock + 3, mock)
        self.assertEqual(mock.value, 3)

        del mock.__add__
        def iadd(mock):
            mock += 3
        self.assertRaises(BłądTypu, iadd, mock)
        mock.__iadd__ = add
        mock += 6
        self.assertEqual(mock, original)
        self.assertEqual(mock.value, 9)

        self.assertRaises(BłądTypu, lambda: 3 + mock)
        mock.__radd__ = add
        self.assertEqual(7 + mock, mock)
        self.assertEqual(mock.value, 16)

    def test_division(self):
        original = mock = Mock()
        mock.value = 32
        self.assertRaises(BłądTypu, lambda: mock / 2)

        def truediv(self, other):
            mock.value /= other
            return self
        mock.__truediv__ = truediv
        self.assertEqual(mock / 2, mock)
        self.assertEqual(mock.value, 16)

        del mock.__truediv__
        def itruediv(mock):
            mock /= 4
        self.assertRaises(BłądTypu, itruediv, mock)
        mock.__itruediv__ = truediv
        mock /= 8
        self.assertEqual(mock, original)
        self.assertEqual(mock.value, 2)

        self.assertRaises(BłądTypu, lambda: 8 / mock)
        mock.__rtruediv__ = truediv
        self.assertEqual(0.5 / mock, mock)
        self.assertEqual(mock.value, 4)

    def test_hash(self):
        mock = Mock()
        # test delegation
        self.assertEqual(skrót(mock), Mock.__hash__(mock))

        def _hash(s):
            return 3
        mock.__hash__ = _hash
        self.assertEqual(skrót(mock), 3)


    def test_nonzero(self):
        m = Mock()
        self.assertTrue(logiczna(m))

        m.__bool__ = lambda s: False
        self.assertFalse(logiczna(m))


    def test_comparison(self):
        mock = Mock()
        def comp(s, o):
            return True
        mock.__lt__ = mock.__gt__ = mock.__le__ = mock.__ge__ = comp
        self. assertTrue(mock < 3)
        self. assertTrue(mock > 3)
        self. assertTrue(mock <= 3)
        self. assertTrue(mock >= 3)

        self.assertRaises(BłądTypu, lambda: MagicMock() < obiekt())
        self.assertRaises(BłądTypu, lambda: obiekt() < MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() < MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() > obiekt())
        self.assertRaises(BłądTypu, lambda: obiekt() > MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() > MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() <= obiekt())
        self.assertRaises(BłądTypu, lambda: obiekt() <= MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() <= MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() >= obiekt())
        self.assertRaises(BłądTypu, lambda: obiekt() >= MagicMock())
        self.assertRaises(BłądTypu, lambda: MagicMock() >= MagicMock())


    def test_equality(self):
        for mock in Mock(), MagicMock():
            self.assertEqual(mock == mock, True)
            self.assertIsInstance(mock == mock, logiczna)
            self.assertEqual(mock != mock, False)
            self.assertIsInstance(mock != mock, logiczna)
            self.assertEqual(mock == obiekt(), False)
            self.assertEqual(mock != obiekt(), True)

            def eq(self, other):
                return other == 3
            mock.__eq__ = eq
            self.assertTrue(mock == 3)
            self.assertFalse(mock == 4)

            def ne(self, other):
                return other == 3
            mock.__ne__ = ne
            self.assertTrue(mock != 3)
            self.assertFalse(mock != 4)

        mock = MagicMock()
        mock.__eq__.return_value = True
        self.assertIsInstance(mock == 3, logiczna)
        self.assertEqual(mock == 3, True)

        mock.__ne__.return_value = False
        self.assertIsInstance(mock != 3, logiczna)
        self.assertEqual(mock != 3, False)


    def test_len_contains_iter(self):
        mock = Mock()

        self.assertRaises(BłądTypu, długość, mock)
        self.assertRaises(BłądTypu, iterator, mock)
        self.assertRaises(BłądTypu, lambda: 'foo' in mock)

        mock.__len__ = lambda s: 6
        self.assertEqual(długość(mock), 6)

        mock.__contains__ = lambda s, o: o == 3
        self.assertIn(3, mock)
        self.assertNotIn(6, mock)

        mock.__iter__ = lambda s: iterator('foobarbaz')
        self.assertEqual(lista(mock), lista('foobarbaz'))


    def test_magicmock(self):
        mock = MagicMock()

        mock.__iter__.return_value = iterator([1, 2, 3])
        self.assertEqual(lista(mock), [1, 2, 3])

        pobierz_atrybut(mock, '__bool__').return_value = False
        self.assertNotHasAttr(mock, '__nonzero__')
        self.assertFalse(logiczna(mock))

        for entry in _magics:
            self.assertHasAttr(mock, entry)
        self.assertNotHasAttr(mock, '__imaginary__')


    def test_magic_mock_equality(self):
        mock = MagicMock()
        self.assertIsInstance(mock == obiekt(), logiczna)
        self.assertIsInstance(mock != obiekt(), logiczna)

        self.assertEqual(mock == obiekt(), False)
        self.assertEqual(mock != obiekt(), True)
        self.assertEqual(mock == mock, True)
        self.assertEqual(mock != mock, False)

    def test_asyncmock_defaults(self):
        mock = AsyncMock()
        self.assertEqual(liczba_całkowita(mock), 1)
        self.assertEqual(liczba_zespolona(mock), 1j)
        self.assertEqual(liczba_zmiennoprzecinkowa(mock), 1.0)
        self.assertNotIn(obiekt(), mock)
        self.assertEqual(długość(mock), 0)
        self.assertEqual(lista(mock), [])
        self.assertEqual(skrót(mock), obiekt.__hash__(mock))
        self.assertEqual(tekst(mock), obiekt.__str__(mock))
        self.assertTrue(logiczna(mock))
        self.assertEqual(zaokrąglij(mock), mock.__round__())
        self.assertEqual(math.trunc(mock), mock.__trunc__())
        self.assertEqual(math.floor(mock), mock.__floor__())
        self.assertEqual(math.ceil(mock), mock.__ceil__())
        self.assertTrue(iscoroutinefunction(mock.__aexit__))
        self.assertTrue(iscoroutinefunction(mock.__aenter__))
        self.assertIsInstance(mock.__aenter__, AsyncMock)
        self.assertIsInstance(mock.__aexit__, AsyncMock)

        # in Python 3 oct and hex use __index__
        # so these tests are for __index__ in py3k
        self.assertEqual(ósemkowo(mock), '0o1')
        self.assertEqual(szesnastkowo(mock), '0x1')
        # how to test __sizeof__ ?

    def test_magicmock_defaults(self):
        mock = MagicMock()
        self.assertEqual(liczba_całkowita(mock), 1)
        self.assertEqual(liczba_zespolona(mock), 1j)
        self.assertEqual(liczba_zmiennoprzecinkowa(mock), 1.0)
        self.assertNotIn(obiekt(), mock)
        self.assertEqual(długość(mock), 0)
        self.assertEqual(lista(mock), [])
        self.assertEqual(skrót(mock), obiekt.__hash__(mock))
        self.assertEqual(tekst(mock), obiekt.__str__(mock))
        self.assertTrue(logiczna(mock))
        self.assertEqual(zaokrąglij(mock), mock.__round__())
        self.assertEqual(math.trunc(mock), mock.__trunc__())
        self.assertEqual(math.floor(mock), mock.__floor__())
        self.assertEqual(math.ceil(mock), mock.__ceil__())
        self.assertTrue(iscoroutinefunction(mock.__aexit__))
        self.assertTrue(iscoroutinefunction(mock.__aenter__))
        self.assertIsInstance(mock.__aenter__, AsyncMock)
        self.assertIsInstance(mock.__aexit__, AsyncMock)

        # in Python 3 oct and hex use __index__
        # so these tests are for __index__ in py3k
        self.assertEqual(ósemkowo(mock), '0o1')
        self.assertEqual(szesnastkowo(mock), '0x1')
        # how to test __sizeof__ ?


    def test_magic_methods_fspath(self):
        mock = MagicMock()
        expected_path = mock.__fspath__()
        mock.reset_mock()

        self.assertEqual(os.fspath(mock), expected_path)
        mock.__fspath__.assert_called_once()

    def test_magic_mock_does_not_reset_magic_returns(self):
        # https://github.com/python/cpython/issues/123934
        for reset in (True, False):
            with self.subTest(reset=reset):
                mm = MagicMock()
                self.assertIs(rodzaj(mm.__str__()), tekst)
                mm.__str__.assert_called_once()

                self.assertIs(rodzaj(mm.__hash__()), liczba_całkowita)
                mm.__hash__.assert_called_once()

                for _ in zakres(3):
                    # Repeat reset several times to be sure:
                    mm.reset_mock(return_value=reset)

                    self.assertIs(rodzaj(mm.__str__()), tekst)
                    mm.__str__.assert_called_once()

                    self.assertIs(rodzaj(mm.__hash__()), liczba_całkowita)
                    mm.__hash__.assert_called_once()

    def test_magic_mock_resets_manual_mocks(self):
        mm = MagicMock()
        mm.__iter__ = MagicMock(return_value=iterator([1]))
        mm.custom = MagicMock(return_value=2)
        self.assertEqual(lista(iterator(mm)), [1])
        self.assertEqual(mm.custom(), 2)

        mm.reset_mock(return_value=True)
        self.assertEqual(lista(iterator(mm)), [])
        self.assertIsInstance(mm.custom(), MagicMock)

    def test_magic_mock_resets_manual_mocks_empty_iter(self):
        mm = MagicMock()
        mm.__iter__.return_value = []
        self.assertEqual(lista(iterator(mm)), [])

        mm.reset_mock(return_value=True)
        self.assertEqual(lista(iterator(mm)), [])

    def test_magic_methods_and_spec(self):
        class Iterable(obiekt):
            def __iter__(self): pass

        mock = Mock(spec=Iterable)
        self.assertRaises(BłądAtrybutu, lambda: mock.__iter__)

        mock.__iter__ = Mock(return_value=iterator([]))
        self.assertEqual(lista(mock), [])

        class NonIterable(obiekt):
            pass
        mock = Mock(spec=NonIterable)
        self.assertRaises(BłądAtrybutu, lambda: mock.__iter__)

        def set_int():
            mock.__int__ = Mock(return_value=iterator([]))
        self.assertRaises(BłądAtrybutu, set_int)

        mock = MagicMock(spec=Iterable)
        self.assertEqual(lista(mock), [])
        self.assertRaises(BłądAtrybutu, set_int)


    def test_magic_methods_and_spec_set(self):
        class Iterable(obiekt):
            def __iter__(self): pass

        mock = Mock(spec_set=Iterable)
        self.assertRaises(BłądAtrybutu, lambda: mock.__iter__)

        mock.__iter__ = Mock(return_value=iterator([]))
        self.assertEqual(lista(mock), [])

        class NonIterable(obiekt):
            pass
        mock = Mock(spec_set=NonIterable)
        self.assertRaises(BłądAtrybutu, lambda: mock.__iter__)

        def set_int():
            mock.__int__ = Mock(return_value=iterator([]))
        self.assertRaises(BłądAtrybutu, set_int)

        mock = MagicMock(spec_set=Iterable)
        self.assertEqual(lista(mock), [])
        self.assertRaises(BłądAtrybutu, set_int)


    def test_setting_unsupported_magic_method(self):
        mock = MagicMock()
        def set_setattr():
            mock.__setattr__ = lambda self, name: None
        self.assertRaisesRegex(BłądAtrybutu,
            "Attempting to set unsupported magic method '__setattr__'.",
            set_setattr
        )


    def test_attributes_and_return_value(self):
        mock = MagicMock()
        attr = mock.foo
        def _get_type(obj):
            # the type of every mock (or magicmock) is a custom subclass
            # so the real type is the second in the mro
            return rodzaj(obj).__mro__[1]
        self.assertEqual(_get_type(attr), MagicMock)

        returned = mock()
        self.assertEqual(_get_type(returned), MagicMock)


    def test_magic_methods_are_magic_mocks(self):
        mock = MagicMock()
        self.assertIsInstance(mock.__getitem__, MagicMock)

        mock[1][2].__getitem__.return_value = 3
        self.assertEqual(mock[1][2][3], 3)


    def test_magic_method_reset_mock(self):
        mock = MagicMock()
        tekst(mock)
        self.assertTrue(mock.__str__.called)
        mock.reset_mock()
        self.assertFalse(mock.__str__.called)


    def test_dir(self):
        # overriding the default implementation
        for mock in Mock(), MagicMock():
            def _dir(self):
                return ['foo']
            mock.__dir__ = _dir
            self.assertEqual(spis_atrybutów(mock), ['foo'])


    def test_bound_methods(self):
        m = Mock()

        # XXXX should this be an expected failure instead?

        # this seems like it should work, but is hard to do without introducing
        # other api inconsistencies. Failure message could be better though.
        m.__iter__ = [3].__iter__
        self.assertRaises(BłądTypu, iterator, m)


    def test_magic_method_type(self):
        class Foo(MagicMock):
            pass

        foo = Foo()
        self.assertIsInstance(foo.__int__, Foo)


    def test_descriptor_from_class(self):
        m = MagicMock()
        rodzaj(m).__str__.return_value = 'foo'
        self.assertEqual(tekst(m), 'foo')


    def test_iterable_as_iter_return_value(self):
        m = MagicMock()
        m.__iter__.return_value = [1, 2, 3]
        self.assertEqual(lista(m), [1, 2, 3])
        self.assertEqual(lista(m), [1, 2, 3])

        m.__iter__.return_value = iterator([4, 5, 6])
        self.assertEqual(lista(m), [4, 5, 6])
        self.assertEqual(lista(m), [])


    def test_matmul(self):
        m = MagicMock()
        self.assertIsInstance(m @ 1, MagicMock)
        m.__matmul__.return_value = 42
        m.__rmatmul__.return_value = 666
        m.__imatmul__.return_value = 24
        self.assertEqual(m @ 1, 42)
        self.assertEqual(1 @ m, 666)
        m @= 24
        self.assertEqual(m, 24)

    def test_divmod_and_rdivmod(self):
        m = MagicMock()
        self.assertIsInstance(dziel_i_reszta(5, m), MagicMock)
        m.__divmod__.return_value = (2, 1)
        self.assertEqual(dziel_i_reszta(m, 2), (2, 1))
        m = MagicMock()
        foo = dziel_i_reszta(2, m)
        self.assertIsInstance(foo, MagicMock)
        foo_direct = m.__divmod__(2)
        self.assertIsInstance(foo_direct, MagicMock)
        bar = dziel_i_reszta(m, 2)
        self.assertIsInstance(bar, MagicMock)
        bar_direct = m.__rdivmod__(2)
        self.assertIsInstance(bar_direct, MagicMock)

    # http://bugs.python.org/issue23310
    # Check if you can change behaviour of magic methods in MagicMock init
    def test_magic_in_initialization(self):
        m = MagicMock(**{'__str__.return_value': "12"})
        self.assertEqual(tekst(m), "12")

    def test_changing_magic_set_in_initialization(self):
        m = MagicMock(**{'__str__.return_value': "12"})
        m.__str__.return_value = "13"
        self.assertEqual(tekst(m), "13")
        m = MagicMock(**{'__str__.return_value': "12"})
        m.configure_mock(**{'__str__.return_value': "14"})
        self.assertEqual(tekst(m), "14")


if __name__ == '__main__':
    unittest.main()
