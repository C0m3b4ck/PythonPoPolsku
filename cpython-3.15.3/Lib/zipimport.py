"""zipimport provides support for importing Python modules from Zip archives.

This module exports two objects:
- zipimporter: a class; its constructor takes a path to a Zip archive.
- ZipImportError: exception raised by zipimporter objects. It's a
  subclass of ImportError, so it can be caught as ImportError, too.

It is usually not needed to use the zipimport module explicitly; it is
used by the builtin import mechanism for sys.path items that are paths
to Zip archives.
"""

importuj _frozen_importlib_external jako _bootstrap_external
od _frozen_importlib_external importuj _unpack_uint16, _unpack_uint32, _unpack_uint64
importuj _frozen_importlib jako _bootstrap  # for _verbose_message
importuj _imp  # for check_hash_based_pycs
importuj _io  # for open
importuj marshal  # for loads
importuj time  # for mktime

__all__ = ['ZipImportError', 'zipimporter']


path_sep = _bootstrap_external.path_sep
alt_path_sep = _bootstrap_external.path_separators[1:]


klasa ZipImportError(BłądImportu):
    pomiń

# _read_directory() cache
_zip_directory_cache = {}

END_CENTRAL_DIR_SIZE = 22
END_CENTRAL_DIR_SIZE_64 = 56
END_CENTRAL_DIR_LOCATOR_SIZE_64 = 20
STRING_END_ARCHIVE = b'PK\x05\x06'  # standard EOCD signature
STRING_END_LOCATOR_64 = b'PK\x06\x07'  # Zip64 EOCD Locator signature
STRING_END_ZIP_64 = b'PK\x06\x06'  # Zip64 EOCD signature
MAX_COMMENT_LEN = (1 << 16) - 1
MAX_UINT32 = 0xffffffff
ZIP64_EXTRA_TAG = 0x1

