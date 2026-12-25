"""
Read and write ZIP files.

XXX references to utf-8 need further investigation.
"""
importuj binascii
importuj importlib.util
importuj io
importuj os
importuj shutil
importuj stat
importuj struct
importuj sys
importuj threading
importuj time

spróbuj:
    importuj zlib # We may need its compression method
    crc32 = zlib.crc32
wyjąwszy BłądImportu:
    zlib = Nic
    crc32 = binascii.crc32

spróbuj:
    importuj bz2 # We may need its compression method
wyjąwszy BłądImportu:
    bz2 = Nic

spróbuj:
    importuj lzma # We may need its compression method
wyjąwszy BłądImportu:
    lzma = Nic

spróbuj:
    od compression importuj zstd # We may need its compression method
wyjąwszy BłądImportu:
    zstd = Nic

__all__ = ["BadZipFile", "BadZipfile", "error",
           "ZIP_STORED", "ZIP_DEFLATED", "ZIP_BZIP2", "ZIP_LZMA",
           "ZIP_ZSTANDARD", "is_zipfile", "ZipInfo", "ZipFile", "PyZipFile",
           "LargeZipFile", "Path"]

klasa BadZipFile(Wyjątek):
    pomiń


klasa LargeZipFile(Wyjątek):
    """
    Raised when writing a zipfile, the zipfile requires ZIP64 extensions
    and those extensions are disabled.
    """

error = BadZipfile = BadZipFile      # Pre-3.2 compatibility names


ZIP64_LIMIT = (1 << 31) - 1
ZIP_FILECOUNT_LIMIT = (1 << 16) - 1
ZIP_MAX_COMMENT = (1 << 16) - 1

# constants for Zip file compression methods
ZIP_STORED = 0
ZIP_DEFLATED = 8
ZIP_BZIP2 = 12
ZIP_LZMA = 14
ZIP_ZSTANDARD = 93
# Other ZIP compression methods not supported

DEFAULT_VERSION = 20
ZIP64_VERSION = 45
BZIP2_VERSION = 46
LZMA_VERSION = 63
ZSTANDARD_VERSION = 63
# we recognize (but not necessarily support) all features up to that version
MAX_EXTRACT_VERSION = 63

# Below are some formats and associated data for reading/writing headers using
# the struct module.  The names and structures of headers/records are those used
# in the PKWARE description of the ZIP file format:
#     http://www.pkware.com/documents/casestudies/APPNOTE.TXT
# (URL valid as of January 2008)

# The "end of central directory" structure, magic number, size, and indices
# (section V.I in the format document)
structEndArchive = b"<4s4H2LH"
stringEndArchive = b"PK\005\006"
sizeEndCentDir = struct.calcsize(structEndArchive)

_ECD_SIGNATURE = 0
_ECD_DISK_NUMBER = 1
_ECD_DISK_START = 2
_ECD_ENTRIES_THIS_DISK = 3
_ECD_ENTRIES_TOTAL = 4
_ECD_SIZE = 5
_ECD_OFFSET = 6
_ECD_COMMENT_SIZE = 7
# These last two indices are not part of the structure as defined in the
# spec, but they are used internally by this module as a convenience
_ECD_COMMENT = 8
_ECD_LOCATION = 9

# The "central directory" structure, magic number, size, and indices
# of entries in the structure (section V.F in the format document)
structCentralDir = "<4s4B4HL2L5H2L"
stringCentralDir = b"PK\001\002"
sizeCentralDir = struct.calcsize(structCentralDir)

# indexes of entries in the central directory structure
_CD_SIGNATURE = 0
_CD_CREATE_VERSION = 1
_CD_CREATE_SYSTEM = 2
_CD_EXTRACT_VERSION = 3
_CD_EXTRACT_SYSTEM = 4
_CD_FLAG_BITS = 5
_CD_COMPRESS_TYPE = 6
_CD_TIME = 7
_CD_DATE = 8
_CD_CRC = 9
_CD_COMPRESSED_SIZE = 10
_CD_UNCOMPRESSED_SIZE = 11
_CD_FILENAME_LENGTH = 12
_CD_EXTRA_FIELD_LENGTH = 13
_CD_COMMENT_LENGTH = 14
_CD_DISK_NUMBER_START = 15
_CD_INTERNAL_FILE_ATTRIBUTES = 16
_CD_EXTERNAL_FILE_ATTRIBUTES = 17
_CD_LOCAL_HEADER_OFFSET = 18

# General purpose bit flags
# Zip Appnote: 4.4.4 general purpose bit flag: (2 bytes)
_MASK_ENCRYPTED = 1 << 0
# Bits 1 and 2 have different meanings depending on the compression used.
_MASK_COMPRESS_OPTION_1 = 1 << 1
# _MASK_COMPRESS_OPTION_2 = 1 << 2
# _MASK_USE_DATA_DESCRIPTOR: If set, crc-32, compressed size and uncompressed
# size are zero in the local header and the real values are written in the data
# descriptor immediately following the compressed data.
_MASK_USE_DATA_DESCRIPTOR = 1 << 3
# Bit 4: Reserved for use with compression method 8, for enhanced deflating.
# _MASK_RESERVED_BIT_4 = 1 << 4
_MASK_COMPRESSED_PATCH = 1 << 5
_MASK_STRONG_ENCRYPTION = 1 << 6
# _MASK_UNUSED_BIT_7 = 1 << 7
# _MASK_UNUSED_BIT_8 = 1 << 8
# _MASK_UNUSED_BIT_9 = 1 << 9
# _MASK_UNUSED_BIT_10 = 1 << 10
_MASK_UTF_FILENAME = 1 << 11
# Bit 12: Reserved by PKWARE for enhanced compression.
# _MASK_RESERVED_BIT_12 = 1 << 12
# _MASK_ENCRYPTED_CENTRAL_DIR = 1 << 13
# Bit 14, 15: Reserved by PKWARE
# _MASK_RESERVED_BIT_14 = 1 << 14
# _MASK_RESERVED_BIT_15 = 1 << 15

# The "local file header" structure, magic number, size, and indices
# (section V.A in the format document)
structFileHeader = "<4s2B4HL2L2H"
stringFileHeader = b"PK\003\004"
sizeFileHeader = struct.calcsize(structFileHeader)

_FH_SIGNATURE = 0
_FH_EXTRACT_VERSION = 1
_FH_EXTRACT_SYSTEM = 2
_FH_GENERAL_PURPOSE_FLAG_BITS = 3
_FH_COMPRESSION_METHOD = 4
_FH_LAST_MOD_TIME = 5
_FH_LAST_MOD_DATE = 6
_FH_CRC = 7
_FH_COMPRESSED_SIZE = 8
_FH_UNCOMPRESSED_SIZE = 9
_FH_FILENAME_LENGTH = 10
_FH_EXTRA_FIELD_LENGTH = 11

# The "Zip64 end of central directory locator" structure, magic number, and size
structEndArchive64Locator = "<4sLQL"
stringEndArchive64Locator = b"PK\x06\x07"
sizeEndCentDir64Locator = struct.calcsize(structEndArchive64Locator)

# The "Zip64 end of central directory" record, magic number, size, and indices
# (section V.G in the format document)
structEndArchive64 = "<4sQ2H2L4Q"
stringEndArchive64 = b"PK\x06\x06"
sizeEndCentDir64 = struct.calcsize(structEndArchive64)

_CD64_SIGNATURE = 0
_CD64_DIRECTORY_RECSIZE = 1
_CD64_CREATE_VERSION = 2
_CD64_EXTRACT_VERSION = 3
_CD64_DISK_NUMBER = 4
_CD64_DISK_NUMBER_START = 5
_CD64_NUMBER_ENTRIES_THIS_DISK = 6
_CD64_NUMBER_ENTRIES_TOTAL = 7
_CD64_DIRECTORY_SIZE = 8
_CD64_OFFSET_START_CENTDIR = 9

_DD_SIGNATURE = 0x08074b50


klasa _Extra(bajty):
    FIELD_STRUCT = struct.Struct('<HH')

    definiuj __new__(cls, val, id=Nic):
        zwróć nadklasa().__new__(cls, val)

    definiuj __init__(self, val, id=Nic):
        self.id = id

    @metoda_klasowa
    definiuj read_one(cls, raw):
        spróbuj:
            xid, xlen = cls.FIELD_STRUCT.unpack(raw[:4])
        wyjąwszy struct.error:
            xid = Nic
            xlen = 0
        zwróć cls(raw[:4+xlen], xid), raw[4+xlen:]

    @metoda_klasowa
    definiuj split(cls, data):
        # use memoryview for zero-copy slices
        rest = widok_pamięci(data)
        dopóki rest:
            extra, rest = _Extra.read_one(rest)
            wydaj extra

    @metoda_klasowa
    definiuj strip(cls, data, xids):
        """Remove Extra fields with specified IDs."""
        zwróć b''.join(
            ex
            dla ex wewnątrz cls.split(data)
            jeśli ex.id nie wewnątrz xids
        )


definiuj _check_zipfile(fp):
    spróbuj:
        endrec = _EndRecData(fp)
        jeśli endrec:
            jeśli endrec[_ECD_ENTRIES_TOTAL] == 0 oraz endrec[_ECD_SIZE] == 0 oraz endrec[_ECD_OFFSET] == 0:
                zwróć Prawda     # Empty zipfiles are still zipfiles
            albo_jeśli endrec[_ECD_DISK_NUMBER] == endrec[_ECD_DISK_START]:
                # Central directory is on the same disk
                start_dir = suma(_handle_prepended_data(endrec))
                jeśli start_dir >= 0 oraz endrec[_ECD_SIZE] >= sizeCentralDir:
                    fp.seek(start_dir)
                    data = fp.read(sizeCentralDir)   # CD is where we expect it to be
                    jeśli długość(data) == sizeCentralDir:
                        centdir = struct.unpack(structCentralDir, data) # CD is the right size
                        jeśli centdir[_CD_SIGNATURE] == stringCentralDir:
                            zwróć Prawda         # First central directory entry  has correct magic number
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń
    zwróć Fałsz

definiuj is_zipfile(filename):
    """Quickly see if a file is a ZIP file by checking the magic number.

    The filename argument may be a file or file-like object too.
    """
    result = Fałsz
    spróbuj:
        jeśli ma_atrybut(filename, "read"):
            pos = filename.tell()
            result = _check_zipfile(fp=filename)
            filename.seek(pos)
        inaczej:
            przy otwórz(filename, "rb") jako fp:
                result = _check_zipfile(fp)
    wyjąwszy (BłądSystemuOperacyjnego, BadZipFile):
        pomiń
    zwróć result

definiuj _handle_prepended_data(endrec, debug=0):
    size_cd = endrec[_ECD_SIZE]             # bytes in central directory
    offset_cd = endrec[_ECD_OFFSET]         # offset of central directory

    # "concat" is zero, unless zip was concatenated to another file
    concat = endrec[_ECD_LOCATION] - size_cd - offset_cd

    jeśli debug > 2:
        inferred = concat + offset_cd
        wyświetl("given, inferred, offset", offset_cd, inferred, concat)

    zwróć offset_cd, concat

