"""
Python implementation of the io module.
"""

importuj os
importuj abc
importuj codecs
importuj errno
importuj stat
importuj sys
# Import _thread instead of threading to reduce startup cost
od _thread importuj allocate_lock jako Lock
jeśli sys.platform wewnątrz {'win32', 'cygwin'}:
    od msvcrt importuj setmode jako _setmode
inaczej:
    _setmode = Nic

importuj io
od io importuj (__all__, SEEK_SET, SEEK_CUR, SEEK_END, Reader, Writer)  # noqa: F401

valid_seek_flags = {0, 1, 2}  # Hardwired values
jeśli ma_atrybut(os, 'SEEK_HOLE') :
    valid_seek_flags.add(os.SEEK_HOLE)
    valid_seek_flags.add(os.SEEK_DATA)

# open() uses max(min(blocksize, 8 MiB), DEFAULT_BUFFER_SIZE)
# when the device block size is available.
DEFAULT_BUFFER_SIZE = 128 * 1024  # bytes

# NOTE: Base classes defined here are registered with the "official" ABCs
# defined in io.py. We don't use real inheritance though, because we don't want
# to inherit the C implementations.

# Rebind for compatibility
BłądBlokującegoWejściaWyjścia = BłądBlokującegoWejściaWyjścia

# Does open() check its 'errors' argument?
_CHECK_ERRORS = (ma_atrybut(sys, "gettotalrefcount") albo sys.flags.dev_mode)


definiuj text_encoding(encoding, stacklevel=2):
    """
    A helper function to choose the text encoding.

    When encoding is not None, this function returns it.
    Otherwise, this function returns the default text encoding
    (i.e. "locale" or "utf-8" depends on UTF-8 mode).

    This function emits an EncodingWarning if *encoding* is None and
    sys.flags.warn_default_encoding is true.

    This can be used in APIs with an encoding=None parameter
    that pass it to TextIOWrapper or open.
    However, please consider using encoding="utf-8" for new APIs.
    """
    jeśli encoding jest Nic:
        jeśli sys.flags.utf8_mode:
            encoding = "utf-8"
        inaczej:
            encoding = "locale"
        jeśli sys.flags.warn_default_encoding:
            importuj warnings
            warnings.warn("'encoding' argument not specified.",
                          OstrzeżenieKodowania, stacklevel + 1)
    zwróć encoding


# Wrapper for builtins.open
#
# Trick so that open() won't become a bound method when stored
# as a class variable (as dbm.dumb does).
#
# See init_set_builtins_open() in Python/pylifecycle.c.
@metoda_statyczna
definiuj open(file, mode="r", buffering=-1, encoding=Nic, errors=Nic,
         newline=Nic, closefd=Prawda, opener=Nic):

    r"""Open file and return a stream.  Raise OSError upon failure.

    file is either a text or byte string giving the name (and the path
    if the file isn't in the current working directory) of the file to
    be opened or an integer file descriptor of the file to be
    wrapped. (If a file descriptor is given, it is closed when the
    returned I/O object is closed, unless closefd is set to False.)

    mode is an optional string that specifies the mode in which the file
    is opened.  It defaults to 'r' which means open for reading in text
    mode.  Other common values are 'w' for writing (truncating the file if
    it already exists), 'x' for exclusive creation of a new file, and
    'a' for appending (which on some Unix systems, means that all writes
    append to the end of the file regardless of the current seek position).
    In text mode, if encoding is not specified the encoding used is platform
    dependent.  (For reading and writing raw bytes use binary mode and leave
    encoding unspecified.)  The available modes are:

    ========= ==========================================================
    Character Meaning
    --------- ----------------------------------------------------------
    'r'       open for reading (default)
    'w'       open for writing, truncating the file first
    'x'       create a new file and open it for writing
    'a'       open for writing, appending to the end of the file if it
              exists
    'b'       binary mode
    't'       text mode (default)
    '+'       open a disk file for updating (reading and writing)
    ========= ==========================================================

    The default mode is 'rt' (open for reading text). For binary random
    access, the mode 'w+b' opens and truncates the file to 0 bytes, while
    'r+b' opens the file without truncation. The 'x' mode implies 'w' and
    raises an `FileExistsError` if the file already exists.

    Python distinguishes between files opened in binary and text modes,
    even when the underlying operating system doesn't.  Files opened in
    binary mode (appending 'b' to the mode argument) return contents as
    bytes objects without any decoding.  In text mode (the default, or when
    't' is appended to the mode argument), the contents of the file are
    returned as strings, the bytes having been first decoded using a
    platform-dependent encoding or using the specified encoding if given.

    buffering is an optional integer used to set the buffering policy.
    Pass 0 to switch buffering off (only allowed in binary mode), 1 to
    select line buffering (only usable in text mode), and an integer > 1 to
    indicate the size of a fixed-size chunk buffer.  When no buffering
    argument is given, the default buffering policy works as follows:

    * Binary files are buffered in fixed-size chunks; the size of the buffer
      is max(min(blocksize, 8 MiB), DEFAULT_BUFFER_SIZE) when the device
      block size is available.
      On most systems, the buffer will typically be 128 kilobytes long.

    * "Interactive" text files (files for which isatty() returns True)
      use line buffering.  Other text files use the policy described above
      for binary files.

    encoding is the str name of the encoding used to decode or encode the
    file. This should only be used in text mode. The default encoding is
    platform dependent, but any encoding supported by Python can be
    passed.  See the codecs module for the list of supported encodings.

    errors is an optional string that specifies how encoding errors are to
    be handled---this argument should not be used in binary mode. Pass
    'strict' to raise a ValueError exception if there is an encoding error
    (the default of None has the same effect), or pass 'ignore' to ignore
    errors. (Note that ignoring encoding errors can lead to data loss.)
    See the documentation for codecs.register for a list of the permitted
    encoding error strings.

    newline is a string controlling how universal newlines works (it only
    applies to text mode). It can be None, '', '\n', '\r', and '\r\n'.  It
    works as follows:

    * On input, if newline is None, universal newlines mode is
      enabled. Lines in the input can end in '\n', '\r', or '\r\n', and
      these are translated into '\n' before being returned to the
      caller. If it is '', universal newline mode is enabled, but line
      endings are returned to the caller untranslated. If it has any of
      the other legal values, input lines are only terminated by the given
      string, and the line ending is returned to the caller untranslated.

    * On output, if newline is None, any '\n' characters written are
      translated to the system default line separator, os.linesep. If
      newline is '', no translation takes place. If newline is any of the
      other legal values, any '\n' characters written are translated to
      the given string.

    closedfd is a bool. If closefd is False, the underlying file descriptor
    will be kept open when the file is closed. This does not work when
    a file name is given and must be True in that case.

    The newly created file is non-inheritable.

    A custom opener can be used by passing a callable as *opener*. The
    underlying file descriptor for the file object is then obtained by
    calling *opener* with (*file*, *flags*).  *opener* must return an open
    file descriptor (passing os.open as *opener* results in functionality
    similar to passing None).

    open() returns a file object whose type depends on the mode, and
    through which the standard file operations such as reading and writing
    are performed. When open() is used to open a file in a text mode ('w',
    'r', 'wt', 'rt', etc.), it returns a TextIOWrapper. When used to open
    a file in a binary mode, the returned class varies: in read binary
    mode, it returns a BufferedReader; in write binary and append binary
    modes, it returns a BufferedWriter, and in read/write mode, it returns
    a BufferedRandom.

    It is also possible to use a string or bytearray as a file for both
    reading and writing. For strings StringIO can be used like a file
    opened in a text mode, and for bytes a BytesIO can be used like a file
    opened in a binary mode.
    """
    jeśli nie jest_instancją(file, liczba_całkowita):
        file = os.fspath(file)
    jeśli nie jest_instancją(file, (tekst, bajty, liczba_całkowita)):
        podnieś BłądTypu("nieprawidłowy plik: %r" % file)
    jeśli nie jest_instancją(mode, tekst):
        podnieś BłądTypu("nieprawidłowy tryb: %r" % mode)
    jeśli nie jest_instancją(buffering, liczba_całkowita):
        podnieś BłądTypu("nieprawidłowe buforowanie: %r" % buffering)
    jeśli encoding jest nie Nic oraz nie jest_instancją(encoding, tekst):
        podnieś BłądTypu("nieprawidłowe kodowanie: %r" % encoding)
    jeśli errors jest nie Nic oraz nie jest_instancją(errors, tekst):
        podnieś BłądTypu("nieprawidłowa obsługa błędów: %r" % errors)
    modes = zbiór(mode)
    jeśli modes - zbiór("axrwb+t") albo długość(mode) > długość(modes):
        podnieś BłądWartości("nieprawidłowy tryb: %r" % mode)
    creating = "x" wewnątrz modes
    reading = "r" wewnątrz modes
    writing = "w" wewnątrz modes
    appending = "a" wewnątrz modes
    updating = "+" wewnątrz modes
    text = "t" wewnątrz modes
    binary = "b" wewnątrz modes
    jeśli text oraz binary:
        podnieś BłądWartości("nie można mieć jednocześnie trybu tekstowego i binarnego")
    jeśli creating + reading + writing + appending > 1:
        podnieś BłądWartości("nie można mieć jednocześnie trybu odczytu/zapisu/dopisywania")
    jeśli nie (creating albo reading albo writing albo appending):
        podnieś BłądWartości("wymagany jest dokładnie jeden tryb read/write/append")
    jeśli binary oraz encoding jest nie Nic:
        podnieś BłądWartości("tryb binarny nie przyjmuje argumentu encoding")
    jeśli binary oraz errors jest nie Nic:
        podnieś BłądWartości("tryb binarny nie przyjmuje argumentu errors")
    jeśli binary oraz newline jest nie Nic:
        podnieś BłądWartości("tryb binarny nie przyjmuje argumentu newline")
    jeśli binary oraz buffering == 1:
        importuj warnings
        warnings.warn("line buffering (buffering=1) isn't supported in binary "
                      "mode, the default buffer size will be used",
                      OstrzeżenieWykonania, 2)
    raw = FileIO(file,
                 (creating oraz "x" albo "") +
                 (reading oraz "r" albo "") +
                 (writing oraz "w" albo "") +
                 (appending oraz "a" albo "") +
                 (updating oraz "+" albo ""),
                 closefd, opener=opener)
    result = raw
    spróbuj:
        line_buffering = Fałsz
        jeśli buffering == 1 albo buffering < 0 oraz raw._isatty_open_only():
            buffering = -1
            line_buffering = Prawda
        jeśli buffering < 0:
            buffering = maksimum(minimum(raw._blksize, 8192 * 1024), DEFAULT_BUFFER_SIZE)
        jeśli buffering < 0:
            podnieś BłądWartości("nieprawidłowy rozmiar buforowania")
        jeśli buffering == 0:
            jeśli binary:
                zwróć result
            podnieś BłądWartości("nie można mieć niebuforowanego we/wy tekstowego")
        jeśli updating:
            buffer = BufferedRandom(raw, buffering)
        albo_jeśli creating albo writing albo appending:
            buffer = BufferedWriter(raw, buffering)
        albo_jeśli reading:
            buffer = BufferedReader(raw, buffering)
        inaczej:
            podnieś BłądWartości("nieznany tryb: %r" % mode)
        result = buffer
        jeśli binary:
            zwróć result
        encoding = text_encoding(encoding)
        text = TextIOWrapper(buffer, encoding, errors, newline, line_buffering)
        result = text
        text.mode = mode
        zwróć result
    wyjąwszy:
        result.close()
        podnieś

