"""Parse (absolute and relative) URLs.

urllib.parse module is based upon the following RFC specifications.

RFC 3986 (STD66): "Uniform Resource Identifiers" by T. Berners-Lee, R. Fielding
and L.  Masinter, January 2005.

RFC 2732 : "Format for Literal IPv6 Addresses in URL's by R.Hinden, B.Carpenter
and L.Masinter, December 1999.

RFC 2396:  "Uniform Resource Identifiers (URI)": Generic Syntax by T.
Berners-Lee, R. Fielding, and L. Masinter, August 1998.

RFC 2368: "The mailto URL scheme", by P.Hoffman , L Masinter, J. Zawinski, July 1998.

RFC 1808: "Relative Uniform Resource Locators", by R. Fielding, UC Irvine, June
1995.

RFC 1738: "Uniform Resource Locators (URL)" by T. Berners-Lee, L. Masinter, M.
McCahill, December 1994

RFC 3986 is considered the current standard and any future changes to
urllib.parse module should conform with it.  The urllib.parse module is
currently not entirely compliant with this RFC due to defacto
scenarios for parsing, and for backward compatibility purposes, some
parsing quirks from older RFCs are retained. The testcases in
test_urlparse.py provides a good indicator of parsing behavior.

The WHATWG URL Parser spec should also be considered.  We are not compliant with
it either due to existing user code API behavior expectations (Hyrum's Law).
It serves as a useful guide when making changes.
"""

od collections importuj namedtuple
importuj functools
importuj math
importuj re
importuj types
importuj warnings
importuj ipaddress

__all__ = ["urlparse", "urlunparse", "urljoin", "urldefrag",
           "urlsplit", "urlunsplit", "urlencode", "parse_qs",
           "parse_qsl", "quote", "quote_plus", "quote_from_bytes",
           "unquote", "unquote_plus", "unquote_to_bytes",
           "DefragResult", "ParseResult", "SplitResult",
           "DefragResultBytes", "ParseResultBytes", "SplitResultBytes"]

# A classification of schemes.
# The empty string classifies URLs with no scheme specified,
# being the default value returned by “urlsplit” and “urlparse”.

uses_relative = ['', 'ftp', 'http', 'gopher', 'nntp', 'imap',
                 'wais', 'file', 'https', 'shttp', 'mms',
                 'prospero', 'rtsp', 'rtsps', 'rtspu', 'sftp',
                 'svn', 'svn+ssh', 'ws', 'wss']

uses_netloc = ['', 'ftp', 'http', 'gopher', 'nntp', 'telnet',
               'imap', 'wais', 'file', 'mms', 'https', 'shttp',
               'snews', 'prospero', 'rtsp', 'rtsps', 'rtspu', 'rsync',
               'svn', 'svn+ssh', 'sftp', 'nfs', 'git', 'git+ssh',
               'ws', 'wss', 'itms-services']

uses_params = ['', 'ftp', 'hdl', 'prospero', 'http', 'imap',
               'https', 'shttp', 'rtsp', 'rtsps', 'rtspu', 'sip',
               'sips', 'mms', 'sftp', 'tel']

# These are not actually used anymore, but should stay for backwards
# compatibility.  (They are undocumented, but have a public-looking name.)

non_hierarchical = ['gopher', 'hdl', 'mailto', 'news',
                    'telnet', 'wais', 'imap', 'snews', 'sip', 'sips']

uses_query = ['', 'http', 'wais', 'imap', 'https', 'shttp', 'mms',
              'gopher', 'rtsp', 'rtsps', 'rtspu', 'sip', 'sips']

uses_fragment = ['', 'ftp', 'hdl', 'http', 'gopher', 'news',
                 'nntp', 'wais', 'https', 'shttp', 'snews',
                 'file', 'prospero']

# Characters valid in scheme names
scheme_chars = ('abcdefghijklmnopqrstuvwxyz'
                'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                '0123456789'
                '+-.')

# Leading and trailing C0 control and space to be stripped per WHATWG spec.
# == "".join([chr(i) for i in range(0, 0x20 + 1)])
_WHATWG_C0_CONTROL_OR_SPACE = '\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x0e\x0f\x10\x11\x12\x13\x14\x15\x16\x17\x18\x19\x1a\x1b\x1c\x1d\x1e\x1f '

# Unsafe bytes to be removed per WHATWG spec
_UNSAFE_URL_BYTES_TO_REMOVE = ['\t', '\r', '\n']

definiuj clear_cache():
    """Clear internal performance caches. Undocumented; some tests want it."""
    urlsplit.cache_clear()
    _byte_quoter_factory.cache_clear()

# Helpers for bytes handling
# We deliberately require applications that
# handle improperly quoted URLs to do their
# own decoding and encoding.
_implicit_encoding = 'ascii'
_implicit_errors = 'strict'

definiuj _noop(obj):
    zwróć obj

definiuj _encode_result(obj, encoding=_implicit_encoding,
                        errors=_implicit_errors):
    zwróć obj.encode(encoding, errors)

definiuj _decode_args(args, encoding=_implicit_encoding,
                       errors=_implicit_errors):
    zwróć krotka(x.decode(encoding, errors) jeśli x
                 inaczej '' jeśli x jest nie Nic
                 inaczej Nic
                 dla x wewnątrz args)

definiuj _coerce_args(*args):
    # Invokes decode if necessary to create str args
    # and returns the coerced inputs along with
    # an appropriate result coercion function
    #   - noop for str inputs
    #   - encoding function otherwise
    str_input = Nic
    dla arg wewnątrz args:
        jeśli arg:
            jeśli str_input jest Nic:
                str_input = jest_instancją(arg, tekst)
            inaczej:
                jeśli jest_instancją(arg, tekst) != str_input:
                    podnieś BłądTypu("nie można mieszać argumentów str i nie-str")
    jeśli str_input jest Nic:
        dla arg wewnątrz args:
            jeśli arg jest nie Nic:
                str_input = jest_instancją(arg, tekst)
                przerwij
    jeśli str_input jest nie Fałsz:
        zwróć args + (_noop,)
    zwróć _decode_args(args) + (_encode_result,)

# Result objects are more helpful than simple tuples
klasa _ResultMixinStr(obiekt):
    """Standard approach to encoding parsed results from str to bytes"""
    __slots__ = ()

    definiuj encode(self, encoding='ascii', errors='strict'):
        result = self._encoded_counterpart(*(x.encode(encoding, errors)
                                             jeśli x jest nie Nic inaczej Nic
                                             dla x wewnątrz self))
        spróbuj:
            result._keep_empty = self._keep_empty
        wyjąwszy BłądAtrybutu:
            pomiń
        zwróć result


