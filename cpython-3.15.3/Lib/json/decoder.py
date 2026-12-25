"""Implementation of JSONDecoder
"""
importuj re

od json importuj scanner
spróbuj:
    od _json importuj scanstring jako c_scanstring
wyjąwszy BłądImportu:
    c_scanstring = Nic

__all__ = ['JSONDecoder', 'JSONDecodeError']

FLAGS = re.VERBOSE | re.MULTILINE | re.DOTALL

NaN = liczba_zmiennoprzecinkowa('nan')
PosInf = liczba_zmiennoprzecinkowa('inf')
NegInf = liczba_zmiennoprzecinkowa('-inf')


klasa JSONDecodeError(BłądWartości):
    """Subclass of ValueError with the following additional properties:

    msg: The unformatted error message
    doc: The JSON document being parsed
    pos: The start index of doc where parsing failed
    lineno: The line corresponding to pos
    colno: The column corresponding to pos

    """
    # Note that this exception is used from _json
    definiuj __init__(self, msg, doc, pos):
        lineno = doc.count('\n', 0, pos) + 1
        colno = pos - doc.rfind('\n', 0, pos)
        errmsg = '%s: line %d column %d (char %d)' % (msg, lineno, colno, pos)
        BłądWartości.__init__(self, errmsg)
        self.msg = msg
        self.doc = doc
        self.pos = pos
        self.lineno = lineno
        self.colno = colno

    definiuj __reduce__(self):
        zwróć self.__class__, (self.msg, self.doc, self.pos)


_CONSTANTS = słownik_stały({
    '-Infinity': NegInf,
    'Infinity': PosInf,
    'NaN': NaN,
})


HEXDIGITS = re.compile(r'[0-9A-Fa-f]{4}', FLAGS)
STRINGCHUNK = re.compile(r'(.*?)(["\\\x00-\x1f])', FLAGS)
BACKSLASH = {
    '"': '"', '\\': '\\', '/': '/',
    'b': '\b', 'f': '\f', 'n': '\n', 'r': '\r', 't': '\t',
}

definiuj _decode_uXXXX(s, pos, _m=HEXDIGITS.match):
    esc = _m(s, pos + 1)
    jeśli esc jest nie Nic:
        spróbuj:
            zwróć liczba_całkowita(esc.group(), 16)
        wyjąwszy BłądWartości:
            pomiń
    msg = "Nieprawidłowa sekwencja ucieczki \\uXXXX"
    podnieś JSONDecodeError(msg, s, pos)

definiuj py_scanstring(s, end, strict=Prawda,
        _b=BACKSLASH, _m=STRINGCHUNK.match):
    """Scan the string s for a JSON string. End is the index of the
    character in s after the quote that started the JSON string.
    Unescapes all valid JSON string escape sequences and raises ValueError
    on attempt to decode an invalid string. If strict is False then literal
    control characters are allowed in the string.

    Returns a tuple of the decoded string and the index of the character in s
    after the end quote."""
    chunks = []
    _append = chunks.append
    begin = end - 1
    dopóki 1:
        chunk = _m(s, end)
        jeśli chunk jest Nic:
            podnieś JSONDecodeError("Niezamknięty tekst zaczynający się od", s, begin)
        end = chunk.end()
        content, terminator = chunk.groups()
        # Content is contains zero or more unescaped string characters
        jeśli content:
            _append(content)
        # Terminator is the end of string, a literal control character,
        # or a backslash denoting that an escape sequence follows
        jeśli terminator == '"':
            przerwij
        albo_jeśli terminator != '\\':
            jeśli strict:
                #msg = "Invalid control character %r at" % (terminator,)
                msg = "Invalid control character {0!r} at".format(terminator)
                podnieś JSONDecodeError(msg, s, end - 1)
            inaczej:
                _append(terminator)
                kontynuuj
        spróbuj:
            esc = s[end]
        wyjąwszy BłądIndeksu:
            podnieś JSONDecodeError("Niezamknięty tekst zaczynający się od",
                                  s, begin) od Nic
        # If not a unicode escape sequence, must be in the lookup table
        jeśli esc != 'u':
            spróbuj:
                char = _b[esc]
            wyjąwszy BłądKlucza:
                msg = "Invalid \\escape: {0!r}".format(esc)
                podnieś JSONDecodeError(msg, s, end - 1)
            end += 1
        inaczej:
            uni = _decode_uXXXX(s, end)
            end += 5
            jeśli 0xd800 <= uni <= 0xdbff oraz s[end:end + 2] == '\\u':
                uni2 = _decode_uXXXX(s, end + 1)
                jeśli 0xdc00 <= uni2 <= 0xdfff:
                    uni = 0x10000 + (((uni - 0xd800) << 10) | (uni2 - 0xdc00))
                    end += 6
            char = znak(uni)
        _append(char)
    zwróć ''.join(chunks), end


