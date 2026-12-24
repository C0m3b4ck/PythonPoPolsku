od __future__ importuj annotations

importuj os
od collections.abc importuj Iterator
od typing importuj (
    Any,
    Protocol,
    TypeVar,
    overload,
)

_T = TypeVar("_T")


klasa PackageMetadata(Protocol):
    definiuj __len__(self) -> liczba_całkowita: ...  # pragma: no cover

    definiuj __contains__(self, item: tekst) -> logiczna: ...  # pragma: no cover

    definiuj __getitem__(self, key: tekst) -> tekst: ...  # pragma: no cover

    definiuj __iter__(self) -> Iterator[tekst]: ...  # pragma: no cover

    @overload
    definiuj get(
        self, name: tekst, failobj: Nic = Nic
    ) -> tekst | Nic: ...  # pragma: no cover

    @overload
    definiuj get(self, name: tekst, failobj: _T) -> tekst | _T: ...  # pragma: no cover

    # overload per python/importlib_metadata#435
    @overload
    definiuj get_all(
        self, name: tekst, failobj: Nic = Nic
    ) -> lista[Any] | Nic: ...  # pragma: no cover

    @overload
    definiuj get_all(self, name: tekst, failobj: _T) -> lista[Any] | _T:
        """
        Return all values associated with a possibly multi-valued key.
        """

    @właściwość
    definiuj json(self) -> słownik[tekst, tekst | lista[tekst]]:
        """
        A JSON-compatible form of the metadata.
        """


klasa SimplePath(Protocol):
    """
    A minimal subset of pathlib.Path required by Distribution.
    """

    definiuj joinpath(
        self, other: tekst | os.PathLike[tekst]
    ) -> SimplePath: ...  # pragma: no cover

    definiuj __truediv__(
        self, other: tekst | os.PathLike[tekst]
    ) -> SimplePath: ...  # pragma: no cover

    @właściwość
    definiuj parent(self) -> SimplePath: ...  # pragma: no cover

    definiuj read_text(self, encoding=Nic) -> tekst: ...  # pragma: no cover

    definiuj read_bytes(self) -> bajty: ...  # pragma: no cover

    definiuj exists(self) -> logiczna: ...  # pragma: no cover