# Define a default pure-Python implementation for open_code()
# that does not allow hooks. Warn on first use. Defined for tests.
definiuj _open_code_with_warning(path):
    """Opens the provided file with mode ``'rb'``. This function
    should be used when the intent is to treat the contents as
    executable code.

    ``path`` should be an absolute path.

    When supported by the runtime, this function can be hooked
    in order to allow embedders more control over code files.
    This functionality is not supported on the current runtime.
    """
    importuj warnings
    warnings.warn("_pyio.open_code() may not be using hooks",
                  OstrzeżenieWykonania, 2)
    zwróć open(path, "rb")

spróbuj:
    open_code = io.open_code
wyjąwszy BłądAtrybutu:
    open_code = _open_code_with_warning


# In normal operation, both `UnsupportedOperation`s should be bound to the
# same object.
spróbuj:
    UnsupportedOperation = io.UnsupportedOperation
wyjąwszy BłądAtrybutu:
    klasa UnsupportedOperation(BłądSystemuOperacyjnego, BłądWartości):
        pomiń


klasa IOBase(metaclass=abc.ABCMeta):

    """The abstract base class for all I/O classes.

    This class provides dummy implementations for many methods that
    derived classes can override selectively; the default implementations
    represent a file that cannot be read, written or seeked.

    Even though IOBase does not declare read or write because
    their signatures will vary, implementations and clients should
    consider those methods part of the interface. Also, implementations
    may raise UnsupportedOperation when operations they do not support are
    called.

    The basic type used for binary data read from or written to a file is
    bytes. Other bytes-like objects are accepted as method arguments too.
    Text I/O classes work with str data.

    Note that calling any method (even inquiries) on a closed stream is
    undefined. Implementations may raise OSError in this case.

    IOBase (and its subclasses) support the iterator protocol, meaning
    that an IOBase object can be iterated over yielding the lines in a
    stream.

    IOBase also supports the :keyword:`with` statement. In this example,
    fp is closed after the suite of the with statement is complete:

    with open('spam.txt', 'r') as fp:
        fp.write('Spam and eggs!')
    """

    ### Internal ###

    definiuj _unsupported(self, name):
        """Internal: raise an OSError exception for unsupported operations."""
        podnieś UnsupportedOperation("%s.%s() nie jest obsługiwane" %
                                   (self.__class__.__name__, name))

    ### Positioning ###

    definiuj seek(self, pos, whence=0):
        """Change stream position.

        Change the stream position to byte offset pos. Argument pos is
        interpreted relative to the position indicated by whence.  Values
        for whence are ints:

        * 0 -- start of stream (the default); offset should be zero or
          positive
        * 1 -- current stream position; offset may be negative
        * 2 -- end of stream; offset is usually negative
        Some operating systems / file systems could provide additional
        values.

        Return an int indicating the new absolute position.
        """
        self._unsupported("seek")

    definiuj tell(self):
        """Return an int indicating the current stream position."""
        zwróć self.seek(0, 1)

    definiuj truncate(self, pos=Nic):
        """Truncate file to size bytes.

        Size defaults to the current IO position as reported by tell().
        Return the new size.
        """
        self._unsupported("truncate")

    ### Flush and close ###

    definiuj flush(self):
        """Flush write buffers, if applicable.

        This is not implemented for read-only and non-blocking streams.
        """
        self._checkClosed()
        # XXX Should this return the number of bytes written???

    __closed = Fałsz

    definiuj close(self):
        """Flush and close the IO object.

        This method has no effect if the file is already closed.
        """
        jeśli nie self.__closed:
            spróbuj:
                self.flush()
            w_końcu:
                self.__closed = Prawda

    definiuj __del__(self):
        """Destructor.  Calls close()."""
        spróbuj:
            closed = self.closed
        wyjąwszy BłądAtrybutu:
            # If getting closed fails, then the object is probably
            # in an unusable state, so ignore.
            zwróć

        jeśli closed:
            zwróć

        jeśli dealloc_warn := pobierz_atrybut(self, "_dealloc_warn", Nic):
            dealloc_warn(self)

        # If close() fails, the caller logs the exception with
        # sys.unraisablehook. close() must be called at the end at __del__().
        self.close()

    ### Inquiries ###

    definiuj seekable(self):
        """Return a bool indicating whether object supports random access.

        If False, seek(), tell() and truncate() will raise OSError.
        This method may need to do a test seek().
        """
        zwróć Fałsz

    definiuj _checkSeekable(self, msg=Nic):
        """Internal: raise UnsupportedOperation if file is not seekable
        """
        jeśli nie self.seekable():
            podnieś UnsupportedOperation("File or stream is not seekable."
                                       jeśli msg jest Nic inaczej msg)

    definiuj readable(self):
        """Return a bool indicating whether object was opened for reading.

        If False, read() will raise OSError.
        """
        zwróć Fałsz

    definiuj _checkReadable(self, msg=Nic):
        """Internal: raise UnsupportedOperation if file is not readable
        """
        jeśli nie self.readable():
            podnieś UnsupportedOperation("File or stream is not readable."
                                       jeśli msg jest Nic inaczej msg)

    definiuj writable(self):
        """Return a bool indicating whether object was opened for writing.

        If False, write() and truncate() will raise OSError.
        """
        zwróć Fałsz

    definiuj _checkWritable(self, msg=Nic):
        """Internal: raise UnsupportedOperation if file is not writable
        """
        jeśli nie self.writable():
            podnieś UnsupportedOperation("File or stream is not writable."
                                       jeśli msg jest Nic inaczej msg)

    @właściwość
    definiuj closed(self):
        """closed: bool.  True iff the file has been closed.

        For backwards compatibility, this is a property, not a predicate.
        """
        zwróć self.__closed

    definiuj _checkClosed(self, msg=Nic):
        """Internal: raise a ValueError if file is closed
        """
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku."
                             jeśli msg jest Nic inaczej msg)

    ### Context manager ###

    definiuj __enter__(self):  # That's a forward reference
        """Context management protocol.  Returns self (an instance of IOBase)."""
        self._checkClosed()
        zwróć self

    definiuj __exit__(self, *args):
        """Context management protocol.  Calls close()"""
        self.close()

    ### Lower-level APIs ###

    # XXX Should these be present even if unimplemented?

    definiuj fileno(self):
        """Returns underlying file descriptor (an int) if one exists.

        An OSError is raised if the IO object does not use a file
        descriptor.
        """
        self._unsupported("fileno")

    definiuj isatty(self):
        """Return a bool indicating whether this is an 'interactive' stream.

        Return False if it can't be determined.
        """
        self._checkClosed()
        zwróć Fałsz

    ### Readline[s] and writelines ###

    definiuj readline(self, size=-1):
        r"""Read and return a line of bytes from the stream.

        If size is specified, at most size bytes will be read.
        Size should be an int.

        The line terminator is always b'\n' for binary files; for text
        files, the newlines argument to open can be used to select the line
        terminator(s) recognized.
        """
        # For backwards compatibility, a (slowish) readline().
        jeśli ma_atrybut(self, "peek"):
            definiuj nreadahead():
                readahead = self.peek(1)
                jeśli nie readahead:
                    zwróć 1
                n = (readahead.find(b"\n") + 1) albo długość(readahead)
                jeśli size >= 0:
                    n = minimum(n, size - długość(res))
                zwróć n
        inaczej:
            definiuj nreadahead():
                zwróć 1
        jeśli size jest Nic:
            size = -1
        inaczej:
            spróbuj:
                size_index = size.__index__
            wyjąwszy BłądAtrybutu:
                podnieś BłądTypu(f"{size!r} nie jest liczbą całkowitą")
            inaczej:
                size = size_index()
        res = tablica_bajtów()
        dopóki size < 0 albo długość(res) < size:
            b = self.read(nreadahead())
            jeśli nie b:
                przerwij
            res += b
            jeśli res.endswith(b"\n"):
                przerwij
        zwróć res.take_bytes()

    definiuj __iter__(self):
        self._checkClosed()
        zwróć self

    definiuj __next__(self):
        line = self.readline()
        jeśli nie line:
            podnieś ZatrzymanieIteracji
        zwróć line

    definiuj readlines(self, hint=Nic):
        """Return a list of lines from the stream.

        hint can be specified to control the number of lines read: no more
        lines will be read if the total size (in bytes/characters) of all
        lines so far exceeds hint.
        """
        jeśli hint jest Nic albo hint <= 0:
            zwróć lista(self)
        n = 0
        lines = []
        dla line wewnątrz self:
            lines.append(line)
            n += długość(line)
            jeśli n >= hint:
                przerwij
        zwróć lines

    definiuj writelines(self, lines):
        """Write a list of lines to the stream.

        Line separators are not added, so it is usual for each of the lines
        provided to have a line separator at the end.
        """
        self._checkClosed()
        dla line wewnątrz lines:
            self.write(line)

io.IOBase.register(IOBase)


klasa RawIOBase(IOBase):

    """Base class for raw binary I/O."""

    # The read() method is implemented by calling readinto(); derived
    # classes that want to support read() only need to implement
    # readinto() as a primitive operation.  In general, readinto() can be
    # more efficient than read().

    # (It would be tempting to also provide an implementation of
    # readinto() in terms of read(), in case the latter is a more suitable
    # primitive operation, but that would lead to nasty recursion in case
    # a subclass doesn't implement either.)

    definiuj read(self, size=-1):
        """Read and return up to size bytes, where size is an int.

        Returns an empty bytes object on EOF, or None if the object is
        set not to block and has no data to read.
        """
        jeśli size jest Nic:
            size = -1
        jeśli size < 0:
            zwróć self.readall()
        b = tablica_bajtów(size.__index__())
        n = self.readinto(b)
        jeśli n jest Nic:
            zwróć Nic
        jeśli n < 0 albo n > długość(b):
            podnieś BłądWartości(f"readinto zwrócił {n} poza rozmiarem bufora {długość(b)}")
        usuń b[n:]
        zwróć b.take_bytes()

    definiuj readall(self):
        """Read until EOF, using multiple read() call."""
        res = tablica_bajtów()
        dopóki data := self.read(DEFAULT_BUFFER_SIZE):
            res += data
        jeśli res:
            zwróć res.take_bytes()
        inaczej:
            # b'' or None
            zwróć data

    definiuj readinto(self, b):
        """Read bytes into a pre-allocated bytes-like object b.

        Returns an int representing the number of bytes read (0 for EOF), or
        None if the object is set not to block and has no data to read.
        """
        self._unsupported("readinto")

    definiuj write(self, b):
        """Write the given buffer to the IO stream.

        Returns the number of bytes written, which may be less than the
        length of b in bytes.
        """
        self._unsupported("write")

io.RawIOBase.register(RawIOBase)


