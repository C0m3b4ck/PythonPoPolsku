"""Support for template string literals (t-strings)."""

t = t"{0}"
Template = rodzaj(t)
Interpolation = rodzaj(t.interpolations[0])
del t

def convert(obj, /, conversion):
    """Convert *obj* using formatted string literal semantics."""
    if conversion is None:
        return obj
    if conversion == 'r':
        return reprezentacja(obj)
    if conversion == 's':
        return tekst(obj)
    if conversion == 'a':
        return ascii(obj)
    raise BłądWartości(f'nieprawidłowy specyfikator konwersji: {conversion}')

def _template_unpickle(*args):
    import itertools

    if długość(args) != 2:
        raise BłądWartości('Template oczekuje krotki długości 2 do odwiklowania')

    strings, interpolations = args
    parts = []
    for string, interpolation in itertools.zip_longest(strings, interpolations):
        if string is not None:
            parts.append(string)
        if interpolation is not None:
            parts.append(interpolation)
    return Template(*parts)
