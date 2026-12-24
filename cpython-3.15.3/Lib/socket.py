# Wrapper module for _socket, providing some additional facilities
# implemented in Python.

"""\
This module provides socket operations and some related functions.
On Unix, it supports IP (Internet Protocol) and Unix domain sockets.
On other systems, it only supports IP. Functions specific for a
socket are available as methods of the socket object.

Functions:

socket() -- create a new socket object
socketpair() -- create a pair of new socket objects [*]
fromfd() -- create a socket object from an open file descriptor [*]
send_fds() -- Send file descriptor to the socket.
recv_fds() -- Receive file descriptors from the socket.
fromshare() -- create a socket object from data received from socket.share() [*]
gethostname() -- return the current hostname
gethostbyname() -- map a hostname to its IP number
gethostbyaddr() -- map an IP number or hostname to DNS info
getservbyname() -- map a service name and a protocol name to a port number
getprotobyname() -- map a protocol name (e.g. 'tcp') to a number
ntohs(), ntohl() -- convert 16, 32 bit int from network to host byte order
htons(), htonl() -- convert 16, 32 bit int from host to network byte order
inet_aton() -- convert IP addr string (123.45.67.89) to 32-bit packed format
inet_ntoa() -- convert 32-bit packed format IP to string (123.45.67.89)
socket.getdefaulttimeout() -- get the default timeout value
socket.setdefaulttimeout() -- set the default timeout value
create_connection() -- connects to an address, with an optional timeout and
                       optional source address.
create_server() -- create a TCP socket and bind it to a specified address.

 [*] not available on all platforms!

Special objects:

SocketType -- type object for socket objects
error -- exception raised for I/O errors
has_ipv6 -- boolean value indicating if IPv6 is supported

IntEnum constants:

AF_INET, AF_UNIX -- socket domains (first argument to socket() call)
SOCK_STREAM, SOCK_DGRAM, SOCK_RAW -- socket types (second argument)

Integer constants:

Many other constants may be defined; these may be used in calls to
the setsockopt() and getsockopt() methods.
"""

importuj _socket
od _socket importuj *

importuj io
importuj os
importuj sys
od enum importuj IntEnum, IntFlag
od functools importuj partial

spróbuj:
    importuj errno
wyjąwszy BłądImportu:
    errno = Nic
EBADF = pobierz_atrybut(errno, 'EBADF', 9)
EAGAIN = pobierz_atrybut(errno, 'EAGAIN', 11)
EWOULDBLOCK = pobierz_atrybut(errno, 'EWOULDBLOCK', 11)

__all__ = ["fromfd", "getfqdn", "create_connection", "create_server",
           "has_dualstack_ipv6", "AddressFamily", "SocketKind"]
__all__.extend(os._get_exports_list(_socket))

# Set up the socket.AF_* socket.SOCK_* constants as members of IntEnums for
# nicer string representations.
# Note that _socket only knows about the integer values. The public interface
# in this module understands the enums and translates them back from integers
# where needed (e.g. .family property of a socket object).

IntEnum._convert_(
        'AddressFamily',
        __name__,
        lambda C: C.isupper() oraz C.startswith('AF_'))

IntEnum._convert_(
        'SocketKind',
        __name__,
        lambda C: C.isupper() oraz C.startswith('SOCK_'))

IntFlag._convert_(
        'MsgFlag',
        __name__,
        lambda C: C.isupper() oraz C.startswith('MSG_'))

IntFlag._convert_(
        'AddressInfo',
        __name__,
        lambda C: C.isupper() oraz C.startswith('AI_'))

_LOCALHOST    = '127.0.0.1'
_LOCALHOST_V6 = '::1'


definiuj _intenum_converter(value, enum_klass):
    """Convert a numeric family value to an IntEnum member.

    If it's not a known member, return the numeric value itself.
    """
    spróbuj:
        zwróć enum_klass(value)
    wyjąwszy BłądWartości:
        zwróć value


