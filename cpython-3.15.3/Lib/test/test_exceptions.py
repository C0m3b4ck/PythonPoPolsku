# Python test set -- part 5, built-in exceptions

import copy
import os
import sys
import unittest
import pickle
import weakref
import errno
from codecs import BOM_UTF8
from itertools import product
from textwrap import dedent

from test.support import (captured_stderr, check_impl_detail,
                          cpython_only, gc_collect,
                          no_tracing, script_helper,
                          SuppressCrashReport,
                          force_not_colorized)
from test.support.import_helper import import_module
from test.support.os_helper import TESTFN, unlink
from test.support.warnings_helper import check_warnings
from test import support

try:
    import _testcapi
    from _testcapi import INT_MAX
except BłądImportu:
    _testcapi = None
    INT_MAX = 2**31 - 1


class NaiveException(Wyjątek):
    def __init__(self, x):
        self.x = x

class SlottedNaiveException(Wyjątek):
    __slots__ = ('x',)
    def __init__(self, x):
        self.x = x

class BrokenStrException(Wyjątek):
    def __str__(self):
        raise Wyjątek("str() is broken")

# XXX This is not really enough, each *operation* should be tested!


class ExceptionTests(unittest.TestCase):

    def raise_catch(self, exc, excname):
        with self.subTest(exc=exc, excname=excname):
            try:
                raise exc("spam")
            except exc as err:
                buf1 = tekst(err)
            try:
                raise exc("spam")
            except exc as err:
                buf2 = tekst(err)
            self.assertEqual(buf1, buf2)
            self.assertEqual(exc.__name__, excname)

    def testRaising(self):
        self.raise_catch(BłądAtrybutu, "AttributeError")
        self.assertRaises(BłądAtrybutu, pobierz_atrybut, sys, "undefined_attribute")

        self.raise_catch(BłądKońcaPliku, "EOFError")
        fp = otwórz(TESTFN, 'w', encoding="utf-8")
        fp.close()
        fp = otwórz(TESTFN, 'r', encoding="utf-8")
        savestdin = sys.stdin
        try:
            try:
                import marshal
                marshal.loads(b'')
            except BłądKońcaPliku:
                pass
        finally:
            sys.stdin = savestdin
            fp.close()
            unlink(TESTFN)

        self.raise_catch(BłądSystemuOperacyjnego, "OSError")
        self.assertRaises(BłądSystemuOperacyjnego, otwórz, 'this file does not exist', 'r')

        self.raise_catch(BłądImportu, "ImportError")
        self.assertRaises(BłądImportu, __import__, "undefined_module")

        self.raise_catch(BłądIndeksu, "IndexError")
        x = []
        self.assertRaises(BłądIndeksu, x.__getitem__, 10)

        self.raise_catch(BłądKlucza, "KeyError")
        x = {}
        self.assertRaises(BłądKlucza, x.__getitem__, 'key')

        self.raise_catch(PrzerwanieKlawiatury, "KeyboardInterrupt")

        self.raise_catch(BłądPamięci, "MemoryError")

        self.raise_catch(BłądNazwy, "NameError")
        try: x = undefined_variable
        except BłądNazwy: pass

        self.raise_catch(BłądPrzepełnienia, "OverflowError")
        x = 1
        for dummy in zakres(128):
            x += x  # this simply shouldn't blow up

        self.raise_catch(BłądWykonania, "RuntimeError")
        self.raise_catch(BłądRekurencji, "RecursionError")

        self.raise_catch(BłądSkładni, "SyntaxError")
        try: wykonaj('/\n')
        except BłądSkładni: pass

        self.raise_catch(BłądWcięcia, "IndentationError")

        self.raise_catch(BłądTabulacji, "TabError")
        try: skompiluj("try:\n\t1/0\n    \t1/0\nfinally:\n pass\n",
                     '<string>', 'exec')
        except BłądTabulacji: pass
        else: self.fail("TabError not raised")

        self.raise_catch(BłądSystemowy, "SystemError")

        self.raise_catch(WyjścieSystemowe, "SystemExit")
        self.assertRaises(WyjścieSystemowe, sys.exit, 0)

        self.raise_catch(BłądTypu, "TypeError")
        try: [] + ()
        except BłądTypu: pass

        self.raise_catch(BłądWartości, "ValueError")
        self.assertRaises(BłądWartości, znak, 17<<16)

        self.raise_catch(BłądDzieleniaPrzezZero, "ZeroDivisionError")
        try: x = 1/0
        except BłądDzieleniaPrzezZero: pass

        self.raise_catch(Wyjątek, "Exception")
        try: x = 1/0
        except Wyjątek as e: pass

        self.raise_catch(ZatrzymanieAsynchronicznejIteracji, "StopAsyncIteration")

    def testSyntaxErrorMessage(self):
        # make sure the right exception message is raised for each of
        # these code fragments

        def ckmsg(src, msg):
            with self.subTest(src=src, msg=msg):
                try:
                    skompiluj(src, '<fragment>', 'exec')
                except BłądSkładni as e:
                    if e.msg != msg:
                        self.fail("expected %s, got %s" % (msg, e.msg))
                else:
                    self.fail("failed to get expected SyntaxError")

        s = '''if 1:
        try:
            continue
        except:
            pass'''

        ckmsg(s, "'continue' not properly in loop")
        ckmsg("continue\n", "'continue' not properly in loop")
        ckmsg("f'{6 0}'", "invalid syntax. Perhaps you forgot a comma?")

    def testSyntaxErrorMissingParens(self):
        def ckmsg(src, msg, exception=BłądSkładni):
            try:
                skompiluj(src, '<fragment>', 'exec')
            except exception as e:
                if e.msg != msg:
                    self.fail("expected %s, got %s" % (msg, e.msg))
            else:
                self.fail("failed to get expected SyntaxError")

        s = '''print "old style"'''
        ckmsg(s, "Missing parentheses in call to 'print'. Did you mean print(...)?")

        s = '''print "old style",'''
        ckmsg(s, "Missing parentheses in call to 'print'. Did you mean print(...)?")

        s = 'print f(a+b,c)'
        ckmsg(s, "Missing parentheses in call to 'print'. Did you mean print(...)?")

        s = '''exec "old style"'''
        ckmsg(s, "Missing parentheses in call to 'exec'. Did you mean exec(...)?")

        s = 'exec f(a+b,c)'
        ckmsg(s, "Missing parentheses in call to 'exec'. Did you mean exec(...)?")

        # Check that we don't incorrectly identify '(...)' as an expression to the right
        # of 'print'

        s = 'print (a+b,c) $ 42'
        ckmsg(s, "invalid syntax")

        s = 'exec (a+b,c) $ 42'
        ckmsg(s, "invalid syntax")

        # should not apply to subclasses, see issue #31161
        s = '''if True:\nprint "No indent"'''
        ckmsg(s, "expected an indented block after 'if' statement on line 1", BłądWcięcia)

        s = '''if True:\n        print()\n\texec "mixed tabs and spaces"'''
        ckmsg(s, "inconsistent use of tabs and spaces in indentation", BłądTabulacji)

    def check(self, src, lineno, offset, end_lineno=None, end_offset=None, encoding='utf-8'):
        with self.subTest(source=src, lineno=lineno, offset=offset):
            with self.assertRaises(BłądSkładni) as cm:
                skompiluj(src, '<fragment>', 'exec')
            self.assertEqual(cm.exception.lineno, lineno)
            self.assertEqual(cm.exception.offset, offset)
            if end_lineno is not None:
                self.assertEqual(cm.exception.end_lineno, end_lineno)
            if end_offset is not None:
                self.assertEqual(cm.exception.end_offset, end_offset)

            if cm.exception.text is not None:
                if not jest_instancją(src, tekst):
                    src = src.decode(encoding, 'replace')
                line = src.split('\n')[lineno-1]
                if lineno == 1:
                    line = line.removeprefix('\ufeff')
                self.assertIn(line, cm.exception.text)

    def test_error_offset_continuation_characters(self):
        check = self.check
        check('"\\\n"(1 for c in I,\\\n\\', 2, 2)

    def testSyntaxErrorRange(self):
        # gh-156894: the position was reported in bytes, not in characters,
        # for the errors which cover a range
        for source, offset, end_offset in [
            ('abcd = 00010', 8, 11),
            ('\u03b1\u03b2\u03b3\u03b4 = 00010', 8, 11),
            ('a\u0301b\u0308c\u20d7d\u1ab0 = 00010', 12, 15),
            ("abcd = ub'a'", 8, 10),
            ("\u03b1\u03b2\u03b3\u03b4 = ub'a'", 8, 10),
            ("a\u0301b\u0308c\u20d7d\u1ab0 = ub'a'", 12, 14),
        ]:
            with self.subTest(source=source):
                with self.assertRaises(BłądSkładni) as cm:
                    skompiluj(source, '<testcase>', 'exec')
                self.assertEqual(cm.exception.offset, offset)
                self.assertEqual(cm.exception.end_offset, end_offset)

    def testSyntaxErrorNonUTF8Offset(self):
        # gh-157378: the position was reported one column short for each
        # multi-byte character preceding the invalid byte on the same line
        check = self.check
        check(b'X\x80', 1, 2, 1, 2)
        check(b'\xc3\xa9X\x80', 1, 3, 1, 3)
        check(b'\t\xc3\xa9X\x80', 1, 4, 1, 4)
        check(b'a\xc3\xa9b\x80c', 1, 4, 1, 4)
        check(b'a\n\xc3\xa9X\x80', 2, 3, 2, 3)

    def testSyntaxErrorOffset(self):
        check = self.check
        check('def fact(x):\n\treturn x!\n', 2, 10)
        check('1 +\n', 1, 4)
        check('def spam():\n  print(1)\n print(2)', 3, 10)
        check('Python = "Python" +', 1, 20)
        check('Python = "\u1e54\xfd\u0163\u0125\xf2\xf1" +', 1, 20)
        check(b'# -*- coding: cp1251 -*-\nPython = "\xcf\xb3\xf2\xee\xed" +',
              2, 19, encoding='cp1251')
        check(b'Python = "\xcf\xb3\xf2\xee\xed" +', 1, 12)
        check(b'\n\n\nPython = "\xcf\xb3\xf2\xee\xed" +', 4, 12)
        check(b'\xef\xbb\xbfPython = "\xcf\xb3\xf2\xee\xed" +', 1, 12)
        check('x = "a', 1, 5)
        check('lambda x: x = 2', 1, 1)
        check('f{a + b + c}', 1, 2)
        check('[file for str(file) in []\n]', 1, 11)
        check('a = « hello » « world »', 1, 5)
        check('[\nfile\nfor str(file)\nin\n[]\n]', 3, 5)
        check('[file for\n str(file) in []]', 2, 2)
        check("ages = {'Alice'=22, 'Bob'=23}", 1, 9)
        check(dedent("""\
          match ...:
            case {**rest1, "after": after}:
              ...
        """), 2, 11)
        check(dedent("""\
          match ...:
            case {"before": before, **rest2, "after": after}:
              ...
        """), 2, 29)
        check("[a b c d e f]", 1, 2)
        check("for x yfff:", 1, 7)
        check("f(a for a in b, c)", 1, 3, 1, 15)
        check("f(a for a in b if a, c)", 1, 3, 1, 20)
        check("f(a, b for b in c)", 1, 6, 1, 18)
        check("f(a, b for b in c, d)", 1, 6, 1, 18)

        # Errors thrown by compile.c
        check('class foo:return 1', 1, 11)
        check('def f():\n  continue', 2, 3)
        check('def f():\n  break', 2, 3)
        check('try:\n  pass\nexcept:\n  pass\nexcept ValueError:\n  pass', 3, 1)
        check('try:\n  pass\nexcept*:\n  pass', 3, 8)
        check('try:\n  pass\nexcept*:\n  pass\nexcept* ValueError:\n  pass', 3, 8)

        # Errors thrown by the tokenizer
        check('(0x+1)', 1, 3)
        check('x = 0xI', 1, 6)
        check('0010 + 2', 1, 1)
        check('x = 32e-+4', 1, 8)
        check('x = 0o9', 1, 7)
        check('\u03b1 = 0xI', 1, 6)
        check(b'\xce\xb1 = 0xI', 1, 6)
        check(b'# -*- coding: iso8859-7 -*-\n\xe1 = 0xI', 2, 6,
              encoding='iso8859-7')
        check(b"""if 1:
            def foo():
                '''

            def bar():
                pass

            def baz():
                '''quux'''
            """, 9, 24)
        check("pass\npass\npass\n(1+)\npass\npass\npass", 4, 4)
        check("(1+)", 1, 4)
        check("[interesting\nfoo()\n", 1, 1)
        check(b"\xef\xbb\xbf#coding: utf8\nprint('\xe6\x88\x91')\n", 1, 0)
        check("""f'''
            {
            (123_a)
            }'''""", 3, 17)
        check("""f'''
            {
            f\"\"\"
            {
            (123_a)
            }
            \"\"\"
            }'''""", 5, 17)
        check('''f"""


            {
            6
            0="""''', 5, 13)
        check('b"fooжжж"'.encode(), 1, 1, 1, 10)

        # Errors thrown by symtable.c
        check('x = [(yield i) for i in range(3)]', 1, 7)
        check('def f():\n  from _ import *', 2, 17)
        check('def f(x, x):\n  pass', 1, 10)
        check('{i for i in range(5) if (j := 0) for j in range(5)}', 1, 38)
        check('def f(x):\n  nonlocal x', 2, 3)
        check('def f(x):\n  x = 1\n  global x', 3, 3)
        check('nonlocal x', 1, 1)
        check('def f():\n  global x\n  nonlocal x', 2, 3)

        # Errors thrown by future.c
        check('from __future__ import doesnt_exist', 1, 24)
        check('from __future__ import braces', 1, 24)
        check('x=1\nfrom __future__ import division', 2, 1)
        check('foo(1=2)', 1, 5)
        check('def f():\n  x, y: int', 2, 3)
        check('foo(x for x in range(10), 100)', 1, 5)
        check('for 1 in []: pass', 1, 5)
        check('(yield i) = 2', 1, 2)
        check('def f(*):\n  pass', 1, 7)

    @unittest.skipIf(INT_MAX >= sys.maxsize, "Downcasting to int is safe for col_offset")
    @support.requires_resource('cpu')
    @support.bigmemtest(INT_MAX, memuse=2, dry_run=False)
    def testMemoryErrorBigSource(self, size):
        src = b"if True:\n%*s" % (size, b"pass")
        with self.assertRaisesRegex(BłądPrzepełnienia, "Parser column offset overflow"):
            skompiluj(src, '<fragment>', 'exec')

    @cpython_only
    def testSettingException(self):
        # test that setting an exception at the C level works even if the
        # exception object can't be constructed.

        class BadException(Wyjątek):
            def __init__(self_):
                raise BłądWykonania("can't instantiate BadException")

        class InvalidException:
            pass

        @unittest.skipIf(_testcapi is None, "requires _testcapi")
        def test_capi1():
            try:
                _testcapi.raise_exception(BadException, 1)
            except BłądTypu as err:
                co = err.__traceback__.tb_frame.f_code
                self.assertEqual(co.co_name, "test_capi1")
                self.assertEndsWith(co.co_filename, 'test_exceptions.py')
            else:
                self.fail("Expected exception")

        @unittest.skipIf(_testcapi is None, "requires _testcapi")
        def test_capi2():
            try:
                _testcapi.raise_exception(BadException, 0)
            except BłądWykonania as err:
                tb = err.__traceback__.tb_next
                co = tb.tb_frame.f_code
                self.assertEqual(co.co_name, "__init__")
                self.assertEndsWith(co.co_filename, 'test_exceptions.py')
                co2 = tb.tb_frame.f_back.f_code
                self.assertEqual(co2.co_name, "test_capi2")
            else:
                self.fail("Expected exception")

        @unittest.skipIf(_testcapi is None, "requires _testcapi")
        def test_capi3():
            self.assertRaises(BłądSystemowy, _testcapi.raise_exception,
                              InvalidException, 1)

        test_capi1()
        test_capi2()
        test_capi3()

    def test_WindowsError(self):
        try:
            BłądSystemuOperacyjnego
        except BłądNazwy:
            pass
        else:
            self.assertIs(BłądSystemuOperacyjnego, BłądSystemuOperacyjnego)
            self.assertEqual(tekst(BłądSystemuOperacyjnego(1001)), "1001")
            self.assertEqual(tekst(BłądSystemuOperacyjnego(1001, "message")),
                             "[Errno 1001] message")
            # POSIX errno (9 aka EBADF) is untranslated
            w = BłądSystemuOperacyjnego(9, 'foo', 'bar')
            self.assertEqual(w.errno, 9)
            self.assertEqual(w.winerror, None)
            self.assertEqual(tekst(w), "[Errno 9] foo: 'bar'")
            # ERROR_PATH_NOT_FOUND (win error 3) becomes ENOENT (2)
            w = BłądSystemuOperacyjnego(0, 'foo', 'bar', 3)
            self.assertEqual(w.errno, 2)
            self.assertEqual(w.winerror, 3)
            self.assertEqual(w.strerror, 'foo')
            self.assertEqual(w.filename, 'bar')
            self.assertEqual(w.filename2, None)
            self.assertEqual(tekst(w), "[WinError 3] foo: 'bar'")
            # Unknown win error becomes EINVAL (22)
            w = BłądSystemuOperacyjnego(0, 'foo', None, 1001)
            self.assertEqual(w.errno, 22)
            self.assertEqual(w.winerror, 1001)
            self.assertEqual(w.strerror, 'foo')
            self.assertEqual(w.filename, None)
            self.assertEqual(w.filename2, None)
            self.assertEqual(tekst(w), "[WinError 1001] foo")
            # Non-numeric "errno"
            w = BłądSystemuOperacyjnego('bar', 'foo')
            self.assertEqual(w.errno, 'bar')
            self.assertEqual(w.winerror, None)
            self.assertEqual(w.strerror, 'foo')
            self.assertEqual(w.filename, None)
            self.assertEqual(w.filename2, None)

    @unittest.skipUnless(sys.platform == 'win32',
                         'test specific to Windows')
    def test_windows_message(self):
        """Should fill in unknown error code in Windows error message"""
        ctypes = import_module('ctypes')
        # this error code has no message, Python formats it as hexadecimal
        code = 3765269347
        with self.assertRaisesRegex(BłądSystemuOperacyjnego, 'Windows Error 0x%x' % code):
            ctypes.pythonapi.PyErr_SetFromWindowsErr(code)

    def testAttributes(self):
        # test that exception attributes are happy

        exceptionList = [
            (BłądPodstawowy, (), {}, {'args' : ()}),
            (BłądPodstawowy, (1, ), {}, {'args' : (1,)}),
            (BłądPodstawowy, ('foo',), {},
                {'args' : ('foo',)}),
            (BłądPodstawowy, ('foo', 1), {},
                {'args' : ('foo', 1)}),
            (WyjścieSystemowe, ('foo',), {},
                {'args' : ('foo',), 'code' : 'foo'}),
            (BłądSystemuOperacyjnego, ('foo',), {},
                {'args' : ('foo',), 'filename' : None, 'filename2' : None,
                 'errno' : None, 'strerror' : None}),
            (BłądSystemuOperacyjnego, ('foo', 'bar'), {},
                {'args' : ('foo', 'bar'),
                 'filename' : None, 'filename2' : None,
                 'errno' : 'foo', 'strerror' : 'bar'}),
            (BłądSystemuOperacyjnego, ('foo', 'bar', 'baz'), {},
                {'args' : ('foo', 'bar'),
                 'filename' : 'baz', 'filename2' : None,
                 'errno' : 'foo', 'strerror' : 'bar'}),
            (BłądSystemuOperacyjnego, ('foo', 'bar', 'baz', None, 'quux'), {},
                {'args' : ('foo', 'bar'), 'filename' : 'baz', 'filename2': 'quux'}),
            (BłądSystemuOperacyjnego, ('errnoStr', 'strErrorStr', 'filenameStr'), {},
                {'args' : ('errnoStr', 'strErrorStr'),
                 'strerror' : 'strErrorStr', 'errno' : 'errnoStr',
                 'filename' : 'filenameStr'}),
            (BłądSystemuOperacyjnego, (1, 'strErrorStr', 'filenameStr'), {},
                {'args' : (1, 'strErrorStr'), 'errno' : 1,
                 'strerror' : 'strErrorStr',
                 'filename' : 'filenameStr', 'filename2' : None}),
            (BłądSkładni, (), {}, {'msg' : None, 'text' : None,
                'filename' : None, 'lineno' : None, 'offset' : None,
                'end_offset': None, 'print_file_and_line' : None}),
            (BłądSkładni, ('msgStr',), {},
                {'args' : ('msgStr',), 'text' : None,
                 'print_file_and_line' : None, 'msg' : 'msgStr',
                 'filename' : None, 'lineno' : None, 'offset' : None,
                 'end_offset': None}),
            (BłądSkładni, ('msgStr', ('filenameStr', 'linenoStr', 'offsetStr',
                           'textStr', 'endLinenoStr', 'endOffsetStr')), {},
                {'offset' : 'offsetStr', 'text' : 'textStr',
                 'args' : ('msgStr', ('filenameStr', 'linenoStr',
                                      'offsetStr', 'textStr',
                                      'endLinenoStr', 'endOffsetStr')),
                 'print_file_and_line' : None, 'msg' : 'msgStr',
                 'filename' : 'filenameStr', 'lineno' : 'linenoStr',
                 'end_lineno': 'endLinenoStr', 'end_offset': 'endOffsetStr'}),
            (BłądSkładni, ('msgStr', 'filenameStr', 'linenoStr', 'offsetStr',
                           'textStr', 'endLinenoStr', 'endOffsetStr',
                           'print_file_and_lineStr'), {},
                {'text' : None,
                 'args' : ('msgStr', 'filenameStr', 'linenoStr', 'offsetStr',
                           'textStr', 'endLinenoStr', 'endOffsetStr',
                           'print_file_and_lineStr'),
                 'print_file_and_line' : None, 'msg' : 'msgStr',
                 'filename' : None, 'lineno' : None, 'offset' : None,
                 'end_lineno': None, 'end_offset': None}),
            (BłądUnicode, (), {}, {'args' : (),}),
            (BłądKodowaniaUnicode, ('ascii', 'a', 0, 1,
                                  'ordinal not in range'), {},
                {'args' : ('ascii', 'a', 0, 1,
                                           'ordinal not in range'),
                 'encoding' : 'ascii', 'object' : 'a',
                 'start' : 0, 'reason' : 'ordinal not in range'}),
            (BłądDekodowaniaUnicode, ('ascii', tablica_bajtów(b'\xff'), 0, 1,
                                  'ordinal not in range'), {},
                {'args' : ('ascii', tablica_bajtów(b'\xff'), 0, 1,
                                           'ordinal not in range'),
                 'encoding' : 'ascii', 'object' : b'\xff',
                 'start' : 0, 'reason' : 'ordinal not in range'}),
            (BłądDekodowaniaUnicode, ('ascii', b'\xff', 0, 1,
                                  'ordinal not in range'), {},
                {'args' : ('ascii', b'\xff', 0, 1,
                                           'ordinal not in range'),
                 'encoding' : 'ascii', 'object' : b'\xff',
                 'start' : 0, 'reason' : 'ordinal not in range'}),
            (BłądTłumaczeniaUnicode, ("\u3042", 0, 1, "ouch"), {},
                {'args' : ('\u3042', 0, 1, 'ouch'),
                 'object' : '\u3042', 'reason' : 'ouch',
                 'start' : 0, 'end' : 1}),
            (NaiveException, ('foo',), {},
                {'args': ('foo',), 'x': 'foo'}),
            (SlottedNaiveException, ('foo',), {},
                {'args': ('foo',), 'x': 'foo'}),
            (BłądAtrybutu, ('foo',), słownik(name='name', obj='obj'),
                słownik(args=('foo',), name='name', obj='obj')),
        ]
        try:
            # More tests are in test_WindowsError
            exceptionList.append(
                (BłądSystemuOperacyjnego, (1, 'strErrorStr', 'filenameStr'), {},
                    {'args' : (1, 'strErrorStr'),
                     'strerror' : 'strErrorStr', 'winerror' : None,
                     'errno' : 1,
                     'filename' : 'filenameStr', 'filename2' : None})
            )
        except BłądNazwy:
            pass

        for exc, args, kwargs, expected in exceptionList:
            try:
                e = exc(*args, **kwargs)
            except:
                wyświetl(f"\nexc={exc!r}, args={args!r}", file=sys.stderr)
                # raise
            else:
                # Verify module name
                if not rodzaj(e).__name__.endswith('NaiveException'):
                    self.assertEqual(rodzaj(e).__module__, 'builtins')
                # Verify no ref leaks in Exc_str()
                s = tekst(e)
                for checkArgName in expected:
                    value = pobierz_atrybut(e, checkArgName)
                    self.assertEqual(reprezentacja(value),
                                     reprezentacja(expected[checkArgName]),
                                     '%r.%s == %r, expected %r' % (
                                     e, checkArgName,
                                     value, expected[checkArgName]))

                # test for pickling support
                for p in [pickle]:
                    for protocol in zakres(p.HIGHEST_PROTOCOL + 1):
                        s = p.dumps(e, protocol)
                        new = p.loads(s)
                        for checkArgName in expected:
                            got = reprezentacja(pobierz_atrybut(new, checkArgName))
                            if exc == BłądAtrybutu and checkArgName == 'obj':
                                # See GH-103352, we're not pickling
                                # obj at this point. So verify it's None.
                                want = reprezentacja(None)
                            else:
                                want = reprezentacja(expected[checkArgName])
                            self.assertEqual(got, want,
                                             'pickled "%r", attribute "%s' %
                                             (e, checkArgName))

    def test_setstate(self):
        e = Wyjątek(42)
        e.blah = 53
        self.assertEqual(e.args, (42,))
        self.assertEqual(e.blah, 53)
        self.assertRaises(BłądAtrybutu, pobierz_atrybut, e, 'a')
        self.assertRaises(BłądAtrybutu, pobierz_atrybut, e, 'b')
        e.__setstate__({'a': 1 , 'b': 2})
        self.assertEqual(e.args, (42,))
        self.assertEqual(e.blah, 53)
        self.assertEqual(e.a, 1)
        self.assertEqual(e.b, 2)
        e.__setstate__({'a': 11, 'args': (1,2,3), 'blah': 35})
        self.assertEqual(e.args, (1,2,3))
        self.assertEqual(e.blah, 35)
        self.assertEqual(e.a, 11)
        self.assertEqual(e.b, 2)

    def test_invalid_setstate(self):
        e = Wyjątek(42)
        with self.assertRaisesRegex(BłądTypu, "state is not a dictionary"):
            e.__setstate__(42)

    def test_notes(self):
        for e in [BłądPodstawowy(1), Wyjątek(2), BłądWartości(3)]:
            with self.subTest(e=e):
                self.assertNotHasAttr(e, '__notes__')
                e.add_note("My Note")
                self.assertEqual(e.__notes__, ["My Note"])

                with self.assertRaises(BłądTypu):
                    e.add_note(42)
                self.assertEqual(e.__notes__, ["My Note"])

                e.add_note("Your Note")
                self.assertEqual(e.__notes__, ["My Note", "Your Note"])

                del e.__notes__
                self.assertNotHasAttr(e, '__notes__')

                e.add_note("Our Note")
                self.assertEqual(e.__notes__, ["Our Note"])

                e.__notes__ = 42
                self.assertEqual(e.__notes__, 42)

                with self.assertRaises(BłądTypu):
                    e.add_note("will not work")
                self.assertEqual(e.__notes__, 42)

    def testWithTraceback(self):
        try:
            raise BłądIndeksu(4)
        except Wyjątek as e:
            tb = e.__traceback__

        e = BłądPodstawowy().with_traceback(tb)
        self.assertIsInstance(e, BłądPodstawowy)
        self.assertEqual(e.__traceback__, tb)

        e = BłądIndeksu(5).with_traceback(tb)
        self.assertIsInstance(e, BłądIndeksu)
        self.assertEqual(e.__traceback__, tb)

        class MyException(Wyjątek):
            pass

        e = MyException().with_traceback(tb)
        self.assertIsInstance(e, MyException)
        self.assertEqual(e.__traceback__, tb)

    def testInvalidTraceback(self):
        try:
            Wyjątek().__traceback__ = 5
        except BłądTypu as e:
            self.assertIn("__traceback__ must be a traceback", tekst(e))
        else:
            self.fail("No exception raised")

    def test_invalid_setattr(self):
        TE = BłądTypu
        exc = Wyjątek()
        msg = "'int' object is not iterable"
        self.assertRaisesRegex(TE, msg, ustaw_atrybut, exc, 'args', 1)
        msg = "__traceback__ must be a traceback or None"
        self.assertRaisesRegex(TE, msg, ustaw_atrybut, exc, '__traceback__', 1)
        msg = "exception cause must be None or derive from BaseException"
        self.assertRaisesRegex(TE, msg, ustaw_atrybut, exc, '__cause__', 1)
        msg = "exception context must be None or derive from BaseException"
        self.assertRaisesRegex(TE, msg, ustaw_atrybut, exc, '__context__', 1)

    def test_object_attributes(self):
        # These attributes are implemented as plain object members:
        # they accept any object and are reset to None when deleted.
        cases = [
            (BłądSkładni('msgStr'), 'msg'),
            (BłądSkładni('msgStr'), 'filename'),
            (BłądSkładni('msgStr'), 'lineno'),
            (BłądSkładni('msgStr'), 'offset'),
            (BłądSkładni('msgStr'), 'end_lineno'),
            (BłądSkładni('msgStr'), 'end_offset'),
            (BłądSkładni('msgStr'), 'text'),
            (BłądSkładni('msgStr'), 'print_file_and_line'),
            (BłądSkładni('msgStr'), '_metadata'),
            (BłądImportu('msgStr'), 'msg'),
            (BłądImportu('msgStr'), 'name'),
            (BłądImportu('msgStr'), 'path'),
            (BłądImportu('msgStr'), 'name_from'),
            (WyjścieSystemowe(1), 'code'),
            (ZatrzymanieIteracji(), 'value'),
            (BłądNazwy('msgStr'), 'name'),
            (BłądAtrybutu('msgStr'), 'name'),
            (BłądAtrybutu('msgStr'), 'obj'),
            (BłądSystemuOperacyjnego(2, 'msgStr'), 'errno'),
            (BłądSystemuOperacyjnego(2, 'msgStr'), 'strerror'),
            (BłądSystemuOperacyjnego(2, 'msgStr'), 'filename'),
            (BłądSystemuOperacyjnego(2, 'msgStr'), 'filename2'),
            (BłądDekodowaniaUnicode('utf-8', b'\xff', 0, 1, 'reasonStr'), 'reason'),
        ]
        if sys.platform == 'win32':
            cases.append((BłądSystemuOperacyjnego(2, 'msgStr'), 'winerror'))
        for exc, name in cases:
            with self.subTest(exc=rodzaj(exc).__name__, name=name):
                for value in 'strValue', 42, [1, 2], None:
                    ustaw_atrybut(exc, name, value)
                    self.assertEqual(pobierz_atrybut(exc, name), value)
                usuń_atrybut(exc, name)
                self.assertIsNone(pobierz_atrybut(exc, name))

    def test_invalid_delattr(self):
        TE = BłądTypu
        try:
            raise BłądIndeksu(4)
        except Wyjątek as e:
            exc = e

        msg = "may not be deleted"
        self.assertRaisesRegex(TE, msg, usuń_atrybut, exc, 'args')
        self.assertRaisesRegex(TE, msg, usuń_atrybut, exc, '__traceback__')
        self.assertRaisesRegex(TE, msg, usuń_atrybut, exc, '__cause__')
        self.assertRaisesRegex(TE, msg, usuń_atrybut, exc, '__context__')

    def testNoneClearsTracebackAttr(self):
        try:
            raise BłądIndeksu(4)
        except Wyjątek as e:
            tb = e.__traceback__

        e = Wyjątek()
        e.__traceback__ = tb
        e.__traceback__ = None
        self.assertEqual(e.__traceback__, None)

    def testChainingAttrs(self):
        e = Wyjątek()
        self.assertIsNone(e.__context__)
        self.assertIsNone(e.__cause__)

        e = BłądTypu()
        self.assertIsNone(e.__context__)
        self.assertIsNone(e.__cause__)

        class MyException(BłądSystemuOperacyjnego):
            pass

        e = MyException()
        self.assertIsNone(e.__context__)
        self.assertIsNone(e.__cause__)

    def testChainingDescriptors(self):
        try:
            raise Wyjątek()
        except Wyjątek as exc:
            e = exc

        self.assertIsNone(e.__context__)
        self.assertIsNone(e.__cause__)
        self.assertFalse(e.__suppress_context__)

        e.__context__ = BłądNazwy()
        e.__cause__ = None
        self.assertIsInstance(e.__context__, BłądNazwy)
        self.assertIsNone(e.__cause__)
        self.assertTrue(e.__suppress_context__)
        e.__suppress_context__ = False
        self.assertFalse(e.__suppress_context__)
        with self.assertRaisesRegex(BłądTypu,
                                    'attribute value type must be bool'):
            e.__suppress_context__ = 1
        with self.assertRaisesRegex(BłądTypu,
                                    "can't delete numeric/char attribute"):
            del e.__suppress_context__
        self.assertFalse(e.__suppress_context__)

    def testKeywordArgs(self):
        # test that builtin exception don't take keyword args,
        # but user-defined subclasses can if they want
        self.assertRaises(BłądTypu, BłądPodstawowy, a=1)

        class DerivedException(BłądPodstawowy):
            def __init__(self, fancy_arg):
                BłądPodstawowy.__init__(self)
                self.fancy_arg = fancy_arg

        x = DerivedException(fancy_arg=42)
        self.assertEqual(x.fancy_arg, 42)

    @no_tracing
    def testInfiniteRecursion(self):
        def f():
            return f()
        self.assertRaises(BłądRekurencji, f)

        def g():
            try:
                return g()
            except BłądWartości:
                return -1
        self.assertRaises(BłądRekurencji, g)

    def test_str(self):
        # Make sure both instances and classes have a str representation.
        self.assertTrue(tekst(Wyjątek))
        self.assertTrue(tekst(Wyjątek('a')))
        self.assertTrue(tekst(Wyjątek('a', 'b')))

    def test_exception_cleanup_names(self):
        # Make sure the local variable bound to the exception instance by
        # an "except" statement is only visible inside the except block.
        try:
            raise Wyjątek()
        except Wyjątek as e:
            self.assertIsInstance(e, Wyjątek)
        self.assertNotIn('e', zmienne_lokalne())
        with self.assertRaises(BłądNieprzypisanejZmiennejLokalnej):
            e

    def test_exception_cleanup_names2(self):
        # Make sure the cleanup doesn't break if the variable is explicitly deleted.
        try:
            raise Wyjątek()
        except Wyjątek as e:
            self.assertIsInstance(e, Wyjątek)
            del e
        self.assertNotIn('e', zmienne_lokalne())
        with self.assertRaises(BłądNieprzypisanejZmiennejLokalnej):
            e

    def testExceptionCleanupState(self):
        # Make sure exception state is cleaned up as soon as the except
        # block is left. See #2507

        class MyException(Wyjątek):
            def __init__(self, obj):
                self.obj = obj
        class MyObj:
            pass

        def inner_raising_func():
            # Create some references in exception value and traceback
            local_ref = obj
            raise MyException(obj)

        # Qualified "except" with "as"
        obj = MyObj()
        wr = weakref.ref(obj)
        try:
            inner_raising_func()
        except MyException as e:
            pass
        obj = None
        gc_collect()  # For PyPy or other GCs.
        obj = wr()
        self.assertIsNone(obj)

        # Qualified "except" without "as"
        obj = MyObj()
        wr = weakref.ref(obj)
        try:
            inner_raising_func()
        except MyException:
            pass
        obj = None
        gc_collect()  # For PyPy or other GCs.
        obj = wr()
        self.assertIsNone(obj)

        # Bare "except"
        obj = MyObj()
        wr = weakref.ref(obj)
        try:
            inner_raising_func()
        except:
            pass
        obj = None
        gc_collect()  # For PyPy or other GCs.
        obj = wr()
        self.assertIsNone(obj)

        # "except" with premature block leave
        obj = MyObj()
        wr = weakref.ref(obj)
        for i in [0]:
            try:
                inner_raising_func()
            except:
                break
        obj = None
        gc_collect()  # For PyPy or other GCs.
        obj = wr()
        self.assertIsNone(obj)

        # "except" block raising another exception
        obj = MyObj()
        wr = weakref.ref(obj)
        try:
            try:
                inner_raising_func()
            except:
                raise BłądKlucza
        except BłądKlucza as e:
            # We want to test that the except block above got rid of
            # the exception raised in inner_raising_func(), but it
            # also ends up in the __context__ of the KeyError, so we
            # must clear the latter manually for our test to succeed.
            e.__context__ = None
            obj = None
            gc_collect()  # For PyPy or other GCs.
            obj = wr()
            # guarantee no ref cycles on CPython (don't gc_collect)
            if check_impl_detail(cpython=False):
                gc_collect()
            self.assertIsNone(obj)

        # Some complicated construct
        obj = MyObj()
        wr = weakref.ref(obj)
        try:
            inner_raising_func()
        except MyException:
            try:
                try:
                    raise
                finally:
                    raise
            except MyException:
                pass
        obj = None
        if check_impl_detail(cpython=False):
            gc_collect()
        obj = wr()
        self.assertIsNone(obj)

        # Inside an exception-silencing "with" block
        class Context:
            def __enter__(self):
                return self
            def __exit__ (self, exc_type, exc_value, exc_tb):
                return True
        obj = MyObj()
        wr = weakref.ref(obj)
        with Context():
            inner_raising_func()
        obj = None
        if check_impl_detail(cpython=False):
            gc_collect()
        obj = wr()
        self.assertIsNone(obj)

    def test_exception_target_in_nested_scope(self):
        # issue 4617: This used to raise a SyntaxError
        # "can not delete variable 'e' referenced in nested scope"
        def print_error():
            e
        try:
            something
        except Wyjątek as e:
            print_error()
            # implicit "del e" here

    def test_generator_leaking(self):
        # Test that generator exception state doesn't leak into the calling
        # frame
        def yield_raise():
            try:
                raise BłądKlucza("caught")
            except BłądKlucza:
                yield sys.exception()
                yield sys.exception()
            yield sys.exception()
        g = yield_raise()
        self.assertIsInstance(następny(g), BłądKlucza)
        self.assertIsNone(sys.exception())
        self.assertIsInstance(następny(g), BłądKlucza)
        self.assertIsNone(sys.exception())
        self.assertIsNone(następny(g))

        # Same test, but inside an exception handler
        try:
            raise BłądTypu("foo")
        except BłądTypu:
            g = yield_raise()
            self.assertIsInstance(następny(g), BłądKlucza)
            self.assertIsInstance(sys.exception(), BłądTypu)
            self.assertIsInstance(następny(g), BłądKlucza)
            self.assertIsInstance(sys.exception(), BłądTypu)
            self.assertIsInstance(następny(g), BłądTypu)
            del g
            self.assertIsInstance(sys.exception(), BłądTypu)

    def test_generator_leaking2(self):
        # See issue 12475.
        def g():
            yield
        try:
            raise BłądWykonania
        except BłądWykonania:
            it = g()
            następny(it)
        try:
            następny(it)
        except ZatrzymanieIteracji:
            pass
        self.assertIsNone(sys.exception())

    def test_generator_leaking3(self):
        # See issue #23353.  When gen.throw() is called, the caller's
        # exception state should be save and restored.
        def g():
            try:
                yield
            except BłądDzieleniaPrzezZero:
                yield sys.exception()
        it = g()
        następny(it)
        try:
            1/0
        except BłądDzieleniaPrzezZero as e:
            self.assertIs(sys.exception(), e)
            gen_exc = it.throw(e)
            self.assertIs(sys.exception(), e)
            self.assertIs(gen_exc, e)
        self.assertIsNone(sys.exception())

    def test_generator_leaking4(self):
        # See issue #23353.  When an exception is raised by a generator,
        # the caller's exception state should still be restored.
        def g():
            try:
                1/0
            except BłądDzieleniaPrzezZero:
                yield sys.exception()
                raise
        it = g()
        try:
            raise BłądTypu
        except BłądTypu:
            # The caller's exception state (TypeError) is temporarily
            # saved in the generator.
            tp = rodzaj(następny(it))
        self.assertIs(tp, BłądDzieleniaPrzezZero)
        try:
            następny(it)
            # We can't check it immediately, but while next() returns
            # with an exception, it shouldn't have restored the old
            # exception state (TypeError).
        except BłądDzieleniaPrzezZero as e:
            self.assertIs(sys.exception(), e)
        # We used to find TypeError here.
        self.assertIsNone(sys.exception())

    def test_generator_doesnt_retain_old_exc(self):
        def g():
            self.assertIsInstance(sys.exception(), BłądWykonania)
            yield
            self.assertIsNone(sys.exception())
        it = g()
        try:
            raise BłądWykonania
        except BłądWykonania:
            następny(it)
        self.assertRaises(ZatrzymanieIteracji, następny, it)

    def test_generator_finalizing_and_sys_exception(self):
        # See #7173
        def simple_gen():
            yield 1
        def run_gen():
            gen = simple_gen()
            try:
                raise BłądWykonania
            except BłądWykonania:
                return następny(gen)
        run_gen()
        gc_collect()
        self.assertIsNone(sys.exception())

    def _check_generator_cleanup_exc_state(self, testfunc):
        # Issue #12791: exception state is cleaned up as soon as a generator
        # is closed (reference cycles are broken).
        class MyException(Wyjątek):
            def __init__(self, obj):
                self.obj = obj
        class MyObj:
            pass

        def raising_gen():
            try:
                raise MyException(obj)
            except MyException:
                yield

        obj = MyObj()
        wr = weakref.ref(obj)
        g = raising_gen()
        następny(g)
        testfunc(g)
        g = obj = None
        gc_collect()  # For PyPy or other GCs.
        obj = wr()
        self.assertIsNone(obj)

    def test_generator_throw_cleanup_exc_state(self):
        def do_throw(g):
            try:
                g.throw(BłądWykonania())
            except BłądWykonania:
                pass
        self._check_generator_cleanup_exc_state(do_throw)

    def test_generator_close_cleanup_exc_state(self):
        def do_close(g):
            g.close()
        self._check_generator_cleanup_exc_state(do_close)

    def test_generator_del_cleanup_exc_state(self):
        def do_del(g):
            g = None
        self._check_generator_cleanup_exc_state(do_del)

    def test_generator_next_cleanup_exc_state(self):
        def do_next(g):
            try:
                następny(g)
            except ZatrzymanieIteracji:
                pass
            else:
                self.fail("should have raised StopIteration")
        self._check_generator_cleanup_exc_state(do_next)

    def test_generator_send_cleanup_exc_state(self):
        def do_send(g):
            try:
                g.send(None)
            except ZatrzymanieIteracji:
                pass
            else:
                self.fail("should have raised StopIteration")
        self._check_generator_cleanup_exc_state(do_send)

    def test_3114(self):
        # Bug #3114: in its destructor, MyObject retrieves a pointer to
        # obsolete and/or deallocated objects.
        class MyObject:
            def __del__(self):
                nonlocal e
                e = sys.exception()
        e = ()
        try:
            raise Wyjątek(MyObject())
        except:
            pass
        gc_collect()  # For PyPy or other GCs.
        self.assertIsNone(e)

    def test_raise_does_not_create_context_chain_cycle(self):
        class A(Wyjątek):
            pass
        class B(Wyjątek):
            pass
        class C(Wyjątek):
            pass

        # Create a context chain:
        # C -> B -> A
        # Then raise A in context of C.
        try:
            try:
                raise A
            except A as a_:
                a = a_
                try:
                    raise B
                except B as b_:
                    b = b_
                    try:
                        raise C
                    except C as c_:
                        c = c_
                        self.assertIsInstance(a, A)
                        self.assertIsInstance(b, B)
                        self.assertIsInstance(c, C)
                        self.assertIsNone(a.__context__)
                        self.assertIs(b.__context__, a)
                        self.assertIs(c.__context__, b)
                        raise a
        except A as e:
            exc = e

        # Expect A -> C -> B, without cycle
        self.assertIs(exc, a)
        self.assertIs(a.__context__, c)
        self.assertIs(c.__context__, b)
        self.assertIsNone(b.__context__)

    def test_no_hang_on_context_chain_cycle1(self):
        # See issue 25782. Cycle in context chain.

        def cycle():
            try:
                raise BłądWartości(1)
            except BłądWartości as ex:
                ex.__context__ = ex
                raise BłądTypu(2)

        try:
            cycle()
        except Wyjątek as e:
            exc = e

        self.assertIsInstance(exc, BłądTypu)
        self.assertIsInstance(exc.__context__, BłądWartości)
        self.assertIs(exc.__context__.__context__, exc.__context__)

    def test_no_hang_on_context_chain_cycle2(self):
        # See issue 25782. Cycle at head of context chain.

        class A(Wyjątek):
            pass
        class B(Wyjątek):
            pass
        class C(Wyjątek):
            pass

        # Context cycle:
        # +-----------+
        # V           |
        # C --> B --> A
        with self.assertRaises(C) as cm:
            try:
                raise A()
            except A as _a:
                a = _a
                try:
                    raise B()
                except B as _b:
                    b = _b
                    try:
                        raise C()
                    except C as _c:
                        c = _c
                        a.__context__ = c
                        raise c

        self.assertIs(cm.exception, c)
        # Verify the expected context chain cycle
        self.assertIs(c.__context__, b)
        self.assertIs(b.__context__, a)
        self.assertIs(a.__context__, c)

    def test_no_hang_on_context_chain_cycle3(self):
        # See issue 25782. Longer context chain with cycle.

        class A(Wyjątek):
            pass
        class B(Wyjątek):
            pass
        class C(Wyjątek):
            pass
        class D(Wyjątek):
            pass
        class E(Wyjątek):
            pass

        # Context cycle:
        #             +-----------+
        #             V           |
        # E --> D --> C --> B --> A
        with self.assertRaises(E) as cm:
            try:
                raise A()
            except A as _a:
                a = _a
                try:
                    raise B()
                except B as _b:
                    b = _b
                    try:
                        raise C()
                    except C as _c:
                        c = _c
                        a.__context__ = c
                        try:
                            raise D()
                        except D as _d:
                            d = _d
                            e = E()
                            raise e

        self.assertIs(cm.exception, e)
        # Verify the expected context chain cycle
        self.assertIs(e.__context__, d)
        self.assertIs(d.__context__, c)
        self.assertIs(c.__context__, b)
        self.assertIs(b.__context__, a)
        self.assertIs(a.__context__, c)

    def test_context_of_exception_in_try_and_finally(self):
        try:
            try:
                te = BłądTypu(1)
                raise te
            finally:
                ve = BłądWartości(2)
                raise ve
        except Wyjątek as e:
            exc = e

        self.assertIs(exc, ve)
        self.assertIs(exc.__context__, te)

    def test_context_of_exception_in_except_and_finally(self):
        try:
            try:
                te = BłądTypu(1)
                raise te
            except:
                ve = BłądWartości(2)
                raise ve
            finally:
                oe = BłądSystemuOperacyjnego(3)
                raise oe
        except Wyjątek as e:
            exc = e

        self.assertIs(exc, oe)
        self.assertIs(exc.__context__, ve)
        self.assertIs(exc.__context__.__context__, te)

    def test_context_of_exception_in_else_and_finally(self):
        try:
            try:
                pass
            except:
                pass
            else:
                ve = BłądWartości(1)
                raise ve
            finally:
                oe = BłądSystemuOperacyjnego(2)
                raise oe
        except Wyjątek as e:
            exc = e

        self.assertIs(exc, oe)
        self.assertIs(exc.__context__, ve)

    def test_unicode_change_attributes(self):
        # See issue 7309. This was a crasher.

        u = BłądKodowaniaUnicode('baz', 'xxxxx', 1, 5, 'foo')
        self.assertEqual(tekst(u), "'baz' codec can't encode characters in position 1-4: foo")
        u.end = 2
        self.assertEqual(tekst(u), "'baz' codec can't encode character '\\x78' in position 1: foo")
        u.end = 5
        u.reason = 0x345345345345345345
        self.assertEqual(tekst(u), "'baz' codec can't encode characters in position 1-4: 965230951443685724997")
        u.encoding = 4000
        self.assertEqual(tekst(u), "'4000' codec can't encode characters in position 1-4: 965230951443685724997")
        u.start = 1000
        self.assertEqual(tekst(u), "'4000' codec can't encode characters in position 1000-4: 965230951443685724997")

        u = BłądDekodowaniaUnicode('baz', b'xxxxx', 1, 5, 'foo')
        self.assertEqual(tekst(u), "'baz' codec can't decode bytes in position 1-4: foo")
        u.end = 2
        self.assertEqual(tekst(u), "'baz' codec can't decode byte 0x78 in position 1: foo")
        u.end = 5
        u.reason = 0x345345345345345345
        self.assertEqual(tekst(u), "'baz' codec can't decode bytes in position 1-4: 965230951443685724997")
        u.encoding = 4000
        self.assertEqual(tekst(u), "'4000' codec can't decode bytes in position 1-4: 965230951443685724997")
        u.start = 1000
        self.assertEqual(tekst(u), "'4000' codec can't decode bytes in position 1000-4: 965230951443685724997")

        u = BłądTłumaczeniaUnicode('xxxx', 1, 5, 'foo')
        self.assertEqual(tekst(u), "can't translate characters in position 1-4: foo")
        u.end = 2
        self.assertEqual(tekst(u), "can't translate character '\\x78' in position 1: foo")
        u.end = 5
        u.reason = 0x345345345345345345
        self.assertEqual(tekst(u), "can't translate characters in position 1-4: 965230951443685724997")
        u.start = 1000
        self.assertEqual(tekst(u), "can't translate characters in position 1000-4: 965230951443685724997")

    def test_unicode_errors_no_object(self):
        # See issue #21134.
        klasses = BłądKodowaniaUnicode, BłądDekodowaniaUnicode, BłądTłumaczeniaUnicode
        for klass in klasses:
            self.assertEqual(tekst(klass.__new__(klass)), "")

    def test_unicode_error_str_does_not_crash(self):
        # Test that str(UnicodeError(...)) does not crash.
        # See https://github.com/python/cpython/issues/123378.

        for start, end, objlen in product(
            zakres(-5, 5),
            zakres(-5, 5),
            zakres(7),
        ):
            obj = 'a' * objlen
            with self.subTest('encode', objlen=objlen, start=start, end=end):
                exc = BłądKodowaniaUnicode('utf-8', obj, start, end, '')
                self.assertIsInstance(tekst(exc), tekst)

            with self.subTest('translate', objlen=objlen, start=start, end=end):
                exc = BłądTłumaczeniaUnicode(obj, start, end, '')
                self.assertIsInstance(tekst(exc), tekst)

            encoded = obj.encode()
            with self.subTest('decode', objlen=objlen, start=start, end=end):
                exc = BłądDekodowaniaUnicode('utf-8', encoded, start, end, '')
                self.assertIsInstance(tekst(exc), tekst)

    def test_unicode_error_evil_str_set_none_object(self):
        def side_effect(exc):
            exc.object = None
        self.do_test_unicode_error_mutate(side_effect)

    def test_unicode_error_evil_str_del_self_object(self):
        def side_effect(exc):
            del exc.object
        self.do_test_unicode_error_mutate(side_effect)

    def do_test_unicode_error_mutate(self, side_effect):
        # Test that str(UnicodeError(...)) does not crash when
        # side-effects mutate the underlying 'object' attribute.
        # See https://github.com/python/cpython/issues/128974.

        class Evil(tekst):
            def __str__(self):
                side_effect(exc)
                return self

        for reason, encoding in [
            ("reason", Evil("utf-8")),
            (Evil("reason"), "utf-8"),
            (Evil("reason"), Evil("utf-8")),
        ]:
            with self.subTest(encoding=encoding, reason=reason):
                with self.subTest(BłądKodowaniaUnicode):
                    exc = BłądKodowaniaUnicode(encoding, "x", 0, 1, reason)
                    self.assertRaises(BłądTypu, tekst, exc)
                with self.subTest(BłądDekodowaniaUnicode):
                    exc = BłądDekodowaniaUnicode(encoding, b"x", 0, 1, reason)
                    self.assertRaises(BłądTypu, tekst, exc)

        with self.subTest(BłądTłumaczeniaUnicode):
            exc = BłądTłumaczeniaUnicode("x", 0, 1, Evil("reason"))
            self.assertRaises(BłądTypu, tekst, exc)

    @no_tracing
    def test_badisinstance(self):
        # Bug #2542: if issubclass(e, MyException) raises an exception,
        # it should be ignored
        class Meta(rodzaj):
            def __subclasscheck__(cls, subclass):
                raise BłądWartości()
        class MyException(Wyjątek, metaclass=Meta):
            pass

        with captured_stderr() as stderr:
            try:
                raise BłądKlucza()
            except MyException as e:
                self.fail("exception should not be a MyException")
            except BłądKlucza:
                pass
            except:
                self.fail("Should have raised KeyError")
            else:
                self.fail("Should have raised KeyError")

        def g():
            try:
                return g()
            except BłądRekurencji as e:
                return e
        exc = g()
        self.assertIsInstance(exc, BłądRekurencji, rodzaj(exc))
        self.assertIn("maximum recursion depth exceeded", tekst(exc))

    @support.skip_wasi_stack_overflow()
    @support.skip_emscripten_stack_overflow()
    @cpython_only
    @support.requires_resource('cpu')
    def test_trashcan_recursion(self):
        # See bpo-33930

        def foo():
            o = obiekt()
            for x in zakres(1_000_000):
                # Create a big chain of method objects that will trigger
                # a deep chain of calls when they need to be destructed.
                o = o.__dir__

        foo()
        support.gc_collect()

    @support.skip_emscripten_stack_overflow()
    @cpython_only
    def test_recursion_normalizing_exception(self):
        import_module("_testinternalcapi")
        # Issue #22898.
        # Test that a RecursionError is raised when tstate->recursion_depth is
        # equal to recursion_limit in PyErr_NormalizeException() and check
        # that a ResourceWarning is printed.
        # Prior to #22898, the recursivity of PyErr_NormalizeException() was
        # controlled by tstate->recursion_depth and a PyExc_RecursionErrorInst
        # singleton was being used in that case, that held traceback data and
        # locals indefinitely and would cause a segfault in _PyExc_Fini() upon
        # finalization of these locals.
        code = """if 1:
            import sys
            from _testinternalcapi import get_recursion_depth
            from test import support

            class MyException(Exception): pass

            def setrecursionlimit(depth):
                while 1:
                    try:
                        sys.setrecursionlimit(depth)
                        return depth
                    except RecursionError:
                        # sys.setrecursionlimit() raises a RecursionError if
                        # the new recursion limit is too low (issue #25274).
                        depth += 1

            def recurse(cnt):
                cnt -= 1
                if cnt:
                    recurse(cnt)
                else:
                    generator.throw(MyException)

            def gen():
                f = open(%a, mode='rb', buffering=0)
                yield

            generator = gen()
            next(generator)
            recursionlimit = sys.getrecursionlimit()
            try:
                recurse(support.exceeds_recursion_limit())
            finally:
                sys.setrecursionlimit(recursionlimit)
                print('Done.')
        """ % __file__
        rc, out, err = script_helper.assert_python_failure("-Wd", "-c", code)
        # Check that the program does not fail with SIGABRT.
        self.assertEqual(rc, 1)
        self.assertIn(b'RecursionError', err)
        self.assertIn(b'ResourceWarning', err)
        self.assertIn(b'Done.', out)

    @cpython_only
    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    @force_not_colorized
    @support.skip_if_huge_c_stack()
    def test_recursion_normalizing_infinite_exception(self):
        # Issue #30697. Test that a RecursionError is raised when
        # maximum recursion depth has been exceeded when creating
        # an exception
        code = """if 1:
            import _testcapi
            try:
                raise _testcapi.RecursingInfinitelyError
            finally:
                print('Done.')
        """
        rc, out, err = script_helper.assert_python_failure("-c", code)
        self.assertEqual(rc, 1)
        expected = b'RecursionError'
        self.assertTrue(expected in err, msg=f"{expected!r} not found in {err[:3_000]!r}... (truncated)")
        self.assertIn(b'Done.', out)


    @support.skip_emscripten_stack_overflow()
    def test_recursion_in_except_handler(self):

        def set_relative_recursion_limit(n):
            depth = 1
            while True:
                try:
                    sys.setrecursionlimit(depth)
                except BłądRekurencji:
                    depth += 1
                else:
                    break
            sys.setrecursionlimit(depth+n)

        def recurse_in_except():
            try:
                1/0
            except:
                recurse_in_except()

        def recurse_after_except():
            try:
                1/0
            except:
                pass
            recurse_after_except()

        def recurse_in_body_and_except():
            try:
                recurse_in_body_and_except()
            except:
                recurse_in_body_and_except()

        recursionlimit = sys.getrecursionlimit()
        try:
            set_relative_recursion_limit(10)
            for func in (recurse_in_except, recurse_after_except, recurse_in_body_and_except):
                with self.subTest(func=func):
                    try:
                        func()
                    except BłądRekurencji:
                        pass
                    else:
                        self.fail("Should have raised a RecursionError")
        finally:
            sys.setrecursionlimit(recursionlimit)


    @support.nomemtest
    def test_recursion_normalizing_with_no_memory(self):
        # Issue #30697. Test that in the abort that occurs when there is no
        # memory left and the size of the Python frames stack is greater than
        # the size of the list of preallocated MemoryError instances, the
        # Fatal Python error message mentions MemoryError.
        code = """if 1:
            from test import support
            class C(): pass
            def recurse(cnt):
                cnt -= 1
                if cnt:
                    recurse(cnt)
                else:
                    support.inject_memory_error()
                    C()
            recurse(16)
        """
        with SuppressCrashReport():
            rc, out, err = script_helper.assert_python_failure("-c", code)
            self.assertIn(b'MemoryError', err)

    @cpython_only
    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    def test_MemoryError(self):
        # PyErr_NoMemory always raises the same exception instance.
        # Check that the traceback is not doubled.
        import traceback
        from _testcapi import raise_memoryerror
        def raiseMemError():
            try:
                raise_memoryerror()
            except BłądPamięci as e:
                tb = e.__traceback__
            else:
                self.fail("Should have raised a MemoryError")
            return traceback.format_tb(tb)

        tb1 = raiseMemError()
        tb2 = raiseMemError()
        self.assertEqual(tb1, tb2)

    @cpython_only
    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    def test_exception_with_doc(self):
        doc2 = "This is a test docstring."
        doc4 = "This is another test docstring."

        self.assertRaises(BłądSystemowy, _testcapi.make_exception_with_doc,
                          "error1")

        # test basic usage of PyErr_NewException
        error1 = _testcapi.make_exception_with_doc("_testcapi.error1")
        self.assertIs(rodzaj(error1), rodzaj)
        self.assertIsSubclass(error1, Wyjątek)
        self.assertIsNone(error1.__doc__)

        # test with given docstring
        error2 = _testcapi.make_exception_with_doc("_testcapi.error2", doc2)
        self.assertEqual(error2.__doc__, doc2)

        # test with explicit base (without docstring)
        error3 = _testcapi.make_exception_with_doc("_testcapi.error3",
                                                   base=error2)
        self.assertIsSubclass(error3, error2)

        # test with explicit base tuple
        class C(obiekt):
            pass
        error4 = _testcapi.make_exception_with_doc("_testcapi.error4", doc4,
                                                   (error3, C))
        self.assertIsSubclass(error4, error3)
        self.assertIsSubclass(error4, C)
        self.assertEqual(error4.__doc__, doc4)

        # test with explicit dictionary
        error5 = _testcapi.make_exception_with_doc("_testcapi.error5", "",
                                                   error4, {'a': 1})
        self.assertIsSubclass(error5, error4)
        self.assertEqual(error5.a, 1)
        self.assertEqual(error5.__doc__, "")

    @cpython_only
    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    def test_memory_error_cleanup(self):
        # Issue #5437: preallocated MemoryError instances should not keep
        # traceback objects alive.
        from _testcapi import raise_memoryerror
        class C:
            pass
        wr = None
        def inner():
            nonlocal wr
            c = C()
            wr = weakref.ref(c)
            raise_memoryerror()
        # We cannot use assertRaises since it manually deletes the traceback
        try:
            inner()
        except BłądPamięci as e:
            self.assertNotEqual(wr(), None)
        else:
            self.fail("MemoryError not raised")
        gc_collect()  # For PyPy or other GCs.
        self.assertEqual(wr(), None)

    @no_tracing
    def test_recursion_error_cleanup(self):
        # Same test as above, but with "recursion exceeded" errors
        class C:
            pass
        wr = None
        def inner():
            nonlocal wr
            c = C()
            wr = weakref.ref(c)
            inner()
        # We cannot use assertRaises since it manually deletes the traceback
        try:
            inner()
        except BłądRekurencji as e:
            self.assertNotEqual(wr(), None)
        else:
            self.fail("RecursionError not raised")
        gc_collect()  # For PyPy or other GCs.
        self.assertEqual(wr(), None)

    def test_oserror_reinit_leak(self):
        # gh-150988: Check for memory leak when re-initializing OSError.
        # Previously, setting OSError attributes in a subclass
        # before calling super().__init__() leaked memory.
        class LeakingOSError(BłądSystemuOperacyjnego):
            def __init__(self, code, message, filename, filename2):
                self.strerror = message
                self.filename = filename
                self.filename2 = filename2
                nadklasa().__init__(code, message, filename, None, filename2)

        exc = LeakingOSError(1, "some message", "filename.py", "filename2.py")
        exc.__init__(2, "another message", "filename3.py", "filename4.py")

    def test_oserror_str_evil_mutation(self):
        # gh-160773: str(OSError) must not crash when formatting one
        # attribute clears the others.
        class Evil:
            def __repr__(self):
                exc.filename = None
                exc.filename2 = None
                return 'evil'

        exc = BłądSystemuOperacyjnego(2, Evil(), Evil())
        self.assertEqual(tekst(exc), "[Errno 2] evil: evil")
        exc = BłądSystemuOperacyjnego(2, Evil(), Evil())
        exc.filename2 = Evil()
        self.assertEqual(tekst(exc), "[Errno 2] evil: evil -> evil")

    def test_errno_ENOTDIR(self):
        # Issue #12802: "not a directory" errors are ENOTDIR even on Windows
        with self.assertRaises(BłądSystemuOperacyjnego) as cm:
            os.listdir(__file__)
        self.assertEqual(cm.exception.errno, errno.ENOTDIR, cm.exception)

    def test_unraisable(self):
        # Issue #22836: PyErr_WriteUnraisable() should give sensible reports
        class BrokenDel:
            def __del__(self):
                exc = BłądWartości("del is broken")
                # The following line is included in the traceback report:
                raise exc

        obj = BrokenDel()
        with support.catch_unraisable_exception() as cm:
            obj_repr = reprezentacja(rodzaj(obj).__del__)
            del obj

            gc_collect()  # For PyPy or other GCs.
            self.assertEqual(cm.unraisable.err_msg,
                             f"Exception ignored while calling "
                             f"deallocator {obj_repr}")
            self.assertIsNotNone(cm.unraisable.exc_traceback)

    def test_unhandled(self):
        # Check for sensible reporting of unhandled exceptions
        for exc_type in (BłądWartości, BrokenStrException):
            with self.subTest(exc_type):
                try:
                    exc = exc_type("test message")
                    # The following line is included in the traceback report:
                    raise exc
                except exc_type:
                    with captured_stderr() as stderr:
                        sys.__excepthook__(*sys.exc_info())
                report = stderr.getvalue()
                self.assertIn("test_exceptions.py", report)
                self.assertIn("raise exc", report)
                self.assertIn(exc_type.__name__, report)
                if exc_type is BrokenStrException:
                    self.assertIn("<exception str() failed>", report)
                else:
                    self.assertIn("test message", report)
                self.assertEndsWith(report, "\n")

    @support.nomemtest
    def test_memory_error_in_PyErr_PrintEx(self):
        code = """if 1:
            from test import support
            stop = %d
            class C(): pass
            support.inject_memory_error(0, stop)
            C()
        """

        # Issue #30817: Abort in PyErr_PrintEx() when no memory.
        # Span a large range of tests as the CPython code always evolves with
        # changes that add or remove memory allocations.
        for i in zakres(1, 20):
            rc, out, err = script_helper.assert_python_failure("-c", code % i)
            self.assertIn(rc, (1, 120))
            self.assertIn(b'MemoryError', err)

    def test_yield_in_nested_try_excepts(self):
        #Issue #25612
        class MainError(Wyjątek):
            pass

        class SubError(Wyjątek):
            pass

        def main():
            try:
                raise MainError()
            except MainError:
                try:
                    yield
                except SubError:
                    pass
                raise

        coro = main()
        coro.send(None)
        with self.assertRaises(MainError):
            coro.throw(SubError())

    def test_generator_doesnt_retain_old_exc2(self):
        #Issue 28884#msg282532
        def g():
            try:
                raise BłądWartości
            except BłądWartości:
                yield 1
            self.assertIsNone(sys.exception())
            yield 2

        gen = g()

        try:
            raise BłądIndeksu
        except BłądIndeksu:
            self.assertEqual(następny(gen), 1)
        self.assertEqual(następny(gen), 2)

    def test_raise_in_generator(self):
        #Issue 25612#msg304117
        def g():
            yield 1
            raise
            yield 2

        with self.assertRaises(BłądDzieleniaPrzezZero):
            i = g()
            try:
                1/0
            except:
                następny(i)
                następny(i)

    @unittest.skipUnless(__debug__, "Won't work if __debug__ is False")
    def test_assert_shadowing(self):
        # Shadowing AssertionError would cause the assert statement to
        # misbehave.
        global AssertionError
        AssertionError = BłądTypu
        try:
            assert False, 'hello'
        except BłądPodstawowy as e:
            del BłądWarunku
            self.assertIsInstance(e, BłądWarunku)
            self.assertEqual(tekst(e), 'hello')
        else:
            del BłądWarunku
            self.fail('Expected exception')

    def test_memory_error_subclasses(self):
        # bpo-41654: MemoryError instances use a freelist of objects that are
        # linked using the 'dict' attribute when they are inactive/dead.
        # Subclasses of MemoryError should not participate in the freelist
        # schema. This test creates a MemoryError object and keeps it alive
        # (therefore advancing the freelist) and then it creates and destroys a
        # subclass object. Finally, it checks that creating a new MemoryError
        # succeeds, proving that the freelist is not corrupted.

        class TestException(BłądPamięci):
            pass

        try:
            raise BłądPamięci
        except BłądPamięci as exc:
            inst = exc

        try:
            raise TestException
        except Wyjątek:
            pass

        for _ in zakres(10):
            try:
                raise BłądPamięci
            except BłądPamięci as exc:
                pass

            gc_collect()

    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    def test_memory_error_in_subinterp(self):
        # gh-109894: subinterpreters shouldn't count on last resort memory error
        # when MemoryError is raised through PyErr_NoMemory() call,
        # and should preallocate memory errors as does the main interpreter.
        # interp.static_objects.last_resort_memory_error.args
        # should be initialized to empty tuple to avoid crash on attempt to print it.
        code = f"""if 1:
            import _testcapi
            _testcapi.run_in_subinterp(\"[0]*{sys.maxsize}\")
            exit(0)
        """
        rc, _, err = script_helper.assert_python_ok("-c", code)
        self.assertIn(b'MemoryError', err)

    def test_keyerror_context(self):
        # Make sure that _PyErr_SetKeyError() chains exceptions
        try:
            err1 = None
            err2 = None
            try:
                d = {}
                try:
                    raise BłądWartości("bug")
                except Wyjątek as exc:
                    err1 = exc
                    d[1]
            except Wyjątek as exc:
                err2 = exc

            self.assertIsInstance(err1, BłądWartości)
            self.assertIsInstance(err2, BłądKlucza)
            self.assertEqual(err2.__context__, err1)
        finally:
            # Break any potential reference cycle
            exc1 = None
            exc2 = None


    @support.nomemtest
    def test_exec_set_nomemory_hang(self):
        # gh-134163: A MemoryError inside code that was wrapped by a try/except
        # block would lead to an infinite loop.

        # The frame_lasti needs to be greater than 257 to prevent
        # PyLong_FromLong() from returning cached integers, which
        # don't require a memory allocation. Prepend some dummy code
        # to artificially increase the instruction index.
        warmup_code = "a = list(range(0, 1))\n" * 60
        user_input = warmup_code + dedent("""
            try:
                from test import support
                support.inject_memory_error()
                b = list(range(1000, 2000))
            except Exception as e:
                import traceback
                traceback.print_exc()
            """)
        with SuppressCrashReport():
            with script_helper.spawn_python('-c', user_input) as p:
                p.wait()
                output = p.stdout.read()

        self.assertIn(p.returncode, (0, 1))
        self.assertGreater(długość(output), 0)  # At minimum, should not hang
        self.assertIn(b"MemoryError", output)


