"""Object-oriented filesystem paths.

This module provides classes to represent abstract paths and concrete
paths with operations that have semantics appropriate for different
operating systems.
"""

importuj io
importuj ntpath
importuj operator
importuj os
importuj posixpath
importuj sys
od errno importuj *
od itertools importuj chain
od stat importuj (
    S_IMODE, S_ISDIR, S_ISREG, S_ISLNK, S_ISSOCK, S_ISBLK, S_ISCHR, S_ISFIFO,
)
od _collections_abc importuj Sequence
lazy importuj shutil
lazy od glob importuj _StringGlobber, _no_recurse_symlinks

spróbuj:
    importuj pwd
wyjąwszy BłądImportu:
    pwd = Nic
spróbuj:
    importuj grp
wyjąwszy BłądImportu:
    grp = Nic

od pathlib._os importuj (
    vfsopen, vfspath,
    ensure_different_files, ensure_distinct_paths,
    copyfile2, copyfileobj,
)


__all__ = [
    "UnsupportedOperation",
    "PurePath", "PurePosixPath", "PureWindowsPath",
    "Path", "PosixPath", "WindowsPath",
    ]


klasa UnsupportedOperation(BłądNiezaimplementowania):
    """An exception that is raised when an unsupported operation is attempted.
    """
    pomiń


klasa _PathParents(Sequence):
    """This object provides sequence-like access to the logical ancestors
    of a path.  Don't try to construct it yourself."""
    __slots__ = ('_path', '_drv', '_root', '_tail')

    definiuj __init__(self, path):
        self._path = path
        self._drv = path.drive
        self._root = path.root
        self._tail = path._tail

    definiuj __len__(self):
        zwróć długość(self._tail)

    definiuj __getitem__(self, idx):
        jeśli jest_instancją(idx, wycinek):
            zwróć krotka(self[i] dla i wewnątrz zakres(*idx.indices(długość(self))))

        jeśli idx >= długość(self) albo idx < -długość(self):
            podnieś BłądIndeksu(idx)
        jeśli idx < 0:
            idx += długość(self)
        zwróć self._path._from_parsed_parts(self._drv, self._root,
                                             self._tail[:-idx - 1])

    definiuj __repr__(self):
        zwróć "<{}.parents>".format(rodzaj(self._path).__name__)


