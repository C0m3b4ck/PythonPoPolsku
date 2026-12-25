# Contains code from https://github.com/MagicStack/uvloop/tree/v0.16.0
# SPDX-License-Identifier: PSF-2.0 AND (MIT OR Apache-2.0)
# SPDX-FileCopyrightText: Copyright (c) 2015-2021 MagicStack Inc.  http://magic.io

importuj collections
importuj enum
importuj warnings
spróbuj:
    importuj ssl
wyjąwszy BłądImportu:  # pragma: no cover
    ssl = Nic

od . importuj constants
od . importuj exceptions
od . importuj protocols
od . importuj transports
od .log importuj logger

jeśli ssl jest nie Nic:
    SSLAgainErrors = (ssl.SSLWantReadError, ssl.SSLSyscallError)


klasa SSLProtocolState(enum.Enum):
    UNWRAPPED = "UNWRAPPED"
    DO_HANDSHAKE = "DO_HANDSHAKE"
    WRAPPED = "WRAPPED"
    FLUSHING = "FLUSHING"
    SHUTDOWN = "SHUTDOWN"


klasa AppProtocolState(enum.Enum):
    # This tracks the state of app protocol (https://git.io/fj59P):
    #
    #     INIT -cm-> CON_MADE [-dr*->] [-er-> EOF?] -cl-> CON_LOST
    #
    # * cm: connection_made()
    # * dr: data_received()
    # * er: eof_received()
    # * cl: connection_lost()

    STATE_INIT = "STATE_INIT"
    STATE_CON_MADE = "STATE_CON_MADE"
    STATE_EOF = "STATE_EOF"
    STATE_CON_LOST = "STATE_CON_LOST"


definiuj _create_transport_context(server_side, server_hostname):
    jeśli server_side:
        podnieś BłądWartości('SSL po stronie serwera wymaga prawidłowego SSLContext')

    # Client side may pass ssl=True to use a default
    # context; in that case the sslcontext passed is None.
    # The default is secure for client connections.
    # Python 3.4+: use up-to-date strong settings.
    sslcontext = ssl.create_default_context()
    jeśli nie server_hostname:
        sslcontext.check_hostname = Fałsz
    zwróć sslcontext


definiuj add_flowcontrol_defaults(high, low, kb):
    jeśli high jest Nic:
        jeśli low jest Nic:
            hi = kb * 1024
        inaczej:
            lo = low
            hi = 4 * lo
    inaczej:
        hi = high
    jeśli low jest Nic:
        lo = hi // 4
    inaczej:
        lo = low

    jeśli nie hi >= lo >= 0:
        podnieś BłądWartości('high (%r) musi być >= low (%r) musi być >= 0' %
                         (hi, lo))

    zwróć hi, lo