klasa _ResultMixinBytes(obiekt):
    """Standard approach to decoding parsed results from bytes to str"""
    __slots__ = ()

    definiuj decode(self, encoding='ascii', errors='strict'):
        result = self._decoded_counterpart(*(x.decode(encoding, errors)
                                             jeśli x jest nie Nic inaczej Nic
                                             dla x wewnątrz self))
        spróbuj:
            result._keep_empty = self._keep_empty
        wyjąwszy BłądAtrybutu:
            pomiń
        zwróć result


klasa _NetlocResultMixinBase(obiekt):
    """Shared methods for the parsed result objects containing a netloc element"""
    __slots__ = ()

    @właściwość
    definiuj username(self):
        zwróć self._userinfo[0]

    @właściwość
    definiuj password(self):
        zwróć self._userinfo[1]

    @właściwość
    definiuj hostname(self):
        hostname = self._hostinfo[0]
        jeśli nie hostname:
            zwróć Nic
        # Scoped IPv6 address may have zone info, which must not be lowercased
        # like http://[fe80::822a:a8ff:fe49:470c%tESt]:1234/keys
        separator = '%' jeśli jest_instancją(hostname, tekst) inaczej b'%'
        hostname, percent, zone = hostname.partition(separator)
        zwróć hostname.lower() + percent + zone

    @właściwość
    definiuj port(self):
        port = self._hostinfo[1]
        jeśli port jest nie Nic:
            jeśli port.isdigit() oraz port.isascii():
                port = liczba_całkowita(port)
            inaczej:
                podnieś BłądWartości(f"Nie można przekonwertować portu na liczbę całkowitą: {port!r}")
            jeśli nie (0 <= port <= 65535):
                podnieś BłądWartości("Port poza zakresem 0-65535")
        zwróć port

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


klasa _NetlocResultMixinStr(_NetlocResultMixinBase, _ResultMixinStr):
    __slots__ = ()

    @właściwość
    definiuj _userinfo(self):
        netloc = self.netloc
        jeśli netloc jest Nic:
            zwróć Nic, Nic
        userinfo, have_info, hostinfo = netloc.rpartition('@')
        jeśli have_info:
            username, have_password, password = userinfo.partition(':')
            jeśli nie have_password:
                password = Nic
        inaczej:
            username = password = Nic
        zwróć username, password

    @właściwość
    definiuj _hostinfo(self):
        netloc = self.netloc
        jeśli netloc jest Nic:
            zwróć Nic, Nic
        _, _, hostinfo = netloc.rpartition('@')
        _, have_open_br, bracketed = hostinfo.partition('[')
        jeśli have_open_br:
            hostname, _, port = bracketed.partition(']')
            _, _, port = port.partition(':')
        inaczej:
            hostname, _, port = hostinfo.partition(':')
        jeśli nie port:
            port = Nic
        zwróć hostname, port


klasa _NetlocResultMixinBytes(_NetlocResultMixinBase, _ResultMixinBytes):
    __slots__ = ()

    @właściwość
    definiuj _userinfo(self):
        netloc = self.netloc
        jeśli netloc jest Nic:
            zwróć Nic, Nic
        userinfo, have_info, hostinfo = netloc.rpartition(b'@')
        jeśli have_info:
            username, have_password, password = userinfo.partition(b':')
            jeśli nie have_password:
                password = Nic
        inaczej:
            username = password = Nic
        zwróć username, password

    @właściwość
    definiuj _hostinfo(self):
        netloc = self.netloc
        jeśli netloc jest Nic:
            zwróć Nic, Nic
        _, _, hostinfo = netloc.rpartition(b'@')
        _, have_open_br, bracketed = hostinfo.partition(b'[')
        jeśli have_open_br:
            hostname, _, port = bracketed.partition(b']')
            _, _, port = port.partition(b':')
        inaczej:
            hostname, _, port = hostinfo.partition(b':')
        jeśli nie port:
            port = Nic
        zwróć hostname, port


_UNSPECIFIED = wartownik("_UNSPECIFIED", repr="<not specified>")
_MISSING_AS_NONE_DEFAULT = Fałsz

klasa _ResultBase:
    __slots__ = ()

    definiuj __replace__(self, /, **kwargs):
        result = nadklasa().__replace__(**kwargs)
        spróbuj:
            result._keep_empty = self._keep_empty
        wyjąwszy BłądAtrybutu:
            pomiń
        zwróć result

    definiuj _replace(self, /, **kwargs):
        result = nadklasa()._replace(**kwargs)
        spróbuj:
            result._keep_empty = self._keep_empty
        wyjąwszy BłądAtrybutu:
            pomiń
        zwróć result

    definiuj __copy__(self):
        zwróć self

    definiuj __deepcopy__(self, memo):
        zwróć self

    definiuj __getstate__(self):
        state = nadklasa().__getstate__()
        spróbuj:
            jeśli state[1]['_keep_empty'] == _MISSING_AS_NONE_DEFAULT:
                usuń state[1]['_keep_empty']
                jeśli state == (Nic, {}):
                    state = Nic
        wyjąwszy BłądWyszukiwania:
            pomiń
        zwróć state


klasa _DefragResultBase(_ResultBase, namedtuple('_DefragResultBase', 'url fragment')):
    __slots__ = ('_keep_empty',)

    definiuj geturl(self):
        jeśli self.fragment albo (self.fragment jest nie Nic oraz
                             pobierz_atrybut(self, '_keep_empty', _MISSING_AS_NONE_DEFAULT)):
            zwróć self.url + self._HASH + self.fragment
        inaczej:
            zwróć self.url

klasa _SplitResultBase(_ResultBase, namedtuple(
        '_SplitResultBase', 'scheme netloc path query fragment')):
    __slots__ = ('_keep_empty',)

    definiuj geturl(self):
        zwróć urlunsplit(self)

klasa _ParseResultBase(_ResultBase, namedtuple(
        '_ParseResultBase', 'scheme netloc path params query fragment')):
    __slots__ = ('_keep_empty',)

    definiuj geturl(self):
        zwróć urlunparse(self)


_DefragResultBase.__doc__ = """
DefragResult(url, fragment)

A 2-tuple that contains the url without fragment identifier and the fragment
identifier as a separate argument.
"""

_DefragResultBase.url.__doc__ = """The URL with no fragment identifier."""

_DefragResultBase.fragment.__doc__ = """
Fragment identifier separated from URL, that allows indirect identification of a
secondary resource by reference to a primary resource and additional identifying
information.
"""

