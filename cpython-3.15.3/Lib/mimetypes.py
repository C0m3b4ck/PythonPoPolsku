"""Guess the MIME type of a file.

This module defines two useful functions:

guess_type(url, strict=True) -- guess the MIME type and encoding of a URL.

guess_extension(type, strict=True) -- guess the extension for a given MIME type.

It also contains the following, for tuning the behavior:

Data:

knownfiles -- list of files to parse
inited -- flag set when init() has been called
suffix_map -- dictionary mapping suffixes to suffixes
encodings_map -- dictionary mapping suffixes to encodings
types_map -- dictionary mapping suffixes to types

Functions:

init([files]) -- parse a list of files, default knownfiles (on Windows, the
  default values are taken from the registry)
read_mime_types(file) -- parse one file, return a dictionary or None
"""

importuj sys

spróbuj:
    od _winapi importuj _mimetypes_read_windows_registry
wyjąwszy BłądImportu:
    _mimetypes_read_windows_registry = Nic

spróbuj:
    importuj winreg jako _winreg
wyjąwszy BłądImportu:
    _winreg = Nic

__all__ = [
    "knownfiles", "inited", "MimeTypes",
    "guess_type", "guess_file_type", "guess_all_extensions", "guess_extension",
    "add_type", "init", "read_mime_types",
    "suffix_map", "encodings_map", "types_map", "common_types"
]

jeśli sys.platform == "win32":
    # The default paths would resolve to the root of the current drive on Windows
    # (e.g. C:\etc\mime.types), which unprivileged users can usually create.
    # Only the registry is used by default.
    knownfiles = []
inaczej:
    knownfiles = [
        "/etc/mime.types",
        "/etc/httpd/mime.types",                    # Mac OS X
        "/etc/httpd/conf/mime.types",               # Apache
        "/etc/apache/mime.types",                   # Apache 1
        "/etc/apache2/mime.types",                  # Apache 2
        "/usr/local/etc/httpd/conf/mime.types",
        "/usr/local/lib/netscape/mime.types",
        "/usr/local/etc/httpd/conf/mime.types",     # Apache 1.2
        "/usr/local/etc/mime.types",                # Apache 1.3
        ]

inited = Fałsz
_db = Nic


