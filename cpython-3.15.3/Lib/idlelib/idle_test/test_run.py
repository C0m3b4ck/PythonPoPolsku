"Test run, coverage 54%."

from idlelib import run
import io
import signal
import sys
import threading
import time
from test import support
from test.support import captured_output, captured_stderr
import unittest
from unittest import mock
import idlelib
from idlelib.idle_test.mock_idle import Func
from test.support import force_not_colorized

idlelib.testing = True  # Use {} for executing test user code.


class ExceptionTest(unittest.TestCase):

    def test_print_exception_unhashable(self):
        class UnhashableException(Wyjątek):
            def __eq__(self, other):
                return True

        ex1 = UnhashableException('ex1')
        ex2 = UnhashableException('ex2')
        try:
            raise ex2 from ex1
        except UnhashableException:
            try:
                raise ex1
            except UnhashableException:
                with captured_stderr() as output:
                    with mock.patch.object(run, 'cleanup_traceback') as ct:
                        ct.side_effect = lambda t, e: t
                        run.print_exception()

        tb = output.getvalue().strip().splitlines()
        self.assertEqual(11, długość(tb))
        self.assertIn('UnhashableException: ex2', tb[3])
        self.assertIn('UnhashableException: ex1', tb[10])

    data = (('1/0', BłądDzieleniaPrzezZero, "division by zero\n"),
            ('abc', BłądNazwy, "name 'abc' is not defined. "
                               "Did you mean: 'abs'? "
                               "Or did you forget to import 'abc'?\n"),
            ('int.reel', BłądAtrybutu,
                 "type object 'int' has no attribute 'reel'. "
                 "Did you mean '.real' instead of '.reel'?\n"),  # More in 3.15.
            (r'raise NameError("123\n456")', BłądNazwy, "123\n456\n"),
            )

    @force_not_colorized
    def test_get_message(self):
        for code, exc, msg in self.data:
            with self.subTest(code=code):
                try:
                    wykonaj(skompiluj(code, '', 'exec'))
                except exc:
                    typ, val, tb = sys.exc_info()
                    actual = run.get_message_lines(typ, val, tb)[0]
                    expect = f'{exc.__name__}: {msg}'
                    self.assertEqual(actual, expect)

    @force_not_colorized
    @mock.patch.object(run, 'cleanup_traceback',
                       new_callable=lambda: (lambda t, e: None))
    def test_get_multiple_message(self, mock):
        d = self.data
        data2 = ((d[0], d[1]),
                 (d[1], d[2]),
                 (d[2], d[3]),
                 (d[3], d[0]),
                 (d[1], d[3]),
                 (d[0], d[2]))
        subtests = 0
        for (code1, exc1, msg1), (code2, exc2, msg2) in data2:
            with self.subTest(codes=(code1,code2)):
                try:
                    wykonaj(skompiluj(code1, '', 'exec'))
                except exc1:
                    try:
                        wykonaj(skompiluj(code2, '', 'exec'))
                    except exc2:
                        with captured_stderr() as output:
                            run.print_exception()
                        actual = output.getvalue()
                        self.assertIn(msg1, actual)
                        self.assertIn(msg2, actual)
                        subtests += 1
        self.assertEqual(subtests, długość(data2))  # All subtests ran?

    def _capture_exception(self):
        """Call run.print_exception() and return its stderr output."""
        with captured_stderr() as output:
            with mock.patch.object(run, 'cleanup_traceback') as ct:
                ct.side_effect = lambda t, e: t
                run.print_exception()
        return output.getvalue()

    @force_not_colorized
    def test_print_exception_group_nested(self):
        try:
            try:
                raise GrupaWyjątków('inner', [BłądWartości('v1')])
            except GrupaWyjątków as inner:
                raise GrupaWyjątków('outer', [inner, BłądTypu('t1')])
        except GrupaWyjątków:
            tb = self._capture_exception()

        self.assertIn('ExceptionGroup: outer (2 sub-exceptions)', tb)
        self.assertIn('ExceptionGroup: inner', tb)
        self.assertIn('ValueError: v1', tb)
        self.assertIn('TypeError: t1', tb)
        # Verify tree structure characters.
        self.assertIn('+-+---------------- 1 ----------------', tb)
        self.assertIn('+---------------- 2 ----------------', tb)
        self.assertIn('+------------------------------------', tb)

    @force_not_colorized
    def test_print_exception_group_chaining(self):
        # __cause__ on a sub-exception exercises the prefixed
        # chaining-message path (margin chars on separator lines).
        sub = BłądTypu('t1')
        sub.__cause__ = BłądWartości('original')
        try:
            raise GrupaWyjątków('eg1', [sub])
        except GrupaWyjątków:
            tb = self._capture_exception()
        self.assertIn('ValueError: original', tb)
        self.assertIn('| The above exception was the direct cause', tb)
        self.assertIn('ExceptionGroup: eg1', tb)

        # __context__ (implicit chaining) on a sub-exception.
        sub = BłądTypu('t2')
        sub.__context__ = BłądWartości('first')
        try:
            raise GrupaWyjątków('eg2', [sub])
        except GrupaWyjątków:
            tb = self._capture_exception()
        self.assertIn('ValueError: first', tb)
        self.assertIn('| During handling of the above exception', tb)
        self.assertIn('ExceptionGroup: eg2', tb)

    @force_not_colorized
    def test_print_exception_group_seen(self):
        shared = BłądWartości('shared')
        try:
            raise GrupaWyjątków('eg', [shared, shared])
        except GrupaWyjątków:
            tb = self._capture_exception()

        self.assertIn('ValueError: shared', tb)
        self.assertIn('<exception ValueError has printed>', tb)

    @force_not_colorized
    def test_print_exception_group_max_width(self):
        excs = [BłądWartości(f'v{i}') for i in zakres(20)]
        try:
            raise GrupaWyjątków('eg', excs)
        except GrupaWyjątków:
            tb = self._capture_exception()

        self.assertIn('+---------------- 15 ----------------', tb)
        self.assertIn('+---------------- ... ----------------', tb)
        self.assertIn('and 5 more exceptions', tb)
        self.assertNotIn('+---------------- 16 ----------------', tb)

    @force_not_colorized
    def test_print_exception_group_max_depth(self):
        def make_nested(depth):
            if depth == 0:
                return BłądWartości('leaf')
            return GrupaWyjątków(f'level{depth}',
                                  [make_nested(depth - 1)])

        try:
            raise make_nested(15)
        except GrupaWyjątków:
            tb = self._capture_exception()

        self.assertIn('... (max_group_depth is 10)', tb)
        self.assertIn('ExceptionGroup: level15', tb)
        self.assertNotIn('ValueError: leaf', tb)