# WSA error codes
jeśli sys.platform.lower().startswith("win"):
    errorTab = {
        6: "Specified event object handle is invalid.",
        8: "Insufficient memory available.",
        87: "One or more parameters are invalid.",
        995: "Overlapped operation aborted.",
        996: "Overlapped I/O event object not in signaled state.",
        997: "Overlapped operation will complete later.",
        10004: "The operation was interrupted.",
        10009: "A bad file handle was passed.",
        10013: "Permission denied.",
        10014: "An invalid pointer was passed.",
        10022: "An invalid operation was attempted.",
        10024: "Too many open files.",
        10035: "The socket operation would block.",
        10036: "A blocking operation is already in progress.",
        10037: "Operation already in progress.",
        10038: "Socket operation on nonsocket.",
        10039: "Destination address required.",
        10040: "Message too long.",
        10041: "Protocol wrong type for socket.",
        10042: "Bad protocol option.",
        10043: "Protocol not supported.",
        10044: "Socket type not supported.",
        10045: "Operation not supported.",
        10046: "Protocol family not supported.",
        10047: "Address family not supported by protocol family.",
        10048: "The network address is in use.",
        10049: "Cannot assign requested address.",
        10050: "Network is down.",
        10051: "Network is unreachable.",
        10052: "Network dropped connection on reset.",
        10053: "Software caused connection abort.",
        10054: "The connection has been reset.",
        10055: "No buffer space available.",
        10056: "Socket is already connected.",
        10057: "Socket is not connected.",
        10058: "The network has been shut down.",
        10059: "Too many references.",
        10060: "The operation timed out.",
        10061: "Connection refused.",
        10062: "Cannot translate name.",
        10063: "The name is too long.",
        10064: "The host is down.",
        10065: "The host is unreachable.",
        10066: "Directory not empty.",
        10067: "Too many processes.",
        10068: "User quota exceeded.",
        10069: "Disk quota exceeded.",
        10070: "Stale file handle reference.",
        10071: "Item is remote.",
        10091: "Network subsystem is unavailable.",
        10092: "Winsock.dll version out of range.",
        10093: "Successful WSAStartup not yet performed.",
        10101: "Graceful shutdown in progress.",
        10102: "No more results from WSALookupServiceNext.",
        10103: "Call has been canceled.",
        10104: "Procedure call table is invalid.",
        10105: "Service provider is invalid.",
        10106: "Service provider failed to initialize.",
        10107: "System call failure.",
        10108: "Service not found.",
        10109: "Class type not found.",
        10110: "No more results from WSALookupServiceNext.",
        10111: "Call was canceled.",
        10112: "Database query was refused.",
        11001: "Host not found.",
        11002: "Nonauthoritative host not found.",
        11003: "This is a nonrecoverable error.",
        11004: "Valid name, no data record of requested type.",
        11005: "QoS receivers.",
        11006: "QoS senders.",
        11007: "No QoS senders.",
        11008: "QoS no receivers.",
        11009: "QoS request confirmed.",
        11010: "QoS admission error.",
        11011: "QoS policy failure.",
        11012: "QoS bad style.",
        11013: "QoS bad object.",
        11014: "QoS traffic control error.",
        11015: "QoS generic error.",
        11016: "QoS service type error.",
        11017: "QoS flowspec error.",
        11018: "Invalid QoS provider buffer.",
        11019: "Invalid QoS filter style.",
        11020: "Invalid QoS filter type.",
        11021: "Incorrect QoS filter count.",
        11022: "Invalid QoS object length.",
        11023: "Incorrect QoS flow count.",
        11024: "Unrecognized QoS object.",
        11025: "Invalid QoS policy object.",
        11026: "Invalid QoS flow descriptor.",
        11027: "Invalid QoS provider-specific flowspec.",
        11028: "Invalid QoS provider-specific filterspec.",
        11029: "Invalid QoS shape discard mode object.",
        11030: "Invalid QoS shaping rate object.",
        11031: "Reserved policy QoS element type."
    }
    __all__.append("errorTab")


klasa _GiveupOnSendfile(Wyjątek): pomiń