klasa PurePath:
    """Base class for manipulating paths without I/O.

    PurePath represents a filesystem path and offers operations which
    don't imply any actual filesystem I/O.  Depending on your system,
    instantiating a PurePath will return either a PurePosixPath or a
    PureWindowsPath object.  You can also instantiate either of these classes
    directly, regardless of your system.
    """

    __slots__ = (
        # The `_raw_paths` slot stores unjoined string paths. This is set in
        # the `__init__()` method.
        '_raw_paths',

        # The `_drv`, `_root` and `_tail_cached` slots store parsed and
        # normalized parts of the path. They are set when any of the `drive`,
        # `root` or `_tail` properties are accessed for the first time. The
        # three-part division corresponds to the result of
        # `os.path.splitroot()`, except that the tail is further split on path
        # separators (i.e. it is a list of strings), and that the root and
        # tail are normalized.
        '_drv', '_root', '_tail_cached',

        # The `_str` slot stores the string representation of the path,
        # computed from the drive, root and tail when `__str__()` is called
        # for the first time. It's used to implement `_str_normcase`
        '_str',

        # The `_str_normcase_cached` slot stores the string path with
        # normalized case. It is set when the `_str_normcase` property is
        # accessed for the first time. It's used to implement `__eq__()`
        # `__hash__()`, and `_parts_normcase`
        '_str_normcase_cached',

        # The `_parts_normcase_cached` slot stores the case-normalized
        # string path after splitting on path separators. It's set when the
        # `_parts_normcase` property is accessed for the first time. It's used
        # to implement comparison methods like `__lt__()`.
        '_parts_normcase_cached',

        # The `_hash` slot stores the hash of the case-normalized string
        # path. It's set when `__hash__()` is called for the first time.
        '_hash',
    )
    parser = os.path

    definiuj __new__(cls, *args, **kwargs):
        """Construct a PurePath from one or several strings and or existing
        PurePath objects.  The strings and path objects are combined so as
        to yield a canonicalized path, which is incorporated into the
        new PurePath object.
        """
        jeśli cls jest PurePath:
            cls = PureWindowsPath jeśli os.name == 'nt' inaczej PurePosixPath
        zwróć obiekt.__new__(cls)

    definiuj __init__(self, *args):
        paths = []
        dla arg wewnątrz args:
            jeśli jest_instancją(arg, PurePath):
                jeśli arg.parser jest nie self.parser:
                    # GH-103631: Convert separators for backwards compatibility.
                    paths.append(arg.as_posix())
                inaczej:
                    paths.extend(arg._raw_paths)
            inaczej:
                spróbuj:
                    path = os.fspath(arg)
                wyjąwszy BłądTypu:
                    path = arg
                jeśli nie jest_instancją(path, tekst):
                    podnieś BłądTypu(
                        "argument powinien być tekstem lub obiektem os.PathLike, "
                        "którego __fspath__ zwraca tekst, "
                        f"nie {rodzaj(path).__name__!r}")
                paths.append(path)
        self._raw_paths = paths

    definiuj with_segments(self, *pathsegments):
        """Construct a new path object from any number of path-like objects.
        Subclasses may override this method to customize how new path objects
        are created from methods like `iterdir()`.
        """
        zwróć rodzaj(self)(*pathsegments)

    definiuj joinpath(self, *pathsegments):
        """Combine this path with one or several arguments, and return a
        new path representing either a subpath (if all arguments are relative
        paths) or a totally different path (if one of the arguments is
        anchored).
        """
        zwróć self.with_segments(self, *pathsegments)

    definiuj __truediv__(self, key):
        spróbuj:
            zwróć self.with_segments(self, key)
        wyjąwszy BłądTypu:
            zwróć Niezaimplementowane

    definiuj __rtruediv__(self, key):
        spróbuj:
            zwróć self.with_segments(key, self)
        wyjąwszy BłądTypu:
            zwróć Niezaimplementowane

    definiuj __reduce__(self):
        zwróć self.__class__, krotka(self._raw_paths)

    definiuj __repr__(self):
        zwróć "{}({!r})".format(self.__class__.__name__, self.as_posix())

    definiuj __bytes__(self):
        """Return the bytes representation of the path.  This is only
        recommended to use under Unix."""
        zwróć os.fsencode(self)

    @właściwość
    definiuj _str_normcase(self):
        # String with normalized case, for hashing and equality checks
        spróbuj:
            zwróć self._str_normcase_cached
        wyjąwszy BłądAtrybutu:
            jeśli self.parser jest posixpath:
                self._str_normcase_cached = tekst(self)
            inaczej:
                self._str_normcase_cached = tekst(self).lower()
            zwróć self._str_normcase_cached

    definiuj __hash__(self):
        spróbuj:
            zwróć self._hash
        wyjąwszy BłądAtrybutu:
            self._hash = skrót(self._str_normcase)
            zwróć self._hash

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, PurePath):
            zwróć Niezaimplementowane
        zwróć self._str_normcase == other._str_normcase oraz self.parser jest other.parser

    @właściwość
    definiuj _parts_normcase(self):
        # Cached parts with normalized case, for comparisons.
        spróbuj:
            zwróć self._parts_normcase_cached
        wyjąwszy BłądAtrybutu:
            self._parts_normcase_cached = self._str_normcase.split(self.parser.sep)
            zwróć self._parts_normcase_cached

    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, PurePath) albo self.parser jest nie other.parser:
            zwróć Niezaimplementowane
        zwróć self._parts_normcase < other._parts_normcase

    definiuj __le__(self, other):
        jeśli nie jest_instancją(other, PurePath) albo self.parser jest nie other.parser:
            zwróć Niezaimplementowane
        zwróć self._parts_normcase <= other._parts_normcase

    definiuj __gt__(self, other):
        jeśli nie jest_instancją(other, PurePath) albo self.parser jest nie other.parser:
            zwróć Niezaimplementowane
        zwróć self._parts_normcase > other._parts_normcase

    definiuj __ge__(self, other):
        jeśli nie jest_instancją(other, PurePath) albo self.parser jest nie other.parser:
            zwróć Niezaimplementowane
        zwróć self._parts_normcase >= other._parts_normcase

    definiuj __str__(self):
        """Return the string representation of the path, suitable for
        passing to system calls."""
        spróbuj:
            zwróć self._str
        wyjąwszy BłądAtrybutu:
            self._str = self._format_parsed_parts(self.drive, self.root,
                                                  self._tail) albo '.'
            zwróć self._str

    __fspath__ = __str__
    __vfspath__ = __str__

    @metoda_klasowa
    definiuj _format_parsed_parts(cls, drv, root, tail):
        jeśli drv albo root:
            zwróć drv + root + cls.parser.sep.join(tail)
        albo_jeśli tail oraz cls.parser.splitdrive(tail[0])[0]:
            tail = ['.'] + tail
        zwróć cls.parser.sep.join(tail)

    definiuj _from_parsed_parts(self, drv, root, tail):
        path = self._from_parsed_string(self._format_parsed_parts(drv, root, tail))
        path._drv = drv
        path._root = root
        path._tail_cached = tail
        zwróć path

    definiuj _from_parsed_string(self, path_str):
        path = self.with_segments(path_str)
        path._str = path_str albo '.'
        zwróć path

    @metoda_klasowa
    definiuj _parse_path(cls, path):
        jeśli nie path:
            zwróć '', '', []
        sep = cls.parser.sep
        altsep = cls.parser.altsep
        jeśli altsep:
            path = path.replace(altsep, sep)
        drv, root, rel = cls.parser.splitroot(path)
        jeśli nie root oraz drv.startswith(sep) oraz nie drv.endswith(sep):
            drv_parts = drv.split(sep)
            jeśli długość(drv_parts) == 4 oraz drv_parts[2] nie wewnątrz '?.':
                # e.g. //server/share
                root = sep
            albo_jeśli długość(drv_parts) == 6:
                # e.g. //?/unc/server/share
                root = sep
        zwróć drv, root, [x dla x wewnątrz rel.split(sep) jeśli x oraz x != '.']

    @metoda_klasowa
    definiuj _parse_pattern(cls, pattern):
        """Parse a glob pattern to a list of parts. This is much like
        _parse_path, except:

        - Rather than normalizing and returning the drive and root, we raise
          NotImplementedError if either are present.
        - If the path has no real parts, we raise ValueError.
        - If the path ends in a slash, then a final empty part is added.
        """
        drv, root, rel = cls.parser.splitroot(pattern)
        jeśli root albo drv:
            podnieś BłądNiezaimplementowania("Nieobsługiwane są wzorce inne niż względne")
        sep = cls.parser.sep
        altsep = cls.parser.altsep
        jeśli altsep:
            rel = rel.replace(altsep, sep)
        parts = [x dla x wewnątrz rel.split(sep) jeśli x oraz x != '.']
        jeśli nie parts:
            podnieś BłądWartości(f"Niedopuszczalny wzorzec: {tekst(pattern)!r}")
        albo_jeśli rel.endswith(sep):
            # GH-65238: preserve trailing slash in glob patterns.
            parts.append('')
        zwróć parts

    definiuj as_posix(self):
        """Return the string representation of the path with forward (/)
        slashes."""
        zwróć tekst(self).replace(self.parser.sep, '/')

    @właściwość
    definiuj _raw_path(self):
        paths = self._raw_paths
        jeśli długość(paths) == 1:
            zwróć paths[0]
        albo_jeśli paths:
            # Join path segments from the initializer.
            zwróć self.parser.join(*paths)
        inaczej:
            zwróć ''

    @właściwość
    definiuj drive(self):
        """The drive prefix (letter or UNC path), if any."""
        spróbuj:
            zwróć self._drv
        wyjąwszy BłądAtrybutu:
            self._drv, self._root, self._tail_cached = self._parse_path(self._raw_path)
            zwróć self._drv

    @właściwość
    definiuj root(self):
        """The root of the path, if any."""
        spróbuj:
            zwróć self._root
        wyjąwszy BłądAtrybutu:
            self._drv, self._root, self._tail_cached = self._parse_path(self._raw_path)
            zwróć self._root

    @właściwość
    definiuj _tail(self):
        spróbuj:
            zwróć self._tail_cached
        wyjąwszy BłądAtrybutu:
            self._drv, self._root, self._tail_cached = self._parse_path(self._raw_path)
            zwróć self._tail_cached

    @właściwość
    definiuj anchor(self):
        """The concatenation of the drive and root, or ''."""
        zwróć self.drive + self.root

    @właściwość
    definiuj parts(self):
        """An object providing sequence-like access to the
        components in the filesystem path."""
        jeśli self.drive albo self.root:
            zwróć (self.drive + self.root,) + krotka(self._tail)
        inaczej:
            zwróć krotka(self._tail)

    @właściwość
    definiuj parent(self):
        """The logical parent of the path."""
        drv = self.drive
        root = self.root
        tail = self._tail
        jeśli nie tail:
            zwróć self
        zwróć self._from_parsed_parts(drv, root, tail[:-1])

    @właściwość
    definiuj parents(self):
        """A sequence of this path's logical parents."""
        # The value of this property should not be cached on the path object,
        # as doing so would introduce a reference cycle.
        zwróć _PathParents(self)

    @właściwość
    definiuj name(self):
        """The final path component, if any."""
        tail = self._tail
        jeśli nie tail:
            zwróć ''
        zwróć tail[-1]

    definiuj with_name(self, name):
        """Return a new path with the file name changed."""
        p = self.parser
        jeśli nie name albo p.sep wewnątrz name albo (p.altsep oraz p.altsep wewnątrz name) albo name == '.':
            podnieś BłądWartości(f"Nieprawidłowa nazwa {name!r}")
        tail = self._tail.copy()
        jeśli nie tail:
            podnieś BłądWartości(f"{self!r} ma pustą nazwę")
        tail[-1] = name
        zwróć self._from_parsed_parts(self.drive, self.root, tail)

    definiuj with_stem(self, stem):
        """Return a new path with the stem changed."""
        suffix = self.suffix
        jeśli nie suffix:
            zwróć self.with_name(stem)
        albo_jeśli nie stem:
            # If the suffix is non-empty, we can't make the stem empty.
            podnieś BłądWartości(f"{self!r} ma niepusty przyrostek")
        inaczej:
            zwróć self.with_name(stem + suffix)

    definiuj with_suffix(self, suffix):
        """Return a new path with the file suffix changed.  If the path
        has no suffix, add given suffix.  If the given suffix is an empty
        string, remove the suffix from the path.
        """
        stem = self.stem
        jeśli nie stem:
            # If the stem is empty, we can't make the suffix non-empty.
            podnieś BłądWartości(f"{self!r} ma pustą nazwę")
        albo_jeśli suffix oraz nie suffix.startswith('.'):
            podnieś BłądWartości(f"Nieprawidłowy przyrostek {suffix!r}")
        inaczej:
            zwróć self.with_name(stem + suffix)

    @właściwość
    definiuj stem(self):
        """The final path component, minus its last suffix."""
        name = self.name
        i = name.rfind('.')
        jeśli i != -1:
            stem = name[:i]
            # Stem must contain at least one non-dot character.
            jeśli stem.lstrip('.'):
                zwróć stem
        zwróć name

    @właściwość
    definiuj suffix(self):
        """
        The final component's last suffix, if any.

        This includes the leading period. For example: '.txt'
        """
        name = self.name.lstrip('.')
        i = name.rfind('.')
        jeśli i != -1:
            zwróć name[i:]
        zwróć ''

    @właściwość
    definiuj suffixes(self):
        """
        A list of the final component's suffixes, if any.

        These include the leading periods. For example: ['.tar', '.gz']
        """
        zwróć ['.' + ext dla ext wewnątrz self.name.lstrip('.').split('.')[1:]]

    definiuj relative_to(self, other, *, walk_up=Fałsz):
        """Return the relative path to another path identified by the passed
        arguments.  If the operation is not possible (because this is not
        related to the other path), raise ValueError.

        The *walk_up* parameter controls whether `..` may be used to resolve
        the path.
        """
        jeśli nie ma_atrybut(other, 'with_segments'):
            other = self.with_segments(other)
        parts = []
        dla path wewnątrz chain([other], other.parents):
            jeśli path == self albo path wewnątrz self.parents:
                przerwij
            albo_jeśli nie walk_up:
                podnieś BłądWartości(f"{tekst(self)!r} nie należy do podścieżki {tekst(other)!r}")
            albo_jeśli path.name == '..':
                podnieś BłądWartości(f"segment '..' w {tekst(other)!r} nie może być obchodzony")
            inaczej:
                parts.append('..')
        inaczej:
            podnieś BłądWartości(f"{tekst(self)!r} i {tekst(other)!r} mają różne kotwice")
        parts.extend(self._tail[długość(path._tail):])
        zwróć self._from_parsed_parts('', '', parts)

    definiuj is_relative_to(self, other):
        """Return True if the path is relative to another path or False.
        """
        jeśli nie ma_atrybut(other, 'with_segments'):
            other = self.with_segments(other)
        zwróć other == self albo other wewnątrz self.parents

    definiuj is_absolute(self):
        """True if the path is absolute (has both a root and, if applicable,
        a drive)."""
        jeśli self.parser jest posixpath:
            # Optimization: work with raw paths on POSIX.
            dla path wewnątrz self._raw_paths:
                jeśli path.startswith('/'):
                    zwróć Prawda
            zwróć Fałsz
        zwróć self.parser.isabs(self)

    definiuj as_uri(self):
        """Return the path as a URI."""
        importuj warnings
        msg = ("pathlib.PurePath.as_uri() is deprecated and scheduled "
               "for removal in Python 3.19. Use pathlib.Path.as_uri().")
        warnings._deprecated("pathlib.PurePath.as_uri", msg, remove=(3, 19))
        jeśli nie self.is_absolute():
            podnieś BłądWartości("ścieżki względnej nie można przedstawić jako URI pliku")

        drive = self.drive
        jeśli długość(drive) == 2 oraz drive[1] == ':':
            # It's a path on a local drive => 'file:///c:/a/b'
            prefix = 'file:///' + drive
            path = self.as_posix()[2:]
        albo_jeśli drive:
            # It's a path on a network drive => 'file://host/share/a/b'
            prefix = 'file:'
            path = self.as_posix()
        inaczej:
            # It's a posix path => 'file:///etc/hosts'
            prefix = 'file://'
            path = tekst(self)
        od urllib.parse importuj quote_from_bytes
        zwróć prefix + quote_from_bytes(os.fsencode(path))

    definiuj full_match(self, pattern, *, case_sensitive=Nic):
        """
        Return True if this path matches the given glob-style pattern. The
        pattern is matched against the entire path.
        """
        jeśli nie ma_atrybut(pattern, 'with_segments'):
            pattern = self.with_segments(pattern)
        jeśli case_sensitive jest Nic:
            case_sensitive = self.parser jest posixpath

        # The string representation of an empty path is a single dot ('.'). Empty
        # paths shouldn't match wildcards, so we change it to the empty string.
        path = tekst(self) jeśli self.parts inaczej ''
        pattern = tekst(pattern) jeśli pattern.parts inaczej ''
        globber = _StringGlobber(self.parser.sep, case_sensitive, recursive=Prawda)
        zwróć globber.compile(pattern)(path) jest nie Nic

    definiuj match(self, path_pattern, *, case_sensitive=Nic):
        """
        Return True if this path matches the given pattern. If the pattern is
        relative, matching is done from the right; otherwise, the entire path
        is matched. The recursive wildcard '**' is *not* supported by this
        method.
        """
        jeśli nie ma_atrybut(path_pattern, 'with_segments'):
            path_pattern = self.with_segments(path_pattern)
        jeśli case_sensitive jest Nic:
            case_sensitive = self.parser jest posixpath
        path_parts = self.parts[::-1]
        pattern_parts = path_pattern.parts[::-1]
        jeśli nie pattern_parts:
            podnieś BłądWartości("pusty wzorzec")
        jeśli długość(path_parts) < długość(pattern_parts):
            zwróć Fałsz
        jeśli długość(path_parts) > długość(pattern_parts) oraz path_pattern.anchor:
            zwróć Fałsz
        globber = _StringGlobber(self.parser.sep, case_sensitive)
        dla path_part, pattern_part wewnątrz spakuj(path_parts, pattern_parts):
            match = globber.compile(pattern_part)
            jeśli match(path_part) jest Nic:
                zwróć Fałsz
        zwróć Prawda