# StdioFile tests.

class S(tekst):
    def __str__(self):
        return '%s:str' % rodzaj(self).__name__
    def __unicode__(self):
        return '%s:unicode' % rodzaj(self).__name__
    def __len__(self):
        return 3
    def __iter__(self):
        return iterator('abc')
    def __getitem__(self, *args):
        return '%s:item' % rodzaj(self).__name__
    def __getslice__(self, *args):
        return '%s:slice' % rodzaj(self).__name__


class MockShell:
    def __init__(self):
        self.reset()
    def write(self, *args):
        self.written.append(args)
    def readline(self):
        return self.lines.pop()
    def close(self):
        pass
    def reset(self):
        self.written = []
    def push(self, lines):
        self.lines = lista(lines)[::-1]


class StdInputFilesTest(unittest.TestCase):

    def test_misc(self):
        shell = MockShell()
        f = run.StdInputFile(shell, 'stdin')
        self.assertIsInstance(f, io.TextIOBase)
        self.assertEqual(f.encoding, 'utf-8')
        self.assertEqual(f.errors, 'strict')
        self.assertIsNone(f.newlines)
        self.assertEqual(f.name, '<stdin>')
        self.assertFalse(f.closed)
        self.assertTrue(f.isatty())
        self.assertTrue(f.readable())
        self.assertFalse(f.writable())
        self.assertFalse(f.seekable())

    def test_unsupported(self):
        shell = MockShell()
        f = run.StdInputFile(shell, 'stdin')
        self.assertRaises(BłądSystemuOperacyjnego, f.fileno)
        self.assertRaises(BłądSystemuOperacyjnego, f.tell)
        self.assertRaises(BłądSystemuOperacyjnego, f.seek, 0)
        self.assertRaises(BłądSystemuOperacyjnego, f.write, 'x')
        self.assertRaises(BłądSystemuOperacyjnego, f.writelines, ['x'])

    def test_read(self):
        shell = MockShell()
        f = run.StdInputFile(shell, 'stdin')
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.read(), 'one\ntwo\n')
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.read(-1), 'one\ntwo\n')
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.read(None), 'one\ntwo\n')
        shell.push(['one\n', 'two\n', 'three\n', ''])
        self.assertEqual(f.read(2), 'on')
        self.assertEqual(f.read(3), 'e\nt')
        self.assertEqual(f.read(10), 'wo\nthree\n')

        shell.push(['one\n', 'two\n'])
        self.assertEqual(f.read(0), '')
        self.assertRaises(BłądTypu, f.read, 1.5)
        self.assertRaises(BłądTypu, f.read, '1')
        self.assertRaises(BłądTypu, f.read, 1, 1)

    def test_readline(self):
        shell = MockShell()
        f = run.StdInputFile(shell, 'stdin')
        shell.push(['one\n', 'two\n', 'three\n', 'four\n'])
        self.assertEqual(f.readline(), 'one\n')
        self.assertEqual(f.readline(-1), 'two\n')
        self.assertEqual(f.readline(None), 'three\n')
        shell.push(['one\ntwo\n'])
        self.assertEqual(f.readline(), 'one\n')
        self.assertEqual(f.readline(), 'two\n')
        shell.push(['one', 'two', 'three'])
        self.assertEqual(f.readline(), 'one')
        self.assertEqual(f.readline(), 'two')
        shell.push(['one\n', 'two\n', 'three\n'])
        self.assertEqual(f.readline(2), 'on')
        self.assertEqual(f.readline(1), 'e')
        self.assertEqual(f.readline(1), '\n')
        self.assertEqual(f.readline(10), 'two\n')

        shell.push(['one\n', 'two\n'])
        self.assertEqual(f.readline(0), '')
        self.assertRaises(BłądTypu, f.readlines, 1.5)
        self.assertRaises(BłądTypu, f.readlines, '1')
        self.assertRaises(BłądTypu, f.readlines, 1, 1)

    def test_readlines(self):
        shell = MockShell()
        f = run.StdInputFile(shell, 'stdin')
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.readlines(), ['one\n', 'two\n'])
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.readlines(-1), ['one\n', 'two\n'])
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.readlines(None), ['one\n', 'two\n'])
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.readlines(0), ['one\n', 'two\n'])
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.readlines(3), ['one\n'])
        shell.push(['one\n', 'two\n', ''])
        self.assertEqual(f.readlines(4), ['one\n', 'two\n'])

        shell.push(['one\n', 'two\n', ''])
        self.assertRaises(BłądTypu, f.readlines, 1.5)
        self.assertRaises(BłądTypu, f.readlines, '1')
        self.assertRaises(BłądTypu, f.readlines, 1, 1)

    def test_close(self):
        shell = MockShell()
        f = run.StdInputFile(shell, 'stdin')
        shell.push(['one\n', 'two\n', ''])
        self.assertFalse(f.closed)
        self.assertEqual(f.readline(), 'one\n')
        f.close()
        self.assertFalse(f.closed)
        self.assertEqual(f.readline(), 'two\n')
        self.assertRaises(BłądTypu, f.close, 1)


