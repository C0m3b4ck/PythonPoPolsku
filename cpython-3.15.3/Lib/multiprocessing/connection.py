#
# A higher level module for using sockets (or Windows named pipes)
#
# multiprocessing/connection.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = [ 'Client', 'Listener', 'Pipe', 'wait' ]

importuj errno
importuj io
importuj itertools
importuj os
importuj sys
importuj socket
importuj struct
importuj time


od . importuj util

od . importuj AuthenticationError, BufferTooShort
od .context importuj reduction
_ForkingPickler = reduction.ForkingPickler

spróbuj:
    importuj _multiprocessing
    importuj _winapi
    od _winapi importuj WAIT_OBJECT_0, WAIT_ABANDONED_0, WAIT_TIMEOUT, INFINITE
wyjąwszy BłądImportu:
    jeśli sys.platform == 'win32':
        podnieś
    _winapi = Nic

#
#
#

# 64 KiB is the default PIPE buffer size of most POSIX platforms.
BUFSIZE = 64 * 1024

# A very generous timeout when it comes to local connections...
CONNECTION_TIMEOUT = 20.

_mmap_counter = itertools.count()
_MAX_PIPE_ATTEMPTS = 100

default_family = 'AF_INET'
families = ['AF_INET']

jeśli ma_atrybut(socket, 'AF_UNIX'):
    default_family = 'AF_UNIX'
    families += ['AF_UNIX']

jeśli sys.platform == 'win32':
    default_family = 'AF_PIPE'
    families += ['AF_PIPE']


definiuj _init_timeout(timeout=CONNECTION_TIMEOUT):
    zwróć time.monotonic() + timeout

definiuj _check_timeout(t):
    zwróć time.monotonic() > t

#
#
#

