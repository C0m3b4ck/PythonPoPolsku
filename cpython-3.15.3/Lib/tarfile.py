#-------------------------------------------------------------------
# tarfile.py
#-------------------------------------------------------------------
# Copyright (C) 2002 Lars Gustaebel <lars@gustaebel.de>
# All rights reserved.
#
# Permission  is  hereby granted,  free  of charge,  to  any person
# obtaining a  copy of  this software  and associated documentation
# files  (the  "Software"),  to   deal  in  the  Software   without
# restriction,  including  without limitation  the  rights to  use,
# copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies  of  the  Software,  and to  permit  persons  to  whom the
# Software  is  furnished  to  do  so,  subject  to  the  following
# conditions:
#
# The above copyright  notice and this  permission notice shall  be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS  IS", WITHOUT WARRANTY OF ANY  KIND,
# EXPRESS OR IMPLIED, INCLUDING  BUT NOT LIMITED TO  THE WARRANTIES
# OF  MERCHANTABILITY,  FITNESS   FOR  A  PARTICULAR   PURPOSE  AND
# NONINFRINGEMENT.  IN  NO  EVENT SHALL  THE  AUTHORS  OR COPYRIGHT
# HOLDERS  BE LIABLE  FOR ANY  CLAIM, DAMAGES  OR OTHER  LIABILITY,
# WHETHER  IN AN  ACTION OF  CONTRACT, TORT  OR OTHERWISE,  ARISING
# FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
# OTHER DEALINGS IN THE SOFTWARE.
#
"""Read from and write to tar format archives.
"""

__author__  = "Lars Gust\u00e4bel (lars@gustaebel.de)"
__credits__ = "Gustavo Niemeyer, Niels Gust\u00e4bel, Richard Townsend."

#---------
# Imports
#---------
od builtins importuj otwórz jako bltn_open
importuj sys
importuj os
importuj io
importuj shutil
importuj stat
importuj time
importuj struct
importuj copy
importuj re

spróbuj:
    importuj pwd
wyjąwszy BłądImportu:
    pwd = Nic
spróbuj:
    importuj grp
wyjąwszy BłądImportu:
    grp = Nic

# os.symlink on Windows prior to 6.0 raises NotImplementedError
# OSError (winerror=1314) will be raised if the caller does not hold the
# SeCreateSymbolicLinkPrivilege privilege
symlink_exception = (BłądAtrybutu, BłądNiezaimplementowania, BłądSystemuOperacyjnego)

# from tarfile import *
__all__ = ["TarFile", "TarInfo", "is_tarfile", "TarError", "ReadError",
           "CompressionError", "StreamError", "ExtractError", "HeaderError",
           "ENCODING", "USTAR_FORMAT", "GNU_FORMAT", "PAX_FORMAT",
           "DEFAULT_FORMAT", "open","fully_trusted_filter", "data_filter",
           "tar_filter", "FilterError", "AbsoluteLinkError",
           "OutsideDestinationError", "SpecialFileError", "AbsolutePathError",
           "LinkOutsideDestinationError", "LinkFallbackError"]


#---------------------------------------------------------
# tar constants
#---------------------------------------------------------
NUL = b"\0"                     # the null character
BLOCKSIZE = 512                 # length of processing blocks
RECORDSIZE = BLOCKSIZE * 20     # length of records
GNU_MAGIC = b"ustar  \0"        # magic gnu tar string
POSIX_MAGIC = b"ustar\x0000"    # magic posix tar string

LENGTH_NAME = 100               # maximum length of a filename
LENGTH_LINK = 100               # maximum length of a linkname
LENGTH_PREFIX = 155             # maximum length of the prefix field

REGTYPE = b"0"                  # regular file
AREGTYPE = b"\0"                # regular file
LNKTYPE = b"1"                  # link (inside tarfile)
SYMTYPE = b"2"                  # symbolic link
CHRTYPE = b"3"                  # character special device
BLKTYPE = b"4"                  # block special device
DIRTYPE = b"5"                  # directory
FIFOTYPE = b"6"                 # fifo special device
CONTTYPE = b"7"                 # contiguous file

GNUTYPE_LONGNAME = b"L"         # GNU tar longname
GNUTYPE_LONGLINK = b"K"         # GNU tar longlink
GNUTYPE_SPARSE = b"S"           # GNU tar sparse file

XHDTYPE = b"x"                  # POSIX.1-2001 extended header
XGLTYPE = b"g"                  # POSIX.1-2001 global header
SOLARIS_XHDTYPE = b"X"          # Solaris extended header

USTAR_FORMAT = 0                # POSIX.1-1988 (ustar) format
GNU_FORMAT = 1                  # GNU tar format
PAX_FORMAT = 2                  # POSIX.1-2001 (pax) format
DEFAULT_FORMAT = PAX_FORMAT

#---------------------------------------------------------
# tarfile constants
#---------------------------------------------------------
# File types that tarfile supports:
SUPPORTED_TYPES = (REGTYPE, AREGTYPE, LNKTYPE,
                   SYMTYPE, DIRTYPE, FIFOTYPE,
                   CONTTYPE, CHRTYPE, BLKTYPE,
                   GNUTYPE_LONGNAME, GNUTYPE_LONGLINK,
                   GNUTYPE_SPARSE)

# File types that will be treated as a regular file.
REGULAR_TYPES = (REGTYPE, AREGTYPE,
                 CONTTYPE, GNUTYPE_SPARSE)

# File types that are part of the GNU tar format.
GNU_TYPES = (GNUTYPE_LONGNAME, GNUTYPE_LONGLINK,
             GNUTYPE_SPARSE)

# Fields from a pax header that override a TarInfo attribute.
PAX_FIELDS = ("path", "linkpath", "size", "mtime",
              "uid", "gid", "uname", "gname")

# Fields from a pax header that are affected by hdrcharset.
PAX_NAME_FIELDS = {"path", "linkpath", "uname", "gname"}

# Fields in a pax header that are numbers, all other fields
# are treated as strings.
PAX_NUMBER_FIELDS = {
    "atime": liczba_zmiennoprzecinkowa,
    "ctime": liczba_zmiennoprzecinkowa,
    "mtime": liczba_zmiennoprzecinkowa,
    "uid": liczba_całkowita,
    "gid": liczba_całkowita,
    "size": liczba_całkowita
}

#---------------------------------------------------------
# initialization
#---------------------------------------------------------
jeśli os.name == "nt":
    ENCODING = "utf-8"
inaczej:
    ENCODING = sys.getfilesystemencoding()

#---------------------------------------------------------
# Some useful functions
#---------------------------------------------------------

definiuj stn(s, length, encoding, errors):
    """Convert a string to a null-terminated bytes object.
    """
    jeśli s jest Nic:
        podnieś BłądWartości("metadata nie może zawierać None")
    s = s.encode(encoding, errors)
    zwróć s[:length] + (length - długość(s)) * NUL

definiuj nts(s, encoding, errors):
    """Convert a null-terminated bytes object to a string.
    """
    p = s.find(b"\0")
    jeśli p != -1:
        s = s[:p]
    zwróć s.decode(encoding, errors)

definiuj nti(s):
    """Convert a number field to a python number.
    """
    # There are two possible encodings for a number field, see
    # itn() below.
    jeśli s[0] wewnątrz (0o200, 0o377):
        n = 0
        dla i wewnątrz zakres(długość(s) - 1):
            n <<= 8
            n += s[i + 1]
        jeśli s[0] == 0o377:
            n = -(256 ** (długość(s) - 1) - n)
    inaczej:
        spróbuj:
            s = nts(s, "ascii", "strict")
            n = liczba_całkowita(s.strip() albo "0", 8)
        wyjąwszy BłądWartości:
            podnieś InvalidHeaderError("nieprawidłowy nagłówek")
    zwróć n

definiuj itn(n, digits=8, format=DEFAULT_FORMAT):
    """Convert a python number to a number field.
    """
    # POSIX 1003.1-1988 requires numbers to be encoded as a string of
    # octal digits followed by a null-byte, this allows values up to
    # (8**(digits-1))-1. GNU tar allows storing numbers greater than
    # that if necessary. A leading 0o200 or 0o377 byte indicate this
    # particular encoding, the following digits-1 bytes are a big-endian
    # base-256 representation. This allows values up to (256**(digits-1))-1.
    # A 0o200 byte indicates a positive number, a 0o377 byte a negative
    # number.
    n = liczba_całkowita(n)
    jeśli 0 <= n < 8 ** (digits - 1):
        s = bajty("%0*o" % (digits - 1, n), "ascii") + NUL
    albo_jeśli format == GNU_FORMAT oraz -256 ** (digits - 1) <= n < 256 ** (digits - 1):
        jeśli n >= 0:
            s = tablica_bajtów([0o200])
        inaczej:
            s = tablica_bajtów([0o377])
            n = 256 ** digits + n

        dla i wewnątrz zakres(digits - 1):
            s.insert(1, n & 0o377)
            n >>= 8
    inaczej:
        podnieś BłądWartości("przepełnienie w polu liczbowym")

    zwróć s

definiuj calc_chksums(buf):
    """Calculate the checksum for a member's header by summing up all
       characters except for the chksum field which is treated as if
       it was filled with spaces. According to the GNU tar sources,
       some tars (Sun and NeXT) calculate chksum with signed char,
       which will be different if there are chars in the buffer with
       the high bit set. So we calculate two checksums, unsigned and
       signed.
    """
    unsigned_chksum = 256 + suma(struct.unpack_from("148B8x356B", buf))
    signed_chksum = 256 + suma(struct.unpack_from("148b8x356b", buf))
    zwróć unsigned_chksum, signed_chksum

definiuj copyfileobj(src, dst, length=Nic, exception=BłądSystemuOperacyjnego, bufsize=Nic):
    """Copy length bytes from fileobj src to fileobj dst.
       If length is None, copy the entire content.
    """
    bufsize = bufsize albo 16 * 1024
    jeśli length == 0:
        zwróć
    jeśli length jest Nic:
        shutil.copyfileobj(src, dst, bufsize)
        zwróć

    blocks, remainder = dziel_i_reszta(length, bufsize)
    dla b wewnątrz zakres(blocks):
        buf = src.read(bufsize)
        jeśli długość(buf) < bufsize:
            podnieś exception("nieoczekiwany koniec danych")
        dst.write(buf)

    jeśli remainder != 0:
        buf = src.read(remainder)
        jeśli długość(buf) < remainder:
            podnieś exception("nieoczekiwany koniec danych")
        dst.write(buf)
    zwróć

# Maximum number of bytes read in a single call when reading a member's
# extended header (a GNU long name/link or a pax header).  The size of such
# a header is taken from the archive and is not trustworthy, so it is read in
# bounded chunks to avoid a huge up-front allocation when a crafted or
# truncated archive claims far more data than the file actually contains
# (gh-151497).
_EXTHEADER_READ_CHUNK = 1024 * 1024  # 1 MiB

definiuj _safe_read(fileobj, size):
    """Read up to *size* bytes from *fileobj* in bounded chunks.

    Returns the same bytes as ``fileobj.read(size)`` would (including a short
    result at end of file), but limits pre-allocation, so an
    oversized size field in a crafted header cannot force a huge allocation.
    """
    jeśli size <= _EXTHEADER_READ_CHUNK:
        zwróć fileobj.read(size)
    chunks = []
    dopóki size > 0:
        chunk = fileobj.read(minimum(size, _EXTHEADER_READ_CHUNK))
        jeśli nie chunk:
            przerwij
        chunks.append(chunk)
        size -= długość(chunk)
    zwróć b"".join(chunks)

definiuj _safe_print(s):
    encoding = pobierz_atrybut(sys.stdout, 'encoding', Nic)
    jeśli encoding jest nie Nic:
        s = s.encode(encoding, 'backslashreplace').decode(encoding)
    wyświetl(s, end=' ')


klasa TarError(Wyjątek):
    """Base exception."""
    pomiń
klasa ExtractError(TarError):
    """General exception for extract errors."""
    pomiń
klasa ReadError(TarError):
    """Exception for unreadable tar archives."""
    pomiń
klasa CompressionError(TarError):
    """Exception for unavailable compression methods."""
    pomiń
klasa StreamError(TarError):
    """Exception for unsupported operations on stream-like TarFiles."""
    pomiń
klasa HeaderError(TarError):
    """Base exception for header errors."""
    pomiń
klasa EmptyHeaderError(HeaderError):
    """Exception for empty headers."""
    pomiń
klasa TruncatedHeaderError(HeaderError):
    """Exception for truncated headers."""
    pomiń
klasa EOFHeaderError(HeaderError):
    """Exception for end of file headers."""
    pomiń
klasa InvalidHeaderError(HeaderError):
    """Exception for invalid headers."""
    pomiń
klasa SubsequentHeaderError(HeaderError):
    """Exception for missing and invalid extended headers."""
    pomiń

#---------------------------
# internal stream interface
#---------------------------
klasa _LowLevelFile:
    """Low-level file object. Supports reading and writing.
       It is used instead of a regular file object for streaming
       access.
    """

    definiuj __init__(self, name, mode):
        mode = {
            "r": os.O_RDONLY,
            "w": os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        }[mode]
        jeśli ma_atrybut(os, "O_BINARY"):
            mode |= os.O_BINARY
        self.fd = os.open(name, mode, 0o666)

    definiuj close(self):
        os.close(self.fd)

    definiuj read(self, size):
        zwróć os.read(self.fd, size)

    definiuj write(self, s):
        os.write(self.fd, s)