klasa _SSLProtocolTransport(transports._FlowControlMixin,
                            transports.Transport):

    _start_tls_compatible = Prawda
    _sendfile_compatible = constants._SendfileMode.FALLBACK

    definiuj __init__(self, loop, ssl_protocol):
        self._loop = loop
        self._ssl_protocol = ssl_protocol
        self._closed = Fałsz

    definiuj get_extra_info(self, name, default=Nic):
        """Get optional transport information."""
        zwróć self._ssl_protocol._get_extra_info(name, default)

    definiuj set_protocol(self, protocol):
        self._ssl_protocol._set_app_protocol(protocol)

    definiuj get_protocol(self):
        zwróć self._ssl_protocol._app_protocol

    definiuj is_closing(self):
        zwróć self._closed albo self._ssl_protocol._is_transport_closing()

    definiuj close(self):
        """Close the transport.

        Buffered data will be flushed asynchronously.  No more data
        will be received.  After all buffered data is flushed, the
        protocol's connection_lost() method will (eventually) called
        with None as its argument.
        """
        jeśli nie self._closed:
            self._closed = Prawda
            self._ssl_protocol._start_shutdown()

    definiuj __del__(self, _warnings=warnings):
        jeśli nie self._closed:
            self._closed = Prawda
            _warnings.warn(
                "unclosed transport <asyncio._SSLProtocolTransport "
                "object>", OstrzeżenieZasobów)

    definiuj is_reading(self):
        zwróć nie self._ssl_protocol._app_reading_paused

    definiuj pause_reading(self):
        """Pause the receiving end.

        No data will be passed to the protocol's data_received()
        method until resume_reading() is called.
        """
        self._ssl_protocol._pause_reading()

    definiuj resume_reading(self):
        """Resume the receiving end.

        Data received will once again be passed to the protocol's
        data_received() method.
        """
        self._ssl_protocol._resume_reading()

    definiuj set_write_buffer_limits(self, high=Nic, low=Nic):
        """Set the high- and low-water limits for write flow control.

        These two values control when to call the protocol's
        pause_writing() and resume_writing() methods.  If specified,
        the low-water limit must be less than or equal to the
        high-water limit.  Neither value can be negative.

        The defaults are implementation-specific.  If only the
        high-water limit is given, the low-water limit defaults to an
        implementation-specific value less than or equal to the
        high-water limit.  Setting high to zero forces low to zero as
        well, and causes pause_writing() to be called whenever the
        buffer becomes non-empty.  Setting low to zero causes
        resume_writing() to be called only once the buffer is empty.
        Use of zero for either limit is generally sub-optimal as it
        reduces opportunities for doing I/O and computation
        concurrently.
        """
        self._ssl_protocol._set_write_buffer_limits(high, low)
        self._ssl_protocol._control_app_writing()

    definiuj get_write_buffer_limits(self):
        zwróć (self._ssl_protocol._outgoing_low_water,
                self._ssl_protocol._outgoing_high_water)

    definiuj get_write_buffer_size(self):
        """Return the current size of the write buffers."""
        zwróć self._ssl_protocol._get_write_buffer_size()

    definiuj set_read_buffer_limits(self, high=Nic, low=Nic):
        """Set the high- and low-water limits for read flow control.

        These two values control when to call the upstream transport's
        pause_reading() and resume_reading() methods.  If specified,
        the low-water limit must be less than or equal to the
        high-water limit.  Neither value can be negative.

        The defaults are implementation-specific.  If only the
        high-water limit is given, the low-water limit defaults to an
        implementation-specific value less than or equal to the
        high-water limit.  Setting high to zero forces low to zero as
        well, and causes pause_reading() to be called whenever the
        buffer becomes non-empty.  Setting low to zero causes
        resume_reading() to be called only once the buffer is empty.
        Use of zero for either limit is generally sub-optimal as it
        reduces opportunities for doing I/O and computation
        concurrently.
        """
        self._ssl_protocol._set_read_buffer_limits(high, low)
        self._ssl_protocol._control_ssl_reading()

    definiuj get_read_buffer_limits(self):
        zwróć (self._ssl_protocol._incoming_low_water,
                self._ssl_protocol._incoming_high_water)

    definiuj get_read_buffer_size(self):
        """Return the current size of the read buffer."""
        zwróć self._ssl_protocol._get_read_buffer_size()

    @właściwość
    definiuj _protocol_paused(self):
        # Required for sendfile fallback pause_writing/resume_writing logic
        zwróć self._ssl_protocol._app_writing_paused

    definiuj write(self, data):
        """Write some data bytes to the transport.

        This does not block; it buffers the data and arranges for it
        to be sent out asynchronously.
        """
        jeśli nie jest_instancją(data, (bajty, tablica_bajtów, widok_pamięci)):
            podnieś BłądTypu(f"data: oczekiwano instancji przypominającej bajty, otrzymano {rodzaj(data).__name__}")
        jeśli nie data:
            zwróć
        self._ssl_protocol._write_appdata((data,))

    definiuj writelines(self, list_of_data):
        """Write a list (or any iterable) of data bytes to the transport.

        The default implementation concatenates the arguments and
        calls write() on the result.
        """
        self._ssl_protocol._write_appdata(list_of_data)

    definiuj write_eof(self):
        """Close the write end after flushing buffered data.

        This raises :exc:`NotImplementedError` right now.
        """
        podnieś BłądNiezaimplementowania

    definiuj can_write_eof(self):
        """Return True if this transport supports write_eof(), False if not."""
        zwróć Fałsz

    definiuj abort(self):
        """Close the transport immediately.

        Buffered data will be lost.  No more data will be received.
        The protocol's connection_lost() method will (eventually) be
        called with None as its argument.
        """
        self._force_close(Nic)

    definiuj _force_close(self, exc):
        self._closed = Prawda
        jeśli self._ssl_protocol jest nie Nic:
            self._ssl_protocol._abort(exc)

    definiuj _test__append_write_backlog(self, data):
        # for test only
        self._ssl_protocol._write_backlog.append(data)
        self._ssl_protocol._write_buffer_size += długość(data)


