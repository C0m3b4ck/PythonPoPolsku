r"""HTTP/1.1 client library

This module implements the client side of the HTTP and HTTPS protocols.
HTTPConnection and HTTPSConnection manage a single connection to a server;
HTTPResponse wraps the reply.

HTTPConnection goes through a number of "states", which define when a client
may legally make another request or fetch the response for a particular
request. This diagram details these state transitions:

    (null)
      |
      | HTTPConnection()
      v
    Idle
      |
      | putrequest()
      v
    Request-started
      |
      | ( putheader() )*  endheaders()
      v
    Request-sent
      |\_____________________________
      |                              | getresponse() raises
      | response = getresponse()     | ConnectionError
      v                              v
    Unread-response                Idle
    [Response-headers-read]
      |\____________________
      |                     |
      | response.read()     | putrequest()
      v                     v
    Idle                  Req-started-unread-response
                     ______/|
                   /        |
   response.read() |        | ( putheader() )*  endheaders()
                   v        v
       Request-started    Req-sent-unread-response
                            |
                            | response.read()
                            v
                          Request-sent

This diagram presents the following rules:
  -- a second request may not be started until {response-headers-read}
  -- a response [object] cannot be retrieved until {request-sent}
  -- there is no differentiation between an unread response body and a
     partially read response body

Note: this enforcement is applied by the HTTPConnection class. The
      HTTPResponse class does not enforce this state machine, which
      implies sophisticated clients may accelerate the request/response
      pipeline. Caution should be taken, though: accelerating the states
      beyond the above pattern may imply knowledge of the server's
      connection-close behavior for certain requests. For example, it
      is impossible to tell whether the server will close the connection
      UNTIL the response headers have been read; this means that further
      requests cannot be placed into the pipeline until it is known that
      the server will NOT be closing the connection.

Logical State                  __state            __response
-------------                  -------            ----------
Idle                           _CS_IDLE           None
Request-started                _CS_REQ_STARTED    None
Request-sent                   _CS_REQ_SENT       None
Unread-response                _CS_IDLE           <response_class>
Req-started-unread-response    _CS_REQ_STARTED    <response_class>
Req-sent-unread-response       _CS_REQ_SENT       <response_class>
"""

importuj email.parser
importuj email.message
importuj errno
importuj http
importuj io
importuj re
importuj socket
importuj sys
importuj collections.abc
od urllib.parse importuj urlsplit

# HTTPMessage, parse_headers(), and the HTTP status code constants are
# intentionally omitted for simplicity
__all__ = ["HTTPResponse", "HTTPConnection",
           "HTTPException", "NotConnected", "UnknownProtocol",
           "UnknownTransferEncoding", "UnimplementedFileMode",
           "IncompleteRead", "InvalidURL", "ImproperConnectionState",
           "CannotSendRequest", "CannotSendHeader", "ResponseNotReady",
           "BadStatusLine", "LineTooLong", "RemoteDisconnected", "error",
           "responses"]

HTTP_PORT = 80
HTTPS_PORT = 443

_UNKNOWN = 'UNKNOWN'

# connection states
_CS_IDLE = 'Idle'
_CS_REQ_STARTED = 'Request-started'
_CS_REQ_SENT = 'Request-sent'


# hack to maintain backwards compatibility
zmienne_globalne().update(http.HTTPStatus.__members__)

# another hack to maintain backwards compatibility
# Mapping status codes to official W3C names
responses = {v: v.phrase dla v wewnątrz http.HTTPStatus.__members__.values()}

# maximal line length when calling readline().
_MAXLINE = 65536
_MAXHEADERS = 100

# maximal number of interim (1xx) responses tolerated before the final
# response.  Real servers send at most a few; without a bound, a server
# streaming "100 Continue" responses would hang getresponse() forever.
# A socket timeout cannot detect that as data keeps arriving within every
# timeout window.
_MAXINTERIMRESPONSES = 100

# Data larger than this will be read in chunks, to prevent extreme
# overallocation.
_MIN_READ_BUF_SIZE = 1 << 20


# Header name/value ABNF (http://tools.ietf.org/html/rfc7230#section-3.2)
#
# VCHAR          = %x21-7E
# obs-text       = %x80-FF
# header-field   = field-name ":" OWS field-value OWS
# field-name     = token
# field-value    = *( field-content / obs-fold )
# field-content  = field-vchar [ 1*( SP / HTAB ) field-vchar ]
# field-vchar    = VCHAR / obs-text
#
# obs-fold       = CRLF 1*( SP / HTAB )
#                ; obsolete line folding
#                ; see Section 3.2.4

# token          = 1*tchar
#
# tchar          = "!" / "#" / "$" / "%" / "&" / "'" / "*"
#                / "+" / "-" / "." / "^" / "_" / "`" / "|" / "~"
#                / DIGIT / ALPHA
#                ; any VCHAR, except delimiters
#
# VCHAR defined in http://tools.ietf.org/html/rfc5234#appendix-B.1

# the patterns for both name and value are more lenient than RFC
# definitions to allow for backwards compatibility
_is_legal_header_name = re.compile(rb'[^:\s][^:\r\n]*').fullmatch
_is_illegal_header_value = re.compile(rb'\n(?![ \t])|\r(?![ \t\n])').search

# These characters are not allowed within HTTP URL paths.
#  See https://tools.ietf.org/html/rfc3986#section-3.3 and the
#  https://tools.ietf.org/html/rfc3986#appendix-A pchar definition.
# Prevents CVE-2019-9740.  Includes control characters such as \r\n.
# We don't restrict chars above \x7f as putrequest() limits us to ASCII.
_contains_disallowed_url_pchar_re = re.compile('[\x00-\x20\x7f]')
# Arguably only these _should_ allowed:
#  _is_allowed_url_pchars_re = re.compile(r"^[/!$&'()*+,;=:@%a-zA-Z0-9._~-]+$")
# We are more lenient for assumed real world compatibility purposes.

# These characters are not allowed within HTTP method names
# to prevent http header injection.
_contains_disallowed_method_pchar_re = re.compile('[\x00-\x1f]')

# RFC 9112: Content-Length = 1*DIGIT and chunk-size = 1*HEXDIG.
# int() is more permissive, so we match against the grammar before calling it.
_is_legal_content_length = re.compile(r'[0-9]+').fullmatch
_is_legal_chunk_size = re.compile(rb'[0-9a-fA-F]+').fullmatch

# We always set the Content-Length header for these methods because some
# servers will otherwise respond with a 411
_METHODS_EXPECTING_BODY = {'PATCH', 'POST', 'PUT'}


definiuj _encode(data, name='data'):
    """Call data.encode("latin-1") but show a better error message."""
    spróbuj:
        zwróć data.encode("latin-1")
    wyjąwszy BłądKodowaniaUnicode jako err:
        podnieś BłądKodowaniaUnicode(
            err.encoding,
            err.object,
            err.start,
            err.end,
            "%s (%.20r) nie jest poprawne w Latin-1. Użyj %s.encode('utf-8'), jeśli chcesz wysłać to zakodowane w UTF-8." %
            (name.title(), data[err.start:err.end], name)) od Nic