klasa socket(_socket.socket):

    """A subclass of _socket.socket adding the makefile() method."""

    __slots__ = ["__weakref__", "_io_refs", "_closed"]

    definiuj __init__(self, family=-1, type=-1, proto=-1, fileno=Nic):
        # For user code address family and type values are IntEnum members, but
        # for the underlying _socket.socket they're just integers. The
        # constructor of _socket.socket converts the given argument to an
        # integer automatically.
        jeśli fileno jest Nic:
            jeśli family == -1:
                family = AF_INET
            jeśli type == -1:
                type = SOCK_STREAM
            jeśli proto == -1:
                proto = 0
        _socket.socket.__init__(self, family, type, proto, fileno)
        self._io_refs = 0
        self._closed = Fałsz

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        jeśli nie self._closed:
            self.close()

    definiuj __repr__(self):
        """Wrap __repr__() to reveal the real class name and socket
        address(es).
        """
        closed = pobierz_atrybut(self, '_closed', Fałsz)
        s = "<%s.%s%s fd=%i, family=%s, type=%s, proto=%i" \
            % (self.__class__.__module__,
               self.__class__.__qualname__,
               " [closed]" jeśli closed inaczej "",
               self.fileno(),
               self.family,
               self.type,
               self.proto)
        jeśli nie closed:
            # getsockname and getpeername may not be available on WASI.
            spróbuj:
                laddr = self.getsockname()
                jeśli laddr:
                    s += ", laddr=%s" % tekst(laddr)
            wyjąwszy (error, BłądAtrybutu):
                pomiń
            spróbuj:
                raddr = self.getpeername()
                jeśli raddr:
                    s += ", raddr=%s" % tekst(raddr)
            wyjąwszy (error, BłądAtrybutu):
                pomiń
        s += '>'
        zwróć s

    definiuj __getstate__(self):
        podnieś BłądTypu(f"nie można zapiklować obiektu {self.__class__.__name__!r}")

    definiuj dup(self):
        """dup() -> socket object

        Duplicate the socket. Return a new socket object connected to the same
        system resource. The new socket is non-inheritable.
        """
        fd = dup(self.fileno())
        sock = self.__class__(self.family, self.type, self.proto, fileno=fd)
        sock.settimeout(self.gettimeout())
        zwróć sock

    definiuj accept(self):
        """accept() -> (socket object, address info)

        Wait for an incoming connection.  Return a new socket
        representing the connection, and the address of the client.
        For IP sockets, the address info is a pair (hostaddr, port).
        """
        fd, addr = self._accept()
        sock = socket(self.family, self.type, self.proto, fileno=fd)
        # Issue #7995: if no default timeout is set and the listening
        # socket had a (non-zero) timeout, force the new socket in blocking
        # mode to override platform-specific socket flags inheritance.
        jeśli getdefaulttimeout() jest Nic oraz self.gettimeout():
            sock.setblocking(Prawda)
        zwróć sock, addr

    definiuj makefile(self, mode="r", buffering=Nic, *,
                 encoding=Nic, errors=Nic, newline=Nic):
        """makefile(...) -> an I/O stream connected to the socket

        The arguments are as for io.open() after the filename, except the only
        supported mode values are 'r' (default), 'w', 'b', or a combination of
        those.
        """
        # XXX refactor to share code?
        jeśli nie zbiór(mode) <= {"r", "w", "b"}:
            podnieś BłądWartości("nieprawidłowy tryb %r (dozwolone tylko r, w, b)" % (mode,))
        writing = "w" wewnątrz mode
        reading = "r" wewnątrz mode albo nie writing
        zapewnij reading albo writing
        binary = "b" wewnątrz mode
        rawmode = ""
        jeśli reading:
            rawmode += "r"
        jeśli writing:
            rawmode += "w"
        raw = SocketIO(self, rawmode)
        self._io_refs += 1
        jeśli buffering jest Nic:
            buffering = -1
        jeśli buffering < 0:
            buffering = io.DEFAULT_BUFFER_SIZE
        jeśli buffering == 0:
            jeśli nie binary:
                podnieś BłądWartości("strumienie niebuforowane muszą być binarne")
            zwróć raw
        jeśli reading oraz writing:
            buffer = io.BufferedRWPair(raw, raw, buffering)
        albo_jeśli reading:
            buffer = io.BufferedReader(raw, buffering)
        inaczej:
            zapewnij writing
            buffer = io.BufferedWriter(raw, buffering)
        jeśli binary:
            zwróć buffer
        encoding = io.text_encoding(encoding)
        text = io.TextIOWrapper(buffer, encoding, errors, newline)
        text.mode = mode
        zwróć text

    definiuj _sendfile_zerocopy(self, zerocopy_func, giveup_exc_type, file,
                           offset=0, count=Nic):
        """
        Send a file using a zero-copy function.
        """
        importuj selectors

        self._check_sendfile_params(file, offset, count)
        sockno = self.fileno()
        spróbuj:
            fileno = file.fileno()
        wyjąwszy (BłądAtrybutu, io.UnsupportedOperation) jako err:
            podnieś giveup_exc_type(err)  # not a regular file
        spróbuj:
            fsize = os.fstat(fileno).st_size
        wyjąwszy BłądSystemuOperacyjnego jako err:
            podnieś giveup_exc_type(err)  # not a regular file
        jeśli nie fsize:
            zwróć 0  # empty file
        # Truncate to 1GiB to avoid OverflowError, see bpo-38319.
        blocksize = minimum(count albo fsize, 2 ** 30)
        timeout = self.gettimeout()
        jeśli timeout == 0:
            podnieś BłądWartości("nieobsługiwane są gniazda nieblokujące")
        # poll/select have the advantage of not requiring any
        # extra file descriptor, contrarily to epoll/kqueue
        # (also, they require a single syscall).
        jeśli ma_atrybut(selectors, 'PollSelector'):
            selector = selectors.PollSelector()
        inaczej:
            selector = selectors.SelectSelector()
        selector.register(sockno, selectors.EVENT_WRITE)

        total_sent = 0
        # localize variable access to minimize overhead
        selector_select = selector.select
        spróbuj:
            dopóki Prawda:
                jeśli timeout oraz nie selector_select(timeout):
                    podnieś PrzekroczonoCzas('upłynął czas oczekiwania')
                jeśli count:
                    blocksize = minimum(count - total_sent, blocksize)
                    jeśli blocksize <= 0:
                        przerwij
                spróbuj:
                    sent = zerocopy_func(fileno, offset, blocksize)
                wyjąwszy BłądBlokującegoWejściaWyjścia:
                    jeśli nie timeout:
                        # Block until the socket is ready to send some
                        # data; avoids hogging CPU resources.
                        selector_select()
                    kontynuuj
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    jeśli total_sent == 0:
                        # We can get here for different reasons, the main
                        # one being 'file' is not a regular mmap(2)-like
                        # file, in which case we'll fall back on using
                        # plain send().
                        podnieś giveup_exc_type(err)
                    podnieś err od Nic
                inaczej:
                    jeśli sent == 0:
                        przerwij  # EOF
                    offset += sent
                    total_sent += sent
            zwróć total_sent
        w_końcu:
            jeśli total_sent > 0 oraz ma_atrybut(file, 'seek'):
                file.seek(offset)

    jeśli ma_atrybut(os, 'sendfile'):
        definiuj _sendfile_use_sendfile(self, file, offset=0, count=Nic):
            zwróć self._sendfile_zerocopy(
                partial(os.sendfile, self.fileno()),
                _GiveupOnSendfile,
                file, offset, count,
            )
    inaczej:
        definiuj _sendfile_use_sendfile(self, file, offset=0, count=Nic):
            podnieś _GiveupOnSendfile(
                "os.sendfile() jest niedostępne na tej platformie")

    definiuj _sendfile_use_send(self, file, offset=0, count=Nic):
        self._check_sendfile_params(file, offset, count)
        jeśli self.gettimeout() == 0:
            podnieś BłądWartości("nieobsługiwane są gniazda nieblokujące")
        jeśli offset:
            file.seek(offset)
        blocksize = minimum(count, 8192) jeśli count inaczej 8192
        total_sent = 0
        # localize variable access to minimize overhead
        file_read = file.read
        sock_send = self.send
        spróbuj:
            dopóki Prawda:
                jeśli count:
                    blocksize = minimum(count - total_sent, blocksize)
                    jeśli blocksize <= 0:
                        przerwij
                data = widok_pamięci(file_read(blocksize))
                jeśli nie data:
                    przerwij  # EOF
                dopóki Prawda:
                    spróbuj:
                        sent = sock_send(data)
                    wyjąwszy BłądBlokującegoWejściaWyjścia:
                        kontynuuj
                    inaczej:
                        total_sent += sent
                        jeśli sent < długość(data):
                            data = data[sent:]
                        inaczej:
                            przerwij
            zwróć total_sent
        w_końcu:
            jeśli total_sent > 0 oraz ma_atrybut(file, 'seek'):
                file.seek(offset + total_sent)

    definiuj _check_sendfile_params(self, file, offset, count):
        jeśli 'b' nie wewnątrz pobierz_atrybut(file, 'mode', 'b'):
            podnieś BłądWartości("plik powinien być otwarty w trybie binarnym")
        jeśli nie self.type & SOCK_STREAM:
            podnieś BłądWartości("obsługiwane są tylko gniazda typu SOCK_STREAM")
        jeśli count jest nie Nic:
            jeśli nie jest_instancją(count, liczba_całkowita):
                podnieś BłądTypu(
                    "count musi być dodatnią liczbą całkowitą (otrzymano {!r})".format(count))
            jeśli count <= 0:
                podnieś BłądWartości(
                    "count musi być dodatnią liczbą całkowitą (otrzymano {!r})".format(count))

    definiuj sendfile(self, file, offset=0, count=Nic):
        """sendfile(file[, offset[, count]]) -> sent

        Send a file until EOF is reached by using high-performance
        os.sendfile() and return the total number of bytes which
        were sent.
        *file* must be a regular file object opened in binary mode.
        If os.sendfile() is not available (e.g. Windows) or file is
        not a regular file socket.send() will be used instead.
        *offset* tells from where to start reading the file.
        If specified, *count* is the total number of bytes to transmit
        as opposed to sending the file until EOF is reached.
        File position is updated on return or also in case of error in
        which case file.tell() can be used to figure out the number of
        bytes which were sent.
        The socket must be of SOCK_STREAM type.
        Non-blocking sockets are not supported.
        """
        spróbuj:
            zwróć self._sendfile_use_sendfile(file, offset, count)
        wyjąwszy _GiveupOnSendfile:
            zwróć self._sendfile_use_send(file, offset, count)

    definiuj _decref_socketios(self):
        jeśli self._io_refs > 0:
            self._io_refs -= 1
        jeśli self._closed:
            self.close()

    definiuj _real_close(self, _ss=_socket.socket):
        # This function should not reference any globals. See issue #808164.
        _ss.close(self)

    definiuj close(self):
        # This function should not reference any globals. See issue #808164.
        self._closed = Prawda
        jeśli self._io_refs <= 0:
            self._real_close()

    definiuj detach(self):
        """detach() -> file descriptor

        Close the socket object without closing the underlying file descriptor.
        The object cannot be used after this call, but the file descriptor
        can be reused for other purposes.  The file descriptor is returned.
        """
        self._closed = Prawda
        zwróć nadklasa().detach()

    @właściwość
    definiuj family(self):
        """Read-only access to the address family for this socket.
        """
        zwróć _intenum_converter(nadklasa().family, AddressFamily)

    @właściwość
    definiuj type(self):
        """Read-only access to the socket type.
        """
        zwróć _intenum_converter(nadklasa().type, SocketKind)

    jeśli os.name == 'nt':
        definiuj get_inheritable(self):
            zwróć os.get_handle_inheritable(self.fileno())
        definiuj set_inheritable(self, inheritable):
            os.set_handle_inheritable(self.fileno(), inheritable)
    inaczej:
        definiuj get_inheritable(self):
            zwróć os.get_inheritable(self.fileno())
        definiuj set_inheritable(self, inheritable):
            os.set_inheritable(self.fileno(), inheritable)
    get_inheritable.__doc__ = "Get the inheritable flag of the socket"
    set_inheritable.__doc__ = "Set the inheritable flag of the socket"