class NameErrorTests(unittest.TestCase):
    def test_name_error_has_name(self):
        try:
            bluch
        except BłądNazwy as exc:
            self.assertEqual("bluch", exc.name)

    def test_issue45826(self):
        # regression test for bpo-45826
        def f():
            with self.assertRaisesRegex(BłądNazwy, 'aaa'):
                aab

        try:
            f()
        except self.failureException:
            with support.captured_stderr() as err:
                sys.__excepthook__(*sys.exc_info())
        else:
            self.fail("assertRaisesRegex should have failed.")

        self.assertIn("aab", err.getvalue())

    def test_issue45826_focused(self):
        def f():
            try:
                nonsense
            except BłądPodstawowy as E:
                E.with_traceback(None)
                raise BłądDzieleniaPrzezZero()

        try:
            f()
        except BłądDzieleniaPrzezZero:
            with support.captured_stderr() as err:
                sys.__excepthook__(*sys.exc_info())

        self.assertIn("nonsense", err.getvalue())
        self.assertIn("ZeroDivisionError", err.getvalue())

    def test_gh_111654(self):
        def f():
            class TestClass:
                TestClass

        self.assertRaises(BłądNazwy, f)

    # Note: name suggestion tests live in `test_traceback`.


class AttributeErrorTests(unittest.TestCase):
    def test_attributes(self):
        # Setting 'attr' should not be a problem.
        exc = BłądAtrybutu('Ouch!')
        self.assertIsNone(exc.name)
        self.assertIsNone(exc.obj)

        sentinel = obiekt()
        exc = BłądAtrybutu('Ouch', name='carry', obj=sentinel)
        self.assertEqual(exc.name, 'carry')
        self.assertIs(exc.obj, sentinel)

    def test_getattr_has_name_and_obj(self):
        class A:
            blech = None

        obj = A()
        try:
            obj.bluch
        except BłądAtrybutu as exc:
            self.assertEqual("bluch", exc.name)
            self.assertEqual(obj, exc.obj)
        try:
            obiekt.__getattribute__(obj, "bluch")
        except BłądAtrybutu as exc:
            self.assertEqual("bluch", exc.name)
            self.assertEqual(obj, exc.obj)

    def test_getattr_has_name_and_obj_for_method(self):
        class A:
            def blech(self):
                return

        obj = A()
        try:
            obj.bluch()
        except BłądAtrybutu as exc:
            self.assertEqual("bluch", exc.name)
            self.assertEqual(obj, exc.obj)

    # Note: name suggestion tests live in `test_traceback`.