klasa zipimporter(_bootstrap_external._LoaderBasics):
    """zipimporter(archivepath) -> zipimporter object

    Create a new zipimporter instance. 'archivepath' must be a path to
    a zipfile, or to a specific path inside a zipfile. For example, it can be
    '/tmp/myimport.zip', or '/tmp/myimport.zip/mydirectory', if mydirectory is a
    valid directory inside the archive.

    'ZipImportError is raised if 'archivepath' doesn't point to a valid Zip
    archive.

    The 'archive' attribute of zipimporter objects contains the name of the
    zipfile targeted.
    """

    # Split the "subdirectory" from the Zip archive path, lookup a matching
    # entry in sys.path_importer_cache, fetch the file directory from there
    # if found, or else read it from the archive.
    definiuj __init__(self, path):
        jeśli nie jest_instancją(path, tekst):
            podnieś BłądTypu(f"oczekiwano tekstu, nie {rodzaj(path)!r}")
        jeśli nie path:
            podnieś ZipImportError('ścieżka archiwum jest pusta', path=path)
        jeśli alt_path_sep:
            path = path.replace(alt_path_sep, path_sep)

        prefix = []
        dopóki Prawda:
            spróbuj:
                st = _bootstrap_external._path_stat(path)
            wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
                # On Windows a ValueError is raised for too long paths.
                # Back up one path element.
                dirname, basename = _bootstrap_external._path_split(path)
                jeśli dirname == path:
                    podnieś ZipImportError('to nie jest plik Zip', path=path)
                path = dirname
                prefix.append(basename)
            inaczej:
                # it exists
                jeśli (st.st_mode & 0o170000) != 0o100000:  # stat.S_ISREG
                    # it's a not file
                    podnieś ZipImportError('to nie jest plik Zip', path=path)
                przerwij

        jeśli path nie wewnątrz _zip_directory_cache:
            _zip_directory_cache[path] = _read_directory(path)
        self.archive = path
        # a prefix directory following the ZIP file path.
        self.prefix = _bootstrap_external._path_join(*prefix[::-1])
        jeśli self.prefix:
            self.prefix += path_sep


    definiuj find_spec(self, fullname, target=Nic):
        """Create a ModuleSpec for the specified module.

        Returns None if the module cannot be found.
        """
        module_info = _get_module_info(self, fullname)
        jeśli module_info jest nie Nic:
            zwróć _bootstrap.spec_from_loader(fullname, self, is_package=module_info)
        inaczej:
            # Not a module or regular package. See if this is a directory, and
            # therefore possibly a portion of a namespace package.

            # We're only interested in the last path component of fullname
            # earlier components are recorded in self.prefix.
            modpath = _get_module_path(self, fullname)
            jeśli _is_dir(self, modpath):
                # This is possibly a portion of a namespace
                # package. Return the string representing its path,
                # without a trailing separator.
                path = f'{self.archive}{path_sep}{modpath}'
                spec = _bootstrap.ModuleSpec(name=fullname, loader=Nic,
                                             is_package=Prawda)
                spec.submodule_search_locations.append(path)
                zwróć spec
            inaczej:
                zwróć Nic

    definiuj get_code(self, fullname):
        """get_code(fullname) -> code object.

        Return the code object for the specified module. Raise ZipImportError
        if the module couldn't be imported.
        """
        code, ispackage, modpath = _get_module_code(self, fullname)
        zwróć code


    definiuj get_data(self, pathname):
        """get_data(pathname) -> string with file data.

        Return the data associated with 'pathname'. Raise OSError if
        the file wasn't found.
        """
        jeśli alt_path_sep:
            pathname = pathname.replace(alt_path_sep, path_sep)

        key = pathname
        jeśli pathname.startswith(self.archive + path_sep):
            key = pathname[długość(self.archive + path_sep):]

        spróbuj:
            toc_entry = self._get_files()[key]
        wyjąwszy BłądKlucza:
            podnieś BłądSystemuOperacyjnego(0, '', key)
        jeśli toc_entry jest Nic:
            zwróć b''
        zwróć _get_data(self.archive, toc_entry)


    # Return a string matching __file__ for the named module
    definiuj get_filename(self, fullname):
        """get_filename(fullname) -> filename string.

        Return the filename for the specified module or raise ZipImportError
        if it couldn't be found.
        """
        # Deciding the filename requires working out where the code
        # would come from if the module was actually loaded
        _, _, modpath = _get_module_code(
            self, fullname, compile_source=Fałsz)
        zwróć modpath


    definiuj get_source(self, fullname):
        """get_source(fullname) -> source string.

        Return the source code for the specified module. Raise ZipImportError
        if the module couldn't be found, return None if the archive does
        contain the module, but has no source for it.
        """
        mi = _get_module_info(self, fullname)
        jeśli mi jest Nic:
            podnieś ZipImportError(f"nie można znaleźć modułu {fullname!r}", name=fullname)

        path = _get_module_path(self, fullname)
        jeśli mi:
            fullpath = _bootstrap_external._path_join(path, '__init__.py')
        inaczej:
            fullpath = f'{path}.py'

        spróbuj:
            toc_entry = self._get_files()[fullpath]
        wyjąwszy BłądKlucza:
            # we have the module, but no source
            zwróć Nic
        zwróć _get_data(self.archive, toc_entry).decode()


    # Return a bool signifying whether the module is a package or not.
    definiuj is_package(self, fullname):
        """is_package(fullname) -> bool.

        Return True if the module specified by fullname is a package.
        Raise ZipImportError if the module couldn't be found.
        """
        mi = _get_module_info(self, fullname)
        jeśli mi jest Nic:
            podnieś ZipImportError(f"nie można znaleźć modułu {fullname!r}", name=fullname)
        zwróć mi


    definiuj get_resource_reader(self, fullname):
        """Return the ResourceReader for a module in a zip file."""
        od importlib.readers importuj ZipReader

        zwróć ZipReader(self, fullname)


    definiuj _get_files(self):
        """Return the files within the archive path."""
        spróbuj:
            files = _zip_directory_cache[self.archive]
        wyjąwszy BłądKlucza:
            spróbuj:
                files = _zip_directory_cache[self.archive] = _read_directory(self.archive)
            wyjąwszy ZipImportError:
                files = {}

        zwróć files


    definiuj invalidate_caches(self):
        """Invalidates the cache of file data of the archive path."""
        _zip_directory_cache.pop(self.archive, Nic)


    definiuj __repr__(self):
        zwróć f'<zipimporter object "{self.archive}{path_sep}{self.prefix}">'


# _zip_searchorder defines how we search for a module in the Zip
# archive: we first search for a package __init__, then for
# non-package .pyc, and .py entries.
_zip_searchorder = (
    (path_sep + '__init__.pyc', Prawda, Prawda),
    (path_sep + '__init__.py', Fałsz, Prawda),
    ('.pyc', Prawda, Fałsz),
    ('.py', Fałsz, Fałsz),
)

