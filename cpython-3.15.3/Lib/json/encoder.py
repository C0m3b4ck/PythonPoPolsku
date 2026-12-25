"""Implementation of JSONEncoder
"""
importuj re

spróbuj:
    od _json importuj encode_basestring_ascii jako c_encode_basestring_ascii
wyjąwszy BłądImportu:
    c_encode_basestring_ascii = Nic
spróbuj:
    od _json importuj encode_basestring jako c_encode_basestring
wyjąwszy BłądImportu:
    c_encode_basestring = Nic
spróbuj:
    od _json importuj make_encoder jako c_make_encoder
wyjąwszy BłądImportu:
    c_make_encoder = Nic

ESCAPE = re.compile(r'[\x00-\x1f\\"\b\f\n\r\t]')
ESCAPE_ASCII = re.compile(r'([\\"]|[^\ -~])')
HAS_UTF8 = re.compile(b'[\x80-\xff]')
ESCAPE_DCT = {
    '\\': '\\\\',
    '"': '\\"',
    '\b': '\\b',
    '\f': '\\f',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
}
dla i wewnątrz zakres(0x20):
    ESCAPE_DCT.setdefault(znak(i), '\\u{0:04x}'.format(i))
    #ESCAPE_DCT.setdefault(chr(i), '\\u%04x' % (i,))
usuń i

INFINITY = liczba_zmiennoprzecinkowa('inf')

definiuj py_encode_basestring(s):
    """Return a JSON representation of a Python string

    """
    definiuj replace(match):
        zwróć ESCAPE_DCT[match.group(0)]
    zwróć '"' + ESCAPE.sub(replace, s) + '"'


encode_basestring = (c_encode_basestring albo py_encode_basestring)


definiuj py_encode_basestring_ascii(s):
    """Return an ASCII-only JSON representation of a Python string

    """
    definiuj replace(match):
        s = match.group(0)
        spróbuj:
            zwróć ESCAPE_DCT[s]
        wyjąwszy BłądKlucza:
            n = kod_znaku(s)
            jeśli n < 0x10000:
                zwróć '\\u{0:04x}'.format(n)
                #return '\\u%04x' % (n,)
            inaczej:
                # surrogate pair
                n -= 0x10000
                s1 = 0xd800 | ((n >> 10) & 0x3ff)
                s2 = 0xdc00 | (n & 0x3ff)
                zwróć '\\u{0:04x}\\u{1:04x}'.format(s1, s2)
    zwróć '"' + ESCAPE_ASCII.sub(replace, s) + '"'


encode_basestring_ascii = (
    c_encode_basestring_ascii albo py_encode_basestring_ascii)

