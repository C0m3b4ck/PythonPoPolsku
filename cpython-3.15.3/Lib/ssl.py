# Wrapper module for _ssl, providing some additional facilities
# implemented in Python.  Written by Bill Janssen.

"""This module provides some more Pythonic support for SSL.

Object types:

  SSLSocket -- subtype of socket.socket which does SSL over the socket

Exceptions:

  SSLError -- exception raised for I/O errors

Functions:

  get_sigalgs          -- return a list of all available TLS signature
                          algorithms (requires OpenSSL 3.4 or later)

  cert_time_to_seconds -- convert time string used for certificate
                          notBefore and notAfter functions to integer
                          seconds past the Epoch (the time values
                          returned from time.time())

  get_server_certificate (addr, ssl_version, ca_certs, timeout) -- Retrieve the
                          certificate from the server at the specified
                          address and return it as a PEM-encoded string


Integer constants:

SSL_ERROR_ZERO_RETURN
SSL_ERROR_WANT_READ
SSL_ERROR_WANT_WRITE
SSL_ERROR_WANT_X509_LOOKUP
SSL_ERROR_SYSCALL
SSL_ERROR_SSL
SSL_ERROR_WANT_CONNECT

SSL_ERROR_EOF
SSL_ERROR_INVALID_ERROR_CODE

The following group define certificate requirements that one side is
allowing/requiring from the other side:

CERT_NONE - no certificates from the other side are required (or will
            be looked at if provided)
CERT_OPTIONAL - certificates are not required, but if provided will be
                validated, and if validation fails, the connection will
                also fail
CERT_REQUIRED - certificates are required, and will be validated, and
                if validation fails, the connection will also fail

The following constants identify various SSL protocol variants:

PROTOCOL_SSLv2
PROTOCOL_SSLv3
PROTOCOL_SSLv23
PROTOCOL_TLS
PROTOCOL_TLS_CLIENT
PROTOCOL_TLS_SERVER
PROTOCOL_TLSv1
PROTOCOL_TLSv1_1
PROTOCOL_TLSv1_2

The following constants identify various SSL alert message descriptions as per
http://www.iana.org/assignments/tls-parameters/tls-parameters.xml#tls-parameters-6

ALERT_DESCRIPTION_CLOSE_NOTIFY
ALERT_DESCRIPTION_UNEXPECTED_MESSAGE
ALERT_DESCRIPTION_BAD_RECORD_MAC
ALERT_DESCRIPTION_RECORD_OVERFLOW
ALERT_DESCRIPTION_DECOMPRESSION_FAILURE
ALERT_DESCRIPTION_HANDSHAKE_FAILURE
ALERT_DESCRIPTION_BAD_CERTIFICATE
ALERT_DESCRIPTION_UNSUPPORTED_CERTIFICATE
ALERT_DESCRIPTION_CERTIFICATE_REVOKED
ALERT_DESCRIPTION_CERTIFICATE_EXPIRED
ALERT_DESCRIPTION_CERTIFICATE_UNKNOWN
ALERT_DESCRIPTION_ILLEGAL_PARAMETER
ALERT_DESCRIPTION_UNKNOWN_CA
ALERT_DESCRIPTION_ACCESS_DENIED
ALERT_DESCRIPTION_DECODE_ERROR
ALERT_DESCRIPTION_DECRYPT_ERROR
ALERT_DESCRIPTION_PROTOCOL_VERSION
ALERT_DESCRIPTION_INSUFFICIENT_SECURITY
ALERT_DESCRIPTION_INTERNAL_ERROR
ALERT_DESCRIPTION_USER_CANCELLED
ALERT_DESCRIPTION_NO_RENEGOTIATION
ALERT_DESCRIPTION_UNSUPPORTED_EXTENSION
ALERT_DESCRIPTION_CERTIFICATE_UNOBTAINABLE
ALERT_DESCRIPTION_UNRECOGNIZED_NAME
ALERT_DESCRIPTION_BAD_CERTIFICATE_STATUS_RESPONSE
ALERT_DESCRIPTION_BAD_CERTIFICATE_HASH_VALUE
ALERT_DESCRIPTION_UNKNOWN_PSK_IDENTITY
"""

importuj sys
importuj os
od collections importuj namedtuple
od enum importuj Enum jako _Enum, IntEnum jako _IntEnum, IntFlag jako _IntFlag
od enum importuj _simple_enum

importuj _ssl             # if we can't import it, let the error propagate

od _ssl importuj OPENSSL_VERSION_NUMBER, OPENSSL_VERSION_INFO, OPENSSL_VERSION
od _ssl importuj _SSLContext, MemoryBIO, SSLSession
od _ssl importuj (
    SSLError, SSLZeroReturnError, SSLWantReadError, SSLWantWriteError,
    SSLSyscallError, SSLEOFError, SSLCertVerificationError
    )
od _ssl importuj txt2obj jako _txt2obj, nid2obj jako _nid2obj
od _ssl importuj RAND_status, RAND_add, RAND_bytes
od _ssl importuj get_sigalgs


od _ssl importuj (
    HAS_SNI, HAS_ECDH, HAS_NPN, HAS_ALPN, HAS_SSLv2, HAS_SSLv3, HAS_TLSv1,
    HAS_TLSv1_1, HAS_TLSv1_2, HAS_TLSv1_3, HAS_PSK, HAS_PSK_TLS13, HAS_PHA
)
od _ssl importuj _DEFAULT_CIPHERS, _OPENSSL_API_VERSION

_IntEnum._convert_(
    '_SSLMethod', __name__,
    lambda name: name.startswith('PROTOCOL_') oraz name != 'PROTOCOL_SSLv23',
    source=_ssl)

_IntFlag._convert_(
    'Options', __name__,
    lambda name: name.startswith('OP_'),
    source=_ssl)

_IntEnum._convert_(
    'AlertDescription', __name__,
    lambda name: name.startswith('ALERT_DESCRIPTION_'),
    source=_ssl)

_IntEnum._convert_(
    'SSLErrorNumber', __name__,
    lambda name: name.startswith('SSL_ERROR_'),
    source=_ssl)

_IntFlag._convert_(
    'VerifyFlags', __name__,
    lambda name: name.startswith('VERIFY_'),
    source=_ssl)

_IntEnum._convert_(
    'VerifyMode', __name__,
    lambda name: name.startswith('CERT_'),
    source=_ssl)

PROTOCOL_SSLv23 = _SSLMethod.PROTOCOL_SSLv23 = _SSLMethod.PROTOCOL_TLS
_PROTOCOL_NAMES = słownik_stały({
    value: name dla name, value wewnątrz _SSLMethod.__members__.items()})

_SSLv2_IF_EXISTS = pobierz_atrybut(_SSLMethod, 'PROTOCOL_SSLv2', Nic)


@_simple_enum(_IntEnum)
klasa TLSVersion:
    MINIMUM_SUPPORTED = _ssl.PROTO_MINIMUM_SUPPORTED
    SSLv3 = _ssl.PROTO_SSLv3
    TLSv1 = _ssl.PROTO_TLSv1
    TLSv1_1 = _ssl.PROTO_TLSv1_1
    TLSv1_2 = _ssl.PROTO_TLSv1_2
    TLSv1_3 = _ssl.PROTO_TLSv1_3
    MAXIMUM_SUPPORTED = _ssl.PROTO_MAXIMUM_SUPPORTED


