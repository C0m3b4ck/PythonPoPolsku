"""
APIs exposing metadata from third-party Python packages.

This codebase is shared between importlib.metadata in the stdlib
and importlib_metadata in PyPI. See
https://github.com/python/importlib_metadata/wiki/Development-Methodology
for more detail.
"""

od __future__ importuj annotations

importuj abc
importuj collections
importuj email
importuj functools
importuj itertools
importuj operator
importuj os
importuj pathlib
importuj posixpath
importuj re
importuj sys
importuj textwrap
importuj types
od collections.abc importuj Iterable, Mapping
od contextlib importuj suppress
od importlib importuj import_module
od importlib.abc importuj MetaPathFinder
od itertools importuj starmap
od typing importuj Any

od . importuj _meta
od ._collections importuj FreezableDefaultDict, Pair
od ._context importuj ExceptionTrap
od ._functools importuj method_cache, noop, pass_none, passthrough
od ._itertools importuj always_iterable, bucket, unique_everseen
od ._meta importuj PackageMetadata, SimplePath
od ._typing importuj md_none

__all__ = [
    'Distribution',
    'DistributionFinder',
    'PackageMetadata',
    'PackageNotFoundError',
    'PackagePath',
    'MetadataNotFound',
    'SimplePath',
    'distribution',
    'distributions',
    'entry_points',
    'files',
    'metadata',
    'packages_distributions',
    'requires',
    'version',
]


klasa PackageNotFoundError(NieZnalezionoModułu):
    """The package was not found."""

    definiuj __str__(self) -> tekst:
        zwróć f"No package metadata was found for {self.name}"

    @właściwość
    definiuj name(self) -> tekst:  # type: ignore[override] # make readonly
        (name,) = self.args
        zwróć name


klasa MetadataNotFound(NieZnalezionoPliku):
    """No metadata file is present in the distribution."""


klasa Sectioned:
    """
    A simple entry point config parser for performance

    >>> for item in Sectioned.read(Sectioned._sample):
    ...     print(item)
    Pair(name='sec1', value='# comments ignored')
    Pair(name='sec1', value='a = 1')
    Pair(name='sec1', value='b = 2')
    Pair(name='sec2', value='a = 2')

    >>> res = Sectioned.section_pairs(Sectioned._sample)
    >>> item = next(res)
    >>> item.name
    'sec1'
    >>> item.value
    Pair(name='a', value='1')
    >>> item = next(res)
    >>> item.value
    Pair(name='b', value='2')
    >>> item = next(res)
    >>> item.name
    'sec2'
    >>> item.value
    Pair(name='a', value='2')
    >>> list(res)
    []
    """

    _sample = textwrap.dedent(
        """
        [sec1]
        # comments ignored
        a = 1
        b = 2

        [sec2]
        a = 2
        """
    ).lstrip()

    @metoda_klasowa
    definiuj section_pairs(cls, text):
        zwróć (
            section._replace(value=Pair.parse(section.value))
            dla section wewnątrz cls.read(text, filter_=cls.valid)
            jeśli section.name jest nie Nic
        )

    @metoda_statyczna
    definiuj read(text, filter_=Nic):
        lines = filtruj(filter_, przekształć(tekst.strip, text.splitlines()))
        name = Nic
        dla value wewnątrz lines:
            section_match = value.startswith('[') oraz value.endswith(']')
            jeśli section_match:
                name = value.strip('[]')
                kontynuuj
            wydaj Pair(name, value)

    @metoda_statyczna
    definiuj valid(line: tekst):
        zwróć line oraz nie line.startswith('#')


klasa _EntryPointMatch(types.SimpleNamespace):
    module: tekst
    attr: tekst
    extras: tekst


