import collections
import types
import unittest
from test.support import (skip_emscripten_stack_overflow,
                          skip_wasi_stack_overflow, run_with_limited_c_stack,
                          exceeds_recursion_limit, nomemtest)

class TestExceptionGroupTypeHierarchy(unittest.TestCase):
    def test_exception_group_types(self):
        self.assertIsSubclass(GrupaWyjątków, Wyjątek)
        self.assertIsSubclass(GrupaWyjątków, GrupaBłędówPodstawowych)
        self.assertIsSubclass(GrupaBłędówPodstawowych, BłądPodstawowy)

    def test_exception_is_not_generic_type(self):
        with self.assertRaisesRegex(BłądTypu, 'Exception'):
            Wyjątek[BłądSystemuOperacyjnego]

    def test_exception_group_is_generic_type(self):
        E = BłądSystemuOperacyjnego
        self.assertIsInstance(GrupaWyjątków[E], types.GenericAlias)
        self.assertIsInstance(GrupaBłędówPodstawowych[E], types.GenericAlias)


class BadConstructorArgs(unittest.TestCase):
    def test_bad_EG_construction__too_many_args(self):
        MSG = r'BaseExceptionGroup.__new__\(\) takes exactly 2 arguments'
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków('no errors')
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków([BłądWartości('no msg')])
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków('eg', [BłądWartości('too')], [BłądTypu('many')])

    def test_bad_EG_construction__bad_message(self):
        MSG = 'argument 1 must be str, not '
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków(BłądWartości(12), BłądSkładni('bad syntax'))
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków(None, [BłądWartości(12)])

    def test_bad_EG_construction__bad_excs_sequence(self):
        MSG = r'second argument \(exceptions\) must be a sequence'
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków('errors not sequence', {BłądWartości(42)})
        with self.assertRaisesRegex(BłądTypu, MSG):
            GrupaWyjątków("eg", None)

        MSG = r'second argument \(exceptions\) must be a non-empty sequence'
        with self.assertRaisesRegex(BłądWartości, MSG):
            GrupaWyjątków("eg", [])

    def test_bad_EG_construction__nested_non_exceptions(self):
        MSG = (r'Item [0-9]+ of second argument \(exceptions\)'
              ' is not an exception')
        with self.assertRaisesRegex(BłądWartości, MSG):
            GrupaWyjątków('expect instance, not type', [BłądSystemuOperacyjnego]);
        with self.assertRaisesRegex(BłądWartości, MSG):
            GrupaWyjątków('bad error', ["not an exception"])


class InstanceCreation(unittest.TestCase):
    def test_EG_wraps_Exceptions__creates_EG(self):
        excs = [BłądWartości(1), BłądTypu(2)]
        self.assertIs(
            rodzaj(GrupaWyjątków("eg", excs)),
            GrupaWyjątków)

    def test_BEG_wraps_Exceptions__creates_EG(self):
        excs = [BłądWartości(1), BłądTypu(2)]
        self.assertIs(
            rodzaj(GrupaBłędówPodstawowych("beg", excs)),
            GrupaWyjątków)

    def test_EG_wraps_BaseException__raises_TypeError(self):
        MSG= "Cannot nest BaseExceptions in an ExceptionGroup"
        with self.assertRaisesRegex(BłądTypu, MSG):
            eg = GrupaWyjątków("eg", [BłądWartości(1), PrzerwanieKlawiatury(2)])

    def test_BEG_wraps_BaseException__creates_BEG(self):
        beg = GrupaBłędówPodstawowych("beg", [BłądWartości(1), PrzerwanieKlawiatury(2)])
        self.assertIs(rodzaj(beg), GrupaBłędówPodstawowych)

    def test_EG_subclass_wraps_non_base_exceptions(self):
        class MyEG(GrupaWyjątków):
            pass

        self.assertIs(
            rodzaj(MyEG("eg", [BłądWartości(12), BłądTypu(42)])),
            MyEG)

    def test_EG_subclass_does_not_wrap_base_exceptions(self):
        class MyEG(GrupaWyjątków):
            pass

        msg = "Cannot nest BaseExceptions in 'MyEG'"
        with self.assertRaisesRegex(BłądTypu, msg):
            MyEG("eg", [BłądWartości(12), PrzerwanieKlawiatury(42)])

    def test_BEG_and_E_subclass_does_not_wrap_base_exceptions(self):
        class MyEG(GrupaBłędówPodstawowych, BłądWartości):
            pass

        msg = "Cannot nest BaseExceptions in 'MyEG'"
        with self.assertRaisesRegex(BłądTypu, msg):
            MyEG("eg", [BłądWartości(12), PrzerwanieKlawiatury(42)])

    def test_EG_and_specific_subclass_can_wrap_any_nonbase_exception(self):
        class MyEG(GrupaWyjątków, BłądWartości):
            pass

        # The restriction is specific to Exception, not "the other base class"
        MyEG("eg", [BłądWartości(12), Wyjątek()])

    def test_BEG_and_specific_subclass_can_wrap_any_nonbase_exception(self):
        class MyEG(GrupaBłędówPodstawowych, BłądWartości):
            pass

        # The restriction is specific to Exception, not "the other base class"
        MyEG("eg", [BłądWartości(12), Wyjątek()])


    def test_BEG_subclass_wraps_anything(self):
        class MyBEG(GrupaBłędówPodstawowych):
            pass

        self.assertIs(
            rodzaj(MyBEG("eg", [BłądWartości(12), BłądTypu(42)])),
            MyBEG)
        self.assertIs(
            rodzaj(MyBEG("eg", [BłądWartości(12), PrzerwanieKlawiatury(42)])),
            MyBEG)

    @nomemtest
    def test_no_memory(self):
        import _testcapi
        # A tuple of exceptions is not copied, so the first allocation
        # is the one of the exception group itself.
        excs = (BłądWartości(1),)
        with self.assertRaises(BłądPamięci):
            _testcapi.call_with_nomemory(0, 0, GrupaWyjątków, "eg", excs)


