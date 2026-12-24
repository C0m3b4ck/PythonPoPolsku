"""
Protocols for supporting classes in pathlib.
"""

# This module also provides abstract base classes for rich path objects.
# These ABCs are a *private* part of the Python standard library, but they're
# made available as a PyPI package called "pathlib-abc". It's possible they'll
# become an official part of the standard library in future.
#
# Three ABCs are provided -- _JoinablePath, _ReadablePath and _WritablePath


od abc importuj ABC, abstractmethod
od glob importuj _GlobberBase
od io importuj text_encoding
od pathlib._os importuj (vfsopen, vfspath, ensure_distinct_paths,
                         ensure_different_files, copyfileobj)
od pathlib importuj PurePath, Path
od typing importuj Optional, Protocol, runtime_checkable


definiuj _explode_path(path, split):
    """
    Split the path into a 2-tuple (anchor, parts), where *anchor* is the
    uppermost parent of the path (equivalent to path.parents[-1]), and
    *parts* is a reversed list of parts following the anchor.
    """
    parent, name = split(path)
    names = []
    dopóki path != parent:
        names.append(name)
        path = parent
        parent, name = split(path)
    zwróć path, names


@runtime_checkable
klasa _PathParser(Protocol):
    """Protocol for path parsers, which do low-level path manipulation.

    Path parsers provide a subset of the os.path API, specifically those
    functions needed to provide JoinablePath functionality. Each JoinablePath
    subclass references its path parser via a 'parser' class attribute.
    """

    sep: tekst
    altsep: Optional[tekst]
    definiuj split(self, path: tekst) -> krotka[tekst, tekst]: ...
    definiuj splitext(self, path: tekst) -> krotka[tekst, tekst]: ...
    definiuj normcase(self, path: tekst) -> tekst: ...


@runtime_checkable
klasa PathInfo(Protocol):
    """Protocol for path info objects, which support querying the file type.
    Methods may return cached results.
    """
    definiuj exists(self, *, follow_symlinks: logiczna = Prawda) -> logiczna: ...
    definiuj is_dir(self, *, follow_symlinks: logiczna = Prawda) -> logiczna: ...
    definiuj is_file(self, *, follow_symlinks: logiczna = Prawda) -> logiczna: ...
    definiuj is_symlink(self) -> logiczna: ...


klasa _PathGlobber(_GlobberBase):
    """Provides shell-style pattern matching and globbing for ReadablePath.
    """

    @metoda_statyczna
    definiuj lexists(path):
        zwróć path.info.exists(follow_symlinks=Fałsz)

    @metoda_statyczna
    definiuj scandir(path):
        zwróć ((child.info, child.name, child) dla child wewnątrz path.iterdir())

    @metoda_statyczna
    definiuj concat_path(path, text):
        zwróć path.with_segments(vfspath(path) + text)

    stringify_path = metoda_statyczna(vfspath)