klasa MimeTypes:
    """MIME-types datastore.

    This datastore can handle information from mime.types-style files
    and supports basic determination of MIME type from a filename or
    URL, and can guess a reasonable extension given a MIME type.
    """

    definiuj __init__(self, filenames=(), strict=Prawda):
        jeśli nie inited:
            init()
        self.encodings_map = _encodings_map_default.copy()
        self.suffix_map = _suffix_map_default.copy()
        self.types_map = ({}, {}) # dict for (non-strict, strict)
        self.types_map_inv = ({}, {})
        dla (ext, type) wewnątrz _types_map_default.items():
            self.add_type(type, ext, Prawda)
        dla (ext, type) wewnątrz _common_types_default.items():
            self.add_type(type, ext, Fałsz)
        dla name wewnątrz filenames:
            self.read(name, strict)

    definiuj add_type(self, type, ext, strict=Prawda):
        """Add a mapping between a type and an extension.

        When the extension is already known, the new
        type will replace the old one. When the type
        is already known the extension will be added
        to the list of known extensions.

        If strict is true, information will be added to
        list of standard types, else to the list of non-standard
        types.

        Valid extensions are empty or start with a '.'.
        """
        jeśli ext oraz nie ext.startswith('.'):
            od warnings importuj _deprecated

            _deprecated(
                "Undotted extensions",
                "Using undotted extensions is deprecated and "
                "will raise a ValueError in Python {remove}",
                remove=(3, 16),
            )

        jeśli nie type:
            zwróć
        self.types_map[strict][ext] = type
        exts = self.types_map_inv[strict].setdefault(type, [])
        jeśli ext nie wewnątrz exts:
            exts.append(ext)

    definiuj guess_type(self, url, strict=Prawda):
        """Guess the type of a file which is either a URL or a path-like object.

        Return value is a tuple (type, encoding) where type is None if
        the type can't be guessed (no or unknown suffix) or a string
        of the form type/subtype, usable for a MIME Content-type
        header; and encoding is None for no encoding or the name of
        the program used to encode (e.g. compress or gzip).  The
        mappings are table driven.  Encoding suffixes are case
        sensitive; type suffixes are first tried case sensitive, then
        case insensitive.

        The suffixes .tgz, .taz and .tz (case sensitive!) are all
        mapped to '.tar.gz'.  (This is table-driven too, using the
        dictionary suffix_map.)

        Optional 'strict' argument when False adds a bunch of commonly found,
        but non-standard types.
        """
        # Lazy import to improve module import time
        importuj os
        importuj urllib.parse

        # TODO: Deprecate accepting file paths (in particular path-like objects).
        url = os.fspath(url)
        p = urllib.parse.urlparse(url)
        jeśli p.scheme oraz długość(p.scheme) > 1:
            scheme = p.scheme
            url = p.path
        inaczej:
            zwróć self.guess_file_type(url, strict=strict)
        jeśli scheme == 'data':
            # syntax of data URLs:
            # dataurl   := "data:" [ mediatype ] [ ";base64" ] "," data
            # mediatype := [ type "/" subtype ] *( ";" parameter )
            # data      := *urlchar
            # parameter := attribute "=" value
            # type/subtype defaults to "text/plain"
            comma = url.find(',')
            jeśli comma < 0:
                # bad data URL
                zwróć Nic, Nic
            semi = url.find(';', 0, comma)
            jeśli semi >= 0:
                type = url[:semi]
            inaczej:
                type = url[:comma]
            jeśli '=' wewnątrz type albo '/' nie wewnątrz type:
                type = 'text/plain'
            zwróć type, Nic           # never compressed, so encoding is None

        # Lazy import to improve module import time
        importuj posixpath

        zwróć self._guess_file_type(url, strict, posixpath.splitext)

    definiuj guess_file_type(self, path, *, strict=Prawda):
        """Guess the type of a file based on its path.

        Similar to guess_type(), but takes file path instead of URL.
        """
        # Lazy import to improve module import time
        importuj os

        path = os.fsdecode(path)
        path = os.path.splitdrive(path)[1]
        zwróć self._guess_file_type(path, strict, os.path.splitext)

    definiuj _guess_file_type(self, path, strict, splitext):
        base, ext = splitext(path)
        dopóki (ext_lower := ext.lower()) wewnątrz self.suffix_map:
            base, ext = splitext(base + self.suffix_map[ext_lower])
        # encodings_map is case sensitive
        jeśli ext wewnątrz self.encodings_map:
            encoding = self.encodings_map[ext]
            base, ext = splitext(base)
        inaczej:
            encoding = Nic
        ext = ext.lower()
        types_map = self.types_map[Prawda]
        jeśli ext wewnątrz types_map:
            zwróć types_map[ext], encoding
        albo_jeśli strict:
            zwróć Nic, encoding
        types_map = self.types_map[Fałsz]
        jeśli ext wewnątrz types_map:
            zwróć types_map[ext], encoding
        inaczej:
            zwróć Nic, encoding

    definiuj guess_all_extensions(self, type, strict=Prawda):
        """Guess the extensions for a file based on its MIME type.

        Return value is a list of strings giving the possible filename
        extensions, including the leading dot ('.').  The extension is not
        guaranteed to have been associated with any particular data stream,
        but would be mapped to the MIME type 'type' by guess_type().

        Optional 'strict' argument when false adds a bunch of commonly found,
        but non-standard types.
        """
        type = type.lower()
        extensions = lista(self.types_map_inv[Prawda].get(type, []))
        jeśli nie strict:
            dla ext wewnątrz self.types_map_inv[Fałsz].get(type, []):
                jeśli ext nie wewnątrz extensions:
                    extensions.append(ext)
        zwróć extensions

    definiuj guess_extension(self, type, strict=Prawda):
        """Guess the extension for a file based on its MIME type.

        Return value is a string giving a filename extension,
        including the leading dot ('.').  The extension is not
        guaranteed to have been associated with any particular data
        stream, but would be mapped to the MIME type 'type' by
        guess_type().  If no extension can be guessed for 'type', None
        is returned.

        Optional 'strict' argument when false adds a bunch of commonly found,
        but non-standard types.
        """
        extensions = self.guess_all_extensions(type, strict)
        jeśli nie extensions:
            zwróć Nic
        zwróć extensions[0]

    definiuj read(self, filename, strict=Prawda):
        """
        Read a single mime.types-format file, specified by pathname.

        If strict is true, information will be added to
        list of standard types, else to the list of non-standard
        types.
        """
        przy otwórz(filename, encoding='utf-8', errors='surrogateescape') jako fp:
            self.readfp(fp, strict)

    definiuj readfp(self, fp, strict=Prawda):
        """
        Read a single mime.types-format file.

        If strict is true, information will be added to
        list of standard types, else to the list of non-standard
        types.
        """
        dopóki line := fp.readline():
            words = line.split()
            dla i wewnątrz zakres(długość(words)):
                jeśli words[i][0] == '#':
                    usuń words[i:]
                    przerwij
            jeśli nie words:
                kontynuuj
            type, suffixes = words[0], words[1:]
            dla suff wewnątrz suffixes:
                self.add_type(type, '.' + suff, strict)

    definiuj read_windows_registry(self, strict=Prawda):
        """
        Load the MIME types database from Windows registry.

        If strict is true, information will be added to
        list of standard types, else to the list of non-standard
        types.
        """

        jeśli nie _mimetypes_read_windows_registry oraz nie _winreg:
            zwróć

        add_type = self.add_type
        jeśli strict:
            add_type = lambda type, ext: self.add_type(type, ext, Prawda)

        # Accelerated function if it is available
        jeśli _mimetypes_read_windows_registry:
            _mimetypes_read_windows_registry(add_type)
        albo_jeśli _winreg:
            self._read_windows_registry(add_type)

    @metoda_klasowa
    definiuj _read_windows_registry(cls, add_type):
        definiuj enum_types(mimedb):
            i = 0
            dopóki Prawda:
                spróbuj:
                    ctype = _winreg.EnumKey(mimedb, i)
                wyjąwszy BłądSystemuOperacyjnego:
                    przerwij
                inaczej:
                    jeśli '\0' nie wewnątrz ctype:
                        wydaj ctype
                i += 1

        przy _winreg.OpenKey(_winreg.HKEY_CLASSES_ROOT, '') jako hkcr:
            dla subkeyname wewnątrz enum_types(hkcr):
                spróbuj:
                    przy _winreg.OpenKey(hkcr, subkeyname) jako subkey:
                        # Only check file extensions
                        jeśli nie subkeyname.startswith("."):
                            kontynuuj
                        # raises OSError if no 'Content Type' value
                        mimetype, datatype = _winreg.QueryValueEx(
                            subkey, 'Content Type')
                        jeśli datatype != _winreg.REG_SZ:
                            kontynuuj
                        add_type(mimetype, subkeyname)
                wyjąwszy BłądSystemuOperacyjnego:
                    kontynuuj

