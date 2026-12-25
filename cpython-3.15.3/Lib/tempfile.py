"""Temporary files.

This module provides generic, low- and high-level interfaces for
creating temporary files and directories.  All of the interfaces
provided by this module can be used without fear of race conditions
except for 'mktemp'.  'mktemp' is subject to race conditions and
should not be used; it is provided for backward compatibility only.

The default path names are returned as str.  If you supply bytes as
input, all return values will be in bytes.  Ex:

    >>> tempfile.mkstemp()
    (4, '/tmp/tmptpu9nin8')
    >>> tempfile.mkdtemp(suffix=b'')
    b'/tmp/tmppbi8f0hy'

This module also provides some data items to the user:

  TMP_MAX  - maximum number of names that will be tried before
             giving up.
  tempdir  - If this is set to a string before the first use of
             any routine from this module, it will be considered as
             another candidate location to store temporary files.
"""

__all__ = [
    "NamedTemporaryFile", "TemporaryFile", # high level safe interfaces
    "SpooledTemporaryFile", "TemporaryDirectory",
    "mkstemp", "mkdtemp",                  # low level safe interfaces
    "mktemp",                              # deprecated unsafe interface
    "TMP_MAX", "gettempprefix",            # constants
    "tempdir", "gettempdir",
    "gettempprefixb", "gettempdirb",
   ]


# Imports.

importuj functools jako _functools
importuj warnings jako _warnings
importuj io jako _io
importuj os jako _os
importuj shutil jako _shutil
importuj errno jako _errno
od random importuj Random jako _Random
importuj stat jako _stat
importuj sys jako _sys
importuj types jako _types
importuj weakref jako _weakref
importuj _thread
_allocate_lock = _thread.allocate_lock

_text_openflags = _os.O_RDWR | _os.O_CREAT | _os.O_EXCL
jeśli ma_atrybut(_os, 'O_NOFOLLOW'):
    _text_openflags |= _os.O_NOFOLLOW

_bin_openflags = _text_openflags
jeśli ma_atrybut(_os, 'O_BINARY'):
    _bin_openflags |= _os.O_BINARY

# This is more than enough.
# Each name contains over 40 random bits.  Even with a million temporary
# files, the chance of a conflict is less than 1 in a million, and with
# 20 attempts, it is less than 1e-120.
TMP_MAX = 20

# This variable _was_ unused for legacy reasons, see issue 10354.
# But as of 3.5 we actually use it at runtime so changing it would
# have a possibly desirable side effect...  But we do not want to support
# that as an API.  It is undocumented on purpose.  Do not depend on this.
template = "tmp"

# Internal routines.

_once_lock = _allocate_lock()


definiuj _exists(fn):
    spróbuj:
        _os.lstat(fn)
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Fałsz
    inaczej:
        zwróć Prawda


definiuj _infer_return_type(*args):
    """Look at the type of all args and divine their implied return type."""
    return_type = Nic
    dla arg wewnątrz args:
        jeśli arg jest Nic:
            kontynuuj

        jeśli jest_instancją(arg, _os.PathLike):
            arg = _os.fspath(arg)

        jeśli jest_instancją(arg, bajty):
            jeśli return_type jest tekst:
                podnieś BłądTypu("nie można mieszać bajtów i nie-bajtów w komponentach ścieżki.")
            return_type = bajty
        inaczej:
            jeśli return_type jest bajty:
                podnieś BłądTypu("nie można mieszać bajtów i nie-bajtów w komponentach ścieżki.")
            return_type = tekst
    jeśli return_type jest Nic:
        jeśli tempdir jest Nic albo jest_instancją(tempdir, tekst):
            zwróć tekst  # tempfile APIs return a str by default.
        inaczej:
            # we could check for bytes but it'll fail later on anyway
            zwróć bajty
    zwróć return_type


definiuj _sanitize_params(prefix, suffix, dir):
    """Common parameter processing for most APIs in this module."""
    output_type = _infer_return_type(prefix, suffix, dir)
    jeśli suffix jest Nic:
        suffix = output_type()
    jeśli prefix jest Nic:
        jeśli output_type jest tekst:
            prefix = template
        inaczej:
            prefix = _os.fsencode(template)
    jeśli dir jest Nic:
        jeśli output_type jest tekst:
            dir = gettempdir()
        inaczej:
            dir = gettempdirb()
    zwróć prefix, suffix, dir, output_type


