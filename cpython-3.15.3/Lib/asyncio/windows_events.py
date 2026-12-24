"""Selector and proactor event loops for Windows."""

importuj sys

jeśli sys.platform != 'win32':  # pragma: no cover
    podnieś BłądImportu('tylko win32')

importuj _overlapped
importuj _winapi
importuj errno
importuj math
importuj msvcrt
importuj socket
importuj struct
importuj time
importuj weakref

od . importuj events
od . importuj base_subprocess
od . importuj futures
od . importuj exceptions
od . importuj proactor_events
od . importuj selector_events
od . importuj tasks
od . importuj windows_utils
od .log importuj logger


__all__ = (
    'SelectorEventLoop', 'ProactorEventLoop', 'IocpProactor',
    '_DefaultEventLoopPolicy', '_WindowsSelectorEventLoopPolicy',
    '_WindowsProactorEventLoopPolicy', 'EventLoop',
)


NULL = _winapi.NULL
INFINITE = _winapi.INFINITE
ERROR_CONNECTION_REFUSED = 1225
ERROR_CONNECTION_ABORTED = 1236

# Initial delay in seconds for connect_pipe() before retrying to connect
CONNECT_PIPE_INIT_DELAY = 0.001

# Maximum delay in seconds for connect_pipe() before retrying to connect
CONNECT_PIPE_MAX_DELAY = 0.100


klasa _OverlappedFuture(futures.Future):
    """Subclass of Future which represents an overlapped operation.

    Cancelling it will immediately cancel the overlapped operation.
    """

    definiuj __init__(self, ov, *, loop=Nic):
        nadklasa().__init__(loop=loop)
        jeśli self._source_traceback:
            usuń self._source_traceback[-1]
        self._ov = ov

    definiuj _repr_info(self):
        info = nadklasa()._repr_info()
        jeśli self._ov jest nie Nic:
            state = 'pending' jeśli self._ov.pending inaczej 'completed'
            info.insert(1, f'overlapped=<{state}, {self._ov.address:#x}>')
        zwróć info

    definiuj _cancel_overlapped(self):
        jeśli self._ov jest Nic:
            zwróć
        spróbuj:
            self._ov.cancel()
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            context = {
                'message': 'Cancelling an overlapped future failed',
                'exception': exc,
                'future': self,
            }
            jeśli self._source_traceback:
                context['source_traceback'] = self._source_traceback
            self._loop.call_exception_handler(context)
        self._ov = Nic

    definiuj cancel(self, msg=Nic):
        self._cancel_overlapped()
        zwróć nadklasa().cancel(msg=msg)

    definiuj set_exception(self, exception):
        nadklasa().set_exception(exception)
        self._cancel_overlapped()

    definiuj set_result(self, result):
        nadklasa().set_result(result)
        self._ov = Nic


klasa _BaseWaitHandleFuture(futures.Future):
    """Subclass of Future which represents a wait handle."""

    definiuj __init__(self, ov, handle, wait_handle, *, loop=Nic):
        nadklasa().__init__(loop=loop)
        jeśli self._source_traceback:
            usuń self._source_traceback[-1]
        # Keep a reference to the Overlapped object to keep it alive until the
        # wait is unregistered
        self._ov = ov
        self._handle = handle
        self._wait_handle = wait_handle

        # Should we call UnregisterWaitEx() if the wait completes
        # or is cancelled?
        self._registered = Prawda

    definiuj _poll(self):
        # non-blocking wait: use a timeout of 0 millisecond
        zwróć (_winapi.WaitForSingleObject(self._handle, 0) ==
                _winapi.WAIT_OBJECT_0)

    definiuj _repr_info(self):
        info = nadklasa()._repr_info()
        info.append(f'handle={self._handle:#x}')
        jeśli self._handle jest nie Nic:
            state = 'signaled' jeśli self._poll() inaczej 'waiting'
            info.append(state)
        jeśli self._wait_handle jest nie Nic:
            info.append(f'wait_handle={self._wait_handle:#x}')
        zwróć info

    definiuj _unregister_wait_cb(self, fut):
        # The wait was unregistered: it's not safe to destroy the Overlapped
        # object
        self._ov = Nic

    definiuj _unregister_wait(self):
        jeśli nie self._registered:
            zwróć
        self._registered = Fałsz

        wait_handle = self._wait_handle
        self._wait_handle = Nic
        spróbuj:
            _overlapped.UnregisterWait(wait_handle)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            jeśli exc.winerror != _overlapped.ERROR_IO_PENDING:
                context = {
                    'message': 'Failed to unregister the wait handle',
                    'exception': exc,
                    'future': self,
                }
                jeśli self._source_traceback:
                    context['source_traceback'] = self._source_traceback
                self._loop.call_exception_handler(context)
                zwróć
            # ERROR_IO_PENDING means that the unregister is pending

        self._unregister_wait_cb(Nic)

    definiuj cancel(self, msg=Nic):
        self._unregister_wait()
        zwróć nadklasa().cancel(msg=msg)

    definiuj set_exception(self, exception):
        self._unregister_wait()
        nadklasa().set_exception(exception)

    definiuj set_result(self, result):
        self._unregister_wait()
        nadklasa().set_result(result)


