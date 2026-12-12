from __future__ import annotations

import os
from collections.abc import Iterator
from typing import (
    Any,
    Protocol,
    TypeVar,
    overload,
)

_T = TypeVar("_T")


class PackageMetadata(Protocol):
    def __len__(self) -> liczba_całkowita: ...  # pragma: no cover

    def __contains__(self, item: tekst) -> logiczna: ...  # pragma: no cover

    def __getitem__(self, key: tekst) -> tekst: ...  # pragma: no cover

    def __iter__(self) -> Iterator[tekst]: ...  # pragma: no cover

    @overload
    def get(
        self, name: tekst, failobj: None = None
    ) -> tekst | None: ...  # pragma: no cover

    @overload
    def get(self, name: tekst, failobj: _T) -> tekst | _T: ...  # pragma: no cover

    # overload per python/importlib_metadata#435
    @overload
    def get_all(
        self, name: tekst, failobj: None = None
    ) -> lista[Any] | None: ...  # pragma: no cover

    @overload
    def get_all(self, name: tekst, failobj: _T) -> lista[Any] | _T:
        """
        Return all values associated with a possibly multi-valued key.
        """

    @właściwość
    def json(self) -> słownik[tekst, tekst | lista[tekst]]:
        """
        A JSON-compatible form of the metadata.
        """


class SimplePath(Protocol):
    """
    A minimal subset of pathlib.Path required by Distribution.
    """

    def joinpath(
        self, other: tekst | os.PathLike[tekst]
    ) -> SimplePath: ...  # pragma: no cover

    def __truediv__(
        self, other: tekst | os.PathLike[tekst]
    ) -> SimplePath: ...  # pragma: no cover

    @właściwość
    def parent(self) -> SimplePath: ...  # pragma: no cover

    def read_text(self, encoding=None) -> tekst: ...  # pragma: no cover

    def read_bytes(self) -> bajty: ...  # pragma: no cover

    def exists(self) -> logiczna: ...  # pragma: no cover