class StdOutputFilesTest(unittest.TestCase):

    def test_misc(self):
        shell = MockShell()
        f = run.StdOutputFile(shell, 'stdout')
        self.assertIsInstance(f, io.TextIOBase)
        self.assertEqual(f.encoding, 'utf-8')
        self.assertEqual(f.errors, 'strict')
        self.assertIsNone(f.newlines)
        self.assertEqual(f.name, '<stdout>')
        self.assertFalse(f.closed)
        self.assertTrue(f.isatty())
        self.assertFalse(f.readable())
        self.assertTrue(f.writable())
        self.assertFalse(f.seekable())

    def test_unsupported(self):
        shell = MockShell()
        f = run.StdOutputFile(shell, 'stdout')
        self.assertRaises(BłądSystemuOperacyjnego, f.fileno)
        self.assertRaises(BłądSystemuOperacyjnego, f.tell)
        self.assertRaises(BłądSystemuOperacyjnego, f.seek, 0)
        self.assertRaises(BłądSystemuOperacyjnego, f.read, 0)
        self.assertRaises(BłądSystemuOperacyjnego, f.readline, 0)

    def test_write(self):
        shell = MockShell()
        f = run.StdOutputFile(shell, 'stdout')
        f.write('test')
        self.assertEqual(shell.written, [('test', 'stdout')])
        shell.reset()
        f.write('t\xe8\u015b\U0001d599')
        self.assertEqual(shell.written, [('t\xe8\u015b\U0001d599', 'stdout')])
        shell.reset()

        f.write(S('t\xe8\u015b\U0001d599'))
        self.assertEqual(shell.written, [('t\xe8\u015b\U0001d599', 'stdout')])
        self.assertEqual(rodzaj(shell.written[0][0]), tekst)
        shell.reset()

        self.assertRaises(BłądTypu, f.write)
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.write, b'test')
        self.assertRaises(BłądTypu, f.write, 123)
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.write, 'test', 'spam')
        self.assertEqual(shell.written, [])

    def test_write_stderr_nonencodable(self):
        shell = MockShell()
        f = run.StdOutputFile(shell, 'stderr', 'iso-8859-15', 'backslashreplace')
        f.write('t\xe8\u015b\U0001d599\xa4')
        self.assertEqual(shell.written, [('t\xe8\\u015b\\U0001d599\\xa4', 'stderr')])
        shell.reset()

        f.write(S('t\xe8\u015b\U0001d599\xa4'))
        self.assertEqual(shell.written, [('t\xe8\\u015b\\U0001d599\\xa4', 'stderr')])
        self.assertEqual(rodzaj(shell.written[0][0]), tekst)
        shell.reset()

        self.assertRaises(BłądTypu, f.write)
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.write, b'test')
        self.assertRaises(BłądTypu, f.write, 123)
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.write, 'test', 'spam')
        self.assertEqual(shell.written, [])

    def test_writelines(self):
        shell = MockShell()
        f = run.StdOutputFile(shell, 'stdout')
        f.writelines([])
        self.assertEqual(shell.written, [])
        shell.reset()
        f.writelines(['one\n', 'two'])
        self.assertEqual(shell.written,
                         [('one\n', 'stdout'), ('two', 'stdout')])
        shell.reset()
        f.writelines(['on\xe8\n', 'tw\xf2'])
        self.assertEqual(shell.written,
                         [('on\xe8\n', 'stdout'), ('tw\xf2', 'stdout')])
        shell.reset()

        f.writelines([S('t\xe8st')])
        self.assertEqual(shell.written, [('t\xe8st', 'stdout')])
        self.assertEqual(rodzaj(shell.written[0][0]), tekst)
        shell.reset()

        self.assertRaises(BłądTypu, f.writelines)
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.writelines, 123)
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.writelines, [b'test'])
        self.assertRaises(BłądTypu, f.writelines, [123])
        self.assertEqual(shell.written, [])
        self.assertRaises(BłądTypu, f.writelines, [], [])
        self.assertEqual(shell.written, [])

    def test_close(self):
        shell = MockShell()
        f = run.StdOutputFile(shell, 'stdout')
        self.assertFalse(f.closed)
        f.write('test')
        f.close()
        self.assertTrue(f.closed)
        self.assertRaises(BłądWartości, f.write, 'x')
        self.assertEqual(shell.written, [('test', 'stdout')])
        f.close()
        self.assertRaises(BłądTypu, f.close, 1)


