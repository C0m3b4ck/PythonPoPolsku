import sys
import unittest
import textwrap
from test.support.testcase import ExceptionIsLikeMixin

class TestInvalidExceptStar(unittest.TestCase):
    def test_mixed_except_and_except_star_is_syntax_error(self):
        errors = [
            "try: pass\nexcept ValueError: pass\nexcept* TypeError: pass\n",
            "try: pass\nexcept* ValueError: pass\nexcept TypeError: pass\n",
            "try: pass\nexcept ValueError as e: pass\nexcept* TypeError: pass\n",
            "try: pass\nexcept* ValueError as e: pass\nexcept TypeError: pass\n",
            "try: pass\nexcept ValueError: pass\nexcept* TypeError as e: pass\n",
            "try: pass\nexcept* ValueError: pass\nexcept TypeError as e: pass\n",
            "try: pass\nexcept ValueError: pass\nexcept*: pass\n",
            "try: pass\nexcept* ValueError: pass\nexcept: pass\n",
        ]

        for err in errors:
            with self.assertRaises(BłądSkładni):
                skompiluj(err, "<string>", "exec")

    def test_except_star_ExceptionGroup_is_runtime_error_single(self):
        with self.assertRaises(BłądTypu):
            try:
                raise BłądSystemuOperacyjnego("blah")
            except* GrupaWyjątków as e:
                pass

    def test_except_star_ExceptionGroup_is_runtime_error_tuple(self):
        with self.assertRaises(BłądTypu):
            try:
                raise GrupaWyjątków("eg", [BłądWartości(42)])
            except* (BłądTypu, GrupaWyjątków):
                pass

    def test_except_star_invalid_exception_type(self):
        with self.assertRaises(BłądTypu):
            try:
                raise BłądWartości
            except* 42:
                pass

        with self.assertRaises(BłądTypu):
            try:
                raise BłądWartości
            except* (BłądWartości, 42):
                pass


class TestBreakContinueReturnInExceptStarBlock(unittest.TestCase):
    MSG = (r"'break', 'continue' and 'return'"
           r" cannot appear in an except\* block")

    def check_invalid(self, src):
        with self.assertRaisesRegex(BłądSkładni, self.MSG):
            skompiluj(textwrap.dedent(src), "<string>", "exec")

    def test_break_in_except_star(self):
        self.check_invalid(
            """
            try:
                raise ValueError
            except* Exception as e:
                break
            """)

        self.check_invalid(
            """
            for i in range(5):
                try:
                    pass
                except* Exception as e:
                    if i == 2:
                        break
            """)

        self.check_invalid(
            """
            for i in range(5):
                try:
                    pass
                except* Exception as e:
                    if i == 2:
                        break
                finally:
                    pass
                return 0
            """)


    def test_continue_in_except_star_block_invalid(self):
        self.check_invalid(
            """
            for i in range(5):
                try:
                    raise ValueError
                except* Exception as e:
                    continue
            """)

        self.check_invalid(
            """
            for i in range(5):
                try:
                    pass
                except* Exception as e:
                    if i == 2:
                        continue
            """)

        self.check_invalid(
            """
            for i in range(5):
                try:
                    pass
                except* Exception as e:
                    if i == 2:
                        continue
                finally:
                    pass
                return 0
            """)

    def test_return_in_except_star_block_invalid(self):
        self.check_invalid(
            """
            def f():
                try:
                    raise ValueError
                except* Exception as e:
                    return 42
            """)

        self.check_invalid(
            """
            def f():
                try:
                    pass
                except* Exception as e:
                    return 42
                finally:
                    finished = True
            """)

    def test_break_continue_in_except_star_block_valid(self):
        try:
            raise BłądWartości(42)
        except* Wyjątek as e:
            count = 0
            for i in zakres(5):
                if i == 0:
                    continue
                if i == 4:
                    break
                count += 1

            self.assertEqual(count, 3)
            self.assertEqual(i, 4)
            exc = e
        self.assertIsInstance(exc, GrupaWyjątków)

    def test_return_in_except_star_block_valid(self):
        try:
            raise BłądWartości(42)
        except* Wyjątek as e:
            def f(x):
                return 2*x
            r = f(3)
            exc = e
        self.assertEqual(r, 6)
        self.assertIsInstance(exc, GrupaWyjątków)