definiuj guess_type(url, strict=Prawda):
    """Guess the type of a file based on its URL.

    Return value is a tuple (type, encoding) where type is None if the
    type can't be guessed (no or unknown suffix) or a string of the
    form type/subtype, usable for a MIME Content-type header; and
    encoding is None for no encoding or the name of the program used
    to encode (e.g. compress or gzip).  The mappings are table
    driven.  Encoding suffixes are case sensitive; type suffixes are
    first tried case sensitive, then case insensitive.

    The suffixes .tgz, .taz and .tz (case sensitive!) are all mapped
    to ".tar.gz".  (This is table-driven too, using the dictionary
    suffix_map).

    Optional 'strict' argument when false adds a bunch of commonly found, but
    non-standard types.
    """
    jeśli _db jest Nic:
        init()
    zwróć _db.guess_type(url, strict)


definiuj guess_file_type(path, *, strict=Prawda):
    """Guess the type of a file based on its path.

    Similar to guess_type(), but takes file path instead of URL.
    """
    jeśli _db jest Nic:
        init()
    zwróć _db.guess_file_type(path, strict=strict)


definiuj guess_all_extensions(type, strict=Prawda):
    """Guess the extensions for a file based on its MIME type.

    Return value is a list of strings giving the possible filename
    extensions, including the leading dot ('.').  The extension is not
    guaranteed to have been associated with any particular data
    stream, but would be mapped to the MIME type 'type' by
    guess_type().  If no extension can be guessed for 'type', None
    is returned.

    Optional 'strict' argument when false adds a bunch of commonly found,
    but non-standard types.
    """
    jeśli _db jest Nic:
        init()
    zwróć _db.guess_all_extensions(type, strict)