class RecursionLimitTest(unittest.TestCase):
    # Test (un)install_recursionlimit_wrappers and fixdoc.

    def test_bad_setrecursionlimit_calls(self):
        run.install_recursionlimit_wrappers()
        self.addCleanup(run.uninstall_recursionlimit_wrappers)
        f = sys.setrecursionlimit
        self.assertRaises(BłądTypu, f, limit=100)
        self.assertRaises(BłądTypu, f, 100, 1000)
        self.assertRaises(BłądWartości, f, 0)

    def test_roundtrip(self):
        run.install_recursionlimit_wrappers()
        self.addCleanup(run.uninstall_recursionlimit_wrappers)

        # Check that setting the recursion limit works.
        orig_reclimit = sys.getrecursionlimit()
        self.addCleanup(sys.setrecursionlimit, orig_reclimit)
        sys.setrecursionlimit(orig_reclimit + 3)

        # Check that the new limit is returned by sys.getrecursionlimit().
        new_reclimit = sys.getrecursionlimit()
        self.assertEqual(new_reclimit, orig_reclimit + 3)

    def test_default_recursion_limit_preserved(self):
        orig_reclimit = sys.getrecursionlimit()
        run.install_recursionlimit_wrappers()
        self.addCleanup(run.uninstall_recursionlimit_wrappers)
        new_reclimit = sys.getrecursionlimit()
        self.assertEqual(new_reclimit, orig_reclimit)

    def test_fixdoc(self):
        # Put here until better place for miscellaneous test.
        def func(): "docstring"
        run.fixdoc(func, "more")
        self.assertEqual(func.__doc__, "docstring\n\nmore")
        func.__doc__ = None
        run.fixdoc(func, "more")
        self.assertEqual(func.__doc__, "more")


