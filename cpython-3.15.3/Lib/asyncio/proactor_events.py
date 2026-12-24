"""Event loop using a proactor and related classes.

A proactor is a "notify-on-completion" multiplexer.  Currently a
proactor is only implemented on Windows with IOCP.
"""

__all__ = 'BaseProactorEventLoop',

importuj io
importuj os
importuj socket
importuj warnings
importuj signal
importuj threading
importuj collections

od . importuj base_events
od . importuj constants
od . importuj futures
od . importuj exceptions
od . importuj protocols
od . importuj sslproto
od . importuj transports
od . importuj trsock
od .log importuj logger


definiuj _set_socket_extra(transport, sock):
    transport._extra['socket'] = trsock.TransportSocket(sock)

    spróbuj:
        transport._extra['sockname'] = sock.getsockname()
    wyjąwszy socket.error:
        jeśli transport._loop.get_debug():
            logger.warning(
                "getsockname() failed on %r", sock, exc_info=Prawda)

    jeśli 'peername' nie wewnątrz transport._extra:
        spróbuj:
            transport._extra['peername'] = sock.getpeername()
        wyjąwszy socket.error:
            # UDP sockets may not have a peer name
            transport._extra['peername'] = Nic


klasa _ProactorBasePipeTransport(transports._FlowControlMixin,
                                 transports.BaseTransport):
    """Base class for pipe and socket transports."""

    definiuj __init__(self, loop, sock, protocol, waiter=Nic,
                 extra=Nic, server=Nic):
        nadklasa().__init__(extra, loop)
        self._set_extra(sock)
        self._sock = sock
        self.set_protocol(protocol)
        self._server = server
        self._buffer = Nic  # None or bytearray.
        self._read_fut = Nic
        self._write_fut = Nic
        self._pending_write = 0
        self._conn_lost = 0
        self._closing = Fałsz  # Set when close() called.
        self._called_connection_lost = Fałsz
        self._eof_written = Fałsz
        self._empty_waiter = Nic
        jeśli self._server jest nie Nic:
            self._server._attach(self)
        self._loop.call_soon(self._protocol.connection_made, self)
        jeśli waiter jest nie Nic:
            # only wake up the waiter when connection_made() has been called
            self._loop.call_soon(futures._set_result_unless_cancelled,
                                 waiter, Nic)

    definiuj __repr__(self):
        info = [self.__class__.__name__]
        jeśli self._sock jest Nic:
            info.append('closed')
        albo_jeśli self._closing:
            info.append('closing')
        jeśli self._sock jest nie Nic:
            info.append(f'fd={self._sock.fileno()}')
        jeśli self._read_fut jest nie Nic:
            info.append(f'read={self._read_fut!r}')
        jeśli self._write_fut jest nie Nic:
            info.append(f'write={self._write_fut!r}')
        jeśli self._buffer:
            info.append(f'write_bufsize={długość(self._buffer)}')
        jeśli self._eof_written:
            info.append('EOF written')
        zwróć '<{}>'.format(' '.join(info))

    definiuj _set_extra(self, sock):
        self._extra['pipe'] = sock

    definiuj set_protocol(self, protocol):
        self._protocol = protocol

    definiuj get_protocol(self):
        zwróć self._protocol

    definiuj is_closing(self):
        zwróć self._closing

    definiuj close(self):
        jeśli self._closing:
            zwróć
        self._closing = Prawda
        jeśli nie self._buffer oraz self._write_fut jest Nic:
            # Nothing left to flush: no more data will be sent.
            self._conn_lost += 1
            self._loop.call_soon(self._call_connection_lost, Nic)
        jeśli self._read_fut jest nie Nic:
            self._read_fut.cancel()
            self._read_fut = Nic

    definiuj __del__(self, _warn=warnings.warn):
        jeśli self._sock jest nie Nic:
            _warn(f"unclosed transport {self!r}", OstrzeżenieZasobów, source=self)
            self._sock.close()

    definiuj _fatal_error(self, exc, message='Fatal error on pipe transport'):
        spróbuj:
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
        w_końcu:
            self._force_close(exc)

    definiuj _force_close(self, exc):
        jeśli self._empty_waiter jest nie Nic oraz nie self._empty_waiter.done():
            jeśli exc jest Nic:
                self._empty_waiter.set_result(Nic)
            inaczej:
                self._empty_waiter.set_exception(exc)
        jeśli self._closing oraz self._called_connection_lost:
            zwróć
        self._closing = Prawda
        self._conn_lost += 1
        jeśli self._write_fut:
            self._write_fut.cancel()
            self._write_fut = Nic
        jeśli self._read_fut:
            self._read_fut.cancel()
            self._read_fut = Nic
        self._pending_write = 0
        self._buffer = Nic
        self._loop.call_soon(self._call_connection_lost, exc)

    definiuj _call_connection_lost(self, exc):
        jeśli self._called_connection_lost:
            zwróć
        spróbuj:
            self._protocol.connection_lost(exc)
        w_końcu:
            # XXX If there is a pending overlapped read on the other
            # end then it may fail with ERROR_NETNAME_DELETED if we
            # just close our end.  First calling shutdown() seems to
            # cure it, but maybe using DisconnectEx() would be better.
            jeśli ma_atrybut(self._sock, 'shutdown') oraz self._sock.fileno() != -1:
                spróbuj:
                    self._sock.shutdown(socket.SHUT_RDWR)
                wyjąwszy BłądPołączenia:
                    # The connection is already gone.
                    # The peer has already reset the connection.
                    pomiń
            self._sock.close()
            self._sock = Nic
            server = self._server
            jeśli server jest nie Nic:
                server._detach(self)
                self._server = Nic
            self._called_connection_lost = Prawda

    definiuj get_write_buffer_size(self):
        size = self._pending_write
        jeśli self._buffer jest nie Nic:
            size += długość(self._buffer)
        zwróć size