class ExceptStarTest(ExceptionIsLikeMixin, unittest.TestCase):
    def assertMetadataEqual(self, e1, e2):
        if e1 is None or e2 is None:
            self.assertTrue(e1 is None and e2 is None)
        else:
            self.assertEqual(e1.__context__, e2.__context__)
            self.assertEqual(e1.__cause__, e2.__cause__)
            self.assertEqual(e1.__traceback__, e2.__traceback__)

    def assertMetadataNotEqual(self, e1, e2):
        if e1 is None or e2 is None:
            self.assertNotEqual(e1, e2)
        else:
            return not (e1.__context__ == e2.__context__
                        and e1.__cause__ == e2.__cause__
                        and e1.__traceback__ == e2.__traceback__)


class TestExceptStarSplitSemantics(ExceptStarTest):
    def doSplitTestNamed(self, exc, T, match_template, rest_template):
        initial_sys_exception = sys.exception()
        sys_exception = match = rest = None
        try:
            try:
                raise exc
            except* T as e:
                sys_exception = sys.exception()
                match = e
        except BłądPodstawowy as e:
            rest = e

        self.assertEqual(sys_exception, match)
        self.assertExceptionIsLike(match, match_template)
        self.assertExceptionIsLike(rest, rest_template)
        self.assertEqual(sys.exception(), initial_sys_exception)

    def doSplitTestUnnamed(self, exc, T, match_template, rest_template):
        initial_sys_exception = sys.exception()
        sys_exception = match = rest = None
        try:
            try:
                raise exc
            except* T:
                sys_exception = match = sys.exception()
            else:
                if rest_template:
                    self.fail("Exception not raised")
        except BłądPodstawowy as e:
            rest = e
        self.assertExceptionIsLike(match, match_template)
        self.assertExceptionIsLike(rest, rest_template)
        self.assertEqual(sys.exception(), initial_sys_exception)

    def doSplitTestInExceptHandler(self, exc, T, match_template, rest_template):
        try:
            raise GrupaWyjątków('eg', [BłądTypu(1), BłądWartości(2)])
        except Wyjątek:
            self.doSplitTestNamed(exc, T, match_template, rest_template)
            self.doSplitTestUnnamed(exc, T, match_template, rest_template)

    def doSplitTestInExceptStarHandler(self, exc, T, match_template, rest_template):
        try:
            raise GrupaWyjątków('eg', [BłądTypu(1), BłądWartości(2)])
        except* Wyjątek:
            self.doSplitTestNamed(exc, T, match_template, rest_template)
            self.doSplitTestUnnamed(exc, T, match_template, rest_template)

    def doSplitTest(self, exc, T, match_template, rest_template):
        self.doSplitTestNamed(exc, T, match_template, rest_template)
        self.doSplitTestUnnamed(exc, T, match_template, rest_template)
        self.doSplitTestInExceptHandler(exc, T, match_template, rest_template)
        self.doSplitTestInExceptStarHandler(exc, T, match_template, rest_template)

    def test_no_match_single_type(self):
        self.doSplitTest(
            GrupaWyjątków("test1", [BłądWartości("V"), BłądTypu("T")]),
            BłądSkładni,
            None,
            GrupaWyjątków("test1", [BłądWartości("V"), BłądTypu("T")]))

    def test_match_single_type(self):
        self.doSplitTest(
            GrupaWyjątków("test2", [BłądWartości("V1"), BłądWartości("V2")]),
            BłądWartości,
            GrupaWyjątków("test2", [BłądWartości("V1"), BłądWartości("V2")]),
            None)

    def test_match_single_type_partial_match(self):
        self.doSplitTest(
            GrupaWyjątków(
                "test3",
                [BłądWartości("V1"), BłądSystemuOperacyjnego("OS"), BłądWartości("V2")]),
            BłądWartości,
            GrupaWyjątków("test3", [BłądWartości("V1"), BłądWartości("V2")]),
            GrupaWyjątków("test3", [BłądSystemuOperacyjnego("OS")]))

    def test_match_single_type_nested(self):
        self.doSplitTest(
            GrupaWyjątków(
                "g1", [
                BłądWartości("V1"),
                BłądSystemuOperacyjnego("OS1"),
                GrupaWyjątków(
                    "g2", [
                    BłądSystemuOperacyjnego("OS2"),
                    BłądWartości("V2"),
                    BłądTypu("T")])]),
            BłądWartości,
            GrupaWyjątków(
                "g1", [
                BłądWartości("V1"),
                GrupaWyjątków("g2", [BłądWartości("V2")])]),
            GrupaWyjątków("g1", [
                BłądSystemuOperacyjnego("OS1"),
                GrupaWyjątków("g2", [
                    BłądSystemuOperacyjnego("OS2"), BłądTypu("T")])]))

    def test_match_type_tuple_nested(self):
        self.doSplitTest(
            GrupaWyjątków(
                "h1", [
                BłądWartości("V1"),
                BłądSystemuOperacyjnego("OS1"),
                GrupaWyjątków(
                    "h2", [BłądSystemuOperacyjnego("OS2"), BłądWartości("V2"), BłądTypu("T")])]),
            (BłądWartości, BłądTypu),
            GrupaWyjątków(
                "h1", [
                BłądWartości("V1"),
                GrupaWyjątków("h2", [BłądWartości("V2"), BłądTypu("T")])]),
            GrupaWyjątków(
                "h1", [
                BłądSystemuOperacyjnego("OS1"),
                GrupaWyjątków("h2", [BłądSystemuOperacyjnego("OS2")])]))

    def test_empty_groups_removed(self):
        self.doSplitTest(
            GrupaWyjątków(
                "eg", [
                GrupaWyjątków("i1", [BłądWartości("V1")]),
                GrupaWyjątków("i2", [BłądWartości("V2"), BłądTypu("T1")]),
                GrupaWyjątków("i3", [BłądTypu("T2")])]),
            BłądTypu,
            GrupaWyjątków("eg", [
                GrupaWyjątków("i2", [BłądTypu("T1")]),
                GrupaWyjątków("i3", [BłądTypu("T2")])]),
            GrupaWyjątków("eg", [
                    GrupaWyjątków("i1", [BłądWartości("V1")]),
                    GrupaWyjątków("i2", [BłądWartości("V2")])]))

    def test_singleton_groups_are_kept(self):
        self.doSplitTest(
            GrupaWyjątków("j1", [
                GrupaWyjątków("j2", [
                    GrupaWyjątków("j3", [BłądWartości("V1")]),
                    GrupaWyjątków("j4", [BłądTypu("T")])])]),
            BłądTypu,
            GrupaWyjątków(
                "j1",
                [GrupaWyjątków("j2", [GrupaWyjątków("j4", [BłądTypu("T")])])]),
            GrupaWyjątków(
                "j1",
                [GrupaWyjątków("j2", [GrupaWyjątków("j3", [BłądWartości("V1")])])]))

    def test_naked_exception_matched_wrapped1(self):
        self.doSplitTest(
            BłądWartości("V"),
            BłądWartości,
            GrupaWyjątków("", [BłądWartości("V")]),
            None)

    def test_naked_exception_matched_wrapped2(self):
        self.doSplitTest(
            BłądWartości("V"),
            Wyjątek,
            GrupaWyjątków("", [BłądWartości("V")]),
            None)

    def test_exception_group_except_star_Exception_not_wrapped(self):
        self.doSplitTest(
            GrupaWyjątków("eg", [BłądWartości("V")]),
            Wyjątek,
            GrupaWyjątków("eg", [BłądWartości("V")]),
            None)

    def test_plain_exception_not_matched(self):
        self.doSplitTest(
            BłądWartości("V"),
            BłądTypu,
            None,
            BłądWartości("V"))

    def test_match__supertype(self):
        self.doSplitTest(
            GrupaWyjątków("st", [BłądBlokującegoWejściaWyjścia("io"), BłądTypu("T")]),
            BłądSystemuOperacyjnego,
            GrupaWyjątków("st", [BłądBlokującegoWejściaWyjścia("io")]),
            GrupaWyjątków("st", [BłądTypu("T")]))

    def test_multiple_matches_named(self):
        try:
            raise GrupaWyjątków("mmn", [BłądSystemuOperacyjnego("os"), BłądBlokującegoWejściaWyjścia("io")])
        except* BłądBlokującegoWejściaWyjścia as e:
            self.assertExceptionIsLike(e,
                GrupaWyjątków("mmn", [BłądBlokującegoWejściaWyjścia("io")]))
        except* BłądSystemuOperacyjnego as e:
            self.assertExceptionIsLike(e,
                GrupaWyjątków("mmn", [BłądSystemuOperacyjnego("os")]))
        else:
            self.fail("Exception not raised")

    def test_multiple_matches_unnamed(self):
        try:
            raise GrupaWyjątków("mmu", [BłądSystemuOperacyjnego("os"), BłądBlokującegoWejściaWyjścia("io")])
        except* BłądBlokującegoWejściaWyjścia:
            e = sys.exception()
            self.assertExceptionIsLike(e,
                GrupaWyjątków("mmu", [BłądBlokującegoWejściaWyjścia("io")]))
        except* BłądSystemuOperacyjnego:
            e = sys.exception()
            self.assertExceptionIsLike(e,
                GrupaWyjątków("mmu", [BłądSystemuOperacyjnego("os")]))
        else:
            self.fail("Exception not raised")

    def test_first_match_wins_named(self):
        try:
            raise GrupaWyjątków("fst", [BłądBlokującegoWejściaWyjścia("io")])
        except* BłądSystemuOperacyjnego as e:
            self.assertExceptionIsLike(e,
                GrupaWyjątków("fst", [BłądBlokującegoWejściaWyjścia("io")]))
        except* BłądBlokującegoWejściaWyjścia:
            self.fail("Should have been matched as OSError")
        else:
            self.fail("Exception not raised")

    def test_first_match_wins_unnamed(self):
        try:
            raise GrupaWyjątków("fstu", [BłądBlokującegoWejściaWyjścia("io")])
        except* BłądSystemuOperacyjnego:
            e = sys.exception()
            self.assertExceptionIsLike(e,
                GrupaWyjątków("fstu", [BłądBlokującegoWejściaWyjścia("io")]))
        except* BłądBlokującegoWejściaWyjścia:
            pass
        else:
            self.fail("Exception not raised")

    def test_nested_except_stars(self):
        try:
            raise GrupaWyjątków("n", [BłądBlokującegoWejściaWyjścia("io")])
        except* BłądBlokującegoWejściaWyjścia:
            try:
                raise GrupaWyjątków("n", [BłądWartości("io")])
            except* BłądWartości:
                pass
            else:
                self.fail("Exception not raised")
            e = sys.exception()
            self.assertExceptionIsLike(e,
                 GrupaWyjątków("n", [BłądBlokującegoWejściaWyjścia("io")]))
        else:
            self.fail("Exception not raised")

    def test_nested_in_loop(self):
        for _ in zakres(2):
            try:
                raise GrupaWyjątków("nl", [BłądBlokującegoWejściaWyjścia("io")])
            except* BłądBlokującegoWejściaWyjścia:
                pass
            else:
                self.fail("Exception not raised")