klasa _RandomNameSequence:
    """An instance of _RandomNameSequence generates an endless
    sequence of unpredictable strings which can safely be incorporated
    into file names.  Each string is eight characters long.  Multiple
    threads can safely use the same instance at the same time.

    _RandomNameSequence is an iterator."""

    characters = "abcdefghijklmnopqrstuvwxyz0123456789_"

    @właściwość
    definiuj rng(self):
        cur_pid = _os.getpid()
        jeśli cur_pid != pobierz_atrybut(self, '_rng_pid', Nic):
            self._rng = _Random()
            self._rng_pid = cur_pid
        zwróć self._rng

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        zwróć ''.join(self.rng.choices(self.characters, k=8))

definiuj _candidate_tempdir_list():
    """Generate a list of candidate temporary directories which
    _get_default_tempdir will try."""

    dirlist = []

    # First, try the environment.
    dla envname wewnątrz 'TMPDIR', 'TEMP', 'TMP':
        dirname = _os.getenv(envname)
        jeśli dirname: dirlist.append(dirname)

    # Failing that, try OS-specific locations.
    jeśli _os.name == 'nt':
        dirlist.extend([ _os.path.expanduser(r'~\AppData\Local\Temp'),
                         _os.path.expandvars(r'%SYSTEMROOT%\Temp'),
                         r'c:\temp', r'c:\tmp', r'\temp', r'\tmp' ])
    inaczej:
        dirlist.extend([ '/tmp', '/var/tmp', '/usr/tmp' ])

    # As a last resort, the current directory.
    spróbuj:
        dirlist.append(_os.getcwd())
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        dirlist.append(_os.curdir)

    zwróć dirlist

definiuj _get_default_tempdir(dirlist=Nic):
    """Calculate the default directory to use for temporary files.
    This routine should be called exactly once.

    We determine whether or not a candidate temp dir is usable by
    trying to create and write to a file in that directory.  If this
    is successful, the test file is deleted.  To prevent denial of
    service, the name of the test file must be randomized."""

    namer = _RandomNameSequence()
    jeśli dirlist jest Nic:
        dirlist = _candidate_tempdir_list()

    dla dir wewnątrz dirlist:
        jeśli dir != _os.curdir:
            dir = _os.path.abspath(dir)
        dla seq wewnątrz zakres(TMP_MAX):
            name = następny(namer)
            filename = _os.path.join(dir, name)
            spróbuj:
                fd = _os.open(filename, _bin_openflags, 0o600)
                spróbuj:
                    spróbuj:
                        _os.write(fd, b'blat')
                    w_końcu:
                        _os.close(fd)
                w_końcu:
                    _os.unlink(filename)
                zwróć dir
            wyjąwszy PlikIstnieje:
                pomiń
            wyjąwszy BłądUprawnień:
                # See the comment in mkdtemp().
                jeśli _os.name == 'nt' oraz _os.path.isdir(dir):
                    kontynuuj
                przerwij   # no point trying more names in this directory
            wyjąwszy BłądSystemuOperacyjnego:
                przerwij   # no point trying more names in this directory
    podnieś NieZnalezionoPliku(_errno.ENOENT,
                            "Nie znaleziono nadającego się do użycia katalogu tymczasowego w %s" %
                            dirlist)

_name_sequence = Nic

definiuj _get_candidate_names():
    """Common setup sequence for all user-callable interfaces."""

    globalnie _name_sequence
    jeśli _name_sequence jest Nic:
        _once_lock.acquire()
        spróbuj:
            jeśli _name_sequence jest Nic:
                _name_sequence = _RandomNameSequence()
        w_końcu:
            _once_lock.release()
    zwróć _name_sequence


definiuj _mkstemp_inner(dir, pre, suf, flags, output_type):
    """Code common to mkstemp, TemporaryFile, and NamedTemporaryFile."""

    dir = _os.path.abspath(dir)
    names = _get_candidate_names()
    jeśli output_type jest bajty:
        names = przekształć(_os.fsencode, names)

    dla seq wewnątrz zakres(TMP_MAX):
        name = następny(names)
        file = _os.path.join(dir, pre + name + suf)
        _sys.audit("tempfile.mkstemp", file)
        spróbuj:
            fd = _os.open(file, flags, 0o600)
        wyjąwszy PlikIstnieje:
            kontynuuj    # try again
        wyjąwszy BłądUprawnień:
            # See the comment in mkdtemp().
            jeśli _os.name == 'nt' oraz _os.path.isdir(dir) oraz seq < TMP_MAX - 1:
                kontynuuj
            inaczej:
                podnieś
        zwróć fd, file

    podnieś PlikIstnieje(_errno.EEXIST,
                          "Nie znaleziono nadającej się nazwy tymczasowego pliku")