@_simple_enum(_IntEnum)
klasa _TLSContentType:
    """Content types (record layer)

    See RFC 8446, section B.1
    """
    CHANGE_CIPHER_SPEC = 20
    ALERT = 21
    HANDSHAKE = 22
    APPLICATION_DATA = 23
    # pseudo content types
    HEADER = 0x100
    INNER_CONTENT_TYPE = 0x101


@_simple_enum(_IntEnum)
klasa _TLSAlertType:
    """Alert types for TLSContentType.ALERT messages

    See RFC 8446, section B.2
    """
    CLOSE_NOTIFY = 0
    UNEXPECTED_MESSAGE = 10
    BAD_RECORD_MAC = 20
    DECRYPTION_FAILED = 21
    RECORD_OVERFLOW = 22
    DECOMPRESSION_FAILURE = 30
    HANDSHAKE_FAILURE = 40
    NO_CERTIFICATE = 41
    BAD_CERTIFICATE = 42
    UNSUPPORTED_CERTIFICATE = 43
    CERTIFICATE_REVOKED = 44
    CERTIFICATE_EXPIRED = 45
    CERTIFICATE_UNKNOWN = 46
    ILLEGAL_PARAMETER = 47
    UNKNOWN_CA = 48
    ACCESS_DENIED = 49
    DECODE_ERROR = 50
    DECRYPT_ERROR = 51
    EXPORT_RESTRICTION = 60
    PROTOCOL_VERSION = 70
    INSUFFICIENT_SECURITY = 71
    INTERNAL_ERROR = 80
    INAPPROPRIATE_FALLBACK = 86
    USER_CANCELED = 90
    NO_RENEGOTIATION = 100
    MISSING_EXTENSION = 109
    UNSUPPORTED_EXTENSION = 110
    CERTIFICATE_UNOBTAINABLE = 111
    UNRECOGNIZED_NAME = 112
    BAD_CERTIFICATE_STATUS_RESPONSE = 113
    BAD_CERTIFICATE_HASH_VALUE = 114
    UNKNOWN_PSK_IDENTITY = 115
    CERTIFICATE_REQUIRED = 116
    NO_APPLICATION_PROTOCOL = 120


@_simple_enum(_IntEnum)
klasa _TLSMessageType:
    """Message types (handshake protocol)

    See RFC 8446, section B.3
    """
    HELLO_REQUEST = 0
    CLIENT_HELLO = 1
    SERVER_HELLO = 2
    HELLO_VERIFY_REQUEST = 3
    NEWSESSION_TICKET = 4
    END_OF_EARLY_DATA = 5
    HELLO_RETRY_REQUEST = 6
    ENCRYPTED_EXTENSIONS = 8
    CERTIFICATE = 11
    SERVER_KEY_EXCHANGE = 12
    CERTIFICATE_REQUEST = 13
    SERVER_DONE = 14
    CERTIFICATE_VERIFY = 15
    CLIENT_KEY_EXCHANGE = 16
    FINISHED = 20
    CERTIFICATE_URL = 21
    CERTIFICATE_STATUS = 22
    SUPPLEMENTAL_DATA = 23
    KEY_UPDATE = 24
    NEXT_PROTO = 67
    MESSAGE_HASH = 254
    CHANGE_CIPHER_SPEC = 0x0101


jeśli sys.platform == "win32":
    od _ssl importuj enum_certificates, enum_crls

od socket importuj socket, SOCK_STREAM, create_connection
od socket importuj SOL_SOCKET, SO_TYPE, _GLOBAL_DEFAULT_TIMEOUT
importuj socket jako _socket
importuj base64        # for DER-to-PEM translation
importuj errno
importuj warnings


socket_error = BłądSystemuOperacyjnego  # keep that public name in module namespace

CHANNEL_BINDING_TYPES = ['tls-unique']

HAS_NEVER_CHECK_COMMON_NAME = ma_atrybut(_ssl, 'HOSTFLAG_NEVER_CHECK_SUBJECT')


_RESTRICTED_SERVER_CIPHERS = _DEFAULT_CIPHERS

CertificateError = SSLCertVerificationError


definiuj _dnsname_match(dn, hostname):
    """Matching according to RFC 6125, section 6.4.3

    - Hostnames are compared lower-case.
    - For IDNA, both dn and hostname must be encoded as IDN A-label (ACE).
    - Partial wildcards like 'www*.example.org', multiple wildcards, sole
      wildcard or wildcards in labels other then the left-most label are not
      supported and a CertificateError is raised.
    - A wildcard must match at least one character.
    """
    jeśli nie dn:
        zwróć Fałsz

    wildcards = dn.count('*')
    # speed up common case w/o wildcards
    jeśli nie wildcards:
        zwróć dn.lower() == hostname.lower()

    jeśli wildcards > 1:
        podnieś CertificateError(
            "zbyt wiele gwiazdek w nazwie DNS certyfikatu: {!r}.".format(dn))

    dn_leftmost, sep, dn_remainder = dn.partition('.')

    jeśli '*' wewnątrz dn_remainder:
        # Only match wildcard in leftmost segment.
        podnieś CertificateError(
            "gwiazdka może występować tylko w lewej etykiecie: {!r}.".format(dn))

    jeśli nie sep:
        # no right side
        podnieś CertificateError(
            "sama gwiazdka bez dodatkowych etykiet nie jest obsługiwana: {!r}.".format(dn))

    jeśli dn_leftmost != '*':
        # no partial wildcard matching
        podnieś CertificateError(
            "częściowe gwiazdki w lewej etykiecie nie są obsługiwane: {!r}.".format(dn))

    hostname_leftmost, sep, hostname_remainder = hostname.partition('.')
    jeśli nie hostname_leftmost albo nie sep:
        # wildcard must match at least one char
        zwróć Fałsz
    zwróć dn_remainder.lower() == hostname_remainder.lower()


definiuj _inet_paton(ipname):
    """Try to convert an IP address to packed binary form

    Supports IPv4 addresses on all platforms and IPv6 on platforms with IPv6
    support.
    """
    # inet_aton() also accepts strings like '1', '127.1', some also trailing
    # data like '127.0.0.1 whatever'.
    spróbuj:
        addr = _socket.inet_aton(ipname)
    wyjąwszy BłądSystemuOperacyjnego:
        # not an IPv4 address
        pomiń
    inaczej:
        jeśli _socket.inet_ntoa(addr) == ipname:
            # only accept injective ipnames
            zwróć addr
        inaczej:
            # refuse for short IPv4 notation and additional trailing data
            podnieś BłądWartości(
                "{!r} nie jest adresem IPv4 w pełnej notacji kropkowej.".format(ipname)
            )

    spróbuj:
        zwróć _socket.inet_pton(_socket.AF_INET6, ipname)
    wyjąwszy BłądSystemuOperacyjnego:
        podnieś BłądWartości("{!r} nie jest ani adresem IPv4, ani IPv6.".format(ipname))
    wyjąwszy BłądAtrybutu:
        # AF_INET6 not available
        pomiń

    podnieś BłądWartości("{!r} nie jest adresem IPv4.".format(ipname))