definiuj _strip_ipv6_iface(enc_name: bajty) -> bajty:
    """Remove interface scope from IPv6 address."""
    enc_name, percent, _ = enc_name.partition(b"%")
    jeśli percent:
        zapewnij enc_name.startswith(b'['), enc_name
        enc_name += b']'
    zwróć enc_name

klasa HTTPMessage(email.message.Message):

    # The getallmatchingheaders() method was only used by the CGI handler
    # that was removed in Python 3.15. However, since the public API was not
    # properly defined, it will be kept for backwards compatibility reasons.

    definiuj getallmatchingheaders(self, name):
        """Find all header lines matching a given header name.

        Look through the list of headers and find all lines matching a given
        header name (and their continuation lines).  A list of the lines is
        returned, without interpretation.  If the header does not occur, an
        empty list is returned.  If the header occurs multiple times, all
        occurrences are returned.  Case is not important in the header name.

        """
        name = name.lower() + ':'
        n = długość(name)
        lst = []
        hit = 0
        dla line wewnątrz self.keys():
            jeśli line[:n].lower() == name:
                hit = 1
            albo_jeśli nie line[:1].isspace():
                hit = 0
            jeśli hit:
                lst.append(line)
        zwróć lst

definiuj _read_headers(fp, max_headers):
    """Reads potential header lines into a list from a file pointer.

    Length of line is limited by _MAXLINE, and number of
    headers is limited by max_headers.
    """
    headers = []
    jeśli max_headers jest Nic:
        max_headers = _MAXHEADERS
    dopóki Prawda:
        line = fp.readline(_MAXLINE + 1)
        jeśli długość(line) > _MAXLINE:
            podnieś LineTooLong("wiersz nagłówka")
        jeśli line wewnątrz (b'\r\n', b'\n', b''):
            przerwij
        headers.append(line)
        jeśli długość(headers) > max_headers:
            podnieś HTTPException(f"otrzymano więcej niż {max_headers} nagłówków")
    zwróć headers

definiuj _parse_header_lines(header_lines, _class=HTTPMessage):
    """
    Parses only RFC 5322 headers from header lines.

    email Parser wants to see strings rather than bytes.
    But a TextIOWrapper around self.rfile would buffer too many bytes
    from the stream, bytes which we later need to read as bytes.
    So we read the correct bytes here, as bytes, for email Parser
    to parse.

    """
    hstring = b''.join(header_lines).decode('iso-8859-1')
    zwróć email.parser.Parser(_class=_class).parsestr(hstring)

definiuj parse_headers(fp, _class=HTTPMessage, *, _max_headers=Nic):
    """Parses only RFC 5322 headers from a file pointer."""

    headers = _read_headers(fp, _max_headers)
    zwróć _parse_header_lines(headers, _class)