definiuj fromfd(fd, family, type, proto=0):
    """ fromfd(fd, family, type[, proto]) -> socket object

    Create a socket object from a duplicate of the given file
    descriptor.  The remaining arguments are the same as for socket().
    """
    nfd = dup(fd)
    spróbuj:
        zwróć socket(family, type, proto, nfd)
    wyjąwszy:
        close(nfd)
        podnieś

jeśli ma_atrybut(_socket.socket, "sendmsg"):
    definiuj send_fds(sock, buffers, fds, flags=0, address=Nic):
        """ send_fds(sock, buffers, fds[, flags[, address]]) -> integer

        Send the list of file descriptors fds over an AF_UNIX socket.
        """
        importuj array

        zwróć sock.sendmsg(buffers, [(_socket.SOL_SOCKET,
            _socket.SCM_RIGHTS, array.array("i", fds))])
    __all__.append("send_fds")

jeśli ma_atrybut(_socket.socket, "recvmsg"):
    definiuj recv_fds(sock, bufsize, maxfds, flags=0):
        """ recv_fds(sock, bufsize, maxfds[, flags]) -> (data, list of file
        descriptors, msg_flags, address)

        Receive up to maxfds file descriptors returning the message
        data and a list containing the descriptors.
        """
        importuj array

        # Array of ints
        fds = array.array("i")
        msg, ancdata, flags, addr = sock.recvmsg(bufsize,
            _socket.CMSG_LEN(maxfds * fds.itemsize))
        dla cmsg_level, cmsg_type, cmsg_data wewnątrz ancdata:
            jeśli (cmsg_level == _socket.SOL_SOCKET oraz cmsg_type == _socket.SCM_RIGHTS):
                fds.frombytes(cmsg_data[:
                        długość(cmsg_data) - (długość(cmsg_data) % fds.itemsize)])

        zwróć msg, lista(fds), flags, addr
    __all__.append("recv_fds")