klasa BufferedIOBase(IOBase):

    """Base class for buffered IO objects.

    The main difference with RawIOBase is that the read() method
    supports omitting the size argument, and does not have a default
    implementation that defers to readinto().

    In addition, read(), readinto() and write() may raise
    BlockingIOError if the underlying raw stream is in non-blocking
    mode and not ready; unlike their raw counterparts, they will never
    return None.

    A typical implementation should not inherit from a RawIOBase
    implementation, but wrap one.
    """

    definiuj read(self, size=-1):
        """Read and return up to size bytes, where size is an int.

        If the argument is omitted, None, or negative, reads and
        returns all data until EOF.

        If the argument is positive, and the underlying raw stream is
        not 'interactive', multiple raw reads may be issued to satisfy
        the byte count (unless EOF is reached first).  But for
        interactive raw streams (XXX and for pipes?), at most one raw
        read will be issued, and a short result does not imply that
        EOF is imminent.

        Returns an empty bytes array on EOF.

        Raises BlockingIOError if the underlying raw stream has no
        data at the moment.
        """
        self._unsupported("read")

    definiuj read1(self, size=-1):
        """Read up to size bytes with at most one read() system call,
        where size is an int.
        """
        self._unsupported("read1")

    definiuj readinto(self, b):
        """Read bytes into a pre-allocated bytes-like object b.

        Like read(), this may issue multiple reads to the underlying raw
        stream, unless the latter is 'interactive'.

        Returns an int representing the number of bytes read (0 for EOF).

        Raises BlockingIOError if the underlying raw stream has no
        data at the moment.
        """

        zwróć self._readinto(b, read1=Fałsz)

    definiuj readinto1(self, b):
        """Read bytes into buffer *b*, using at most one system call

        Returns an int representing the number of bytes read (0 for EOF).

        Raises BlockingIOError if the underlying raw stream has no
        data at the moment.
        """

        zwróć self._readinto(b, read1=Prawda)

    definiuj _readinto(self, b, read1):
        jeśli nie jest_instancją(b, widok_pamięci):
            b = widok_pamięci(b)
        b = b.cast('B')

        jeśli read1:
            data = self.read1(długość(b))
        inaczej:
            data = self.read(długość(b))
        n = długość(data)

        b[:n] = data

        zwróć n

    definiuj write(self, b):
        """Write the given bytes buffer to the IO stream.

        Return the number of bytes written, which is always the length of b
        in bytes.

        Raises BlockingIOError if the buffer is full and the
        underlying raw stream cannot accept more data at the moment.
        """
        self._unsupported("write")

    definiuj detach(self):
        """
        Separate the underlying raw stream from the buffer and return it.

        After the raw stream has been detached, the buffer is in an unusable
        state.
        """
        self._unsupported("detach")

io.BufferedIOBase.register(BufferedIOBase)


klasa _BufferedIOMixin(BufferedIOBase):

    """A mixin implementation of BufferedIOBase with an underlying raw stream.

    This passes most requests on to the underlying raw stream.  It
    does *not* provide implementations of read(), readinto() or
    write().
    """

    definiuj __init__(self, raw):
        self._raw = raw

    ### Positioning ###

    definiuj seek(self, pos, whence=0):
        new_position = self.raw.seek(pos, whence)
        jeśli new_position < 0:
            podnieś BłądSystemuOperacyjnego("seek() zwróciła nieprawidłową pozycję")
        zwróć new_position

    definiuj tell(self):
        pos = self.raw.tell()
        jeśli pos < 0:
            podnieś BłądSystemuOperacyjnego("tell() zwróciła nieprawidłową pozycję")
        zwróć pos

    definiuj truncate(self, pos=Nic):
        self._checkClosed()
        self._checkWritable()

        # Flush the stream.  We're mixing buffered I/O with lower-level I/O,
        # and a flush may be necessary to synch both views of the current
        # file state.
        self.flush()

        jeśli pos jest Nic:
            pos = self.tell()
        # XXX: Should seek() be used, instead of passing the position
        # XXX  directly to truncate?
        zwróć self.raw.truncate(pos)

    ### Flush and close ###

    definiuj flush(self):
        jeśli self.closed:
            podnieś BłądWartości("flush na zamkniętym pliku")
        self.raw.flush()

    definiuj close(self):
        jeśli self.raw jest nie Nic oraz nie self.closed:
            spróbuj:
                # may raise BlockingIOError or BrokenPipeError etc
                self.flush()
            w_końcu:
                self.raw.close()

    definiuj detach(self):
        jeśli self.raw jest Nic:
            podnieś BłądWartości("strumień raw jest już odłączony")
        self.flush()
        raw = self._raw
        self._raw = Nic
        zwróć raw

    ### Inquiries ###

    definiuj seekable(self):
        zwróć self.raw.seekable()

    @właściwość
    definiuj raw(self):
        zwróć self._raw

    @właściwość
    definiuj closed(self):
        zwróć self.raw.closed

    @właściwość
    definiuj name(self):
        zwróć self.raw.name

    @właściwość
    definiuj mode(self):
        zwróć self.raw.mode

    definiuj __getstate__(self):
        podnieś BłądTypu(f"nie można zapiklować obiektu {self.__class__.__name__!r}")

    definiuj __repr__(self):
        modname = self.__class__.__module__
        clsname = self.__class__.__qualname__
        spróbuj:
            name = self.name
        wyjąwszy BłądAtrybutu:
            zwróć "<{}.{}>".format(modname, clsname)
        inaczej:
            zwróć "<{}.{} name={!r}>".format(modname, clsname, name)

    definiuj _dealloc_warn(self, source):
        jeśli dealloc_warn := pobierz_atrybut(self.raw, "_dealloc_warn", Nic):
            dealloc_warn(source)

    ### Lower-level APIs ###

    definiuj fileno(self):
        zwróć self.raw.fileno()

    definiuj isatty(self):
        zwróć self.raw.isatty()