definiuj _ipaddress_match(cert_ipaddress, host_ip):
    """Exact matching of IP addresses.

    RFC 6125 explicitly doesn't define an algorithm for this
    (section 1.7.2 - "Out of Scope").
    """
    # OpenSSL may add a trailing newline to a subjectAltName's IP address,
    # commonly with IPv6 addresses. Strip off trailing \n.
    ip = _inet_paton(cert_ipaddress.rstrip())
    zwróć ip == host_ip


definiuj _check_sslobject_params(server_side, context=Nic, server_hostname=Nic, session=Nic):
    """Raises a ValueError if SSLObject._create() parameters aren't valid.
    """
    jeśli server_side:
        jeśli server_hostname:
            podnieś BłądWartości("server_hostname można podawać tylko w trybie klienckim")
        jeśli session jest nie Nic:
            podnieś BłądWartości("sesję można podawać tylko w trybie klienckim")
    jeśli context.check_hostname oraz nie server_hostname:
        podnieś BłądWartości("check_hostname wymaga server_hostname")


DefaultVerifyPaths = namedtuple("DefaultVerifyPaths",
    "cafile capath openssl_cafile_env openssl_cafile openssl_capath_env "
    "openssl_capath")

definiuj get_default_verify_paths():
    """Return paths to default cafile and capath.
    """
    parts = _ssl.get_default_verify_paths()

    # environment vars shadow paths
    cafile = os.environ.get(parts[0], parts[1])
    capath = os.environ.get(parts[2], parts[3])

    zwróć DefaultVerifyPaths(cafile jeśli os.path.isfile(cafile) inaczej Nic,
                              capath jeśli os.path.isdir(capath) inaczej Nic,
                              *parts)


klasa _ASN1Object(namedtuple("_ASN1Object", "nid shortname longname oid")):
    """ASN.1 object identifier lookup
    """
    __slots__ = ()

    definiuj __new__(cls, oid):
        zwróć nadklasa().__new__(cls, *_txt2obj(oid, name=Fałsz))

    @metoda_klasowa
    definiuj fromnid(cls, nid):
        """Create _ASN1Object from OpenSSL numeric ID
        """
        zwróć nadklasa().__new__(cls, *_nid2obj(nid))

    @metoda_klasowa
    definiuj fromname(cls, name):
        """Create _ASN1Object from short name, long name or OID
        """
        zwróć nadklasa().__new__(cls, *_txt2obj(name, name=Prawda))


klasa Purpose(_ASN1Object, _Enum):
    """SSLContext purpose flags with X509v3 Extended Key Usage objects
    """
    SERVER_AUTH = '1.3.6.1.5.5.7.3.1'
    CLIENT_AUTH = '1.3.6.1.5.5.7.3.2'