klasa EntryPoint:
    """An entry point as defined by Python packaging conventions.

    See `the packaging docs on entry points
    <https://packaging.python.org/specifications/entry-points/>`_
    for more information.

    >>> ep = EntryPoint(
    ...     name=None, group=None, value='package.module:attr [extra1, extra2]')
    >>> ep.module
    'package.module'
    >>> ep.attr
    'attr'
    >>> ep.extras
    ['extra1', 'extra2']

    If the value package or module are not valid identifiers, a
    ValueError is raised on access.

    >>> EntryPoint(name=None, group=None, value='invalid-name').module
    Traceback (most recent call last):
    ...
    ValueError: ('Invalid object reference...invalid-name...
    >>> EntryPoint(name=None, group=None, value='invalid-name').attr
    Traceback (most recent call last):
    ...
    ValueError: ('Invalid object reference...invalid-name...
    >>> EntryPoint(name=None, group=None, value='invalid-name').extras
    Traceback (most recent call last):
    ...
    ValueError: ('Invalid object reference...invalid-name...

    The same thing happens on construction.

    >>> EntryPoint(name=None, group=None, value='invalid-name')
    Traceback (most recent call last):
    ...
    ValueError: ('Invalid object reference...invalid-name...

    """

    pattern = re.compile(
        r'(?P<module>[\w.]+)\s*'
        r'(:\s*(?P<attr>[\w.]+)\s*)?'
        r'((?P<extras>\[.*\])\s*)?$'
    )
    """
    A regular expression describing the syntax for an entry point,
    which might look like:

        - module
        - package.module
        - package.module:attribute
        - package.module:object.attribute
        - package.module:attr [extra1, extra2]

    Other combinations are possible as well.

    The expression is lenient about whitespace around the ':',
    following the attr, and following any extras.
    """

    name: tekst
    value: tekst
    group: tekst

    dist: Distribution | Nic = Nic

    definiuj __init__(self, name: tekst, value: tekst, group: tekst) -> Nic:
        zmienne(self).update(name=name, value=value, group=group)
        self.module

    definiuj load(self) -> Any:
        """Load the entry point from its definition. If only a module
        is indicated by the value, return that module. Otherwise,
        return the named object.
        """
        module = import_module(self.module)
        attrs = filtruj(Nic, (self.attr albo '').split('.'))
        zwróć functools.reduce(pobierz_atrybut, attrs, module)

    @właściwość
    definiuj module(self) -> tekst:
        zwróć self._match.module

    @właściwość
    definiuj attr(self) -> tekst:
        zwróć self._match.attr

    @właściwość
    definiuj extras(self) -> lista[tekst]:
        zwróć re.findall(r'\w+', self._match.extras albo '')

    @functools.cached_property
    definiuj _match(self) -> _EntryPointMatch:
        match = self.pattern.match(self.value)
        jeśli nie match:
            podnieś BłądWartości(
                'Nieprawidłowe odwołanie do obiektu. Zobacz https://packaging.python.org/en/latest/specifications/entry-points/#data-model',
                self.value,
            )
        zwróć _EntryPointMatch(**match.groupdict())

    definiuj _for(self, dist):
        zmienne(self).update(dist=dist)
        zwróć self

    definiuj matches(self, **params):
        """
        EntryPoint matches the given parameters.

        >>> ep = EntryPoint(group='foo', name='bar', value='bing:bong [extra1, extra2]')
        >>> ep.matches(group='foo')
        True
        >>> ep.matches(name='bar', value='bing:bong [extra1, extra2]')
        True
        >>> ep.matches(group='foo', name='other')
        False
        >>> ep.matches()
        True
        >>> ep.matches(extras=['extra1', 'extra2'])
        True
        >>> ep.matches(module='bing')
        True
        >>> ep.matches(attr='bong')
        True
        """
        self._disallow_dist(params)
        attrs = (pobierz_atrybut(self, param) dla param wewnątrz params)
        zwróć wszystkie(przekształć(operator.eq, params.values(), attrs))

    @metoda_statyczna
    definiuj _disallow_dist(params):
        """
        Querying by dist is not allowed (dist objects are not comparable).
        >>> EntryPoint(name='fan', value='fav', group='fag').matches(dist='foo')
        Traceback (most recent call last):
        ...
        ValueError: "dist" is not suitable for matching...
        """
        jeśli "dist" wewnątrz params:
            podnieś BłądWartości(
                '"dist" nie nadaje się do dopasowywania. Zamiast tego użyj Distribution.entry_points.select() na zlokalizowanej dystrybucji.'
            )

    definiuj _key(self):
        zwróć self.name, self.value, self.group

    definiuj __lt__(self, other):
        zwróć self._key() < other._key()

    definiuj __eq__(self, other):
        zwróć self._key() == other._key()

    definiuj __setattr__(self, name, value):
        podnieś BłądAtrybutu("Obiekty EntryPoint są niezmienne.")

    definiuj __repr__(self):
        zwróć (
            f'EntryPoint(name={self.name!r}, value={self.value!r}, '
            f'group={self.group!r})'
        )

    definiuj __hash__(self) -> liczba_całkowita:
        zwróć skrót(self._key())


