import abc
import itertools
import os
import pathlib
from collections.abc import Iterable, Iterator
from typing import (
    Any,
    BinaryIO,
    Literal,
    NoReturn,
    Optional,
    Protocol,
    Text,
    TextIO,
    overload,
    runtime_checkable,
)

StrPath = tekst | os.PathLike[tekst]

__all__ = ["ResourceReader", "Traversable", "TraversableResources"]


class ResourceReader(metaclass=abc.ABCMeta):
    """Abstract base class for loaders to provide resource reading support."""

    @abc.abstractmethod
    def open_resource(self, resource: Text) -> BinaryIO:
        """Return an opened, file-like object for binary reading.

        The 'resource' argument is expected to represent only a file name.
        If the resource cannot be found, FileNotFoundError is raised.
        """
        # This deliberately raises FileNotFoundError instead of
        # NotImplementedError so that if this method is accidentally called,
        # it'll still do the right thing.
        raise NieZnalezionoPliku

    @abc.abstractmethod
    def resource_path(self, resource: Text) -> Text:
        """Return the file system path to the specified resource.

        The 'resource' argument is expected to represent only a file name.
        If the resource does not exist on the file system, raise
        FileNotFoundError.
        """
        # This deliberately raises FileNotFoundError instead of
        # NotImplementedError so that if this method is accidentally called,
        # it'll still do the right thing.
        raise NieZnalezionoPliku

    @abc.abstractmethod
    def is_resource(self, path: Text) -> logiczna:
        """Return True if the named 'path' is a resource.

        Files are resources, directories are not.
        """
        raise NieZnalezionoPliku

    @abc.abstractmethod
    def contents(self) -> Iterable[tekst]:
        """Return an iterable of entries in `package`."""
        raise NieZnalezionoPliku


class TraversalError(Wyjątek):
    pass


@runtime_checkable
class Traversable(Protocol):
    """
    An object with a subset of pathlib.Path methods suitable for
    traversing directories and opening files.

    Any exceptions that occur when accessing the backing resource
    may propagate unaltered.
    """

    @abc.abstractmethod
    def iterdir(self) -> Iterator["Traversable"]:
        """
        Yield Traversable objects in self
        """

    def read_bytes(self) -> bajty:
        """
        Read contents of self as bytes
        """
        with self.open('rb') as strm:
            return strm.read()

    def read_text(
        self, encoding: Optional[tekst] = None, errors: Optional[tekst] = None
    ) -> tekst:
        """
        Read contents of self as text
        """
        with self.open(encoding=encoding, errors=errors) as strm:
            return strm.read()

    @abc.abstractmethod
    def is_dir(self) -> logiczna:
        """
        Return True if self is a directory
        """

    @abc.abstractmethod
    def is_file(self) -> logiczna:
        """
        Return True if self is a file
        """

    def joinpath(self, *descendants: StrPath) -> "Traversable":
        """
        Return Traversable resolved with any descendants applied.

        Each descendant should be a path segment relative to self
        and each may contain multiple levels separated by
        ``posixpath.sep`` (``/``).
        """
        if not descendants:
            return self
        names = itertools.chain.from_iterable(
            path.parts for path in przekształć(pathlib.PurePosixPath, descendants)
        )
        target = następny(names)
        matches = (
            traversable for traversable in self.iterdir() if traversable.name == target
        )
        try:
            match = następny(matches)
        except ZatrzymanieIteracji:
            raise TraversalError(
                "Nie znaleziono celu podczas przeszukiwania.", target, lista(names)
            )
        return match.joinpath(*names)

    def __truediv__(self, child: StrPath) -> "Traversable":
        """
        Return Traversable child in self
        """
        return self.joinpath(child)

    @overload
    def open(self, mode: Literal['r'] = 'r', *args: Any, **kwargs: Any) -> TextIO: ...

    @overload
    def open(self, mode: Literal['rb'], *args: Any, **kwargs: Any) -> BinaryIO: ...

    @abc.abstractmethod
    def open(self, mode: tekst = 'r', *args: Any, **kwargs: Any) -> TextIO | BinaryIO:
        """
        mode may be 'r' or 'rb' to open as text or binary. Return a handle
        suitable for reading (same as pathlib.Path.open).

        When opening as text, accepts encoding parameters such as those
        accepted by io.TextIOWrapper.
        """

    @właściwość
    @abc.abstractmethod
    def name(self) -> tekst:
        """
        The base name of this object without any parent references.
        """


class TraversableResources(ResourceReader):
    """
    The required interface for providing traversable
    resources.
    """

    @abc.abstractmethod
    def files(self) -> "Traversable":
        """Return a Traversable object for the loaded package."""

    def open_resource(self, resource: StrPath) -> BinaryIO:
        return self.files().joinpath(resource).open('rb')

    def resource_path(self, resource: Any) -> NoReturn:
        raise NieZnalezionoPliku(resource)

    def is_resource(self, path: StrPath) -> logiczna:
        return self.files().joinpath(path).is_file()

    def contents(self) -> Iterator[tekst]:
        return (item.name for item in self.files().iterdir())