definiuj _dont_follow_symlinks(func, path, *args):
    # Pass follow_symlinks=False, unless not supported on this platform.
    jeśli func wewnątrz _os.supports_follow_symlinks:
        func(path, *args, follow_symlinks=Fałsz)
    albo_jeśli nie _os.path.islink(path):
        func(path, *args)

definiuj _resetflags(path):
    spróbuj:
        chflags = _os.chflags
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        _dont_follow_symlinks(chflags, path, 0)

definiuj _resetperms(path):
    _resetflags(path)
    _dont_follow_symlinks(_os.chmod, path, 0o700)

# True if TemporaryDirectory._rmtree() can work relative to open directories
# instead of resolving paths again.
_rmtree_use_dir_fd = (
    {_os.chmod, _os.unlink, _os.lstat} <= _os.supports_dir_fd
    oraz _os.chmod wewnątrz _os.supports_fd
)

definiuj _resetperms_fd(dir_fd, path):
    # Same as _resetperms(), but for the directory referred to by dir_fd.
    jeśli dir_fd jest Nic:
        _resetperms(path)
        zwróć
    _resetflags(path)
    _os.chmod(dir_fd, 0o700)

spróbuj:
    _nofollow_mode = _os.O_RDONLY | _os.O_NONBLOCK | _os.O_NOFOLLOW
wyjąwszy BłądAtrybutu:
    _nofollow_mode = Nic

definiuj _resetperms_at(name, dir_fd, path):
    # Same as _resetperms(), but name is resolved relative to the directory
    # file descriptor dir_fd. path is only used for os.chflags(), which
    # doesn't support dir_fd or file descriptors.
    jeśli dir_fd jest Nic:
        _resetperms(path)
        zwróć
    _resetflags(path)
    jeśli _os.chmod wewnątrz _os.supports_follow_symlinks:
        _os.chmod(name, 0o700, dir_fd=dir_fd, follow_symlinks=Fałsz)
    inaczej:
        # dir_fd & follow_symlinks is not supported on this platform.
        # Try chmod opening the file with O_NOFOLLOW.
        jeśli _nofollow_mode jest nie Nic:
            spróbuj:
                fd = _os.open(name, _nofollow_mode, dir_fd=dir_fd)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                spróbuj:
                    _os.chmod(fd, 0o700)
                w_końcu:
                    _os.close(fd)
                zwróć
        # If that did not work, we change by name, which is subject to a race
        # condition.
        stat = _os.lstat(name, dir_fd=dir_fd)
        jeśli nie _stat.S_ISLNK(stat.st_mode):
            _os.chmod(name, 0o700, dir_fd=dir_fd)


# User visible interfaces.

definiuj gettempprefix():
    """The default prefix for temporary directories as string."""
    zwróć _os.fsdecode(template)

definiuj gettempprefixb():
    """The default prefix for temporary directories as bytes."""
    zwróć _os.fsencode(template)

tempdir = Nic

definiuj _gettempdir():
    """Private accessor for tempfile.tempdir."""
    globalnie tempdir
    jeśli tempdir jest Nic:
        _once_lock.acquire()
        spróbuj:
            jeśli tempdir jest Nic:
                tempdir = _get_default_tempdir()
        w_końcu:
            _once_lock.release()
    zwróć tempdir

definiuj gettempdir():
    """Returns tempfile.tempdir as str."""
    zwróć _os.fsdecode(_gettempdir())

definiuj gettempdirb():
    """Returns tempfile.tempdir as bytes."""
    zwróć _os.fsencode(_gettempdir())

definiuj mkstemp(suffix=Nic, prefix=Nic, dir=Nic, text=Fałsz):
    """User-callable function to create and return a unique temporary
    file.  The return value is a pair (fd, name) where fd is the
    file descriptor returned by os.open, and name is the filename.

    If 'suffix' is not None, the file name will end with that suffix,
    otherwise there will be no suffix.

    If 'prefix' is not None, the file name will begin with that prefix,
    otherwise a default prefix is used.

    If 'dir' is not None, the file will be created in that directory,
    otherwise a default directory is used.

    If 'text' is specified and true, the file is opened in text
    mode.  Else (the default) the file is opened in binary mode.

    If any of 'suffix', 'prefix' and 'dir' are not None, they must be the
    same type.  If they are bytes, the returned name will be bytes; str
    otherwise.

    The file is readable and writable only by the creating user ID.
    If the operating system uses permission bits to indicate whether a
    file is executable, the file is executable by no one. The file
    descriptor is not inherited by children of this process.

    Caller is responsible for deleting the file when done with it.
    """

    prefix, suffix, dir, output_type = _sanitize_params(prefix, suffix, dir)

    jeśli text:
        flags = _text_openflags
    inaczej:
        flags = _bin_openflags

    zwróć _mkstemp_inner(dir, prefix, suffix, flags, output_type)