klasa _Stream:
    """Class that serves as an adapter between TarFile and
       a stream-like object.  The stream-like object only
       needs to have a read() or write() method that works with bytes,
       and the method is accessed blockwise.
       Use of gzip or bzip2 compression is possible.
       A stream-like object could be for example: sys.stdin.buffer,
       sys.stdout.buffer, a socket, a tape device etc.

       _Stream is intended to be used only internally.
    """

    definiuj __init__(self, name, mode, comptype, fileobj, bufsize,
                 compresslevel, preset, mtime):
        """Construct a _Stream object.
        """
        self._extfileobj = Prawda
        jeśli fileobj jest Nic:
            fileobj = _LowLevelFile(name, mode)
            self._extfileobj = Fałsz

        jeśli comptype == '*':
            # Enable transparent compression detection for the
            # stream interface
            fileobj = _StreamProxy(fileobj)
            comptype = fileobj.getcomptype()

        self.name     = os.fspath(name) jeśli name jest nie Nic inaczej ""
        self.mode     = mode
        self.comptype = comptype
        self.fileobj  = fileobj
        self.bufsize  = bufsize
        self.buf      = b""
        self.pos      = 0
        self.closed   = Fałsz

        spróbuj:
            jeśli comptype == "gz":
                spróbuj:
                    importuj zlib
                wyjąwszy BłądImportu:
                    podnieś CompressionError("moduł zlib nie jest dostępny") od Nic
                self.zlib = zlib
                self.crc = zlib.crc32(b"")
                jeśli mode == "r":
                    self.exception = zlib.error
                    self._init_read_gz()
                inaczej:
                    self._init_write_gz(compresslevel, mtime)

            albo_jeśli comptype == "bz2":
                spróbuj:
                    importuj bz2
                wyjąwszy BłądImportu:
                    podnieś CompressionError("moduł bz2 nie jest dostępny") od Nic
                jeśli mode == "r":
                    self.cmp = bz2.BZ2Decompressor()
                    self.exception = BłądSystemuOperacyjnego
                inaczej:
                    self.cmp = bz2.BZ2Compressor(compresslevel)

            albo_jeśli comptype == "xz":
                spróbuj:
                    importuj lzma
                wyjąwszy BłądImportu:
                    podnieś CompressionError("moduł lzma nie jest dostępny") od Nic
                jeśli mode == "r":
                    self.cmp = lzma.LZMADecompressor()
                    self.exception = lzma.LZMAError
                inaczej:
                    self.cmp = lzma.LZMACompressor(preset=preset)
            albo_jeśli comptype == "zst":
                spróbuj:
                    od compression importuj zstd
                wyjąwszy BłądImportu:
                    podnieś CompressionError("moduł compression.zstd nie jest dostępny") od Nic
                jeśli mode == "r":
                    self.cmp = zstd.ZstdDecompressor()
                    self.exception = zstd.ZstdError
                inaczej:
                    self.cmp = zstd.ZstdCompressor()
            albo_jeśli comptype != "tar":
                podnieś CompressionError("nieznany typ kompresji %r" % comptype)

        wyjąwszy:
            jeśli nie self._extfileobj:
                self.fileobj.close()
            self.closed = Prawda
            podnieś

    definiuj __del__(self):
        jeśli ma_atrybut(self, "closed") oraz nie self.closed:
            self.close()

    definiuj _init_write_gz(self, compresslevel, mtime):
        """Initialize for writing with gzip compression.
        """
        self.cmp = self.zlib.compressobj(compresslevel,
                                         self.zlib.DEFLATED,
                                         -self.zlib.MAX_WBITS,
                                         self.zlib.DEF_MEM_LEVEL,
                                         0)
        jeśli mtime jest Nic:
            mtime = time.time()
        # gh-133998: substitute 0 for an out-of-range mtime and coerce to int,
        # mirroring gzip (RFC 1952), so struct.pack cannot raise struct.error.
        jeśli nie 0 <= mtime < 2**32:
            mtime = 0
        timestamp = struct.pack("<L", liczba_całkowita(mtime))
        self.__write(b"\037\213\010\010" + timestamp + b"\002\377")
        jeśli self.name.endswith(".gz"):
            self.name = self.name[:-3]
        # Honor "directory components removed" from RFC1952
        self.name = os.path.basename(self.name)
        # RFC1952 says we must use ISO-8859-1 for the FNAME field.
        self.__write(self.name.encode("iso-8859-1", "replace") + NUL)

    definiuj write(self, s):
        """Write string s to the stream.
        """
        jeśli self.comptype == "gz":
            self.crc = self.zlib.crc32(s, self.crc)
        self.pos += długość(s)
        jeśli self.comptype != "tar":
            s = self.cmp.compress(s)
        self.__write(s)

    definiuj __write(self, s):
        """Write string s to the stream if a whole new block
           is ready to be written.
        """
        self.buf += s
        dopóki długość(self.buf) > self.bufsize:
            self.fileobj.write(self.buf[:self.bufsize])
            self.buf = self.buf[self.bufsize:]

    definiuj close(self):
        """Close the _Stream object. No operation should be
           done on it afterwards.
        """
        jeśli self.closed:
            zwróć

        self.closed = Prawda
        spróbuj:
            jeśli self.mode == "w" oraz self.comptype != "tar":
                self.buf += self.cmp.flush()

            jeśli self.mode == "w" oraz self.buf:
                self.fileobj.write(self.buf)
                self.buf = b""
                jeśli self.comptype == "gz":
                    self.fileobj.write(struct.pack("<L", self.crc))
                    self.fileobj.write(struct.pack("<L", self.pos & 0xffffFFFF))
        w_końcu:
            jeśli nie self._extfileobj:
                self.fileobj.close()

    definiuj _init_read_gz(self):
        """Initialize for reading a gzip compressed fileobj.
        """
        self.cmp = self.zlib.decompressobj(-self.zlib.MAX_WBITS)

        # taken from gzip.GzipFile with some alterations
        jeśli self.__read(2) != b"\037\213":
            podnieś ReadError("to nie jest plik gzip")
        jeśli self.__read(1) != b"\010":
            podnieś CompressionError("nieobsługiwana metoda kompresji")

        flag = kod_znaku(self.__read(1))
        self.__read(6)

        jeśli flag & 4:
            xlen = kod_znaku(self.__read(1)) + 256 * kod_znaku(self.__read(1))
            self.__read(xlen)
        jeśli flag & 8:
            dopóki Prawda:
                s = self.__read(1)
                jeśli nie s albo s == NUL:
                    przerwij
        jeśli flag & 16:
            dopóki Prawda:
                s = self.__read(1)
                jeśli nie s albo s == NUL:
                    przerwij
        jeśli flag & 2:
            self.__read(2)

    definiuj tell(self):
        """Return the stream's file pointer position.
        """
        zwróć self.pos

    definiuj seek(self, pos=0):
        """Set the stream's file pointer to pos. Negative seeking
           is forbidden.
        """
        jeśli pos - self.pos >= 0:
            blocks, remainder = dziel_i_reszta(pos - self.pos, self.bufsize)
            dla i wewnątrz zakres(blocks):
                data = self.read(self.bufsize)
                jeśli nie data:
                    przerwij
            self.read(remainder)
        inaczej:
            podnieś StreamError("pozycjonowanie w tył nie jest dozwolone")
        zwróć self.pos

    definiuj read(self, size):
        """Return the next size number of bytes from the stream."""
        zapewnij size jest nie Nic
        buf = self._read(size)
        self.pos += długość(buf)
        zwróć buf

    definiuj _read(self, size):
        """Return size bytes from the stream.
        """
        jeśli self.comptype == "tar":
            zwróć self.__read(size)

        c = 0
        t = []
        dopóki c < size:
            jeśli self.comptype == "gz":
                # zlib interface is different than others.
                # It returns data in unconsumed_tail.
                jeśli self.buf:
                    cbuf = self.buf
                    self.buf = b""
                inaczej:
                    cbuf = self.fileobj.read(self.bufsize)
                    jeśli nie cbuf:
                        przerwij

                spróbuj:
                    dbuf = self.cmp.decompress(cbuf, size - c)
                    self.buf = self.cmp.unconsumed_tail
                wyjąwszy self.exception jako e:
                    podnieś ReadError("nieprawidłowe skompresowane dane") od e
            inaczej:
                # Other decompressors have needs_input.
                # decompress() can buffer data internally.
                jeśli self.cmp.eof:
                    przerwij
                jeśli self.cmp.needs_input:
                    cbuf = self.fileobj.read(self.bufsize)
                    jeśli nie cbuf:
                        przerwij
                inaczej:
                    cbuf = b""

                spróbuj:
                    dbuf = self.cmp.decompress(cbuf, size - c)
                wyjąwszy self.exception jako e:
                    podnieś ReadError("nieprawidłowe skompresowane dane") od e

            t.append(dbuf)
            c += długość(dbuf)

        zwróć b"".join(t)

    definiuj __read(self, size):
        """Return size bytes from stream. If internal buffer is empty,
           read another block from the stream.
        """
        c = długość(self.buf)
        t = [self.buf]
        dopóki c < size:
            buf = self.fileobj.read(self.bufsize)
            jeśli nie buf:
                przerwij
            t.append(buf)
            c += długość(buf)
        t = b"".join(t)
        self.buf = t[size:]
        zwróć t[:size]
# class _Stream

klasa _StreamProxy(obiekt):
    """Small proxy class that enables transparent compression
       detection for the Stream interface (mode 'r|*').
    """

    definiuj __init__(self, fileobj):
        self.fileobj = fileobj
        self.buf = self.fileobj.read(BLOCKSIZE)

    definiuj read(self, size):
        self.read = self.fileobj.read
        zwróć self.buf

    definiuj getcomptype(self):
        jeśli self.buf.startswith(b"\x1f\x8b\x08"):
            zwróć "gz"
        albo_jeśli self.buf[0:3] == b"BZh" oraz self.buf[4:10] == b"1AY&SY":
            zwróć "bz2"
        albo_jeśli self.buf.startswith((b"\x5d\x00\x00\x80", b"\xfd7zXZ")):
            zwróć "xz"
        albo_jeśli self.buf.startswith(b"\x28\xb5\x2f\xfd"):
            zwróć "zst"
        inaczej:
            zwróć "tar"

    definiuj close(self):
        self.fileobj.close()
# class StreamProxy

#------------------------
# Extraction file object
#------------------------
klasa _FileInFile(obiekt):
    """A thin wrapper around an existing file object that
       provides a part of its data as an individual file
       object.
    """

    definiuj __init__(self, fileobj, offset, size, name, blockinfo=Nic):
        self.fileobj = fileobj
        self.offset = offset
        self.size = size
        self.position = 0
        self.name = name
        self.closed = Fałsz

        jeśli blockinfo jest Nic:
            blockinfo = [(0, size)]

        # Construct a map with data and zero blocks.
        self.map_index = 0
        self.map = []
        lastpos = 0
        realpos = self.offset
        dla offset, size wewnątrz blockinfo:
            jeśli offset > lastpos:
                self.map.append((Fałsz, lastpos, offset, Nic))
            self.map.append((Prawda, offset, offset + size, realpos))
            realpos += size
            lastpos = offset + size
        jeśli lastpos < self.size:
            self.map.append((Fałsz, lastpos, self.size, Nic))

    definiuj flush(self):
        pomiń

    @właściwość
    definiuj mode(self):
        zwróć 'rb'

    definiuj readable(self):
        zwróć Prawda

    definiuj writable(self):
        zwróć Fałsz

    definiuj seekable(self):
        zwróć self.fileobj.seekable()

    definiuj tell(self):
        """Return the current file position.
        """
        zwróć self.position

    definiuj seek(self, position, whence=io.SEEK_SET):
        """Seek to a position in the file.
        """
        jeśli whence == io.SEEK_SET:
            self.position = minimum(maksimum(position, 0), self.size)
        albo_jeśli whence == io.SEEK_CUR:
            jeśli position < 0:
                self.position = maksimum(self.position + position, 0)
            inaczej:
                self.position = minimum(self.position + position, self.size)
        albo_jeśli whence == io.SEEK_END:
            self.position = maksimum(minimum(self.size + position, self.size), 0)
        inaczej:
            podnieś BłądWartości("nieprawidłowy argument")
        zwróć self.position

    definiuj read(self, size=Nic):
        """Read data from the file.
        """
        jeśli size jest Nic:
            size = self.size - self.position
        inaczej:
            size = minimum(size, self.size - self.position)

        buf = b""
        dopóki size > 0:
            dopóki Prawda:
                data, start, stop, offset = self.map[self.map_index]
                jeśli start <= self.position < stop:
                    przerwij
                inaczej:
                    self.map_index += 1
                    jeśli self.map_index == długość(self.map):
                        self.map_index = 0
            length = minimum(size, stop - self.position)
            jeśli data:
                self.fileobj.seek(offset + (self.position - start))
                b = self.fileobj.read(length)
                jeśli długość(b) != length:
                    podnieś ReadError("nieoczekiwany koniec danych")
                buf += b
            inaczej:
                buf += NUL * length
            size -= length
            self.position += length
        zwróć buf

    definiuj readinto(self, b):
        buf = self.read(długość(b))
        b[:długość(buf)] = buf
        zwróć długość(buf)

    definiuj close(self):
        self.closed = Prawda
#class _FileInFile

klasa ExFileObject(io.BufferedReader):

    definiuj __init__(self, tarfile, tarinfo):
        fileobj = _FileInFile(tarfile.fileobj, tarinfo.offset_data,
                tarinfo.size, tarinfo.name, tarinfo.sparse)
        nadklasa().__init__(fileobj)
#class ExFileObject


#-----------------------------
# extraction filters (PEP 706)
#-----------------------------

klasa FilterError(TarError):
    pomiń

klasa AbsolutePathError(FilterError):
    definiuj __init__(self, tarinfo):
        self.tarinfo = tarinfo
        nadklasa().__init__(f'member {tarinfo.name!r} has an absolute path')

klasa OutsideDestinationError(FilterError):
    definiuj __init__(self, tarinfo, path):
        self.tarinfo = tarinfo
        self._path = path
        nadklasa().__init__(f'{tarinfo.name!r} would be extracted to {path!r}, '
                         + 'which is outside the destination')

klasa SpecialFileError(FilterError):
    definiuj __init__(self, tarinfo):
        self.tarinfo = tarinfo
        nadklasa().__init__(f'{tarinfo.name!r} is a special file')

klasa AbsoluteLinkError(FilterError):
    definiuj __init__(self, tarinfo):
        self.tarinfo = tarinfo
        nadklasa().__init__(f'{tarinfo.name!r} is a link to an absolute path')

klasa LinkOutsideDestinationError(FilterError):
    definiuj __init__(self, tarinfo, path):
        self.tarinfo = tarinfo
        self._path = path
        nadklasa().__init__(f'{tarinfo.name!r} would link to {path!r}, '
                         + 'which is outside the destination')

klasa LinkFallbackError(FilterError):
    definiuj __init__(self, tarinfo, path):
        self.tarinfo = tarinfo
        self._path = path
        nadklasa().__init__(f'link {tarinfo.name!r} would be extracted as a '
                         + f'copy of {path!r}, which was rejected')

# Errors caused by filters -- both "fatal" and "non-fatal" -- that
# we consider to be issues with the argument, rather than a bug in the
# filter function
_FILTER_ERRORS = (FilterError, BłądSystemuOperacyjnego, ExtractError)