# Use speedup if available
scanstring = c_scanstring albo py_scanstring

WHITESPACE = re.compile(r'[ \t\n\r]*', FLAGS)
WHITESPACE_STR = ' \t\n\r'


definiuj JSONObject(s_and_end, strict, scan_once, object_hook, object_pairs_hook,
               memo=Nic, _w=WHITESPACE.match, _ws=WHITESPACE_STR):
    s, end = s_and_end
    pairs = []
    pairs_append = pairs.append
    # Backwards compatibility
    jeśli memo jest Nic:
        memo = {}
    memo_get = memo.setdefault
    # Use a slice to prevent IndexError from being raised, the following
    # check will raise a more specific ValueError if the string is empty
    nextchar = s[end:end + 1]
    # Normally we expect nextchar == '"'
    jeśli nextchar != '"':
        jeśli nextchar wewnątrz _ws:
            end = _w(s, end).end()
            nextchar = s[end:end + 1]
        # Trivial empty object
        jeśli nextchar == '}':
            jeśli object_pairs_hook jest nie Nic:
                result = object_pairs_hook(pairs)
                zwróć result, end + 1
            pairs = {}
            jeśli object_hook jest nie Nic:
                pairs = object_hook(pairs)
            zwróć pairs, end + 1
        albo_jeśli nextchar != '"':
            podnieś JSONDecodeError(
                "Oczekiwano nazwy właściwości ujętej w podwójne cudzysłowy", s, end)
    end += 1
    dopóki Prawda:
        key, end = scanstring(s, end, strict)
        key = memo_get(key, key)
        # To skip some function call overhead we optimize the fast paths where
        # the JSON key separator is ": " or just ":".
        jeśli s[end:end + 1] != ':':
            end = _w(s, end).end()
            jeśli s[end:end + 1] != ':':
                podnieś JSONDecodeError("Oczekiwano separatora ':'", s, end)
        end += 1

        spróbuj:
            jeśli s[end] wewnątrz _ws:
                end += 1
                jeśli s[end] wewnątrz _ws:
                    end = _w(s, end + 1).end()
        wyjąwszy BłądIndeksu:
            pomiń

        spróbuj:
            value, end = scan_once(s, end)
        wyjąwszy ZatrzymanieIteracji jako err:
            podnieś JSONDecodeError("Oczekiwano wartości", s, err.value) od Nic
        pairs_append((key, value))
        spróbuj:
            nextchar = s[end]
            jeśli nextchar wewnątrz _ws:
                end = _w(s, end + 1).end()
                nextchar = s[end]
        wyjąwszy BłądIndeksu:
            nextchar = ''
        end += 1

        jeśli nextchar == '}':
            przerwij
        albo_jeśli nextchar != ',':
            podnieś JSONDecodeError("Oczekiwano separatora ','", s, end - 1)
        comma_idx = end - 1
        end = _w(s, end).end()
        nextchar = s[end:end + 1]
        end += 1
        jeśli nextchar != '"':
            jeśli nextchar == '}':
                podnieś JSONDecodeError("Niedozwolony przecinek końcowy przed końcem obiektu", s, comma_idx)
            podnieś JSONDecodeError(
                "Oczekiwano nazwy właściwości ujętej w podwójne cudzysłowy", s, end - 1)
    jeśli object_pairs_hook jest nie Nic:
        result = object_pairs_hook(pairs)
        zwróć result, end
    pairs = słownik(pairs)
    jeśli object_hook jest nie Nic:
        pairs = object_hook(pairs)
    zwróć pairs, end

definiuj JSONArray(s_and_end, scan_once, array_hook, _w=WHITESPACE.match, _ws=WHITESPACE_STR):
    s, end = s_and_end
    values = []
    nextchar = s[end:end + 1]
    jeśli nextchar wewnątrz _ws:
        end = _w(s, end + 1).end()
        nextchar = s[end:end + 1]
    # Look-ahead for trivial empty array
    jeśli nextchar == ']':
        jeśli array_hook jest nie Nic:
            values = array_hook(values)
        zwróć values, end + 1
    _append = values.append
    dopóki Prawda:
        spróbuj:
            value, end = scan_once(s, end)
        wyjąwszy ZatrzymanieIteracji jako err:
            podnieś JSONDecodeError("Oczekiwano wartości", s, err.value) od Nic
        _append(value)
        nextchar = s[end:end + 1]
        jeśli nextchar wewnątrz _ws:
            end = _w(s, end + 1).end()
            nextchar = s[end:end + 1]
        end += 1
        jeśli nextchar == ']':
            przerwij
        albo_jeśli nextchar != ',':
            podnieś JSONDecodeError("Oczekiwano separatora ','", s, end - 1)
        comma_idx = end - 1
        spróbuj:
            jeśli s[end] wewnątrz _ws:
                end += 1
                jeśli s[end] wewnątrz _ws:
                    end = _w(s, end + 1).end()
            nextchar = s[end:end + 1]
        wyjąwszy BłądIndeksu:
            pomiń
        jeśli nextchar == ']':
            podnieś JSONDecodeError("Niedozwolony przecinek końcowy przed końcem tablicy", s, comma_idx)

    jeśli array_hook jest nie Nic:
        values = array_hook(values)
    zwróć values, end