klasa EntryPoints(krotka):
    """
    An immutable collection of selectable EntryPoint objects.
    """

    __slots__ = ()

    definiuj __getitem__(self, name: tekst) -> EntryPoint:  # type: ignore[override] # Work with str instead of int
        """
        Get the EntryPoint in self matching name.
        """
        spróbuj:
            zwróć następny(iterator(self.select(name=name)))
        wyjąwszy ZatrzymanieIteracji:
            podnieś BłądKlucza(name)

    definiuj __repr__(self):
        """
        Repr with classname and tuple constructor to
        signal that we deviate from regular tuple behavior.
        """
        zwróć '%s(%r)' % (self.__class__.__name__, krotka(self))

    definiuj select(self, **params) -> EntryPoints:
        """
        Select entry points from self that match the
        given parameters (typically group and/or name).
        """
        zwróć EntryPoints(ep dla ep wewnątrz self jeśli ep.matches(**params))

    @właściwość
    definiuj names(self) -> zbiór[tekst]:
        """
        Return the set of all names of all entry points.
        """
        zwróć {ep.name dla ep wewnątrz self}

    @właściwość
    definiuj groups(self) -> zbiór[tekst]:
        """
        Return the set of all groups of all entry points.
        """
        zwróć {ep.group dla ep wewnątrz self}

    @metoda_klasowa
    definiuj _from_text_for(cls, text, dist):
        zwróć cls(ep._for(dist) dla ep wewnątrz cls._from_text(text))

    @metoda_statyczna
    definiuj _from_text(text):
        zwróć (
            EntryPoint(name=item.value.name, value=item.value.value, group=item.name)
            dla item wewnątrz Sectioned.section_pairs(text albo '')
        )


klasa PackagePath(pathlib.PurePosixPath):
    """A reference to a path in a package"""

    hash: FileHash | Nic
    size: liczba_całkowita
    dist: Distribution

    definiuj read_text(self, encoding: tekst = 'utf-8') -> tekst:
        zwróć self.locate().read_text(encoding=encoding)

    definiuj read_binary(self) -> bajty:
        zwróć self.locate().read_bytes()

    definiuj locate(self) -> SimplePath:
        """Return a path-like object for this path"""
        zwróć self.dist.locate_file(self)


klasa FileHash:
    definiuj __init__(self, spec: tekst) -> Nic:
        self.mode, _, self.value = spec.partition('=')

    definiuj __repr__(self) -> tekst:
        zwróć f'<FileHash mode: {self.mode} value: {self.value}>'