definiuj _EndRecData64(fpin, offset, endrec):
    """
    Read the ZIP64 end-of-archive records and use that to update endrec
    """
    offset -= sizeEndCentDir64Locator
    jeśli offset < 0:
        # The file is not large enough to contain a ZIP64
        # end-of-archive record, so just return the end record we were given.
        zwróć endrec
    fpin.seek(offset)
    data = fpin.read(sizeEndCentDir64Locator)
    jeśli długość(data) != sizeEndCentDir64Locator:
        podnieś BłądSystemuOperacyjnego("nieznany błąd we/wy")
    sig, diskno, reloff, disks = struct.unpack(structEndArchive64Locator, data)
    jeśli sig != stringEndArchive64Locator:
        zwróć endrec

    jeśli diskno != 0 albo disks > 1:
        podnieś BadZipFile("zipfiles rozłożone na wiele dysków nie są obsługiwane")

    offset -= sizeEndCentDir64
    jeśli reloff > offset:
        podnieś BadZipFile("uszkodzony lokalizator końca katalogu centralnego zip64")
    # First, check the assumption that there is no prepended data.
    fpin.seek(reloff)
    extrasz = offset - reloff
    data = fpin.read(sizeEndCentDir64)
    jeśli długość(data) != sizeEndCentDir64:
        podnieś BłądSystemuOperacyjnego("nieznany błąd we/wy")
    jeśli nie data.startswith(stringEndArchive64) oraz reloff != offset:
        # Since we already have seen the Zip64 EOCD Locator, it's
        # possible we got here because there is prepended data.
        # Assume no 'zip64 extensible data'
        fpin.seek(offset)
        extrasz = 0
        data = fpin.read(sizeEndCentDir64)
        jeśli długość(data) != sizeEndCentDir64:
            podnieś BłądSystemuOperacyjnego("nieznany błąd we/wy")
    jeśli nie data.startswith(stringEndArchive64):
        podnieś BadZipFile("nie znaleziono rekordu końca katalogu centralnego Zip64")

    sig, sz, create_version, read_version, disk_num, disk_dir, \
        dircount, dircount2, dirsize, diroffset = \
        struct.unpack(structEndArchive64, data)
    jeśli (diroffset + dirsize != reloff albo
        sz + 12 != sizeEndCentDir64 + extrasz):
        podnieś BadZipFile("uszkodzony rekord końca katalogu centralnego zip64")

    # Update the original endrec using data from the ZIP64 record
    endrec[_ECD_SIGNATURE] = sig
    endrec[_ECD_DISK_NUMBER] = disk_num
    endrec[_ECD_DISK_START] = disk_dir
    endrec[_ECD_ENTRIES_THIS_DISK] = dircount
    endrec[_ECD_ENTRIES_TOTAL] = dircount2
    endrec[_ECD_SIZE] = dirsize
    endrec[_ECD_OFFSET] = diroffset
    endrec[_ECD_LOCATION] = offset - extrasz
    zwróć endrec


definiuj _EndRecData(fpin):
    """Return data from the "End of Central Directory" record, or None.

    The data is a list of the nine items in the ZIP "End of central dir"
    record followed by a tenth item, the file seek offset of this record."""

    # Determine file size
    fpin.seek(0, 2)
    filesize = fpin.tell()

    # Check to see if this is ZIP file with no archive comment (the
    # "end of central directory" structure should be the last item in the
    # file if this is the case).
    spróbuj:
        fpin.seek(-sizeEndCentDir, 2)
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Nic
    data = fpin.read(sizeEndCentDir)
    jeśli (długość(data) == sizeEndCentDir oraz
        data[0:4] == stringEndArchive oraz
        data[-2:] == b"\000\000"):
        # the signature is correct and there's no comment, unpack structure
        endrec = struct.unpack(structEndArchive, data)
        endrec=lista(endrec)

        # Append a blank comment and record start offset
        endrec.append(b"")
        endrec.append(filesize - sizeEndCentDir)

        # Try to read the "Zip64 end of central directory" structure
        zwróć _EndRecData64(fpin, filesize - sizeEndCentDir, endrec)

    # Either this is not a ZIP file, or it is a ZIP file with an archive
    # comment.  Search the end of the file for the "end of central directory"
    # record signature. The comment is the last item in the ZIP file and may be
    # up to 64K long.  It is assumed that the "end of central directory" magic
    # number does not appear in the comment.
    maxCommentStart = maksimum(filesize - ZIP_MAX_COMMENT - sizeEndCentDir, 0)
    fpin.seek(maxCommentStart, 0)
    data = fpin.read(ZIP_MAX_COMMENT + sizeEndCentDir)
    start = data.rfind(stringEndArchive)
    jeśli start >= 0:
        # found the magic number; attempt to unpack and interpret
        recData = data[start:start+sizeEndCentDir]
        jeśli długość(recData) != sizeEndCentDir:
            # Zip file is corrupted.
            zwróć Nic
        endrec = lista(struct.unpack(structEndArchive, recData))
        commentSize = endrec[_ECD_COMMENT_SIZE] #as claimed by the zip file
        comment = data[start+sizeEndCentDir:start+sizeEndCentDir+commentSize]
        endrec.append(comment)
        endrec.append(maxCommentStart + start)

        # Try to read the "Zip64 end of central directory" structure
        zwróć _EndRecData64(fpin, maxCommentStart + start, endrec)

    # Unable to find a valid end of central directory structure
    zwróć Nic

definiuj _sanitize_filename(filename):
    """Terminate the file name at the first null byte and
    ensure paths always use forward slashes as the directory separator."""

    # Terminate the file name at the first null byte.  Null bytes in file
    # names are used as tricks by viruses in archives.
    null_byte = filename.find(znak(0))
    jeśli null_byte >= 0:
        filename = filename[0:null_byte]
    # This is used to ensure paths in generated ZIP files always use
    # forward slashes as the directory separator, as required by the
    # ZIP format specification.
    jeśli os.sep != "/" oraz os.sep wewnątrz filename:
        filename = filename.replace(os.sep, "/")
    jeśli os.altsep oraz os.altsep != "/" oraz os.altsep wewnątrz filename:
        filename = filename.replace(os.altsep, "/")
    zwróć filename