klasa _JoinablePath(ABC):
    """Abstract base class for pure path objects.

    This class *does not* provide several magic methods that are defined in
    its implementation PurePath. They are: __init__, __fspath__, __bytes__,
    __reduce__, __hash__, __eq__, __lt__, __le__, __gt__, __ge__.
    """
    __slots__ = ()

    @właściwość
    @abstractmethod
    definiuj parser(self):
        """Implementation of pathlib._types.Parser used for low-level path
        parsing and manipulation.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj with_segments(self, *pathsegments):
        """Construct a new path object from any number of path-like objects.
        Subclasses may override this method to customize how new path objects
        are created from methods like `iterdir()`.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __vfspath__(self):
        """Return the string representation of the path."""
        podnieś BłądNiezaimplementowania

    @właściwość
    definiuj anchor(self):
        """The concatenation of the drive and root, or ''."""
        zwróć _explode_path(vfspath(self), self.parser.split)[0]

    @właściwość
    definiuj name(self):
        """The final path component, if any."""
        zwróć self.parser.split(vfspath(self))[1]

    @właściwość
    definiuj suffix(self):
        """
        The final component's last suffix, if any.

        This includes the leading period. For example: '.txt'
        """
        zwróć self.parser.splitext(self.name)[1]

    @właściwość
    definiuj suffixes(self):
        """
        A list of the final component's suffixes, if any.

        These include the leading periods. For example: ['.tar', '.gz']
        """
        split = self.parser.splitext
        stem, suffix = split(self.name)
        suffixes = []
        dopóki suffix:
            suffixes.append(suffix)
            stem, suffix = split(stem)
        zwróć suffixes[::-1]

    @właściwość
    definiuj stem(self):
        """The final path component, minus its last suffix."""
        zwróć self.parser.splitext(self.name)[0]

    definiuj with_name(self, name):
        """Return a new path with the file name changed."""
        split = self.parser.split
        jeśli split(name)[0]:
            podnieś BłądWartości(f"Nieprawidłowa nazwa {name!r}")
        path = vfspath(self)
        path = path.removesuffix(split(path)[1]) + name
        zwróć self.with_segments(path)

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
    definiuj parts(self):
        """An object providing sequence-like access to the
        components in the filesystem path."""
        anchor, parts = _explode_path(vfspath(self), self.parser.split)
        jeśli anchor:
            parts.append(anchor)
        zwróć krotka(odwróć(parts))

    definiuj joinpath(self, *pathsegments):
        """Combine this path with one or several arguments, and return a
        new path representing either a subpath (if all arguments are relative
        paths) or a totally different path (if one of the arguments is
        anchored).
        """
        zwróć self.with_segments(vfspath(self), *pathsegments)

    definiuj __truediv__(self, key):
        spróbuj:
            zwróć self.with_segments(vfspath(self), key)
        wyjąwszy BłądTypu:
            zwróć Niezaimplementowane

    definiuj __rtruediv__(self, key):
        spróbuj:
            zwróć self.with_segments(key, vfspath(self))
        wyjąwszy BłądTypu:
            zwróć Niezaimplementowane

    @właściwość
    definiuj parent(self):
        """The logical parent of the path."""
        path = vfspath(self)
        parent = self.parser.split(path)[0]
        jeśli path != parent:
            zwróć self.with_segments(parent)
        zwróć self

    @właściwość
    definiuj parents(self):
        """A sequence of this path's logical parents."""
        split = self.parser.split
        path = vfspath(self)
        parent = split(path)[0]
        parents = []
        dopóki path != parent:
            parents.append(self.with_segments(parent))
            path = parent
            parent = split(path)[0]
        zwróć krotka(parents)

    definiuj relative_to(self, other, *, walk_up=Fałsz):
        """Return the relative path to another path identified by the passed
        arguments.  If the operation is not possible (because this is not
        related to the other path), raise ValueError.

        The *walk_up* parameter controls whether `..` may be used to resolve
        the path.
        """
        parts = []
        dla path wewnątrz (other,) + other.parents:
            jeśli self.is_relative_to(path):
                przerwij
            albo_jeśli nie walk_up:
                podnieś BłądWartości(f"{self!r} nie należy do podścieżki {other!r}")
            albo_jeśli path.name == '..':
                podnieś BłądWartości(f"segment '..' w {other!r} nie może być obchodzony")
            inaczej:
                parts.append('..')
        inaczej:
            podnieś BłądWartości(f"{self!r} i {other!r} mają różne kotwice")
        zwróć self.with_segments(*parts, *self.parts[długość(path.parts):])

    definiuj is_relative_to(self, other):
        """Return True if the path is relative to another path or False.
        """
        zwróć other == self albo other wewnątrz self.parents

    definiuj full_match(self, pattern):
        """
        Return True if this path matches the given glob-style pattern. The
        pattern is matched against the entire path.
        """
        case_sensitive = self.parser.normcase('Aa') == 'Aa'
        globber = _PathGlobber(self.parser.sep, case_sensitive, recursive=Prawda)
        match = globber.compile(pattern, altsep=self.parser.altsep)
        zwróć match(vfspath(self)) jest nie Nic


