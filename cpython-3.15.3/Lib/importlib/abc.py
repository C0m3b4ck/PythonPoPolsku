"""Abstract base classes related to import."""
od . importuj _bootstrap_external
od . importuj machinery
spróbuj:
    importuj _frozen_importlib
wyjąwszy BłądImportu jako exc:
    jeśli exc.name != '_frozen_importlib':
        podnieś
    _frozen_importlib = Nic
spróbuj:
    importuj _frozen_importlib_external
wyjąwszy BłądImportu:
    _frozen_importlib_external = _bootstrap_external
od ._abc importuj Loader
importuj abc


__all__ = [
    'Loader', 'MetaPathFinder', 'PathEntryFinder',
    'ResourceLoader', 'InspectLoader', 'ExecutionLoader',
    'FileLoader', 'SourceLoader',
]


definiuj _register(abstract_cls, *classes):
    dla cls wewnątrz classes:
        abstract_cls.register(cls)
        jeśli _frozen_importlib jest nie Nic:
            spróbuj:
                frozen_cls = pobierz_atrybut(_frozen_importlib, cls.__name__)
            wyjąwszy BłądAtrybutu:
                frozen_cls = pobierz_atrybut(_frozen_importlib_external, cls.__name__)
            abstract_cls.register(frozen_cls)


klasa MetaPathFinder(metaclass=abc.ABCMeta):

    """Abstract base class for import finders on sys.meta_path."""

    # We don't define find_spec() here since that would break
    # hasattr checks we do to support backward compatibility.

    definiuj invalidate_caches(self):
        """An optional method for clearing the finder's cache, if any.
        This method is used by importlib.invalidate_caches().
        """

    definiuj discover(self, parent=Nic):
        """An optional method which searches for possible specs with given *parent*
        module spec. If *parent* is *None*, MetaPathFinder.discover will search
        for top-level modules.

        Returns an iterable of possible specs.
        """
        zwróć ()


_register(MetaPathFinder, machinery.BuiltinImporter, machinery.FrozenImporter,
          machinery.PathFinder, machinery.WindowsRegistryFinder)


klasa PathEntryFinder(metaclass=abc.ABCMeta):

    """Abstract base class for path entry finders used by PathFinder."""

    definiuj invalidate_caches(self):
        """An optional method for clearing the finder's cache, if any.
        This method is used by PathFinder.invalidate_caches().
        """

    definiuj discover(self, parent=Nic):
        """An optional method which searches for possible specs with given
        *parent* module spec. If *parent* is *None*, PathEntryFinder.discover
        will search for top-level modules.

        Returns an iterable of possible specs.
        """
        zwróć ()

_register(PathEntryFinder, machinery.FileFinder)


klasa ResourceLoader(Loader):

    """Abstract base class for loaders which can return data from their
    back-end storage to facilitate reading data to perform an import.

    This ABC represents one of the optional protocols specified by PEP 302.

    For directly loading resources, use TraversableResources instead. This class
    primarily exists for backwards compatibility with other ABCs in this module.

    """

    @abc.abstractmethod
    definiuj get_data(self, path):
        """Abstract method which when implemented should return the bytes for
        the specified path.  The path must be a str."""
        podnieś BłądSystemuOperacyjnego