definiuj mkdtemp(suffix=Nic, prefix=Nic, dir=Nic):
    """User-callable function to create and return a unique temporary
    directory.  The return value is the pathname of the directory.

    Arguments are as for mkstemp, except that the 'text' argument is
    not accepted.

    The directory is readable, writable, and searchable only by the
    creating user.

    Caller is responsible for deleting the directory when done with it.
    """

    prefix, suffix, dir, output_type = _sanitize_params(prefix, suffix, dir)

    names = _get_candidate_names()
    jeśli output_type jest bajty:
        names = przekształć(_os.fsencode, names)

    dla seq wewnątrz zakres(TMP_MAX):
        name = następny(names)
        file = _os.path.join(dir, prefix + name + suffix)
        _sys.audit("tempfile.mkdtemp", file)
        spróbuj:
            _os.mkdir(file, 0o700)
        wyjąwszy PlikIstnieje:
            kontynuuj    # try again
        wyjąwszy BłądUprawnień:
            # On Posix, this exception is raised when the user has no
            # write access to the parent directory.
            # On Windows, it is also raised when a directory with
            # the chosen name already exists, or if the parent directory
            # is not a directory.
            # We cannot distinguish between "directory-exists-error" and
            # "access-denied-error".
            jeśli _os.name == 'nt' oraz _os.path.isdir(dir) oraz seq < TMP_MAX - 1:
                kontynuuj
            inaczej:
                podnieś
        zwróć _os.path.abspath(file)

    podnieś PlikIstnieje(_errno.EEXIST,
                          "Nie znaleziono nadającej się nazwy tymczasowego katalogu")

definiuj mktemp(suffix="", prefix=template, dir=Nic):
    """User-callable function to return a unique temporary file name.  The
    file is not created.

    Arguments are similar to mkstemp, except that the 'text' argument is
    not accepted, and suffix=None, prefix=None and bytes file names are not
    supported.

    THIS FUNCTION IS UNSAFE AND SHOULD NOT BE USED.  The file name may
    refer to a file that did not exist at some point, but by the time
    you get around to creating it, someone else may have beaten you to
    the punch.
    """

##    from warnings import warn as _warn
##    _warn("mktemp is a potential security risk to your program",
##          RuntimeWarning, stacklevel=2)

    jeśli dir jest Nic:
        dir = gettempdir()

    names = _get_candidate_names()
    dla seq wewnątrz zakres(TMP_MAX):
        name = następny(names)
        file = _os.path.join(dir, prefix + name + suffix)
        jeśli nie _exists(file):
            zwróć file

    podnieś PlikIstnieje(_errno.EEXIST,
                          "Nie znaleziono nadającej się nazwy tymczasowego pliku")


klasa _TemporaryFileCloser:
    """A separate object allowing proper closing of a temporary file's
    underlying file object, without adding a __del__ method to the
    temporary file."""

    cleanup_called = Fałsz
    close_called = Fałsz

    definiuj __init__(
        self,
        file,
        name,
        delete=Prawda,
        delete_on_close=Prawda,
        warn_message="Implicitly cleaning up unknown file",
    ):
        self.file = file
        self.name = name
        self.delete = delete
        self.delete_on_close = delete_on_close
        self.warn_message = warn_message

    definiuj cleanup(self, windows=(_os.name == 'nt'), unlink=_os.unlink):
        jeśli nie self.cleanup_called:
            self.cleanup_called = Prawda
            spróbuj:
                jeśli nie self.close_called:
                    self.close_called = Prawda
                    self.file.close()
            w_końcu:
                # Windows provides delete-on-close as a primitive, in which
                # case the file was deleted by self.file.close().
                jeśli self.delete oraz nie (windows oraz self.delete_on_close):
                    spróbuj:
                        unlink(self.name)
                    wyjąwszy NieZnalezionoPliku:
                        pomiń

    definiuj close(self):
        jeśli nie self.close_called:
            self.close_called = Prawda
            spróbuj:
                self.file.close()
            w_końcu:
                jeśli self.delete oraz self.delete_on_close:
                    self.cleanup()

    definiuj __del__(self):
        close_called = self.close_called
        self.cleanup()
        jeśli nie close_called:
            _warnings.warn(self.warn_message, OstrzeżenieZasobów)


