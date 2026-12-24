"""Event loop and event loop policy."""

# Contains code from https://github.com/MagicStack/uvloop/tree/v0.16.0
# SPDX-License-Identifier: PSF-2.0 AND (MIT OR Apache-2.0)
# SPDX-FileCopyrightText: Copyright (c) 2015-2021 MagicStack Inc.  http://magic.io

__all__ = (
    "AbstractEventLoop",
    "AbstractServer",
    "Handle",
    "TimerHandle",
    "get_event_loop_policy",
    "set_event_loop_policy",
    "get_event_loop",
    "set_event_loop",
    "new_event_loop",
    "_set_running_loop",
    "get_running_loop",
    "_get_running_loop",
)

importuj contextvars
importuj os
importuj signal
importuj socket
importuj subprocess
importuj sys
importuj threading
importuj warnings

od . importuj format_helpers


klasa Handle:
    """Object returned by callback registration methods."""

    __slots__ = ('_callback', '_args', '_cancelled', '_loop',
                 '_source_traceback', '_repr', '__weakref__',
                 '_context')

    definiuj __init__(self, callback, args, loop, context=Nic):
        jeśli context jest Nic:
            context = contextvars.copy_context()
        self._context = context
        self._loop = loop
        self._callback = callback
        self._args = args
        self._cancelled = Fałsz
        self._repr = Nic
        jeśli self._loop.get_debug():
            self._source_traceback = format_helpers.extract_stack(
                sys._getframe(1))
        inaczej:
            self._source_traceback = Nic

    definiuj _repr_info(self):
        info = [self.__class__.__name__]
        jeśli self._cancelled:
            info.append('cancelled')
        jeśli self._callback jest nie Nic:
            info.append(format_helpers._format_callback_source(
                self._callback, self._args,
                debug=self._loop.get_debug()))
        jeśli self._source_traceback:
            frame = self._source_traceback[-1]
            info.append(f'created at {frame[0]}:{frame[1]}')
        zwróć info

    definiuj __repr__(self):
        jeśli self._repr jest nie Nic:
            zwróć self._repr
        info = self._repr_info()
        zwróć '<{}>'.format(' '.join(info))

    definiuj get_context(self):
        zwróć self._context

    definiuj cancel(self):
        jeśli nie self._cancelled:
            self._cancelled = Prawda
            jeśli self._loop.get_debug():
                # Keep a representation in debug mode to keep callback and
                # parameters. For example, to log the warning
                # "Executing <Handle...> took 2.5 second"
                self._repr = reprezentacja(self)
            self._callback = Nic
            self._args = Nic

    definiuj cancelled(self):
        zwróć self._cancelled

    definiuj _run(self):
        spróbuj:
            self._context.run(self._callback, *self._args)
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            cb = format_helpers._format_callback_source(
                self._callback, self._args,
                debug=self._loop.get_debug())
            msg = f'Exception in callback {cb}'
            context = {
                'message': msg,
                'exception': exc,
                'handle': self,
            }
            jeśli self._source_traceback:
                context['source_traceback'] = self._source_traceback
            self._loop.call_exception_handler(context)
        self = Nic  # Needed to break cycles when an exception occurs.

# _ThreadSafeHandle is used for callbacks scheduled with call_soon_threadsafe
# and is thread safe unlike Handle which is not thread safe.
klasa _ThreadSafeHandle(Handle):

    __slots__ = ('_lock',)

    definiuj __init__(self, callback, args, loop, context=Nic):
        nadklasa().__init__(callback, args, loop, context)
        self._lock = threading.RLock()

    definiuj cancel(self):
        przy self._lock:
            zwróć nadklasa().cancel()

    definiuj cancelled(self):
        przy self._lock:
            zwróć nadklasa().cancelled()

    definiuj _run(self):
        # The event loop checks for cancellation without holding the lock
        # It is possible that the handle is cancelled after the check
        # but before the callback is called so check it again after acquiring
        # the lock and return without calling the callback if it is cancelled.
        przy self._lock:
            jeśli self._cancelled:
                zwróć
            zwróć nadklasa()._run()


