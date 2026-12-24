r"""HTTP cookie handling for web clients.

This module has (now fairly distant) origins in Gisle Aas' Perl module
HTTP::Cookies, from the libwww-perl library.

Docstrings, comments and debug strings in this code refer to the
attributes of the HTTP cookie system as cookie-attributes, to distinguish
them clearly from Python attributes.

Class diagram (note that BSDDBCookieJar and the MSIE* classes are not
distributed with the Python standard library, but are available from
http://wwwsearch.sf.net/):

                        CookieJar____
                        /     \      \
            FileCookieJar      \      \
             /    |   \         \      \
 MozillaCookieJar | LWPCookieJar \      \
                  |               |      \
                  |   ---MSIEBase |       \
                  |  /      |     |        \
                  | /   MSIEDBCookieJar BSDDBCookieJar
                  |/
               MSIECookieJar

"""

__all__ = ['Cookie', 'CookieJar', 'CookiePolicy', 'DefaultCookiePolicy',
           'FileCookieJar', 'LWPCookieJar', 'LoadError', 'MozillaCookieJar']

importuj os
importuj copy
importuj datetime
importuj re
importuj time
importuj urllib.parse, urllib.request
importuj threading jako _threading
importuj http.client  # only for the default HTTP port
od calendar importuj timegm

debug = Fałsz   # set to True to enable debugging via the logging module
logger = Nic

definiuj _debug(*args):
    jeśli nie debug:
        zwróć
    globalnie logger
    jeśli nie logger:
        importuj logging
        logger = logging.getLogger("http.cookiejar")
    zwróć logger.debug(*args)

HTTPONLY_ATTR = "HTTPOnly"
HTTPONLY_PREFIX = "#HttpOnly_"
DEFAULT_HTTP_PORT = tekst(http.client.HTTP_PORT)
NETSCAPE_MAGIC_RGX = re.compile("#( Netscape)? HTTP Cookie File",
                                re.IGNORECASE | re.ASCII)
MISSING_FILENAME_TEXT = ("nie podano nazwy pliku (instancja CookieJar nie została też zainicjalizowana z nazwą)")
NETSCAPE_HEADER_TEXT =  """# Netscape HTTP Cookie File
# http://curl.haxx.se/rfc/cookie_spec.html
# Ten plik jest wygenerowany!  Nie edytuj.

"""

definiuj _warn_unhandled_exception():
    # There are a few catch-all except: statements in this module, for
    # catching input that's bad in unexpected ways.  Warn if any
    # exceptions are caught there.
    importuj io, warnings, traceback
    f = io.StringIO()
    traceback.print_exc(Nic, f)
    msg = f.getvalue()
    warnings.warn("błąd http.cookiejar!\n%s" % msg, stacklevel=2)


# Date/time conversion
# -----------------------------------------------------------------------------

EPOCH_YEAR = 1970
definiuj _timegm(tt):
    year, month, mday, hour, min, sec = tt[:6]
    jeśli ((year >= EPOCH_YEAR) oraz (1 <= month <= 12) oraz (1 <= mday <= 31) oraz
        (0 <= hour <= 24) oraz (0 <= min <= 59) oraz (0 <= sec <= 61)):
        zwróć timegm(tt)
    inaczej:
        zwróć Nic

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_LOWER = [month.lower() dla month wewnątrz MONTHS]

definiuj time2isoz(t=Nic):
    """Return a string representing time in seconds since epoch, t.

    If the function is called without an argument, it will use the current
    time.

    The format of the returned string is like "YYYY-MM-DD hh:mm:ssZ",
    representing Universal Time (UTC, aka GMT).  An example of this format is:

    1994-11-24 08:49:37Z

    """
    jeśli t jest Nic:
        dt = datetime.datetime.now(tz=datetime.UTC)
    inaczej:
        dt = datetime.datetime.fromtimestamp(t, tz=datetime.UTC)
    zwróć "%04d-%02d-%02d %02d:%02d:%02dZ" % (
        dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)

definiuj time2netscape(t=Nic):
    """Return a string representing time in seconds since epoch, t.

    If the function is called without an argument, it will use the current
    time.

    The format of the returned string is like this:

    Wed, DD-Mon-YYYY HH:MM:SS GMT

    """
    jeśli t jest Nic:
        dt = datetime.datetime.now(tz=datetime.UTC)
    inaczej:
        dt = datetime.datetime.fromtimestamp(t, tz=datetime.UTC)
    zwróć "%s, %02d-%s-%04d %02d:%02d:%02d GMT" % (
        DAYS[dt.weekday()], dt.day, MONTHS[dt.month-1],
        dt.year, dt.hour, dt.minute, dt.second)


UTC_ZONES = {"GMT": Nic, "UTC": Nic, "UT": Nic, "Z": Nic}

TIMEZONE_RE = re.compile(r"^([-+])?(\d\d?):?(\d\d)?$", re.ASCII)
definiuj offset_from_tz_string(tz):
    offset = Nic
    jeśli tz wewnątrz UTC_ZONES:
        offset = 0
    inaczej:
        m = TIMEZONE_RE.search(tz)
        jeśli m:
            offset = 3600 * liczba_całkowita(m.group(2))
            jeśli m.group(3):
                offset = offset + 60 * liczba_całkowita(m.group(3))
            jeśli m.group(1) == '-':
                offset = -offset
    zwróć offset

definiuj _str2time(day, mon, yr, hr, min, sec, tz):
    yr = liczba_całkowita(yr)
    jeśli yr > datetime.MAXYEAR:
        zwróć Nic

    # translate month name to number
    # month numbers start with 1 (January)
    spróbuj:
        mon = MONTHS_LOWER.index(mon.lower())+1
    wyjąwszy BłądWartości:
        # maybe it's already a number
        spróbuj:
            imon = liczba_całkowita(mon)
        wyjąwszy BłądWartości:
            zwróć Nic
        jeśli 1 <= imon <= 12:
            mon = imon
        inaczej:
            zwróć Nic

    # make sure clock elements are defined
    jeśli hr jest Nic: hr = 0
    jeśli min jest Nic: min = 0
    jeśli sec jest Nic: sec = 0

    day = liczba_całkowita(day)
    hr = liczba_całkowita(hr)
    min = liczba_całkowita(min)
    sec = liczba_całkowita(sec)

    jeśli yr < 1000:
        # find "obvious" year
        cur_yr = time.localtime(time.time())[0]
        m = cur_yr % 100
        tmp = yr
        yr = yr + cur_yr - m
        m = m - tmp
        jeśli bezwzględna(m) > 50:
            jeśli m > 0: yr = yr + 100
            inaczej: yr = yr - 100

    # convert UTC time tuple to seconds since epoch (not timezone-adjusted)
    t = _timegm((yr, mon, day, hr, min, sec, tz))

    jeśli t jest nie Nic:
        # adjust time using timezone string, to get absolute time since epoch
        jeśli tz jest Nic:
            tz = "UTC"
        tz = tz.upper()
        offset = offset_from_tz_string(tz)
        jeśli offset jest Nic:
            zwróć Nic
        t = t - offset

    zwróć t

STRICT_DATE_RE = re.compile(
    r"^[SMTWF][a-z][a-z], (\d\d) ([JFMASOND][a-z][a-z]) "
    r"(\d\d\d\d) (\d\d):(\d\d):(\d\d) GMT$", re.ASCII)
WEEKDAY_RE = re.compile(
    r"^(?:Sun|Mon|Tue|Wed|Thu|Fri|Sat)[a-z]*,?\s*", re.I | re.ASCII)
LOOSE_HTTP_DATE_RE = re.compile(
    r"""^
    (\d\d?)            # day
       (?:\s+|[-\/])
    (\w+)              # month
        (?:\s+|[-\/])
    (\d+)              # year
    (?:
          (?:\s+|:)    # separator before clock
       (\d\d?):(\d\d)  # hour:min
       (?::(\d\d))?    # optional seconds
    )?                 # optional clock
       \s*
    (?:
       ([-+]?\d{2,4}|(?![APap][Mm]\b)[A-Za-z]+) # timezone
       \s*
    )?
    (?:
       \(\w+\)         # ASCII representation of timezone in parens.
       \s*
    )?$""", re.X | re.ASCII)
definiuj http2time(text):
    """Returns time in seconds since epoch of time represented by a string.

    Return value is an integer.

    None is returned if the format of str is unrecognized, the time is outside
    the representable range, or the timezone string is not recognized.  If the
    string contains no timezone, UTC is assumed.

    The timezone in the string may be numerical (like "-0800" or "+0100") or a
    string timezone (like "UTC", "GMT", "BST" or "EST").  Currently, only the
    timezone strings equivalent to UTC (zero offset) are known to the function.

    The function loosely parses the following formats:

    Wed, 09 Feb 1994 22:23:32 GMT       -- HTTP format
    Tuesday, 08-Feb-94 14:15:29 GMT     -- old rfc850 HTTP format
    Tuesday, 08-Feb-1994 14:15:29 GMT   -- broken rfc850 HTTP format
    09 Feb 1994 22:23:32 GMT            -- HTTP format (no weekday)
    08-Feb-94 14:15:29 GMT              -- rfc850 format (no weekday)
    08-Feb-1994 14:15:29 GMT            -- broken rfc850 format (no weekday)

    The parser ignores leading and trailing whitespace.  The time may be
    absent.

    If the year is given with only 2 digits, the function will select the
    century that makes the year closest to the current date.

    """
    # fast exit for strictly conforming string
    m = STRICT_DATE_RE.search(text)
    jeśli m:
        g = m.groups()
        mon = MONTHS_LOWER.index(g[1].lower()) + 1
        tt = (liczba_całkowita(g[2]), mon, liczba_całkowita(g[0]),
              liczba_całkowita(g[3]), liczba_całkowita(g[4]), liczba_zmiennoprzecinkowa(g[5]))
        zwróć _timegm(tt)

    # No, we need some messy parsing...

    # clean up
    text = text.lstrip()
    text = WEEKDAY_RE.sub("", text, 1)  # Useless weekday

    # tz is time zone specifier string
    day, mon, yr, hr, min, sec, tz = [Nic]*7

    # loose regexp parse
    m = LOOSE_HTTP_DATE_RE.search(text)
    jeśli m jest nie Nic:
        day, mon, yr, hr, min, sec, tz = m.groups()
    inaczej:
        zwróć Nic  # bad format

    zwróć _str2time(day, mon, yr, hr, min, sec, tz)