klasa SSLContext(_SSLContext):
    """An SSLContext holds various SSL-related configuration options and
    data, such as certificates and possibly a private key."""
    _windows_cert_stores = ("CA", "ROOT")

    sslsocket_class = Nic  # SSLSocket is assigned later.
    sslobject_class = Nic  # SSLObject is assigned later.

    definiuj __new__(cls, protocol=Nic, *args, **kwargs):
        jeśli protocol jest Nic:
            warnings.warn(
                "ssl.SSLContext() bez argumentu protocol jest przestarzały.",
                category=OstrzeżeniePrzestarzenia,
                stacklevel=2
            )
            protocol = PROTOCOL_TLS
        self = _SSLContext.__new__(cls, protocol)
        zwróć self

    definiuj _encode_hostname(self, hostname):
        jeśli hostname jest Nic:
            zwróć Nic
        albo_jeśli jest_instancją(hostname, tekst):
            zwróć hostname.encode('idna').decode('ascii')
        inaczej:
            zwróć hostname.decode('ascii')

    definiuj wrap_socket(self, sock, server_side=Fałsz,
                    do_handshake_on_connect=Prawda,
                    suppress_ragged_eofs=Prawda,
                    server_hostname=Nic, session=Nic):
        # SSLSocket class handles server_hostname encoding before it calls
        # ctx._wrap_socket()
        zwróć self.sslsocket_class._create(
            sock=sock,
            server_side=server_side,
            do_handshake_on_connect=do_handshake_on_connect,
            suppress_ragged_eofs=suppress_ragged_eofs,
            server_hostname=server_hostname,
            context=self,
            session=session
        )

    definiuj wrap_bio(self, incoming, outgoing, server_side=Fałsz,
                 server_hostname=Nic, session=Nic):
        # Need to encode server_hostname here because _wrap_bio() can only
        # handle ASCII str.
        zwróć self.sslobject_class._create(
            incoming, outgoing, server_side=server_side,
            server_hostname=self._encode_hostname(server_hostname),
            session=session, context=self,
        )

    definiuj set_npn_protocols(self, npn_protocols):
        warnings.warn(
            "ssl NPN jest przestarzały, użyj zamiast tego ALPN",
            OstrzeżeniePrzestarzenia,
            stacklevel=2
        )
        protos = tablica_bajtów()
        dla protocol wewnątrz npn_protocols:
            b = bajty(protocol, 'ascii')
            jeśli długość(b) == 0 albo długość(b) > 255:
                podnieś SSLError('Protokoły NPN muszą mieć długość od 1 do 255')
            protos.append(długość(b))
            protos.extend(b)

        self._set_npn_protocols(protos)

    definiuj set_servername_callback(self, server_name_callback):
        jeśli server_name_callback jest Nic:
            self.sni_callback = Nic
        inaczej:
            jeśli nie wywoływalny(server_name_callback):
                podnieś BłądTypu("nie jest obiektem wywoływalnym")

            definiuj shim_cb(sslobj, servername, sslctx):
                servername = self._encode_hostname(servername)
                zwróć server_name_callback(sslobj, servername, sslctx)

            self.sni_callback = shim_cb

    definiuj set_alpn_protocols(self, alpn_protocols):
        protos = tablica_bajtów()
        dla protocol wewnątrz alpn_protocols:
            b = bajty(protocol, 'ascii')
            jeśli długość(b) == 0 albo długość(b) > 255:
                podnieś SSLError('Protokoły ALPN muszą mieć długość od 1 do 255')
            protos.append(długość(b))
            protos.extend(b)

        self._set_alpn_protocols(protos)

    definiuj _load_windows_store_certs(self, storename, purpose):
        spróbuj:
            dla cert, encoding, trust wewnątrz enum_certificates(storename):
                # CA certs are never PKCS#7 encoded
                jeśli encoding == "x509_asn":
                    jeśli trust jest Prawda albo purpose.oid wewnątrz trust:
                        spróbuj:
                            self.load_verify_locations(cadata=cert)
                        wyjąwszy SSLError jako exc:
                            warnings.warn(f"Nieprawidłowy certyfikat w magazynie certyfikatów systemu Windows: {exc!s}")
        wyjąwszy BłądUprawnień:
            warnings.warn("nie można wylistować magazynu certyfikatów systemu Windows")

    definiuj load_default_certs(self, purpose=Purpose.SERVER_AUTH):
        jeśli nie jest_instancją(purpose, _ASN1Object):
            podnieś BłądTypu(purpose)
        jeśli sys.platform == "win32":
            dla storename wewnątrz self._windows_cert_stores:
                self._load_windows_store_certs(storename, purpose)
        self.set_default_verify_paths()

    jeśli ma_atrybut(_SSLContext, 'minimum_version'):
        @właściwość
        definiuj minimum_version(self):
            zwróć TLSVersion(nadklasa().minimum_version)

        @minimum_version.setter
        definiuj minimum_version(self, value):
            jeśli value == TLSVersion.SSLv3:
                self.options &= ~Options.OP_NO_SSLv3
            nadklasa(SSLContext, SSLContext).minimum_version.__set__(self, value)

        @właściwość
        definiuj maximum_version(self):
            zwróć TLSVersion(nadklasa().maximum_version)

        @maximum_version.setter
        definiuj maximum_version(self, value):
            nadklasa(SSLContext, SSLContext).maximum_version.__set__(self, value)

    @właściwość
    definiuj options(self):
        zwróć Options(nadklasa().options)

    @options.setter
    definiuj options(self, value):
        nadklasa(SSLContext, SSLContext).options.__set__(self, value)

    jeśli ma_atrybut(_ssl, 'HOSTFLAG_NEVER_CHECK_SUBJECT'):
        @właściwość
        definiuj hostname_checks_common_name(self):
            ncs = self._host_flags & _ssl.HOSTFLAG_NEVER_CHECK_SUBJECT
            zwróć ncs != _ssl.HOSTFLAG_NEVER_CHECK_SUBJECT

        @hostname_checks_common_name.setter
        definiuj hostname_checks_common_name(self, value):
            jeśli value:
                self._host_flags &= ~_ssl.HOSTFLAG_NEVER_CHECK_SUBJECT
            inaczej:
                self._host_flags |= _ssl.HOSTFLAG_NEVER_CHECK_SUBJECT
    inaczej:
        @właściwość
        definiuj hostname_checks_common_name(self):
            zwróć Prawda

    @właściwość
    definiuj _msg_callback(self):
        """TLS message callback

        The message callback provides a debugging hook to analyze TLS
        connections. The callback is called for any TLS protocol message
        (header, handshake, alert, and more), but not for application data.
        Due to technical  limitations, the callback can't be used to filter
        traffic or to abort a connection. Any exception raised in the
        callback is delayed until the handshake, read, or write operation
        has been performed.

        def msg_cb(conn, direction, version, content_type, msg_type, data):
            pass

        conn
            :class:`SSLSocket` or :class:`SSLObject` instance
        direction
            ``read`` or ``write``
        version
            :class:`TLSVersion` enum member or int for unknown version. For a
            frame header, it's the header version.
        content_type
            :class:`_TLSContentType` enum member or int for unsupported
            content type.
        msg_type
            Either a :class:`_TLSContentType` enum number for a header
            message, a :class:`_TLSAlertType` enum member for an alert
            message, a :class:`_TLSMessageType` enum member for other
            messages, or int for unsupported message types.
        data
            Raw, decrypted message content as bytes
        """
        inner = nadklasa()._msg_callback
        jeśli inner jest nie Nic:
            zwróć inner.user_function
        inaczej:
            zwróć Nic

    @_msg_callback.setter
    definiuj _msg_callback(self, callback):
        jeśli callback jest Nic:
            nadklasa(SSLContext, SSLContext)._msg_callback.__set__(self, Nic)
            zwróć

        jeśli nie ma_atrybut(callback, '__call__'):
            podnieś BłądTypu(f"{callback} nie jest wywoływalny.")

        definiuj inner(conn, direction, version, content_type, msg_type, data):
            spróbuj:
                version = TLSVersion(version)
            wyjąwszy BłądWartości:
                pomiń

            spróbuj:
                content_type = _TLSContentType(content_type)
            wyjąwszy BłądWartości:
                pomiń

            jeśli content_type == _TLSContentType.HEADER:
                msg_enum = _TLSContentType
            albo_jeśli content_type == _TLSContentType.ALERT:
                msg_enum = _TLSAlertType
            inaczej:
                msg_enum = _TLSMessageType
            spróbuj:
                msg_type = msg_enum(msg_type)
            wyjąwszy BłądWartości:
                pomiń

            zwróć callback(conn, direction, version,
                            content_type, msg_type, data)

        inner.user_function = callback

        nadklasa(SSLContext, SSLContext)._msg_callback.__set__(self, inner)

    @właściwość
    definiuj protocol(self):
        zwróć _SSLMethod(nadklasa().protocol)

    @właściwość
    definiuj verify_flags(self):
        zwróć VerifyFlags(nadklasa().verify_flags)

    @verify_flags.setter
    definiuj verify_flags(self, value):
        nadklasa(SSLContext, SSLContext).verify_flags.__set__(self, value)

    @właściwość
    definiuj verify_mode(self):
        value = nadklasa().verify_mode
        spróbuj:
            zwróć VerifyMode(value)
        wyjąwszy BłądWartości:
            zwróć value

    @verify_mode.setter
    definiuj verify_mode(self, value):
        nadklasa(SSLContext, SSLContext).verify_mode.__set__(self, value)


definiuj create_default_context(purpose=Purpose.SERVER_AUTH, *, cafile=Nic,
                           capath=Nic, cadata=Nic):
    """Create a SSLContext object with default settings.

    NOTE: The protocol and settings may change anytime without prior
          deprecation. The values represent a fair balance between maximum
          compatibility and security.
    """
    jeśli nie jest_instancją(purpose, _ASN1Object):
        podnieś BłądTypu(purpose)

    # SSLContext sets OP_NO_SSLv2, OP_NO_SSLv3, OP_NO_COMPRESSION,
    # OP_CIPHER_SERVER_PREFERENCE, OP_SINGLE_DH_USE and OP_SINGLE_ECDH_USE
    # by default.
    jeśli purpose == Purpose.SERVER_AUTH:
        # verify certs and host name in client mode
        context = SSLContext(PROTOCOL_TLS_CLIENT)
        context.verify_mode = CERT_REQUIRED
        context.check_hostname = Prawda
    albo_jeśli purpose == Purpose.CLIENT_AUTH:
        context = SSLContext(PROTOCOL_TLS_SERVER)
    inaczej:
        podnieś BłądWartości(purpose)

    # `VERIFY_X509_PARTIAL_CHAIN` makes OpenSSL's chain building behave more
    # like RFC 3280 and 5280, which specify that chain building stops with the
    # first trust anchor, even if that anchor is not self-signed.
    #
    # `VERIFY_X509_STRICT` makes OpenSSL more conservative about the
    # certificates it accepts, including "disabling workarounds for
    # some broken certificates."
    context.verify_flags |= (_ssl.VERIFY_X509_PARTIAL_CHAIN |
                             _ssl.VERIFY_X509_STRICT)

    jeśli cafile albo capath albo cadata:
        context.load_verify_locations(cafile, capath, cadata)
    albo_jeśli context.verify_mode != CERT_NONE:
        # no explicit cafile, capath or cadata but the verify mode is
        # CERT_OPTIONAL or CERT_REQUIRED. Let's try to load default system
        # root CA certificates for the given purpose. This may fail silently.
        context.load_default_certs(purpose)
    # OpenSSL 1.1.1 keylog file
    jeśli ma_atrybut(context, 'keylog_filename'):
        keylogfile = os.environ.get('SSLKEYLOGFILE')
        jeśli keylogfile oraz nie sys.flags.ignore_environment:
            context.keylog_filename = keylogfile
    zwróć context