jeśli ma_atrybut(_socket.socket, "share"):
    definiuj fromshare(info):
        """ fromshare(info) -> socket object

        Create a socket object from the bytes object returned by
        socket.share(pid).
        """
        zwróć socket(0, 0, 0, info)
    __all__.append("fromshare")

# Origin: https://gist.github.com/4325783, by Geert Jansen.  Public domain.
# This is used if _socket doesn't natively provide socketpair. It's
# always defined so that it can be patched in for testing purposes.
definiuj _fallback_socketpair(family=AF_INET, type=SOCK_STREAM, proto=0):
    jeśli family == AF_INET:
        host = _LOCALHOST
    albo_jeśli family == AF_INET6:
        host = _LOCALHOST_V6
    inaczej:
        podnieś BłądWartości("obsługiwane są tylko rodziny adresów AF_INET i AF_INET6")
    jeśli type != SOCK_STREAM:
        podnieś BłądWartości("obsługiwany jest tylko typ gniazda SOCK_STREAM")
    jeśli proto != 0:
        podnieś BłądWartości("obsługiwany jest tylko protokół zerowy")

    # We create a connected TCP socket. Note the trick with
    # setblocking(False) that prevents us from having to create a thread.
    lsock = socket(family, type, proto)
    spróbuj:
        lsock.bind((host, 0))
        lsock.listen()
        # On IPv6, ignore flow_info and scope_id
        addr, port = lsock.getsockname()[:2]
        csock = socket(family, type, proto)
        spróbuj:
            csock.setblocking(Fałsz)
            spróbuj:
                csock.connect((addr, port))
            wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
                pomiń
            csock.setblocking(Prawda)
            ssock, _ = lsock.accept()
        wyjąwszy:
            csock.close()
            podnieś
    w_końcu:
        lsock.close()

    # Authenticating avoids using a connection from something else
    # able to connect to {host}:{port} instead of us.
    # We expect only AF_INET and AF_INET6 families.
    #
    # Note that we skip this on WASI because on that platorm the client socket
    # may not have finished connecting by the time we've reached this point (gh-146139).
    jeśli sys.platform != "wasi":
        spróbuj:
            jeśli (
                    ssock.getsockname() != csock.getpeername()
                    albo csock.getsockname() != ssock.getpeername()
            ):
                podnieś BłądPołączenia("nieoczekiwane połączenie peer")
        wyjąwszy:
            # getsockname() and getpeername() can fail
            # if either socket isn't connected.
            ssock.close()
            csock.close()
            podnieś

    zwróć (ssock, csock)