klasa JSONEncoder(obiekt):
    """Extensible JSON <https://json.org> encoder for Python data structures.

    Supports the following objects and types by default:

    +-------------------+---------------+
    | Python            | JSON          |
    +===================+===============+
    | dict, frozendict  | object        |
    +-------------------+---------------+
    | list, tuple       | array         |
    +-------------------+---------------+
    | str               | string        |
    +-------------------+---------------+
    | int, float        | number        |
    +-------------------+---------------+
    | True              | true          |
    +-------------------+---------------+
    | False             | false         |
    +-------------------+---------------+
    | None              | null          |
    +-------------------+---------------+

    To extend this to recognize other objects, subclass and implement a
    ``.default()`` method with another method that returns a serializable
    object for ``o`` if possible, otherwise it should call the superclass
    implementation (to raise ``TypeError``).

    """
    item_separator = ', '
    key_separator = ': '
    definiuj __init__(self, *, skipkeys=Fałsz, ensure_ascii=Prawda,
            check_circular=Prawda, allow_nan=Prawda, sort_keys=Fałsz,
            indent=Nic, separators=Nic, default=Nic):
        """Constructor for JSONEncoder, with sensible defaults.

        If skipkeys is false, then it is a TypeError to attempt
        encoding of keys that are not str, int, float, bool or None.
        If skipkeys is True, such items are simply skipped.

        If ensure_ascii is true, the output is guaranteed to be str objects
        with all incoming non-ASCII and non-printable characters escaped.
        If ensure_ascii is false, the output can contain non-ASCII and
        non-printable characters.

        If check_circular is true, then lists, dicts, and custom encoded
        objects will be checked for circular references during encoding to
        prevent an infinite recursion (which would cause a RecursionError).
        Otherwise, no such check takes place.

        If allow_nan is true, then NaN, Infinity, and -Infinity will be
        encoded as such.  This behavior is not JSON specification compliant,
        but is consistent with most JavaScript based encoders and decoders.
        Otherwise, it will be a ValueError to encode such floats.

        If sort_keys is true, then the output of dictionaries will be
        sorted by key; this is useful for regression tests to ensure
        that JSON serializations can be compared on a day-to-day basis.

        If indent is a non-negative integer, then JSON array
        elements and object members will be pretty-printed with that
        indent level.  An indent level of 0 will only insert newlines.
        None is the most compact representation.

        If specified, separators should be an (item_separator,
        key_separator) tuple.  The default is (', ', ': ') if *indent* is
        ``None`` and (',', ': ') otherwise.  To get the most compact JSON
        representation, you should specify (',', ':') to eliminate
        whitespace.

        If specified, default is a function that gets called for objects
        that can't otherwise be serialized.  It should return a JSON
        encodable version of the object or raise a ``TypeError``.

        """

        self.skipkeys = skipkeys
        self.ensure_ascii = ensure_ascii
        self.check_circular = check_circular
        self.allow_nan = allow_nan
        self.sort_keys = sort_keys
        self.indent = indent
        jeśli separators jest nie Nic:
            self.item_separator, self.key_separator = separators
        albo_jeśli indent jest nie Nic:
            self.item_separator = ','
        jeśli default jest nie Nic:
            self.default = default

    definiuj default(self, o):
        """Implement this method in a subclass such that it returns
        a serializable object for ``o``, or calls the base implementation
        (to raise a ``TypeError``).

        For example, to support arbitrary iterators, you could
        implement default like this::

            def default(self, o):
                try:
                    iterable = iter(o)
                except TypeError:
                    pass
                else:
                    return list(iterable)
                # Let the base class default method raise the TypeError
                return super().default(o)

        """
        podnieś BłądTypu(f'Obiekt typu {o.__class__.__name__} '
                        f'nie jest serializowalny w JSON')

    definiuj encode(self, o):
        """Return a JSON string representation of a Python data structure.

        >>> from json.encoder import JSONEncoder
        >>> JSONEncoder().encode({"foo": ["bar", "baz"]})
        '{"foo": ["bar", "baz"]}'

        """
        # This is for extremely simple cases and benchmarks.
        jeśli jest_instancją(o, tekst):
            jeśli self.ensure_ascii:
                zwróć encode_basestring_ascii(o)
            inaczej:
                zwróć encode_basestring(o)
        # This doesn't pass the iterator directly to ''.join() because the
        # exceptions aren't as detailed.  The list call should be roughly
        # equivalent to the PySequence_Fast that ''.join() would do.
        chunks = self.iterencode(o, _one_shot=Prawda)
        jeśli nie jest_instancją(chunks, (lista, krotka)):
            chunks = lista(chunks)
        zwróć ''.join(chunks)

    definiuj iterencode(self, o, _one_shot=Fałsz):
        """Encode the given object and yield each string
        representation as available.

        For example::

            for chunk in JSONEncoder().iterencode(bigobject):
                mysocket.write(chunk)

        """
        jeśli self.check_circular:
            markers = {}
        inaczej:
            markers = Nic
        jeśli self.ensure_ascii:
            _encoder = encode_basestring_ascii
        inaczej:
            _encoder = encode_basestring

        definiuj floatstr(o, allow_nan=self.allow_nan,
                _repr=liczba_zmiennoprzecinkowa.__repr__, _inf=INFINITY, _neginf=-INFINITY):
            # Check for specials.  Note that this type of test is processor
            # and/or platform-specific, so do tests which don't depend on the
            # internals.

            jeśli o != o:
                text = 'NaN'
            albo_jeśli o == _inf:
                text = 'Infinity'
            albo_jeśli o == _neginf:
                text = '-Infinity'
            inaczej:
                zwróć _repr(o)

            jeśli nie allow_nan:
                podnieś BłądWartości(
                    "Wartości zmiennoprzecinkowe poza zakresem nie są zgodne z JSON: " +
                    reprezentacja(o))

            zwróć text


        jeśli self.indent jest Nic albo jest_instancją(self.indent, tekst):
            indent = self.indent
        inaczej:
            indent = ' ' * self.indent
        jeśli _one_shot oraz c_make_encoder jest nie Nic:
            _iterencode = c_make_encoder(
                markers, self.default, _encoder, indent,
                self.key_separator, self.item_separator, self.sort_keys,
                self.skipkeys, self.allow_nan)
        inaczej:
            _iterencode = _make_iterencode(
                markers, self.default, _encoder, indent, floatstr,
                self.key_separator, self.item_separator, self.sort_keys,
                self.skipkeys, _one_shot)
        zwróć _iterencode(o, 0)