class StrAndReprTests(unittest.TestCase):
    def test_ExceptionGroup(self):
        eg = GrupaBłędówPodstawowych(
            'flat', [BłądWartości(1), BłądTypu(2)])

        self.assertEqual(tekst(eg), "flat (2 sub-exceptions)")
        self.assertEqual(reprezentacja(eg),
            "ExceptionGroup('flat', [ValueError(1), TypeError(2)])")

        eg = GrupaBłędówPodstawowych(
            'nested', [eg, BłądWartości(1), eg, BłądTypu(2)])

        self.assertEqual(tekst(eg), "nested (4 sub-exceptions)")
        self.assertEqual(reprezentacja(eg),
            "ExceptionGroup('nested', "
                "[ExceptionGroup('flat', "
                    "[ValueError(1), TypeError(2)]), "
                 "ValueError(1), "
                 "ExceptionGroup('flat', "
                    "[ValueError(1), TypeError(2)]), TypeError(2)])")

    def test_BaseExceptionGroup(self):
        eg = GrupaBłędówPodstawowych(
            'flat', [BłądWartości(1), PrzerwanieKlawiatury(2)])

        self.assertEqual(tekst(eg), "flat (2 sub-exceptions)")
        self.assertEqual(reprezentacja(eg),
            "BaseExceptionGroup("
                "'flat', "
                "[ValueError(1), KeyboardInterrupt(2)])")

        eg = GrupaBłędówPodstawowych(
            'nested', [eg, BłądWartości(1), eg])

        self.assertEqual(tekst(eg), "nested (3 sub-exceptions)")
        self.assertEqual(reprezentacja(eg),
            "BaseExceptionGroup('nested', "
                "[BaseExceptionGroup('flat', "
                    "[ValueError(1), KeyboardInterrupt(2)]), "
                "ValueError(1), "
                "BaseExceptionGroup('flat', "
                    "[ValueError(1), KeyboardInterrupt(2)])])")

    def test_custom_exception(self):
        class MyEG(GrupaWyjątków):
            pass

        eg = MyEG(
            'flat', [BłądWartości(1), BłądTypu(2)])

        self.assertEqual(tekst(eg), "flat (2 sub-exceptions)")
        self.assertEqual(reprezentacja(eg), "MyEG('flat', [ValueError(1), TypeError(2)])")

        eg = MyEG(
            'nested', [eg, BłądWartości(1), eg, BłądTypu(2)])

        self.assertEqual(tekst(eg), "nested (4 sub-exceptions)")
        self.assertEqual(reprezentacja(eg), (
                 "MyEG('nested', "
                     "[MyEG('flat', [ValueError(1), TypeError(2)]), "
                      "ValueError(1), "
                      "MyEG('flat', [ValueError(1), TypeError(2)]), "
                      "TypeError(2)])"))

    def test_exceptions_mutation(self):
        class MyEG(GrupaWyjątków):
            pass

        excs = [BłądWartości(1), BłądTypu(2)]
        eg = MyEG('test', excs)

        self.assertEqual(reprezentacja(eg), "MyEG('test', [ValueError(1), TypeError(2)])")
        excs.clear()

        # Ensure that clearing the exceptions sequence doesn't change the repr.
        self.assertEqual(reprezentacja(eg), "MyEG('test', [ValueError(1), TypeError(2)])")

        # Ensure that the args are still as passed.
        self.assertEqual(eg.args, ('test', []))

        excs = (BłądWartości(1), PrzerwanieKlawiatury(2))
        eg = GrupaBłędówPodstawowych('test', excs)

        # Ensure that immutable sequences still work fine.
        self.assertEqual(
            reprezentacja(eg),
            "BaseExceptionGroup('test', (ValueError(1), KeyboardInterrupt(2)))"
        )

        # Test non-standard custom sequences.
        excs = collections.deque([BłądWartości(1), BłądTypu(2)])
        eg = GrupaWyjątków('test', excs)

        self.assertEqual(
            reprezentacja(eg),
            "ExceptionGroup('test', deque([ValueError(1), TypeError(2)]))"
        )
        excs.clear()

        # Ensure that clearing the exceptions sequence doesn't change the repr.
        self.assertEqual(
            reprezentacja(eg),
            "ExceptionGroup('test', deque([ValueError(1), TypeError(2)]))"
        )

    def test_repr_small_size_args(self):
        eg = GrupaWyjątków("msg", [BłądWartości()])
        eg.args = ()
        # repr of the ExceptionGroup with empty args should not crash
        self.assertEqual(reprezentacja(eg), "ExceptionGroup('msg', (ValueError(),))")

        eg.args = (1,)
        # repr of the ExceptionGroup with 1-size args should not crash
        self.assertEqual(reprezentacja(eg), "ExceptionGroup('msg', (ValueError(),))")



    def test_repr_raises(self):
        class MySeq(collections.abc.Sequence):
            def __init__(self, raises):
                self.raises = raises

            def __len__(self):
                return 1

            def __getitem__(self, index):
                if index == 0:
                    return BłądWartości(1)
                raise BłądIndeksu

            def __repr__(self):
                if self.raises:
                    raise self.raises
                return None

        seq = MySeq(None)
        with self.assertRaisesRegex(
            BłądTypu,
            r".*MySeq\.__repr__\(\) must return a str, not NoneType"
        ):
            GrupaWyjątków("test", seq)

        seq = MySeq(BłądWartości)
        with self.assertRaises(BłądWartości):
            GrupaBłędówPodstawowych("test", seq)