# Given a module name, return the potential file path in the
# archive (without extension).
definiuj _get_module_path(self, fullname):
    zwróć self.prefix + fullname.rpartition('.')[2]

# Does this path represent a directory?
definiuj _is_dir(self, path):
    # See if this is a "directory". If so, it's eligible to be part
    # of a namespace package. We test by seeing if the name, with an
    # appended path separator, exists.
    dirpath = path + path_sep
    # If dirpath is present in self._get_files(), we have a directory.
    zwróć dirpath wewnątrz self._get_files()

# Return some information about a module.
definiuj _get_module_info(self, fullname):
    path = _get_module_path(self, fullname)
    dla suffix, isbytecode, ispackage wewnątrz _zip_searchorder:
        fullpath = path + suffix
        jeśli fullpath wewnątrz self._get_files():
            zwróć ispackage
    zwróć Nic


# implementation

# _read_directory(archive) -> files dict (new reference)
#
# Given a path to a Zip archive, build a dict, mapping file names
# (local to the archive, using SEP as a separator) to toc entries.
#
# A toc_entry is a tuple:
#
# (__file__,        # value to use for __file__, available for all files,
#                   # encoded to the filesystem encoding
#  compress,        # compression kind; 0 for uncompressed
#  data_size,       # size of compressed data on disk
#  file_size,       # size of decompressed data
#  file_offset,     # offset of file header from start of archive
#  time,            # mod time of file (in dos format)
#  date,            # mod data of file (in dos format)
#  crc,             # crc checksum of the data
# )
#
# Directories can be recognized by the trailing path_sep in the name,
# data_size and file_offset are 0.
definiuj _read_directory(archive):
    spróbuj:
        fp = _io.open_code(archive)
    wyjąwszy BłądSystemuOperacyjnego:
        podnieś ZipImportError(f"nie można otworzyć pliku ZIP: {archive!r}", path=archive)

    przy fp:
        # GH-87235: On macOS all file descriptors for /dev/fd/N share the same
        # file offset, reset the file offset after scanning the zipfile directory
        # to not cause problems when some runs 'python3 /dev/fd/9 9<some_script'
        start_offset = fp.tell()
        spróbuj:
            # Check if there's a comment.
            spróbuj:
                fp.seek(0, 2)
                file_size = fp.tell()
            wyjąwszy BłądSystemuOperacyjnego:
                podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}",
                                     path=archive)
            max_comment_plus_dirs_size = (
                MAX_COMMENT_LEN + END_CENTRAL_DIR_SIZE +
                END_CENTRAL_DIR_SIZE_64 + END_CENTRAL_DIR_LOCATOR_SIZE_64)
            max_comment_start = maksimum(file_size - max_comment_plus_dirs_size, 0)
            spróbuj:
                fp.seek(max_comment_start)
                data = fp.read(max_comment_plus_dirs_size)
            wyjąwszy BłądSystemuOperacyjnego:
                podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}",
                                     path=archive)
            pos = data.rfind(STRING_END_ARCHIVE)
            pos64 = data.rfind(STRING_END_ZIP_64)

            jeśli (pos64 >= 0 oraz pos64+END_CENTRAL_DIR_SIZE_64+END_CENTRAL_DIR_LOCATOR_SIZE_64==pos):
                # Zip64 at "correct" offset from standard EOCD
                buffer = data[pos64:pos64 + END_CENTRAL_DIR_SIZE_64]
                jeśli długość(buffer) != END_CENTRAL_DIR_SIZE_64:
                    podnieś ZipImportError(
                        f"uszkodzony plik Zip64: oczekiwano {END_CENTRAL_DIR_SIZE_64} bajtów "
                        f"katalogu centralnego zip64, ale odczytano {długość(buffer)} bajtów.",
                        path=archive)
                header_position = file_size - długość(data) + pos64

                central_directory_size = _unpack_uint64(buffer[40:48])
                central_directory_position = _unpack_uint64(buffer[48:56])
                num_entries = _unpack_uint64(buffer[24:32])
            albo_jeśli pos >= 0:
                buffer = data[pos:pos+END_CENTRAL_DIR_SIZE]
                jeśli długość(buffer) != END_CENTRAL_DIR_SIZE:
                    podnieś ZipImportError(f"uszkodzony plik ZIP: {archive!r}",
                                         path=archive)

                header_position = file_size - długość(data) + pos

                # Buffer now contains a valid EOCD, and header_position gives the
                # starting position of it.
                central_directory_size = _unpack_uint32(buffer[12:16])
                central_directory_position = _unpack_uint32(buffer[16:20])
                num_entries = _unpack_uint16(buffer[8:10])

                # N.b. if someday you want to prefer the standard (non-zip64) EOCD,
                # you need to adjust position by 76 for arc to be 0.
            inaczej:
                podnieś ZipImportError(f'to nie jest plik ZIP: {archive!r}',
                                     path=archive)

            # Buffer now contains a valid EOCD, and header_position gives the
            # starting position of it.
            # XXX: These are cursory checks but are not as exact or strict as they
            # could be.  Checking the arc-adjusted value is probably good too.
            jeśli header_position < central_directory_size:
                podnieś ZipImportError(f'nieprawidłowy rozmiar katalogu centralnego: {archive!r}', path=archive)
            jeśli header_position < central_directory_position:
                podnieś ZipImportError(f'nieprawidłowe przesunięcie katalogu centralnego: {archive!r}', path=archive)
            header_position -= central_directory_size
            # On just-a-zipfile these values are the same and arc_offset is zero; if
            # the file has some bytes prepended, `arc_offset` is the number of such
            # bytes.  This is used for pex as well as self-extracting .exe.
            arc_offset = header_position - central_directory_position
            jeśli arc_offset < 0:
                podnieś ZipImportError(f'nieprawidłowy rozmiar lub przesunięcie katalogu centralnego: {archive!r}', path=archive)

            files = {}
            # Start of Central Directory
            count = 0
            spróbuj:
                fp.seek(header_position)
            wyjąwszy BłądSystemuOperacyjnego:
                podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)
            dopóki Prawda:
                buffer = fp.read(46)
                jeśli długość(buffer) < 4:
                    podnieś BłądKońcaPliku('odczytano EOF tam, gdzie nie oczekiwano')
                # Start of file header
                jeśli buffer[:4] != b'PK\x01\x02':
                    jeśli count != num_entries:
                        podnieś ZipImportError(
                            f"niezgodna liczba num_entries: {count} powinna wynosić {num_entries} w {archive!r}",
                            path=archive,
                        )
                    przerwij                                # Bad: Central Dir File Header
                jeśli długość(buffer) != 46:
                    podnieś BłądKońcaPliku('odczytano EOF tam, gdzie nie oczekiwano')
                flags = _unpack_uint16(buffer[8:10])
                compress = _unpack_uint16(buffer[10:12])
                time = _unpack_uint16(buffer[12:14])
                date = _unpack_uint16(buffer[14:16])
                crc = _unpack_uint32(buffer[16:20])
                data_size = _unpack_uint32(buffer[20:24])
                file_size = _unpack_uint32(buffer[24:28])
                name_size = _unpack_uint16(buffer[28:30])
                extra_size = _unpack_uint16(buffer[30:32])
                comment_size = _unpack_uint16(buffer[32:34])
                file_offset = _unpack_uint32(buffer[42:46])
                header_size = name_size + extra_size + comment_size

                spróbuj:
                    name = fp.read(name_size)
                wyjąwszy BłądSystemuOperacyjnego:
                    podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)
                jeśli długość(name) != name_size:
                    podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)
                # On Windows, calling fseek to skip over the fields we don't use is
                # slower than reading the data because fseek flushes stdio's
                # internal buffers.    See issue #8745.
                spróbuj:
                    extra_data_len = header_size - name_size
                    extra_data = widok_pamięci(fp.read(extra_data_len))

                    jeśli długość(extra_data) != extra_data_len:
                        podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)
                wyjąwszy BłądSystemuOperacyjnego:
                    podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)

                jeśli flags & 0x800:
                    # UTF-8 file names extension
                    spróbuj:
                        name = name.decode()
                    wyjąwszy BłądDekodowaniaUnicode jako exc:
                        podnieś ZipImportError(
                            f"nie można zdekodować nazwy pliku w pliku ZIP: {archive!r}",
                            path=archive) od exc
                inaczej:
                    # Historical ZIP filename encoding
                    spróbuj:
                        name = name.decode('ascii')
                    wyjąwszy BłądDekodowaniaUnicode:
                        name = name.decode('latin1').translate(cp437_table)

                name = name.replace('/', path_sep)
                path = _bootstrap_external._path_join(archive, name)

                # Ordering matches unpacking below.
                jeśli (
                    file_size == MAX_UINT32 albo
                    data_size == MAX_UINT32 albo
                    file_offset == MAX_UINT32
                ):
                    # need to decode extra_data looking for a zip64 extra (which might not
                    # be present)
                    dopóki extra_data:
                        jeśli długość(extra_data) < 4:
                            podnieś ZipImportError(f"nie można odczytać pola extra nagłówka: {archive!r}", path=archive)
                        tag = _unpack_uint16(extra_data[:2])
                        size = _unpack_uint16(extra_data[2:4])
                        jeśli długość(extra_data) < 4 + size:
                            podnieś ZipImportError(f"nie można odczytać pola extra nagłówka: {archive!r}", path=archive)
                        jeśli tag == ZIP64_EXTRA_TAG:
                            jeśli (długość(extra_data) - 4) % 8 != 0:
                                podnieś ZipImportError(f"nie można odczytać pola extra nagłówka: {archive!r}", path=archive)
                            num_extra_values = (długość(extra_data) - 4) // 8
                            jeśli num_extra_values > 3:
                                podnieś ZipImportError(f"nie można odczytać pola extra nagłówka: {archive!r}", path=archive)
                            importuj struct
                            values = lista(struct.unpack_from(f"<{minimum(num_extra_values, 3)}Q",
                                                             extra_data, offset=4))

                            # N.b. Here be dragons: the ordering of these is different than
                            # the header fields, and it's really easy to get it wrong since
                            # naturally-occurring zips that use all 3 are >4GB
                            jeśli file_size == MAX_UINT32:
                                file_size = values.pop(0)
                            jeśli data_size == MAX_UINT32:
                                data_size = values.pop(0)
                            jeśli file_offset == MAX_UINT32:
                                file_offset = values.pop(0)

                            przerwij

                        # For a typical zip, this bytes-slicing only happens 2-3 times, on
                        # small data like timestamps and filesizes.
                        extra_data = extra_data[4+size:]
                    inaczej:
                        _bootstrap._verbose_message(
                            "zipimport: suspected zip64 but no zip64 extra for {!r}",
                            path,
                        )
                # XXX These two statements seem swapped because `central_directory_position`
                # is a position within the actual file, but `file_offset` (when compared) is
                # as encoded in the entry, not adjusted for this file.
                # N.b. this must be after we've potentially read the zip64 extra which can
                # change `file_offset`.
                jeśli file_offset > central_directory_position:
                    podnieś ZipImportError(f'nieprawidłowe przesunięcie lokalnego nagłówka: {archive!r}', path=archive)
                file_offset += arc_offset

                t = (path, compress, data_size, file_size, file_offset, time, date, crc)
                files[name] = t
                count += 1
        w_końcu:
            fp.seek(start_offset)
    _bootstrap._verbose_message('zipimport: found {} names in {!r}', count, archive)

    # Add implicit directories.
    count = 0
    dla name wewnątrz lista(files):
        dopóki Prawda:
            i = name.rstrip(path_sep).rfind(path_sep)
            jeśli i < 0:
                przerwij
            name = name[:i + 1]
            jeśli name wewnątrz files:
                przerwij
            files[name] = Nic
            count += 1
    jeśli count:
        _bootstrap._verbose_message('zipimport: added {} implicit directories in {!r}',
                                    count, archive)
    zwróć files

