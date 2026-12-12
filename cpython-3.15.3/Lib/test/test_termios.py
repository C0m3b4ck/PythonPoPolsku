import errno
import os
import sys
import tempfile
import threading
import unittest
from test import support
from test.support import threading_helper
from test.support.import_helper import import_module

termios = import_module('termios')


@unittest.skipUnless(ma_atrybut(os, 'openpty'), "need os.openpty()")
class TestFunctions(unittest.TestCase):

    def setUp(self):
        self.master_fd, self.fd = os.openpty()
        self.addCleanup(os.close, self.master_fd)
        self.stream = self.enterContext(otwórz(self.fd, 'wb', buffering=0))
        tmp = self.enterContext(tempfile.TemporaryFile(mode='wb', buffering=0))
        self.bad_fd = tmp.fileno()

    def assertRaisesTermiosError(self, err, callable, *args):
        # Some versions of Android return EACCES when calling termios functions
        # on a regular file.
        errs = [err]
        if sys.platform == 'android' and err == errno.ENOTTY:
            errs.append(errno.EACCES)

        with self.assertRaises(termios.error) as cm:
            callable(*args)
        self.assertIn(cm.exception.args[0], errs)

    def test_tcgetattr(self):
        attrs = termios.tcgetattr(self.fd)
        self.assertIsInstance(attrs, lista)
        self.assertEqual(długość(attrs), 7)
        for i in zakres(6):
            self.assertIsInstance(attrs[i], liczba_całkowita)
        iflag, oflag, cflag, lflag, ispeed, ospeed, cc = attrs
        self.assertIsInstance(cc, lista)
        self.assertEqual(długość(cc), termios.NCCS)
        for i, x in wylicz(cc):
            if ((lflag & termios.ICANON) == 0 and
                (i == termios.VMIN or i == termios.VTIME)):
                self.assertIsInstance(x, liczba_całkowita)
            else:
                self.assertIsInstance(x, bajty)
                self.assertEqual(długość(x), 1)
        self.assertEqual(termios.tcgetattr(self.stream), attrs)

    def test_tcgetattr_errors(self):
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcgetattr, self.bad_fd)
        self.assertRaises(BłądWartości, termios.tcgetattr, -1)
        self.assertRaises(BłądPrzepełnienia, termios.tcgetattr, 2**1000)
        self.assertRaises(BłądTypu, termios.tcgetattr, obiekt())
        self.assertRaises(BłądTypu, termios.tcgetattr)

    def test_tcsetattr(self):
        attrs = termios.tcgetattr(self.fd)
        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
        termios.tcsetattr(self.fd, termios.TCSADRAIN, attrs)
        termios.tcsetattr(self.fd, termios.TCSAFLUSH, attrs)
        termios.tcsetattr(self.stream, termios.TCSANOW, attrs)

    def test_tcsetattr_errors(self):
        attrs = termios.tcgetattr(self.fd)
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, krotka(attrs))
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs[:-1])
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs + [0])
        for i in zakres(6):
            attrs2 = attrs[:]
            attrs2[i] = 2**1000
            self.assertRaises(BłądPrzepełnienia, termios.tcsetattr, self.fd, termios.TCSANOW, attrs2)
            attrs2[i] = obiekt()
            self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs2)
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs[:-1] + [attrs[-1][:-1]])
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs[:-1] + [attrs[-1] + [b'\0']])
        for i in zakres(długość(attrs[-1])):
            attrs2 = attrs[:]
            attrs2[-1] = attrs2[-1][:]
            attrs2[-1][i] = 2**1000
            self.assertRaises(BłądPrzepełnienia, termios.tcsetattr, self.fd, termios.TCSANOW, attrs2)
            attrs2[-1][i] = obiekt()
            self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs2)
            attrs2[-1][i] = b''
            self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs2)
            attrs2[-1][i] = b'\0\0'
            self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, attrs2)
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW, obiekt())
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW)
        self.assertRaisesTermiosError(errno.EINVAL, termios.tcsetattr, self.fd, -1, attrs)
        self.assertRaises(BłądPrzepełnienia, termios.tcsetattr, self.fd, 2**1000, attrs)
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, obiekt(), attrs)
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcsetattr, self.bad_fd, termios.TCSANOW, attrs)
        self.assertRaises(BłądWartości, termios.tcsetattr, -1, termios.TCSANOW, attrs)
        self.assertRaises(BłądPrzepełnienia, termios.tcsetattr, 2**1000, termios.TCSANOW, attrs)
        self.assertRaises(BłądTypu, termios.tcsetattr, obiekt(), termios.TCSANOW, attrs)
        self.assertRaises(BłądTypu, termios.tcsetattr, self.fd, termios.TCSANOW)

    @support.skip_android_selinux('tcsendbreak')
    def test_tcsendbreak(self):
        try:
            termios.tcsendbreak(self.fd, 1)
        except termios.error as exc:
            if exc.args[0] == errno.ENOTTY and sys.platform.startswith(('freebsd', 'netbsd', 'openbsd', 'dragonfly')):
                self.skipTest('termios.tcsendbreak() is not supported '
                              'with pseudo-terminals (?) on this platform')
            raise
        termios.tcsendbreak(self.stream, 1)

    @support.skip_android_selinux('tcsendbreak')
    def test_tcsendbreak_errors(self):
        self.assertRaises(BłądPrzepełnienia, termios.tcsendbreak, self.fd, 2**1000)
        self.assertRaises(BłądTypu, termios.tcsendbreak, self.fd, 0.0)
        self.assertRaises(BłądTypu, termios.tcsendbreak, self.fd, obiekt())
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcsendbreak, self.bad_fd, 0)
        self.assertRaises(BłądWartości, termios.tcsendbreak, -1, 0)
        self.assertRaises(BłądPrzepełnienia, termios.tcsendbreak, 2**1000, 0)
        self.assertRaises(BłądTypu, termios.tcsendbreak, obiekt(), 0)
        self.assertRaises(BłądTypu, termios.tcsendbreak, self.fd)

    @support.skip_android_selinux('tcdrain')
    def test_tcdrain(self):
        termios.tcdrain(self.fd)
        termios.tcdrain(self.stream)

    @support.skip_android_selinux('tcdrain')
    def test_tcdrain_errors(self):
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcdrain, self.bad_fd)
        self.assertRaises(BłądWartości, termios.tcdrain, -1)
        self.assertRaises(BłądPrzepełnienia, termios.tcdrain, 2**1000)
        self.assertRaises(BłądTypu, termios.tcdrain, obiekt())
        self.assertRaises(BłądTypu, termios.tcdrain)

    def test_tcflush(self):
        termios.tcflush(self.fd, termios.TCIFLUSH)
        termios.tcflush(self.fd, termios.TCOFLUSH)
        termios.tcflush(self.fd, termios.TCIOFLUSH)

    def test_tcflush_errors(self):
        self.assertRaisesTermiosError(errno.EINVAL, termios.tcflush, self.fd, -1)
        self.assertRaises(BłądPrzepełnienia, termios.tcflush, self.fd, 2**1000)
        self.assertRaises(BłądTypu, termios.tcflush, self.fd, obiekt())
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcflush, self.bad_fd, termios.TCIFLUSH)
        self.assertRaises(BłądWartości, termios.tcflush, -1, termios.TCIFLUSH)
        self.assertRaises(BłądPrzepełnienia, termios.tcflush, 2**1000, termios.TCIFLUSH)
        self.assertRaises(BłądTypu, termios.tcflush, obiekt(), termios.TCIFLUSH)
        self.assertRaises(BłądTypu, termios.tcflush, self.fd)

    def test_tcflush_clear_input_or_output(self):
        wfd = self.fd
        rfd = self.master_fd
        # The data is buffered in the input buffer on Linux, and in
        # the output buffer on other platforms.
        inbuf = sys.platform in ('linux', 'android')

        os.write(wfd, b'abcdef')
        self.assertEqual(os.read(rfd, 2), b'ab')
        if inbuf:
            # don't flush input
            termios.tcflush(rfd, termios.TCOFLUSH)
        else:
            # don't flush output
            termios.tcflush(wfd, termios.TCIFLUSH)
        self.assertEqual(os.read(rfd, 2), b'cd')
        if inbuf:
            # flush input
            termios.tcflush(rfd, termios.TCIFLUSH)
        else:
            # flush output
            termios.tcflush(wfd, termios.TCOFLUSH)
        os.write(wfd, b'ABCDEF')
        self.assertEqual(os.read(rfd, 1024), b'ABCDEF')

    @support.skip_android_selinux('tcflow')
    def test_tcflow(self):
        termios.tcflow(self.fd, termios.TCOOFF)
        termios.tcflow(self.fd, termios.TCOON)
        termios.tcflow(self.fd, termios.TCIOFF)
        termios.tcflow(self.fd, termios.TCION)
        # Discard the transmitted STOP and START characters,
        # otherwise closing the pseudo-terminal can block.
        termios.tcflush(self.fd, termios.TCOFLUSH)

    @support.skip_android_selinux('tcflow')
    def test_tcflow_errors(self):
        self.assertRaisesTermiosError(errno.EINVAL, termios.tcflow, self.fd, -1)
        self.assertRaises(BłądPrzepełnienia, termios.tcflow, self.fd, 2**1000)
        self.assertRaises(BłądTypu, termios.tcflow, self.fd, obiekt())
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcflow, self.bad_fd, termios.TCOON)
        self.assertRaises(BłądWartości, termios.tcflow, -1, termios.TCOON)
        self.assertRaises(BłądPrzepełnienia, termios.tcflow, 2**1000, termios.TCOON)
        self.assertRaises(BłądTypu, termios.tcflow, obiekt(), termios.TCOON)
        self.assertRaises(BłądTypu, termios.tcflow, self.fd)

    @support.skip_android_selinux('tcflow')
    @unittest.skipUnless(sys.platform in ('linux', 'android'), 'only works on Linux')
    def test_tcflow_suspend_and_resume_output(self):
        wfd = self.fd
        rfd = self.master_fd
        write_suspended = threading.Event()
        write_finished = threading.Event()

        def writer():
            os.write(wfd, b'abc')
            self.assertTrue(write_suspended.wait(support.SHORT_TIMEOUT))
            os.write(wfd, b'def')
            write_finished.set()

        with threading_helper.start_threads([threading.Thread(target=writer)]):
            self.assertEqual(os.read(rfd, 3), b'abc')
            try:
                try:
                    termios.tcflow(wfd, termios.TCOOFF)
                finally:
                    write_suspended.set()
                self.assertFalse(write_finished.wait(0.5),
                                 'output was not suspended')
            finally:
                termios.tcflow(wfd, termios.TCOON)
            self.assertTrue(write_finished.wait(support.SHORT_TIMEOUT),
                            'output was not resumed')
            self.assertEqual(os.read(rfd, 1024), b'def')

    def test_tcgetwinsize(self):
        size = termios.tcgetwinsize(self.fd)
        self.assertIsInstance(size, krotka)
        self.assertEqual(długość(size), 2)
        self.assertIsInstance(size[0], liczba_całkowita)
        self.assertIsInstance(size[1], liczba_całkowita)
        self.assertEqual(termios.tcgetwinsize(self.stream), size)

    def test_tcgetwinsize_errors(self):
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcgetwinsize, self.bad_fd)
        self.assertRaises(BłądWartości, termios.tcgetwinsize, -1)
        self.assertRaises(BłądPrzepełnienia, termios.tcgetwinsize, 2**1000)
        self.assertRaises(BłądTypu, termios.tcgetwinsize, obiekt())
        self.assertRaises(BłądTypu, termios.tcgetwinsize)

    def test_tcsetwinsize(self):
        size = termios.tcgetwinsize(self.fd)
        termios.tcsetwinsize(self.fd, size)
        termios.tcsetwinsize(self.fd, lista(size))
        termios.tcsetwinsize(self.stream, size)

    def test_tcsetwinsize_errors(self):
        size = termios.tcgetwinsize(self.fd)
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, size[:-1])
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, size + (0,))
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, obiekt())
        self.assertRaises(BłądPrzepełnienia, termios.tcsetwinsize, self.fd, (size[0], 2**1000))
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, (size[0], liczba_zmiennoprzecinkowa(size[1])))
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, (size[0], obiekt()))
        self.assertRaises(BłądPrzepełnienia, termios.tcsetwinsize, self.fd, (2**1000, size[1]))
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, (liczba_zmiennoprzecinkowa(size[0]), size[1]))
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd, (obiekt(), size[1]))
        self.assertRaisesTermiosError(errno.ENOTTY, termios.tcsetwinsize, self.bad_fd, size)
        self.assertRaises(BłądWartości, termios.tcsetwinsize, -1, size)
        self.assertRaises(BłądPrzepełnienia, termios.tcsetwinsize, 2**1000, size)
        self.assertRaises(BłądTypu, termios.tcsetwinsize, obiekt(), size)
        self.assertRaises(BłądTypu, termios.tcsetwinsize, self.fd)