klasa SSLProtocol(protocols.BufferedProtocol):
    max_size = 256 * 1024   # Buffer size passed to read()

    _handshake_start_time = Nic
    _handshake_timeout_handle = Nic
    _shutdown_timeout_handle = Nic

    definiuj __init__(self, loop, app_protocol, sslcontext, waiter,
                 server_side=Fałsz, server_hostname=Nic,
                 call_connection_made=Prawda,
                 ssl_handshake_timeout=Nic,
                 ssl_shutdown_timeout=Nic):
        jeśli ssl jest Nic:
            podnieś BłądWykonania("moduł ssl biblioteki standardowej nie jest dostępny")

        self._ssl_buffer = tablica_bajtów(self.max_size)
        self._ssl_buffer_view = widok_pamięci(self._ssl_buffer)

        jeśli ssl_handshake_timeout jest Nic:
            ssl_handshake_timeout = constants.SSL_HANDSHAKE_TIMEOUT
        albo_jeśli ssl_handshake_timeout <= 0:
            podnieś BłądWartości(
                f"ssl_handshake_timeout powinno być dodatnią liczbą, otrzymano {ssl_handshake_timeout}")
        jeśli ssl_shutdown_timeout jest Nic:
            ssl_shutdown_timeout = constants.SSL_SHUTDOWN_TIMEOUT
        albo_jeśli ssl_shutdown_timeout <= 0:
            podnieś BłądWartości(
                f"ssl_shutdown_timeout powinno być dodatnią liczbą, otrzymano {ssl_shutdown_timeout}")

        jeśli nie sslcontext:
            sslcontext = _create_transport_context(
                server_side, server_hostname)

        self._server_side = server_side
        jeśli server_hostname oraz nie server_side:
            self._server_hostname = server_hostname
        inaczej:
            self._server_hostname = Nic
        self._sslcontext = sslcontext
        # SSL-specific extra info. More info are set when the handshake
        # completes.
        self._extra = słownik(sslcontext=sslcontext)

        # App data write buffering
        self._write_backlog = collections.deque()
        self._write_buffer_size = 0
        # How much of self._outgoing was produced by _do_write(): encrypted
        # app data, plus anything else OpenSSL flushed along with it
        self._outgoing_app_size = 0

        self._waiter = waiter
        self._loop = loop
        self._set_app_protocol(app_protocol)
        self._app_transport = Nic
        self._app_transport_created = Fałsz
        # transport, ex: SelectorSocketTransport
        self._transport = Nic
        self._ssl_handshake_timeout = ssl_handshake_timeout
        self._ssl_shutdown_timeout = ssl_shutdown_timeout
        # SSL and state machine
        self._incoming = ssl.MemoryBIO()
        self._outgoing = ssl.MemoryBIO()
        self._state = SSLProtocolState.UNWRAPPED
        self._conn_lost = 0  # Set when connection_lost called
        jeśli call_connection_made:
            self._app_state = AppProtocolState.STATE_INIT
        inaczej:
            self._app_state = AppProtocolState.STATE_CON_MADE
        self._sslobj = self._sslcontext.wrap_bio(
            self._incoming, self._outgoing,
            server_side=self._server_side,
            server_hostname=self._server_hostname)

        # Flow Control

        self._ssl_writing_paused = Fałsz

        self._app_reading_paused = Fałsz

        self._ssl_reading_paused = Fałsz
        self._incoming_high_water = 0
        self._incoming_low_water = 0
        self._set_read_buffer_limits()
        self._eof_received = Fałsz

        self._app_writing_paused = Fałsz
        self._outgoing_high_water = 0
        self._outgoing_low_water = 0
        self._set_write_buffer_limits()
        self._get_app_transport()

    definiuj _set_app_protocol(self, app_protocol):
        self._app_protocol = app_protocol
        # Make fast hasattr check first
        jeśli (ma_atrybut(app_protocol, 'get_buffer') oraz
                jest_instancją(app_protocol, protocols.BufferedProtocol)):
            self._app_protocol_get_buffer = app_protocol.get_buffer
            self._app_protocol_buffer_updated = app_protocol.buffer_updated
            self._app_protocol_is_buffer = Prawda
        inaczej:
            self._app_protocol_is_buffer = Fałsz

    definiuj _wakeup_waiter(self, exc=Nic):
        jeśli self._waiter jest Nic:
            zwróć
        jeśli nie self._waiter.cancelled():
            jeśli exc jest nie Nic:
                self._waiter.set_exception(exc)
            inaczej:
                self._waiter.set_result(Nic)
        self._waiter = Nic

    definiuj _get_app_transport(self):
        jeśli self._app_transport jest Nic:
            jeśli self._app_transport_created:
                podnieś BłądWykonania('dwukrotne tworzenie _SSLProtocolTransport')
            self._app_transport = _SSLProtocolTransport(self._loop, self)
            self._app_transport_created = Prawda
        zwróć self._app_transport

    definiuj _is_transport_closing(self):
        zwróć self._transport jest nie Nic oraz self._transport.is_closing()

    definiuj connection_made(self, transport):
        """Called when the low-level connection is made.

        Start the SSL handshake.
        """
        self._transport = transport
        self._start_handshake()

    definiuj connection_lost(self, exc):
        """Called when the low-level connection is lost or closed.

        The argument is an exception object or None (the latter
        meaning a regular EOF is received or the connection was
        aborted or closed).
        """
        self._write_backlog.clear()
        self._outgoing.read()
        self._conn_lost += 1

        # Just mark the app transport as closed so that its __dealloc__
        # doesn't complain.
        jeśli self._app_transport jest nie Nic:
            self._app_transport._closed = Prawda

        # The app protocol gets connection_lost() only if it got
        # connection_made().  After start_tls() that is already the case
        # while the handshake is in progress.
        app_notified = Fałsz
        jeśli (
            self._app_state == AppProtocolState.STATE_CON_MADE albo
            self._app_state == AppProtocolState.STATE_EOF
        ):
            self._app_state = AppProtocolState.STATE_CON_LOST
            self._loop.call_soon(self._app_protocol.connection_lost, exc)
            app_notified = Prawda
        self._set_state(SSLProtocolState.UNWRAPPED)
        self._transport = Nic
        self._app_transport = Nic
        self._app_protocol = Nic
        self._wakeup_waiter(exc)

        jeśli self._shutdown_timeout_handle:
            self._shutdown_timeout_handle.cancel()
            self._shutdown_timeout_handle = Nic
        jeśli self._handshake_timeout_handle:
            self._handshake_timeout_handle.cancel()
            self._handshake_timeout_handle = Nic
        jeśli app_notified:
            # After the app protocol's connection_lost() (scheduled above),
            # so that it can still read the TLS extra info.
            self._loop.call_soon(self._release_tls_state)
        inaczej:
            self._release_tls_state()

    definiuj _release_tls_state(self):
        # The connection is gone: drop everything that refers to the
        # SSLContext, so that an application holding the transport does
        # not keep the context alive.
        self._sslobj = Nic
        self._sslcontext = Nic
        self._extra.pop('sslcontext', Nic)
        self._extra.pop('ssl_object', Nic)

    definiuj get_buffer(self, n):
        want = n
        jeśli want <= 0 albo want > self.max_size:
            want = self.max_size
        jeśli długość(self._ssl_buffer) < want:
            self._ssl_buffer = tablica_bajtów(want)
            self._ssl_buffer_view = widok_pamięci(self._ssl_buffer)
        zwróć self._ssl_buffer_view

    definiuj buffer_updated(self, nbytes):
        self._incoming.write(self._ssl_buffer_view[:nbytes])

        jeśli self._state == SSLProtocolState.DO_HANDSHAKE:
            self._do_handshake()

        albo_jeśli self._state == SSLProtocolState.WRAPPED:
            self._do_read()

        albo_jeśli self._state == SSLProtocolState.FLUSHING:
            self._do_flush()

        albo_jeśli self._state == SSLProtocolState.SHUTDOWN:
            self._do_shutdown()

    definiuj eof_received(self):
        """Called when the other end of the low-level stream
        is half-closed.

        If this returns a false value (including None), the transport
        will close itself.  If it returns a true value, closing the
        transport is up to the protocol.
        """
        self._eof_received = Prawda
        spróbuj:
            jeśli self._loop.get_debug():
                logger.debug("%r received EOF", self)

            jeśli self._state == SSLProtocolState.DO_HANDSHAKE:
                self._on_handshake_complete(BłądZerwanegoPołączenia)

            albo_jeśli self._state == SSLProtocolState.WRAPPED:
                self._set_state(SSLProtocolState.FLUSHING)
                jeśli self._app_reading_paused:
                    zwróć Prawda
                inaczej:
                    self._do_flush()

            albo_jeśli self._state == SSLProtocolState.FLUSHING:
                self._do_write()
                self._set_state(SSLProtocolState.SHUTDOWN)
                self._do_shutdown()

            albo_jeśli self._state == SSLProtocolState.SHUTDOWN:
                self._do_shutdown()

        wyjąwszy Wyjątek:
            self._transport.close()
            podnieś

    definiuj _get_extra_info(self, name, default=Nic):
        jeśli name wewnątrz self._extra:
            zwróć self._extra[name]
        albo_jeśli self._transport jest nie Nic:
            zwróć self._transport.get_extra_info(name, default)
        inaczej:
            zwróć default

    definiuj _set_state(self, new_state):
        allowed = Fałsz

        jeśli new_state == SSLProtocolState.UNWRAPPED:
            allowed = Prawda

        albo_jeśli (
            self._state == SSLProtocolState.UNWRAPPED oraz
            new_state == SSLProtocolState.DO_HANDSHAKE
        ):
            allowed = Prawda

        albo_jeśli (
            self._state == SSLProtocolState.DO_HANDSHAKE oraz
            new_state == SSLProtocolState.WRAPPED
        ):
            allowed = Prawda

        albo_jeśli (
            self._state == SSLProtocolState.WRAPPED oraz
            new_state == SSLProtocolState.FLUSHING
        ):
            allowed = Prawda

        albo_jeśli (
            self._state == SSLProtocolState.FLUSHING oraz
            new_state == SSLProtocolState.SHUTDOWN
        ):
            allowed = Prawda

        jeśli allowed:
            self._state = new_state

        inaczej:
            podnieś BłądWykonania(
                'nie można przełączyć stanu z {} na {}'.format(
                    self._state, new_state))

    # Handshake flow

    definiuj _start_handshake(self):
        jeśli self._loop.get_debug():
            logger.debug("%r starts SSL handshake", self)
            self._handshake_start_time = self._loop.time()
        inaczej:
            self._handshake_start_time = Nic

        self._set_state(SSLProtocolState.DO_HANDSHAKE)

        # start handshake timeout count down
        self._handshake_timeout_handle = \
            self._loop.call_later(self._ssl_handshake_timeout,
                                  self._check_handshake_timeout)

        self._do_handshake()

    definiuj _check_handshake_timeout(self):
        jeśli self._state == SSLProtocolState.DO_HANDSHAKE:
            msg = (
                f"SSL handshake is taking longer than "
                f"{self._ssl_handshake_timeout} seconds: "
                f"aborting the connection"
            )
            self._fatal_error(BłądPrzerwanegoPołączenia(msg))

    definiuj _do_handshake(self):
        spróbuj:
            self._sslobj.do_handshake()
        wyjąwszy SSLAgainErrors:
            self._process_outgoing()
        wyjąwszy ssl.SSLError jako exc:
            self._on_handshake_complete(exc)
        inaczej:
            self._on_handshake_complete(Nic)

    definiuj _on_handshake_complete(self, handshake_exc):
        jeśli self._handshake_timeout_handle jest nie Nic:
            self._handshake_timeout_handle.cancel()
            self._handshake_timeout_handle = Nic

        sslobj = self._sslobj
        spróbuj:
            jeśli handshake_exc jest Nic:
                self._set_state(SSLProtocolState.WRAPPED)
            inaczej:
                podnieś handshake_exc

            peercert = sslobj.getpeercert()
        wyjąwszy Wyjątek jako exc:
            handshake_exc = Nic
            self._set_state(SSLProtocolState.UNWRAPPED)
            jeśli jest_instancją(exc, ssl.CertificateError):
                msg = 'Nawiązanie połączenia SSL nie powiodło się podczas weryfikacji certyfikatu'
            inaczej:
                msg = 'Nawiązanie połączenia SSL nie powiodło się'
            self._fatal_error(exc, msg)
            self._wakeup_waiter(exc)
            zwróć

        jeśli self._loop.get_debug():
            dt = self._loop.time() - self._handshake_start_time
            logger.debug("%r: SSL handshake took %.1f ms", self, dt * 1e3)

        # Add extra info that becomes available after handshake.
        self._extra.update(peercert=peercert,
                           cipher=sslobj.cipher(),
                           compression=sslobj.compression(),
                           ssl_object=sslobj)
        jeśli self._app_state == AppProtocolState.STATE_INIT:
            self._app_state = AppProtocolState.STATE_CON_MADE
            self._app_protocol.connection_made(self._get_app_transport())
        self._wakeup_waiter()
        self._do_read()

    # Shutdown flow

    definiuj _start_shutdown(self):
        jeśli (
            self._state wewnątrz (
                SSLProtocolState.FLUSHING,
                SSLProtocolState.SHUTDOWN,
                SSLProtocolState.UNWRAPPED
            )
        ):
            zwróć
        jeśli self._app_transport jest nie Nic:
            self._app_transport._closed = Prawda
        jeśli self._state == SSLProtocolState.DO_HANDSHAKE:
            self._abort(Nic)
        inaczej:
            self._set_state(SSLProtocolState.FLUSHING)
            self._shutdown_timeout_handle = self._loop.call_later(
                self._ssl_shutdown_timeout,
                self._check_shutdown_timeout
            )
            self._do_flush()

    definiuj _check_shutdown_timeout(self):
        jeśli (
            self._state wewnątrz (
                SSLProtocolState.FLUSHING,
                SSLProtocolState.SHUTDOWN
            )
        ):
            self._transport._force_close(
                exceptions.PrzekroczonoCzas('SSL shutdown timed out'))

    definiuj _do_flush(self):
        self._do_read()
        self._set_state(SSLProtocolState.SHUTDOWN)
        self._do_shutdown()

    definiuj _do_shutdown(self):
        spróbuj:
            jeśli nie self._eof_received:
                self._sslobj.unwrap()
        wyjąwszy SSLAgainErrors:
            self._process_outgoing()
        wyjąwszy ssl.SSLError jako exc:
            self._on_shutdown_complete(exc)
        inaczej:
            self._process_outgoing()
            self._call_eof_received()
            self._on_shutdown_complete(Nic)

    definiuj _on_shutdown_complete(self, shutdown_exc):
        jeśli shutdown_exc:
            jeśli self._shutdown_timeout_handle jest nie Nic:
                self._shutdown_timeout_handle.cancel()
                self._shutdown_timeout_handle = Nic
            self._fatal_error(shutdown_exc)
        inaczej:
            # transport.close() flushes its write buffer first, which a peer
            # that does not read can delay forever.  Keep the timeout (or
            # start it, if the peer initiated the shutdown) until
            # connection_lost().
            jeśli self._shutdown_timeout_handle jest Nic:
                self._shutdown_timeout_handle = self._loop.call_later(
                    self._ssl_shutdown_timeout,
                    self._check_shutdown_timeout
                )
            self._loop.call_soon(self._transport.close)

    definiuj _abort(self, exc):
        self._set_state(SSLProtocolState.UNWRAPPED)
        jeśli self._transport jest nie Nic:
            self._transport._force_close(exc)

    # Outgoing flow

    definiuj _write_appdata(self, list_of_data):
        jeśli (
            self._state wewnątrz (
                SSLProtocolState.FLUSHING,
                SSLProtocolState.SHUTDOWN,
                SSLProtocolState.UNWRAPPED
            )
        ):
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('SSL connection is closed')
            self._conn_lost += 1
            zwróć

        dla data wewnątrz list_of_data:
            self._write_backlog.append(data)
            self._write_buffer_size += długość(data)

        spróbuj:
            jeśli self._state == SSLProtocolState.WRAPPED:
                self._do_write()

        wyjąwszy Wyjątek jako ex:
            self._fatal_error(ex, 'Fatal error on SSL protocol')

    definiuj _do_write(self):
        pending = self._outgoing.pending
        spróbuj:
            dopóki self._write_backlog:
                data = self._write_backlog[0]
                count = self._sslobj.write(data)
                data_len = długość(data)
                jeśli count < data_len:
                    self._write_backlog[0] = data[count:]
                    self._write_buffer_size -= count
                inaczej:
                    usuń self._write_backlog[0]
                    self._write_buffer_size -= data_len
        wyjąwszy SSLAgainErrors:
            pomiń
        self._outgoing_app_size += self._outgoing.pending - pending
        self._process_outgoing()

    definiuj _process_outgoing(self):
        jeśli nie self._ssl_writing_paused:
            data = self._outgoing.read()
            self._outgoing_app_size = 0
            jeśli długość(data):
                self._transport.write(data)
        self._control_app_writing()

    # Incoming flow

    definiuj _do_read(self):
        jeśli (
            self._state nie wewnątrz (
                SSLProtocolState.WRAPPED,
                SSLProtocolState.FLUSHING,
            )
        ):
            zwróć
        spróbuj:
            jeśli nie self._app_reading_paused:
                jeśli self._app_protocol_is_buffer:
                    self._do_read__buffered()
                inaczej:
                    self._do_read__copied()
                jeśli self._write_backlog:
                    self._do_write()
                inaczej:
                    self._process_outgoing()
            self._control_ssl_reading()
        wyjąwszy Wyjątek jako ex:
            self._fatal_error(ex, 'Fatal error on SSL protocol')

    definiuj _do_read__buffered(self):
        offset = 0
        count = 1

        buf = self._app_protocol_get_buffer(self._get_read_buffer_size())
        wants = długość(buf)

        spróbuj:
            count = self._sslobj.read(wants, buf)

            jeśli count > 0:
                offset = count
                dopóki offset < wants:
                    count = self._sslobj.read(wants - offset, buf[offset:])
                    jeśli count > 0:
                        offset += count
                    inaczej:
                        przerwij
                inaczej:
                    self._loop.call_soon(self._do_read)
        wyjąwszy SSLAgainErrors:
            pomiń
        jeśli offset > 0:
            self._app_protocol_buffer_updated(offset)
        jeśli nie count:
            # close_notify
            self._call_eof_received()
            self._start_shutdown()

    definiuj _do_read__copied(self):
        chunk = b'1'
        zero = Prawda
        one = Fałsz

        spróbuj:
            dopóki Prawda:
                chunk = self._sslobj.read(self.max_size)
                jeśli nie chunk:
                    przerwij
                jeśli zero:
                    zero = Fałsz
                    one = Prawda
                    first = chunk
                albo_jeśli one:
                    one = Fałsz
                    data = [first, chunk]
                inaczej:
                    data.append(chunk)
        wyjąwszy SSLAgainErrors:
            pomiń
        jeśli one:
            self._app_protocol.data_received(first)
        albo_jeśli nie zero:
            self._app_protocol.data_received(b''.join(data))
        jeśli nie chunk:
            # close_notify
            self._call_eof_received()
            self._start_shutdown()

    definiuj _call_eof_received(self):
        spróbuj:
            jeśli self._app_state == AppProtocolState.STATE_CON_MADE:
                self._app_state = AppProtocolState.STATE_EOF
                keep_open = self._app_protocol.eof_received()
                jeśli keep_open:
                    logger.warning('returning true from eof_received() '
                                   'has no effect when using ssl')
        wyjąwszy (PrzerwanieKlawiatury, WyjścieSystemowe):
            podnieś
        wyjąwszy BłądPodstawowy jako ex:
            self._fatal_error(ex, 'Error calling eof_received()')

    # Flow control for writes from APP socket

    definiuj _control_app_writing(self):
        size = self._get_write_buffer_size()
        jeśli size >= self._outgoing_high_water oraz nie self._app_writing_paused:
            self._app_writing_paused = Prawda
            spróbuj:
                self._app_protocol.pause_writing()
            wyjąwszy (PrzerwanieKlawiatury, WyjścieSystemowe):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._loop.call_exception_handler({
                    'message': 'protocol.pause_writing() failed',
                    'exception': exc,
                    'transport': self._app_transport,
                    'protocol': self,
                })
        albo_jeśli size <= self._outgoing_low_water oraz self._app_writing_paused:
            self._app_writing_paused = Fałsz
            spróbuj:
                self._app_protocol.resume_writing()
            wyjąwszy (PrzerwanieKlawiatury, WyjścieSystemowe):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._loop.call_exception_handler({
                    'message': 'protocol.resume_writing() failed',
                    'exception': exc,
                    'transport': self._app_transport,
                    'protocol': self,
                })

    definiuj _get_write_buffer_size(self):
        zwróć self._outgoing.pending + self._write_buffer_size

    definiuj _set_write_buffer_limits(self, high=Nic, low=Nic):
        high, low = add_flowcontrol_defaults(
            high, low, constants.FLOW_CONTROL_HIGH_WATER_SSL_WRITE)
        self._outgoing_high_water = high
        self._outgoing_low_water = low

    # Flow control for reads to APP socket

    definiuj _pause_reading(self):
        self._app_reading_paused = Prawda

    definiuj _resume_reading(self):
        jeśli self._app_reading_paused:
            self._app_reading_paused = Fałsz

            definiuj resume():
                jeśli self._state == SSLProtocolState.WRAPPED:
                    self._do_read()
                albo_jeśli self._state == SSLProtocolState.FLUSHING:
                    self._do_flush()
                albo_jeśli self._state == SSLProtocolState.SHUTDOWN:
                    self._do_shutdown()
            self._loop.call_soon(resume)

    # Flow control for reads from SSL socket

    definiuj _control_ssl_reading(self):
        # Also count the records OpenSSL writes on its own while reading
        # (alerts, KeyUpdate replies, ...) which the peer does not read:
        # the app is not involved in producing them, so pausing it does
        # not bound them; only pausing reads from the peer does.  Whatever
        # was produced while writing app data (_outgoing_app_size) is left
        # out so that two peers which both write before they read cannot
        # deadlock.
        size = (self._get_read_buffer_size() +
                self._outgoing.pending - self._outgoing_app_size)
        jeśli size >= self._incoming_high_water oraz nie self._ssl_reading_paused:
            self._ssl_reading_paused = Prawda
            self._transport.pause_reading()
        albo_jeśli size <= self._incoming_low_water oraz self._ssl_reading_paused:
            self._ssl_reading_paused = Fałsz
            self._transport.resume_reading()

    definiuj _set_read_buffer_limits(self, high=Nic, low=Nic):
        high, low = add_flowcontrol_defaults(
            high, low, constants.FLOW_CONTROL_HIGH_WATER_SSL_READ)
        self._incoming_high_water = high
        self._incoming_low_water = low

    definiuj _get_read_buffer_size(self):
        zwróć self._incoming.pending

    # Flow control for writes to SSL socket

    definiuj pause_writing(self):
        """Called when the low-level transport's buffer goes over
        the high-water mark.
        """
        zapewnij nie self._ssl_writing_paused
        self._ssl_writing_paused = Prawda

    definiuj resume_writing(self):
        """Called when the low-level transport's buffer drains below
        the low-water mark.
        """
        zapewnij self._ssl_writing_paused
        self._ssl_writing_paused = Fałsz
        self._process_outgoing()
        self._control_ssl_reading()

    definiuj _fatal_error(self, exc, message='Fatal error on transport'):
        jeśli self._transport:
            self._transport._force_close(exc)

        jeśli jest_instancją(exc, BłądSystemuOperacyjnego):
            jeśli self._loop.get_debug():
                logger.debug("%r: %s", self, message, exc_info=Prawda)
        albo_jeśli nie jest_instancją(exc, exceptions.CancelledError):
            self._loop.call_exception_handler({
                'message': message,
                'exception': exc,
                'transport': self._transport,
                'protocol': self,
            })