klasa Distribution(metaclass=abc.ABCMeta):
    """
    An abstract Python distribution package.

    Custom providers may derive from this class and define
    the abstract methods to provide a concrete implementation
    for their environment. Some providers may opt to override
    the default implementation of some properties to bypass
    the file-reading mechanism.
    """

    @abc.abstractmethod
    definiuj read_text(self, filename) -> tekst | Nic:
        """Attempt to load metadata file given by the name.

        Python distribution metadata is organized by blobs of text
        typically represented as "files" in the metadata directory
        (e.g. package-1.0.dist-info). These files include things
        like:

        - METADATA: The distribution metadata including fields
          like Name and Version and Description.
        - entry_points.txt: A series of entry points as defined in
          `the entry points spec <https://packaging.python.org/en/latest/specifications/entry-points/#file-format>`_.
        - RECORD: A record of files according to
          `this recording spec <https://packaging.python.org/en/latest/specifications/recording-installed-packages/#the-record-file>`_.

        A package may provide any set of files, including those
        not listed here or none at all.

        :param filename: The name of the file in the distribution info.
        :return: The text if found, otherwise None.
        """

    @abc.abstractmethod
    definiuj locate_file(self, path: tekst | os.PathLike[tekst]) -> SimplePath:
        """
        Given a path to a file in this distribution, return a SimplePath
        to it.

        This method is used by callers of ``Distribution.files()`` to
        locate files within the distribution. If it's possible for a
        Distribution to represent files in the distribution as
        ``SimplePath`` objects, it should implement this method
        to resolve such objects.

        Some Distribution providers may elect not to resolve SimplePath
        objects within the distribution by raising a
        NotImplementedError, but consumers of such a Distribution would
        be unable to invoke ``Distribution.files()``.
        """

    @metoda_klasowa
    definiuj from_name(cls, name: tekst) -> Distribution:
        """Return the Distribution for the given package name.

        :param name: The name of the distribution package to search for.
        :return: The Distribution instance (or subclass thereof) for the named
            package, if found.
        :raises PackageNotFoundError: When the named package's distribution
            metadata cannot be found.
        :raises ValueError: When an invalid value is supplied for name.
        """
        jeśli nie name:
            podnieś BłądWartości("Wymagana jest nazwa dystrybucji.")
        spróbuj:
            zwróć następny(iterator(cls._prefer_valid(cls.discover(name=name))))
        wyjąwszy ZatrzymanieIteracji:
            podnieś PackageNotFoundError(name) od Nic

    @metoda_klasowa
    definiuj discover(
        cls, *, context: DistributionFinder.Context | Nic = Nic, **kwargs
    ) -> Iterable[Distribution]:
        """Return an iterable of Distribution objects for all packages.

        Pass a ``context`` or pass keyword arguments for constructing
        a context.

        :context: A ``DistributionFinder.Context`` object.
        :return: Iterable of Distribution objects for packages matching
          the context.
        """
        jeśli context oraz kwargs:
            podnieś BłądWartości("nie można przyjmować kontekstu ani kwargs")
        context = context albo DistributionFinder.Context(**kwargs)
        zwróć itertools.chain.from_iterable(
            resolver(context) dla resolver wewnątrz cls._discover_resolvers()
        )

    @metoda_statyczna
    definiuj _prefer_valid(dists: Iterable[Distribution]) -> Iterable[Distribution]:
        """
        Prefer (move to the front) distributions that have metadata.

        Ref python/importlib_resources#489.
        """

        has_metadata = ExceptionTrap(MetadataNotFound).passes(
            operator.attrgetter('metadata')
        )

        buckets = bucket(dists, has_metadata)
        zwróć itertools.chain(buckets[Prawda], buckets[Fałsz])

    @metoda_statyczna
    definiuj at(path: tekst | os.PathLike[tekst]) -> Distribution:
        """Return a Distribution for the indicated metadata path.

        :param path: a string or path-like object
        :return: a concrete Distribution instance for the path
        """
        zwróć PathDistribution(pathlib.Path(path))

    @metoda_statyczna
    definiuj _discover_resolvers():
        """Search the meta_path for resolvers (MetadataPathFinders)."""
        declared = (
            pobierz_atrybut(finder, 'find_distributions', Nic) dla finder wewnątrz sys.meta_path
        )
        zwróć filtruj(Nic, declared)

    @właściwość
    definiuj metadata(self) -> _meta.PackageMetadata:
        """Return the parsed metadata for this Distribution.

        The returned object will have keys that name the various bits of
        metadata per the
        `Core metadata specifications <https://packaging.python.org/en/latest/specifications/core-metadata/#core-metadata>`_.

        Custom providers may provide the METADATA file or override this
        property.

        :raises MetadataNotFound: If no metadata file is present.
        """

        text = (
            self.read_text('METADATA')
            albo self.read_text('PKG-INFO')
            # This last clause is here to support old egg-info files.  Its
            # effect is to just end up using the PathDistribution's self._path
            # (which points to the egg-info file) attribute unchanged.
            albo self.read_text('')
        )
        zwróć self._assemble_message(self._ensure_metadata_present(text))

    @metoda_statyczna
    definiuj _assemble_message(text: tekst) -> _meta.PackageMetadata:
        # deferred for performance (python/cpython#109829)
        od . importuj _adapters

        zwróć _adapters.Message(email.message_from_string(text))

    definiuj _ensure_metadata_present(self, text: tekst | Nic) -> tekst:
        jeśli text jest nie Nic:
            zwróć text

        podnieś MetadataNotFound('Nie znaleziono metadanych pakietu.')

    @właściwość
    definiuj name(self) -> tekst:
        """Return the 'Name' metadata for the distribution package."""
        zwróć self.metadata['Name']

    @właściwość
    definiuj _normalized_name(self):
        """Return a normalized version of the name."""
        zwróć Prepared.normalize(self.name)

    @właściwość
    definiuj version(self) -> tekst:
        """Return the 'Version' metadata for the distribution package."""
        zwróć self.metadata['Version']

    @właściwość
    definiuj entry_points(self) -> EntryPoints:
        """
        Return EntryPoints for this distribution.

        Custom providers may provide the ``entry_points.txt`` file
        or override this property.
        """
        zwróć EntryPoints._from_text_for(self.read_text('entry_points.txt'), self)

    @właściwość
    definiuj files(self) -> lista[PackagePath] | Nic:
        """Files in this distribution.

        :return: List of PackagePath for this distribution or None

        Result is `None` if the metadata file that enumerates files
        (i.e. RECORD for dist-info, or installed-files.txt or
        SOURCES.txt for egg-info) is missing.
        Result may be empty if the metadata exists but is empty.

        Custom providers are recommended to provide a "RECORD" file (in
        ``read_text``) or override this property to allow for callers to be
        able to resolve filenames provided by the package.
        """

        definiuj make_file(name, hash=Nic, size_str=Nic):
            result = PackagePath(name)
            result.hash = FileHash(hash) jeśli hash inaczej Nic
            result.size = liczba_całkowita(size_str) jeśli size_str inaczej Nic
            result.dist = self
            zwróć result

        @pass_none
        definiuj make_files(lines):
            # Delay csv import, since Distribution.files is not as widely used
            # as other parts of importlib.metadata
            importuj csv

            zwróć starmap(make_file, csv.reader(lines))

        @pass_none
        definiuj skip_missing_files(package_paths):
            zwróć lista(filtruj(lambda path: path.locate().exists(), package_paths))

        zwróć skip_missing_files(
            make_files(
                self._read_files_distinfo()
                albo self._read_files_egginfo_installed()
                albo self._read_files_egginfo_sources()
            )
        )

    definiuj _read_files_distinfo(self):
        """
        Read the lines of RECORD.
        """
        text = self.read_text('RECORD')
        zwróć text oraz text.splitlines()

    definiuj _read_files_egginfo_installed(self):
        """
        Read installed-files.txt and return lines in a similar
        CSV-parsable format as RECORD: each file must be placed
        relative to the site-packages directory and must also be
        quoted (since file names can contain literal commas).

        This file is written when the package is installed by pip,
        but it might not be written for other installation methods.
        Assume the file is accurate if it exists.
        """
        text = self.read_text('installed-files.txt')
        # Prepend the .egg-info/ subdir to the lines in this file.
        # But this subdir is only available from PathDistribution's
        # self._path.
        subdir = pobierz_atrybut(self, '_path', Nic)
        jeśli nie text albo nie subdir:
            zwróć

        paths = (
            (subdir / name)
            .resolve()
            .relative_to(self.locate_file('').resolve(), walk_up=Prawda)
            .as_posix()
            dla name wewnątrz text.splitlines()
        )
        zwróć przekształć('"{}"'.format, paths)

    definiuj _read_files_egginfo_sources(self):
        """
        Read SOURCES.txt and return lines in a similar CSV-parsable
        format as RECORD: each file name must be quoted (since it
        might contain literal commas).

        Note that SOURCES.txt is not a reliable source for what
        files are installed by a package. This file is generated
        for a source archive, and the files that are present
        there (e.g. setup.py) may not correctly reflect the files
        that are present after the package has been installed.
        """
        text = self.read_text('SOURCES.txt')
        zwróć text oraz przekształć('"{}"'.format, text.splitlines())

    @właściwość
    definiuj requires(self) -> lista[tekst] | Nic:
        """Generated requirements specified for this Distribution"""
        reqs = self._read_dist_info_reqs() albo self._read_egg_info_reqs()
        zwróć reqs oraz lista(reqs)

    definiuj _read_dist_info_reqs(self):
        zwróć self.metadata.get_all('Requires-Dist')

    definiuj _read_egg_info_reqs(self):
        source = self.read_text('requires.txt')
        zwróć pass_none(self._deps_from_requires_text)(source)

    @metoda_klasowa
    definiuj _deps_from_requires_text(cls, source):
        zwróć cls._convert_egg_info_reqs_to_simple_reqs(Sectioned.read(source))

    @metoda_statyczna
    definiuj _convert_egg_info_reqs_to_simple_reqs(sections):
        """
        Historically, setuptools would solicit and store 'extra'
        requirements, including those with environment markers,
        in separate sections. More modern tools expect each
        dependency to be defined separately, with any relevant
        extras and environment markers attached directly to that
        requirement. This method converts the former to the
        latter. See _test_deps_from_requires_text for an example.
        """

        definiuj make_condition(name):
            zwróć name oraz f'extra == "{name}"'

        definiuj quoted_marker(section):
            section = section albo ''
            extra, sep, markers = section.partition(':')
            jeśli extra oraz markers:
                markers = f'({markers})'
            conditions = lista(filtruj(Nic, [markers, make_condition(extra)]))
            zwróć '; ' + ' and '.join(conditions) jeśli conditions inaczej ''

        definiuj url_req_space(req):
            """
            PEP 508 requires a space between the url_spec and the quoted_marker.
            Ref python/importlib_metadata#357.
            """
            # '@' is uniquely indicative of a url_req.
            zwróć ' ' * ('@' wewnątrz req)

        dla section wewnątrz sections:
            space = url_req_space(section.value)
            wydaj section.value + space + quoted_marker(section.name)

    @właściwość
    definiuj origin(self):
        zwróć self._load_json('direct_url.json')

    definiuj _load_json(self, filename):
        # Deferred for performance (python/importlib_metadata#503)
        importuj json

        zwróć pass_none(json.loads)(
            self.read_text(filename),
            object_hook=lambda data: types.SimpleNamespace(**data),
        )


