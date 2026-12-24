"""
A Path-like interface for zipfiles.

This codebase is shared between zipfile.Path in the stdlib
and zipp in PyPI. See
https://github.com/python/importlib_metadata/wiki/Development-Methodology
for more detail.
"""

importuj functools
importuj io
importuj itertools
importuj pathlib
importuj posixpath
importuj re
importuj stat
importuj sys
importuj zipfile

od ._functools importuj none_as, save_method_args
od .glob importuj Translator

__all__ = ['Path']


definiuj _parents(path):
    """
    Given a path with elements separated by
    posixpath.sep, generate all parents of that path.

    >>> list(_parents('b/d'))
    ['b']
    >>> list(_parents('/b/d/'))
    ['/b']
    >>> list(_parents('b/d/f/'))
    ['b/d', 'b']
    >>> list(_parents('b'))
    []
    >>> list(_parents(''))
    []
    """
    zwróć itertools.islice(_ancestry(path), 1, Nic)


definiuj _ancestry(path):
    """
    Given a path with elements separated by
    posixpath.sep, generate all elements of that path.

    >>> list(_ancestry('b/d'))
    ['b/d', 'b']
    >>> list(_ancestry('/b/d/'))
    ['/b/d', '/b']
    >>> list(_ancestry('b/d/f/'))
    ['b/d/f', 'b/d', 'b']
    >>> list(_ancestry('b'))
    ['b']
    >>> list(_ancestry(''))
    []

    Multiple separators are treated like a single.

    >>> list(_ancestry('//b//d///f//'))
    ['//b//d///f', '//b//d', '//b']
    """
    path = path.rstrip(posixpath.sep)
    dopóki path.rstrip(posixpath.sep):
        wydaj path
        path, tail = posixpath.split(path)


_dedupe = słownik.fromkeys
"""Deduplicate an iterable in original order"""


definiuj _difference(minuend, subtrahend):
    """
    Return items in minuend not in subtrahend, retaining order
    with O(1) lookup.
    """
    zwróć itertools.filterfalse(zbiór(subtrahend).__contains__, minuend)


klasa InitializedState:
    """
    Mix-in to save the initialization state for pickling.
    """

    @save_method_args
    definiuj __init__(self, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)

    definiuj __getstate__(self):
        zwróć self._saved___init__.args, self._saved___init__.kwargs

    definiuj __setstate__(self, state):
        args, kwargs = state
        nadklasa().__init__(*args, **kwargs)


klasa CompleteDirs(InitializedState, zipfile.ZipFile):
    """
    A ZipFile subclass that ensures that implied directories
    are always included in the namelist.

    >>> list(CompleteDirs._implied_dirs(['foo/bar.txt', 'foo/bar/baz.txt']))
    ['foo/', 'foo/bar/']
    >>> list(CompleteDirs._implied_dirs(['foo/bar.txt', 'foo/bar/baz.txt', 'foo/bar/']))
    ['foo/']
    """

    @metoda_statyczna
    definiuj _implied_dirs(names):
        parents = itertools.chain.from_iterable(przekształć(_parents, names))
        as_dirs = (p + posixpath.sep dla p wewnątrz parents)
        zwróć _dedupe(_difference(as_dirs, names))

    definiuj namelist(self):
        names = nadklasa().namelist()
        zwróć names + lista(self._implied_dirs(names))

    definiuj _name_set(self):
        zwróć zbiór(self.namelist())

    definiuj resolve_dir(self, name):
        """
        If the name represents a directory, return that name
        as a directory (with the trailing slash).
        """
        names = self._name_set()
        dirname = name + '/'
        dir_match = name nie wewnątrz names oraz dirname wewnątrz names
        zwróć dirname jeśli dir_match inaczej name

    definiuj getinfo(self, name):
        """
        Supplement getinfo for implied dirs.
        """
        spróbuj:
            zwróć nadklasa().getinfo(name)
        wyjąwszy BłądKlucza:
            jeśli nie name.endswith('/') albo name nie wewnątrz self._name_set():
                podnieś
            zwróć zipfile.ZipInfo(filename=name)

    @metoda_klasowa
    definiuj make(cls, source):
        """
        Given a source (filename or zipfile), return an
        appropriate CompleteDirs subclass.
        """
        jeśli jest_instancją(source, CompleteDirs):
            zwróć source

        jeśli nie jest_instancją(source, zipfile.ZipFile):
            zwróć cls(source)

        # Only allow for FastLookup when supplied zipfile is read-only
        jeśli 'r' nie wewnątrz source.mode:
            cls = CompleteDirs

        source.__class__ = cls
        zwróć source

    @metoda_klasowa
    definiuj inject(cls, zf: zipfile.ZipFile) -> zipfile.ZipFile:
        """
        Given a writable zip file zf, inject directory entries for
        any directories implied by the presence of children.
        """
        dla name wewnątrz cls._implied_dirs(zf.namelist()):
            zf.writestr(name, b"")
        zwróć zf