klasa _WaitCancelFuture(_BaseWaitHandleFuture):
    """Subclass of Future which represents a wait for the cancellation of a
    _WaitHandleFuture using an event.
    """

    definiuj __init__(self, ov, event, wait_handle, *, loop=Nic):
        nadklasa().__init__(ov, event, wait_handle, loop=loop)

        self._done_callback = Nic

    definiuj cancel(self):
        podnieś BłądWykonania("_WaitCancelFuture nie może zostać anulowany")

    definiuj set_result(self, result):
        nadklasa().set_result(result)
        jeśli self._done_callback jest nie Nic:
            self._done_callback(self)

    definiuj set_exception(self, exception):
        nadklasa().set_exception(exception)
        jeśli self._done_callback jest nie Nic:
            self._done_callback(self)


klasa _WaitHandleFuture(_BaseWaitHandleFuture):
    definiuj __init__(self, ov, handle, wait_handle, proactor, *, loop=Nic):
        nadklasa().__init__(ov, handle, wait_handle, loop=loop)
        self._proactor = proactor
        self._unregister_proactor = Prawda
        self._event = _overlapped.CreateEvent(Nic, Prawda, Fałsz, Nic)
        self._event_fut = Nic

    definiuj _unregister_wait_cb(self, fut):
        jeśli self._event jest nie Nic:
            _winapi.CloseHandle(self._event)
            self._event = Nic
            self._event_fut = Nic

        # If the wait was cancelled, the wait may never be signalled, so
        # it's required to unregister it. Otherwise, IocpProactor.close() will
        # wait forever for an event which will never come.
        #
        # If the IocpProactor already received the event, it's safe to call
        # _unregister() because we kept a reference to the Overlapped object
        # which is used as a unique key.
        self._proactor._unregister(self._ov)
        self._proactor = Nic

        nadklasa()._unregister_wait_cb(fut)

    definiuj _unregister_wait(self):
        jeśli nie self._registered:
            zwróć
        self._registered = Fałsz

        wait_handle = self._wait_handle
        self._wait_handle = Nic
        spróbuj:
            _overlapped.UnregisterWaitEx(wait_handle, self._event)
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            jeśli exc.winerror != _overlapped.ERROR_IO_PENDING:
                context = {
                    'message': 'Failed to unregister the wait handle',
                    'exception': exc,
                    'future': self,
                }
                jeśli self._source_traceback:
                    context['source_traceback'] = self._source_traceback
                self._loop.call_exception_handler(context)
                zwróć
            # ERROR_IO_PENDING is not an error, the wait was unregistered

        self._event_fut = self._proactor._wait_cancel(self._event,
                                                      self._unregister_wait_cb)