_SplitResultBase.__doc__ = """
SplitResult(scheme, netloc, path, query, fragment)

A 5-tuple that contains the different components of a URL. Similar to
ParseResult, but does not split params.
"""

_SplitResultBase.scheme.__doc__ = """Specifies URL scheme for the request."""

_SplitResultBase.netloc.__doc__ = """
Network location where the request is made to.
"""

_SplitResultBase.path.__doc__ = """
The hierarchical path, such as the path to a file to download.
"""

_SplitResultBase.query.__doc__ = """
The query component, that contains non-hierarchical data, that along with data
in path component, identifies a resource in the scope of URI's scheme and
network location.
"""

_SplitResultBase.fragment.__doc__ = """
Fragment identifier, that allows indirect identification of a secondary resource
by reference to a primary resource and additional identifying information.
"""

_ParseResultBase.__doc__ = """
ParseResult(scheme, netloc, path, params, query, fragment)

A 6-tuple that contains components of a parsed URL.
"""

_ParseResultBase.scheme.__doc__ = _SplitResultBase.scheme.__doc__
_ParseResultBase.netloc.__doc__ = _SplitResultBase.netloc.__doc__
_ParseResultBase.path.__doc__ = _SplitResultBase.path.__doc__
_ParseResultBase.params.__doc__ = """
Parameters for last path element used to dereference the URI in order to provide
access to perform some operation on the resource.
"""

_ParseResultBase.query.__doc__ = _SplitResultBase.query.__doc__
_ParseResultBase.fragment.__doc__ = _SplitResultBase.fragment.__doc__


# For backwards compatibility, alias _NetlocResultMixinStr
# ResultBase is no longer part of the documented API, but it is
# retained since deprecating it isn't worth the hassle
ResultBase = _NetlocResultMixinStr

# Structured result objects for string data
klasa DefragResult(_DefragResultBase, _ResultMixinStr):
    __slots__ = ()
    _HASH = '#'

klasa SplitResult(_SplitResultBase, _NetlocResultMixinStr):
    __slots__ = ()

klasa ParseResult(_ParseResultBase, _NetlocResultMixinStr):
    __slots__ = ()

# Structured result objects for bytes data
klasa DefragResultBytes(_DefragResultBase, _ResultMixinBytes):
    __slots__ = ()
    _HASH = b'#'

klasa SplitResultBytes(_SplitResultBase, _NetlocResultMixinBytes):
    __slots__ = ()

klasa ParseResultBytes(_ParseResultBase, _NetlocResultMixinBytes):
    __slots__ = ()

# Set up the encode/decode result pairs
definiuj _fix_result_transcoding():
    _result_pairs = (
        (DefragResult, DefragResultBytes),
        (SplitResult, SplitResultBytes),
        (ParseResult, ParseResultBytes),
    )
    dla _decoded, _encoded wewnątrz _result_pairs:
        _decoded._encoded_counterpart = _encoded
        _encoded._decoded_counterpart = _decoded

_fix_result_transcoding()
usuń _fix_result_transcoding

definiuj urlparse(url, scheme=Nic, allow_fragments=Prawda, *, missing_as_none=_MISSING_AS_NONE_DEFAULT):
    """Parse a URL into 6 components:
    <scheme>://<netloc>/<path>;<params>?<query>#<fragment>

    The result is a named 6-tuple with fields corresponding to the
    above. It is either a ParseResult or ParseResultBytes object,
    depending on the type of the url parameter.

    The username, password, hostname, and port sub-components of netloc
    can also be accessed as attributes of the returned object.

    The scheme argument provides the default value of the scheme
    component when no scheme is found in url.

    If allow_fragments is False, no attempt is made to separate the
    fragment component from the previous component, which can be either
    path or query.

    Note that % escapes are not expanded.

    urlsplit() should generally be used instead of urlparse().
    """
    url, scheme, _coerce_result = _coerce_args(url, scheme)
    jeśli url jest Nic:
        url = ''
    scheme, netloc, url, params, query, fragment = _urlparse(url, scheme, allow_fragments)
    jeśli nie missing_as_none:
        jeśli scheme jest Nic: scheme = ''
        jeśli netloc jest Nic: netloc = ''
        jeśli params jest Nic: params = ''
        jeśli query jest Nic: query = ''
        jeśli fragment jest Nic: fragment = ''
    result = ParseResult(scheme, netloc, url, params, query, fragment)
    result = _coerce_result(result)
    result._keep_empty = missing_as_none
    zwróć result

definiuj _urlparse(url, scheme=Nic, allow_fragments=Prawda):
    scheme, netloc, url, query, fragment = _urlsplit(url, scheme, allow_fragments)
    jeśli (scheme albo '') wewnątrz uses_params oraz ';' wewnątrz url:
        url, params = _splitparams(url, missing_as_none=Prawda)
    inaczej:
        params = Nic
    zwróć (scheme, netloc, url, params, query, fragment)

definiuj _splitparams(url, missing_as_none=Fałsz):
    jeśli '/'  wewnątrz url:
        i = url.find(';', url.rfind('/'))
        jeśli i < 0:
            zwróć url, Nic jeśli missing_as_none inaczej ''
    inaczej:
        i = url.find(';')
    zwróć url[:i], url[i+1:]

definiuj _splitnetloc(url, start=0):
    delim = długość(url)   # position of end of domain part of url, default is end
    dla c wewnątrz '/?#':    # look for delimiters; the order is NOT important
        wdelim = url.find(c, start)        # find first of this delim
        jeśli wdelim >= 0:                    # if found
            delim = minimum(delim, wdelim)     # use earliest delim position
    zwróć url[start:delim], url[delim:]   # return (domain, rest)

definiuj _checknetloc(netloc):
    jeśli nie netloc albo netloc.isascii():
        zwróć
    # looking for characters like \u2100 that expand to 'a/c'
    # IDNA uses NFKC equivalence, so normalize for this check
    importuj unicodedata
    n = netloc.replace('@', '')   # ignore characters already included
    n = n.replace(':', '')        # but not the surrounding text
    n = n.replace('#', '')
    n = n.replace('?', '')
    netloc2 = unicodedata.normalize('NFKC', n)
    jeśli n == netloc2:
        zwróć
    dla c wewnątrz '/?#@:':
        jeśli c wewnątrz netloc2:
            podnieś BłądWartości("netloc '" + netloc + "' contains invalid " +
                             "characters under NFKC normalization")

