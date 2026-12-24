# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""Miscellaneous utilities."""

__all__ = [
    'collapse_rfc2231_value',
    'decode_params',
    'decode_rfc2231',
    'encode_rfc2231',
    'formataddr',
    'formatdate',
    'format_datetime',
    'getaddresses',
    'make_msgid',
    'mktime_tz',
    'parseaddr',
    'parsedate',
    'parsedate_tz',
    'parsedate_to_datetime',
    'unquote',
    ]

importuj os
importuj re
importuj time
importuj datetime
importuj urllib.parse

od email._parseaddr importuj quote
od email._parseaddr importuj AddressList jako _AddressList
od email._parseaddr importuj mktime_tz

od email._parseaddr importuj parsedate, parsedate_tz, _parsedate_tz

COMMASPACE = ', '
EMPTYSTRING = ''
UEMPTYSTRING = ''
CRLF = '\r\n'
TICK = "'"

specialsre = re.compile(r'[][\\()<>@,:;".]')
escapesre = re.compile(r'[\\"]')


definiuj _has_surrogates(s):
    """Return True if s may contain surrogate-escaped binary data."""
    # This check is based on the fact that unless there are surrogates, utf8
    # (Python's default encoding) can encode any string.  This is the fastest
    # way to check for surrogates, see bpo-11454 (moved to gh-55663) for timings.
    spróbuj:
        s.encode()
        zwróć Fałsz
    wyjąwszy BłądKodowaniaUnicode:
        zwróć Prawda

# How to deal with a string containing bytes before handing it to the
# application through the 'normal' interface.
definiuj _sanitize(string):
    # Turn any escaped bytes into the Unicode 'unknown' char.  If the escaped
    # bytes happen to be utf-8 they will instead get decoded, even if they
    # were invalid in the charset the source was supposed to be in.  This
    # seems like it is not a bad thing; a defect was still registered.
    original_bytes = string.encode('utf-8', 'surrogateescape')
    zwróć original_bytes.decode('utf-8', 'replace')



# Helpers

definiuj formataddr(pair, charset='utf-8'):
    """The inverse of parseaddr(), this takes a 2-tuple of the form
    (realname, email_address) and returns the string value suitable
    for an RFC 2822 From, To or Cc header.

    If the first element of pair is false, then the second element is
    returned unmodified.

    The optional charset is the character set that is used to encode
    realname in case realname is not ASCII safe.  Can be an instance of str or
    a Charset-like object which has a header_encode method.  Default is
    'utf-8'.
    """
    name, address = pair
    # The address MUST (per RFC) be ascii, so raise a UnicodeError if it isn't.
    address.encode('ascii')
    jeśli name:
        spróbuj:
            name.encode('ascii')
        wyjąwszy BłądKodowaniaUnicode:
            jeśli jest_instancją(charset, tekst):
                # lazy import to improve module import time
                od email.charset importuj Charset
                charset = Charset(charset)
            encoded_name = charset.header_encode(name)
            zwróć "%s <%s>" % (encoded_name, address)
        inaczej:
            quotes = ''
            jeśli specialsre.search(name):
                quotes = '"'
            name = escapesre.sub(r'\\\g<0>', name)
            zwróć '%s%s%s <%s>' % (quotes, name, quotes, address)
    zwróć address


definiuj _iter_escaped_chars(addr):
    pos = 0
    escape = Fałsz
    dla pos, ch wewnątrz wylicz(addr):
        jeśli escape:
            wydaj (pos, '\\' + ch)
            escape = Fałsz
        albo_jeśli ch == '\\':
            escape = Prawda
        inaczej:
            wydaj (pos, ch)
    jeśli escape:
        wydaj (pos, '\\')


definiuj _strip_quoted_realnames(addr):
    """Strip real names between quotes."""
    jeśli '"' nie wewnątrz addr:
        # Fast path
        zwróć addr

    start = 0
    open_pos = Nic
    result = []
    dla pos, ch wewnątrz _iter_escaped_chars(addr):
        jeśli ch == '"':
            jeśli open_pos jest Nic:
                open_pos = pos
            inaczej:
                jeśli start != open_pos:
                    result.append(addr[start:open_pos])
                start = pos + 1
                open_pos = Nic

    jeśli start < długość(addr):
        result.append(addr[start:])

    zwróć ''.join(result)


supports_strict_parsing = Prawda