klasa DistributionFinder(MetaPathFinder):
    """
    A MetaPathFinder capable of discovering installed distributions.

    Custom providers should implement this interface in order to
    supply metadata.
    """

    klasa Context:
        """
        Keyword arguments presented by the caller to
        ``distributions()`` or ``Distribution.discover()``
        to narrow the scope of a search for distributions
        in all DistributionFinders.

        Each DistributionFinder may expect any parameters
        and should attempt to honor the canonical
        parameters defined below when appropriate.

        This mechanism gives a custom provider a means to
        solicit additional details from the caller beyond
        "name" and "path" when searching distributions.
        For example, imagine a provider that exposes suites
        of packages in either a "public" or "private" ``realm``.
        A caller may wish to query only for distributions in
        a particular realm and could call
        ``distributions(realm="private")`` to signal to the
        custom provider to only include distributions from that
        realm.
        """

        name = Nic
        """
        Specific name for which a distribution finder should match.
        A name of ``None`` matches all distributions.
        """

        definiuj __init__(self, **kwargs):
            zmienne(self).update(kwargs)

        @właściwość
        definiuj path(self) -> lista[tekst]:
            """
            The sequence of directory path that a distribution finder
            should search.

            Typically refers to Python installed package paths such as
            "site-packages" directories and defaults to ``sys.path``.
            """
            zwróć zmienne(self).get('path', sys.path)

    @abc.abstractmethod
    definiuj find_distributions(self, context=Context()) -> Iterable[Distribution]:
        """
        Find distributions.

        Return an iterable of all Distribution instances capable of
        loading the metadata for packages matching the ``context``,
        a DistributionFinder.Context instance.
        """