klasa PipeServer(obiekt):
    """Class representing a pipe server.

    This is much like a bound, listening socket.
    """
    definiuj __init__(self, address):
        self._address = address
        self._free_instances = weakref.WeakSet()
        # initialize the pipe attribute before calling _server_pipe_handle()
        # because this function can raise an exception and the destructor calls
        # the close() method
        self._pipe = Nic
        self._accept_pipe_future = Nic
        self._pipe = self._server_pipe_handle(Prawda)

    definiuj _get_unconnected_pipe(self):
        # Create new instance and return previous one.  This ensures
        # that (until the server is closed) there is always at least
        # one pipe handle for address.  Therefore if a client attempt
        # to connect it will not fail with FileNotFoundError.
        tmp, self._pipe = self._pipe, self._server_pipe_handle(Fałsz)
        zwróć tmp

    definiuj _server_pipe_handle(self, first):
        # Return a wrapper for a new pipe handle.
        jeśli self.closed():
            zwróć Nic
        flags = _winapi.PIPE_ACCESS_DUPLEX | _winapi.FILE_FLAG_OVERLAPPED
        jeśli first:
            flags |= _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE
        h = _winapi.CreateNamedPipe(
            self._address, flags,
            _winapi.PIPE_TYPE_MESSAGE | _winapi.PIPE_READMODE_MESSAGE |
            _winapi.PIPE_WAIT,
            _winapi.PIPE_UNLIMITED_INSTANCES,
            windows_utils.BUFSIZE, windows_utils.BUFSIZE,
            _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL)
        pipe = windows_utils.PipeHandle(h)
        self._free_instances.add(pipe)
        zwróć pipe

    definiuj closed(self):
        zwróć (self._address jest Nic)

    definiuj close(self):
        jeśli self._accept_pipe_future jest nie Nic:
            self._accept_pipe_future.cancel()
            self._accept_pipe_future = Nic
        # Close all instances which have not been connected to by a client.
        jeśli self._address jest nie Nic:
            dla pipe wewnątrz self._free_instances:
                pipe.close()
            self._pipe = Nic
            self._address = Nic
            self._free_instances.clear()

    __del__ = close


klasa _WindowsSelectorEventLoop(selector_events.BaseSelectorEventLoop):
    """Windows version of selector event loop."""


klasa ProactorEventLoop(proactor_events.BaseProactorEventLoop):
    """Windows version of proactor event loop using IOCP."""

    definiuj __init__(self, proactor=Nic):
        jeśli proactor jest Nic:
            proactor = IocpProactor()
        nadklasa().__init__(proactor)

    definiuj _run_forever_setup(self):
        zapewnij self._self_reading_future jest Nic
        self.call_soon(self._loop_self_reading)
        nadklasa()._run_forever_setup()

    definiuj _run_forever_cleanup(self):
        nadklasa()._run_forever_cleanup()
        jeśli self._self_reading_future jest nie Nic:
            ov = self._self_reading_future._ov
            self._self_reading_future.cancel()
            # self_reading_future always uses IOCP, so even though it's
            # been cancelled, we need to make sure that the IOCP message
            # is received so that the kernel is not holding on to the
            # memory, possibly causing memory corruption later. Only
            # unregister it if IO is complete in all respects. Otherwise
            # we need another _poll() later to complete the IO.
            jeśli ov jest nie Nic oraz nie ov.pending:
                self._proactor._unregister(ov)
            self._self_reading_future = Nic

    asynchronicznie definiuj create_pipe_connection(self, protocol_factory, address):
        f = self._proactor.connect_pipe(address)
        pipe = czekaj f
        protocol = protocol_factory()
        trans = self._make_duplex_pipe_transport(pipe, protocol,
                                                 extra={'addr': address})
        zwróć trans, protocol

    asynchronicznie definiuj start_serving_pipe(self, protocol_factory, address):
        server = PipeServer(address)

        definiuj loop_accept_pipe(f=Nic):
            pipe = Nic
            spróbuj:
                jeśli f:
                    pipe = f.result()
                    server._free_instances.discard(pipe)

                    jeśli server.closed():
                        # A client connected before the server was closed:
                        # drop the client (close the pipe) and exit
                        pipe.close()
                        zwróć

                    protocol = protocol_factory()
                    self._make_duplex_pipe_transport(
                        pipe, protocol, extra={'addr': address})

                pipe = server._get_unconnected_pipe()
                jeśli pipe jest Nic:
                    zwróć

                f = self._proactor.accept_pipe(pipe)
            wyjąwszy BłądPrzerwanegoPotoku:
                jeśli pipe oraz pipe.fileno() != -1:
                    pipe.close()
                self.call_soon(loop_accept_pipe)
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                jeśli pipe oraz pipe.fileno() != -1:
                    self.call_exception_handler({
                        'message': 'Pipe accept failed',
                        'exception': exc,
                        'pipe': pipe,
                    })
                    pipe.close()
                albo_jeśli self._debug:
                    logger.warning("Accept pipe failed on pipe %r",
                                   pipe, exc_info=Prawda)
                self.call_soon(loop_accept_pipe)
            wyjąwszy exceptions.CancelledError:
                jeśli pipe:
                    pipe.close()
            inaczej:
                server._accept_pipe_future = f
                f.add_done_callback(loop_accept_pipe)

        self.call_soon(loop_accept_pipe)
        zwróć [server]

    asynchronicznie definiuj _make_subprocess_transport(self, protocol, args, shell,
                                         stdin, stdout, stderr, bufsize,
                                         extra=Nic, **kwargs):
        waiter = self.create_future()
        transp = _WindowsSubprocessTransport(self, protocol, args, shell,
                                             stdin, stdout, stderr, bufsize,
                                             waiter=waiter, extra=extra,
                                             **kwargs)
        spróbuj:
            czekaj waiter
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy:
            transp.close()
            czekaj tasks.shield(transp._wait())
            podnieś

        zwróć transp