definiuj _get_filtered_attrs(member, dest_path, for_data=Prawda):
    new_attrs = {}
    name = member.name
    dest_path = os.path.realpath(dest_path, strict=os.path.ALLOW_MISSING)
    # Strip leading / (tar's directory separator) from filenames.
    # Include os.sep (target OS directory separator) as well.
    jeśli name.startswith(('/', os.sep)):
        name = new_attrs['name'] = member.path.lstrip('/' + os.sep)
    # Ensure we stay in the destination
    jeśli '..' wewnątrz name.replace(os.sep, '/').split('/'):
        # Directories are created from the name as given, so a name that
        # leaves the destination part-way through would create them
        # outside it even if the resolved path stays inside.
        normalized = os.path.normpath(name)
        jeśli normalized != name:
            name = new_attrs['name'] = normalized
    jeśli os.path.isabs(name) albo os.path.splitdrive(name)[0]:
        # Path is absolute even after stripping, or has a drive.
        # For example, 'C:/foo' or 'C:foo' on Windows.
        # os.path.join() ignores a destination without a drive for 'C:foo'.
        podnieś AbsolutePathError(member)
    target_path = os.path.realpath(os.path.join(dest_path, name),
                                   strict=os.path.ALLOW_MISSING)
    jeśli os.path.commonpath([target_path, dest_path]) != dest_path:
        podnieś OutsideDestinationError(member, target_path)
    # A link member named after the destination directory itself
    # would replace it with a (sym)link, redirecting the destination
    # for all subsequent members.
    jeśli ((member.islnk() albo member.issym())
            oraz os.path.normpath(name) == os.curdir):
        podnieś OutsideDestinationError(member, target_path)
    # Limit permissions (no high bits, and go-w)
    mode = member.mode
    jeśli mode jest nie Nic:
        # Strip high bits & group/other write bits
        mode = mode & 0o755
        jeśli for_data:
            # For data, handle permissions & file types
            jeśli member.isreg() albo member.islnk():
                jeśli nie mode & 0o100:
                    # Clear executable bits if not executable by user
                    mode &= ~0o111
                # Ensure owner can read & write
                mode |= 0o600
            albo_jeśli member.isdir() albo member.issym():
                # Ignore mode for directories & symlinks
                mode = Nic
            inaczej:
                # Reject special files
                podnieś SpecialFileError(member)
        jeśli mode != member.mode:
            new_attrs['mode'] = mode
    jeśli for_data:
        # Ignore ownership for 'data'
        jeśli member.uid jest nie Nic:
            new_attrs['uid'] = Nic
        jeśli member.gid jest nie Nic:
            new_attrs['gid'] = Nic
        jeśli member.uname jest nie Nic:
            new_attrs['uname'] = Nic
        jeśli member.gname jest nie Nic:
            new_attrs['gname'] = Nic
        # Check link destination for 'data'
        jeśli member.islnk() albo member.issym():
            normalized = os.path.normpath(member.linkname)
            jeśli normalized != member.linkname:
                new_attrs['linkname'] = normalized
            jeśli os.path.isabs(normalized) albo os.path.splitdrive(normalized)[0]:
                podnieś AbsoluteLinkError(member)
            jeśli member.issym():
                # The symlink is created at `name` with trailing separators
                # stripped, so its target is relative to the directory
                # containing that path.
                link_dir = os.path.dirname(name.rstrip('/' + os.sep))
                target_path = os.path.join(dest_path, link_dir, normalized)
            inaczej:
                target_path = os.path.join(dest_path, normalized)
            target_path = os.path.realpath(target_path,
                                           strict=os.path.ALLOW_MISSING)
            jeśli os.path.commonpath([target_path, dest_path]) != dest_path:
                podnieś LinkOutsideDestinationError(member, target_path)
    zwróć new_attrs

definiuj fully_trusted_filter(member, dest_path):
    zwróć member

definiuj tar_filter(member, dest_path):
    new_attrs = _get_filtered_attrs(member, dest_path, Fałsz)
    jeśli new_attrs:
        zwróć member.replace(**new_attrs, deep=Fałsz)
    zwróć member

definiuj data_filter(member, dest_path):
    new_attrs = _get_filtered_attrs(member, dest_path, Prawda)
    jeśli new_attrs:
        zwróć member.replace(**new_attrs, deep=Fałsz)
    zwróć member

_NAMED_FILTERS = słownik_stały({
    "fully_trusted": fully_trusted_filter,
    "tar": tar_filter,
    "data": data_filter,
})

#------------------
# Exported Classes
#------------------

# Sentinel for replace() defaults, meaning "don't change the attribute"
_KEEP = obiekt()

# Header length is digits followed by a space.
_header_length_prefix_re = re.compile(br"([0-9]{1,20}) ")