definiuj arbitrary_address(family):
    '''
    Return an arbitrary free address for the given family
    '''
    jeśli family == 'AF_INET':
        zwróć ('localhost', 0)
    albo_jeśli family == 'AF_UNIX':
        # NOTE: util.get_temp_dir() is a 0o700 per-process directory.
        # A mktemp-style ToC vs ToU concern is not important as bind()
        # surfaces the extremely unlikely collision as EADDRINUSE.
        suffix = os.urandom(util._TMPSOCK_SUFFIXLEN // 2).hex()
        zwróć os.path.join(util.get_temp_dir(),
                            f"{util._TMPSOCK_PREFIX}{suffix}")
    albo_jeśli family == 'AF_PIPE':
        zwróć (r'\\.\pipe\pyc-%d-%d-%s' %
                (os.getpid(), następny(_mmap_counter), os.urandom(8).hex()))
    inaczej:
        podnieś BłądWartości('nierozpoznana rodzina')

definiuj _validate_family(family):
    '''
    Checks if the family is valid for the current environment.
    '''
    jeśli sys.platform != 'win32' oraz family == 'AF_PIPE':
        podnieś BłądWartości('Rodzina %s nie jest rozpoznana.' % family)

    jeśli sys.platform == 'win32' oraz family == 'AF_UNIX':
        # double check
        jeśli nie ma_atrybut(socket, family):
            podnieś BłądWartości('Rodzina %s nie jest rozpoznana.' % family)

definiuj address_type(address):
    '''
    Return the types of the address

    This can be 'AF_INET', 'AF_UNIX', or 'AF_PIPE'
    '''
    jeśli rodzaj(address) == krotka:
        zwróć 'AF_INET'
    albo_jeśli rodzaj(address) jest tekst oraz address.startswith('\\\\'):
        zwróć 'AF_PIPE'
    albo_jeśli rodzaj(address) jest tekst albo util.is_abstract_socket_namespace(address):
        zwróć 'AF_UNIX'
    inaczej:
        podnieś BłądWartości('nerozpoznany typ adresu %r' % address)

#
# Connection classes
#

klasa _ConnectionBase:
    _handle = Nic

    definiuj __init__(self, handle, readable=Prawda, writable=Prawda):
        handle = handle.__index__()
        jeśli handle < 0:
            podnieś BłądWartości("nieprawidłowy uchwyt")
        jeśli nie readable oraz nie writable:
            podnieś BłądWartości(
                "co najmniej jedno z `readable` i `writable` musi wynosić True")
        self._handle = handle
        self._readable = readable
        self._writable = writable

    # XXX should we use util.Finalize instead of a __del__?

    definiuj __del__(self):
        jeśli self._handle jest nie Nic:
            self._close()

    definiuj _check_closed(self):
        jeśli self._handle jest Nic:
            podnieś BłądSystemuOperacyjnego("uchwyt jest zamknięty")

    definiuj _check_readable(self):
        jeśli nie self._readable:
            podnieś BłądSystemuOperacyjnego("połączenie jest tylko do zapisu")

    definiuj _check_writable(self):
        jeśli nie self._writable:
            podnieś BłądSystemuOperacyjnego("połączenie jest tylko do odczytu")

    definiuj _bad_message_length(self):
        jeśli self._writable:
            self._readable = Fałsz
        inaczej:
            self.close()
        podnieś BłądSystemuOperacyjnego("nieprawidłowa długość wiadomości")

    @właściwość
    definiuj closed(self):
        """True if the connection is closed"""
        zwróć self._handle jest Nic

    @właściwość
    definiuj readable(self):
        """True if the connection is readable"""
        zwróć self._readable

    @właściwość
    definiuj writable(self):
        """True if the connection is writable"""
        zwróć self._writable

    definiuj fileno(self):
        """File descriptor or handle of the connection"""
        self._check_closed()
        zwróć self._handle

    definiuj close(self):
        """Close the connection"""
        jeśli self._handle jest nie Nic:
            spróbuj:
                self._close()
            w_końcu:
                self._handle = Nic

    definiuj _detach(self):
        """Stop managing the underlying file descriptor or handle."""
        self._handle = Nic

    definiuj send_bytes(self, buf, offset=0, size=Nic):
        """Send the bytes data from a bytes-like object"""
        self._check_closed()
        self._check_writable()
        m = widok_pamięci(buf)
        jeśli m.itemsize > 1:
            m = m.cast('B')
        n = m.nbytes
        jeśli offset < 0:
            podnieś BłądWartości("przesunięcie jest ujemne")
        jeśli n < offset:
            podnieś BłądWartości("długość bufora < przesunięcie")
        jeśli size jest Nic:
            size = n - offset
        albo_jeśli size < 0:
            podnieś BłądWartości("rozmiar jest ujemny")
        albo_jeśli offset + size > n:
            podnieś BłądWartości("długość bufora < przesunięcie + rozmiar")
        self._send_bytes(m[offset:offset + size])

    definiuj send(self, obj):
        """Send a (picklable) object"""
        self._check_closed()
        self._check_writable()
        self._send_bytes(_ForkingPickler.dumps(obj))

    definiuj recv_bytes(self, maxlength=Nic):
        """
        Receive bytes data as a bytes object.
        """
        self._check_closed()
        self._check_readable()
        jeśli maxlength jest nie Nic oraz maxlength < 0:
            podnieś BłądWartości("ujemny maxlength")
        buf = self._recv_bytes(maxlength)
        jeśli buf jest Nic:
            self._bad_message_length()
        zwróć buf.getvalue()

    definiuj recv_bytes_into(self, buf, offset=0):
        """
        Receive bytes data into a writeable bytes-like object.
        Return the number of bytes read.
        """
        self._check_closed()
        self._check_readable()
        przy widok_pamięci(buf) jako m:
            # Get bytesize of arbitrary buffer
            itemsize = m.itemsize
            bytesize = itemsize * długość(m)
            jeśli offset < 0:
                podnieś BłądWartości("ujemne przesunięcie")
            albo_jeśli offset > bytesize:
                podnieś BłądWartości("przesunięcie jest zbyt duże")
            result = self._recv_bytes()
            size = result.tell()
            jeśli bytesize < offset + size:
                podnieś BufferTooShort(result.getvalue())
            # Message can fit in dest
            result.seek(0)
            result.readinto(m[offset // itemsize :
                              (offset + size) // itemsize])
            zwróć size

    definiuj recv(self):
        """Receive a (picklable) object"""
        self._check_closed()
        self._check_readable()
        buf = self._recv_bytes()
        zwróć _ForkingPickler.loads(buf.getbuffer())

    definiuj poll(self, timeout=0.0):
        """Whether there is any input available to be read"""
        self._check_closed()
        self._check_readable()
        zwróć self._poll(timeout)

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_value, exc_tb):
        self.close()


jeśli _winapi:

    klasa PipeConnection(_ConnectionBase):
        """
        Connection class based on a Windows named pipe.
        Overlapped I/O is used, so the handles must have been created
        with FILE_FLAG_OVERLAPPED.
        """
        _got_empty_message = Fałsz
        _send_ov = Nic

        definiuj _close(self, _CloseHandle=_winapi.CloseHandle):
            ov = self._send_ov
            jeśli ov jest nie Nic:
                # Interrupt WaitForMultipleObjects() in _send_bytes()
                ov.cancel()
            _CloseHandle(self._handle)

        definiuj _send_bytes(self, buf):
            jeśli self._send_ov jest nie Nic:
                # A connection should only be used by a single thread
                podnieś BłądWartości("współbieżne wywołania send_bytes() nie są obsługiwane")
            ov, err = _winapi.WriteFile(self._handle, buf, overlapped=Prawda)
            self._send_ov = ov
            spróbuj:
                jeśli err == _winapi.ERROR_IO_PENDING:
                    waitres = _winapi.WaitForMultipleObjects(
                        [ov.event], Fałsz, INFINITE)
                    zapewnij waitres == WAIT_OBJECT_0
            wyjąwszy:
                ov.cancel()
                podnieś
            w_końcu:
                self._send_ov = Nic
                nwritten, err = ov.GetOverlappedResult(Prawda)
            jeśli err == _winapi.ERROR_OPERATION_ABORTED:
                # close() was called by another thread while
                # WaitForMultipleObjects() was waiting for the overlapped
                # operation.
                podnieś BłądSystemuOperacyjnego(errno.EPIPE, "uchwyt jest zamknięty")
            zapewnij err == 0
            zapewnij nwritten == długość(buf)

        definiuj _recv_bytes(self, maxsize=Nic):
            jeśli self._got_empty_message:
                self._got_empty_message = Fałsz
                zwróć io.BytesIO()
            inaczej:
                bsize = 128 jeśli maxsize jest Nic inaczej minimum(maxsize, 128)
                spróbuj:
                    ov, err = _winapi.ReadFile(self._handle, bsize,
                                                overlapped=Prawda)

                    sentinel = obiekt()
                    return_value = sentinel
                    spróbuj:
                        spróbuj:
                            jeśli err == _winapi.ERROR_IO_PENDING:
                                waitres = _winapi.WaitForMultipleObjects(
                                    [ov.event], Fałsz, INFINITE)
                                zapewnij waitres == WAIT_OBJECT_0
                        wyjąwszy:
                            ov.cancel()
                            podnieś
                        w_końcu:
                            nread, err = ov.GetOverlappedResult(Prawda)
                            jeśli err == 0:
                                f = io.BytesIO()
                                f.write(ov.getbuffer())
                                return_value = f
                            albo_jeśli err == _winapi.ERROR_MORE_DATA:
                                return_value = self._get_more_data(ov, maxsize)
                    wyjąwszy:
                        jeśli return_value jest sentinel:
                            podnieś

                    jeśli return_value jest nie sentinel:
                        zwróć return_value
                wyjąwszy BłądSystemuOperacyjnego jako e:
                    jeśli e.winerror == _winapi.ERROR_BROKEN_PIPE:
                        podnieś BłądKońcaPliku
                    inaczej:
                        podnieś
            podnieś BłądWykonania("nie powinno tu dochodzić; oczekiwano KeyboardInterrupt")

        definiuj _poll(self, timeout):
            jeśli (self._got_empty_message albo
                        _winapi.PeekNamedPipe(self._handle)[0] != 0):
                zwróć Prawda
            zwróć logiczna(wait([self], timeout))

        definiuj _get_more_data(self, ov, maxsize):
            buf = ov.getbuffer()
            f = io.BytesIO()
            f.write(buf)
            left = _winapi.PeekNamedPipe(self._handle)[1]
            zapewnij left > 0
            jeśli maxsize jest nie Nic oraz długość(buf) + left > maxsize:
                self._bad_message_length()
            ov, err = _winapi.ReadFile(self._handle, left, overlapped=Prawda)
            rbytes, err = ov.GetOverlappedResult(Prawda)
            zapewnij err == 0
            zapewnij rbytes == left
            f.write(ov.getbuffer())
            zwróć f


klasa Connection(_ConnectionBase):
    """
    Connection class based on an arbitrary file descriptor (Unix only), or
    a socket handle (Windows).
    """

    jeśli _winapi:
        definiuj _close(self, _close=_multiprocessing.closesocket):
            _close(self._handle)
        _write = _multiprocessing.send
        _read = _multiprocessing.recv
    inaczej:
        definiuj _close(self, _close=os.close):
            _close(self._handle)
        _write = os.write
        _read = os.read

    definiuj _send(self, buf, write=_write):
        remaining = długość(buf)
        dopóki Prawda:
            n = write(self._handle, buf)
            remaining -= n
            jeśli remaining == 0:
                przerwij
            buf = buf[n:]

    definiuj _recv(self, size, read=_read):
        buf = io.BytesIO()
        handle = self._handle
        remaining = size
        dopóki remaining > 0:
            to_read = minimum(BUFSIZE, remaining)
            chunk = read(handle, to_read)
            n = długość(chunk)
            jeśli n == 0:
                jeśli remaining == size:
                    podnieś BłądKońcaPliku
                inaczej:
                    podnieś BłądSystemuOperacyjnego("napotkano koniec pliku podczas wiadomości")
            buf.write(chunk)
            remaining -= n
        zwróć buf

    definiuj _send_bytes(self, buf):
        n = długość(buf)
        jeśli n > 0x7fffffff:
            pre_header = struct.pack("!i", -1)
            header = struct.pack("!Q", n)
            self._send(pre_header)
            self._send(header)
            self._send(buf)
        inaczej:
            # For wire compatibility with 3.7 and lower
            header = struct.pack("!i", n)
            jeśli n > 16384:
                # The payload is large so Nagle's algorithm won't be triggered
                # and we'd better avoid the cost of concatenation.
                self._send(header)
                self._send(buf)
            inaczej:
                # Issue #20540: concatenate before sending, to avoid delays due
                # to Nagle's algorithm on a TCP socket.
                # Also note we want to avoid sending a 0-length buffer separately,
                # to avoid "broken pipe" errors if the other end closed the pipe.
                self._send(header + buf)

    definiuj _recv_bytes(self, maxsize=Nic):
        buf = self._recv(4)
        size, = struct.unpack("!i", buf.getvalue())
        jeśli size == -1:
            buf = self._recv(8)
            size, = struct.unpack("!Q", buf.getvalue())
        jeśli maxsize jest nie Nic oraz size > maxsize:
            zwróć Nic
        zwróć self._recv(size)

    definiuj _poll(self, timeout):
        r = wait([self], timeout)
        zwróć logiczna(r)


#
# Public functions
#

klasa Listener(obiekt):
    '''
    Returns a listener object.

    This is a wrapper for a bound socket which is 'listening' for
    connections, or for a Windows named pipe.
    '''
    definiuj __init__(self, address=Nic, family=Nic, backlog=1, authkey=Nic):
        family = family albo (address oraz address_type(address)) \
                 albo default_family
        _validate_family(family)
        jeśli authkey jest nie Nic oraz nie jest_instancją(authkey, bajty):
            podnieś BłądTypu('authkey powinien być łańcuchem bajtów')

        jeśli family == 'AF_PIPE':
            jeśli address:
                self._listener = PipeListener(address, backlog)
            inaczej:
                dla attempts wewnątrz itertools.count():
                    address = arbitrary_address(family)
                    spróbuj:
                        self._listener = PipeListener(address, backlog)
                        przerwij
                    wyjąwszy BłądSystemuOperacyjnego jako e:
                        jeśli attempts >= _MAX_PIPE_ATTEMPTS:
                            podnieś
                        jeśli e.winerror nie wewnątrz (_winapi.ERROR_PIPE_BUSY,
                                              _winapi.ERROR_ACCESS_DENIED):
                            podnieś
        inaczej:
            address = address albo arbitrary_address(family)
            self._listener = SocketListener(address, family, backlog)

        self._authkey = authkey

    definiuj accept(self):
        '''
        Accept a connection on the bound socket or named pipe of `self`.

        Returns a `Connection` object.
        '''
        jeśli self._listener jest Nic:
            podnieś BłądSystemuOperacyjnego('listener jest zamknięty')

        c = self._listener.accept()
        jeśli self._authkey jest nie Nic:
            deliver_challenge(c, self._authkey)
            answer_challenge(c, self._authkey)
        zwróć c

    definiuj close(self):
        '''
        Close the bound socket or named pipe of `self`.
        '''
        listener = self._listener
        jeśli listener jest nie Nic:
            self._listener = Nic
            listener.close()

    @właściwość
    definiuj address(self):
        zwróć self._listener._address

    @właściwość
    definiuj last_accepted(self):
        zwróć self._listener._last_accepted

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_value, exc_tb):
        self.close()


definiuj Client(address, family=Nic, authkey=Nic):
    '''
    Returns a connection to the address of a `Listener`
    '''
    family = family albo address_type(address)
    _validate_family(family)
    jeśli family == 'AF_PIPE':
        c = PipeClient(address)
    inaczej:
        c = SocketClient(address)

    jeśli authkey jest nie Nic oraz nie jest_instancją(authkey, bajty):
        podnieś BłądTypu('authkey powinien być łańcuchem bajtów')

    jeśli authkey jest nie Nic:
        answer_challenge(c, authkey)
        deliver_challenge(c, authkey)

    zwróć c


jeśli sys.platform != 'win32':

    definiuj Pipe(duplex=Prawda):
        '''
        Returns pair of connection objects at either end of a pipe
        '''
        jeśli duplex:
            s1, s2 = socket.socketpair()
            s1.setblocking(Prawda)
            s2.setblocking(Prawda)
            c1 = Connection(s1.detach())
            c2 = Connection(s2.detach())
        inaczej:
            fd1, fd2 = os.pipe()
            c1 = Connection(fd1, writable=Fałsz)
            c2 = Connection(fd2, readable=Fałsz)

        zwróć c1, c2

inaczej:

    definiuj Pipe(duplex=Prawda):
        '''
        Returns pair of connection objects at either end of a pipe
        '''
        jeśli duplex:
            openmode = _winapi.PIPE_ACCESS_DUPLEX
            access = _winapi.GENERIC_READ | _winapi.GENERIC_WRITE
            obsize, ibsize = BUFSIZE, BUFSIZE
        inaczej:
            openmode = _winapi.PIPE_ACCESS_INBOUND
            access = _winapi.GENERIC_WRITE
            obsize, ibsize = 0, BUFSIZE

        dla attempts wewnątrz itertools.count():
            address = arbitrary_address('AF_PIPE')
            spróbuj:
                h1 = _winapi.CreateNamedPipe(
                    address, openmode | _winapi.FILE_FLAG_OVERLAPPED |
                    _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE,
                    _winapi.PIPE_TYPE_MESSAGE | _winapi.PIPE_READMODE_MESSAGE |
                    _winapi.PIPE_WAIT,
                    1, obsize, ibsize, _winapi.NMPWAIT_WAIT_FOREVER,
                    # default security descriptor: the handle cannot be inherited
                    _winapi.NULL
                    )
                przerwij
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli attempts >= _MAX_PIPE_ATTEMPTS:
                    podnieś
                jeśli e.winerror nie wewnątrz (_winapi.ERROR_PIPE_BUSY,
                                      _winapi.ERROR_ACCESS_DENIED):
                    podnieś
        h2 = _winapi.CreateFile(
            address, access, 0, _winapi.NULL, _winapi.OPEN_EXISTING,
            _winapi.FILE_FLAG_OVERLAPPED, _winapi.NULL
            )
        _winapi.SetNamedPipeHandleState(
            h2, _winapi.PIPE_READMODE_MESSAGE, Nic, Nic
            )

        overlapped = _winapi.ConnectNamedPipe(h1, overlapped=Prawda)
        _, err = overlapped.GetOverlappedResult(Prawda)
        zapewnij err == 0

        c1 = PipeConnection(h1, writable=duplex)
        c2 = PipeConnection(h2, readable=duplex)

        zwróć c1, c2

#
# Definitions for connections based on sockets
#

klasa SocketListener(obiekt):
    '''
    Representation of a socket which is bound to an address and listening
    '''
    definiuj __init__(self, address, family, backlog=1):
        self._socket = socket.socket(pobierz_atrybut(socket, family))
        spróbuj:
            # SO_REUSEADDR has different semantics on Windows (issue #2550).
            jeśli os.name == 'posix':
                self._socket.setsockopt(socket.SOL_SOCKET,
                                        socket.SO_REUSEADDR, 1)
            self._socket.setblocking(Prawda)
            self._socket.bind(address)
            self._socket.listen(backlog)
            self._address = self._socket.getsockname()
        wyjąwszy BłądSystemuOperacyjnego:
            self._socket.close()
            podnieś
        self._family = family
        self._last_accepted = Nic

        jeśli family == 'AF_UNIX' oraz nie util.is_abstract_socket_namespace(address):
            # Linux abstract socket namespaces do not need to be explicitly unlinked
            self._unlink = util.Finalize(
                self, os.unlink, args=(address,), exitpriority=0
                )
        inaczej:
            self._unlink = Nic

    definiuj accept(self):
        s, self._last_accepted = self._socket.accept()
        s.setblocking(Prawda)
        zwróć Connection(s.detach())

    definiuj close(self):
        spróbuj:
            self._socket.close()
        w_końcu:
            unlink = self._unlink
            jeśli unlink jest nie Nic:
                self._unlink = Nic
                unlink()


definiuj SocketClient(address):
    '''
    Return a connection object connected to the socket given by `address`
    '''
    family = address_type(address)
    przy socket.socket( pobierz_atrybut(socket, family) ) jako s:
        s.setblocking(Prawda)
        s.connect(address)
        zwróć Connection(s.detach())

#
# Definitions for connections based on named pipes
#

jeśli sys.platform == 'win32':

    klasa PipeListener(obiekt):
        '''
        Representation of a named pipe
        '''
        definiuj __init__(self, address, backlog=Nic):
            self._address = address
            self._handle_queue = [self._new_handle(first=Prawda)]

            self._last_accepted = Nic
            util.sub_debug('listener created with address=%r', self._address)
            self.close = util.Finalize(
                self, PipeListener._finalize_pipe_listener,
                args=(self._handle_queue, self._address), exitpriority=0
                )

        definiuj _new_handle(self, first=Fałsz):
            flags = _winapi.PIPE_ACCESS_DUPLEX | _winapi.FILE_FLAG_OVERLAPPED
            jeśli first:
                flags |= _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE
            zwróć _winapi.CreateNamedPipe(
                self._address, flags,
                _winapi.PIPE_TYPE_MESSAGE | _winapi.PIPE_READMODE_MESSAGE |
                _winapi.PIPE_WAIT,
                _winapi.PIPE_UNLIMITED_INSTANCES, BUFSIZE, BUFSIZE,
                _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL
                )

        definiuj accept(self):
            self._handle_queue.append(self._new_handle())
            handle = self._handle_queue.pop(0)
            spróbuj:
                ov = _winapi.ConnectNamedPipe(handle, overlapped=Prawda)
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.winerror != _winapi.ERROR_NO_DATA:
                    podnieś
                # ERROR_NO_DATA can occur if a client has already connected,
                # written data and then disconnected -- see Issue 14725.
            inaczej:
                spróbuj:
                    _winapi.WaitForMultipleObjects([ov.event], Fałsz, INFINITE)
                wyjąwszy:
                    ov.cancel()
                    _winapi.CloseHandle(handle)
                    podnieś
                w_końcu:
                    _, err = ov.GetOverlappedResult(Prawda)
                    zapewnij err == 0
            zwróć PipeConnection(handle)

        @metoda_statyczna
        definiuj _finalize_pipe_listener(queue, address):
            util.sub_debug('closing listener with address=%r', address)
            dla handle wewnątrz queue:
                _winapi.CloseHandle(handle)

    definiuj PipeClient(address):
        '''
        Return a connection object connected to the pipe given by `address`
        '''
        t = _init_timeout()
        dopóki 1:
            spróbuj:
                _winapi.WaitNamedPipe(address, 1000)
                h = _winapi.CreateFile(
                    address, _winapi.GENERIC_READ | _winapi.GENERIC_WRITE,
                    0, _winapi.NULL, _winapi.OPEN_EXISTING,
                    _winapi.FILE_FLAG_OVERLAPPED, _winapi.NULL
                    )
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli e.winerror nie wewnątrz (_winapi.ERROR_SEM_TIMEOUT,
                                      _winapi.ERROR_PIPE_BUSY) albo _check_timeout(t):
                    podnieś
            inaczej:
                przerwij
        inaczej:
            podnieś

        _winapi.SetNamedPipeHandleState(
            h, _winapi.PIPE_READMODE_MESSAGE, Nic, Nic
            )
        zwróć PipeConnection(h)

#
# Authentication stuff
#

MESSAGE_LENGTH = 40  # MUST be > 20

_CHALLENGE = b'#CHALLENGE#'
_WELCOME = b'#WELCOME#'
_FAILURE = b'#FAILURE#'

# multiprocessing.connection Authentication Handshake Protocol Description
# (as documented for reference after reading the existing code)
# =============================================================================
#
# On Windows: native pipes with "overlapped IO" are used to send the bytes,
# instead of the length prefix SIZE scheme described below. (ie: the OS deals
# with message sizes for us)
#
# Protocol error behaviors:
#
# On POSIX, any failure to receive the length prefix into SIZE, for SIZE greater
# than the requested maxsize to receive, or receiving fewer than SIZE bytes
# results in the connection being closed and auth to fail.
#
# On Windows, receiving too few bytes is never a low level _recv_bytes read
# error, receiving too many will trigger an error only if receive maxsize
# value was larger than 128 OR the if the data arrived in smaller pieces.
#
#      Serving side                           Client side
#     ------------------------------  ---------------------------------------
# 0.                                  Open a connection on the pipe.
# 1.  Accept connection.
# 2.  Random 20+ bytes -> MESSAGE
#     Modern servers always send
#     more than 20 bytes and include
#     a {digest} prefix on it with
#     their preferred HMAC digest.
#     Legacy ones send ==20 bytes.
# 3.  send 4 byte length (net order)
#     prefix followed by:
#       b'#CHALLENGE#' + MESSAGE
# 4.                                  Receive 4 bytes, parse as network byte
#                                     order integer. If it is -1, receive an
#                                     additional 8 bytes, parse that as network
#                                     byte order. The result is the length of
#                                     the data that follows -> SIZE.
# 5.                                  Receive min(SIZE, 256) bytes -> M1
# 6.                                  Assert that M1 starts with:
#                                       b'#CHALLENGE#'
# 7.                                  Strip that prefix from M1 into -> M2
# 7.1.                                Parse M2: if it is exactly 20 bytes in
#                                     length this indicates a legacy server
#                                     supporting only HMAC-MD5. Otherwise the
# 7.2.                                preferred digest is looked up from an
#                                     expected "{digest}" prefix on M2. No prefix
#                                     or unsupported digest? <- AuthenticationError
# 7.3.                                Put divined algorithm name in -> D_NAME
# 8.                                  Compute HMAC-D_NAME of AUTHKEY, M2 -> C_DIGEST
# 9.                                  Send 4 byte length prefix (net order)
#                                     followed by C_DIGEST bytes.
# 10. Receive 4 or 4+8 byte length
#     prefix (#4 dance) -> SIZE.
# 11. Receive min(SIZE, 256) -> C_D.
# 11.1. Parse C_D: legacy servers
#     accept it as is, "md5" -> D_NAME
# 11.2. modern servers check the length
#     of C_D, IF it is 16 bytes?
# 11.2.1. "md5" -> D_NAME
#         and skip to step 12.
# 11.3. longer? expect and parse a "{digest}"
#     prefix into -> D_NAME.
#     Strip the prefix and store remaining
#     bytes in -> C_D.
# 11.4. Don't like D_NAME? <- AuthenticationError
# 12. Compute HMAC-D_NAME of AUTHKEY,
#     MESSAGE into -> M_DIGEST.
# 13. Compare M_DIGEST == C_D:
# 14a: Match? Send length prefix &
#       b'#WELCOME#'
#    <- RETURN
# 14b: Mismatch? Send len prefix &
#       b'#FAILURE#'
#    <- CLOSE & AuthenticationError
# 15.                                 Receive 4 or 4+8 byte length prefix (net
#                                     order) again as in #4 into -> SIZE.
# 16.                                 Receive min(SIZE, 256) bytes -> M3.
# 17.                                 Compare M3 == b'#WELCOME#':
# 17a.                                Match? <- RETURN
# 17b.                                Mismatch? <- CLOSE & AuthenticationError
#
# If this RETURNed, the connection remains open: it has been authenticated.
#
# Length prefixes are used consistently. Even on the legacy protocol, this
# was good fortune and allowed us to evolve the protocol by using the length
# of the opening challenge or length of the returned digest as a signal as
# to which protocol the other end supports.

_ALLOWED_DIGESTS = zbiór_stały(
        {b'md5', b'sha256', b'sha384', b'sha3_256', b'sha3_384'})
_MAX_DIGEST_LEN = maksimum(długość(_) dla _ wewnątrz _ALLOWED_DIGESTS)

# Old hmac-md5 only server versions from Python <=3.11 sent a message of this
# length. It happens to not match the length of any supported digest so we can
# use a message of this length to indicate that we should work in backwards
# compatible md5-only mode without a {digest_name} prefix on our response.
_MD5ONLY_MESSAGE_LENGTH = 20
_MD5_DIGEST_LEN = 16
_LEGACY_LENGTHS = (_MD5ONLY_MESSAGE_LENGTH, _MD5_DIGEST_LEN)


definiuj _get_digest_name_and_payload(message):  # type: (bytes) -> tuple[str, bytes]
    """Returns a digest name and the payload for a response hash.

    If a legacy protocol is detected based on the message length
    or contents the digest name returned will be empty to indicate
    legacy mode where MD5 and no digest prefix should be sent.
    """
    # modern message format: b"{digest}payload" longer than 20 bytes
    # legacy message format: 16 or 20 byte b"payload"
    jeśli długość(message) wewnątrz _LEGACY_LENGTHS:
        # Either this was a legacy server challenge, or we're processing
        # a reply from a legacy client that sent an unprefixed 16-byte
        # HMAC-MD5 response. All messages using the modern protocol will
        # be longer than either of these lengths.
        zwróć '', message
    jeśli (message.startswith(b'{') oraz
        (curly := message.find(b'}', 1, _MAX_DIGEST_LEN+2)) > 0):
        digest = message[1:curly]
        jeśli digest wewnątrz _ALLOWED_DIGESTS:
            payload = message[curly+1:]
            zwróć digest.decode('ascii'), payload
    podnieś AuthenticationError(
            f'nieobsługiwana długość komunikatu, brak prefiksu digestu lub nieobsługiwany digest: {message=}')


definiuj _create_response(authkey, message):
    """Create a MAC based on authkey and message

    The MAC algorithm defaults to HMAC-MD5, unless MD5 is not available or
    the message has a '{digest_name}' prefix. For legacy HMAC-MD5, the response
    is the raw MAC, otherwise the response is prefixed with '{digest_name}',
    e.g. b'{sha256}abcdefg...'

    Note: The MAC protects the entire message including the digest_name prefix.
    """
    importuj hmac
    digest_name = _get_digest_name_and_payload(message)[0]
    # The MAC protects the entire message: digest header and payload.
    jeśli nie digest_name:
        # Legacy server without a {digest} prefix on message.
        # Generate a legacy non-prefixed HMAC-MD5 reply.
        spróbuj:
            zwróć hmac.new(authkey, message, 'md5').digest()
        wyjąwszy BłądWartości:
            # HMAC-MD5 is not available (FIPS mode?), fall back to
            # HMAC-SHA2-256 modern protocol. The legacy server probably
            # doesn't support it and will reject us anyways. :shrug:
            digest_name = 'sha256'
    # Modern protocol, indicate the digest used in the reply.
    response = hmac.new(authkey, message, digest_name).digest()
    zwróć b'{%s}%s' % (digest_name.encode('ascii'), response)


definiuj _verify_challenge(authkey, message, response):
    """Verify MAC challenge

    If our message did not include a digest_name prefix, the client is allowed
    to select a stronger digest_name from _ALLOWED_DIGESTS.

    In case our message is prefixed, a client cannot downgrade to a weaker
    algorithm, because the MAC is calculated over the entire message
    including the '{digest_name}' prefix.
    """
    importuj hmac
    response_digest, response_mac = _get_digest_name_and_payload(response)
    response_digest = response_digest albo 'md5'
    spróbuj:
        expected = hmac.new(authkey, message, response_digest).digest()
    wyjąwszy BłądWartości:
        podnieś AuthenticationError(f'{response_digest=} nieobsługiwany')
    jeśli długość(expected) != długość(response_mac):
        podnieś AuthenticationError(
                f'oczekiwano {response_digest!r} o długości {długość(expected)}, otrzymano {długość(response_mac)}')
    jeśli nie hmac.compare_digest(expected, response_mac):
        podnieś AuthenticationError('odebrany skrót był nieprawidłowy')


definiuj deliver_challenge(connection, authkey: bajty, digest_name='sha256'):
    jeśli nie jest_instancją(authkey, bajty):
        podnieś BłądWartości(
            "Authkey musi być typu bytes, a nie {0!s}".format(rodzaj(authkey)))
    zapewnij MESSAGE_LENGTH > _MD5ONLY_MESSAGE_LENGTH, "protocol constraint"
    message = os.urandom(MESSAGE_LENGTH)
    message = b'{%s}%s' % (digest_name.encode('ascii'), message)
    # Even when sending a challenge to a legacy client that does not support
    # digest prefixes, they'll take the entire thing as a challenge and
    # respond to it with a raw HMAC-MD5.
    connection.send_bytes(_CHALLENGE + message)
    response = connection.recv_bytes(256)        # reject large message
    spróbuj:
        _verify_challenge(authkey, message, response)
    wyjąwszy AuthenticationError:
        connection.send_bytes(_FAILURE)
        podnieś
    inaczej:
        connection.send_bytes(_WELCOME)


definiuj answer_challenge(connection, authkey: bajty):
    jeśli nie jest_instancją(authkey, bajty):
        podnieś BłądWartości(
            "Authkey musi być typu bytes, a nie {0!s}".format(rodzaj(authkey)))
    message = connection.recv_bytes(256)         # reject large message
    jeśli nie message.startswith(_CHALLENGE):
        podnieś AuthenticationError(
                f'Błąd protokołu, oczekiwano challenge: {message=}')
    message = message[długość(_CHALLENGE):]
    jeśli długość(message) < _MD5ONLY_MESSAGE_LENGTH:
        podnieś AuthenticationError(f'challenge za krótki: {długość(message)} bajtów')
    digest = _create_response(authkey, message)
    connection.send_bytes(digest)
    response = connection.recv_bytes(256)        # reject large message
    jeśli response != _WELCOME:
        podnieś AuthenticationError('wysłany skrót został odrzucony')

#
# Support for using xmlrpclib for serialization
#

klasa ConnectionWrapper(obiekt):
    definiuj __init__(self, conn, dumps, loads):
        self._conn = conn
        self._dumps = dumps
        self._loads = loads
        dla attr wewnątrz ('fileno', 'close', 'poll', 'recv_bytes', 'send_bytes'):
            obj = pobierz_atrybut(conn, attr)
            ustaw_atrybut(self, attr, obj)
    definiuj send(self, obj):
        s = self._dumps(obj)
        self._conn.send_bytes(s)
    definiuj recv(self):
        s = self._conn.recv_bytes()
        zwróć self._loads(s)

definiuj _xml_dumps(obj):
    zwróć xmlrpclib.dumps((obj,), Nic, Nic, Nic, 1).encode('utf-8')

definiuj _xml_loads(s):
    (obj,), method = xmlrpclib.loads(s.decode('utf-8'))
    zwróć obj

klasa XmlListener(Listener):
    definiuj accept(self):
        globalnie xmlrpclib
        importuj xmlrpc.client jako xmlrpclib
        obj = Listener.accept(self)
        zwróć ConnectionWrapper(obj, _xml_dumps, _xml_loads)

definiuj XmlClient(*args, **kwds):
    globalnie xmlrpclib
    importuj xmlrpc.client jako xmlrpclib
    zwróć ConnectionWrapper(Client(*args, **kwds), _xml_dumps, _xml_loads)

#
# Wait
#

jeśli sys.platform == 'win32':

    definiuj _exhaustive_wait(handles, timeout):
        # Return ALL handles which are currently signalled.  (Only
        # returning the first signalled might create starvation issues.)
        L = lista(handles)
        ready = []
        # Windows limits WaitForMultipleObjects at 64 handles, and we use a
        # few for synchronisation, so we switch to batched waits at 60.
        jeśli długość(L) > 60:
            spróbuj:
                res = _winapi.BatchedWaitForMultipleObjects(L, Fałsz, timeout)
            wyjąwszy PrzekroczonoCzas:
                zwróć []
            ready.extend(L[i] dla i wewnątrz res)
            jeśli res:
                L = [h dla i, h wewnątrz wylicz(L) jeśli i > res[0] & i nie wewnątrz res]
            timeout = 0
        dopóki L:
            short_L = L[:60] jeśli długość(L) > 60 inaczej L
            res = _winapi.WaitForMultipleObjects(short_L, Fałsz, timeout)
            jeśli res == WAIT_TIMEOUT:
                przerwij
            albo_jeśli WAIT_OBJECT_0 <= res < WAIT_OBJECT_0 + długość(L):
                res -= WAIT_OBJECT_0
            albo_jeśli WAIT_ABANDONED_0 <= res < WAIT_ABANDONED_0 + długość(L):
                res -= WAIT_ABANDONED_0
            inaczej:
                podnieś BłądWykonania('nie powinno tu dochodzić')
            ready.append(L[res])
            L = L[res+1:]
            timeout = 0
        zwróć ready

    _ready_errors = {_winapi.ERROR_BROKEN_PIPE, _winapi.ERROR_NETNAME_DELETED}

    definiuj wait(object_list, timeout=Nic):
        '''
        Wait till an object in object_list is ready/readable.

        Returns list of those objects in object_list which are ready/readable.
        '''
        object_list = lista(object_list)

        jeśli nie object_list:
            jeśli timeout jest Nic:
                dopóki Prawda:
                    time.sleep(1e6)
            albo_jeśli timeout > 0:
                time.sleep(timeout)
            zwróć []

        jeśli timeout jest Nic:
            timeout = INFINITE
        albo_jeśli timeout < 0:
            timeout = 0
        inaczej:
            timeout = liczba_całkowita(timeout * 1000 + 0.5)
        waithandle_to_obj = {}
        ov_list = []
        ready_objects = zbiór()
        ready_handles = zbiór()

        spróbuj:
            dla o wewnątrz object_list:
                spróbuj:
                    fileno = pobierz_atrybut(o, 'fileno')
                wyjąwszy BłądAtrybutu:
                    waithandle_to_obj[o.__index__()] = o
                inaczej:
                    # start an overlapped read of length zero
                    spróbuj:
                        ov, err = _winapi.ReadFile(fileno(), 0, Prawda)
                    wyjąwszy BłądSystemuOperacyjnego jako e:
                        ov, err = Nic, e.winerror
                        jeśli err nie wewnątrz _ready_errors:
                            podnieś
                    jeśli err == _winapi.ERROR_IO_PENDING:
                        ov_list.append(ov)
                        waithandle_to_obj[ov.event] = o
                    inaczej:
                        # If o.fileno() is an overlapped pipe handle and
                        # err == 0 then there is a zero length message
                        # in the pipe, but it HAS NOT been consumed...
                        jeśli ov oraz sys.getwindowsversion()[:2] >= (6, 2):
                            # ... except on Windows 8 and later, where
                            # the message HAS been consumed.
                            spróbuj:
                                _, err = ov.GetOverlappedResult(Fałsz)
                            wyjąwszy BłądSystemuOperacyjnego jako e:
                                err = e.winerror
                            jeśli nie err oraz ma_atrybut(o, '_got_empty_message'):
                                o._got_empty_message = Prawda
                        ready_objects.add(o)
                        timeout = 0

            ready_handles = _exhaustive_wait(waithandle_to_obj.keys(), timeout)
        w_końcu:
            # request that overlapped reads stop
            dla ov wewnątrz ov_list:
                ov.cancel()

            # wait for all overlapped reads to stop
            dla ov wewnątrz ov_list:
                spróbuj:
                    _, err = ov.GetOverlappedResult(Prawda)
                wyjąwszy BłądSystemuOperacyjnego jako e:
                    err = e.winerror
                    jeśli err nie wewnątrz _ready_errors:
                        podnieś
                jeśli err != _winapi.ERROR_OPERATION_ABORTED:
                    o = waithandle_to_obj[ov.event]
                    ready_objects.add(o)
                    jeśli err == 0:
                        # If o.fileno() is an overlapped pipe handle then
                        # a zero length message HAS been consumed.
                        jeśli ma_atrybut(o, '_got_empty_message'):
                            o._got_empty_message = Prawda

        ready_objects.update(waithandle_to_obj[h] dla h wewnątrz ready_handles)
        zwróć [o dla o wewnątrz object_list jeśli o wewnątrz ready_objects]

inaczej:

    importuj selectors

    # poll/select have the advantage of not requiring any extra file
    # descriptor, contrarily to epoll/kqueue (also, they require a single
    # syscall).
    jeśli ma_atrybut(selectors, 'PollSelector'):
        _WaitSelector = selectors.PollSelector
    inaczej:
        _WaitSelector = selectors.SelectSelector

    definiuj wait(object_list, timeout=Nic):
        '''
        Wait till an object in object_list is ready/readable.

        Returns list of those objects in object_list which are ready/readable.
        '''
        przy _WaitSelector() jako selector:
            dla obj wewnątrz object_list:
                selector.register(obj, selectors.EVENT_READ)

            jeśli timeout jest nie Nic:
                deadline = time.monotonic() + timeout

            dopóki Prawda:
                ready = selector.select(timeout)
                jeśli ready:
                    zwróć [key.fileobj dla (key, events) wewnątrz ready]
                inaczej:
                    jeśli timeout jest nie Nic:
                        timeout = deadline - time.monotonic()
                        jeśli timeout < 0:
                            zwróć ready

#
# Make connection and socket objects shareable if possible
#

jeśli sys.platform == 'win32':
    definiuj reduce_connection(conn):
        handle = conn.fileno()
        przy socket.fromfd(handle, socket.AF_INET, socket.SOCK_STREAM) jako s:
            od . importuj resource_sharer
            ds = resource_sharer.DupSocket(s)
            zwróć rebuild_connection, (ds, conn.readable, conn.writable)
    definiuj rebuild_connection(ds, readable, writable):
        sock = ds.detach()
        zwróć Connection(sock.detach(), readable, writable)
    reduction.register(Connection, reduce_connection)

    definiuj reduce_pipe_connection(conn):
        access = ((_winapi.FILE_GENERIC_READ jeśli conn.readable inaczej 0) |
                  (_winapi.FILE_GENERIC_WRITE jeśli conn.writable inaczej 0))
        dh = reduction.DupHandle(conn.fileno(), access)
        zwróć rebuild_pipe_connection, (dh, conn.readable, conn.writable)
    definiuj rebuild_pipe_connection(dh, readable, writable):
        handle = dh.detach()
        zwróć PipeConnection(handle, readable, writable)
    reduction.register(PipeConnection, reduce_pipe_connection)

inaczej:
    definiuj reduce_connection(conn):
        df = reduction.DupFd(conn.fileno())
        zwróć rebuild_connection, (df, conn.readable, conn.writable)
    definiuj rebuild_connection(df, readable, writable):
        fd = df.detach()
        zwróć Connection(fd, readable, writable)
    reduction.register(Connection, reduce_connection)