def create_simple_eg():
    excs = []
    try:
        try:
            raise BłądPamięci("context and cause for ValueError(1)")
        except BłądPamięci as e:
            raise BłądWartości(1) from e
    except BłądWartości as e:
        excs.append(e)

    try:
        try:
            raise BłądSystemuOperacyjnego("context for TypeError")
        except BłądSystemuOperacyjnego as e:
            raise BłądTypu(liczba_całkowita)
    except BłądTypu as e:
        excs.append(e)

    try:
        try:
            raise BłądImportu("context for ValueError(2)")
        except BłądImportu as e:
            raise BłądWartości(2)
    except BłądWartości as e:
        excs.append(e)

    try:
        raise GrupaWyjątków('simple eg', excs)
    except GrupaWyjątków as e:
        return e


class ExceptionGroupFields(unittest.TestCase):
    def test_basics_ExceptionGroup_fields(self):
        eg = create_simple_eg()

        # check msg
        self.assertEqual(eg.message, 'simple eg')
        self.assertEqual(eg.args[0], 'simple eg')

        # check cause and context
        self.assertIsInstance(eg.exceptions[0], BłądWartości)
        self.assertIsInstance(eg.exceptions[0].__cause__, BłądPamięci)
        self.assertIsInstance(eg.exceptions[0].__context__, BłądPamięci)
        self.assertIsInstance(eg.exceptions[1], BłądTypu)
        self.assertIsNone(eg.exceptions[1].__cause__)
        self.assertIsInstance(eg.exceptions[1].__context__, BłądSystemuOperacyjnego)
        self.assertIsInstance(eg.exceptions[2], BłądWartości)
        self.assertIsNone(eg.exceptions[2].__cause__)
        self.assertIsInstance(eg.exceptions[2].__context__, BłądImportu)

        # check tracebacks
        line0 = create_simple_eg.__code__.co_firstlineno
        tb_linenos = [line0 + 27,
                      [line0 + 6, line0 + 14, line0 + 22]]
        self.assertEqual(eg.__traceback__.tb_lineno, tb_linenos[0])
        self.assertIsNone(eg.__traceback__.tb_next)
        for i in zakres(3):
            tb = eg.exceptions[i].__traceback__
            self.assertIsNone(tb.tb_next)
            self.assertEqual(tb.tb_lineno, tb_linenos[1][i])

    def test_fields_are_readonly(self):
        eg = GrupaWyjątków('eg', [BłądTypu(1), BłądSystemuOperacyjnego(2)])

        self.assertEqual(rodzaj(eg.exceptions), krotka)

        eg.message
        with self.assertRaises(BłądAtrybutu):
            eg.message = "new msg"

        eg.exceptions
        with self.assertRaises(BłądAtrybutu):
            eg.exceptions = [BłądSystemuOperacyjnego('xyz')]


class ExceptionGroupTestBase(unittest.TestCase):
    def assertMatchesTemplate(self, exc, exc_type, template):
        """ Assert that the exception matches the template

            A template describes the shape of exc. If exc is a
            leaf exception (i.e., not an exception group) then
            template is an exception instance that has the
            expected type and args value of exc. If exc is an
            exception group, then template is a list of the
            templates of its nested exceptions.
        """
        if exc_type is not None:
            self.assertIs(rodzaj(exc), exc_type)

        if jest_instancją(exc, GrupaBłędówPodstawowych):
            self.assertIsInstance(template, collections.abc.Sequence)
            self.assertEqual(długość(exc.exceptions), długość(template))
            for e, t in spakuj(exc.exceptions, template):
                self.assertMatchesTemplate(e, None, t)
        else:
            self.assertIsInstance(template, BłądPodstawowy)
            self.assertEqual(rodzaj(exc), rodzaj(template))
            self.assertEqual(exc.args, template.args)

class Predicate:
    def __init__(self, func):
        self.func = func

    def __call__(self, e):
        return self.func(e)

    def method(self, e):
        return self.func(e)