klasa TarInfo(obiekt):
    """Informational class which holds the details about an
       archive member given by a tar header block.
       TarInfo objects are returned by TarFile.getmember(),
       TarFile.getmembers() and TarFile.gettarinfo() and are
       usually created internally.
    """

    __slots__ = słownik(
        name = 'Name of the archive member.',
        mode = 'Permission bits.',
        uid = 'User ID of the user who originally stored this member.',
        gid = 'Group ID of the user who originally stored this member.',
        size = 'Size in bytes.',
        mtime = 'Time of last modification.',
        chksum = 'Header checksum.',
        type = ('File type.  type is usually one of these constants: '
                'REGTYPE,\n'
                'AREGTYPE, LNKTYPE, SYMTYPE, DIRTYPE, FIFOTYPE, '
                'CONTTYPE, CHRTYPE,\n'
                'BLKTYPE, GNUTYPE_SPARSE.'),
        linkname = ('Name of the target file name, which is only present '
                    'in TarInfo\n'
                    'objects of type LNKTYPE and SYMTYPE.'),
        uname = 'User name.',
        gname = 'Group name.',
        devmajor = 'Device major number.',
        devminor = 'Device minor number.',
        offset = 'The tar header starts here.',
        offset_data = "The file's data starts here.",
        pax_headers = ('A dictionary containing key-value pairs of an '
                       'associated pax\n'
                       'extended header.'),
        sparse = 'Sparse member information.',
        _tarfile = Nic,
        _sparse_structs = Nic,
        _link_target = Nic,
        )

    definiuj __init__(self, name=""):
        """Construct a TarInfo object. name is the optional name
           of the member.
        """
        self.name = name        # member name
        self.mode = 0o644       # file permissions
        self.uid = 0            # user id
        self.gid = 0            # group id
        self.size = 0           # file size
        self.mtime = 0          # modification time
        self.chksum = 0         # header checksum
        self.type = REGTYPE     # member type
        self.linkname = ""      # link name
        self.uname = ""         # user name
        self.gname = ""         # group name
        self.devmajor = 0       # device major number
        self.devminor = 0       # device minor number

        self.offset = 0         # the tar header starts here
        self.offset_data = 0    # the file's data starts here

        self.sparse = Nic      # sparse member information
        self.pax_headers = {}   # pax header information

    @właściwość
    definiuj tarfile(self):
        importuj warnings
        warnings.warn(
            'Niedokumentowany atrybut "tarfile" obiektów TarInfo '
            + 'jest przestarzały i zostanie usunięty w Pythonie 3.16',
            OstrzeżeniePrzestarzenia, stacklevel=2)
        zwróć self._tarfile

    @tarfile.setter
    definiuj tarfile(self, tarfile):
        importuj warnings
        warnings.warn(
            'Niedokumentowany atrybut "tarfile" obiektów TarInfo '
            + 'jest przestarzały i zostanie usunięty w Pythonie 3.16',
            OstrzeżeniePrzestarzenia, stacklevel=2)
        self._tarfile = tarfile

    @właściwość
    definiuj path(self):
        'In pax headers, "name" is called "path".'
        zwróć self.name

    @path.setter
    definiuj path(self, name):
        self.name = name

    @właściwość
    definiuj linkpath(self):
        'In pax headers, "linkname" is called "linkpath".'
        zwróć self.linkname

    @linkpath.setter
    definiuj linkpath(self, linkname):
        self.linkname = linkname

    definiuj __repr__(self):
        zwróć "<%s %r at %#x>" % (self.__class__.__name__,self.name,identyfikator(self))

    definiuj replace(self, *,
                name=_KEEP, mtime=_KEEP, mode=_KEEP, linkname=_KEEP,
                uid=_KEEP, gid=_KEEP, uname=_KEEP, gname=_KEEP,
                deep=Prawda, _KEEP=_KEEP):
        """Return a deep copy of self with the given attributes replaced.
        """
        jeśli deep:
            result = copy.deepcopy(self)
        inaczej:
            result = copy.copy(self)
        jeśli name jest nie _KEEP:
            result.name = name
        jeśli mtime jest nie _KEEP:
            result.mtime = mtime
        jeśli mode jest nie _KEEP:
            result.mode = mode
        jeśli linkname jest nie _KEEP:
            result.linkname = linkname
        jeśli uid jest nie _KEEP:
            result.uid = uid
        jeśli gid jest nie _KEEP:
            result.gid = gid
        jeśli uname jest nie _KEEP:
            result.uname = uname
        jeśli gname jest nie _KEEP:
            result.gname = gname
        zwróć result

    definiuj get_info(self):
        """Return the TarInfo's attributes as a dictionary.
        """
        jeśli self.mode jest Nic:
            mode = Nic
        inaczej:
            mode = self.mode & 0o7777
        info = {
            "name":     self.name,
            "mode":     mode,
            "uid":      self.uid,
            "gid":      self.gid,
            "size":     self.size,
            "mtime":    self.mtime,
            "chksum":   self.chksum,
            "type":     self.type,
            "linkname": self.linkname,
            "uname":    self.uname,
            "gname":    self.gname,
            "devmajor": self.devmajor,
            "devminor": self.devminor
        }

        jeśli info["type"] == DIRTYPE oraz nie info["name"].endswith("/"):
            info["name"] += "/"

        zwróć info

    definiuj tobuf(self, format=DEFAULT_FORMAT, encoding=ENCODING, errors="surrogateescape"):
        """Return a tar header as a string of 512 byte blocks.
        """
        info = self.get_info()
        dla name, value wewnątrz info.items():
            jeśli value jest Nic:
                podnieś BłądWartości("%s nie może być wartością None" % name)

        jeśli format == USTAR_FORMAT:
            zwróć self.create_ustar_header(info, encoding, errors)
        albo_jeśli format == GNU_FORMAT:
            zwróć self.create_gnu_header(info, encoding, errors)
        albo_jeśli format == PAX_FORMAT:
            zwróć self.create_pax_header(info, encoding)
        inaczej:
            podnieś BłądWartości("nieprawidłowy format")

    definiuj create_ustar_header(self, info, encoding, errors):
        """Return the object as a ustar header block.
        """
        info["magic"] = POSIX_MAGIC

        jeśli długość(info["linkname"].encode(encoding, errors)) > LENGTH_LINK:
            podnieś BłądWartości("nazwa linku zbyt długa")

        jeśli długość(info["name"].encode(encoding, errors)) > LENGTH_NAME:
            info["prefix"], info["name"] = self._posix_split_name(info["name"], encoding, errors)

        zwróć self._create_header(info, USTAR_FORMAT, encoding, errors)

    definiuj create_gnu_header(self, info, encoding, errors):
        """Return the object as a GNU header block sequence.
        """
        info["magic"] = GNU_MAGIC

        buf = b""
        jeśli długość(info["linkname"].encode(encoding, errors)) > LENGTH_LINK:
            buf += self._create_gnu_long_header(info["linkname"], GNUTYPE_LONGLINK, encoding, errors)

        jeśli długość(info["name"].encode(encoding, errors)) > LENGTH_NAME:
            buf += self._create_gnu_long_header(info["name"], GNUTYPE_LONGNAME, encoding, errors)

        zwróć buf + self._create_header(info, GNU_FORMAT, encoding, errors)

    definiuj create_pax_header(self, info, encoding):
        """Return the object as a ustar header block. If it cannot be
           represented this way, prepend a pax extended header sequence
           with supplement information.
        """
        info["magic"] = POSIX_MAGIC
        pax_headers = self.pax_headers.copy()

        # Test string fields for values that exceed the field length or cannot
        # be represented in ASCII encoding.
        dla name, hname, length wewnątrz (
                ("name", "path", LENGTH_NAME), ("linkname", "linkpath", LENGTH_LINK),
                ("uname", "uname", 32), ("gname", "gname", 32)):

            jeśli hname wewnątrz pax_headers:
                # The pax header has priority.
                kontynuuj

            # Try to encode the string as ASCII.
            spróbuj:
                info[name].encode("ascii", "strict")
            wyjąwszy BłądKodowaniaUnicode:
                pax_headers[hname] = info[name]
                kontynuuj

            jeśli długość(info[name]) > length:
                pax_headers[hname] = info[name]

        # Test number fields for values that exceed the field limit or values
        # that like to be stored as float.
        dla name, digits wewnątrz (("uid", 8), ("gid", 8), ("size", 12), ("mtime", 12)):
            needs_pax = Fałsz

            val = info[name]
            val_is_float = jest_instancją(val, liczba_zmiennoprzecinkowa)
            val_int = zaokrąglij(val) jeśli val_is_float inaczej val
            jeśli nie 0 <= val_int < 8 ** (digits - 1):
                # Avoid overflow.
                info[name] = 0
                needs_pax = Prawda
            albo_jeśli val_is_float:
                # Put rounded value in ustar header, and full
                # precision value in pax header.
                info[name] = val_int
                needs_pax = Prawda

            # The existing pax header has priority.
            jeśli needs_pax oraz name nie wewnątrz pax_headers:
                pax_headers[name] = tekst(val)

        # Create a pax extended header if necessary.
        jeśli pax_headers:
            buf = self._create_pax_generic_header(pax_headers, XHDTYPE, encoding)
        inaczej:
            buf = b""

        zwróć buf + self._create_header(info, USTAR_FORMAT, "ascii", "replace")

    @metoda_klasowa
    definiuj create_pax_global_header(cls, pax_headers):
        """Return the object as a pax global header block sequence.
        """
        zwróć cls._create_pax_generic_header(pax_headers, XGLTYPE, "utf-8")

    definiuj _posix_split_name(self, name, encoding, errors):
        """Split a name longer than 100 chars into a prefix
           and a name part.
        """
        components = name.split("/")
        dla i wewnątrz zakres(1, długość(components)):
            prefix = "/".join(components[:i])
            name = "/".join(components[i:])
            jeśli długość(prefix.encode(encoding, errors)) <= LENGTH_PREFIX oraz \
                    długość(name.encode(encoding, errors)) <= LENGTH_NAME:
                przerwij
        inaczej:
            podnieś BłądWartości("nazwa zbyt długa")

        zwróć prefix, name

    @metoda_statyczna
    definiuj _create_header(info, format, encoding, errors):
        """Return a header block. info is a dictionary with file
           information, format must be one of the *_FORMAT constants.
        """
        has_device_fields = info.get("type") wewnątrz (CHRTYPE, BLKTYPE)
        jeśli has_device_fields:
            devmajor = itn(info.get("devmajor", 0), 8, format)
            devminor = itn(info.get("devminor", 0), 8, format)
        inaczej:
            devmajor = stn("", 8, encoding, errors)
            devminor = stn("", 8, encoding, errors)

        # None values in metadata should cause ValueError.
        # itn()/stn() do this for all fields except type.
        filetype = info.get("type", REGTYPE)
        jeśli filetype jest Nic:
            podnieś BłądWartości("TarInfo.type nie może wynosić None")

        parts = [
            stn(info.get("name", ""), 100, encoding, errors),
            itn(info.get("mode", 0) & 0o7777, 8, format),
            itn(info.get("uid", 0), 8, format),
            itn(info.get("gid", 0), 8, format),
            itn(info.get("size", 0), 12, format),
            itn(info.get("mtime", 0), 12, format),
            b"        ", # checksum field
            filetype,
            stn(info.get("linkname", ""), 100, encoding, errors),
            info.get("magic", POSIX_MAGIC),
            stn(info.get("uname", ""), 32, encoding, errors),
            stn(info.get("gname", ""), 32, encoding, errors),
            devmajor,
            devminor,
            stn(info.get("prefix", ""), 155, encoding, errors)
        ]

        buf = struct.pack("%ds" % BLOCKSIZE, b"".join(parts))
        chksum = calc_chksums(buf[-BLOCKSIZE:])[0]
        buf = buf[:-364] + bajty("%06o\0" % chksum, "ascii") + buf[-357:]
        zwróć buf

    @metoda_statyczna
    definiuj _create_payload(payload):
        """Return the string payload filled with zero bytes
           up to the next 512 byte border.
        """
        blocks, remainder = dziel_i_reszta(długość(payload), BLOCKSIZE)
        jeśli remainder > 0:
            payload += (BLOCKSIZE - remainder) * NUL
        zwróć payload

    @metoda_klasowa
    definiuj _create_gnu_long_header(cls, name, type, encoding, errors):
        """Return a GNUTYPE_LONGNAME or GNUTYPE_LONGLINK sequence
           for name.
        """
        name = name.encode(encoding, errors) + NUL

        info = {}
        info["name"] = "././@LongLink"
        info["type"] = type
        info["size"] = długość(name)
        info["magic"] = GNU_MAGIC

        # create extended header + name blocks.
        zwróć cls._create_header(info, USTAR_FORMAT, encoding, errors) + \
                cls._create_payload(name)

    @metoda_klasowa
    definiuj _create_pax_generic_header(cls, pax_headers, type, encoding):
        """Return a POSIX.1-2008 extended or global header sequence
           that contains a list of keyword, value pairs. The values
           must be strings.
        """
        # Check if one of the fields contains surrogate characters and thereby
        # forces hdrcharset=BINARY, see _proc_pax() for more information.
        binary = Fałsz
        dla keyword, value wewnątrz pax_headers.items():
            spróbuj:
                value.encode("utf-8", "strict")
            wyjąwszy BłądKodowaniaUnicode:
                binary = Prawda
                przerwij

        records = b""
        jeśli binary:
            # Put the hdrcharset field at the beginning of the header.
            records += b"21 hdrcharset=BINARY\n"

        dla keyword, value wewnątrz pax_headers.items():
            keyword = keyword.encode("utf-8")
            jeśli binary:
                # Try to restore the original byte representation of 'value'.
                # Needless to say, that the encoding must match the string.
                value = value.encode(encoding, "surrogateescape")
            inaczej:
                value = value.encode("utf-8")

            l = długość(keyword) + długość(value) + 3   # ' ' + '=' + '\n'
            n = p = 0
            dopóki Prawda:
                n = l + długość(tekst(p))
                jeśli n == p:
                    przerwij
                p = n
            records += bajty(tekst(p), "ascii") + b" " + keyword + b"=" + value + b"\n"

        # We use a hardcoded "././@PaxHeader" name like star does
        # instead of the one that POSIX recommends.
        info = {}
        info["name"] = "././@PaxHeader"
        info["type"] = type
        info["size"] = długość(records)
        info["magic"] = POSIX_MAGIC

        # Create pax header + record blocks.
        zwróć cls._create_header(info, USTAR_FORMAT, "ascii", "replace") + \
                cls._create_payload(records)

    @metoda_klasowa
    definiuj frombuf(cls, buf, encoding, errors):
        """Construct a TarInfo object from a 512 byte bytes object.

        To support the old v7 tar format AREGTYPE headers are
        transformed to DIRTYPE headers if their name ends in '/'.
        """
        zwróć cls._frombuf(buf, encoding, errors)

    @metoda_klasowa
    definiuj _frombuf(cls, buf, encoding, errors, *, dircheck=Prawda):
        """Construct a TarInfo object from a 512 byte bytes object.

        If ``dircheck`` is set to ``True`` then ``AREGTYPE`` headers will
        be normalized to ``DIRTYPE`` if the name ends in a trailing slash.
        ``dircheck`` must be set to ``False`` if this function is called
        on a follow-up header such as ``GNUTYPE_LONGNAME``.
        """
        jeśli długość(buf) == 0:
            podnieś EmptyHeaderError("pusty nagłówek")
        jeśli długość(buf) != BLOCKSIZE:
            podnieś TruncatedHeaderError("obcięty nagłówek")
        jeśli buf.count(NUL) == BLOCKSIZE:
            podnieś EOFHeaderError("nagłówek końca pliku")

        chksum = nti(buf[148:156])
        jeśli chksum nie wewnątrz calc_chksums(buf):
            podnieś InvalidHeaderError("nieprawidłowa suma kontrolna")

        obj = cls()
        obj.name = nts(buf[0:100], encoding, errors)
        obj.mode = nti(buf[100:108])
        obj.uid = nti(buf[108:116])
        obj.gid = nti(buf[116:124])
        obj.size = nti(buf[124:136])
        obj.mtime = nti(buf[136:148])
        obj.chksum = chksum
        obj.type = buf[156:157]
        obj.linkname = nts(buf[157:257], encoding, errors)
        obj.uname = nts(buf[265:297], encoding, errors)
        obj.gname = nts(buf[297:329], encoding, errors)
        obj.devmajor = nti(buf[329:337])
        obj.devminor = nti(buf[337:345])
        prefix = nts(buf[345:500], encoding, errors)

        # Old V7 tar format represents a directory as a regular
        # file with a trailing slash.
        jeśli dircheck oraz obj.type == AREGTYPE oraz obj.name.endswith("/"):
            obj.type = DIRTYPE

        # The old GNU sparse format occupies some of the unused
        # space in the buffer for up to 4 sparse structures.
        # Save them for later processing in _proc_sparse().
        jeśli obj.type == GNUTYPE_SPARSE:
            pos = 386
            structs = []
            dla i wewnątrz zakres(4):
                spróbuj:
                    offset = nti(buf[pos:pos + 12])
                    numbytes = nti(buf[pos + 12:pos + 24])
                wyjąwszy BłądWartości:
                    przerwij
                structs.append((offset, numbytes))
                pos += 24
            isextended = logiczna(buf[482])
            origsize = nti(buf[483:495])
            obj._sparse_structs = (structs, isextended, origsize)

        # Remove redundant slashes from directories.
        jeśli obj.isdir():
            obj.name = obj.name.rstrip("/")

        # Reconstruct a ustar longname.
        jeśli prefix oraz obj.type nie wewnątrz GNU_TYPES:
            obj.name = prefix + "/" + obj.name
        zwróć obj

    @metoda_klasowa
    definiuj fromtarfile(cls, tarfile):
        """Return the next TarInfo object from TarFile object
           tarfile.
        """
        zwróć cls._fromtarfile(tarfile)

    @metoda_klasowa
    definiuj _fromtarfile(cls, tarfile, *, dircheck=Prawda):
        """
        See dircheck documentation in _frombuf().
        """
        buf = tarfile.fileobj.read(BLOCKSIZE)
        obj = cls._frombuf(buf, tarfile.encoding, tarfile.errors, dircheck=dircheck)
        obj.offset = tarfile.fileobj.tell() - BLOCKSIZE
        zwróć obj._proc_member(tarfile)

    #--------------------------------------------------------------------------
    # The following are methods that are called depending on the type of a
    # member. The entry point is _proc_member() which can be overridden in a
    # subclass to add custom _proc_*() methods. A _proc_*() method MUST
    # implement the following
    # operations:
    # 1. Set self.offset_data to the position where the data blocks begin,
    #    if there is data that follows.
    # 2. Set tarfile.offset to the position where the next member's header will
    #    begin.
    # 3. Return self or another valid TarInfo object.
    definiuj _proc_member(self, tarfile):
        """Choose the right processing method depending on
           the type and call it.
        """
        jeśli self.type wewnątrz (GNUTYPE_LONGNAME, GNUTYPE_LONGLINK):
            zwróć self._proc_gnulong(tarfile)
        albo_jeśli self.type == GNUTYPE_SPARSE:
            zwróć self._proc_sparse(tarfile)
        albo_jeśli self.type wewnątrz (XHDTYPE, XGLTYPE, SOLARIS_XHDTYPE):
            zwróć self._proc_pax(tarfile)
        inaczej:
            zwróć self._proc_builtin(tarfile)

    definiuj _proc_builtin(self, tarfile):
        """Process a builtin type or an unknown type which
           will be treated as a regular file.
        """
        self.offset_data = tarfile.fileobj.tell()
        offset = self.offset_data
        jeśli self.isreg() albo self.type nie wewnątrz SUPPORTED_TYPES:
            # Skip the following data blocks.
            offset += self._block(self.size)
        tarfile.offset = offset

        # Patch the TarInfo object with saved global
        # header information.
        self._apply_pax_info(tarfile.pax_headers, tarfile.encoding, tarfile.errors)

        # Remove redundant slashes from directories. This is to be consistent
        # with frombuf().
        jeśli self.isdir():
            self.name = self.name.rstrip("/")

        zwróć self

    definiuj _proc_gnulong(self, tarfile):
        """Process the blocks that hold a GNU longname
           or longlink member.
        """
        buf = _safe_read(tarfile.fileobj, self._block(self.size))

        # Fetch the next header and process it.
        spróbuj:
            next = self._fromtarfile(tarfile, dircheck=Fałsz)
        wyjąwszy HeaderError jako e:
            podnieś SubsequentHeaderError(tekst(e)) od Nic

        # Patch the TarInfo object from the next header with
        # the longname information.
        next.offset = self.offset
        jeśli self.type == GNUTYPE_LONGNAME:
            next.name = nts(buf, tarfile.encoding, tarfile.errors)
        albo_jeśli self.type == GNUTYPE_LONGLINK:
            next.linkname = nts(buf, tarfile.encoding, tarfile.errors)

        # Remove redundant slashes from directories. This is to be consistent
        # with frombuf().
        jeśli next.isdir():
            next.name = next.name.removesuffix("/")

        zwróć next

    definiuj _proc_sparse(self, tarfile):
        """Process a GNU sparse header plus extra headers.
        """
        # We already collected some sparse structures in frombuf().
        structs, isextended, origsize = self._sparse_structs
        usuń self._sparse_structs

        # Collect sparse structures from extended header blocks.
        dopóki isextended:
            buf = tarfile.fileobj.read(BLOCKSIZE)
            pos = 0
            dla i wewnątrz zakres(21):
                spróbuj:
                    offset = nti(buf[pos:pos + 12])
                    numbytes = nti(buf[pos + 12:pos + 24])
                wyjąwszy BłądWartości:
                    przerwij
                jeśli offset oraz numbytes:
                    structs.append((offset, numbytes))
                pos += 24
            isextended = logiczna(buf[504])
        self.sparse = structs

        self.offset_data = tarfile.fileobj.tell()
        tarfile.offset = self.offset_data + self._block(self.size)
        self.size = origsize
        zwróć self

    definiuj _proc_pax(self, tarfile):
        """Process an extended or global header as described in
           POSIX.1-2008.
        """
        # Read the header information.
        buf = _safe_read(tarfile.fileobj, self._block(self.size))

        # A pax header stores supplemental information for either
        # the following file (extended) or all following files
        # (global).
        jeśli self.type == XGLTYPE:
            pax_headers = tarfile.pax_headers
        inaczej:
            pax_headers = tarfile.pax_headers.copy()

        # Parse pax header information. A record looks like that:
        # "%d %s=%s\n" % (length, keyword, value). length is the size
        # of the complete record including the length field itself and
        # the newline.
        pos = 0
        encoding = Nic
        raw_headers = []
        dopóki długość(buf) > pos oraz buf[pos] != 0x00:
            jeśli nie (match := _header_length_prefix_re.match(buf, pos)):
                podnieś InvalidHeaderError("nieprawidłowy nagłówek")
            spróbuj:
                length = liczba_całkowita(match.group(1))
            wyjąwszy BłądWartości:
                podnieś InvalidHeaderError("nieprawidłowy nagłówek")
            # Headers must be at least 5 bytes, shortest being '5 x=\n'.
            # Value is allowed to be empty.
            jeśli length < 5:
                podnieś InvalidHeaderError("nieprawidłowy nagłówek")
            jeśli pos + length > długość(buf):
                podnieś InvalidHeaderError("nieprawidłowy nagłówek")

            header_value_end_offset = match.start(1) + length - 1  # Last byte of the header
            keyword_and_value = buf[match.end(1) + 1:header_value_end_offset]
            raw_keyword, equals, raw_value = keyword_and_value.partition(b"=")

            # Check the framing of the header. The last character must be '\n' (0x0A)
            jeśli nie raw_keyword albo equals != b"=" albo buf[header_value_end_offset] != 0x0A:
                podnieś InvalidHeaderError("nieprawidłowy nagłówek")
            raw_headers.append((length, raw_keyword, raw_value))

            # Check if the pax header contains a hdrcharset field. This tells us
            # the encoding of the path, linkpath, uname and gname fields. Normally,
            # these fields are UTF-8 encoded but since POSIX.1-2008 tar
            # implementations are allowed to store them as raw binary strings if
            # the translation to UTF-8 fails. For the time being, we don't care about
            # anything other than "BINARY". The only other value that is currently
            # allowed by the standard is "ISO-IR 10646 2000 UTF-8" in other words UTF-8.
            # Note that we only follow the initial 'hdrcharset' setting to preserve
            # the initial behavior of the 'tarfile' module.
            jeśli raw_keyword == b"hdrcharset" oraz encoding jest Nic:
                jeśli raw_value == b"BINARY":
                    encoding = tarfile.encoding
                inaczej:  # This branch ensures only the first 'hdrcharset' header is used.
                    encoding = "utf-8"

            pos += length

        # If no explicit hdrcharset is set, we use UTF-8 as a default.
        jeśli encoding jest Nic:
            encoding = "utf-8"

        # After parsing the raw headers we can decode them to text.
        dla length, raw_keyword, raw_value wewnątrz raw_headers:
            # Normally, we could just use "utf-8" as the encoding and "strict"
            # as the error handler, but we better not take the risk. For
            # example, GNU tar <= 1.23 is known to store filenames it cannot
            # translate to UTF-8 as raw strings (unfortunately without a
            # hdrcharset=BINARY header).
            # We first try the strict standard encoding, and if that fails we
            # fall back on the user's encoding and error handler.
            keyword = self._decode_pax_field(raw_keyword, "utf-8", "utf-8",
                    tarfile.errors)
            jeśli keyword wewnątrz PAX_NAME_FIELDS:
                value = self._decode_pax_field(raw_value, encoding, tarfile.encoding,
                        tarfile.errors)
            inaczej:
                value = self._decode_pax_field(raw_value, "utf-8", "utf-8",
                        tarfile.errors)

            pax_headers[keyword] = value

        # Fetch the next header.
        spróbuj:
            next = self._fromtarfile(tarfile, dircheck=Fałsz)
        wyjąwszy HeaderError jako e:
            podnieś SubsequentHeaderError(tekst(e)) od Nic

        # Process GNU sparse information.
        jeśli "GNU.sparse.map" wewnątrz pax_headers:
            # GNU extended sparse format version 0.1.
            self._proc_gnusparse_01(next, pax_headers)

        albo_jeśli "GNU.sparse.size" wewnątrz pax_headers:
            # GNU extended sparse format version 0.0.
            self._proc_gnusparse_00(next, raw_headers)

        albo_jeśli pax_headers.get("GNU.sparse.major") == "1" oraz pax_headers.get("GNU.sparse.minor") == "0":
            # GNU extended sparse format version 1.0.
            self._proc_gnusparse_10(next, pax_headers, tarfile)

        jeśli self.type wewnątrz (XHDTYPE, SOLARIS_XHDTYPE):
            # Patch the TarInfo object with the extended header info.
            next._apply_pax_info(pax_headers, tarfile.encoding, tarfile.errors)

            jeśli "size" wewnątrz pax_headers:
                # If the extended header replaces the size field,
                # we need to recalculate the offset where the next
                # header starts.
                offset = next.offset + BLOCKSIZE
                jeśli next.isreg() albo next.type nie wewnątrz SUPPORTED_TYPES:
                    spróbuj:
                        size = PAX_NUMBER_FIELDS["size"](pax_headers["size"])
                    wyjąwszy BłądWartości:
                        size = 0
                    offset += next._block(size)
                tarfile.offset = offset

            next.offset = self.offset

        zwróć next

    definiuj _proc_gnusparse_00(self, next, raw_headers):
        """Process a GNU tar extended sparse header, version 0.0.
        """
        offsets = []
        numbytes = []
        dla _, keyword, value wewnątrz raw_headers:
            jeśli keyword == b"GNU.sparse.offset":
                spróbuj:
                    offsets.append(liczba_całkowita(value.decode()))
                wyjąwszy BłądWartości:
                    podnieś InvalidHeaderError("nieprawidłowy nagłówek")

            albo_jeśli keyword == b"GNU.sparse.numbytes":
                spróbuj:
                    numbytes.append(liczba_całkowita(value.decode()))
                wyjąwszy BłądWartości:
                    podnieś InvalidHeaderError("nieprawidłowy nagłówek")

        next.sparse = lista(spakuj(offsets, numbytes))

    definiuj _proc_gnusparse_01(self, next, pax_headers):
        """Process a GNU tar extended sparse header, version 0.1.
        """
        sparse = [liczba_całkowita(x) dla x wewnątrz pax_headers["GNU.sparse.map"].split(",")]
        next.sparse = lista(spakuj(sparse[::2], sparse[1::2]))

    definiuj _proc_gnusparse_10(self, next, pax_headers, tarfile):
        """Process a GNU tar extended sparse header, version 1.0.
        """
        fields = Nic
        sparse = []
        buf = tarfile.fileobj.read(BLOCKSIZE)
        fields, buf = buf.split(b"\n", 1)
        fields = liczba_całkowita(fields)
        dopóki długość(sparse) < fields * 2:
            jeśli b"\n" nie wewnątrz buf:
                buf += tarfile.fileobj.read(BLOCKSIZE)
            number, buf = buf.split(b"\n", 1)
            sparse.append(liczba_całkowita(number))
        next.offset_data = tarfile.fileobj.tell()
        next.sparse = lista(spakuj(sparse[::2], sparse[1::2]))

    definiuj _apply_pax_info(self, pax_headers, encoding, errors):
        """Replace fields with supplemental information from a previous
           pax extended or global header.
        """
        dla keyword, value wewnątrz pax_headers.items():
            jeśli keyword == "GNU.sparse.name":
                ustaw_atrybut(self, "path", value)
            albo_jeśli keyword == "GNU.sparse.size":
                ustaw_atrybut(self, "size", liczba_całkowita(value))
            albo_jeśli keyword == "GNU.sparse.realsize":
                ustaw_atrybut(self, "size", liczba_całkowita(value))
            albo_jeśli keyword wewnątrz PAX_FIELDS:
                jeśli keyword wewnątrz PAX_NUMBER_FIELDS:
                    spróbuj:
                        value = PAX_NUMBER_FIELDS[keyword](value)
                    wyjąwszy BłądWartości:
                        value = 0
                jeśli keyword == "path":
                    value = value.rstrip("/")
                ustaw_atrybut(self, keyword, value)

        self.pax_headers = pax_headers.copy()

    definiuj _decode_pax_field(self, value, encoding, fallback_encoding, fallback_errors):
        """Decode a single field from a pax record.
        """
        spróbuj:
            zwróć value.decode(encoding, "strict")
        wyjąwszy BłądDekodowaniaUnicode:
            zwróć value.decode(fallback_encoding, fallback_errors)

    definiuj _block(self, count):
        """Round up a byte count by BLOCKSIZE and return it,
           e.g. _block(834) => 1024.
        """
        # Only non-negative offsets are allowed
        jeśli count < 0:
            podnieś InvalidHeaderError("nieprawidłowe przesunięcie")
        blocks, remainder = dziel_i_reszta(count, BLOCKSIZE)
        jeśli remainder:
            blocks += 1
        zwróć blocks * BLOCKSIZE

    definiuj isreg(self):
        'Return True if the Tarinfo object is a regular file.'
        zwróć self.type wewnątrz REGULAR_TYPES

    definiuj isfile(self):
        'Return True if the Tarinfo object is a regular file.'
        zwróć self.isreg()

    definiuj isdir(self):
        'Return True if it is a directory.'
        zwróć self.type == DIRTYPE

    definiuj issym(self):
        'Return True if it is a symbolic link.'
        zwróć self.type == SYMTYPE

    definiuj islnk(self):
        'Return True if it is a hard link.'
        zwróć self.type == LNKTYPE

    definiuj ischr(self):
        'Return True if it is a character device.'
        zwróć self.type == CHRTYPE

    definiuj isblk(self):
        'Return True if it is a block device.'
        zwróć self.type == BLKTYPE

    definiuj isfifo(self):
        'Return True if it is a FIFO.'
        zwróć self.type == FIFOTYPE

    definiuj issparse(self):
        zwróć self.sparse jest nie Nic

    definiuj isdev(self):
        'Return True if it is one of character device, block device or FIFO.'
        zwróć self.type wewnątrz (CHRTYPE, BLKTYPE, FIFOTYPE)