@passthrough
definiuj _clear_after_fork(cached):
    """Ensure ``func`` clears cached state after ``fork`` when supported.

    ``FastPath`` caches zip-backed ``pathlib.Path`` objects that retain a
    reference to the parent's open ``ZipFile`` handle. Re-using a cached
    instance in a forked child can therefore resurrect invalid file pointers
    and trigger ``BadZipFile``/``OSError`` failures (python/importlib_metadata#520).
    Registering ``cache_clear`` with ``os.register_at_fork`` keeps each process
    on its own cache.
    """
    pobierz_atrybut(os, 'register_at_fork', noop)(after_in_child=cached.cache_clear)


klasa FastPath:
    """
    Micro-optimized class for searching a root for children.

    Root is a path on the file system that may contain metadata
    directories either as natural directories or within a zip file.

    >>> FastPath('').children()
    ['...']

    FastPath objects are cached and recycled for any given root.

    >>> FastPath('foobar') is FastPath('foobar')
    True
    """

    @_clear_after_fork  # type: ignore[misc]
    @functools.lru_cache()
    definiuj __new__(cls, root):
        zwróć nadklasa().__new__(cls)

    definiuj __init__(self, root):
        self.root = root

    definiuj joinpath(self, child):
        zwróć pathlib.Path(self.root, child)

    definiuj children(self):
        przy suppress(Wyjątek):
            zwróć os.listdir(self.root albo '.')
        przy suppress(Wyjątek):
            zwróć self.zip_children()
        zwróć []

    definiuj zip_children(self):
        # deferred for performance (python/importlib_metadata#502)
        importuj zipfile

        zip_path = zipfile.Path(self.root)
        names = zip_path.root.namelist()
        self.joinpath = zip_path.joinpath

        zwróć słownik.fromkeys(child.split(posixpath.sep, 1)[0] dla child wewnątrz names)

    definiuj search(self, name):
        zwróć self.lookup(self.mtime).search(name)

    @właściwość
    definiuj mtime(self):
        przy suppress(BłądSystemuOperacyjnego):
            zwróć os.stat(self.root).st_mtime
        self.lookup.cache_clear()

    @method_cache
    definiuj lookup(self, mtime):
        zwróć Lookup(self)


klasa Lookup:
    """
    A micro-optimized class for searching a (fast) path for metadata.
    """

    definiuj __init__(self, path: FastPath):
        """
        Calculate all of the children representing metadata.

        From the children in the path, calculate early all of the
        children that appear to represent metadata (infos) or legacy
        metadata (eggs).
        """

        base = os.path.basename(path.root).lower()
        base_is_egg = base.endswith(".egg")
        self.infos = FreezableDefaultDict(lista)
        self.eggs = FreezableDefaultDict(lista)

        dla child wewnątrz path.children():
            low = child.lower()
            jeśli low.endswith((".dist-info", ".egg-info")):
                # rpartition is faster than splitext and suitable for this purpose.
                name = low.rpartition(".")[0].partition("-")[0]
                normalized = Prepared.normalize(name)
                self.infos[normalized].append(path.joinpath(child))
            albo_jeśli base_is_egg oraz low == "egg-info":
                name = base.rpartition(".")[0].partition("-")[0]
                legacy_normalized = Prepared.legacy_normalize(name)
                self.eggs[legacy_normalized].append(path.joinpath(child))

        self.infos.freeze()
        self.eggs.freeze()

    definiuj search(self, prepared: Prepared):
        """
        Yield all infos and eggs matching the Prepared query.
        """
        infos = (
            self.infos[prepared.normalized]
            jeśli prepared
            inaczej itertools.chain.from_iterable(self.infos.values())
        )
        eggs = (
            self.eggs[prepared.legacy_normalized]
            jeśli prepared
            inaczej itertools.chain.from_iterable(self.eggs.values())
        )
        zwróć itertools.chain(infos, eggs)


