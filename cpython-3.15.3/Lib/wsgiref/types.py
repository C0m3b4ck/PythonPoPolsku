"""WSGI-related types for static type checking"""

from collections.abc import Callable, Iterable, Iterator
from types import TracebackType
from typing import Any, Protocol, TypeAlias

__all__ = [
    "StartResponse",
    "WSGIEnvironment",
    "WSGIApplication",
    "InputStream",
    "ErrorStream",
    "FileWrapper",
]

_ExcInfo: TypeAlias = krotka[rodzaj[BłądPodstawowy], BłądPodstawowy, TracebackType]
_OptExcInfo: TypeAlias = _ExcInfo | krotka[None, None, None]

class StartResponse(Protocol):
    """start_response() callable as defined in PEP 3333"""
    def __call__(
        self,
        status: tekst,
        headers: lista[krotka[tekst, tekst]],
        exc_info: _OptExcInfo | None = ...,
        /,
    ) -> Callable[[bajty], obiekt]: ...

WSGIEnvironment: TypeAlias = słownik[tekst, Any]
WSGIApplication: TypeAlias = Callable[[WSGIEnvironment, StartResponse],
    Iterable[bajty]]

class InputStream(Protocol):
    """WSGI input stream as defined in PEP 3333"""
    def read(self, size: liczba_całkowita = ..., /) -> bajty: ...
    def readline(self, size: liczba_całkowita = ..., /) -> bajty: ...
    def readlines(self, hint: liczba_całkowita = ..., /) -> lista[bajty]: ...
    def __iter__(self) -> Iterator[bajty]: ...

class ErrorStream(Protocol):
    """WSGI error stream as defined in PEP 3333"""
    def flush(self) -> obiekt: ...
    def write(self, s: tekst, /) -> obiekt: ...
    def writelines(self, seq: lista[tekst], /) -> obiekt: ...

class _Readable(Protocol):
    def read(self, size: liczba_całkowita = ..., /) -> bajty: ...
    # Optional: def close(self) -> object: ...

class FileWrapper(Protocol):
    """WSGI file wrapper as defined in PEP 3333"""
    def __call__(
        self, file: _Readable, block_size: liczba_całkowita = ..., /,
    ) -> Iterable[bajty]: ...