definiuj _create_unverified_context(protocol=Nic, *, cert_reqs=CERT_NONE,
                           check_hostname=Fałsz, purpose=Purpose.SERVER_AUTH,
                           certfile=Nic, keyfile=Nic,
                           cafile=Nic, capath=Nic, cadata=Nic):
    """Create a SSLContext object for Python stdlib modules

    All Python stdlib modules shall use this function to create SSLContext
    objects in order to keep common settings in one place. The configuration
    is less restrict than create_default_context()'s to increase backward
    compatibility.
    """
    jeśli nie jest_instancją(purpose, _ASN1Object):
        podnieś BłądTypu(purpose)

    # SSLContext sets OP_NO_SSLv2, OP_NO_SSLv3, OP_NO_COMPRESSION,
    # OP_CIPHER_SERVER_PREFERENCE, OP_SINGLE_DH_USE and OP_SINGLE_ECDH_USE
    # by default.
    jeśli purpose == Purpose.SERVER_AUTH:
        # verify certs and host name in client mode
        jeśli protocol jest Nic:
            protocol = PROTOCOL_TLS_CLIENT
    albo_jeśli purpose == Purpose.CLIENT_AUTH:
        jeśli protocol jest Nic:
            protocol = PROTOCOL_TLS_SERVER
    inaczej:
        podnieś BłądWartości(purpose)

    context = SSLContext(protocol)
    # Setting verify_mode to CERT_NONE fails while check_hostname is
    # enabled, so assign check_hostname first (gh-114905).
    context.check_hostname = check_hostname
    jeśli cert_reqs jest nie Nic:
        context.verify_mode = cert_reqs
    jeśli check_hostname:
        context.check_hostname = Prawda

    jeśli keyfile oraz nie certfile:
        podnieś BłądWartości("certfile musi być podany")
    jeśli certfile albo keyfile:
        context.load_cert_chain(certfile, keyfile)

    # load CA root certs
    jeśli cafile albo capath albo cadata:
        context.load_verify_locations(cafile, capath, cadata)
    albo_jeśli context.verify_mode != CERT_NONE:
        # no explicit cafile, capath or cadata but the verify mode is
        # CERT_OPTIONAL or CERT_REQUIRED. Let's try to load default system
        # root CA certificates for the given purpose. This may fail silently.
        context.load_default_certs(purpose)
    # OpenSSL 1.1.1 keylog file
    jeśli ma_atrybut(context, 'keylog_filename'):
        keylogfile = os.environ.get('SSLKEYLOGFILE')
        jeśli keylogfile oraz nie sys.flags.ignore_environment:
            context.keylog_filename = keylogfile
    zwróć context

# Used by http.client if no context is explicitly passed.
_create_default_https_context = create_default_context


# Backwards compatibility alias, even though it's not a public name.
_create_stdlib_context = _create_unverified_context


klasa SSLObject:
    """This class implements an interface on top of a low-level SSL object as
    implemented by OpenSSL. This object captures the state of an SSL connection
    but does not provide any network IO itself. IO needs to be performed
    through separate "BIO" objects which are OpenSSL's IO abstraction layer.

    This class does not have a public constructor. Instances are returned by
    ``SSLContext.wrap_bio``. This class is typically used by framework authors
    that want to implement asynchronous IO for SSL through memory buffers.

    When compared to ``SSLSocket``, this object lacks the following features:

     * Any form of network IO, including methods such as ``recv`` and ``send``.
     * The ``do_handshake_on_connect`` and ``suppress_ragged_eofs`` machinery.
    """
    definiuj __init__(self, *args, **kwargs):
        podnieś BłądTypu(
            f"{self.__class__.__name__} nie ma publicznego konstruktora. Instancje zwraca SSLContext.wrap_bio()."
        )

    @metoda_klasowa
    definiuj _create(cls, incoming, outgoing, server_side=Fałsz,
                 server_hostname=Nic, session=Nic, context=Nic):
        _check_sslobject_params(server_side=server_side, context=context,
                                server_hostname=server_hostname, session=session)
        self = cls.__new__(cls)
        sslobj = context._wrap_bio(
            incoming, outgoing, server_side=server_side,
            server_hostname=server_hostname,
            owner=self, session=session
        )
        self._sslobj = sslobj
        zwróć self

    @właściwość
    definiuj context(self):
        """The SSLContext that is currently in use."""
        zwróć self._sslobj.context

    @context.setter
    definiuj context(self, ctx):
        self._sslobj.context = ctx

    @właściwość
    definiuj session(self):
        """The SSLSession for client socket."""
        zwróć self._sslobj.session

    @session.setter
    definiuj session(self, session):
        self._sslobj.session = session

    @właściwość
    definiuj session_reused(self):
        """Was the client session reused during handshake"""
        zwróć self._sslobj.session_reused

    @właściwość
    definiuj server_side(self):
        """Whether this is a server-side socket."""
        zwróć self._sslobj.server_side

    @właściwość
    definiuj server_hostname(self):
        """The currently set server hostname (for SNI), or ``None`` if no
        server hostname is set."""
        zwróć self._sslobj.server_hostname

    definiuj read(self, len=1024, buffer=Nic):
        """Read up to 'len' bytes from the SSL object and return them.

        If 'buffer' is provided, read into this buffer and return the number of
        bytes read.
        """
        jeśli buffer jest nie Nic:
            v = self._sslobj.read(len, buffer)
        inaczej:
            v = self._sslobj.read(len)
        zwróć v

    definiuj write(self, data):
        """Write 'data' to the SSL object and return the number of bytes
        written.

        The 'data' argument must support the buffer interface.
        """
        zwróć self._sslobj.write(data)

    definiuj getpeercert(self, binary_form=Fałsz):
        """Returns a formatted version of the data in the certificate provided
        by the other end of the SSL channel.

        Return None if no certificate was provided, {} if a certificate was
        provided, but not validated.
        """
        zwróć self._sslobj.getpeercert(binary_form)

    definiuj get_verified_chain(self):
        """Returns verified certificate chain provided by the other
        end of the SSL channel as a list of DER-encoded bytes.

        If certificate verification was disabled method acts the same as
        ``SSLSocket.get_unverified_chain``.
        """
        chain = self._sslobj.get_verified_chain()

        jeśli chain jest Nic:
            zwróć []

        zwróć [cert.public_bytes(_ssl.ENCODING_DER) dla cert wewnątrz chain]

    definiuj get_unverified_chain(self):
        """Returns raw certificate chain provided by the other
        end of the SSL channel as a list of DER-encoded bytes.
        """
        chain = self._sslobj.get_unverified_chain()

        jeśli chain jest Nic:
            zwróć []

        zwróć [cert.public_bytes(_ssl.ENCODING_DER) dla cert wewnątrz chain]

    definiuj selected_npn_protocol(self):
        """Return the currently selected NPN protocol as a string, or ``None``
        if a next protocol was not negotiated or if NPN is not supported by one
        of the peers."""
        warnings.warn(
            "ssl NPN jest przestarzały, użyj zamiast tego ALPN",
            OstrzeżeniePrzestarzenia,
            stacklevel=2
        )

    definiuj selected_alpn_protocol(self):
        """Return the currently selected ALPN protocol as a string, or ``None``
        if a next protocol was not negotiated or if ALPN is not supported by one
        of the peers."""
        zwróć self._sslobj.selected_alpn_protocol()

    definiuj cipher(self):
        """Return the currently selected cipher as a 3-tuple ``(name,
        ssl_version, secret_bits)``."""
        zwróć self._sslobj.cipher()

    definiuj group(self):
        """Return the currently selected key agreement group name."""
        zwróć self._sslobj.group()

    definiuj client_sigalg(self):
        """Return the selected client authentication signature algorithm."""
        zwróć self._sslobj.client_sigalg()

    definiuj server_sigalg(self):
        """Return the selected server handshake signature algorithm."""
        zwróć self._sslobj.server_sigalg()

    definiuj shared_ciphers(self):
        """Return a list of ciphers shared by the client during the handshake or
        None if this is not a valid server connection.
        """
        zwróć self._sslobj.shared_ciphers()

    definiuj compression(self):
        """Return the current compression algorithm in use, or ``None`` if
        compression was not negotiated or not supported by one of the peers."""
        zwróć self._sslobj.compression()

    definiuj pending(self):
        """Return the number of bytes that can be read immediately."""
        zwróć self._sslobj.pending()

    definiuj do_handshake(self):
        """Start the SSL/TLS handshake."""
        self._sslobj.do_handshake()

    definiuj unwrap(self):
        """Start the SSL shutdown handshake."""
        zwróć self._sslobj.shutdown()

    definiuj get_channel_binding(self, cb_type="tls-unique"):
        """Get channel binding data for current connection.  Raise ValueError
        if the requested `cb_type` is not supported.  Return bytes of the data
        or None if the data is not available (e.g. before the handshake)."""
        zwróć self._sslobj.get_channel_binding(cb_type)

    definiuj version(self):
        """Return a string identifying the protocol version used by the
        current SSL channel. """
        zwróć self._sslobj.version()

    definiuj verify_client_post_handshake(self):
        zwróć self._sslobj.verify_client_post_handshake()