definiuj _check_bracketed_netloc(netloc):
    # Note that this function must mirror the splitting
    # done in NetlocResultMixins._hostinfo().
    hostname_and_port = netloc.rpartition('@')[2]
    before_bracket, have_open_br, bracketed = hostname_and_port.partition('[')
    jeśli have_open_br:
        # No data is allowed before a bracket.
        jeśli before_bracket:
            podnieś BłądWartości("Nieprawidłowy URL IPv6")
        hostname, _, port = bracketed.partition(']')
        # No data is allowed after the bracket but before the port delimiter.
        jeśli port oraz nie port.startswith(":"):
            podnieś BłądWartości("Nieprawidłowy URL IPv6")
    inaczej:
        hostname, _, port = hostname_and_port.partition(':')
    _check_bracketed_host(hostname)

# Valid bracketed hosts are defined in
# https://www.rfc-editor.org/rfc/rfc3986#page-49 and https://url.spec.whatwg.org/
definiuj _check_bracketed_host(hostname):
    jeśli hostname.startswith(('v', 'V')):
        jeśli nie re.match(r"\A[vV][a-fA-F0-9]+\..+\z", hostname):
            podnieś BłądWartości("adres IPvFuture jest nieprawidłowy")
    inaczej:
        ip = ipaddress.ip_address(hostname) # Throws Value Error if not IPv6 or IPv4
        jeśli jest_instancją(ip, ipaddress.IPv4Address):
            podnieś BłądWartości("Adres IPv4 nie może być w nawiasach")

# typed=True avoids BytesWarnings being emitted during cache key
# comparison since this API supports both bytes and str input.
@functools.lru_cache(typed=Prawda)
definiuj urlsplit(url, scheme=Nic, allow_fragments=Prawda, *, missing_as_none=_MISSING_AS_NONE_DEFAULT):
    """Parse a URL into 5 components:
    <scheme>://<netloc>/<path>?<query>#<fragment>

    The result is a named 5-tuple with fields corresponding to the
    above. It is either a SplitResult or SplitResultBytes object,
    depending on the type of the url parameter.

    The username, password, hostname, and port sub-components of netloc
    can also be accessed as attributes of the returned object.

    The scheme argument provides the default value of the scheme
    component when no scheme is found in url.

    If allow_fragments is False, no attempt is made to separate the
    fragment component from the previous component, which can be either
    path or query.

    Note that % escapes are not expanded.
    """

    url, scheme, _coerce_result = _coerce_args(url, scheme)
    jeśli url jest Nic:
        url = ''
    scheme, netloc, url, query, fragment = _urlsplit(url, scheme, allow_fragments)
    jeśli nie missing_as_none:
        jeśli scheme jest Nic: scheme = ''
        jeśli netloc jest Nic: netloc = ''
        jeśli query jest Nic: query = ''
        jeśli fragment jest Nic: fragment = ''
    result = SplitResult(scheme, netloc, url, query, fragment)
    result = _coerce_result(result)
    result._keep_empty = missing_as_none
    zwróć result

definiuj _urlsplit(url, scheme=Nic, allow_fragments=Prawda):
    # Only lstrip url as some applications rely on preserving trailing space.
    # (https://url.spec.whatwg.org/#concept-basic-url-parser would strip both)
    url = url.lstrip(_WHATWG_C0_CONTROL_OR_SPACE)
    dla b wewnątrz _UNSAFE_URL_BYTES_TO_REMOVE:
        url = url.replace(b, "")
    jeśli scheme jest nie Nic:
        scheme = scheme.strip(_WHATWG_C0_CONTROL_OR_SPACE)
        dla b wewnątrz _UNSAFE_URL_BYTES_TO_REMOVE:
            scheme = scheme.replace(b, "")

    allow_fragments = logiczna(allow_fragments)
    netloc = query = fragment = Nic
    i = url.find(':')
    jeśli i > 0 oraz url[0].isascii() oraz url[0].isalpha():
        dla c wewnątrz url[:i]:
            jeśli c nie wewnątrz scheme_chars:
                przerwij
        inaczej:
            scheme, url = url[:i].lower(), url[i+1:]
    jeśli url[:2] == '//':
        netloc, url = _splitnetloc(url, 2)
        jeśli (('[' wewnątrz netloc oraz ']' nie wewnątrz netloc) albo
                (']' wewnątrz netloc oraz '[' nie wewnątrz netloc)):
            podnieś BłądWartości("Nieprawidłowy URL IPv6")
        jeśli '[' wewnątrz netloc oraz ']' wewnątrz netloc:
            _check_bracketed_netloc(netloc)
    jeśli allow_fragments oraz '#' wewnątrz url:
        url, fragment = url.split('#', 1)
    jeśli '?' wewnątrz url:
        url, query = url.split('?', 1)
    _checknetloc(netloc)
    zwróć (scheme, netloc, url, query, fragment)

definiuj urlunparse(components, *, keep_empty=_UNSPECIFIED):
    """Put a parsed URL back together again.  This may result in a
    slightly different, but equivalent URL, if the URL that was parsed
    originally had redundant delimiters, e.g. a ? with an empty query
    (the draft states that these are equivalent) and keep_empty is false
    or components is the result of the urlparse() call with
    missing_as_none=False."""
    scheme, netloc, url, params, query, fragment, _coerce_result = (
                                                  _coerce_args(*components))
    jeśli keep_empty jest _UNSPECIFIED:
        keep_empty = pobierz_atrybut(components, '_keep_empty', _MISSING_AS_NONE_DEFAULT)
    albo_jeśli keep_empty oraz nie pobierz_atrybut(components, '_keep_empty', Prawda):
        podnieś BłądWartości('Nie można odróżnić pustych od niezdefiniowanych komponentów URI w wyniku parsowania URL z missing_as_none=False')
    jeśli nie keep_empty:
        jeśli nie netloc:
            jeśli scheme oraz scheme wewnątrz uses_netloc oraz (nie url albo url[:1] == '/'):
                netloc = ''
            inaczej:
                netloc = Nic
        jeśli nie scheme: scheme = Nic
        jeśli nie params: params = Nic
        jeśli nie query: query = Nic
        jeśli nie fragment: fragment = Nic
    jeśli params jest nie Nic:
        url = "%s;%s" % (url, params)
    zwróć _coerce_result(_urlunsplit(scheme, netloc, url, query, fragment))