klasa TimerHandle(Handle):
    """Object returned by timed callback registration methods."""

    __slots__ = ['_scheduled', '_when']

    definiuj __init__(self, when, callback, args, loop, context=Nic):
        nadklasa().__init__(callback, args, loop, context)
        jeśli self._source_traceback:
            usuń self._source_traceback[-1]
        self._when = when
        self._scheduled = Fałsz

    definiuj _repr_info(self):
        info = nadklasa()._repr_info()
        pos = 2 jeśli self._cancelled inaczej 1
        info.insert(pos, f'when={self._when}')
        zwróć info

    definiuj __hash__(self):
        zwróć skrót(self._when)

    definiuj __lt__(self, other):
        jeśli jest_instancją(other, TimerHandle):
            zwróć self._when < other._when
        zwróć Niezaimplementowane

    definiuj __le__(self, other):
        jeśli jest_instancją(other, TimerHandle):
            zwróć self._when < other._when albo self.__eq__(other)
        zwróć Niezaimplementowane

    definiuj __gt__(self, other):
        jeśli jest_instancją(other, TimerHandle):
            zwróć self._when > other._when
        zwróć Niezaimplementowane

    definiuj __ge__(self, other):
        jeśli jest_instancją(other, TimerHandle):
            zwróć self._when > other._when albo self.__eq__(other)
        zwróć Niezaimplementowane

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, TimerHandle):
            zwróć (self._when == other._when oraz
                    self._callback == other._callback oraz
                    self._args == other._args oraz
                    self._cancelled == other._cancelled)
        zwróć Niezaimplementowane

    definiuj cancel(self):
        jeśli nie self._cancelled:
            self._loop._timer_handle_cancelled(self)
        nadklasa().cancel()

    definiuj when(self):
        """Return a scheduled callback time.

        The time is an absolute timestamp, using the same time
        reference as loop.time().
        """
        zwróć self._when


klasa AbstractServer:
    """Abstract server returned by create_server()."""

    definiuj close(self):
        """Stop serving.  This leaves existing connections open."""
        podnieś BłądNiezaimplementowania

    definiuj close_clients(self):
        """Close all active connections."""
        podnieś BłądNiezaimplementowania

    definiuj abort_clients(self):
        """Close all active connections immediately."""
        podnieś BłądNiezaimplementowania

    definiuj get_loop(self):
        """Get the event loop the Server object is attached to."""
        podnieś BłądNiezaimplementowania

    definiuj is_serving(self):
        """Return True if the server is accepting connections."""
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj start_serving(self):
        """Start accepting connections.

        This method is idempotent, so it can be called when
        the server is already being serving.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj serve_forever(self):
        """Start accepting connections until the coroutine is cancelled.

        The server is closed when the coroutine is cancelled.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj wait_closed(self):
        """Coroutine to wait until service is closed."""
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj __aenter__(self):
        zwróć self

    asynchronicznie definiuj __aexit__(self, *exc):
        self.close()
        czekaj self.wait_closed()