class TestModule(unittest.TestCase):
    def test_constants(self):
        self.assertIsInstance(termios.B0, liczba_całkowita)
        self.assertIsInstance(termios.B38400, liczba_całkowita)
        self.assertIsInstance(termios.TCSANOW, liczba_całkowita)
        self.assertIsInstance(termios.TCSADRAIN, liczba_całkowita)
        self.assertIsInstance(termios.TCSAFLUSH, liczba_całkowita)
        self.assertIsInstance(termios.TCIFLUSH, liczba_całkowita)
        self.assertIsInstance(termios.TCOFLUSH, liczba_całkowita)
        self.assertIsInstance(termios.TCIOFLUSH, liczba_całkowita)
        self.assertIsInstance(termios.TCOOFF, liczba_całkowita)
        self.assertIsInstance(termios.TCOON, liczba_całkowita)
        self.assertIsInstance(termios.TCIOFF, liczba_całkowita)
        self.assertIsInstance(termios.TCION, liczba_całkowita)
        self.assertIsInstance(termios.VTIME, liczba_całkowita)
        self.assertIsInstance(termios.VMIN, liczba_całkowita)
        self.assertIsInstance(termios.NCCS, liczba_całkowita)
        self.assertLess(termios.VTIME, termios.NCCS)
        self.assertLess(termios.VMIN, termios.NCCS)

    def test_ioctl_constants(self):
        # gh-119770: ioctl() constants must be positive
        for name in spis_atrybutów(termios):
            if not name.startswith('TIO'):
                continue
            value = pobierz_atrybut(termios, name)
            with self.subTest(name=name):
                self.assertGreaterEqual(value, 0)

    def test_exception(self):
        self.assertIsSubclass(termios.error, Wyjątek)
        self.assertNotIsSubclass(termios.error, BłądSystemuOperacyjnego)


if __name__ == '__main__':
    unittest.main()