definiuj _make_iterencode(markers, _default, _encoder, _indent, _floatstr,
        _key_separator, _item_separator, _sort_keys, _skipkeys, _one_shot,
    ):

    definiuj _iterencode_list(lst, _current_indent_level):
        jeśli nie lst:
            wydaj '[]'
            zwróć
        jeśli markers jest nie Nic:
            markerid = identyfikator(lst)
            jeśli markerid wewnątrz markers:
                podnieś BłądWartości("Wykryto odwołanie cykliczne")
            markers[markerid] = lst
        buf = '['
        jeśli _indent jest nie Nic:
            _current_indent_level += 1
            newline_indent = '\n' + _indent * _current_indent_level
            separator = _item_separator + newline_indent
            buf += newline_indent
        inaczej:
            newline_indent = Nic
            separator = _item_separator
        dla i, value wewnątrz wylicz(lst):
            jeśli i:
                buf = separator
            spróbuj:
                jeśli jest_instancją(value, tekst):
                    wydaj buf + _encoder(value)
                albo_jeśli value jest Nic:
                    wydaj buf + 'null'
                albo_jeśli value jest Prawda:
                    wydaj buf + 'true'
                albo_jeśli value jest Fałsz:
                    wydaj buf + 'false'
                albo_jeśli jest_instancją(value, liczba_całkowita):
                    # Subclasses of int/float may override __repr__, but we still
                    # want to encode them as integers/floats in JSON. One example
                    # within the standard library is IntEnum.
                    wydaj buf + liczba_całkowita.__repr__(value)
                albo_jeśli jest_instancją(value, liczba_zmiennoprzecinkowa):
                    # see comment above for int
                    wydaj buf + _floatstr(value)
                inaczej:
                    wydaj buf
                    jeśli jest_instancją(value, (lista, krotka)):
                        chunks = _iterencode_list(value, _current_indent_level)
                    albo_jeśli jest_instancją(value, (słownik, słownik_stały)):
                        chunks = _iterencode_dict(value, _current_indent_level)
                    inaczej:
                        chunks = _iterencode(value, _current_indent_level)
                    wydaj od chunks
            wyjąwszy WyjścieGeneratora:
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {rodzaj(lst).__name__} item {i}')
                podnieś
        jeśli newline_indent jest nie Nic:
            _current_indent_level -= 1
            wydaj '\n' + _indent * _current_indent_level
        wydaj ']'
        jeśli markers jest nie Nic:
            usuń markers[markerid]

    definiuj _iterencode_dict(dct, _current_indent_level):
        jeśli nie dct:
            wydaj '{}'
            zwróć
        jeśli markers jest nie Nic:
            markerid = identyfikator(dct)
            jeśli markerid wewnątrz markers:
                podnieś BłądWartości("Wykryto odwołanie cykliczne")
            markers[markerid] = dct
        wydaj '{'
        jeśli _indent jest nie Nic:
            _current_indent_level += 1
            newline_indent = '\n' + _indent * _current_indent_level
            item_separator = _item_separator + newline_indent
        inaczej:
            newline_indent = Nic
            item_separator = _item_separator
        first = Prawda
        jeśli _sort_keys:
            items = posortuj(dct.items())
        inaczej:
            items = dct.items()
        dla key, value wewnątrz items:
            jeśli jest_instancją(key, tekst):
                pomiń
            # JavaScript is weakly typed for these, so it makes sense to
            # also allow them.  Many encoders seem to do something like this.
            albo_jeśli jest_instancją(key, liczba_zmiennoprzecinkowa):
                # see comment for int/float in _make_iterencode
                key = _floatstr(key)
            albo_jeśli key jest Prawda:
                key = 'true'
            albo_jeśli key jest Fałsz:
                key = 'false'
            albo_jeśli key jest Nic:
                key = 'null'
            albo_jeśli jest_instancją(key, liczba_całkowita):
                # see comment for int/float in _make_iterencode
                key = liczba_całkowita.__repr__(key)
            albo_jeśli _skipkeys:
                kontynuuj
            inaczej:
                podnieś BłądTypu(f'klucze muszą być tekstem, liczbą całkowitą, liczbą zmiennoprzecinkową, wartością logiczną lub None, '
                                f'nie {key.__class__.__name__}')
            jeśli first:
                first = Fałsz
                jeśli newline_indent jest nie Nic:
                    wydaj newline_indent
            inaczej:
                wydaj item_separator
            wydaj _encoder(key)
            wydaj _key_separator
            spróbuj:
                jeśli jest_instancją(value, tekst):
                    wydaj _encoder(value)
                albo_jeśli value jest Nic:
                    wydaj 'null'
                albo_jeśli value jest Prawda:
                    wydaj 'true'
                albo_jeśli value jest Fałsz:
                    wydaj 'false'
                albo_jeśli jest_instancją(value, liczba_całkowita):
                    # see comment for int/float in _make_iterencode
                    wydaj liczba_całkowita.__repr__(value)
                albo_jeśli jest_instancją(value, liczba_zmiennoprzecinkowa):
                    # see comment for int/float in _make_iterencode
                    wydaj _floatstr(value)
                inaczej:
                    jeśli jest_instancją(value, (lista, krotka)):
                        chunks = _iterencode_list(value, _current_indent_level)
                    albo_jeśli jest_instancją(value, (słownik, słownik_stały)):
                        chunks = _iterencode_dict(value, _current_indent_level)
                    inaczej:
                        chunks = _iterencode(value, _current_indent_level)
                    wydaj od chunks
            wyjąwszy WyjścieGeneratora:
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {rodzaj(dct).__name__} item {key!r}')
                podnieś
        jeśli nie first oraz newline_indent jest nie Nic:
            _current_indent_level -= 1
            wydaj '\n' + _indent * _current_indent_level
        wydaj '}'
        jeśli markers jest nie Nic:
            usuń markers[markerid]

    definiuj _iterencode(o, _current_indent_level):
        jeśli jest_instancją(o, tekst):
            wydaj _encoder(o)
        albo_jeśli o jest Nic:
            wydaj 'null'
        albo_jeśli o jest Prawda:
            wydaj 'true'
        albo_jeśli o jest Fałsz:
            wydaj 'false'
        albo_jeśli jest_instancją(o, liczba_całkowita):
            # see comment for int/float in _make_iterencode
            wydaj liczba_całkowita.__repr__(o)
        albo_jeśli jest_instancją(o, liczba_zmiennoprzecinkowa):
            # see comment for int/float in _make_iterencode
            wydaj _floatstr(o)
        albo_jeśli jest_instancją(o, (lista, krotka)):
            wydaj od _iterencode_list(o, _current_indent_level)
        albo_jeśli jest_instancją(o, (słownik, słownik_stały)):
            wydaj od _iterencode_dict(o, _current_indent_level)
        inaczej:
            jeśli markers jest nie Nic:
                markerid = identyfikator(o)
                jeśli markerid wewnątrz markers:
                    podnieś BłądWartości("Wykryto odwołanie cykliczne")
                markers[markerid] = o
            newobj = _default(o)
            spróbuj:
                wydaj od _iterencode(newobj, _current_indent_level)
            wyjąwszy WyjścieGeneratora:
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {rodzaj(o).__name__} object')
                podnieś
            jeśli markers jest nie Nic:
                usuń markers[markerid]

    definiuj _iterencode_once(o, _current_indent_level):
        nielokalnie _iterencode, _iterencode_dict, _iterencode_list
        spróbuj:
            wydaj od _iterencode(o, _current_indent_level)
        w_końcu:
            # Break reference cycles due to mutually recursive closures:
            usuń _iterencode, _iterencode_dict, _iterencode_list

    zwróć _iterencode_once