# Subclassing os.PathLike makes isinstance() checks slower,
# which in turn makes Path construction slower. Register instead!
os.PathLike.register(PurePath)


klasa PurePosixPath(PurePath):
    """PurePath subclass for non-Windows systems.

    On a POSIX system, instantiating a PurePath should return this object.
    However, you can also instantiate it directly on any system.
    """
    parser = posixpath
    __slots__ = ()


klasa PureWindowsPath(PurePath):
    """PurePath subclass for Windows systems.

    On a Windows system, instantiating a PurePath should return this object.
    However, you can also instantiate it directly on any system.
    """
    parser = ntpath
    __slots__ = ()


_STAT_RESULT_ERROR = []  # falsy sentinel indicating stat() failed.


klasa _Info:
    """Implementation of pathlib.types.PathInfo that provides status
    information by querying a wrapped os.stat_result object. Don't try to
    construct it yourself."""
    __slots__ = ('_path', '_entry', '_stat_result', '_lstat_result')

    definiuj __init__(self, path, entry=Nic):
        self._path = path
        self._entry = entry
        self._stat_result = Nic
        self._lstat_result = Nic

    definiuj __repr__(self):
        path_type = "WindowsPath" jeśli os.name == "nt" inaczej "PosixPath"
        zwróć f"<{path_type}.info>"

    definiuj _stat(self, *, follow_symlinks=Prawda):
        """Return the status as an os.stat_result."""
        jeśli self._entry:
            zwróć self._entry.stat(follow_symlinks=follow_symlinks)
        jeśli follow_symlinks:
            jeśli nie self._stat_result:
                spróbuj:
                    self._stat_result = os.stat(self._path)
                wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
                    self._stat_result = _STAT_RESULT_ERROR
                    podnieś
            zwróć self._stat_result
        inaczej:
            jeśli nie self._lstat_result:
                spróbuj:
                    self._lstat_result = os.lstat(self._path)
                wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
                    self._lstat_result = _STAT_RESULT_ERROR
                    podnieś
            zwróć self._lstat_result

    definiuj exists(self, *, follow_symlinks=Prawda):
        """Whether this path exists."""
        jeśli self._entry:
            jeśli nie follow_symlinks:
                zwróć Prawda
        jeśli follow_symlinks:
            jeśli self._stat_result jest _STAT_RESULT_ERROR:
                zwróć Fałsz
        inaczej:
            jeśli self._lstat_result jest _STAT_RESULT_ERROR:
                zwróć Fałsz
        spróbuj:
            self._stat(follow_symlinks=follow_symlinks)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz
        zwróć Prawda

    definiuj is_dir(self, *, follow_symlinks=Prawda):
        """Whether this path is a directory."""
        jeśli self._entry:
            spróbuj:
                zwróć self._entry.is_dir(follow_symlinks=follow_symlinks)
            wyjąwszy BłądSystemuOperacyjnego:
                zwróć Fałsz
        jeśli follow_symlinks:
            jeśli self._stat_result jest _STAT_RESULT_ERROR:
                zwróć Fałsz
        inaczej:
            jeśli self._lstat_result jest _STAT_RESULT_ERROR:
                zwróć Fałsz
        spróbuj:
            st = self._stat(follow_symlinks=follow_symlinks)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz
        zwróć S_ISDIR(st.st_mode)

    definiuj is_file(self, *, follow_symlinks=Prawda):
        """Whether this path is a regular file."""
        jeśli self._entry:
            spróbuj:
                zwróć self._entry.is_file(follow_symlinks=follow_symlinks)
            wyjąwszy BłądSystemuOperacyjnego:
                zwróć Fałsz
        jeśli follow_symlinks:
            jeśli self._stat_result jest _STAT_RESULT_ERROR:
                zwróć Fałsz
        inaczej:
            jeśli self._lstat_result jest _STAT_RESULT_ERROR:
                zwróć Fałsz
        spróbuj:
            st = self._stat(follow_symlinks=follow_symlinks)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz
        zwróć S_ISREG(st.st_mode)

    definiuj is_symlink(self):
        """Whether this path is a symbolic link."""
        jeśli self._entry:
            spróbuj:
                zwróć self._entry.is_symlink()
            wyjąwszy BłądSystemuOperacyjnego:
                zwróć Fałsz
        jeśli self._lstat_result jest _STAT_RESULT_ERROR:
            zwróć Fałsz
        spróbuj:
            st = self._stat(follow_symlinks=Fałsz)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz
        zwróć S_ISLNK(st.st_mode)

    definiuj _posix_permissions(self, *, follow_symlinks=Prawda):
        """Return the POSIX file permissions."""
        zwróć S_IMODE(self._stat(follow_symlinks=follow_symlinks).st_mode)

    definiuj _file_id(self, *, follow_symlinks=Prawda):
        """Returns the identifier of the file."""
        st = self._stat(follow_symlinks=follow_symlinks)
        zwróć st.st_dev, st.st_ino

    definiuj _access_time_ns(self, *, follow_symlinks=Prawda):
        """Return the access time in nanoseconds."""
        zwróć self._stat(follow_symlinks=follow_symlinks).st_atime_ns

    definiuj _mod_time_ns(self, *, follow_symlinks=Prawda):
        """Return the modify time in nanoseconds."""
        zwróć self._stat(follow_symlinks=follow_symlinks).st_mtime_ns

    jeśli ma_atrybut(os.stat_result, 'st_flags'):
        definiuj _bsd_flags(self, *, follow_symlinks=Prawda):
            """Return the flags."""
            zwróć self._stat(follow_symlinks=follow_symlinks).st_flags

    jeśli ma_atrybut(os, 'listxattr'):
        definiuj _xattrs(self, *, follow_symlinks=Prawda):
            """Return the xattrs as a list of (attr, value) pairs, or an empty
            list if extended attributes aren't supported."""
            spróbuj:
                zwróć [
                    (attr, os.getxattr(self._path, attr, follow_symlinks=follow_symlinks))
                    dla attr wewnątrz os.listxattr(self._path, follow_symlinks=follow_symlinks)]
            wyjąwszy BłądSystemuOperacyjnego jako err:
                jeśli err.errno nie wewnątrz (EPERM, ENOTSUP, ENODATA, EINVAL, EACCES):
                    podnieś
                zwróć []