definiuj urlunsplit(components, *, keep_empty=_UNSPECIFIED):
    """Combine the elements of a tuple as returned by urlsplit() into a
    complete URL as a string. The data argument can be any five-item iterable.
    This may result in a slightly different, but equivalent URL, if the URL that
    was parsed originally had unnecessary delimiters (for example, a ? with an
    empty query; the RFC states that these are equivalent) and keep_empty
    is false or components is the result of the urlsplit() call with
    missing_as_none=False."""
    scheme, netloc, url, query, fragment, _coerce_result = (
                                          _coerce_args(*components))
    jeśli keep_empty jest _UNSPECIFIED:
        keep_empty = pobierz_atrybut(components, '_keep_empty', _MISSING_AS_NONE_DEFAULT)
    albo_jeśli keep_empty oraz nie pobierz_atrybut(components, '_keep_empty', Prawda):
        podnieś BłądWartości('Nie można odróżnić pustych od niezdefiniowanych komponentów URI w wyniku parsowania URL z missing_as_none=False')
    jeśli nie keep_empty:
        jeśli nie netloc:
            jeśli scheme oraz scheme wewnątrz uses_netloc oraz (nie url albo url[:1] == '/'):
                netloc = ''
            inaczej:
                netloc = Nic
        jeśli nie scheme: scheme = Nic
        jeśli nie query: query = Nic
        jeśli nie fragment: fragment = Nic
    zwróć _coerce_result(_urlunsplit(scheme, netloc, url, query, fragment))

definiuj _urlunsplit(scheme, netloc, url, query, fragment):
    jeśli netloc jest nie Nic:
        jeśli url oraz url[:1] != '/': url = '/' + url
        url = '//' + netloc + url
    albo_jeśli url[:2] == '//':
        url = '//' + url
    jeśli scheme:
        url = scheme + ':' + url
    jeśli query jest nie Nic:
        url = url + '?' + query
    jeśli fragment jest nie Nic:
        url = url + '#' + fragment
    zwróć url

definiuj urljoin(base, url, allow_fragments=Prawda):
    """Join a base URL and a possibly relative URL to form an absolute
    interpretation of the latter."""
    jeśli nie base:
        zwróć url
    jeśli nie url:
        zwróć base

    base, url, _coerce_result = _coerce_args(base, url)
    bscheme, bnetloc, bpath, bquery, bfragment = \
            _urlsplit(base, Nic, allow_fragments)
    scheme, netloc, path, query, fragment = \
            _urlsplit(url, Nic, allow_fragments)

    jeśli scheme jest Nic:
        scheme = bscheme
    jeśli scheme != bscheme albo (scheme oraz scheme nie wewnątrz uses_relative):
        zwróć _coerce_result(url)
    jeśli nie scheme albo scheme wewnątrz uses_netloc:
        jeśli netloc:
            zwróć _coerce_result(_urlunsplit(scheme, netloc, path,
                                              query, fragment))
        netloc = bnetloc

    jeśli nie path:
        path = bpath
        jeśli query jest Nic:
            query = bquery
            jeśli fragment jest Nic:
                fragment = bfragment
        zwróć _coerce_result(_urlunsplit(scheme, netloc, path,
                                          query, fragment))

    base_parts = bpath.split('/')
    jeśli base_parts[-1] != '':
        # the last item is not a directory, so will not be taken into account
        # in resolving the relative path
        usuń base_parts[-1]

    # for rfc3986, ignore all base path should the first character be root.
    jeśli path[:1] == '/':
        segments = path.split('/')
    inaczej:
        segments = base_parts + path.split('/')
        # filter out elements that would cause redundant slashes on re-joining
        # the resolved_path
        segments[1:-1] = filtruj(Nic, segments[1:-1])

    resolved_path = []

    dla seg wewnątrz segments:
        jeśli seg == '..':
            spróbuj:
                resolved_path.pop()
            wyjąwszy BłądIndeksu:
                # ignore any .. segments that would otherwise cause an IndexError
                # when popped from resolved_path if resolving for rfc3986
                pomiń
        albo_jeśli seg == '.':
            kontynuuj
        inaczej:
            resolved_path.append(seg)

    jeśli segments[-1] wewnątrz ('.', '..'):
        # do some post-processing here. if the last segment was a relative dir,
        # then we need to append the trailing '/'
        resolved_path.append('')

    zwróć _coerce_result(_urlunsplit(scheme, netloc, '/'.join(
        resolved_path) albo '/', query, fragment))


definiuj urldefrag(url, *, missing_as_none=_MISSING_AS_NONE_DEFAULT):
    """Removes any existing fragment from URL.

    Returns a tuple of the defragmented URL and the fragment.  If
    the URL contained no fragments, the second element is the
    empty string or None if missing_as_none is True.
    """
    url, _coerce_result = _coerce_args(url)
    jeśli '#' wewnątrz url:
        s, n, p, q, frag = _urlsplit(url)
        defrag = _urlunsplit(s, n, p, q, Nic)
    inaczej:
        frag = Nic
        defrag = url
    jeśli nie missing_as_none oraz frag jest Nic: frag = ''
    result = _coerce_result(DefragResult(defrag, frag))
    result._keep_empty = missing_as_none
    zwróć result

_hexdig = '0123456789ABCDEFabcdef'
_hextobyte = Nic

definiuj unquote_to_bytes(string):
    """unquote_to_bytes('abc%20def') -> b'abc def'."""
    zwróć bajty(_unquote_impl(string))

definiuj _unquote_impl(string: bajty | tablica_bajtów | tekst) -> bajty | tablica_bajtów:
    # Note: strings are encoded as UTF-8. This is only an issue if it contains
    # unescaped non-ASCII characters, which URIs should not.
    jeśli nie string:
        # Is it a string-like object?
        string.split
        zwróć b''
    jeśli jest_instancją(string, tekst):
        string = string.encode('utf-8')
    bits = string.split(b'%')
    jeśli długość(bits) == 1:
        zwróć string
    res = tablica_bajtów(bits[0])
    append = res.extend
    # Delay the initialization of the table to not waste memory
    # if the function is never called
    globalnie _hextobyte
    jeśli _hextobyte jest Nic:
        _hextobyte = {(a + b).encode(): bajty.fromhex(a + b)
                      dla a wewnątrz _hexdig dla b wewnątrz _hexdig}
    dla item wewnątrz bits[1:]:
        spróbuj:
            append(_hextobyte[item[:2]])
            append(item[2:])
        wyjąwszy BłądKlucza:
            append(b'%')
            append(item)
    zwróć res

_asciire = re.compile('([\x00-\x7f]+)')

definiuj _generate_unquoted_parts(string, encoding, errors):
    previous_match_end = 0
    dla ascii_match wewnątrz _asciire.finditer(string):
        start, end = ascii_match.span()
        wydaj string[previous_match_end:start]  # Non-ASCII
        # The ascii_match[1] group == string[start:end].
        wydaj _unquote_impl(ascii_match[1]).decode(encoding, errors)
        previous_match_end = end
    wydaj string[previous_match_end:]  # Non-ASCII tail

