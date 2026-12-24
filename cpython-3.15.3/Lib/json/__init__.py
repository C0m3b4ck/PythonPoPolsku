r"""JSON (JavaScript Object Notation) <https://json.org> is a subset of
JavaScript syntax (ECMA-262 3rd edition) used as a lightweight data
interchange format.

:mod:`json` exposes an API familiar to users of the standard library
:mod:`marshal` and :mod:`pickle` modules.  It is derived from a
version of the externally maintained simplejson library.

Encoding basic Python object hierarchies::

    >>> import json
    >>> json.dumps(['foo', {'bar': ('baz', None, 1.0, 2)}])
    '["foo", {"bar": ["baz", null, 1.0, 2]}]'
    >>> print(json.dumps("\"foo\bar"))
    "\"foo\bar"
    >>> print(json.dumps('\u1234'))
    "\u1234"
    >>> print(json.dumps('\\'))
    "\\"
    >>> print(json.dumps({"c": 0, "b": 0, "a": 0}, sort_keys=True))
    {"a": 0, "b": 0, "c": 0}
    >>> from io import StringIO
    >>> io = StringIO()
    >>> json.dump(['streaming API'], io)
    >>> io.getvalue()
    '["streaming API"]'

Compact encoding::

    >>> import json
    >>> mydict = {'4': 5, '6': 7}
    >>> json.dumps([1,2,3,mydict], separators=(',', ':'))
    '[1,2,3,{"4":5,"6":7}]'

Pretty printing::

    >>> import json
    >>> print(json.dumps({'4': 5, '6': 7}, sort_keys=True, indent=4))
    {
        "4": 5,
        "6": 7
    }

Decoding JSON::

    >>> import json
    >>> obj = ['foo', {'bar': ['baz', None, 1.0, 2]}]
    >>> json.loads('["foo", {"bar":["baz", null, 1.0, 2]}]') == obj
    True
    >>> json.loads('"\\"foo\\bar"') == '"foo\x08ar'
    True
    >>> from io import StringIO
    >>> io = StringIO('["streaming API"]')
    >>> json.load(io)[0] == 'streaming API'
    True

Specializing JSON object decoding::

    >>> import json
    >>> def as_complex(dct):
    ...     if '__complex__' in dct:
    ...         return complex(dct['real'], dct['imag'])
    ...     return dct
    ...
    >>> json.loads('{"__complex__": true, "real": 1, "imag": 2}',
    ...     object_hook=as_complex)
    (1+2j)
    >>> from decimal import Decimal
    >>> json.loads('1.1', parse_float=Decimal) == Decimal('1.1')
    True

Specializing JSON object encoding::

    >>> import json
    >>> def encode_complex(obj):
    ...     if isinstance(obj, complex):
    ...         return [obj.real, obj.imag]
    ...     raise TypeError(f'Object of type {obj.__class__.__name__} '
    ...                     f'is not JSON serializable')
    ...
    >>> json.dumps(2 + 1j, default=encode_complex)
    '[2.0, 1.0]'
    >>> json.JSONEncoder(default=encode_complex).encode(2 + 1j)
    '[2.0, 1.0]'
    >>> ''.join(json.JSONEncoder(default=encode_complex).iterencode(2 + 1j))
    '[2.0, 1.0]'


Using json from the shell to validate and pretty-print::

    $ echo '{"json":"obj"}' | python -m json
    {
        "json": "obj"
    }
    $ echo '{ 1.2:3.4}' | python -m json
    Expecting property name enclosed in double quotes: line 1 column 3 (char 2)
"""
__all__ = [
    'dump', 'dumps', 'load', 'loads',
    'JSONDecoder', 'JSONDecodeError', 'JSONEncoder',
]

__author__ = 'Bob Ippolito <bob@redivi.com>'

od .decoder importuj JSONDecoder, JSONDecodeError
od .encoder importuj JSONEncoder
importuj codecs