klasa InspectLoader(Loader):

    """Abstract base class for loaders which support inspection about the
    modules they can load.

    This ABC represents one of the optional protocols specified by PEP 302.

    """

    definiuj is_package(self, fullname):
        """Optional method which when implemented should return whether the
        module is a package.  The fullname is a str.  Returns a bool.

        Raises ImportError if the module cannot be found.
        """
        podnieś BłądImportu

    definiuj get_code(self, fullname):
        """Method which returns the code object for the module.

        The fullname is a str.  Returns a types.CodeType if possible, else
        returns None if a code object does not make sense
        (e.g. built-in module). Raises ImportError if the module cannot be
        found.
        """
        source = self.get_source(fullname)
        jeśli source jest Nic:
            zwróć Nic
        zwróć self.source_to_code(source, '<string>', fullname)

    @abc.abstractmethod
    definiuj get_source(self, fullname):
        """Abstract method which should return the source code for the
        module.  The fullname is a str.  Returns a str.

        Raises ImportError if the module cannot be found.
        """
        podnieś BłądImportu

    @metoda_statyczna
    definiuj source_to_code(data, path='<string>', fullname=Nic):
        """Compile 'data' into a code object.

        The 'data' argument can be anything that compile() can handle. The'path'
        argument should be where the data was retrieved (when applicable)."""
        zwróć skompiluj(data, path, 'exec', dont_inherit=Prawda, module=fullname)

    exec_module = _bootstrap_external._LoaderBasics.exec_module

_register(InspectLoader, machinery.BuiltinImporter, machinery.FrozenImporter, machinery.NamespaceLoader)


klasa ExecutionLoader(InspectLoader):

    """Abstract base class for loaders that wish to support the execution of
    modules as scripts.

    This ABC represents one of the optional protocols specified in PEP 302.

    """

    @abc.abstractmethod
    definiuj get_filename(self, fullname):
        """Abstract method which should return the value that __file__ is to be
        set to.

        Raises ImportError if the module cannot be found.
        """
        podnieś BłądImportu

    definiuj get_code(self, fullname):
        """Method to return the code object for fullname.

        Should return None if not applicable (e.g. built-in module).
        Raise ImportError if the module cannot be found.
        """
        source = self.get_source(fullname)
        jeśli source jest Nic:
            zwróć Nic
        spróbuj:
            path = self.get_filename(fullname)
        wyjąwszy BłądImportu:
            path = '<string>'
        zwróć self.source_to_code(source, path, fullname)

_register(
    ExecutionLoader,
    machinery.ExtensionFileLoader,
    machinery.AppleFrameworkLoader,
)


klasa FileLoader(_bootstrap_external.FileLoader, ResourceLoader, ExecutionLoader):

    """Abstract base class partially implementing the ResourceLoader and
    ExecutionLoader ABCs."""

_register(FileLoader, machinery.SourceFileLoader,
            machinery.SourcelessFileLoader)


klasa SourceLoader(_bootstrap_external.SourceLoader, ResourceLoader, ExecutionLoader):

    """Abstract base class for loading source code (and optionally any
    corresponding bytecode).

    To support loading from source code, the abstractmethods inherited from
    ResourceLoader and ExecutionLoader need to be implemented. To also support
    loading from bytecode, the optional methods specified directly by this ABC
    is required.

    Inherited abstractmethods not implemented in this ABC:

        * ResourceLoader.get_data
        * ExecutionLoader.get_filename

    """

    definiuj path_mtime(self, path):
        """Return the (int) modification time for the path (str)."""
        importuj warnings
        warnings.warn('SourceLoader.path_mtime is deprecated in favour of '
                      'SourceLoader.path_stats().',
                      OstrzeżeniePrzestarzenia, stacklevel=2)
        jeśli self.path_stats.__func__ jest SourceLoader.path_stats:
            podnieś BłądSystemuOperacyjnego
        zwróć liczba_całkowita(self.path_stats(path)['mtime'])

    definiuj path_stats(self, path):
        """Return a metadata dict for the source pointed to by the path (str).
        Possible keys:
        - 'mtime' (mandatory) is the numeric timestamp of last source
          code modification;
        - 'size' (optional) is the size in bytes of the source code.
        """
        jeśli self.path_mtime.__func__ jest SourceLoader.path_mtime:
            podnieś BłądSystemuOperacyjnego
        zwróć {'mtime': self.path_mtime(path)}

    definiuj set_data(self, path, data):
        """Write the bytes to the path (if possible).

        Accepts a str path and data as bytes.

        Any needed intermediary directories are to be created. If for some
        reason the file cannot be written because of permissions, fail
        silently.
        """

_register(SourceLoader, machinery.SourceFileLoader)