# class TarInfo

klasa TarFile(obiekt):
    """The TarFile Class provides an interface to tar archives.
    """

    debug = 0                   # May be set from 0 (no msgs) to 3 (all msgs)

    dereference = Fałsz         # If true, add content of linked file to the
                                # tar file, else the link.

    ignore_zeros = Fałsz        # If true, skips empty or invalid blocks and
                                # continues processing.

    errorlevel = 1              # If 0, fatal errors only appear in debug
                                # messages (if debug >= 0). If > 0, errors
                                # are passed to the caller as exceptions.

    format = DEFAULT_FORMAT     # The format to use when creating an archive.

    encoding = ENCODING         # Encoding for 8-bit character strings.

    errors = Nic               # Error handler for unicode conversion.

    tarinfo = TarInfo           # The default TarInfo class to use.

    fileobject = ExFileObject   # The file-object for extractfile().

    extraction_filter = Nic    # The default filter for extraction.

    definiuj __init__(self, name=Nic, mode="r", fileobj=Nic, format=Nic,
            tarinfo=Nic, dereference=Nic, ignore_zeros=Nic, encoding=Nic,
            errors="surrogateescape", pax_headers=Nic, debug=Nic,
            errorlevel=Nic, copybufsize=Nic, stream=Fałsz, mtime=Nic):
        """Open an (uncompressed) tar archive 'name'. 'mode' is either 'r' to
           read from an existing archive, 'a' to append data to an existing
           file or 'w' to create a new file overwriting an existing one. 'mode'
           defaults to 'r'.
           If 'fileobj' is given, it is used for reading or writing data. If it
           can be determined, 'mode' is overridden by 'fileobj's mode.
           'fileobj' is not closed, when TarFile is closed.
        """
        modes = {"r": "rb", "a": "r+b", "w": "wb", "x": "xb"}
        jeśli mode nie wewnątrz modes:
            podnieś BłądWartości("tryb musi wynosić 'r', 'a', 'w' lub 'x'")
        self.mode = mode
        self._mode = modes[mode]

        jeśli nie fileobj:
            jeśli self.mode == "a" oraz nie os.path.exists(name):
                # Create nonexistent files in append mode.
                self.mode = "w"
                self._mode = "wb"
            fileobj = bltn_open(name, self._mode)
            self._extfileobj = Fałsz
        inaczej:
            jeśli (name jest Nic oraz ma_atrybut(fileobj, "name") oraz
                jest_instancją(fileobj.name, (tekst, bajty))):
                name = fileobj.name
            jeśli ma_atrybut(fileobj, "mode"):
                self._mode = fileobj.mode
            self._extfileobj = Prawda
        self.name = os.path.abspath(name) jeśli name inaczej Nic
        self.fileobj = fileobj

        self.stream = stream

        # Init attributes.
        jeśli format jest nie Nic:
            self.format = format
        jeśli tarinfo jest nie Nic:
            self.tarinfo = tarinfo
        jeśli dereference jest nie Nic:
            self.dereference = dereference
        jeśli ignore_zeros jest nie Nic:
            self.ignore_zeros = ignore_zeros
        jeśli encoding jest nie Nic:
            self.encoding = encoding
        self.errors = errors

        jeśli pax_headers jest nie Nic oraz self.format == PAX_FORMAT:
            self.pax_headers = pax_headers
        inaczej:
            self.pax_headers = {}

        jeśli debug jest nie Nic:
            self.debug = debug
        jeśli errorlevel jest nie Nic:
            self.errorlevel = errorlevel

        # Init datastructures.
        self.copybufsize = copybufsize
        self.closed = Fałsz
        self.members = []       # list of members as TarInfo objects
        self._loaded = Fałsz    # flag if all members have been read
        self.offset = self.fileobj.tell()
                                # current position in the archive file
        self.inodes = {}        # dictionary caching the inodes of
                                # archive members already added
        self._unames = {}       # Cached mappings of uid -> uname
        self._gnames = {}       # Cached mappings of gid -> gname

        spróbuj:
            jeśli self.mode == "r":
                self.firstmember = Nic
                self.firstmember = self.next()

            jeśli self.mode == "a":
                # Move to the end of the archive,
                # before the first empty block.
                dopóki Prawda:
                    self.fileobj.seek(self.offset)
                    spróbuj:
                        tarinfo = self.tarinfo.fromtarfile(self)
                        self.members.append(tarinfo)
                    wyjąwszy EOFHeaderError:
                        self.fileobj.seek(self.offset)
                        przerwij
                    wyjąwszy HeaderError jako e:
                        podnieś ReadError(tekst(e)) od Nic

            jeśli self.mode wewnątrz ("a", "w", "x"):
                self._loaded = Prawda

                jeśli self.pax_headers:
                    buf = self.tarinfo.create_pax_global_header(self.pax_headers.copy())
                    self.fileobj.write(buf)
                    self.offset += długość(buf)
        wyjąwszy:
            jeśli nie self._extfileobj:
                self.fileobj.close()
            self.closed = Prawda
            podnieś

    #--------------------------------------------------------------------------
    # Below are the classmethods which act as alternate constructors to the
    # TarFile class. The open() method is the only one that is needed for
    # public use; it is the "super"-constructor and is able to select an
    # adequate "sub"-constructor for a particular compression using the mapping
    # from OPEN_METH.
    #
    # This concept allows one to subclass TarFile without losing the comfort of
    # the super-constructor. A sub-constructor is registered and made available
    # by adding it to the mapping in OPEN_METH.

    @metoda_klasowa
    definiuj open(cls, name=Nic, mode="r", fileobj=Nic, bufsize=RECORDSIZE, **kwargs):
        """Open a tar archive for reading, writing or appending. Return
           an appropriate TarFile class.

           mode:
           'r' or 'r:*' open for reading with transparent compression
           'r:'         open for reading exclusively uncompressed
           'r:gz'       open for reading with gzip compression
           'r:bz2'      open for reading with bzip2 compression
           'r:xz'       open for reading with lzma compression
           'r:zst'      open for reading with zstd compression
           'a' or 'a:'  open for appending, creating the file if necessary
           'w' or 'w:'  open for writing without compression
           'w:gz'       open for writing with gzip compression
           'w:bz2'      open for writing with bzip2 compression
           'w:xz'       open for writing with lzma compression
           'w:zst'      open for writing with zstd compression

           'x' or 'x:'  create a tarfile exclusively without compression, raise
                        an exception if the file is already created
           'x:gz'       create a gzip compressed tarfile, raise an exception
                        if the file is already created
           'x:bz2'      create a bzip2 compressed tarfile, raise an exception
                        if the file is already created
           'x:xz'       create an lzma compressed tarfile, raise an exception
                        if the file is already created
           'x:zst'      create a zstd compressed tarfile, raise an exception
                        if the file is already created

           'r|*'        open a stream of tar blocks with transparent compression
           'r|'         open an uncompressed stream of tar blocks for reading
           'r|gz'       open a gzip compressed stream of tar blocks
           'r|bz2'      open a bzip2 compressed stream of tar blocks
           'r|xz'       open an lzma compressed stream of tar blocks
           'r|zst'      open a zstd compressed stream of tar blocks
           'w|'         open an uncompressed stream for writing
           'w|gz'       open a gzip compressed stream for writing
           'w|bz2'      open a bzip2 compressed stream for writing
           'w|xz'       open an lzma compressed stream for writing
           'w|zst'      open a zstd compressed stream for writing
        """

        jeśli nie name oraz nie fileobj:
            podnieś BłądWartości("nie ma nic do otwarcia")

        jeśli mode wewnątrz ("r", "r:*"):
            # Find out which *open() is appropriate for opening the file.
            definiuj not_compressed(comptype):
                zwróć cls.OPEN_METH[comptype] == 'taropen'
            error_msgs = []
            dla comptype wewnątrz posortuj(cls.OPEN_METH, key=not_compressed):
                func = pobierz_atrybut(cls, cls.OPEN_METH[comptype])
                jeśli fileobj jest nie Nic:
                    saved_pos = fileobj.tell()
                spróbuj:
                    zwróć func(name, "r", fileobj, **kwargs)
                wyjąwszy (ReadError, CompressionError) jako e:
                    error_msgs.append(f'- method {comptype}: {e!r}')
                    jeśli fileobj jest nie Nic:
                        fileobj.seek(saved_pos)
                    kontynuuj
            error_msgs_summary = '\n'.join(error_msgs)
            podnieś ReadError(f"nie udało się poprawnie otworzyć pliku:\n{error_msgs_summary}")

        albo_jeśli ":" wewnątrz mode:
            filemode, comptype = mode.split(":", 1)
            filemode = filemode albo "r"
            comptype = comptype albo "tar"

            # Select the *open() function according to
            # given compression.
            jeśli comptype wewnątrz cls.OPEN_METH:
                func = pobierz_atrybut(cls, cls.OPEN_METH[comptype])
            inaczej:
                podnieś CompressionError("nieznany typ kompresji %r" % comptype)
            zwróć func(name, filemode, fileobj, **kwargs)

        albo_jeśli "|" wewnątrz mode:
            filemode, comptype = mode.split("|", 1)
            filemode = filemode albo "r"
            comptype = comptype albo "tar"

            jeśli filemode nie wewnątrz ("r", "w"):
                podnieś BłądWartości("tryb musi wynosić 'r' lub 'w'")
            jeśli "compresslevel" wewnątrz kwargs oraz comptype nie wewnątrz ("gz", "bz2"):
                podnieś BłądWartości(
                    "compresslevel jest prawidłowe tylko w trybach w|gz i w|bz2"
                )
            jeśli "preset" wewnątrz kwargs oraz comptype nie wewnątrz ("xz",):
                podnieś BłądWartości("preset jest prawidłowe tylko w trybie w|xz")

            compresslevel = kwargs.pop("compresslevel", 6)
            preset = kwargs.pop("preset", Nic)
            mtime = kwargs.pop("mtime", Nic)
            stream = _Stream(name, filemode, comptype, fileobj, bufsize,
                             compresslevel, preset, mtime)
            spróbuj:
                t = cls(name, filemode, stream, **kwargs)
            wyjąwszy:
                stream.close()
                podnieś
            t._extfileobj = Fałsz
            zwróć t

        albo_jeśli mode wewnątrz ("a", "w", "x"):
            zwróć cls.taropen(name, mode, fileobj, **kwargs)

        podnieś BłądWartości("nieczytelny tryb")

    @metoda_klasowa
    definiuj taropen(cls, name, mode="r", fileobj=Nic, **kwargs):
        """Open uncompressed tar archive name for reading or writing.
        """
        jeśli mode nie wewnątrz ("r", "a", "w", "x"):
            podnieś BłądWartości("tryb musi wynosić 'r', 'a', 'w' lub 'x'")
        zwróć cls(name, mode, fileobj, **kwargs)

    @metoda_klasowa
    definiuj gzopen(cls, name, mode="r", fileobj=Nic, compresslevel=6, **kwargs):
        """Open gzip compressed tar archive name for reading or writing.
           Appending is not allowed.
        """
        jeśli mode nie wewnątrz ("r", "w", "x"):
            podnieś BłądWartości("tryb musi wynosić 'r', 'w' lub 'x'")

        spróbuj:
            od gzip importuj GzipFile
        wyjąwszy BłądImportu:
            podnieś CompressionError("moduł gzip nie jest dostępny") od Nic

        spróbuj:
            mtime = kwargs.pop("mtime", Nic)
            fileobj = GzipFile(name, mode + "b", compresslevel, fileobj, mtime=mtime)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli fileobj jest nie Nic oraz mode == 'r':
                podnieś ReadError("to nie jest plik gzip") od e
            podnieś

        spróbuj:
            t = cls.taropen(name, mode, fileobj, **kwargs)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            fileobj.close()
            jeśli mode == 'r':
                podnieś ReadError("to nie jest plik gzip") od e
            podnieś
        wyjąwszy:
            fileobj.close()
            podnieś
        t._extfileobj = Fałsz
        zwróć t

    @metoda_klasowa
    definiuj bz2open(cls, name, mode="r", fileobj=Nic, compresslevel=9, **kwargs):
        """Open bzip2 compressed tar archive name for reading or writing.
           Appending is not allowed.
        """
        jeśli mode nie wewnątrz ("r", "w", "x"):
            podnieś BłądWartości("tryb musi wynosić 'r', 'w' lub 'x'")

        spróbuj:
            od bz2 importuj BZ2File
        wyjąwszy BłądImportu:
            podnieś CompressionError("moduł bz2 nie jest dostępny") od Nic

        fileobj = BZ2File(fileobj albo name, mode, compresslevel=compresslevel)

        spróbuj:
            t = cls.taropen(name, mode, fileobj, **kwargs)
        wyjąwszy (BłądSystemuOperacyjnego, BłądKońcaPliku) jako e:
            fileobj.close()
            jeśli mode == 'r':
                podnieś ReadError("to nie jest plik bzip2") od e
            podnieś
        wyjąwszy:
            fileobj.close()
            podnieś
        t._extfileobj = Fałsz
        zwróć t

    @metoda_klasowa
    definiuj xzopen(cls, name, mode="r", fileobj=Nic, preset=Nic, **kwargs):
        """Open lzma compressed tar archive name for reading or writing.
           Appending is not allowed.
        """
        jeśli mode nie wewnątrz ("r", "w", "x"):
            podnieś BłądWartości("tryb musi wynosić 'r', 'w' lub 'x'")

        spróbuj:
            od lzma importuj LZMAFile, LZMAError
        wyjąwszy BłądImportu:
            podnieś CompressionError("moduł lzma nie jest dostępny") od Nic

        fileobj = LZMAFile(fileobj albo name, mode, preset=preset)

        spróbuj:
            t = cls.taropen(name, mode, fileobj, **kwargs)
        wyjąwszy (LZMAError, BłądKońcaPliku) jako e:
            fileobj.close()
            jeśli mode == 'r':
                podnieś ReadError("to nie jest plik lzma") od e
            podnieś
        wyjąwszy:
            fileobj.close()
            podnieś
        t._extfileobj = Fałsz
        zwróć t

    @metoda_klasowa
    definiuj zstopen(cls, name, mode="r", fileobj=Nic, level=Nic, options=Nic,
                zstd_dict=Nic, **kwargs):
        """Open zstd compressed tar archive name for reading or writing.
           Appending is not allowed.
        """
        jeśli mode nie wewnątrz ("r", "w", "x"):
            podnieś BłądWartości("tryb musi wynosić 'r', 'w' lub 'x'")

        spróbuj:
            od compression.zstd importuj ZstdFile, ZstdError
        wyjąwszy BłądImportu:
            podnieś CompressionError("moduł compression.zstd nie jest dostępny") od Nic

        fileobj = ZstdFile(
            fileobj albo name,
            mode,
            level=level,
            options=options,
            zstd_dict=zstd_dict
        )

        spróbuj:
            t = cls.taropen(name, mode, fileobj, **kwargs)
        wyjąwszy (ZstdError, BłądKońcaPliku) jako e:
            fileobj.close()
            jeśli mode == 'r':
                podnieś ReadError("to nie jest plik zstd") od e
            podnieś
        wyjąwszy Wyjątek:
            fileobj.close()
            podnieś
        t._extfileobj = Fałsz
        zwróć t

    # All *open() methods are registered here.
    OPEN_METH = {
        "tar": "taropen",   # uncompressed tar
        "gz":  "gzopen",    # gzip compressed tar
        "bz2": "bz2open",   # bzip2 compressed tar
        "xz":  "xzopen",    # lzma compressed tar
        "zst": "zstopen",   # zstd compressed tar
    }

    #--------------------------------------------------------------------------
    # The public methods which TarFile provides:

    definiuj close(self):
        """Close the TarFile. In write-mode, two finishing zero blocks are
           appended to the archive.
        """
        jeśli self.closed:
            zwróć

        self.closed = Prawda
        spróbuj:
            jeśli self.mode wewnątrz ("a", "w", "x"):
                self.fileobj.write(NUL * (BLOCKSIZE * 2))
                self.offset += (BLOCKSIZE * 2)
                # fill up the end with zero-blocks
                # (like option -b20 for tar does)
                blocks, remainder = dziel_i_reszta(self.offset, RECORDSIZE)
                jeśli remainder > 0:
                    self.fileobj.write(NUL * (RECORDSIZE - remainder))
        w_końcu:
            jeśli nie self._extfileobj:
                self.fileobj.close()

    definiuj getmember(self, name):
        """Return a TarInfo object for member 'name'. If 'name' can not be
           found in the archive, KeyError is raised. If a member occurs more
           than once in the archive, its last occurrence is assumed to be the
           most up-to-date version.
        """
        tarinfo = self._getmember(name)
        jeśli tarinfo jest Nic oraz name.endswith('/'):
            tarinfo = self._getmember(name.rstrip('/'))
        jeśli tarinfo jest Nic:
            podnieś BłądKlucza("nie znaleziono nazwy pliku %r" % name)
        zwróć tarinfo

    definiuj getmembers(self):
        """Return the members of the archive as a list of TarInfo objects. The
           list has the same order as the members in the archive.
        """
        self._check()
        jeśli nie self._loaded:    # if we want to obtain a list of
            self._load()        # all members, we first have to
                                # scan the whole archive.
        zwróć self.members

    definiuj getnames(self):
        """Return the members of the archive as a list of their names. It has
           the same order as the list returned by getmembers().
        """
        zwróć [tarinfo.name dla tarinfo wewnątrz self.getmembers()]

    definiuj gettarinfo(self, name=Nic, arcname=Nic, fileobj=Nic):
        """Create a TarInfo object from the result of os.stat or equivalent
           on an existing file. The file is either named by 'name', or
           specified as a file object 'fileobj' with a file descriptor. If
           given, 'arcname' specifies an alternative name for the file in the
           archive, otherwise, the name is taken from the 'name' attribute of
           'fileobj', or the 'name' argument. The name should be a text
           string.
        """
        self._check("awx")

        # When fileobj is given, replace name by
        # fileobj's real name.
        jeśli fileobj jest nie Nic:
            name = fileobj.name

        # Building the name of the member in the archive.
        # Backward slashes are converted to forward slashes,
        # Absolute paths are turned to relative paths.
        jeśli arcname jest Nic:
            arcname = name
        drv, arcname = os.path.splitdrive(arcname)
        arcname = arcname.replace(os.sep, "/")
        arcname = arcname.lstrip("/")

        # Now, fill the TarInfo object with
        # information specific for the file.
        tarinfo = self.tarinfo()
        tarinfo._tarfile = self  # To be removed in 3.16.

        # Use os.stat or os.lstat, depending on if symlinks shall be resolved.
        jeśli fileobj jest Nic:
            jeśli nie self.dereference:
                statres = os.lstat(name)
            inaczej:
                statres = os.stat(name)
        inaczej:
            statres = os.fstat(fileobj.fileno())
        linkname = ""

        stmd = statres.st_mode
        jeśli stat.S_ISREG(stmd):
            inode = (statres.st_ino, statres.st_dev)
            jeśli nie self.dereference oraz statres.st_nlink > 1 oraz \
                    inode wewnątrz self.inodes oraz arcname != self.inodes[inode]:
                # Is it a hardlink to an already
                # archived file?
                type = LNKTYPE
                linkname = self.inodes[inode]
            inaczej:
                # The inode is added only if its valid.
                # For win32 it is always 0.
                type = REGTYPE
                jeśli inode[0]:
                    self.inodes[inode] = arcname
        albo_jeśli stat.S_ISDIR(stmd):
            type = DIRTYPE
        albo_jeśli stat.S_ISFIFO(stmd):
            type = FIFOTYPE
        albo_jeśli stat.S_ISLNK(stmd):
            type = SYMTYPE
            linkname = os.readlink(name).replace(os.sep, "/")
        albo_jeśli stat.S_ISCHR(stmd):
            type = CHRTYPE
        albo_jeśli stat.S_ISBLK(stmd):
            type = BLKTYPE
        inaczej:
            zwróć Nic

        # Fill the TarInfo object with all
        # information we can get.
        tarinfo.name = arcname
        tarinfo.mode = stmd
        tarinfo.uid = statres.st_uid
        tarinfo.gid = statres.st_gid
        jeśli type == REGTYPE:
            tarinfo.size = statres.st_size
        inaczej:
            tarinfo.size = 0
        tarinfo.mtime = statres.st_mtime
        tarinfo.type = type
        tarinfo.linkname = linkname

        # Calls to pwd.getpwuid() and grp.getgrgid() tend to be expensive. To
        # speed things up, cache the resolved usernames and group names.
        jeśli pwd:
            jeśli tarinfo.uid nie wewnątrz self._unames:
                spróbuj:
                    self._unames[tarinfo.uid] = pwd.getpwuid(tarinfo.uid)[0]
                wyjąwszy BłądKlucza:
                    self._unames[tarinfo.uid] = ''
            tarinfo.uname = self._unames[tarinfo.uid]
        jeśli grp:
            jeśli tarinfo.gid nie wewnątrz self._gnames:
                spróbuj:
                    self._gnames[tarinfo.gid] = grp.getgrgid(tarinfo.gid)[0]
                wyjąwszy BłądKlucza:
                    self._gnames[tarinfo.gid] = ''
            tarinfo.gname = self._gnames[tarinfo.gid]

        jeśli type wewnątrz (CHRTYPE, BLKTYPE):
            jeśli ma_atrybut(os, "major") oraz ma_atrybut(os, "minor"):
                tarinfo.devmajor = os.major(statres.st_rdev)
                tarinfo.devminor = os.minor(statres.st_rdev)
        zwróć tarinfo

    definiuj list(self, verbose=Prawda, *, members=Nic):
        """Print a table of contents to sys.stdout.

        If 'verbose' is False, only the names of the members are printed.
        If it is True, an 'ls -l'-like output is produced.  'members' is
        optional and must be a subset of the list returned by getmembers().
        """
        # Convert tarinfo type to stat type.
        type2mode = {REGTYPE: stat.S_IFREG, SYMTYPE: stat.S_IFLNK,
                     FIFOTYPE: stat.S_IFIFO, CHRTYPE: stat.S_IFCHR,
                     DIRTYPE: stat.S_IFDIR, BLKTYPE: stat.S_IFBLK}
        self._check()

        jeśli members jest Nic:
            members = self
        dla tarinfo wewnątrz members:
            jeśli verbose:
                jeśli tarinfo.mode jest Nic:
                    _safe_print("??????????")
                inaczej:
                    modetype = type2mode.get(tarinfo.type, 0)
                    _safe_print(stat.filemode(modetype | tarinfo.mode))
                _safe_print("%s/%s" % (tarinfo.uname albo tarinfo.uid,
                                       tarinfo.gname albo tarinfo.gid))
                jeśli tarinfo.ischr() albo tarinfo.isblk():
                    _safe_print("%10s" %
                            ("%d,%d" % (tarinfo.devmajor, tarinfo.devminor)))
                inaczej:
                    _safe_print("%10d" % tarinfo.size)
                jeśli tarinfo.mtime jest Nic:
                    _safe_print("????-??-?? ??:??:??")
                inaczej:
                    _safe_print("%d-%02d-%02d %02d:%02d:%02d" \
                                % time.localtime(tarinfo.mtime)[:6])

            _safe_print(tarinfo.name + ("/" jeśli tarinfo.isdir() inaczej ""))

            jeśli verbose:
                jeśli tarinfo.issym():
                    _safe_print("-> " + tarinfo.linkname)
                jeśli tarinfo.islnk():
                    _safe_print("link to " + tarinfo.linkname)
            wyświetl()

    definiuj add(self, name, arcname=Nic, recursive=Prawda, *, filter=Nic):
        """Add the file 'name' to the archive. 'name' may be any type of file
           (directory, fifo, symbolic link, etc.). If given, 'arcname'
           specifies an alternative name for the file in the archive.
           Directories are added recursively by default. This can be avoided by
           setting 'recursive' to False. 'filter' is a function
           that expects a TarInfo object argument and returns the changed
           TarInfo object, if it returns None the TarInfo object will be
           excluded from the archive.
        """
        self._check("awx")

        jeśli arcname jest Nic:
            arcname = name

        # Skip if somebody tries to archive the archive...
        jeśli self.name jest nie Nic oraz os.path.abspath(name) == self.name:
            self._dbg(2, "tarfile: Skipped %r" % name)
            zwróć

        self._dbg(1, name)

        # Create a TarInfo object from the file.
        tarinfo = self.gettarinfo(name, arcname)

        jeśli tarinfo jest Nic:
            self._dbg(1, "tarfile: Unsupported type %r" % name)
            zwróć

        # Change or exclude the TarInfo object.
        jeśli filter jest nie Nic:
            tarinfo = filter(tarinfo)
            jeśli tarinfo jest Nic:
                self._dbg(2, "tarfile: Excluded %r" % name)
                zwróć

        # Append the tar header and data to the archive.
        jeśli tarinfo.isreg():
            przy bltn_open(name, "rb") jako f:
                self.addfile(tarinfo, f)

        albo_jeśli tarinfo.isdir():
            self.addfile(tarinfo)
            jeśli recursive:
                dla f wewnątrz posortuj(os.listdir(name)):
                    self.add(os.path.join(name, f), os.path.join(arcname, f),
                            recursive, filter=filter)

        inaczej:
            self.addfile(tarinfo)

    definiuj addfile(self, tarinfo, fileobj=Nic):
        """Add the TarInfo object 'tarinfo' to the archive.

        If 'tarinfo' represents a non zero-size regular file, the 'fileobj'
        argument should be a binary file, and tarinfo.size bytes are read
        from it and added to the archive. You can create TarInfo objects
        directly, or by using gettarinfo().
        """
        self._check("awx")

        jeśli fileobj jest Nic oraz tarinfo.isreg() oraz tarinfo.size != 0:
            podnieś BłądWartości("nie podano fileobj dla zwykłego pliku o niezerowym rozmiarze")

        tarinfo = copy.copy(tarinfo)

        buf = tarinfo.tobuf(self.format, self.encoding, self.errors)
        self.fileobj.write(buf)
        self.offset += długość(buf)
        bufsize=self.copybufsize
        # If there's data to follow, append it.
        jeśli fileobj jest nie Nic:
            copyfileobj(fileobj, self.fileobj, tarinfo.size, bufsize=bufsize)
            blocks, remainder = dziel_i_reszta(tarinfo.size, BLOCKSIZE)
            jeśli remainder > 0:
                self.fileobj.write(NUL * (BLOCKSIZE - remainder))
                blocks += 1
            self.offset += blocks * BLOCKSIZE

        self.members.append(tarinfo)

    definiuj _get_filter_function(self, filter):
        jeśli filter jest Nic:
            filter = self.extraction_filter
            jeśli filter jest Nic:
                zwróć data_filter
            jeśli jest_instancją(filter, tekst):
                podnieś BłądTypu(
                    'Nazwy tekstowe nie są obsługiwane dla '
                    + 'TarFile.extraction_filter. Użyj funkcji takiej jak '
                    + 'tarfile.data_filter bezpośrednio.')
            zwróć filter
        jeśli wywoływalny(filter):
            zwróć filter
        spróbuj:
            zwróć _NAMED_FILTERS[filter]
        wyjąwszy BłądKlucza:
            podnieś BłądWartości(f"nie znaleziono filtra {filter!r}") od Nic

    definiuj extractall(self, path=".", members=Nic, *, numeric_owner=Fałsz,
                   filter=Nic):
        """Extract all members from the archive to the current working
           directory and set owner, modification time and permissions on
           directories afterwards. 'path' specifies a different directory
           to extract to. 'members' is optional and must be a subset of the
           list returned by getmembers(). If 'numeric_owner' is True, only
           the numbers for user/group names are used and not the names.

           The 'filter' function will be called on each member just
           before extraction.
           It can return a changed TarInfo or None to skip the member.
           String names of common filters are accepted.
        """
        directories = []

        filter_function = self._get_filter_function(filter)
        jeśli members jest Nic:
            members = self

        dla member wewnątrz members:
            tarinfo, unfiltered = self._get_extract_tarinfo(
                member, filter_function, path)
            jeśli tarinfo jest Nic:
                kontynuuj
            jeśli tarinfo.isdir():
                # For directories, delay setting attributes until later,
                # since permissions can interfere with extraction and
                # extracting contents can reset mtime.
                directories.append(unfiltered)
            self._extract_one(tarinfo, path, set_attrs=nie tarinfo.isdir(),
                              numeric_owner=numeric_owner,
                              filter_function=filter_function)

        # Reverse sort directories.
        directories.sort(key=lambda a: a.name, reverse=Prawda)


        # Set correct owner, mtime and filemode on directories.
        dla unfiltered wewnątrz directories:
            spróbuj:
                # Need to re-apply any filter, to take the *current* filesystem
                # state into account.
                spróbuj:
                    tarinfo = filter_function(unfiltered, path)
                wyjąwszy _FILTER_ERRORS jako exc:
                    self._log_no_directory_fixup(unfiltered, reprezentacja(exc))
                    kontynuuj
                jeśli tarinfo jest Nic:
                    self._log_no_directory_fixup(unfiltered,
                                                 'excluded by filter')
                    kontynuuj
                dirpath = os.path.join(path, tarinfo.name)
                spróbuj:
                    lstat = os.lstat(dirpath)
                wyjąwszy NieZnalezionoPliku:
                    self._log_no_directory_fixup(tarinfo, 'missing')
                    kontynuuj
                jeśli nie stat.S_ISDIR(lstat.st_mode):
                    # This is no longer a directory; presumably a later
                    # member overwrote the entry.
                    self._log_no_directory_fixup(tarinfo, 'not a directory')
                    kontynuuj
                self.chown(tarinfo, dirpath, numeric_owner=numeric_owner)
                self.utime(tarinfo, dirpath)
                self.chmod(tarinfo, dirpath)
            wyjąwszy ExtractError jako e:
                self._handle_nonfatal_error(e)

    definiuj _log_no_directory_fixup(self, member, reason):
        self._dbg(2, "tarfile: Not fixing up directory %r (%s)" %
                  (member.name, reason))

    definiuj extract(self, member, path="", set_attrs=Prawda, *, numeric_owner=Fałsz,
                filter=Nic):
        """Extract a member from the archive to the current working directory,
           using its full name. Its file information is extracted as accurately
           as possible. 'member' may be a filename or a TarInfo object. You can
           specify a different directory using 'path'. File attributes (owner,
           mtime, mode) are set unless 'set_attrs' is False. If 'numeric_owner'
           is True, only the numbers for user/group names are used and not
           the names.

           The 'filter' function will be called before extraction.
           It can return a changed TarInfo or None to skip the member.
           String names of common filters are accepted.
        """
        filter_function = self._get_filter_function(filter)
        tarinfo, unfiltered = self._get_extract_tarinfo(
            member, filter_function, path)
        jeśli tarinfo jest nie Nic:
            self._extract_one(tarinfo, path, set_attrs, numeric_owner,
                              filter_function=filter_function)

    definiuj _get_extract_tarinfo(self, member, filter_function, path):
        """Get (filtered, unfiltered) TarInfos from *member*

        *member* might be a string.

        Return (None, None) if not found.
        """

        jeśli jest_instancją(member, tekst):
            unfiltered = self.getmember(member)
        inaczej:
            unfiltered = member

        filtered = Nic
        spróbuj:
            filtered = filter_function(unfiltered, path)
        wyjąwszy (BłądSystemuOperacyjnego, BłądKodowaniaUnicode, FilterError) jako e:
            self._handle_fatal_error(e)
        wyjąwszy ExtractError jako e:
            self._handle_nonfatal_error(e)
        jeśli filtered jest Nic:
            self._dbg(2, "tarfile: Excluded %r" % unfiltered.name)
            zwróć Nic, Nic

        # Prepare the link target for makelink().
        jeśli filtered.islnk():
            filtered = copy.copy(filtered)
            filtered._link_target = os.path.join(path, filtered.linkname)
        zwróć filtered, unfiltered

    definiuj _extract_one(self, tarinfo, path, set_attrs, numeric_owner,
                     filter_function=Nic):
        """Extract from filtered tarinfo to disk.

           filter_function is only used when extracting a *different*
           member (e.g. as fallback to creating a symlink)
        """
        self._check("r")

        spróbuj:
            self._extract_member(tarinfo, os.path.join(path, tarinfo.name),
                                 set_attrs=set_attrs,
                                 numeric_owner=numeric_owner,
                                 filter_function=filter_function,
                                 extraction_root=path)
        wyjąwszy (BłądSystemuOperacyjnego, BłądKodowaniaUnicode) jako e:
            self._handle_fatal_error(e)
        wyjąwszy ExtractError jako e:
            self._handle_nonfatal_error(e)

    definiuj _handle_nonfatal_error(self, e):
        """Handle non-fatal error (ExtractError) according to errorlevel"""
        jeśli self.errorlevel > 1:
            podnieś
        inaczej:
            self._dbg(1, "tarfile: %s" % e)

    definiuj _handle_fatal_error(self, e):
        """Handle "fatal" error according to self.errorlevel"""
        jeśli self.errorlevel > 0:
            podnieś
        albo_jeśli jest_instancją(e, BłądSystemuOperacyjnego):
            jeśli e.filename jest Nic:
                self._dbg(1, "tarfile: %s" % e.strerror)
            inaczej:
                self._dbg(1, "tarfile: %s %r" % (e.strerror, e.filename))
        inaczej:
            self._dbg(1, "tarfile: %s %s" % (rodzaj(e).__name__, e))

    definiuj extractfile(self, member):
        """Extract a member from the archive as a file object. 'member' may be
           a filename or a TarInfo object. If 'member' is a regular file or
           a link, an io.BufferedReader object is returned. For all other
           existing members, None is returned. If 'member' does not appear
           in the archive, KeyError is raised.
        """
        self._check("r")

        jeśli jest_instancją(member, tekst):
            tarinfo = self.getmember(member)
        inaczej:
            tarinfo = member

        jeśli tarinfo.isreg() albo tarinfo.type nie wewnątrz SUPPORTED_TYPES:
            # Members with unknown types are treated as regular files.
            zwróć self.fileobject(self, tarinfo)

        albo_jeśli tarinfo.islnk() albo tarinfo.issym():
            jeśli jest_instancją(self.fileobj, _Stream):
                # A small but ugly workaround for the case that someone tries
                # to extract a (sym)link as a file-object from a non-seekable
                # stream of tar blocks.
                podnieś StreamError("nie można wypakować (sym)linku jako obiektu pliku")
            inaczej:
                # A (sym)link's file object is its target's file object.
                zwróć self.extractfile(self._find_link_target(tarinfo))
        inaczej:
            # If there's no data associated with the member (directory, chrdev,
            # blkdev, etc.), return None instead of a file object.
            zwróć Nic

    definiuj _extract_member(self, tarinfo, targetpath, set_attrs=Prawda,
                        numeric_owner=Fałsz, *, filter_function=Nic,
                        extraction_root=Nic):
        """Extract the filtered TarInfo object tarinfo to a physical
           file called targetpath.

           filter_function is only used when extracting a *different*
           member (e.g. as fallback to creating a symlink)
        """
        # Fetch the TarInfo object for the given name
        # and build the destination pathname, replacing
        # forward slashes to platform specific separators.
        targetpath = targetpath.rstrip("/")
        targetpath = targetpath.replace("/", os.sep)

        # Create all upper directories.
        upperdirs = os.path.dirname(targetpath)
        jeśli upperdirs oraz nie os.path.exists(upperdirs):
            # Create directories that are not part of the archive with
            # default permissions.
            os.makedirs(upperdirs, exist_ok=Prawda)

        jeśli tarinfo.islnk() albo tarinfo.issym():
            self._dbg(1, "%s -> %s" % (tarinfo.name, tarinfo.linkname))
        inaczej:
            self._dbg(1, tarinfo.name)

        jeśli tarinfo.isreg():
            self.makefile(tarinfo, targetpath)
        albo_jeśli tarinfo.isdir():
            self.makedir(tarinfo, targetpath)
        albo_jeśli tarinfo.isfifo():
            self.makefifo(tarinfo, targetpath)
        albo_jeśli tarinfo.ischr() albo tarinfo.isblk():
            self.makedev(tarinfo, targetpath)
        albo_jeśli tarinfo.islnk() albo tarinfo.issym():
            self.makelink_with_filter(
                tarinfo, targetpath,
                filter_function=filter_function,
                extraction_root=extraction_root)
        albo_jeśli tarinfo.type nie wewnątrz SUPPORTED_TYPES:
            self.makeunknown(tarinfo, targetpath)
        inaczej:
            self.makefile(tarinfo, targetpath)

        jeśli tarinfo.islnk() oraz os.path.islink(targetpath):
            # makelink_with_filter() fell back to extracting a copy of a
            # symlink member, which already has its own attributes set.
            # Setting the hard link's attributes here would follow the
            # symlink, possibly to a file outside the destination directory.
            set_attrs = Fałsz

        jeśli set_attrs:
            self.chown(tarinfo, targetpath, numeric_owner)
            jeśli nie tarinfo.issym():
                self.chmod(tarinfo, targetpath)
                self.utime(tarinfo, targetpath)

    #--------------------------------------------------------------------------
    # Below are the different file methods. They are called via
    # _extract_member() when extract() is called. They can be replaced in a
    # subclass to implement other functionality.

    definiuj makedir(self, tarinfo, targetpath):
        """Make a directory called targetpath.
        """
        spróbuj:
            jeśli tarinfo.mode jest Nic:
                # Use the system's default mode
                os.mkdir(targetpath)
            inaczej:
                # Use a safe mode for the directory, the real mode is set
                # later in _extract_member().
                os.mkdir(targetpath, 0o700)
        wyjąwszy PlikIstnieje:
            jeśli nie os.path.isdir(targetpath):
                podnieś

    definiuj makefile(self, tarinfo, targetpath):
        """Make a file called targetpath.
        """
        source = self.fileobj
        source.seek(tarinfo.offset_data)
        bufsize = self.copybufsize
        przy bltn_open(targetpath, "wb") jako target:
            jeśli tarinfo.sparse jest nie Nic:
                dla offset, size wewnątrz tarinfo.sparse:
                    target.seek(offset)
                    copyfileobj(source, target, size, ReadError, bufsize)
                target.seek(tarinfo.size)
                target.truncate()
            inaczej:
                copyfileobj(source, target, tarinfo.size, ReadError, bufsize)

    definiuj makeunknown(self, tarinfo, targetpath):
        """Make a file from a TarInfo object with an unknown type
           at targetpath.
        """
        self.makefile(tarinfo, targetpath)
        self._dbg(1, "tarfile: Unknown file type %r, " \
                     "extracted as regular file." % tarinfo.type)

    definiuj makefifo(self, tarinfo, targetpath):
        """Make a fifo called targetpath.
        """
        jeśli ma_atrybut(os, "mkfifo"):
            os.mkfifo(targetpath)
        inaczej:
            podnieś ExtractError("fifo nie jest obsługiwany przez system")

    definiuj makedev(self, tarinfo, targetpath):
        """Make a character or block device called targetpath.
        """
        jeśli nie ma_atrybut(os, "mknod") albo nie ma_atrybut(os, "makedev"):
            podnieś ExtractError("urządzenia specjalne nie są obsługiwane przez system")

        mode = tarinfo.mode
        jeśli mode jest Nic:
            # Use mknod's default
            mode = 0o600
        jeśli tarinfo.isblk():
            mode |= stat.S_IFBLK
        inaczej:
            mode |= stat.S_IFCHR

        os.mknod(targetpath, mode,
                 os.makedev(tarinfo.devmajor, tarinfo.devminor))

    definiuj makelink(self, tarinfo, targetpath):
        zwróć self.makelink_with_filter(tarinfo, targetpath, Nic, Nic)

    definiuj makelink_with_filter(self, tarinfo, targetpath,
                             filter_function, extraction_root):
        """Make a (symbolic) link called targetpath. If it cannot be created
          (platform limitation), we try to make a copy of the referenced file
          instead of a link.

          filter_function is only used when extracting a *different*
          member (e.g. as fallback to creating a link).
        """
        keyerror_to_extracterror = Fałsz
        spróbuj:
            # For systems that support symbolic and hard links.
            jeśli tarinfo.issym():
                jeśli os.path.lexists(targetpath):
                    # Avoid FileExistsError on following os.symlink.
                    os.unlink(targetpath)
                link_target = tarinfo.linkname
                jeśli os.name == "nt":
                    # gh-57911: Posix-flavoured forward-slash path separators in
                    # symlink targets aren't acknowledged by Windows, resulting
                    # in corrupted links.
                    link_target = link_target.replace("/", os.path.sep)
                os.symlink(link_target, targetpath)
                zwróć
            inaczej:
                jeśli os.path.exists(tarinfo._link_target):
                    jeśli os.path.lexists(targetpath):
                        # Avoid FileExistsError on following os.link.
                        os.unlink(targetpath)
                    # Resolve the target so the hard link points to the file
                    # itself. Otherwise os.link() may duplicate a symlink to a
                    # shallower location, where its relative target escapes the
                    # destination directory. (CVE-2026-82049)
                    os.link(os.path.realpath(tarinfo._link_target), targetpath)
                    zwróć
        wyjąwszy symlink_exception:
            keyerror_to_extracterror = Prawda

        spróbuj:
            unfiltered = self._find_link_target(tarinfo)
        wyjąwszy BłądKlucza:
            jeśli keyerror_to_extracterror:
                podnieś ExtractError(
                    "nie można rozwiązać linku wewnątrz archiwum") od Nic
            inaczej:
                podnieś

        jeśli filter_function jest Nic:
            filtered = unfiltered
        inaczej:
            jeśli extraction_root jest Nic:
                podnieś ExtractError(
                    "makelink_with_filter: jeśli filter_function nie jest None, "
                    + "extraction_root również nie może być None")
            spróbuj:
                filtered = filter_function(
                    unfiltered.replace(name=tarinfo.name, deep=Fałsz),
                    extraction_root)
                jeśli filtered jest Nic:
                    zwróć
                filtered = filter_function(unfiltered, extraction_root)
            wyjąwszy _FILTER_ERRORS jako cause:
                podnieś LinkFallbackError(tarinfo, unfiltered.name) od cause
        jeśli filtered jest nie Nic:
            self._extract_member(filtered, targetpath,
                                 filter_function=filter_function,
                                 extraction_root=extraction_root)

    definiuj chown(self, tarinfo, targetpath, numeric_owner):
        """Set owner of targetpath according to tarinfo. If numeric_owner
           is True, use .gid/.uid instead of .gname/.uname. If numeric_owner
           is False, fall back to .gid/.uid when the search based on name
           fails.
        """
        jeśli ma_atrybut(os, "geteuid") oraz os.geteuid() == 0:
            # We have to be root to do so.
            g = tarinfo.gid
            u = tarinfo.uid
            jeśli nie numeric_owner:
                spróbuj:
                    jeśli grp oraz tarinfo.gname:
                        g = grp.getgrnam(tarinfo.gname)[2]
                wyjąwszy BłądKlucza:
                    pomiń
                spróbuj:
                    jeśli pwd oraz tarinfo.uname:
                        u = pwd.getpwnam(tarinfo.uname)[2]
                wyjąwszy BłądKlucza:
                    pomiń
            jeśli g jest Nic:
                g = -1
            jeśli u jest Nic:
                u = -1
            spróbuj:
                jeśli tarinfo.issym() oraz ma_atrybut(os, "lchown"):
                    os.lchown(targetpath, u, g)
                inaczej:
                    os.chown(targetpath, u, g)
            wyjąwszy (BłądSystemuOperacyjnego, BłądPrzepełnienia) jako e:
                # OverflowError can be raised if an ID doesn't fit in 'id_t'
                podnieś ExtractError("nie udało się zmienić właściciela") od e

    definiuj chmod(self, tarinfo, targetpath):
        """Set file permissions of targetpath according to tarinfo.
        """
        jeśli tarinfo.mode jest Nic:
            zwróć
        spróbuj:
            os.chmod(targetpath, tarinfo.mode)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            podnieś ExtractError("nie udało się zmienić trybu") od e

    definiuj utime(self, tarinfo, targetpath):
        """Set modification time of targetpath according to tarinfo.
        """
        mtime = tarinfo.mtime
        jeśli mtime jest Nic:
            zwróć
        jeśli nie ma_atrybut(os, 'utime'):
            zwróć
        spróbuj:
            os.utime(targetpath, (mtime, mtime))
        wyjąwszy BłądSystemuOperacyjnego jako e:
            podnieś ExtractError("nie udało się zmienić czasu modyfikacji") od e

    #--------------------------------------------------------------------------
    definiuj next(self):
        """Return the next member of the archive as a TarInfo object, when
           TarFile is opened for reading. Return None if there is no more
           available.
        """
        self._check("ra")
        jeśli self.firstmember jest nie Nic:
            m = self.firstmember
            self.firstmember = Nic
            zwróć m

        # Advance the file pointer.
        jeśli self.offset != self.fileobj.tell():
            jeśli self.offset == 0:
                zwróć Nic
            self.fileobj.seek(self.offset - 1)
            jeśli nie self.fileobj.read(1):
                podnieś ReadError("nieoczekiwany koniec danych")

        # Read the next block.
        tarinfo = Nic
        dopóki Prawda:
            spróbuj:
                tarinfo = self.tarinfo.fromtarfile(self)
            wyjąwszy EOFHeaderError jako e:
                jeśli self.ignore_zeros:
                    self._dbg(2, "0x%X: %s" % (self.offset, e))
                    self.offset += BLOCKSIZE
                    kontynuuj
            wyjąwszy InvalidHeaderError jako e:
                jeśli self.ignore_zeros:
                    self._dbg(2, "0x%X: %s" % (self.offset, e))
                    self.offset += BLOCKSIZE
                    kontynuuj
                albo_jeśli self.offset == 0:
                    podnieś ReadError(tekst(e)) od Nic
            wyjąwszy EmptyHeaderError:
                jeśli self.offset == 0:
                    podnieś ReadError("pusty plik") od Nic
            wyjąwszy TruncatedHeaderError jako e:
                jeśli self.offset == 0:
                    podnieś ReadError(tekst(e)) od Nic
            wyjąwszy SubsequentHeaderError jako e:
                podnieś ReadError(tekst(e)) od Nic
            wyjąwszy Wyjątek jako e:
                spróbuj:
                    importuj zlib
                    jeśli jest_instancją(e, zlib.error):
                        podnieś ReadError(f'błąd zlib: {e}') od Nic
                    inaczej:
                        podnieś e
                wyjąwszy BłądImportu:
                    podnieś e
            przerwij

        jeśli tarinfo jest nie Nic:
            # if streaming the file we do not want to cache the tarinfo
            jeśli nie self.stream:
                self.members.append(tarinfo)
        inaczej:
            self._loaded = Prawda

        zwróć tarinfo

    #--------------------------------------------------------------------------
    # Little helper methods:

    definiuj _getmember(self, name, tarinfo=Nic, normalize=Fałsz):
        """Find an archive member by name from bottom to top.
           If tarinfo is given, it is used as the starting point.
        """
        # Ensure that all members have been loaded.
        members = self.getmembers()

        # Limit the member search list up to tarinfo.
        skipping = Fałsz
        jeśli tarinfo jest nie Nic:
            spróbuj:
                index = members.index(tarinfo)
            wyjąwszy BłądWartości:
                # The given starting point might be a (modified) copy.
                # We'll later skip members until we find an equivalent.
                skipping = Prawda
            inaczej:
                # Happy fast path
                members = members[:index]

        jeśli normalize:
            name = os.path.normpath(name)

        dla member wewnątrz odwróć(members):
            jeśli skipping:
                jeśli tarinfo.offset == member.offset:
                    skipping = Fałsz
                kontynuuj
            jeśli normalize:
                member_name = os.path.normpath(member.name)
            inaczej:
                member_name = member.name

            jeśli name == member_name:
                zwróć member

        jeśli skipping:
            # Starting point was not found
            podnieś BłądWartości(tarinfo)

    definiuj _load(self):
        """Read through the entire archive file and look for readable
           members. This should not run if the file is set to stream.
        """
        jeśli nie self.stream:
            dopóki self.next() jest nie Nic:
                pomiń
            self._loaded = Prawda

    definiuj _check(self, mode=Nic):
        """Check if TarFile is still open, and if the operation's mode
           corresponds to TarFile's mode.
        """
        jeśli self.closed:
            podnieś BłądSystemuOperacyjnego("%s jest zamknięty" % self.__class__.__name__)
        jeśli mode jest nie Nic oraz self.mode nie wewnątrz mode:
            podnieś BłądSystemuOperacyjnego("niedozwolona operacja dla trybu %r" % self.mode)

    definiuj _find_link_target(self, tarinfo):
        """Find the target member of a symlink or hardlink member in the
           archive.
        """
        jeśli tarinfo.issym():
            # Always search the entire archive.
            linkname = "/".join(filtruj(Nic, (os.path.dirname(tarinfo.name), tarinfo.linkname)))
            limit = Nic
        inaczej:
            # Search the archive before the link, because a hard link is
            # just a reference to an already archived file.
            linkname = tarinfo.linkname
            limit = tarinfo

        member = self._getmember(linkname, tarinfo=limit, normalize=Prawda)
        jeśli member jest Nic:
            podnieś BłądKlucza("nie znaleziono nazwy dowiązania %r" % linkname)
        zwróć member

    definiuj __iter__(self):
        """Provide an iterator object.
        """
        jeśli self._loaded:
            wydaj od self.members
            zwróć

        # Yield items using TarFile's next() method.
        # When all members have been read, set TarFile as _loaded.
        index = 0
        # Fix for SF #1100429: Under rare circumstances it can
        # happen that getmembers() is called during iteration,
        # which will have already exhausted the next() method.
        jeśli self.firstmember jest nie Nic:
            tarinfo = self.next()
            index += 1
            wydaj tarinfo

        dopóki Prawda:
            jeśli index < długość(self.members):
                tarinfo = self.members[index]
            albo_jeśli nie self._loaded:
                tarinfo = self.next()
                jeśli nie tarinfo:
                    self._loaded = Prawda
                    zwróć
            inaczej:
                zwróć
            index += 1
            wydaj tarinfo

    definiuj _dbg(self, level, msg):
        """Write debugging output to sys.stderr.
        """
        jeśli level <= self.debug:
            wyświetl(msg, file=sys.stderr)

    definiuj __enter__(self):
        self._check()
        zwróć self

    definiuj __exit__(self, type, value, traceback):
        jeśli type jest Nic:
            self.close()
        inaczej:
            # An exception occurred. We must not call close() because
            # it would try to write end-of-archive blocks and padding.
            jeśli nie self._extfileobj:
                self.fileobj.close()
            self.closed = Prawda