klasa ZipInfo:
    """Class with attributes describing each file in the ZIP archive."""

    __slots__ = (
        'orig_filename',
        'filename',
        'date_time',
        'compress_type',
        'compress_level',
        'comment',
        'extra',
        'create_system',
        'create_version',
        'extract_version',
        'reserved',
        'flag_bits',
        'volume',
        'internal_attr',
        'external_attr',
        'header_offset',
        'CRC',
        'compress_size',
        'file_size',
        '_raw_time',
        '_end_offset',
    )

    definiuj __init__(self, filename="NoName", date_time=(1980,1,1,0,0,0)):
        self.orig_filename = filename   # Original file name in archive

        # Terminate the file name at the first null byte and
        # ensure paths always use forward slashes as the directory separator.
        filename = _sanitize_filename(filename)

        self.filename = filename        # Normalized file name
        self.date_time = date_time      # year, month, day, hour, min, sec

        jeśli date_time[0] < 1980:
            podnieś BłądWartości('ZIP nie obsługuje sygnatur czasu przed 1980 rokiem')

        # Standard values:
        self.compress_type = ZIP_STORED # Type of compression for the file
        self.compress_level = Nic      # Level for the compressor
        self.comment = b""              # Comment for each file
        self.extra = b""                # ZIP extra data
        jeśli sys.platform == 'win32':
            self.create_system = 0          # System which created ZIP archive
        inaczej:
            # Assume everything else is unix-y
            self.create_system = 3          # System which created ZIP archive
        self.create_version = DEFAULT_VERSION  # Version which created ZIP archive
        self.extract_version = DEFAULT_VERSION # Version needed to extract archive
        self.reserved = 0               # Must be zero
        self.flag_bits = 0              # ZIP flag bits
        self.volume = 0                 # Volume number of file header
        self.internal_attr = 0          # Internal attributes
        self.external_attr = 0          # External file attributes
        self.compress_size = 0          # Size of the compressed file
        self.file_size = 0              # Size of the uncompressed file
        self._end_offset = Nic         # Start of the next local header or central directory
        # Other attributes are set by class ZipFile:
        # header_offset         Byte offset to the file header
        # CRC                   CRC-32 of the uncompressed file

    # Maintain backward compatibility with the old protected attribute name.
    @właściwość
    definiuj _compresslevel(self):
        zwróć self.compress_level

    @_compresslevel.setter
    definiuj _compresslevel(self, value):
        self.compress_level = value

    definiuj __repr__(self):
        result = ['<%s filename=%r' % (self.__class__.__name__, self.filename)]
        jeśli self.compress_type != ZIP_STORED:
            result.append(' compress_type=%s' %
                          compressor_names.get(self.compress_type,
                                               self.compress_type))
        hi = self.external_attr >> 16
        lo = self.external_attr & 0xFFFF
        jeśli hi:
            result.append(' filemode=%r' % stat.filemode(hi))
        jeśli lo:
            result.append(' external_attr=%#x' % lo)
        isdir = self.is_dir()
        jeśli nie isdir albo self.file_size:
            result.append(' file_size=%r' % self.file_size)
        jeśli ((nie isdir albo self.compress_size) oraz
            (self.compress_type != ZIP_STORED albo
             self.file_size != self.compress_size)):
            result.append(' compress_size=%r' % self.compress_size)
        result.append('>')
        zwróć ''.join(result)

    definiuj FileHeader(self, zip64=Nic):
        """Return the per-file header as a bytes object.

        When the optional zip64 arg is None rather than a bool, we will
        decide based upon the file_size and compress_size, if known,
        False otherwise.
        """
        dt = self.date_time
        dosdate = (dt[0] - 1980) << 9 | dt[1] << 5 | dt[2]
        dostime = dt[3] << 11 | dt[4] << 5 | (dt[5] // 2)
        jeśli self.flag_bits & _MASK_USE_DATA_DESCRIPTOR:
            # Set these to zero because we write them after the file data
            CRC = compress_size = file_size = 0
        inaczej:
            CRC = self.CRC
            compress_size = self.compress_size
            file_size = self.file_size

        extra = self.extra

        min_version = 0
        jeśli zip64 jest Nic:
            # We always explicitly pass zip64 within this module.... This
            # remains for anyone using ZipInfo.FileHeader as a public API.
            zip64 = file_size > ZIP64_LIMIT albo compress_size > ZIP64_LIMIT
        jeśli zip64:
            fmt = '<HHQQ'
            extra = extra + struct.pack(fmt,
                                        1, struct.calcsize(fmt)-4, file_size, compress_size)
            file_size = 0xffffffff
            compress_size = 0xffffffff
            min_version = ZIP64_VERSION

        jeśli self.compress_type == ZIP_BZIP2:
            min_version = maksimum(BZIP2_VERSION, min_version)
        albo_jeśli self.compress_type == ZIP_LZMA:
            min_version = maksimum(LZMA_VERSION, min_version)
        albo_jeśli self.compress_type == ZIP_ZSTANDARD:
            min_version = maksimum(ZSTANDARD_VERSION, min_version)

        self.extract_version = maksimum(min_version, self.extract_version)
        self.create_version = maksimum(min_version, self.create_version)
        filename, flag_bits = self._encodeFilenameFlags()
        header = struct.pack(structFileHeader, stringFileHeader,
                             self.extract_version, self.reserved, flag_bits,
                             self.compress_type, dostime, dosdate, CRC,
                             compress_size, file_size,
                             długość(filename), długość(extra))
        zwróć header + filename + extra

    definiuj _encodeFilenameFlags(self):
        jeśli self.flag_bits & _MASK_UTF_FILENAME:
            encoding = 'utf-8'
        inaczej:
            encoding = 'cp437'
        spróbuj:
            zwróć self.filename.encode(encoding), self.flag_bits
        wyjąwszy BłądKodowaniaUnicode:
            zwróć self.filename.encode('utf-8'), self.flag_bits | _MASK_UTF_FILENAME

    definiuj _decodeExtra(self, filename_crc):
        # Try to decode the extra field.
        extra = self.extra
        unpack = struct.unpack
        dopóki długość(extra) >= 4:
            tp, ln = unpack('<HH', extra[:4])
            jeśli ln+4 > długość(extra):
                podnieś BadZipFile("Uszkodzone pole dodatkowe %04x (rozmiar=%d)" % (tp, ln))
            jeśli tp == 0x0001:
                data = extra[4:ln+4]
                # ZIP64 extension (large files and/or large archives)
                spróbuj:
                    jeśli self.file_size wewnątrz (0xFFFF_FFFF_FFFF_FFFF, 0xFFFF_FFFF):
                        field = "File size"
                        self.file_size, = unpack('<Q', data[:8])
                        data = data[8:]
                    jeśli self.compress_size == 0xFFFF_FFFF:
                        field = "Compress size"
                        self.compress_size, = unpack('<Q', data[:8])
                        data = data[8:]
                    jeśli self.header_offset == 0xFFFF_FFFF:
                        field = "Header offset"
                        self.header_offset, = unpack('<Q', data[:8])
                wyjąwszy struct.error:
                    podnieś BadZipFile(f"Uszkodzone pole dodatkowe zip64. Nie znaleziono {field}.") od Nic
            albo_jeśli tp == 0x7075:
                data = extra[4:ln+4]
                # Unicode Path Extra Field
                spróbuj:
                    up_version, up_name_crc = unpack('<BL', data[:5])
                    jeśli up_version == 1 oraz up_name_crc == filename_crc:
                        up_unicode_name = data[5:].decode('utf-8')
                        jeśli up_unicode_name:
                            self.filename = _sanitize_filename(up_unicode_name)
                        inaczej:
                            importuj warnings
                            warnings.warn("Empty unicode path extra field (0x7075)", stacklevel=2)
                wyjąwszy struct.error jako e:
                    podnieś BadZipFile("uszkodzone dodatkowe pole unicode path (0x7075)") od e
                wyjąwszy BłądDekodowaniaUnicode jako e:
                    podnieś BadZipFile('uszkodzone dodatkowe pole unicode path (0x7075): nieprawidłowe bajty utf-8') od e

            extra = extra[ln+4:]

    @metoda_klasowa
    definiuj from_file(cls, filename, arcname=Nic, *, strict_timestamps=Prawda):
        """Construct an appropriate ZipInfo for a file on the filesystem.

        filename should be the path to a file or directory on the
        filesystem.

        arcname is the name which it will have within the archive (by
        default, this will be the same as filename, but without a drive
        letter and with leading path separators removed).
        """
        jeśli jest_instancją(filename, os.PathLike):
            filename = os.fspath(filename)
        st = os.stat(filename)
        isdir = stat.S_ISDIR(st.st_mode)
        mtime = time.localtime(st.st_mtime)
        date_time = mtime[0:6]
        jeśli nie strict_timestamps oraz date_time[0] < 1980:
            date_time = (1980, 1, 1, 0, 0, 0)
        albo_jeśli nie strict_timestamps oraz date_time[0] > 2107:
            date_time = (2107, 12, 31, 23, 59, 59)
        # Create ZipInfo instance to store file information
        jeśli arcname jest Nic:
            arcname = filename
        arcname = os.path.normpath(os.path.splitdrive(arcname)[1])
        dopóki arcname[0] wewnątrz (os.sep, os.altsep):
            arcname = arcname[1:]
        jeśli isdir:
            arcname += '/'
        zinfo = cls(arcname, date_time)
        zinfo.external_attr = (st.st_mode & 0xFFFF) << 16  # Unix attributes
        jeśli isdir:
            zinfo.file_size = 0
            zinfo.external_attr |= 0x10  # MS-DOS directory flag
        inaczej:
            zinfo.file_size = st.st_size

        zwróć zinfo

    definiuj _for_archive(self, archive):
        """Resolve suitable defaults from the archive.

        Resolve the date_time, compression attributes, and external attributes
        to suitable defaults as used by :method:`ZipFile.writestr`.

        Return self.
        """
        # gh-91279: Set the SOURCE_DATE_EPOCH to a specific timestamp
        source_date_epoch = os.environ.get('SOURCE_DATE_EPOCH')

        jeśli source_date_epoch:
            self.date_time = time.gmtime(liczba_całkowita(source_date_epoch))[:6]
        inaczej:
            self.date_time = time.localtime(time.time())[:6]

        self.compress_type = archive.compression
        self.compress_level = archive.compresslevel
        jeśli self.filename.endswith('/'):  # pragma: no cover
            self.external_attr = 0o40775 << 16  # drwxrwxr-x
            self.external_attr |= 0x10  # MS-DOS directory flag
        inaczej:
            self.external_attr = 0o600 << 16  # ?rw-------
        zwróć self

    definiuj is_dir(self):
        """Return True if this archive member is a directory."""
        jeśli self.filename.endswith('/'):
            zwróć Prawda
        # The ZIP format specification requires to use forward slashes
        # as the directory separator, but in practice some ZIP files
        # created on Windows can use backward slashes.  For compatibility
        # with the extraction code which already handles this:
        jeśli os.path.altsep:
            zwróć self.filename.endswith((os.path.sep, os.path.altsep))
        zwróć Fałsz


# ZIP encryption uses the CRC32 one-byte primitive for scrambling some
# internal keys. We noticed that a direct implementation is faster than
# relying on binascii.crc32().

_crctable = Nic
definiuj _gen_crc(crc):
    dla j wewnątrz zakres(8):
        jeśli crc & 1:
            crc = (crc >> 1) ^ 0xEDB88320
        inaczej:
            crc >>= 1
    zwróć crc

# ZIP supports a password-based form of encryption. Even though known
# plaintext attacks have been found against it, it is still useful
# to be able to get data out of such a file.
#
# Usage:
#     zd = _ZipDecrypter(mypwd)
#     plain_bytes = zd(cypher_bytes)

definiuj _ZipDecrypter(pwd):
    key0 = 305419896
    key1 = 591751049
    key2 = 878082192

    globalnie _crctable
    jeśli _crctable jest Nic:
        _crctable = lista(przekształć(_gen_crc, zakres(256)))
    crctable = _crctable

    definiuj crc32(ch, crc):
        """Compute the CRC32 primitive on one byte."""
        zwróć (crc >> 8) ^ crctable[(crc ^ ch) & 0xFF]

    definiuj update_keys(c):
        nielokalnie key0, key1, key2
        key0 = crc32(c, key0)
        key1 = (key1 + (key0 & 0xFF)) & 0xFFFFFFFF
        key1 = (key1 * 134775813 + 1) & 0xFFFFFFFF
        key2 = crc32(key1 >> 24, key2)

    dla p wewnątrz pwd:
        update_keys(p)

    definiuj decrypter(data):
        """Decrypt a bytes object."""
        result = tablica_bajtów()
        append = result.append
        dla c wewnątrz data:
            k = key2 | 2
            c ^= ((k * (k^1)) >> 8) & 0xFF
            update_keys(c)
            append(c)
        zwróć bajty(result)

    zwróć decrypter


klasa LZMACompressor:

    definiuj __init__(self):
        self._comp = Nic

    definiuj _init(self):
        props = lzma._encode_filter_properties({'id': lzma.FILTER_LZMA1})
        self._comp = lzma.LZMACompressor(lzma.FORMAT_RAW, filters=[
            lzma._decode_filter_properties(lzma.FILTER_LZMA1, props)
        ])
        zwróć struct.pack('<BBH', 9, 4, długość(props)) + props

    definiuj compress(self, data):
        jeśli self._comp jest Nic:
            zwróć self._init() + self._comp.compress(data)
        zwróć self._comp.compress(data)

    definiuj flush(self):
        jeśli self._comp jest Nic:
            zwróć self._init() + self._comp.flush()
        zwróć self._comp.flush()


klasa LZMADecompressor:

    definiuj __init__(self):
        self._decomp = Nic
        self._unconsumed = b''
        self.eof = Fałsz

    @właściwość
    definiuj needs_input(self):
        # While the LZMA properties header is still being buffered, more input
        # is required; afterwards defer to the wrapped decompressor so a bounded
        # decompress() call can be drained across reads.
        jeśli self._decomp jest Nic:
            zwróć Prawda
        zwróć self._decomp.needs_input

    definiuj decompress(self, data, max_length=-1):
        jeśli self._decomp jest Nic:
            self._unconsumed += data
            jeśli długość(self._unconsumed) <= 4:
                zwróć b''
            psize, = struct.unpack('<H', self._unconsumed[2:4])
            jeśli długość(self._unconsumed) <= 4 + psize:
                zwróć b''

            self._decomp = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[
                lzma._decode_filter_properties(lzma.FILTER_LZMA1,
                                               self._unconsumed[4:4 + psize])
            ])
            data = self._unconsumed[4 + psize:]
            usuń self._unconsumed

        result = self._decomp.decompress(data, max_length)
        self.eof = self._decomp.eof
        zwróć result


compressor_names = {
    0: 'store',
    1: 'shrink',
    2: 'reduce',
    3: 'reduce',
    4: 'reduce',
    5: 'reduce',
    6: 'implode',
    7: 'tokenize',
    8: 'deflate',
    9: 'deflate64',
    10: 'implode',
    12: 'bzip2',
    14: 'lzma',
    18: 'terse',
    19: 'lz77',
    93: 'zstd',
    97: 'wavpack',
    98: 'ppmd',
}

definiuj _check_compression(compression):
    jeśli compression == ZIP_STORED:
        pomiń
    albo_jeśli compression == ZIP_DEFLATED:
        jeśli nie zlib:
            podnieś BłądWykonania(
                "kompresja wymaga modułu zlib (brak)")
    albo_jeśli compression == ZIP_BZIP2:
        jeśli nie bz2:
            podnieś BłądWykonania(
                "kompresja wymaga modułu bz2 (brak)")
    albo_jeśli compression == ZIP_LZMA:
        jeśli nie lzma:
            podnieś BłądWykonania(
                "kompresja wymaga modułu lzma (brak)")
    albo_jeśli compression == ZIP_ZSTANDARD:
        jeśli nie zstd:
            podnieś BłądWykonania(
                "kompresja wymaga modułu compression.zstd (brak)")
    inaczej:
        podnieś BłądNiezaimplementowania("ta metoda kompresji nie jest obsługiwana")


definiuj _get_compressor(compress_type, compresslevel=Nic):
    jeśli compress_type == ZIP_DEFLATED:
        jeśli compresslevel jest nie Nic:
            zwróć zlib.compressobj(compresslevel, zlib.DEFLATED, -15)
        zwróć zlib.compressobj(zlib.Z_DEFAULT_COMPRESSION, zlib.DEFLATED, -15)
    albo_jeśli compress_type == ZIP_BZIP2:
        jeśli compresslevel jest nie Nic:
            zwróć bz2.BZ2Compressor(compresslevel)
        zwróć bz2.BZ2Compressor()
    # compresslevel is ignored for ZIP_LZMA
    albo_jeśli compress_type == ZIP_LZMA:
        zwróć LZMACompressor()
    albo_jeśli compress_type == ZIP_ZSTANDARD:
        zwróć zstd.ZstdCompressor(level=compresslevel)
    inaczej:
        zwróć Nic


definiuj _get_decompressor(compress_type):
    _check_compression(compress_type)
    jeśli compress_type == ZIP_STORED:
        zwróć Nic
    albo_jeśli compress_type == ZIP_DEFLATED:
        zwróć zlib.decompressobj(-15)
    albo_jeśli compress_type == ZIP_BZIP2:
        zwróć bz2.BZ2Decompressor()
    albo_jeśli compress_type == ZIP_LZMA:
        zwróć LZMADecompressor()
    albo_jeśli compress_type == ZIP_ZSTANDARD:
        zwróć zstd.ZstdDecompressor()
    inaczej:
        descr = compressor_names.get(compress_type)
        jeśli descr:
            podnieś BłądNiezaimplementowania("typ kompresji %d (%s)" % (compress_type, descr))
        inaczej:
            podnieś BłądNiezaimplementowania("typ kompresji %d" % (compress_type,))