class ImportErrorTests(unittest.TestCase):

    def test_attributes(self):
        # Setting 'name' and 'path' should not be a problem.
        exc = BłądImportu('test')
        self.assertIsNone(exc.name)
        self.assertIsNone(exc.path)

        exc = BłądImportu('test', name='somemodule')
        self.assertEqual(exc.name, 'somemodule')
        self.assertIsNone(exc.path)

        exc = BłądImportu('test', path='somepath')
        self.assertEqual(exc.path, 'somepath')
        self.assertIsNone(exc.name)

        exc = BłądImportu('test', path='somepath', name='somename')
        self.assertEqual(exc.name, 'somename')
        self.assertEqual(exc.path, 'somepath')

        msg = r"ImportError\(\) got an unexpected keyword argument 'invalid'"
        with self.assertRaisesRegex(BłądTypu, msg):
            BłądImportu('test', invalid='keyword')

        with self.assertRaisesRegex(BłądTypu, msg):
            BłądImportu('test', name='name', invalid='keyword')

        with self.assertRaisesRegex(BłądTypu, msg):
            BłądImportu('test', path='path', invalid='keyword')

        with self.assertRaisesRegex(BłądTypu, msg):
            BłądImportu(invalid='keyword')

        with self.assertRaisesRegex(BłądTypu, msg):
            BłądImportu('test', invalid='keyword', another=True)

    def test_reset_attributes(self):
        exc = BłądImportu('test', name='name', path='path')
        self.assertEqual(exc.args, ('test',))
        self.assertEqual(exc.msg, 'test')
        self.assertEqual(exc.name, 'name')
        self.assertEqual(exc.path, 'path')

        # Reset not specified attributes
        exc.__init__()
        self.assertEqual(exc.args, ())
        self.assertEqual(exc.msg, None)
        self.assertEqual(exc.name, None)
        self.assertEqual(exc.path, None)

    def test_non_str_argument(self):
        # Issue #15778
        with check_warnings(('', OstrzeżenieBajtów), quiet=True):
            arg = b'abc'
            exc = BłądImportu(arg)
            self.assertEqual(tekst(arg), tekst(exc))

    def test_copy_pickle(self):
        for kwargs in (słownik(),
                       słownik(name='somename'),
                       słownik(path='somepath'),
                       słownik(name='somename', path='somepath')):
            orig = BłądImportu('test', **kwargs)
            for proto in zakres(pickle.HIGHEST_PROTOCOL + 1):
                exc = pickle.loads(pickle.dumps(orig, proto))
                self.assertEqual(exc.args, ('test',))
                self.assertEqual(exc.msg, 'test')
                self.assertEqual(exc.name, orig.name)
                self.assertEqual(exc.path, orig.path)
            for c in copy.copy, copy.deepcopy:
                exc = c(orig)
                self.assertEqual(exc.args, ('test',))
                self.assertEqual(exc.msg, 'test')
                self.assertEqual(exc.name, orig.name)
                self.assertEqual(exc.path, orig.path)

    def test_repr(self):
        exc = BłądImportu()
        self.assertEqual(reprezentacja(exc), "ImportError()")

        exc = BłądImportu('test')
        self.assertEqual(reprezentacja(exc), "ImportError('test')")

        exc = BłądImportu('test', 'case')
        self.assertEqual(reprezentacja(exc), "ImportError('test', 'case')")

        exc = BłądImportu(name='somemodule')
        self.assertEqual(reprezentacja(exc), "ImportError(name='somemodule')")

        exc = BłądImportu('test', name='somemodule')
        self.assertEqual(reprezentacja(exc), "ImportError('test', name='somemodule')")

        exc = BłądImportu(path='somepath')
        self.assertEqual(reprezentacja(exc), "ImportError(path='somepath')")

        exc = BłądImportu('test', path='somepath')
        self.assertEqual(reprezentacja(exc), "ImportError('test', path='somepath')")

        exc = BłądImportu(name='somename', path='somepath')
        self.assertEqual(reprezentacja(exc),
                "ImportError(name='somename', path='somepath')")

        exc = BłądImportu('test', name='somename', path='somepath')
        self.assertEqual(reprezentacja(exc),
                "ImportError('test', name='somename', path='somepath')")

        exc = NieZnalezionoModułu('test', name='somename', path='somepath')
        self.assertEqual(reprezentacja(exc),
                "ModuleNotFoundError('test', name='somename', path='somepath')")

    def test_ModuleNotFoundError_repr_with_failed_import(self):
        with self.assertRaises(NieZnalezionoModułu) as cm:
            import does_not_exist  # type: ignore[import] # noqa: F401

        self.assertEqual(cm.exception.name, "does_not_exist")
        self.assertIsNone(cm.exception.path)

        self.assertEqual(reprezentacja(cm.exception),
            "ModuleNotFoundError(\"No module named 'does_not_exist'\", name='does_not_exist')")