jeśli ma_atrybut(_socket, "socketpair"):
    definiuj socketpair(family=Nic, type=SOCK_STREAM, proto=0):
        jeśli family jest Nic:
            spróbuj:
                family = AF_UNIX
            wyjąwszy BłądNazwy:
                family = AF_INET
        a, b = _socket.socketpair(family, type, proto)
        a = socket(family, type, proto, a.detach())
        b = socket(family, type, proto, b.detach())
        zwróć a, b

inaczej:
    socketpair = _fallback_socketpair
    __all__.append("socketpair")

socketpair.__doc__ = """socketpair([family[, type[, proto]]]) -> (socket object, socket object)
Create a pair of socket objects from the sockets returned by the platform
socketpair() function.
The arguments are the same as for socket() except the default family is AF_UNIX
if defined on the platform; otherwise, the default is AF_INET.
"""

_blocking_errnos = { EAGAIN, EWOULDBLOCK }

klasa SocketIO(io.RawIOBase):

    """Raw I/O implementation for stream sockets.

    This class supports the makefile() method on sockets.  It provides
    the raw I/O interface on top of a socket object.
    """

    # One might wonder why not let FileIO do the job instead.  There are two
    # main reasons why FileIO is not adapted:
    # - it wouldn't work under Windows (where you can't used read() and
    #   write() on a socket handle)
    # - it wouldn't work with socket timeouts (FileIO would ignore the
    #   timeout and consider the socket non-blocking)

    # XXX More docs

    definiuj __init__(self, sock, mode):
        jeśli mode nie wewnątrz ("r", "w", "rw", "rb", "wb", "rwb"):
            podnieś BłądWartości("nieprawidłowy tryb: %r" % mode)
        io.RawIOBase.__init__(self)
        self._sock = sock
        jeśli "b" nie wewnątrz mode:
            mode += "b"
        self._mode = mode
        self._reading = "r" wewnątrz mode
        self._writing = "w" wewnątrz mode
        self._timeout_occurred = Fałsz

    definiuj readinto(self, b):
        """Read up to len(b) bytes into the writable buffer *b* and return
        the number of bytes read.  If the socket is non-blocking and no bytes
        are available, None is returned.

        If *b* is non-empty, a 0 return value indicates that the connection
        was shutdown at the other end.
        """
        self._checkClosed()
        self._checkReadable()
        jeśli self._timeout_occurred:
            podnieś BłądSystemuOperacyjnego("nie można odczytać z obiektu, któremu upłynął czas")
        spróbuj:
            zwróć self._sock.recv_into(b)
        wyjąwszy timeout:
            self._timeout_occurred = Prawda
            podnieś
        wyjąwszy error jako e:
            jeśli e.errno wewnątrz _blocking_errnos:
                zwróć Nic
            podnieś

    definiuj write(self, b):
        """Write the given bytes or bytearray object *b* to the socket
        and return the number of bytes written.  This can be less than
        len(b) if not all data could be written.  If the socket is
        non-blocking and no bytes could be written None is returned.
        """
        self._checkClosed()
        self._checkWritable()
        spróbuj:
            zwróć self._sock.send(b)
        wyjąwszy error jako e:
            # XXX what about EINTR?
            jeśli e.errno wewnątrz _blocking_errnos:
                zwróć Nic
            podnieś

    definiuj readable(self):
        """True if the SocketIO is open for reading.
        """
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym gnieździe.")
        zwróć self._reading

    definiuj writable(self):
        """True if the SocketIO is open for writing.
        """
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym gnieździe.")
        zwróć self._writing

    definiuj seekable(self):
        """True if the SocketIO is open for seeking.
        """
        jeśli self.closed:
            podnieś BłądWartości("operacja we/wy na zamkniętym gnieździe.")
        zwróć nadklasa().seekable()

    definiuj fileno(self):
        """Return the file descriptor of the underlying socket.
        """
        self._checkClosed()
        zwróć self._sock.fileno()

    @właściwość
    definiuj name(self):
        jeśli nie self.closed:
            zwróć self.fileno()
        inaczej:
            zwróć -1

    @właściwość
    definiuj mode(self):
        zwróć self._mode

    definiuj close(self):
        """Close the SocketIO object.  This doesn't close the underlying
        socket, except if all references to it have disappeared.
        """
        jeśli self.closed:
            zwróć
        io.RawIOBase.close(self)
        self._sock._decref_socketios()
        self._sock = Nic