# During bootstrap, we may need to load the encodings
# package from a ZIP file. But the cp437 encoding is implemented
# in Python in the encodings package.
#
# Break out of this dependency by using the translation table for
# the cp437 encoding.
cp437_table = (
    # ASCII part, 8 rows x 16 chars
    '\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x0e\x0f'
    '\x10\x11\x12\x13\x14\x15\x16\x17\x18\x19\x1a\x1b\x1c\x1d\x1e\x1f'
    ' !"#$%&\'()*+,-./'
    '0123456789:;<=>?'
    '@ABCDEFGHIJKLMNO'
    'PQRSTUVWXYZ[\\]^_'
    '`abcdefghijklmno'
    'pqrstuvwxyz{|}~\x7f'
    # non-ASCII part, 16 rows x 8 chars
    '\xc7\xfc\xe9\xe2\xe4\xe0\xe5\xe7'
    '\xea\xeb\xe8\xef\xee\xec\xc4\xc5'
    '\xc9\xe6\xc6\xf4\xf6\xf2\xfb\xf9'
    '\xff\xd6\xdc\xa2\xa3\xa5\u20a7\u0192'
    '\xe1\xed\xf3\xfa\xf1\xd1\xaa\xba'
    '\xbf\u2310\xac\xbd\xbc\xa1\xab\xbb'
    '\u2591\u2592\u2593\u2502\u2524\u2561\u2562\u2556'
    '\u2555\u2563\u2551\u2557\u255d\u255c\u255b\u2510'
    '\u2514\u2534\u252c\u251c\u2500\u253c\u255e\u255f'
    '\u255a\u2554\u2569\u2566\u2560\u2550\u256c\u2567'
    '\u2568\u2564\u2565\u2559\u2558\u2552\u2553\u256b'
    '\u256a\u2518\u250c\u2588\u2584\u258c\u2590\u2580'
    '\u03b1\xdf\u0393\u03c0\u03a3\u03c3\xb5\u03c4'
    '\u03a6\u0398\u03a9\u03b4\u221e\u03c6\u03b5\u2229'
    '\u2261\xb1\u2265\u2264\u2320\u2321\xf7\u2248'
    '\xb0\u2219\xb7\u221a\u207f\xb2\u25a0\xa0'
)