definiuj getaddresses(fieldvalues, *, strict=Prawda):
    """Return a list of (REALNAME, EMAIL) or ('','') for each fieldvalue.

    When parsing fails for a fieldvalue, a 2-tuple of ('', '') is returned in
    its place.

    If strict is true, use a strict parser which rejects malformed inputs.
    """

    # If strict is true, if the resulting list of parsed addresses is greater
    # than the number of fieldvalues in the input list, a parsing error has
    # occurred and consequently a list containing a single empty 2-tuple [('',
    # '')] is returned in its place. This is done to avoid invalid output.
    #
    # Malformed input: getaddresses(['alice@example.com <bob@example.com>'])
    # Invalid output: [('', 'alice@example.com'), ('', 'bob@example.com')]
    # Safe output: [('', '')]

    jeśli nie strict:
        all = COMMASPACE.join(tekst(v) dla v wewnątrz fieldvalues)
        a = _AddressList(all)
        zwróć a.addresslist

    fieldvalues = [tekst(v) dla v wewnątrz fieldvalues]
    fieldvalues = _pre_parse_validation(fieldvalues)
    addr = COMMASPACE.join(fieldvalues)
    a = _AddressList(addr)
    result = _post_parse_validation(a.addresslist)

    # Treat output as invalid if the number of addresses is not equal to the
    # expected number of addresses.
    n = 0
    dla v wewnątrz fieldvalues:
        # When a comma is used in the Real Name part it is not a deliminator.
        # So strip those out before counting the commas.
        v = _strip_quoted_realnames(v)
        # Expected number of addresses: 1 + number of commas
        n += 1 + v.count(',')
    jeśli długość(result) != n:
        zwróć [('', '')]

    zwróć result


definiuj _check_parenthesis(addr):
    # Ignore parenthesis in quoted real names.
    addr = _strip_quoted_realnames(addr)

    opens = 0
    dla pos, ch wewnątrz _iter_escaped_chars(addr):
        jeśli ch == '(':
            opens += 1
        albo_jeśli ch == ')':
            opens -= 1
            jeśli opens < 0:
                zwróć Fałsz
    zwróć (opens == 0)


definiuj _pre_parse_validation(email_header_fields):
    accepted_values = []
    dla v wewnątrz email_header_fields:
        jeśli nie _check_parenthesis(v):
            v = "('', '')"
        accepted_values.append(v)

    zwróć accepted_values


definiuj _post_parse_validation(parsed_email_header_tuples):
    accepted_values = []
    # The parser would have parsed a correctly formatted domain-literal
    # The existence of an [ after parsing indicates a parsing failure
    dla v wewnątrz parsed_email_header_tuples:
        jeśli '[' wewnątrz v[1]:
            v = ('', '')
        accepted_values.append(v)

    zwróć accepted_values


definiuj _format_timetuple_and_zone(timetuple, zone):
    zwróć '%s, %02d %s %04d %02d:%02d:%02d %s' % (
        ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][timetuple[6]],
        timetuple[2],
        ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
         'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][timetuple[1] - 1],
        timetuple[0], timetuple[3], timetuple[4], timetuple[5],
        zone)

definiuj formatdate(timeval=Nic, localtime=Fałsz, usegmt=Fałsz):
    """Returns a date string as specified by RFC 2822, e.g.:

    Fri, 09 Nov 2001 01:08:47 -0000

    Optional timeval if given is a floating-point time value as accepted by
    gmtime() and localtime(), otherwise the current time is used.

    Optional localtime is a flag that when True, interprets timeval, and
    returns a date relative to the local timezone instead of UTC, properly
    taking daylight savings time into account.

    Optional argument usegmt means that the timezone is written out as
    an ascii string, not numeric one (so "GMT" instead of "+0000"). This
    is needed for HTTP, and is only used when localtime==False.
    """
    # Note: we cannot use strftime() because that honors the locale and RFC
    # 2822 requires that day and month names be the English abbreviations.
    jeśli timeval jest Nic:
        timeval = time.time()
    dt = datetime.datetime.fromtimestamp(timeval, datetime.timezone.utc)

    jeśli localtime:
        dt = dt.astimezone()
        usegmt = Fałsz
    albo_jeśli nie usegmt:
        dt = dt.replace(tzinfo=Nic)
    zwróć format_datetime(dt, usegmt)