klasa HTTPResponse(io.BufferedIOBase):

    # See RFC 2616 sec 19.6 and RFC 1945 sec 6 for details.

    # The bytes from the socket object are iso-8859-1 strings.
    # See RFC 2616 sec 2.2 which notes an exception for MIME-encoded
    # text following RFC 2047.  The basic status line parsing only
    # accepts iso-8859-1.

    definiuj __init__(self, sock, debuglevel=0, method=Nic, url=Nic):
        # If the response includes a content-length header, we need to
        # make sure that the client doesn't read more than the
        # specified number of bytes.  If it does, it will block until
        # the server times out and closes the connection.  This will
        # happen if a self.fp.read() is done (without a size) whether
        # self.fp is buffered or not.  So, no self.fp.read() by
        # clients unless they know what they are doing.
        self.fp = sock.makefile("rb")
        self.debuglevel = debuglevel
        self._method = method

        # The HTTPResponse object is returned via urllib.  The clients
        # of http and urllib expect different attributes for the
        # headers.  headers is used here and supports urllib.  msg is
        # provided as a backwards compatibility layer for http
        # clients.

        self.headers = self.msg = Nic

        # from the Status-Line of the response
        self.version = _UNKNOWN # HTTP-Version
        self.status = _UNKNOWN  # Status-Code
        self.reason = _UNKNOWN  # Reason-Phrase

        self.chunked = _UNKNOWN         # is "chunked" being used?
        self.chunk_left = _UNKNOWN      # bytes left to read in current chunk
        self.length = _UNKNOWN          # number of bytes left in response
        self.will_close = _UNKNOWN      # conn will close at end of response
        self._max_headers = Nic        # configured header count limit

    definiuj _read_status(self):
        line = tekst(self.fp.readline(_MAXLINE + 1), "iso-8859-1")
        jeśli długość(line) > _MAXLINE:
            podnieś LineTooLong("wiersz statusu")
        jeśli self.debuglevel > 0:
            wyświetl("reply:", reprezentacja(line))
        jeśli nie line:
            # Presumably, the server closed the connection before
            # sending a valid response.
            podnieś RemoteDisconnected("Końiec zdalny zamknął połączenie bez odpowiedzi")
        spróbuj:
            version, status, reason = line.split(Nic, 2)
        wyjąwszy BłądWartości:
            spróbuj:
                version, status = line.split(Nic, 1)
                reason = ""
            wyjąwszy BłądWartości:
                # empty version will cause next test to fail.
                version = ""
        jeśli nie version.startswith("HTTP/"):
            self._close_conn()
            podnieś BadStatusLine(line)

        # The status code is a three-digit number
        spróbuj:
            status = liczba_całkowita(status)
            jeśli status < 100 albo status > 999:
                podnieś BadStatusLine(line)
        wyjąwszy BłądWartości:
            podnieś BadStatusLine(line)
        zwróć version, status, reason

    definiuj begin(self, *, _max_headers=Nic):
        jeśli self.headers jest nie Nic:
            # we've already started reading the response
            zwróć

        # Trailers of a chunked response are read by read() long after
        # begin() returns, so remember the configured header count limit
        # for _read_and_discard_trailer() to enforce.
        self._max_headers = _max_headers

        # read until we get a non-100 response
        dla _ wewnątrz zakres(_MAXINTERIMRESPONSES):
            version, status, reason = self._read_status()
            jeśli status != CONTINUE:
                przerwij
            # skip the header from the 100 response
            skipped_headers = _read_headers(self.fp, _max_headers)
            jeśli self.debuglevel > 0:
                wyświetl("headers:", skipped_headers)
            usuń skipped_headers
        inaczej:
            podnieś HTTPException(
                f"otrzymano więcej niż {_MAXINTERIMRESPONSES} odpowiedzi pośrednich")

        self.code = self.status = status
        self.reason = reason.strip()
        jeśli version wewnątrz ("HTTP/1.0", "HTTP/0.9"):
            # Some servers might still return "0.9", treat it as 1.0 anyway
            self.version = 10
        albo_jeśli version.startswith("HTTP/1."):
            self.version = 11   # use HTTP/1.1 code for HTTP/1.x where x>=1
        inaczej:
            podnieś UnknownProtocol(version)

        self.headers = self.msg = parse_headers(
            self.fp, _max_headers=_max_headers
        )

        jeśli self.debuglevel > 0:
            dla hdr, val wewnątrz self.headers.items():
                wyświetl("header:", hdr + ":", val)

        # are we using the chunked-style of transfer encoding?
        tr_enc = self.headers.get("transfer-encoding")
        jeśli tr_enc oraz tr_enc.lower() == "chunked":
            self.chunked = Prawda
            self.chunk_left = Nic
        inaczej:
            self.chunked = Fałsz

        # will the connection close at the end of the response?
        self.will_close = self._check_close()

        # do we have a Content-Length?
        # NOTE: RFC 2616, S4.4, #3 says we ignore this if tr_enc is "chunked"
        self.length = Nic
        length = self.headers.get("content-length")
        jeśli length jest nie Nic:
            # RFC 9112, section 5.1: optional whitespace (SP / HTAB) around
            # the field value is not part of the value.
            length = length.strip(' \t')
        jeśli length oraz nie self.chunked oraz _is_legal_content_length(length):
            self.length = liczba_całkowita(length)
        inaczej:
            self.length = Nic

        # does the body have a fixed length? (of zero)
        jeśli (status == NO_CONTENT albo status == NOT_MODIFIED albo
            100 <= status < 200 albo      # 1xx codes
            self._method == "HEAD"):
            self.length = 0

        # if the connection remains open, and we aren't using chunked, and
        # a content-length was not provided, then assume that the connection
        # WILL close.
        jeśli (nie self.will_close oraz
            nie self.chunked oraz
            self.length jest Nic):
            self.will_close = Prawda

    definiuj _check_close(self):
        conn = self.headers.get("connection")
        jeśli self.version == 11:
            # An HTTP/1.1 proxy is assumed to stay open unless
            # explicitly closed.
            jeśli conn oraz "close" wewnątrz conn.lower():
                zwróć Prawda
            zwróć Fałsz

        # Some HTTP/1.0 implementations have support for persistent
        # connections, using rules different than HTTP/1.1.

        # For older HTTP, Keep-Alive indicates persistent connection.
        jeśli self.headers.get("keep-alive"):
            zwróć Fałsz

        # At least Akamai returns a "Connection: Keep-Alive" header,
        # which was supposed to be sent by the client.
        jeśli conn oraz "keep-alive" wewnątrz conn.lower():
            zwróć Fałsz

        # Proxy-Connection is a netscape hack.
        pconn = self.headers.get("proxy-connection")
        jeśli pconn oraz "keep-alive" wewnątrz pconn.lower():
            zwróć Fałsz

        # otherwise, assume it will close
        zwróć Prawda

    definiuj _close_conn(self):
        fp = self.fp
        self.fp = Nic
        fp.close()

    definiuj close(self):
        spróbuj:
            nadklasa().close() # set "closed" flag
        w_końcu:
            jeśli self.fp:
                self._close_conn()

    # These implementations are for the benefit of io.BufferedReader.

    # XXX This class should probably be revised to act more like
    # the "raw stream" that BufferedReader expects.

    definiuj flush(self):
        nadklasa().flush()
        jeśli self.fp:
            self.fp.flush()

    definiuj readable(self):
        """Always returns True"""
        zwróć Prawda

    # End of "raw stream" methods

    definiuj isclosed(self):
        """True if the connection is closed."""
        # NOTE: it is possible that we will not ever call self.close(). This
        #       case occurs when will_close is TRUE, length is None, and we
        #       read up to the last byte, but NOT past it.
        #
        # IMPLIES: if will_close is FALSE, then self.close() will ALWAYS be
        #          called, meaning self.isclosed() is meaningful.
        zwróć self.fp jest Nic

    definiuj read(self, amt=Nic):
        """Read and return the response body, or up to the next amt bytes."""
        jeśli self.fp jest Nic:
            zwróć b""

        jeśli self._method == "HEAD":
            self._close_conn()
            zwróć b""

        jeśli self.chunked:
            zwróć self._read_chunked(amt)

        jeśli amt jest nie Nic oraz amt >= 0:
            jeśli self.length jest nie Nic oraz amt > self.length:
                # clip the read to the "end of response"
                amt = self.length
            s = self.fp.read(amt)
            jeśli nie s oraz amt:
                # Ideally, we would raise IncompleteRead if the content-length
                # wasn't satisfied, but it might break compatibility.
                self._close_conn()
            albo_jeśli self.length jest nie Nic:
                self.length -= długość(s)
                jeśli nie self.length:
                    self._close_conn()
            zwróć s
        inaczej:
            # Amount is not given (unbounded read) so we must check self.length
            jeśli self.length jest Nic:
                s = self.fp.read()
            inaczej:
                spróbuj:
                    s = self._safe_read(self.length)
                wyjąwszy IncompleteRead:
                    self._close_conn()
                    podnieś
                self.length = 0
            self._close_conn()        # we read everything
            zwróć s

    definiuj readinto(self, b):
        """Read up to len(b) bytes into bytearray b and return the number
        of bytes read.
        """

        jeśli self.fp jest Nic:
            zwróć 0

        jeśli self._method == "HEAD":
            self._close_conn()
            zwróć 0

        jeśli self.chunked:
            zwróć self._readinto_chunked(b)

        jeśli self.length jest nie Nic:
            jeśli długość(b) > self.length:
                # clip the read to the "end of response"
                b = widok_pamięci(b)[0:self.length]

        # we do not use _safe_read() here because this may be a .will_close
        # connection, and the user is reading more bytes than will be provided
        # (for example, reading in 1k chunks)
        n = self.fp.readinto(b)
        jeśli nie n oraz b:
            # Ideally, we would raise IncompleteRead if the content-length
            # wasn't satisfied, but it might break compatibility.
            self._close_conn()
        albo_jeśli self.length jest nie Nic:
            self.length -= n
            jeśli nie self.length:
                self._close_conn()
        zwróć n

    definiuj _read_next_chunk_size(self):
        # Read the next chunk size from the file
        line = self.fp.readline(_MAXLINE + 1)
        jeśli długość(line) > _MAXLINE:
            podnieś LineTooLong("rozmiar fragmentu")
        i = line.find(b";")
        jeśli i >= 0:
            line = line[:i] # strip chunk-extensions
        line = line.rstrip()
        spróbuj:
            jeśli nie _is_legal_chunk_size(line):
                podnieś BłądWartości("nieprawidłowy rozmiar fragmentu")
            zwróć liczba_całkowita(line, 16)
        wyjąwszy BłądWartości:
            # close the connection as protocol synchronisation is
            # probably lost
            self._close_conn()
            podnieś

    definiuj _read_and_discard_trailer(self):
        # read and discard trailer up to the CRLF terminator
        ### note: we shouldn't have any trailers!
        max_trailers = self._max_headers
        jeśli max_trailers jest Nic:
            max_trailers = _MAXHEADERS
        trailers_read = 0
        dopóki Prawda:
            line = self.fp.readline(_MAXLINE + 1)
            jeśli długość(line) > _MAXLINE:
                podnieś LineTooLong("wiersz dopełnienia")
            jeśli nie line:
                # a vanishingly small number of sites EOF without
                # sending the trailer
                przerwij
            jeśli line wewnątrz (b'\r\n', b'\n', b''):
                przerwij
            # Bound the trailer count just as response headers are bounded.
            # A server streaming trailer lines forever would otherwise hang
            # the client; a socket timeout cannot detect that as data keeps
            # arriving within every timeout window.
            trailers_read += 1
            jeśli trailers_read > max_trailers:
                podnieś HTTPException(f"otrzymano więcej niż {max_trailers} dopełnień")

    definiuj _get_chunk_left(self):
        # return self.chunk_left, reading a new chunk if necessary.
        # chunk_left == 0: at the end of the current chunk, need to close it
        # chunk_left == None: No current chunk, should read next.
        # This function returns non-zero or None if the last chunk has
        # been read.
        chunk_left = self.chunk_left
        jeśli nie chunk_left: # Can be 0 or None
            jeśli chunk_left jest nie Nic:
                # We are at the end of chunk, discard chunk end
                self._safe_read(2)  # toss the CRLF at the end of the chunk
            spróbuj:
                chunk_left = self._read_next_chunk_size()
            wyjąwszy BłądWartości:
                podnieś IncompleteRead(b'')
            jeśli chunk_left == 0:
                # last chunk: 1*("0") [ chunk-extension ] CRLF
                self._read_and_discard_trailer()
                # we read everything; close the "file"
                self._close_conn()
                chunk_left = Nic
            self.chunk_left = chunk_left
        zwróć chunk_left

    definiuj _read_chunked(self, amt=Nic):
        zapewnij self.chunked != _UNKNOWN
        jeśli amt jest nie Nic oraz amt < 0:
            amt = Nic
        value = []
        spróbuj:
            dopóki (chunk_left := self._get_chunk_left()) jest nie Nic:
                jeśli amt jest nie Nic oraz amt <= chunk_left:
                    value.append(self._safe_read(amt))
                    self.chunk_left = chunk_left - amt
                    przerwij

                value.append(self._safe_read(chunk_left))
                jeśli amt jest nie Nic:
                    amt -= chunk_left
                self.chunk_left = 0
            zwróć b''.join(value)
        wyjąwszy IncompleteRead jako exc:
            podnieś IncompleteRead(b''.join(value)) od exc

    definiuj _readinto_chunked(self, b):
        zapewnij self.chunked != _UNKNOWN
        total_bytes = 0
        mvb = widok_pamięci(b)
        spróbuj:
            dopóki Prawda:
                chunk_left = self._get_chunk_left()
                jeśli chunk_left jest Nic:
                    zwróć total_bytes

                jeśli długość(mvb) <= chunk_left:
                    n = self._safe_readinto(mvb)
                    self.chunk_left = chunk_left - n
                    zwróć total_bytes + n

                temp_mvb = mvb[:chunk_left]
                n = self._safe_readinto(temp_mvb)
                mvb = mvb[n:]
                total_bytes += n
                self.chunk_left = 0

        wyjąwszy IncompleteRead:
            podnieś IncompleteRead(bajty(b[0:total_bytes]))

    definiuj _safe_read(self, amt):
        """Read the number of bytes requested.

        This function should be used when <amt> bytes "should" be present for
        reading. If the bytes are truly not available (due to EOF), then the
        IncompleteRead exception can be used to detect the problem.
        """
        cursize = minimum(amt, _MIN_READ_BUF_SIZE)
        data = self.fp.read(cursize)
        jeśli długość(data) >= amt:
            zwróć data
        jeśli długość(data) < cursize:
            podnieś IncompleteRead(data, amt - długość(data))

        data = io.BytesIO(data)
        data.seek(0, 2)
        dopóki Prawda:
            # This is a geometric increase in read size (never more than
            # doubling out the current length of data per loop iteration).
            delta = minimum(cursize, amt - cursize)
            data.write(self.fp.read(delta))
            jeśli data.tell() >= amt:
                zwróć data.getvalue()
            cursize += delta
            jeśli data.tell() < cursize:
                podnieś IncompleteRead(data.getvalue(), amt - data.tell())

    definiuj _safe_readinto(self, b):
        """Same as _safe_read, but for reading into a buffer."""
        amt = długość(b)
        n = self.fp.readinto(b)
        jeśli n < amt:
            podnieś IncompleteRead(bajty(b[:n]), amt-n)
        zwróć n

    definiuj read1(self, n=-1):
        """Read with at most one underlying system call.  If at least one
        byte is buffered, return that instead.
        """
        jeśli self.fp jest Nic albo self._method == "HEAD":
            zwróć b""
        jeśli self.chunked:
            zwróć self._read1_chunked(n)
        jeśli self.length jest nie Nic oraz (n < 0 albo n > self.length):
            n = self.length
        result = self.fp.read1(n)
        jeśli nie result oraz n:
            self._close_conn()
        albo_jeśli self.length jest nie Nic:
            self.length -= długość(result)
            jeśli nie self.length:
                self._close_conn()
        zwróć result

    definiuj peek(self, n=-1):
        # Having this enables IOBase.readline() to read more than one
        # byte at a time
        jeśli self.fp jest Nic albo self._method == "HEAD":
            zwróć b""
        jeśli self.chunked:
            zwróć self._peek_chunked(n)
        zwróć self.fp.peek(n)

    definiuj readline(self, limit=-1):
        jeśli self.fp jest Nic albo self._method == "HEAD":
            zwróć b""
        jeśli self.chunked:
            # Fallback to IOBase readline which uses peek() and read()
            zwróć nadklasa().readline(limit)
        jeśli self.length jest nie Nic oraz (limit < 0 albo limit > self.length):
            limit = self.length
        result = self.fp.readline(limit)
        jeśli nie result oraz limit:
            self._close_conn()
        albo_jeśli self.length jest nie Nic:
            self.length -= długość(result)
            jeśli nie self.length:
                self._close_conn()
        zwróć result

    definiuj _read1_chunked(self, n):
        # Strictly speaking, _get_chunk_left() may cause more than one read,
        # but that is ok, since that is to satisfy the chunked protocol.
        chunk_left = self._get_chunk_left()
        jeśli chunk_left jest Nic albo n == 0:
            zwróć b''
        jeśli nie (0 <= n <= chunk_left):
            n = chunk_left # if n is negative or larger than chunk_left
        read = self.fp.read1(n)
        self.chunk_left -= długość(read)
        jeśli nie read:
            podnieś IncompleteRead(b"")
        zwróć read

    definiuj _peek_chunked(self, n):
        # Strictly speaking, _get_chunk_left() may cause more than one read,
        # but that is ok, since that is to satisfy the chunked protocol.
        spróbuj:
            chunk_left = self._get_chunk_left()
        wyjąwszy IncompleteRead:
            zwróć b'' # peek doesn't worry about protocol
        jeśli chunk_left jest Nic:
            zwróć b'' # eof
        # peek is allowed to return more than requested.  Just request the
        # entire chunk, and truncate what we get.
        zwróć self.fp.peek(chunk_left)[:chunk_left]

    definiuj fileno(self):
        zwróć self.fp.fileno()

    definiuj getheader(self, name, default=Nic):
        '''Returns the value of the header matching *name*.

        If there are multiple matching headers, the values are
        combined into a single string separated by commas and spaces.

        If no matching header is found, returns *default* or None if
        the *default* is not specified.

        If the headers are unknown, raises http.client.ResponseNotReady.

        '''
        jeśli self.headers jest Nic:
            podnieś ResponseNotReady()
        headers = self.headers.get_all(name) albo default
        jeśli jest_instancją(headers, tekst) albo nie ma_atrybut(headers, '__iter__'):
            zwróć headers
        inaczej:
            zwróć ', '.join(headers)

    definiuj getheaders(self):
        """Return list of (header, value) tuples."""
        jeśli self.headers jest Nic:
            podnieś ResponseNotReady()
        zwróć lista(self.headers.items())

    # We override IOBase.__iter__ so that it doesn't check for closed-ness

    definiuj __iter__(self):
        zwróć self

    # For compatibility with old-style urllib responses.

    definiuj info(self):
        '''Returns an instance of the class mimetools.Message containing
        meta-information associated with the URL.

        When the method is HTTP, these headers are those returned by
        the server at the head of the retrieved HTML page (including
        Content-Length and Content-Type).

        When the method is FTP, a Content-Length header will be
        present if (as is now usual) the server passed back a file
        length in response to the FTP retrieval request. A
        Content-Type header will be present if the MIME type can be
        guessed.

        When the method is local-file, returned headers will include
        a Date representing the file's last-modified time, a
        Content-Length giving file size, and a Content-Type
        containing a guess at the file's type. See also the
        description of the mimetools module.

        '''
        zwróć self.headers

    definiuj geturl(self):
        '''Return the real URL of the page.

        In some cases, the HTTP server redirects a client to another
        URL. The urlopen() function handles this transparently, but in
        some cases the caller needs to know which URL the client was
        redirected to. The geturl() method can be used to get at this
        redirected URL.

        '''
        zwróć self.url

    definiuj getcode(self):
        '''Return the HTTP status code that was sent with the response,
        or None if the URL is not an HTTP URL.

        '''
        zwróć self.status