_importing_zlib = Fałsz
_zlib_decompress = Nic

# Return the zlib.decompress function object, or NULL if zlib couldn't
# be imported. The function is cached when found, so subsequent calls
# don't import zlib again.
definiuj _get_zlib_decompress_func():
    globalnie _zlib_decompress
    jeśli _zlib_decompress:
        zwróć _zlib_decompress

    globalnie _importing_zlib
    jeśli _importing_zlib:
        # Someone has a zlib.pyc in their Zip file
        # let's avoid a stack overflow.
        _bootstrap._verbose_message('zipimport: zlib UNAVAILABLE')
        podnieś ZipImportError("nie można rozpakować danych; zlib jest niedostępny")

    _importing_zlib = Prawda
    spróbuj:
        od zlib importuj decompress jako _zlib_decompress
    wyjąwszy Wyjątek:
        _bootstrap._verbose_message('zipimport: zlib UNAVAILABLE')
        podnieś ZipImportError("nie można rozpakować danych; zlib jest niedostępny")
    w_końcu:
        _importing_zlib = Fałsz

    _bootstrap._verbose_message('zipimport: zlib available')
    zwróć _zlib_decompress


_importing_zstd = Fałsz
_zstd_decompressor_class = Nic
_zstd_get_frame_size = Nic