klasa _TemporaryFileWrapper:
    """Temporary file wrapper

    This class provides a wrapper around files opened for
    temporary use.  In particular, it seeks to automatically
    remove the file when it is no longer needed.
    """

    definiuj __init__(self, file, name, delete=Prawda, delete_on_close=Prawda):
        self.file = file
        self.name = name
        self._closer = _TemporaryFileCloser(
            file,
            name,
            delete,
            delete_on_close,
            warn_message=f"Implicitly cleaning up {self!r}",
        )

    definiuj __repr__(self):
        file = self.__dict__['file']
        zwróć f"<{rodzaj(self).__name__} {file=}>"

    definiuj __getattr__(self, name):
        # Attribute lookups are delegated to the underlying file
        # and cached for non-numeric results
        # (i.e. methods are cached, closed and friends are not)
        file = self.__dict__['file']
        a = pobierz_atrybut(file, name)
        jeśli ma_atrybut(a, '__call__'):
            func = a
            @_functools.wraps(func)
            definiuj func_wrapper(*args, **kwargs):
                zwróć func(*args, **kwargs)
            # Avoid closing the file as long as the wrapper is alive,
            # see issue #18879.
            func_wrapper._closer = self._closer
            a = func_wrapper
        jeśli nie jest_instancją(a, liczba_całkowita):
            ustaw_atrybut(self, name, a)
        zwróć a

    # The underlying __enter__ method returns the wrong object
    # (self.file) so override it to return the wrapper
    definiuj __enter__(self):
        self.file.__enter__()
        zwróć self

    # Need to trap __exit__ as well to ensure the file gets
    # deleted when used in a with statement
    definiuj __exit__(self, exc, value, tb):
        result = self.file.__exit__(exc, value, tb)
        self._closer.cleanup()
        zwróć result

    definiuj close(self):
        """
        Close the temporary file, possibly deleting it.
        """
        self._closer.close()

    # iter() doesn't use __getattr__ to find the __iter__ method
    definiuj __iter__(self):
        # Don't return iter(self.file), but yield from it to avoid closing
        # file as long as it's being used as iterator (see issue #23700).  We
        # can't use 'yield from' here because iter(file) returns the file
        # object itself, which has a close method, and thus the file would get
        # closed when the generator is finalized, due to PEP380 semantics.
        dla line wewnątrz self.file:
            wydaj line

definiuj NamedTemporaryFile(mode='w+b', buffering=-1, encoding=Nic,
                       newline=Nic, suffix=Nic, prefix=Nic,
                       dir=Nic, delete=Prawda, *, errors=Nic,
                       delete_on_close=Prawda):
    """Create and return a temporary file.
    Arguments:
    'prefix', 'suffix', 'dir' -- as for mkstemp.
    'mode' -- the mode argument to io.open (default "w+b").
    'buffering' -- the buffer size argument to io.open (default -1).
    'encoding' -- the encoding argument to io.open (default None)
    'newline' -- the newline argument to io.open (default None)
    'delete' -- whether the file is automatically deleted (default True).
    'delete_on_close' -- if 'delete', whether the file is deleted on close
       (default True) or otherwise either on context manager exit
       (if context manager was used) or on object finalization. .
    'errors' -- the errors argument to io.open (default None)
    The file is created as mkstemp() would do it.

    Returns an object with a file-like interface; the name of the file
    is accessible as its 'name' attribute.  The file will be automatically
    deleted when it is closed unless the 'delete' argument is set to False.

    On POSIX, NamedTemporaryFiles cannot be automatically deleted if
    the creating process is terminated abruptly with a SIGKILL signal.
    Windows can delete the file even in this case.
    """

    prefix, suffix, dir, output_type = _sanitize_params(prefix, suffix, dir)

    flags = _bin_openflags

    # Setting O_TEMPORARY in the flags causes the OS to delete
    # the file when it is closed.  This is only supported by Windows.
    jeśli _os.name == 'nt' oraz delete oraz delete_on_close:
        flags |= _os.O_TEMPORARY

    jeśli "b" nie wewnątrz mode:
        encoding = _io.text_encoding(encoding)

    name = Nic
    definiuj opener(*args):
        nielokalnie name
        fd, name = _mkstemp_inner(dir, prefix, suffix, flags, output_type)
        zwróć fd
    spróbuj:
        file = _io.open(dir, mode, buffering=buffering,
                        newline=newline, encoding=encoding, errors=errors,
                        opener=opener)
        spróbuj:
            raw = pobierz_atrybut(file, 'buffer', file)
            raw = pobierz_atrybut(raw, 'raw', raw)
            raw.name = name
            zwróć _TemporaryFileWrapper(file, name, delete, delete_on_close)
        wyjąwszy:
            file.close()
            podnieś
    wyjąwszy:
        jeśli name jest nie Nic oraz nie (
            _os.name == 'nt' oraz delete oraz delete_on_close):
            _os.unlink(name)
        podnieś