definiuj _create_https_context(http_version):
    # Function also used by urllib.request to be able to set the check_hostname
    # attribute on a context object.
    context = ssl._create_default_https_context()
    # send ALPN extension to indicate HTTP/1.1 protocol
    jeśli http_version == 11:
        context.set_alpn_protocols(['http/1.1'])
    # enable PHA for TLS 1.3 connections if available
    jeśli context.post_handshake_auth jest nie Nic:
        context.post_handshake_auth = Prawda
    zwróć context


klasa HTTPConnection:

    _http_vsn = 11
    _http_vsn_str = 'HTTP/1.1'

    response_class = HTTPResponse
    default_port = HTTP_PORT
    auto_open = 1
    debuglevel = 0

    @metoda_statyczna
    definiuj _is_textIO(stream):
        """Test whether a file-like object is a text or a binary stream.
        """
        zwróć jest_instancją(stream, io.TextIOBase)

    @metoda_statyczna
    definiuj _get_content_length(body, method):
        """Get the content-length based on the body.

        If the body is None, we set Content-Length: 0 for methods that expect
        a body (RFC 7230, Section 3.3.2). We also set the Content-Length for
        any method if the body is a str or bytes-like object and not a file.
        """
        jeśli body jest Nic:
            # do an explicit check for not None here to distinguish
            # between unset and set but empty
            jeśli method.upper() wewnątrz _METHODS_EXPECTING_BODY:
                zwróć 0
            inaczej:
                zwróć Nic

        jeśli ma_atrybut(body, 'read'):
            # file-like object.
            zwróć Nic

        spróbuj:
            # does it implement the buffer protocol (bytes, bytearray, array)?
            mv = widok_pamięci(body)
            zwróć mv.nbytes
        wyjąwszy BłądTypu:
            pomiń

        jeśli jest_instancją(body, tekst):
            zwróć długość(body)

        zwróć Nic

    definiuj __init__(self, host, port=Nic, timeout=socket._GLOBAL_DEFAULT_TIMEOUT,
                 source_address=Nic, blocksize=8192, *, max_response_headers=Nic):
        self.timeout = timeout
        self.source_address = source_address
        self.blocksize = blocksize
        self.sock = Nic
        self._buffer = []
        self.__response = Nic
        self.__state = _CS_IDLE
        self._method = Nic
        self._tunnel_host = Nic
        self._tunnel_port = Nic
        self._tunnel_headers = {}
        self._raw_proxy_headers = Nic
        self.max_response_headers = max_response_headers

        (self.host, self.port) = self._get_hostport(host, port)

        self._validate_host(self.host)

        # This is stored as an instance variable to allow unit
        # tests to replace it with a suitable mockup
        self._create_connection = socket.create_connection

    definiuj set_tunnel(self, host, port=Nic, headers=Nic):
        """Set up host and port for HTTP CONNECT tunnelling.

        In a connection that uses HTTP CONNECT tunnelling, the host passed to
        the constructor is used as a proxy server that relays all communication
        to the endpoint passed to `set_tunnel`. This done by sending an HTTP
        CONNECT request to the proxy server when the connection is established.

        This method must be called before the HTTP connection has been
        established.

        The headers argument should be a mapping of extra HTTP headers to send
        with the CONNECT request.

        As HTTP/1.1 is used for HTTP CONNECT tunnelling request, as per the RFC
        (https://tools.ietf.org/html/rfc7231#section-4.3.6), a HTTP Host:
        header must be provided, matching the authority-form of the request
        target provided as the destination for the CONNECT request. If a
        HTTP Host: header is not provided via the headers argument, one
        is generated and transmitted automatically.
        """

        jeśli self.sock:
            podnieś BłądWykonania("nie można nawiązać tunelu dla już nawiązanego połączenia")

        self._tunnel_host, self._tunnel_port = self._get_hostport(host, port)
        jeśli headers:
            self._tunnel_headers = headers.copy()
        inaczej:
            self._tunnel_headers.clear()

        jeśli nie którakolwiek(header.lower() == "host" dla header wewnątrz self._tunnel_headers):
            encoded_host = self._tunnel_host.encode("idna").decode("ascii")
            self._tunnel_headers["Host"] = "%s:%d" % (
                encoded_host, self._tunnel_port)

    definiuj _get_hostport(self, host, port):
        jeśli port jest Nic:
            i = host.rfind(':')
            j = host.rfind(']')         # ipv6 addresses have [...]
            jeśli i > j:
                spróbuj:
                    port = liczba_całkowita(host[i+1:])
                wyjąwszy BłądWartości:
                    jeśli host[i+1:] == "": # http://foo.com:/ == http://foo.com/
                        port = self.default_port
                    inaczej:
                        podnieś InvalidURL("port nieliczbowy: '%s'" % host[i+1:])
                host = host[:i]
            inaczej:
                port = self.default_port
        jeśli host oraz host[0] == '[' oraz host[-1] == ']':
            host = host[1:-1]

        zwróć (host, port)

    definiuj set_debuglevel(self, level):
        self.debuglevel = level

    definiuj _wrap_ipv6(self, ip):
        jeśli b':' wewnątrz ip oraz ip[0] != b'['[0]:
            zwróć b"[" + ip + b"]"
        zwróć ip

    definiuj _tunnel(self):
        # Check the host as it is sent: the IDNA codec normalizes the name
        # first (NFKC), which maps some non-ASCII characters to ASCII ones,
        # e.g. U+00A0 (NO-BREAK SPACE) to a space.
        tunnel_host = self._tunnel_host.encode("idna")
        jeśli _contains_disallowed_url_pchar_re.search(tunnel_host.decode("ascii")):
            podnieś BłądWartości('Host tunelu nie może zawierać znaków sterujących %r'
                             % (self._tunnel_host,))
        connect = b"CONNECT %s:%d %s\r\n" % (
            self._wrap_ipv6(tunnel_host),
            self._tunnel_port,
            self._http_vsn_str.encode("ascii"))
        headers = [connect]
        dla header, value wewnątrz self._tunnel_headers.items():
            header_bytes = header.encode("latin-1")
            value_bytes = tekst(value).encode("latin-1")
            jeśli nie _is_legal_header_name(header_bytes):
                podnieś BłądWartości('Nieprawidłowa nazwa nagłówka %r' % (header_bytes,))
            jeśli _is_illegal_header_value(value_bytes):
                podnieś BłądWartości('Nieprawidłowa wartość nagłówka %r' % (value_bytes,))
            headers.append(b"%s: %s\r\n" % (header_bytes, value_bytes))
        headers.append(b"\r\n")
        # Making a single send() call instead of one per line encourages
        # the host OS to use a more optimal packet size instead of
        # potentially emitting a series of small packets.
        self.send(b"".join(headers))
        usuń headers

        response = self.response_class(self.sock, method=self._method)
        spróbuj:
            (version, code, message) = response._read_status()

            self._raw_proxy_headers = _read_headers(response.fp, self.max_response_headers)

            jeśli self.debuglevel > 0:
                dla header wewnątrz self._raw_proxy_headers:
                    wyświetl('header:', header.decode())

            jeśli code != http.HTTPStatus.OK:
                self.close()
                podnieś BłądSystemuOperacyjnego(f"Połączenie tunelowe nie powiodło się: {code} {message.strip()}")

        w_końcu:
            response.close()

    definiuj get_proxy_response_headers(self):
        """
        Returns a dictionary with the headers of the response
        received from the proxy server to the CONNECT request
        sent to set the tunnel.

        If the CONNECT request was not sent, the method returns None.
        """
        zwróć (
            _parse_header_lines(self._raw_proxy_headers)
            jeśli self._raw_proxy_headers jest nie Nic
            inaczej Nic
        )

    definiuj connect(self):
        """Connect to the host and port specified in __init__."""
        sys.audit("http.client.connect", self, self.host, self.port)
        self.sock = self._create_connection(
            (self.host,self.port), self.timeout, self.source_address)
        # Might fail in OSs that don't implement TCP_NODELAY
        spróbuj:
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.errno != errno.ENOPROTOOPT:
                podnieś

        jeśli self._tunnel_host:
            self._tunnel()

    definiuj close(self):
        """Close the connection to the HTTP server."""
        self.__state = _CS_IDLE
        spróbuj:
            sock = self.sock
            jeśli sock:
                self.sock = Nic
                sock.close()   # close it manually... there may be other refs
        w_końcu:
            response = self.__response
            jeśli response:
                self.__response = Nic
                response.close()

    definiuj send(self, data):
        """Send 'data' to the server.
        ``data`` can be a string object, a bytes object, an array object, a
        file-like object that supports a .read() method, or an iterable object.
        """

        jeśli self.sock jest Nic:
            jeśli self.auto_open:
                self.connect()
            inaczej:
                podnieś NotConnected()

        jeśli self.debuglevel > 0:
            wyświetl("send:", reprezentacja(data))
        jeśli ma_atrybut(data, "read") :
            jeśli self.debuglevel > 0:
                wyświetl("sending a readable")
            encode = self._is_textIO(data)
            jeśli encode oraz self.debuglevel > 0:
                wyświetl("encoding file using iso-8859-1")
            dopóki datablock := data.read(self.blocksize):
                jeśli encode:
                    datablock = datablock.encode("iso-8859-1")
                sys.audit("http.client.send", self, datablock)
                self.sock.sendall(datablock)
            zwróć
        sys.audit("http.client.send", self, data)
        spróbuj:
            self.sock.sendall(data)
        wyjąwszy BłądTypu:
            jeśli jest_instancją(data, collections.abc.Iterable):
                dla d wewnątrz data:
                    self.sock.sendall(d)
            inaczej:
                podnieś BłądTypu("dane powinny być obiektem bajtowym lub iterowalnym, otrzymano %r" % rodzaj(data))

    definiuj _output(self, s):
        """Add a line of output to the current request buffer.

        Assumes that the line does *not* end with \\r\\n.
        """
        self._buffer.append(s)

    definiuj _read_readable(self, readable):
        jeśli self.debuglevel > 0:
            wyświetl("reading a readable")
        encode = self._is_textIO(readable)
        jeśli encode oraz self.debuglevel > 0:
            wyświetl("encoding file using iso-8859-1")
        dopóki datablock := readable.read(self.blocksize):
            jeśli encode:
                datablock = datablock.encode("iso-8859-1")
            wydaj datablock

    definiuj _send_output(self, message_body=Nic, encode_chunked=Fałsz):
        """Send the currently buffered request and clear the buffer.

        Appends an extra \\r\\n to the buffer.
        A message_body may be specified, to be appended to the request.
        """
        self._buffer.extend((b"", b""))
        msg = b"\r\n".join(self._buffer)
        usuń self._buffer[:]
        self.send(msg)

        jeśli message_body jest nie Nic:

            # create a consistent interface to message_body
            jeśli ma_atrybut(message_body, 'read'):
                # Let file-like take precedence over byte-like.  This
                # is needed to allow the current position of mmap'ed
                # files to be taken into account.
                chunks = self._read_readable(message_body)
            inaczej:
                spróbuj:
                    # this is solely to check to see if message_body
                    # implements the buffer API.  it /would/ be easier
                    # to capture if PyObject_CheckBuffer was exposed
                    # to Python.
                    widok_pamięci(message_body)
                wyjąwszy BłądTypu:
                    spróbuj:
                        chunks = iterator(message_body)
                    wyjąwszy BłądTypu:
                        podnieś BłądTypu("message_body powinien być obiektem bajtowym lub iterowalnym, otrzymano %r"
                                        % rodzaj(message_body))
                inaczej:
                    # the object implements the buffer interface and
                    # can be passed directly into socket methods
                    chunks = (message_body,)

            dla chunk wewnątrz chunks:
                jeśli nie chunk:
                    jeśli self.debuglevel > 0:
                        wyświetl('Zero length chunk ignored')
                    kontynuuj

                jeśli encode_chunked oraz self._http_vsn == 11:
                    # chunked encoding
                    chunk = f'{długość(chunk):X}\r\n'.encode('ascii') + chunk \
                        + b'\r\n'
                self.send(chunk)

            jeśli encode_chunked oraz self._http_vsn == 11:
                # end chunked transfer
                self.send(b'0\r\n\r\n')

    definiuj putrequest(self, method, url, skip_host=Fałsz,
                   skip_accept_encoding=Fałsz):
        """Send a request to the server.

        'method' specifies an HTTP request method, e.g. 'GET'.
        'url' specifies the object being requested, e.g. '/index.html'.
        'skip_host' if True does not add automatically a 'Host:' header
        'skip_accept_encoding' if True does not add automatically an
           'Accept-Encoding:' header
        """

        # if a prior response has been completed, then forget about it.
        jeśli self.__response oraz self.__response.isclosed():
            self.__response = Nic


        # in certain cases, we cannot issue another request on this connection.
        # this occurs when:
        #   1) we are in the process of sending a request.   (_CS_REQ_STARTED)
        #   2) a response to a previous request has signalled that it is going
        #      to close the connection upon completion.
        #   3) the headers for the previous response have not been read, thus
        #      we cannot determine whether point (2) is true.   (_CS_REQ_SENT)
        #
        # if there is no prior response, then we can request at will.
        #
        # if point (2) is true, then we will have passed the socket to the
        # response (effectively meaning, "there is no prior response"), and
        # will open a new one when a new request is made.
        #
        # Note: if a prior response exists, then we *can* start a new request.
        #       We are not allowed to begin fetching the response to this new
        #       request, however, until that prior response is complete.
        #
        jeśli self.__state == _CS_IDLE:
            self.__state = _CS_REQ_STARTED
        inaczej:
            podnieś CannotSendRequest(self.__state)

        self._validate_method(method)

        # Save the method for use later in the response phase
        self._method = method

        url = url albo '/'
        self._validate_path(url)

        request = '%s %s %s' % (method, url, self._http_vsn_str)

        self._output(self._encode_request(request))

        jeśli self._http_vsn == 11:
            # Issue some standard headers for better HTTP/1.1 compliance

            jeśli nie skip_host:
                # this header is issued *only* for HTTP/1.1
                # connections. more specifically, this means it is
                # only issued when the client uses the new
                # HTTPConnection() class. backwards-compat clients
                # will be using HTTP/1.0 and those clients may be
                # issuing this header themselves. we should NOT issue
                # it twice; some web servers (such as Apache) barf
                # when they see two Host: headers

                # If we need a non-standard port,include it in the
                # header.  If the request is going through a proxy,
                # but the host of the actual URL, not the host of the
                # proxy.

                netloc = ''
                jeśli url.startswith('http'):
                    nil, netloc, nil, nil, nil = urlsplit(url)

                jeśli netloc:
                    spróbuj:
                        netloc_enc = netloc.encode("ascii")
                    wyjąwszy BłądKodowaniaUnicode:
                        netloc_enc = netloc.encode("idna")
                    self.putheader('Host', _strip_ipv6_iface(netloc_enc))
                inaczej:
                    jeśli self._tunnel_host:
                        host = self._tunnel_host
                        port = self._tunnel_port
                    inaczej:
                        host = self.host
                        port = self.port

                    spróbuj:
                        host_enc = host.encode("ascii")
                    wyjąwszy BłądKodowaniaUnicode:
                        host_enc = host.encode("idna")

                    # As per RFC 273, IPv6 address should be wrapped with []
                    # when used as Host header
                    host_enc = self._wrap_ipv6(host_enc)
                    jeśli ":" wewnątrz host:
                        host_enc = _strip_ipv6_iface(host_enc)

                    jeśli port == self.default_port:
                        self.putheader('Host', host_enc)
                    inaczej:
                        host_enc = host_enc.decode("ascii")
                        self.putheader('Host', "%s:%s" % (host_enc, port))

            # note: we are assuming that clients will not attempt to set these
            #       headers since *this* library must deal with the
            #       consequences. this also means that when the supporting
            #       libraries are updated to recognize other forms, then this
            #       code should be changed (removed or updated).

            # we only want a Content-Encoding of "identity" since we don't
            # support encodings such as x-gzip or x-deflate.
            jeśli nie skip_accept_encoding:
                self.putheader('Accept-Encoding', 'identity')

            # we can accept "chunked" Transfer-Encodings, but no others
            # NOTE: no TE header implies *only* "chunked"
            #self.putheader('TE', 'chunked')

            # if TE is supplied in the header, then it must appear in a
            # Connection header.
            #self.putheader('Connection', 'TE')

        inaczej:
            # For HTTP/1.0, the server will assume "not chunked"
            pomiń

    definiuj _encode_request(self, request):
        # ASCII also helps prevent CVE-2019-9740.
        zwróć request.encode('ascii')

    definiuj _validate_method(self, method):
        """Validate a method name for putrequest."""
        # prevent http header injection
        match = _contains_disallowed_method_pchar_re.search(method)
        jeśli match:
            podnieś BłądWartości(
                    f"metoda nie może zawierać znaków sterujących. {method!r} (znaleziono co najmniej {match.group()!r})")

    definiuj _validate_path(self, url):
        """Validate a url for putrequest."""
        # Prevent CVE-2019-9740.
        match = _contains_disallowed_url_pchar_re.search(url)
        jeśli match:
            podnieś InvalidURL(f"URL nie może zawierać znaków sterujących. {url!r} (znaleziono co najmniej {match.group()!r})")

    definiuj _validate_host(self, host):
        """Validate a host so it doesn't contain control characters."""
        # Prevent CVE-2019-18348.
        match = _contains_disallowed_url_pchar_re.search(host)
        jeśli match:
            podnieś InvalidURL(f"URL nie może zawierać znaków sterujących. {host!r} (znaleziono co najmniej {match.group()!r})")

    definiuj putheader(self, header, *values):
        """Send a request header line to the server.

        For example: h.putheader('Accept', 'text/html')
        """
        jeśli self.__state != _CS_REQ_STARTED:
            podnieś CannotSendHeader()

        jeśli ma_atrybut(header, 'encode'):
            header = header.encode('ascii')

        jeśli nie _is_legal_header_name(header):
            podnieś BłądWartości('Nieprawidłowa nazwa nagłówka %r' % (header,))

        values = lista(values)
        dla i, one_value wewnątrz wylicz(values):
            jeśli ma_atrybut(one_value, 'encode'):
                values[i] = one_value.encode('latin-1')
            albo_jeśli jest_instancją(one_value, liczba_całkowita):
                values[i] = tekst(one_value).encode('ascii')

            jeśli _is_illegal_header_value(values[i]):
                podnieś BłądWartości('Nieprawidłowa wartość nagłówka %r' % (values[i],))

        value = b'\r\n\t'.join(values)
        header = header + b': ' + value
        self._output(header)

    definiuj endheaders(self, message_body=Nic, *, encode_chunked=Fałsz):
        """Indicate that the last header line has been sent to the server.

        This method sends the request to the server.  The optional message_body
        argument can be used to pass a message body associated with the
        request.
        """
        jeśli self.__state == _CS_REQ_STARTED:
            self.__state = _CS_REQ_SENT
        inaczej:
            podnieś CannotSendHeader()
        self._send_output(message_body, encode_chunked=encode_chunked)

    definiuj request(self, method, url, body=Nic, headers={}, *,
                encode_chunked=Fałsz):
        """Send a complete request to the server."""
        self._send_request(method, url, body, headers, encode_chunked)

    definiuj _send_request(self, method, url, body, headers, encode_chunked):
        # Honor explicitly requested Host: and Accept-Encoding: headers.
        header_names = zbiór_stały(k.lower() dla k wewnątrz headers)
        skips = {}
        jeśli 'host' wewnątrz header_names:
            skips['skip_host'] = 1
        jeśli 'accept-encoding' wewnątrz header_names:
            skips['skip_accept_encoding'] = 1

        self.putrequest(method, url, **skips)

        # chunked encoding will happen if HTTP/1.1 is used and either
        # the caller passes encode_chunked=True or the following
        # conditions hold:
        # 1. content-length has not been explicitly set
        # 2. the body is a file or iterable, but not a str or bytes-like
        # 3. Transfer-Encoding has NOT been explicitly set by the caller

        jeśli 'content-length' nie wewnątrz header_names:
            # only chunk body if not explicitly set for backwards
            # compatibility, assuming the client code is already handling the
            # chunking
            jeśli 'transfer-encoding' nie wewnątrz header_names:
                # if content-length cannot be automatically determined, fall
                # back to chunked encoding
                encode_chunked = Fałsz
                content_length = self._get_content_length(body, method)
                jeśli content_length jest Nic:
                    jeśli body jest nie Nic:
                        jeśli self.debuglevel > 0:
                            wyświetl('Unable to determine size of %r' % body)
                        encode_chunked = Prawda
                        self.putheader('Transfer-Encoding', 'chunked')
                inaczej:
                    self.putheader('Content-Length', tekst(content_length))
        inaczej:
            encode_chunked = Fałsz

        dla hdr, value wewnątrz headers.items():
            self.putheader(hdr, value)
        jeśli jest_instancją(body, tekst):
            # RFC 2616 Section 3.7.1 says that text default has a
            # default charset of iso-8859-1.
            body = _encode(body, 'body')
        self.endheaders(body, encode_chunked=encode_chunked)

    definiuj getresponse(self):
        """Get the response from the server.

        If the HTTPConnection is in the correct state, returns an
        instance of HTTPResponse.

        If a request has not been sent or if a previous response has
        not be handled, ResponseNotReady is raised.  If the HTTP
        response indicates that the connection should be closed, then
        it will be closed before the response is returned.  When the
        connection is closed, the underlying socket is closed.
        """

        # if a prior response has been completed, then forget about it.
        jeśli self.__response oraz self.__response.isclosed():
            self.__response = Nic

        # if a prior response exists, then it must be completed (otherwise, we
        # cannot read this response's header to determine the connection-close
        # behavior)
        #
        # note: if a prior response existed, but was connection-close, then the
        # socket and response were made independent of this HTTPConnection
        # object since a new request requires that we open a whole new
        # connection
        #
        # this means the prior response had one of two states:
        #   1) will_close: this connection was reset and the prior socket and
        #                  response operate independently
        #   2) persistent: the response was retained and we await its
        #                  isclosed() status to become true.
        #
        jeśli self.__state != _CS_REQ_SENT albo self.__response:
            podnieś ResponseNotReady(self.__state)

        jeśli self.debuglevel > 0:
            response = self.response_class(self.sock, self.debuglevel,
                                           method=self._method)
        inaczej:
            response = self.response_class(self.sock, method=self._method)

        spróbuj:
            spróbuj:
                jeśli self.max_response_headers jest Nic:
                    response.begin()
                inaczej:
                    response.begin(_max_headers=self.max_response_headers)
            wyjąwszy BłądPołączenia:
                self.close()
                podnieś
            zapewnij response.will_close != _UNKNOWN
            self.__state = _CS_IDLE

            jeśli response.will_close:
                # this effectively passes the connection to the response
                self.close()
            inaczej:
                # remember this, so we can tell when it is complete
                self.__response = response

            zwróć response
        wyjąwszy:
            response.close()
            podnieś