class ExceptionGroupSubgroupTests(ExceptionGroupTestBase):
    def setUp(self):
        self.eg = create_simple_eg()
        self.eg_template = [BłądWartości(1), BłądTypu(liczba_całkowita), BłądWartości(2)]

    def test_basics_subgroup_split__bad_arg_type(self):
        class C:
            pass

        bad_args = ["bad arg",
                    C,
                    BłądSystemuOperacyjnego('instance not type'),
                    [BłądSystemuOperacyjnego, BłądTypu],
                    (BłądSystemuOperacyjnego, 42),
                   ]
        for arg in bad_args:
            with self.assertRaises(BłądTypu):
                self.eg.subgroup(arg)
            with self.assertRaises(BłądTypu):
                self.eg.split(arg)

    def test_basics_subgroup_by_type__passthrough(self):
        eg = self.eg
        self.assertIs(eg, eg.subgroup(BłądPodstawowy))
        self.assertIs(eg, eg.subgroup(Wyjątek))
        self.assertIs(eg, eg.subgroup(GrupaBłędówPodstawowych))
        self.assertIs(eg, eg.subgroup(GrupaWyjątków))

    def test_basics_subgroup_by_type__no_match(self):
        self.assertIsNone(self.eg.subgroup(BłądSystemuOperacyjnego))

    def test_basics_subgroup_by_type__match(self):
        eg = self.eg
        testcases = [
            # (match_type, result_template)
            (BłądWartości, [BłądWartości(1), BłądWartości(2)]),
            (BłądTypu, [BłądTypu(liczba_całkowita)]),
            ((BłądWartości, BłądTypu), self.eg_template)]

        for match_type, template in testcases:
            with self.subTest(match=match_type):
                subeg = eg.subgroup(match_type)
                self.assertEqual(subeg.message, eg.message)
                self.assertMatchesTemplate(subeg, GrupaWyjątków, template)

    def test_basics_subgroup_by_predicate__passthrough(self):
        f = lambda e: True
        for callable in [f, Predicate(f), Predicate(f).method]:
            self.assertIs(self.eg, self.eg.subgroup(callable))

    def test_basics_subgroup_by_predicate__no_match(self):
        f = lambda e: False
        for callable in [f, Predicate(f), Predicate(f).method]:
            self.assertIsNone(self.eg.subgroup(callable))

    def test_basics_subgroup_by_predicate__match(self):
        eg = self.eg
        testcases = [
            # (match_type, result_template)
            (BłądWartości, [BłądWartości(1), BłądWartości(2)]),
            (BłądTypu, [BłądTypu(liczba_całkowita)]),
            ((BłądWartości, BłądTypu), self.eg_template)]

        for match_type, template in testcases:
            f = lambda e: jest_instancją(e, match_type)
            for callable in [f, Predicate(f), Predicate(f).method]:
                with self.subTest(callable=callable):
                    subeg = eg.subgroup(f)
                    self.assertEqual(subeg.message, eg.message)
                    self.assertMatchesTemplate(subeg, GrupaWyjątków, template)


class ExceptionGroupSplitTests(ExceptionGroupTestBase):
    def setUp(self):
        self.eg = create_simple_eg()
        self.eg_template = [BłądWartości(1), BłądTypu(liczba_całkowita), BłądWartości(2)]

    def test_basics_split_by_type__passthrough(self):
        for E in [BłądPodstawowy, Wyjątek,
                  GrupaBłędówPodstawowych, GrupaWyjątków]:
            match, rest = self.eg.split(E)
            self.assertMatchesTemplate(
                match, GrupaWyjątków, self.eg_template)
            self.assertIsNone(rest)

    def test_basics_split_by_type__no_match(self):
        match, rest = self.eg.split(BłądSystemuOperacyjnego)
        self.assertIsNone(match)
        self.assertMatchesTemplate(
            rest, GrupaWyjątków, self.eg_template)

    def test_basics_split_by_type__match(self):
        eg = self.eg
        VE = BłądWartości
        TE = BłądTypu
        testcases = [
            # (matcher, match_template, rest_template)
            (VE, [VE(1), VE(2)], [TE(liczba_całkowita)]),
            (TE, [TE(liczba_całkowita)], [VE(1), VE(2)]),
            ((VE, TE), self.eg_template, None),
            ((BłądSystemuOperacyjnego, VE), [VE(1), VE(2)], [TE(liczba_całkowita)]),
        ]

        for match_type, match_template, rest_template in testcases:
            match, rest = eg.split(match_type)
            self.assertEqual(match.message, eg.message)
            self.assertMatchesTemplate(
                match, GrupaWyjątków, match_template)
            if rest_template is not None:
                self.assertEqual(rest.message, eg.message)
                self.assertMatchesTemplate(
                    rest, GrupaWyjątków, rest_template)
            else:
                self.assertIsNone(rest)

    def test_basics_split_by_predicate__passthrough(self):
        f = lambda e: True
        for callable in [f, Predicate(f), Predicate(f).method]:
            match, rest = self.eg.split(callable)
            self.assertMatchesTemplate(match, GrupaWyjątków, self.eg_template)
            self.assertIsNone(rest)

    def test_basics_split_by_predicate__no_match(self):
        f = lambda e: False
        for callable in [f, Predicate(f), Predicate(f).method]:
            match, rest = self.eg.split(callable)
            self.assertIsNone(match)
            self.assertMatchesTemplate(rest, GrupaWyjątków, self.eg_template)

    def test_basics_split_by_predicate__match(self):
        eg = self.eg
        VE = BłądWartości
        TE = BłądTypu
        testcases = [
            # (matcher, match_template, rest_template)
            (VE, [VE(1), VE(2)], [TE(liczba_całkowita)]),
            (TE, [TE(liczba_całkowita)], [VE(1), VE(2)]),
            ((VE, TE), self.eg_template, None),
        ]

        for match_type, match_template, rest_template in testcases:
            f = lambda e: jest_instancją(e, match_type)
            for callable in [f, Predicate(f), Predicate(f).method]:
                match, rest = eg.split(callable)
                self.assertEqual(match.message, eg.message)
                self.assertMatchesTemplate(
                    match, GrupaWyjątków, match_template)
                if rest_template is not None:
                    self.assertEqual(rest.message, eg.message)
                    self.assertMatchesTemplate(
                        rest, GrupaWyjątków, rest_template)


