"""Event loop using a selector and related classes.

A selector is a "notify-when-ready" multiplexer.  For a subclass which
also includes support for signal handling, see the unix_events sub-module.
"""

__all__ = 'BaseSelectorEventLoop',

importuj collections
importuj errno
importuj functools
importuj itertools
importuj os
importuj selectors
importuj socket
importuj warnings
importuj weakref
spróbuj:
    importuj ssl
wyjąwszy BłądImportu:  # pragma: no cover
    ssl = Nic

od . importuj base_events
od . importuj constants
od . importuj events
od . importuj futures
od . importuj protocols
od . importuj sslproto
od . importuj transports
od . importuj trsock
od .log importuj logger

_HAS_SENDMSG = ma_atrybut(socket.socket, 'sendmsg')

jeśli _HAS_SENDMSG:
    spróbuj:
        SC_IOV_MAX = os.sysconf('SC_IOV_MAX')
    wyjąwszy BłądSystemuOperacyjnego:
        # Fallback to send
        _HAS_SENDMSG = Fałsz

definiuj _test_selector_event(selector, fd, event):
    # Test if the selector is monitoring 'event' events
    # for the file descriptor 'fd'.
    spróbuj:
        key = selector.get_key(fd)
    wyjąwszy BłądKlucza:
        zwróć Fałsz
    inaczej:
        zwróć logiczna(key.events & event)