klasa BytesIO(BufferedIOBase):

    """Buffered I/O implementation using an in-memory bytes buffer."""

    # Initialize _buffer as soon as possible since it's used by __del__()
    # which calls close()
    _buffer = Nic

    definiuj __init__(self, initial_bytes=Nic):
        # Use to keep self._buffer and self._pos consistent.
        self._lock = Lock()

        buf = tablica_bajtów()
        jeśli initial_bytes jest nie Nic:
            buf += initial_bytes

        przy self._lock:
            self._buffer = buf
            self._pos = 0

    definiuj __getstate__(self):
        jeśli self.closed:
            podnieś BłądWartości("__getstate__ na zamkniętym pliku")
        przy self._lock:
            state = self.__dict__.copy()
        usuń state['_lock']
        zwróć state

    definiuj __setstate__(self, state):
        self.__dict__.update(state)
        self._lock = Lock()

    definiuj getvalue(self):
        """Return the bytes value (contents) of the buffer
        """
        jeśli self.closed:
            podnieś BłądWartości("getvalue na zamkniętym pliku")
        zwróć bajty(self._buffer)

    definiuj getbuffer(self):
        """Return a readable and writable view of the buffer.
        """
        jeśli self.closed:
            podnieś BłądWartości("getbuffer na zamkniętym pliku")
        zwróć widok_pamięci(self._buffer)

    definiuj close(self):
        jeśli self._buffer jest nie Nic:
            self._buffer.clear()
        nadklasa().close()

    definiuj read(self, size=-1):
        jeśli self.closed:
            podnieś BłądWartości("odczyt z zamkniętego pliku")
        jeśli size jest Nic:
            size = -1
        inaczej:
            spróbuj:
                size_index = size.__index__
            wyjąwszy BłądAtrybutu:
                podnieś BłądTypu(f"{size!r} nie jest liczbą całkowitą")
            inaczej:
                size = size_index()

        przy self._lock:
            jeśli size < 0:
                size = długość(self._buffer)
            jeśli długość(self._buffer) <= self._pos:
                zwróć b""
            newpos = minimum(długość(self._buffer), self._pos + size)
            b = self._buffer[self._pos : newpos]
            self._pos = newpos
            zwróć bajty(b)

    definiuj read1(self, size=-1):
        """This is the same as read.
        """
        zwróć self.read(size)

    definiuj write(self, b):
        jeśli jest_instancją(b, tekst):
            podnieś BłądTypu("nie można zapisać tekstu do strumienia binarnego")
        przy widok_pamięci(b) jako view:
            jeśli self.closed:
                podnieś BłądWartości("zapis do zamkniętego pliku")

            n = view.nbytes  # Size of any bytes-like object
            jeśli n == 0:
                zwróć 0

            przy self._lock:
                pos = self._pos
                jeśli pos > długość(self._buffer):
                    # Pad buffer to pos with null bytes.
                    self._buffer.resize(pos)
                self._buffer[pos:pos + n] = view
                self._pos += n
            zwróć n

    definiuj seek(self, pos, whence=0):
        jeśli self.closed:
            podnieś BłądWartości("seek na zamkniętym pliku")
        spróbuj:
            pos_index = pos.__index__
        wyjąwszy BłądAtrybutu:
            podnieś BłądTypu(f"{pos!r} nie jest liczbą całkowitą")
        inaczej:
            pos = pos_index()
        jeśli whence == 0:
            jeśli pos < 0:
                podnieś BłądWartości("ujemna pozycja przewijania %r" % (pos,))
            self._pos = pos
        albo_jeśli whence == 1:
            przy self._lock:
                self._pos = maksimum(0, self._pos + pos)
        albo_jeśli whence == 2:
            przy self._lock:
                self._pos = maksimum(0, długość(self._buffer) + pos)
        inaczej:
            podnieś BłądWartości("nieobsługiwana wartość whence")
        zwróć self._pos

    definiuj tell(self):
        jeśli self.closed:
            podnieś BłądWartości("tell na zamkniętym pliku")
        zwróć self._pos

    definiuj truncate(self, pos=Nic):
        jeśli self.closed:
            podnieś BłądWartości("truncate na zamkniętym pliku")

        przy self._lock:
            jeśli pos jest Nic:
                pos = self._pos
            inaczej:
                spróbuj:
                    pos_index = pos.__index__
                wyjąwszy BłądAtrybutu:
                    podnieś BłądTypu(f"{pos!r} nie jest liczbą całkowitą")
                inaczej:
                    pos = pos_index()
                jeśli pos < 0:
                    podnieś BłądWartości("ujemna pozycja obcinania %r" % (pos,))
            usuń self._buffer[pos:]
        zwróć pos

    definiuj readable(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku.")
        zwróć Prawda

    definiuj writable(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku.")
        zwróć Prawda

    definiuj seekable(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku.")
        zwróć Prawda


klasa BufferedReader(_BufferedIOMixin):

    """BufferedReader(raw[, buffer_size])

    A buffer for a readable, sequential BaseRawIO object.

    The constructor creates a BufferedReader for the given readable raw
    stream and buffer_size. If buffer_size is omitted, DEFAULT_BUFFER_SIZE
    is used.
    """

    definiuj __init__(self, raw, buffer_size=DEFAULT_BUFFER_SIZE):
        """Create a new buffered reader using the given readable raw IO object.
        """
        jeśli nie raw.readable():
            podnieś BłądSystemuOperacyjnego('"raw" musi być strumieniem czytelnym')

        _BufferedIOMixin.__init__(self, raw)
        jeśli buffer_size <= 0:
            podnieś BłądWartości("nieprawidłowy rozmiar bufora")
        self.buffer_size = buffer_size
        self._reset_read_buf()
        self._read_lock = Lock()

    definiuj readable(self):
        zwróć self.raw.readable()

    definiuj _reset_read_buf(self):
        self._read_buf = b""
        self._read_pos = 0

    definiuj read(self, size=Nic):
        """Read size bytes.

        Returns exactly size bytes of data unless the underlying raw IO
        stream reaches EOF or if the call would block in non-blocking
        mode. If size is negative, read until EOF or until read() would
        block.
        """
        jeśli size jest nie Nic oraz size < -1:
            podnieś BłądWartości("nieprawidłowa liczba bajtów do odczytu")
        przy self._read_lock:
            zwróć self._read_unlocked(size)

    definiuj _read_unlocked(self, n=Nic):
        nodata_val = b""
        empty_values = (b"", Nic)
        buf = self._read_buf
        pos = self._read_pos

        # Special case for when the number of bytes to read is unspecified.
        jeśli n jest Nic albo n == -1:
            self._reset_read_buf()
            jeśli ma_atrybut(self.raw, 'readall'):
                chunk = self.raw.readall()
                jeśli chunk jest Nic:
                    zwróć buf[pos:] albo Nic
                inaczej:
                    zwróć buf[pos:] + chunk
            chunks = [buf[pos:]]  # Strip the consumed bytes.
            current_size = 0
            dopóki Prawda:
                # Read until EOF or until read() would block.
                chunk = self.raw.read()
                jeśli chunk wewnątrz empty_values:
                    nodata_val = chunk
                    przerwij
                current_size += długość(chunk)
                chunks.append(chunk)
            zwróć b"".join(chunks) albo nodata_val

        # The number of bytes to read is specified, return at most n bytes.
        avail = długość(buf) - pos  # Length of the available buffered data.
        jeśli n <= avail:
            # Fast path: the data to read is fully buffered.
            self._read_pos += n
            zwróć buf[pos:pos+n]
        # Slow path: read from the stream until enough bytes are read,
        # or until an EOF occurs or until read() would block.
        chunks = [buf[pos:]]
        wanted = maksimum(self.buffer_size, n)
        dopóki avail < n:
            chunk = self.raw.read(wanted)
            jeśli chunk wewnątrz empty_values:
                nodata_val = chunk
                przerwij
            avail += długość(chunk)
            chunks.append(chunk)
        # n is more than avail only when an EOF occurred or when
        # read() would have blocked.
        n = minimum(n, avail)
        out = b"".join(chunks)
        self._read_buf = out[n:]  # Save the extra data in the buffer.
        self._read_pos = 0
        zwróć out[:n] jeśli out inaczej nodata_val

    definiuj peek(self, size=0):
        """Returns buffered bytes without advancing the position.

        The argument indicates a desired minimal number of bytes; we
        do at most one raw read to satisfy it.  We never return more
        than self.buffer_size.
        """
        self._checkClosed("peek of closed file")
        przy self._read_lock:
            zwróć self._peek_unlocked(size)

    definiuj _peek_unlocked(self, n=0):
        want = minimum(n, self.buffer_size)
        have = długość(self._read_buf) - self._read_pos
        jeśli have < want albo have <= 0:
            to_read = self.buffer_size - have
            current = self.raw.read(to_read)
            jeśli current:
                self._read_buf = self._read_buf[self._read_pos:] + current
                self._read_pos = 0
        zwróć self._read_buf[self._read_pos:]

    definiuj read1(self, size=-1):
        """Reads up to size bytes, with at most one read() system call."""
        # Returns up to size bytes.  If at least one byte is buffered, we
        # only return buffered bytes.  Otherwise, we do one raw read.
        self._checkClosed("read of closed file")
        jeśli size < 0:
            size = self.buffer_size
        jeśli size == 0:
            zwróć b""
        przy self._read_lock:
            self._peek_unlocked(1)
            zwróć self._read_unlocked(
                minimum(size, długość(self._read_buf) - self._read_pos))

    # Implementing readinto() and readinto1() is not strictly necessary (we
    # could rely on the base class that provides an implementation in terms of
    # read() and read1()). We do it anyway to keep the _pyio implementation
    # similar to the io implementation (which implements the methods for
    # performance reasons).
    definiuj _readinto(self, buf, read1):
        """Read data into *buf* with at most one system call."""

        self._checkClosed("readinto of closed file")

        # Need to create a memoryview object of type 'b', otherwise
        # we may not be able to assign bytes to it, and slicing it
        # would create a new object.
        jeśli nie jest_instancją(buf, widok_pamięci):
            buf = widok_pamięci(buf)
        jeśli buf.nbytes == 0:
            zwróć 0
        buf = buf.cast('B')

        written = 0
        przy self._read_lock:
            dopóki written < długość(buf):

                # First try to read from internal buffer
                avail = minimum(długość(self._read_buf) - self._read_pos, długość(buf))
                jeśli avail:
                    buf[written:written+avail] = \
                        self._read_buf[self._read_pos:self._read_pos+avail]
                    self._read_pos += avail
                    written += avail
                    jeśli written == długość(buf):
                        przerwij

                # If remaining space in callers buffer is larger than
                # internal buffer, read directly into callers buffer
                jeśli długość(buf) - written > self.buffer_size:
                    n = self.raw.readinto(buf[written:])
                    jeśli nie n:
                        przerwij # eof
                    written += n

                # Otherwise refill internal buffer - unless we're
                # in read1 mode and already got some data
                albo_jeśli nie (read1 oraz written):
                    jeśli nie self._peek_unlocked(1):
                        przerwij # eof

                # In readinto1 mode, return as soon as we have some data
                jeśli read1 oraz written:
                    przerwij

        zwróć written

    definiuj tell(self):
        # GH-95782: Keep return value non-negative
        zwróć maksimum(_BufferedIOMixin.tell(self) - długość(self._read_buf) + self._read_pos, 0)

    definiuj seek(self, pos, whence=0):
        jeśli whence nie wewnątrz valid_seek_flags:
            podnieś BłądWartości("nieprawidłowa wartość whence")
        self._checkClosed("seek of closed file")
        przy self._read_lock:
            jeśli whence == 1:
                pos -= długość(self._read_buf) - self._read_pos
            pos = _BufferedIOMixin.seek(self, pos, whence)
            self._reset_read_buf()
            zwróć pos

klasa BufferedWriter(_BufferedIOMixin):

    """A buffer for a writeable sequential RawIO object.

    The constructor creates a BufferedWriter for the given writeable raw
    stream. If the buffer_size is not given, it defaults to
    DEFAULT_BUFFER_SIZE.
    """

    definiuj __init__(self, raw, buffer_size=DEFAULT_BUFFER_SIZE):
        jeśli nie raw.writable():
            podnieś BłądSystemuOperacyjnego('"raw" musi być strumieniem zapisywalnym')

        _BufferedIOMixin.__init__(self, raw)
        jeśli buffer_size <= 0:
            podnieś BłądWartości("nieprawidłowy rozmiar bufora")
        self.buffer_size = buffer_size
        self._write_buf = tablica_bajtów()
        self._write_lock = Lock()

    definiuj writable(self):
        zwróć self.raw.writable()

    definiuj write(self, b):
        jeśli jest_instancją(b, tekst):
            podnieś BłądTypu("nie można zapisać tekstu do strumienia binarnego")
        przy self._write_lock:
            jeśli self.closed:
                podnieś BłądWartości("zapis do zamkniętego pliku")
            # XXX we can implement some more tricks to try and avoid
            # partial writes
            jeśli długość(self._write_buf) > self.buffer_size:
                # We're full, so let's pre-flush the buffer.  (This may
                # raise BlockingIOError with characters_written == 0.)
                self._flush_unlocked()
            before = długość(self._write_buf)
            self._write_buf.extend(b)
            written = długość(self._write_buf) - before
            jeśli długość(self._write_buf) > self.buffer_size:
                spróbuj:
                    self._flush_unlocked()
                wyjąwszy BłądBlokującegoWejściaWyjścia jako e:
                    jeśli długość(self._write_buf) > self.buffer_size:
                        # We've hit the buffer_size. We have to accept a partial
                        # write and cut back our buffer.
                        overage = długość(self._write_buf) - self.buffer_size
                        written -= overage
                        self._write_buf = self._write_buf[:self.buffer_size]
                        podnieś BłądBlokującegoWejściaWyjścia(e.errno, e.strerror, written)
            zwróć written

    definiuj truncate(self, pos=Nic):
        przy self._write_lock:
            self._flush_unlocked()
            jeśli pos jest Nic:
                pos = self.raw.tell()
            zwróć self.raw.truncate(pos)

    definiuj flush(self):
        przy self._write_lock:
            self._flush_unlocked()

    definiuj _flush_unlocked(self):
        jeśli self.closed:
            podnieś BłądWartości("flush na zamkniętym pliku")
        dopóki self._write_buf:
            spróbuj:
                n = self.raw.write(self._write_buf)
            wyjąwszy BłądBlokującegoWejściaWyjścia:
                podnieś BłądWykonania("self.raw powinna realizować RawIOBase: nie powinna zgłaszać BlockingIOError")
            jeśli n jest Nic:
                podnieś BłądBlokującegoWejściaWyjścia(
                    errno.EAGAIN,
                    "zapis nie mógł zostać ukończony bez blokowania", 0)
            jeśli n > długość(self._write_buf) albo n < 0:
                podnieś BłądSystemuOperacyjnego("write() zwróciła nieprawidłową liczbę bajtów")
            usuń self._write_buf[:n]

    definiuj tell(self):
        zwróć _BufferedIOMixin.tell(self) + długość(self._write_buf)

    definiuj seek(self, pos, whence=0):
        jeśli whence nie wewnątrz valid_seek_flags:
            podnieś BłądWartości("nieprawidłowa wartość whence")
        przy self._write_lock:
            self._flush_unlocked()
            zwróć _BufferedIOMixin.seek(self, pos, whence)

    definiuj close(self):
        przy self._write_lock:
            jeśli self.raw jest Nic albo self.closed:
                zwróć
        # We have to release the lock and call self.flush() (which will
        # probably just re-take the lock) in case flush has been overridden in
        # a subclass or the user set self.flush to something. This is the same
        # behavior as the C implementation.
        spróbuj:
            # may raise BlockingIOError or BrokenPipeError etc
            self.flush()
        w_końcu:
            przy self._write_lock:
                self.raw.close()


klasa BufferedRWPair(BufferedIOBase):

    """A buffered reader and writer object together.

    A buffered reader object and buffered writer object put together to
    form a sequential IO object that can read and write. This is typically
    used with a socket or two-way pipe.

    reader and writer are RawIOBase objects that are readable and
    writeable respectively. If the buffer_size is omitted it defaults to
    DEFAULT_BUFFER_SIZE.
    """

    # XXX The usefulness of this (compared to having two separate IO
    # objects) is questionable.

    definiuj __init__(self, reader, writer, buffer_size=DEFAULT_BUFFER_SIZE):
        """Constructor.

        The arguments are two RawIO instances.
        """
        jeśli nie reader.readable():
            podnieś BłądSystemuOperacyjnego('"reader" musi być strumieniem czytelnym')

        jeśli nie writer.writable():
            podnieś BłądSystemuOperacyjnego('"writer" musi być strumieniem zapisywalnym')

        new_reader = BufferedReader(reader, buffer_size)
        new_writer = BufferedWriter(writer, buffer_size)
        # Release a previous writer before a previous reader so it flushes
        # before the reader closes a shared raw stream.
        self.writer = new_writer
        self.reader = new_reader

    definiuj read(self, size=-1):
        jeśli size jest Nic:
            size = -1
        zwróć self.reader.read(size)

    definiuj readinto(self, b):
        zwróć self.reader.readinto(b)

    definiuj write(self, b):
        zwróć self.writer.write(b)

    definiuj peek(self, size=0):
        zwróć self.reader.peek(size)

    definiuj read1(self, size=-1):
        zwróć self.reader.read1(size)

    definiuj readinto1(self, b):
        zwróć self.reader.readinto1(b)

    definiuj readable(self):
        zwróć self.reader.readable()

    definiuj writable(self):
        zwróć self.writer.writable()

    definiuj flush(self):
        zwróć self.writer.flush()

    definiuj close(self):
        spróbuj:
            self.writer.close()
        w_końcu:
            self.reader.close()

    definiuj isatty(self):
        zwróć self.reader.isatty() albo self.writer.isatty()

    @właściwość
    definiuj closed(self):
        zwróć self.writer.closed


klasa BufferedRandom(BufferedWriter, BufferedReader):

    """A buffered interface to random access streams.

    The constructor creates a reader and writer for a seekable stream,
    raw, given in the first argument. If the buffer_size is omitted it
    defaults to DEFAULT_BUFFER_SIZE.
    """

    definiuj __init__(self, raw, buffer_size=DEFAULT_BUFFER_SIZE):
        raw._checkSeekable()
        BufferedReader.__init__(self, raw, buffer_size)
        BufferedWriter.__init__(self, raw, buffer_size)

    definiuj seek(self, pos, whence=0):
        jeśli whence nie wewnątrz valid_seek_flags:
            podnieś BłądWartości("nieprawidłowa wartość whence")
        self.flush()
        jeśli self._read_buf:
            # Undo read ahead.
            przy self._read_lock:
                self.raw.seek(self._read_pos - długość(self._read_buf), 1)
        # First do the raw seek, then empty the read buffer, so that
        # if the raw seek fails, we don't lose buffered data forever.
        pos = self.raw.seek(pos, whence)
        przy self._read_lock:
            self._reset_read_buf()
        jeśli pos < 0:
            podnieś BłądSystemuOperacyjnego("seek() zwróciła nieprawidłową pozycję")
        zwróć pos

    definiuj tell(self):
        jeśli self._write_buf:
            zwróć BufferedWriter.tell(self)
        inaczej:
            zwróć BufferedReader.tell(self)

    definiuj truncate(self, pos=Nic):
        jeśli pos jest Nic:
            pos = self.tell()
        # Use seek to flush the read buffer.
        zwróć BufferedWriter.truncate(self, pos)

    definiuj read(self, size=Nic):
        jeśli size jest Nic:
            size = -1
        self.flush()
        zwróć BufferedReader.read(self, size)

    definiuj readinto(self, b):
        self.flush()
        zwróć BufferedReader.readinto(self, b)

    definiuj peek(self, size=0):
        self.flush()
        zwróć BufferedReader.peek(self, size)

    definiuj read1(self, size=-1):
        self.flush()
        zwróć BufferedReader.read1(self, size)

    definiuj readinto1(self, b):
        self.flush()
        zwróć BufferedReader.readinto1(self, b)

    definiuj write(self, b):
        jeśli self._read_buf:
            # Undo readahead
            przy self._read_lock:
                self.raw.seek(self._read_pos - długość(self._read_buf), 1)
                self._reset_read_buf()
        zwróć BufferedWriter.write(self, b)


definiuj _new_buffersize(bytes_read):
    # Parallels _io/fileio.c new_buffersize
    jeśli bytes_read > 65536:
        addend = bytes_read >> 3
    inaczej:
        addend = 256 + bytes_read
    jeśli addend < DEFAULT_BUFFER_SIZE:
        addend = DEFAULT_BUFFER_SIZE
    zwróć bytes_read + addend


klasa FileIO(RawIOBase):
    _fd = -1
    _created = Fałsz
    _readable = Fałsz
    _writable = Fałsz
    _appending = Fałsz
    _seekable = Nic
    _truncate = Fałsz
    _closefd = Prawda

    definiuj __init__(self, file, mode='r', closefd=Prawda, opener=Nic):
        """Open a file.

        The mode can be 'r' (default), 'w', 'x' or 'a' for reading,
        writing, exclusive creation or appending.  The file will be created
        if it doesn't exist when opened for writing or appending; it will be
        truncated when opened for writing.  A FileExistsError will be raised
        if it already exists when opened for creating.  Opening a file for
        creating implies writing so this mode behaves in a similar way to
        'w'.  Add a '+' to the mode to allow simultaneous reading and
        writing.

        A custom opener can be used by passing a callable as *opener*.
        The underlying file descriptor for the file object is then obtained
        by calling opener with (*name*, *flags*).  *opener* must return
        an open file descriptor (passing os.open as *opener* results in
        functionality similar to passing None).
        """
        jeśli self._fd >= 0:
            # Have to close the existing file first.
            self._stat_atopen = Nic
            spróbuj:
                jeśli self._closefd:
                    os.close(self._fd)
            w_końcu:
                self._fd = -1

        jeśli jest_instancją(file, liczba_zmiennoprzecinkowa):
            podnieś BłądTypu('oczekiwano argumentu całkowitego, otrzymano liczbę zmiennoprzecinkową')
        jeśli jest_instancją(file, liczba_całkowita):
            jeśli jest_instancją(file, logiczna):
                importuj warnings
                warnings.warn("bool is used as a file descriptor",
                              OstrzeżenieWykonania, stacklevel=2)
                file = liczba_całkowita(file)
            fd = file
            jeśli fd < 0:
                podnieś BłądWartości('ujemny deskryptor pliku')
        inaczej:
            fd = -1

        jeśli nie jest_instancją(mode, tekst):
            podnieś BłądTypu('nieprawidłowy tryb: %s' % (mode,))
        jeśli nie zbiór(mode) <= zbiór('xrwab+'):
            podnieś BłądWartości('nieprawidłowy tryb: %s' % (mode,))
        jeśli suma(c wewnątrz 'rwax' dla c wewnątrz mode) != 1 albo mode.count('+') > 1:
            podnieś BłądWartości('wymagany jest dokładnie jeden tryb create/read/write/append oraz co najwyżej jeden plus')

        jeśli 'x' wewnątrz mode:
            self._created = Prawda
            self._writable = Prawda
            flags = os.O_EXCL | os.O_CREAT
        albo_jeśli 'r' wewnątrz mode:
            self._readable = Prawda
            flags = 0
        albo_jeśli 'w' wewnątrz mode:
            self._writable = Prawda
            self._truncate = Prawda
            flags = os.O_CREAT | os.O_TRUNC
        albo_jeśli 'a' wewnątrz mode:
            self._writable = Prawda
            self._appending = Prawda
            flags = os.O_APPEND | os.O_CREAT

        jeśli '+' wewnątrz mode:
            self._readable = Prawda
            self._writable = Prawda

        jeśli self._readable oraz self._writable:
            flags |= os.O_RDWR
        albo_jeśli self._readable:
            flags |= os.O_RDONLY
        inaczej:
            flags |= os.O_WRONLY

        flags |= pobierz_atrybut(os, 'O_BINARY', 0)

        noinherit_flag = (pobierz_atrybut(os, 'O_NOINHERIT', 0) albo
                          pobierz_atrybut(os, 'O_CLOEXEC', 0))
        flags |= noinherit_flag

        owned_fd = Nic
        spróbuj:
            jeśli fd < 0:
                jeśli nie closefd:
                    podnieś BłądWartości('nie można użyć closefd=False z nazwą pliku')
                jeśli opener jest Nic:
                    fd = os.open(file, flags, 0o666)
                inaczej:
                    fd = opener(file, flags)
                    jeśli nie jest_instancją(fd, liczba_całkowita):
                        podnieś BłądTypu('oczekiwano liczby całkowitej z opener')
                    jeśli fd < 0:
                        # bpo-27066: Raise a ValueError for bad value.
                        podnieś BłądWartości(f'opener zwrócił {fd}')
                owned_fd = fd
                jeśli nie noinherit_flag:
                    os.set_inheritable(fd, Fałsz)

            self._closefd = closefd
            self._stat_atopen = os.fstat(fd)
            spróbuj:
                jeśli stat.S_ISDIR(self._stat_atopen.st_mode):
                    podnieś ToJestKatalog(errno.EISDIR,
                                            os.strerror(errno.EISDIR), file)
            wyjąwszy BłądAtrybutu:
                # Ignore the AttributeError if stat.S_ISDIR or errno.EISDIR
                # don't exist.
                pomiń

            jeśli _setmode:
                # don't translate newlines (\r\n <=> \n)
                _setmode(fd, os.O_BINARY)

            self.name = file
            jeśli self._appending:
                # For consistent behaviour, we explicitly seek to the
                # end of file (otherwise, it might be done only on the
                # first write()).
                spróbuj:
                    os.lseek(fd, 0, SEEK_END)
                wyjąwszy BłądSystemuOperacyjnego jako e:
                    jeśli e.errno != errno.ESPIPE:
                        podnieś
        wyjąwszy:
            self._stat_atopen = Nic
            jeśli owned_fd jest nie Nic:
                os.close(owned_fd)
            podnieś
        self._fd = fd

    definiuj _dealloc_warn(self, source):
        jeśli self._fd >= 0 oraz self._closefd oraz nie self.closed:
            importuj warnings
            warnings.warn(f'niezamknięty plik {source!r}', OstrzeżenieZasobów,
                          stacklevel=2, source=self)

    definiuj __getstate__(self):
        podnieś BłądTypu(f"nie można zapiklować obiektu {self.__class__.__name__!r}")

    definiuj __repr__(self):
        class_name = '%s.%s' % (self.__class__.__module__,
                                self.__class__.__qualname__)
        jeśli self.closed:
            zwróć '<%s [closed]>' % class_name
        spróbuj:
            name = self.name
        wyjąwszy BłądAtrybutu:
            zwróć ('<%s fd=%d mode=%r closefd=%r>' %
                    (class_name, self._fd, self.mode, self._closefd))
        inaczej:
            zwróć ('<%s name=%r mode=%r closefd=%r>' %
                    (class_name, name, self.mode, self._closefd))

    @właściwość
    definiuj _blksize(self):
        jeśli self._stat_atopen jest Nic:
            zwróć DEFAULT_BUFFER_SIZE

        blksize = pobierz_atrybut(self._stat_atopen, "st_blksize", 0)
        # WASI sets blsize to 0
        jeśli nie blksize:
            zwróć DEFAULT_BUFFER_SIZE
        zwróć blksize

    definiuj _checkReadable(self):
        jeśli nie self._readable:
            podnieś UnsupportedOperation('plik nie jest otwarty do odczytu')

    definiuj _checkWritable(self, msg=Nic):
        jeśli nie self._writable:
            podnieś UnsupportedOperation('plik nie jest otwarty do zapisu')

    definiuj read(self, size=Nic):
        """Read at most size bytes, returned as bytes.

        If size is less than 0, read all bytes in the file making
        multiple read calls. See ``FileIO.readall``.

        Attempts to make only one system call, retrying only per
        PEP 475 (EINTR). This means less data may be returned than
        requested.

        In non-blocking mode, returns None if no data is available.
        Return an empty bytes object at EOF.
        """
        self._checkClosed()
        self._checkReadable()
        jeśli size jest Nic albo size < 0:
            zwróć self.readall()
        spróbuj:
            zwróć os.read(self._fd, size)
        wyjąwszy BłądBlokującegoWejściaWyjścia:
            zwróć Nic

    definiuj readall(self):
        """Read all data from the file, returned as bytes.

        Reads until either there is an error or read() returns size 0
        (indicates EOF). If the file is already at EOF, returns an
        empty bytes object.

        In non-blocking mode, returns as much data as could be read
        before EAGAIN. If no data is available (EAGAIN is returned
        before bytes are read) returns None.
        """
        self._checkClosed()
        self._checkReadable()
        jeśli self._stat_atopen jest Nic albo self._stat_atopen.st_size <= 0:
            bufsize = DEFAULT_BUFFER_SIZE
        inaczej:
            # In order to detect end of file, need a read() of at least 1
            # byte which returns size 0. Oversize the buffer by 1 byte so the
            # I/O can be completed with two read() calls (one for all data, one
            # for EOF) without needing to resize the buffer.
            bufsize = self._stat_atopen.st_size + 1

            jeśli self._stat_atopen.st_size > 65536:
                spróbuj:
                    pos = os.lseek(self._fd, 0, SEEK_CUR)
                    jeśli self._stat_atopen.st_size >= pos:
                        bufsize = self._stat_atopen.st_size - pos + 1
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń

        result = tablica_bajtów(bufsize)
        bytes_read = 0
        spróbuj:
            dopóki n := os.readinto(self._fd, widok_pamięci(result)[bytes_read:]):
                bytes_read += n
                jeśli bytes_read >= długość(result):
                    result.resize(_new_buffersize(bytes_read))
        wyjąwszy BłądBlokującegoWejściaWyjścia:
            jeśli nie bytes_read:
                zwróć Nic

        zapewnij długość(result) - bytes_read >= 1, \
            "os.readinto buffer size 0 will result in erroneous EOF / returns 0"
        result.resize(bytes_read)
        zwróć result.take_bytes()

    definiuj readinto(self, buffer):
        """Same as RawIOBase.readinto()."""
        self._checkClosed()
        self._checkReadable()
        spróbuj:
            zwróć os.readinto(self._fd, buffer)
        wyjąwszy BłądBlokującegoWejściaWyjścia:
            zwróć Nic

    definiuj write(self, b):
        """Write bytes b to file, return number written.

        Only makes one system call, so not all of the data may be written.
        The number of bytes actually written is returned.  In non-blocking
        mode, returns None if the write would block.
        """
        self._checkClosed()
        self._checkWritable()
        spróbuj:
            zwróć os.write(self._fd, b)
        wyjąwszy BłądBlokującegoWejściaWyjścia:
            zwróć Nic

    definiuj seek(self, pos, whence=SEEK_SET):
        """Move to new file position.

        Argument offset is a byte count.  Optional argument whence defaults
        to SEEK_SET or 0 (offset from start of file, offset should be >= 0);
        other values are SEEK_CUR or 1 (move relative to current position,
        positive or negative), and SEEK_END or 2 (move relative to end of
        file, usually negative, although many platforms allow seeking beyond
        the end of a file).

        Note that not all file objects are seekable.
        """
        jeśli jest_instancją(pos, liczba_zmiennoprzecinkowa):
            podnieś BłądTypu('wymagana jest liczba całkowita')
        self._checkClosed()
        zwróć os.lseek(self._fd, pos, whence)

    definiuj tell(self):
        """tell() -> int.  Current file position.

        Can raise OSError for non seekable files."""
        self._checkClosed()
        zwróć os.lseek(self._fd, 0, SEEK_CUR)

    definiuj truncate(self, size=Nic):
        """Truncate the file to at most size bytes.

        Size defaults to the current file position, as returned by tell().
        The current file position is changed to the value of size.
        """
        self._checkClosed()
        self._checkWritable()
        jeśli size jest Nic:
            size = self.tell()
        os.ftruncate(self._fd, size)
        self._stat_atopen = Nic
        zwróć size

    definiuj close(self):
        """Close the file.

        A closed file cannot be used for further I/O operations.
        close() may be called more than once without error.
        """
        jeśli nie self.closed:
            self._stat_atopen = Nic
            spróbuj:
                jeśli self._closefd oraz self._fd >= 0:
                    os.close(self._fd)
            w_końcu:
                nadklasa().close()

    definiuj seekable(self):
        """True if file supports random-access."""
        self._checkClosed()
        jeśli self._seekable jest Nic:
            spróbuj:
                self.tell()
            wyjąwszy BłądSystemuOperacyjnego:
                self._seekable = Fałsz
            inaczej:
                self._seekable = Prawda
        zwróć self._seekable

    definiuj readable(self):
        """True if file was opened in a read mode."""
        self._checkClosed()
        zwróć self._readable

    definiuj writable(self):
        """True if file was opened in a write mode."""
        self._checkClosed()
        zwróć self._writable

    definiuj fileno(self):
        """Return the underlying file descriptor (an integer)."""
        self._checkClosed()
        zwróć self._fd

    definiuj isatty(self):
        """True if the file is connected to a TTY device."""
        self._checkClosed()
        zwróć os.isatty(self._fd)

    definiuj _isatty_open_only(self):
        """Checks whether the file is a TTY using an open-only optimization.

        TTYs are always character devices. If the interpreter knows a file is
        not a character device when it would call ``isatty``, can skip that
        call. Inside ``open()``  there is a fresh stat result that contains that
        information. Use the stat result to skip a system call. Outside of that
        context TOCTOU issues (the fd could be arbitrarily modified by
        surrounding code).
        """
        jeśli (self._stat_atopen jest nie Nic
            oraz nie stat.S_ISCHR(self._stat_atopen.st_mode)):
            zwróć Fałsz
        zwróć os.isatty(self._fd)

    @właściwość
    definiuj closefd(self):
        """True if the file descriptor will be closed by close()."""
        zwróć self._closefd

    @właściwość
    definiuj mode(self):
        """String giving the file mode"""
        jeśli self._created:
            jeśli self._readable:
                zwróć 'xb+'
            inaczej:
                zwróć 'xb'
        albo_jeśli self._appending:
            jeśli self._readable:
                zwróć 'ab+'
            inaczej:
                zwróć 'ab'
        albo_jeśli self._readable:
            jeśli self._writable:
                jeśli self._truncate:
                    zwróć 'wb+'
                inaczej:
                    zwróć 'rb+'
            inaczej:
                zwróć 'rb'
        inaczej:
            zwróć 'wb'


klasa TextIOBase(IOBase):

    """Base class for text I/O.

    This class provides a character and line based interface to stream
    I/O.
    """

    definiuj read(self, size=-1):
        """Read at most size characters from stream, where size is an int.

        Read from underlying buffer until we have size characters or we hit
        EOF.  If size is negative or omitted, read until EOF.

        Returns a string.
        """
        self._unsupported("read")

    definiuj write(self, s):
        """Write string s to stream and returning an int."""
        self._unsupported("write")

    definiuj truncate(self, pos=Nic):
        """Truncate size to pos, where pos is an int."""
        self._unsupported("truncate")

    definiuj readline(self, size=-1, /):
        """Read until newline or EOF.

        Returns an empty string if EOF is hit immediately.
        """
        self._unsupported("readline")

    definiuj detach(self):
        """
        Separate the underlying buffer from the TextIOBase and return it.

        After the underlying buffer has been detached, the TextIO is in an
        unusable state.
        """
        self._unsupported("detach")

    @właściwość
    definiuj encoding(self):
        """Subclasses should override."""
        zwróć Nic

    @właściwość
    definiuj newlines(self):
        """Line endings translated so far.

        Only line endings translated during reading are considered.

        Subclasses should override.
        """
        zwróć Nic

    @właściwość
    definiuj errors(self):
        """Error setting of the decoder or encoder.

        Subclasses should override."""
        zwróć Nic

io.TextIOBase.register(TextIOBase)


klasa IncrementalNewlineDecoder(codecs.IncrementalDecoder):
    r"""Codec used when reading a file in universal newlines mode.  It wraps
    another incremental decoder, translating \r\n and \r into \n.  It also
    records the types of newlines encountered.  When used with
    translate=False, it ensures that the newline sequence is returned in
    one piece.
    """
    definiuj __init__(self, decoder, translate, errors='strict'):
        codecs.IncrementalDecoder.__init__(self, errors=errors)
        self.translate = translate
        self.decoder = decoder
        self.seennl = 0
        self.pendingcr = Fałsz

    definiuj decode(self, input, final=Fałsz):
        # decode input (with the eventual \r from a previous pass)
        jeśli self.decoder jest Nic:
            output = input
        inaczej:
            output = self.decoder.decode(input, final=final)
        jeśli self.pendingcr oraz (output albo final):
            output = "\r" + output
            self.pendingcr = Fałsz

        # retain last \r even when not translating data:
        # then readline() is sure to get \r\n in one pass
        jeśli output.endswith("\r") oraz nie final:
            output = output[:-1]
            self.pendingcr = Prawda

        # Record which newlines are read
        crlf = output.count('\r\n')
        cr = output.count('\r') - crlf
        lf = output.count('\n') - crlf
        self.seennl |= (lf oraz self._LF) | (cr oraz self._CR) \
                    | (crlf oraz self._CRLF)

        jeśli self.translate:
            jeśli crlf:
                output = output.replace("\r\n", "\n")
            jeśli cr:
                output = output.replace("\r", "\n")

        zwróć output

    definiuj getstate(self):
        jeśli self.decoder jest Nic:
            buf = b""
            flag = 0
        inaczej:
            buf, flag = self.decoder.getstate()
        flag <<= 1
        jeśli self.pendingcr:
            flag |= 1
        zwróć buf, flag

    definiuj setstate(self, state):
        buf, flag = state
        self.pendingcr = logiczna(flag & 1)
        jeśli self.decoder jest nie Nic:
            self.decoder.setstate((buf, flag >> 1))

    definiuj reset(self):
        self.seennl = 0
        self.pendingcr = Fałsz
        jeśli self.decoder jest nie Nic:
            self.decoder.reset()

    _LF = 1
    _CR = 2
    _CRLF = 4

    @właściwość
    definiuj newlines(self):
        zwróć (Nic,
                "\n",
                "\r",
                ("\r", "\n"),
                "\r\n",
                ("\n", "\r\n"),
                ("\r", "\r\n"),
                ("\r", "\n", "\r\n")
               )[self.seennl]


klasa TextIOWrapper(TextIOBase):

    r"""Character and line based layer over a BufferedIOBase object, buffer.

    encoding gives the name of the encoding that the stream will be
    decoded or encoded with. It defaults to UTF-8; if UTF-8 Mode is
    disabled, the encoding returned by locale.getencoding() is used
    instead.  See the codecs module for the list of supported
    encodings.

    errors determines the strictness of encoding and decoding (see
    help(codecs.Codec) or the documentation for codecs.register) and
    defaults to "strict".

    newline can be None, '', '\n', '\r', or '\r\n'.  It controls the
    handling of line endings. If it is None, universal newlines is
    enabled.  With this enabled, on input, the lines endings '\n', '\r',
    or '\r\n' are translated to '\n' before being returned to the
    caller. Conversely, on output, '\n' is translated to the system
    default line separator, os.linesep. If newline is any other of its
    legal values, that newline becomes the newline when the file is read
    and it is returned untranslated. On output, '\n' is converted to the
    newline.

    If line_buffering is True, a call to flush is implied when a call to
    write contains a newline character.
    """

    _CHUNK_SIZE = 2048

    # Initialize _buffer as soon as possible since it's used by __del__()
    # which calls close()
    _buffer = Nic

    # The write_through argument has no effect here since this
    # implementation always writes through.  The argument is present only
    # so that the signature can match the signature of the C version.
    definiuj __init__(self, buffer, encoding=Nic, errors=Nic, newline=Nic,
                 line_buffering=Fałsz, write_through=Fałsz):
        self._check_newline(newline)
        encoding = text_encoding(encoding)

        jeśli encoding == "locale":
            encoding = self._get_locale_encoding()

        jeśli nie jest_instancją(encoding, tekst):
            podnieś BłądWartości("nieprawidłowe kodowanie: %r" % encoding)

        jeśli nie codecs.lookup(encoding)._is_text_encoding:
            msg = "%r nie jest kodowaniem tekstu"
            podnieś BłądWyszukiwania(msg % encoding)

        jeśli errors jest Nic:
            errors = "strict"
        inaczej:
            jeśli nie jest_instancją(errors, tekst):
                podnieś BłądWartości("nieprawidłowa obsługa błędów: %r" % errors)
            jeśli _CHECK_ERRORS:
                codecs.lookup_error(errors)

        self._buffer = buffer
        self._decoded_chars = ''  # buffer for text returned from decoder
        self._decoded_chars_used = 0  # offset into _decoded_chars for read()
        self._snapshot = Nic  # info for reconstructing decoder state
        self._seekable = self._telling = self.buffer.seekable()
        self._has_read1 = ma_atrybut(self.buffer, 'read1')
        self._configure(encoding, errors, newline,
                        line_buffering, write_through)

    definiuj _check_newline(self, newline):
        jeśli newline jest nie Nic oraz nie jest_instancją(newline, tekst):
            podnieś BłądTypu("niedozwolony typ nowej linii: %r" % (rodzaj(newline),))
        jeśli newline nie wewnątrz (Nic, "", "\n", "\r", "\r\n"):
            podnieś BłądWartości("niedozwolona wartość nowej linii: %r" % (newline,))

    definiuj _configure(self, encoding=Nic, errors=Nic, newline=Nic,
                   line_buffering=Fałsz, write_through=Fałsz):
        self._encoding = encoding
        self._errors = errors
        self._encoder = Nic
        self._decoder = Nic
        self._b2cratio = 0.0

        self._readuniversal = nie newline
        self._readtranslate = newline jest Nic
        self._readnl = newline
        self._writetranslate = newline != ''
        self._writenl = newline albo os.linesep

        self._line_buffering = line_buffering
        self._write_through = write_through

        # don't write a BOM in the middle of a file
        jeśli self._seekable oraz self.writable():
            position = self.buffer.tell()
            jeśli position != 0:
                spróbuj:
                    self._get_encoder().setstate(0)
                wyjąwszy BłądWyszukiwania:
                    # Sometimes the encoder doesn't exist
                    pomiń

    # self._snapshot is either None, or a tuple (dec_flags, next_input)
    # where dec_flags is the second (integer) item of the decoder state
    # and next_input is the chunk of input bytes that comes next after the
    # snapshot point.  We use this to reconstruct decoder states in tell().

    # Naming convention:
    #   - "bytes_..." for integer variables that count input bytes
    #   - "chars_..." for integer variables that count decoded characters

    definiuj __repr__(self):
        result = "<{}.{}".format(self.__class__.__module__,
                                 self.__class__.__qualname__)
        spróbuj:
            name = self.name
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            result += " name={0!r}".format(name)
        spróbuj:
            mode = self.mode
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            result += " mode={0!r}".format(mode)
        zwróć result + " encoding={0!r}>".format(self.encoding)

    @właściwość
    definiuj encoding(self):
        zwróć self._encoding

    @właściwość
    definiuj errors(self):
        zwróć self._errors

    @właściwość
    definiuj line_buffering(self):
        zwróć self._line_buffering

    @właściwość
    definiuj write_through(self):
        zwróć self._write_through

    @właściwość
    definiuj buffer(self):
        zwróć self._buffer

    definiuj reconfigure(self, *,
                    encoding=Nic, errors=Nic, newline=Wielokropek,
                    line_buffering=Nic, write_through=Nic):
        """Reconfigure the text stream with new parameters.

        This also flushes the stream.
        """
        jeśli (self._decoder jest nie Nic
                oraz (encoding jest nie Nic albo errors jest nie Nic
                     albo newline jest nie Wielokropek)):
            podnieś UnsupportedOperation(
                "po pierwszym odczycie nie można ustawić kodowania ani newline strumienia")

        jeśli errors jest Nic:
            jeśli encoding jest Nic:
                errors = self._errors
            inaczej:
                errors = 'strict'
        albo_jeśli nie jest_instancją(errors, tekst):
            podnieś BłądTypu("nieprawidłowa obsługa błędów: %r" % errors)

        jeśli encoding jest Nic:
            encoding = self._encoding
        inaczej:
            jeśli nie jest_instancją(encoding, tekst):
                podnieś BłądTypu("nieprawidłowe kodowanie: %r" % encoding)
            jeśli encoding == "locale":
                encoding = self._get_locale_encoding()

        jeśli newline jest Wielokropek:
            newline = self._readnl
        self._check_newline(newline)

        jeśli line_buffering jest Nic:
            line_buffering = self.line_buffering
        jeśli write_through jest Nic:
            write_through = self.write_through

        self.flush()
        self._configure(encoding, errors, newline,
                        line_buffering, write_through)

    definiuj seekable(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku.")
        zwróć self._seekable

    definiuj readable(self):
        zwróć self.buffer.readable()

    definiuj writable(self):
        zwróć self.buffer.writable()

    definiuj flush(self):
        self.buffer.flush()
        self._telling = self._seekable

    definiuj close(self):
        jeśli self.buffer jest nie Nic oraz nie self.closed:
            spróbuj:
                self.flush()
            w_końcu:
                self.buffer.close()

    @właściwość
    definiuj closed(self):
        zwróć self.buffer.closed

    @właściwość
    definiuj name(self):
        zwróć self.buffer.name

    definiuj fileno(self):
        zwróć self.buffer.fileno()

    definiuj isatty(self):
        zwróć self.buffer.isatty()

    definiuj write(self, s):
        'Write data, where s is a str'
        jeśli self.closed:
            podnieś BłądWartości("zapis do zamkniętego pliku")
        jeśli nie jest_instancją(s, tekst):
            podnieś BłądTypu("nie można zapisać %s do strumienia tekstowego" %
                            s.__class__.__name__)
        length = długość(s)
        haslf = (self._writetranslate albo self._line_buffering) oraz "\n" wewnątrz s
        jeśli haslf oraz self._writetranslate oraz self._writenl != "\n":
            s = s.replace("\n", self._writenl)
        encoder = self._encoder albo self._get_encoder()
        # XXX What if we were just reading?
        b = encoder.encode(s)
        self.buffer.write(b)
        jeśli self._line_buffering oraz (haslf albo "\r" wewnątrz s):
            self.flush()
        jeśli self._snapshot jest nie Nic:
            self._set_decoded_chars('')
            self._snapshot = Nic
        jeśli self._decoder:
            self._decoder.reset()
        zwróć length

    definiuj _get_encoder(self):
        make_encoder = codecs.getincrementalencoder(self._encoding)
        self._encoder = make_encoder(self._errors)
        zwróć self._encoder

    definiuj _get_decoder(self):
        make_decoder = codecs.getincrementaldecoder(self._encoding)
        decoder = make_decoder(self._errors)
        jeśli self._readuniversal:
            decoder = IncrementalNewlineDecoder(decoder, self._readtranslate)
        self._decoder = decoder
        zwróć decoder

    # The following three methods implement an ADT for _decoded_chars.
    # Text returned from the decoder is buffered here until the client
    # requests it by calling our read() or readline() method.
    definiuj _set_decoded_chars(self, chars):
        """Set the _decoded_chars buffer."""
        self._decoded_chars = chars
        self._decoded_chars_used = 0

    definiuj _get_decoded_chars(self, n=Nic):
        """Advance into the _decoded_chars buffer."""
        offset = self._decoded_chars_used
        jeśli n jest Nic:
            chars = self._decoded_chars[offset:]
        inaczej:
            chars = self._decoded_chars[offset:offset + n]
        self._decoded_chars_used += długość(chars)
        zwróć chars

    definiuj _get_locale_encoding(self):
        spróbuj:
            importuj locale
        wyjąwszy BłądImportu:
            # Importing locale may fail if Python is being built
            zwróć "utf-8"
        inaczej:
            zwróć locale.getencoding()

    definiuj _rewind_decoded_chars(self, n):
        """Rewind the _decoded_chars buffer."""
        jeśli self._decoded_chars_used < n:
            podnieś BłądWarunku("przewinięcie decoded_chars poza granice")
        self._decoded_chars_used -= n

    definiuj _read_chunk(self):
        """
        Read and decode the next chunk of data from the BufferedReader.
        """

        # The return value is True unless EOF was reached.  The decoded
        # string is placed in self._decoded_chars (replacing its previous
        # value).  The entire input chunk is sent to the decoder, though
        # some of it may remain buffered in the decoder, yet to be
        # converted.

        jeśli self._decoder jest Nic:
            podnieś BłądWartości("brak dekodera")

        jeśli self._telling:
            # To prepare for tell(), we need to snapshot a point in the
            # file where the decoder's input buffer is empty.

            dec_buffer, dec_flags = self._decoder.getstate()
            # Given this, we know there was a valid snapshot point
            # len(dec_buffer) bytes ago with decoder state (b'', dec_flags).

        # Read a chunk, decode it, and put the result in self._decoded_chars.
        jeśli self._has_read1:
            input_chunk = self.buffer.read1(self._CHUNK_SIZE)
        inaczej:
            input_chunk = self.buffer.read(self._CHUNK_SIZE)
        eof = nie input_chunk
        decoded_chars = self._decoder.decode(input_chunk, eof)
        self._set_decoded_chars(decoded_chars)
        jeśli decoded_chars:
            self._b2cratio = długość(input_chunk) / długość(self._decoded_chars)
        inaczej:
            self._b2cratio = 0.0

        jeśli self._telling:
            # At the snapshot point, len(dec_buffer) bytes before the read,
            # the next input to be decoded is dec_buffer + input_chunk.
            self._snapshot = (dec_flags, dec_buffer + input_chunk)

        zwróć nie eof

    definiuj _pack_cookie(self, position, dec_flags=0,
                           bytes_to_feed=0, need_eof=Fałsz, chars_to_skip=0):
        # The meaning of a tell() cookie is: seek to position, set the
        # decoder flags to dec_flags, read bytes_to_feed bytes, feed them
        # into the decoder with need_eof as the EOF flag, then skip
        # chars_to_skip characters of the decoded result.  For most simple
        # decoders, tell() will often just give a byte offset in the file.
        zwróć (position | (dec_flags<<64) | (bytes_to_feed<<128) |
               (chars_to_skip<<192) | logiczna(need_eof)<<256)

    definiuj _unpack_cookie(self, bigint):
        rest, position = dziel_i_reszta(bigint, 1<<64)
        rest, dec_flags = dziel_i_reszta(rest, 1<<64)
        rest, bytes_to_feed = dziel_i_reszta(rest, 1<<64)
        need_eof, chars_to_skip = dziel_i_reszta(rest, 1<<64)
        zwróć position, dec_flags, bytes_to_feed, logiczna(need_eof), chars_to_skip

    definiuj tell(self):
        jeśli nie self._seekable:
            podnieś UnsupportedOperation("strumień bazowy nie jest pozycjonowalny")
        jeśli nie self._telling:
            podnieś BłądSystemuOperacyjnego("określanie pozycji wyłączone przez wywołanie next()")
        self.flush()
        position = self.buffer.tell()
        decoder = self._decoder
        jeśli decoder jest Nic albo self._snapshot jest Nic:
            jeśli self._decoded_chars:
                # This should never happen.
                podnieś BłądWarunku("jest oczekujący zdekodowany tekst")
            zwróć position

        # Skip backward to the snapshot point (see _read_chunk).
        dec_flags, next_input = self._snapshot
        position -= długość(next_input)

        # How many decoded characters have been used up since the snapshot?
        chars_to_skip = self._decoded_chars_used
        jeśli chars_to_skip == 0:
            # We haven't moved from the snapshot point.
            zwróć self._pack_cookie(position, dec_flags)

        # Starting from the snapshot position, we will walk the decoder
        # forward until it gives us enough decoded characters.
        saved_state = decoder.getstate()
        spróbuj:
            # Fast search for an acceptable start point, close to our
            # current pos.
            # Rationale: calling decoder.decode() has a large overhead
            # regardless of chunk size; we want the number of such calls to
            # be O(1) in most situations (common decoders, sensible input).
            # Actually, it will be exactly 1 for fixed-size codecs (all
            # 8-bit codecs, also UTF-16 and UTF-32).
            skip_estimate = self._b2cratio * chars_to_skip
            jeśli 0 <= skip_estimate <= długość(next_input):
                skip_bytes = liczba_całkowita(skip_estimate)
            inaczej:
                skip_bytes = 0
            skip_back = 1
            dopóki skip_bytes > 0:
                decoder.setstate((b'', dec_flags))
                # Decode up to temptative start point
                n = długość(decoder.decode(next_input[:skip_bytes]))
                jeśli n <= chars_to_skip:
                    b, d = decoder.getstate()
                    jeśli nie b:
                        # Before pos and no bytes buffered in decoder => OK
                        dec_flags = d
                        chars_to_skip -= n
                        przerwij
                    # Skip back by buffered amount and reset heuristic
                    skip_bytes -= długość(b)
                    skip_back = 1
                inaczej:
                    # We're too far ahead, skip back a bit
                    skip_bytes -= skip_back
                    skip_back = skip_back * 2
            inaczej:
                skip_bytes = 0
                decoder.setstate((b'', dec_flags))

            # Note our initial start point.
            start_pos = position + skip_bytes
            start_flags = dec_flags
            jeśli chars_to_skip == 0:
                # We haven't moved from the start point.
                zwróć self._pack_cookie(start_pos, start_flags)

            # Feed the decoder one byte at a time.  As we go, note the
            # nearest "safe start point" before the current location
            # (a point where the decoder has nothing buffered, so seek()
            # can safely start from there and advance to this location).
            bytes_fed = 0
            need_eof = Fałsz
            # Chars decoded since `start_pos`
            chars_decoded = 0
            dla i wewnątrz zakres(skip_bytes, długość(next_input)):
                bytes_fed += 1
                chars_decoded += długość(decoder.decode(next_input[i:i+1]))
                dec_buffer, dec_flags = decoder.getstate()
                jeśli nie dec_buffer oraz chars_decoded <= chars_to_skip:
                    # Decoder buffer is empty, so this is a safe start point.
                    start_pos += bytes_fed
                    chars_to_skip -= chars_decoded
                    start_flags, bytes_fed, chars_decoded = dec_flags, 0, 0
                jeśli chars_decoded >= chars_to_skip:
                    przerwij
            inaczej:
                # We didn't get enough decoded data; signal EOF to get more.
                chars_decoded += długość(decoder.decode(b'', final=Prawda))
                need_eof = Prawda
                jeśli chars_decoded < chars_to_skip:
                    podnieś BłądSystemuOperacyjnego("nie można odtworzyć logicznej pozycji pliku")

            # The returned cookie corresponds to the last safe start point.
            zwróć self._pack_cookie(
                start_pos, start_flags, bytes_fed, need_eof, chars_to_skip)
        w_końcu:
            decoder.setstate(saved_state)

    definiuj truncate(self, pos=Nic):
        self.flush()
        jeśli pos jest Nic:
            pos = self.tell()
        zwróć self.buffer.truncate(pos)

    definiuj detach(self):
        jeśli self.buffer jest Nic:
            podnieś BłądWartości("bufor jest już odłączony")
        self.flush()
        buffer = self._buffer
        self._buffer = Nic
        zwróć buffer

    definiuj seek(self, cookie, whence=0):
        definiuj _reset_encoder(position):
            """Reset the encoder (merely useful for proper BOM handling)"""
            spróbuj:
                encoder = self._encoder albo self._get_encoder()
            wyjąwszy BłądWyszukiwania:
                # Sometimes the encoder doesn't exist
                pomiń
            inaczej:
                jeśli position != 0:
                    encoder.setstate(0)
                inaczej:
                    encoder.reset()

        jeśli self.closed:
            podnieś BłądWartości("tell na zamkniętym pliku")
        jeśli nie self._seekable:
            podnieś UnsupportedOperation("strumień bazowy nie jest pozycjonowalny")
        jeśli whence == SEEK_CUR:
            jeśli cookie != 0:
                podnieś UnsupportedOperation("nie można wykonywać niezerowych pozycjonowań względem bieżącej pozycji")
            # Seeking to the current position should attempt to
            # sync the underlying buffer with the current position.
            whence = 0
            cookie = self.tell()
        albo_jeśli whence == SEEK_END:
            jeśli cookie != 0:
                podnieś UnsupportedOperation("nie można wykonywać niezerowych pozycjonowań względem końca")
            self.flush()
            position = self.buffer.seek(0, whence)
            self._set_decoded_chars('')
            self._snapshot = Nic
            jeśli self._decoder:
                self._decoder.reset()
            _reset_encoder(position)
            zwróć position
        jeśli whence != 0:
            podnieś BłądWartości("nieobsługiwane whence (%r)" % (whence,))
        jeśli cookie < 0:
            podnieś BłądWartości("ujemna pozycja przewijania %r" % (cookie,))
        self.flush()

        # The strategy of seek() is to go back to the safe start point
        # and replay the effect of read(chars_to_skip) from there.
        start_pos, dec_flags, bytes_to_feed, need_eof, chars_to_skip = \
            self._unpack_cookie(cookie)

        # Seek back to the safe start point.
        self.buffer.seek(start_pos)
        self._set_decoded_chars('')
        self._snapshot = Nic

        # Restore the decoder to its state from the safe start point.
        jeśli cookie == 0 oraz self._decoder:
            self._decoder.reset()
        albo_jeśli self._decoder albo dec_flags albo chars_to_skip:
            self._decoder = self._decoder albo self._get_decoder()
            self._decoder.setstate((b'', dec_flags))
            self._snapshot = (dec_flags, b'')

        jeśli chars_to_skip:
            # Just like _read_chunk, feed the decoder and save a snapshot.
            input_chunk = self.buffer.read(bytes_to_feed)
            self._set_decoded_chars(
                self._decoder.decode(input_chunk, need_eof))
            self._snapshot = (dec_flags, input_chunk)

            # Skip chars_to_skip of the decoded characters.
            jeśli długość(self._decoded_chars) < chars_to_skip:
                podnieś BłądSystemuOperacyjnego("nie można przywrócić logicznej pozycji pliku")
            self._decoded_chars_used = chars_to_skip

        _reset_encoder(cookie)
        zwróć cookie

    definiuj read(self, size=Nic):
        self._checkReadable()
        jeśli size jest Nic:
            size = -1
        inaczej:
            spróbuj:
                size_index = size.__index__
            wyjąwszy BłądAtrybutu:
                podnieś BłądTypu(f"{size!r} nie jest liczbą całkowitą")
            inaczej:
                size = size_index()
        decoder = self._decoder albo self._get_decoder()
        jeśli size < 0:
            chunk = self.buffer.read()
            jeśli chunk jest Nic:
                podnieś BłądBlokującegoWejściaWyjścia("odczyt zwrócił None.")
            # Read everything.
            result = (self._get_decoded_chars() +
                      decoder.decode(chunk, final=Prawda))
            jeśli self._snapshot jest nie Nic:
                self._set_decoded_chars('')
                self._snapshot = Nic
            zwróć result
        inaczej:
            # Keep reading chunks until we have size characters to return.
            eof = Fałsz
            result = self._get_decoded_chars(size)
            dopóki długość(result) < size oraz nie eof:
                eof = nie self._read_chunk()
                result += self._get_decoded_chars(size - długość(result))
            zwróć result

    definiuj __next__(self):
        self._telling = Fałsz
        line = self.readline()
        jeśli nie line:
            self._snapshot = Nic
            self._telling = self._seekable
            podnieś ZatrzymanieIteracji
        zwróć line

    definiuj readline(self, size=Nic):
        jeśli self.closed:
            podnieś BłądWartości("odczyt z zamkniętego pliku")
        jeśli size jest Nic:
            size = -1
        inaczej:
            spróbuj:
                size_index = size.__index__
            wyjąwszy BłądAtrybutu:
                podnieś BłądTypu(f"{size!r} nie jest liczbą całkowitą")
            inaczej:
                size = size_index()

        # Grab all the decoded text (we will rewind any extra bits later).
        line = self._get_decoded_chars()

        start = 0
        # Make the decoder if it doesn't already exist.
        jeśli nie self._decoder:
            self._get_decoder()

        pos = endpos = Nic
        dopóki Prawda:
            jeśli self._readtranslate:
                # Newlines are already translated, only search for \n
                pos = line.find('\n', start)
                jeśli pos >= 0:
                    endpos = pos + 1
                    przerwij
                inaczej:
                    start = długość(line)

            albo_jeśli self._readuniversal:
                # Universal newline search. Find any of \r, \r\n, \n
                # The decoder ensures that \r\n are not split in two pieces

                # In C we'd look for these in parallel of course.
                nlpos = line.find("\n", start)
                crpos = line.find("\r", start)
                jeśli crpos == -1:
                    jeśli nlpos == -1:
                        # Nothing found
                        start = długość(line)
                    inaczej:
                        # Found \n
                        endpos = nlpos + 1
                        przerwij
                albo_jeśli nlpos == -1:
                    # Found lone \r
                    endpos = crpos + 1
                    przerwij
                albo_jeśli nlpos < crpos:
                    # Found \n
                    endpos = nlpos + 1
                    przerwij
                albo_jeśli nlpos == crpos + 1:
                    # Found \r\n
                    endpos = crpos + 2
                    przerwij
                inaczej:
                    # Found \r
                    endpos = crpos + 1
                    przerwij
            inaczej:
                # non-universal
                pos = line.find(self._readnl)
                jeśli pos >= 0:
                    endpos = pos + długość(self._readnl)
                    przerwij

            jeśli size >= 0 oraz długość(line) >= size:
                endpos = size  # reached length size
                przerwij

            # No line ending seen yet - get more data'
            dopóki self._read_chunk():
                jeśli self._decoded_chars:
                    przerwij
            jeśli self._decoded_chars:
                line += self._get_decoded_chars()
            inaczej:
                # end of file
                self._set_decoded_chars('')
                self._snapshot = Nic
                zwróć line

        jeśli size >= 0 oraz endpos > size:
            endpos = size  # don't exceed size

        # Rewind _decoded_chars to just after the line ending we found.
        self._rewind_decoded_chars(długość(line) - endpos)
        zwróć line[:endpos]

    @właściwość
    definiuj newlines(self):
        zwróć self._decoder.newlines jeśli self._decoder inaczej Nic

    definiuj _dealloc_warn(self, source):
        jeśli dealloc_warn := pobierz_atrybut(self.buffer, "_dealloc_warn", Nic):
            dealloc_warn(source)


klasa StringIO(TextIOWrapper):
    """Text I/O implementation using an in-memory buffer.

    The initial_value argument sets the value of object.  The newline
    argument is like the one of TextIOWrapper's constructor.
    """

    definiuj __init__(self, initial_value="", newline="\n"):
        nadklasa(StringIO, self).__init__(BytesIO(),
                                       encoding="utf-8",
                                       errors="surrogatepass",
                                       newline=newline)
        # Issue #5645: make universal newlines semantics the same as in the
        # C version, even under Windows.
        jeśli newline jest Nic:
            self._writetranslate = Fałsz
        jeśli initial_value jest nie Nic:
            jeśli nie jest_instancją(initial_value, tekst):
                podnieś BłądTypu("initial_value musi być tekstem albo None, nie {0}"
                                .format(rodzaj(initial_value).__name__))
            self.write(initial_value)
            self.seek(0)

    definiuj getvalue(self):
        self.flush()
        decoder = self._decoder albo self._get_decoder()
        old_state = decoder.getstate()
        decoder.reset()
        spróbuj:
            zwróć decoder.decode(self.buffer.getvalue(), final=Prawda)
        w_końcu:
            decoder.setstate(old_state)

    definiuj __repr__(self):
        # TextIOWrapper tells the encoding in its repr. In StringIO,
        # that's an implementation detail.
        zwróć obiekt.__repr__(self)

    @właściwość
    definiuj errors(self):
        zwróć Nic

    @właściwość
    definiuj encoding(self):
        zwróć Nic

    definiuj detach(self):
        # This doesn't make sense on StringIO.
        self._unsupported("detach")