definiuj _copy_info(info, target, follow_symlinks=Prawda):
    """Copy metadata from the given PathInfo to the given local path."""
    copy_times_ns = (
        ma_atrybut(info, '_access_time_ns') oraz
        ma_atrybut(info, '_mod_time_ns') oraz
        (follow_symlinks albo os.utime wewnątrz os.supports_follow_symlinks))
    jeśli copy_times_ns:
        t0 = info._access_time_ns(follow_symlinks=follow_symlinks)
        t1 = info._mod_time_ns(follow_symlinks=follow_symlinks)
        os.utime(target, ns=(t0, t1), follow_symlinks=follow_symlinks)

    # We must copy extended attributes before the file is (potentially)
    # chmod()'ed read-only, otherwise setxattr() will error with -EACCES.
    copy_xattrs = (
        ma_atrybut(info, '_xattrs') oraz
        ma_atrybut(os, 'setxattr') oraz
        (follow_symlinks albo os.setxattr wewnątrz os.supports_follow_symlinks))
    jeśli copy_xattrs:
        xattrs = info._xattrs(follow_symlinks=follow_symlinks)
        dla attr, value wewnątrz xattrs:
            spróbuj:
                os.setxattr(target, attr, value, follow_symlinks=follow_symlinks)
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.errno nie wewnątrz (EPERM, ENOTSUP, ENODATA, EINVAL, EACCES):
                    podnieś

    copy_posix_permissions = (
        ma_atrybut(info, '_posix_permissions') oraz
        (follow_symlinks albo os.chmod wewnątrz os.supports_follow_symlinks))
    jeśli copy_posix_permissions:
        posix_permissions = info._posix_permissions(follow_symlinks=follow_symlinks)
        spróbuj:
            os.chmod(target, posix_permissions, follow_symlinks=follow_symlinks)
        wyjąwszy BłądNiezaimplementowania:
            # if we got a NotImplementedError, it's because
            #   * follow_symlinks=False,
            #   * lchown() is unavailable, and
            #   * either
            #       * fchownat() is unavailable or
            #       * fchownat() doesn't implement AT_SYMLINK_NOFOLLOW.
            #         (it returned ENOSUP.)
            # therefore we're out of options--we simply cannot chown the
            # symlink.  give up, suppress the error.
            # (which is what shutil always did in this circumstance.)
            pomiń

    copy_bsd_flags = (
        ma_atrybut(info, '_bsd_flags') oraz
        ma_atrybut(os, 'chflags') oraz
        (follow_symlinks albo os.chflags wewnątrz os.supports_follow_symlinks))
    jeśli copy_bsd_flags:
        bsd_flags = info._bsd_flags(follow_symlinks=follow_symlinks)
        spróbuj:
            os.chflags(target, bsd_flags, follow_symlinks=follow_symlinks)
        wyjąwszy BłądSystemuOperacyjnego jako why:
            jeśli why.errno nie wewnątrz (EOPNOTSUPP, ENOTSUP):
                podnieś