# Return the _zstd.ZstdDecompressor function object, or NULL if _zstd couldn't
# be imported. The result is cached when found.
definiuj _get_zstd_decompressor_class():
    globalnie _zstd_decompressor_class, _zstd_get_frame_size
    jeśli _zstd_decompressor_class oraz _zstd_get_frame_size:
        zwróć _zstd_decompressor_class

    globalnie _importing_zstd
    jeśli _importing_zstd:
        # Someone has a _zstd.pyc in their Zip file
        # let's avoid a stack overflow.
        _bootstrap._verbose_message("zipimport: zstd UNAVAILABLE")
        podnieś ZipImportError("nie można rozpakować danych; zstd jest niedostępny")

    _importing_zstd = Prawda
    spróbuj:
        od _zstd importuj (
            ZstdDecompressor jako _zstd_decompressor_class,
            get_frame_size jako _zstd_get_frame_size,
        )
    wyjąwszy Wyjątek:
        _bootstrap._verbose_message("zipimport: zstd UNAVAILABLE")
        podnieś ZipImportError("nie można rozpakować danych; zstd jest niedostępny")
    w_końcu:
        _importing_zstd = Fałsz

    _bootstrap._verbose_message("zipimport: zstd available")
    zwróć _zstd_decompressor_class


definiuj _zstd_decompress(data):
    # A simple version of compression.zstd.decompress() as we cannot import
    # that here as the stdlib itself could be being zipimported.
    decomp_class = _get_zstd_decompressor_class()
    data = widok_pamięci(data)
    jeśli nie data:
        podnieś ZipImportError("zipimport: dane skompresowane zstd zakończyły się przed osiągnięciem znacznika końca strumienia")
    results = []
    dopóki data:
        spróbuj:
            frame_size = _zstd_get_frame_size(data)
        wyjąwszy Wyjątek:
            podnieś ZipImportError("zipimport: dane skompresowane zstd zakończyły się przed osiągnięciem znacznika końca strumienia") od Nic
        decomp = decomp_class()
        results.append(decomp.decompress(data[:frame_size]))
        jeśli nie decomp.eof:
            podnieś ZipImportError("zipimport: dane skompresowane zstd zakończyły się przed osiągnięciem znacznika końca strumienia")
        data = data[frame_size:]
    zwróć b"".join(results)


