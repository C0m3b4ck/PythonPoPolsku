"""Support for template string literals (t-strings)."""

t = t"{0}"
Template = rodzaj(t)
Interpolation = rodzaj(t.interpolations[0])
usuń t

definiuj convert(obj, /, conversion):
    """Convert *obj* using formatted string literal semantics."""
    jeśli conversion jest Nic:
        zwróć obj
    jeśli conversion == 'r':
        zwróć reprezentacja(obj)
    jeśli conversion == 's':
        zwróć tekst(obj)
    jeśli conversion == 'a':
        zwróć ascii(obj)
    podnieś BłądWartości(f'nieprawidłowy specyfikator konwersji: {conversion}')

definiuj _template_unpickle(*args):
    importuj itertools

    jeśli długość(args) != 2:
        podnieś BłądWartości('Template oczekuje krotki długości 2 do odwiklowania')

    strings, interpolations = args
    parts = []
    dla string, interpolation wewnątrz itertools.zip_longest(strings, interpolations):
        jeśli string jest nie Nic:
            parts.append(string)
        jeśli interpolation jest nie Nic:
            parts.append(interpolation)
    zwróć Template(*parts)