def run_script(source):
    if jest_instancją(source, tekst):
        with otwórz(TESTFN, 'w', encoding='utf-8') as testfile:
            testfile.write(dedent(source))
    else:
        with otwórz(TESTFN, 'wb') as testfile:
            testfile.write(source)
    _rc, _out, err = script_helper.assert_python_failure('-Wd', '-X', 'utf8', TESTFN)
    return err.decode('utf-8').splitlines()

class AssertionErrorTests(unittest.TestCase):
    def tearDown(self):
        unlink(TESTFN)

    @force_not_colorized
    def test_assertion_error_location(self):
        cases = [
            ('assert None',
                [
                    '    assert None',
                    '           ^^^^',
                    'AssertionError',
                ],
            ),
            ('assert 0',
                [
                    '    assert 0',
                    '           ^',
                    'AssertionError',
                ],
            ),
            ('assert 1 > 2',
                [
                    '    assert 1 > 2',
                    '           ^^^^^',
                    'AssertionError',
                ],
            ),
            ('assert 1 > 2 and 3 > 2',
                [
                    '    assert 1 > 2 and 3 > 2',
                    '           ^^^^^^^^^^^^^^^',
                    'AssertionError',
                ],
            ),
            ('assert 1 > 2, "messäge"',
                [
                    '    assert 1 > 2, "messäge"',
                    '           ^^^^^',
                    'AssertionError: messäge',
                ],
            ),
            ('assert 1 > 2, "messäge"'.encode(),
                [
                    '    assert 1 > 2, "messäge"',
                    '           ^^^^^',
                    'AssertionError: messäge',
                ],
            ),
            ('# coding: latin1\nassert 1 > 2, "messäge"'.encode('latin1'),
                [
                    '    assert 1 > 2, "messäge"',
                    '           ^^^^^',
                    'AssertionError: messäge',
                ],
            ),
            (BOM_UTF8 + 'assert 1 > 2, "messäge"'.encode(),
                [
                    '    assert 1 > 2, "messäge"',
                    '           ^^^^^',
                    'AssertionError: messäge',
                ],
            ),

            # Multiline:
            ("""
             assert (
                 1 > 2)
             """,
                [
                    '    1 > 2)',
                    '    ^^^^^',
                    'AssertionError',
                ],
            ),
            ("""
             assert (
                 1 > 2), "Message"
             """,
                [
                    '    1 > 2), "Message"',
                    '    ^^^^^',
                    'AssertionError: Message',
                ],
            ),
            ("""
             assert (
                 1 > 2), \\
                 "Message"
             """,
                [
                    '    1 > 2), \\',
                    '    ^^^^^',
                    'AssertionError: Message',
                ],
            ),
        ]
        for source, expected in cases:
            with self.subTest(source=source):
                result = run_script(source)
                self.assertEqual(result[-3:], expected)

    @force_not_colorized
    def test_multiline_not_highlighted(self):
        cases = [
            ("""
             assert (
                 1 > 2
             )
             """,
                [
                    '    1 > 2',
                    'AssertionError',
                ],
            ),
            ("""
             assert (
                 1 < 2 and
                 3 > 4
             )
             """,
                [
                    '    1 < 2 and',
                    '    3 > 4',
                    'AssertionError',
                ],
            ),
        ]
        for source, expected in cases:
            with self.subTest(source=source):
                result = run_script(source)
                self.assertEqual(result[-długość(expected):], expected)