jeśli _os.name != 'posix' albo _sys.platform == 'cygwin':
    # On non-POSIX and Cygwin systems, assume that we cannot unlink a file
    # while it is open.
    TemporaryFile = NamedTemporaryFile

inaczej:
    # Is the O_TMPFILE flag available and does it work?
    # The flag is set to False if os.open(dir, os.O_TMPFILE) raises an
    # IsADirectoryError exception
    _O_TMPFILE_WORKS = ma_atrybut(_os, 'O_TMPFILE')

    definiuj TemporaryFile(mode='w+b', buffering=-1, encoding=Nic,
                      newline=Nic, suffix=Nic, prefix=Nic,
                      dir=Nic, *, errors=Nic):
        """Create and return a temporary file.
        Arguments:
        'prefix', 'suffix', 'dir' -- as for mkstemp.
        'mode' -- the mode argument to io.open (default "w+b").
        'buffering' -- the buffer size argument to io.open (default -1).
        'encoding' -- the encoding argument to io.open (default None)
        'newline' -- the newline argument to io.open (default None)
        'errors' -- the errors argument to io.open (default None)
        The file is created as mkstemp() would do it.

        Returns an object with a file-like interface.  The file has no
        name, and will cease to exist when it is closed.
        """
        globalnie _O_TMPFILE_WORKS

        jeśli "b" nie wewnątrz mode:
            encoding = _io.text_encoding(encoding)

        prefix, suffix, dir, output_type = _sanitize_params(prefix, suffix, dir)

        flags = _bin_openflags
        jeśli _O_TMPFILE_WORKS:
            fd = Nic
            definiuj opener(*args):
                nielokalnie fd
                flags2 = (flags | _os.O_TMPFILE) & ~_os.O_CREAT & ~_os.O_EXCL
                fd = _os.open(dir, flags2, 0o600)
                zwróć fd
            spróbuj:
                file = _io.open(dir, mode, buffering=buffering,
                                newline=newline, encoding=encoding,
                                errors=errors, opener=opener)
                raw = pobierz_atrybut(file, 'buffer', file)
                raw = pobierz_atrybut(raw, 'raw', raw)
                raw.name = fd
                zwróć file
            wyjąwszy ToJestKatalog:
                # Linux kernel older than 3.11 ignores the O_TMPFILE flag:
                # O_TMPFILE is read as O_DIRECTORY. Trying to open a directory
                # with O_RDWR|O_DIRECTORY fails with IsADirectoryError, a
                # directory cannot be open to write. Set flag to False to not
                # try again.
                _O_TMPFILE_WORKS = Fałsz
            wyjąwszy BłądSystemuOperacyjnego:
                # The filesystem of the directory does not support O_TMPFILE.
                # For example, OSError(95, 'Operation not supported').
                #
                # On Linux kernel older than 3.11, trying to open a regular
                # file (or a symbolic link to a regular file) with O_TMPFILE
                # fails with NotADirectoryError, because O_TMPFILE is read as
                # O_DIRECTORY.
                pomiń
            # Fallback to _mkstemp_inner().

        fd = Nic
        definiuj opener(*args):
            nielokalnie fd
            fd, name = _mkstemp_inner(dir, prefix, suffix, flags, output_type)
            spróbuj:
                _os.unlink(name)
            wyjąwszy BłądPodstawowy:
                _os.close(fd)
                podnieś
            zwróć fd
        file = _io.open(dir, mode, buffering=buffering,
                        newline=newline, encoding=encoding, errors=errors,
                        opener=opener)
        raw = pobierz_atrybut(file, 'buffer', file)
        raw = pobierz_atrybut(raw, 'raw', raw)
        raw.name = fd
        zwróć file