klasa BaseSelectorEventLoop(base_events.BaseEventLoop):
    """Selector event loop.

    See events.EventLoop for API specification.
    """

    definiuj __init__(self, selector=Nic):
        nadklasa().__init__()

        jeśli selector jest Nic:
            selector = selectors.DefaultSelector()
        logger.debug('Using selector: %s', selector.__class__.__name__)
        self._selector = selector
        self._make_self_pipe()
        self._transports = weakref.WeakValueDictionary()

    definiuj _make_socket_transport(self, sock, protocol, waiter=Nic, *,
                               extra=Nic, server=Nic, context=Nic):
        self._ensure_fd_no_transport(sock)
        zwróć _SelectorSocketTransport(self, sock, protocol, waiter,
                                        extra, server, context=context)

    definiuj _make_ssl_transport(
            self, rawsock, protocol, sslcontext, waiter=Nic,
            *, server_side=Fałsz, server_hostname=Nic,
            extra=Nic, server=Nic,
            ssl_handshake_timeout=constants.SSL_HANDSHAKE_TIMEOUT,
            ssl_shutdown_timeout=constants.SSL_SHUTDOWN_TIMEOUT,
            context=Nic,
    ):
        self._ensure_fd_no_transport(rawsock)
        ssl_protocol = sslproto.SSLProtocol(
            self, protocol, sslcontext, waiter,
            server_side, server_hostname,
            ssl_handshake_timeout=ssl_handshake_timeout,
            ssl_shutdown_timeout=ssl_shutdown_timeout,
        )
        _SelectorSocketTransport(self, rawsock, ssl_protocol,
                                 extra=extra, server=server, context=context)
        zwróć ssl_protocol._app_transport

    definiuj _make_datagram_transport(self, sock, protocol,
                                 address=Nic, waiter=Nic, extra=Nic):
        self._ensure_fd_no_transport(sock)
        zwróć _SelectorDatagramTransport(self, sock, protocol,
                                          address, waiter, extra)

    definiuj close(self):
        jeśli self.is_running():
            podnieś BłądWykonania("nie można zamknąć działającej pętli zdarzeń")
        jeśli self.is_closed():
            zwróć
        self._close_self_pipe()
        nadklasa().close()
        jeśli self._selector jest nie Nic:
            self._selector.close()
            self._selector = Nic

    definiuj _close_self_pipe(self):
        self._remove_reader(self._ssock.fileno())
        self._ssock.close()
        self._ssock = Nic
        self._csock.close()
        self._csock = Nic
        self._internal_fds -= 1

    definiuj _make_self_pipe(self):
        # A self-socket, really. :-)
        self._ssock, self._csock = socket.socketpair()
        self._ssock.setblocking(Fałsz)
        self._csock.setblocking(Fałsz)
        self._internal_fds += 1
        self._add_reader(self._ssock.fileno(), self._read_from_self)

    definiuj _process_self_data(self, data):
        pomiń

    definiuj _read_from_self(self):
        dopóki Prawda:
            spróbuj:
                data = self._ssock.recv(4096)
                jeśli nie data:
                    przerwij
                self._process_self_data(data)
            wyjąwszy BłądPrzerwania:
                kontynuuj
            wyjąwszy BłądBlokującegoWejściaWyjścia:
                przerwij

    definiuj _write_to_self(self):
        # This may be called from a different thread, possibly after
        # _close_self_pipe() has been called or even while it is
        # running.  Guard for self._csock being None or closed.  When
        # a socket is closed, send() raises OSError (with errno set to
        # EBADF, but let's not rely on the exact error code).
        csock = self._csock
        jeśli csock jest Nic:
            zwróć

        spróbuj:
            csock.send(b'\0')
        wyjąwszy BłądSystemuOperacyjnego:
            jeśli self._debug:
                logger.debug("Fail to write a null byte into the "
                             "self-pipe socket",
                             exc_info=Prawda)

    definiuj _start_serving(self, protocol_factory, sock,
                       sslcontext=Nic, server=Nic, backlog=100,
                       ssl_handshake_timeout=constants.SSL_HANDSHAKE_TIMEOUT,
                       ssl_shutdown_timeout=constants.SSL_SHUTDOWN_TIMEOUT, context=Nic):
        self._add_reader(sock.fileno(), self._accept_connection,
                         protocol_factory, sock, sslcontext, server, backlog,
                         ssl_handshake_timeout, ssl_shutdown_timeout, context)

    definiuj _accept_connection(
            self, protocol_factory, sock,
            sslcontext=Nic, server=Nic, backlog=100,
            ssl_handshake_timeout=constants.SSL_HANDSHAKE_TIMEOUT,
            ssl_shutdown_timeout=constants.SSL_SHUTDOWN_TIMEOUT, context=Nic):
        # This method is only called once for each event loop tick where the
        # listening socket has triggered an EVENT_READ. There may be multiple
        # connections waiting for an .accept() so it is called in a loop.
        # See https://bugs.python.org/issue27906 for more details.
        dla _ wewnątrz zakres(backlog + 1):
            spróbuj:
                conn, addr = sock.accept()
                jeśli self._debug:
                    logger.debug("%r got a new connection from %r: %r",
                                 server, addr, conn)
                conn.setblocking(Fałsz)
            wyjąwszy BłądPrzerwanegoPołączenia:
                # Discard connections that were aborted before accept().
                kontynuuj
            wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
                # Early exit because of a signal or
                # the socket accept buffer is empty.
                zwróć
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                # There's nowhere to send the error, so just log it.
                jeśli exc.errno wewnątrz (errno.EMFILE, errno.ENFILE,
                                 errno.ENOBUFS, errno.ENOMEM):
                    # Some platforms (e.g. Linux keep reporting the FD as
                    # ready, so we remove the read handler temporarily.
                    # We'll try again in a while.
                    self.call_exception_handler({
                        'message': 'socket.accept() out of system resource',
                        'exception': exc,
                        'socket': trsock.TransportSocket(sock),
                    })
                    self._remove_reader(sock.fileno())
                    self.call_later(constants.ACCEPT_RETRY_DELAY,
                                    self._start_serving,
                                    protocol_factory, sock, sslcontext, server,
                                    backlog, ssl_handshake_timeout,
                                    ssl_shutdown_timeout, context)
                inaczej:
                    podnieś  # The event loop will catch, log and ignore it.
            inaczej:
                extra = {'peername': addr}
                conn_context = context.copy() jeśli context jest nie Nic inaczej Nic
                accept = self._accept_connection2(
                    protocol_factory, conn, extra, sslcontext, server,
                    ssl_handshake_timeout, ssl_shutdown_timeout, context=conn_context)
                self.create_task(accept, context=conn_context)

    asynchronicznie definiuj _accept_connection2(
            self, protocol_factory, conn, extra,
            sslcontext=Nic, server=Nic,
            ssl_handshake_timeout=constants.SSL_HANDSHAKE_TIMEOUT,
            ssl_shutdown_timeout=constants.SSL_SHUTDOWN_TIMEOUT, context=Nic):
        protocol = Nic
        transport = Nic
        spróbuj:
            protocol = protocol_factory()
            jeśli server jest nie Nic oraz nie server.is_serving():
                # The server was closed after the connection was accepted.
                conn.close()
                zwróć
            waiter = self.create_future()
            jeśli sslcontext:
                transport = self._make_ssl_transport(
                    conn, protocol, sslcontext, waiter=waiter,
                    server_side=Prawda, extra=extra, server=server,
                    ssl_handshake_timeout=ssl_handshake_timeout,
                    ssl_shutdown_timeout=ssl_shutdown_timeout,
                    context=context)
            inaczej:
                transport = self._make_socket_transport(
                    conn, protocol, waiter=waiter, extra=extra,
                    server=server, context=context)

            spróbuj:
                czekaj waiter
            wyjąwszy BłądPodstawowy:
                transport.close()
                # gh-109534: When an exception is raised by the SSLProtocol object the
                # exception set in this future can keep the protocol object alive and
                # cause a reference cycle.
                waiter = Nic
                podnieś
                # It's now up to the protocol to handle the connection.

        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            jeśli self._debug:
                context = {
                    'message':
                        'Error on transport creation for incoming connection',
                    'exception': exc,
                }
                jeśli protocol jest nie Nic:
                    context['protocol'] = protocol
                jeśli transport jest nie Nic:
                    context['transport'] = transport
                self.call_exception_handler(context)

    definiuj _ensure_fd_no_transport(self, fd):
        fileno = fd
        jeśli nie jest_instancją(fileno, liczba_całkowita):
            spróbuj:
                fileno = liczba_całkowita(fileno.fileno())
            wyjąwszy (BłądAtrybutu, BłądTypu, BłądWartości):
                # This code matches selectors._fileobj_to_fd function.
                podnieś BłądWartości(f"Nieprawidłowy obiekt pliku: {fd!r}") od Nic
        transport = self._transports.get(fileno)
        jeśli transport oraz nie transport.is_closing():
            podnieś BłądWykonania(
                f'Deskryptor pliku {fd!r} jest używany przez transport {transport!r}')

    definiuj _add_reader(self, fd, callback, *args, context=Nic):
        self._check_closed()
        handle = events.Handle(callback, args, self, context=context)
        key = self._selector.get_map().get(fd)
        jeśli key jest Nic:
            self._selector.register(fd, selectors.EVENT_READ,
                                    (handle, Nic))
        inaczej:
            mask, (reader, writer) = key.events, key.data
            self._selector.modify(fd, mask | selectors.EVENT_READ,
                                  (handle, writer))
            jeśli reader jest nie Nic:
                reader.cancel()
        zwróć handle

    definiuj _remove_reader(self, fd):
        jeśli self.is_closed():
            zwróć Fałsz
        key = self._selector.get_map().get(fd)
        jeśli key jest Nic:
            zwróć Fałsz
        mask, (reader, writer) = key.events, key.data
        mask &= ~selectors.EVENT_READ
        jeśli nie mask:
            self._selector.unregister(fd)
        inaczej:
            self._selector.modify(fd, mask, (Nic, writer))

        jeśli reader jest nie Nic:
            reader.cancel()
            zwróć Prawda
        inaczej:
            zwróć Fałsz

    definiuj _add_writer(self, fd, callback, *args, context=Nic):
        self._check_closed()
        handle = events.Handle(callback, args, self, context=context)
        key = self._selector.get_map().get(fd)
        jeśli key jest Nic:
            self._selector.register(fd, selectors.EVENT_WRITE,
                                    (Nic, handle))
        inaczej:
            mask, (reader, writer) = key.events, key.data
            self._selector.modify(fd, mask | selectors.EVENT_WRITE,
                                  (reader, handle))
            jeśli writer jest nie Nic:
                writer.cancel()
        zwróć handle

    definiuj _remove_writer(self, fd):
        """Remove a writer callback."""
        jeśli self.is_closed():
            zwróć Fałsz
        key = self._selector.get_map().get(fd)
        jeśli key jest Nic:
            zwróć Fałsz
        mask, (reader, writer) = key.events, key.data
        # Remove both writer and connector.
        mask &= ~selectors.EVENT_WRITE
        jeśli nie mask:
            self._selector.unregister(fd)
        inaczej:
            self._selector.modify(fd, mask, (reader, Nic))

        jeśli writer jest nie Nic:
            writer.cancel()
            zwróć Prawda
        inaczej:
            zwróć Fałsz

    definiuj add_reader(self, fd, callback, *args):
        """Add a reader callback."""
        self._ensure_fd_no_transport(fd)
        self._add_reader(fd, callback, *args)

    definiuj remove_reader(self, fd):
        """Remove a reader callback."""
        self._ensure_fd_no_transport(fd)
        zwróć self._remove_reader(fd)

    definiuj add_writer(self, fd, callback, *args):
        """Add a writer callback.."""
        self._ensure_fd_no_transport(fd)
        self._add_writer(fd, callback, *args)

    definiuj remove_writer(self, fd):
        """Remove a writer callback."""
        self._ensure_fd_no_transport(fd)
        zwróć self._remove_writer(fd)

    asynchronicznie definiuj sock_recv(self, sock, n):
        """Receive data from the socket.

        The return value is a bytes object representing the data received.
        The maximum amount of data to be received at once is specified by
        nbytes.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        spróbuj:
            zwróć sock.recv(n)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        fut = self.create_future()
        fd = sock.fileno()
        self._ensure_fd_no_transport(fd)
        handle = self._add_reader(fd, self._sock_recv, fut, sock, n)
        fut.add_done_callback(
            functools.partial(self._sock_read_done, fd, handle=handle))
        zwróć czekaj fut

    definiuj _sock_read_done(self, fd, fut, handle=Nic):
        jeśli handle jest Nic albo nie handle.cancelled():
            self.remove_reader(fd)

    definiuj _sock_recv(self, fut, sock, n):
        # _sock_recv() can add itself as an I/O callback if the operation can't
        # be done immediately. Don't use it directly, call sock_recv().
        jeśli fut.done():
            zwróć
        spróbuj:
            data = sock.recv(n)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć  # try again next time
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(data)

    asynchronicznie definiuj sock_recv_into(self, sock, buf):
        """Receive data from the socket.

        The received data is written into *buf* (a writable buffer).
        The return value is the number of bytes written.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        spróbuj:
            zwróć sock.recv_into(buf)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        fut = self.create_future()
        fd = sock.fileno()
        self._ensure_fd_no_transport(fd)
        handle = self._add_reader(fd, self._sock_recv_into, fut, sock, buf)
        fut.add_done_callback(
            functools.partial(self._sock_read_done, fd, handle=handle))
        zwróć czekaj fut

    definiuj _sock_recv_into(self, fut, sock, buf):
        # _sock_recv_into() can add itself as an I/O callback if the operation
        # can't be done immediately. Don't use it directly, call
        # sock_recv_into().
        jeśli fut.done():
            zwróć
        spróbuj:
            nbytes = sock.recv_into(buf)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć  # try again next time
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(nbytes)

    asynchronicznie definiuj sock_recvfrom(self, sock, bufsize):
        """Receive a datagram from a datagram socket.

        The return value is a tuple of (bytes, address) representing the
        datagram received and the address it came from.
        The maximum amount of data to be received at once is specified by
        nbytes.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        spróbuj:
            zwróć sock.recvfrom(bufsize)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        fut = self.create_future()
        fd = sock.fileno()
        self._ensure_fd_no_transport(fd)
        handle = self._add_reader(fd, self._sock_recvfrom, fut, sock, bufsize)
        fut.add_done_callback(
            functools.partial(self._sock_read_done, fd, handle=handle))
        zwróć czekaj fut

    definiuj _sock_recvfrom(self, fut, sock, bufsize):
        # _sock_recvfrom() can add itself as an I/O callback if the operation
        # can't be done immediately. Don't use it directly, call
        # sock_recvfrom().
        jeśli fut.done():
            zwróć
        spróbuj:
            result = sock.recvfrom(bufsize)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć  # try again next time
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(result)

    asynchronicznie definiuj sock_recvfrom_into(self, sock, buf, nbytes=0):
        """Receive data from the socket.

        The received data is written into *buf* (a writable buffer).
        The return value is a tuple of (number of bytes written, address).
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        jeśli nie nbytes:
            nbytes = długość(buf)

        spróbuj:
            zwróć sock.recvfrom_into(buf, nbytes)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        fut = self.create_future()
        fd = sock.fileno()
        self._ensure_fd_no_transport(fd)
        handle = self._add_reader(fd, self._sock_recvfrom_into, fut, sock, buf,
                                  nbytes)
        fut.add_done_callback(
            functools.partial(self._sock_read_done, fd, handle=handle))
        zwróć czekaj fut

    definiuj _sock_recvfrom_into(self, fut, sock, buf, bufsize):
        # _sock_recv_into() can add itself as an I/O callback if the operation
        # can't be done immediately. Don't use it directly, call
        # sock_recv_into().
        jeśli fut.done():
            zwróć
        spróbuj:
            result = sock.recvfrom_into(buf, bufsize)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć  # try again next time
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(result)

    asynchronicznie definiuj sock_sendall(self, sock, data):
        """Send data to the socket.

        The socket must be connected to a remote socket.  This method
        continues to send data from data until either all data has been
        sent or an error occurs.  None is returned on success.  On error,
        an exception is raised, and there is no way to determine how much
        data, if any, was successfully processed by the receiving end of
        the connection.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        spróbuj:
            n = sock.send(data)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            n = 0

        jeśli n == długość(data):
            # all data sent
            zwróć

        fut = self.create_future()
        fd = sock.fileno()
        self._ensure_fd_no_transport(fd)
        # use a trick with a list in closure to store a mutable state
        handle = self._add_writer(fd, self._sock_sendall, fut, sock,
                                  widok_pamięci(data), [n])
        fut.add_done_callback(
            functools.partial(self._sock_write_done, fd, handle=handle))
        zwróć czekaj fut

    definiuj _sock_sendall(self, fut, sock, view, pos):
        jeśli fut.done():
            # Future cancellation can be scheduled on previous loop iteration
            zwróć
        start = pos[0]
        spróbuj:
            n = sock.send(view[start:])
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
            zwróć

        start += n

        jeśli start == długość(view):
            fut.set_result(Nic)
        inaczej:
            pos[0] = start

    asynchronicznie definiuj sock_sendto(self, sock, data, address):
        """Send a datagram from sock to address.

        The socket does not have to be connected. This method sends the
        whole datagram in a single call. Return the number of bytes sent.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        spróbuj:
            zwróć sock.sendto(data, address)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń

        fut = self.create_future()
        fd = sock.fileno()
        self._ensure_fd_no_transport(fd)
        # use a trick with a list in closure to store a mutable state
        handle = self._add_writer(fd, self._sock_sendto, fut, sock, data,
                                  address)
        fut.add_done_callback(
            functools.partial(self._sock_write_done, fd, handle=handle))
        zwróć czekaj fut

    definiuj _sock_sendto(self, fut, sock, data, address):
        jeśli fut.done():
            # Future cancellation can be scheduled on previous loop iteration
            zwróć
        spróbuj:
            n = sock.sendto(data, 0, address)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(n)

    asynchronicznie definiuj sock_connect(self, sock, address):
        """Connect to a remote socket at address.

        This method is a coroutine.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")

        jeśli sock.family == socket.AF_INET albo (
                base_events._HAS_IPv6 oraz sock.family == socket.AF_INET6):
            resolved = czekaj self._ensure_resolved(
                address, family=sock.family, type=sock.type, proto=sock.proto,
                loop=self,
            )
            _, _, _, _, address = resolved[0]

        fut = self.create_future()
        self._sock_connect(fut, sock, address)
        spróbuj:
            zwróć czekaj fut
        w_końcu:
            # Needed to break cycles when an exception occurs.
            fut = Nic

    definiuj _sock_connect(self, fut, sock, address):
        fd = sock.fileno()
        spróbuj:
            sock.connect(address)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            # Issue #23618: When the C function connect() fails with EINTR, the
            # connection runs in background. We have to wait until the socket
            # becomes writable to be notified when the connection succeed or
            # fails.
            self._ensure_fd_no_transport(fd)
            handle = self._add_writer(
                fd, self._sock_connect_cb, fut, sock, address)
            fut.add_done_callback(
                functools.partial(self._sock_write_done, fd, handle=handle))
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(Nic)
        w_końcu:
            fut = Nic

    definiuj _sock_write_done(self, fd, fut, handle=Nic):
        jeśli handle jest Nic albo nie handle.cancelled():
            self.remove_writer(fd)

    definiuj _sock_connect_cb(self, fut, sock, address):
        jeśli fut.done():
            zwróć

        spróbuj:
            err = sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
            jeśli err != 0:
                # Jump to any except clause below.
                podnieś BłądSystemuOperacyjnego(err, f'Wywołanie Connect nie powiodło się {address}')
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            # socket is still registered, the callback will be retried later
            pomiń
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result(Nic)
        w_końcu:
            fut = Nic

    asynchronicznie definiuj sock_accept(self, sock):
        """Accept a connection.

        The socket must be bound to an address and listening for
        connections.  The return value is a pair (conn, address) where
        conn is a new socket object usable to send and receive data on the
        connection, and address is the address bound to the socket on the
        other end of the connection.
        """
        base_events._check_ssl_socket(sock)
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        fut = self.create_future()
        self._sock_accept(fut, sock)
        zwróć czekaj fut

    definiuj _sock_accept(self, fut, sock):
        # gh-153761: _sock_accept must not scheduled with already cancelled future
        jeśli fut.done():
            zwróć
        fd = sock.fileno()
        spróbuj:
            conn, address = sock.accept()
            conn.setblocking(Fałsz)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            self._ensure_fd_no_transport(fd)
            handle = self._add_reader(fd, self._sock_accept, fut, sock)
            fut.add_done_callback(
                functools.partial(self._sock_read_done, fd, handle=handle))
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            fut.set_exception(exc)
        inaczej:
            fut.set_result((conn, address))

    asynchronicznie definiuj _sendfile_native(self, transp, file, offset, count):
        usuń self._transports[transp._sock_fd]
        resume_reading = transp.is_reading()
        transp.pause_reading()
        czekaj transp._make_empty_waiter()
        spróbuj:
            zwróć czekaj self.sock_sendfile(transp._sock, file, offset, count,
                                            fallback=Fałsz)
        w_końcu:
            transp._reset_empty_waiter()
            jeśli resume_reading:
                transp.resume_reading()
            self._transports[transp._sock_fd] = transp

    definiuj _process_events(self, event_list):
        dla key, mask wewnątrz event_list:
            fileobj, (reader, writer) = key.fileobj, key.data
            jeśli mask & selectors.EVENT_READ oraz reader jest nie Nic:
                jeśli reader._cancelled:
                    self._remove_reader(fileobj)
                inaczej:
                    self._add_callback(reader)
            jeśli mask & selectors.EVENT_WRITE oraz writer jest nie Nic:
                jeśli writer._cancelled:
                    self._remove_writer(fileobj)
                inaczej:
                    self._add_callback(writer)

    definiuj _stop_serving(self, sock):
        self._remove_reader(sock.fileno())
        sock.close()


klasa _SelectorTransport(transports._FlowControlMixin,
                         transports.Transport):

    max_size = 256 * 1024  # Buffer size passed to recv().

    # Attribute used in the destructor: it must be set even if the constructor
    # is not called (see _SelectorSslTransport which may start by raising an
    # exception)
    _sock = Nic

    definiuj __init__(self, loop, sock, protocol, extra=Nic, server=Nic, context=Nic):
        nadklasa().__init__(extra, loop)
        self._extra['socket'] = trsock.TransportSocket(sock)
        spróbuj:
            self._extra['sockname'] = sock.getsockname()
        wyjąwszy BłądSystemuOperacyjnego:
            self._extra['sockname'] = Nic
        jeśli 'peername' nie wewnątrz self._extra:
            spróbuj:
                self._extra['peername'] = sock.getpeername()
            wyjąwszy socket.error:
                self._extra['peername'] = Nic
        self._sock = sock
        self._sock_fd = sock.fileno()
        self._context = context
        self._protocol_connected = Fałsz
        self.set_protocol(protocol)

        self._server = server
        self._buffer = collections.deque()
        self._buffer_size = 0
        self._conn_lost = 0  # Set when call to connection_lost scheduled.
        self._closing = Fałsz  # Set when close() called.
        self._paused = Fałsz  # Set when pause_reading() called

        jeśli self._server jest nie Nic:
            self._server._attach(self)
        loop._transports[self._sock_fd] = self

    definiuj __repr__(self):
        info = [self.__class__.__name__]
        jeśli self._sock jest Nic:
            info.append('closed')
        albo_jeśli self._closing:
            info.append('closing')
        info.append(f'fd={self._sock_fd}')
        # test if the transport was closed
        jeśli self._loop jest nie Nic oraz nie self._loop.is_closed():
            polling = _test_selector_event(self._loop._selector,
                                           self._sock_fd, selectors.EVENT_READ)
            jeśli polling:
                info.append('read=polling')
            inaczej:
                info.append('read=idle')

            polling = _test_selector_event(self._loop._selector,
                                           self._sock_fd,
                                           selectors.EVENT_WRITE)
            jeśli polling:
                state = 'polling'
            inaczej:
                state = 'idle'

            bufsize = self.get_write_buffer_size()
            info.append(f'write=<{state}, bufsize={bufsize}>')
        zwróć '<{}>'.format(' '.join(info))

    definiuj abort(self):
        self._force_close(Nic)

    definiuj set_protocol(self, protocol):
        self._protocol = protocol
        self._protocol_connected = Prawda

    definiuj get_protocol(self):
        zwróć self._protocol

    definiuj is_closing(self):
        zwróć self._closing

    definiuj is_reading(self):
        zwróć nie self.is_closing() oraz nie self._paused

    definiuj pause_reading(self):
        jeśli nie self.is_reading():
            zwróć
        self._paused = Prawda
        self._loop._remove_reader(self._sock_fd)
        jeśli self._loop.get_debug():
            logger.debug("%r pauses reading", self)

    definiuj resume_reading(self):
        jeśli self._closing albo nie self._paused:
            zwróć
        self._paused = Fałsz
        self._add_reader(self._sock_fd, self._read_ready)
        jeśli self._loop.get_debug():
            logger.debug("%r resumes reading", self)

    definiuj close(self):
        jeśli self._closing:
            zwróć
        self._closing = Prawda
        self._loop._remove_reader(self._sock_fd)
        jeśli nie self._buffer:
            self._conn_lost += 1
            self._loop._remove_writer(self._sock_fd)
            self._call_soon(self._call_connection_lost, Nic)

    definiuj __del__(self, _warn=warnings.warn):
        jeśli self._sock jest nie Nic:
            _warn(f"unclosed transport {self!r}", OstrzeżenieZasobów, source=self)
            self._sock.close()
            jeśli self._server jest nie Nic:
                self._server._detach(self)

    definiuj _fatal_error(self, exc, message='Fatal error on transport'):
        # Should be called from exception handler only.
        jeśli jest_instancją(exc, BłądSystemuOperacyjnego):
            jeśli self._loop.get_debug():
                logger.debug("%r: %s", self, message, exc_info=Prawda)
        inaczej:
            self._loop.call_exception_handler({
                'message': message,
                'exception': exc,
                'transport': self,
                'protocol': self._protocol,
            })
        self._force_close(exc)

    definiuj _force_close(self, exc):
        jeśli self._conn_lost:
            zwróć
        jeśli self._buffer:
            self._buffer.clear()
            self._buffer_size = 0
            self._loop._remove_writer(self._sock_fd)
        jeśli nie self._closing:
            self._closing = Prawda
            self._loop._remove_reader(self._sock_fd)
        self._conn_lost += 1
        self._call_soon(self._call_connection_lost, exc)

    definiuj _call_connection_lost(self, exc):
        spróbuj:
            jeśli self._protocol_connected:
                self._protocol.connection_lost(exc)
        w_końcu:
            self._sock.close()
            self._sock = Nic
            self._protocol = Nic
            self._loop = Nic
            server = self._server
            jeśli server jest nie Nic:
                server._detach(self)
                self._server = Nic

    definiuj get_write_buffer_size(self):
        zwróć self._buffer_size

    definiuj _add_reader(self, fd, callback, *args):
        jeśli nie self.is_reading():
            zwróć
        self._loop._add_reader(fd, callback, *args, context=self._context)

    definiuj _add_writer(self, fd, callback, *args):
        self._loop._add_writer(fd, callback, *args, context=self._context)

    definiuj _call_soon(self, callback, *args):
        self._loop.call_soon(callback, *args, context=self._context)

klasa _SelectorSocketTransport(_SelectorTransport):

    _start_tls_compatible = Prawda
    _sendfile_compatible = constants._SendfileMode.TRY_NATIVE

    definiuj __init__(self, loop, sock, protocol, waiter=Nic,
                 extra=Nic, server=Nic, context=Nic):
        self._read_ready_cb = Nic
        nadklasa().__init__(loop, sock, protocol, extra, server, context)
        self._eof = Fałsz
        self._empty_waiter = Nic
        jeśli _HAS_SENDMSG:
            self._write_ready = self._write_sendmsg
        inaczej:
            self._write_ready = self._write_send
        # Disable the Nagle algorithm -- small writes will be
        # sent without waiting for the TCP ACK.  This generally
        # decreases the latency (in some cases significantly.)
        base_events._set_nodelay(self._sock)

        self._call_soon(self._protocol.connection_made, self)
        # only start reading when connection_made() has been called
        self._call_soon(self._add_reader, self._sock_fd, self._read_ready)
        jeśli waiter jest nie Nic:
            # only wake up the waiter when connection_made() has been called
            self._call_soon(futures._set_result_unless_cancelled, waiter, Nic)

    definiuj set_protocol(self, protocol):
        jeśli jest_instancją(protocol, protocols.BufferedProtocol):
            self._read_ready_cb = self._read_ready__get_buffer
        inaczej:
            self._read_ready_cb = self._read_ready__data_received

        nadklasa().set_protocol(protocol)

    definiuj _read_ready(self):
        self._read_ready_cb()

    definiuj _read_ready__get_buffer(self):
        jeśli self._conn_lost:
            zwróć

        spróbuj:
            buf = self._protocol.get_buffer(-1)
            jeśli nie długość(buf):
                podnieś BłądWykonania('get_buffer() zwrócił pusty bufor')
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(
                exc, 'Fatal error: protocol.get_buffer() call failed.')
            zwróć

        spróbuj:
            nbytes = self._sock.recv_into(buf)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(exc, 'Fatal read error on socket transport')
            zwróć

        jeśli nie nbytes:
            self._read_ready__on_eof()
            zwróć

        spróbuj:
            self._protocol.buffer_updated(nbytes)
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(
                exc, 'Fatal error: protocol.buffer_updated() call failed.')

    definiuj _read_ready__data_received(self):
        jeśli self._conn_lost:
            zwróć
        spróbuj:
            data = self._sock.recv(self.max_size)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            zwróć
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(exc, 'Fatal read error on socket transport')
            zwróć

        jeśli nie data:
            self._read_ready__on_eof()
            zwróć

        spróbuj:
            self._protocol.data_received(data)
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(
                exc, 'Fatal error: protocol.data_received() call failed.')

    definiuj _read_ready__on_eof(self):
        jeśli self._loop.get_debug():
            logger.debug("%r received EOF", self)

        spróbuj:
            keep_open = self._protocol.eof_received()
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(
                exc, 'Fatal error: protocol.eof_received() call failed.')
            zwróć

        jeśli keep_open:
            # We're keeping the connection open so the
            # protocol can write more, but we still can't
            # receive more, so remove the reader callback.
            self._loop._remove_reader(self._sock_fd)
        inaczej:
            self.close()

    definiuj write(self, data):
        jeśli nie jest_instancją(data, (bajty, tablica_bajtów, widok_pamięci)):
            podnieś BłądTypu(f'argument data musi być obiektem bytes, bytearray albo memoryview, nie {rodzaj(data).__name__!r}')
        jeśli self._eof:
            podnieś BłądWykonania('nie można wywołać write() po write_eof()')
        jeśli self._empty_waiter jest nie Nic:
            podnieś BłądWykonania('nie można pisać; sendfile jest w toku')
        jeśli nie data:
            zwróć

        jeśli self._conn_lost:
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('socket.send() raised exception.')
            self._conn_lost += 1
            zwróć

        jeśli nie self._buffer:
            # Optimization: try to send now.
            spróbuj:
                n = self._sock.send(data)
            wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
                pomiń
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._fatal_error(exc, 'Fatal write error on socket transport')
                zwróć
            inaczej:
                data = widok_pamięci(data)[n:]
                jeśli nie data:
                    zwróć
            # Not all was written; register write handler.
            self._add_writer(self._sock_fd, self._write_ready)

        # Add it to the buffer.
        self._buffer.append(data)
        self._buffer_size += długość(data)
        self._maybe_pause_protocol()

    definiuj _get_sendmsg_buffer(self):
        zwróć itertools.islice(self._buffer, SC_IOV_MAX)

    definiuj _write_sendmsg(self):
        zapewnij self._buffer, 'Data should not be empty'
        jeśli self._conn_lost:
            zwróć
        spróbuj:
            nbytes = self._sock.sendmsg(self._get_sendmsg_buffer())
            self._adjust_leftover_buffer(nbytes)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._loop._remove_writer(self._sock_fd)
            self._buffer.clear()
            self._buffer_size = 0
            self._fatal_error(exc, 'Fatal write error on socket transport')
            jeśli self._empty_waiter jest nie Nic:
                self._empty_waiter.set_exception(exc)
        inaczej:
            self._maybe_resume_protocol()  # May append to buffer.
            jeśli nie self._buffer:
                self._loop._remove_writer(self._sock_fd)
                jeśli self._empty_waiter jest nie Nic:
                    self._empty_waiter.set_result(Nic)
                # gh-156512: don't let _call_connection_lost be called twice
                jeśli self._closing oraz nie self._conn_lost:
                    self._conn_lost += 1
                    self._call_connection_lost(Nic)
                albo_jeśli self._eof:
                    self._sock.shutdown(socket.SHUT_WR)

    definiuj _adjust_leftover_buffer(self, nbytes: liczba_całkowita) -> Nic:
        self._buffer_size -= nbytes
        buffer = self._buffer
        dopóki nbytes:
            b = buffer.popleft()
            b_len = długość(b)
            jeśli b_len <= nbytes:
                nbytes -= b_len
            inaczej:
                buffer.appendleft(b[nbytes:])
                przerwij

    definiuj _write_send(self):
        zapewnij self._buffer, 'Data should not be empty'
        jeśli self._conn_lost:
            zwróć
        spróbuj:
            buffer = self._buffer.popleft()
            n = self._sock.send(buffer)
            jeśli n != długość(buffer):
                # Not all data was written
                self._buffer.appendleft(buffer[n:])
            self._buffer_size -= n
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            self._buffer.appendleft(buffer)
            zwróć
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._loop._remove_writer(self._sock_fd)
            self._buffer.clear()
            self._buffer_size = 0
            self._fatal_error(exc, 'Fatal write error on socket transport')
            jeśli self._empty_waiter jest nie Nic:
                self._empty_waiter.set_exception(exc)
        inaczej:
            self._maybe_resume_protocol()  # May append to buffer.
            jeśli nie self._buffer:
                self._loop._remove_writer(self._sock_fd)
                jeśli self._empty_waiter jest nie Nic:
                    self._empty_waiter.set_result(Nic)
                # gh-156512: don't let _call_connection_lost be called twice
                jeśli self._closing oraz nie self._conn_lost:
                    self._conn_lost += 1
                    self._call_connection_lost(Nic)
                albo_jeśli self._eof:
                    self._sock.shutdown(socket.SHUT_WR)

    definiuj write_eof(self):
        jeśli self._closing albo self._eof:
            zwróć
        self._eof = Prawda
        jeśli nie self._buffer:
            self._sock.shutdown(socket.SHUT_WR)

    definiuj writelines(self, list_of_data):
        jeśli self._eof:
            podnieś BłądWykonania('nie można wywołać writelines() po write_eof()')
        jeśli self._empty_waiter jest nie Nic:
            podnieś BłądWykonania('nie można pisać linii; sendfile jest w toku')
        jeśli nie list_of_data:
            zwróć

        jeśli self._conn_lost:
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('socket.send() raised exception.')
            self._conn_lost += 1
            zwróć

        dla data wewnątrz list_of_data:
            # gh-155888: an empty chunk can never be drained, so never buffer it
            jeśli nie data:
                kontynuuj
            self._buffer.append(widok_pamięci(data))
            self._buffer_size += długość(data)
        jeśli nie self._buffer:
            zwróć
        self._write_ready()
        # If the entire buffer couldn't be written, register a write handler
        jeśli self._buffer:
            self._add_writer(self._sock_fd, self._write_ready)
            self._maybe_pause_protocol()

    definiuj can_write_eof(self):
        zwróć Prawda

    definiuj _call_connection_lost(self, exc):
        spróbuj:
            nadklasa()._call_connection_lost(exc)
        w_końcu:
            self._write_ready = Nic
            self._read_ready_cb = Nic
            jeśli self._empty_waiter jest nie Nic:
                self._empty_waiter.set_exception(
                    BłądPołączenia("Connection is closed by peer"))

    definiuj _make_empty_waiter(self):
        jeśli self._empty_waiter jest nie Nic:
            podnieś BłądWykonania("pusty waiter jest już ustawiony")
        self._empty_waiter = self._loop.create_future()
        jeśli nie self._buffer:
            self._empty_waiter.set_result(Nic)
        zwróć self._empty_waiter

    definiuj _reset_empty_waiter(self):
        self._empty_waiter = Nic

    definiuj close(self):
        self._read_ready_cb = Nic
        nadklasa().close()


klasa _SelectorDatagramTransport(_SelectorTransport, transports.DatagramTransport):

    _buffer_factory = collections.deque
    _header_size = 8

    definiuj __init__(self, loop, sock, protocol, address=Nic,
                 waiter=Nic, extra=Nic):
        nadklasa().__init__(loop, sock, protocol, extra)
        self._address = address
        self._buffer_size = 0
        self._call_soon(self._protocol.connection_made, self)
        # only start reading when connection_made() has been called
        self._call_soon(self._add_reader, self._sock_fd, self._read_ready)
        jeśli waiter jest nie Nic:
            # only wake up the waiter when connection_made() has been called
            self._call_soon(futures._set_result_unless_cancelled, waiter, Nic)

    definiuj get_write_buffer_size(self):
        zwróć self._buffer_size

    definiuj _read_ready(self):
        jeśli self._conn_lost:
            zwróć
        spróbuj:
            data, addr = self._sock.recvfrom(self.max_size)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            self._protocol.error_received(exc)
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._fatal_error(exc, 'Fatal read error on datagram transport')
        inaczej:
            self._protocol.datagram_received(data, addr)

    definiuj sendto(self, data, addr=Nic):
        jeśli nie jest_instancją(data, (bajty, tablica_bajtów, widok_pamięci)):
            podnieś BłądTypu(f'argument data musi być obiektem przypominającym bajty, nie {rodzaj(data).__name__!r}')

        jeśli self._address:
            jeśli addr nie wewnątrz (Nic, self._address):
                podnieś BłądWartości(
                    f'Nieprawidłowy adres: musi być None albo {self._address}')
            addr = self._address

        jeśli self._conn_lost oraz self._address:
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('socket.send() raised exception.')
            self._conn_lost += 1
            zwróć

        jeśli nie self._buffer:
            # Attempt to send it right away first.
            spróbuj:
                jeśli self._extra['peername']:
                    self._sock.send(data)
                inaczej:
                    self._sock.sendto(data, addr)
                zwróć
            wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
                self._add_writer(self._sock_fd, self._sendto_ready)
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                self._protocol.error_received(exc)
                zwróć
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._fatal_error(
                    exc, 'Fatal write error on datagram transport')
                zwróć

        # Ensure that what we buffer is immutable.
        self._buffer.append((bajty(data), addr))
        self._buffer_size += długość(data) + self._header_size
        self._maybe_pause_protocol()

    definiuj _sendto_ready(self):
        dopóki self._buffer:
            data, addr = self._buffer.popleft()
            self._buffer_size -= długość(data) + self._header_size
            spróbuj:
                jeśli self._extra['peername']:
                    self._sock.send(data)
                inaczej:
                    self._sock.sendto(data, addr)
            wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
                self._buffer.appendleft((data, addr))  # Try again later.
                self._buffer_size += długość(data) + self._header_size
                przerwij
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                self._protocol.error_received(exc)
                zwróć
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._fatal_error(
                    exc, 'Fatal write error on datagram transport')
                zwróć

        self._maybe_resume_protocol()  # May append to buffer.
        jeśli nie self._buffer:
            self._loop._remove_writer(self._sock_fd)
            jeśli self._closing:
                self._call_connection_lost(Nic)