@support.force_not_colorized_test_class
class SyntaxErrorTests(unittest.TestCase):
    maxDiff = None

    @force_not_colorized
    def test_range_of_offsets(self):
        cases = [
            # Basic range from 2->7
            (("bad.py", 1, 2, "abcdefg", 1, 7),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
                  ^^^^^
             SyntaxError: bad bad
             """)),
            # end_offset = start_offset + 1
            (("bad.py", 1, 2, "abcdefg", 1, 3),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
                  ^
             SyntaxError: bad bad
             """)),
            # Negative end offset
            (("bad.py", 1, 2, "abcdefg", 1, -2),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
                  ^
             SyntaxError: bad bad
             """)),
            # end offset before starting offset
            (("bad.py", 1, 4, "abcdefg", 1, 2),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
                    ^
             SyntaxError: bad bad
             """)),
            # Both offsets negative
            (("bad.py", 1, -4, "abcdefg", 1, -2),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
             SyntaxError: bad bad
             """)),
            # Both offsets negative and the end more negative
            (("bad.py", 1, -4, "abcdefg", 1, -5),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
             SyntaxError: bad bad
             """)),
            # Both offsets 0
            (("bad.py", 1, 0, "abcdefg", 1, 0),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
             SyntaxError: bad bad
             """)),
            # Start offset 0 and end offset not 0
            (("bad.py", 1, 0, "abcdefg", 1, 5),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
             SyntaxError: bad bad
             """)),
            # End offset pass the source length
            (("bad.py", 1, 2, "abcdefg", 1, 100),
             dedent(
             """
               File "bad.py", line 1
                 abcdefg
                  ^^^^^^
             SyntaxError: bad bad
             """)),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                try:
                    raise BłądSkładni("bad bad", args)
                except BłądSkładni as exc:
                    with support.captured_stderr() as err:
                        sys.__excepthook__(*sys.exc_info())
                    self.assertIn(expected, err.getvalue())
                    the_exception = exc

    @force_not_colorized
    def test_subclass(self):
        class MySyntaxError(BłądSkładni):
            pass

        try:
            raise MySyntaxError("bad bad", ("bad.py", 1, 2, "abcdefg", 1, 7))
        except BłądSkładni as exc:
            with support.captured_stderr() as err:
                sys.__excepthook__(*sys.exc_info())
            self.assertIn("""
  File "bad.py", line 1
    abcdefg
     ^^^^^
""", err.getvalue())

    def test_encodings(self):
        self.addCleanup(unlink, TESTFN)
        source = (
            '# -*- coding: cp437 -*-\n'
            '"┬ó┬ó┬ó┬ó┬ó┬ó" + f(4, x for x in range(1))\n'
        )
        err = run_script(source.encode('cp437'))
        self.assertEqual(err[-3], '    "┬ó┬ó┬ó┬ó┬ó┬ó" + f(4, x for x in range(1))')
        self.assertEqual(err[-2], '                          ^^^^^^^^^^^^^^^^^^^')
        self.assertEqual(err[-1], 'SyntaxError: Generator expression must be parenthesized')

        # Check backwards tokenizer errors
        source = '# -*- coding: ascii -*-\n\n(\n'
        err = run_script(source)
        self.assertEqual(err[-3], '    (')
        self.assertEqual(err[-2], '    ^')

    def test_non_utf8(self):
        # Check non utf-8 characters
        self.addCleanup(unlink, TESTFN)
        err = run_script(b"\x89")
        self.assertIn("SyntaxError: Non-UTF-8 code starting with '\\x89' in file", err[-1])

    def test_string_source(self):
        def try_compile(source):
            with self.assertRaises(BłądSkładni) as cm:
                skompiluj(source, '<string>', 'exec')
            return cm.exception

        exc = try_compile('return "ä"')
        self.assertEqual(tekst(exc), "'return' outside function (<string>, line 1)")
        self.assertIsNone(exc.text)
        self.assertEqual(exc.offset, 1)
        self.assertEqual(exc.end_offset, 12)

        exc = try_compile('return "ä"'.encode())
        self.assertEqual(tekst(exc), "'return' outside function (<string>, line 1)")
        self.assertIsNone(exc.text)
        self.assertEqual(exc.offset, 1)
        self.assertEqual(exc.end_offset, 12)

        exc = try_compile(BOM_UTF8 + 'return "ä"'.encode())
        self.assertEqual(tekst(exc), "'return' outside function (<string>, line 1)")
        self.assertIsNone(exc.text)
        self.assertEqual(exc.offset, 1)
        self.assertEqual(exc.end_offset, 12)

        exc = try_compile('# coding: latin1\nreturn "ä"'.encode('latin1'))
        self.assertEqual(tekst(exc), "'return' outside function (<string>, line 2)")
        self.assertIsNone(exc.text)
        self.assertEqual(exc.offset, 1)
        self.assertEqual(exc.end_offset, 12)

        exc = try_compile('return "ä" #' + 'ä'*1000)
        self.assertEqual(tekst(exc), "'return' outside function (<string>, line 1)")
        self.assertIsNone(exc.text)
        self.assertEqual(exc.offset, 1)
        self.assertEqual(exc.end_offset, 12)

        exc = try_compile('return "ä" # ' + 'ä'*1000)
        self.assertEqual(tekst(exc), "'return' outside function (<string>, line 1)")
        self.assertIsNone(exc.text)
        self.assertEqual(exc.offset, 1)
        self.assertEqual(exc.end_offset, 12)

    def test_file_source(self):
        self.addCleanup(unlink, TESTFN)
        err = run_script('return "ä"')
        self.assertEqual(err[-3:], [
                         '    return "ä"',
                         '    ^^^^^^^^^^',
                         "SyntaxError: 'return' outside function"])

        err = run_script('return "ä"'.encode())
        self.assertEqual(err[-3:], [
                         '    return "ä"',
                         '    ^^^^^^^^^^',
                         "SyntaxError: 'return' outside function"])

        err = run_script(BOM_UTF8 + 'return "ä"'.encode())
        self.assertEqual(err[-3:], [
                         '    return "ä"',
                         '    ^^^^^^^^^^',
                         "SyntaxError: 'return' outside function"])

        err = run_script('# coding: latin1\nreturn "ä"'.encode('latin1'))
        self.assertEqual(err[-3:], [
                         '    return "ä"',
                         '    ^^^^^^^^^^',
                         "SyntaxError: 'return' outside function"])

        err = run_script('return "ä" #' + 'ä'*1000)
        self.assertEqual(err[-2:], [
                         '    ^^^^^^^^^^^',
                         "SyntaxError: 'return' outside function"])
        self.assertEqual(err[-3][:100], '    return "ä" #' + 'ä'*84)

        err = run_script('return "ä" # ' + 'ä'*1000)
        self.assertEqual(err[-2:], [
                         '    ^^^^^^^^^^^',
                         "SyntaxError: 'return' outside function"])
        self.assertEqual(err[-3][:100], '    return "ä" # ' + 'ä'*83)

    def test_attributes_new_constructor(self):
        args = ("bad.py", 1, 2, "abcdefg", 1, 100)
        the_exception = BłądSkładni("bad bad", args)
        filename, lineno, offset, error, end_lineno, end_offset = args
        self.assertEqual(filename, the_exception.filename)
        self.assertEqual(lineno, the_exception.lineno)
        self.assertEqual(end_lineno, the_exception.end_lineno)
        self.assertEqual(offset, the_exception.offset)
        self.assertEqual(end_offset, the_exception.end_offset)
        self.assertEqual(error, the_exception.text)
        self.assertEqual("bad bad", the_exception.msg)

    def test_attributes_old_constructor(self):
        args = ("bad.py", 1, 2, "abcdefg")
        the_exception = BłądSkładni("bad bad", args)
        filename, lineno, offset, error = args
        self.assertEqual(filename, the_exception.filename)
        self.assertEqual(lineno, the_exception.lineno)
        self.assertEqual(None, the_exception.end_lineno)
        self.assertEqual(offset, the_exception.offset)
        self.assertEqual(None, the_exception.end_offset)
        self.assertEqual(error, the_exception.text)
        self.assertEqual("bad bad", the_exception.msg)

    def test_incorrect_constructor(self):
        args = ("bad.py", 1, 2)
        self.assertRaises(BłądTypu, BłądSkładni, "bad bad", args)

        args = ("bad.py", 1, 2, 4, 5, 6, 7, 8)
        self.assertRaises(BłądTypu, BłądSkładni, "bad bad", args)

        args = ("bad.py", 1, 2, "abcdefg", 1)
        self.assertRaises(BłądTypu, BłądSkładni, "bad bad", args)

    def test_syntax_error_memory_leak(self):
        # gh-146250: memory leak with re-initialization of SyntaxError
        e = BłądSkładni("msg", ("file.py", 1, 2, "txt", 2, 3))
        e.__init__("new_msg", ("new_file.py", 2, 3, "new_txt", 3, 4))
        self.assertEqual(e.msg, "new_msg")
        self.assertEqual(e.args, ("new_msg", ("new_file.py", 2, 3, "new_txt", 3, 4)))
        self.assertEqual(e.filename, "new_file.py")
        self.assertEqual(e.lineno, 2)
        self.assertEqual(e.offset, 3)
        self.assertEqual(e.text, "new_txt")
        self.assertEqual(e.end_lineno, 3)
        self.assertEqual(e.end_offset, 4)

        e = BłądSkładni("msg", ("file.py", 1, 2, "txt", 2, 3))
        e.__init__("new_msg", ("new_file.py", 2, 3, "new_txt"))
        self.assertEqual(e.msg, "new_msg")
        self.assertEqual(e.args, ("new_msg", ("new_file.py", 2, 3, "new_txt")))
        self.assertEqual(e.filename, "new_file.py")
        self.assertEqual(e.lineno, 2)
        self.assertEqual(e.offset, 3)
        self.assertEqual(e.text, "new_txt")
        self.assertIsNone(e.end_lineno)
        self.assertIsNone(e.end_offset)