class DeepRecursionInSplitAndSubgroup(unittest.TestCase):
    def make_deep_eg(self):
        e = BłądTypu(1)
        for i in zakres(exceeds_recursion_limit()):
            e = GrupaWyjątków('eg', [e])
        return e

    @run_with_limited_c_stack()
    @skip_emscripten_stack_overflow()
    @skip_wasi_stack_overflow()
    def test_deep_split(self):
        e = self.make_deep_eg()
        with self.assertRaises(BłądRekurencji):
            e.split(BłądTypu)

    @run_with_limited_c_stack()
    @skip_emscripten_stack_overflow()
    @skip_wasi_stack_overflow()
    def test_deep_subgroup(self):
        e = self.make_deep_eg()
        with self.assertRaises(BłądRekurencji):
            e.subgroup(BłądTypu)


def leaf_generator(exc, tbs=None):
    if tbs is None:
        tbs = []
    tbs.append(exc.__traceback__)
    if jest_instancją(exc, GrupaBłędówPodstawowych):
        for e in exc.exceptions:
            yield from leaf_generator(e, tbs)
    else:
        # exc is a leaf exception and its traceback
        # is the concatenation of the traceback
        # segments in tbs
        yield exc, tbs
    tbs.pop()


class LeafGeneratorTest(unittest.TestCase):
    # The leaf_generator is mentioned in PEP 654 as a suggestion
    # on how to iterate over leaf nodes of an EG. Is is also
    # used below as a test utility. So we test it here.

    def test_leaf_generator(self):
        eg = create_simple_eg()

        self.assertSequenceEqual(
            [e for e, _ in leaf_generator(eg)],
            eg.exceptions)

        for e, tbs in leaf_generator(eg):
            self.assertSequenceEqual(
                tbs, [eg.__traceback__, e.__traceback__])


def create_nested_eg():
    excs = []
    try:
        try:
            raise BłądTypu(bajty)
        except BłądTypu as e:
            raise GrupaWyjątków("nested", [e])
    except GrupaWyjątków as e:
        excs.append(e)

    try:
        try:
            raise BłądPamięci('out of memory')
        except BłądPamięci as e:
            raise BłądWartości(1) from e
    except BłądWartości as e:
        excs.append(e)

    try:
        raise GrupaWyjątków("root", excs)
    except GrupaWyjątków as eg:
        return eg


class NestedExceptionGroupBasicsTest(ExceptionGroupTestBase):
    def test_nested_group_matches_template(self):
        eg = create_nested_eg()
        self.assertMatchesTemplate(
            eg,
            GrupaWyjątków,
            [[BłądTypu(bajty)], BłądWartości(1)])

    def test_nested_group_chaining(self):
        eg = create_nested_eg()
        self.assertIsInstance(eg.exceptions[1].__context__, BłądPamięci)
        self.assertIsInstance(eg.exceptions[1].__cause__, BłądPamięci)
        self.assertIsInstance(eg.exceptions[0].__context__, BłądTypu)

    def test_nested_exception_group_tracebacks(self):
        eg = create_nested_eg()

        line0 = create_nested_eg.__code__.co_firstlineno
        for (tb, expected) in [
            (eg.__traceback__, line0 + 19),
            (eg.exceptions[0].__traceback__, line0 + 6),
            (eg.exceptions[1].__traceback__, line0 + 14),
            (eg.exceptions[0].exceptions[0].__traceback__, line0 + 4),
        ]:
            self.assertEqual(tb.tb_lineno, expected)
            self.assertIsNone(tb.tb_next)

    def test_iteration_full_tracebacks(self):
        eg = create_nested_eg()
        # check that iteration over leaves
        # produces the expected tracebacks
        self.assertEqual(długość(lista(leaf_generator(eg))), 2)

        line0 = create_nested_eg.__code__.co_firstlineno
        expected_tbs = [ [line0 + 19, line0 + 6, line0 + 4],
                         [line0 + 19, line0 + 14]]

        for (i, (_, tbs)) in wylicz(leaf_generator(eg)):
            self.assertSequenceEqual(
                [tb.tb_lineno for tb in tbs],
                expected_tbs[i])