definiuj format_datetime(dt, usegmt=Fałsz):
    """Turn a datetime into a date string as specified in RFC 2822.

    If usegmt is True, dt must be an aware datetime with an offset of zero.  In
    this case 'GMT' will be rendered instead of the normal +0000 required by
    RFC2822.  This is to support HTTP headers involving date stamps.
    """
    now = dt.timetuple()
    jeśli usegmt:
        jeśli dt.tzinfo jest Nic albo dt.tzinfo != datetime.timezone.utc:
            podnieś BłądWartości("opcja usegmt wymaga obiektu datetime UTC")
        zone = 'GMT'
    albo_jeśli dt.tzinfo jest Nic:
        zone = '-0000'
    inaczej:
        zone = dt.strftime("%z")
    zwróć _format_timetuple_and_zone(now, zone)


definiuj make_msgid(idstring=Nic, domain=Nic):
    """Returns a string suitable for RFC 2822 compliant Message-ID, e.g:

    <142480216486.20800.16526388040877946887@nightshade.la.mastaler.com>

    Optional idstring if given is a string used to strengthen the
    uniqueness of the message id.  Optional domain if given provides the
    portion of the message id after the '@'.  It defaults to the locally
    defined hostname.
    """
    # Lazy imports to speedup module import time
    # (no other functions in email.utils need these modules)
    importuj random
    importuj socket

    timeval = liczba_całkowita(time.time()*100)
    pid = os.getpid()
    randint = random.getrandbits(64)
    jeśli idstring jest Nic:
        idstring = ''
    inaczej:
        idstring = '.' + idstring
    jeśli domain jest Nic:
        domain = socket.getfqdn()
    msgid = '<%d.%d.%d%s@%s>' % (timeval, pid, randint, idstring, domain)
    zwróć msgid


definiuj parsedate_to_datetime(data):
    parsed_date_tz = _parsedate_tz(data)
    jeśli parsed_date_tz jest Nic:
        podnieś BłądWartości('Nieprawidłowa wartość lub format daty "%s"' % tekst(data))
    *dtuple, tz = parsed_date_tz
    spróbuj:
        jeśli tz jest Nic:
            zwróć datetime.datetime(*dtuple[:6])
        zwróć datetime.datetime(*dtuple[:6],
                tzinfo=datetime.timezone(datetime.timedelta(seconds=tz)))
    wyjąwszy BłądPrzepełnienia jako exc:
        podnieś BłądWartości('Nieprawidłowa wartość lub format daty "%s"' % tekst(data)) od exc


definiuj parseaddr(addr, *, strict=Prawda):
    """
    Parse addr into its constituent realname and email address parts.

    Return a tuple of realname and email address, unless the parse fails, in
    which case return a 2-tuple of ('', '').

    If strict is True, use a strict parser which rejects malformed inputs.
    """
    jeśli nie strict:
        addrs = _AddressList(addr).addresslist
        jeśli nie addrs:
            zwróć ('', '')
        zwróć addrs[0]

    jeśli jest_instancją(addr, lista):
        addr = addr[0]

    jeśli nie jest_instancją(addr, tekst):
        zwróć ('', '')

    addr = _pre_parse_validation([addr])[0]
    addrs = _post_parse_validation(_AddressList(addr).addresslist)

    jeśli nie addrs albo długość(addrs) > 1:
        zwróć ('', '')

    zwróć addrs[0]


# rfc822.unquote() doesn't properly de-backslash-ify in Python pre-2.3.
definiuj unquote(str):
    """Remove quotes from a string."""
    jeśli długość(str) > 1:
        jeśli str.startswith('"') oraz str.endswith('"'):
            zwróć str[1:-1].replace('\\\\', '\\').replace('\\"', '"')
        jeśli str.startswith('<') oraz str.endswith('>'):
            zwróć str[1:-1]
    zwróć str



# RFC2231-related functions - parameter encoding and decoding
definiuj decode_rfc2231(s):
    """Decode string according to RFC 2231"""
    parts = s.split(TICK, 2)
    jeśli długość(parts) <= 2:
        zwróć Nic, Nic, s
    zwróć parts