klasa _ReadablePath(_JoinablePath):
    """Abstract base class for readable path objects.

    The Path class implements this ABC for local filesystem paths. Users may
    create subclasses to implement readable virtual filesystem paths, such as
    paths in archive files or on remote storage systems.
    """
    __slots__ = ()

    @właściwość
    @abstractmethod
    definiuj info(self):
        """
        A PathInfo object that exposes the file type and other file attributes
        of this path.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __open_reader__(self):
        """
        Open the file pointed to by this path for reading in binary mode and
        return a file object.
        """
        podnieś BłądNiezaimplementowania

    definiuj read_bytes(self):
        """
        Open the file in bytes mode, read it, and close the file.
        """
        przy vfsopen(self, mode='rb') jako f:
            zwróć f.read()

    definiuj read_text(self, encoding=Nic, errors=Nic, newline=Nic):
        """
        Open the file in text mode, read it, and close the file.
        """
        # Call io.text_encoding() here to ensure any warning is raised at an
        # appropriate stack level.
        encoding = text_encoding(encoding)
        przy vfsopen(self, mode='r', encoding=encoding, errors=errors, newline=newline) jako f:
            zwróć f.read()

    @abstractmethod
    definiuj iterdir(self):
        """Yield path objects of the directory contents.

        The children are yielded in arbitrary order, and the
        special entries '.' and '..' are not included.
        """
        podnieś BłądNiezaimplementowania

    definiuj glob(self, pattern, *, recurse_symlinks=Prawda):
        """Iterate over this subtree and yield all existing files (of any
        kind, including directories) matching the given relative pattern.
        """
        anchor, parts = _explode_path(pattern, self.parser.split)
        jeśli anchor:
            podnieś BłądNiezaimplementowania("Nieobsługiwane są wzorce inne niż względne")
        albo_jeśli nie parts:
            podnieś BłądWartości(f"Niedopuszczalny wzorzec: {pattern!r}")
        albo_jeśli nie recurse_symlinks:
            podnieś BłądNiezaimplementowania("recurse_symlinks=False nie jest obsługiwane")
        case_sensitive = self.parser.normcase('Aa') == 'Aa'
        globber = _PathGlobber(self.parser.sep, case_sensitive, recursive=Prawda)
        select = globber.selector(parts)
        zwróć select(self.joinpath(''))

    definiuj walk(self, top_down=Prawda, on_error=Nic, follow_symlinks=Fałsz):
        """Walk the directory tree from this directory, similar to os.walk()."""
        paths = [self]
        dopóki paths:
            path = paths.pop()
            jeśli jest_instancją(path, krotka):
                wydaj path
                kontynuuj
            dirnames = []
            filenames = []
            jeśli nie top_down:
                paths.append((path, dirnames, filenames))
            spróbuj:
                dla child wewnątrz path.iterdir():
                    jeśli child.info.is_dir(follow_symlinks=follow_symlinks):
                        jeśli nie top_down:
                            paths.append(child)
                        dirnames.append(child.name)
                    inaczej:
                        filenames.append(child.name)
            wyjąwszy BłądSystemuOperacyjnego jako error:
                jeśli on_error jest nie Nic:
                    on_error(error)
                jeśli nie top_down:
                    dopóki nie jest_instancją(paths.pop(), krotka):
                        pomiń
                kontynuuj
            jeśli top_down:
                wydaj path, dirnames, filenames
                paths += [path.joinpath(d) dla d wewnątrz odwróć(dirnames)]

    @abstractmethod
    definiuj readlink(self):
        """
        Return the path to which the symbolic link points.
        """
        podnieś BłądNiezaimplementowania

    definiuj copy(self, target, **kwargs):
        """
        Recursively copy this file or directory tree to the given destination.
        """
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
        zwróć self.copy(target_dir / name, **kwargs)


klasa _WritablePath(_JoinablePath):
    """Abstract base class for writable path objects.

    The Path class implements this ABC for local filesystem paths. Users may
    create subclasses to implement writable virtual filesystem paths, such as
    paths in archive files or on remote storage systems.
    """
    __slots__ = ()

    @abstractmethod
    definiuj symlink_to(self, target, target_is_directory=Fałsz):
        """
        Make this path a symlink pointing to the target path.
        Note the order of arguments (link, target) is the reverse of os.symlink.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj mkdir(self):
        """
        Create a new directory at this given path.
        """
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj __open_writer__(self, mode):
        """
        Open the file pointed to by this path for writing in binary mode and
        return a file object.
        """
        podnieś BłądNiezaimplementowania

    definiuj write_bytes(self, data):
        """
        Open the file in bytes mode, write to it, and close the file.
        """
        # type-check for the buffer interface before truncating the file
        view = widok_pamięci(data)
        przy vfsopen(self, mode='wb') jako f:
            zwróć f.write(view)

    definiuj write_text(self, data, encoding=Nic, errors=Nic, newline=Nic):
        """
        Open the file in text mode, write to it, and close the file.
        """
        # Call io.text_encoding() here to ensure any warning is raised at an
        # appropriate stack level.
        encoding = text_encoding(encoding)
        jeśli nie jest_instancją(data, tekst):
            podnieś BłądTypu('dane muszą być tekstem, nie %s' %
                            data.__class__.__name__)
        przy vfsopen(self, mode='w', encoding=encoding, errors=errors, newline=newline) jako f:
            zwróć f.write(data)

    definiuj _copy_from(self, source, follow_symlinks=Prawda):
        """
        Recursively copy the given path to this path.
        """
        stack = [(source, self)]
        dopóki stack:
            src, dst = stack.pop()
            jeśli nie follow_symlinks oraz src.info.is_symlink():
                dst.symlink_to(vfspath(src.readlink()), src.info.is_dir())
            albo_jeśli src.info.is_dir():
                children = src.iterdir()
                dst.mkdir()
                dla child wewnątrz children:
                    stack.append((child, dst.joinpath(child.name)))
            inaczej:
                ensure_different_files(src, dst)
                przy vfsopen(src, 'rb') jako source_f:
                    przy vfsopen(dst, 'wb') jako target_f:
                        copyfileobj(source_f, target_f)


_JoinablePath.register(PurePath)
_ReadablePath.register(Path)
_WritablePath.register(Path)