definiuj getfqdn(name=''):
    """Get fully qualified domain name from name.

    An empty argument is interpreted as meaning the local host.

    First the hostname returned by gethostbyaddr() is checked, then
    possibly existing aliases. In case no FQDN is available and `name`
    was given, it is returned unchanged. If `name` was empty, '0.0.0.0' or '::',
    hostname from gethostname() is returned.
    """
    name = name.strip()
    jeśli nie name albo name wewnątrz ('0.0.0.0', '::'):
        name = gethostname()
    spróbuj:
        hostname, aliases, ipaddrs = gethostbyaddr(name)
    wyjąwszy error:
        pomiń
    inaczej:
        aliases.insert(0, hostname)
        dla name wewnątrz aliases:
            jeśli '.' wewnątrz name:
                przerwij
        inaczej:
            name = hostname
    zwróć name


_GLOBAL_DEFAULT_TIMEOUT = obiekt()

definiuj create_connection(address, timeout=_GLOBAL_DEFAULT_TIMEOUT,
                      source_address=Nic, *, all_errors=Fałsz):
    """Connect to *address* and return the socket object.

    Convenience function.  Connect to *address* (a 2-tuple ``(host,
    port)``) and return the socket object.  Passing the optional
    *timeout* parameter will set the timeout on the socket instance
    before attempting to connect.  If no *timeout* is supplied, the
    global default timeout setting returned by :func:`getdefaulttimeout`
    is used.  If *source_address* is set it must be a tuple of (host, port)
    for the socket to bind as a source address before making the connection.
    A host of '' or port 0 tells the OS to use the default. When a connection
    cannot be created, raises the last error if *all_errors* is False,
    and an ExceptionGroup of all errors if *all_errors* is True.
    """

    host, port = address
    exceptions = []
    dla res wewnątrz getaddrinfo(host, port, 0, SOCK_STREAM):
        af, socktype, proto, canonname, sa = res
        sock = Nic
        spróbuj:
            sock = socket(af, socktype, proto)
            jeśli timeout jest nie _GLOBAL_DEFAULT_TIMEOUT:
                sock.settimeout(timeout)
            jeśli source_address:
                sock.bind(source_address)
            sock.connect(sa)
            # Break explicitly a reference cycle
            exceptions.clear()
            zwróć sock

        wyjąwszy error jako exc:
            jeśli nie all_errors:
                exceptions.clear()  # raise only the last error
            exceptions.append(exc)
            jeśli sock jest nie Nic:
                sock.close()

    jeśli długość(exceptions):
        spróbuj:
            jeśli nie all_errors:
                podnieś exceptions[0]
            podnieś GrupaWyjątków("create_connection nie powiódł się", exceptions)
        w_końcu:
            # Break explicitly a reference cycle
            exceptions.clear()
    inaczej:
        podnieś error("getaddrinfo zwróciła pustą listę")


definiuj has_dualstack_ipv6():
    """Return True if the platform supports creating a SOCK_STREAM socket
    which can handle both AF_INET and AF_INET6 (IPv4 / IPv6) connections.
    """
    jeśli nie has_ipv6 \
            albo nie ma_atrybut(_socket, 'IPPROTO_IPV6') \
            albo nie ma_atrybut(_socket, 'IPV6_V6ONLY'):
        zwróć Fałsz
    spróbuj:
        przy socket(AF_INET6, SOCK_STREAM) jako sock:
            sock.setsockopt(IPPROTO_IPV6, IPV6_V6ONLY, 0)
            # On some platforms (e.g. DragonFly BSD) setting IPV6_V6ONLY to 0
            # silently has no effect, so check that it was actually cleared.
            zwróć sock.getsockopt(IPPROTO_IPV6, IPV6_V6ONLY) == 0
    wyjąwszy error:
        zwróć Fałsz