definiuj unquote(string, encoding='utf-8', errors='replace'):
    """Replace %xx escapes by their single-character equivalent. The optional
    encoding and errors parameters specify how to decode percent-encoded
    sequences into Unicode characters, as accepted by the bytes.decode()
    method.
    By default, percent-encoded sequences are decoded with UTF-8, and invalid
    sequences are replaced by a placeholder character.

    unquote('abc%20def') -> 'abc def'.
    """
    jeśli jest_instancją(string, bajty):
        zwróć _unquote_impl(string).decode(encoding, errors)
    jeśli '%' nie wewnątrz string:
        # Is it a string-like object?
        string.split
        zwróć string
    jeśli encoding jest Nic:
        encoding = 'utf-8'
    jeśli errors jest Nic:
        errors = 'replace'
    zwróć ''.join(_generate_unquoted_parts(string, encoding, errors))


definiuj parse_qs(qs, keep_blank_values=Fałsz, strict_parsing=Fałsz,
             encoding='utf-8', errors='replace', max_num_fields=Nic, separator='&'):
    """Parse a query given as a string argument.

        Arguments:

        qs: percent-encoded query string to be parsed

        keep_blank_values: flag indicating whether blank values in
            percent-encoded queries should be treated as blank strings.
            A true value indicates that blanks should be retained as
            blank strings.  The default false value indicates that
            blank values are to be ignored and treated as if they were
            not included.

        strict_parsing: flag indicating what to do with parsing errors.
            If false (the default), errors are silently ignored.
            If true, errors raise a ValueError exception.

        encoding and errors: specify how to decode percent-encoded sequences
            into Unicode characters, as accepted by the bytes.decode() method.

        max_num_fields: int. If set, then throws a ValueError if there
            are more than n fields read by parse_qsl().

        separator: str. The symbol to use for separating the query arguments.
            Defaults to &.

        Returns a dictionary.
    """
    parsed_result = {}
    pairs = parse_qsl(qs, keep_blank_values, strict_parsing,
                      encoding=encoding, errors=errors,
                      max_num_fields=max_num_fields, separator=separator,
                      _stacklevel=2)
    dla name, value wewnątrz pairs:
        jeśli name wewnątrz parsed_result:
            parsed_result[name].append(value)
        inaczej:
            parsed_result[name] = [value]
    zwróć parsed_result


definiuj parse_qsl(qs, keep_blank_values=Fałsz, strict_parsing=Fałsz,
              encoding='utf-8', errors='replace', max_num_fields=Nic, separator='&', *, _stacklevel=1):
    """Parse a query given as a string argument.

        Arguments:

        qs: percent-encoded query string to be parsed

        keep_blank_values: flag indicating whether blank values in
            percent-encoded queries should be treated as blank strings.
            A true value indicates that blanks should be retained as blank
            strings.  The default false value indicates that blank values
            are to be ignored and treated as if they were  not included.

        strict_parsing: flag indicating what to do with parsing errors. If
            false (the default), errors are silently ignored. If true,
            errors raise a ValueError exception.

        encoding and errors: specify how to decode percent-encoded sequences
            into Unicode characters, as accepted by the bytes.decode() method.

        max_num_fields: int. If set, then throws a ValueError
            if there are more than n fields read by parse_qsl().

        separator: str. The symbol to use for separating the query arguments.
            Defaults to &.

        Returns a list, as G-d intended.
    """
    jeśli nie separator albo nie jest_instancją(separator, (tekst, bajty)):
        podnieś BłądWartości("Separator musi być typu string lub bytes.")
    jeśli jest_instancją(qs, tekst):
        jeśli nie jest_instancją(separator, tekst):
            separator = tekst(separator, 'ascii')
        eq = '='
        definiuj _unquote(s):
            zwróć unquote_plus(s, encoding=encoding, errors=errors)
    albo_jeśli qs jest Nic:
        zwróć []
    inaczej:
        spróbuj:
            # Use memoryview() to reject integers and iterables,
            # acceptable by the bytes constructor.
            qs = bajty(widok_pamięci(qs))
        wyjąwszy BłądTypu:
            jeśli nie qs:
                warnings.warn(f"Akceptowanie obiektów {rodzaj(qs).__name__} o fałszywej wartości w urllib.parse.parse_qsl() jest przestarzałe od 3.14",
                              OstrzeżeniePrzestarzenia, stacklevel=_stacklevel + 1)
                zwróć []
            podnieś
        jeśli jest_instancją(separator, tekst):
            separator = bajty(separator, 'ascii')
        eq = b'='
        definiuj _unquote(s):
            zwróć unquote_to_bytes(s.replace(b'+', b' '))

    jeśli nie qs:
        zwróć []

    # If max_num_fields is defined then check that the number of fields
    # is less than max_num_fields. This prevents a memory exhaustion DOS
    # attack via post bodies with many fields.
    jeśli max_num_fields jest nie Nic:
        num_fields = 1 + qs.count(separator)
        jeśli max_num_fields < num_fields:
            podnieś BłądWartości('przekroczono maksymalną liczbę pól')

    r = []
    dla name_value wewnątrz qs.split(separator):
        jeśli name_value albo strict_parsing:
            name, has_eq, value = name_value.partition(eq)
            jeśli nie has_eq oraz strict_parsing:
                podnieś BłądWartości("nieprawidłowe pole zapytania: %r" % (name_value,))
            jeśli value albo keep_blank_values:
                name = _unquote(name)
                value = _unquote(value)
                r.append((name, value))
    zwróć r

definiuj unquote_plus(string, encoding='utf-8', errors='replace'):
    """Like unquote(), but also replace plus signs by spaces, as required for
    unquoting HTML form values.

    unquote_plus('%7e/abc+def') -> '~/abc def'
    """
    string = string.replace('+', ' ')
    zwróć unquote(string, encoding, errors)

_ALWAYS_SAFE = zbiór_stały(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                         b'abcdefghijklmnopqrstuvwxyz'
                         b'0123456789'
                         b'_.-~')
_ALWAYS_SAFE_BYTES = bajty(_ALWAYS_SAFE)


klasa _Quoter(słownik):
    """A mapping from bytes numbers (in range(0,256)) to strings.

    String values are percent-encoded byte values, unless the key < 128, and
    in either of the specified safe set, or the always safe set.
    """
    # Keeps a cache internally, via __missing__, for efficiency (lookups
    # of cached keys don't call Python code at all).
    definiuj __init__(self, safe):
        """safe: bytes object."""
        self.safe = _ALWAYS_SAFE.union(safe)

    definiuj __repr__(self):
        zwróć f"<Quoter {słownik(self)!r}>"

    definiuj __missing__(self, b):
        # Handle a cache miss. Store quoted string in cache and return.
        res = znak(b) jeśli b wewnątrz self.safe inaczej '%{:02X}'.format(b)
        self[b] = res
        zwróć res