klasa _ProactorReadPipeTransport(_ProactorBasePipeTransport,
                                 transports.ReadTransport):
    """Transport for read pipes."""

    definiuj __init__(self, loop, sock, protocol, waiter=Nic,
                 extra=Nic, server=Nic, buffer_size=65536):
        self._pending_data_length = -1
        self._paused = Prawda
        nadklasa().__init__(loop, sock, protocol, waiter, extra, server)

        self._data = tablica_bajtów(buffer_size)
        self._loop.call_soon(self._loop_reading)
        self._paused = Fałsz

    definiuj is_reading(self):
        zwróć nie self._paused oraz nie self._closing

    definiuj pause_reading(self):
        jeśli self._closing albo self._paused:
            zwróć
        self._paused = Prawda

        # bpo-33694: Don't cancel self._read_fut because cancelling an
        # overlapped WSASend() loss silently data with the current proactor
        # implementation.
        #
        # If CancelIoEx() fails with ERROR_NOT_FOUND, it means that WSASend()
        # completed (even if HasOverlappedIoCompleted() returns 0), but
        # Overlapped.cancel() currently silently ignores the ERROR_NOT_FOUND
        # error. Once the overlapped is ignored, the IOCP loop will ignores the
        # completion I/O event and so not read the result of the overlapped
        # WSARecv().

        jeśli self._loop.get_debug():
            logger.debug("%r pauses reading", self)

    definiuj resume_reading(self):
        jeśli self._closing albo nie self._paused:
            zwróć

        self._paused = Fałsz
        jeśli self._read_fut jest Nic:
            self._loop.call_soon(self._loop_reading, Nic)

        length = self._pending_data_length
        self._pending_data_length = -1
        jeśli length > -1:
            # Call the protocol method after calling _loop_reading(),
            # since the protocol can decide to pause reading again.
            self._loop.call_soon(self._data_received, self._data[:length], length)

        jeśli self._loop.get_debug():
            logger.debug("%r resumes reading", self)

    definiuj _eof_received(self):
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

        jeśli nie keep_open:
            self.close()

    definiuj _data_received(self, data, length):
        jeśli self._paused:
            # Don't call any protocol method while reading is paused.
            # The protocol will be called on resume_reading().
            zapewnij self._pending_data_length == -1
            self._pending_data_length = length
            zwróć

        jeśli length == 0:
            self._eof_received()
            zwróć

        jeśli jest_instancją(self._protocol, protocols.BufferedProtocol):
            spróbuj:
                protocols._feed_data_to_buffered_proto(self._protocol, data)
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._fatal_error(exc,
                                  'Fatal error: protocol.buffer_updated() '
                                  'call failed.')
                zwróć
        inaczej:
            self._protocol.data_received(data)

    definiuj _loop_reading(self, fut=Nic):
        length = -1
        data = Nic
        spróbuj:
            jeśli fut jest nie Nic:
                zapewnij self._read_fut jest fut albo (self._read_fut jest Nic oraz
                                                 self._closing)
                self._read_fut = Nic
                jeśli fut.done():
                    # deliver data later in "finally" clause
                    length = fut.result()
                    jeśli length == 0:
                        # we got end-of-file so no need to reschedule a new read
                        zwróć

                    # It's a new slice so make it immutable so protocols upstream don't have problems
                    data = bajty(widok_pamięci(self._data)[:length])
                inaczej:
                    # the future will be replaced by next proactor.recv call
                    fut.cancel()

            jeśli self._closing:
                # since close() has been called we ignore any read data
                zwróć

            # bpo-33694: buffer_updated() has currently no fast path because of
            # a data loss issue caused by overlapped WSASend() cancellation.

            jeśli nie self._paused:
                # reschedule a new read
                self._read_fut = self._loop._proactor.recv_into(self._sock, self._data)
        wyjąwszy BłądPrzerwanegoPołączenia jako exc:
            jeśli nie self._closing:
                self._fatal_error(exc, 'Fatal read error on pipe transport')
            albo_jeśli self._loop.get_debug():
                logger.debug("Read error on pipe transport while closing",
                             exc_info=Prawda)
        wyjąwszy BłądZerwanegoPołączenia jako exc:
            self._force_close(exc)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            self._fatal_error(exc, 'Fatal read error on pipe transport')
        wyjąwszy exceptions.CancelledError:
            jeśli nie self._closing:
                podnieś
        inaczej:
            jeśli nie self._paused:
                self._read_fut.add_done_callback(self._loop_reading)
        w_końcu:
            jeśli length > -1:
                self._data_received(data, length)