spróbuj:
    importuj ssl
wyjąwszy BłądImportu:
    pomiń
inaczej:
    klasa HTTPSConnection(HTTPConnection):
        "This class allows communication via SSL."

        default_port = HTTPS_PORT

        definiuj __init__(self, host, port=Nic,
                     *, timeout=socket._GLOBAL_DEFAULT_TIMEOUT,
                     source_address=Nic, context=Nic, blocksize=8192,
                     max_response_headers=Nic):
            nadklasa(HTTPSConnection, self).__init__(host, port, timeout,
                                                  source_address,
                                                  blocksize=blocksize,
                                                  max_response_headers=max_response_headers)
            jeśli context jest Nic:
                context = _create_https_context(self._http_vsn)
            self._context = context

        definiuj connect(self):
            "Connect to a host on a given (SSL) port."

            nadklasa().connect()

            jeśli self._tunnel_host:
                server_hostname = self._tunnel_host
            inaczej:
                server_hostname = self.host

            self.sock = self._context.wrap_socket(self.sock,
                                                  server_hostname=server_hostname)

    __all__.append("HTTPSConnection")

klasa HTTPException(Wyjątek):
    # Subclasses that define an __init__ must call Exception.__init__
    # or define self.args.  Otherwise, str() will fail.
    pomiń