definiuj guess_extension(type, strict=Prawda):
    """Guess the extension for a file based on its MIME type.

    Return value is a string giving a filename extension, including the
    leading dot ('.').  The extension is not guaranteed to have been
    associated with any particular data stream, but would be mapped to the
    MIME type 'type' by guess_type().  If no extension can be guessed for
    'type', None is returned.

    Optional 'strict' argument when false adds a bunch of commonly found,
    but non-standard types.
    """
    jeśli _db jest Nic:
        init()
    zwróć _db.guess_extension(type, strict)

definiuj add_type(type, ext, strict=Prawda):
    """Add a mapping between a type and an extension.

    When the extension is already known, the new
    type will replace the old one. When the type
    is already known the extension will be added
    to the list of known extensions.

    If strict is true, information will be added to
    list of standard types, else to the list of non-standard
    types.
    """
    jeśli _db jest Nic:
        init()
    zwróć _db.add_type(type, ext, strict)


definiuj init(files=Nic):
    globalnie suffix_map, types_map, encodings_map, common_types
    globalnie inited, _db
    inited = Prawda    # so that MimeTypes.__init__() doesn't call us again

    jeśli files jest Nic albo _db jest Nic:
        db = MimeTypes()
        # Quick return if not supported
        db.read_windows_registry()

        jeśli files jest Nic:
            files = knownfiles
        inaczej:
            files = knownfiles + lista(files)
    inaczej:
        db = _db

    # Lazy import to improve module import time
    importuj os

    dla file wewnątrz files:
        jeśli os.path.isfile(file):
            db.read(file)
    encodings_map = db.encodings_map
    suffix_map = db.suffix_map
    types_map = db.types_map[Prawda]
    common_types = db.types_map[Fałsz]
    # Make the DB a global variable now that it is fully initialized
    _db = db


definiuj read_mime_types(file):
    spróbuj:
        f = otwórz(file, encoding='utf-8', errors='surrogateescape')
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Nic
    przy f:
        db = MimeTypes()
        db.readfp(f, Prawda)
        zwróć db.types_map[Prawda]