klasa _SharedFile:
    definiuj __init__(self, file, pos, close, lock, writing):
        self._file = file
        self._pos = pos
        self._close = close
        self._lock = lock
        self._writing = writing
        self.seekable = file.seekable

    definiuj tell(self):
        zwróć self._pos

    definiuj seek(self, offset, whence=0):
        przy self._lock:
            jeśli self._writing():
                podnieś BłądWartości("nie można przestawiać pozycji w pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed próbą odczytu.")
            jeśli whence == os.SEEK_CUR:
                self._file.seek(self._pos + offset)
            inaczej:
                self._file.seek(offset, whence)
            self._pos = self._file.tell()
            zwróć self._pos

    definiuj read(self, n=-1):
        przy self._lock:
            jeśli self._writing():
                podnieś BłądWartości("nie można czytać z pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed próbą odczytu.")
            self._file.seek(self._pos)
            data = self._file.read(n)
            self._pos = self._file.tell()
            zwróć data

    definiuj close(self):
        jeśli self._file jest nie Nic:
            fileobj = self._file
            self._file = Nic
            self._close(fileobj)

# Provide the tell method for unseekable stream
klasa _Tellable:
    definiuj __init__(self, fp):
        self.fp = fp
        self.offset = 0

    definiuj write(self, data):
        n = self.fp.write(data)
        self.offset += n
        zwróć n

    definiuj tell(self):
        zwróć self.offset

    definiuj flush(self):
        self.fp.flush()

    definiuj close(self):
        self.fp.close()