klasa _ProactorBaseWritePipeTransport(_ProactorBasePipeTransport,
                                      transports.WriteTransport):
    """Transport for write pipes."""

    _start_tls_compatible = Prawda

    definiuj write(self, data):
        jeśli nie jest_instancją(data, (bajty, tablica_bajtów, widok_pamięci)):
            podnieś BłądTypu(
                f"argument data musi być obiektem przypominającym bajty, nie {rodzaj(data).__name__}")
        jeśli self._eof_written:
            podnieś BłądWykonania('write_eof() już wywołane')
        jeśli self._empty_waiter jest nie Nic:
            podnieś BłądWykonania('nie można pisać; sendfile jest w toku')

        jeśli nie data:
            zwróć

        jeśli self._conn_lost:
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('socket.send() raised exception.')
            self._conn_lost += 1
            zwróć

        # Observable states:
        # 1. IDLE: _write_fut and _buffer both None
        # 2. WRITING: _write_fut set; _buffer None
        # 3. BACKED UP: _write_fut set; _buffer a bytearray
        # We always copy the data, so the caller can't modify it
        # while we're still waiting for the I/O to happen.
        jeśli self._write_fut jest Nic:  # IDLE -> WRITING
            zapewnij self._buffer jest Nic
            # Pass a copy, except if it's already immutable.
            self._loop_writing(data=bajty(data))
        albo_jeśli nie self._buffer:  # WRITING -> BACKED UP
            # Make a mutable copy which we can extend.
            self._buffer = tablica_bajtów(data)
            self._maybe_pause_protocol()
        inaczej:  # BACKED UP
            # Append to buffer (also copies).
            self._buffer.extend(data)
            self._maybe_pause_protocol()

    definiuj _loop_writing(self, f=Nic, data=Nic):
        spróbuj:
            jeśli f jest nie Nic oraz self._write_fut jest Nic oraz self._closing:
                # XXX most likely self._force_close() has been called, and
                # it has set self._write_fut to None.
                zwróć
            zapewnij f jest self._write_fut
            self._write_fut = Nic
            self._pending_write = 0
            jeśli f:
                f.result()
            jeśli data jest Nic:
                data = self._buffer
                self._buffer = Nic
            jeśli nie data:
                jeśli self._closing:
                    self._conn_lost += 1
                    self._loop.call_soon(self._call_connection_lost, Nic)
                jeśli self._eof_written:
                    self._sock.shutdown(socket.SHUT_WR)
                # Now that we've reduced the buffer size, tell the
                # protocol to resume writing if it was paused.  Note that
                # we do this last since the callback is called immediately
                # and it may add more data to the buffer (even causing the
                # protocol to be paused again).
                self._maybe_resume_protocol()
            inaczej:
                self._write_fut = self._loop._proactor.send(self._sock, data)
                jeśli nie self._write_fut.done():
                    zapewnij self._pending_write == 0
                    self._pending_write = długość(data)
                    self._write_fut.add_done_callback(self._loop_writing)
                    self._maybe_pause_protocol()
                inaczej:
                    self._write_fut.add_done_callback(self._loop_writing)
            jeśli self._empty_waiter jest nie Nic oraz self._write_fut jest Nic:
                self._empty_waiter.set_result(Nic)
        wyjąwszy BłądZerwanegoPołączenia jako exc:
            self._force_close(exc)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            self._fatal_error(exc, 'Fatal write error on pipe transport')

    definiuj can_write_eof(self):
        zwróć Prawda

    definiuj write_eof(self):
        self.close()

    definiuj abort(self):
        self._force_close(Nic)

    definiuj _make_empty_waiter(self):
        jeśli self._empty_waiter jest nie Nic:
            podnieś BłądWykonania("pusty waiter jest już ustawiony")
        self._empty_waiter = self._loop.create_future()
        jeśli self._write_fut jest Nic:
            self._empty_waiter.set_result(Nic)
        zwróć self._empty_waiter

    definiuj _reset_empty_waiter(self):
        self._empty_waiter = Nic