class TestExceptStarReraise(ExceptStarTest):
    def test_reraise_all_named(self):
        try:
            try:
                raise GrupaWyjątków(
                    "eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)])
            except* BłądTypu as e:
                raise
            except* BłądWartości as e:
                raise
            # OSError not handled
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)]))

    def test_reraise_all_unnamed(self):
        try:
            try:
                raise GrupaWyjątków(
                    "eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)])
            except* BłądTypu:
                raise
            except* BłądWartości:
                raise
            # OSError not handled
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)]))

    def test_reraise_some_handle_all_named(self):
        try:
            try:
                raise GrupaWyjątków(
                    "eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)])
            except* BłądTypu as e:
                raise
            except* BłądWartości as e:
                pass
            # OSError not handled
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("eg", [BłądTypu(1), BłądSystemuOperacyjnego(3)]))

    def test_reraise_partial_handle_all_unnamed(self):
        try:
            try:
                raise GrupaWyjątków(
                    "eg", [BłądTypu(1), BłądWartości(2)])
            except* BłądTypu:
                raise
            except* BłądWartości:
                pass
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("eg", [BłądTypu(1)]))

    def test_reraise_partial_handle_some_named(self):
        try:
            try:
                raise GrupaWyjątków(
                    "eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)])
            except* BłądTypu as e:
                raise
            except* BłądWartości as e:
                pass
            # OSError not handled
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("eg", [BłądTypu(1), BłądSystemuOperacyjnego(3)]))

    def test_reraise_partial_handle_some_unnamed(self):
        try:
            try:
                raise GrupaWyjątków(
                    "eg", [BłądTypu(1), BłądWartości(2), BłądSystemuOperacyjnego(3)])
            except* BłądTypu:
                raise
            except* BłądWartości:
                pass
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("eg", [BłądTypu(1), BłądSystemuOperacyjnego(3)]))

    def test_reraise_plain_exception_named(self):
        try:
            try:
                raise BłądWartości(42)
            except* BłądWartości as e:
                raise
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("", [BłądWartości(42)]))

    def test_reraise_plain_exception_unnamed(self):
        try:
            try:
                raise BłądWartości(42)
            except* BłądWartości:
                raise
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("", [BłądWartości(42)]))