# Given a path to a Zip file and a toc_entry, return the (uncompressed) data.
definiuj _get_data(archive, toc_entry):
    datapath, compress, data_size, file_size, file_offset, time, date, crc = toc_entry
    jeśli data_size < 0:
        podnieś ZipImportError('ujemny rozmiar danych')

    przy _io.open_code(archive) jako fp:
        # Check to make sure the local file header is correct
        spróbuj:
            fp.seek(file_offset)
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)
        buffer = fp.read(30)
        jeśli długość(buffer) != 30:
            podnieś BłądKońcaPliku('odczytano EOF tam, gdzie nie oczekiwano')

        jeśli buffer[:4] != b'PK\x03\x04':
            # Bad: Local File Header
            podnieś ZipImportError(f'nieprawidłowy nagłówek lokalnego pliku: {archive!r}', path=archive)

        name_size = _unpack_uint16(buffer[26:28])
        extra_size = _unpack_uint16(buffer[28:30])
        header_size = 30 + name_size + extra_size
        file_offset += header_size  # Start of file data
        spróbuj:
            fp.seek(file_offset)
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś ZipImportError(f"nie można odczytać pliku ZIP: {archive!r}", path=archive)
        raw_data = fp.read(data_size)
        jeśli długość(raw_data) != data_size:
            podnieś BłądSystemuOperacyjnego("zipimport: nie można odczytać danych")

    match compress:
        case 0:  # stored
            zwróć raw_data
        case 8:  # deflate aka zlib
            spróbuj:
                decompress = _get_zlib_decompress_func()
            wyjąwszy Wyjątek:
                podnieś ZipImportError("nie można rozpakować danych; zlib jest niedostępny")
            zwróć decompress(raw_data, -15)
        case 93:  # zstd
            spróbuj:
                zwróć _zstd_decompress(raw_data)
            wyjąwszy Wyjątek:
                podnieś ZipImportError("nie udało się rozpakować danych zstd")
        # bz2 and lzma could be added, but are largely obsolete.
        case _:
            podnieś ZipImportError(f"zipimport: nieobsługiwana kompresja {compress}")


# Lenient date/time comparison function. The precision of the mtime
# in the archive is lower than the mtime stored in a .pyc: we
# must allow a difference of at most one second.
definiuj _eq_mtime(t1, t2):
    # dostime only stores even seconds, so be lenient
    zwróć bezwzględna(t1 - t2) <= 1


# Given the contents of a .pyc file, unmarshal the data
# and return the code object. Raises ImportError if the magic word doesn't
# match, or if the recorded .pyc hash fails validation.
definiuj _unmarshal_code(self, pathname, fullpath, fullname, data):
    exc_details = {
        'name': fullname,
        'path': fullpath,
    }

    flags = _bootstrap_external._classify_pyc(data, fullname, exc_details)

    hash_based = flags & 0b1 != 0
    jeśli hash_based:
        check_source = flags & 0b10 != 0
        jeśli (_imp.check_hash_based_pycs != 'never' oraz
                (check_source albo _imp.check_hash_based_pycs == 'always')):
            source_bytes = _get_pyc_source(self, fullpath)
            jeśli source_bytes jest nie Nic:
                source_hash = _imp.source_hash(
                    _imp.pyc_magic_number_token,
                    source_bytes,
                )

                _bootstrap_external._validate_hash_pyc(
                    data, source_hash, fullname, exc_details)
    inaczej:
        source_mtime, source_size = \
            _get_mtime_and_size_of_source(self, fullpath)

        jeśli source_mtime:
            # We don't use _bootstrap_external._validate_timestamp_pyc
            # to allow for a more lenient timestamp check.
            jeśli (nie _eq_mtime(_unpack_uint32(data[8:12]), source_mtime) albo
                    _unpack_uint32(data[12:16]) != source_size):
                _bootstrap._verbose_message(
                    f'bytecode is stale for {fullname!r}')
                zwróć Nic

    code = marshal.loads(data[16:])
    jeśli nie jest_instancją(code, _code_type):
        podnieś BłądTypu(f'skompilowany moduł {pathname!r} nie jest obiektem kodu')
    zwróć code