klasa _ProactorWritePipeTransport(_ProactorBaseWritePipeTransport):
    definiuj __init__(self, *args, **kw):
        nadklasa().__init__(*args, **kw)
        self._read_fut = self._loop._proactor.recv(self._sock, 16)
        self._read_fut.add_done_callback(self._pipe_closed)

    definiuj _pipe_closed(self, fut):
        jeśli fut.cancelled():
            # the transport has been closed
            zwróć
        zapewnij fut.result() == b''
        jeśli self._closing:
            zapewnij self._read_fut jest Nic
            zwróć
        zapewnij fut jest self._read_fut, (fut, self._read_fut)
        self._read_fut = Nic
        jeśli self._write_fut jest nie Nic:
            self._force_close(BłądPrzerwanegoPotoku())
        inaczej:
            self.close()


klasa _ProactorDatagramTransport(_ProactorBasePipeTransport,
                                 transports.DatagramTransport):
    max_size = 256 * 1024
    _header_size = 8

    definiuj __init__(self, loop, sock, protocol, address=Nic,
                 waiter=Nic, extra=Nic):
        self._address = address
        self._buffer_size = 0
        # We don't need to call _protocol.connection_made() since our base
        # constructor does it for us.
        nadklasa().__init__(loop, sock, protocol, waiter=waiter, extra=extra)

        # The base constructor sets _buffer = None, so we set it here
        self._buffer = collections.deque()
        self._loop.call_soon(self._loop_reading)

    definiuj _set_extra(self, sock):
        _set_socket_extra(self, sock)

    definiuj get_write_buffer_size(self):
        zwróć self._buffer_size

    definiuj abort(self):
        self._force_close(Nic)

    definiuj _force_close(self, exc):
        # The base class drops the buffer; the size is tracked separately.
        self._buffer_size = 0
        nadklasa()._force_close(exc)

    definiuj sendto(self, data, addr=Nic):
        jeśli nie jest_instancją(data, (bajty, tablica_bajtów, widok_pamięci)):
            podnieś BłądTypu(f'argument data musi być obiektem przypominającym bajty, nie {rodzaj(data).__name__!r}')

        jeśli self._address jest nie Nic oraz addr nie wewnątrz (Nic, self._address):
            podnieś BłądWartości(
                f'Nieprawidłowy adres: musi być None albo {self._address}')

        jeśli self._conn_lost oraz self._address:
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('socket.sendto() raised exception.')
            self._conn_lost += 1
            zwróć

        # Ensure that what we buffer is immutable.
        self._buffer.append((bajty(data), addr))
        self._buffer_size += długość(data) + self._header_size

        jeśli self._write_fut jest Nic:
            # No current write operations are active, kick one off
            self._loop_writing()
        # else: A write operation is already kicked off

        self._maybe_pause_protocol()

    definiuj _loop_writing(self, fut=Nic):
        spróbuj:
            jeśli self._conn_lost:
                # No more data will be sent: either everything buffered has
                # already been flushed, or _force_close() dropped it.
                zwróć

            zapewnij fut jest self._write_fut
            self._write_fut = Nic
            jeśli fut:
                # We are in a _loop_writing() done callback, get the result
                fut.result()

            jeśli nie self._buffer:
                # Everything buffered has been sent
                jeśli self._closing:
                    self._conn_lost += 1
                    self._loop.call_soon(self._call_connection_lost, Nic)
                zwróć

            data, addr = self._buffer.popleft()
            self._buffer_size -= długość(data) + self._header_size
            jeśli self._address jest nie Nic:
                self._write_fut = self._loop._proactor.send(self._sock,
                                                            data)
            inaczej:
                self._write_fut = self._loop._proactor.sendto(self._sock,
                                                              data,
                                                              addr=addr)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            self._protocol.error_received(exc)
            # error_received() is arbitrary protocol code: it may have sent
            # (scheduling a write of its own, directly or via call_soon()),
            # closed, or aborted the transport.
            jeśli self._buffer albo self._closing:
                # Either data is still queued, or a close() is waiting on
                # the write loop to drain it and call connection_lost().
                # This write failed, so there is no completion callback
                # pending to re-enter the loop -- schedule one (gh-156698).
                definiuj write_next():
                    # error_received() may have scheduled a write of its own,
                    # directly or with call_soon(); its completion callback
                    # will drain the rest of the buffer.
                    jeśli self._write_fut jest Nic:
                        self._loop_writing()

                self._loop.call_soon(write_next)
            inaczej:
                # Nothing left to write, so a paused protocol has to be
                # resumed here: the next entry into _loop_writing() returns
                # early on an empty buffer without doing it.
                self._maybe_resume_protocol()
        wyjąwszy Wyjątek jako exc:
            self._fatal_error(exc, 'Fatal write error on datagram transport')
        inaczej:
            self._write_fut.add_done_callback(self._loop_writing)
            self._maybe_resume_protocol()

    definiuj _loop_reading(self, fut=Nic):
        data = Nic
        spróbuj:
            jeśli self._closing:
                zwróć

            zapewnij self._read_fut jest fut

            self._read_fut = Nic
            jeśli fut jest nie Nic:
                res = fut.result()

                jeśli self._address jest nie Nic:
                    data, addr = res, self._address
                inaczej:
                    data, addr = res

            jeśli self._address jest nie Nic:
                self._read_fut = self._loop._proactor.recv(self._sock,
                                                           self.max_size)
            inaczej:
                self._read_fut = self._loop._proactor.recvfrom(self._sock,
                                                               self.max_size)
        wyjąwszy BłądZerwanegoPołączenia jako exc:
            # WSARecvFrom() reports a stale ICMP port unreachable
            # notification as a synchronous ConnectionResetError when the
            # same socket was used to send to an address that is not
            # listening.  This is transient, so reschedule the read loop
            # instead of leaving it dead.
            self._protocol.error_received(exc)
            jeśli nie self._closing:
                self._loop.call_soon(self._loop_reading)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            self._protocol.error_received(exc)
        wyjąwszy exceptions.CancelledError:
            jeśli nie self._closing:
                podnieś
        inaczej:
            jeśli self._read_fut jest nie Nic:
                self._read_fut.add_done_callback(self._loop_reading)
        w_końcu:
            jeśli data:
                self._protocol.datagram_received(data, addr)