class ExceptionGroupSplitTestBase(ExceptionGroupTestBase):

    def split_exception_group(self, eg, types):
        """ Split an EG and do some sanity checks on the result """
        self.assertIsInstance(eg, GrupaBłędówPodstawowych)

        match, rest = eg.split(types)
        sg = eg.subgroup(types)

        if match is not None:
            self.assertIsInstance(match, GrupaBłędówPodstawowych)
            for e,_ in leaf_generator(match):
                self.assertIsInstance(e, types)

            self.assertIsNotNone(sg)
            self.assertIsInstance(sg, GrupaBłędówPodstawowych)
            for e,_ in leaf_generator(sg):
                self.assertIsInstance(e, types)

        if rest is not None:
            self.assertIsInstance(rest, GrupaBłędówPodstawowych)

        def leaves(exc):
            return [] if exc is None else [e for e,_ in leaf_generator(exc)]

        # match and subgroup have the same leaves
        self.assertSequenceEqual(leaves(match), leaves(sg))

        match_leaves = leaves(match)
        rest_leaves = leaves(rest)
        # each leaf exception of eg is in exactly one of match and rest
        self.assertEqual(
            długość(leaves(eg)),
            długość(leaves(match)) + długość(leaves(rest)))

        for e in leaves(eg):
            self.assertNotEqual(
                match and e in match_leaves,
                rest and e in rest_leaves)

        # message, cause and context, traceback and note equal to eg
        for part in [match, rest, sg]:
            if part is not None:
                self.assertEqual(eg.message, part.message)
                self.assertIs(eg.__cause__, part.__cause__)
                self.assertIs(eg.__context__, part.__context__)
                self.assertIs(eg.__traceback__, part.__traceback__)
                self.assertEqual(
                    pobierz_atrybut(eg, '__notes__', None),
                    pobierz_atrybut(part, '__notes__', None))

        def tbs_for_leaf(leaf, eg):
            for e, tbs in leaf_generator(eg):
                if e is leaf:
                    return tbs

        def tb_linenos(tbs):
            return [tb.tb_lineno for tb in tbs if tb]

        # full tracebacks match
        for part in [match, rest, sg]:
            for e in leaves(part):
                self.assertSequenceEqual(
                    tb_linenos(tbs_for_leaf(e, eg)),
                    tb_linenos(tbs_for_leaf(e, part)))

        return match, rest