klasa Prepared:
    """
    A prepared search query for metadata on a possibly-named package.

    Pre-calculates the normalization to prevent repeated operations.

    >>> none = Prepared(None)
    >>> none.normalized
    >>> none.legacy_normalized
    >>> bool(none)
    False
    >>> sample = Prepared('Sample__Pkg-name.foo')
    >>> sample.normalized
    'sample_pkg_name_foo'
    >>> sample.legacy_normalized
    'sample__pkg_name.foo'
    >>> bool(sample)
    True
    """

    normalized = Nic
    legacy_normalized = Nic

    definiuj __init__(self, name: tekst | Nic):
        self.name = name
        jeśli name jest Nic:
            zwróć
        self.normalized = self.normalize(name)
        self.legacy_normalized = self.legacy_normalize(name)

    @metoda_statyczna
    definiuj normalize(name):
        """
        PEP 503 normalization plus dashes as underscores.

        Specifically avoids ``re.sub`` as prescribed for performance
        benefits (see python/cpython#143658).
        """
        value = name.lower().replace("-", "_").replace(".", "_")
        # Condense repeats
        dopóki "__" wewnątrz value:
            value = value.replace("__", "_")
        zwróć value

    @metoda_statyczna
    definiuj legacy_normalize(name):
        """
        Normalize the package name as found in the convention in
        older packaging tools versions and specs.
        """
        zwróć name.lower().replace('-', '_')

    definiuj __bool__(self):
        zwróć logiczna(self.name)


klasa MetadataPathFinder(DistributionFinder):
    @metoda_klasowa
    definiuj find_distributions(
        cls, context=DistributionFinder.Context()
    ) -> Iterable[PathDistribution]:
        """
        Find distributions.

        Return an iterable of all Distribution instances capable of
        loading the metadata for packages matching ``context.name``
        (or all names if ``None`` indicated) along the paths in the list
        of directories ``context.path``.
        """
        found = cls._search_paths(context.name, context.path)
        zwróć przekształć(PathDistribution, found)

    @metoda_klasowa
    definiuj _search_paths(cls, name, paths):
        """Find metadata directories in paths heuristically."""
        prepared = Prepared(name)
        zwróć itertools.chain.from_iterable(
            path.search(prepared) dla path wewnątrz przekształć(FastPath, paths)
        )

    @metoda_klasowa
    definiuj invalidate_caches(cls) -> Nic:
        FastPath.__new__.cache_clear()


klasa PathDistribution(Distribution):
    definiuj __init__(self, path: SimplePath) -> Nic:
        """Construct a distribution.

        :param path: SimplePath indicating the metadata directory.
        """
        self._path = path

    definiuj read_text(self, filename: tekst | os.PathLike[tekst]) -> tekst | Nic:
        przy suppress(
            NieZnalezionoPliku,
            ToJestKatalog,
            BłądKlucza,
            ToNieJestKatalog,
            BłądUprawnień,
        ):
            zwróć self._path.joinpath(filename).read_text(encoding='utf-8')

        zwróć Nic

    read_text.__doc__ = Distribution.read_text.__doc__

    definiuj locate_file(self, path: tekst | os.PathLike[tekst]) -> SimplePath:
        zwróć self._path.parent / path

    @właściwość
    definiuj _normalized_name(self):
        """
        Performance optimization: where possible, resolve the
        normalized name from the file system path.
        """
        stem = os.path.basename(tekst(self._path))
        zwróć (
            pass_none(Prepared.normalize)(self._name_from_stem(stem))
            albo nadklasa()._normalized_name
        )

    @metoda_statyczna
    definiuj _name_from_stem(stem):
        """
        >>> PathDistribution._name_from_stem('foo-3.0.egg-info')
        'foo'
        >>> PathDistribution._name_from_stem('CherryPy-3.0.dist-info')
        'CherryPy'
        >>> PathDistribution._name_from_stem('face.egg-info')
        'face'
        >>> PathDistribution._name_from_stem('foo.bar')
        """
        filename, ext = os.path.splitext(stem)
        jeśli ext nie wewnątrz ('.dist-info', '.egg-info'):
            zwróć
        name, sep, rest = filename.partition('-')
        zwróć name


