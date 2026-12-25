"""Base implementation of event loop.

The event loop can be broken up into a multiplexer (the part
responsible for notifying us of I/O events) and the event loop proper,
which wraps a multiplexer with functionality for scheduling callbacks,
immediately or at a given time in the future.

Whenever a public API takes a callback, subsequent positional
arguments will be passed to the callback if/when it is called.  This
avoids the proliferation of trivial lambdas implementing closures.
Keyword arguments for the callback are not supported; this is a
conscious design decision, leaving the door open for keyword arguments
to modify the meaning of the API call itself.
"""

importuj collections
importuj contextvars
importuj collections.abc
importuj concurrent.futures
importuj errno
importuj heapq
importuj itertools
importuj math
importuj os
importuj socket
importuj stat
importuj subprocess
importuj sys
importuj threading
importuj time
importuj traceback
importuj warnings
importuj weakref

spróbuj:
    importuj ssl
wyjąwszy BłądImportu:  # pragma: no cover
    ssl = Nic

od . importuj constants
od . importuj coroutines
od . importuj events
od . importuj exceptions
od . importuj futures
od . importuj protocols
od . importuj sslproto
od . importuj staggered
od . importuj tasks
od . importuj timeouts
od . importuj transports
od . importuj trsock
od .log importuj logger


__all__ = 'BaseEventLoop','Server',


# Minimum number of _scheduled timer handles before cleanup of
# cancelled handles is performed.
_MIN_SCHEDULED_TIMER_HANDLES = 100

# Minimum fraction of _scheduled timer handles that are cancelled
# before cleanup of cancelled handles is performed.
_MIN_CANCELLED_TIMER_HANDLES_FRACTION = 0.5


_HAS_IPv6 = ma_atrybut(socket, 'AF_INET6')

# Maximum timeout passed to select to avoid OS limitations
MAXIMUM_SELECT_TIMEOUT = 24 * 3600


definiuj _format_handle(handle):
    cb = handle._callback
    jeśli jest_instancją(pobierz_atrybut(cb, '__self__', Nic), tasks.Task):
        # format the task
        zwróć reprezentacja(cb.__self__)
    inaczej:
        zwróć tekst(handle)


definiuj _format_pipe(fd):
    jeśli fd == subprocess.PIPE:
        zwróć '<pipe>'
    albo_jeśli fd == subprocess.STDOUT:
        zwróć '<stdout>'
    inaczej:
        zwróć reprezentacja(fd)


definiuj _set_reuseport(sock):
    jeśli nie ma_atrybut(socket, 'SO_REUSEPORT'):
        podnieś BłądWartości('reuse_port nie jest obsługiwany przez moduł socket')
    inaczej:
        spróbuj:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś BłądWartości('reuse_port nie jest obsługiwany przez moduł socket, SO_REUSEPORT jest zdefiniowany, ale niezaimplementowany.')


definiuj _ipaddr_info(host, port, family, type, proto, flowinfo=0, scopeid=0):
    # Try to skip getaddrinfo if "host" is already an IP. Users might have
    # handled name resolution in their own code and pass in resolved IPs.
    jeśli nie ma_atrybut(socket, 'inet_pton'):
        zwróć

    jeśli proto nie wewnątrz {0, socket.IPPROTO_TCP, socket.IPPROTO_UDP} albo \
            host jest Nic:
        zwróć Nic

    jeśli type == socket.SOCK_STREAM:
        proto = socket.IPPROTO_TCP
    albo_jeśli type == socket.SOCK_DGRAM:
        proto = socket.IPPROTO_UDP
    inaczej:
        zwróć Nic

    jeśli port jest Nic:
        port = 0
    albo_jeśli jest_instancją(port, bajty) oraz port == b'':
        port = 0
    albo_jeśli jest_instancją(port, tekst) oraz port == '':
        port = 0
    inaczej:
        # If port's a service name like "http", don't skip getaddrinfo.
        spróbuj:
            port = liczba_całkowita(port)
        wyjąwszy (BłądTypu, BłądWartości):
            zwróć Nic

    jeśli family == socket.AF_UNSPEC:
        afs = [socket.AF_INET]
        jeśli _HAS_IPv6:
            afs.append(socket.AF_INET6)
    inaczej:
        afs = [family]

    jeśli jest_instancją(host, bajty):
        host = host.decode('idna')
    jeśli '%' wewnątrz host:
        # Linux's inet_pton doesn't accept an IPv6 zone index after host,
        # like '::1%lo0'.
        zwróć Nic

    dla af wewnątrz afs:
        spróbuj:
            socket.inet_pton(af, host)
            # The host has already been resolved.
            jeśli _HAS_IPv6 oraz af == socket.AF_INET6:
                zwróć af, type, proto, '', (host, port, flowinfo, scopeid)
            inaczej:
                zwróć af, type, proto, '', (host, port)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    # "host" is not an IP address.
    zwróć Nic


definiuj _interleave_addrinfos(addrinfos, first_address_family_count=1):
    """Interleave list of addrinfo tuples by family."""
    # Group addresses by family
    addrinfos_by_family = collections.OrderedDict()
    dla addr wewnątrz addrinfos:
        family = addr[0]
        jeśli family nie wewnątrz addrinfos_by_family:
            addrinfos_by_family[family] = []
        addrinfos_by_family[family].append(addr)
    addrinfos_lists = lista(addrinfos_by_family.values())

    reordered = []
    jeśli first_address_family_count > 1:
        reordered.extend(addrinfos_lists[0][:first_address_family_count - 1])
        usuń addrinfos_lists[0][:first_address_family_count - 1]
    reordered.extend(
        a dla a wewnątrz itertools.chain.from_iterable(
            itertools.zip_longest(*addrinfos_lists)
        ) jeśli a jest nie Nic)
    zwróć reordered


definiuj _run_until_complete_cb(fut):
    jeśli nie fut.cancelled():
        exc = fut.exception()
        jeśli jest_instancją(exc, (WyjścieSystemowe, PrzerwanieKlawiatury)):
            # Issue #22429: run_forever() already finished, no need to
            # stop it.
            zwróć
    futures._get_loop(fut).stop()


jeśli ma_atrybut(socket, 'TCP_NODELAY'):
    definiuj _set_nodelay(sock):
        jeśli (sock.family wewnątrz {socket.AF_INET, socket.AF_INET6} oraz
                sock.type == socket.SOCK_STREAM oraz
                sock.proto == socket.IPPROTO_TCP):
            spróbuj:
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            wyjąwszy BłądSystemuOperacyjnego:
                # TCP_NODELAY is only a latency optimization.  It can fail
                # on a connection already reset by the peer (e.g. EINVAL
                # on macOS); the error will surface on the next I/O.
                pomiń
inaczej:
    definiuj _set_nodelay(sock):
        pomiń


definiuj _check_ssl_socket(sock):
    jeśli ssl jest nie Nic oraz jest_instancją(sock, ssl.SSLSocket):
        podnieś BłądTypu("gniazdo nie może być typu SSLSocket")


klasa _SendfileFallbackProtocol(protocols.Protocol):
    definiuj __init__(self, transp):
        jeśli nie jest_instancją(transp, transports._FlowControlMixin):
            podnieś BłądTypu("transport powinien być instancją _FlowControlMixin")
        self._transport = transp
        self._proto = transp.get_protocol()
        self._should_resume_reading = transp.is_reading()
        self._should_resume_writing = transp._protocol_paused
        transp.pause_reading()
        transp.set_protocol(self)
        jeśli self._should_resume_writing:
            self._write_ready_fut = self._transport._loop.create_future()
        inaczej:
            self._write_ready_fut = Nic

    asynchronicznie definiuj drain(self):
        jeśli self._transport.is_closing():
            podnieś BłądPołączenia("połączenie zamknięte przez drugą stronę")
        fut = self._write_ready_fut
        jeśli fut jest Nic:
            zwróć
        czekaj fut

    definiuj connection_made(self, transport):
        podnieś BłądWykonania("nieprawidłowy stan: połączenie powinno zostać już nawiązane.")

    definiuj connection_lost(self, exc):
        jeśli self._write_ready_fut jest nie Nic:
            # Never happens if peer disconnects after sending the whole content
            # Thus disconnection is always an exception from user perspective
            jeśli exc jest Nic:
                self._write_ready_fut.set_exception(
                    BłądPołączenia("Connection is closed by peer"))
            inaczej:
                self._write_ready_fut.set_exception(exc)
        self._proto.connection_lost(exc)

    definiuj pause_writing(self):
        jeśli self._write_ready_fut jest nie Nic:
            zwróć
        self._write_ready_fut = self._transport._loop.create_future()

    definiuj resume_writing(self):
        jeśli self._write_ready_fut jest Nic:
            zwróć
        self._write_ready_fut.set_result(Fałsz)
        self._write_ready_fut = Nic

    definiuj data_received(self, data):
        podnieś BłądWykonania("nieprawidłowy stan: odczyt powinien być wstrzymany")

    definiuj eof_received(self):
        podnieś BłądWykonania("nieprawidłowy stan: odczyt powinien być wstrzymany")

    asynchronicznie definiuj restore(self):
        self._transport.set_protocol(self._proto)
        jeśli self._should_resume_reading:
            self._transport.resume_reading()
        jeśli self._write_ready_fut jest nie Nic:
            # Cancel the future.
            # Basically it has no effect because protocol is switched back,
            # no code should wait for it anymore.
            self._write_ready_fut.cancel()
        jeśli self._should_resume_writing:
            self._proto.resume_writing()


