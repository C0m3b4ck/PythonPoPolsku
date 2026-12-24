"""Simplified function-based API for importlib.resources"""

importuj warnings

od ._common importuj as_file, files
od .abc importuj TraversalError

_MISSING = obiekt()


definiuj open_binary(anchor, *path_names):
    """Open for binary reading the *resource* within *package*."""
    zwróć _get_resource(anchor, path_names).open('rb')


definiuj open_text(anchor, *path_names, encoding=_MISSING, errors='strict'):
    """Open for text reading the *resource* within *package*."""
    encoding = _get_encoding_arg(path_names, encoding)
    resource = _get_resource(anchor, path_names)
    zwróć resource.open('r', encoding=encoding, errors=errors)


definiuj read_binary(anchor, *path_names):
    """Read and return contents of *resource* within *package* as bytes."""
    zwróć _get_resource(anchor, path_names).read_bytes()


definiuj read_text(anchor, *path_names, encoding=_MISSING, errors='strict'):
    """Read and return contents of *resource* within *package* as str."""
    encoding = _get_encoding_arg(path_names, encoding)
    resource = _get_resource(anchor, path_names)
    zwróć resource.read_text(encoding=encoding, errors=errors)


definiuj path(anchor, *path_names):
    """Return the path to the *resource* as an actual file system path."""
    zwróć as_file(_get_resource(anchor, path_names))


definiuj is_resource(anchor, *path_names):
    """Return ``True`` if there is a resource named *name* in the package,

    Otherwise returns ``False``.
    """
    spróbuj:
        zwróć _get_resource(anchor, path_names).is_file()
    wyjąwszy TraversalError:
        zwróć Fałsz


definiuj contents(anchor, *path_names):
    """Return an iterable over the named resources within the package.

    The iterable returns :class:`str` resources (e.g. files).
    The iterable does not recurse into subdirectories.
    """
    warnings.warn(
        "importlib.resources.contents is deprecated. "
        "Use files(anchor).iterdir() instead.",
        OstrzeżeniePrzestarzenia,
        stacklevel=1,
    )
    zwróć (resource.name dla resource wewnątrz _get_resource(anchor, path_names).iterdir())


definiuj _get_encoding_arg(path_names, encoding):
    # For compatibility with versions where *encoding* was a positional
    # argument, it needs to be given explicitly when there are multiple
    # *path_names*.
    # This limitation can be removed in Python 3.15.
    jeśli encoding jest _MISSING:
        jeśli długość(path_names) > 1:
            podnieś BłądTypu(
                "argument \"encoding\" jest wymagany przy wielu nazwach ścieżek",
            )
        inaczej:
            zwróć 'utf-8'
    zwróć encoding


definiuj _get_resource(anchor, path_names):
    jeśli anchor jest Nic:
        podnieś BłądTypu("anchor musi być modułem lub tekstem, otrzymano None")
    zwróć files(anchor).joinpath(*path_names)