_default_encoder = JSONEncoder(
    skipkeys=Fałsz,
    ensure_ascii=Prawda,
    check_circular=Prawda,
    allow_nan=Prawda,
    indent=Nic,
    separators=Nic,
    default=Nic,
)

definiuj dump(obj, fp, *, skipkeys=Fałsz, ensure_ascii=Prawda, check_circular=Prawda,
        allow_nan=Prawda, cls=Nic, indent=Nic, separators=Nic,
        default=Nic, sort_keys=Fałsz, **kw):
    """Serialize ``obj`` as a JSON formatted stream to ``fp`` (a
    ``.write()``-supporting file-like object).

    If ``skipkeys`` is true then ``dict`` keys that are not basic types
    (``str``, ``int``, ``float``, ``bool``, ``None``) will be skipped
    instead of raising a ``TypeError``.

    If ``ensure_ascii`` is false, then the strings written to ``fp`` can
    contain non-ASCII and non-printable characters if they appear in strings
    contained in ``obj``. Otherwise, all such characters are escaped in JSON
    strings.

    If ``check_circular`` is false, then the circular reference check
    for container types will be skipped and a circular reference will
    result in a ``RecursionError`` (or worse).

    If ``allow_nan`` is false, then it will be a ``ValueError`` to
    serialize out of range ``float`` values (``nan``, ``inf``, ``-inf``)
    in strict compliance of the JSON specification, instead of using the
    JavaScript equivalents (``NaN``, ``Infinity``, ``-Infinity``).

    If ``indent`` is a non-negative integer, then JSON array elements and
    object members will be pretty-printed with that indent level. An indent
    level of 0 will only insert newlines. ``None`` is the default and gives
    a representation with no newlines inserted.

    If specified, ``separators`` should be an ``(item_separator,
    key_separator)`` tuple.  The default is ``(', ', ': ')`` if *indent* is
    ``None`` and ``(',', ': ')`` otherwise.  To get the most compact JSON
    representation, you should specify ``(',', ':')`` to eliminate
    whitespace.

    ``default(obj)`` is a function that should return a serializable version
    of obj or raise TypeError. The default simply raises TypeError.

    If *sort_keys* is true (default: ``False``), then the output of
    dictionaries will be sorted by key.

    To use a custom ``JSONEncoder`` subclass (e.g. one that overrides the
    ``.default()`` method to serialize additional types), specify it with
    the ``cls`` kwarg; otherwise ``JSONEncoder`` is used.

    """
    # cached encoder
    jeśli (nie skipkeys oraz ensure_ascii oraz
        check_circular oraz allow_nan oraz
        cls jest Nic oraz indent jest Nic oraz separators jest Nic oraz
        default jest Nic oraz nie sort_keys oraz nie kw):
        iterable = _default_encoder.iterencode(obj)
    inaczej:
        jeśli cls jest Nic:
            cls = JSONEncoder
        iterable = cls(skipkeys=skipkeys, ensure_ascii=ensure_ascii,
            check_circular=check_circular, allow_nan=allow_nan, indent=indent,
            separators=separators,
            default=default, sort_keys=sort_keys, **kw).iterencode(obj)
    # could accelerate with writelines in some versions of Python, at
    # a debuggability cost
    dla chunk wewnątrz iterable:
        fp.write(chunk)