klasa Server(events.AbstractServer):

    definiuj __init__(self, loop, sockets, protocol_factory, ssl_context, backlog,
                 ssl_handshake_timeout, ssl_shutdown_timeout=Nic):
        self._loop = loop
        self._sockets = sockets
        # Weak references so we don't break Transport's ability to
        # detect abandoned transports
        self._clients = weakref.WeakSet()
        self._waiters = []
        self._protocol_factory = protocol_factory
        self._backlog = backlog
        self._ssl_context = ssl_context
        self._ssl_handshake_timeout = ssl_handshake_timeout
        self._ssl_shutdown_timeout = ssl_shutdown_timeout
        self._serving = Fałsz
        self._serving_forever_fut = Nic
        self._context = contextvars.copy_context()

    definiuj __repr__(self):
        zwróć f'<{self.__class__.__name__} sockets={self.sockets!r}>'

    definiuj _attach(self, transport):
        zapewnij self._sockets jest nie Nic
        self._clients.add(transport)

    definiuj _detach(self, transport):
        self._clients.discard(transport)
        jeśli długość(self._clients) == 0 oraz self._sockets jest Nic:
            self._wakeup()

    definiuj _wakeup(self):
        waiters = self._waiters
        self._waiters = Nic
        dla waiter wewnątrz waiters:
            jeśli nie waiter.done():
                waiter.set_result(Nic)

    definiuj _start_serving(self):
        jeśli self._serving:
            zwróć
        self._serving = Prawda
        dla sock wewnątrz self._sockets:
            sock.listen(self._backlog)
            self._loop._start_serving(
                self._protocol_factory, sock, self._ssl_context,
                self, self._backlog, self._ssl_handshake_timeout,
                self._ssl_shutdown_timeout, context=self._context)

    definiuj get_loop(self):
        zwróć self._loop

    definiuj is_serving(self):
        zwróć self._serving

    @właściwość
    definiuj sockets(self):
        jeśli self._sockets jest Nic:
            zwróć ()
        zwróć krotka(trsock.TransportSocket(s) dla s wewnątrz self._sockets)

    definiuj close(self):
        sockets = self._sockets
        jeśli sockets jest Nic:
            zwróć
        self._sockets = Nic

        dla sock wewnątrz sockets:
            self._loop._stop_serving(sock)

        self._serving = Fałsz

        jeśli (self._serving_forever_fut jest nie Nic oraz
                nie self._serving_forever_fut.done()):
            self._serving_forever_fut.cancel()
            self._serving_forever_fut = Nic

        jeśli długość(self._clients) == 0:
            self._wakeup()

    definiuj close_clients(self):
        dla transport wewnątrz self._clients.copy():
            transport.close()

    definiuj abort_clients(self):
        dla transport wewnątrz self._clients.copy():
            transport.abort()

    asynchronicznie definiuj start_serving(self):
        self._start_serving()
        # Skip one loop iteration so that all 'loop.add_reader'
        # go through.
        czekaj tasks.sleep(0)

    asynchronicznie definiuj serve_forever(self):
        jeśli self._serving_forever_fut jest nie Nic:
            podnieś BłądWykonania(
                f'serwer {self!r} jest już oczekiwany przez serve_forever()')
        jeśli self._sockets jest Nic:
            podnieś BłądWykonania(f'serwer {self!r} jest zamknięty')

        self._start_serving()
        self._serving_forever_fut = self._loop.create_future()

        spróbuj:
            czekaj self._serving_forever_fut
        wyjąwszy exceptions.CancelledError:
            spróbuj:
                self.close()
                self.close_clients()
                czekaj self.wait_closed()
            w_końcu:
                podnieś
        w_końcu:
            self._serving_forever_fut = Nic

    asynchronicznie definiuj wait_closed(self):
        """Wait until server is closed and all connections are dropped.

        - If the server is not closed, wait.
        - If it is closed, but there are still active connections, wait.

        Anyone waiting here will be unblocked once both conditions
        (server is closed and all connections have been dropped)
        have become true, in either order.

        Historical note: In 3.11 and before, this was broken, returning
        immediately if the server was already closed, even if there
        were still active connections. An attempted fix in 3.12.0 was
        still broken, returning immediately if the server was still
        open and there were no active connections. Hopefully in 3.12.1
        we have it right.
        """
        # Waiters are unblocked by self._wakeup(), which is called
        # from two places: self.close() and self._detach(), but only
        # when both conditions have become true. To signal that this
        # has happened, self._wakeup() sets self._waiters to None.
        jeśli self._waiters jest Nic:
            zwróć
        waiter = self._loop.create_future()
        self._waiters.append(waiter)
        czekaj waiter