klasa _ProactorDuplexPipeTransport(_ProactorReadPipeTransport,
                                   _ProactorBaseWritePipeTransport,
                                   transports.Transport):
    """Transport for duplex pipes."""

    definiuj can_write_eof(self):
        zwróć Fałsz

    definiuj write_eof(self):
        podnieś BłądNiezaimplementowania


klasa _ProactorSocketTransport(_ProactorReadPipeTransport,
                               _ProactorBaseWritePipeTransport,
                               transports.Transport):
    """Transport for connected sockets."""

    _sendfile_compatible = constants._SendfileMode.TRY_NATIVE

    definiuj __init__(self, loop, sock, protocol, waiter=Nic,
                 extra=Nic, server=Nic):
        nadklasa().__init__(loop, sock, protocol, waiter, extra, server)
        base_events._set_nodelay(sock)

    definiuj _set_extra(self, sock):
        _set_socket_extra(self, sock)

    definiuj can_write_eof(self):
        zwróć Prawda

    definiuj write_eof(self):
        jeśli self._closing albo self._eof_written:
            zwróć
        self._eof_written = Prawda
        jeśli self._write_fut jest Nic:
            self._sock.shutdown(socket.SHUT_WR)


klasa BaseProactorEventLoop(base_events.BaseEventLoop):

    definiuj __init__(self, proactor):
        nadklasa().__init__()
        logger.debug('Using proactor: %s', proactor.__class__.__name__)
        self._proactor = proactor
        self._selector = proactor   # convenient alias
        self._self_reading_future = Nic
        self._accept_futures = {}   # socket file descriptor => Future
        proactor.set_loop(self)
        self._make_self_pipe()
        jeśli threading.current_thread() jest threading.main_thread():
            # wakeup fd can only be installed to a file descriptor from the main thread
            signal.set_wakeup_fd(self._csock.fileno())

    definiuj _make_socket_transport(self, sock, protocol, waiter=Nic,
                               extra=Nic, server=Nic, context=Nic):
        zwróć _ProactorSocketTransport(self, sock, protocol, waiter,
                                        extra, server)

    definiuj _make_ssl_transport(
            self, rawsock, protocol, sslcontext, waiter=Nic,
            *, server_side=Fałsz, server_hostname=Nic,
            extra=Nic, server=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic, context=Nic):
        ssl_protocol = sslproto.SSLProtocol(
                self, protocol, sslcontext, waiter,
                server_side, server_hostname,
                ssl_handshake_timeout=ssl_handshake_timeout,
                ssl_shutdown_timeout=ssl_shutdown_timeout)
        _ProactorSocketTransport(self, rawsock, ssl_protocol,
                                 extra=extra, server=server)
        zwróć ssl_protocol._app_transport

    definiuj _make_datagram_transport(self, sock, protocol,
                                 address=Nic, waiter=Nic, extra=Nic):
        zwróć _ProactorDatagramTransport(self, sock, protocol, address,
                                          waiter, extra)

    definiuj _make_duplex_pipe_transport(self, sock, protocol, waiter=Nic,
                                    extra=Nic):
        zwróć _ProactorDuplexPipeTransport(self,
                                            sock, protocol, waiter, extra)

    definiuj _make_read_pipe_transport(self, sock, protocol, waiter=Nic,
                                  extra=Nic):
        zwróć _ProactorReadPipeTransport(self, sock, protocol, waiter, extra)

    definiuj _make_write_pipe_transport(self, sock, protocol, waiter=Nic,
                                   extra=Nic):
        # We want connection_lost() to be called when other end closes
        zwróć _ProactorWritePipeTransport(self,
                                           sock, protocol, waiter, extra)

    definiuj close(self):
        jeśli self.is_running():
            podnieś BłądWykonania("nie można zamknąć działającej pętli zdarzeń")
        jeśli self.is_closed():
            zwróć

        jeśli threading.current_thread() jest threading.main_thread():
            signal.set_wakeup_fd(-1)
        # Call these methods before closing the event loop (before calling
        # BaseEventLoop.close), because they can schedule callbacks with
        # call_soon(), which is forbidden when the event loop is closed.
        self._stop_accept_futures()
        self._close_self_pipe()
        self._proactor.close()
        self._proactor = Nic
        self._selector = Nic

        # Close the event loop
        nadklasa().close()

    asynchronicznie definiuj sock_recv(self, sock, n):
        zwróć czekaj self._proactor.recv(sock, n)

    asynchronicznie definiuj sock_recv_into(self, sock, buf):
        zwróć czekaj self._proactor.recv_into(sock, buf)

    asynchronicznie definiuj sock_recvfrom(self, sock, bufsize):
        zwróć czekaj self._proactor.recvfrom(sock, bufsize)

    asynchronicznie definiuj sock_recvfrom_into(self, sock, buf, nbytes=0):
        jeśli nie nbytes:
            nbytes = długość(buf)

        zwróć czekaj self._proactor.recvfrom_into(sock, buf, nbytes)

    asynchronicznie definiuj sock_sendall(self, sock, data):
        zwróć czekaj self._proactor.send(sock, data)

    asynchronicznie definiuj sock_sendto(self, sock, data, address):
        zwróć czekaj self._proactor.sendto(sock, data, 0, address)

    asynchronicznie definiuj sock_connect(self, sock, address):
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        zwróć czekaj self._proactor.connect(sock, address)

    asynchronicznie definiuj sock_accept(self, sock):
        zwróć czekaj self._proactor.accept(sock)

    asynchronicznie definiuj _sock_sendfile_native(self, sock, file, offset, count):
        spróbuj:
            fileno = file.fileno()
        wyjąwszy (BłądAtrybutu, io.UnsupportedOperation):
            podnieś exceptions.SendfileNotAvailableError("nie jest zwykłym plikiem")
        spróbuj:
            fsize = os.fstat(fileno).st_size
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś exceptions.SendfileNotAvailableError("nie jest zwykłym plikiem")
        blocksize = count jeśli count inaczej fsize
        jeśli nie blocksize:
            zwróć 0  # empty file

        blocksize = minimum(blocksize, 0xffff_ffff)
        end_pos = minimum(offset + count, fsize) jeśli count inaczej fsize
        offset = minimum(offset, fsize)
        total_sent = 0
        spróbuj:
            dopóki Prawda:
                blocksize = minimum(end_pos - offset, blocksize)
                jeśli blocksize <= 0:
                    zwróć total_sent
                czekaj self._proactor.sendfile(sock, file, offset, blocksize)
                offset += blocksize
                total_sent += blocksize
        w_końcu:
            file.seek(offset)

    asynchronicznie definiuj _sendfile_native(self, transp, file, offset, count):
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

    definiuj _close_self_pipe(self):
        jeśli self._self_reading_future jest nie Nic:
            self._self_reading_future.cancel()
            self._self_reading_future = Nic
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

    definiuj _loop_self_reading(self, f=Nic):
        spróbuj:
            jeśli f jest nie Nic:
                f.result()  # may raise
            jeśli self._self_reading_future jest nie f:
                # When we scheduled this Future, we assigned it to
                # _self_reading_future. If it's not there now, something has
                # tried to cancel the loop while this callback was still in the
                # queue (see windows_events.ProactorEventLoop.run_forever). In
                # that case stop here instead of continuing to schedule a new
                # iteration.
                zwróć
            f = self._proactor.recv(self._ssock, 4096)
        wyjąwszy exceptions.CancelledError:
            # _close_self_pipe() has been called, stop waiting for data
            zwróć
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self.call_exception_handler({
                'message': 'Error on reading from the event loop self pipe',
                'exception': exc,
                'loop': self,
            })
        inaczej:
            self._self_reading_future = f
            f.add_done_callback(self._loop_self_reading)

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
                       ssl_handshake_timeout=Nic,
                       ssl_shutdown_timeout=Nic, context=Nic):

        definiuj loop(f=Nic):
            spróbuj:
                jeśli f jest nie Nic:
                    conn, addr = f.result()
                    jeśli self._debug:
                        logger.debug("%r got a new connection from %r: %r",
                                     server, addr, conn)
                    protocol = protocol_factory()
                    jeśli server jest nie Nic oraz nie server.is_serving():
                        # The server was closed after the connection was
                        # accepted.
                        conn.close()
                        zwróć
                    jeśli sslcontext jest nie Nic:
                        self._make_ssl_transport(
                            conn, protocol, sslcontext, server_side=Prawda,
                            extra={'peername': addr}, server=server,
                            ssl_handshake_timeout=ssl_handshake_timeout,
                            ssl_shutdown_timeout=ssl_shutdown_timeout)
                    inaczej:
                        self._make_socket_transport(
                            conn, protocol,
                            extra={'peername': addr}, server=server)
                jeśli self.is_closed():
                    zwróć
                f = self._proactor.accept(sock)
            wyjąwszy (BłądZerwanegoPołączenia, BłądPrzerwanegoPołączenia):
                # The peer closed the connection before it was accepted.
                # The listening socket is still usable: keep accepting.
                jeśli self._debug:
                    logger.debug("Accept failed on socket %r",
                                 sock, exc_info=Prawda)
                self.call_soon(loop)
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                jeśli sock.fileno() != -1:
                    self.call_exception_handler({
                        'message': 'Accept failed on a socket',
                        'exception': exc,
                        'socket': trsock.TransportSocket(sock),
                    })
                    sock.close()
                albo_jeśli self._debug:
                    logger.debug("Accept failed on socket %r",
                                 sock, exc_info=Prawda)
            wyjąwszy exceptions.CancelledError:
                sock.close()
            inaczej:
                self._accept_futures[sock.fileno()] = f
                f.add_done_callback(loop)

        self.call_soon(loop)

    definiuj _process_events(self, event_list):
        # Events are processed in the IocpProactor._poll() method
        pomiń

    definiuj _stop_accept_futures(self):
        dla future wewnątrz self._accept_futures.values():
            future.cancel()
        self._accept_futures.clear()

    definiuj _stop_serving(self, sock):
        future = self._accept_futures.pop(sock.fileno(), Nic)
        jeśli future:
            future.cancel()
        self._proactor._stop_serving(sock)
        sock.close()
