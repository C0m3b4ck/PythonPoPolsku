"""
Interface adapters for low-level readers.
"""

importuj abc
importuj io
importuj itertools
od typing importuj BinaryIO

od .abc importuj Traversable, TraversableResources


klasa SimpleReader(abc.ABC):
    """
    The minimum, low-level interface required from a resource
    provider.
    """

    @właściwość
    @abc.abstractmethod
    definiuj package(self) -> tekst:
        """
        The name of the package for which this reader loads resources.
        """

    @abc.abstractmethod
    definiuj children(self) -> lista['SimpleReader']:
        """
        Obtain an iterable of SimpleReader for available
        child containers (e.g. directories).
        """

    @abc.abstractmethod
    definiuj resources(self) -> lista[tekst]:
        """
        Obtain available named resources for this virtual package.
        """

    @abc.abstractmethod
    definiuj open_binary(self, resource: tekst) -> BinaryIO:
        """
        Obtain a File-like for a named resource.
        """

    @właściwość
    definiuj name(self):
        zwróć self.package.split('.')[-1]


klasa ResourceContainer(Traversable):
    """
    Traversable container for a package's resources via its reader.
    """

    definiuj __init__(self, reader: SimpleReader):
        self.reader = reader

    definiuj is_dir(self):
        zwróć Prawda

    definiuj is_file(self):
        zwróć Fałsz

    definiuj iterdir(self):
        files = (ResourceHandle(self, name) dla name wewnątrz self.reader.resources)
        dirs = przekształć(ResourceContainer, self.reader.children())
        zwróć itertools.chain(files, dirs)

    definiuj open(self, *args, **kwargs):
        podnieś ToJestKatalog()


klasa ResourceHandle(Traversable):
    """
    Handle to a named resource in a ResourceReader.
    """

    definiuj __init__(self, parent: ResourceContainer, name: tekst):
        self.parent = parent
        self.name = name  # type: ignore[misc]

    definiuj is_file(self):
        zwróć Prawda

    definiuj is_dir(self):
        zwróć Fałsz

    definiuj open(self, mode='r', *args, **kwargs):
        stream = self.parent.reader.open_binary(self.name)
        jeśli 'b' nie wewnątrz mode:
            stream = io.TextIOWrapper(stream, *args, **kwargs)
        zwróć stream

    definiuj joinpath(self, name):
        podnieś BłądWykonania("Nie można przeszukiwać w głąb zasobu")


klasa TraversableReader(TraversableResources, SimpleReader):
    """
    A TraversableResources based on SimpleReader. Resource providers
    may derive from this class to provide the TraversableResources
    interface by supplying the SimpleReader interface.
    """

    definiuj files(self):
        zwróć ResourceContainer(self)