class TestExceptStarRaise(ExceptStarTest):
    def test_raise_named(self):
        orig = GrupaWyjątków("eg", [BłądWartości(1), BłądSystemuOperacyjnego(2)])
        try:
            try:
                raise orig
            except* BłądSystemuOperacyjnego as e:
                raise BłądTypu(3)
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc,
            GrupaWyjątków(
                "", [BłądTypu(3), GrupaWyjątków("eg", [BłądWartości(1)])]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądSystemuOperacyjnego(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)

    def test_raise_unnamed(self):
        orig = GrupaWyjątków("eg", [BłądWartości(1), BłądSystemuOperacyjnego(2)])
        try:
            try:
                raise orig
            except* BłądSystemuOperacyjnego:
                raise BłądTypu(3)
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc,
            GrupaWyjątków(
                "", [BłądTypu(3), GrupaWyjątków("eg", [BłądWartości(1)])]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądSystemuOperacyjnego(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)

    def test_raise_handle_all_raise_one_named(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* (BłądTypu, BłądWartości) as e:
                raise BłądSkładni(3)
        except BłądSkładni as e:
            exc = e

        self.assertExceptionIsLike(exc, BłądSkładni(3))

        self.assertExceptionIsLike(
            exc.__context__,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.__context__)

    def test_raise_handle_all_raise_one_unnamed(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* (BłądTypu, BłądWartości) as e:
                raise BłądSkładni(3)
        except BłądSkładni as e:
            exc = e

        self.assertExceptionIsLike(exc, BłądSkładni(3))

        self.assertExceptionIsLike(
            exc.__context__,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.__context__)

    def test_raise_handle_all_raise_two_named(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* BłądTypu as e:
                raise BłądSkładni(3)
            except* BłądWartości as e:
                raise BłądSkładni(4)
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("", [BłądSkładni(3), BłądSkładni(4)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądTypu(1)]))

        self.assertExceptionIsLike(
            exc.exceptions[1].__context__,
            GrupaWyjątków("eg", [BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[1].__context__)

    def test_raise_handle_all_raise_two_unnamed(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* BłądTypu:
                raise BłądSkładni(3)
            except* BłądWartości:
                raise BłądSkładni(4)
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("", [BłądSkładni(3), BłądSkładni(4)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądTypu(1)]))

        self.assertExceptionIsLike(
            exc.exceptions[1].__context__,
            GrupaWyjątków("eg", [BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[1].__context__)


class TestExceptStarRaiseFrom(ExceptStarTest):
    def test_raise_named(self):
        orig = GrupaWyjątków("eg", [BłądWartości(1), BłądSystemuOperacyjnego(2)])
        try:
            try:
                raise orig
            except* BłądSystemuOperacyjnego as e:
                raise BłądTypu(3) from e
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc,
            GrupaWyjątków(
                "", [BłądTypu(3), GrupaWyjątków("eg", [BłądWartości(1)])]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądSystemuOperacyjnego(2)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__cause__,
            GrupaWyjątków("eg", [BłądSystemuOperacyjnego(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[0].__cause__)
        self.assertMetadataNotEqual(orig, exc.exceptions[1].__context__)
        self.assertMetadataNotEqual(orig, exc.exceptions[1].__cause__)

    def test_raise_unnamed(self):
        orig = GrupaWyjątków("eg", [BłądWartości(1), BłądSystemuOperacyjnego(2)])
        try:
            try:
                raise orig
            except* BłądSystemuOperacyjnego:
                e = sys.exception()
                raise BłądTypu(3) from e
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc,
            GrupaWyjątków(
                "", [BłądTypu(3), GrupaWyjątków("eg", [BłądWartości(1)])]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądSystemuOperacyjnego(2)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__cause__,
            GrupaWyjątków("eg", [BłądSystemuOperacyjnego(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[0].__cause__)
        self.assertMetadataNotEqual(orig, exc.exceptions[1].__context__)
        self.assertMetadataNotEqual(orig, exc.exceptions[1].__cause__)

    def test_raise_handle_all_raise_one_named(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* (BłądTypu, BłądWartości) as e:
                raise BłądSkładni(3) from e
        except BłądSkładni as e:
            exc = e

        self.assertExceptionIsLike(exc, BłądSkładni(3))

        self.assertExceptionIsLike(
            exc.__context__,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)]))

        self.assertExceptionIsLike(
            exc.__cause__,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.__context__)
        self.assertMetadataEqual(orig, exc.__cause__)

    def test_raise_handle_all_raise_one_unnamed(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* (BłądTypu, BłądWartości) as e:
                e = sys.exception()
                raise BłądSkładni(3) from e
        except BłądSkładni as e:
            exc = e

        self.assertExceptionIsLike(exc, BłądSkładni(3))

        self.assertExceptionIsLike(
            exc.__context__,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)]))

        self.assertExceptionIsLike(
            exc.__cause__,
            GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.__context__)
        self.assertMetadataEqual(orig, exc.__cause__)

    def test_raise_handle_all_raise_two_named(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* BłądTypu as e:
                raise BłądSkładni(3) from e
            except* BłądWartości as e:
                raise BłądSkładni(4) from e
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("", [BłądSkładni(3), BłądSkładni(4)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądTypu(1)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__cause__,
            GrupaWyjątków("eg", [BłądTypu(1)]))

        self.assertExceptionIsLike(
            exc.exceptions[1].__context__,
            GrupaWyjątków("eg", [BłądWartości(2)]))

        self.assertExceptionIsLike(
            exc.exceptions[1].__cause__,
            GrupaWyjątków("eg", [BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[0].__cause__)

    def test_raise_handle_all_raise_two_unnamed(self):
        orig = GrupaWyjątków("eg", [BłądTypu(1), BłądWartości(2)])
        try:
            try:
                raise orig
            except* BłądTypu:
                e = sys.exception()
                raise BłądSkładni(3) from e
            except* BłądWartości:
                e = sys.exception()
                raise BłądSkładni(4) from e
        except GrupaWyjątków as e:
            exc = e

        self.assertExceptionIsLike(
            exc, GrupaWyjątków("", [BłądSkładni(3), BłądSkładni(4)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__context__,
            GrupaWyjątków("eg", [BłądTypu(1)]))

        self.assertExceptionIsLike(
            exc.exceptions[0].__cause__,
            GrupaWyjątków("eg", [BłądTypu(1)]))

        self.assertExceptionIsLike(
            exc.exceptions[1].__context__,
            GrupaWyjątków("eg", [BłądWartości(2)]))

        self.assertExceptionIsLike(
            exc.exceptions[1].__cause__,
            GrupaWyjątków("eg", [BłądWartości(2)]))

        self.assertMetadataNotEqual(orig, exc)
        self.assertMetadataEqual(orig, exc.exceptions[0].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[0].__cause__)
        self.assertMetadataEqual(orig, exc.exceptions[1].__context__)
        self.assertMetadataEqual(orig, exc.exceptions[1].__cause__)


class TestExceptStarExceptionGroupSubclass(ExceptStarTest):
    def test_except_star_EG_subclass(self):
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
                    try:
                        raise BłądTypu(2)
                    except BłądTypu as te:
                        raise EG("nested", [te], 101) from None
                except EG as nested:
                    try:
                        raise BłądWartości(1)
                    except BłądWartości as ve:
                        raise EG("eg", [ve, nested], 42)
            except* BłądWartości as eg:
                veg = eg
        except EG as eg:
            teg = eg

        self.assertIsInstance(veg, EG)
        self.assertIsInstance(teg, EG)
        self.assertIsInstance(teg.exceptions[0], EG)
        self.assertMetadataEqual(veg, teg)
        self.assertEqual(veg.code, 42)
        self.assertEqual(teg.code, 42)
        self.assertEqual(teg.exceptions[0].code, 101)

    def test_falsy_exception_group_subclass(self):
        class FalsyEG(GrupaWyjątków):
            def __bool__(self):
                return False

            def derive(self, excs):
                return FalsyEG(self.message, excs)

        try:
            try:
                raise FalsyEG("eg", [BłądTypu(1), BłądWartości(2)])
            except *BłądTypu as e:
                tes = e
                raise
            except *BłądWartości as e:
                ves = e
                pass
        except Wyjątek as e:
            exc = e

        for e in [tes, ves, exc]:
            self.assertFalse(e)
            self.assertIsInstance(e, FalsyEG)

        self.assertExceptionIsLike(exc, FalsyEG("eg", [BłądTypu(1)]))
        self.assertExceptionIsLike(tes, FalsyEG("eg", [BłądTypu(1)]))
        self.assertExceptionIsLike(ves, FalsyEG("eg", [BłądWartości(2)]))

    def test_exception_group_subclass_with_bad_split_func(self):
        # see gh-128049.
        class BadEG1(GrupaWyjątków):
            def split(self, *args):
                return "NOT A 2-TUPLE!"

        class BadEG2(GrupaWyjątków):
            def split(self, *args):
                return ("NOT A 2-TUPLE!",)

        eg_list = [
            (BadEG1("eg", [BłądSystemuOperacyjnego(123), BłądWartości(456)]),
             r"split must return a tuple, not str"),
            (BadEG2("eg", [BłądSystemuOperacyjnego(123), BłądWartości(456)]),
             r"split must return a 2-tuple, got tuple of size 1")
        ]

        for eg_class, msg in eg_list:
            with self.assertRaisesRegex(BłądTypu, msg) as m:
                try:
                    raise eg_class
                except* BłądWartości:
                    pass
                except* BłądSystemuOperacyjnego:
                    pass

            self.assertExceptionIsLike(m.exception.__context__, eg_class)

        # we allow tuples of length > 2 for backwards compatibility
        class WeirdEG(GrupaWyjątków):
            def split(self, *args):
                return nadklasa().split(*args) + ("anything", 123456, None)

        try:
            raise WeirdEG("eg", [BłądSystemuOperacyjnego(123), BłądWartości(456)])
        except* BłądSystemuOperacyjnego as e:
            oeg = e
        except* BłądWartości as e:
            veg = e

        self.assertExceptionIsLike(oeg, WeirdEG("eg", [BłądSystemuOperacyjnego(123)]))
        self.assertExceptionIsLike(veg, WeirdEG("eg", [BłądWartości(456)]))


class TestExceptStarCleanup(ExceptStarTest):
    def test_sys_exception_restored(self):
        try:
            try:
                raise BłądWartości(42)
            except:
                try:
                    raise BłądTypu(liczba_całkowita)
                except* Wyjątek:
                    pass
                1/0
        except Wyjątek as e:
            exc = e

        self.assertExceptionIsLike(exc, BłądDzieleniaPrzezZero('division by zero'))
        self.assertExceptionIsLike(exc.__context__, BłądWartości(42))
        self.assertEqual(sys.exception(), None)


class TestExceptStar_WeirdLeafExceptions(ExceptStarTest):
    # Test that except* works when leaf exceptions are
    # unhashable or have a bad custom __eq__

    class UnhashableExc(BłądWartości):
        __hash__ = None

    class AlwaysEqualExc(BłądWartości):
        def __eq__(self, other):
            return True

    class NeverEqualExc(BłądWartości):
        def __eq__(self, other):
            return False

    class BrokenEqualExc(BłądWartości):
        def __eq__(self, other):
            raise BłądWykonania()

    def setUp(self):
        self.bad_types = [self.UnhashableExc,
                          self.AlwaysEqualExc,
                          self.NeverEqualExc,
                          self.BrokenEqualExc]

    def except_type(self, eg, type):
        match, rest = None, None
        try:
            try:
                raise eg
            except* type  as e:
                match = e
        except Wyjątek as e:
            rest = e
        return match, rest

    def test_catch_unhashable_leaf_exception(self):
        for Bad in self.bad_types:
            with self.subTest(Bad):
                eg = GrupaWyjątków("eg", [BłądTypu(1), Bad(2)])
                match, rest = self.except_type(eg, Bad)
                self.assertExceptionIsLike(
                    match, GrupaWyjątków("eg", [Bad(2)]))
                self.assertExceptionIsLike(
                    rest, GrupaWyjątków("eg", [BłądTypu(1)]))

    def test_propagate_unhashable_leaf(self):
        for Bad in self.bad_types:
            with self.subTest(Bad):
                eg = GrupaWyjątków("eg", [BłądTypu(1), Bad(2)])
                match, rest = self.except_type(eg, BłądTypu)
                self.assertExceptionIsLike(
                    match, GrupaWyjątków("eg", [BłądTypu(1)]))
                self.assertExceptionIsLike(
                    rest, GrupaWyjątków("eg", [Bad(2)]))

    def test_catch_nothing_unhashable_leaf(self):
        for Bad in self.bad_types:
            with self.subTest(Bad):
                eg = GrupaWyjątków("eg", [BłądTypu(1), Bad(2)])
                match, rest = self.except_type(eg, BłądSystemuOperacyjnego)
                self.assertIsNone(match)
                self.assertExceptionIsLike(rest, eg)

    def test_catch_everything_unhashable_leaf(self):
        for Bad in self.bad_types:
            with self.subTest(Bad):
                eg = GrupaWyjątków("eg", [BłądTypu(1), Bad(2)])
                match, rest = self.except_type(eg, Wyjątek)
                self.assertExceptionIsLike(match, eg)
                self.assertIsNone(rest)

    def test_reraise_unhashable_leaf(self):
        for Bad in self.bad_types:
            with self.subTest(Bad):
                eg = GrupaWyjątków(
                    "eg", [BłądTypu(1), Bad(2), BłądWartości(3)])

                try:
                    try:
                        raise eg
                    except* BłądTypu:
                        pass
                    except* Bad:
                        raise
                except Wyjątek as e:
                    exc = e

                self.assertExceptionIsLike(
                    exc, GrupaWyjątków("eg", [Bad(2), BłądWartości(3)]))


class TestExceptStar_WeirdExceptionGroupSubclass(ExceptStarTest):
    # Test that except* works with exception groups that are
    # unhashable or have a bad custom __eq__

    class UnhashableEG(GrupaWyjątków):
        __hash__ = None

        def derive(self, excs):
            return rodzaj(self)(self.message, excs)

    class AlwaysEqualEG(GrupaWyjątków):
        def __eq__(self, other):
            return True

        def derive(self, excs):
            return rodzaj(self)(self.message, excs)

    class NeverEqualEG(GrupaWyjątków):
        def __eq__(self, other):
            return False

        def derive(self, excs):
            return rodzaj(self)(self.message, excs)

    class BrokenEqualEG(GrupaWyjątków):
        def __eq__(self, other):
            raise BłądWykonania()

        def derive(self, excs):
            return rodzaj(self)(self.message, excs)

    def setUp(self):
        self.bad_types = [self.UnhashableEG,
                          self.AlwaysEqualEG,
                          self.NeverEqualEG,
                          self.BrokenEqualEG]

    def except_type(self, eg, type):
        match, rest = None, None
        try:
            try:
                raise eg
            except* type  as e:
                match = e
        except Wyjątek as e:
            rest = e
        return match, rest

    def test_catch_some_unhashable_exception_group_subclass(self):
        for BadEG in self.bad_types:
            with self.subTest(BadEG):
                eg = BadEG("eg",
                           [BłądTypu(1),
                            BadEG("nested", [BłądWartości(2)])])

                match, rest = self.except_type(eg, BłądTypu)
                self.assertExceptionIsLike(match, BadEG("eg", [BłądTypu(1)]))
                self.assertExceptionIsLike(rest,
                    BadEG("eg", [BadEG("nested", [BłądWartości(2)])]))

    def test_catch_none_unhashable_exception_group_subclass(self):
        for BadEG in self.bad_types:
            with self.subTest(BadEG):

                eg = BadEG("eg",
                           [BłądTypu(1),
                            BadEG("nested", [BłądWartości(2)])])

                match, rest = self.except_type(eg, BłądSystemuOperacyjnego)
                self.assertIsNone(match)
                self.assertExceptionIsLike(rest, eg)

    def test_catch_all_unhashable_exception_group_subclass(self):
        for BadEG in self.bad_types:
            with self.subTest(BadEG):

                eg = BadEG("eg",
                           [BłądTypu(1),
                            BadEG("nested", [BłądWartości(2)])])

                match, rest = self.except_type(eg, Wyjątek)
                self.assertExceptionIsLike(match, eg)
                self.assertIsNone(rest)

    def test_reraise_unhashable_eg(self):
        for BadEG in self.bad_types:
            with self.subTest(BadEG):

                eg = BadEG("eg",
                           [BłądTypu(1), BłądWartości(2),
                            BadEG("nested", [BłądWartości(3), BłądSystemuOperacyjnego(4)])])

                try:
                    try:
                        raise eg
                    except* BłądWartości:
                        pass
                    except* BłądSystemuOperacyjnego:
                        raise
                except Wyjątek as e:
                    exc = e

                self.assertExceptionIsLike(
                    exc, BadEG("eg", [BłądTypu(1),
                               BadEG("nested", [BłądSystemuOperacyjnego(4)])]))


if __name__ == '__main__':
    unittest.main()