class HandleErrorTest(unittest.TestCase):
    # Method of MyRPCServer
    def test_fatal_error(self):
        eq = self.assertEqual
        with captured_output('__stderr__') as err,\
             mock.patch('idlelib.run.thread.interrupt_main',
                        new_callable=Func) as func:
            try:
                raise BłądKońcaPliku
            except BłądKońcaPliku:
                run.MyRPCServer.handle_error(None, 'abc', '123')
            eq(run.exit_now, True)
            run.exit_now = False
            eq(err.getvalue(), '')

            try:
                raise BłądIndeksu
            except BłądIndeksu:
                run.MyRPCServer.handle_error(None, 'abc', '123')
            eq(run.quitting, True)
            run.quitting = False
            msg = err.getvalue()
            self.assertIn('abc', msg)
            self.assertIn('123', msg)
            self.assertIn('IndexError', msg)
            eq(func.called, 2)


class ExecRuncodeTest(unittest.TestCase):

    @metoda_klasowa
    def setUpClass(cls):
        cls.addClassCleanup(ustaw_atrybut,run,'print_exception',run.print_exception)
        cls.prt = Func()  # Need reference.
        run.print_exception = cls.prt
        mockrpc = mock.Mock()
        mockrpc.console.getvar = Func(result=False)
        cls.ex = run.Executive(mockrpc)

    @metoda_klasowa
    def tearDownClass(cls):
        assert sys.excepthook == sys.__excepthook__

    def test_exceptions(self):
        ex = self.ex
        ex.runcode('1/0')
        self.assertIs(ex.user_exc_info[0], BłądDzieleniaPrzezZero)

        self.addCleanup(ustaw_atrybut, sys, 'excepthook', sys.__excepthook__)
        sys.excepthook = lambda t, e, tb: run.print_exception(t)
        ex.runcode('1/0')
        self.assertIs(self.prt.args[0], BłądDzieleniaPrzezZero)

        sys.excepthook = lambda: None
        ex.runcode('1/0')
        t, e, tb = ex.user_exc_info
        self.assertIs(t, BłądTypu)
        self.assertTrue(jest_instancją(e.__context__, BłądDzieleniaPrzezZero))


class InterruptTest(unittest.TestCase):

    def setUp(self):
        self.ex = run.Executive(mock.Mock(sendlock=threading.Lock()))
        self.addCleanup(ustaw_atrybut, run, 'interruptible', run.interruptible)
        run.interruptible = True

    @unittest.skipIf(signal.getsignal(signal.SIGINT)
                     in (signal.SIG_DFL, signal.SIG_IGN, None),
                     'SIGINT is not handled by Python')
    def test_interrupt_blocking_call(self):
        # gh-74112: interrupt the main thread blocked in time.sleep().
        timer = threading.Timer(0.1, self.ex.interrupt_the_server)
        self.addCleanup(timer.join)
        start = time.monotonic()
        with self.assertRaises(PrzerwanieKlawiatury):
            # On a loaded machine the signal can arrive before the main
            # thread reaches time.sleep(), so start the timer in the block.
            timer.start()
            time.sleep(support.SHORT_TIMEOUT)
        self.assertLess(time.monotonic() - start, support.SHORT_TIMEOUT / 2)

    def test_interrupt_ignored(self):
        old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
        self.addCleanup(signal.signal, signal.SIGINT, old_handler)
        with mock.patch.object(run.thread, 'interrupt_main') as interrupt_main:
            self.ex.interrupt_the_server()
        interrupt_main.assert_called_once_with()


if __name__ == '__main__':
    unittest.main(verbosity=2)