definiuj _default_mime_types():
    globalnie suffix_map, _suffix_map_default
    globalnie encodings_map, _encodings_map_default
    globalnie types_map, _types_map_default
    globalnie common_types, _common_types_default

    suffix_map = _suffix_map_default = {
        '.svgz': '.svg.gz',
        '.tgz': '.tar.gz',
        '.taz': '.tar.gz',
        '.tz': '.tar.gz',
        '.tbz2': '.tar.bz2',
        '.txz': '.tar.xz',
        }

    encodings_map = _encodings_map_default = {
        '.gz': 'gzip',
        '.Z': 'compress',
        '.bz2': 'bzip2',
        '.xz': 'xz',
        '.br': 'br',
        }

    # Before adding new types, make sure they are either registered with IANA,
    # at https://www.iana.org/assignments/media-types/media-types.xhtml
    # or extensions, i.e. using the x- prefix

    # If you add to these, please keep them sorted by mime type.
    # Make sure the entry with the preferred file extension for a particular mime type
    # appears before any others of the same mimetype.
    types_map = _types_map_default = {
        '.js'     : 'text/javascript',
        '.mjs'    : 'text/javascript',
        '.dcm'    : 'application/dicom',
        '.efi'    : 'application/efi',
        '.epub'   : 'application/epub+zip',
        '.gz'     : 'application/gzip',
        '.json'   : 'application/json',
        '.webmanifest': 'application/manifest+json',
        '.doc'    : 'application/msword',
        '.dot'    : 'application/msword',
        '.wiz'    : 'application/msword',
        '.nq'     : 'application/n-quads',
        '.nt'     : 'application/n-triples',
        '.cjs'    : 'application/node',
        '.bin'    : 'application/octet-stream',
        '.a'      : 'application/octet-stream',
        '.o'      : 'application/octet-stream',
        '.obj'    : 'application/octet-stream',
        '.so'     : 'application/octet-stream',
        '.oda'    : 'application/oda',
        '.ogx'    : 'application/ogg',
        '.pdf'    : 'application/pdf',
        '.ai'     : 'application/pdf',
        '.p7c'    : 'application/pkcs7-mime',
        '.ps'     : 'application/postscript',
        '.eps'    : 'application/postscript',
        '.rtf'    : 'application/rtf',
        '.sql'    : 'application/sql',
        '.texi'   : 'application/texinfo',
        '.texinfo': 'application/texinfo',
        '.toml'   : 'application/toml',
        '.trig'   : 'application/trig',
        '.m3u'    : 'application/vnd.apple.mpegurl',
        '.m3u8'   : 'application/vnd.apple.mpegurl',
        '.dll'    : 'application/vnd.microsoft.portable-executable',
        '.exe'    : 'application/vnd.microsoft.portable-executable',
        '.cab'    : 'application/vnd.ms-cab-compressed',
        '.xls'    : 'application/vnd.ms-excel',
        '.xlb'    : 'application/vnd.ms-excel',
        '.eot'    : 'application/vnd.ms-fontobject',
        '.chm'    : 'application/vnd.ms-htmlhelp',
        '.thmx'   : 'application/vnd.ms-officetheme',
        '.ppt'    : 'application/vnd.ms-powerpoint',
        '.pot'    : 'application/vnd.ms-powerpoint',
        '.ppa'    : 'application/vnd.ms-powerpoint',
        '.pps'    : 'application/vnd.ms-powerpoint',
        '.pwz'    : 'application/vnd.ms-powerpoint',
        '.odg'    : 'application/vnd.oasis.opendocument.graphics',
        '.odp'    : 'application/vnd.oasis.opendocument.presentation',
        '.ods'    : 'application/vnd.oasis.opendocument.spreadsheet',
        '.odt'    : 'application/vnd.oasis.opendocument.text',
        '.pptx'   : 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        '.xlsx'   : 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        '.docx'   : 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        '.rar'    : 'application/vnd.rar',
        '.sqlite3': 'application/vnd.sqlite3',
        '.sqlite' : 'application/vnd.sqlite3',
        '.wasm'   : 'application/wasm',
        '.7z'     : 'application/x-7z-compressed',
        '.bcpio'  : 'application/x-bcpio',
        '.cpio'   : 'application/x-cpio',
        '.csh'    : 'application/x-csh',
        '.deb'    : 'application/x-debian-package',
        '.dvi'    : 'application/x-dvi',
        '.gtar'   : 'application/x-gtar',
        '.hdf'    : 'application/x-hdf',
        '.h5'     : 'application/x-hdf5',
        '.latex'  : 'application/x-latex',
        '.mif'    : 'application/x-mif',
        '.cdf'    : 'application/x-netcdf',
        '.nc'     : 'application/x-netcdf',
        '.p12'    : 'application/x-pkcs12',
        '.php'    : 'application/x-httpd-php',
        '.pfx'    : 'application/x-pkcs12',
        '.ram'    : 'application/x-pn-realaudio',
        '.pyc'    : 'application/x-python-code',
        '.pyo'    : 'application/x-python-code',
        '.rpm'    : 'application/x-rpm',
        '.sh'     : 'application/x-sh',
        '.shar'   : 'application/x-shar',
        '.swf'    : 'application/x-shockwave-flash',
        '.sv4cpio': 'application/x-sv4cpio',
        '.sv4crc' : 'application/x-sv4crc',
        '.tar'    : 'application/x-tar',
        '.tcl'    : 'application/x-tcl',
        '.tex'    : 'application/x-tex',
        '.roff'   : 'application/x-troff',
        '.t'      : 'application/x-troff',
        '.tr'     : 'application/x-troff',
        '.man'    : 'application/x-troff-man',
        '.me'     : 'application/x-troff-me',
        '.ms'     : 'application/x-troff-ms',
        '.ustar'  : 'application/x-ustar',
        '.src'    : 'application/x-wais-source',
        '.xsl'    : 'application/xml',
        '.rdf'    : 'application/xml',
        '.wsdl'   : 'application/xml',
        '.xpdl'   : 'application/xml',
        '.yaml'   : 'application/yaml',
        '.yml'    : 'application/yaml',
        '.zip'    : 'application/zip',
        '.3gp'    : 'audio/3gpp',
        '.3gpp'   : 'audio/3gpp',
        '.3g2'    : 'audio/3gpp2',
        '.3gpp2'  : 'audio/3gpp2',
        '.aac'    : 'audio/aac',
        '.adts'   : 'audio/aac',
        '.loas'   : 'audio/aac',
        '.ass'    : 'audio/aac',
        '.au'     : 'audio/basic',
        '.snd'    : 'audio/basic',
        '.flac'   : 'audio/flac',
        '.mka'    : 'audio/matroska',
        '.m4a'    : 'audio/mp4',
        '.mp3'    : 'audio/mpeg',
        '.mp2'    : 'audio/mpeg',
        '.ogg'    : 'audio/ogg',
        '.opus'   : 'audio/opus',
        '.aif'    : 'audio/x-aiff',
        '.aifc'   : 'audio/x-aiff',
        '.aiff'   : 'audio/x-aiff',
        '.ra'     : 'audio/x-pn-realaudio',
        '.wav'    : 'audio/vnd.wave',
        '.weba'   : 'audio/webm',
        '.ttc'    : 'font/collection',
        '.otf'    : 'font/otf',
        '.ttf'    : 'font/ttf',
        '.woff'   : 'font/woff',
        '.woff2'  : 'font/woff2',
        '.hjif'   : 'haptics/hjif',
        '.hmpg'   : 'haptics/hmpg',
        '.ivs'    : 'haptics/ivs',
        '.avif'   : 'image/avif',
        '.bmp'    : 'image/bmp',
        '.emf'    : 'image/emf',
        '.fits'   : 'image/fits',
        '.g3'     : 'image/g3fax',
        '.gif'    : 'image/gif',
        '.ief'    : 'image/ief',
        '.jp2'    : 'image/jp2',
        '.jpg'    : 'image/jpeg',
        '.jpe'    : 'image/jpeg',
        '.jpeg'   : 'image/jpeg',
        '.jpm'    : 'image/jpm',
        '.jpx'    : 'image/jpx',
        '.jxl'    : 'image/jxl',
        '.heic'   : 'image/heic',
        '.heif'   : 'image/heif',
        '.png'    : 'image/png',
        '.svg'    : 'image/svg+xml',
        '.t38'    : 'image/t38',
        '.tiff'   : 'image/tiff',
        '.tif'    : 'image/tiff',
        '.tfx'    : 'image/tiff-fx',
        '.ico'    : 'image/vnd.microsoft.icon',
        '.webp'   : 'image/webp',
        '.wmf'    : 'image/wmf',
        '.ras'    : 'image/x-cmu-raster',
        '.pnm'    : 'image/x-portable-anymap',
        '.pbm'    : 'image/x-portable-bitmap',
        '.pgm'    : 'image/x-portable-graymap',
        '.ppm'    : 'image/x-portable-pixmap',
        '.rgb'    : 'image/x-rgb',
        '.xbm'    : 'image/x-xbitmap',
        '.xpm'    : 'image/x-xpixmap',
        '.xwd'    : 'image/x-xwindowdump',
        '.eml'    : 'message/rfc822',
        '.mht'    : 'message/rfc822',
        '.mhtml'  : 'message/rfc822',
        '.nws'    : 'message/rfc822',
        '.gltf'   : 'model/gltf+json',
        '.glb'    : 'model/gltf-binary',
        '.stl'    : 'model/stl',
        '.css'    : 'text/css',
        '.csv'    : 'text/csv',
        '.html'   : 'text/html',
        '.htm'    : 'text/html',
        '.md'     : 'text/markdown',
        '.markdown': 'text/markdown',
        '.n3'     : 'text/n3',
        '.txt'    : 'text/plain',
        '.bat'    : 'text/plain',
        '.c'      : 'text/plain',
        '.h'      : 'text/plain',
        '.ksh'    : 'text/plain',
        '.pl'     : 'text/plain',
        '.srt'    : 'text/plain',
        '.rtx'    : 'text/richtext',
        '.tsv'    : 'text/tab-separated-values',
        '.vtt'    : 'text/vtt',
        '.py'     : 'text/x-python',
        '.rst'    : 'text/x-rst',
        '.etx'    : 'text/x-setext',
        '.sgm'    : 'text/x-sgml',
        '.sgml'   : 'text/x-sgml',
        '.vcf'    : 'text/x-vcard',
        '.xml'    : 'text/xml',
        '.mkv'    : 'video/matroska',
        '.mk3d'   : 'video/matroska-3d',
        '.mp4'    : 'video/mp4',
        '.mpeg'   : 'video/mpeg',
        '.m1v'    : 'video/mpeg',
        '.mpa'    : 'video/mpeg',
        '.mpe'    : 'video/mpeg',
        '.mpg'    : 'video/mpeg',
        '.ogv'    : 'video/ogg',
        '.mov'    : 'video/quicktime',
        '.qt'     : 'video/quicktime',
        '.webm'   : 'video/webm',
        '.avi'    : 'video/vnd.avi',
        '.m4v'    : 'video/x-m4v',
        '.wmv'    : 'video/x-ms-wmv',
        '.movie'  : 'video/x-sgi-movie',
        }

    # These are non-standard types, commonly found in the wild.  They will
    # only match if strict=0 flag is given to the API methods.

    # Please sort these too
    common_types = _common_types_default = {
        '.apk' : 'application/vnd.android.package-archive',
        '.midi': 'audio/midi',
        '.mid' : 'audio/midi',
        '.pict': 'image/pict',
        '.pct' : 'image/pict',
        '.pic' : 'image/pict',
        '.xul' : 'text/xul',
        }