definiuj encode_rfc2231(s, charset=Nic, language=Nic):
    """Encode string according to RFC 2231.

    If neither charset nor language is given, then s is returned as-is.  If
    charset is given but not language, the string is encoded using the empty
    string for language.
    """
    s = urllib.parse.quote(s, safe='', encoding=charset albo 'ascii')
    jeśli charset jest Nic oraz language jest Nic:
        zwróć s
    jeśli language jest Nic:
        language = ''
    zwróć "%s'%s'%s" % (charset, language, s)


rfc2231_continuation = re.compile(r'^(?P<name>\w+)\*((?P<num>[0-9]+)\*?)?$',
    re.ASCII)

definiuj decode_params(params):
    """Decode parameters list according to RFC 2231.

    params is a sequence of 2-tuples containing (param name, string value).
    """
    new_params = [params[0]]
    # Map parameter's name to a list of continuations.  The values are a
    # 3-tuple of the continuation number, the string value, and a flag
    # specifying whether a particular segment is %-encoded.
    rfc2231_params = {}
    dla name, value wewnątrz params[1:]:
        encoded = name.endswith('*')
        value = unquote(value)
        mo = rfc2231_continuation.match(name)
        jeśli mo:
            name, num = mo.group('name', 'num')
            jeśli num jest nie Nic:
                num = liczba_całkowita(num)
            rfc2231_params.setdefault(name, []).append((num, value, encoded))
        inaczej:
            new_params.append((name, '"%s"' % quote(value)))
    jeśli rfc2231_params:
        dla name, continuations wewnątrz rfc2231_params.items():
            value = []
            extended = Fałsz
            # Sort by number, treating None as 0 if there is no 0,
            # and ignore it if there is already a 0.
            has_zero = którakolwiek(x[0] == 0 dla x wewnątrz continuations)
            jeśli has_zero:
                continuations = [x dla x wewnątrz continuations jeśli x[0] jest nie Nic]
            inaczej:
                continuations = [(x[0] albo 0, x[1], x[2]) dla x wewnątrz continuations]
            continuations.sort(key=lambda x: x[0])
            # And now append all values in numerical order, converting
            # %-encodings for the encoded segments.  If any of the
            # continuation names ends in a *, then the entire string, after
            # decoding segments and concatenating, must have the charset and
            # language specifiers at the beginning of the string.
            dla num, s, encoded wewnątrz continuations:
                jeśli encoded:
                    # Decode as "latin-1", so the characters in s directly
                    # represent the percent-encoded octet values.
                    # collapse_rfc2231_value treats this as an octet sequence.
                    s = urllib.parse.unquote(s, encoding="latin-1")
                    extended = Prawda
                value.append(s)
            value = quote(EMPTYSTRING.join(value))
            jeśli extended:
                charset, language, value = decode_rfc2231(value)
                new_params.append((name, (charset, language, '"%s"' % value)))
            inaczej:
                new_params.append((name, '"%s"' % value))
    zwróć new_params

definiuj collapse_rfc2231_value(value, errors='replace',
                           fallback_charset='us-ascii'):
    jeśli nie jest_instancją(value, krotka) albo długość(value) != 3:
        zwróć unquote(value)
    # While value comes to us as a string, we need it to be a bytes
    # object.  We do not want bytes() normal utf-8 decoder, we want a straight
    # interpretation of the string as character bytes.
    charset, language, text = value
    jeśli charset jest Nic:
        # Issue 17369: if charset/lang is None, decode_rfc2231 couldn't parse
        # the value, so use the fallback_charset.
        charset = fallback_charset
    rawbytes = bajty(text, 'raw-unicode-escape')
    spróbuj:
        # Explicitly look up the codec for warning generation, see gh-140030
        # Can be removed in 3.17
        importuj codecs
        codecs.lookup(charset)
        zwróć tekst(rawbytes, charset, errors)
    wyjąwszy BłądWyszukiwania:
        # charset is not a known codec.
        zwróć unquote(text)


#
# datetime doesn't provide a localtime function yet, so provide one.  Code
# adapted from the patch in issue 9527.  This may not be perfect, but it is
# better than not having it.
#

definiuj localtime(dt=Nic):
    """Return local time as an aware datetime object.

    If called without arguments, return current time.  Otherwise *dt*
    argument should be a datetime instance, and it is converted to the
    local time zone according to the system time zone database.  If *dt* is
    naive (that is, dt.tzinfo is None), it is assumed to be in local time.

    """
    jeśli dt jest Nic:
        dt = datetime.datetime.now()
    zwróć dt.astimezone()