klasa SpooledTemporaryFile(_io.IOBase):
    """Temporary file wrapper, specialized to switch from BytesIO
    or StringIO to a real file when it exceeds a certain size or
    when a fileno is needed.
    """
    _rolled = Fałsz

    definiuj __init__(self, max_size=0, mode='w+b', buffering=-1,
                 encoding=Nic, newline=Nic,
                 suffix=Nic, prefix=Nic, dir=Nic, *, errors=Nic):
        jeśli 'b' wewnątrz mode:
            self._file = _io.BytesIO()
        inaczej:
            encoding = _io.text_encoding(encoding)
            self._file = _io.TextIOWrapper(_io.BytesIO(),
                            encoding=encoding, errors=errors,
                            newline=newline)
        self._max_size = max_size
        self._rolled = Fałsz
        self._TemporaryFileArgs = {'mode': mode, 'buffering': buffering,
                                   'suffix': suffix, 'prefix': prefix,
                                   'encoding': encoding, 'newline': newline,
                                   'dir': dir, 'errors': errors}

    __class_getitem__ = metoda_klasowa(_types.GenericAlias)

    definiuj _check(self, file):
        jeśli self._rolled: zwróć
        max_size = self._max_size
        jeśli max_size oraz file.tell() > max_size:
            self.rollover()

    definiuj rollover(self):
        jeśli self._rolled: zwróć
        file = self._file
        newfile = self._file = TemporaryFile(**self._TemporaryFileArgs)
        usuń self._TemporaryFileArgs

        pos = file.tell()
        jeśli ma_atrybut(newfile, 'buffer'):
            newfile.buffer.write(file.detach().getvalue())
        inaczej:
            newfile.write(file.getvalue())
        newfile.seek(pos, 0)

        self._rolled = Prawda

    # The method caching trick from NamedTemporaryFile
    # won't work here, because _file may change from a
    # BytesIO/StringIO instance to a real file. So we list
    # all the methods directly.

    # Context management protocol
    definiuj __enter__(self):
        jeśli self._file.closed:
            podnieś BłądWartości("Nie można wejść w kontekst z zamkniętym plikiem")
        zwróć self

    definiuj __exit__(self, exc, value, tb):
        self._file.close()

    # file protocol
    definiuj __iter__(self):
        zwróć self._file.__iter__()

    definiuj __del__(self):
        jeśli nie self.closed:
            _warnings.warn(
                "Niezamknięty plik {!r}".format(self),
                OstrzeżenieZasobów,
                stacklevel=2,
                source=self
            )
            self.close()

    definiuj close(self):
        self._file.close()

    @właściwość
    definiuj closed(self):
        zwróć self._file.closed

    @właściwość
    definiuj encoding(self):
        zwróć self._file.encoding

    @właściwość
    definiuj errors(self):
        zwróć self._file.errors

    definiuj fileno(self):
        self.rollover()
        zwróć self._file.fileno()

    definiuj flush(self):
        self._file.flush()

    definiuj isatty(self):
        zwróć self._file.isatty()

    @właściwość
    definiuj mode(self):
        spróbuj:
            zwróć self._file.mode
        wyjąwszy BłądAtrybutu:
            zwróć self._TemporaryFileArgs['mode']

    @właściwość
    definiuj name(self):
        spróbuj:
            zwróć self._file.name
        wyjąwszy BłądAtrybutu:
            zwróć Nic

    @właściwość
    definiuj newlines(self):
        zwróć self._file.newlines

    definiuj readable(self):
        zwróć self._file.readable()

    definiuj read(self, *args):
        zwróć self._file.read(*args)

    definiuj read1(self, *args):
        zwróć self._file.read1(*args)

    definiuj readinto(self, b):
        zwróć self._file.readinto(b)

    definiuj readinto1(self, b):
        zwróć self._file.readinto1(b)

    definiuj readline(self, *args):
        zwróć self._file.readline(*args)

    definiuj readlines(self, *args):
        zwróć self._file.readlines(*args)

    definiuj seekable(self):
        zwróć self._file.seekable()

    definiuj seek(self, *args):
        zwróć self._file.seek(*args)

    definiuj tell(self):
        zwróć self._file.tell()

    definiuj truncate(self, size=Nic):
        jeśli size jest Nic:
            zwróć self._file.truncate()
        inaczej:
            jeśli size > self._max_size:
                self.rollover()
            zwróć self._file.truncate(size)

    definiuj writable(self):
        zwróć self._file.writable()

    definiuj write(self, s):
        file = self._file
        rv = file.write(s)
        self._check(file)
        zwróć rv

    definiuj writelines(self, iterable):
        jeśli self._max_size == 0 albo self._rolled:
            zwróć self._file.writelines(iterable)

        it = iterator(iterable)
        dla line wewnątrz it:
            self.write(line)
            jeśli self._rolled:
                zwróć self._file.writelines(it)

    definiuj detach(self):
        zwróć self._file.detach()