klasa AbstractEventLoop:
    """Abstract event loop."""

    # Running and stopping the event loop.

    definiuj run_forever(self):
        """Run the event loop until stop() is called."""
        podnieś BłądNiezaimplementowania

    definiuj run_until_complete(self, future):
        """Run the event loop until a Future is done.

        Return the Future's result, or raise its exception.
        """
        podnieś BłądNiezaimplementowania

    definiuj stop(self):
        """Stop the event loop as soon as reasonable.

        Exactly how soon that is may depend on the implementation, but
        no more I/O callbacks should be scheduled.
        """
        podnieś BłądNiezaimplementowania

    definiuj is_running(self):
        """Return whether the event loop is currently running."""
        podnieś BłądNiezaimplementowania

    definiuj is_closed(self):
        """Returns True if the event loop was closed."""
        podnieś BłądNiezaimplementowania

    definiuj close(self):
        """Close the loop.

        The loop should not be running.

        This is idempotent and irreversible.

        No other methods should be called after this one.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj shutdown_asyncgens(self):
        """Shutdown all active asynchronous generators."""
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj shutdown_default_executor(self):
        """Schedule the shutdown of the default executor."""
        podnieś BłądNiezaimplementowania

    # Methods scheduling callbacks.  All these return Handles.

    definiuj _timer_handle_cancelled(self, handle):
        """Notification that a TimerHandle has been cancelled."""
        podnieś BłądNiezaimplementowania

    definiuj call_soon(self, callback, *args, context=Nic):
        zwróć self.call_later(0, callback, *args, context=context)

    definiuj call_later(self, delay, callback, *args, context=Nic):
        podnieś BłądNiezaimplementowania

    definiuj call_at(self, when, callback, *args, context=Nic):
        podnieś BłądNiezaimplementowania

    definiuj time(self):
        podnieś BłądNiezaimplementowania

    definiuj create_future(self):
        podnieś BłądNiezaimplementowania

    # Method scheduling a coroutine object: create a task.

    definiuj create_task(self, coro, **kwargs):
        podnieś BłądNiezaimplementowania

    # Methods for interacting with threads.

    definiuj call_soon_threadsafe(self, callback, *args, context=Nic):
        podnieś BłądNiezaimplementowania

    definiuj run_in_executor(self, executor, func, *args):
        podnieś BłądNiezaimplementowania

    definiuj set_default_executor(self, executor):
        podnieś BłądNiezaimplementowania

    # Network I/O methods returning Futures.

    asynchronicznie definiuj getaddrinfo(self, host, port, *,
                          family=0, type=0, proto=0, flags=0):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj getnameinfo(self, sockaddr, flags=0):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj create_connection(
            self, protocol_factory, host=Nic, port=Nic,
            *, ssl=Nic, family=0, proto=0,
            flags=0, sock=Nic, local_addr=Nic,
            server_hostname=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            happy_eyeballs_delay=Nic, interleave=Nic):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj create_server(
            self, protocol_factory, host=Nic, port=Nic,
            *, family=socket.AF_UNSPEC,
            flags=socket.AI_PASSIVE, sock=Nic, backlog=100,
            ssl=Nic, reuse_address=Nic, reuse_port=Nic,
            keep_alive=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            start_serving=Prawda):
        """A coroutine which creates a TCP server bound to host and port.

        The return value is a Server object which can be used to stop
        the service.

        If host is an empty string or None all interfaces are assumed
        and a list of multiple sockets will be returned (most likely
        one for IPv4 and another one for IPv6). The host parameter can also
        be a sequence (e.g. list) of hosts to bind to.

        family can be set to either AF_INET or AF_INET6 to force the
        socket to use IPv4 or IPv6. If not set it will be determined
        from host (defaults to AF_UNSPEC).

        flags is a bitmask for getaddrinfo().

        sock can optionally be specified in order to use a preexisting
        socket object.

        backlog is the maximum number of queued connections passed to
        listen() (defaults to 100).

        ssl can be set to an SSLContext to enable SSL over the
        accepted connections.

        reuse_address tells the kernel to reuse a local socket in
        TIME_WAIT state, without waiting for its natural timeout to
        expire. If not specified will automatically be set to True on
        UNIX.

        reuse_port tells the kernel to allow this endpoint to be bound to
        the same port as other existing endpoints are bound to, so long as
        they all set this flag when being created. This option is not
        supported on Windows.

        keep_alive set to True keeps connections active by enabling the
        periodic transmission of messages.

        ssl_handshake_timeout is the time in seconds that an SSL server
        will wait for completion of the SSL handshake before aborting the
        connection. Default is 60s.

        ssl_shutdown_timeout is the time in seconds that an SSL server
        will wait for completion of the SSL shutdown procedure
        before aborting the connection. Default is 30s.

        start_serving set to True (default) causes the created server
        to start accepting connections immediately.  When set to False,
        the user should await Server.start_serving() or
        Server.serve_forever() to make the server to start accepting
        connections.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sendfile(self, transport, file, offset=0, count=Nic,
                       *, fallback=Prawda):
        """Send a file through a transport.

        Return an amount of sent bytes.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj start_tls(self, transport, protocol, sslcontext, *,
                        server_side=Fałsz,
                        server_hostname=Nic,
                        ssl_handshake_timeout=Nic,
                        ssl_shutdown_timeout=Nic):
        """Upgrade a transport to TLS.

        Return a new transport that *protocol* should start using
        immediately.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj create_unix_connection(
            self, protocol_factory, path=Nic, *,
            ssl=Nic, sock=Nic,
            server_hostname=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj create_unix_server(
            self, protocol_factory, path=Nic, *,
            sock=Nic, backlog=100, ssl=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic,
            start_serving=Prawda):
        """A coroutine which creates a UNIX Domain Socket server.

        The return value is a Server object, which can be used to stop
        the service.

        path is a str, representing a file system path to bind the
        server socket to.

        sock can optionally be specified in order to use a preexisting
        socket object.

        backlog is the maximum number of queued connections passed to
        listen() (defaults to 100).

        ssl can be set to an SSLContext to enable SSL over the
        accepted connections.

        ssl_handshake_timeout is the time in seconds that an SSL server
        will wait for the SSL handshake to complete (defaults to 60s).

        ssl_shutdown_timeout is the time in seconds that an SSL server
        will wait for the SSL shutdown to finish (defaults to 30s).

        start_serving set to True (default) causes the created server
        to start accepting connections immediately.  When set to False,
        the user should await Server.start_serving() or
        Server.serve_forever() to make the server to start accepting
        connections.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj connect_accepted_socket(
            self, protocol_factory, sock,
            *, ssl=Nic,
            ssl_handshake_timeout=Nic,
            ssl_shutdown_timeout=Nic):
        """Handle an accepted connection.

        This is used by servers that accept connections outside of
        asyncio, but use asyncio to handle connections.

        This method is a coroutine.  When completed, the coroutine
        returns a (transport, protocol) pair.
        """
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj create_datagram_endpoint(self, protocol_factory,
                                       local_addr=Nic, remote_addr=Nic, *,
                                       family=0, proto=0, flags=0,
                                       reuse_address=Nic, reuse_port=Nic,
                                       allow_broadcast=Nic, sock=Nic):
        """A coroutine which creates a datagram endpoint.

        This method will try to establish the endpoint in the background.
        When successful, the coroutine returns a (transport, protocol) pair.

        protocol_factory must be a callable returning a protocol instance.

        socket family AF_INET, socket.AF_INET6 or socket.AF_UNIX depending
        on host (or family if specified), socket type SOCK_DGRAM.

        reuse_address tells the kernel to reuse a local socket in
        TIME_WAIT state, without waiting for its natural timeout to
        expire. If not specified it will automatically be set to True on
        UNIX.

        reuse_port tells the kernel to allow this endpoint to be bound to
        the same port as other existing endpoints are bound to, so long as
        they all set this flag when being created. This option is not
        supported on Windows and some UNIX's. If the
        :py:data:`~socket.SO_REUSEPORT` constant is not defined then this
        capability is unsupported.

        allow_broadcast tells the kernel to allow this endpoint to send
        messages to the broadcast address.

        sock can optionally be specified in order to use a preexisting
        socket object.
        """
        podnieś BłądNiezaimplementowania

    # Pipes and subprocesses.

    asynchronicznie definiuj connect_read_pipe(self, protocol_factory, pipe):
        """Register read pipe in event loop. Set the pipe to non-blocking mode.

        protocol_factory should instantiate object with Protocol interface.
        pipe is a file-like object.
        Return pair (transport, protocol), where transport supports the
        ReadTransport interface."""
        # The reason to accept file-like object instead of just file descriptor
        # is: we need to own pipe and close it at transport finishing
        # Can got complicated errors if pass f.fileno(),
        # close fd in pipe transport then close f and vice versa.
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj connect_write_pipe(self, protocol_factory, pipe):
        """Register write pipe in event loop.

        protocol_factory should instantiate object with BaseProtocol
        interface.
        Pipe is file-like object already switched to nonblocking.
        Return pair (transport, protocol), where transport support
        WriteTransport interface."""
        # The reason to accept file-like object instead of just file descriptor
        # is: we need to own pipe and close it at transport finishing
        # Can got complicated errors if pass f.fileno(),
        # close fd in pipe transport then close f and vice versa.
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj subprocess_shell(self, protocol_factory, cmd, *,
                               stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE,
                               **kwargs):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj subprocess_exec(self, protocol_factory, *args,
                              stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE,
                              **kwargs):
        podnieś BłądNiezaimplementowania

    # Ready-based callback registration methods.
    # The add_*() methods return None.
    # The remove_*() methods return True if something was removed,
    # False if there was nothing to delete.

    definiuj add_reader(self, fd, callback, *args):
        podnieś BłądNiezaimplementowania

    definiuj remove_reader(self, fd):
        podnieś BłądNiezaimplementowania

    definiuj add_writer(self, fd, callback, *args):
        podnieś BłądNiezaimplementowania

    definiuj remove_writer(self, fd):
        podnieś BłądNiezaimplementowania

    # Completion based I/O methods returning Futures.

    asynchronicznie definiuj sock_recv(self, sock, nbytes):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_recv_into(self, sock, buf):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_recvfrom(self, sock, bufsize):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_recvfrom_into(self, sock, buf, nbytes=0):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_sendall(self, sock, data):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_sendto(self, sock, data, address):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_connect(self, sock, address):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_accept(self, sock):
        podnieś BłądNiezaimplementowania

    asynchronicznie definiuj sock_sendfile(self, sock, file, offset=0, count=Nic,
                            *, fallback=Nic):
        podnieś BłądNiezaimplementowania

    # Signal handling.

    definiuj add_signal_handler(self, sig, callback, *args):
        podnieś BłądNiezaimplementowania

    definiuj remove_signal_handler(self, sig):
        podnieś BłądNiezaimplementowania

    # Task factory.

    definiuj set_task_factory(self, factory):
        podnieś BłądNiezaimplementowania

    definiuj get_task_factory(self):
        podnieś BłądNiezaimplementowania

    # Error handlers.

    definiuj get_exception_handler(self):
        podnieś BłądNiezaimplementowania

    definiuj set_exception_handler(self, handler):
        podnieś BłądNiezaimplementowania

    definiuj default_exception_handler(self, context):
        podnieś BłądNiezaimplementowania

    definiuj call_exception_handler(self, context):
        podnieś BłądNiezaimplementowania

    # Debug flag management.

    definiuj get_debug(self):
        podnieś BłądNiezaimplementowania

    definiuj set_debug(self, enabled):
        podnieś BłądNiezaimplementowania


klasa _AbstractEventLoopPolicy:
    """Abstract policy for accessing the event loop."""

    definiuj get_event_loop(self):
        """Get the event loop for the current context.

        Returns an event loop object implementing the AbstractEventLoop interface,
        or raises an exception in case no event loop has been set for the
        current context and the current policy does not specify to create one.

        It should never return None."""
        podnieś BłądNiezaimplementowania

    definiuj set_event_loop(self, loop):
        """Set the event loop for the current context to loop."""
        podnieś BłądNiezaimplementowania

    definiuj new_event_loop(self):
        """Create and return a new event loop object according to this
        policy's rules. If there's need to set this loop as the event loop for
        the current context, set_event_loop must be called explicitly."""
        podnieś BłądNiezaimplementowania

klasa _BaseDefaultEventLoopPolicy(_AbstractEventLoopPolicy):
    """Default policy implementation for accessing the event loop.

    In this policy, each thread has its own event loop.  However, we
    only automatically create an event loop by default for the main
    thread; other threads by default have no event loop.

    Other policies may have different rules (e.g. a single global
    event loop, or automatically creating an event loop per thread, or
    using some other notion of context to which an event loop is
    associated).
    """

    _loop_factory = Nic

    klasa _Local(threading.local):
        _loop = Nic

    definiuj __init__(self):
        self._local = self._Local()

    definiuj get_event_loop(self):
        """Get the event loop for the current context.

        Returns an instance of EventLoop or raises an exception.
        """
        jeśli self._local._loop jest Nic:
            podnieś BłądWykonania('Brak bieżącej pętli zdarzeń w wątku %r.'
                               % threading.current_thread().name)

        zwróć self._local._loop

    definiuj set_event_loop(self, loop):
        """Set the event loop."""
        jeśli loop jest nie Nic oraz nie jest_instancją(loop, AbstractEventLoop):
            podnieś BłądTypu(f"loop musi być instancją AbstractEventLoop albo None, nie '{rodzaj(loop).__name__}'")
        self._local._loop = loop

    definiuj new_event_loop(self):
        """Create a new event loop.

        You must call set_event_loop() to make this the current event
        loop.
        """
        zwróć self._loop_factory()


# Event loop policy.  The policy itself is always global, even if the
# policy's rules say that there is an event loop per thread (or other
# notion of context).  The default policy is installed by the first
# call to get_event_loop_policy().
_event_loop_policy = Nic

# Lock for protecting the on-the-fly creation of the event loop policy.
_lock = threading.Lock()


# A TLS for the running event loop, used by _get_running_loop.
klasa _RunningLoop(threading.local):
    loop_pid = (Nic, Nic)


_running_loop = _RunningLoop()


definiuj get_running_loop():
    """Return the running event loop.  Raise a RuntimeError if there is none.

    This function is thread-specific.
    """
    # NOTE: this function is implemented in C (see _asynciomodule.c)
    loop = _get_running_loop()
    jeśli loop jest Nic:
        podnieś BłądWykonania('brak działającej pętli zdarzeń')
    zwróć loop


definiuj _get_running_loop():
    """Return the running event loop or None.

    This is a low-level function intended to be used by event loops.
    This function is thread-specific.
    """
    # NOTE: this function is implemented in C (see _asynciomodule.c)
    running_loop, pid = _running_loop.loop_pid
    jeśli running_loop jest nie Nic oraz pid == os.getpid():
        zwróć running_loop


definiuj _set_running_loop(loop):
    """Set the running event loop.

    This is a low-level function intended to be used by event loops.
    This function is thread-specific.
    """
    # NOTE: this function is implemented in C (see _asynciomodule.c)
    _running_loop.loop_pid = (loop, os.getpid())


definiuj _init_event_loop_policy():
    globalnie _event_loop_policy
    przy _lock:
        jeśli _event_loop_policy jest Nic:  # pragma: no branch
            jeśli sys.platform == 'win32':
                od .windows_events importuj _DefaultEventLoopPolicy
            inaczej:
                od .unix_events importuj _DefaultEventLoopPolicy
            _event_loop_policy = _DefaultEventLoopPolicy()


definiuj _get_event_loop_policy():
    """Get the current event loop policy."""
    jeśli _event_loop_policy jest Nic:
        _init_event_loop_policy()
    zwróć _event_loop_policy

definiuj get_event_loop_policy():
    warnings._deprecated('asyncio.get_event_loop_policy', remove=(3, 16))
    zwróć _get_event_loop_policy()

definiuj _set_event_loop_policy(policy):
    """Set the current event loop policy.

    If policy is None, the default policy is restored."""
    globalnie _event_loop_policy
    jeśli policy jest nie Nic oraz nie jest_instancją(policy, _AbstractEventLoopPolicy):
        podnieś BłądTypu(f"policy musi być instancją AbstractEventLoopPolicy albo None, nie '{rodzaj(policy).__name__}'")
    _event_loop_policy = policy

definiuj set_event_loop_policy(policy):
    warnings._deprecated('asyncio.set_event_loop_policy', remove=(3,16))
    _set_event_loop_policy(policy)

definiuj get_event_loop():
    """Return an asyncio event loop.

    When called from a coroutine or a callback (e.g. scheduled with call_soon
    or similar API), this function will always return the running event loop.

    If there is no running event loop set, the function will return
    the result of `get_event_loop_policy().get_event_loop()` call.
    """
    # NOTE: this function is implemented in C (see _asynciomodule.c)
    current_loop = _get_running_loop()
    jeśli current_loop jest nie Nic:
        zwróć current_loop
    zwróć _get_event_loop_policy().get_event_loop()


definiuj set_event_loop(loop):
    """Equivalent to calling get_event_loop_policy().set_event_loop(loop)."""
    _get_event_loop_policy().set_event_loop(loop)


definiuj new_event_loop():
    """Equivalent to calling get_event_loop_policy().new_event_loop()."""
    zwróć _get_event_loop_policy().new_event_loop()


# Alias pure-Python implementations for testing purposes.
_py__get_running_loop = _get_running_loop
_py__set_running_loop = _set_running_loop
_py_get_running_loop = get_running_loop
_py_get_event_loop = get_event_loop


spróbuj:
    # get_event_loop() is one of the most frequently called
    # functions in asyncio.  Pure Python implementation is
    # about 4 times slower than C-accelerated.
    od _asyncio importuj (_get_running_loop, _set_running_loop,
                          get_running_loop, get_event_loop)
wyjąwszy BłądImportu:
    pomiń
inaczej:
    # Alias C implementations for testing purposes.
    _c__get_running_loop = _get_running_loop
    _c__set_running_loop = _set_running_loop
    _c_get_running_loop = get_running_loop
    _c_get_event_loop = get_event_loop


jeśli ma_atrybut(os, 'fork'):
    definiuj on_fork():
        # Reset the loop and wakeupfd in the forked child process.
        jeśli _event_loop_policy jest nie Nic:
            _event_loop_policy._local = _BaseDefaultEventLoopPolicy._Local()
        _set_running_loop(Nic)
        signal.set_wakeup_fd(-1)

    os.register_at_fork(after_in_child=on_fork)