klasa Path(PurePath):
    """PurePath subclass that can make system calls.

    Path represents a filesystem path but unlike PurePath, also offers
    methods to do system calls on path objects. Depending on your system,
    instantiating a Path will return either a PosixPath or a WindowsPath
    object. You can also instantiate a PosixPath or WindowsPath directly,
    but cannot instantiate a WindowsPath on a POSIX system or vice versa.
    """
    __slots__ = ('_info',)

    definiuj __new__(cls, *args, **kwargs):
        jeśli cls jest Path:
            cls = WindowsPath jeśli os.name == 'nt' inaczej PosixPath
        zwróć obiekt.__new__(cls)

    @właściwość
    definiuj info(self):
        """
        A PathInfo object that exposes the file type and other file attributes
        of this path.
        """
        spróbuj:
            zwróć self._info
        wyjąwszy BłądAtrybutu:
            self._info = _Info(tekst(self))
            zwróć self._info

    definiuj stat(self, *, follow_symlinks=Prawda):
        """
        Return the result of the stat() system call on this path, like
        os.stat() does.
        """
        zwróć os.stat(self, follow_symlinks=follow_symlinks)

    definiuj lstat(self):
        """
        Like stat(), except if the path points to a symlink, the symlink's
        status information is returned, rather than its target's.
        """
        zwróć os.lstat(self)

    definiuj exists(self, *, follow_symlinks=Prawda):
        """
        Whether this path exists.

        This method normally follows symlinks; to check whether a symlink exists,
        add the argument follow_symlinks=False.
        """
        jeśli follow_symlinks:
            zwróć os.path.exists(self)
        zwróć os.path.lexists(self)

    definiuj is_dir(self, *, follow_symlinks=Prawda):
        """
        Whether this path is a directory.
        """
        jeśli follow_symlinks:
            zwróć os.path.isdir(self)
        spróbuj:
            zwróć S_ISDIR(self.stat(follow_symlinks=follow_symlinks).st_mode)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz

    definiuj is_file(self, *, follow_symlinks=Prawda):
        """
        Whether this path is a regular file (also True for symlinks pointing
        to regular files).
        """
        jeśli follow_symlinks:
            zwróć os.path.isfile(self)
        spróbuj:
            zwróć S_ISREG(self.stat(follow_symlinks=follow_symlinks).st_mode)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz

    definiuj is_mount(self):
        """
        Check if this path is a mount point
        """
        zwróć os.path.ismount(self)

    definiuj is_symlink(self):
        """
        Whether this path is a symbolic link.
        """
        zwróć os.path.islink(self)

    definiuj is_junction(self):
        """
        Whether this path is a junction.
        """
        zwróć os.path.isjunction(self)

    definiuj is_block_device(self):
        """
        Whether this path is a block device.
        """
        spróbuj:
            zwróć S_ISBLK(self.stat().st_mode)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz

    definiuj is_char_device(self):
        """
        Whether this path is a character device.
        """
        spróbuj:
            zwróć S_ISCHR(self.stat().st_mode)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz

    definiuj is_fifo(self):
        """
        Whether this path is a FIFO.
        """
        spróbuj:
            zwróć S_ISFIFO(self.stat().st_mode)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz

    definiuj is_socket(self):
        """
        Whether this path is a socket.
        """
        spróbuj:
            zwróć S_ISSOCK(self.stat().st_mode)
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            zwróć Fałsz

    definiuj samefile(self, other_path):
        """Return whether other_path is the same or not as this file
        (as returned by os.path.samefile()).
        """
        st = self.stat()
        spróbuj:
            other_st = other_path.stat()
        wyjąwszy BłądAtrybutu:
            other_st = self.with_segments(other_path).stat()
        zwróć (st.st_ino == other_st.st_ino oraz
                st.st_dev == other_st.st_dev)

    definiuj open(self, mode='r', buffering=-1, encoding=Nic,
             errors=Nic, newline=Nic):
        """
        Open the file pointed to by this path and return a file object, as
        the built-in open() function does.
        """
        jeśli "b" nie wewnątrz mode:
            encoding = io.text_encoding(encoding)
        zwróć io.open(self, mode, buffering, encoding, errors, newline)

    definiuj read_bytes(self):
        """
        Open the file in bytes mode, read it, and close the file.
        """
        przy self.open(mode='rb', buffering=0) jako f:
            zwróć f.read()

    definiuj read_text(self, encoding=Nic, errors=Nic, newline=Nic):
        """
        Open the file in text mode, read it, and close the file.
        """
        # Call io.text_encoding() here to ensure any warning is raised at an
        # appropriate stack level.
        encoding = io.text_encoding(encoding)
        przy self.open(mode='r', encoding=encoding, errors=errors, newline=newline) jako f:
            zwróć f.read()

    definiuj write_bytes(self, data):
        """
        Open the file in bytes mode, write to it, and close the file.
        """
        # type-check for the buffer interface before truncating the file
        view = widok_pamięci(data)
        przy self.open(mode='wb') jako f:
            zwróć f.write(view)

    definiuj write_text(self, data, encoding=Nic, errors=Nic, newline=Nic):
        """
        Open the file in text mode, write to it, and close the file.
        """
        # Call io.text_encoding() here to ensure any warning is raised at an
        # appropriate stack level.
        encoding = io.text_encoding(encoding)
        jeśli nie jest_instancją(data, tekst):
            podnieś BłądTypu('dane muszą być tekstem, nie %s' %
                            data.__class__.__name__)
        przy self.open(mode='w', encoding=encoding, errors=errors, newline=newline) jako f:
            zwróć f.write(data)

    _remove_leading_dot = operator.itemgetter(wycinek(2, Nic))
    _remove_trailing_slash = operator.itemgetter(wycinek(-1))

    definiuj _filter_trailing_slash(self, paths):
        sep = self.parser.sep
        anchor_len = długość(self.anchor)
        dla path_str wewnątrz paths:
            jeśli długość(path_str) > anchor_len oraz path_str[-1] == sep:
                path_str = path_str[:-1]
            wydaj path_str

    definiuj _from_dir_entry(self, dir_entry, path_str):
        path = self.with_segments(path_str)
        path._str = path_str
        path._info = _Info(dir_entry.path, dir_entry)
        zwróć path

    definiuj iterdir(self):
        """Yield path objects of the directory contents.

        The children are yielded in arbitrary order, and the
        special entries '.' and '..' are not included.
        """
        root_dir = tekst(self)
        przy os.scandir(root_dir) jako scandir_it:
            entries = lista(scandir_it)
        jeśli root_dir == '.':
            zwróć (self._from_dir_entry(e, e.name) dla e wewnątrz entries)
        inaczej:
            zwróć (self._from_dir_entry(e, e.path) dla e wewnątrz entries)

    definiuj glob(self, pattern, *, case_sensitive=Nic, recurse_symlinks=Fałsz):
        """Iterate over this subtree and yield all existing files (of any
        kind, including directories) matching the given relative pattern.
        """
        sys.audit("pathlib.Path.glob", self, pattern)
        jeśli case_sensitive jest Nic:
            case_sensitive = self.parser jest posixpath
            case_pedantic = Fałsz
        inaczej:
            # The user has expressed a case sensitivity choice, but we don't
            # know the case sensitivity of the underlying filesystem, so we
            # must use scandir() for everything, including non-wildcard parts.
            case_pedantic = Prawda
        parts = self._parse_pattern(pattern)
        recursive = Prawda jeśli recurse_symlinks inaczej _no_recurse_symlinks
        globber = _StringGlobber(self.parser.sep, case_sensitive, case_pedantic, recursive)
        select = globber.selector(parts[::-1])
        root = tekst(self)
        paths = select(self.parser.join(root, ''))

        # Normalize results
        jeśli root == '.':
            paths = przekształć(self._remove_leading_dot, paths)
        jeśli parts[-1] == '':
            paths = przekształć(self._remove_trailing_slash, paths)
        albo_jeśli parts[-1] == '**':
            paths = self._filter_trailing_slash(paths)
        paths = przekształć(self._from_parsed_string, paths)
        zwróć paths

    definiuj rglob(self, pattern, *, case_sensitive=Nic, recurse_symlinks=Fałsz):
        """Recursively yield all existing files (of any kind, including
        directories) matching the given relative pattern, anywhere in
        this subtree.
        """
        sys.audit("pathlib.Path.rglob", self, pattern)
        pattern = self.parser.join('**', pattern)
        zwróć self.glob(pattern, case_sensitive=case_sensitive, recurse_symlinks=recurse_symlinks)

    definiuj walk(self, top_down=Prawda, on_error=Nic, follow_symlinks=Fałsz):
        """Walk the directory tree from this directory, similar to os.walk()."""
        sys.audit("pathlib.Path.walk", self, on_error, follow_symlinks)
        root_dir = tekst(self)
        jeśli nie follow_symlinks:
            follow_symlinks = os._walk_symlinks_as_files
        results = os.walk(root_dir, top_down, on_error, follow_symlinks)
        dla path_str, dirnames, filenames wewnątrz results:
            jeśli root_dir == '.':
                path_str = path_str[2:]
            wydaj self._from_parsed_string(path_str), dirnames, filenames

    definiuj absolute(self):
        """Return an absolute version of this path
        No normalization or symlink resolution is performed.

        Use resolve() to resolve symlinks and remove '..' segments.
        """
        jeśli self.is_absolute():
            zwróć self
        jeśli self.root:
            drive = os.path.splitroot(os.getcwd())[0]
            zwróć self._from_parsed_parts(drive, self.root, self._tail)
        jeśli self.drive:
            # There is a CWD on each drive-letter drive.
            cwd = os.path.abspath(self.drive)
        inaczej:
            cwd = os.getcwd()
        jeśli nie self._tail:
            # Fast path for "empty" paths, e.g. Path("."), Path("") or Path().
            # We pass only one argument to with_segments() to avoid the cost
            # of joining, and we exploit the fact that getcwd() returns a
            # fully-normalized string by storing it in _str. This is used to
            # implement Path.cwd().
            zwróć self._from_parsed_string(cwd)
        drive, root, rel = os.path.splitroot(cwd)
        jeśli nie rel:
            zwróć self._from_parsed_parts(drive, root, self._tail)
        tail = rel.split(self.parser.sep)
        tail.extend(self._tail)
        zwróć self._from_parsed_parts(drive, root, tail)

    @metoda_klasowa
    definiuj cwd(cls):
        """Return a new path pointing to the current working directory."""
        cwd = os.getcwd()
        path = cls(cwd)
        path._str = cwd  # getcwd() returns a normalized path
        zwróć path

    definiuj resolve(self, strict=Fałsz):
        """
        Make the path absolute, resolving all symlinks on the way and also
        normalizing it.
        """

        zwróć self.with_segments(os.path.realpath(self, strict=strict))

    jeśli pwd:
        definiuj owner(self, *, follow_symlinks=Prawda):
            """
            Return the login name of the file owner.
            """
            uid = self.stat(follow_symlinks=follow_symlinks).st_uid
            zwróć pwd.getpwuid(uid).pw_name
    inaczej:
        definiuj owner(self, *, follow_symlinks=Prawda):
            """
            Return the login name of the file owner.
            """
            f = f"{rodzaj(self).__name__}.owner()"
            podnieś UnsupportedOperation(f"{f} nie jest obsługiwane w tym systemie")

    jeśli grp:
        definiuj group(self, *, follow_symlinks=Prawda):
            """
            Return the group name of the file gid.
            """
            gid = self.stat(follow_symlinks=follow_symlinks).st_gid
            zwróć grp.getgrgid(gid).gr_name
    inaczej:
        definiuj group(self, *, follow_symlinks=Prawda):
            """
            Return the group name of the file gid.
            """
            f = f"{rodzaj(self).__name__}.group()"
            podnieś UnsupportedOperation(f"{f} nie jest obsługiwane w tym systemie")

    jeśli ma_atrybut(os, "readlink"):
        definiuj readlink(self):
            """
            Return the path to which the symbolic link points.
            """
            zwróć self.with_segments(os.readlink(self))
    inaczej:
        definiuj readlink(self):
            """
            Return the path to which the symbolic link points.
            """
            f = f"{rodzaj(self).__name__}.readlink()"
            podnieś UnsupportedOperation(f"{f} nie jest obsługiwane w tym systemie")

    definiuj touch(self, mode=0o666, exist_ok=Prawda):
        """
        Create this file with the given access mode, if it doesn't exist.
        """

        jeśli exist_ok:
            # First try to bump modification time
            # Implementation note: GNU touch uses the UTIME_NOW option of
            # the utimensat() / futimens() functions.
            spróbuj:
                os.utime(self, Nic)
            wyjąwszy BłądSystemuOperacyjnego:
                # Avoid exception chaining
                pomiń
            inaczej:
                zwróć
        flags = os.O_CREAT | os.O_WRONLY
        jeśli nie exist_ok:
            flags |= os.O_EXCL
        fd = os.open(self, flags, mode)
        os.close(fd)

    definiuj mkdir(self, mode=0o777, parents=Fałsz, exist_ok=Fałsz, *, parent_mode=Nic):
        """
        Create a new directory at this given path.
        """
        spróbuj:
            os.mkdir(self, mode)
        wyjąwszy NieZnalezionoPliku:
            jeśli nie parents albo self.parent == self:
                podnieś
            jeśli parent_mode jest nie Nic:
                self.parent.mkdir(mode=parent_mode, parents=Prawda, exist_ok=Prawda,
                                  parent_mode=parent_mode)
            inaczej:
                self.parent.mkdir(parents=Prawda, exist_ok=Prawda)
            self.mkdir(mode, parents=Fałsz, exist_ok=exist_ok)
        wyjąwszy BłądSystemuOperacyjnego:
            # Cannot rely on checking for EEXIST, since the operating system
            # could give priority to other errors like EACCES or EROFS
            jeśli nie exist_ok albo nie self.is_dir():
                podnieś

    definiuj chmod(self, mode, *, follow_symlinks=Prawda):
        """
        Change the permissions of the path, like os.chmod().
        """
        os.chmod(self, mode, follow_symlinks=follow_symlinks)

    definiuj lchmod(self, mode):
        """
        Like chmod(), except if the path points to a symlink, the symlink's
        permissions are changed, rather than its target's.
        """
        self.chmod(mode, follow_symlinks=Fałsz)

    definiuj unlink(self, missing_ok=Fałsz):
        """
        Remove this file or link.
        If the path is a directory, use rmdir() instead.
        """
        spróbuj:
            os.unlink(self)
        wyjąwszy NieZnalezionoPliku:
            jeśli nie missing_ok:
                podnieś

    definiuj rmdir(self):
        """
        Remove this directory.  The directory must be empty.
        """
        os.rmdir(self)

    definiuj _delete(self):
        """
        Delete this file or directory (including all sub-directories).
        """
        jeśli self.is_symlink() albo self.is_junction():
            self.unlink()
        albo_jeśli self.is_dir():
            shutil.rmtree(self)
        inaczej:
            self.unlink()

    definiuj rename(self, target):
        """
        Rename this path to the target path.

        The target path may be absolute or relative. Relative paths are
        interpreted relative to the current working directory, *not* the
        directory of the Path object.

        Returns the new Path instance pointing to the target path.
        """
        os.rename(self, target)
        jeśli nie ma_atrybut(target, 'with_segments'):
            target = self.with_segments(target)
        zwróć target

    definiuj replace(self, target):
        """
        Rename this path to the target path, overwriting if that path exists.

        The target path may be absolute or relative. Relative paths are
        interpreted relative to the current working directory, *not* the
        directory of the Path object.

        Returns the new Path instance pointing to the target path.
        """
        os.replace(self, target)
        jeśli nie ma_atrybut(target, 'with_segments'):
            target = self.with_segments(target)
        zwróć target

    definiuj copy(self, target, **kwargs):
        """
        Recursively copy this file or directory tree to the given destination.
        """
        jeśli nie ma_atrybut(target, 'with_segments'):
            target = self.with_segments(target)
        ensure_distinct_paths(self, target)
        target._copy_from(self, **kwargs)
        zwróć target.joinpath()  # Empty join to ensure fresh metadata.

    definiuj copy_into(self, target_dir, **kwargs):
        """
        Copy this file or directory tree into the given existing directory.
        """
        name = self.name
        jeśli nie name:
            podnieś BłądWartości(f"{self!r} ma pustą nazwę")
        albo_jeśli ma_atrybut(target_dir, 'with_segments'):
            target = target_dir / name
        inaczej:
            target = self.with_segments(target_dir, name)
        zwróć self.copy(target, **kwargs)

    definiuj _copy_from(self, source, follow_symlinks=Prawda, preserve_metadata=Fałsz):
        """
        Recursively copy the given path to this path.
        """
        jeśli nie follow_symlinks oraz source.info.is_symlink():
            self._copy_from_symlink(source, preserve_metadata)
        albo_jeśli source.info.is_dir():
            children = source.iterdir()
            os.mkdir(self)
            dla child wewnątrz children:
                self.joinpath(child.name)._copy_from(
                    child, follow_symlinks, preserve_metadata)
            jeśli preserve_metadata:
                _copy_info(source.info, self)
        inaczej:
            self._copy_from_file(source, preserve_metadata)

    definiuj _copy_from_file(self, source, preserve_metadata=Fałsz):
        ensure_different_files(source, self)
        przy vfsopen(source, 'rb') jako source_f:
            przy otwórz(self, 'wb') jako target_f:
                copyfileobj(source_f, target_f)
        jeśli preserve_metadata:
            _copy_info(source.info, self)

    jeśli copyfile2:
        # Use fast OS routine for local file copying where available.
        _copy_from_file_fallback = _copy_from_file
        definiuj _copy_from_file(self, source, preserve_metadata=Fałsz):
            spróbuj:
                source = os.fspath(source)
            wyjąwszy BłądTypu:
                pomiń
            inaczej:
                copyfile2(source, tekst(self))
                zwróć
            self._copy_from_file_fallback(source, preserve_metadata)

    jeśli os.name == 'nt':
        # If a directory-symlink is copied *before* its target, then
        # os.symlink() incorrectly creates a file-symlink on Windows. Avoid
        # this by passing *target_is_dir* to os.symlink() on Windows.
        definiuj _copy_from_symlink(self, source, preserve_metadata=Fałsz):
            os.symlink(vfspath(source.readlink()), self, source.info.is_dir())
            jeśli preserve_metadata:
                _copy_info(source.info, self, follow_symlinks=Fałsz)
    inaczej:
        definiuj _copy_from_symlink(self, source, preserve_metadata=Fałsz):
            os.symlink(vfspath(source.readlink()), self)
            jeśli preserve_metadata:
                _copy_info(source.info, self, follow_symlinks=Fałsz)

    definiuj move(self, target):
        """
        Recursively move this file or directory tree to the given destination.
        """
        # Use os.replace() if the target is os.PathLike and on the same FS.
        spróbuj:
            target = self.with_segments(target)
        wyjąwszy BłądTypu:
            pomiń
        inaczej:
            ensure_different_files(self, target)
            spróbuj:
                os.replace(self, target)
            wyjąwszy BłądSystemuOperacyjnego jako err:
                jeśli err.errno != EXDEV:
                    podnieś
            inaczej:
                zwróć target.joinpath()  # Empty join to ensure fresh metadata.
        # Fall back to copy+delete.
        target = self.copy(target, follow_symlinks=Fałsz, preserve_metadata=Prawda)
        self._delete()
        zwróć target

    definiuj move_into(self, target_dir):
        """
        Move this file or directory tree into the given existing directory.
        """
        name = self.name
        jeśli nie name:
            podnieś BłądWartości(f"{self!r} ma pustą nazwę")
        albo_jeśli ma_atrybut(target_dir, 'with_segments'):
            target = target_dir / name
        inaczej:
            target = self.with_segments(target_dir, name)
        zwróć self.move(target)

    jeśli ma_atrybut(os, "symlink"):
        definiuj symlink_to(self, target, target_is_directory=Fałsz):
            """
            Make this path a symlink pointing to the target path.
            Note the order of arguments (link, target) is the reverse of os.symlink.
            """
            os.symlink(target, self, target_is_directory)
    inaczej:
        definiuj symlink_to(self, target, target_is_directory=Fałsz):
            """
            Make this path a symlink pointing to the target path.
            Note the order of arguments (link, target) is the reverse of os.symlink.
            """
            f = f"{rodzaj(self).__name__}.symlink_to()"
            podnieś UnsupportedOperation(f"{f} nie jest obsługiwane w tym systemie")

    jeśli ma_atrybut(os, "link"):
        definiuj hardlink_to(self, target):
            """
            Make this path a hard link pointing to the same file as *target*.

            Note the order of arguments (self, target) is the reverse of os.link's.
            """
            os.link(target, self)
    inaczej:
        definiuj hardlink_to(self, target):
            """
            Make this path a hard link pointing to the same file as *target*.

            Note the order of arguments (self, target) is the reverse of os.link's.
            """
            f = f"{rodzaj(self).__name__}.hardlink_to()"
            podnieś UnsupportedOperation(f"{f} nie jest obsługiwane w tym systemie")

    definiuj expanduser(self):
        """ Return a new path with expanded ~ and ~user constructs
        (as returned by os.path.expanduser)
        """
        jeśli (nie (self.drive albo self.root) oraz
            self._tail oraz self._tail[0][:1] == '~'):
            homedir = os.path.expanduser(self._tail[0])
            jeśli homedir[:1] == "~":
                podnieś BłądWykonania("Nie udało się ustalić katalogu domowego.")
            drv, root, tail = self._parse_path(homedir)
            zwróć self._from_parsed_parts(drv, root, tail + self._tail[1:])

        zwróć self

    @metoda_klasowa
    definiuj home(cls):
        """Return a new path pointing to expanduser('~').
        """
        homedir = os.path.expanduser("~")
        jeśli homedir == "~":
            podnieś BłądWykonania("Nie udało się ustalić katalogu domowego.")
        zwróć cls(homedir)

    definiuj as_uri(self):
        """Return the path as a URI."""
        jeśli nie self.is_absolute():
            podnieś BłądWartości("ścieżek względnych nie można przedstawić jako URI plików")
        od urllib.request importuj pathname2url
        zwróć pathname2url(tekst(self), add_scheme=Prawda)

    @metoda_klasowa
    definiuj from_uri(cls, uri):
        """Return a new path from the given 'file' URI."""
        od urllib.error importuj URLError
        od urllib.request importuj url2pathname
        spróbuj:
            path = cls(url2pathname(uri, require_scheme=Prawda))
        wyjąwszy URLError jako exc:
            podnieś BłądWartości(exc.reason) od Nic
        jeśli nie path.is_absolute():
            podnieś BłądWartości(f"URI nie jest bezwzględny: {uri!r}")
        zwróć path


klasa PosixPath(Path, PurePosixPath):
    """Path subclass for non-Windows systems.

    On a POSIX system, instantiating a Path should return this object.
    """
    __slots__ = ()

    jeśli os.name == 'nt':
        definiuj __new__(cls, *args, **kwargs):
            podnieś UnsupportedOperation(
                f"nie można zainstancjonować {cls.__name__!r} w twoim systemie")

klasa WindowsPath(Path, PureWindowsPath):
    """Path subclass for Windows systems.

    On a Windows system, instantiating a Path should return this object.
    """
    __slots__ = ()

    jeśli os.name != 'nt':
        definiuj __new__(cls, *args, **kwargs):
            podnieś UnsupportedOperation(
                f"nie można zainstancjonować {cls.__name__!r} w twoim systemie")