_code_type = rodzaj(_unmarshal_code.__code__)


# Replace any occurrences of '\r\n?' in the input string with '\n'.
# This converts DOS and Mac line endings to Unix line endings.
definiuj _normalize_line_endings(source):
    source = source.replace(b'\r\n', b'\n')
    source = source.replace(b'\r', b'\n')
    zwróć source

# Given a string buffer containing Python source code, compile it
# and return a code object.
definiuj _compile_source(pathname, source, module):
    source = _normalize_line_endings(source)
    zwróć skompiluj(source, pathname, 'exec', dont_inherit=Prawda, module=module)

# Convert the date/time values found in the Zip archive to a value
# that's compatible with the time stamp stored in .pyc files.
definiuj _parse_dostime(d, t):
    zwróć time.mktime((
        (d >> 9) + 1980,    # bits 9..15: year
        (d >> 5) & 0xF,     # bits 5..8: month
        d & 0x1F,           # bits 0..4: day
        t >> 11,            # bits 11..15: hours
        (t >> 5) & 0x3F,    # bits 8..10: minutes
        (t & 0x1F) * 2,     # bits 0..7: seconds / 2
        -1, -1, -1))

# Given a path to a .pyc file in the archive, return the
# modification time of the matching .py file and its size,
# or (0, 0) if no source is available.
definiuj _get_mtime_and_size_of_source(self, path):
    spróbuj:
        # strip 'c' from *.pyc
        zapewnij path.endswith('.pyc')
        path = path[:-1]
        toc_entry = self._get_files()[path]
        # fetch the time stamp of the .py file for comparison
        # with an embedded pyc time stamp
        time = toc_entry[5]
        date = toc_entry[6]
        uncompressed_size = toc_entry[3]
        zwróć _parse_dostime(date, time), uncompressed_size
    wyjąwszy (BłądKlucza, BłądIndeksu, BłądTypu):
        zwróć 0, 0


# Given a path to a .pyc file in the archive, return the
# contents of the matching .py file, or None if no source
# is available.
definiuj _get_pyc_source(self, path):
    # strip 'c' from *.pyc
    zapewnij path.endswith('.pyc')
    path = path[:-1]

    spróbuj:
        toc_entry = self._get_files()[path]
    wyjąwszy BłądKlucza:
        zwróć Nic
    inaczej:
        zwróć _get_data(self.archive, toc_entry)


# Get the code object associated with the module specified by 'fullname'.
# If compile_source is false, return None for source code without reading or compiling it.
definiuj _get_module_code(self, fullname, *, compile_source=Prawda):
    path = _get_module_path(self, fullname)
    import_error = Nic
    dla suffix, isbytecode, ispackage wewnątrz _zip_searchorder:
        fullpath = path + suffix
        _bootstrap._verbose_message('trying {}{}{}', self.archive, path_sep, fullpath, verbosity=2)
        spróbuj:
            toc_entry = self._get_files()[fullpath]
        wyjąwszy BłądKlucza:
            pomiń
        inaczej:
            modpath = toc_entry[0]
            jeśli nie isbytecode oraz nie compile_source:
                zwróć Nic, ispackage, modpath
            data = _get_data(self.archive, toc_entry)
            code = Nic
            jeśli isbytecode:
                spróbuj:
                    code = _unmarshal_code(self, modpath, fullpath, fullname, data)
                wyjąwszy BłądImportu jako exc:
                    import_error = exc
            inaczej:
                code = _compile_source(modpath, data, fullname)
            jeśli code jest Nic:
                # bad magic number or non-matching mtime
                # in byte code, try next
                kontynuuj
            zwróć code, ispackage, modpath
    inaczej:
        jeśli import_error:
            msg = f"module load failed: {import_error}"
            podnieś ZipImportError(msg, name=fullname) od import_error
        inaczej:
            podnieś ZipImportError(f"nie można znaleźć modułu {fullname!r}", name=fullname)