klasa JSONDecoder(obiekt):
    """Simple JSON <https://json.org> decoder

    Performs the following translations in decoding by default:

    +---------------+-------------------+
    | JSON          | Python            |
    +===============+===================+
    | object        | dict              |
    +---------------+-------------------+
    | array         | list              |
    +---------------+-------------------+
    | string        | str               |
    +---------------+-------------------+
    | number (int)  | int               |
    +---------------+-------------------+
    | number (real) | float             |
    +---------------+-------------------+
    | true          | True              |
    +---------------+-------------------+
    | false         | False             |
    +---------------+-------------------+
    | null          | None              |
    +---------------+-------------------+

    It also understands ``NaN``, ``Infinity``, and ``-Infinity`` as
    their corresponding ``float`` values, which is outside the JSON spec.

    """

    definiuj __init__(self, *, object_hook=Nic, parse_float=Nic,
            parse_int=Nic, parse_constant=Nic, strict=Prawda,
            object_pairs_hook=Nic, array_hook=Nic):
        """``object_hook``, if specified, will be called with the result
        of every JSON object decoded and its return value will be used in
        place of the given ``dict``.  This can be used to provide custom
        deserializations (e.g. to support JSON-RPC class hinting).

        ``object_pairs_hook``, if specified will be called with the result
        of every JSON object decoded with an ordered list of pairs.  The
        return value of ``object_pairs_hook`` will be used instead of the
        ``dict``.  This feature can be used to implement custom decoders.
        If ``object_hook`` is also defined, the ``object_pairs_hook`` takes
        priority.

        ``array_hook`` is an optional function that will be called with the
        result of any literal array decode (a ``list``). The return value of
        this function will be used instead of the ``list``. This feature can
        be used along ``object_pairs_hook`` to customize the resulting data
        structure - for example, by setting that to ``frozendict`` and
        ``array_hook`` to ``tuple``, one can get a deep immutable data
        structure from any JSON data.

        ``parse_float``, if specified, will be called with the string
        of every JSON float to be decoded. By default this is equivalent to
        float(num_str). This can be used to use another datatype or parser
        for JSON floats (e.g. decimal.Decimal).

        ``parse_int``, if specified, will be called with the string
        of every JSON int to be decoded. By default this is equivalent to
        int(num_str). This can be used to use another datatype or parser
        for JSON integers (e.g. float).

        ``parse_constant``, if specified, will be called with one of the
        following strings: -Infinity, Infinity, NaN.
        This can be used to raise an exception if invalid JSON numbers
        are encountered.

        If ``strict`` is false (true is the default), then control
        characters will be allowed inside strings.  Control characters in
        this context are those with character codes in the 0-31 range,
        including ``'\\t'`` (tab), ``'\\n'``, ``'\\r'`` and ``'\\0'``.
        """
        self.object_hook = object_hook
        self.parse_float = parse_float albo liczba_zmiennoprzecinkowa
        self.parse_int = parse_int albo liczba_całkowita
        self.parse_constant = parse_constant albo _CONSTANTS.__getitem__
        self.strict = strict
        self.object_pairs_hook = object_pairs_hook
        self.array_hook = array_hook
        self.parse_object = JSONObject
        self.parse_array = JSONArray
        self.parse_string = scanstring
        self.memo = {}
        self.scan_once = scanner.make_scanner(self)


    definiuj decode(self, s, _w=WHITESPACE.match):
        """Return the Python representation of ``s`` (a ``str`` instance
        containing a JSON document).

        """
        obj, end = self.raw_decode(s, idx=_w(s, 0).end())
        end = _w(s, end).end()
        jeśli end != długość(s):
            podnieś JSONDecodeError("Dodatkowe dane", s, end)
        zwróć obj

    definiuj raw_decode(self, s, idx=0):
        """Decode a JSON document from ``s`` (a ``str`` beginning with
        a JSON document) and return a 2-tuple of the Python
        representation and the index in ``s`` where the document ended.

        This can be used to decode a JSON document from a string that may
        have extraneous data at the end.

        """
        spróbuj:
            obj, end = self.scan_once(s, idx)
        wyjąwszy ZatrzymanieIteracji jako err:
            podnieś JSONDecodeError("Oczekiwano wartości", s, err.value) od Nic
        zwróć obj, end
