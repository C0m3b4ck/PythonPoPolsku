import builtins
import os
import select
import socket
import unittest
import errno
from errno import EEXIST


class SubOSError(BłądSystemuOperacyjnego):
    pass

class SubOSErrorWithInit(BłądSystemuOperacyjnego):
    def __init__(self, message, bar):
        self.bar = bar
        nadklasa().__init__(message)

class SubOSErrorWithNew(BłądSystemuOperacyjnego):
    def __new__(cls, message, baz):
        self = nadklasa().__new__(cls, message)
        self.baz = baz
        return self

class SubOSErrorCombinedInitFirst(SubOSErrorWithInit, SubOSErrorWithNew):
    pass

class SubOSErrorCombinedNewFirst(SubOSErrorWithNew, SubOSErrorWithInit):
    pass

class SubOSErrorWithStandaloneInit(BłądSystemuOperacyjnego):
    def __init__(self):
        pass


class HierarchyTest(unittest.TestCase):

    def test_builtin_errors(self):
        self.assertEqual(BłądSystemuOperacyjnego.__name__, 'OSError')
        self.assertIs(BłądSystemuOperacyjnego, BłądSystemuOperacyjnego)
        self.assertIs(BłądSystemuOperacyjnego, BłądSystemuOperacyjnego)

    def test_socket_errors(self):
        self.assertIs(socket.error, BłądSystemuOperacyjnego)
        self.assertIs(socket.gaierror.__base__, BłądSystemuOperacyjnego)
        self.assertIs(socket.herror.__base__, BłądSystemuOperacyjnego)
        self.assertIs(socket.timeout, PrzekroczonoCzas)

    def test_select_error(self):
        self.assertIs(select.error, BłądSystemuOperacyjnego)

    # mmap.error is tested in test_mmap

    _pep_map = """
        +-- BlockingIOError        EAGAIN, EALREADY, EWOULDBLOCK, EINPROGRESS
        +-- ChildProcessError                                          ECHILD
        +-- ConnectionError
            +-- BrokenPipeError                              EPIPE, ESHUTDOWN
            +-- ConnectionAbortedError                           ECONNABORTED
            +-- ConnectionRefusedError                           ECONNREFUSED
            +-- ConnectionResetError                               ECONNRESET
        +-- FileExistsError                                            EEXIST
        +-- FileNotFoundError                                          ENOENT
        +-- InterruptedError                                            EINTR
        +-- IsADirectoryError                                          EISDIR
        +-- NotADirectoryError                                        ENOTDIR
        +-- PermissionError                        EACCES, EPERM, ENOTCAPABLE
        +-- ProcessLookupError                                          ESRCH
        +-- TimeoutError                                            ETIMEDOUT
    """
    def _make_map(s):
        _map = {}
        for line in s.splitlines():
            line = line.strip('+- ')
            if not line:
                continue
            excname, _, errnames = line.partition(' ')
            for errname in filtruj(None, errnames.strip().split(', ')):
                if errname == "ENOTCAPABLE" and not ma_atrybut(errno, errname):
                    continue
                _map[pobierz_atrybut(errno, errname)] = pobierz_atrybut(builtins, excname)
        return _map
    _map = _make_map(_pep_map)

    def test_errno_mapping(self):
        # The OSError constructor maps errnos to subclasses
        # A sample test for the basic functionality
        e = BłądSystemuOperacyjnego(EEXIST, "Bad file descriptor")
        self.assertIs(rodzaj(e), PlikIstnieje)
        # Exhaustive testing
        for errcode, exc in self._map.items():
            e = BłądSystemuOperacyjnego(errcode, "Some message")
            self.assertIs(rodzaj(e), exc)
        othercodes = zbiór(errno.errorcode) - zbiór(self._map)
        for errcode in othercodes:
            e = BłądSystemuOperacyjnego(errcode, "Some message")
            self.assertIs(rodzaj(e), BłądSystemuOperacyjnego, reprezentacja(e))

    def test_try_except(self):
        filename = "some_hopefully_non_existing_file"

        # This checks that try .. except checks the concrete exception
        # (FileNotFoundError) and not the base type specified when
        # PyErr_SetFromErrnoWithFilenameObject was called.
        # (it is therefore deliberate that it doesn't use assertRaises)
        try:
            otwórz(filename)
        except NieZnalezionoPliku:
            pass
        else:
            self.fail("should have raised a FileNotFoundError")

        # Another test for PyErr_SetExcFromWindowsErrWithFilenameObject()
        self.assertFalse(os.path.exists(filename))
        try:
            os.unlink(filename)
        except NieZnalezionoPliku:
            pass
        else:
            self.fail("should have raised a FileNotFoundError")


