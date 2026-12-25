"""Functions that read and write gzipped files.

The user of the file doesn't have to worry about the compression,
but random access is not allowed."""

# based on Andrew Kuchling's minigzip.py distributed with the zlib module

importuj builtins
importuj io
importuj os
importuj struct
importuj sys
importuj time
importuj weakref
importuj zlib
od compression._common importuj _streams

__all__ = ["BadGzipFile", "GzipFile", "open", "compress", "decompress"]

FTEXT, FHCRC, FEXTRA, FNAME, FCOMMENT = 1, 2, 4, 8, 16

READ = 'rb'
WRITE = 'wb'

_COMPRESS_LEVEL_FAST = 1
_COMPRESS_LEVEL_TRADEOFF = 6
_COMPRESS_LEVEL_BEST = 9

READ_BUFFER_SIZE = 128 * 1024
_WRITE_BUFFER_SIZE = 4 * io.DEFAULT_BUFFER_SIZE


definiuj open(filename, mode="rb", compresslevel=_COMPRESS_LEVEL_TRADEOFF,
         encoding=Nic, errors=Nic, newline=Nic):
    """Open a gzip-compressed file in binary or text mode.

    The filename argument can be an actual filename (a str or bytes object),
    or an existing file object to read from or write to.

    The mode argument can be "r", "rb", "w", "wb", "x", "xb", "a" or "ab"
    for binary mode, or "rt", "wt", "xt" or "at" for text mode.  The default
    mode is "rb", and the default compresslevel is 6.

    For binary mode, this function is equivalent to the GzipFile
    constructor: GzipFile(filename, mode, compresslevel).  In this case,
    the encoding, errors and newline arguments must not be provided.

    For text mode, a GzipFile object is created, and wrapped in an
    io.TextIOWrapper instance with the specified encoding, error handling
    behavior, and line ending(s).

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

    gz_mode = mode.replace("t", "")
    jeśli jest_instancją(filename, (tekst, bajty, os.PathLike)):
        binary_file = GzipFile(filename, gz_mode, compresslevel)
    albo_jeśli ma_atrybut(filename, "read") albo ma_atrybut(filename, "write"):
        binary_file = GzipFile(Nic, gz_mode, compresslevel, filename)
    inaczej:
        podnieś BłądTypu("filename musi być obiektem str albo bytes, albo plikiem")

    jeśli "t" wewnątrz mode:
        encoding = io.text_encoding(encoding)
        zwróć io.TextIOWrapper(binary_file, encoding, errors, newline)
    inaczej:
        zwróć binary_file

definiuj write32u(output, value):
    # The L format writes the bit pattern correctly whether signed
    # or unsigned.
    output.write(struct.pack("<L", value))

klasa _PaddedFile:
    """Minimal read-only file object that prepends a string to the contents
    of an actual file. Shouldn't be used outside of gzip.py, as it lacks
    essential functionality."""

    definiuj __init__(self, f, prepend=b''):
        self._buffer = prepend
        self._length = długość(prepend)
        self.file = f
        self._read = 0

    definiuj read(self, size):
        jeśli self._read jest Nic:
            zwróć self.file.read(size)
        jeśli self._read + size <= self._length:
            read = self._read
            self._read += size
            zwróć self._buffer[read:self._read]
        inaczej:
            read = self._read
            self._read = Nic
            zwróć self._buffer[read:] + \
                   self.file.read(size-self._length+read)

    definiuj prepend(self, prepend=b''):
        jeśli self._read jest Nic:
            self._buffer = prepend
        inaczej:  # Assume data was read since the last prepend() call
            self._read -= długość(prepend)
            zwróć
        self._length = długość(self._buffer)
        self._read = 0

    definiuj seek(self, off):
        self._read = Nic
        self._buffer = Nic
        zwróć self.file.seek(off)

    definiuj seekable(self):
        zwróć Prawda  # Allows fast-forwarding even in unseekable streams


klasa BadGzipFile(BłądSystemuOperacyjnego):
    """Exception raised in some cases for invalid gzip files."""


klasa _WriteBufferStream(io.RawIOBase):
    """Minimal object to pass WriteBuffer flushes into GzipFile"""
    definiuj __init__(self, gzip_file):
        self.gzip_file = weakref.ref(gzip_file)

    definiuj write(self, data):
        gzip_file = self.gzip_file()
        jeśli gzip_file jest Nic:
            podnieś BłądWykonania("utracono gzip_file")
        zwróć gzip_file._write_raw(data)

    definiuj seekable(self):
        zwróć Fałsz

    definiuj writable(self):
        zwróć Prawda


klasa GzipFile(_streams.BaseStream):
    """The GzipFile class simulates most of the methods of a file object with
    the exception of the truncate() method.

    This class only supports opening files in binary mode.  If you need to
    open a compressed file in text mode, use the gzip.open() function.

    """

    # Overridden with internal file object to be closed, if only a filename
    # is passed in
    myfileobj = Nic

    definiuj __init__(self, filename=Nic, mode=Nic,
                 compresslevel=_COMPRESS_LEVEL_TRADEOFF, fileobj=Nic, mtime=Nic):
        """Constructor for the GzipFile class.

        At least one of fileobj and filename must be given a
        non-trivial value.

        The new class instance is based on fileobj, which can be a regular
        file, an io.BytesIO object, or any other object which simulates
        a file.  It defaults to None, in which case filename is opened to
        provide a file object.

        When fileobj is not None, the filename argument is only used to be
        included in the gzip file header, which may include the original
        filename of the uncompressed file.  It defaults to the filename of
        fileobj, if discernible; otherwise, it defaults to the empty string,
        and in this case the original filename is not included in the
        header.

        The mode argument can be any of 'r', 'rb', 'a', 'ab', 'w', 'wb',
        'x', or 'xb' depending on whether the file will be read or written.
        The default is the mode of fileobj if discernible; otherwise, the
        default is 'rb'.  A mode of 'r' is equivalent to one of 'rb', and
        similarly for 'w' and 'wb', 'a' and 'ab', and 'x' and 'xb'.

        The compresslevel argument is an integer from 0 to 9 controlling
        the level of compression; 1 is fastest and produces the least
        compression, and 9 is slowest and produces the most compression.
        0 is no compression at all. The default is 6.

        The optional mtime argument is the timestamp requested by gzip.
        The time is in Unix format, i.e., seconds since 00:00:00 UTC,
        January 1, 1970.  Set mtime to 0 to generate a compressed stream
        that does not depend on creation time.  If mtime is omitted or None,
        the current time is used.  If the resulting mtime is outside the
        range 0 to 2**32-1, then the value 0 is used instead.

        """

        # Ensure attributes exist at __del__
        self.mode = Nic
        self.fileobj = Nic
        self._buffer = Nic

        jeśli mode oraz ('t' wewnątrz mode albo 'U' wewnątrz mode):
            podnieś BłądWartości("nieprawidłowy tryb: {!r}".format(mode))
        jeśli mode oraz 'b' nie wewnątrz mode:
            mode += 'b'

        spróbuj:
            jeśli fileobj jest Nic:
                fileobj = self.myfileobj = builtins.otwórz(filename, mode albo 'rb')
            jeśli filename jest Nic:
                filename = pobierz_atrybut(fileobj, 'name', '')
                jeśli nie jest_instancją(filename, (tekst, bajty)):
                    filename = ''
            inaczej:
                filename = os.fspath(filename)
            origmode = mode
            jeśli mode jest Nic:
                mode = pobierz_atrybut(fileobj, 'mode', 'rb')


            jeśli mode.startswith('r'):
                self.mode = READ
                raw = _GzipReader(fileobj)
                self._buffer = io.BufferedReader(raw)
                self.name = filename

            albo_jeśli mode.startswith(('w', 'a', 'x')):
                jeśli origmode jest Nic:
                    importuj warnings
                    warnings.warn(
                        "GzipFile was opened for writing, but this will "
                        "change in future Python releases.  "
                        "Specify the mode argument for opening it for writing.",
                        OstrzeżenieOPrzyszłości, 2)
                self.mode = WRITE
                self._init_write(filename)
                self.compress = zlib.compressobj(compresslevel,
                                                 zlib.DEFLATED,
                                                 -zlib.MAX_WBITS,
                                                 zlib.DEF_MEM_LEVEL,
                                                 0)
                self._write_mtime = mtime
                self._buffer_size = _WRITE_BUFFER_SIZE
                self._buffer = io.BufferedWriter(_WriteBufferStream(self),
                                                 buffer_size=self._buffer_size)
            inaczej:
                podnieś BłądWartości("nieprawidłowy tryb: {!r}".format(mode))

            self.fileobj = fileobj

            jeśli self.mode == WRITE:
                self._write_gzip_header(compresslevel)
        wyjąwszy:
            # Avoid a ResourceWarning if the write fails,
            # eg read-only file or KeyboardInterrupt
            self._close()
            podnieś

    @właściwość
    definiuj mtime(self):
        """Last modification time read from stream, or None"""
        zwróć self._buffer.raw._last_mtime

    definiuj __repr__(self):
        s = reprezentacja(self.fileobj)
        zwróć '<gzip ' + s[1:-1] + ' ' + szesnastkowo(identyfikator(self)) + '>'

    definiuj _init_write(self, filename):
        self.name = filename
        self.crc = zlib.crc32(b"")
        self.size = 0
        self.offset = 0  # Current file offset for seek(), tell(), etc

    definiuj tell(self):
        self._check_not_closed()
        self._buffer.flush()
        zwróć nadklasa().tell()

    definiuj _write_gzip_header(self, compresslevel):
        self.fileobj.write(b'\037\213')             # magic header
        self.fileobj.write(b'\010')                 # compression method
        spróbuj:
            # RFC 1952 requires the FNAME field to be Latin-1. Do not
            # include filenames that cannot be represented that way.
            fname = os.path.basename(self.name)
            jeśli nie jest_instancją(fname, bajty):
                fname = fname.encode('latin-1')
            jeśli fname.endswith(b'.gz'):
                fname = fname[:-3]
        wyjąwszy BłądKodowaniaUnicode:
            fname = b''
        flags = 0
        jeśli fname:
            flags = FNAME
        self.fileobj.write(znak(flags).encode('latin-1'))
        mtime = self._write_mtime
        jeśli mtime jest Nic:
            mtime = time.time()
        jeśli nie 0 <= mtime < 2**32:
            mtime = 0
        write32u(self.fileobj, liczba_całkowita(mtime))
        jeśli compresslevel == _COMPRESS_LEVEL_BEST:
            xfl = b'\002'
        albo_jeśli compresslevel == _COMPRESS_LEVEL_FAST:
            xfl = b'\004'
        inaczej:
            xfl = b'\000'
        self.fileobj.write(xfl)
        self.fileobj.write(b'\377')
        jeśli fname:
            self.fileobj.write(fname + b'\000')

    definiuj write(self,data):
        self._check_not_closed()
        jeśli self.mode != WRITE:
            importuj errno
            podnieś BłądSystemuOperacyjnego(errno.EBADF, "write() na obiekcie GzipFile tylko do odczytu")

        jeśli self.fileobj jest Nic:
            podnieś BłądWartości("write() na zamkniętym obiekcie GzipFile")

        zwróć self._buffer.write(data)

    definiuj _write_raw(self, data):
        # Called by our self._buffer underlying WriteBufferStream.
        jeśli jest_instancją(data, (bajty, tablica_bajtów)):
            length = długość(data)
        inaczej:
            # accept any data that supports the buffer protocol
            data = widok_pamięci(data)
            length = data.nbytes

        jeśli length > 0:
            self.fileobj.write(self.compress.compress(data))
            self.size += length
            self.crc = zlib.crc32(data, self.crc)
            self.offset += length

        zwróć length

    definiuj _check_read(self, caller):
        jeśli self.mode != READ:
            importuj errno
            msg = f"{caller}() on write-only GzipFile object"
            podnieś BłądSystemuOperacyjnego(errno.EBADF, msg)

    definiuj read(self, size=-1):
        self._check_not_closed()
        self._check_read("read")
        zwróć self._buffer.read(size)

    definiuj read1(self, size=-1):
        """Implements BufferedIOBase.read1()

        Reads up to a buffer's worth of data if size is negative."""
        self._check_not_closed()
        self._check_read("read1")

        jeśli size < 0:
            size = io.DEFAULT_BUFFER_SIZE
        zwróć self._buffer.read1(size)

    definiuj readinto(self, b):
        self._check_not_closed()
        self._check_read("readinto")
        zwróć self._buffer.readinto(b)

    definiuj readinto1(self, b):
        self._check_not_closed()
        self._check_read("readinto1")
        zwróć self._buffer.readinto1(b)

    definiuj peek(self, n):
        self._check_not_closed()
        self._check_read("peek")
        zwróć self._buffer.peek(n)

    @właściwość
    definiuj closed(self):
        zwróć self.fileobj jest Nic

    definiuj close(self):
        fileobj = self.fileobj
        jeśli fileobj jest Nic:
            zwróć
        jeśli self._buffer jest Nic albo self._buffer.closed:
            zwróć
        spróbuj:
            jeśli self.mode == WRITE:
                self._buffer.flush()
                fileobj.write(self.compress.flush())
                write32u(fileobj, self.crc)
                # self.size may exceed 2 GiB, or even 4 GiB
                write32u(fileobj, self.size & 0xffffffff)
            albo_jeśli self.mode == READ:
                self._buffer.close()
        w_końcu:
            self._close()

    definiuj _close(self):
        self.fileobj = Nic
        myfileobj = self.myfileobj
        jeśli myfileobj jest nie Nic:
            self.myfileobj = Nic
            myfileobj.close()

    definiuj flush(self,zlib_mode=zlib.Z_SYNC_FLUSH):
        self._check_not_closed()
        jeśli self.mode == WRITE:
            self._buffer.flush()
            # Ensure the compressor's buffer is flushed
            self.fileobj.write(self.compress.flush(zlib_mode))
            self.fileobj.flush()

    definiuj fileno(self):
        """Invoke the underlying file object's fileno() method.

        This will raise AttributeError if the underlying file object
        doesn't support fileno().
        """
        zwróć self.fileobj.fileno()

    definiuj rewind(self):
        '''Return the uncompressed stream file position indicator to the
        beginning of the file'''
        jeśli self.mode != READ:
            podnieś BłądSystemuOperacyjnego("nie można przewijać do początku w trybie zapisu")
        self._buffer.seek(0)

    definiuj readable(self):
        zwróć self.mode == READ

    definiuj writable(self):
        zwróć self.mode == WRITE

    definiuj seekable(self):
        zwróć Prawda

    definiuj seek(self, offset, whence=io.SEEK_SET):
        jeśli self.mode == WRITE:
            self._check_not_closed()
            # Flush buffer to ensure validity of self.offset
            self._buffer.flush()
            jeśli whence != io.SEEK_SET:
                jeśli whence == io.SEEK_CUR:
                    offset = self.offset + offset
                inaczej:
                    podnieś BłądWartości('przewijanie od końca nie jest obsługiwane')
            jeśli offset < self.offset:
                podnieś BłądSystemuOperacyjnego('ujemne przewijanie w trybie zapisu')
            count = offset - self.offset
            chunk = b'\0' * self._buffer_size
            dla i wewnątrz zakres(count // self._buffer_size):
                self.write(chunk)
            self.write(b'\0' * (count % self._buffer_size))
        albo_jeśli self.mode == READ:
            self._check_not_closed()
            zwróć self._buffer.seek(offset, whence)

        zwróć self.offset

    definiuj readline(self, size=-1):
        self._check_not_closed()
        zwróć self._buffer.readline(size)

    definiuj __del__(self):
        jeśli self.mode == WRITE oraz nie self.closed:
            importuj warnings
            warnings.warn("unclosed GzipFile",
                          OstrzeżenieZasobów, source=self, stacklevel=2)

        nadklasa().__del__()

definiuj _read_exact(fp, n):
    '''Read exactly *n* bytes from `fp`

    This method is required because fp may be unbuffered,
    i.e. return short reads.
    '''
    data = fp.read(n)
    dopóki długość(data) < n:
        b = fp.read(n - długość(data))
        jeśli nie b:
            podnieś BłądKońcaPliku("Skompresowany plik zakończył się przed osiągnięciem znacznika końca strumienia")
        data += b
    zwróć data


definiuj _read_until_null(fp, crc=Nic):
    '''Read until the first encountered null byte in fp.
    If crc is not None, update and return the CRC.
    '''
    jeśli crc jest Nic:
        dopóki Prawda:
            s = fp.read(1)
            jeśli nie s albo s == b'\000':
                przerwij
    inaczej:
        dopóki Prawda:
            s = fp.read(1)
            crc = zlib.crc32(s, crc)
            jeśli nie s albo s == b'\000':
                przerwij
    zwróć crc


definiuj _read_gzip_header(fp):
    '''Read a gzip header from `fp` and progress to the end of the header.

    Returns last mtime if header was present or None otherwise.
    '''
    magic = fp.read(2)
    jeśli nie magic:
        zwróć Nic

    jeśli magic != b'\037\213':
        podnieś BadGzipFile('to nie jest plik gzip (%r)' % magic)
    base_header = _read_exact(fp, 8)
    (method, flag, last_mtime) = struct.unpack("<BBIxx", base_header)
    jeśli method != 8:
        podnieś BadGzipFile('nieznana metoda kompresji')

    # Most common cases are no flags (gzip.compress, zlib.compress) or only
    # FNAME set (GzipFile, gzip command line application). Exit early
    # in those cases.
    jeśli nie flag:
        zwróć last_mtime
    jeśli flag == FNAME:
        # Read and discard a null-terminated string containing the filename
        _read_until_null(fp)
        zwróć last_mtime

    # Processing for more complex flags. Save header parts for FHCRC checking.
    jeśli flag & FHCRC:
        crc = zlib.crc32(magic + base_header)
    inaczej:
        crc = Nic
    jeśli flag & FEXTRA:
        extra_len_bytes = _read_exact(fp, 2)
        extra_len, = struct.unpack("<H", extra_len_bytes)
        extra = _read_exact(fp, extra_len)
        jeśli crc jest nie Nic:
            crc = zlib.crc32(extra_len_bytes, crc)
            crc = zlib.crc32(extra, crc)
    jeśli flag & FNAME:
        crc = _read_until_null(fp, crc)
    jeśli flag & FCOMMENT:
        crc = _read_until_null(fp, crc)
    jeśli crc jest nie Nic:
        # Header CRC is the last 16 bits of a crc32.
        header_crc, = struct.unpack("<H", _read_exact(fp, 2))
        crc = crc & 0xFFFF
        jeśli header_crc != crc:
            podnieś BadGzipFile(f"Uszkodzony nagłówek gzip. Sumy kontrolne nie "
                              f"zgadzają się: {crc:04x} != {header_crc:04x}")
    zwróć last_mtime


klasa _GzipReader(_streams.DecompressReader):
    definiuj __init__(self, fp):
        nadklasa().__init__(_PaddedFile(fp), zlib._ZlibDecompressor,
                         wbits=-zlib.MAX_WBITS)
        # Set flag indicating start of a new member
        self._new_member = Prawda
        self._last_mtime = Nic

    definiuj _init_read(self):
        self._crc = zlib.crc32(b"")
        self._stream_size = 0  # Decompressed size of unconcatenated stream

    definiuj _read_gzip_header(self):
        last_mtime = _read_gzip_header(self._fp)
        jeśli last_mtime jest Nic:
            zwróć Fałsz
        self._last_mtime = last_mtime
        zwróć Prawda

    definiuj read(self, size=-1):
        jeśli size < 0:
            zwróć self.readall()
        # size=0 is special because decompress(max_length=0) is not supported
        jeśli nie size:
            zwróć b""

        # For certain input data, a single
        # call to decompress() may not return
        # any data. In this case, retry until we get some data or reach EOF.
        dopóki Prawda:
            jeśli self._decompressor.eof:
                # Ending case: we've come to the end of a member in the file,
                # so finish up this member, and read a new gzip header.
                # Check the CRC and file size, and set the flag so we read
                # a new member
                self._read_eof()
                self._new_member = Prawda
                self._decompressor = self._decomp_factory(
                    **self._decomp_args)

            jeśli self._new_member:
                # If the _new_member flag is set, we have to
                # jump to the next member, if there is one.
                self._init_read()
                jeśli nie self._read_gzip_header():
                    self._size = self._pos
                    zwróć b""
                self._new_member = Fałsz

            # Read a chunk of data from the file
            jeśli self._decompressor.needs_input:
                buf = self._fp.read(READ_BUFFER_SIZE)
            inaczej:
                buf = b""

            uncompress = self._decompressor.decompress(buf, size)
            jeśli self._decompressor.unused_data != b"":
                # Prepend the already read bytes to the fileobj so they can
                # be seen by _read_eof() and _read_gzip_header()
                self._fp.prepend(self._decompressor.unused_data)

            jeśli uncompress != b"":
                przerwij
            jeśli buf == b"":
                podnieś BłądKońcaPliku("Skompresowany plik zakończył się przed osiągnięciem znacznika końca strumienia")

        self._crc = zlib.crc32(uncompress, self._crc)
        self._stream_size += długość(uncompress)
        self._pos += długość(uncompress)
        zwróć uncompress

    definiuj _read_eof(self):
        # We've read to the end of the file
        # We check that the computed CRC and size of the
        # uncompressed data matches the stored values.  Note that the size
        # stored is the true file size mod 2**32.
        crc32, isize = struct.unpack("<II", _read_exact(self._fp, 8))
        jeśli crc32 != self._crc:
            podnieś BadGzipFile("Sprawdzenie CRC nie powiodło się %s != %s" % (szesnastkowo(crc32),
                                                             szesnastkowo(self._crc)))
        albo_jeśli isize != (self._stream_size & 0xffffffff):
            podnieś BadGzipFile("nieprawidłowa długość wytworzonych danych")

        # Gzip files can be padded with zeroes and still have archives.
        # Consume all zero bytes and set the file position to the first
        # non-zero byte. See http://www.gzip.org/#faq8
        c = b"\x00"
        dopóki c == b"\x00":
            c = self._fp.read(1)
        jeśli c:
            self._fp.prepend(c)

    definiuj _rewind(self):
        nadklasa()._rewind()
        self._new_member = Prawda


definiuj compress(data, compresslevel=_COMPRESS_LEVEL_TRADEOFF, *, mtime=0):
    """Compress data in one shot and return the compressed string.

    compresslevel sets the compression level in range of 0-9.
    mtime can be used to set the modification time.
    The modification time is set to 0 by default, for reproducibility.
    """
    # Wbits=31 automatically includes a gzip header and trailer.
    gzip_data = zlib.compress(data, level=compresslevel, wbits=31)
    jeśli mtime jest Nic:
        mtime = time.time()
    jeśli nie 0 <= mtime < 2**32:
        mtime = 0
    # Reuse gzip header created by zlib, replace mtime and OS byte for
    # consistency.
    header = struct.pack("<4sLBB", gzip_data, liczba_całkowita(mtime), gzip_data[8], 255)
    zwróć header + gzip_data[10:]


definiuj decompress(data):
    """Decompress a gzip compressed string in one shot.
    Return the decompressed string.
    """
    decompressed_members = []
    fp = io.BytesIO(data)
    # There is usually a single member: the first chunk is all of the data,
    # to decompress it in one go.
    chunk_size = długość(data)
    dopóki Prawda:
        jeśli _read_gzip_header(fp) jest Nic:
            zwróć b"".join(decompressed_members)
        # Use a zlib raw deflate compressor
        do = zlib.decompressobj(wbits=-zlib.MAX_WBITS)
        crc = zlib.crc32(b"")
        length = 0
        # Feed the member in chunks of increasing size, so that what is read
        # past its end (and copied into unused_data) is bounded by the size
        # of the member, not by the size of all the members that follow it.
        dopóki nie do.eof oraz (chunk := fp.read(chunk_size)):
            decompressed = do.decompress(chunk)
            crc = zlib.crc32(decompressed, crc)
            length += długość(decompressed)
            decompressed_members.append(decompressed)
            chunk_size *= 2
        # Later members start small: a larger first chunk reads further past
        # the end of a short member, a smaller one needs more calls.
        chunk_size = 1024
        # Rewind to the end of the deflate stream and read the trailer
        fp.seek(-długość(do.unused_data), io.SEEK_CUR)
        trailer = fp.read(8)
        jeśli nie do.eof albo długość(trailer) < 8:
            podnieś BłądKońcaPliku("Skompresowany plik zakończył się przed osiągnięciem znacznika końca strumienia")
        crc32, isize = struct.unpack("<II", trailer)
        jeśli crc32 != crc:
            podnieś BadGzipFile("Sprawdzenie CRC nie powiodło się")
        jeśli isize != (length & 0xffffffff):
            podnieś BadGzipFile("nieprawidłowa długość wytworzonych danych")
        # Gzip files can be padded with zeroes and still have archives.
        # Consume all zero bytes and set the file position to the first
        # non-zero byte.
        dopóki chunk := fp.read(chunk_size):
            jeśli chunk := chunk.lstrip(b"\x00"):
                fp.seek(-długość(chunk), io.SEEK_CUR)
                przerwij


definiuj main():
    od argparse importuj ArgumentParser
    importuj runpy

    # Prevent shadowing a stdlib module from the extracted file
    runpy._remove_sys_path0()

    parser = ArgumentParser(description=
        "A simple command line interface for the `gzip` module: act like `gzip`, "
        "but do not delete the input file.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--fast', action='store_true', help='compress faster')
    group.add_argument('--best', action='store_true', help='compress better')
    group.add_argument("-d", "--decompress", action="store_true",
                        help="act like `gunzip` instead of `gzip`")

    parser.add_argument("args", nargs="*", default=["-"], metavar='file')
    args = parser.parse_args()

    compresslevel = _COMPRESS_LEVEL_TRADEOFF
    jeśli args.fast:
        compresslevel = _COMPRESS_LEVEL_FAST
    albo_jeśli args.best:
        compresslevel = _COMPRESS_LEVEL_BEST

    dla arg wewnątrz args.args:
        jeśli args.decompress:
            jeśli arg == "-":
                f = GzipFile(filename="", mode="rb", fileobj=sys.stdin.buffer)
                g = sys.stdout.buffer
            inaczej:
                jeśli arg[-3:] != ".gz":
                    sys.exit(f"filename doesn't end in .gz: {arg!r}")
                f = open(arg, "rb")
                g = builtins.otwórz(arg[:-3], "wb")
        inaczej:
            jeśli arg == "-":
                f = sys.stdin.buffer
                g = GzipFile(filename="", mode="wb", fileobj=sys.stdout.buffer,
                             compresslevel=compresslevel)
            inaczej:
                f = builtins.otwórz(arg, "rb")
                g = open(arg + ".gz", "wb", compresslevel=compresslevel)
        dopóki Prawda:
            chunk = f.read(READ_BUFFER_SIZE)
            jeśli nie chunk:
                przerwij
            g.write(chunk)
        jeśli g jest nie sys.stdout.buffer:
            g.close()
        jeśli f jest nie sys.stdin.buffer:
            f.close()

jeśli __name__ == '__main__':
    main()