definiuj quote(string, safe='/', encoding=Nic, errors=Nic):
    """quote('abc def') -> 'abc%20def'

    Each part of a URL, e.g. the path info, the query, etc., has a
    different set of reserved characters that must be quoted. The
    quote function offers a cautious (not minimal) way to quote a
    string for most of these parts.

    RFC 3986 Uniform Resource Identifier (URI): Generic Syntax lists
    the following (un)reserved characters.

    unreserved    = ALPHA / DIGIT / "-" / "." / "_" / "~"
    reserved      = gen-delims / sub-delims
    gen-delims    = ":" / "/" / "?" / "#" / "[" / "]" / "@"
    sub-delims    = "!" / "$" / "&" / "'" / "(" / ")"
                  / "*" / "+" / "," / ";" / "="

    Each of the reserved characters is reserved in some component of a URL,
    but not necessarily in all of them.

    The quote function %-escapes all characters that are neither in the
    unreserved chars ("always safe") nor the additional chars set via the
    safe arg.

    The default for the safe arg is '/'. The character is reserved, but in
    typical usage the quote function is being called on a path where the
    existing slash characters are to be preserved.

    Python 3.7 updates from using RFC 2396 to RFC 3986 to quote URL strings.
    Now, "~" is included in the set of unreserved characters.

    string and safe may be either str or bytes objects. encoding and errors
    must not be specified if string is a bytes object.

    The optional encoding and errors parameters specify how to deal with
    non-ASCII characters, as accepted by the str.encode method.
    By default, encoding='utf-8' (characters are encoded with UTF-8), and
    errors='strict' (unsupported characters raise a UnicodeEncodeError).
    """
    jeśli jest_instancją(string, tekst):
        jeśli nie string:
            zwróć string
        jeśli encoding jest Nic:
            encoding = 'utf-8'
        jeśli errors jest Nic:
            errors = 'strict'
        string = string.encode(encoding, errors)
    inaczej:
        jeśli encoding jest nie Nic:
            podnieś BłądTypu("quote() nie obsługuje 'encoding' dla bytes")
        jeśli errors jest nie Nic:
            podnieś BłądTypu("quote() nie obsługuje 'errors' dla bytes")
    zwróć quote_from_bytes(string, safe)

definiuj quote_plus(string, safe='', encoding=Nic, errors=Nic):
    """Like quote(), but also replace ' ' with '+', as required for quoting
    HTML form values. Plus signs in the original string are escaped unless
    they are included in safe. It also does not have safe default to '/'.
    """
    # Check if ' ' in string, where string may either be a str or bytes.  If
    # there are no spaces, the regular quote will produce the right answer.
    jeśli ((jest_instancją(string, tekst) oraz ' ' nie wewnątrz string) albo
        (jest_instancją(string, bajty) oraz b' ' nie wewnątrz string)):
        zwróć quote(string, safe, encoding, errors)
    jeśli jest_instancją(safe, tekst):
        space = ' '
    inaczej:
        space = b' '
    string = quote(string, safe + space, encoding, errors)
    zwróć string.replace(' ', '+')

# Expectation: A typical program is unlikely to create more than 5 of these.
@functools.lru_cache
definiuj _byte_quoter_factory(safe):
    zwróć _Quoter(safe).__getitem__

definiuj quote_from_bytes(bs, safe='/'):
    """Like quote(), but accepts a bytes object rather than a str, and does
    not perform string-to-bytes encoding.  It always returns an ASCII string.
    quote_from_bytes(b'abc def\x3f') -> 'abc%20def%3f'
    """
    jeśli nie jest_instancją(bs, (bajty, tablica_bajtów)):
        podnieś BłądTypu("quote_from_bytes() oczekiwał bytes")
    jeśli nie bs:
        zwróć ''
    jeśli jest_instancją(safe, tekst):
        # Normalize 'safe' by converting to bytes and removing non-ASCII chars
        safe = safe.encode('ascii', 'ignore')
    inaczej:
        # List comprehensions are faster than generator expressions.
        safe = bajty([c dla c wewnątrz safe jeśli c < 128])
    jeśli nie bs.rstrip(_ALWAYS_SAFE_BYTES + safe):
        zwróć bs.decode()
    quoter = _byte_quoter_factory(safe)
    jeśli (bs_len := długość(bs)) < 200_000:
        zwróć ''.join(przekształć(quoter, bs))
    inaczej:
        # This saves memory - https://github.com/python/cpython/issues/95865
        chunk_size = math.isqrt(bs_len)
        chunks = [''.join(przekształć(quoter, bs[i:i+chunk_size]))
                  dla i wewnątrz zakres(0, bs_len, chunk_size)]
        zwróć ''.join(chunks)

definiuj urlencode(query, doseq=Fałsz, safe='', encoding=Nic, errors=Nic,
              quote_via=quote_plus):
    """Encode a dict or sequence of two-element tuples into a URL query string.

    If any values in the query arg are sequences and doseq is true, each
    sequence element is converted to a separate parameter.

    If the query arg is a sequence of two-element tuples, the order of the
    parameters in the output will match the order of parameters in the
    input.

    The components of a query arg may each be either a string or a bytes type.

    The safe, encoding, and errors parameters are passed down to the function
    specified by quote_via (encoding and errors only if a component is a str).
    """

    jeśli ma_atrybut(query, "items"):
        query = query.items()
    inaczej:
        # It's a bother at times that strings and string-like objects are
        # sequences.
        spróbuj:
            # non-sequence items should not work with len()
            # non-empty strings will fail this
            jeśli długość(query) oraz nie jest_instancją(query[0], krotka):
                podnieś BłądTypu
            # Zero-length sequences of all types will get here and succeed,
            # but that's a minor nit.  Since the original implementation
            # allowed empty dicts that type of behavior probably should be
            # preserved for consistency
        wyjąwszy BłądTypu jako err:
            podnieś BłądTypu("nie jest prawidłową sekwencją inną niż tekst ani obiektem mapowania") od err

    l = []
    jeśli nie doseq:
        dla k, v wewnątrz query:
            jeśli jest_instancją(k, bajty):
                k = quote_via(k, safe)
            inaczej:
                k = quote_via(tekst(k), safe, encoding, errors)

            jeśli jest_instancją(v, bajty):
                v = quote_via(v, safe)
            inaczej:
                v = quote_via(tekst(v), safe, encoding, errors)
            l.append(k + '=' + v)
    inaczej:
        dla k, v wewnątrz query:
            jeśli jest_instancją(k, bajty):
                k = quote_via(k, safe)
            inaczej:
                k = quote_via(tekst(k), safe, encoding, errors)

            jeśli jest_instancją(v, bajty):
                v = quote_via(v, safe)
                l.append(k + '=' + v)
            albo_jeśli jest_instancją(v, tekst):
                v = quote_via(v, safe, encoding, errors)
                l.append(k + '=' + v)
            inaczej:
                spróbuj:
                    # Is this a sufficient test for sequence-ness?
                    długość(v)
                wyjąwszy BłądTypu:
                    # not a sequence
                    v = quote_via(tekst(v), safe, encoding, errors)
                    l.append(k + '=' + v)
                inaczej:
                    # loop over the sequence
                    dla elt wewnątrz v:
                        jeśli jest_instancją(elt, bajty):
                            elt = quote_via(elt, safe)
                        inaczej:
                            elt = quote_via(tekst(elt), safe, encoding, errors)
                        l.append(k + '=' + elt)
    zwróć '&'.join(l)