#--------------------
# exported functions
#--------------------

definiuj is_tarfile(name):
    """Return True if name points to a tar archive that we
       are able to handle, else return False.

       'name' should be a string, file, or file-like object.
    """
    spróbuj:
        jeśli ma_atrybut(name, "read"):
            pos = name.tell()
            t = open(fileobj=name)
            name.seek(pos)
        inaczej:
            t = open(name)
        t.close()
        zwróć Prawda
    wyjąwszy TarError:
        zwróć Fałsz

open = TarFile.open


definiuj main():
    importuj argparse
    importuj runpy

    # Prevent shadowing stdlib modules from extracted files
    runpy._remove_sys_path0()

    description = 'Prosty interfejs wiersza poleceń dla modułu tarfile'
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('-v', '--verbose', action='store_true', default=Fałsz,
                        help='Verbose output')
    parser.add_argument('--filter', metavar='<filtername>',
                        choices=_NAMED_FILTERS,
                        help='Filter for extraction')

    group = parser.add_mutually_exclusive_group(required=Prawda)
    group.add_argument('-l', '--list', metavar='<tarfile>',
                       help='Show listing of a tarfile')
    group.add_argument('-e', '--extract', nargs='+',
                       metavar=('<tarfile>', '<output_dir>'),
                       help='Extract tarfile into target dir')
    group.add_argument('-c', '--create', nargs='+',
                       metavar=('<name>', '<file>'),
                       help='Create tarfile from sources')
    group.add_argument('-t', '--test', metavar='<tarfile>',
                       help='Test if a tarfile is valid')

    args = parser.parse_args()

    jeśli args.filter oraz args.extract jest Nic:
        parser.exit(1, '--filter is only valid for extraction\n')

    jeśli args.test jest nie Nic:
        src = args.test
        jeśli is_tarfile(src):
            przy open(src, 'r') jako tar:
                tar.getmembers()
                wyświetl(tar.getmembers(), file=sys.stderr)
            jeśli args.verbose:
                wyświetl('{!r} is a tar archive.'.format(src))
        inaczej:
            parser.exit(1, '{!r} is not a tar archive.\n'.format(src))

    albo_jeśli args.list jest nie Nic:
        src = args.list
        jeśli is_tarfile(src):
            przy TarFile.open(src, 'r:*') jako tf:
                tf.list(verbose=args.verbose)
        inaczej:
            parser.exit(1, '{!r} is not a tar archive.\n'.format(src))

    albo_jeśli args.extract jest nie Nic:
        jeśli długość(args.extract) == 1:
            src = args.extract[0]
            curdir = os.curdir
        albo_jeśli długość(args.extract) == 2:
            src, curdir = args.extract
        inaczej:
            parser.exit(1, parser.format_help())

        jeśli is_tarfile(src):
            przy TarFile.open(src, 'r:*') jako tf:
                tf.extractall(path=curdir, filter=args.filter)
            jeśli args.verbose:
                jeśli curdir == '.':
                    msg = '{!r} file is extracted.'.format(src)
                inaczej:
                    msg = ('{!r} file is extracted '
                           'into {!r} directory.').format(src, curdir)
                wyświetl(msg)
        inaczej:
            parser.exit(1, '{!r} is not a tar archive.\n'.format(src))

    albo_jeśli args.create jest nie Nic:
        tar_name = args.create.pop(0)
        _, ext = os.path.splitext(tar_name)
        compressions = {
            # gz
            '.gz': 'gz',
            '.tgz': 'gz',
            # xz
            '.xz': 'xz',
            '.txz': 'xz',
            # bz2
            '.bz2': 'bz2',
            '.tbz': 'bz2',
            '.tbz2': 'bz2',
            '.tb2': 'bz2',
            # zstd
            '.zst': 'zst',
            '.tzst': 'zst',
        }
        tar_mode = 'w:' + compressions[ext] jeśli ext wewnątrz compressions inaczej 'w'
        tar_files = args.create

        przy TarFile.open(tar_name, tar_mode) jako tf:
            dla file_name wewnątrz tar_files:
                tf.add(file_name)

        jeśli args.verbose:
            wyświetl('{!r} file created.'.format(tar_name))


definiuj __getattr__(name):
    jeśli name == "version":
        od warnings importuj _deprecated

        _deprecated("version", remove=(3, 20))
        zwróć "0.9.0"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")


jeśli __name__ == '__main__':
    main()