klasa NotConnected(HTTPException):
    pomiń

klasa InvalidURL(HTTPException):
    pomiń

klasa UnknownProtocol(HTTPException):
    definiuj __init__(self, version):
        self.args = version,
        self.version = version

klasa UnknownTransferEncoding(HTTPException):
    pomiń

klasa UnimplementedFileMode(HTTPException):
    pomiń

klasa IncompleteRead(HTTPException):
    definiuj __init__(self, partial, expected=Nic):
        self.args = partial,
        self.partial = partial
        self.expected = expected
    definiuj __repr__(self):
        jeśli self.expected jest nie Nic:
            e = ', %i more expected' % self.expected
        inaczej:
            e = ''
        zwróć '%s(%i bytes read%s)' % (self.__class__.__name__,
                                        długość(self.partial), e)
    __str__ = obiekt.__str__

klasa ImproperConnectionState(HTTPException):
    pomiń

klasa CannotSendRequest(ImproperConnectionState):
    pomiń

klasa CannotSendHeader(ImproperConnectionState):
    pomiń

klasa ResponseNotReady(ImproperConnectionState):
    pomiń

klasa BadStatusLine(HTTPException):
    definiuj __init__(self, line):
        jeśli nie line:
            line = reprezentacja(line)
        self.args = line,
        self.line = line

klasa LineTooLong(HTTPException):
    definiuj __init__(self, line_type):
        HTTPException.__init__(self, "got more than %d bytes when reading %s"
                                     % (_MAXLINE, line_type))

klasa RemoteDisconnected(BłądZerwanegoPołączenia, BadStatusLine):
    definiuj __init__(self, *pos, **kw):
        BadStatusLine.__init__(self, "")
        BłądZerwanegoPołączenia.__init__(self, *pos, **kw)

# for backwards compatibility
error = HTTPException