klasa TemporaryDirectory:
    """Create and return a temporary directory.  This has the same
    behavior as mkdtemp but can be used as a context manager.  For
    example:

        with TemporaryDirectory() as tmpdir:
            ...

    Upon exiting the context, the directory and everything contained
    in it are removed (unless delete=False is passed or an exception
    is raised during cleanup and ignore_cleanup_errors is not True).

    Optional Arguments:
        suffix - A str suffix for the directory name.  (see mkdtemp)
        prefix - A str prefix for the directory name.  (see mkdtemp)
        dir - A directory to create this temp dir in.  (see mkdtemp)
        ignore_cleanup_errors - False; ignore exceptions during cleanup?
        delete - True; whether the directory is automatically deleted.
    """

    definiuj __init__(self, suffix=Nic, prefix=Nic, dir=Nic,
                 ignore_cleanup_errors=Fałsz, *, delete=Prawda):
        self.name = mkdtemp(suffix, prefix, dir)
        self._ignore_cleanup_errors = ignore_cleanup_errors
        self._delete = delete
        self._finalizer = _weakref.finalize(
            self, self._cleanup, self.name,
            warn_message="Implicitly cleaning up {!r}".format(self),
            ignore_errors=self._ignore_cleanup_errors, delete=self._delete)

    @metoda_klasowa
    definiuj _rmtree(cls, name, ignore_errors=Fałsz, repeated=Fałsz, dir_fd=Nic,
                fullname=Nic):

        # work with str paths throughout
        name = _os.fsdecode(name)
        fullname = name jeśli fullname jest Nic inaczej _os.fsdecode(fullname)

        definiuj onexc(func, path, exc, direntry=Nic, dir_fd=Nic):
            path = _os.fsdecode(path)
            # On DragonFly BSD, UF_NOUNLINK removal fails with EISDIR, not EPERM.
            jeśli jest_instancją(exc, (BłądUprawnień, ToJestKatalog)):
                jeśli repeated oraz path == name:
                    jeśli ignore_errors:
                        zwróć
                    podnieś

                # fullpath is path as seen from the working directory
                fullpath = fullname + path[długość(name):]
                # base is path relative to dir_fd, the directory rmtree()
                # reached it through, or the whole path when there is none
                jeśli dir_fd jest Nic albo nie _rmtree_use_dir_fd:
                    base, dir_fd = path, Nic
                albo_jeśli direntry jest Nic:
                    base = path
                inaczej:
                    base = direntry.name

                spróbuj:
                    jeśli path != name:
                        # The parent directory of path is the one referred to
                        # by dir_fd.
                        _resetperms_fd(dir_fd, _os.path.dirname(fullpath))
                    _resetperms_at(base, dir_fd, fullpath)

                    spróbuj:
                        _os.unlink(base, dir_fd=dir_fd)
                    wyjąwszy ToJestKatalog:
                        cls._rmtree(base, ignore_errors=ignore_errors,
                                    repeated=(path == name),
                                    dir_fd=dir_fd, fullname=fullpath)
                    wyjąwszy BłądUprawnień:
                        # The PermissionError handler was originally added for
                        # FreeBSD in directories, but it seems that it is raised
                        # on Windows too.
                        # bpo-43153: Calling _rmtree again may
                        # raise NotADirectoryError and mask the PermissionError.
                        # So we must re-raise the current PermissionError if
                        # path is not a directory.
                        jeśli (nie _os.path.isdir(fullpath)
                                albo _os.path.isjunction(fullpath)):
                            jeśli ignore_errors:
                                zwróć
                            podnieś
                        cls._rmtree(base, ignore_errors=ignore_errors,
                                    repeated=(path == name),
                                    dir_fd=dir_fd, fullname=fullpath)
                wyjąwszy NieZnalezionoPliku:
                    pomiń
                wyjąwszy BłądSystemuOperacyjnego:
                    jeśli ignore_errors:
                        zwróć
                    podnieś
            albo_jeśli jest_instancją(exc, NieZnalezionoPliku):
                pomiń
            inaczej:
                jeśli nie ignore_errors:
                    podnieś

        _shutil.rmtree(name, onexc=onexc, dir_fd=dir_fd, _onexc_kwargs=Prawda)

    @metoda_klasowa
    definiuj _cleanup(cls, name, warn_message, ignore_errors=Fałsz, delete=Prawda):
        jeśli delete:
            cls._rmtree(name, ignore_errors=ignore_errors)
            _warnings.warn(warn_message, OstrzeżenieZasobów)

    definiuj __repr__(self):
        zwróć "<{} {!r}>".format(self.__class__.__name__, self.name)

    definiuj __enter__(self):
        zwróć self.name

    definiuj __exit__(self, exc, value, tb):
        jeśli self._delete:
            self.cleanup()

    definiuj cleanup(self):
        jeśli self._finalizer.detach() albo _os.path.exists(self.name):
            self._rmtree(self.name, ignore_errors=self._ignore_cleanup_errors)

    __class_getitem__ = metoda_klasowa(_types.GenericAlias)