klasa BaseEventLoop(events.AbstractEventLoop):

    definiuj __init__(self):
        self._timer_cancelled_count = 0
        self._closed = Fałsz
        self._stopping = Fałsz
        self._ready = collections.deque()
        self._scheduled = []
        self._default_executor = Nic
        self._internal_fds = 0
        # Identifier of the thread running the event loop, or None if the
        # event loop is not running
        self._thread_id = Nic
        self._clock_resolution = time.get_clock_info('monotonic').resolution
        self._exception_handler = Nic
        self.set_debug(coroutines._is_debug_mode())
        # The preserved state of async generator hooks.
        self._old_agen_hooks = Nic
        # In debug mode, if the execution of a callback or a step of a task
        # exceed this duration in seconds, the slow callback/task is logged.
        self.slow_callback_duration = 0.1
        self._current_handle = Nic
        self._task_factory = Nic
        self._coroutine_origin_tracking_enabled = Fałsz
        self._coroutine_origin_tracking_saved_depth = Nic

        # A weak set of all asynchronous generators that are
        # being iterated by the loop.
        self._asyncgens = weakref.WeakSet()
        # Set to True when `loop.shutdown_asyncgens` is called.
        self._asyncgens_shutdown_called = Fałsz
        # Set to True when `loop.shutdown_default_executor` is called.
        self._executor_shutdown_called = Fałsz

    definiuj __repr__(self):
        zwróć (
            f'<{self.__class__.__name__} running={self.is_running()} '
            f'closed={self.is_closed()} debug={self.get_debug()}>'
        )

    definiuj create_future(self):
        """Create a Future object attached to the loop."""
        zwróć futures.Future(loop=self)

    definiuj create_task(self, coro, **kwargs):
        """Schedule or begin executing a coroutine object.

        Return a task object.
        """
        self._check_closed()
        jeśli self._task_factory jest nie Nic:
            zwróć self._task_factory(self, coro, **kwargs)

        task = tasks.Task(coro, loop=self, **kwargs)
        jeśli task._source_traceback:
            usuń task._source_traceback[-1]
        spróbuj:
            zwróć task
        w_końcu:
            # gh-128552: prevent a refcycle of
            # task.exception().__traceback__->BaseEventLoop.create_task->task
            usuń task

    definiuj set_task_factory(self, factory):
        """Set a task factory that will be used by loop.create_task().

        If factory is None the default task factory will be set.

        If factory is a callable, it should have a signature matching
        '(loop, coro, **kwargs)', where 'loop' will be a reference to the
        active event loop, 'coro' will be a coroutine object, and **kwargs
        will be arbitrary keyword arguments that should be passed on to
        Task.  The callable must return a Task.
        """
        jeśli factory jest nie Nic oraz nie wywoływalny(factory):
            podnieś BłądTypu('task factory musi być wywoływalna lub None')
        self._task_factory = factory

    definiuj get_task_factory(self):
        """Return a task factory, or None if the default one is in use."""
        zwróć self._task_factory

    definiuj _make_socket_transport(self, sock, protocol, waiter=Nic, *,
                               extra=Nic, server=Nic):
        """Create socket transport."""
        podnieś BłądNiezaimplementowania

    definiuj _make_ssl_transport(
            self, rawsock, protocol, sslcontext, waiter=Nic,
            *, server_side=Fałsz, server_hostname=Nic,
            extra=Nic, server=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            call_connection_made=Prawda,
            context=Nic):
        """Create SSL transport."""
        podnieś BłądNiezaimplementowania

    definiuj _make_datagram_transport(self, sock, protocol,
                                 address=Nic, waiter=Nic, extra=Nic):
        """Create datagram transport."""
        podnieś BłądNiezaimplementowania

    definiuj _make_read_pipe_transport(self, pipe, protocol, waiter=Nic,
                                  extra=Nic):
        """Create read pipe transport."""
        podnieś BłądNiezaimplementowania

    definiuj _make_write_pipe_transport(self, pipe, protocol, waiter=Nic,
                                   extra=Nic):
        """Create write pipe transport."""
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj _make_subprocess_transport(self, protocol, args, shell,
                                         stdin, stdout, stderr, bufsize,
                                         extra=Nic, **kwargs):
        """Create subprocess transport."""
        podnieś BłądNiezaimplementowania

    definiuj _write_to_self(self):
        """Write a byte to self-pipe, to wake up the event loop.

        This may be called from a different thread.

        The subclass is responsible for implementing the self-pipe.
        """
        podnieś BłądNiezaimplementowania

    definiuj _process_events(self, event_list):
        """Process selector events."""
        podnieś BłądNiezaimplementowania

    definiuj _check_closed(self):
        jeśli self._closed:
            podnieś BłądWykonania('pętla zdarzeń jest zamknięta')

    definiuj _check_default_executor(self):
        jeśli self._executor_shutdown_called:
            podnieś BłądWykonania('wywołano shutdown executora')

    definiuj _asyncgen_finalizer_hook(self, agen):
        self._asyncgens.discard(agen)
        jeśli nie self.is_closed():
            self.call_soon_threadsafe(self.create_task, agen.aclose())

    definiuj _asyncgen_firstiter_hook(self, agen):
        jeśli self._asyncgens_shutdown_called:
            warnings.warn(
                f"generator asynchroniczny {agen!r} został zaplanowany po wywołaniu loop.shutdown_asyncgens()",
                OstrzeżenieZasobów, source=self)

        self._asyncgens.add(agen)

    asynchronicznie definiuj shutdown_asyncgens(self):
        """Shutdown all active asynchronous generators."""
        self._asyncgens_shutdown_called = Prawda

        jeśli nie długość(self._asyncgens):
            # If Python version is <3.6 or we don't have any asynchronous
            # generators alive.
            zwróć

        closing_agens = lista(self._asyncgens)
        self._asyncgens.clear()

        results = czekaj tasks.gather(
            *[ag.aclose() dla ag wewnątrz closing_agens],
            return_exceptions=Prawda)

        dla result, agen wewnątrz spakuj(results, closing_agens):
            jeśli jest_instancją(result, Wyjątek):
                self.call_exception_handler({
                    'message': f'an error occurred during closing of '
                               f'asynchronous generator {agen!r}',
                    'exception': result,
                    'asyncgen': agen
                })

    asynchronicznie definiuj shutdown_default_executor(self, timeout=Nic):
        """Schedule the shutdown of the default executor.

        The timeout parameter specifies the amount of time the executor will
        be given to finish joining. The default value is None, which means
        that the executor will be given an unlimited amount of time.
        """
        self._executor_shutdown_called = Prawda
        jeśli self._default_executor jest Nic:
            zwróć
        future = self.create_future()
        thread = threading.Thread(target=self._do_shutdown, args=(future,))
        thread.start()
        spróbuj:
            asynchronicznie przy timeouts.timeout(timeout):
                czekaj future
        wyjąwszy PrzekroczonoCzas:
            warnings.warn(f"Wykonawca nie zakończył dołączania swoich wątków w ciągu {timeout} sekund",
                          OstrzeżenieWykonania, stacklevel=2)
            self._default_executor.shutdown(wait=Fałsz)
        inaczej:
            thread.join()

    definiuj _do_shutdown(self, future):
        spróbuj:
            self._default_executor.shutdown(wait=Prawda)
            jeśli nie self.is_closed():
                self.call_soon_threadsafe(futures._set_result_unless_cancelled,
                                          future, Nic)
        wyjąwszy Wyjątek jako ex:
            jeśli nie self.is_closed() oraz nie future.cancelled():
                self.call_soon_threadsafe(future.set_exception, ex)

    definiuj _check_running(self):
        jeśli self.is_running():
            podnieś BłądWykonania('ta pętla zdarzeń już działa')
        jeśli events._get_running_loop() jest nie Nic:
            podnieś BłądWykonania(
                'nie można uruchomić pętli zdarzeń, gdy inna pętla już działa')

    definiuj _run_forever_setup(self):
        """Prepare the run loop to process events.

        This method exists so that custom event loop subclasses (e.g., event loops
        that integrate a GUI event loop with Python's event loop) have access to all the
        loop setup logic.
        """
        self._check_closed()
        self._check_running()
        self._set_coroutine_origin_tracking(self._debug)

        self._old_agen_hooks = sys.get_asyncgen_hooks()
        self._thread_id = threading.get_ident()
        sys.set_asyncgen_hooks(
            firstiter=self._asyncgen_firstiter_hook,
            finalizer=self._asyncgen_finalizer_hook
        )

        events._set_running_loop(self)

    definiuj _run_forever_cleanup(self):
        """Clean up after an event loop finishes the looping over events.

        This method exists so that custom event loop subclasses (e.g., event loops
        that integrate a GUI event loop with Python's event loop) have access to all the
        loop cleanup logic.
        """
        self._stopping = Fałsz
        self._thread_id = Nic
        events._set_running_loop(Nic)
        self._set_coroutine_origin_tracking(Fałsz)
        # Restore any pre-existing async generator hooks.
        jeśli self._old_agen_hooks jest nie Nic:
            sys.set_asyncgen_hooks(*self._old_agen_hooks)
            self._old_agen_hooks = Nic

    definiuj run_forever(self):
        """Run until stop() is called."""
        self._run_forever_setup()
        spróbuj:
            dopóki Prawda:
                self._run_once()
                jeśli self._stopping:
                    przerwij
        w_końcu:
            self._run_forever_cleanup()

    definiuj run_until_complete(self, future):
        """Run until the Future is done.

        If the argument is a coroutine, it is wrapped in a Task.

        WARNING: It would be disastrous to call run_until_complete()
        with the same coroutine twice -- it would wrap it in two
        different Tasks and that can't be good.

        Return the Future's result, or raise its exception.
        """
        self._check_closed()
        self._check_running()

        new_task = nie futures.isfuture(future)
        future = tasks.ensure_future(future, loop=self)
        jeśli new_task:
            # An exception is raised if the future didn't complete, so there
            # is no need to log the "destroy pending task" message
            future._log_destroy_pending = Fałsz

        future.add_done_callback(_run_until_complete_cb)
        spróbuj:
            self.run_forever()
        wyjąwszy:
            jeśli new_task oraz future.done() oraz nie future.cancelled():
                # The coroutine raised a BaseException. Consume the exception
                # to not log a warning, the caller doesn't have access to the
                # local task.
                future.exception()
            podnieś
        w_końcu:
            future.remove_done_callback(_run_until_complete_cb)
        jeśli nie future.done():
            podnieś BłądWykonania('pętla zdarzeń zatrzymała się przed ukończeniem Future.')

        zwróć future.result()

    definiuj stop(self):
        """Stop running the event loop.

        Every callback already scheduled will still run.  This simply
        informs run_forever to stop looping after a complete iteration.
        """
        self._stopping = Prawda

    definiuj close(self):
        """Close the event loop.

        This clears the queues and shuts down the executor,
        but does not wait for the executor to finish.

        The event loop must not be running.
        """
        jeśli self.is_running():
            podnieś BłądWykonania("nie można zamknąć działającej pętli zdarzeń")
        jeśli self._closed:
            zwróć
        jeśli self._debug:
            logger.debug("Close %r", self)
        self._closed = Prawda
        self._ready.clear()
        self._scheduled.clear()
        self._executor_shutdown_called = Prawda
        executor = self._default_executor
        jeśli executor jest nie Nic:
            self._default_executor = Nic
            executor.shutdown(wait=Fałsz)

    definiuj is_closed(self):
        """Returns True if the event loop was closed."""
        zwróć self._closed

    definiuj __del__(self, _warn=warnings.warn):
        jeśli nie self.is_closed():
            _warn(f"unclosed event loop {self!r}", OstrzeżenieZasobów, source=self)
            jeśli nie self.is_running():
                self.close()

    definiuj is_running(self):
        """Returns True if the event loop is running."""
        zwróć (self._thread_id jest nie Nic)

    definiuj time(self):
        """Return the time according to the event loop's clock.

        This is a float expressed in seconds since an epoch, but the
        epoch, precision, accuracy and drift are unspecified and may
        differ per event loop.
        """
        zwróć time.monotonic()

    definiuj call_later(self, delay, callback, *args, context=Nic):
        """Arrange for a callback to be called at a given time.

        Return a Handle: an opaque object with a cancel() method that
        can be used to cancel the call.

        The delay can be an int or float, expressed in seconds.  It is
        always relative to the current time.

        Each callback will be called exactly once.  If two callbacks
        are scheduled for exactly the same time, it is undefined which
        will be called first.

        Any positional arguments after the callback will be passed to
        the callback when it is called.
        """
        jeśli delay jest Nic:
            podnieś BłądTypu('delay nie może być None')
        timer = self.call_at(self.time() + delay, callback, *args,
                             context=context)
        jeśli timer._source_traceback:
            usuń timer._source_traceback[-1]
        zwróć timer

    definiuj call_at(self, when, callback, *args, context=Nic):
        """Like call_later(), but uses an absolute time.

        Absolute time corresponds to the event loop's time() method.
        """
        jeśli when jest Nic:
            podnieś BłądTypu("when nie może być None")
        self._check_closed()
        jeśli self._debug:
            self._check_thread()
            self._check_callback(callback, 'call_at')
        timer = events.TimerHandle(when, callback, args, self, context)
        jeśli timer._source_traceback:
            usuń timer._source_traceback[-1]
        heapq.heappush(self._scheduled, timer)
        timer._scheduled = Prawda
        zwróć timer

    definiuj call_soon(self, callback, *args, context=Nic):
        """Arrange for a callback to be called as soon as possible.

        This operates as a FIFO queue: callbacks are called in the
        order in which they are registered.  Each callback will be
        called exactly once.

        Any positional arguments after the callback will be passed to
        the callback when it is called.
        """
        self._check_closed()
        jeśli self._debug:
            self._check_thread()
            self._check_callback(callback, 'call_soon')
        handle = self._call_soon(callback, args, context)
        jeśli handle._source_traceback:
            usuń handle._source_traceback[-1]
        zwróć handle

    definiuj _check_callback(self, callback, method):
        jeśli (coroutines.iscoroutine(callback) albo
                coroutines._iscoroutinefunction(callback)):
            podnieś BłądTypu(
                f"korutyn nie można używać z {method}()")
        jeśli nie wywoływalny(callback):
            podnieś BłądTypu(
                f'{method}() oczekiwał wywoływalnego obiektu, otrzymano {callback!r}')

    definiuj _call_soon(self, callback, args, context):
        handle = events.Handle(callback, args, self, context)
        jeśli handle._source_traceback:
            usuń handle._source_traceback[-1]
        self._ready.append(handle)
        zwróć handle

    definiuj _check_thread(self):
        """Check that the current thread is the thread running the event loop.

        Non-thread-safe methods of this class make this assumption and will
        likely behave incorrectly when the assumption is violated.

        Should only be called when (self._debug == True).  The caller is
        responsible for checking this condition for performance reasons.
        """
        jeśli self._thread_id jest Nic:
            zwróć
        thread_id = threading.get_ident()
        jeśli thread_id != self._thread_id:
            podnieś BłądWykonania(
                "wywołano operację niebezpieczną wątkowo na innej pętli zdarzeń niż bieżąca")

    definiuj call_soon_threadsafe(self, callback, *args, context=Nic):
        """Like call_soon(), but thread-safe."""
        self._check_closed()
        jeśli self._debug:
            self._check_callback(callback, 'call_soon_threadsafe')
        handle = events._ThreadSafeHandle(callback, args, self, context)
        self._ready.append(handle)
        jeśli handle._source_traceback:
            usuń handle._source_traceback[-1]
        jeśli handle._source_traceback:
            usuń handle._source_traceback[-1]
        self._write_to_self()
        zwróć handle

    definiuj run_in_executor(self, executor, func, *args):
        self._check_closed()
        jeśli self._debug:
            self._check_callback(func, 'run_in_executor')
        jeśli executor jest Nic:
            executor = self._default_executor
            # Only check when the default executor is being used
            self._check_default_executor()
            jeśli executor jest Nic:
                executor = concurrent.futures.ThreadPoolExecutor(
                    thread_name_prefix='asyncio'
                )
                self._default_executor = executor
        zwróć futures.wrap_future(
            executor.submit(func, *args), loop=self)

    definiuj set_default_executor(self, executor):
        jeśli nie jest_instancją(executor, concurrent.futures.ThreadPoolExecutor):
            podnieś BłądTypu('executor musi być instancją ThreadPoolExecutor')
        self._default_executor = executor

    definiuj _getaddrinfo_debug(self, host, port, family, type, proto, flags):
        msg = [f"{host}:{port!r}"]
        jeśli family:
            msg.append(f'family={family!r}')
        jeśli type:
            msg.append(f'type={type!r}')
        jeśli proto:
            msg.append(f'proto={proto!r}')
        jeśli flags:
            msg.append(f'flags={flags!r}')
        msg = ', '.join(msg)
        logger.debug('Get address info %s', msg)

        t0 = self.time()
        addrinfo = socket.getaddrinfo(host, port, family, type, proto, flags)
        dt = self.time() - t0

        msg = f'Getting address info {msg} took {dt * 1e3:.3f}ms: {addrinfo!r}'
        jeśli dt >= self.slow_callback_duration:
            logger.info(msg)
        inaczej:
            logger.debug(msg)
        zwróć addrinfo

    asynchronicznie definiuj getaddrinfo(self, host, port, *,
                          family=0, type=0, proto=0, flags=0):
        jeśli self._debug:
            getaddr_func = self._getaddrinfo_debug
        inaczej:
            getaddr_func = socket.getaddrinfo

        zwróć czekaj self.run_in_executor(
            Nic, getaddr_func, host, port, family, type, proto, flags)

    asynchronicznie definiuj getnameinfo(self, sockaddr, flags=0):
        zwróć czekaj self.run_in_executor(
            Nic, socket.getnameinfo, sockaddr, flags)

    asynchronicznie definiuj sock_sendfile(self, sock, file, offset=0, count=Nic,
                            *, fallback=Prawda):
        jeśli self._debug oraz sock.gettimeout() != 0:
            podnieś BłądWartości("gniazdo musi być nieblokujące")
        _check_ssl_socket(sock)
        self._check_sendfile_params(sock, file, offset, count)
        spróbuj:
            zwróć czekaj self._sock_sendfile_native(sock, file,
                                                    offset, count)
        wyjąwszy exceptions.SendfileNotAvailableError:
            jeśli nie fallback:
                podnieś
        zwróć czekaj self._sock_sendfile_fallback(sock, file,
                                                  offset, count)

    asynchronicznie definiuj _sock_sendfile_native(self, sock, file, offset, count):
        # NB: sendfile syscall is not supported for SSL sockets and
        # non-mmap files even if sendfile is supported by OS
        podnieś exceptions.SendfileNotAvailableError(
            f"systemowe wywołanie sendfile nie jest dostępne dla kombinacji gniazda {sock!r} i pliku {file!r}")

    asynchronicznie definiuj _sock_sendfile_fallback(self, sock, file, offset, count):
        jeśli ma_atrybut(file, 'seek'):
            file.seek(offset)
        blocksize = (
            minimum(count, constants.SENDFILE_FALLBACK_READBUFFER_SIZE)
            jeśli count inaczej constants.SENDFILE_FALLBACK_READBUFFER_SIZE
        )
        buf = tablica_bajtów(blocksize)
        total_sent = 0
        spróbuj:
            dopóki Prawda:
                jeśli count:
                    blocksize = minimum(count - total_sent, blocksize)
                    jeśli blocksize <= 0:
                        przerwij
                view = widok_pamięci(buf)[:blocksize]
                read = czekaj self.run_in_executor(Nic, file.readinto, view)
                jeśli nie read:
                    przerwij  # EOF
                czekaj self.sock_sendall(sock, view[:read])
                total_sent += read
            zwróć total_sent
        w_końcu:
            jeśli total_sent > 0 oraz ma_atrybut(file, 'seek'):
                file.seek(offset + total_sent)

    definiuj _check_sendfile_params(self, sock, file, offset, count):
        jeśli 'b' nie wewnątrz pobierz_atrybut(file, 'mode', 'b'):
            podnieś BłądWartości("plik powinien być otwarty w trybie binarnym")
        jeśli nie sock.type == socket.SOCK_STREAM:
            podnieś BłądWartości("obsługiwane są tylko gniazda typu SOCK_STREAM")
        jeśli count jest nie Nic:
            jeśli nie jest_instancją(count, liczba_całkowita):
                podnieś BłądTypu(
                    "count musi być dodatnią liczbą całkowitą (otrzymano {!r})".format(count))
            jeśli count <= 0:
                podnieś BłądWartości(
                    "count musi być dodatnią liczbą całkowitą (otrzymano {!r})".format(count))
        jeśli nie jest_instancją(offset, liczba_całkowita):
            podnieś BłądTypu(
                "offset musi być nieujemną liczbą całkowitą (otrzymano {!r})".format(
                    offset))
        jeśli offset < 0:
            podnieś BłądWartości(
                "offset musi być nieujemną liczbą całkowitą (otrzymano {!r})".format(
                    offset))

    asynchronicznie definiuj _connect_sock(self, exceptions, addr_info, local_addr_infos=Nic):
        """Create, bind and connect one socket."""
        my_exceptions = []
        exceptions.append(my_exceptions)
        family, type_, proto, _, address = addr_info
        sock = Nic
        spróbuj:
            spróbuj:
                sock = socket.socket(family=family, type=type_, proto=proto)
                sock.setblocking(Fałsz)
                jeśli local_addr_infos jest nie Nic:
                    dla lfamily, _, _, _, laddr wewnątrz local_addr_infos:
                        # skip local addresses of different family
                        jeśli lfamily != family:
                            kontynuuj
                        spróbuj:
                            sock.bind(laddr)
                            przerwij
                        wyjąwszy BłądSystemuOperacyjnego jako exc:
                            msg = (
                                f'error while attempting to bind on '
                                f'address {laddr!r}: {tekst(exc).lower()}'
                            )
                            exc = BłądSystemuOperacyjnego(exc.errno, msg)
                            my_exceptions.append(exc)
                    inaczej:  # all bind attempts failed
                        jeśli my_exceptions:
                            podnieś my_exceptions.pop()
                        inaczej:
                            podnieś BłądSystemuOperacyjnego(f"nie znaleziono pasującego adresu lokalnego z {family=}")
                czekaj self.sock_connect(sock, address)
                zwróć sock
            wyjąwszy BłądSystemuOperacyjnego jako exc:
                my_exceptions.append(exc)
                podnieś
        wyjąwszy:
            jeśli sock jest nie Nic:
                spróbuj:
                    sock.close()
                wyjąwszy BłądSystemuOperacyjnego:
                    # An error when closing a newly created socket is
                    # not important, but it can overwrite more important
                    # non-OSError error. So ignore it.
                    pomiń
            podnieś
        w_końcu:
            exceptions = my_exceptions = Nic

    asynchronicznie definiuj create_connection(
            self, protocol_factory, host=Nic, port=Nic,
            *, ssl=Nic, family=0,
            proto=0, flags=0, sock=Nic,
            local_addr=Nic, server_hostname=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            happy_eyeballs_delay=Nic, interleave=Nic,
            all_errors=Fałsz):
        """Connect to a TCP server.

        Create a streaming transport connection to a given internet host and
        port: socket family AF_INET or socket.AF_INET6 depending on host (or
        family if specified), socket type SOCK_STREAM. protocol_factory must
        be a callable returning a protocol instance.

        This method is a coroutine which will try to establish the
        connection in the background.  When successful, the coroutine
        returns a (transport, protocol) pair.
        """
        jeśli server_hostname jest nie Nic oraz nie ssl:
            podnieś BłądWartości('server_hostname ma znaczenie tylko z ssl')

        jeśli server_hostname jest Nic oraz ssl:
            # Use host as default for server_hostname.  It is an error
            # if host is empty or not set, e.g. when an
            # already-connected socket was passed or when only a port
            # is given.  To avoid this error, you can pass
            # server_hostname='' -- this will bypass the hostname
            # check.  (This also means that if host is a numeric
            # IP/IPv6 address, we will attempt to verify that exact
            # address; this will probably fail, but it is possible to
            # create a certificate for a specific IP address, so we
            # don't judge it here.)
            jeśli nie host:
                podnieś BłądWartości('należy ustawić server_hostname przy używaniu ssl bez hosta')
            server_hostname = host

        jeśli ssl_handshake_timeout jest nie Nic oraz nie ssl:
            podnieś BłądWartości(
                'ssl_handshake_timeout ma znaczenie tylko z ssl')

        jeśli ssl_shutdown_timeout jest nie Nic oraz nie ssl:
            podnieś BłądWartości(
                'ssl_shutdown_timeout ma znaczenie tylko z ssl')

        jeśli sock jest nie Nic:
            _check_ssl_socket(sock)

        jeśli happy_eyeballs_delay jest nie Nic oraz interleave jest Nic:
            # If using happy eyeballs, default to interleave addresses by family
            interleave = 1

        jeśli host jest nie Nic albo port jest nie Nic:
            jeśli sock jest nie Nic:
                podnieś BłądWartości(
                    'nie można określić host/port i sock jednocześnie')

            infos = czekaj self._ensure_resolved(
                (host, port), family=family,
                type=socket.SOCK_STREAM, proto=proto, flags=flags, loop=self)
            jeśli nie infos:
                podnieś BłądSystemuOperacyjnego('getaddrinfo() zwróciła pustą listę')

            jeśli local_addr jest nie Nic:
                laddr_infos = czekaj self._ensure_resolved(
                    local_addr, family=family,
                    type=socket.SOCK_STREAM, proto=proto,
                    flags=flags, loop=self)
                jeśli nie laddr_infos:
                    podnieś BłądSystemuOperacyjnego('getaddrinfo() zwróciła pustą listę')
            inaczej:
                laddr_infos = Nic

            jeśli interleave:
                infos = _interleave_addrinfos(infos, interleave)

            exceptions = []
            jeśli happy_eyeballs_delay jest Nic:
                # not using happy eyeballs
                dla addrinfo wewnątrz infos:
                    spróbuj:
                        sock = czekaj self._connect_sock(
                            exceptions, addrinfo, laddr_infos)
                        przerwij
                    wyjąwszy BłądSystemuOperacyjnego:
                        kontynuuj
            inaczej:  # using happy eyeballs
                sock = (czekaj staggered.staggered_race(
                    (
                        # can't use functools.partial as it keeps a reference
                        # to exceptions
                        lambda addrinfo=addrinfo: self._connect_sock(
                            exceptions, addrinfo, laddr_infos
                        )
                        dla addrinfo wewnątrz infos
                    ),
                    happy_eyeballs_delay,
                    loop=self,
                ))[0]  # can't use sock, _, _ as it keeks a reference to exceptions

            jeśli sock jest Nic:
                exceptions = [exc dla sub wewnątrz exceptions dla exc wewnątrz sub]
                spróbuj:
                    jeśli all_errors:
                        podnieś GrupaWyjątków("create_connection nie powiódł się", exceptions)
                    jeśli długość(exceptions) == 1:
                        podnieś exceptions[0]
                    albo_jeśli exceptions:
                        # If they all have the same str(), raise one.
                        model = tekst(exceptions[0])
                        jeśli wszystkie(tekst(exc) == model dla exc wewnątrz exceptions):
                            podnieś exceptions[0]
                        # Raise a combined exception so the user can see all
                        # the various error messages.
                        podnieś BłądSystemuOperacyjnego('Wiele wyjątków: {}'.format(
                            ', '.join(tekst(exc) dla exc wewnątrz exceptions)))
                    inaczej:
                        # No exceptions were collected, raise a timeout error
                        podnieś PrzekroczonoCzas('create_connection nie powiódł się')
                w_końcu:
                    exceptions = Nic

        inaczej:
            jeśli sock jest Nic:
                podnieś BłądWartości(
                    'nie określono host i port oraz nie podano sock')
            jeśli sock.type != socket.SOCK_STREAM:
                # We allow AF_INET, AF_INET6, AF_UNIX as long as they
                # are SOCK_STREAM.
                # We support passing AF_UNIX sockets even though we have
                # a dedicated API for that: create_unix_connection.
                # Disallowing AF_UNIX in this method, breaks backwards
                # compatibility.
                podnieś BłądWartości(
                    f'Oczekiwano gniazda strumieniowego, otrzymano {sock!r}')

        transport, protocol = czekaj self._create_connection_transport(
            sock, protocol_factory, ssl, server_hostname,
            ssl_handshake_timeout=ssl_handshake_timeout,
            ssl_shutdown_timeout=ssl_shutdown_timeout)
        jeśli self._debug:
            # Get the socket from the transport because SSL transport closes
            # the old socket and creates a new SSL socket
            sock = transport.get_extra_info('socket')
            logger.debug("%r connected to %s:%r: (%r, %r)",
                         sock, host, port, transport, protocol)
        zwróć transport, protocol

    asynchronicznie definiuj _create_connection_transport(
            self, sock, protocol_factory, ssl,
            server_hostname, server_side=Fałsz,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic, context=Nic):

        spróbuj:
            sock.setblocking(Fałsz)
            context = context jeśli context jest nie Nic inaczej contextvars.copy_context()

            protocol = protocol_factory()
            waiter = self.create_future()
            jeśli ssl:
                sslcontext = Nic jeśli jest_instancją(ssl, logiczna) inaczej ssl
                transport = self._make_ssl_transport(
                    sock, protocol, sslcontext, waiter,
                    server_side=server_side, server_hostname=server_hostname,
                    ssl_handshake_timeout=ssl_handshake_timeout,
                    ssl_shutdown_timeout=ssl_shutdown_timeout,
                    context=context)
            inaczej:
                transport = self._make_socket_transport(sock, protocol, waiter, context=context)
        wyjąwszy:
            # gh-153133: close the socket if the transport is never created.
            sock.close()
            podnieś

        spróbuj:
            czekaj waiter
        wyjąwszy:
            transport.close()
            waiter = Nic
            podnieś

        zwróć transport, protocol

    asynchronicznie definiuj sendfile(self, transport, file, offset=0, count=Nic,
                       *, fallback=Prawda):
        """Send a file to transport.

        Return the total number of bytes which were sent.

        The method uses high-performance os.sendfile if available.

        file must be a regular file object opened in binary mode.

        offset tells from where to start reading the file. If specified,
        count is the total number of bytes to transmit as opposed to
        sending the file until EOF is reached. File position is updated on
        return or also in case of error in which case file.tell()
        can be used to figure out the number of bytes
        which were sent.

        fallback set to True makes asyncio to manually read and send
        the file when the platform does not support the sendfile syscall
        (e.g. Windows or SSL socket on Unix).

        Raise SendfileNotAvailableError if the system does not support
        sendfile syscall and fallback is False.
        """
        jeśli transport.is_closing():
            podnieś BłądWykonania("transport jest zamykany")
        mode = pobierz_atrybut(transport, '_sendfile_compatible',
                       constants._SendfileMode.UNSUPPORTED)
        jeśli mode jest constants._SendfileMode.UNSUPPORTED:
            podnieś BłądWykonania(
                f"sendfile nie jest obsługiwany dla transportu {transport!r}")
        jeśli mode jest constants._SendfileMode.TRY_NATIVE:
            spróbuj:
                zwróć czekaj self._sendfile_native(transport, file,
                                                   offset, count)
            wyjąwszy exceptions.SendfileNotAvailableError:
                jeśli nie fallback:
                    podnieś

        jeśli nie fallback:
            podnieś BłądWykonania(
                f"fallback jest wyłączony i natywny sendfile nie jest obsługiwany dla transportu {transport!r}")
        zwróć czekaj self._sendfile_fallback(transport, file,
                                             offset, count)

    asynchronicznie definiuj _sendfile_native(self, transp, file, offset, count):
        podnieś exceptions.SendfileNotAvailableError(
            "wywołanie systemowe sendfile nie jest obsługiwane")

    asynchronicznie definiuj _sendfile_fallback(self, transp, file, offset, count):
        jeśli ma_atrybut(file, 'seek'):
            file.seek(offset)
        blocksize = minimum(count, 16384) jeśli count inaczej 16384
        buf = tablica_bajtów(blocksize)
        total_sent = 0
        proto = _SendfileFallbackProtocol(transp)
        spróbuj:
            dopóki Prawda:
                jeśli count:
                    blocksize = minimum(count - total_sent, blocksize)
                    jeśli blocksize <= 0:
                        zwróć total_sent
                view = widok_pamięci(buf)[:blocksize]
                read = czekaj self.run_in_executor(Nic, file.readinto, view)
                jeśli nie read:
                    zwróć total_sent  # EOF
                transp.write(view[:read])
                czekaj proto.drain()
                total_sent += read
        w_końcu:
            jeśli total_sent > 0 oraz ma_atrybut(file, 'seek'):
                file.seek(offset + total_sent)
            czekaj proto.restore()

    asynchronicznie definiuj start_tls(self, transport, protocol, sslcontext, *,
                        server_side=Fałsz,
                        server_hostname=Nic,
                        ssl_handshake_timeout=Nic,
                        ssl_shutdown_timeout=Nic):
        """Upgrade transport to TLS.

        Return a new transport that *protocol* should start using
        immediately.
        """
        jeśli ssl jest Nic:
            podnieś BłądWykonania('moduł ssl Pythona nie jest dostępny')

        jeśli nie jest_instancją(sslcontext, ssl.SSLContext):
            podnieś BłądTypu(
                f'Oczekiwano, że sslcontext będzie instancją ssl.SSLContext, otrzymano {sslcontext!r}')

        jeśli nie pobierz_atrybut(transport, '_start_tls_compatible', Fałsz):
            podnieś BłądTypu(
                f'transport {transport!r} nie jest obsługiwany przez start_tls()')

        waiter = self.create_future()
        ssl_protocol = sslproto.SSLProtocol(
            self, protocol, sslcontext, waiter,
            server_side, server_hostname,
            ssl_handshake_timeout=ssl_handshake_timeout,
            ssl_shutdown_timeout=ssl_shutdown_timeout,
            call_connection_made=Fałsz)

        # Pause early so that "ssl_protocol.data_received()" doesn't
        # have a chance to get called before "ssl_protocol.connection_made()".
        transport.pause_reading()

        # gh-142352: move buffered StreamReader data to SSLProtocol
        jeśli server_side:
            od .streams importuj StreamReaderProtocol
            jeśli jest_instancją(protocol, StreamReaderProtocol):
                stream_reader = pobierz_atrybut(protocol, '_stream_reader', Nic)
                jeśli stream_reader jest nie Nic:
                    buffer = stream_reader._buffer
                    jeśli buffer:
                        ssl_protocol._incoming.write(buffer)
                        buffer.clear()

        transport.set_protocol(ssl_protocol)
        conmade_cb = self.call_soon(ssl_protocol.connection_made, transport)
        resume_cb = self.call_soon(transport.resume_reading)

        spróbuj:
            czekaj waiter
        wyjąwszy BłądPodstawowy:
            transport.close()
            conmade_cb.cancel()
            resume_cb.cancel()
            waiter = Nic
            podnieś

        zwróć ssl_protocol._app_transport

    asynchronicznie definiuj create_datagram_endpoint(self, protocol_factory,
                                       local_addr=Nic, remote_addr=Nic, *,
                                       family=0, proto=0, flags=0,
                                       reuse_port=Nic,
                                       allow_broadcast=Nic, sock=Nic):
        """Create datagram connection."""
        jeśli sock jest nie Nic:
            jeśli sock.type == socket.SOCK_STREAM:
                podnieś BłądWartości(
                    f'Oczekiwano gniazda datagramowego, otrzymano {sock!r}')
            jeśli (local_addr albo remote_addr albo
                    family albo proto albo flags albo
                    reuse_port albo allow_broadcast):
                # show the problematic kwargs in exception msg
                opts = słownik(local_addr=local_addr, remote_addr=remote_addr,
                            family=family, proto=proto, flags=flags,
                            reuse_port=reuse_port,
                            allow_broadcast=allow_broadcast)
                problems = ', '.join(f'{k}={v}' dla k, v wewnątrz opts.items() jeśli v)
                podnieś BłądWartości(
                    f'argumentów nazwanych modyfikatorów gniazda nie można użyć, gdy podano sock. ({problems})')
            sock.setblocking(Fałsz)
            r_addr = Nic
        inaczej:
            jeśli nie (local_addr albo remote_addr):
                jeśli family == 0:
                    podnieś BłądWartości('nieoczekiwana rodzina adresów')
                addr_pairs_info = (((family, proto), (Nic, Nic)),)
            albo_jeśli ma_atrybut(socket, 'AF_UNIX') oraz family == socket.AF_UNIX:
                dla addr wewnątrz (local_addr, remote_addr):
                    jeśli addr jest nie Nic oraz nie jest_instancją(addr, tekst):
                        podnieś BłądTypu('oczekiwano łańcucha')

                jeśli local_addr oraz local_addr[0] nie wewnątrz (0, '\x00'):
                    spróbuj:
                        jeśli stat.S_ISSOCK(os.stat(local_addr).st_mode):
                            os.remove(local_addr)
                    wyjąwszy NieZnalezionoPliku:
                        pomiń
                    wyjąwszy BłądSystemuOperacyjnego jako err:
                        # Directory may have permissions only to create socket.
                        logger.error('Unable to check or remove stale UNIX '
                                     'socket %r: %r',
                                     local_addr, err)

                addr_pairs_info = (((family, proto),
                                    (local_addr, remote_addr)), )
            inaczej:
                # join address by (family, protocol)
                addr_infos = {}  # Using order preserving dict
                dla idx, addr wewnątrz ((0, local_addr), (1, remote_addr)):
                    jeśli addr jest nie Nic:
                        jeśli nie (jest_instancją(addr, krotka) oraz długość(addr) == 2):
                            podnieś BłądTypu('oczekiwano 2-elementowej krotki')

                        infos = czekaj self._ensure_resolved(
                            addr, family=family, type=socket.SOCK_DGRAM,
                            proto=proto, flags=flags, loop=self)
                        jeśli nie infos:
                            podnieś BłądSystemuOperacyjnego('getaddrinfo() zwróciła pustą listę')

                        dla fam, _, pro, _, address wewnątrz infos:
                            key = (fam, pro)
                            jeśli key nie wewnątrz addr_infos:
                                addr_infos[key] = [Nic, Nic]
                            addr_infos[key][idx] = address

                # each addr has to have info for each (family, proto) pair
                addr_pairs_info = [
                    (key, addr_pair) dla key, addr_pair wewnątrz addr_infos.items()
                    jeśli nie ((local_addr oraz addr_pair[0] jest Nic) albo
                            (remote_addr oraz addr_pair[1] jest Nic))]

                jeśli nie addr_pairs_info:
                    podnieś BłądWartości('nie można uzyskać informacji o adresie')

            exceptions = []

            dla ((family, proto),
                 (local_address, remote_address)) wewnątrz addr_pairs_info:
                sock = Nic
                r_addr = Nic
                spróbuj:
                    sock = socket.socket(
                        family=family, type=socket.SOCK_DGRAM, proto=proto)
                    jeśli reuse_port:
                        _set_reuseport(sock)
                    jeśli allow_broadcast:
                        sock.setsockopt(
                            socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                    sock.setblocking(Fałsz)

                    jeśli local_addr:
                        sock.bind(local_address)
                    jeśli remote_addr:
                        jeśli nie allow_broadcast:
                            czekaj self.sock_connect(sock, remote_address)
                        r_addr = remote_address
                wyjąwszy BłądSystemuOperacyjnego jako exc:
                    jeśli sock jest nie Nic:
                        sock.close()
                    exceptions.append(exc)
                wyjąwszy:
                    jeśli sock jest nie Nic:
                        sock.close()
                    podnieś
                inaczej:
                    przerwij
            inaczej:
                podnieś exceptions[0]

        protocol = protocol_factory()
        waiter = self.create_future()
        transport = self._make_datagram_transport(
            sock, protocol, r_addr, waiter)
        jeśli self._debug:
            jeśli local_addr:
                logger.info("Datagram endpoint local_addr=%r remote_addr=%r "
                            "created: (%r, %r)",
                            local_addr, remote_addr, transport, protocol)
            inaczej:
                logger.debug("Datagram endpoint remote_addr=%r created: "
                             "(%r, %r)",
                             remote_addr, transport, protocol)

        spróbuj:
            czekaj waiter
        wyjąwszy:
            transport.close()
            podnieś

        zwróć transport, protocol

    asynchronicznie definiuj _ensure_resolved(self, address, *,
                               family=0, type=socket.SOCK_STREAM,
                               proto=0, flags=0, loop):
        host, port = address[:2]
        info = _ipaddr_info(host, port, family, type, proto, *address[2:])
        jeśli info jest nie Nic:
            # "host" is already a resolved IP.
            zwróć [info]
        inaczej:
            zwróć czekaj loop.getaddrinfo(host, port, family=family, type=type,
                                          proto=proto, flags=flags)

    asynchronicznie definiuj _create_server_getaddrinfo(self, host, port, family, flags):
        infos = czekaj self._ensure_resolved((host, port), family=family,
                                            type=socket.SOCK_STREAM,
                                            flags=flags, loop=self)
        jeśli nie infos:
            podnieś BłądSystemuOperacyjnego(f'getaddrinfo({host!r}) zwrócił pustą listę')
        zwróć infos

    asynchronicznie definiuj create_server(
            self, protocol_factory, host=Nic, port=Nic,
            *,
            family=socket.AF_UNSPEC,
            flags=socket.AI_PASSIVE,
            sock=Nic,
            backlog=100,
            ssl=Nic,
            reuse_address=Nic,
            reuse_port=Nic,
            keep_alive=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            start_serving=Prawda):
        """Create a TCP server.

        The host parameter can be a string, in that case the TCP server is
        bound to host and port.

        The host parameter can also be a sequence of strings and in that
        case the TCP server is bound to all hosts of the sequence.  If
        a host appears multiple times (possibly indirectly e.g. when
        hostnames resolve to the same IP address), the server is only bound
        once to that host.

        Return a Server object which can be used to stop the service.

        This method is a coroutine.
        """
        jeśli jest_instancją(ssl, logiczna):
            podnieś BłądTypu('argument ssl musi być SSLContext lub None')

        jeśli ssl_handshake_timeout jest nie Nic oraz ssl jest Nic:
            podnieś BłądWartości(
                'ssl_handshake_timeout ma znaczenie tylko z ssl')

        jeśli ssl_shutdown_timeout jest nie Nic oraz ssl jest Nic:
            podnieś BłądWartości(
                'ssl_shutdown_timeout ma znaczenie tylko z ssl')

        jeśli sock jest nie Nic:
            _check_ssl_socket(sock)

        jeśli host jest nie Nic albo port jest nie Nic:
            jeśli sock jest nie Nic:
                podnieś BłądWartości(
                    'nie można określić host/port i sock jednocześnie')

            jeśli reuse_address jest Nic:
                reuse_address = os.name == "posix" oraz sys.platform != "cygwin"
            sockets = []
            jeśli host == '':
                hosts = [Nic]
            albo_jeśli (jest_instancją(host, tekst) albo
                  nie jest_instancją(host, collections.abc.Iterable)):
                hosts = [host]
            inaczej:
                hosts = host

            fs = [self._create_server_getaddrinfo(host, port, family=family,
                                                  flags=flags)
                  dla host wewnątrz hosts]
            infos = czekaj tasks.gather(*fs)
            infos = zbiór(itertools.chain.from_iterable(infos))

            completed = Fałsz
            spróbuj:
                dla res wewnątrz infos:
                    af, socktype, proto, canonname, sa = res
                    spróbuj:
                        sock = socket.socket(af, socktype, proto)
                    wyjąwszy socket.error:
                        # Assume it's a bad family/type/protocol combination.
                        jeśli self._debug:
                            logger.warning('create_server() failed to create '
                                           'socket.socket(%r, %r, %r)',
                                           af, socktype, proto, exc_info=Prawda)
                        kontynuuj
                    sockets.append(sock)
                    jeśli reuse_address:
                        sock.setsockopt(
                            socket.SOL_SOCKET, socket.SO_REUSEADDR, Prawda)
                    # Since Linux 6.12.9, SO_REUSEPORT is not allowed
                    # on other address families than AF_INET/AF_INET6.
                    jeśli reuse_port oraz af wewnątrz (socket.AF_INET, socket.AF_INET6):
                        _set_reuseport(sock)
                    jeśli keep_alive:
                        sock.setsockopt(
                            socket.SOL_SOCKET, socket.SO_KEEPALIVE, Prawda)
                    # Disable IPv4/IPv6 dual stack support (enabled by
                    # default on Linux) which makes a single socket
                    # listen on both address families.
                    jeśli (_HAS_IPv6 oraz
                            af == socket.AF_INET6 oraz
                            ma_atrybut(socket, 'IPPROTO_IPV6')):
                        sock.setsockopt(socket.IPPROTO_IPV6,
                                        socket.IPV6_V6ONLY,
                                        Prawda)
                    spróbuj:
                        sock.bind(sa)
                    wyjąwszy BłądSystemuOperacyjnego jako err:
                        msg = ('error while attempting '
                               'to bind on address %r: %s'
                               % (sa, tekst(err).lower()))
                        jeśli err.errno == errno.EADDRNOTAVAIL:
                            # Assume the family is not enabled (bpo-30945)
                            sockets.pop()
                            sock.close()
                            jeśli self._debug:
                                logger.warning(msg)
                            kontynuuj
                        podnieś BłądSystemuOperacyjnego(err.errno, msg) od Nic

                jeśli nie sockets:
                    podnieś BłądSystemuOperacyjnego('nie można podpiąć do żadnego adresu z %r'
                                  % ([info[4] dla info wewnątrz infos],))

                completed = Prawda
            w_końcu:
                jeśli nie completed:
                    dla sock wewnątrz sockets:
                        sock.close()
        inaczej:
            jeśli sock jest Nic:
                podnieś BłądWartości('nie określono ani host/port, ani sock')
            jeśli sock.type != socket.SOCK_STREAM:
                podnieś BłądWartości(f'Oczekiwano gniazda strumieniowego, otrzymano {sock!r}')
            sockets = [sock]

        dla sock wewnątrz sockets:
            sock.setblocking(Fałsz)

        server = Server(self, sockets, protocol_factory,
                        ssl, backlog, ssl_handshake_timeout,
                        ssl_shutdown_timeout)
        jeśli start_serving:
            server._start_serving()
            # Skip one loop iteration so that all 'loop.add_reader'
            # go through.
            czekaj tasks.sleep(0)

        jeśli self._debug:
            logger.info("%r is serving", server)
        zwróć server

    asynchronicznie definiuj connect_accepted_socket(
            self, protocol_factory, sock,
            *, ssl=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic):
        jeśli sock.type != socket.SOCK_STREAM:
            podnieś BłądWartości(f'Oczekiwano gniazda strumieniowego, otrzymano {sock!r}')

        jeśli ssl_handshake_timeout jest nie Nic oraz nie ssl:
            podnieś BłądWartości(
                'ssl_handshake_timeout ma znaczenie tylko z ssl')

        jeśli ssl_shutdown_timeout jest nie Nic oraz nie ssl:
            podnieś BłądWartości(
                'ssl_shutdown_timeout ma znaczenie tylko z ssl')

        _check_ssl_socket(sock)

        transport, protocol = czekaj self._create_connection_transport(
            sock, protocol_factory, ssl, '', server_side=Prawda,
            ssl_handshake_timeout=ssl_handshake_timeout,
            ssl_shutdown_timeout=ssl_shutdown_timeout)
        jeśli self._debug:
            # Get the socket from the transport because SSL transport closes
            # the old socket and creates a new SSL socket
            sock = transport.get_extra_info('socket')
            logger.debug("%r handled: (%r, %r)", sock, transport, protocol)
        zwróć transport, protocol

    asynchronicznie definiuj connect_read_pipe(self, protocol_factory, pipe):
        protocol = protocol_factory()
        waiter = self.create_future()
        transport = self._make_read_pipe_transport(pipe, protocol, waiter)

        spróbuj:
            czekaj waiter
        wyjąwszy:
            transport.close()
            podnieś

        jeśli self._debug:
            logger.debug('Read pipe %r connected: (%r, %r)',
                         pipe.fileno(), transport, protocol)
        zwróć transport, protocol

    asynchronicznie definiuj connect_write_pipe(self, protocol_factory, pipe):
        protocol = protocol_factory()
        waiter = self.create_future()
        transport = self._make_write_pipe_transport(pipe, protocol, waiter)

        spróbuj:
            czekaj waiter
        wyjąwszy:
            transport.close()
            podnieś

        jeśli self._debug:
            logger.debug('Write pipe %r connected: (%r, %r)',
                         pipe.fileno(), transport, protocol)
        zwróć transport, protocol

    definiuj _log_subprocess(self, msg, stdin, stdout, stderr):
        info = [msg]
        jeśli stdin jest nie Nic:
            info.append(f'stdin={_format_pipe(stdin)}')
        jeśli stdout jest nie Nic oraz stderr == subprocess.STDOUT:
            info.append(f'stdout=stderr={_format_pipe(stdout)}')
        inaczej:
            jeśli stdout jest nie Nic:
                info.append(f'stdout={_format_pipe(stdout)}')
            jeśli stderr jest nie Nic:
                info.append(f'stderr={_format_pipe(stderr)}')
        logger.debug(' '.join(info))

    asynchronicznie definiuj subprocess_shell(self, protocol_factory, cmd, *,
                               stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE,
                               universal_newlines=Fałsz,
                               shell=Prawda, bufsize=0,
                               encoding=Nic, errors=Nic, text=Nic,
                               **kwargs):
        jeśli nie jest_instancją(cmd, (bajty, tekst)):
            podnieś BłądWartości("cmd musi być łańcuchem")
        jeśli universal_newlines:
            podnieś BłądWartości("universal_newlines musi być False")
        jeśli nie shell:
            podnieś BłądWartości("shell musi być True")
        jeśli bufsize != 0:
            podnieś BłądWartości("bufsize musi wynosić 0")
        jeśli text:
            podnieś BłądWartości("text musi być False")
        jeśli encoding jest nie Nic:
            podnieś BłądWartości("encoding musi być None")
        jeśli errors jest nie Nic:
            podnieś BłądWartości("errors musi być None")

        protocol = protocol_factory()
        debug_log = Nic
        jeśli self._debug:
            # don't log parameters: they may contain sensitive information
            # (password) and may be too long
            debug_log = 'run shell command %r' % cmd
            self._log_subprocess(debug_log, stdin, stdout, stderr)
        transport = czekaj self._make_subprocess_transport(
            protocol, cmd, Prawda, stdin, stdout, stderr, bufsize, **kwargs)
        jeśli self._debug oraz debug_log jest nie Nic:
            logger.info('%s: %r', debug_log, transport)
        zwróć transport, protocol

    asynchronicznie definiuj subprocess_exec(self, protocol_factory, program, *args,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=Fałsz,
                              shell=Fałsz, bufsize=0,
                              encoding=Nic, errors=Nic, text=Nic,
                              **kwargs):
        jeśli universal_newlines:
            podnieś BłądWartości("universal_newlines musi być False")
        jeśli shell:
            podnieś BłądWartości("shell musi być False")
        jeśli bufsize != 0:
            podnieś BłądWartości("bufsize musi wynosić 0")
        jeśli text:
            podnieś BłądWartości("text musi być False")
        jeśli encoding jest nie Nic:
            podnieś BłądWartości("encoding musi być None")
        jeśli errors jest nie Nic:
            podnieś BłądWartości("errors musi być None")

        popen_args = (program,) + args
        protocol = protocol_factory()
        debug_log = Nic
        jeśli self._debug:
            # don't log parameters: they may contain sensitive information
            # (password) and may be too long
            debug_log = f'execute program {program!r}'
            self._log_subprocess(debug_log, stdin, stdout, stderr)
        transport = czekaj self._make_subprocess_transport(
            protocol, popen_args, Fałsz, stdin, stdout, stderr,
            bufsize, **kwargs)
        jeśli self._debug oraz debug_log jest nie Nic:
            logger.info('%s: %r', debug_log, transport)
        zwróć transport, protocol

    definiuj get_exception_handler(self):
        """Return an exception handler, or None if the default one is in use.
        """
        zwróć self._exception_handler

    definiuj set_exception_handler(self, handler):
        """Set handler as the new event loop exception handler.

        If handler is None, the default exception handler will
        be set.

        If handler is a callable object, it should have a
        signature matching '(loop, context)', where 'loop'
        will be a reference to the active event loop, 'context'
        will be a dict object (see `call_exception_handler()`
        documentation for details about context).
        """
        jeśli handler jest nie Nic oraz nie wywoływalny(handler):
            podnieś BłądTypu(f'Oczekiwano wywoływalnego obiektu albo None, otrzymano {handler!r}')
        self._exception_handler = handler

    definiuj default_exception_handler(self, context):
        """Default exception handler.

        This is called when an exception occurs and no exception
        handler is set, and can be called by a custom exception
        handler that wants to defer to the default behavior.

        This default handler logs the error message and other
        context-dependent information.  In debug mode, a truncated
        stack trace is also appended showing where the given object
        (e.g. a handle or future or task) was created, if any.

        The context parameter has the same meaning as in
        `call_exception_handler()`.
        """
        message = context.get('message')
        jeśli nie message:
            message = 'Nieobsłużony wyjątek w pętli zdarzeń'

        exception = context.get('exception')
        jeśli exception jest nie Nic:
            exc_info = (rodzaj(exception), exception, exception.__traceback__)
        inaczej:
            exc_info = Fałsz

        jeśli ('source_traceback' nie wewnątrz context oraz
                self._current_handle jest nie Nic oraz
                self._current_handle._source_traceback):
            context['handle_traceback'] = \
                self._current_handle._source_traceback

        log_lines = [message]
        dla key wewnątrz posortuj(context):
            jeśli key wewnątrz {'message', 'exception'}:
                kontynuuj
            value = context[key]
            jeśli key == 'source_traceback':
                tb = ''.join(traceback.format_list(value))
                value = 'Object created at (most recent call last):\n'
                value += tb.rstrip()
            albo_jeśli key == 'handle_traceback':
                tb = ''.join(traceback.format_list(value))
                value = 'Handle created at (most recent call last):\n'
                value += tb.rstrip()
            inaczej:
                value = reprezentacja(value)
            log_lines.append(f'{key}: {value}')

        logger.error('\n'.join(log_lines), exc_info=exc_info)

    definiuj call_exception_handler(self, context):
        """Call the current event loop's exception handler.

        The context argument is a dict containing the following keys:

        - 'message': Error message;
        - 'exception' (optional): Exception object;
        - 'future' (optional): Future instance;
        - 'task' (optional): Task instance;
        - 'handle' (optional): Handle instance;
        - 'protocol' (optional): Protocol instance;
        - 'transport' (optional): Transport instance;
        - 'socket' (optional): Socket instance;
        - 'source_traceback' (optional): Traceback of the source;
        - 'handle_traceback' (optional): Traceback of the handle;
        - 'asyncgen' (optional): Asynchronous generator that caused
                                 the exception.

        New keys maybe introduced in the future.

        Note: do not overload this method in an event loop subclass.
        For custom exception handling, use the
        `set_exception_handler()` method.
        """
        jeśli self._exception_handler jest Nic:
            spróbuj:
                self.default_exception_handler(context)
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy:
                # Second protection layer for unexpected errors
                # in the default implementation, as well as for subclassed
                # event loops with overloaded "default_exception_handler".
                logger.error('Exception in default exception handler',
                             exc_info=Prawda)
        inaczej:
            spróbuj:
                ctx = Nic
                thing = context.get("task")
                jeśli thing jest Nic:
                    # Even though Futures don't have a context,
                    # Task is a subclass of Future,
                    # and sometimes the 'future' key holds a Task.
                    thing = context.get("future")
                jeśli thing jest Nic:
                    # Handles also have a context.
                    thing = context.get("handle")
                jeśli thing jest nie Nic oraz ma_atrybut(thing, "get_context"):
                    ctx = thing.get_context()
                jeśli ctx jest nie Nic oraz ma_atrybut(ctx, "run"):
                    ctx.run(self._exception_handler, self, context)
                inaczej:
                    self._exception_handler(self, context)
            wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                # Exception in the user set custom exception handler.
                spróbuj:
                    # Let's try default handler.
                    self.default_exception_handler({
                        'message': 'Unhandled error in exception handler',
                        'exception': exc,
                        'context': context,
                    })
                wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
                    podnieś
                wyjąwszy BłądPodstawowy:
                    # Guard 'default_exception_handler' in case it is
                    # overloaded.
                    logger.error('Exception in default exception handler '
                                 'while handling an unexpected error '
                                 'in custom exception handler',
                                 exc_info=Prawda)

    definiuj _add_callback(self, handle):
        """Add a Handle to _ready."""
        jeśli nie handle._cancelled:
            self._ready.append(handle)

    definiuj _add_callback_signalsafe(self, handle):
        """Like _add_callback() but called from a signal handler."""
        self._add_callback(handle)
        self._write_to_self()

    definiuj _timer_handle_cancelled(self, handle):
        """Notification that a TimerHandle has been cancelled."""
        jeśli handle._scheduled:
            self._timer_cancelled_count += 1

    definiuj _run_once(self):
        """Run one full iteration of the event loop.

        This calls all currently ready callbacks, polls for I/O,
        schedules the resulting callbacks, and finally schedules
        'call_later' callbacks.
        """

        sched_count = długość(self._scheduled)
        jeśli (sched_count > _MIN_SCHEDULED_TIMER_HANDLES oraz
            self._timer_cancelled_count / sched_count >
                _MIN_CANCELLED_TIMER_HANDLES_FRACTION):
            # Remove delayed calls that were cancelled if their number
            # is too high
            new_scheduled = []
            dla handle wewnątrz self._scheduled:
                jeśli handle._cancelled:
                    handle._scheduled = Fałsz
                inaczej:
                    new_scheduled.append(handle)

            heapq.heapify(new_scheduled)
            self._scheduled = new_scheduled
            self._timer_cancelled_count = 0
        inaczej:
            # Remove delayed calls that were cancelled from head of queue.
            dopóki self._scheduled oraz self._scheduled[0]._cancelled:
                self._timer_cancelled_count -= 1
                handle = heapq.heappop(self._scheduled)
                handle._scheduled = Fałsz

        timeout = Nic
        jeśli self._ready albo self._stopping:
            timeout = 0
        albo_jeśli self._scheduled:
            # Compute the desired timeout.
            timeout = self._scheduled[0]._when - self.time()
            jeśli timeout > MAXIMUM_SELECT_TIMEOUT:
                timeout = MAXIMUM_SELECT_TIMEOUT
            albo_jeśli timeout < 0:
                timeout = 0

        event_list = self._selector.select(timeout)
        self._process_events(event_list)
        # Needed to break cycles when an exception occurs.
        event_list = Nic

        # Handle 'later' callbacks that are ready.
        now = self.time()
        # Ensure that `end_time` is strictly increasing
        # when the clock resolution is too small.
        end_time = now + maksimum(self._clock_resolution, math.ulp(now))
        dopóki self._scheduled:
            handle = self._scheduled[0]
            jeśli handle._when >= end_time:
                przerwij
            handle = heapq.heappop(self._scheduled)
            handle._scheduled = Fałsz
            self._ready.append(handle)

        # This is the only place where callbacks are actually *called*.
        # All other places just add them to ready.
        # Note: We run all currently scheduled callbacks, but not any
        # callbacks scheduled by callbacks run this time around --
        # they will be run the next time (after another I/O poll).
        # Use an idiom that is thread-safe without using locks.
        ntodo = długość(self._ready)
        dla i wewnątrz zakres(ntodo):
            handle = self._ready.popleft()
            jeśli handle._cancelled:
                kontynuuj
            jeśli self._debug:
                spróbuj:
                    self._current_handle = handle
                    t0 = self.time()
                    handle._run()
                    dt = self.time() - t0
                    jeśli dt >= self.slow_callback_duration:
                        logger.warning('Executing %s took %.3f seconds',
                                       _format_handle(handle), dt)
                w_końcu:
                    self._current_handle = Nic
            inaczej:
                handle._run()
        handle = Nic  # Needed to break cycles when an exception occurs.

    definiuj _set_coroutine_origin_tracking(self, enabled):
        jeśli logiczna(enabled) == logiczna(self._coroutine_origin_tracking_enabled):
            zwróć

        jeśli enabled:
            self._coroutine_origin_tracking_saved_depth = (
                sys.get_coroutine_origin_tracking_depth())
            sys.set_coroutine_origin_tracking_depth(
                constants.DEBUG_STACK_DEPTH)
        inaczej:
            sys.set_coroutine_origin_tracking_depth(
                self._coroutine_origin_tracking_saved_depth)

        self._coroutine_origin_tracking_enabled = enabled

    definiuj get_debug(self):
        zwróć self._debug

    definiuj set_debug(self, enabled):
        self._debug = enabled

        jeśli self.is_running():
            self.call_soon_threadsafe(self._set_coroutine_origin_tracking, enabled)