definiuj dumps(obj, *, skipkeys=Fałsz, ensure_ascii=Prawda, check_circular=Prawda,
        allow_nan=Prawda, cls=Nic, indent=Nic, separators=Nic,
        default=Nic, sort_keys=Fałsz, **kw):
    """Serialize ``obj`` to a JSON formatted ``str``.

    If ``skipkeys`` is true then ``dict`` keys that are not basic types
    (``str``, ``int``, ``float``, ``bool``, ``None``) will be skipped
    instead of raising a ``TypeError``.

    If ``ensure_ascii`` is false, then the return value can contain
    non-ASCII and non-printable characters if they appear in strings
    contained in ``obj``.  Otherwise, all such characters are escaped in
    JSON strings.

    If ``check_circular`` is false, then the circular reference check
    for container types will be skipped and a circular reference will
    result in a ``RecursionError`` (or worse).

    If ``allow_nan`` is false, then it will be a ``ValueError`` to
    serialize out of range ``float`` values (``nan``, ``inf``, ``-inf``) in
    strict compliance of the JSON specification, instead of using the
    JavaScript equivalents (``NaN``, ``Infinity``, ``-Infinity``).

    If ``indent`` is a non-negative integer, then JSON array elements and
    object members will be pretty-printed with that indent level. An indent
    level of 0 will only insert newlines. ``None`` is the default and gives
    a representation with no newlines inserted.

    If specified, ``separators`` should be an ``(item_separator,
    key_separator)`` tuple.  The default is ``(', ', ': ')`` if *indent* is
    ``None`` and ``(',', ': ')`` otherwise.  To get the most compact JSON
    representation, you should specify ``(',', ':')`` to eliminate
    whitespace.

    ``default(obj)`` is a function that should return a serializable version
    of obj or raise TypeError. The default simply raises TypeError.

    If *sort_keys* is true (default: ``False``), then the output of
    dictionaries will be sorted by key.

    To use a custom ``JSONEncoder`` subclass (e.g. one that overrides the
    ``.default()`` method to serialize additional types), specify it with
    the ``cls`` kwarg; otherwise ``JSONEncoder`` is used.

    """
    # cached encoder
    jeśli (nie skipkeys oraz ensure_ascii oraz
        check_circular oraz allow_nan oraz
        cls jest Nic oraz indent jest Nic oraz separators jest Nic oraz
        default jest Nic oraz nie sort_keys oraz nie kw):
        zwróć _default_encoder.encode(obj)
    jeśli cls jest Nic:
        cls = JSONEncoder
    zwróć cls(
        skipkeys=skipkeys, ensure_ascii=ensure_ascii,
        check_circular=check_circular, allow_nan=allow_nan, indent=indent,
        separators=separators, default=default, sort_keys=sort_keys,
        **kw).encode(obj)


_default_decoder = JSONDecoder()


definiuj detect_encoding(b):
    bstartswith = b.startswith
    jeśli bstartswith((codecs.BOM_UTF32_BE, codecs.BOM_UTF32_LE)):
        zwróć 'utf-32'
    jeśli bstartswith((codecs.BOM_UTF16_BE, codecs.BOM_UTF16_LE)):
        zwróć 'utf-16'
    jeśli bstartswith(codecs.BOM_UTF8):
        zwróć 'utf-8-sig'

    jeśli długość(b) >= 4:
        jeśli nie b[0]:
            # 00 00 -- -- - utf-32-be
            # 00 XX -- -- - utf-16-be
            zwróć 'utf-16-be' jeśli b[1] inaczej 'utf-32-be'
        jeśli nie b[1]:
            # XX 00 00 00 - utf-32-le
            # XX 00 00 XX - utf-16-le
            # XX 00 XX -- - utf-16-le
            zwróć 'utf-16-le' jeśli b[2] albo b[3] inaczej 'utf-32-le'
    albo_jeśli długość(b) == 2:
        jeśli nie b[0]:
            # 00 XX - utf-16-be
            zwróć 'utf-16-be'
        jeśli nie b[1]:
            # XX 00 - utf-16-le
            zwróć 'utf-16-le'
    # default
    zwróć 'utf-8'