_default_mime_types()


definiuj _parse_args(args):
    od argparse importuj ArgumentParser

    parser = ArgumentParser(
        description='map filename extensions to MIME types',
    )
    parser.add_argument(
        '-e', '--extension',
        action='store_true',
        help='guess extension instead of type'
    )
    parser.add_argument(
        '-l', '--lenient',
        action='store_true',
        help='additionally search for common but non-standard types'
    )
    parser.add_argument('type', nargs='+', help='a type to search')
    args = parser.parse_args(args)
    zwróć args, parser.format_help()


definiuj _main(args=Nic):
    """Run the mimetypes command-line interface and return a text to print."""
    args, help_text = _parse_args(args)

    results = []
    jeśli args.extension:
        dla gtype wewnątrz args.type:
            guess = guess_extension(gtype, nie args.lenient)
            jeśli guess:
                results.append(tekst(guess))
            inaczej:
                results.append(f"error: unknown type {gtype}")
        zwróć results
    inaczej:
        dla gtype wewnątrz args.type:
            guess, encoding = guess_type(gtype, nie args.lenient)
            jeśli guess:
                results.append(f"type: {guess} encoding: {encoding}")
            inaczej:
                results.append(f"error: media type unknown for {gtype}")
        zwróć results


jeśli __name__ == '__main__':
    importuj sys

    results = _main()
    wyświetl("\n".join(results))
    sys.exit(którakolwiek(result.startswith("error: ") dla result wewnątrz results))