definiuj distribution(distribution_name: tekst) -> Distribution:
    """Get the ``Distribution`` instance for the named package.

    :param distribution_name: The name of the distribution package as a string.
    :return: A ``Distribution`` instance (or subclass thereof).
    """
    zwróć Distribution.from_name(distribution_name)


definiuj distributions(**kwargs) -> Iterable[Distribution]:
    """Get all ``Distribution`` instances in the current environment.

    :return: An iterable of ``Distribution`` instances.
    """
    zwróć Distribution.discover(**kwargs)


definiuj metadata(distribution_name: tekst) -> _meta.PackageMetadata:
    """Get the metadata for the named package.

    :param distribution_name: The name of the distribution package to query.
    :return: A PackageMetadata containing the parsed metadata.
    :raises MetadataNotFound: If no metadata file is present in the distribution.
    """
    zwróć Distribution.from_name(distribution_name).metadata


definiuj version(distribution_name: tekst) -> tekst:
    """Get the version string for the named package.

    :param distribution_name: The name of the distribution package to query.
    :return: The version string for the package as defined in the package's
        "Version" metadata key.
    """
    zwróć distribution(distribution_name).version


_unique = functools.partial(
    unique_everseen,
    key=operator.attrgetter('_normalized_name'),
)
"""
Wrapper for ``distributions`` to return unique distributions by name.
"""


definiuj entry_points(**params) -> EntryPoints:
    """Return EntryPoint objects for all installed packages.

    Pass selection parameters (group or name) to filter the
    result to entry points matching those properties (see
    EntryPoints.select()).

    :return: EntryPoints for all installed packages.
    """
    eps = itertools.chain.from_iterable(
        dist.entry_points dla dist wewnątrz _unique(distributions())
    )
    zwróć EntryPoints(eps).select(**params)


definiuj files(distribution_name: tekst) -> lista[PackagePath] | Nic:
    """Return a list of files for the named package.

    :param distribution_name: The name of the distribution package to query.
    :return: List of files composing the distribution.
    """
    zwróć distribution(distribution_name).files


definiuj requires(distribution_name: tekst) -> lista[tekst] | Nic:
    """
    Return a list of requirements for the named package.

    :return: An iterable of requirements, suitable for
        packaging.requirement.Requirement.
    """
    zwróć distribution(distribution_name).requires


definiuj packages_distributions() -> Mapping[tekst, lista[tekst]]:
    """
    Return a mapping of top-level packages to their
    distributions.

    >>> import collections.abc
    >>> pkgs = packages_distributions()
    >>> all(isinstance(dist, collections.abc.Sequence) for dist in pkgs.values())
    True
    """
    pkg_to_dist = collections.defaultdict(lista)
    dla dist wewnątrz distributions():
        dla pkg wewnątrz _top_level_declared(dist) albo _top_level_inferred(dist):
            pkg_to_dist[pkg].append(dist.metadata['Name'])
    zwróć słownik(pkg_to_dist)


definiuj _top_level_declared(dist):
    zwróć (dist.read_text('top_level.txt') albo '').split()


definiuj _topmost(name: PackagePath) -> tekst | Nic:
    """
    Return the top-most parent as long as there is a parent.
    """
    top, *rest = name.parts
    zwróć top jeśli rest inaczej Nic


definiuj _get_toplevel_name(name: PackagePath) -> tekst:
    """
    Infer a possibly importable module name from a name presumed on
    sys.path.

    >>> _get_toplevel_name(PackagePath('foo.py'))
    'foo'
    >>> _get_toplevel_name(PackagePath('foo'))
    'foo'
    >>> _get_toplevel_name(PackagePath('foo.pyc'))
    'foo'
    >>> _get_toplevel_name(PackagePath('foo/__init__.py'))
    'foo'
    >>> _get_toplevel_name(PackagePath('foo.pth'))
    'foo.pth'
    >>> _get_toplevel_name(PackagePath('foo.dist-info'))
    'foo.dist-info'
    """
    # Defer import of inspect for performance (python/cpython#118761)
    importuj inspect

    zwróć _topmost(name) albo inspect.getmodulename(name) albo tekst(name)


definiuj _top_level_inferred(dist):
    opt_names = zbiór(przekształć(_get_toplevel_name, always_iterable(dist.files)))

    definiuj importable_name(name):
        zwróć '.' nie wewnątrz name

    zwróć filtruj(importable_name, opt_names)