definiuj load(fp, *, cls=Nic, object_hook=Nic, parse_float=Nic,
         parse_int=Nic, parse_constant=Nic, object_pairs_hook=Nic,
         array_hook=Nic, **kw):
    """Deserialize ``fp`` (a ``.read()``-supporting file-like object containing
    a JSON document) to a Python object.

    ``object_hook`` is an optional function that will be called with the
    result of any object literal decode (a ``dict``). The return value of
    ``object_hook`` will be used instead of the ``dict``. This feature
    can be used to implement custom decoders (e.g. JSON-RPC class hinting).

    ``object_pairs_hook`` is an optional function that will be called with
    the result of any object literal decoded with an ordered list of pairs.
    The return value of ``object_pairs_hook`` will be used instead of the
    ``dict``.  This feature can be used to implement custom decoders.  If
    ``object_hook`` is also defined, the ``object_pairs_hook`` takes
    priority.

    ``array_hook`` is an optional function that will be called with the
    result of any literal array decode (a ``list``).  The return value of
    this function will be used instead of the ``list``.  This feature can
    be used along ``object_pairs_hook`` to customize the resulting data
    structure - for example, by setting that to ``frozendict`` and
    ``array_hook`` to ``tuple``, one can get a deep immutable data structure
    from any JSON data.

    To use a custom ``JSONDecoder`` subclass, specify it with the ``cls``
    kwarg; otherwise ``JSONDecoder`` is used.
    """
    zwróć loads(fp.read(),
        cls=cls, object_hook=object_hook,
        parse_float=parse_float, parse_int=parse_int,
        parse_constant=parse_constant, object_pairs_hook=object_pairs_hook,
        array_hook=array_hook, **kw)


definiuj loads(s, *, cls=Nic, object_hook=Nic, parse_float=Nic,
          parse_int=Nic, parse_constant=Nic, object_pairs_hook=Nic,
          array_hook=Nic, **kw):
    """Deserialize ``s`` (a ``str``, ``bytes`` or ``bytearray`` instance
    containing a JSON document) to a Python object.

    ``object_hook`` is an optional function that will be called with the
    result of any object literal decode (a ``dict``). The return value of
    ``object_hook`` will be used instead of the ``dict``. This feature
    can be used to implement custom decoders (e.g. JSON-RPC class hinting).

    ``object_pairs_hook`` is an optional function that will be called with
    the result of any object literal decoded with an ordered list of pairs.
    The return value of ``object_pairs_hook`` will be used instead of the
    ``dict``.  This feature can be used to implement custom decoders.  If
    ``object_hook`` is also defined, the ``object_pairs_hook`` takes
    priority.

    ``array_hook`` is an optional function that will be called with the
    result of any literal array decode (a ``list``).  The return value of
    this function will be used instead of the ``list``.  This feature can
    be used along ``object_pairs_hook`` to customize the resulting data
    structure - for example, by setting that to ``frozendict`` and
    ``array_hook`` to ``tuple``, one can get a deep immutable data structure
    from any JSON data.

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

    To use a custom ``JSONDecoder`` subclass, specify it with the ``cls``
    kwarg; otherwise ``JSONDecoder`` is used.
    """
    jeśli jest_instancją(s, tekst):
        jeśli s.startswith('\ufeff'):
            podnieś JSONDecodeError("nieoczekiwana BOM UTF-8 (dekoduj za pomocą utf-8-sig)",
                                  s, 0)
    inaczej:
        jeśli nie jest_instancją(s, (bajty, tablica_bajtów)):
            podnieś BłądTypu(f'obiektem JSON musi być tekst, bajty lub bytearray, '
                            f'nie {s.__class__.__name__}')
        s = s.decode(detect_encoding(s), 'surrogatepass')

    jeśli (cls jest Nic oraz object_hook jest Nic oraz
            parse_int jest Nic oraz parse_float jest Nic oraz
            parse_constant jest Nic oraz object_pairs_hook jest Nic
            oraz array_hook jest Nic oraz nie kw):
        zwróć _default_decoder.decode(s)
    jeśli cls jest Nic:
        cls = JSONDecoder
    jeśli object_hook jest nie Nic:
        kw['object_hook'] = object_hook
    jeśli object_pairs_hook jest nie Nic:
        kw['object_pairs_hook'] = object_pairs_hook
    jeśli array_hook jest nie Nic:
        kw['array_hook'] = array_hook
    jeśli parse_float jest nie Nic:
        kw['parse_float'] = parse_float
    jeśli parse_int jest nie Nic:
        kw['parse_int'] = parse_int
    jeśli parse_constant jest nie Nic:
        kw['parse_constant'] = parse_constant
    zwróć cls(**kw).decode(s)


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "2.0.9"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
