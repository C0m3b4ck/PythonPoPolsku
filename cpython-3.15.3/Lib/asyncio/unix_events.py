"""Selector event loop for Unix with signal handling."""

importuj errno
importuj io
importuj itertools
importuj os
importuj selectors
importuj signal
importuj socket
importuj stat
importuj subprocess
importuj sys
importuj threading
importuj warnings

od . importuj base_events
od . importuj base_subprocess
od . importuj constants
od . importuj coroutines
od . importuj events
od . importuj exceptions
od . importuj futures
od . importuj selector_events
od . importuj tasks
od . importuj transports
od .log importuj logger


__all__ = (
    'SelectorEventLoop',
    'EventLoop',
)


jeśli sys.platform == 'win32':  # pragma: no cover
    podnieś BłądImportu('sygnały nie są w pełni obsługiwane na Windows')


definiuj _sighandler_noop(signum, frame):
    """Dummy signal handler."""
    pomiń


definiuj waitstatus_to_exitcode(status):
    spróbuj:
        zwróć os.waitstatus_to_exitcode(status)
    wyjąwszy BłądWartości:
        # The child exited, but we don't understand its status.
        # This shouldn't happen, but if it does, let's just
        # return that status; perhaps that helps debug it.
        zwróć status


klasa _UnixSelectorEventLoop(selector_events.BaseSelectorEventLoop):
    """Unix event loop.

    Adds signal handling and UNIX Domain Socket support to
    SelectorEventLoop.
    """

    definiuj __init__(self, selector=Nic):
        nadklasa().__init__(selector)
        self._signal_handlers = {}
        self._unix_server_sockets = {}
        jeśli can_use_pidfd():
            self._watcher = _PidfdChildWatcher()
        inaczej:
            self._watcher = _ThreadedChildWatcher()

    definiuj close(self):
        nadklasa().close()
        jeśli nie sys.is_finalizing():
            dla sig wewnątrz lista(self._signal_handlers):
                self.remove_signal_handler(sig)
        inaczej:
            jeśli self._signal_handlers:
                warnings.warn(f"Zamykanie pętli {self!r} na etapie wyłączania interpretera, pomijanie usuwania obsług sygnałów",
                              OstrzeżenieZasobów,
                              source=self)
                self._signal_handlers.clear()

    definiuj _process_self_data(self, data):
        dla signum wewnątrz data:
            jeśli nie signum:
                # ignore null bytes written by _write_to_self()
                kontynuuj
            self._handle_signal(signum)

    definiuj add_signal_handler(self, sig, callback, *args):
        """Add a handler for a signal.  UNIX only.

        Raise ValueError if the signal number is invalid or uncatchable.
        Raise RuntimeError if there is a problem setting up the handler.
        """
        jeśli (coroutines.iscoroutine(callback) albo
                coroutines._iscoroutinefunction(callback)):
            podnieś BłądTypu("korutyny nie można używać z add_signal_handler()")
        self._check_signal(sig)
        self._check_closed()
        spróbuj:
            # set_wakeup_fd() raises ValueError if this is not the
            # main thread.  By calling it early we ensure that an
            # event loop running in another thread cannot add a signal
            # handler.
            signal.set_wakeup_fd(self._csock.fileno())
        wyjąwszy (BłądWartości, BłądSystemuOperacyjnego) jako exc:
            podnieś BłądWykonania(tekst(exc))

        handle = events.Handle(callback, args, self, Nic)
        self._signal_handlers[sig] = handle

        spróbuj:
            # Register a dummy signal handler to ask Python to write the signal
            # number in the wakeup file descriptor. _process_self_data() will
            # read signal numbers from this file descriptor to handle signals.
            signal.signal(sig, _sighandler_noop)

            # Set SA_RESTART to limit EINTR occurrences.
            signal.siginterrupt(sig, Fałsz)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            usuń self._signal_handlers[sig]
            jeśli nie self._signal_handlers:
                spróbuj:
                    signal.set_wakeup_fd(-1)
                wyjąwszy (BłądWartości, BłądSystemuOperacyjnego) jako nexc:
                    logger.info('set_wakeup_fd(-1) failed: %s', nexc)

            jeśli exc.errno == errno.EINVAL:
                podnieś BłądWykonania(f'sygnału {sig} nie można przechwytywać')
            inaczej:
                podnieś

    definiuj _handle_signal(self, sig):
        """Internal helper that is the actual signal handler."""
        handle = self._signal_handlers.get(sig)
        jeśli handle jest Nic:
            zwróć  # Assume it's some race condition.
        jeśli handle._cancelled:
            self.remove_signal_handler(sig)  # Remove it properly.
        inaczej:
            self._add_callback_signalsafe(handle)

    definiuj remove_signal_handler(self, sig):
        """Remove a handler for a signal.  UNIX only.

        Return True if a signal handler was removed, False if not.
        """
        self._check_signal(sig)
        spróbuj:
            usuń self._signal_handlers[sig]
        wyjąwszy BłądKlucza:
            zwróć Fałsz

        jeśli sig == signal.SIGINT:
            handler = signal.default_int_handler
        inaczej:
            handler = signal.SIG_DFL

        spróbuj:
            signal.signal(sig, handler)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            jeśli exc.errno == errno.EINVAL:
                podnieś BłądWykonania(f'sygnału {sig} nie można przechwytywać')
            inaczej:
                podnieś

        jeśli nie self._signal_handlers:
            spróbuj:
                signal.set_wakeup_fd(-1)
            wyjąwszy (BłądWartości, BłądSystemuOperacyjnego) jako exc:
                logger.info('set_wakeup_fd(-1) failed: %s', exc)

        zwróć Prawda

    definiuj _check_signal(self, sig):
        """Internal helper to validate a signal.

        Raise ValueError if the signal number is invalid or uncatchable.
        Raise RuntimeError if there is a problem setting up the handler.
        """
        jeśli nie jest_instancją(sig, liczba_całkowita):
            podnieś BłądTypu(f'sig musi być liczbą całkowitą, nie {sig!r}')

        jeśli sig nie wewnątrz signal.valid_signals():
            podnieś BłądWartości(f'nieprawidłowy numer sygnału {sig}')

    definiuj _make_read_pipe_transport(self, pipe, protocol, waiter=Nic,
                                  extra=Nic):
        zwróć _UnixReadPipeTransport(self, pipe, protocol, waiter, extra)

    definiuj _make_write_pipe_transport(self, pipe, protocol, waiter=Nic,
                                   extra=Nic):
        zwróć _UnixWritePipeTransport(self, pipe, protocol, waiter, extra)

    asynchronicznie definiuj _make_subprocess_transport(self, protocol, args, shell,
                                         stdin, stdout, stderr, bufsize,
                                         extra=Nic, **kwargs):
        watcher = self._watcher
        waiter = self.create_future()
        transp = _UnixSubprocessTransport(self, protocol, args, shell,
                                        stdin, stdout, stderr, bufsize,
                                        waiter=waiter, extra=extra,
                                        **kwargs)
        watcher.add_child_handler(transp.get_pid(),
                                self._child_watcher_callback, transp)
        spróbuj:
            czekaj waiter
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy:
            transp.close()
            czekaj tasks.shield(transp._wait())
            podnieś

        zwróć transp

    definiuj _child_watcher_callback(self, pid, returncode, transp):
        transp._process_exited(returncode)

    asynchronicznie definiuj create_unix_connection(
            self, protocol_factory, path=Nic, *,
            ssl=Nic, sock=Nic,
            server_hostname=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic):
        zapewnij server_hostname jest Nic albo jest_instancją(server_hostname, tekst)
        jeśli ssl:
            jeśli server_hostname jest Nic:
                podnieś BłądWartości(
                    'należy przekazać server_hostname przy używaniu ssl')
        inaczej:
            jeśli server_hostname jest nie Nic:
                podnieś BłądWartości('server_hostname ma znaczenie tylko z ssl')
            jeśli ssl_handshake_timeout jest nie Nic:
                podnieś BłądWartości(
                    'ssl_handshake_timeout ma znaczenie tylko z ssl')
            jeśli ssl_shutdown_timeout jest nie Nic:
                podnieś BłądWartości(
                    'ssl_shutdown_timeout ma znaczenie tylko z ssl')

        jeśli path jest nie Nic:
            jeśli sock jest nie Nic:
                podnieś BłądWartości(
                    'nie można określić path i sock jednocześnie')

            path = os.fspath(path)
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM, 0)
            spróbuj:
                sock.setblocking(Fałsz)
                czekaj self.sock_connect(sock, path)
            wyjąwszy:
                sock.close()
                podnieś

        inaczej:
            jeśli sock jest Nic:
                podnieś BłądWartości('nie określono path ani sock')
            jeśli (sock.family != socket.AF_UNIX albo
                    sock.type != socket.SOCK_STREAM):
                podnieś BłądWartości(
                    f'Oczekiwano gniazda strumieniowego domeny UNIX, otrzymano {sock!r}')
            sock.setblocking(Fałsz)

        transport, protocol = czekaj self._create_connection_transport(
            sock, protocol_factory, ssl, server_hostname,
            ssl_handshake_timeout=ssl_handshake_timeout,
            ssl_shutdown_timeout=ssl_shutdown_timeout)
        zwróć transport, protocol

    asynchronicznie definiuj create_unix_server(
            self, protocol_factory, path=Nic, *,
            sock=Nic, backlog=100, ssl=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            start_serving=Prawda, cleanup_socket=Prawda):
        jeśli jest_instancją(ssl, logiczna):
            podnieś BłądTypu('argument ssl musi być SSLContext lub None')

        jeśli ssl_handshake_timeout jest nie Nic oraz nie ssl:
            podnieś BłądWartości(
                'ssl_handshake_timeout ma znaczenie tylko z ssl')

        jeśli ssl_shutdown_timeout jest nie Nic oraz nie ssl:
            podnieś BłądWartości(
                'ssl_shutdown_timeout ma znaczenie tylko z ssl')

        jeśli path jest nie Nic:
            jeśli sock jest nie Nic:
                podnieś BłądWartości(
                    'nie można określić path i sock jednocześnie')

            path = os.fspath(path)
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)

            # Check for abstract socket. `str` and `bytes` paths are supported.
            jeśli path[0] nie wewnątrz (0, '\x00'):
                spróbuj:
                    jeśli stat.S_ISSOCK(os.stat(path).st_mode):
                        os.remove(path)
                wyjąwszy NieZnalezionoPliku:
                    pomiń
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    # Directory may have permissions only to create socket.
                    logger.error('Unable to check or remove stale UNIX socket '
                                 '%r: %r', path, err)

            spróbuj:
                sock.bind(path)
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                sock.close()
                jeśli exc.errno == errno.EADDRINUSE:
                    # Let's improve the error message by adding
                    # with what exact address it occurs.
                    msg = f'Address {path!r} is already in use'
                    podnieś BłądSystemuOperacyjnego(errno.EADDRINUSE, msg) od Nic
                inaczej:
                    podnieś
            wyjąwszy:
                sock.close()
                podnieś
        inaczej:
            jeśli sock jest Nic:
                podnieś BłądWartości(
                    'nie określono path oraz nie podano sock')

            jeśli (sock.family != socket.AF_UNIX albo
                    sock.type != socket.SOCK_STREAM):
                podnieś BłądWartości(
                    f'Oczekiwano gniazda strumieniowego domeny UNIX, otrzymano {sock!r}')

        jeśli cleanup_socket:
            path = sock.getsockname()
            # Check for abstract socket. `str` and `bytes` paths are supported.
            jeśli path[0] nie wewnątrz (0, '\x00'):
                spróbuj:
                    self._unix_server_sockets[sock] = os.stat(path).st_ino
                wyjąwszy NieZnalezionoPliku:
                    pomiń

        sock.setblocking(Fałsz)
        server = base_events.Server(self, [sock], protocol_factory,
                                    ssl, backlog, ssl_handshake_timeout,
                                    ssl_shutdown_timeout)
        jeśli start_serving:
            server._start_serving()
            # Skip one loop iteration so that all 'loop.add_reader'
            # go through.
            czekaj tasks.sleep(0)

        zwróć server

    asynchronicznie definiuj _sock_sendfile_native(self, sock, file, offset, count):
        spróbuj:
            os.sendfile
        wyjąwszy BłądAtrybutu:
            podnieś exceptions.SendfileNotAvailableError(
                "os.sendfile() nie jest dostępny")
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

        fut = self.create_future()
        self._sock_sendfile_native_impl(fut, Nic, sock, fileno,
                                        offset, count, blocksize, 0)
        zwróć czekaj fut

    definiuj _sock_sendfile_native_impl(self, fut, registered_fd, sock, fileno,
                                   offset, count, blocksize, total_sent):
        fd = sock.fileno()
        jeśli registered_fd jest nie Nic:
            # Remove the callback early.  It should be rare that the
            # selector says the fd is ready but the call still returns
            # EAGAIN, and I am willing to take a hit in that case in
            # order to simplify the common case.
            self.remove_writer(registered_fd)
        jeśli fut.cancelled():
            self._sock_sendfile_update_filepos(fileno, offset)
            zwróć
        jeśli count:
            blocksize = count - total_sent
            jeśli blocksize <= 0:
                self._sock_sendfile_update_filepos(fileno, offset)
                fut.set_result(total_sent)
                zwróć

        # On 32-bit architectures truncate to 1GiB to avoid OverflowError
        blocksize = minimum(blocksize, sys.maxsize//2 + 1)

        spróbuj:
            sent = os.sendfile(fd, fileno, offset, blocksize)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            jeśli registered_fd jest Nic:
                self._sock_add_cancellation_callback(fut, sock)
            self.add_writer(fd, self._sock_sendfile_native_impl, fut,
                            fd, sock, fileno,
                            offset, count, blocksize, total_sent)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            jeśli (registered_fd jest nie Nic oraz
                    exc.errno == errno.ENOTCONN oraz
                    rodzaj(exc) jest nie BłądPołączenia):
                # If we have an ENOTCONN and this isn't a first call to
                # sendfile(), i.e. the connection was closed in the middle
                # of the operation, normalize the error to ConnectionError
                # to make it consistent across all Posix systems.
                new_exc = BłądPołączenia(
                    "socket is not connected", errno.ENOTCONN)
                new_exc.__cause__ = exc
                exc = new_exc
            jeśli total_sent == 0:
                # We can get here for different reasons, the main
                # one being 'file' is not a regular mmap(2)-like
                # file, in which case we'll fall back on using
                # plain send().
                err = exceptions.SendfileNotAvailableError(
                    "os.sendfile call failed")
                self._sock_sendfile_update_filepos(fileno, offset)
                fut.set_exception(err)
            inaczej:
                self._sock_sendfile_update_filepos(fileno, offset)
                fut.set_exception(exc)
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._sock_sendfile_update_filepos(fileno, offset)
            fut.set_exception(exc)
        inaczej:
            jeśli sent == 0:
                # EOF
                self._sock_sendfile_update_filepos(fileno, offset)
                fut.set_result(total_sent)
            inaczej:
                offset += sent
                total_sent += sent
                jeśli registered_fd jest Nic:
                    self._sock_add_cancellation_callback(fut, sock)
                self.add_writer(fd, self._sock_sendfile_native_impl, fut,
                                fd, sock, fileno,
                                offset, count, blocksize, total_sent)

    definiuj _sock_sendfile_update_filepos(self, fileno, offset):
        # After this helper runs, the source fd's lseek pointer is at offset."
        os.lseek(fileno, offset, os.SEEK_SET)

    definiuj _sock_add_cancellation_callback(self, fut, sock):
        definiuj cb(fut):
            jeśli fut.cancelled():
                fd = sock.fileno()
                jeśli fd != -1:
                    self.remove_writer(fd)
        fut.add_done_callback(cb)

    definiuj _stop_serving(self, sock):
        # Is this a unix socket that needs cleanup?
        jeśli sock wewnątrz self._unix_server_sockets:
            path = sock.getsockname()
        inaczej:
            path = Nic

        nadklasa()._stop_serving(sock)

        jeśli path jest nie Nic:
            prev_ino = self._unix_server_sockets[sock]
            usuń self._unix_server_sockets[sock]
            spróbuj:
                jeśli os.stat(path).st_ino == prev_ino:
                    os.unlink(path)
            wyjąwszy NieZnalezionoPliku:
                pomiń
            wyjąwszy BłądSystemuOperacyjnego jako err:
                logger.error('Unable to clean up listening UNIX socket '
                             '%r: %r', path, err)


klasa _UnixReadPipeTransport(transports.ReadTransport):

    max_size = 256 * 1024  # max bytes we read in one event loop iteration

    definiuj __init__(self, loop, pipe, protocol, waiter=Nic, extra=Nic):
        nadklasa().__init__(extra)
        self._extra['pipe'] = pipe
        self._loop = loop
        self._pipe = pipe
        self._fileno = pipe.fileno()
        self._protocol = protocol
        self._closing = Fałsz
        self._paused = Fałsz

        mode = os.fstat(self._fileno).st_mode
        jeśli nie (stat.S_ISFIFO(mode) albo
                stat.S_ISSOCK(mode) albo
                stat.S_ISCHR(mode)):
            self._pipe = Nic
            self._fileno = Nic
            self._protocol = Nic
            podnieś BłądWartości("transport potokowy jest wyłącznie dla potoków/gniazd.")

        os.set_blocking(self._fileno, Fałsz)

        self._loop.call_soon(self._protocol.connection_made, self)
        # only start reading when connection_made() has been called
        self._loop.call_soon(self._add_reader,
                             self._fileno, self._read_ready)
        jeśli waiter jest nie Nic:
            # only wake up the waiter when connection_made() has been called
            self._loop.call_soon(futures._set_result_unless_cancelled,
                                 waiter, Nic)

    definiuj _add_reader(self, fd, callback):
        jeśli nie self.is_reading():
            zwróć
        self._loop._add_reader(fd, callback)

    definiuj is_reading(self):
        zwróć nie self._paused oraz nie self._closing

    definiuj __repr__(self):
        info = [self.__class__.__name__]
        jeśli self._pipe jest Nic:
            info.append('closed')
        albo_jeśli self._closing:
            info.append('closing')
        info.append(f'fd={self._fileno}')
        selector = pobierz_atrybut(self._loop, '_selector', Nic)
        jeśli self._pipe jest nie Nic oraz selector jest nie Nic:
            polling = selector_events._test_selector_event(
                selector, self._fileno, selectors.EVENT_READ)
            jeśli polling:
                info.append('polling')
            inaczej:
                info.append('idle')
        albo_jeśli self._pipe jest nie Nic:
            info.append('open')
        inaczej:
            info.append('closed')
        zwróć '<{}>'.format(' '.join(info))

    definiuj _read_ready(self):
        spróbuj:
            data = os.read(self._fileno, self.max_size)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            self._fatal_error(exc, 'Fatal read error on pipe transport')
        inaczej:
            jeśli data:
                self._protocol.data_received(data)
            inaczej:
                jeśli self._loop.get_debug():
                    logger.info("%r was closed by peer", self)
                self._closing = Prawda
                self._loop._remove_reader(self._fileno)
                self._loop.call_soon(self._protocol.eof_received)
                self._loop.call_soon(self._call_connection_lost, Nic)

    definiuj pause_reading(self):
        jeśli nie self.is_reading():
            zwróć
        self._paused = Prawda
        self._loop._remove_reader(self._fileno)
        jeśli self._loop.get_debug():
            logger.debug("%r pauses reading", self)

    definiuj resume_reading(self):
        jeśli self._closing albo nie self._paused:
            zwróć
        self._paused = Fałsz
        self._loop._add_reader(self._fileno, self._read_ready)
        jeśli self._loop.get_debug():
            logger.debug("%r resumes reading", self)

    definiuj set_protocol(self, protocol):
        self._protocol = protocol

    definiuj get_protocol(self):
        zwróć self._protocol

    definiuj is_closing(self):
        zwróć self._closing

    definiuj close(self):
        jeśli nie self._closing:
            self._close(Nic)

    definiuj __del__(self, _warn=warnings.warn):
        jeśli self._pipe jest nie Nic:
            _warn(f"unclosed transport {self!r}", OstrzeżenieZasobów, source=self)
            self._pipe.close()

    definiuj _fatal_error(self, exc, message='Fatal error on pipe transport'):
        # should be called by exception handler only
        jeśli (jest_instancją(exc, BłądSystemuOperacyjnego) oraz exc.errno == errno.EIO):
            jeśli self._loop.get_debug():
                logger.debug("%r: %s", self, message, exc_info=Prawda)
        inaczej:
            self._loop.call_exception_handler({
                'message': message,
                'exception': exc,
                'transport': self,
                'protocol': self._protocol,
            })
        self._close(exc)

    definiuj _close(self, exc):
        self._closing = Prawda
        self._loop._remove_reader(self._fileno)
        self._loop.call_soon(self._call_connection_lost, exc)

    definiuj _call_connection_lost(self, exc):
        spróbuj:
            self._protocol.connection_lost(exc)
        w_końcu:
            self._pipe.close()
            self._pipe = Nic
            self._protocol = Nic
            self._loop = Nic


klasa _UnixWritePipeTransport(transports._FlowControlMixin,
                              transports.WriteTransport):

    definiuj __init__(self, loop, pipe, protocol, waiter=Nic, extra=Nic):
        nadklasa().__init__(extra, loop)
        self._extra['pipe'] = pipe
        self._pipe = pipe
        self._fileno = pipe.fileno()
        self._protocol = protocol
        self._buffer = tablica_bajtów()
        self._conn_lost = 0
        self._closing = Fałsz  # Set when close() or write_eof() called.

        pipe_stat = os.fstat(self._fileno)
        mode = pipe_stat.st_mode
        is_char = stat.S_ISCHR(mode)
        is_fifo = stat.S_ISFIFO(mode)
        is_socket = stat.S_ISSOCK(mode)
        jeśli nie (is_char albo is_fifo albo is_socket):
            self._pipe = Nic
            self._fileno = Nic
            self._protocol = Nic
            podnieś BłądWartości("transport potokowy jest tylko dla potoków, gniazd i urządzeń znakowych")

        os.set_blocking(self._fileno, Fałsz)
        self._loop.call_soon(self._protocol.connection_made, self)

        # On AIX, the reader trick (to be notified when the read end of the
        # socket is closed) only works for sockets. On other platforms it
        # works for pipes and sockets. (Exception: OS X 10.4?  Issue #19294.)
        # On macOS and Solaris, the trick misfires for named FIFOs (but not for
        # pipes created with os.pipe(), which have st_nlink == 0): the write
        # end polls as readable whenever unread data sits in the FIFO, and no
        # event is delivered when the read end is closed, so it can only
        # ever report a false disconnection (gh-145030). The same XNU
        # behaviour applies on iOS/tvOS/watchOS (sys.platform is not
        # "darwin" there).
        is_named_fifo_without_close_event = (
            sys.platform wewnątrz {"darwin", "ios", "tvos", "watchos", "sunos5"}
            oraz is_fifo oraz pipe_stat.st_nlink > 0)
        jeśli is_socket albo (is_fifo
                         oraz nie sys.platform.startswith("aix")
                         oraz nie is_named_fifo_without_close_event):
            # only start reading when connection_made() has been called
            self._loop.call_soon(self._loop._add_reader,
                                 self._fileno, self._read_ready)

        jeśli waiter jest nie Nic:
            # only wake up the waiter when connection_made() has been called
            self._loop.call_soon(futures._set_result_unless_cancelled,
                                 waiter, Nic)

    definiuj __repr__(self):
        info = [self.__class__.__name__]
        jeśli self._pipe jest Nic:
            info.append('closed')
        albo_jeśli self._closing:
            info.append('closing')
        info.append(f'fd={self._fileno}')
        selector = pobierz_atrybut(self._loop, '_selector', Nic)
        jeśli self._pipe jest nie Nic oraz selector jest nie Nic:
            polling = selector_events._test_selector_event(
                selector, self._fileno, selectors.EVENT_WRITE)
            jeśli polling:
                info.append('polling')
            inaczej:
                info.append('idle')

            bufsize = self.get_write_buffer_size()
            info.append(f'bufsize={bufsize}')
        albo_jeśli self._pipe jest nie Nic:
            info.append('open')
        inaczej:
            info.append('closed')
        zwróć '<{}>'.format(' '.join(info))

    definiuj get_write_buffer_size(self):
        zwróć długość(self._buffer)

    definiuj _read_ready(self):
        # Pipe was closed by peer.
        jeśli self._loop.get_debug():
            logger.info("%r was closed by peer", self)
        jeśli self._buffer:
            self._close(BłądPrzerwanegoPotoku())
        inaczej:
            self._close()

    definiuj write(self, data):
        zapewnij jest_instancją(data, (bajty, tablica_bajtów, widok_pamięci)), reprezentacja(data)
        jeśli jest_instancją(data, tablica_bajtów):
            data = widok_pamięci(data)
        jeśli nie data:
            zwróć

        jeśli self._conn_lost albo self._closing:
            jeśli self._conn_lost >= constants.LOG_THRESHOLD_FOR_CONNLOST_WRITES:
                logger.warning('pipe closed by peer or '
                               'os.write(pipe, data) raised exception.')
            self._conn_lost += 1
            zwróć

        jeśli nie self._buffer:
            # Attempt to send it right away first.
            spróbuj:
                n = os.write(self._fileno, data)
            wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
                n = 0
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                self._conn_lost += 1
                self._fatal_error(exc, 'Fatal write error on pipe transport')
                zwróć
            jeśli n == długość(data):
                zwróć
            albo_jeśli n > 0:
                data = widok_pamięci(data)[n:]
            self._loop._add_writer(self._fileno, self._write_ready)

        self._buffer += data
        self._maybe_pause_protocol()

    definiuj _write_ready(self):
        zapewnij self._buffer, 'Data should not be empty'

        spróbuj:
            n = os.write(self._fileno, self._buffer)
        wyjąwszy (BłądBlokującegoWejściaWyjścia, BłądPrzerwania):
            pomiń
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            self._buffer.clear()
            self._conn_lost += 1
            # Remove writer here, _fatal_error() doesn't it
            # because _buffer is empty.
            self._loop._remove_writer(self._fileno)
            self._fatal_error(exc, 'Fatal write error on pipe transport')
        inaczej:
            jeśli n == długość(self._buffer):
                self._buffer.clear()
                self._loop._remove_writer(self._fileno)
                self._maybe_resume_protocol()  # May append to buffer.
                jeśli self._closing:
                    self._loop._remove_reader(self._fileno)
                    self._call_connection_lost(Nic)
                zwróć
            albo_jeśli n > 0:
                usuń self._buffer[:n]

    definiuj can_write_eof(self):
        zwróć Prawda

    definiuj write_eof(self):
        jeśli self._closing:
            zwróć
        zapewnij self._pipe
        self._closing = Prawda
        jeśli nie self._buffer:
            self._loop._remove_reader(self._fileno)
            self._loop.call_soon(self._call_connection_lost, Nic)

    definiuj set_protocol(self, protocol):
        self._protocol = protocol

    definiuj get_protocol(self):
        zwróć self._protocol

    definiuj is_closing(self):
        zwróć self._closing

    definiuj close(self):
        jeśli self._pipe jest nie Nic oraz nie self._closing:
            # write_eof is all what we needed to close the write pipe
            self.write_eof()

    definiuj __del__(self, _warn=warnings.warn):
        jeśli self._pipe jest nie Nic:
            _warn(f"unclosed transport {self!r}", OstrzeżenieZasobów, source=self)
            self._pipe.close()

    definiuj abort(self):
        self._close(Nic)

    definiuj _fatal_error(self, exc, message='Fatal error on pipe transport'):
        # should be called by exception handler only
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
        self._close(exc)

    definiuj _close(self, exc=Nic):
        self._closing = Prawda
        jeśli self._buffer:
            self._loop._remove_writer(self._fileno)
        self._buffer.clear()
        self._loop._remove_reader(self._fileno)
        self._loop.call_soon(self._call_connection_lost, exc)

    definiuj _call_connection_lost(self, exc):
        spróbuj:
            self._protocol.connection_lost(exc)
        w_końcu:
            self._pipe.close()
            self._pipe = Nic
            self._protocol = Nic
            self._loop = Nic


klasa _UnixSubprocessTransport(base_subprocess.BaseSubprocessTransport):

    definiuj _start(self, args, shell, stdin, stdout, stderr, bufsize, **kwargs):
        stdin_w = Nic
        jeśli stdin == subprocess.PIPE oraz sys.platform.startswith('aix'):
            # Use a socket pair for stdin on AIX, since it does not
            # support selecting read events on the write end of a
            # socket (which we use in order to detect closing of the
            # other end).
            stdin, stdin_w = socket.socketpair()
        spróbuj:
            self._proc = subprocess.Popen(
                args, shell=shell, stdin=stdin, stdout=stdout, stderr=stderr,
                universal_newlines=Fałsz, bufsize=bufsize, **kwargs)
            jeśli stdin_w jest nie Nic:
                stdin.close()
                self._proc.stdin = otwórz(stdin_w.detach(), 'wb', buffering=bufsize)
                stdin_w = Nic
        w_końcu:
            jeśli stdin_w jest nie Nic:
                stdin.close()
                stdin_w.close()


klasa _PidfdChildWatcher:
    """Child watcher implementation using Linux's pid file descriptors.

    This child watcher polls process file descriptors (pidfds) to await child
    process termination. In some respects, PidfdChildWatcher is a "Goldilocks"
    child watcher implementation. It doesn't require signals or threads, doesn't
    interfere with any processes launched outside the event loop, and scales
    linearly with the number of subprocesses launched by the event loop. The
    main disadvantage is that pidfds are specific to Linux, and only work on
    recent (5.3+) kernels.
    """

    definiuj add_child_handler(self, pid, callback, *args):
        loop = events.get_running_loop()
        pidfd = os.pidfd_open(pid)
        loop._add_reader(pidfd, self._do_wait, pid, pidfd, callback, args)

    definiuj _do_wait(self, pid, pidfd, callback, args):
        loop = events.get_running_loop()
        loop._remove_reader(pidfd)
        spróbuj:
            _, status = os.waitpid(pid, 0)
        wyjąwszy BłądProcesuPotomnego:
            # The child process is already reaped
            # (may happen if waitpid() is called elsewhere).
            returncode = 255
            logger.warning(
                "child process pid %d exit status already read: "
                " will report returncode 255",
                pid)
        inaczej:
            returncode = waitstatus_to_exitcode(status)
        w_końcu:
            os.close(pidfd)
        callback(pid, returncode, *args)

klasa _ThreadedChildWatcher:
    """Threaded child watcher implementation.

    The watcher uses a thread per process
    for waiting for the process finish.

    It doesn't require subscription on POSIX signal
    but a thread creation is not free.

    The watcher has O(1) complexity, its performance doesn't depend
    on amount of spawn processes.
    """

    definiuj __init__(self):
        self._pid_counter = itertools.count(0)
        self._threads = {}

    definiuj __del__(self, _warn=warnings.warn):
        threads = [thread dla thread wewnątrz lista(self._threads.values())
                   jeśli thread.is_alive()]
        jeśli threads:
            _warn(f"{self.__class__} has registered but not finished child processes",
                  OstrzeżenieZasobów,
                  source=self)

    definiuj add_child_handler(self, pid, callback, *args):
        loop = events.get_running_loop()
        thread = threading.Thread(target=self._do_waitpid,
                                  name=f"asyncio-waitpid-{następny(self._pid_counter)}",
                                  args=(loop, pid, callback, args),
                                  daemon=Prawda)
        self._threads[pid] = thread
        thread.start()

    definiuj _do_waitpid(self, loop, expected_pid, callback, args):
        zapewnij expected_pid > 0

        jeśli ma_atrybut(os, 'waitid'):
            # Wait for the child process using waitid() on platforms which support it.
            # WNOWAIT is used to avoid reaping the child process, allowing the event loop to
            # reap the child process with waitpid() later in event loop thread.
            # This makes the reaping of the child and notification of the return code
            # atomic with respect to the event loop thread.
            spróbuj:
                dopóki Prawda:
                    res = os.waitid(os.P_PID, expected_pid, os.WEXITED | os.WNOWAIT)
                    # On macOS, waitid() with WEXITED incorrectly returns stopped
                    # child processes (si_code == CLD_STOPPED). Consume the stop
                    # notification so we wait for actual process termination.
                    jeśli res.si_code == os.CLD_STOPPED:
                        os.waitid(os.P_PID, expected_pid, os.WSTOPPED | os.WNOHANG)
                        kontynuuj
                    przerwij
            wyjąwszy BłądProcesuPotomnego:
                # The child process is already reaped
                pomiń
            jeśli loop.is_closed():
                # loop is already closed, reap the zombie here so that it is not leaked.
                pid, _ = self._reap(loop, expected_pid)
                logger.warning("Loop %r that handles pid %r is closed",
                               loop, pid)
            inaczej:
                spróbuj:
                    loop.call_soon_threadsafe(
                        self._reap_and_notify, loop, expected_pid,
                        callback, args)
                wyjąwszy BłądWykonania:
                    # The event loop was closed concurrently.
                    pid, _ = self._reap(loop, expected_pid)
                    logger.warning("Loop %r that handles pid %r is closed",
                                   loop, pid)
        inaczej:
            # Fallback for platforms that don't support waitid(): we have to
            # reap the child here, which is racy with respect to send_signal()
            pid, returncode = self._reap(loop, expected_pid)
            jeśli loop.is_closed():
                logger.warning("Loop %r that handles pid %r is closed",
                               loop, pid)
            inaczej:
                loop.call_soon_threadsafe(callback, pid, returncode, *args)

        self._threads.pop(expected_pid)

    definiuj _reap_and_notify(self, loop, expected_pid, callback, args):
        pid, returncode = self._reap(loop, expected_pid)
        callback(pid, returncode, *args)

    definiuj _reap(self, loop, expected_pid):
        spróbuj:
            pid, status = os.waitpid(expected_pid, 0)
        wyjąwszy BłądProcesuPotomnego:
            # The child process is already reaped
            # (may happen if waitpid() is called elsewhere).
            pid = expected_pid
            returncode = 255
            logger.warning(
                "Unknown child process pid %d, will report returncode 255",
                pid)
        inaczej:
            returncode = waitstatus_to_exitcode(status)
            jeśli loop.get_debug():
                logger.debug('process %s exited with returncode %s',
                             expected_pid, returncode)
        zwróć pid, returncode

definiuj can_use_pidfd():
    jeśli nie ma_atrybut(os, 'pidfd_open'):
        zwróć Fałsz
    spróbuj:
        pid = os.getpid()
        os.close(os.pidfd_open(pid, 0))
    wyjąwszy BłądSystemuOperacyjnego:
        # blocked by security policy like SECCOMP
        zwróć Fałsz
    zwróć Prawda


klasa _UnixDefaultEventLoopPolicy(events._BaseDefaultEventLoopPolicy):
    """UNIX event loop policy"""
    _loop_factory = _UnixSelectorEventLoop


SelectorEventLoop = _UnixSelectorEventLoop
_DefaultEventLoopPolicy = _UnixDefaultEventLoopPolicy
EventLoop = SelectorEventLoop
