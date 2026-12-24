"""Interface to the libbzip2 compression library.

This module provides a file interface, classes for incremental
(de)compression, and functions for one-shot (de)compression.
"""

__all__ = ["BZ2File", "BZ2Compressor", "BZ2Decompressor",
           "open", "compress", "decompress"]

__author__ = "Nadeem Vawda <nadeem.vawda@gmail.com>"

od builtins importuj otwórz jako _builtin_open
od compression._common importuj _streams
importuj io
importuj os

od _bz2 importuj BZ2Compressor, BZ2Decompressor


# Value 0 no longer used
_MODE_READ     = 1
# Value 2 no longer used
_MODE_WRITE    = 3

# Every bzip2 stream starts with one of these, "BZh" and the block size.
_STREAM_MAGIC = (b'BZh1', b'BZh2', b'BZh3', b'BZh4', b'BZh5', b'BZh6', b'BZh7', b'BZh8', b'BZh9')


klasa BZ2File(_streams.BaseStream):

    """A file object providing transparent bzip2 (de)compression.

    A BZ2File can act as a wrapper for an existing file object, or refer
    directly to a named file on disk.

    Note that BZ2File provides a *binary* file interface - data read is
    returned as bytes, and data to be written should be given as bytes.
    """

    definiuj __init__(self, filename, mode="r", *, compresslevel=9):
        """Open a bzip2-compressed file.

        If filename is a str, bytes, or PathLike object, it gives the
        name of the file to be opened. Otherwise, it should be a file
        object, which will be used to read or write the compressed data.

        mode can be 'r' for reading (default), 'w' for (over)writing,
        'x' for creating exclusively, or 'a' for appending. These can
        equivalently be given as 'rb', 'wb', 'xb', and 'ab'.

        If mode is 'w', 'x' or 'a', compresslevel can be a number between 1
        and 9 specifying the level of compression: 1 produces the least
        compression, and 9 (default) produces the most compression.

        If mode is 'r', the input file may be the concatenation of
        multiple compressed streams.
        """
        self._fp = Nic
        self._closefp = Fałsz
        self._mode = Nic

        jeśli nie (1 <= compresslevel <= 9):
            podnieś BłądWartości("compresslevel musi być między 1 a 9")

        jeśli mode wewnątrz ("", "r", "rb"):
            mode = "rb"
            mode_code = _MODE_READ
        albo_jeśli mode wewnątrz ("w", "wb"):
            mode = "wb"
            mode_code = _MODE_WRITE
            self._compressor = BZ2Compressor(compresslevel)
        albo_jeśli mode wewnątrz ("x", "xb"):
            mode = "xb"
            mode_code = _MODE_WRITE
            self._compressor = BZ2Compressor(compresslevel)
        albo_jeśli mode wewnątrz ("a", "ab"):
            mode = "ab"
            mode_code = _MODE_WRITE
            self._compressor = BZ2Compressor(compresslevel)
        inaczej:
            podnieś BłądWartości("Nieprawidłowy tryb: %r" % (mode,))

        jeśli jest_instancją(filename, (tekst, bajty, os.PathLike)):
            self._fp = _builtin_open(filename, mode)
            self._closefp = Prawda
            self._mode = mode_code
        albo_jeśli ma_atrybut(filename, "read") albo ma_atrybut(filename, "write"):
            self._fp = filename
            self._mode = mode_code
        inaczej:
            podnieś BłądTypu("filename musi być tekstem, bajtami, plikiem albo obiektem PathLike")

        jeśli self._mode == _MODE_READ:
            raw = _streams.DecompressReader(self._fp,
                BZ2Decompressor, trailing_error=BłądSystemuOperacyjnego,
                stream_magic=_STREAM_MAGIC)
            self._buffer = io.BufferedReader(raw)
        inaczej:
            self._pos = 0

    definiuj close(self):
        """Flush and close the file.

        May be called more than once without error. Once the file is
        closed, any other operation on it will raise a ValueError.
        """
        jeśli self.closed:
            zwróć
        spróbuj:
            jeśli self._mode == _MODE_READ:
                self._buffer.close()
            albo_jeśli self._mode == _MODE_WRITE:
                self._fp.write(self._compressor.flush())
                self._compressor = Nic
        w_końcu:
            spróbuj:
                jeśli self._closefp:
                    self._fp.close()
            w_końcu:
                self._fp = Nic
                self._closefp = Fałsz
                self._buffer = Nic

    @właściwość
    definiuj closed(self):
        """True if this file is closed."""
        zwróć self._fp jest Nic

    @właściwość
    definiuj name(self):
        self._check_not_closed()
        zwróć self._fp.name

    @właściwość
    definiuj mode(self):
        zwróć 'wb' jeśli self._mode == _MODE_WRITE inaczej 'rb'

    definiuj fileno(self):
        """Return the file descriptor for the underlying file."""
        self._check_not_closed()
        zwróć self._fp.fileno()

    definiuj seekable(self):
        """Return whether the file supports seeking."""
        zwróć self.readable() oraz self._buffer.seekable()

    definiuj readable(self):
        """Return whether the file was opened for reading."""
        self._check_not_closed()
        zwróć self._mode == _MODE_READ

    definiuj writable(self):
        """Return whether the file was opened for writing."""
        self._check_not_closed()
        zwróć self._mode == _MODE_WRITE

    definiuj peek(self, n=0):
        """Return buffered data without advancing the file position.

        Always returns at least one byte of data, unless at EOF.
        The exact number of bytes returned is unspecified.
        """
        self._check_can_read()
        # Relies on the undocumented fact that BufferedReader.peek()
        # always returns at least one byte (except at EOF), independent
        # of the value of n
        zwróć self._buffer.peek(n)

    definiuj read(self, size=-1):
        """Read up to size uncompressed bytes from the file.

        If size is negative or omitted, read until EOF is reached.
        Returns b'' if the file is already at EOF.
        """
        self._check_can_read()
        zwróć self._buffer.read(size)

    definiuj read1(self, size=-1):
        """Read up to size uncompressed bytes, while trying to avoid
        making multiple reads from the underlying stream. Reads up to a
        buffer's worth of data if size is negative.

        Returns b'' if the file is at EOF.
        """
        self._check_can_read()
        jeśli size < 0:
            size = io.DEFAULT_BUFFER_SIZE
        zwróć self._buffer.read1(size)

    definiuj readinto(self, b):
        """Read bytes into b.

        Returns the number of bytes read (0 for EOF).
        """
        self._check_can_read()
        zwróć self._buffer.readinto(b)

    definiuj readline(self, size=-1):
        """Read a line of uncompressed bytes from the file.

        The terminating newline (if present) is retained. If size is
        non-negative, no more than size bytes will be read (in which
        case the line may be incomplete). Returns b'' if already at EOF.
        """
        jeśli nie jest_instancją(size, liczba_całkowita):
            jeśli nie ma_atrybut(size, "__index__"):
                podnieś BłądTypu("Oczekiwano argumentu całkowitego")
            size = size.__index__()
        self._check_can_read()
        zwróć self._buffer.readline(size)

    definiuj readlines(self, size=-1):
        """Read a list of lines of uncompressed bytes from the file.

        size can be specified to control the number of lines read: no
        further lines will be read once the total size of the lines read
        so far equals or exceeds size.
        """
        jeśli nie jest_instancją(size, liczba_całkowita):
            jeśli nie ma_atrybut(size, "__index__"):
                podnieś BłądTypu("Oczekiwano argumentu całkowitego")
            size = size.__index__()
        self._check_can_read()
        zwróć self._buffer.readlines(size)

    definiuj write(self, data):
        """Write a byte string to the file.

        Returns the number of uncompressed bytes written, which is
        always the length of data in bytes. Note that due to buffering,
        the file on disk may not reflect the data written until close()
        is called.
        """
        self._check_can_write()
        jeśli jest_instancją(data, (bajty, tablica_bajtów)):
            length = długość(data)
        inaczej:
            # accept any data that supports the buffer protocol
            data = widok_pamięci(data)
            length = data.nbytes

        compressed = self._compressor.compress(data)
        self._fp.write(compressed)
        self._pos += length
        zwróć length

    definiuj writelines(self, seq):
        """Write a sequence of byte strings to the file.

        Returns the number of uncompressed bytes written.
        seq can be any iterable yielding byte strings.

        Line separators are not added between the written byte strings.
        """
        zwróć _streams.BaseStream.writelines(self, seq)

    definiuj seek(self, offset, whence=io.SEEK_SET):
        """Change the file position.

        The new position is specified by offset, relative to the
        position indicated by whence. Values for whence are:

            0: start of stream (default); offset must not be negative
            1: current stream position
            2: end of stream; offset must not be positive

        Returns the new file position.

        Note that seeking is emulated, so depending on the parameters,
        this operation may be extremely slow.
        """
        self._check_can_seek()
        zwróć self._buffer.seek(offset, whence)

    definiuj tell(self):
        """Return the current file position."""
        self._check_not_closed()
        jeśli self._mode == _MODE_READ:
            zwróć self._buffer.tell()
        zwróć self._pos


