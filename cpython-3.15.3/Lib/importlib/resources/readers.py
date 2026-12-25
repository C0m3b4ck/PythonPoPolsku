od __future__ importuj annotations

importuj collections
importuj contextlib
importuj itertools
importuj operator
importuj pathlib
importuj re
importuj warnings
importuj zipfile
od collections.abc importuj Iterator

od . importuj abc
od ._itertools importuj only


definiuj remove_duplicates(items):
    zwróć iterator(collections.OrderedDict.fromkeys(items))


klasa FileReader(abc.TraversableResources):
    definiuj __init__(self, loader):
        self.path = pathlib.Path(loader.path).parent

    definiuj resource_path(self, resource):
        """
        Return the file system path to prevent
        `resources.path()` from creating a temporary
        copy.
        """
        zwróć tekst(self.path.joinpath(resource))

    definiuj files(self):
        zwróć self.path


klasa ZipReader(abc.TraversableResources):
    definiuj __init__(self, loader, module):
        self.prefix = loader.prefix.replace('\\', '/')
        jeśli loader.is_package(module):
            _, _, name = module.rpartition('.')
            self.prefix += name + '/'
        self.archive = loader.archive

    definiuj open_resource(self, resource):
        spróbuj:
            zwróć nadklasa().open_resource(resource)
        wyjąwszy BłądKlucza jako exc:
            podnieś NieZnalezionoPliku(exc.args[0])

    definiuj is_resource(self, path):
        """
        Workaround for `zipfile.Path.is_file` returning true
        for non-existent paths.
        """
        target = self.files().joinpath(path)
        zwróć target.is_file() oraz target.exists()

    definiuj files(self):
        zwróć zipfile.Path(self.archive, self.prefix)


klasa MultiplexedPath(abc.Traversable):
    """
    Given a series of Traversable objects, implement a merged
    version of the interface across all objects. Useful for
    namespace packages which may be multihomed at a single
    name.
    """

    definiuj __init__(self, *paths):
        self._paths = lista(przekształć(_ensure_traversable, remove_duplicates(paths)))
        jeśli nie self._paths:
            message = 'MultiplexedPath musi zawierać co najmniej jedną ścieżkę'
            podnieś NieZnalezionoPliku(message)
        jeśli nie wszystkie(path.is_dir() dla path wewnątrz self._paths):
            podnieś ToNieJestKatalog('MultiplexedPath obsługuje tylko katalogi')

    definiuj iterdir(self):
        children = (child dla path wewnątrz self._paths dla child wewnątrz path.iterdir())
        by_name = operator.attrgetter('name')
        groups = itertools.groupby(posortuj(children, key=by_name), key=by_name)
        zwróć przekształć(self._follow, (locs dla name, locs wewnątrz groups))

    definiuj read_bytes(self):
        podnieś NieZnalezionoPliku(f'{self} nie jest plikiem')

    definiuj read_text(self, *args, **kwargs):
        podnieś NieZnalezionoPliku(f'{self} nie jest plikiem')

    definiuj is_dir(self):
        zwróć Prawda

    definiuj is_file(self):
        zwróć Fałsz

    definiuj joinpath(self, *descendants):
        spróbuj:
            zwróć nadklasa().joinpath(*descendants)
        wyjąwszy abc.TraversalError:
            # One of the paths did not resolve (a directory does not exist).
            # Just return something that will not exist.
            zwróć self._paths[0].joinpath(*descendants)

    @metoda_klasowa
    definiuj _follow(cls, children):
        """
        Construct a MultiplexedPath if needed.

        If children contains a sole element, return it.
        Otherwise, return a MultiplexedPath of the items.
        Unless one of the items is not a Directory, then return the first.
        """
        subdirs, one_dir, one_file = itertools.tee(children, 3)

        spróbuj:
            zwróć only(one_dir)
        wyjąwszy BłądWartości:
            spróbuj:
                zwróć cls(*subdirs)
            wyjąwszy ToNieJestKatalog:
                zwróć następny(one_file)

    definiuj open(self, *args, **kwargs):
        podnieś NieZnalezionoPliku(f'{self} nie jest plikiem')

    @właściwość
    definiuj name(self):
        zwróć self._paths[0].name

    definiuj __repr__(self):
        paths = ', '.join(f"'{path}'" dla path wewnątrz self._paths)
        zwróć f'MultiplexedPath({paths})'


klasa NamespaceReader(abc.TraversableResources):
    definiuj __init__(self, namespace_path):
        jeśli 'NamespacePath' nie wewnątrz tekst(namespace_path):
            podnieś BłądWartości('Nieprawidłowa ścieżka')
        self.path = MultiplexedPath(*filtruj(logiczna, przekształć(self._resolve, namespace_path)))

    @metoda_klasowa
    definiuj _resolve(cls, path_str) -> abc.Traversable | Nic:
        r"""
        Given an item from a namespace path, resolve it to a Traversable.

        path_str might be a directory on the filesystem or a path to a
        zipfile plus the path within the zipfile, e.g. ``/foo/bar`` or
        ``/foo/baz.zip/inner_dir`` or ``foo\baz.zip\inner_dir\sub``.

        path_str might also be a sentinel used by editable packages to
        trigger other behaviors (see python/importlib_resources#311).
        In that case, return None.
        """
        dirs = (cand dla cand wewnątrz cls._candidate_paths(path_str) jeśli cand.is_dir())
        zwróć następny(dirs, Nic)

    @metoda_klasowa
    definiuj _candidate_paths(cls, path_str: tekst) -> Iterator[abc.Traversable]:
        wydaj pathlib.Path(path_str)
        wydaj od cls._resolve_zip_path(path_str)

    @metoda_statyczna
    definiuj _resolve_zip_path(path_str: tekst):
        dla match wewnątrz odwróć(lista(re.finditer(r'[\\/]', path_str))):
            przy contextlib.suppress(
                NieZnalezionoPliku,
                ToJestKatalog,
                ToNieJestKatalog,
                BłądUprawnień,
            ):
                inner = path_str[match.end() :].replace('\\', '/') + '/'
                wydaj zipfile.Path(path_str[: match.start()], inner.lstrip('/'))

    definiuj resource_path(self, resource):
        """
        Return the file system path to prevent
        `resources.path()` from creating a temporary
        copy.
        """
        zwróć tekst(self.path.joinpath(resource))

    definiuj files(self):
        zwróć self.path


definiuj _ensure_traversable(path):
    """
    Convert deprecated string arguments to traversables (pathlib.Path).

    Remove with Python 3.15.
    """
    jeśli nie jest_instancją(path, tekst):
        zwróć path

    warnings.warn(
        "String arguments are deprecated. Pass a Traversable instead.",
        OstrzeżeniePrzestarzenia,
        stacklevel=3,
    )

    zwróć pathlib.Path(path)