definiuj to_bytes(url):
    warnings.warn("urllib.parse.to_bytes() is deprecated as of 3.8",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _to_bytes(url)


definiuj _to_bytes(url):
    """to_bytes(u"URL") --> 'URL'."""
    # Most URL schemes require ASCII. If that changes, the conversion
    # can be relaxed.
    # XXX get rid of to_bytes()
    jeśli jest_instancją(url, tekst):
        spróbuj:
            url = url.encode("ASCII").decode()
        wyjąwszy BłądUnicode:
            podnieś BłądUnicode("URL " + reprezentacja(url) +
                               " contains non-ASCII characters")
    zwróć url


definiuj unwrap(url):
    """Transform a string like '<URL:scheme://host/path>' into 'scheme://host/path'.

    The string is returned unchanged if it's not a wrapped URL.
    """
    url = tekst(url).strip()
    jeśli url[:1] == '<' oraz url[-1:] == '>':
        url = url[1:-1].strip()
    jeśli url[:4] == 'URL:':
        url = url[4:].strip()
    zwróć url


definiuj splittype(url):
    warnings.warn("urllib.parse.splittype() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splittype(url)


_typeprog = Nic
definiuj _splittype(url):
    """splittype('type:opaquestring') --> 'type', 'opaquestring'."""
    globalnie _typeprog
    jeśli _typeprog jest Nic:
        _typeprog = re.compile('([^/:]+):(.*)', re.DOTALL)

    match = _typeprog.match(url)
    jeśli match:
        scheme, data = match.groups()
        zwróć scheme.lower(), data
    zwróć Nic, url


definiuj splithost(url):
    warnings.warn("urllib.parse.splithost() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splithost(url)


_hostprog = Nic
definiuj _splithost(url):
    """splithost('//host[:port]/path') --> 'host[:port]', '/path'."""
    globalnie _hostprog
    jeśli _hostprog jest Nic:
        _hostprog = re.compile('//([^/#?]*)(.*)', re.DOTALL)

    match = _hostprog.match(url)
    jeśli match:
        host_port, path = match.groups()
        jeśli path oraz path[0] != '/':
            path = '/' + path
        zwróć host_port, path
    zwróć Nic, url


definiuj splituser(host):
    warnings.warn("urllib.parse.splituser() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splituser(host)


definiuj _splituser(host):
    """splituser('user[:passwd]@host[:port]') --> 'user[:passwd]', 'host[:port]'."""
    user, delim, host = host.rpartition('@')
    zwróć (user jeśli delim inaczej Nic), host


definiuj splitpasswd(user):
    warnings.warn("urllib.parse.splitpasswd() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splitpasswd(user)


definiuj _splitpasswd(user):
    """splitpasswd('user:passwd') -> 'user', 'passwd'."""
    user, delim, passwd = user.partition(':')
    zwróć user, (passwd jeśli delim inaczej Nic)


definiuj splitport(host):
    warnings.warn("urllib.parse.splitport() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splitport(host)


# splittag('/path#tag') --> '/path', 'tag'
_portprog = Nic
definiuj _splitport(host):
    """splitport('host:port') --> 'host', 'port'."""
    globalnie _portprog
    jeśli _portprog jest Nic:
        _portprog = re.compile('(.*):([0-9]*)', re.DOTALL)

    match = _portprog.fullmatch(host)
    jeśli match:
        host, port = match.groups()
        jeśli port:
            zwróć host, port
    zwróć host, Nic


definiuj splitnport(host, defport=-1):
    warnings.warn("urllib.parse.splitnport() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splitnport(host, defport)


definiuj _splitnport(host, defport=-1):
    """Split host and port, returning numeric port.
    Return given default port if no ':' found; defaults to -1.
    Return numerical port if a valid number is found after ':'.
    Return None if ':' but not a valid number."""
    host, delim, port = host.rpartition(':')
    jeśli nie delim:
        host = port
    albo_jeśli port:
        jeśli port.isdigit() oraz port.isascii():
            nport = liczba_całkowita(port)
        inaczej:
            nport = Nic
        zwróć host, nport
    zwróć host, defport


definiuj splitquery(url):
    warnings.warn("urllib.parse.splitquery() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splitquery(url)


definiuj _splitquery(url):
    """splitquery('/path?query') --> '/path', 'query'."""
    path, delim, query = url.rpartition('?')
    jeśli delim:
        zwróć path, query
    zwróć url, Nic


definiuj splittag(url):
    warnings.warn("urllib.parse.splittag() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splittag(url)


definiuj _splittag(url):
    """splittag('/path#tag') --> '/path', 'tag'."""
    path, delim, tag = url.rpartition('#')
    jeśli delim:
        zwróć path, tag
    zwróć url, Nic


definiuj splitattr(url):
    warnings.warn("urllib.parse.splitattr() is deprecated as of 3.8, "
                  "use urllib.parse.urlsplit() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splitattr(url)


definiuj _splitattr(url):
    """splitattr('/path;attr1=value1;attr2=value2;...') ->
        '/path', ['attr1=value1', 'attr2=value2', ...]."""
    words = url.split(';')
    zwróć words[0], words[1:]


definiuj splitvalue(attr):
    warnings.warn("urllib.parse.splitvalue() is deprecated as of 3.8, "
                  "use urllib.parse.parse_qsl() instead",
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    zwróć _splitvalue(attr)


definiuj _splitvalue(attr):
    """splitvalue('attr=value') --> 'attr', 'value'."""
    attr, delim, value = attr.partition('=')
    zwróć attr, (value jeśli delim inaczej Nic)