ISO_DATE_RE = re.compile(
    r"""^
    (\d{4})              # year
       [-\/]?
    (\d\d?)              # numerical month
       [-\/]?
    (\d\d?)              # day
   (?:
         (?:\s+|[-:Tt])  # separator before clock
      (\d\d?):?(\d\d)    # hour:min
      (?::?(\d\d(?:\.\d*)?))?  # optional seconds (and fractional)
   )?                    # optional clock
      \s*
   (?:
      ([-+]?\d\d?:?(:?\d\d)?
       |Z|z)             # timezone  (Z is "zero meridian", i.e. GMT)
      \s*
   )?$""", re.X | re. ASCII)
definiuj iso2time(text):
    """
    As for http2time, but parses the ISO 8601 formats:

    1994-02-03 14:15:29 -0100    -- ISO 8601 format
    1994-02-03 14:15:29          -- zone is optional
    1994-02-03                   -- only date
    1994-02-03T14:15:29          -- Use T as separator
    19940203T141529Z             -- ISO 8601 compact format
    19940203                     -- only date

    """
    # clean up
    text = text.lstrip()

    # tz is time zone specifier string
    day, mon, yr, hr, min, sec, tz = [Nic]*7

    # loose regexp parse
    m = ISO_DATE_RE.search(text)
    jeśli m jest nie Nic:
        # XXX there's an extra bit of the timezone I'm ignoring here: is
        #   this the right thing to do?
        yr, mon, day, hr, min, sec, tz, _ = m.groups()
    inaczej:
        zwróć Nic  # bad format

    zwróć _str2time(day, mon, yr, hr, min, sec, tz)


# Header parsing
# -----------------------------------------------------------------------------

definiuj unmatched(match):
    """Return unmatched part of re.Match object."""
    start, end = match.span(0)
    zwróć match.string[:start]+match.string[end:]

HEADER_TOKEN_RE =        re.compile(r"^\s*([^=\s;,]+)")
HEADER_QUOTED_VALUE_RE = re.compile(r"^\s*=\s*\"([^\"\\]*(?:\\.[^\"\\]*)*)\"")
HEADER_VALUE_RE =        re.compile(r"^\s*=\s*([^\s;,]*)")
HEADER_ESCAPE_RE = re.compile(r"\\(.)")
definiuj split_header_words(header_values):
    r"""Parse header values into a list of lists containing key,value pairs.

    The function knows how to deal with ",", ";" and "=" as well as quoted
    values after "=".  A list of space separated tokens are parsed as if they
    were separated by ";".

    If the header_values passed as argument contains multiple values, then they
    are treated as if they were a single value separated by comma ",".

    This means that this function is useful for parsing header fields that
    follow this syntax (BNF as from the HTTP/1.1 specification, but we relax
    the requirement for tokens).

      headers           = #header
      header            = (token | parameter) *( [";"] (token | parameter))

      token             = 1*<any CHAR except CTLs or separators>
      separators        = "(" | ")" | "<" | ">" | "@"
                        | "," | ";" | ":" | "\" | <">
                        | "/" | "[" | "]" | "?" | "="
                        | "{" | "}" | SP | HT

      quoted-string     = ( <"> *(qdtext | quoted-pair ) <"> )
      qdtext            = <any TEXT except <">>
      quoted-pair       = "\" CHAR

      parameter         = attribute "=" value
      attribute         = token
      value             = token | quoted-string

    Each header is represented by a list of key/value pairs.  The value for a
    simple token (not part of a parameter) is None.  Syntactically incorrect
    headers will not necessarily be parsed as you would want.

    This is easier to describe with some examples:

    >>> split_header_words(['foo="bar"; port="80,81"; discard, bar=baz'])
    [[('foo', 'bar'), ('port', '80,81'), ('discard', None)], [('bar', 'baz')]]
    >>> split_header_words(['text/html; charset="iso-8859-1"'])
    [[('text/html', None), ('charset', 'iso-8859-1')]]
    >>> split_header_words([r'Basic realm="\"foo\bar\""'])
    [[('Basic', None), ('realm', '"foobar"')]]

    """
    zapewnij nie jest_instancją(header_values, tekst)
    result = []
    dla text wewnątrz header_values:
        orig_text = text
        pairs = []
        dopóki text:
            m = HEADER_TOKEN_RE.search(text)
            jeśli m:
                text = unmatched(m)
                name = m.group(1)
                m = HEADER_QUOTED_VALUE_RE.search(text)
                jeśli m:  # quoted value
                    text = unmatched(m)
                    value = m.group(1)
                    value = HEADER_ESCAPE_RE.sub(r"\1", value)
                inaczej:
                    m = HEADER_VALUE_RE.search(text)
                    jeśli m:  # unquoted value
                        text = unmatched(m)
                        value = m.group(1)
                        value = value.rstrip()
                    inaczej:
                        # no value, a lone token
                        value = Nic
                pairs.append((name, value))
            albo_jeśli text.lstrip().startswith(","):
                # concatenated headers, as per RFC 2616 section 4.2
                text = text.lstrip()[1:]
                jeśli pairs: result.append(pairs)
                pairs = []
            inaczej:
                # skip junk
                non_junk, nr_junk_chars = re.subn(r"^[=\s;]*", "", text)
                zapewnij nr_junk_chars > 0, (
                    "split_header_words bug: '%s', '%s', %s" %
                    (orig_text, text, pairs))
                text = non_junk
        jeśli pairs: result.append(pairs)
    zwróć result