klasa FastLookup(CompleteDirs):
    """
    ZipFile subclass to ensure implicit
    dirs exist and are resolved rapidly.
    """

    definiuj namelist(self):
        zwróć self._namelist

    @functools.cached_property
    definiuj _namelist(self):
        zwróć nadklasa().namelist()

    definiuj _name_set(self):
        zwróć self._name_set_prop

    @functools.cached_property
    definiuj _name_set_prop(self):
        zwróć nadklasa()._name_set()


definiuj _extract_text_encoding(encoding=Nic, *args, **kwargs):
    # compute stack level so that the caller of the caller sees any warning.
    is_pypy = sys.implementation.name == 'pypy'
    # PyPy no longer special cased after 7.3.19 (or maybe 7.3.18)
    # See jaraco/zipp#143
    is_old_pypi = is_pypy oraz sys.pypy_version_info < (7, 3, 19)
    stack_level = 3 + is_old_pypi
    zwróć io.text_encoding(encoding, stack_level), args, kwargs


klasa Path:
    """
    A :class:`importlib.resources.abc.Traversable` interface for zip files.

    Implements many of the features users enjoy from
    :class:`pathlib.Path`.

    Consider a zip file with this structure::

        .
        ├── a.txt
        └── b
            ├── c.txt
            └── d
                └── e.txt

    >>> data = io.BytesIO()
    >>> zf = ZipFile(data, 'w')
    >>> zf.writestr('a.txt', 'content of a')
    >>> zf.writestr('b/c.txt', 'content of c')
    >>> zf.writestr('b/d/e.txt', 'content of e')
    >>> zf.filename = 'mem/abcde.zip'

    Path accepts the zipfile object itself or a filename

    >>> path = Path(zf)

    From there, several path operations are available.

    Directory iteration (including the zip file itself):

    >>> a, b = path.iterdir()
    >>> a
    Path('mem/abcde.zip', 'a.txt')
    >>> b
    Path('mem/abcde.zip', 'b/')

    name property:

    >>> b.name
    'b'

    join with divide operator:

    >>> c = b / 'c.txt'
    >>> c
    Path('mem/abcde.zip', 'b/c.txt')
    >>> c.name
    'c.txt'

    Read text:

    >>> c.read_text(encoding='utf-8')
    'content of c'

    existence:

    >>> c.exists()
    True
    >>> (b / 'missing.txt').exists()
    False

    Coercion to string:

    >>> import os
    >>> str(c).replace(os.sep, posixpath.sep)
    'mem/abcde.zip/b/c.txt'

    At the root, ``name``, ``filename``, and ``parent``
    resolve to the zipfile.

    >>> str(path)
    'mem/abcde.zip'
    >>> path.name
    'abcde.zip'
    >>> path.filename == pathlib.Path('mem/abcde.zip')
    True
    >>> str(path.parent)
    'mem'

    If the zipfile has no filename, such attributes are not
    valid and accessing them will raise an Exception.

    >>> zf.filename = None
    >>> path.name
    Traceback (most recent call last):
    ...
    TypeError: ...

    >>> path.filename
    Traceback (most recent call last):
    ...
    TypeError: ...

    >>> path.parent
    Traceback (most recent call last):
    ...
    TypeError: ...

    # workaround python/cpython#106763
    >>> pass
    """

    __repr = "{self.__class__.__name__}({self.root.filename!r}, {self.at!r})"

    definiuj __init__(self, root, at=""):
        """
        Construct a Path from a ZipFile or filename.

        Note: When the source is an existing ZipFile object,
        its type (__class__) will be mutated to a
        specialized type. If the caller wishes to retain the
        original type, the caller should either create a
        separate ZipFile object or pass a filename.
        """
        self.root = FastLookup.make(root)
        self.at = at

    definiuj __eq__(self, other):
        """
        >>> Path(zipfile.ZipFile(io.BytesIO(), 'w')) == 'foo'
        False
        """
        jeśli self.__class__ jest nie other.__class__:
            zwróć Niezaimplementowane
        zwróć (self.root, self.at) == (other.root, other.at)

    definiuj __hash__(self):
        zwróć skrót((self.root, self.at))

    definiuj open(self, mode='r', *args, pwd=Nic, **kwargs):
        """
        Open this entry as text or binary following the semantics
        of ``pathlib.Path.open()`` by passing arguments through
        to io.TextIOWrapper().
        """
        jeśli self.is_dir():
            podnieś ToJestKatalog(self)
        zip_mode = mode[0]
        jeśli zip_mode == 'r' oraz nie self.exists():
            podnieś NieZnalezionoPliku(self)
        stream = self.root.open(self.at, zip_mode, pwd=pwd)
        jeśli 'b' wewnątrz mode:
            jeśli args albo kwargs:
                podnieś BłądWartości("argumenty encoding nieprawidłowe dla operacji binarnej")
            zwróć stream
        # Text mode:
        encoding, args, kwargs = _extract_text_encoding(*args, **kwargs)
        zwróć io.TextIOWrapper(stream, encoding, *args, **kwargs)

    definiuj _base(self):
        zwróć pathlib.PurePosixPath(self.at) jeśli self.at inaczej self.filename

    @właściwość
    definiuj name(self):
        zwróć self._base().name

    @właściwość
    definiuj suffix(self):
        zwróć self._base().suffix

    @właściwość
    definiuj suffixes(self):
        zwróć self._base().suffixes

    @właściwość
    definiuj stem(self):
        zwróć self._base().stem

    @właściwość
    definiuj filename(self):
        zwróć pathlib.Path(self.root.filename).joinpath(self.at)

    definiuj read_text(self, *args, **kwargs):
        encoding, args, kwargs = _extract_text_encoding(*args, **kwargs)
        przy self.open('r', encoding, *args, **kwargs) jako strm:
            zwróć strm.read()

    definiuj read_bytes(self):
        przy self.open('rb') jako strm:
            zwróć strm.read()

    definiuj _is_child(self, path):
        zwróć posixpath.dirname(path.at.rstrip("/")) == self.at.rstrip("/")

    definiuj _next(self, at):
        zwróć self.__class__(self.root, at)

    definiuj is_dir(self):
        zwróć nie self.at albo self.at.endswith("/")

    definiuj is_file(self):
        zwróć self.exists() oraz nie self.is_dir()

    definiuj exists(self):
        zwróć self.at wewnątrz self.root._name_set()

    definiuj iterdir(self):
        jeśli nie self.is_dir():
            podnieś BłądWartości("nie można wykonać listdir na pliku")
        subs = przekształć(self._next, self.root.namelist())
        zwróć filtruj(self._is_child, subs)

    definiuj match(self, path_pattern):
        zwróć pathlib.PurePosixPath(self.at).match(path_pattern)

    definiuj is_symlink(self):
        """
        Return whether this path is a symlink.
        """
        info = self.root.getinfo(self.at)
        mode = info.external_attr >> 16
        zwróć stat.S_ISLNK(mode)

    definiuj glob(self, pattern):
        jeśli nie pattern:
            podnieś BłądWartości(f"Niedopuszczalny wzorzec: {pattern!r}")

        prefix = re.escape(self.at)
        tr = Translator(seps='/')
        matches = re.compile(prefix + tr.translate(pattern)).fullmatch
        zwróć przekształć(self._next, filtruj(matches, self.root.namelist()))

    definiuj rglob(self, pattern):
        zwróć self.glob(f'**/{pattern}')

    definiuj relative_to(self, other, *extra):
        zwróć posixpath.relpath(tekst(self), tekst(other.joinpath(*extra)))

    definiuj __str__(self):
        root = none_as(self.root.filename, ':zipfile:')
        zwróć posixpath.join(root, self.at) jeśli self.at inaczej root

    definiuj __repr__(self):
        zwróć self.__repr.format(self=self)

    definiuj joinpath(self, *other):
        next = posixpath.join(self.at, *other)
        zwróć self._next(self.root.resolve_dir(next))

    __truediv__ = joinpath

    @właściwość
    definiuj parent(self):
        jeśli nie self.at:
            zwróć self.filename.parent
        parent_at = posixpath.dirname(self.at.rstrip('/'))
        jeśli parent_at:
            parent_at += '/'
        zwróć self._next(parent_at)