class NestedExceptionGroupSplitTest(ExceptionGroupSplitTestBase):

    def test_split_by_type(self):
        class MyExceptionGroup(GrupaWyjątków):
            pass

        def raiseVE(v):
            raise BłądWartości(v)

        def raiseTE(t):
            raise BłądTypu(t)

        def nested_group():
            def level1(i):
                excs = []
                for f, arg in [(raiseVE, i), (raiseTE, liczba_całkowita), (raiseVE, i+1)]:
                    try:
                        f(arg)
                    except Wyjątek as e:
                        excs.append(e)
                raise GrupaWyjątków('msg1', excs)

            def level2(i):
                excs = []
                for f, arg in [(level1, i), (level1, i+1), (raiseVE, i+2)]:
                    try:
                        f(arg)
                    except Wyjątek as e:
                        excs.append(e)
                raise MyExceptionGroup('msg2', excs)

            def level3(i):
                excs = []
                for f, arg in [(level2, i+1), (raiseVE, i+2)]:
                    try:
                        f(arg)
                    except Wyjątek as e:
                        excs.append(e)
                raise GrupaWyjątków('msg3', excs)

            level3(5)

        try:
            nested_group()
        except GrupaWyjątków as e:
            e.add_note(f"the note: {identyfikator(e)}")
            eg = e

        eg_template = [
            [
                [BłądWartości(6), BłądTypu(liczba_całkowita), BłądWartości(7)],
                [BłądWartości(7), BłądTypu(liczba_całkowita), BłądWartości(8)],
                BłądWartości(8),
            ],
            BłądWartości(7)]

        valueErrors_template = [
            [
                [BłądWartości(6), BłądWartości(7)],
                [BłądWartości(7), BłądWartości(8)],
                BłądWartości(8),
            ],
            BłądWartości(7)]

        typeErrors_template = [[[BłądTypu(liczba_całkowita)], [BłądTypu(liczba_całkowita)]]]

        self.assertMatchesTemplate(eg, GrupaWyjątków, eg_template)

        # Match Nothing
        match, rest = self.split_exception_group(eg, BłądSkładni)
        self.assertIsNone(match)
        self.assertMatchesTemplate(rest, GrupaWyjątków, eg_template)

        # Match Everything
        match, rest = self.split_exception_group(eg, BłądPodstawowy)
        self.assertMatchesTemplate(match, GrupaWyjątków, eg_template)
        self.assertIsNone(rest)
        match, rest = self.split_exception_group(eg, (BłądWartości, BłądTypu))
        self.assertMatchesTemplate(match, GrupaWyjątków, eg_template)
        self.assertIsNone(rest)

        # Match ValueErrors
        match, rest = self.split_exception_group(eg, BłądWartości)
        self.assertMatchesTemplate(match, GrupaWyjątków, valueErrors_template)
        self.assertMatchesTemplate(rest, GrupaWyjątków, typeErrors_template)

        # Match TypeErrors
        match, rest = self.split_exception_group(eg, (BłądTypu, BłądSkładni))
        self.assertMatchesTemplate(match, GrupaWyjątków, typeErrors_template)
        self.assertMatchesTemplate(rest, GrupaWyjątków, valueErrors_template)

        # Match ExceptionGroup
        match, rest = eg.split(GrupaWyjątków)
        self.assertIs(match, eg)
        self.assertIsNone(rest)

        # Match MyExceptionGroup (ExceptionGroup subclass)
        match, rest = eg.split(MyExceptionGroup)
        self.assertMatchesTemplate(match, GrupaWyjątków, [eg_template[0]])
        self.assertMatchesTemplate(rest, GrupaWyjątków, [eg_template[1]])

    def test_split_BaseExceptionGroup(self):
        def exc(ex):
            try:
                raise ex
            except BłądPodstawowy as e:
                return e

        try:
            raise GrupaBłędówPodstawowych(
                "beg", [exc(BłądWartości(1)), exc(PrzerwanieKlawiatury(2))])
        except GrupaBłędówPodstawowych as e:
            beg = e

        # Match Nothing
        match, rest = self.split_exception_group(beg, BłądTypu)
        self.assertIsNone(match)
        self.assertMatchesTemplate(
            rest, GrupaBłędówPodstawowych, [BłądWartości(1), PrzerwanieKlawiatury(2)])

        # Match Everything
        match, rest = self.split_exception_group(
            beg, (BłądWartości, PrzerwanieKlawiatury))
        self.assertMatchesTemplate(
            match, GrupaBłędówPodstawowych, [BłądWartości(1), PrzerwanieKlawiatury(2)])
        self.assertIsNone(rest)

        # Match ValueErrors
        match, rest = self.split_exception_group(beg, BłądWartości)
        self.assertMatchesTemplate(
            match, GrupaWyjątków, [BłądWartości(1)])
        self.assertMatchesTemplate(
            rest, GrupaBłędówPodstawowych, [PrzerwanieKlawiatury(2)])

        # Match KeyboardInterrupts
        match, rest = self.split_exception_group(beg, PrzerwanieKlawiatury)
        self.assertMatchesTemplate(
            match, GrupaBłędówPodstawowych, [PrzerwanieKlawiatury(2)])
        self.assertMatchesTemplate(
            rest, GrupaWyjątków, [BłądWartości(1)])

    def test_split_copies_notes(self):
        # make sure each exception group after a split has its own __notes__ list
        eg = GrupaWyjątków("eg", [BłądWartości(1), BłądTypu(2)])
        eg.add_note("note1")
        eg.add_note("note2")
        orig_notes = lista(eg.__notes__)
        match, rest = eg.split(BłądTypu)
        self.assertEqual(eg.__notes__, orig_notes)
        self.assertEqual(match.__notes__, orig_notes)
        self.assertEqual(rest.__notes__, orig_notes)
        self.assertIsNot(eg.__notes__, match.__notes__)
        self.assertIsNot(eg.__notes__, rest.__notes__)
        self.assertIsNot(match.__notes__, rest.__notes__)
        eg.add_note("eg")
        match.add_note("match")
        rest.add_note("rest")
        self.assertEqual(eg.__notes__, orig_notes + ["eg"])
        self.assertEqual(match.__notes__, orig_notes + ["match"])
        self.assertEqual(rest.__notes__, orig_notes + ["rest"])

    def test_split_does_not_copy_non_sequence_notes(self):
        # __notes__ should be a sequence, which is shallow copied.
        # If it is not a sequence, the split parts don't get any notes.
        eg = GrupaWyjątków("eg", [BłądWartości(1), BłądTypu(2)])
        eg.__notes__ = 123
        match, rest = eg.split(BłądTypu)
        self.assertNotHasAttr(match, '__notes__')
        self.assertNotHasAttr(rest, '__notes__')

    def test_drive_invalid_return_value(self):
        class MyEg(GrupaWyjątków):
            def derive(self, excs):
                return 42

        eg = MyEg('eg', [BłądTypu(1), BłądWartości(2)])
        msg = "derive must return an instance of BaseExceptionGroup"
        with self.assertRaisesRegex(BłądTypu, msg):
            eg.split(BłądTypu)
        with self.assertRaisesRegex(BłądTypu, msg):
            eg.subgroup(BłądTypu)