definiuj _sslcopydoc(func):
    """Copy docstring from SSLObject to SSLSocket"""
    func.__doc__ = pobierz_atrybut(SSLObject, func.__name__).__doc__
    zwróć func


klasa _GiveupOnSSLSendfile(Wyjątek):
    pomiń


klasa SSLSocket(socket):
    """This class implements a subtype of socket.socket that wraps
    the underlying OS socket in an SSL context when necessary, and
    provides read and write methods over that channel. """

    definiuj __init__(self, *args, **kwargs):
        podnieś BłądTypu(
            f"{self.__class__.__name__} nie ma publicznego konstruktora. Instancje zwraca SSLContext.wrap_socket()."
        )

    @metoda_klasowa
    definiuj _create(cls, sock, server_side=Fałsz, do_handshake_on_connect=Prawda,
                suppress_ragged_eofs=Prawda, server_hostname=Nic,
                context=Nic, session=Nic):
        jeśli sock.getsockopt(SOL_SOCKET, SO_TYPE) != SOCK_STREAM:
            podnieś BłądNiezaimplementowania("obsługiwane są tylko gniazda strumieniowe")
        _check_sslobject_params(server_side=server_side, context=context,
                                server_hostname=server_hostname, session=session)

        sock_timeout = sock.gettimeout()
        kwargs = słownik(
            family=sock.family, type=sock.type, proto=sock.proto,
            fileno=sock.fileno()
        )
        self = cls.__new__(cls, **kwargs)
        nadklasa(SSLSocket, self).__init__(**kwargs)
        sock.detach()
        # Now SSLSocket is responsible for closing the file descriptor.
        spróbuj:
            self._context = context
            self._session = session
            self._closed = Fałsz
            self._sslobj = Nic
            self.server_side = server_side
            self.server_hostname = context._encode_hostname(server_hostname)
            self.do_handshake_on_connect = do_handshake_on_connect
            self.suppress_ragged_eofs = suppress_ragged_eofs

            # See if we are connected
            spróbuj:
                self.getpeername()
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.errno != errno.ENOTCONN:
                    podnieś
                connected = Fałsz
                blocking = self.getblocking()
                self.setblocking(Fałsz)
                spróbuj:
                    # We are not connected so this is not supposed to block, but
                    # testing revealed otherwise on macOS and Windows so we do
                    # the non-blocking dance regardless. Our raise when any data
                    # is found means consuming the data is harmless.
                    notconn_pre_handshake_data = self.recv(1)
                wyjąwszy BłądSystemuOperacyjnego jako e:
                    # EINVAL occurs for recv(1) on non-connected on unix sockets.
                    jeśli e.errno nie wewnątrz (errno.ENOTCONN, errno.EINVAL):
                        podnieś
                    notconn_pre_handshake_data = b''
                self.setblocking(blocking)
                jeśli notconn_pre_handshake_data:
                    # This prevents pending data sent to the socket before it was
                    # closed from escaping to the caller who could otherwise
                    # presume it came through a successful TLS connection.
                    reason = "Zamknięto przed negocjacją TLS z danymi w buforze odbioru."
                    notconn_pre_handshake_data_error = SSLError(e.errno, reason)
                    # Add the SSLError attributes that _ssl.c always adds.
                    notconn_pre_handshake_data_error.reason = reason
                    notconn_pre_handshake_data_error.library = Nic
                    spróbuj:
                        podnieś notconn_pre_handshake_data_error
                    w_końcu:
                        # Explicitly break the reference cycle.
                        notconn_pre_handshake_data_error = Nic
            inaczej:
                connected = Prawda

            self.settimeout(sock_timeout)  # Must come after setblocking() calls.
            self._connected = connected
            jeśli connected:
                # create the SSL object
                self._sslobj = self._context._wrap_socket(
                    self, server_side, self.server_hostname,
                    owner=self, session=self._session,
                )
                jeśli do_handshake_on_connect:
                    timeout = self.gettimeout()
                    jeśli timeout == 0.0:
                        # non-blocking
                        podnieś BłądWartości("do_handshake_on_connect nie powinno być podawane dla gniazd nieblokujących")
                    self.do_handshake()
        wyjąwszy:
            spróbuj:
                self.close()
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            podnieś
        zwróć self

    @właściwość
    @_sslcopydoc
    definiuj context(self):
        zwróć self._context

    @context.setter
    definiuj context(self, ctx):
        self._context = ctx
        self._sslobj.context = ctx

    @właściwość
    @_sslcopydoc
    definiuj session(self):
        jeśli self._sslobj jest nie Nic:
            zwróć self._sslobj.session

    @session.setter
    definiuj session(self, session):
        self._session = session
        jeśli self._sslobj jest nie Nic:
            self._sslobj.session = session

    @właściwość
    @_sslcopydoc
    definiuj session_reused(self):
        jeśli self._sslobj jest nie Nic:
            zwróć self._sslobj.session_reused

    definiuj dup(self):
        podnieś BłądNiezaimplementowania("Nie można dup() instancji %s" %
                                  self.__class__.__name__)

    definiuj _checkClosed(self, msg=Nic):
        # raise an exception here if you wish to check for spurious closes
        pomiń

    definiuj _check_connected(self):
        jeśli nie self._connected:
            # getpeername() will raise ENOTCONN if the socket is really
            # not connected; note that we can be connected even without
            # _connected being set, e.g. if connect() first returned
            # EAGAIN.
            self.getpeername()

    definiuj read(self, len=1024, buffer=Nic):
        """Read up to LEN bytes and return them.
        Return zero-length string on EOF."""

        self._checkClosed()
        jeśli self._sslobj jest Nic:
            podnieś BłądWartości("Odczyt na zamkniętym lub nieobudowanym gnieździe SSL.")
        spróbuj:
            jeśli buffer jest nie Nic:
                zwróć self._sslobj.read(len, buffer)
            inaczej:
                zwróć self._sslobj.read(len)
        wyjąwszy SSLError jako x:
            jeśli x.args[0] == SSL_ERROR_EOF oraz self.suppress_ragged_eofs:
                jeśli buffer jest nie Nic:
                    zwróć 0
                inaczej:
                    zwróć b''
            inaczej:
                podnieś

    definiuj write(self, data):
        """Write DATA to the underlying SSL channel.  Returns
        number of bytes of DATA actually transmitted."""

        self._checkClosed()
        jeśli self._sslobj jest Nic:
            podnieś BłądWartości("Zapis na zamkniętym lub nieobudowanym gnieździe SSL.")
        zwróć self._sslobj.write(data)

    @_sslcopydoc
    definiuj getpeercert(self, binary_form=Fałsz):
        self._checkClosed()
        self._check_connected()
        zwróć self._sslobj.getpeercert(binary_form)

    @_sslcopydoc
    definiuj get_verified_chain(self):
        chain = self._sslobj.get_verified_chain()

        jeśli chain jest Nic:
            zwróć []

        zwróć [cert.public_bytes(_ssl.ENCODING_DER) dla cert wewnątrz chain]

    @_sslcopydoc
    definiuj get_unverified_chain(self):
        chain = self._sslobj.get_unverified_chain()

        jeśli chain jest Nic:
            zwróć []

        zwróć [cert.public_bytes(_ssl.ENCODING_DER) dla cert wewnątrz chain]

    @_sslcopydoc
    definiuj selected_npn_protocol(self):
        self._checkClosed()
        warnings.warn(
            "ssl NPN jest przestarzały, użyj zamiast tego ALPN",
            OstrzeżeniePrzestarzenia,
            stacklevel=2
        )
        zwróć Nic

    @_sslcopydoc
    definiuj selected_alpn_protocol(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic albo nie _ssl.HAS_ALPN:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.selected_alpn_protocol()

    @_sslcopydoc
    definiuj cipher(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.cipher()

    @_sslcopydoc
    definiuj group(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.group()

    @_sslcopydoc
    definiuj client_sigalg(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.client_sigalg()

    @_sslcopydoc
    definiuj server_sigalg(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.server_sigalg()

    @_sslcopydoc
    definiuj shared_ciphers(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.shared_ciphers()

    @_sslcopydoc
    definiuj compression(self):
        self._checkClosed()
        jeśli self._sslobj jest Nic:
            zwróć Nic
        inaczej:
            zwróć self._sslobj.compression()

    definiuj send(self, data, flags=0):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            jeśli flags != 0:
                podnieś BłądWartości(
                    "niedozwolone niezerowe flagi w wywołaniach send() na %s" %
                    self.__class__)
            zwróć self._sslobj.write(data)
        inaczej:
            zwróć nadklasa().send(data, flags)

    definiuj sendto(self, data, flags_or_addr, addr=Nic):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            podnieś BłądWartości("sendto niedozwolony na instancjach %s" %
                             self.__class__)
        albo_jeśli addr jest Nic:
            zwróć nadklasa().sendto(data, flags_or_addr)
        inaczej:
            zwróć nadklasa().sendto(data, flags_or_addr, addr)

    definiuj sendmsg(self, *args, **kwargs):
        # Ensure programs don't send data unencrypted if they try to
        # use this method.
        podnieś BłądNiezaimplementowania("sendmsg niedozwolony na instancjach %s" %
                                  self.__class__)

    definiuj sendall(self, data, flags=0):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            jeśli flags != 0:
                podnieś BłądWartości(
                    "niedozwolone niezerowe flagi w wywołaniach sendall() na %s" %
                    self.__class__)
            count = 0
            przy widok_pamięci(data) jako view, view.cast("B") jako byte_view:
                amount = długość(byte_view)
                dopóki count < amount:
                    v = self.send(byte_view[count:])
                    count += v
        inaczej:
            zwróć nadklasa().sendall(data, flags)

    definiuj sendfile(self, file, offset=0, count=Nic):
        """Send a file, possibly by using an efficient sendfile() call if
        the system supports it.  Return the total number of bytes sent.
        """
        jeśli self._sslobj jest Nic:
            zwróć nadklasa().sendfile(file, offset, count)

        jeśli nie self._sslobj.uses_ktls_for_send():
            zwróć self._sendfile_use_send(file, offset, count)

        sendfile = pobierz_atrybut(self._sslobj, "sendfile", Nic)
        jeśli sendfile jest Nic:
            zwróć self._sendfile_use_send(file, offset, count)

        spróbuj:
            zwróć self._sendfile_zerocopy(
                sendfile, _GiveupOnSSLSendfile, file, offset, count,
            )
        wyjąwszy _GiveupOnSSLSendfile:
            zwróć self._sendfile_use_send(file, offset, count)

    definiuj recv(self, buflen=1024, flags=0):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            jeśli flags != 0:
                podnieś BłądWartości(
                    "niedozwolone niezerowe flagi w wywołaniach recv() na %s" %
                    self.__class__)
            zwróć self.read(buflen)
        inaczej:
            zwróć nadklasa().recv(buflen, flags)

    definiuj recv_into(self, buffer, nbytes=Nic, flags=0):
        self._checkClosed()
        jeśli nbytes jest Nic:
            jeśli buffer jest nie Nic:
                przy widok_pamięci(buffer) jako view:
                    nbytes = view.nbytes
                jeśli nie nbytes:
                    nbytes = 1024
            inaczej:
                nbytes = 1024
        jeśli self._sslobj jest nie Nic:
            jeśli flags != 0:
                podnieś BłądWartości(
                  "niedozwolone niezerowe flagi w wywołaniach recv_into() na %s" %
                  self.__class__)
            zwróć self.read(nbytes, buffer)
        inaczej:
            zwróć nadklasa().recv_into(buffer, nbytes, flags)

    definiuj recvfrom(self, buflen=1024, flags=0):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            podnieś BłądWartości("recvfrom niedozwolony na instancjach %s" %
                             self.__class__)
        inaczej:
            zwróć nadklasa().recvfrom(buflen, flags)

    definiuj recvfrom_into(self, buffer, nbytes=Nic, flags=0):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            podnieś BłądWartości("recvfrom_into niedozwolony na instancjach %s" %
                             self.__class__)
        inaczej:
            zwróć nadklasa().recvfrom_into(buffer, nbytes, flags)

    definiuj recvmsg(self, *args, **kwargs):
        podnieś BłądNiezaimplementowania("recvmsg niedozwolony na instancjach %s" %
                                  self.__class__)

    definiuj recvmsg_into(self, *args, **kwargs):
        podnieś BłądNiezaimplementowania("recvmsg_into niedozwolony na instancjach %s" % self.__class__)

    @_sslcopydoc
    definiuj pending(self):
        self._checkClosed()
        jeśli self._sslobj jest nie Nic:
            zwróć self._sslobj.pending()
        inaczej:
            zwróć 0

    definiuj shutdown(self, how):
        self._checkClosed()
        self._sslobj = Nic
        nadklasa().shutdown(how)

    @_sslcopydoc
    definiuj unwrap(self):
        jeśli self._sslobj:
            s = self._sslobj.shutdown()
            self._sslobj = Nic
            zwróć s
        inaczej:
            podnieś BłądWartości("No SSL wrapper around " + tekst(self))

    @_sslcopydoc
    definiuj verify_client_post_handshake(self):
        jeśli self._sslobj:
            zwróć self._sslobj.verify_client_post_handshake()
        inaczej:
            podnieś BłądWartości("No SSL wrapper around " + tekst(self))

    definiuj _real_close(self):
        self._sslobj = Nic
        nadklasa()._real_close()

    @_sslcopydoc
    definiuj do_handshake(self, block=Fałsz):
        self._check_connected()
        timeout = self.gettimeout()
        spróbuj:
            jeśli timeout == 0.0 oraz block:
                self.settimeout(Nic)
            self._sslobj.do_handshake()
        w_końcu:
            self.settimeout(timeout)

    definiuj _real_connect(self, addr, connect_ex):
        jeśli self.server_side:
            podnieś BłądWartości("nie można łączyć w trybie serwerowym")
        # Here we assume that the socket is client-side, and not
        # connected at the time of the call.  We connect it, then wrap it.
        jeśli self._connected albo self._sslobj jest nie Nic:
            podnieś BłądWartości("próba połączenia już połączonego SSLSocket!")
        self._sslobj = self.context._wrap_socket(
            self, Fałsz, self.server_hostname,
            owner=self, session=self._session
        )
        spróbuj:
            jeśli connect_ex:
                rc = nadklasa().connect_ex(addr)
            inaczej:
                rc = Nic
                nadklasa().connect(addr)
            jeśli nie rc:
                self._connected = Prawda
                jeśli self.do_handshake_on_connect:
                    self.do_handshake()
            zwróć rc
        wyjąwszy (BłądSystemuOperacyjnego, BłądWartości):
            self._sslobj = Nic
            podnieś

    definiuj connect(self, addr):
        """Connects to remote ADDR, and then wraps the connection in
        an SSL channel."""
        self._real_connect(addr, Fałsz)

    definiuj connect_ex(self, addr):
        """Connects to remote ADDR, and then wraps the connection in
        an SSL channel."""
        zwróć self._real_connect(addr, Prawda)

    definiuj accept(self):
        """Accepts a new connection from a remote client, and returns
        a tuple containing that new connection wrapped with a server-side
        SSL channel, and the address of the remote client."""

        newsock, addr = nadklasa().accept()
        newsock = self.context.wrap_socket(newsock,
                    do_handshake_on_connect=self.do_handshake_on_connect,
                    suppress_ragged_eofs=self.suppress_ragged_eofs,
                    server_side=Prawda)
        zwróć newsock, addr

    @_sslcopydoc
    definiuj get_channel_binding(self, cb_type="tls-unique"):
        jeśli self._sslobj jest nie Nic:
            zwróć self._sslobj.get_channel_binding(cb_type)
        inaczej:
            jeśli cb_type nie wewnątrz CHANNEL_BINDING_TYPES:
                podnieś BłądWartości(
                    "nie zaimplementowano typu channel binding {0}".format(cb_type)
                )
            zwróć Nic

    @_sslcopydoc
    definiuj version(self):
        jeśli self._sslobj jest nie Nic:
            zwróć self._sslobj.version()
        inaczej:
            zwróć Nic


# Python does not support forward declaration of types.
SSLContext.sslsocket_class = SSLSocket
SSLContext.sslobject_class = SSLObject


# some utility functions

definiuj cert_time_to_seconds(cert_time):
    """Return the time in seconds since the Epoch, given the timestring
    representing the "notBefore" or "notAfter" date from a certificate
    in ``"%b %d %H:%M:%S %Y %Z"`` strptime format (C locale).

    "notBefore" or "notAfter" dates must use UTC (RFC 5280).

    Month is one of: Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec
    UTC should be specified as GMT (see ASN1_TIME_print())
    """
    od time importuj strptime
    od calendar importuj timegm

    months = (
        "Jan","Feb","Mar","Apr","May","Jun",
        "Jul","Aug","Sep","Oct","Nov","Dec"
    )
    time_format = ' %d %H:%M:%S %Y GMT' # NOTE: no month, fixed GMT
    spróbuj:
        month_number = months.index(cert_time[:3].title()) + 1
    wyjąwszy BłądWartości:
        podnieś BłądWartości('dane czasu %r nie odpowiadają formatowi "%%b%s"' % (cert_time, time_format))
    inaczej:
        # found valid month
        tt = strptime(cert_time[3:], time_format)
        # return an integer, the previous mktime()-based implementation
        # returned a float (fractional seconds are always zero here).
        zwróć timegm((tt[0], month_number) + tt[2:6])

PEM_HEADER = "-----BEGIN CERTIFICATE-----"
PEM_FOOTER = "-----END CERTIFICATE-----"

definiuj DER_cert_to_PEM_cert(der_cert_bytes):
    """Takes a certificate in binary DER format and returns the
    PEM version of it as a string."""

    f = tekst(base64.b64encode(der_cert_bytes, wrapcol=64), 'ASCII')
    zwróć f'{PEM_HEADER}\n{f}\n{PEM_FOOTER}\n'

definiuj PEM_cert_to_DER_cert(pem_cert_string):
    """Takes a certificate in ASCII PEM format and returns the
    DER-encoded version of it as a byte sequence"""

    jeśli nie pem_cert_string.startswith(PEM_HEADER):
        podnieś BłądWartości("Nieprawidłowe kodowanie PEM; musi zaczynać się od %s"
                         % PEM_HEADER)
    jeśli nie pem_cert_string.strip().endswith(PEM_FOOTER):
        podnieś BłądWartości("Nieprawidłowe kodowanie PEM; musi kończyć się na %s"
                         % PEM_FOOTER)
    d = pem_cert_string.strip()[długość(PEM_HEADER):-długość(PEM_FOOTER)]
    zwróć base64.decodebytes(d.encode('ASCII', 'strict'))

definiuj get_server_certificate(addr, ssl_version=PROTOCOL_TLS_CLIENT,
                           ca_certs=Nic, timeout=_GLOBAL_DEFAULT_TIMEOUT):
    """Retrieve the certificate from the server at the specified address,
    and return it as a PEM-encoded string.
    If 'ca_certs' is specified, validate the server cert against it.
    If 'ssl_version' is specified, use it in the connection attempt.
    If 'timeout' is specified, use it in the connection attempt.
    """

    host, port = addr
    jeśli ca_certs jest nie Nic:
        cert_reqs = CERT_REQUIRED
    inaczej:
        cert_reqs = CERT_NONE
    context = _create_stdlib_context(ssl_version,
                                     cert_reqs=cert_reqs,
                                     cafile=ca_certs)
    przy create_connection(addr, timeout=timeout) jako sock:
        przy context.wrap_socket(sock, server_hostname=host) jako sslsock:
            dercert = sslsock.getpeercert(Prawda)
    zwróć DER_cert_to_PEM_cert(dercert)

definiuj get_protocol_name(protocol_code):
    zwróć _PROTOCOL_NAMES.get(protocol_code, '<unknown>')