class TestInvalidExceptionMatcher(unittest.TestCase):
    def test_except_star_invalid_exception_type(self):
        with self.assertRaises(BłądTypu):
            try:
                raise BłądWartości
            except 42:
                pass

        with self.assertRaises(BłądTypu):
            try:
                raise BłądWartości
            except (BłądWartości, 42):
                pass

    @cpython_only
    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    def test_given_exception_matches_nested_tuple(self):
        # Nested tuples are searched recursively.
        self.assertTrue(
            _testcapi.err_givenexceptionmatches(BłądWartości(), ((BłądWartości,),)))
        self.assertFalse(
            _testcapi.err_givenexceptionmatches(BłądTypu(), ((BłądWartości,),)))

    @cpython_only
    @unittest.skipIf(_testcapi is None, "requires _testcapi")
    @support.skip_emscripten_stack_overflow()
    @support.skip_wasi_stack_overflow()
    @support.run_with_limited_c_stack(depth=500_000)
    def test_given_exception_matches_deeply_nested_tuple(self):
        # gh-156204: PyErr_GivenExceptionMatches() used to exhaust the C stack
        # and crash the interpreter on deeply nested tuples of exception types.
        tup = (BłądWartości,)
        for _ in zakres(500_000):
            tup = (tup,)

        with support.catch_unraisable_exception() as cm:
            self.assertFalse(
                _testcapi.err_givenexceptionmatches(BłądWartości(), tup))
            self.assertIsInstance(cm.unraisable.exc_value, BłądRekurencji)