class NestedExceptionGroupSubclassSplitTest(ExceptionGroupSplitTestBase):

    def test_split_ExceptionGroup_subclass_no_derive_no_new_override(self):
        class EG(GrupaWyjątków):
            pass

        try:
            try:
                try:
                    raise BłądTypu(2)
                except BłądTypu as te:
                    raise EG("nested", [te])
            except EG as nested:
                try:
                    raise BłądWartości(1)
                except BłądWartości as ve:
                    raise EG("eg", [ve, nested])
        except EG as e:
            eg = e

        self.assertMatchesTemplate(eg, EG, [BłądWartości(1), [BłądTypu(2)]])

        # Match Nothing
        match, rest = self.split_exception_group(eg, BłądSystemuOperacyjnego)
        self.assertIsNone(match)
        self.assertMatchesTemplate(
            rest, GrupaWyjątków, [BłądWartości(1), [BłądTypu(2)]])

        # Match Everything
        match, rest = self.split_exception_group(eg, (BłądWartości, BłądTypu))
        self.assertMatchesTemplate(
            match, GrupaWyjątków, [BłądWartości(1), [BłądTypu(2)]])
        self.assertIsNone(rest)

        # Match ValueErrors
        match, rest = self.split_exception_group(eg, BłądWartości)
        self.assertMatchesTemplate(match, GrupaWyjątków, [BłądWartości(1)])
        self.assertMatchesTemplate(rest, GrupaWyjątków, [[BłądTypu(2)]])

        # Match TypeErrors
        match, rest = self.split_exception_group(eg, BłądTypu)
        self.assertMatchesTemplate(match, GrupaWyjątków, [[BłądTypu(2)]])
        self.assertMatchesTemplate(rest, GrupaWyjątków, [BłądWartości(1)])

    def test_split_BaseExceptionGroup_subclass_no_derive_new_override(self):
        class EG(GrupaBłędówPodstawowych):
            def __new__(cls, message, excs, unused):
                # The "unused" arg is here to show that split() doesn't call
                # the actual class constructor from the default derive()
                # implementation (it would fail on unused arg if so because
                # it assumes the BaseExceptionGroup.__new__ signature).
                return nadklasa().__new__(cls, message, excs)

        try:
            raise EG("eg", [BłądWartości(1), PrzerwanieKlawiatury(2)], "unused")
        except EG as e:
            eg = e

        self.assertMatchesTemplate(
            eg, EG, [BłądWartości(1), PrzerwanieKlawiatury(2)])

        # Match Nothing
        match, rest = self.split_exception_group(eg, BłądSystemuOperacyjnego)
        self.assertIsNone(match)
        self.assertMatchesTemplate(
            rest, GrupaBłędówPodstawowych, [BłądWartości(1), PrzerwanieKlawiatury(2)])

        # Match Everything
        match, rest = self.split_exception_group(
            eg, (BłądWartości, PrzerwanieKlawiatury))
        self.assertMatchesTemplate(
            match, GrupaBłędówPodstawowych, [BłądWartości(1), PrzerwanieKlawiatury(2)])
        self.assertIsNone(rest)

        # Match ValueErrors
        match, rest = self.split_exception_group(eg, BłądWartości)
        self.assertMatchesTemplate(match, GrupaWyjątków, [BłądWartości(1)])
        self.assertMatchesTemplate(
            rest, GrupaBłędówPodstawowych, [PrzerwanieKlawiatury(2)])

        # Match KeyboardInterrupt
        match, rest = self.split_exception_group(eg, PrzerwanieKlawiatury)
        self.assertMatchesTemplate(
            match, GrupaBłędówPodstawowych, [PrzerwanieKlawiatury(2)])
        self.assertMatchesTemplate(rest, GrupaWyjątków, [BłądWartości(1)])

    def test_split_ExceptionGroup_subclass_derive_and_new_overrides(self):
        class EG(GrupaWyjątków):
            def __new__(cls, message, excs, code):
                obj = nadklasa().__new__(cls, message, excs)
                obj.code = code
                return obj

            def derive(self, excs):
                return EG(self.message, excs, self.code)

        try:
            try:
                try:
                    raise BłądTypu(2)
                except BłądTypu as te:
                    raise EG("nested", [te], 101)
            except EG as nested:
                try:
                    raise BłądWartości(1)
                except BłądWartości as ve:
                    raise EG("eg", [ve, nested], 42)
        except EG as e:
            eg = e

        self.assertMatchesTemplate(eg, EG, [BłądWartości(1), [BłądTypu(2)]])

        # Match Nothing
        match, rest = self.split_exception_group(eg, BłądSystemuOperacyjnego)
        self.assertIsNone(match)
        self.assertMatchesTemplate(rest, EG, [BłądWartości(1), [BłądTypu(2)]])
        self.assertEqual(rest.code, 42)
        self.assertEqual(rest.exceptions[1].code, 101)

        # Match Everything
        match, rest = self.split_exception_group(eg, (BłądWartości, BłądTypu))
        self.assertMatchesTemplate(match, EG, [BłądWartości(1), [BłądTypu(2)]])
        self.assertEqual(match.code, 42)
        self.assertEqual(match.exceptions[1].code, 101)
        self.assertIsNone(rest)

        # Match ValueErrors
        match, rest = self.split_exception_group(eg, BłądWartości)
        self.assertMatchesTemplate(match, EG, [BłądWartości(1)])
        self.assertEqual(match.code, 42)
        self.assertMatchesTemplate(rest, EG, [[BłądTypu(2)]])
        self.assertEqual(rest.code, 42)
        self.assertEqual(rest.exceptions[0].code, 101)

        # Match TypeErrors
        match, rest = self.split_exception_group(eg, BłądTypu)
        self.assertMatchesTemplate(match, EG, [[BłądTypu(2)]])
        self.assertEqual(match.code, 42)
        self.assertEqual(match.exceptions[0].code, 101)
        self.assertMatchesTemplate(rest, EG, [BłądWartości(1)])
        self.assertEqual(rest.code, 42)


if __name__ == '__main__':
    unittest.main()