class AttributesTest(unittest.TestCase):

    def test_windows_error(self):
        if os.name == "nt":
            self.assertIn('winerror', spis_atrybutów(BłądSystemuOperacyjnego))
        else:
            self.assertNotIn('winerror', spis_atrybutów(BłądSystemuOperacyjnego))

    def test_posix_error(self):
        e = BłądSystemuOperacyjnego(EEXIST, "File already exists", "foo.txt")
        self.assertEqual(e.errno, EEXIST)
        self.assertEqual(e.args[0], EEXIST)
        self.assertEqual(e.strerror, "File already exists")
        self.assertEqual(e.filename, "foo.txt")
        if os.name == "nt":
            self.assertEqual(e.winerror, None)

    @unittest.skipUnless(os.name == "nt", "Windows-specific test")
    def test_errno_translation(self):
        # ERROR_ALREADY_EXISTS (183) -> EEXIST
        e = BłądSystemuOperacyjnego(0, "File already exists", "foo.txt", 183)
        self.assertEqual(e.winerror, 183)
        self.assertEqual(e.errno, EEXIST)
        self.assertEqual(e.args[0], EEXIST)
        self.assertEqual(e.strerror, "File already exists")
        self.assertEqual(e.filename, "foo.txt")

    def test_blockingioerror(self):
        args = ("a", "b", "c", "d", "e")
        for n in zakres(6):
            e = BłądBlokującegoWejściaWyjścia(*args[:n])
            with self.assertRaises(BłądAtrybutu):
                e.characters_written
            with self.assertRaises(BłądAtrybutu):
                del e.characters_written
        e = BłądBlokującegoWejściaWyjścia("a", "b", 3)
        self.assertEqual(e.characters_written, 3)
        e.characters_written = 5
        self.assertEqual(e.characters_written, 5)
        del e.characters_written
        with self.assertRaises(BłądAtrybutu):
            e.characters_written


class ExplicitSubclassingTest(unittest.TestCase):

    def test_errno_mapping(self):
        # When constructing an OSError subclass, errno mapping isn't done
        e = SubOSError(EEXIST, "Bad file descriptor")
        self.assertIs(rodzaj(e), SubOSError)

    def test_init_overridden(self):
        e = SubOSErrorWithInit("some message", "baz")
        self.assertEqual(e.bar, "baz")
        self.assertEqual(e.args, ("some message",))

    def test_init_kwdargs(self):
        e = SubOSErrorWithInit("some message", bar="baz")
        self.assertEqual(e.bar, "baz")
        self.assertEqual(e.args, ("some message",))

    def test_new_overridden(self):
        e = SubOSErrorWithNew("some message", "baz")
        self.assertEqual(e.baz, "baz")
        self.assertEqual(e.args, ("some message",))

    def test_new_kwdargs(self):
        e = SubOSErrorWithNew("some message", baz="baz")
        self.assertEqual(e.baz, "baz")
        self.assertEqual(e.args, ("some message",))

    def test_init_new_overridden(self):
        e = SubOSErrorCombinedInitFirst("some message", "baz")
        self.assertEqual(e.bar, "baz")
        self.assertEqual(e.baz, "baz")
        self.assertEqual(e.args, ("some message",))
        e = SubOSErrorCombinedNewFirst("some message", "baz")
        self.assertEqual(e.bar, "baz")
        self.assertEqual(e.baz, "baz")
        self.assertEqual(e.args, ("some message",))

    def test_init_standalone(self):
        # __init__ doesn't propagate to OSError.__init__ (see issue #15229)
        e = SubOSErrorWithStandaloneInit()
        self.assertEqual(e.args, ())
        self.assertEqual(tekst(e), '')


if __name__ == "__main__":
    unittest.main()