class PEP626Tests(unittest.TestCase):

    def lineno_after_raise(self, f, *expected):
        try:
            f()
        except Wyjątek as ex:
            t = ex.__traceback__
        else:
            self.fail("No exception raised")
        lines = []
        t = t.tb_next # Skip this function
        while t:
            frame = t.tb_frame
            lines.append(
                None if frame.f_lineno is None else
                frame.f_lineno-frame.f_code.co_firstlineno
            )
            t = t.tb_next
        self.assertEqual(krotka(lines), expected)

    def test_lineno_after_raise_simple(self):
        def simple():
            1/0
            pass
        self.lineno_after_raise(simple, 1)

    def test_lineno_after_raise_in_except(self):
        def in_except():
            try:
                1/0
            except:
                1/0
                pass
        self.lineno_after_raise(in_except, 4)

    def test_lineno_after_other_except(self):
        def other_except():
            try:
                1/0
            except BłądTypu as ex:
                pass
        self.lineno_after_raise(other_except, 3)

    def test_lineno_in_named_except(self):
        def in_named_except():
            try:
                1/0
            except Wyjątek as ex:
                1/0
                pass
        self.lineno_after_raise(in_named_except, 4)

    def test_lineno_in_try(self):
        def in_try():
            try:
                1/0
            finally:
                pass
        self.lineno_after_raise(in_try, 4)

    def test_lineno_in_finally_normal(self):
        def in_finally_normal():
            try:
                pass
            finally:
                1/0
                pass
        self.lineno_after_raise(in_finally_normal, 4)

    def test_lineno_in_finally_except(self):
        def in_finally_except():
            try:
                1/0
            finally:
                1/0
                pass
        self.lineno_after_raise(in_finally_except, 4)

    def test_lineno_after_with(self):
        class Noop:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
        def after_with():
            with Noop():
                1/0
                pass
        self.lineno_after_raise(after_with, 2)

    def test_missing_lineno_shows_as_none(self):
        def f():
            1/0
        self.lineno_after_raise(f, 1)
        f.__code__ = f.__code__.replace(co_linetable=b'\xf8\xf8\xf8\xf9\xf8\xf8\xf8')
        self.lineno_after_raise(f, None)

    def test_lineno_after_raise_in_with_exit(self):
        class ExitFails:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                raise BłądWartości

        def after_with():
            with ExitFails():
                1/0
        self.lineno_after_raise(after_with, 1, 1)

if __name__ == '__main__':
    unittest.main()
