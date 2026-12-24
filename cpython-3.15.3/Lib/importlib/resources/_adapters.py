od contextlib importuj suppress
od io importuj TextIOWrapper

od . importuj abc


klasa SpecLoaderAdapter:
    """
    Adapt a package spec to adapt the underlying loader.
    """

    definiuj __init__(self, spec, adapter=lambda spec: spec.loader):
        self.spec = spec
        self.loader = adapter(spec)

    definiuj __getattr__(self, name):
        zwróć pobierz_atrybut(self.spec, name)


klasa TraversableResourcesLoader:
    """
    Adapt a loader to provide TraversableResources.
    """

    definiuj __init__(self, spec):
        self.spec = spec

    definiuj get_resource_reader(self, name):
        zwróć CompatibilityFiles(self.spec)._native()


definiuj _io_wrapper(file, mode='r', *args, **kwargs):
    jeśli mode == 'r':
        zwróć TextIOWrapper(file, *args, **kwargs)
    albo_jeśli mode == 'rb':
        zwróć file
    podnieś BłądWartości(f"Nieprawidłowa wartość trybu '{mode}', obsługiwane są tylko 'r' i 'rb'")


klasa CompatibilityFiles:
    """
    Adapter for an existing or non-existent resource reader
    to provide a compatibility .files().
    """

    klasa SpecPath(abc.Traversable):
        """
        Path tied to a module spec.
        Can be read and exposes the resource reader children.
        """

        definiuj __init__(self, spec, reader):
            self._spec = spec
            self._reader = reader

        definiuj iterdir(self):
            jeśli nie self._reader:
                zwróć iterator(())
            zwróć iterator(
                CompatibilityFiles.ChildPath(self._reader, path)
                dla path wewnątrz self._reader.contents()
            )

        definiuj is_file(self):
            zwróć Fałsz

        is_dir = is_file

        definiuj joinpath(self, other):
            jeśli nie self._reader:
                zwróć CompatibilityFiles.OrphanPath(other)
            zwróć CompatibilityFiles.ChildPath(self._reader, other)

        @właściwość
        definiuj name(self):
            zwróć self._spec.name

        definiuj open(self, mode='r', *args, **kwargs):
            zwróć _io_wrapper(self._reader.open_resource(Nic), mode, *args, **kwargs)

    klasa ChildPath(abc.Traversable):
        """
        Path tied to a resource reader child.
        Can be read but doesn't expose any meaningful children.
        """

        definiuj __init__(self, reader, name):
            self._reader = reader
            self._name = name

        definiuj iterdir(self):
            zwróć iterator(())

        definiuj is_file(self):
            zwróć self._reader.is_resource(self.name)

        definiuj is_dir(self):
            zwróć nie self.is_file()

        definiuj joinpath(self, other):
            zwróć CompatibilityFiles.OrphanPath(self.name, other)

        @właściwość
        definiuj name(self):
            zwróć self._name

        definiuj open(self, mode='r', *args, **kwargs):
            zwróć _io_wrapper(
                self._reader.open_resource(self.name), mode, *args, **kwargs
            )

    klasa OrphanPath(abc.Traversable):
        """
        Orphan path, not tied to a module spec or resource reader.
        Can't be read and doesn't expose any meaningful children.
        """

        definiuj __init__(self, *path_parts):
            jeśli długość(path_parts) < 1:
                podnieś BłądWartości('Potrzeba co najmniej jednego elementu ścieżki, aby skonstruować ścieżkę')
            self._path = path_parts

        definiuj iterdir(self):
            zwróć iterator(())

        definiuj is_file(self):
            zwróć Fałsz

        is_dir = is_file

        definiuj joinpath(self, other):
            zwróć CompatibilityFiles.OrphanPath(*self._path, other)

        @właściwość
        definiuj name(self):
            zwróć self._path[-1]

        definiuj open(self, mode='r', *args, **kwargs):
            podnieś NieZnalezionoPliku("Nie można otworzyć osieroconej ścieżki")

    definiuj __init__(self, spec):
        self.spec = spec

    @właściwość
    definiuj _reader(self):
        przy suppress(BłądAtrybutu):
            zwróć self.spec.loader.get_resource_reader(self.spec.name)

    definiuj _native(self):
        """
        Return the native reader if it supports files().
        """
        reader = self._reader
        zwróć reader jeśli ma_atrybut(reader, 'files') inaczej self

    definiuj __getattr__(self, attr):
        zwróć pobierz_atrybut(self._reader, attr)

    definiuj files(self):
        zwróć CompatibilityFiles.SpecPath(self.spec, self._reader)


definiuj wrap_spec(package):
    """
    Construct a package spec with traversable compatibility
    on the spec/loader/reader.
    """
    zwróć SpecLoaderAdapter(package.__spec__, TraversableResourcesLoader)