definiuj open(filename, mode="rb", compresslevel=9,
         encoding=Nic, errors=Nic, newline=Nic):
    """Open a bzip2-compressed file in binary or text mode.

    The filename argument can be an actual filename (a str, bytes, or
    PathLike object), or an existing file object to read from or write
    to.

    The mode argument can be "r", "rb", "w", "wb", "x", "xb", "a" or
    "ab" for binary mode, or "rt", "wt", "xt" or "at" for text mode.
    The default mode is "rb", and the default compresslevel is 9.

    For binary mode, this function is equivalent to the BZ2File
    constructor: BZ2File(filename, mode, compresslevel). In this case,
    the encoding, errors and newline arguments must not be provided.

    For text mode, a BZ2File object is created, and wrapped in an
    io.TextIOWrapper instance with the specified encoding, error
    handling behavior, and line ending(s).

    """
    jeśli "t" wewnątrz mode:
        jeśli "b" wewnątrz mode:
            podnieś BłądWartości("Nieprawidłowy tryb: %r" % (mode,))
    inaczej:
        jeśli encoding jest nie Nic:
            podnieś BłądWartości("Argument 'encoding' nie jest obsługiwany w trybie binarnym")
        jeśli errors jest nie Nic:
            podnieś BłądWartości("Argument 'errors' nie jest obsługiwany w trybie binarnym")
        jeśli newline jest nie Nic:
            podnieś BłądWartości("Argument 'newline' nie jest obsługiwany w trybie binarnym")

    bz_mode = mode.replace("t", "")
    binary_file = BZ2File(filename, bz_mode, compresslevel=compresslevel)

    jeśli "t" wewnątrz mode:
        encoding = io.text_encoding(encoding)
        zwróć io.TextIOWrapper(binary_file, encoding, errors, newline)
    inaczej:
        zwróć binary_file


definiuj compress(data, compresslevel=9):
    """Compress a block of data.

    compresslevel, if given, must be a number between 1 and 9.

    For incremental compression, use a BZ2Compressor object instead.
    """
    comp = BZ2Compressor(compresslevel)
    zwróć comp.compress(data) + comp.flush()


definiuj decompress(data):
    """Decompress a block of data.

    For incremental decompression, use a BZ2Decompressor object instead.
    """
    jeśli nie data:
        zwróć b""
    zwróć _streams._decompress_all(data, BZ2Decompressor, BłądSystemuOperacyjnego,
                                    stream_magic=_STREAM_MAGIC,
                                    truncated_error=BłądWartości)