klasa IocpProactor:
    """Proactor implementation using IOCP."""

    definiuj __init__(self, concurrency=INFINITE):
        self._loop = Nic
        self._results = []
        self._iocp = _overlapped.CreateIoCompletionPort(
            _overlapped.INVALID_HANDLE_VALUE, NULL, 0, concurrency)
        self._cache = {}
        self._registered = weakref.WeakSet()
        self._unregistered = []
        self._stopped_serving = weakref.WeakSet()

    definiuj _check_closed(self):
        jeśli self._iocp jest Nic:
            podnieś BłądWykonania('IocpProactor jest zamknięty')

    definiuj __repr__(self):
        info = ['overlapped#=%s' % długość(self._cache),
                'result#=%s' % długość(self._results)]
        jeśli self._iocp jest Nic:
            info.append('closed')
        zwróć '<%s %s>' % (self.__class__.__name__, " ".join(info))

    definiuj set_loop(self, loop):
        self._loop = loop

    definiuj select(self, timeout=Nic):
        jeśli nie self._results:
            self._poll(timeout)
        tmp = self._results
        self._results = []
        spróbuj:
            zwróć tmp
        w_końcu:
            # Needed to break cycles when an exception occurs.
            tmp = Nic

    definiuj _result(self, value):
        fut = self._loop.create_future()
        fut.set_result(value)
        zwróć fut

    @metoda_statyczna
    definiuj finish_socket_func(trans, key, ov):
        spróbuj:
            zwróć ov.getresult()
        wyjąwszy BłądSystemuOperacyjnego jako exc:
            # ERROR_PORT_UNREACHABLE is reported by WSARecvFrom when the
            # same socket was previously used to send to an address that
            # isn't listening (gh-91227). Surface it as a
            # ConnectionResetError, like the other recoverable codes here,
            # so it propagates to the caller the same way a plain
            # socket.recvfrom() already does on SelectorEventLoop, instead
            # of being silently swallowed.
            jeśli exc.winerror wewnątrz (_overlapped.ERROR_NETNAME_DELETED,
                                _overlapped.ERROR_OPERATION_ABORTED,
                                _overlapped.ERROR_PORT_UNREACHABLE):
                podnieś BłądZerwanegoPołączenia(*exc.args)
            inaczej:
                podnieś

    definiuj recv(self, conn, nbytes, flags=0):
        self._register_with_iocp(conn)
        ov = _overlapped.Overlapped(NULL)
        spróbuj:
            jeśli jest_instancją(conn, socket.socket):
                ov.WSARecv(conn.fileno(), nbytes, flags)
            inaczej:
                ov.ReadFile(conn.fileno(), nbytes)
        wyjąwszy BłądPrzerwanegoPotoku:
            zwróć self._result(b'')

        zwróć self._register(ov, conn, self.finish_socket_func)

    definiuj recv_into(self, conn, buf, flags=0):
        self._register_with_iocp(conn)
        ov = _overlapped.Overlapped(NULL)
        spróbuj:
            jeśli jest_instancją(conn, socket.socket):
                ov.WSARecvInto(conn.fileno(), buf, flags)
            inaczej:
                ov.ReadFileInto(conn.fileno(), buf)
        wyjąwszy BłądPrzerwanegoPotoku:
            zwróć self._result(0)

        zwróć self._register(ov, conn, self.finish_socket_func)

    definiuj recvfrom(self, conn, nbytes, flags=0):
        self._register_with_iocp(conn)
        ov = _overlapped.Overlapped(NULL)
        spróbuj:
            ov.WSARecvFrom(conn.fileno(), nbytes, flags)
        wyjąwszy BłądPrzerwanegoPotoku:
            zwróć self._result((b'', Nic))

        zwróć self._register(ov, conn, self.finish_socket_func)

    definiuj recvfrom_into(self, conn, buf, flags=0):
        self._register_with_iocp(conn)
        ov = _overlapped.Overlapped(NULL)
        spróbuj:
            ov.WSARecvFromInto(conn.fileno(), buf, flags)
        wyjąwszy BłądPrzerwanegoPotoku:
            zwróć self._result((0, Nic))

        zwróć self._register(ov, conn, self.finish_socket_func)

    definiuj sendto(self, conn, buf, flags=0, addr=Nic):
        self._register_with_iocp(conn)
        ov = _overlapped.Overlapped(NULL)

        ov.WSASendTo(conn.fileno(), buf, flags, addr)

        zwróć self._register(ov, conn, self.finish_socket_func)

    definiuj send(self, conn, buf, flags=0):
        self._register_with_iocp(conn)
        ov = _overlapped.Overlapped(NULL)
        jeśli jest_instancją(conn, socket.socket):
            ov.WSASend(conn.fileno(), buf, flags)
        inaczej:
            ov.WriteFile(conn.fileno(), buf)

        zwróć self._register(ov, conn, self.finish_socket_func)

    definiuj accept(self, listener):
        self._register_with_iocp(listener)
        conn = self._get_accept_socket(listener.family)
        ov = _overlapped.Overlapped(NULL)
        ov.AcceptEx(listener.fileno(), conn.fileno())

        definiuj finish_accept(trans, key, ov):
            spróbuj:
                ov.getresult()
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                conn.close()
                # The peer reset the connection before it was accepted.
                jeśli exc.winerror == _overlapped.ERROR_NETNAME_DELETED:
                    podnieś BłądZerwanegoPołączenia(*exc.args)
                podnieś
            # Use SO_UPDATE_ACCEPT_CONTEXT so getsockname() etc work.
            buf = struct.pack('@P', listener.fileno())
            conn.setsockopt(socket.SOL_SOCKET,
                            _overlapped.SO_UPDATE_ACCEPT_CONTEXT, buf)
            conn.settimeout(listener.gettimeout())
            zwróć conn, conn.getpeername()

        asynchronicznie definiuj accept_coro(future, conn):
            # Coroutine closing the accept socket if the future is cancelled
            spróbuj:
                czekaj future
            wyjąwszy exceptions.CancelledError:
                conn.close()
                podnieś
            wyjąwszy BłądZerwanegoPołączenia:
                # Reported to the caller through the future.
                pomiń

        future = self._register(ov, listener, finish_accept)
        coro = accept_coro(future, conn)
        tasks.ensure_future(coro, loop=self._loop)
        zwróć future

    definiuj connect(self, conn, address):
        jeśli conn.type == socket.SOCK_DGRAM:
            # WSAConnect will complete immediately for UDP sockets so we don't
            # need to register any IOCP operation
            _overlapped.WSAConnect(conn.fileno(), address)
            fut = self._loop.create_future()
            fut.set_result(Nic)
            zwróć fut

        self._register_with_iocp(conn)
        # The socket needs to be locally bound before we call ConnectEx().
        spróbuj:
            _overlapped.BindLocal(conn.fileno(), conn.family)
        wyjąwszy BłądSystemuOperacyjnego jako e:
            jeśli e.winerror != errno.WSAEINVAL:
                podnieś
            # Probably already locally bound; check using getsockname().
            jeśli conn.getsockname()[1] == 0:
                podnieś
        ov = _overlapped.Overlapped(NULL)
        ov.ConnectEx(conn.fileno(), address)

        definiuj finish_connect(trans, key, ov):
            ov.getresult()
            # Use SO_UPDATE_CONNECT_CONTEXT so getsockname() etc work.
            conn.setsockopt(socket.SOL_SOCKET,
                            _overlapped.SO_UPDATE_CONNECT_CONTEXT, 0)
            zwróć conn

        zwróć self._register(ov, conn, finish_connect)

    definiuj sendfile(self, sock, file, offset, count):
        self._register_with_iocp(sock)
        ov = _overlapped.Overlapped(NULL)
        offset_low = offset & 0xffff_ffff
        offset_high = (offset >> 32) & 0xffff_ffff
        # TransmitFile ignores OVERLAPPED.Offset for handles not opened with
        # FILE_FLAG_OVERLAPPED, so seek the CRT file pointer to match.
        file.seek(offset)
        ov.TransmitFile(sock.fileno(),
                        msvcrt.get_osfhandle(file.fileno()),
                        offset_low, offset_high,
                        count, 0, 0)

        zwróć self._register(ov, sock, self.finish_socket_func)

    definiuj accept_pipe(self, pipe):
        self._register_with_iocp(pipe)
        ov = _overlapped.Overlapped(NULL)
        connected = ov.ConnectNamedPipe(pipe.fileno())

        jeśli connected:
            # ConnectNamePipe() failed with ERROR_PIPE_CONNECTED which means
            # that the pipe is connected. There is no need to wait for the
            # completion of the connection.
            zwróć self._result(pipe)

        definiuj finish_accept_pipe(trans, key, ov):
            ov.getresult()
            zwróć pipe

        zwróć self._register(ov, pipe, finish_accept_pipe)

    asynchronicznie definiuj connect_pipe(self, address):
        delay = CONNECT_PIPE_INIT_DELAY
        dopóki Prawda:
            # Unfortunately there is no way to do an overlapped connect to
            # a pipe.  Call CreateFile() in a loop until it doesn't fail with
            # ERROR_PIPE_BUSY.
            spróbuj:
                handle = _overlapped.ConnectPipe(address)
                przerwij
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                jeśli exc.winerror != _overlapped.ERROR_PIPE_BUSY:
                    podnieś

            # ConnectPipe() failed with ERROR_PIPE_BUSY: retry later
            delay = minimum(delay * 2, CONNECT_PIPE_MAX_DELAY)
            czekaj tasks.sleep(delay)

        zwróć windows_utils.PipeHandle(handle)

    definiuj wait_for_handle(self, handle, timeout=Nic):
        """Wait for a handle.

        Return a Future object. The result of the future is True if the wait
        completed, or False if the wait did not complete (on timeout).
        """
        zwróć self._wait_for_handle(handle, timeout, Fałsz)

    definiuj _wait_cancel(self, event, done_callback):
        fut = self._wait_for_handle(event, Nic, Prawda)
        # add_done_callback() cannot be used because the wait may only complete
        # in IocpProactor.close(), while the event loop is not running.
        fut._done_callback = done_callback
        zwróć fut

    definiuj _wait_for_handle(self, handle, timeout, _is_cancel):
        self._check_closed()

        jeśli timeout jest Nic:
            ms = _winapi.INFINITE
        inaczej:
            # RegisterWaitForSingleObject() has a resolution of 1 millisecond,
            # round away from zero to wait *at least* timeout seconds.
            ms = math.ceil(timeout * 1e3)

        # We only create ov so we can use ov.address as a key for the cache.
        ov = _overlapped.Overlapped(NULL)
        wait_handle = _overlapped.RegisterWaitWithQueue(
            handle, self._iocp, ov.address, ms)
        jeśli _is_cancel:
            f = _WaitCancelFuture(ov, handle, wait_handle, loop=self._loop)
        inaczej:
            f = _WaitHandleFuture(ov, handle, wait_handle, self,
                                  loop=self._loop)
        jeśli f._source_traceback:
            usuń f._source_traceback[-1]

        definiuj finish_wait_for_handle(trans, key, ov):
            # Note that this second wait means that we should only use
            # this with handles types where a successful wait has no
            # effect.  So events or processes are all right, but locks
            # or semaphores are not.  Also note if the handle is
            # signalled and then quickly reset, then we may return
            # False even though we have not timed out.
            zwróć f._poll()

        self._cache[ov.address] = (f, ov, 0, finish_wait_for_handle)
        zwróć f

    definiuj _register_with_iocp(self, obj):
        # To get notifications of finished ops on this objects sent to the
        # completion port, were must register the handle.
        jeśli obj nie wewnątrz self._registered:
            self._registered.add(obj)
            _overlapped.CreateIoCompletionPort(obj.fileno(), self._iocp, 0, 0)
            # XXX We could also use SetFileCompletionNotificationModes()
            # to avoid sending notifications to completion port of ops
            # that succeed immediately.

    definiuj _register(self, ov, obj, callback):
        self._check_closed()

        # Return a future which will be set with the result of the
        # operation when it completes.  The future's value is actually
        # the value returned by callback().
        f = _OverlappedFuture(ov, loop=self._loop)
        jeśli f._source_traceback:
            usuń f._source_traceback[-1]
        jeśli nie ov.pending:
            # The operation has completed, so no need to postpone the
            # work.  We cannot take this short cut if we need the
            # NumberOfBytes, CompletionKey values returned by
            # PostQueuedCompletionStatus().
            spróbuj:
                value = callback(Nic, Nic, ov)
            wyjąwszy BłądSystemuOperacyjnego jako e:
                f.set_exception(e)
            inaczej:
                f.set_result(value)
            # Even if GetOverlappedResult() was called, we have to wait for the
            # notification of the completion in GetQueuedCompletionStatus().
            # Register the overlapped operation to keep a reference to the
            # OVERLAPPED object, otherwise the memory is freed and Windows may
            # read uninitialized memory.

        # Register the overlapped operation for later.  Note that
        # we only store obj to prevent it from being garbage
        # collected too early.
        self._cache[ov.address] = (f, ov, obj, callback)
        zwróć f

    definiuj _unregister(self, ov):
        """Unregister an overlapped object.

        Call this method when its future has been cancelled. The event can
        already be signalled (pending in the proactor event queue). It is also
        safe if the event is never signalled (because it was cancelled).
        """
        self._check_closed()
        self._unregistered.append(ov)

    definiuj _get_accept_socket(self, family):
        s = socket.socket(family)
        s.settimeout(0)
        zwróć s

    definiuj _poll(self, timeout=Nic):
        jeśli timeout jest Nic:
            ms = INFINITE
        albo_jeśli timeout < 0:
            podnieś BłądWartości("ujemny czas oczekiwania")
        inaczej:
            # GetQueuedCompletionStatus() has a resolution of 1 millisecond,
            # round away from zero to wait *at least* timeout seconds.
            ms = math.ceil(timeout * 1e3)
            jeśli ms >= INFINITE:
                podnieś BłądWartości("zbyt duży czas oczekiwania")

        dopóki Prawda:
            status = _overlapped.GetQueuedCompletionStatus(self._iocp, ms)
            jeśli status jest Nic:
                przerwij
            ms = 0

            err, transferred, key, address = status
            spróbuj:
                f, ov, obj, callback = self._cache.pop(address)
            wyjąwszy BłądKlucza:
                jeśli self._loop.get_debug():
                    self._loop.call_exception_handler({
                        'message': ('GetQueuedCompletionStatus() returned an '
                                    'unexpected event'),
                        'status': ('err=%s transferred=%s key=%#x address=%#x'
                                   % (err, transferred, key, address)),
                    })

                # key is either zero, or it is used to return a pipe
                # handle which should be closed to avoid a leak.
                jeśli key nie wewnątrz (0, _overlapped.INVALID_HANDLE_VALUE):
                    _winapi.CloseHandle(key)
                kontynuuj

            jeśli obj wewnątrz self._stopped_serving:
                f.cancel()
            # Don't call the callback if _register() already read the result or
            # if the overlapped has been cancelled
            albo_jeśli nie f.done():
                spróbuj:
                    value = callback(transferred, key, ov)
                wyjąwszy BłądSystemuOperacyjnego jako e:
                    f.set_exception(e)
                    self._results.append(f)
                inaczej:
                    f.set_result(value)
                    self._results.append(f)
                w_końcu:
                    f = Nic

        # Remove unregistered futures
        dla ov wewnątrz self._unregistered:
            self._cache.pop(ov.address, Nic)
        self._unregistered.clear()

    definiuj _stop_serving(self, obj):
        # obj is a socket or pipe handle.  It will be closed in
        # BaseProactorEventLoop._stop_serving() which will make any
        # pending operations fail quickly.
        self._stopped_serving.add(obj)

    definiuj close(self):
        jeśli self._iocp jest Nic:
            # already closed
            zwróć

        # Cancel remaining registered operations.
        dla fut, ov, obj, callback wewnątrz lista(self._cache.values()):
            jeśli fut.cancelled():
                # Nothing to do with cancelled futures
                pomiń
            albo_jeśli jest_instancją(fut, _WaitCancelFuture):
                # _WaitCancelFuture must not be cancelled
                pomiń
            inaczej:
                spróbuj:
                    fut.cancel()
                wyjąwszy BłądSystemuOperacyjnego jako exc:
                    jeśli self._loop jest nie Nic:
                        context = {
                            'message': 'Cancelling a future failed',
                            'exception': exc,
                            'future': fut,
                        }
                        jeśli fut._source_traceback:
                            context['source_traceback'] = fut._source_traceback
                        self._loop.call_exception_handler(context)

        # Wait until all cancelled overlapped complete: don't exit with running
        # overlapped to prevent a crash. Display progress every second if the
        # loop is still running.
        msg_update = 1.0
        start_time = time.monotonic()
        next_msg = start_time + msg_update
        dopóki self._cache:
            jeśli next_msg <= time.monotonic():
                logger.debug('%r is running after closing for %.1f seconds',
                             self, time.monotonic() - start_time)
                next_msg = time.monotonic() + msg_update

            # handle a few events, or timeout
            self._poll(msg_update)

        self._results = []

        _winapi.CloseHandle(self._iocp)
        self._iocp = Nic

    definiuj __del__(self):
        self.close()


klasa _WindowsSubprocessTransport(base_subprocess.BaseSubprocessTransport):

    definiuj _start(self, args, shell, stdin, stdout, stderr, bufsize, **kwargs):
        self._proc = windows_utils.Popen(
            args, shell=shell, stdin=stdin, stdout=stdout, stderr=stderr,
            bufsize=bufsize, **kwargs)

        definiuj callback(f):
            returncode = self._proc.poll()
            self._process_exited(returncode)

        f = self._loop._proactor.wait_for_handle(liczba_całkowita(self._proc._handle))
        f.add_done_callback(callback)


SelectorEventLoop = _WindowsSelectorEventLoop


klasa _WindowsSelectorEventLoopPolicy(events._BaseDefaultEventLoopPolicy):
    _loop_factory = SelectorEventLoop


klasa _WindowsProactorEventLoopPolicy(events._BaseDefaultEventLoopPolicy):
    _loop_factory = ProactorEventLoop


_DefaultEventLoopPolicy = _WindowsProactorEventLoopPolicy
EventLoop = ProactorEventLoop