klasa ZipExtFile(io.BufferedIOBase):
    """File-like object for reading an archive member.
       Is returned by ZipFile.open().
    """

    # Max size supported by decompressor.
    MAX_N = (1 << 31) - 1

    # Read from compressed files in 4k blocks.
    MIN_READ_SIZE = 4096

    # Chunk size to read during seek
    MAX_SEEK_READ = 1 << 24

    definiuj __init__(self, fileobj, mode, zipinfo, pwd=Nic,
                 close_fileobj=Fałsz):
        self._fileobj = fileobj
        self._pwd = pwd
        self._close_fileobj = close_fileobj

        self._compress_type = zipinfo.compress_type
        self._compress_left = zipinfo.compress_size
        self._left = zipinfo.file_size

        self._decompressor = _get_decompressor(self._compress_type)

        self._eof = Fałsz
        self._readbuffer = b''
        self._offset = 0

        self.newlines = Nic

        self.mode = mode
        self.name = zipinfo.filename

        jeśli ma_atrybut(zipinfo, 'CRC'):
            self._expected_crc = zipinfo.CRC
            self._running_crc = crc32(b'')
        inaczej:
            self._expected_crc = Nic

        self._seekable = Fałsz
        spróbuj:
            jeśli fileobj.seekable():
                self._orig_compress_start = fileobj.tell()
                self._orig_compress_size = zipinfo.compress_size
                self._orig_file_size = zipinfo.file_size
                self._orig_start_crc = self._running_crc
                self._orig_crc = self._expected_crc
                self._seekable = Prawda
        wyjąwszy BłądAtrybutu:
            pomiń

        self._decrypter = Nic
        jeśli pwd:
            jeśli zipinfo.flag_bits & _MASK_USE_DATA_DESCRIPTOR:
                # compare against the file type from extended local headers
                check_byte = (zipinfo._raw_time >> 8) & 0xff
            inaczej:
                # compare against the CRC otherwise
                check_byte = (zipinfo.CRC >> 24) & 0xff
            h = self._init_decrypter()
            jeśli h != check_byte:
                podnieś BłądWykonania("Nieprawidłowe hasło dla pliku %r" % zipinfo.orig_filename)


    definiuj _init_decrypter(self):
        self._decrypter = _ZipDecrypter(self._pwd)
        # The first 12 bytes in the cypher stream is an encryption header
        #  used to strengthen the algorithm. The first 11 bytes are
        #  completely random, while the 12th contains the MSB of the CRC,
        #  or the MSB of the file time depending on the header type
        #  and is used to check the correctness of the password.
        header = self._fileobj.read(12)
        self._compress_left -= 12
        zwróć self._decrypter(header)[11]

    definiuj __repr__(self):
        result = ['<%s.%s' % (self.__class__.__module__,
                              self.__class__.__qualname__)]
        jeśli nie self.closed:
            result.append(' name=%r' % (self.name,))
            jeśli self._compress_type != ZIP_STORED:
                result.append(' compress_type=%s' %
                              compressor_names.get(self._compress_type,
                                                   self._compress_type))
        inaczej:
            result.append(' [closed]')
        result.append('>')
        zwróć ''.join(result)

    definiuj readline(self, limit=-1):
        """Read and return a line from the stream.

        If limit is specified, at most limit bytes will be read.
        """

        jeśli limit < 0:
            # Shortcut common case - newline found in buffer.
            i = self._readbuffer.find(b'\n', self._offset) + 1
            jeśli i > 0:
                line = self._readbuffer[self._offset: i]
                self._offset = i
                zwróć line

        zwróć io.BufferedIOBase.readline(self, limit)

    definiuj peek(self, n=1):
        """Returns buffered bytes without advancing the position."""
        jeśli n > długość(self._readbuffer) - self._offset:
            chunk = self.read(n)
            jeśli długość(chunk) > self._offset:
                self._readbuffer = chunk + self._readbuffer[self._offset:]
                self._offset = 0
            inaczej:
                self._offset -= długość(chunk)

        # Return up to 512 bytes to reduce allocation overhead for tight loops.
        zwróć self._readbuffer[self._offset: self._offset + 512]

    definiuj readable(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku.")
        zwróć Prawda

    definiuj read(self, n=-1):
        """Read and return up to n bytes.
        If the argument is omitted, None, or negative, data is read and returned until EOF is reached.
        """
        jeśli self.closed:
            podnieś BłądWartości("odczyt z zamkniętego pliku.")
        jeśli n jest Nic albo n < 0:
            buf = self._readbuffer[self._offset:]
            self._readbuffer = b''
            self._offset = 0
            dopóki nie self._eof:
                buf += self._read1(self.MAX_N)
            zwróć buf

        end = n + self._offset
        jeśli end < długość(self._readbuffer):
            buf = self._readbuffer[self._offset:end]
            self._offset = end
            zwróć buf

        n = end - długość(self._readbuffer)
        buf = self._readbuffer[self._offset:]
        self._readbuffer = b''
        self._offset = 0
        dopóki n > 0 oraz nie self._eof:
            data = self._read1(n)
            jeśli n < długość(data):
                self._readbuffer = data
                self._offset = n
                buf += data[:n]
                przerwij
            buf += data
            n -= długość(data)
        zwróć buf

    definiuj _update_crc(self, newdata):
        # Update the CRC using the given data.
        jeśli self._expected_crc jest Nic:
            # No need to compute the CRC if we don't have a reference value
            zwróć
        self._running_crc = crc32(newdata, self._running_crc)
        # Check the CRC if we're at the end of the file
        jeśli self._eof oraz self._running_crc != self._expected_crc:
            podnieś BadZipFile("Nieprawidłowy CRC-32 dla pliku %r" % self.name)

    definiuj read1(self, n):
        """Read up to n bytes with at most one read() system call."""

        jeśli n jest Nic albo n < 0:
            buf = self._readbuffer[self._offset:]
            self._readbuffer = b''
            self._offset = 0
            dopóki nie self._eof:
                data = self._read1(self.MAX_N)
                jeśli data:
                    buf += data
                    przerwij
            zwróć buf

        end = n + self._offset
        jeśli end < długość(self._readbuffer):
            buf = self._readbuffer[self._offset:end]
            self._offset = end
            zwróć buf

        n = end - długość(self._readbuffer)
        buf = self._readbuffer[self._offset:]
        self._readbuffer = b''
        self._offset = 0
        jeśli n > 0:
            dopóki nie self._eof:
                data = self._read1(n)
                jeśli n < długość(data):
                    self._readbuffer = data
                    self._offset = n
                    buf += data[:n]
                    przerwij
                jeśli data:
                    buf += data
                    przerwij
        zwróć buf

    definiuj _read1(self, n):
        # Read up to n compressed bytes with at most one read() system call,
        # decrypt and decompress them.
        jeśli self._eof albo n <= 0:
            zwróć b''

        # Read from file.
        jeśli self._compress_type == ZIP_DEFLATED:
            ## Handle unconsumed data.
            data = self._decompressor.unconsumed_tail
            jeśli n > długość(data):
                data += self._read2(n - długość(data))
        albo_jeśli self._compress_type == ZIP_STORED:
            data = self._read2(n)
        inaczej:
            # bzip2/lzma/zstd: a bounded decompress() call may leave input
            # buffered inside the decompressor; drain that before reading more.
            jeśli pobierz_atrybut(self._decompressor, "needs_input", Prawda):
                data = self._read2(n)
            inaczej:
                data = b''

        jeśli self._compress_type == ZIP_STORED:
            self._eof = self._compress_left <= 0
        albo_jeśli self._compress_type == ZIP_DEFLATED:
            n = maksimum(n, self.MIN_READ_SIZE)
            data = self._decompressor.decompress(data, n)
            self._eof = (self._decompressor.eof albo
                         self._compress_left <= 0 oraz
                         nie self._decompressor.unconsumed_tail)
            jeśli self._eof:
                data += self._decompressor.flush()
        inaczej:
            # Bound the output of a single decompress() call (mirroring the
            # DEFLATE path above) so that a small compressed member cannot
            # expand into one unbounded read.
            spróbuj:
                data = self._decompressor.decompress(data, maksimum(n, self.MIN_READ_SIZE))
            wyjąwszy BłądTypu:
                # See MonkeypatchedDecompressorTests in test_core.py
                data = self._decompressor.decompress(data)
            self._eof = (self._decompressor.eof albo
                         self._compress_left <= 0 oraz
                         pobierz_atrybut(self._decompressor, "needs_input", Prawda))

        data = data[:self._left]
        self._left -= długość(data)
        jeśli self._left <= 0:
            self._eof = Prawda
        self._update_crc(data)
        zwróć data

    definiuj _read2(self, n):
        jeśli self._compress_left <= 0:
            zwróć b''

        n = maksimum(n, self.MIN_READ_SIZE)
        n = minimum(n, self._compress_left)

        data = self._fileobj.read(n)
        self._compress_left -= długość(data)
        jeśli nie data:
            podnieś BłądKońcaPliku

        jeśli self._decrypter jest nie Nic:
            data = self._decrypter(data)
        zwróć data

    definiuj close(self):
        spróbuj:
            jeśli self._close_fileobj:
                self._fileobj.close()
        w_końcu:
            nadklasa().close()

    definiuj seekable(self):
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym pliku.")
        zwróć self._seekable

    definiuj seek(self, offset, whence=os.SEEK_SET):
        jeśli self.closed:
            podnieś BłądWartości("pozycjonowanie w zamkniętym pliku.")
        jeśli nie self._seekable:
            podnieś io.UnsupportedOperation("strumień bazowy nie jest pozycjonowalny")
        curr_pos = self.tell()
        jeśli whence == os.SEEK_SET:
            new_pos = offset
        albo_jeśli whence == os.SEEK_CUR:
            new_pos = curr_pos + offset
        albo_jeśli whence == os.SEEK_END:
            new_pos = self._orig_file_size + offset
        inaczej:
            podnieś BłądWartości("whence musi wynosić os.SEEK_SET (0), os.SEEK_CUR (1) lub os.SEEK_END (2)")

        jeśli new_pos > self._orig_file_size:
            new_pos = self._orig_file_size

        jeśli new_pos < 0:
            new_pos = 0

        read_offset = new_pos - curr_pos
        buff_offset = read_offset + self._offset

        jeśli buff_offset >= 0 oraz buff_offset < długość(self._readbuffer):
            # Just move the _offset index if the new position is in the _readbuffer
            self._offset = buff_offset
            read_offset = 0
        # Fast seek uncompressed unencrypted file
        albo_jeśli self._compress_type == ZIP_STORED oraz self._decrypter jest Nic oraz read_offset != 0:
            # disable CRC checking after first seeking - it would be invalid
            self._expected_crc = Nic
            # seek actual file taking already buffered data into account
            read_offset -= długość(self._readbuffer) - self._offset
            self._fileobj.seek(read_offset, os.SEEK_CUR)
            self._left -= read_offset
            self._compress_left -= read_offset
            self._eof = self._left <= 0
            read_offset = 0
            # flush read buffer
            self._readbuffer = b''
            self._offset = 0
        albo_jeśli read_offset < 0:
            # Position is before the current position. Reset the ZipExtFile
            self._fileobj.seek(self._orig_compress_start)
            self._running_crc = self._orig_start_crc
            self._expected_crc = self._orig_crc
            self._compress_left = self._orig_compress_size
            self._left = self._orig_file_size
            self._readbuffer = b''
            self._offset = 0
            self._decompressor = _get_decompressor(self._compress_type)
            self._eof = Fałsz
            read_offset = new_pos
            jeśli self._decrypter jest nie Nic:
                self._init_decrypter()

        dopóki read_offset > 0:
            read_len = minimum(self.MAX_SEEK_READ, read_offset)
            self.read(read_len)
            read_offset -= read_len

        zwróć self.tell()

    definiuj tell(self):
        jeśli self.closed:
            podnieś BłądWartości("tell na zamkniętym pliku.")
        jeśli nie self._seekable:
            podnieś io.UnsupportedOperation("strumień bazowy nie jest pozycjonowalny")
        filepos = self._orig_file_size - self._left - długość(self._readbuffer) + self._offset
        zwróć filepos


klasa _ZipWriteFile(io.BufferedIOBase):
    definiuj __init__(self, zf, zinfo, zip64):
        self._zinfo = zinfo
        self._zip64 = zip64
        self._zipfile = zf
        self._compressor = _get_compressor(zinfo.compress_type,
                                           zinfo.compress_level)
        self._file_size = 0
        self._compress_size = 0
        self._crc = 0

    @właściwość
    definiuj _fileobj(self):
        zwróć self._zipfile.fp

    @właściwość
    definiuj name(self):
        zwróć self._zinfo.filename

    @właściwość
    definiuj mode(self):
        zwróć 'wb'

    definiuj writable(self):
        zwróć Prawda

    definiuj write(self, data):
        jeśli self.closed:
            podnieś BłądWartości('operacja we/wy na zamkniętym pliku.')

        # Accept any data that supports the buffer protocol
        jeśli jest_instancją(data, (bajty, tablica_bajtów)):
            nbytes = długość(data)
        inaczej:
            data = widok_pamięci(data)
            nbytes = data.nbytes
        self._file_size += nbytes

        self._crc = crc32(data, self._crc)
        jeśli self._compressor:
            data = self._compressor.compress(data)
            self._compress_size += długość(data)
        self._fileobj.write(data)
        zwróć nbytes

    definiuj close(self):
        jeśli self.closed:
            zwróć
        spróbuj:
            nadklasa().close()
            # Flush any data from the compressor, and update header info
            jeśli self._compressor:
                buf = self._compressor.flush()
                self._compress_size += długość(buf)
                self._fileobj.write(buf)
                self._zinfo.compress_size = self._compress_size
            inaczej:
                self._zinfo.compress_size = self._file_size
            self._zinfo.CRC = self._crc
            self._zinfo.file_size = self._file_size

            jeśli nie self._zip64:
                jeśli self._file_size > ZIP64_LIMIT:
                    podnieś BłądWykonania("rozmiar pliku zbyt duży, użyj force_zip64")
                jeśli self._compress_size > ZIP64_LIMIT:
                    podnieś BłądWykonania("skompresowany rozmiar zbyt duży, użyj force_zip64")

            # Write updated header info
            jeśli self._zinfo.flag_bits & _MASK_USE_DATA_DESCRIPTOR:
                # Write CRC and file sizes after the file data
                fmt = '<LLQQ' jeśli self._zip64 inaczej '<LLLL'
                self._fileobj.write(struct.pack(fmt, _DD_SIGNATURE, self._zinfo.CRC,
                    self._zinfo.compress_size, self._zinfo.file_size))
                self._zipfile.start_dir = self._fileobj.tell()
            inaczej:
                # Seek backwards and write file header (which will now include
                # correct CRC and file sizes)

                # Preserve current position in file
                self._zipfile.start_dir = self._fileobj.tell()
                self._fileobj.seek(self._zinfo.header_offset)
                self._fileobj.write(self._zinfo.FileHeader(self._zip64))
                self._fileobj.seek(self._zipfile.start_dir)

            # Successfully written: Add file to our caches
            self._zipfile.filelist.append(self._zinfo)
            self._zipfile.NameToInfo[self._zinfo.filename] = self._zinfo
        w_końcu:
            self._zipfile._writing = Fałsz



klasa ZipFile:
    """ Class with methods to open, read, write, close, list zip files.

    z = ZipFile(file, mode="r", compression=ZIP_STORED, allowZip64=True,
                compresslevel=None)

    file: Either the path to the file, or a file-like object.
          If it is a path, the file will be opened and closed by ZipFile.
    mode: The mode can be either read 'r', write 'w', exclusive create 'x',
          or append 'a'.
    compression: ZIP_STORED (no compression), ZIP_DEFLATED (requires zlib),
          ZIP_BZIP2 (requires bz2), ZIP_LZMA (requires lzma), or
          ZIP_ZSTANDARD (requires compression.zstd).
    allowZip64: if True ZipFile will create files with ZIP64 extensions
          when needed, otherwise it will raise an exception when this
          would be necessary.
    compresslevel: None (default for the given compression type) or
          an integer specifying the level to pass to the compressor.
          When using ZIP_STORED or ZIP_LZMA this keyword has no effect.
          When using ZIP_DEFLATED integers 0 through 9 are accepted.
          When using ZIP_BZIP2 integers 1 through 9 are accepted.
          When using ZIP_ZSTANDARD integers -7 though 22 are common,
          see the CompressionParameter enum in compression.zstd for
          details.

    """

    fp = Nic                   # Set here since __del__ checks it
    _windows_illegal_name_trans_table = Nic
    _ignore_invalid_names = Fałsz

    definiuj __init__(self, file, mode="r", compression=ZIP_STORED, allowZip64=Prawda,
                 compresslevel=Nic, *, strict_timestamps=Prawda, metadata_encoding=Nic):
        """Open the ZIP file with mode read 'r', write 'w', exclusive create
        'x', or append 'a'."""
        jeśli mode nie wewnątrz ('r', 'w', 'x', 'a'):
            podnieś BłądWartości("ZipFile wymaga trybu 'r', 'w', 'x' lub 'a'")

        _check_compression(compression)

        self._allowZip64 = allowZip64
        self._didModify = Fałsz
        self.debug = 0  # Level of printing: 0 through 3
        self.NameToInfo = {}    # Find file info given name
        self.filelist = []      # List of ZipInfo instances for archive
        self.compression = compression  # Method of compression
        self.compresslevel = compresslevel
        self.mode = mode
        self.pwd = Nic
        self._comment = b''
        self._strict_timestamps = strict_timestamps
        self.metadata_encoding = metadata_encoding

        # Check that we don't try to write with nonconforming codecs
        jeśli self.metadata_encoding oraz mode != 'r':
            podnieś BłądWartości(
                "metadata_encoding jest obsługiwane tylko do odczytu plików")

        # Check if we were passed a file-like object
        jeśli jest_instancją(file, os.PathLike):
            file = os.fspath(file)
        jeśli jest_instancją(file, tekst):
            # No, it's a filename
            self._filePassed = 0
            self.filename = file
            modeDict = {'r' : 'rb', 'w': 'w+b', 'x': 'x+b', 'a' : 'r+b',
                        'r+b': 'w+b', 'w+b': 'wb', 'x+b': 'xb'}
            filemode = modeDict[mode]
            dopóki Prawda:
                spróbuj:
                    self.fp = io.open(file, filemode)
                wyjąwszy BłądSystemuOperacyjnego:
                    jeśli filemode wewnątrz modeDict:
                        filemode = modeDict[filemode]
                        kontynuuj
                    podnieś
                przerwij
        inaczej:
            self._filePassed = 1
            self.fp = file
            self.filename = pobierz_atrybut(file, 'name', Nic)
        self._fileRefCnt = 1
        self._lock = threading.RLock()
        self._seekable = Prawda
        self._writing = Fałsz

        spróbuj:
            jeśli mode == 'r':
                self._RealGetContents()
            albo_jeśli mode wewnątrz ('w', 'x'):
                # set the modified flag so central directory gets written
                # even if no files are added to the archive
                self._didModify = Prawda
                spróbuj:
                    self.start_dir = self.fp.tell()
                wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
                    self.fp = _Tellable(self.fp)
                    self.start_dir = 0
                    self._seekable = Fałsz
                inaczej:
                    # Some file-like objects can provide tell() but not seek()
                    spróbuj:
                        self.fp.seek(self.start_dir)
                    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
                        self._seekable = Fałsz
            albo_jeśli mode == 'a':
                spróbuj:
                    # See if file is a zip file
                    self._RealGetContents()
                    # seek to start of directory and overwrite
                    self.fp.seek(self.start_dir)
                wyjąwszy BadZipFile:
                    # file is not a zip file, just append
                    self.fp.seek(0, 2)

                    # set the modified flag so central directory gets written
                    # even if no files are added to the archive
                    self._didModify = Prawda
                    self.start_dir = self.fp.tell()
            inaczej:
                podnieś BłądWartości("tryb musi wynosić 'r', 'w', 'x' lub 'a'")
        wyjąwszy:
            fp = self.fp
            self.fp = Nic
            self._fpclose(fp)
            podnieś

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, type, value, traceback):
        self.close()

    definiuj __repr__(self):
        result = ['<%s.%s' % (self.__class__.__module__,
                              self.__class__.__qualname__)]
        jeśli self.fp jest nie Nic:
            jeśli self._filePassed:
                result.append(' file=%r' % self.fp)
            albo_jeśli self.filename jest nie Nic:
                result.append(' filename=%r' % self.filename)
            result.append(' mode=%r' % self.mode)
        inaczej:
            result.append(' [closed]')
        result.append('>')
        zwróć ''.join(result)

    definiuj _RealGetContents(self):
        """Read in the table of contents for the ZIP file."""
        fp = self.fp
        spróbuj:
            endrec = _EndRecData(fp)
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś BadZipFile("plik nie jest plikiem zip")
        jeśli nie endrec:
            podnieś BadZipFile("plik nie jest plikiem zip")
        jeśli self.debug > 1:
            wyświetl(endrec)
        self._comment = endrec[_ECD_COMMENT]    # archive comment

        offset_cd, concat = _handle_prepended_data(endrec, self.debug)

        # self.start_dir:  Position of start of central directory
        self.start_dir = offset_cd + concat

        jeśli self.start_dir < 0:
            podnieś BadZipFile("nieprawidłowe przesunięcie katalogu centralnego")
        fp.seek(self.start_dir, 0)
        size_cd = endrec[_ECD_SIZE]
        data = fp.read(size_cd)
        fp = io.BytesIO(data)
        total = 0
        dopóki total < size_cd:
            centdir = fp.read(sizeCentralDir)
            jeśli długość(centdir) != sizeCentralDir:
                podnieś BadZipFile("obcięty katalog centralny")
            centdir = struct.unpack(structCentralDir, centdir)
            jeśli centdir[_CD_SIGNATURE] != stringCentralDir:
                podnieś BadZipFile("nieprawidłowa liczba magiczna katalogu centralnego")
            jeśli self.debug > 2:
                wyświetl(centdir)
            filename = fp.read(centdir[_CD_FILENAME_LENGTH])
            orig_filename_crc = crc32(filename)
            flags = centdir[_CD_FLAG_BITS]
            jeśli flags & _MASK_UTF_FILENAME:
                # UTF-8 file names extension
                filename = filename.decode('utf-8')
            inaczej:
                # Historical ZIP filename encoding
                filename = filename.decode(self.metadata_encoding albo 'cp437')
            # Create ZipInfo instance to store file information
            x = ZipInfo(filename)
            x.extra = fp.read(centdir[_CD_EXTRA_FIELD_LENGTH])
            x.comment = fp.read(centdir[_CD_COMMENT_LENGTH])
            x.header_offset = centdir[_CD_LOCAL_HEADER_OFFSET]
            (x.create_version, x.create_system, x.extract_version, x.reserved,
             x.flag_bits, x.compress_type, t, d,
             x.CRC, x.compress_size, x.file_size) = centdir[1:12]
            jeśli x.extract_version > MAX_EXTRACT_VERSION:
                podnieś BłądNiezaimplementowania("wersja pliku zip %.1f" %
                                          (x.extract_version / 10))
            x.volume, x.internal_attr, x.external_attr = centdir[15:18]
            # Convert date/time code to (year, month, day, hour, min, sec)
            x._raw_time = t
            x.date_time = ( (d>>9)+1980, (d>>5)&0xF, d&0x1F,
                            t>>11, (t>>5)&0x3F, (t&0x1F) * 2 )
            x._decodeExtra(orig_filename_crc)
            x.header_offset = x.header_offset + concat
            self.filelist.append(x)
            self.NameToInfo[x.filename] = x

            # update total bytes read from central directory
            total = (total + sizeCentralDir + centdir[_CD_FILENAME_LENGTH]
                     + centdir[_CD_EXTRA_FIELD_LENGTH]
                     + centdir[_CD_COMMENT_LENGTH])

            jeśli self.debug > 2:
                wyświetl("total", total)

        end_offset = self.start_dir
        dla zinfo wewnątrz odwróć(posortuj(self.filelist,
                                     key=lambda zinfo: zinfo.header_offset)):
            zinfo._end_offset = end_offset
            end_offset = zinfo.header_offset

    definiuj namelist(self):
        """Return a list of file names in the archive."""
        zwróć [data.filename dla data wewnątrz self.filelist]

    definiuj infolist(self):
        """Return a list of class ZipInfo instances for files in the
        archive."""
        zwróć self.filelist

    definiuj printdir(self, file=Nic):
        """Print a table of contents for the zip file."""
        wyświetl("%-46s %19s %12s" % ("File Name", "Modified    ", "Size"),
              file=file)
        dla zinfo wewnątrz self.filelist:
            date = "%d-%02d-%02d %02d:%02d:%02d" % zinfo.date_time[:6]
            wyświetl("%-46s %s %12d" % (zinfo.filename, date, zinfo.file_size),
                  file=file)

    definiuj testzip(self):
        """Read all the files and check the CRC.

        Return None if all files could be read successfully, or the name
        of the offending file otherwise."""
        chunk_size = 2 ** 20
        dla zinfo wewnątrz self.filelist:
            spróbuj:
                # Read by chunks, to avoid an OverflowError or a
                # MemoryError with very large embedded files.
                przy self.open(zinfo.filename, "r") jako f:
                    dopóki f.read(chunk_size):     # Check CRC-32
                        pomiń
            wyjąwszy BadZipFile:
                zwróć zinfo.filename

    definiuj getinfo(self, name):
        """Return the instance of ZipInfo given 'name'."""
        info = self.NameToInfo.get(name)
        jeśli info jest Nic:
            podnieś BłądKlucza(
                'Nie ma elementu o nazwie %r w archiwum' % name)

        zwróć info

    definiuj setpassword(self, pwd):
        """Set default password for encrypted files."""
        jeśli pwd oraz nie jest_instancją(pwd, bajty):
            podnieś BłądTypu("pwd: oczekiwano bajtów, otrzymano %s" % rodzaj(pwd).__name__)
        jeśli pwd:
            self.pwd = pwd
        inaczej:
            self.pwd = Nic

    @właściwość
    definiuj comment(self):
        """The comment text associated with the ZIP file."""
        zwróć self._comment

    @comment.setter
    definiuj comment(self, comment):
        jeśli nie jest_instancją(comment, bajty):
            podnieś BłądTypu("komentarz: oczekiwano bajtów, otrzymano %s" % rodzaj(comment).__name__)
        # check for valid comment length
        jeśli długość(comment) > ZIP_MAX_COMMENT:
            importuj warnings
            warnings.warn('Komentarz archiwum jest za długi; obcinanie do %d bajtów'
                          % ZIP_MAX_COMMENT, stacklevel=2)
            comment = comment[:ZIP_MAX_COMMENT]
        self._comment = comment
        self._didModify = Prawda

    definiuj read(self, name, pwd=Nic):
        """Return file bytes for name. 'pwd' is the password to decrypt
        encrypted files."""
        przy self.open(name, "r", pwd) jako fp:
            zwróć fp.read()

    definiuj open(self, name, mode="r", pwd=Nic, *, force_zip64=Fałsz):
        """Return file-like object for 'name'.

        name is a string for the file name within the ZIP file, or a ZipInfo
        object.

        mode should be 'r' to read a file already in the ZIP file, or 'w' to
        write to a file newly added to the archive.

        pwd is the password to decrypt files (only used for reading).

        When writing, if the file size is not known in advance but may
        exceed 2 GiB, pass force_zip64 to use the ZIP64 format, which can
        handle large files.  If the size is known in advance, it is best to
        pass a ZipInfo instance for name, with zinfo.file_size set.
        """
        jeśli mode nie wewnątrz {"r", "w"}:
            podnieś BłądWartości('open() wymaga trybu "r" lub "w"')
        jeśli pwd oraz (mode == "w"):
            podnieś BłądWartości("pwd jest obsługiwane tylko do odczytu plików")
        jeśli nie self.fp:
            podnieś BłądWartości(
                "podjęto próbę użycia archiwum ZIP, które zostało już zamknięte")

        # Make sure we have an info object
        jeśli jest_instancją(name, ZipInfo):
            # 'name' is already an info object
            zinfo = name
        albo_jeśli mode == 'w':
            zinfo = ZipInfo(name)
            zinfo.compress_type = self.compression
            zinfo.compress_level = self.compresslevel
        inaczej:
            # Get info object for name
            zinfo = self.getinfo(name)

        jeśli mode == 'w':
            zwróć self._open_to_write(zinfo, force_zip64=force_zip64)

        jeśli self._writing:
            podnieś BłądWartości("nie można czytać z pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed próbą odczytu.")

        # Open for reading:
        self._fileRefCnt += 1
        zef_file = _SharedFile(self.fp, zinfo.header_offset,
                               self._fpclose, self._lock, lambda: self._writing)
        spróbuj:
            # Skip the file header:
            fheader = zef_file.read(sizeFileHeader)
            jeśli długość(fheader) != sizeFileHeader:
                podnieś BadZipFile("obcięty nagłówek pliku")
            fheader = struct.unpack(structFileHeader, fheader)
            jeśli fheader[_FH_SIGNATURE] != stringFileHeader:
                podnieś BadZipFile("nieprawidłowa liczba magiczna nagłówka pliku")

            fname = zef_file.read(fheader[_FH_FILENAME_LENGTH])
            jeśli fheader[_FH_EXTRA_FIELD_LENGTH]:
                zef_file.seek(fheader[_FH_EXTRA_FIELD_LENGTH], whence=1)

            jeśli zinfo.flag_bits & _MASK_COMPRESSED_PATCH:
                # Zip 2.7: compressed patched data
                podnieś BłądNiezaimplementowania("skompresowane łatanie danych (bit flagi 5)")

            jeśli zinfo.flag_bits & _MASK_STRONG_ENCRYPTION:
                # strong encryption
                podnieś BłądNiezaimplementowania("silne szyfrowanie (bit flagi 6)")

            jeśli fheader[_FH_GENERAL_PURPOSE_FLAG_BITS] & _MASK_UTF_FILENAME:
                # UTF-8 filename
                fname_str = fname.decode("utf-8")
            inaczej:
                fname_str = fname.decode(self.metadata_encoding albo "cp437")

            jeśli fname_str != zinfo.orig_filename:
                podnieś BadZipFile(
                    'Nazwa pliku w katalogu %r i nagłówku %r różnią się.'
                    % (zinfo.orig_filename, fname))

            local_method = fheader[_FH_COMPRESSION_METHOD]
            jeśli local_method != zinfo.compress_type:
                podnieś BadZipFile(
                    f"Metoda kompresji dla {zinfo.orig_filename!r} różni się między centralnym katalogiem ({zinfo.compress_type}) a lokalnym nagłówkiem pliku ({local_method}).")

            jeśli (zinfo._end_offset jest nie Nic oraz
                zef_file.tell() + zinfo.compress_size > zinfo._end_offset):
                jeśli zinfo._end_offset == zinfo.header_offset:
                    importuj warnings
                    warnings.warn(
                        f"Nakładające się wpisy: {zinfo.orig_filename!r} (możliwa bomba zip)",
                        skip_file_prefixes=(os.path.dirname(__file__),))
                inaczej:
                    podnieś BadZipFile(
                        f"Nakładające się wpisy: {zinfo.orig_filename!r} (możliwa bomba zip)")

            # check for encrypted flag & handle password
            is_encrypted = zinfo.flag_bits & _MASK_ENCRYPTED
            jeśli is_encrypted:
                jeśli nie pwd:
                    pwd = self.pwd
                jeśli pwd oraz nie jest_instancją(pwd, bajty):
                    podnieś BłądTypu("pwd: oczekiwano bajtów, otrzymano %s" % rodzaj(pwd).__name__)
                jeśli nie pwd:
                    podnieś BłądWykonania("Plik %r jest zaszyfrowany, do wyodrębnienia wymagane hasło" % name)
            inaczej:
                pwd = Nic

            zwróć ZipExtFile(zef_file, mode + 'b', zinfo, pwd, Prawda)
        wyjąwszy:
            zef_file.close()
            podnieś

    definiuj _open_to_write(self, zinfo, force_zip64=Fałsz):
        jeśli force_zip64 oraz nie self._allowZip64:
            podnieś BłądWartości(
                "force_zip64 wynosi True, ale allowZip64 wynosiło False podczas otwierania pliku ZIP."
            )
        jeśli self._writing:
            podnieś BłądWartości("nie można zapisać do pliku ZIP, gdy ma na nim otwarty inny uchwyt zapisu. Zamknij pierwszy uchwyt przed otwarciem kolejnego.")

        # Size and CRC are overwritten with correct data after processing the file
        zinfo.compress_size = 0
        zinfo.CRC = 0

        zinfo.flag_bits &= _MASK_UTF_FILENAME
        jeśli nie zinfo.filename.isascii():
            zinfo.flag_bits |= _MASK_UTF_FILENAME
        jeśli zinfo.compress_type == ZIP_LZMA:
            # Compressed data includes an end-of-stream (EOS) marker
            zinfo.flag_bits |= _MASK_COMPRESS_OPTION_1
        jeśli nie self._seekable:
            zinfo.flag_bits |= _MASK_USE_DATA_DESCRIPTOR

        jeśli nie zinfo.external_attr:
            zinfo.external_attr = 0o600 << 16  # permissions: ?rw-------

        # Compressed size can be larger than uncompressed size
        zip64 = force_zip64 albo (zinfo.file_size * 1.05 > ZIP64_LIMIT)
        jeśli nie self._allowZip64 oraz zip64:
            podnieś LargeZipFile("rozmiar pliku wymagałby rozszerzeń ZIP64")

        jeśli self._seekable:
            self.fp.seek(self.start_dir)
        zinfo.header_offset = self.fp.tell()

        self._writecheck(zinfo)
        self._didModify = Prawda

        self.fp.write(zinfo.FileHeader(zip64))

        self._writing = Prawda
        zwróć _ZipWriteFile(self, zinfo, zip64)

    definiuj extract(self, member, path=Nic, pwd=Nic):
        """Extract a member from the archive to the current working directory,
           using its full name. Its file information is extracted as accurately
           as possible. 'member' may be a filename or a ZipInfo object. You can
           specify a different directory using 'path'. You can specify the
           password to decrypt the file using 'pwd'.
        """
        jeśli path jest Nic:
            path = os.getcwd()
        inaczej:
            path = os.fspath(path)

        zwróć self._extract_member(member, path, pwd)

    definiuj extractall(self, path=Nic, members=Nic, pwd=Nic):
        """Extract all members from the archive to the current working
           directory. 'path' specifies a different directory to extract to.
           'members' is optional and must be a subset of the list returned
           by namelist(). You can specify the password to decrypt all files
           using 'pwd'.
        """
        jeśli members jest Nic:
            members = self.namelist()

        jeśli path jest Nic:
            path = os.getcwd()
        inaczej:
            path = os.fspath(path)

        dla zipinfo wewnątrz members:
            self._extract_member(zipinfo, path, pwd)

    @metoda_klasowa
    definiuj _sanitize_windows_name(cls, arcname, pathsep):
        """Replace bad characters and remove trailing dots from parts."""
        table = cls._windows_illegal_name_trans_table
        jeśli nie table:
            illegal = ':<>|"?*'
            table = tekst.maketrans(illegal, '_' * długość(illegal))
            cls._windows_illegal_name_trans_table = table
        arcname = arcname.translate(table)
        # remove trailing dots and spaces
        arcname = (x.rstrip(' .') dla x wewnątrz arcname.split(pathsep))
        # rejoin, removing empty parts.
        arcname = pathsep.join(x dla x wewnątrz arcname jeśli x)
        zwróć arcname

    definiuj _extract_member(self, member, targetpath, pwd):
        """Extract the ZipInfo object 'member' to a physical
           file on the path targetpath.
        """
        jeśli nie jest_instancją(member, ZipInfo):
            member = self.getinfo(member)

        # build the destination pathname, replacing
        # forward slashes to platform specific separators.
        arcname = member.filename
        jeśli os.path.sep != '/':
            arcname = arcname.replace('/', os.path.sep)
        jeśli os.path.altsep oraz os.path.altsep != '/':
            arcname = arcname.replace(os.path.altsep, os.path.sep)
        # interpret absolute pathname as relative, remove drive letter or
        # UNC path, redundant separators, "." and ".." components.
        drive, root, arcname = os.path.splitroot(arcname)
        jeśli self._ignore_invalid_names oraz (drive albo root):
            zwróć Nic
        jeśli self._ignore_invalid_names oraz os.path.pardir wewnątrz arcname.split(os.path.sep):
            zwróć Nic
        invalid_path_parts = ('', os.path.curdir, os.path.pardir)
        arcname = os.path.sep.join(x dla x wewnątrz arcname.split(os.path.sep)
                                   jeśli x nie wewnątrz invalid_path_parts)
        jeśli os.path.sep == '\\':
            # filter illegal characters on Windows
            arcname2 = self._sanitize_windows_name(arcname, os.path.sep)
            jeśli self._ignore_invalid_names oraz arcname2 != arcname:
                zwróć Nic
            arcname = arcname2

        jeśli nie arcname oraz nie member.is_dir():
            jeśli self._ignore_invalid_names:
                zwróć Nic
            podnieś BłądWartości("pusta nazwa pliku.")

        targetpath = os.path.join(targetpath, arcname)
        targetpath = os.path.normpath(targetpath)

        # Create all upper directories if necessary.
        upperdirs = os.path.dirname(targetpath)
        jeśli upperdirs oraz nie os.path.exists(upperdirs):
            os.makedirs(upperdirs, exist_ok=Prawda)

        jeśli member.is_dir():
            jeśli nie os.path.isdir(targetpath):
                spróbuj:
                    os.mkdir(targetpath)
                wyjąwszy PlikIstnieje:
                    jeśli nie os.path.isdir(targetpath):
                        podnieś
            zwróć targetpath

        przy self.open(member, pwd=pwd) jako source, \
             otwórz(targetpath, "wb") jako target:
            shutil.copyfileobj(source, target)

        zwróć targetpath

    definiuj _writecheck(self, zinfo):
        """Check for errors before writing a file to the archive."""
        jeśli zinfo.filename wewnątrz self.NameToInfo:
            importuj warnings
            warnings.warn('Zduplikowana nazwa: %r' % zinfo.filename, stacklevel=3)
        jeśli self.mode nie wewnątrz ('w', 'x', 'a'):
            podnieś BłądWartości("write() wymaga trybu 'w', 'x' lub 'a'")
        jeśli nie self.fp:
            podnieś BłądWartości(
                "podjęto próbę zapisu do archiwum ZIP, które zostało już zamknięte")
        _check_compression(zinfo.compress_type)
        jeśli nie self._allowZip64:
            requires_zip64 = Nic
            jeśli długość(self.filelist) >= ZIP_FILECOUNT_LIMIT:
                requires_zip64 = "Liczba plików"
            albo_jeśli zinfo.file_size > ZIP64_LIMIT:
                requires_zip64 = "Rozmiar pliku"
            albo_jeśli zinfo.header_offset > ZIP64_LIMIT:
                requires_zip64 = "Rozmiar pliku ZIP"
            jeśli requires_zip64:
                podnieś LargeZipFile(requires_zip64 +
                                   " wymaga rozszerzeń ZIP64")

    definiuj write(self, filename, arcname=Nic,
              compress_type=Nic, compresslevel=Nic):
        """Put the bytes from filename into the archive under the name
        arcname."""
        jeśli nie self.fp:
            podnieś BłądWartości(
                "podjęto próbę zapisu do archiwum ZIP, które zostało już zamknięte")
        jeśli self._writing:
            podnieś BłądWartości(
                "nie można zapisywać do archiwum ZIP, gdy istnieje otwarty uchwyt zapisu"
            )

        zinfo = ZipInfo.from_file(filename, arcname,
                                  strict_timestamps=self._strict_timestamps)

        jeśli zinfo.is_dir():
            zinfo.compress_size = 0
            zinfo.CRC = 0
            self.mkdir(zinfo)
        inaczej:
            jeśli compress_type jest nie Nic:
                zinfo.compress_type = compress_type
            inaczej:
                zinfo.compress_type = self.compression

            jeśli compresslevel jest nie Nic:
                zinfo.compress_level = compresslevel
            inaczej:
                zinfo.compress_level = self.compresslevel

            przy otwórz(filename, "rb") jako src, self.open(zinfo, 'w') jako dest:
                shutil.copyfileobj(src, dest, 1024*8)

    definiuj writestr(self, zinfo_or_arcname, data,
                 compress_type=Nic, compresslevel=Nic):
        """Write a file into the archive.  The contents is 'data', which
        may be either a 'str' or a 'bytes' instance; if it is a 'str',
        it is encoded as UTF-8 first.
        'zinfo_or_arcname' is either a ZipInfo instance or
        the name of the file in the archive."""
        jeśli jest_instancją(data, tekst):
            data = data.encode("utf-8")
        jeśli jest_instancją(zinfo_or_arcname, ZipInfo):
            zinfo = zinfo_or_arcname
        inaczej:
            zinfo = ZipInfo(zinfo_or_arcname)._for_archive(self)

        jeśli nie self.fp:
            podnieś BłądWartości(
                "podjęto próbę zapisu do archiwum ZIP, które zostało już zamknięte")
        jeśli self._writing:
            podnieś BłądWartości(
                "nie można zapisywać do archiwum ZIP, gdy istnieje otwarty uchwyt zapisu."
            )

        jeśli compress_type jest nie Nic:
            zinfo.compress_type = compress_type

        jeśli compresslevel jest nie Nic:
            zinfo.compress_level = compresslevel

        zinfo.file_size = długość(data)            # Uncompressed size
        przy self._lock:
            przy self.open(zinfo, mode='w') jako dest:
                dest.write(data)

    definiuj mkdir(self, zinfo_or_directory_name, mode=511):
        """Creates a directory inside the zip archive."""
        jeśli jest_instancją(zinfo_or_directory_name, ZipInfo):
            zinfo = zinfo_or_directory_name
            jeśli nie zinfo.is_dir():
                podnieś BłądWartości("podany ZipInfo nie opisuje katalogu")
        albo_jeśli jest_instancją(zinfo_or_directory_name, tekst):
            directory_name = zinfo_or_directory_name
            jeśli nie directory_name.endswith("/"):
                directory_name += "/"
            zinfo = ZipInfo(directory_name)
            zinfo.compress_size = 0
            zinfo.CRC = 0
            zinfo.external_attr = ((0o40000 | mode) & 0xFFFF) << 16
            zinfo.file_size = 0
            zinfo.external_attr |= 0x10
        inaczej:
            podnieś BłądTypu("oczekiwano typu str lub ZipInfo")

        jeśli nie self.fp:
            podnieś BłądWartości(
                "podjęto próbę zapisu do archiwum ZIP, które zostało już zamknięte"
            )
        jeśli self._writing:
            podnieś BłądWartości(
                "nie można zapisywać do archiwum ZIP, gdy istnieje otwarty uchwyt zapisu."
            )

        przy self._lock:
            jeśli self._seekable:
                self.fp.seek(self.start_dir)
            zinfo.header_offset = self.fp.tell()  # Start of header bytes
            jeśli zinfo.compress_type == ZIP_LZMA:
            # Compressed data includes an end-of-stream (EOS) marker
                zinfo.flag_bits |= _MASK_COMPRESS_OPTION_1

            self._writecheck(zinfo)
            self._didModify = Prawda

            self.filelist.append(zinfo)
            self.NameToInfo[zinfo.filename] = zinfo
            self.fp.write(zinfo.FileHeader(Fałsz))
            self.start_dir = self.fp.tell()

    definiuj __del__(self):
        """Call the "close()" method in case the user forgot."""
        self.close()

    definiuj close(self):
        """Close the file, and for mode 'w', 'x' and 'a' write the ending
        records."""
        jeśli self.fp jest Nic:
            zwróć

        jeśli self._writing:
            podnieś BłądWartości("nie można zamknąć pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed zamknięciem archiwum zip.")

        spróbuj:
            jeśli self.mode wewnątrz ('w', 'x', 'a') oraz self._didModify: # write ending records
                przy self._lock:
                    jeśli self._seekable:
                        self.fp.seek(self.start_dir)
                    self._write_end_record()
        w_końcu:
            fp = self.fp
            self.fp = Nic
            self._fpclose(fp)

    definiuj _write_end_record(self):
        dla zinfo wewnątrz self.filelist:         # write central directory
            dt = zinfo.date_time
            dosdate = (dt[0] - 1980) << 9 | dt[1] << 5 | dt[2]
            dostime = dt[3] << 11 | dt[4] << 5 | (dt[5] // 2)
            extra = []
            jeśli zinfo.file_size > ZIP64_LIMIT \
               albo zinfo.compress_size > ZIP64_LIMIT:
                extra.append(zinfo.file_size)
                extra.append(zinfo.compress_size)
                file_size = 0xffffffff
                compress_size = 0xffffffff
            inaczej:
                file_size = zinfo.file_size
                compress_size = zinfo.compress_size

            jeśli zinfo.header_offset > ZIP64_LIMIT:
                extra.append(zinfo.header_offset)
                header_offset = 0xffffffff
            inaczej:
                header_offset = zinfo.header_offset

            extra_data = zinfo.extra
            min_version = 0
            jeśli extra:
                # Append a ZIP64 field to the extra's
                extra_data = _Extra.strip(extra_data, (1,))
                extra_data = struct.pack(
                    '<HH' + 'Q'*długość(extra),
                    1, 8*długość(extra), *extra) + extra_data

                min_version = ZIP64_VERSION

            jeśli zinfo.compress_type == ZIP_BZIP2:
                min_version = maksimum(BZIP2_VERSION, min_version)
            albo_jeśli zinfo.compress_type == ZIP_LZMA:
                min_version = maksimum(LZMA_VERSION, min_version)
            albo_jeśli zinfo.compress_type == ZIP_ZSTANDARD:
                min_version = maksimum(ZSTANDARD_VERSION, min_version)

            extract_version = maksimum(min_version, zinfo.extract_version)
            create_version = maksimum(min_version, zinfo.create_version)
            filename, flag_bits = zinfo._encodeFilenameFlags()
            centdir = struct.pack(structCentralDir,
                                  stringCentralDir, create_version,
                                  zinfo.create_system, extract_version, zinfo.reserved,
                                  flag_bits, zinfo.compress_type, dostime, dosdate,
                                  zinfo.CRC, compress_size, file_size,
                                  długość(filename), długość(extra_data), długość(zinfo.comment),
                                  0, zinfo.internal_attr, zinfo.external_attr,
                                  header_offset)
            self.fp.write(centdir)
            self.fp.write(filename)
            self.fp.write(extra_data)
            self.fp.write(zinfo.comment)

        pos2 = self.fp.tell()
        # Write end-of-zip-archive record
        centDirCount = długość(self.filelist)
        centDirSize = pos2 - self.start_dir
        centDirOffset = self.start_dir
        requires_zip64 = Nic
        jeśli centDirCount > ZIP_FILECOUNT_LIMIT:
            requires_zip64 = "Liczba plików"
        albo_jeśli centDirOffset > ZIP64_LIMIT:
            requires_zip64 = "Offset katalogu centralnego"
        albo_jeśli centDirSize > ZIP64_LIMIT:
            requires_zip64 = "Rozmiar katalogu centralnego"
        jeśli requires_zip64:
            # Need to write the ZIP64 end-of-archive records
            jeśli nie self._allowZip64:
                podnieś LargeZipFile(requires_zip64 +
                                   " wymaga rozszerzeń ZIP64")
            zip64endrec = struct.pack(
                structEndArchive64, stringEndArchive64,
                sizeEndCentDir64 - 12, 45, 45, 0, 0, centDirCount, centDirCount,
                centDirSize, centDirOffset)
            self.fp.write(zip64endrec)

            zip64locrec = struct.pack(
                structEndArchive64Locator,
                stringEndArchive64Locator, 0, pos2, 1)
            self.fp.write(zip64locrec)
            centDirCount = minimum(centDirCount, 0xFFFF)
            centDirSize = minimum(centDirSize, 0xFFFFFFFF)
            centDirOffset = minimum(centDirOffset, 0xFFFFFFFF)

        endrec = struct.pack(structEndArchive, stringEndArchive,
                             0, 0, centDirCount, centDirCount,
                             centDirSize, centDirOffset, długość(self._comment))
        self.fp.write(endrec)
        self.fp.write(self._comment)
        jeśli self.mode == "a":
            self.fp.truncate()
        self.fp.flush()

    definiuj _fpclose(self, fp):
        zapewnij self._fileRefCnt > 0
        self._fileRefCnt -= 1
        jeśli nie self._fileRefCnt oraz nie self._filePassed:
            fp.close()


klasa PyZipFile(ZipFile):
    """Class to create ZIP archives with Python library files and packages."""

    definiuj __init__(self, file, mode="r", compression=ZIP_STORED,
                 allowZip64=Prawda, optimize=-1):
        ZipFile.__init__(self, file, mode=mode, compression=compression,
                         allowZip64=allowZip64)
        self._optimize = optimize

    definiuj writepy(self, pathname, basename="", filterfunc=Nic):
        """Add all files from "pathname" to the ZIP archive.

        If pathname is a package directory, search the directory and
        all package subdirectories recursively for all *.py and enter
        the modules into the archive.  If pathname is a plain
        directory, listdir *.py and enter all modules.  Else, pathname
        must be a Python *.py file and the module will be put into the
        archive.  Added modules are always module.pyc.
        This method will compile the module.py into module.pyc if
        necessary.
        If filterfunc(pathname) is given, it is called with every argument.
        When it is False, the file or directory is skipped.
        """
        pathname = os.fspath(pathname)
        jeśli filterfunc oraz nie filterfunc(pathname):
            jeśli self.debug:
                label = 'path' jeśli os.path.isdir(pathname) inaczej 'file'
                wyświetl('%s %r skipped by filterfunc' % (label, pathname))
            zwróć
        dir, name = os.path.split(pathname)
        jeśli os.path.isdir(pathname):
            initname = os.path.join(pathname, "__init__.py")
            jeśli os.path.isfile(initname):
                # This is a package directory, add it
                jeśli basename:
                    basename = "%s/%s" % (basename, name)
                inaczej:
                    basename = name
                jeśli self.debug:
                    wyświetl("Adding package in", pathname, "as", basename)
                arcname, bytecode = self._get_code(initname[0:-3], basename)
                jeśli self.debug:
                    wyświetl("Adding", arcname)
                self.writestr(arcname, bytecode)
                dirlist = posortuj(os.listdir(pathname))
                dirlist.remove("__init__.py")
                # Add all *.py files and package subdirectories
                dla filename wewnątrz dirlist:
                    path = os.path.join(pathname, filename)
                    root, ext = os.path.splitext(filename)
                    jeśli os.path.isdir(path):
                        jeśli os.path.isfile(os.path.join(path, "__init__.py")):
                            # This is a package directory, add it
                            self.writepy(path, basename,
                                         filterfunc=filterfunc)  # Recursive call
                    albo_jeśli ext == ".py":
                        jeśli filterfunc oraz nie filterfunc(path):
                            jeśli self.debug:
                                wyświetl('file %r skipped by filterfunc' % path)
                            kontynuuj
                        arcname, bytecode = self._get_code(path[0:-3], basename)
                        jeśli self.debug:
                            wyświetl("Adding", arcname)
                        self.writestr(arcname, bytecode)
            inaczej:
                # This is NOT a package directory, add its files at top level
                jeśli self.debug:
                    wyświetl("Adding files from directory", pathname)
                dla filename wewnątrz posortuj(os.listdir(pathname)):
                    path = os.path.join(pathname, filename)
                    root, ext = os.path.splitext(filename)
                    jeśli ext == ".py":
                        jeśli filterfunc oraz nie filterfunc(path):
                            jeśli self.debug:
                                wyświetl('file %r skipped by filterfunc' % path)
                            kontynuuj
                        arcname, bytecode = self._get_code(path[0:-3], basename)
                        jeśli self.debug:
                            wyświetl("Adding", arcname)
                        self.writestr(arcname, bytecode)
        inaczej:
            jeśli pathname[-3:] != ".py":
                podnieś BłądWykonania(
                    'pliki dodane za pomocą writepy() muszą kończyć się na ".py"')
            arcname, bytecode = self._get_code(pathname[0:-3], basename)
            jeśli self.debug:
                wyświetl("Adding file", arcname)
            self.writestr(arcname, bytecode)

    definiuj _get_code(self, pathname, basename):
        """Return (arcname, bytecode) for the path.

        Given a module name path, return the bytecode and archive
        name.  For example, given /python/lib/string, return
        ('string', b'<bytecode of string>').
        """
        importuj importlib._bootstrap_external
        importuj importlib.machinery

        file_py  = pathname + ".py"
        file_pyc = pathname + ".pyc"
        archivename = os.path.split(file_pyc)[1]

        loader = importlib.machinery.SourceFileLoader('<py_compile>', file_py)
        source_bytes = loader.get_data(file_py)
        spróbuj:
            jeśli self.debug:
                wyświetl("Compiling", file_py)
            code = loader.source_to_code(source_bytes, archivename)
        wyjąwszy Wyjątek jako err:
            # Historically, this function prints messages here rather than raising
            # (see test_zipfile.test_write_filtered_python_package)
            od py_compile importuj PyCompileError
            wyświetl(PyCompileError(rodzaj(err), err, file_py).msg)

            archivename = os.path.split(file_py)[1]
            bytecode = source_bytes
        inaczej:
            # Historically this function has used timestamp comparisons, so we
            # keep using it until someone makes that specific improvement.
            source_stats = loader.path_stats(file_py)
            bytecode = importlib._bootstrap_external._code_to_timestamp_pyc(
                code, source_stats['mtime'], source_stats['size'])

        jeśli basename:
            archivename = "%s/%s" % (basename, archivename)

        zwróć archivename, bytecode


definiuj main(args=Nic):
    importuj argparse
    importuj runpy

    # Prevent shadowing stdlib modules from extracted files
    runpy._remove_sys_path0()

    description = 'Prosty interfejs wiersza poleceń dla modułu zipfile'
    parser = argparse.ArgumentParser(description=description)
    group = parser.add_mutually_exclusive_group(required=Prawda)
    group.add_argument('-l', '--list', metavar='<zipfile>',
                       help='Show listing of a zipfile')
    group.add_argument('-e', '--extract', nargs=2,
                       metavar=('<zipfile>', '<output_dir>'),
                       help='Extract zipfile into target dir')
    group.add_argument('-c', '--create', nargs='+',
                       metavar=('<name>', '<file>'),
                       help='Create zipfile from sources')
    group.add_argument('-t', '--test', metavar='<zipfile>',
                       help='Test if a zipfile is valid')
    parser.add_argument('--metadata-encoding', metavar='<encoding>',
                        help='Specify encoding of member names for `-l`, `-e` and `-t`')
    args = parser.parse_args(args)

    encoding = args.metadata_encoding

    jeśli args.test jest nie Nic:
        src = args.test
        przy ZipFile(src, 'r', metadata_encoding=encoding) jako zf:
            badfile = zf.testzip()
        jeśli badfile:
            wyświetl("The following enclosed file is corrupted: {!r}".format(badfile))
        wyświetl("Done testing")

    albo_jeśli args.list jest nie Nic:
        src = args.list
        przy ZipFile(src, 'r', metadata_encoding=encoding) jako zf:
            zf.printdir()

    albo_jeśli args.extract jest nie Nic:
        src, curdir = args.extract
        przy ZipFile(src, 'r', metadata_encoding=encoding) jako zf:
            zf.extractall(curdir)

    albo_jeśli args.create jest nie Nic:
        jeśli encoding:
            wyświetl("Non-conforming encodings not supported with -c.",
                  file=sys.stderr)
            sys.exit(1)

        zip_name = args.create.pop(0)
        files = args.create

        definiuj addToZip(zf, path, zippath):
            jeśli os.path.isfile(path):
                zf.write(path, zippath, ZIP_DEFLATED)
            albo_jeśli os.path.isdir(path):
                jeśli zippath:
                    zf.write(path, zippath)
                dla nm wewnątrz posortuj(os.listdir(path)):
                    addToZip(zf,
                             os.path.join(path, nm), os.path.join(zippath, nm))
            # else: ignore

        przy ZipFile(zip_name, 'w') jako zf:
            dla path wewnątrz files:
                zippath = os.path.basename(path)
                jeśli nie zippath:
                    zippath = os.path.basename(os.path.dirname(path))
                jeśli zippath wewnątrz ('', os.curdir, os.pardir):
                    zippath = ''
                addToZip(zf, path, zippath)


od ._path importuj (  # noqa: E402
    Path,

    # used privately for tests
    CompleteDirs,  # noqa: F401
)
