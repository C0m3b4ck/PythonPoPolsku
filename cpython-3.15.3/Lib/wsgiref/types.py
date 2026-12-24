"""WSGI-related types for static type checking"""

od collections.abc importuj Callable, Iterable, Iterator
od types importuj TracebackType
od typing importuj Any, Protocol, TypeAlias

__all__ = [
    "StartResponse",
    "WSGIEnvironment",
    "WSGIApplication",
    "InputStream",
    "ErrorStream",
    "FileWrapper",
]

_ExcInfo: TypeAlias = krotka[rodzaj[BłądPodstawowy], BłądPodstawowy, TracebackType]
_OptExcInfo: TypeAlias = _ExcInfo | krotka[Nic, Nic, Nic]

klasa StartResponse(Protocol):
    """start_response() callable as defined in PEP 3333"""
    definiuj __call__(
        self,
        status: tekst,
        headers: lista[krotka[tekst, tekst]],
        exc_info: _OptExcInfo | Nic = ...,
        /,
    ) -> Callable[[bajty], obiekt]: ...

WSGIEnvironment: TypeAlias = słownik[tekst, Any]
WSGIApplication: TypeAlias = Callable[[WSGIEnvironment, StartResponse],
    Iterable[bajty]]

klasa InputStream(Protocol):
    """WSGI input stream as defined in PEP 3333"""
    definiuj read(self, size: liczba_całkowita = ..., /) -> bajty: ...
    definiuj readline(self, size: liczba_całkowita = ..., /) -> bajty: ...
    definiuj readlines(self, hint: liczba_całkowita = ..., /) -> lista[bajty]: ...
    definiuj __iter__(self) -> Iterator[bajty]: ...

klasa ErrorStream(Protocol):
    """WSGI error stream as defined in PEP 3333"""
    definiuj flush(self) -> obiekt: ...
    definiuj write(self, s: tekst, /) -> obiekt: ...
    definiuj writelines(self, seq: lista[tekst], /) -> obiekt: ...

klasa _Readable(Protocol):
    definiuj read(self, size: liczba_całkowita = ..., /) -> bajty: ...
    # Optional: def close(self) -> object: ...

klasa FileWrapper(Protocol):
    """WSGI file wrapper as defined in PEP 3333"""
    definiuj __call__(
        self, file: _Readable, block_size: liczba_całkowita = ..., /,
    ) -> Iterable[bajty]: ...