definiuj create_server(address, *, family=AF_INET, backlog=Nic, reuse_port=Fałsz,
                  dualstack_ipv6=Fałsz):
    """Convenience function which creates a SOCK_STREAM type socket
    bound to *address* (a 2-tuple (host, port)) and return the socket
    object.

    *family* should be either AF_INET or AF_INET6.
    *backlog* is the queue size passed to socket.listen().
    *reuse_port* dictates whether to use the SO_REUSEPORT socket option.
    *dualstack_ipv6*: if true and the platform supports it, it will
    create an AF_INET6 socket able to accept both IPv4 or IPv6
    connections. When false it will explicitly disable this option on
    platforms that enable it by default (e.g. Linux).

    >>> with create_server(('', 8000)) as server:
    ...     while True:
    ...         conn, addr = server.accept()
    ...         # handle new connection
    """
    jeśli reuse_port oraz nie ma_atrybut(_socket, "SO_REUSEPORT"):
        podnieś BłądWartości("SO_REUSEPORT nie jest obsługiwane na tej platformie")
    jeśli dualstack_ipv6:
        jeśli nie has_dualstack_ipv6():
            podnieś BłądWartości("dualstack_ipv6 nie jest obsługiwane na tej platformie")
        jeśli family != AF_INET6:
            podnieś BłądWartości("dualstack_ipv6 wymaga rodziny AF_INET6")
    sock = socket(family, SOCK_STREAM)
    spróbuj:
        # Note about Windows. We don't set SO_REUSEADDR because:
        # 1) It's unnecessary: bind() will succeed even in case of a
        # previous closed socket on the same address and still in
        # TIME_WAIT state.
        # 2) If set, another socket is free to bind() on the same
        # address, effectively preventing this one from accepting
        # connections. Also, it may set the process in a state where
        # it'll no longer respond to any signals or graceful kills.
        # See: https://learn.microsoft.com/windows/win32/winsock/using-so-reuseaddr-and-so-exclusiveaddruse
        jeśli os.name nie wewnątrz ('nt', 'cygwin') oraz \
                ma_atrybut(_socket, 'SO_REUSEADDR'):
            spróbuj:
                sock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
            wyjąwszy error:
                # Fail later on bind(), for platforms which may not
                # support this option.
                pomiń
        # Since Linux 6.12.9, SO_REUSEPORT is not allowed
        # on other address families than AF_INET/AF_INET6.
        jeśli reuse_port oraz family wewnątrz (AF_INET, AF_INET6):
            sock.setsockopt(SOL_SOCKET, SO_REUSEPORT, 1)
        jeśli has_ipv6 oraz family == AF_INET6:
            jeśli dualstack_ipv6:
                sock.setsockopt(IPPROTO_IPV6, IPV6_V6ONLY, 0)
            albo_jeśli ma_atrybut(_socket, "IPV6_V6ONLY") oraz \
                    ma_atrybut(_socket, "IPPROTO_IPV6"):
                sock.setsockopt(IPPROTO_IPV6, IPV6_V6ONLY, 1)
        spróbuj:
            sock.bind(address)
        wyjąwszy error jako err:
            msg = '%s (while attempting to bind on address %r)' % \
                (err.strerror, address)
            podnieś error(err.errno, msg) od Nic
        jeśli backlog jest Nic:
            sock.listen()
        inaczej:
            sock.listen(backlog)
        zwróć sock
    wyjąwszy error:
        sock.close()
        podnieś


definiuj getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    """Resolve host and port into list of address info entries.

    Translate the host/port argument into a sequence of 5-tuples that contain
    all the necessary arguments for creating a socket connected to that service.
    host is a domain name, a string representation of an IPv4/v6 address or
    None. port is a string service name such as 'http', a numeric port number or
    None. By passing None as the value of host and port, you can pass NULL to
    the underlying C API.

    The family, type and proto arguments can be optionally specified in order to
    narrow the list of addresses returned. Passing zero as a value for each of
    these arguments selects the full range of results.
    """
    # We override this function since we want to translate the numeric family
    # and socket type values to enum constants.
    addrlist = []
    dla res wewnątrz _socket.getaddrinfo(host, port, family, type, proto, flags):
        af, socktype, proto, canonname, sa = res
        addrlist.append((_intenum_converter(af, AddressFamily),
                         _intenum_converter(socktype, SocketKind),
                         proto, canonname, sa))
    zwróć addrlist