HEADER_JOIN_TOKEN_RE = re.compile(r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+")
HEADER_JOIN_ESCAPE_RE = re.compile(r"([\"\\])")
definiuj join_header_words(lists):
    """Do the inverse (almost) of the conversion done by split_header_words.

    Takes a list of lists of (key, value) pairs and produces a single header
    value.  Attribute values are quoted if needed.

    >>> join_header_words([[("text/plain", None), ("charset", "iso-8859/1")]])
    'text/plain; charset="iso-8859/1"'
    >>> join_header_words([[("text/plain", None)], [("charset", "iso-8859/1")]])
    'text/plain, charset="iso-8859/1"'

    """
    headers = []
    dla pairs wewnątrz lists:
        attr = []
        dla k, v wewnątrz pairs:
            jeśli v jest nie Nic:
                jeśli nie HEADER_JOIN_TOKEN_RE.fullmatch(v):
                    v = HEADER_JOIN_ESCAPE_RE.sub(r"\\\1", v)  # escape " and \
                    v = '"%s"' % v
                k = "%s=%s" % (k, v)
            attr.append(k)
        jeśli attr: headers.append("; ".join(attr))
    zwróć ", ".join(headers)

definiuj strip_quotes(text):
    jeśli text.startswith('"'):
        text = text[1:]
    jeśli text.endswith('"'):
        text = text[:-1]
    zwróć text

definiuj parse_ns_headers(ns_headers):
    """Ad-hoc parser for Netscape protocol cookie-attributes.

    The old Netscape cookie format for Set-Cookie can for instance contain
    an unquoted "," in the expires field, so we have to use this ad-hoc
    parser instead of split_header_words.

    XXX This may not make the best possible effort to parse all the crap
    that Netscape Cookie headers contain.  Ronald Tschalar's HTTPClient
    parser is probably better, so could do worse than following that if
    this ever gives any trouble.

    Currently, this is also used for parsing RFC 2109 cookies.

    """
    known_attrs = ("expires", "domain", "path", "secure",
                   # RFC 2109 attrs (may turn up in Netscape cookies, too)
                   "version", "port", "max-age")

    result = []
    dla ns_header wewnątrz ns_headers:
        pairs = []
        version_set = Fałsz

        # XXX: The following does not strictly adhere to RFCs in that empty
        # names and values are legal (the former will only appear once and will
        # be overwritten if multiple occurrences are present). This is
        # mostly to deal with backwards compatibility.
        dla ii, param wewnątrz wylicz(ns_header.split(';')):
            param = param.strip()

            key, sep, val = param.partition('=')
            key = key.strip()

            jeśli nie key:
                jeśli ii == 0:
                    przerwij
                inaczej:
                    kontynuuj

            # allow for a distinction between present and empty and missing
            # altogether
            val = val.strip() jeśli sep inaczej Nic

            jeśli ii != 0:
                lc = key.lower()
                jeśli lc wewnątrz known_attrs:
                    key = lc

                jeśli key == "version":
                    # This is an RFC 2109 cookie.
                    jeśli val jest nie Nic:
                        val = strip_quotes(val)
                    version_set = Prawda
                albo_jeśli key == "expires":
                    # convert expires date to seconds since epoch
                    jeśli val jest nie Nic:
                        val = http2time(strip_quotes(val))  # None if invalid
            pairs.append((key, val))

        jeśli pairs:
            jeśli nie version_set:
                pairs.append(("version", "0"))
            result.append(pairs)

    zwróć result


IPV4_RE = re.compile(r"\.\d+$", re.ASCII)
definiuj is_HDN(text):
    """Return True if text is a host domain name."""
    # XXX
    # This may well be wrong.  Which RFC is HDN defined in, if any (for
    #  the purposes of RFC 2965)?
    # For the current implementation, what about IPv6?  Remember to look
    #  at other uses of IPV4_RE also, if change this.
    jeśli IPV4_RE.search(text):
        zwróć Fałsz
    jeśli text == "":
        zwróć Fałsz
    jeśli text[0] == "." albo text[-1] == ".":
        zwróć Fałsz
    zwróć Prawda

definiuj domain_match(A, B):
    """Return True if domain A domain-matches domain B, according to RFC 2965.

    A and B may be host domain names or IP addresses.

    RFC 2965, section 1:

    Host names can be specified either as an IP address or a HDN string.
    Sometimes we compare one host name with another.  (Such comparisons SHALL
    be case-insensitive.)  Host A's name domain-matches host B's if

         *  their host name strings string-compare equal; or

         * A is a HDN string and has the form NB, where N is a non-empty
            name string, B has the form .B', and B' is a HDN string.  (So,
            x.y.com domain-matches .Y.com but not Y.com.)

    Note that domain-match is not a commutative operation: a.b.c.com
    domain-matches .c.com, but not the reverse.

    """
    # Note that, if A or B are IP addresses, the only relevant part of the
    # definition of the domain-match algorithm is the direct string-compare.
    A = A.lower()
    B = B.lower()
    jeśli A == B:
        zwróć Prawda
    jeśli nie is_HDN(A):
        zwróć Fałsz
    i = A.rfind(B)
    jeśli i == -1 albo i == 0:
        # A does not have form NB, or N is the empty string
        zwróć Fałsz
    jeśli nie B.startswith("."):
        zwróć Fałsz
    jeśli nie is_HDN(B[1:]):
        zwróć Fałsz
    zwróć Prawda

definiuj liberal_is_HDN(text):
    """Return True if text is a sort-of-like a host domain name.

    For accepting/blocking domains.

    """
    jeśli IPV4_RE.search(text):
        zwróć Fałsz
    zwróć Prawda

definiuj user_domain_match(A, B):
    """For blocking/accepting domains.

    A and B may be host domain names or IP addresses.

    """
    A = A.lower()
    B = B.lower()
    jeśli nie (liberal_is_HDN(A) oraz liberal_is_HDN(B)):
        jeśli A == B:
            # equal IP addresses
            zwróć Prawda
        zwróć Fałsz
    initial_dot = B.startswith(".")
    jeśli initial_dot oraz A.endswith(B):
        zwróć Prawda
    jeśli nie initial_dot oraz A == B:
        zwróć Prawda
    zwróć Fałsz

cut_port_re = re.compile(r":\d+$", re.ASCII)
definiuj request_host(request):
    """Return request-host, as defined by RFC 2965.

    Variation from RFC: returned value is lowercased, for convenient
    comparison.

    """
    url = request.get_full_url()
    host = urllib.parse.urlparse(url)[1]
    jeśli host == "":
        host = request.get_header("Host", "")

    # remove port, if present
    host = cut_port_re.sub("", host, 1)
    zwróć host.lower()

definiuj eff_request_host(request):
    """Return a tuple (request-host, effective request-host name).

    As defined by RFC 2965, except both are lowercased.

    """
    erhn = req_host = request_host(request)
    jeśli "." nie wewnątrz req_host:
        erhn = req_host + ".local"
    zwróć req_host, erhn

definiuj request_path(request):
    """Path component of request-URI, as defined by RFC 2965."""
    url = request.get_full_url()
    parts = urllib.parse.urlsplit(url)
    path = escape_path(parts.path)
    jeśli nie path.startswith("/"):
        # fix bad RFC 2396 absoluteURI
        path = "/" + path
    zwróć path

definiuj request_port(request):
    host = request.host
    i = host.find(':')
    jeśli i >= 0:
        port = host[i+1:]
        spróbuj:
            liczba_całkowita(port)
        wyjąwszy BłądWartości:
            _debug("port nieliczbowy: '%s'", port)
            zwróć Nic
    inaczej:
        port = DEFAULT_HTTP_PORT
    zwróć port

# Characters in addition to A-Z, a-z, 0-9, '_', '.', and '-' that don't
# need to be escaped to form a valid HTTP URL (RFCs 2396 and 1738).
HTTP_PATH_SAFE = "%/;:@&=+$,!~*'()"
ESCAPED_CHAR_RE = re.compile(r"%([0-9a-fA-F][0-9a-fA-F])")
definiuj uppercase_escaped_char(match):
    zwróć "%%%s" % match.group(1).upper()
definiuj escape_path(path):
    """Escape any invalid characters in HTTP URL, and uppercase all escapes."""
    # There's no knowing what character encoding was used to create URLs
    # containing %-escapes, but since we have to pick one to escape invalid
    # path characters, we pick UTF-8, as recommended in the HTML 4.0
    # specification:
    # http://www.w3.org/TR/REC-html40/appendix/notes.html#h-B.2.1
    # And here, kind of: draft-fielding-uri-rfc2396bis-03
    # (And in draft IRI specification: draft-duerst-iri-05)
    # (And here, for new URI schemes: RFC 2718)
    path = urllib.parse.quote(path, HTTP_PATH_SAFE)
    path = ESCAPED_CHAR_RE.sub(uppercase_escaped_char, path)
    zwróć path

definiuj reach(h):
    """Return reach of host h, as defined by RFC 2965, section 1.

    The reach R of a host name H is defined as follows:

       *  If

          -  H is the host domain name of a host; and,

          -  H has the form A.B; and

          -  A has no embedded (that is, interior) dots; and

          -  B has at least one embedded dot, or B is the string "local".
             then the reach of H is .B.

       *  Otherwise, the reach of H is H.

    >>> reach("www.acme.com")
    '.acme.com'
    >>> reach("acme.com")
    'acme.com'
    >>> reach("acme.local")
    '.local'

    """
    i = h.find(".")
    jeśli i >= 0:
        #a = h[:i]  # this line is only here to show what a is
        b = h[i+1:]
        i = b.find(".")
        jeśli is_HDN(h) oraz (i >= 0 albo b == "local"):
            zwróć "."+b
    zwróć h

definiuj is_third_party(request):
    """

    RFC 2965, section 3.3.6:

        An unverifiable transaction is to a third-party host if its request-
        host U does not domain-match the reach R of the request-host O in the
        origin transaction.

    """
    req_host = request_host(request)
    jeśli nie domain_match(req_host, reach(request.origin_req_host)):
        zwróć Prawda
    inaczej:
        zwróć Fałsz


klasa Cookie:
    """HTTP Cookie.

    This class represents both Netscape and RFC 2965 cookies.

    This is deliberately a very simple class.  It just holds attributes.  It's
    possible to construct Cookie instances that don't comply with the cookie
    standards.  CookieJar.make_cookies is the factory function for Cookie
    objects -- it deals with cookie parsing, supplying defaults, and
    normalising to the representation used in this class.  CookiePolicy is
    responsible for checking them to see whether they should be accepted from
    and returned to the server.

    Note that the port may be present in the headers, but unspecified ("Port"
    rather than"Port=80", for example); if this is the case, port is None.

    """

    definiuj __init__(self, version, name, value,
                 port, port_specified,
                 domain, domain_specified, domain_initial_dot,
                 path, path_specified,
                 secure,
                 expires,
                 discard,
                 comment,
                 comment_url,
                 rest,
                 rfc2109=Fałsz,
                 ):

        jeśli version jest nie Nic: version = liczba_całkowita(version)
        jeśli expires jest nie Nic: expires = liczba_całkowita(liczba_zmiennoprzecinkowa(expires))
        jeśli port jest Nic oraz port_specified jest Prawda:
            podnieś BłądWartości("jeśli port to None, port_specified musi być ustawione na False")

        self.version = version
        self.name = name
        self.value = value
        self.port = port
        self.port_specified = port_specified
        # normalise case, as per RFC 2965 section 3.3.3
        self.domain = domain.lower()
        self.domain_specified = domain_specified
        # Sigh.  We need to know whether the domain given in the
        # cookie-attribute had an initial dot, in order to follow RFC 2965
        # (as clarified in draft errata).  Needed for the returned $Domain
        # value.
        self.domain_initial_dot = domain_initial_dot
        self.path = path
        self.path_specified = path_specified
        self.secure = secure
        self.expires = expires
        self.discard = discard
        self.comment = comment
        self.comment_url = comment_url
        self.rfc2109 = rfc2109

        self._rest = copy.copy(rest)

    definiuj has_nonstandard_attr(self, name):
        zwróć name wewnątrz self._rest
    definiuj get_nonstandard_attr(self, name, default=Nic):
        zwróć self._rest.get(name, default)
    definiuj set_nonstandard_attr(self, name, value):
        self._rest[name] = value

    definiuj is_expired(self, now=Nic):
        jeśli now jest Nic: now = time.time()
        jeśli (self.expires jest nie Nic) oraz (self.expires <= now):
            zwróć Prawda
        zwróć Fałsz

    definiuj __str__(self):
        jeśli self.port jest Nic: p = ""
        inaczej: p = ":"+self.port
        limit = self.domain + p + self.path
        jeśli self.value jest nie Nic:
            namevalue = "%s=%s" % (self.name, self.value)
        inaczej:
            namevalue = self.name
        zwróć "<Cookie %s for %s>" % (namevalue, limit)

    definiuj __repr__(self):
        args = []
        dla name wewnątrz ("version", "name", "value",
                     "port", "port_specified",
                     "domain", "domain_specified", "domain_initial_dot",
                     "path", "path_specified",
                     "secure", "expires", "discard", "comment", "comment_url",
                     ):
            attr = pobierz_atrybut(self, name)
            args.append("%s=%s" % (name, reprezentacja(attr)))
        args.append("rest=%s" % reprezentacja(self._rest))
        args.append("rfc2109=%s" % reprezentacja(self.rfc2109))
        zwróć "%s(%s)" % (self.__class__.__name__, ", ".join(args))


klasa CookiePolicy:
    """Defines which cookies get accepted from and returned to server.

    May also modify cookies, though this is probably a bad idea.

    The subclass DefaultCookiePolicy defines the standard rules for Netscape
    and RFC 2965 cookies -- override that if you want a customized policy.

    """
    definiuj set_ok(self, cookie, request):
        """Return true if (and only if) cookie should be accepted from server.

        Currently, pre-expired cookies never get this far -- the CookieJar
        class deletes such cookies itself.

        """
        podnieś BłądNiezaimplementowania()

    definiuj return_ok(self, cookie, request):
        """Return true if (and only if) cookie should be returned to server."""
        podnieś BłądNiezaimplementowania()

    definiuj domain_return_ok(self, domain, request):
        """Return false if cookies should not be returned, given cookie domain.
        """
        zwróć Prawda

    definiuj path_return_ok(self, path, request):
        """Return false if cookies should not be returned, given cookie path.
        """
        zwróć Prawda


klasa DefaultCookiePolicy(CookiePolicy):
    """Implements the standard rules for accepting and returning cookies."""

    DomainStrictNoDots = 1
    DomainStrictNonDomain = 2
    DomainRFC2965Match = 4

    DomainLiberal = 0
    DomainStrict = DomainStrictNoDots|DomainStrictNonDomain

    definiuj __init__(self,
                 blocked_domains=Nic, allowed_domains=Nic,
                 netscape=Prawda, rfc2965=Fałsz,
                 rfc2109_as_netscape=Nic,
                 hide_cookie2=Fałsz,
                 strict_domain=Fałsz,
                 strict_rfc2965_unverifiable=Prawda,
                 strict_ns_unverifiable=Fałsz,
                 strict_ns_domain=DomainLiberal,
                 strict_ns_set_initial_dollar=Fałsz,
                 strict_ns_set_path=Fałsz,
                 secure_protocols=("https", "wss")
                 ):
        """Constructor arguments should be passed as keyword arguments only."""
        self.netscape = netscape
        self.rfc2965 = rfc2965
        self.rfc2109_as_netscape = rfc2109_as_netscape
        self.hide_cookie2 = hide_cookie2
        self.strict_domain = strict_domain
        self.strict_rfc2965_unverifiable = strict_rfc2965_unverifiable
        self.strict_ns_unverifiable = strict_ns_unverifiable
        self.strict_ns_domain = strict_ns_domain
        self.strict_ns_set_initial_dollar = strict_ns_set_initial_dollar
        self.strict_ns_set_path = strict_ns_set_path
        self.secure_protocols = secure_protocols

        jeśli blocked_domains jest nie Nic:
            self._blocked_domains = krotka(blocked_domains)
        inaczej:
            self._blocked_domains = ()

        jeśli allowed_domains jest nie Nic:
            allowed_domains = krotka(allowed_domains)
        self._allowed_domains = allowed_domains

    definiuj blocked_domains(self):
        """Return the sequence of blocked domains (as a tuple)."""
        zwróć self._blocked_domains
    definiuj set_blocked_domains(self, blocked_domains):
        """Set the sequence of blocked domains."""
        self._blocked_domains = krotka(blocked_domains)

    definiuj is_blocked(self, domain):
        dla blocked_domain wewnątrz self._blocked_domains:
            jeśli user_domain_match(domain, blocked_domain):
                zwróć Prawda
        zwróć Fałsz

    definiuj allowed_domains(self):
        """Return None, or the sequence of allowed domains (as a tuple)."""
        zwróć self._allowed_domains
    definiuj set_allowed_domains(self, allowed_domains):
        """Set the sequence of allowed domains, or None."""
        jeśli allowed_domains jest nie Nic:
            allowed_domains = krotka(allowed_domains)
        self._allowed_domains = allowed_domains

    definiuj is_not_allowed(self, domain):
        jeśli self._allowed_domains jest Nic:
            zwróć Fałsz
        dla allowed_domain wewnątrz self._allowed_domains:
            jeśli user_domain_match(domain, allowed_domain):
                zwróć Fałsz
        zwróć Prawda

    definiuj set_ok(self, cookie, request):
        """
        If you override .set_ok(), be sure to call this method.  If it returns
        false, so should your subclass (assuming your subclass wants to be more
        strict about which cookies to accept).

        """
        _debug(" - checking cookie %s=%s", cookie.name, cookie.value)

        zapewnij cookie.name jest nie Nic

        dla n wewnątrz "version", "verifiability", "name", "path", "domain", "port":
            fn_name = "set_ok_"+n
            fn = pobierz_atrybut(self, fn_name)
            jeśli nie fn(cookie, request):
                zwróć Fałsz

        zwróć Prawda

    definiuj set_ok_version(self, cookie, request):
        jeśli cookie.version jest Nic:
            # Version is always set to 0 by parse_ns_headers if it's a Netscape
            # cookie, so this must be an invalid RFC 2965 cookie.
            _debug("   Set-Cookie2 without version attribute (%s=%s)",
                   cookie.name, cookie.value)
            zwróć Fałsz
        jeśli cookie.version < 0:
            # Neither the Netscape (version 0) nor the RFC 2965 (version > 0)
            # rules would apply, so the domain checks would all be skipped.
            _debug("   negative version attribute (%s=%s)",
                   cookie.name, cookie.value)
            zwróć Fałsz
        jeśli cookie.version > 0 oraz nie self.rfc2965:
            _debug("   RFC 2965 cookies are switched off")
            zwróć Fałsz
        albo_jeśli cookie.version == 0 oraz nie self.netscape:
            _debug("   Netscape cookies are switched off")
            zwróć Fałsz
        zwróć Prawda

    definiuj set_ok_verifiability(self, cookie, request):
        jeśli request.unverifiable oraz is_third_party(request):
            jeśli cookie.version > 0 oraz self.strict_rfc2965_unverifiable:
                _debug("   third-party RFC 2965 cookie during "
                             "unverifiable transaction")
                zwróć Fałsz
            albo_jeśli cookie.version == 0 oraz self.strict_ns_unverifiable:
                _debug("   third-party Netscape cookie during "
                             "unverifiable transaction")
                zwróć Fałsz
        zwróć Prawda

    definiuj set_ok_name(self, cookie, request):
        # Try and stop servers setting V0 cookies designed to hack other
        # servers that know both V0 and V1 protocols.
        jeśli (cookie.version == 0 oraz self.strict_ns_set_initial_dollar oraz
            cookie.name.startswith("$")):
            _debug("   illegal name (starts with '$'): '%s'", cookie.name)
            zwróć Fałsz
        zwróć Prawda

    definiuj set_ok_path(self, cookie, request):
        jeśli cookie.path_specified:
            req_path = request_path(request)
            jeśli ((cookie.version > 0 albo
                 (cookie.version == 0 oraz self.strict_ns_set_path)) oraz
                nie self.path_return_ok(cookie.path, request)):
                _debug("   path attribute %s is not a prefix of request "
                       "path %s", cookie.path, req_path)
                zwróć Fałsz
        zwróć Prawda

    definiuj set_ok_domain(self, cookie, request):
        jeśli self.is_blocked(cookie.domain):
            _debug("   domain %s is in user block-list", cookie.domain)
            zwróć Fałsz
        jeśli self.is_not_allowed(cookie.domain):
            _debug("   domain %s is not in user allow-list", cookie.domain)
            zwróć Fałsz
        jeśli cookie.domain_specified:
            req_host, erhn = eff_request_host(request)
            domain = cookie.domain
            jeśli self.strict_domain oraz (domain.count(".") >= 2):
                # XXX This should probably be compared with the Konqueror
                # (kcookiejar.cpp) and Mozilla implementations, but it's a
                # losing battle.
                i = domain.rfind(".")
                j = domain.rfind(".", 0, i)
                jeśli j == 0:  # domain like .foo.bar
                    tld = domain[i+1:]
                    sld = domain[j+1:i]
                    known_slds = (
                        "co", "ac", "com", "edu", "org", "net",
                        "gov", "mil", "int", "aero", "biz", "cat", "coop",
                        "info", "jobs", "mobi", "museum", "name", "pro",
                        "travel", "eu", "tv", "or", "nom", "sch", "web",
                    )
                    jeśli sld.lower() wewnątrz known_slds oraz długość(tld) == 2:
                        # domain like .co.uk
                        _debug("   country-code second level domain %s", domain)
                        zwróć Fałsz
            jeśli domain.startswith("."):
                undotted_domain = domain[1:]
            inaczej:
                undotted_domain = domain
            embedded_dots = (undotted_domain.find(".") >= 0)
            jeśli nie embedded_dots oraz nie erhn.endswith(".local"):
                _debug("   non-local domain %s contains no embedded dot",
                       domain)
                zwróć Fałsz
            jeśli cookie.version == 0:
                jeśli (nie (erhn.endswith(domain) albo
                         erhn.endswith(f"{undotted_domain}.local")) oraz
                    (nie erhn.startswith(".") oraz
                     nie ("."+erhn).endswith(domain))):
                    _debug("   effective request-host %s (even with added "
                           "initial dot) does not end with %s",
                           erhn, domain)
                    zwróć Fałsz
            jeśli (cookie.version > 0 albo
                (self.strict_ns_domain & self.DomainRFC2965Match)):
                jeśli nie domain_match(erhn, domain):
                    _debug("   effective request-host %s does not domain-match "
                           "%s", erhn, domain)
                    zwróć Fałsz
            jeśli (cookie.version > 0 albo
                (self.strict_ns_domain & self.DomainStrictNoDots)):
                host_prefix = req_host[:-długość(domain)]
                jeśli (host_prefix.find(".") >= 0 oraz
                    nie IPV4_RE.search(req_host)):
                    _debug("   host prefix %s for domain %s contains a dot",
                           host_prefix, domain)
                    zwróć Fałsz
        zwróć Prawda

    definiuj set_ok_port(self, cookie, request):
        jeśli cookie.port_specified:
            req_port = request_port(request)
            jeśli req_port jest Nic:
                req_port = "80"
            inaczej:
                req_port = tekst(req_port)
            dla p wewnątrz cookie.port.split(","):
                spróbuj:
                    liczba_całkowita(p)
                wyjąwszy BłądWartości:
                    _debug("   bad port %s (not numeric)", p)
                    zwróć Fałsz
                jeśli p == req_port:
                    przerwij
            inaczej:
                _debug("   request port (%s) not found in %s",
                       req_port, cookie.port)
                zwróć Fałsz
        zwróć Prawda

    definiuj return_ok(self, cookie, request):
        """
        If you override .return_ok(), be sure to call this method.  If it
        returns false, so should your subclass (assuming your subclass wants to
        be more strict about which cookies to return).

        """
        # Path has already been checked by .path_return_ok(), and domain
        # blocking done by .domain_return_ok().
        _debug(" - checking cookie %s=%s", cookie.name, cookie.value)

        dla n wewnątrz "version", "verifiability", "secure", "expires", "port", "domain":
            fn_name = "return_ok_"+n
            fn = pobierz_atrybut(self, fn_name)
            jeśli nie fn(cookie, request):
                zwróć Fałsz
        zwróć Prawda

    definiuj return_ok_version(self, cookie, request):
        jeśli cookie.version < 0:
            _debug("   negative version attribute")
            zwróć Fałsz
        jeśli cookie.version > 0 oraz nie self.rfc2965:
            _debug("   RFC 2965 cookies are switched off")
            zwróć Fałsz
        albo_jeśli cookie.version == 0 oraz nie self.netscape:
            _debug("   Netscape cookies are switched off")
            zwróć Fałsz
        zwróć Prawda

    definiuj return_ok_verifiability(self, cookie, request):
        jeśli request.unverifiable oraz is_third_party(request):
            jeśli cookie.version > 0 oraz self.strict_rfc2965_unverifiable:
                _debug("   third-party RFC 2965 cookie during unverifiable "
                       "transaction")
                zwróć Fałsz
            albo_jeśli cookie.version == 0 oraz self.strict_ns_unverifiable:
                _debug("   third-party Netscape cookie during unverifiable "
                       "transaction")
                zwróć Fałsz
        zwróć Prawda

    definiuj return_ok_secure(self, cookie, request):
        jeśli cookie.secure oraz request.type nie wewnątrz self.secure_protocols:
            _debug("   secure cookie with non-secure request")
            zwróć Fałsz
        zwróć Prawda

    definiuj return_ok_expires(self, cookie, request):
        jeśli cookie.is_expired(self._now):
            _debug("   cookie expired")
            zwróć Fałsz
        zwróć Prawda

    definiuj return_ok_port(self, cookie, request):
        jeśli cookie.port:
            req_port = request_port(request)
            jeśli req_port jest Nic:
                req_port = "80"
            dla p wewnątrz cookie.port.split(","):
                jeśli p == req_port:
                    przerwij
            inaczej:
                _debug("   request port %s does not match cookie port %s",
                       req_port, cookie.port)
                zwróć Fałsz
        zwróć Prawda

    definiuj return_ok_domain(self, cookie, request):
        req_host, erhn = eff_request_host(request)
        domain = cookie.domain

        jeśli domain oraz nie domain.startswith("."):
            dotdomain = "." + domain
        inaczej:
            dotdomain = domain

        # strict check of non-domain cookies: Mozilla does this, MSIE5 doesn't
        jeśli (cookie.version == 0 oraz
            (self.strict_ns_domain & self.DomainStrictNonDomain) oraz
            nie cookie.domain_specified oraz domain != erhn):
            _debug("   cookie with unspecified domain does not string-compare "
                   "equal to request domain")
            zwróć Fałsz

        jeśli cookie.version > 0 oraz nie domain_match(erhn, domain):
            _debug("   effective request-host name %s does not domain-match "
                   "RFC 2965 cookie domain %s", erhn, domain)
            zwróć Fałsz
        jeśli cookie.version == 0 oraz nie ("."+erhn).endswith(dotdomain):
            _debug("   request-host %s does not match Netscape cookie domain "
                   "%s", req_host, domain)
            zwróć Fałsz
        zwróć Prawda

    definiuj domain_return_ok(self, domain, request):
        # Liberal check of.  This is here as an optimization to avoid
        # having to load lots of MSIE cookie files unless necessary.
        req_host, erhn = eff_request_host(request)
        jeśli nie req_host.startswith("."):
            req_host = "."+req_host
        jeśli nie erhn.startswith("."):
            erhn = "."+erhn
        jeśli domain oraz nie domain.startswith("."):
            dotdomain = "." + domain
        inaczej:
            dotdomain = domain
        jeśli nie (req_host.endswith(dotdomain) albo erhn.endswith(dotdomain)):
            #_debug("   request domain %s does not match cookie domain %s",
            #       req_host, domain)
            zwróć Fałsz

        jeśli self.is_blocked(domain):
            _debug("   domain %s is in user block-list", domain)
            zwróć Fałsz
        jeśli self.is_not_allowed(domain):
            _debug("   domain %s is not in user allow-list", domain)
            zwróć Fałsz

        zwróć Prawda

    definiuj path_return_ok(self, path, request):
        _debug("- checking cookie path=%s", path)
        req_path = request_path(request)
        pathlen = długość(path)
        jeśli req_path == path:
            zwróć Prawda
        albo_jeśli (req_path.startswith(path) oraz
              (path.endswith("/") albo req_path[pathlen:pathlen+1] == "/")):
            zwróć Prawda

        _debug("  %s does not path-match %s", req_path, path)
        zwróć Fałsz

definiuj deepvalues(mapping):
    """Iterates over nested mapping, depth-first"""
    dla obj wewnątrz lista(mapping.values()):
        mapping = Fałsz
        spróbuj:
            obj.items
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            mapping = Prawda
            wydaj od deepvalues(obj)
        jeśli nie mapping:
            wydaj obj


# Used as second parameter to dict.get() method, to distinguish absent
# dict key from one with a None value.
klasa Absent: pomiń

klasa CookieJar:
    """Collection of HTTP cookies.

    You may not need to know about this class: try
    urllib.request.build_opener(HTTPCookieProcessor).open(url).
    """

    non_word_re = re.compile(r"\W")
    quote_re = re.compile(r"([\"\\])")
    strict_domain_re = re.compile(r"\.?[^.]*")
    domain_re = re.compile(r"[^.]*")
    dots_re = re.compile(r"^\.+")

    magic_re = re.compile(r"^\#LWP-Cookies-(\d+\.\d+)", re.ASCII)

    definiuj __init__(self, policy=Nic):
        jeśli policy jest Nic:
            policy = DefaultCookiePolicy()
        self._policy = policy

        self._cookies_lock = _threading.RLock()
        self._cookies = {}

    definiuj set_policy(self, policy):
        self._policy = policy

    definiuj _cookies_for_domain(self, domain, request):
        cookies = []
        jeśli nie self._policy.domain_return_ok(domain, request):
            zwróć []
        _debug("Checking %s for cookies to return", domain)
        cookies_by_path = self._cookies[domain]
        dla path wewnątrz cookies_by_path.keys():
            jeśli nie self._policy.path_return_ok(path, request):
                kontynuuj
            cookies_by_name = cookies_by_path[path]
            dla cookie wewnątrz cookies_by_name.values():
                jeśli nie self._policy.return_ok(cookie, request):
                    _debug("   not returning cookie")
                    kontynuuj
                _debug("   it's a match")
                cookies.append(cookie)
        zwróć cookies

    definiuj _cookies_for_request(self, request):
        """Return a list of cookies to be returned to server."""
        cookies = []
        dla domain wewnątrz self._cookies.keys():
            cookies.extend(self._cookies_for_domain(domain, request))
        zwróć cookies

    definiuj _cookie_attrs(self, cookies):
        """Return a list of cookie-attributes to be returned to server.

        like ['foo="bar"; $Path="/"', ...]

        The $Version attribute is also added when appropriate (currently only
        once per request).

        """
        # add cookies in order of most specific (ie. longest) path first
        cookies.sort(key=lambda a: długość(a.path), reverse=Prawda)

        version_set = Fałsz

        attrs = []
        dla cookie wewnątrz cookies:
            # set version of Cookie header
            # XXX
            # What should it be if multiple matching Set-Cookie headers have
            #  different versions themselves?
            # Answer: there is no answer; was supposed to be settled by
            #  RFC 2965 errata, but that may never appear...
            version = cookie.version
            jeśli nie version_set:
                version_set = Prawda
                jeśli version > 0:
                    attrs.append("$Version=%s" % version)

            # quote cookie value if necessary
            # (not for Netscape protocol, which already has any quotes
            #  intact, due to the poorly-specified Netscape Cookie: syntax)
            jeśli ((cookie.value jest nie Nic) oraz
                self.non_word_re.search(cookie.value) oraz version > 0):
                value = self.quote_re.sub(r"\\\1", cookie.value)
            inaczej:
                value = cookie.value

            # add cookie-attributes to be returned in Cookie header
            jeśli cookie.value jest Nic:
                attrs.append(cookie.name)
            inaczej:
                attrs.append("%s=%s" % (cookie.name, value))
            jeśli version > 0:
                jeśli cookie.path_specified:
                    attrs.append('$Path="%s"' % cookie.path)
                jeśli cookie.domain.startswith("."):
                    domain = cookie.domain
                    jeśli (nie cookie.domain_initial_dot oraz
                        domain.startswith(".")):
                        domain = domain[1:]
                    attrs.append('$Domain="%s"' % domain)
                jeśli cookie.port jest nie Nic:
                    p = "$Port"
                    jeśli cookie.port_specified:
                        p = p + ('="%s"' % cookie.port)
                    attrs.append(p)

        zwróć attrs

    definiuj add_cookie_header(self, request):
        """Add correct Cookie: header to request (urllib.request.Request object).

        The Cookie2 header is also added unless policy.hide_cookie2 is true.

        """
        _debug("add_cookie_header")
        self._cookies_lock.acquire()
        spróbuj:

            self._policy._now = self._now = liczba_całkowita(time.time())

            cookies = self._cookies_for_request(request)

            attrs = self._cookie_attrs(cookies)
            jeśli attrs:
                jeśli nie request.has_header("Cookie"):
                    request.add_unredirected_header(
                        "Cookie", "; ".join(attrs))

            # if necessary, advertise that we know RFC 2965
            jeśli (self._policy.rfc2965 oraz nie self._policy.hide_cookie2 oraz
                nie request.has_header("Cookie2")):
                dla cookie wewnątrz cookies:
                    jeśli cookie.version != 1:
                        request.add_unredirected_header("Cookie2", '$Version="1"')
                        przerwij

        w_końcu:
            self._cookies_lock.release()

        self.clear_expired_cookies()

    definiuj _normalized_cookie_tuples(self, attrs_set):
        """Return list of tuples containing normalised cookie information.

        attrs_set is the list of lists of key,value pairs extracted from
        the Set-Cookie or Set-Cookie2 headers.

        Tuples are name, value, standard, rest, where name and value are the
        cookie name and value, standard is a dictionary containing the standard
        cookie-attributes (discard, secure, version, expires or max-age,
        domain, path and port) and rest is a dictionary containing the rest of
        the cookie-attributes.

        """
        cookie_tuples = []

        boolean_attrs = "discard", "secure"
        value_attrs = ("version",
                       "expires", "max-age",
                       "domain", "path", "port",
                       "comment", "commenturl")

        dla cookie_attrs wewnątrz attrs_set:
            name, value = cookie_attrs[0]

            # Build dictionary of standard cookie-attributes (standard) and
            # dictionary of other cookie-attributes (rest).

            # Note: expiry time is normalised to seconds since epoch.  V0
            # cookies should have the Expires cookie-attribute, and V1 cookies
            # should have Max-Age, but since V1 includes RFC 2109 cookies (and
            # since V0 cookies may be a mish-mash of Netscape and RFC 2109), we
            # accept either (but prefer Max-Age).
            max_age_set = Fałsz

            bad_cookie = Fałsz

            standard = {}
            rest = {}
            dla k, v wewnątrz cookie_attrs[1:]:
                lc = k.lower()
                # don't lose case distinction for unknown fields
                jeśli lc wewnątrz value_attrs albo lc wewnątrz boolean_attrs:
                    k = lc
                jeśli k wewnątrz boolean_attrs oraz v jest Nic:
                    # boolean cookie-attribute is present, but has no value
                    # (like "discard", rather than "port=80")
                    v = Prawda
                jeśli k wewnątrz standard:
                    # only first value is significant
                    kontynuuj
                jeśli k == "domain":
                    jeśli v jest Nic:
                        _debug("   missing value for domain attribute")
                        bad_cookie = Prawda
                        przerwij
                    # RFC 2965 section 3.3.3
                    v = v.lower()
                jeśli k == "expires":
                    jeśli max_age_set:
                        # Prefer max-age to expires (like Mozilla)
                        kontynuuj
                    jeśli v jest Nic:
                        _debug("   missing or invalid value for expires "
                              "attribute: treating as session cookie")
                        kontynuuj
                jeśli k == "max-age":
                    max_age_set = Prawda
                    spróbuj:
                        v = liczba_całkowita(v)
                    wyjąwszy BłądWartości:
                        _debug("   missing or invalid (non-numeric) value for "
                              "max-age attribute")
                        bad_cookie = Prawda
                        przerwij
                    # convert RFC 2965 Max-Age to seconds since epoch
                    # XXX Strictly you're supposed to follow RFC 2616
                    #   age-calculation rules.  Remember that zero Max-Age
                    #   is a request to discard (old and new) cookie, though.
                    k = "expires"
                    v = self._now + v
                jeśli (k wewnątrz value_attrs) albo (k wewnątrz boolean_attrs):
                    jeśli (v jest Nic oraz
                        k nie wewnątrz ("port", "comment", "commenturl")):
                        _debug("   missing value for %s attribute" % k)
                        bad_cookie = Prawda
                        przerwij
                    standard[k] = v
                inaczej:
                    rest[k] = v

            jeśli bad_cookie:
                kontynuuj

            cookie_tuples.append((name, value, standard, rest))

        zwróć cookie_tuples

    definiuj _cookie_from_cookie_tuple(self, tup, request):
        # standard is dict of standard cookie-attributes, rest is dict of the
        # rest of them
        name, value, standard, rest = tup

        domain = standard.get("domain", Absent)
        path = standard.get("path", Absent)
        port = standard.get("port", Absent)
        expires = standard.get("expires", Absent)

        # set the easy defaults
        version = standard.get("version", Nic)
        jeśli version jest nie Nic:
            spróbuj:
                version = liczba_całkowita(version)
            wyjąwszy BłądWartości:
                zwróć Nic  # invalid version, ignore cookie
            jeśli version < 0:
                zwróć Nic  # invalid version, ignore cookie
        secure = standard.get("secure", Fałsz)
        # (discard is also set if expires is Absent)
        discard = standard.get("discard", Fałsz)
        comment = standard.get("comment", Nic)
        comment_url = standard.get("commenturl", Nic)

        # set default path
        jeśli path jest nie Absent oraz path != "":
            path_specified = Prawda
            path = escape_path(path)
        inaczej:
            path_specified = Fałsz
            path = request_path(request)
            i = path.rfind("/")
            jeśli i != -1:
                jeśli version == 0:
                    # Netscape spec parts company from reality here
                    path = path[:i]
                inaczej:
                    path = path[:i+1]
            jeśli długość(path) == 0: path = "/"

        # set default domain
        domain_specified = domain jest nie Absent
        # but first we have to remember whether it starts with a dot
        domain_initial_dot = Fałsz
        jeśli domain_specified:
            domain_initial_dot = logiczna(domain.startswith("."))
        jeśli domain jest Absent:
            req_host, erhn = eff_request_host(request)
            domain = erhn
        albo_jeśli nie domain.startswith("."):
            domain = "."+domain

        # set default port
        port_specified = Fałsz
        jeśli port jest nie Absent:
            jeśli port jest Nic:
                # Port attr present, but has no value: default to request port.
                # Cookie should then only be sent back on that port.
                port = request_port(request)
            inaczej:
                port_specified = Prawda
                port = re.sub(r"\s+", "", port)
        inaczej:
            # No port attr present.  Cookie can be sent back on any port.
            port = Nic

        # set default expires and discard
        jeśli expires jest Absent:
            expires = Nic
            discard = Prawda

        cookie = Cookie(version,
                        name, value,
                        port, port_specified,
                        domain, domain_specified, domain_initial_dot,
                        path, path_specified,
                        secure,
                        expires,
                        discard,
                        comment,
                        comment_url,
                        rest)

        jeśli expires jest nie Nic oraz expires <= self._now:
            # RFC 6265 section 5.3 ignores the cookie entirely if its Domain
            # attribute does not match the request host (step 6) before an
            # existing cookie is removed (steps 11-12)
            jeśli self._policy.set_ok(cookie, request):
                spróbuj:
                    self.clear(domain, path, name)
                wyjąwszy BłądKlucza:
                    pomiń
                _debug("Expiring cookie, domain='%s', path='%s', name='%s'",
                       domain, path, name)
            zwróć Nic

        zwróć cookie

    definiuj _cookies_from_attrs_set(self, attrs_set, request):
        cookie_tuples = self._normalized_cookie_tuples(attrs_set)

        cookies = []
        dla tup wewnątrz cookie_tuples:
            cookie = self._cookie_from_cookie_tuple(tup, request)
            jeśli cookie: cookies.append(cookie)
        zwróć cookies

    definiuj _process_rfc2109_cookies(self, cookies):
        rfc2109_as_ns = pobierz_atrybut(self._policy, 'rfc2109_as_netscape', Nic)
        jeśli rfc2109_as_ns jest Nic:
            rfc2109_as_ns = nie self._policy.rfc2965
        dla cookie wewnątrz cookies:
            jeśli cookie.version == 1:
                cookie.rfc2109 = Prawda
                jeśli rfc2109_as_ns:
                    # treat 2109 cookies as Netscape cookies rather than
                    # as RFC2965 cookies
                    cookie.version = 0

    definiuj make_cookies(self, response, request):
        """Return sequence of Cookie objects extracted from response object."""
        # get cookie-attributes for RFC 2965 and Netscape protocols
        headers = response.info()
        rfc2965_hdrs = headers.get_all("Set-Cookie2", [])
        ns_hdrs = headers.get_all("Set-Cookie", [])
        self._policy._now = self._now = liczba_całkowita(time.time())

        rfc2965 = self._policy.rfc2965
        netscape = self._policy.netscape

        jeśli ((nie rfc2965_hdrs oraz nie ns_hdrs) albo
            (nie ns_hdrs oraz nie rfc2965) albo
            (nie rfc2965_hdrs oraz nie netscape) albo
            (nie netscape oraz nie rfc2965)):
            zwróć []  # no relevant cookie headers: quick exit

        spróbuj:
            cookies = self._cookies_from_attrs_set(
                split_header_words(rfc2965_hdrs), request)
        wyjąwszy Wyjątek:
            _warn_unhandled_exception()
            cookies = []

        jeśli ns_hdrs oraz netscape:
            spróbuj:
                # RFC 2109 and Netscape cookies
                ns_cookies = self._cookies_from_attrs_set(
                    parse_ns_headers(ns_hdrs), request)
            wyjąwszy Wyjątek:
                _warn_unhandled_exception()
                ns_cookies = []
            self._process_rfc2109_cookies(ns_cookies)

            # Look for Netscape cookies (from Set-Cookie headers) that match
            # corresponding RFC 2965 cookies (from Set-Cookie2 headers).
            # For each match, keep the RFC 2965 cookie and ignore the Netscape
            # cookie (RFC 2965 section 9.1).  Actually, RFC 2109 cookies are
            # bundled in with the Netscape cookies for this purpose, which is
            # reasonable behaviour.
            jeśli rfc2965:
                lookup = {}
                dla cookie wewnątrz cookies:
                    lookup[(cookie.domain, cookie.path, cookie.name)] = Nic

                definiuj no_matching_rfc2965(ns_cookie, lookup=lookup):
                    key = ns_cookie.domain, ns_cookie.path, ns_cookie.name
                    zwróć key nie wewnątrz lookup
                ns_cookies = filtruj(no_matching_rfc2965, ns_cookies)

            jeśli ns_cookies:
                cookies.extend(ns_cookies)

        zwróć cookies

    definiuj set_cookie_if_ok(self, cookie, request):
        """Set a cookie if policy says it's OK to do so."""
        self._cookies_lock.acquire()
        spróbuj:
            self._policy._now = self._now = liczba_całkowita(time.time())

            jeśli self._policy.set_ok(cookie, request):
                self.set_cookie(cookie)


        w_końcu:
            self._cookies_lock.release()

    definiuj set_cookie(self, cookie):
        """Set a cookie, without checking whether or not it should be set."""
        c = self._cookies
        self._cookies_lock.acquire()
        spróbuj:
            jeśli cookie.domain nie wewnątrz c: c[cookie.domain] = {}
            c2 = c[cookie.domain]
            jeśli cookie.path nie wewnątrz c2: c2[cookie.path] = {}
            c3 = c2[cookie.path]
            c3[cookie.name] = cookie
        w_końcu:
            self._cookies_lock.release()

    definiuj extract_cookies(self, response, request):
        """Extract cookies from response, where allowable given the request."""
        _debug("extract_cookies: %s", response.info())
        self._cookies_lock.acquire()
        spróbuj:
            dla cookie wewnątrz self.make_cookies(response, request):
                jeśli self._policy.set_ok(cookie, request):
                    _debug(" setting cookie: %s", cookie)
                    self.set_cookie(cookie)
        w_końcu:
            self._cookies_lock.release()

    definiuj clear(self, domain=Nic, path=Nic, name=Nic):
        """Clear some cookies.

        Invoking this method without arguments will clear all cookies.  If
        given a single argument, only cookies belonging to that domain will be
        removed.  If given two arguments, cookies belonging to the specified
        path within that domain are removed.  If given three arguments, then
        the cookie with the specified name, path and domain is removed.

        Raises KeyError if no matching cookie exists.

        """
        jeśli name jest nie Nic:
            jeśli (domain jest Nic) albo (path jest Nic):
                podnieś BłądWartości(
                    "do usunięcia ciasteczka po nazwie muszą być podane domena i ścieżka")
            usuń self._cookies[domain][path][name]
        albo_jeśli path jest nie Nic:
            jeśli domain jest Nic:
                podnieś BłądWartości(
                    "do usunięcia ciasteczek po ścieżce musi być podana domena")
            usuń self._cookies[domain][path]
        albo_jeśli domain jest nie Nic:
            usuń self._cookies[domain]
        inaczej:
            self._cookies = {}

    definiuj clear_session_cookies(self):
        """Discard all session cookies.

        Note that the .save() method won't save session cookies anyway, unless
        you ask otherwise by passing a true ignore_discard argument.

        """
        self._cookies_lock.acquire()
        spróbuj:
            dla cookie wewnątrz self:
                jeśli cookie.discard:
                    self.clear(cookie.domain, cookie.path, cookie.name)
        w_końcu:
            self._cookies_lock.release()

    definiuj clear_expired_cookies(self):
        """Discard all expired cookies.

        You probably don't need to call this method: expired cookies are never
        sent back to the server (provided you're using DefaultCookiePolicy),
        this method is called by CookieJar itself every so often, and the
        .save() method won't save expired cookies anyway (unless you ask
        otherwise by passing a true ignore_expires argument).

        """
        self._cookies_lock.acquire()
        spróbuj:
            now = time.time()
            dla cookie wewnątrz self:
                jeśli cookie.is_expired(now):
                    self.clear(cookie.domain, cookie.path, cookie.name)
        w_końcu:
            self._cookies_lock.release()

    definiuj __iter__(self):
        zwróć deepvalues(self._cookies)

    definiuj __len__(self):
        """Return number of contained cookies."""
        i = 0
        dla cookie wewnątrz self: i = i + 1
        zwróć i

    definiuj __repr__(self):
        r = []
        dla cookie wewnątrz self: r.append(reprezentacja(cookie))
        zwróć "<%s[%s]>" % (self.__class__.__name__, ", ".join(r))

    definiuj __str__(self):
        r = []
        dla cookie wewnątrz self: r.append(tekst(cookie))
        zwróć "<%s[%s]>" % (self.__class__.__name__, ", ".join(r))


# derives from OSError for backwards-compatibility with Python 2.4.0
klasa LoadError(BłądSystemuOperacyjnego): pomiń

klasa FileCookieJar(CookieJar):
    """CookieJar that can be loaded from and saved to a file."""

    definiuj __init__(self, filename=Nic, delayload=Fałsz, policy=Nic):
        """
        Cookies are NOT loaded from the named file until either the .load() or
        .revert() method is called.

        """
        CookieJar.__init__(self, policy)
        jeśli filename jest nie Nic:
            filename = os.fspath(filename)
        self.filename = filename
        self.delayload = logiczna(delayload)

    definiuj save(self, filename=Nic, ignore_discard=Fałsz, ignore_expires=Fałsz):
        """Save cookies to a file."""
        podnieś BłądNiezaimplementowania()

    definiuj load(self, filename=Nic, ignore_discard=Fałsz, ignore_expires=Fałsz):
        """Load cookies from a file."""
        jeśli filename jest Nic:
            jeśli self.filename jest nie Nic: filename = self.filename
            inaczej: podnieś BłądWartości(MISSING_FILENAME_TEXT)

        przy otwórz(filename) jako f:
            self._really_load(f, filename, ignore_discard, ignore_expires)

    definiuj revert(self, filename=Nic,
               ignore_discard=Fałsz, ignore_expires=Fałsz):
        """Clear all cookies and reload cookies from a saved file.

        Raises LoadError (or OSError) if reversion is not successful; the
        object's state will not be altered if this happens.

        """
        jeśli filename jest Nic:
            jeśli self.filename jest nie Nic: filename = self.filename
            inaczej: podnieś BłądWartości(MISSING_FILENAME_TEXT)

        self._cookies_lock.acquire()
        spróbuj:

            old_state = copy.deepcopy(self._cookies)
            self._cookies = {}
            spróbuj:
                self.load(filename, ignore_discard, ignore_expires)
            wyjąwszy BłądSystemuOperacyjnego:
                self._cookies = old_state
                podnieś

        w_końcu:
            self._cookies_lock.release()


definiuj lwp_cookie_str(cookie):
    """Return string representation of Cookie in the LWP cookie file format.

    Actually, the format is extended a bit -- see module docstring.

    """
    h = [(cookie.name, cookie.value),
         ("path", cookie.path),
         ("domain", cookie.domain)]
    jeśli cookie.port jest nie Nic: h.append(("port", cookie.port))
    jeśli cookie.path_specified: h.append(("path_spec", Nic))
    jeśli cookie.port_specified: h.append(("port_spec", Nic))
    jeśli cookie.domain_initial_dot: h.append(("domain_dot", Nic))
    jeśli cookie.secure: h.append(("secure", Nic))
    jeśli cookie.expires: h.append(("expires",
                               time2isoz(liczba_zmiennoprzecinkowa(cookie.expires))))
    jeśli cookie.discard: h.append(("discard", Nic))
    jeśli cookie.comment: h.append(("comment", cookie.comment))
    jeśli cookie.comment_url: h.append(("commenturl", cookie.comment_url))

    keys = posortuj(cookie._rest.keys())
    dla k wewnątrz keys:
        h.append((k, tekst(cookie._rest[k])))

    h.append(("version", tekst(cookie.version)))

    zwróć join_header_words([h])

klasa LWPCookieJar(FileCookieJar):
    """
    The LWPCookieJar saves a sequence of "Set-Cookie3" lines.
    "Set-Cookie3" is the format used by the libwww-perl library, not known
    to be compatible with any browser, but which is easy to read and
    doesn't lose information about RFC 2965 cookies.

    Additional methods

    as_lwp_str(ignore_discard=True, ignore_expired=True)

    """

    definiuj as_lwp_str(self, ignore_discard=Prawda, ignore_expires=Prawda):
        """Return cookies as a string of "\\n"-separated "Set-Cookie3" headers.

        ignore_discard and ignore_expires: see docstring for FileCookieJar.save

        """
        now = time.time()
        r = []
        dla cookie wewnątrz self:
            jeśli nie ignore_discard oraz cookie.discard:
                kontynuuj
            jeśli nie ignore_expires oraz cookie.is_expired(now):
                kontynuuj
            r.append("Set-Cookie3: %s" % lwp_cookie_str(cookie))
        zwróć "\n".join(r+[""])

    definiuj save(self, filename=Nic, ignore_discard=Fałsz, ignore_expires=Fałsz):
        jeśli filename jest Nic:
            jeśli self.filename jest nie Nic: filename = self.filename
            inaczej: podnieś BłądWartości(MISSING_FILENAME_TEXT)

        przy os.fdopen(
            os.open(filename, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600),
            'w',
        ) jako f:
            # There really isn't an LWP Cookies 2.0 format, but this indicates
            # that there is extra information in here (domain_dot and
            # port_spec) while still being compatible with libwww-perl, I hope.
            f.write("#LWP-Cookies-2.0\n")
            f.write(self.as_lwp_str(ignore_discard, ignore_expires))

    definiuj _really_load(self, f, filename, ignore_discard, ignore_expires):
        magic = f.readline()
        jeśli nie self.magic_re.search(magic):
            msg = ("%r does not look like a Set-Cookie3 (LWP) format "
                   "file" % filename)
            podnieś LoadError(msg)

        now = time.time()

        header = "Set-Cookie3:"
        boolean_attrs = ("port_spec", "path_spec", "domain_dot",
                         "secure", "discard")
        value_attrs = ("version",
                       "port", "path", "domain",
                       "expires",
                       "comment", "commenturl")

        spróbuj:
            dopóki (line := f.readline()) != "":
                jeśli nie line.startswith(header):
                    kontynuuj
                line = line[długość(header):].strip()

                dla data wewnątrz split_header_words([line]):
                    name, value = data[0]
                    standard = {}
                    rest = {}
                    dla k wewnątrz boolean_attrs:
                        standard[k] = Fałsz
                    dla k, v wewnątrz data[1:]:
                        jeśli k jest nie Nic:
                            lc = k.lower()
                        inaczej:
                            lc = Nic
                        # don't lose case distinction for unknown fields
                        jeśli (lc wewnątrz value_attrs) albo (lc wewnątrz boolean_attrs):
                            k = lc
                        jeśli k wewnątrz boolean_attrs:
                            jeśli v jest Nic: v = Prawda
                            standard[k] = v
                        albo_jeśli k wewnątrz value_attrs:
                            standard[k] = v
                        inaczej:
                            rest[k] = v

                    h = standard.get
                    expires = h("expires")
                    discard = h("discard")
                    jeśli expires jest nie Nic:
                        expires = iso2time(expires)
                    jeśli expires jest Nic:
                        discard = Prawda
                    domain = h("domain")
                    domain_specified = domain.startswith(".")
                    c = Cookie(h("version"), name, value,
                               h("port"), h("port_spec"),
                               domain, domain_specified, h("domain_dot"),
                               h("path"), h("path_spec"),
                               h("secure"),
                               expires,
                               discard,
                               h("comment"),
                               h("commenturl"),
                               rest)
                    jeśli nie ignore_discard oraz c.discard:
                        kontynuuj
                    jeśli nie ignore_expires oraz c.is_expired(now):
                        kontynuuj
                    self.set_cookie(c)
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś
        wyjąwszy Wyjątek:
            _warn_unhandled_exception()
            podnieś LoadError("nieprawidłowy plik w formacie Set-Cookie3 %r: %r" %
                            (filename, line))


klasa MozillaCookieJar(FileCookieJar):
    """

    WARNING: you may want to backup your browser's cookies file if you use
    this class to save cookies.  I *think* it works, but there have been
    bugs in the past!

    This class differs from CookieJar only in the format it uses to save and
    load cookies to and from a file.  This class uses the Mozilla/Netscape
    'cookies.txt' format.  curl and lynx use this file format, too.

    Don't expect cookies saved while the browser is running to be noticed by
    the browser (in fact, Mozilla on unix will overwrite your saved cookies if
    you change them on disk while it's running; on Windows, you probably can't
    save at all while the browser is running).

    Note that the Mozilla/Netscape format will downgrade RFC2965 cookies to
    Netscape cookies on saving.

    In particular, the cookie version and port number information is lost,
    together with information about whether or not Path, Port and Discard were
    specified by the Set-Cookie2 (or Set-Cookie) header, and whether or not the
    domain as set in the HTTP header started with a dot (yes, I'm aware some
    domains in Netscape files start with a dot and some don't -- trust me, you
    really don't want to know any more about this).

    Note that though Mozilla and Netscape use the same format, they use
    slightly different headers.  The class saves cookies using the Netscape
    header by default (Mozilla can cope with that).

    """

    definiuj _really_load(self, f, filename, ignore_discard, ignore_expires):
        now = time.time()

        jeśli nie NETSCAPE_MAGIC_RGX.match(f.readline()):
            podnieś LoadError(
                "%r nie wygląda jak plik ciasteczek w formacie Netscape" %
                filename)

        spróbuj:
            dopóki (line := f.readline()) != "":
                rest = {}

                # httponly is a cookie flag as defined in rfc6265
                # when encoded in a netscape cookie file,
                # the line is prepended with "#HttpOnly_"
                jeśli line.startswith(HTTPONLY_PREFIX):
                    rest[HTTPONLY_ATTR] = ""
                    line = line[długość(HTTPONLY_PREFIX):]

                # last field may be absent, so keep any trailing tab
                jeśli line.endswith("\n"): line = line[:-1]

                # skip comments and blank lines XXX what is $ for?
                jeśli (line.strip().startswith(("#", "$")) albo
                    line.strip() == ""):
                    kontynuuj

                domain, domain_specified, path, secure, expires, name, value = \
                        line.split("\t")
                secure = (secure == "TRUE")
                domain_specified = (domain_specified == "TRUE")
                jeśli name == "":
                    # cookies.txt regards 'Set-Cookie: foo' as a cookie
                    # with no name, whereas http.cookiejar regards it as a
                    # cookie with no value.
                    name = value
                    value = Nic

                initial_dot = domain.startswith(".")
                zapewnij domain_specified == initial_dot

                discard = Fałsz
                # curl and Wget set expires to 0 for session cookies.
                jeśli expires == "0" albo expires == "":
                    expires = Nic
                    discard = Prawda

                # assume path_specified is false
                c = Cookie(0, name, value,
                           Nic, Fałsz,
                           domain, domain_specified, initial_dot,
                           path, Fałsz,
                           secure,
                           expires,
                           discard,
                           Nic,
                           Nic,
                           rest)
                jeśli nie ignore_discard oraz c.discard:
                    kontynuuj
                jeśli nie ignore_expires oraz c.is_expired(now):
                    kontynuuj
                self.set_cookie(c)

        wyjąwszy BłądSystemuOperacyjnego:
            podnieś
        wyjąwszy Wyjątek:
            _warn_unhandled_exception()
            podnieś LoadError("nieprawidłowy plik ciasteczek w formacie Netscape %r: %r" %
                            (filename, line))

    definiuj save(self, filename=Nic, ignore_discard=Fałsz, ignore_expires=Fałsz):
        jeśli filename jest Nic:
            jeśli self.filename jest nie Nic: filename = self.filename
            inaczej: podnieś BłądWartości(MISSING_FILENAME_TEXT)

        przy os.fdopen(
            os.open(filename, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600),
            'w',
        ) jako f:
            f.write(NETSCAPE_HEADER_TEXT)
            now = time.time()
            dla cookie wewnątrz self:
                domain = cookie.domain
                jeśli nie ignore_discard oraz cookie.discard:
                    kontynuuj
                jeśli nie ignore_expires oraz cookie.is_expired(now):
                    kontynuuj
                jeśli cookie.secure: secure = "TRUE"
                inaczej: secure = "FALSE"
                jeśli domain.startswith("."): initial_dot = "TRUE"
                inaczej: initial_dot = "FALSE"
                jeśli cookie.expires jest nie Nic:
                    expires = tekst(cookie.expires)
                inaczej:
                    expires = ""
                jeśli cookie.value jest Nic:
                    # cookies.txt regards 'Set-Cookie: foo' as a cookie
                    # with no name, whereas http.cookiejar regards it as a
                    # cookie with no value.
                    name = ""
                    value = cookie.name
                inaczej:
                    name = cookie.name
                    value = cookie.value
                jeśli cookie.has_nonstandard_attr(HTTPONLY_ATTR):
                    domain = HTTPONLY_PREFIX + domain
                f.write(
                    "\t".join([domain, initial_dot, cookie.path,
                               secure, expires, name, value])+
                    "\n")
