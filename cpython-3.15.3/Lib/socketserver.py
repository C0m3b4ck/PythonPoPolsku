"""Generic socket server classes.

This module tries to capture the various aspects of defining a server:

For socket-based servers:

- address family:
        - AF_INET{,6}: IP (Internet Protocol) sockets (default)
        - AF_UNIX: Unix domain sockets
        - others, e.g. AF_DECNET are conceivable (see <socket.h>
- socket type:
        - SOCK_STREAM (reliable stream, e.g. TCP)
        - SOCK_DGRAM (datagrams, e.g. UDP)

For request-based servers (including socket-based):

- client address verification before further looking at the request
        (This is actually a hook for any processing that needs to look
         at the request before anything else, e.g. logging)
- how to handle multiple requests:
        - synchronous (one request is handled at a time)
        - forking (each request is handled by a new process)
        - threading (each request is handled by a new thread)

The classes in this module favor the server type that is simplest to
write: a synchronous TCP/IP server.  This is bad class design, but
saves some typing.  (There's also the issue that a deep class hierarchy
slows down method lookups.)

There are five classes in an inheritance diagram, four of which represent
synchronous servers of four types:

        +------------+
        | BaseServer |
        +------------+
              |
              v
        +-----------+        +------------------+
        | TCPServer |------->| UnixStreamServer |
        +-----------+        +------------------+
              |
              v
        +-----------+        +--------------------+
        | UDPServer |------->| UnixDatagramServer |
        +-----------+        +--------------------+

Note that UnixDatagramServer derives from UDPServer, not from
UnixStreamServer -- the only difference between an IP and a Unix
stream server is the address family, which is simply repeated in both
unix server classes.

Forking and threading versions of each type of server can be created
using the ForkingMixIn and ThreadingMixIn mix-in classes.  For
instance, a threading UDP server class is created as follows:

        class ThreadingUDPServer(ThreadingMixIn, UDPServer): pass

The Mix-in class must come first, since it overrides a method defined
in UDPServer! Setting the various member variables also changes
the behavior of the underlying server mechanism.

To implement a service, you must derive a class from
BaseRequestHandler and redefine its handle() method.  You can then run
various versions of the service by combining one of the server classes
with your request handler class.

The request handler class must be different for datagram or stream
services.  This can be hidden by using the request handler
subclasses StreamRequestHandler or DatagramRequestHandler.

Of course, you still have to use your head!

For instance, it makes no sense to use a forking server if the service
contains state in memory that can be modified by requests (since the
modifications in the child process would never reach the initial state
kept in the parent process and passed to each child).  In this case,
you can use a threading server, but you will probably have to use
locks to avoid two requests that come in nearly simultaneous to apply
conflicting changes to the server state.

On the other hand, if you are building e.g. an HTTP server, where all
data is stored externally (e.g. in the file system), a synchronous
class will essentially render the service "deaf" while one request is
being handled -- which may be for a very long time if a client is slow
to read all the data it has requested.  Here a threading or forking
server is appropriate.

In some cases, it may be appropriate to process part of a request
synchronously, but to finish processing in a forked child depending on
the request data.  This can be implemented by using a synchronous
server and doing an explicit fork in the request handler class
handle() method.

Another approach to handling multiple simultaneous requests in an
environment that supports neither threads nor fork (or where these are
too expensive or inappropriate for the service) is to maintain an
explicit table of partially finished requests and to use a selector to
decide which request to work on next (or whether to handle a new
incoming request).  This is particularly important for stream services
where each client can potentially be connected for a long time (if
threads or subprocesses cannot be used).

Future work:
- Standard classes for Sun RPC (which uses either UDP or TCP)
- Standard mix-in classes to implement various authentication
  and encryption schemes

XXX Open problems:
- What to do with out-of-band data?

BaseServer:
- split generic "request" functionality out into BaseServer class.
  Copyright (C) 2000  Luke Kenneth Casson Leighton <lkcl@samba.org>

  example: read entries from a SQL database (requires overriding
  get_request() to return a table entry from the database).
  entry is processed by a RequestHandlerClass.

"""

# Author of the BaseServer patch: Luke Kenneth Casson Leighton

importuj socket
importuj selectors
importuj os
importuj sys
importuj threading
od io importuj BufferedIOBase
od time importuj monotonic jako time

__all__ = ["BaseServer", "TCPServer", "UDPServer",
           "ThreadingUDPServer", "ThreadingTCPServer",
           "BaseRequestHandler", "StreamRequestHandler",
           "DatagramRequestHandler", "ThreadingMixIn"]
jeśli ma_atrybut(os, "fork"):
    __all__.extend(["ForkingUDPServer","ForkingTCPServer", "ForkingMixIn"])
jeśli ma_atrybut(socket, "AF_UNIX"):
    __all__.extend(["UnixStreamServer","UnixDatagramServer",
                    "ThreadingUnixStreamServer",
                    "ThreadingUnixDatagramServer"])
    jeśli ma_atrybut(os, "fork"):
        __all__.extend(["ForkingUnixStreamServer", "ForkingUnixDatagramServer"])

# poll/select have the advantage of not requiring any extra file descriptor,
# contrarily to epoll/kqueue (also, they require a single syscall).
jeśli ma_atrybut(selectors, 'PollSelector'):
    _ServerSelector = selectors.PollSelector
inaczej:
    _ServerSelector = selectors.SelectSelector


klasa BaseServer:

    """Base class for server classes.

    Methods for the caller:

    - __init__(server_address, RequestHandlerClass)
    - serve_forever(poll_interval=0.5)
    - shutdown()
    - handle_request()  # if you do not use serve_forever()
    - fileno() -> int   # for selector

    Methods that may be overridden:

    - server_bind()
    - server_activate()
    - get_request() -> request, client_address
    - handle_timeout()
    - verify_request(request, client_address)
    - server_close()
    - process_request(request, client_address)
    - shutdown_request(request)
    - close_request(request)
    - service_actions()
    - handle_error()

    Methods for derived classes:

    - finish_request(request, client_address)

    Class variables that may be overridden by derived classes or
    instances:

    - timeout
    - address_family
    - socket_type
    - allow_reuse_address
    - allow_reuse_port

    Instance variables:

    - RequestHandlerClass
    - socket

    """

    timeout = Nic

    definiuj __init__(self, server_address, RequestHandlerClass):
        """Constructor.  May be extended, do not override."""
        self.server_address = server_address
        self.RequestHandlerClass = RequestHandlerClass
        self.__is_shut_down = threading.Event()
        self.__shutdown_request = Fałsz

    definiuj server_activate(self):
        """Called by constructor to activate the server.

        May be overridden.

        """
        pomiń

    definiuj serve_forever(self, poll_interval=0.5):
        """Handle one request at a time until shutdown.

        Polls for shutdown every poll_interval seconds. Ignores
        self.timeout. If you need to do periodic tasks, do them in
        another thread.
        """
        self.__is_shut_down.clear()
        spróbuj:
            # XXX: Consider using another file descriptor or connecting to the
            # socket to wake this up instead of polling. Polling reduces our
            # responsiveness to a shutdown request and wastes cpu at all other
            # times.
            przy _ServerSelector() jako selector:
                selector.register(self, selectors.EVENT_READ)

                dopóki nie self.__shutdown_request:
                    ready = selector.select(poll_interval)
                    # bpo-35017: shutdown() called during select(), exit immediately.
                    jeśli self.__shutdown_request:
                        przerwij
                    jeśli ready:
                        self._handle_request_noblock()

                    self.service_actions()
        w_końcu:
            self.__shutdown_request = Fałsz
            self.__is_shut_down.set()

    definiuj shutdown(self):
        """Stops the serve_forever loop.

        Blocks until the loop has finished. This must be called while
        serve_forever() is running in another thread, or it will
        deadlock.
        """
        self.__shutdown_request = Prawda
        self.__is_shut_down.wait()

    definiuj service_actions(self):
        """Called by the serve_forever() loop.

        May be overridden by a subclass / Mixin to implement any code that
        needs to be run during the loop.
        """
        pomiń

    # The distinction between handling, getting, processing and finishing a
    # request is fairly arbitrary.  Remember:
    #
    # - handle_request() is the top-level call.  It calls selector.select(),
    #   get_request(), verify_request() and process_request()
    # - get_request() is different for stream or datagram sockets
    # - process_request() is the place that may fork a new process or create a
    #   new thread to finish the request
    # - finish_request() instantiates the request handler class; this
    #   constructor will handle the request all by itself

    definiuj handle_request(self):
        """Handle one request, possibly blocking.

        Respects self.timeout.
        """
        # Support people who used socket.settimeout() to escape
        # handle_request before self.timeout was available.
        timeout = self.socket.gettimeout()
        jeśli timeout jest Nic:
            timeout = self.timeout
        albo_jeśli self.timeout jest nie Nic:
            timeout = minimum(timeout, self.timeout)
        jeśli timeout jest nie Nic:
            deadline = time() + timeout

        # Wait until a request arrives or the timeout expires - the loop is
        # necessary to accommodate early wakeups due to EINTR.
        przy _ServerSelector() jako selector:
            selector.register(self, selectors.EVENT_READ)

            dopóki Prawda:
                jeśli selector.select(timeout):
                    zwróć self._handle_request_noblock()
                inaczej:
                    jeśli timeout jest nie Nic:
                        timeout = deadline - time()
                        jeśli timeout < 0:
                            zwróć self.handle_timeout()

    definiuj _handle_request_noblock(self):
        """Handle one request, without blocking.

        I assume that selector.select() has returned that the socket is
        readable before this function was called, so there should be no risk of
        blocking in get_request().
        """
        spróbuj:
            request, client_address = self.get_request()
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć
        jeśli self.verify_request(request, client_address):
            spróbuj:
                self.process_request(request, client_address)
            wyjąwszy Wyjątek:
                self.handle_error(request, client_address)
                self.shutdown_request(request)
            wyjąwszy:
                self.shutdown_request(request)
                podnieś
        inaczej:
            self.shutdown_request(request)

    definiuj handle_timeout(self):
        """Called if no new request arrives within self.timeout.

        Overridden by ForkingMixIn.
        """
        pomiń

    definiuj verify_request(self, request, client_address):
        """Verify the request.  May be overridden.

        Return True if we should proceed with this request.

        """
        zwróć Prawda

    definiuj process_request(self, request, client_address):
        """Call finish_request.

        Overridden by ForkingMixIn and ThreadingMixIn.

        """
        self.finish_request(request, client_address)
        self.shutdown_request(request)

    definiuj server_close(self):
        """Called to clean-up the server.

        May be overridden.

        """
        pomiń

    definiuj finish_request(self, request, client_address):
        """Finish one request by instantiating RequestHandlerClass."""
        self.RequestHandlerClass(request, client_address, self)

    definiuj shutdown_request(self, request):
        """Called to shutdown and close an individual request."""
        self.close_request(request)

    definiuj close_request(self, request):
        """Called to clean up an individual request."""
        pomiń

    definiuj handle_error(self, request, client_address):
        """Handle an error gracefully.  May be overridden.

        The default is to print a traceback and continue.

        """
        wyświetl('-'*40, file=sys.stderr)
        wyświetl('Exception occurred during processing of request from',
            client_address, file=sys.stderr)
        importuj traceback
        traceback.print_exc()
        wyświetl('-'*40, file=sys.stderr)

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        self.server_close()


klasa TCPServer(BaseServer):

    """Base class for various socket-based server classes.

    Defaults to synchronous IP stream (i.e., TCP).

    Methods for the caller:

    - __init__(server_address, RequestHandlerClass, bind_and_activate=True)
    - serve_forever(poll_interval=0.5)
    - shutdown()
    - handle_request()  # if you don't use serve_forever()
    - fileno() -> int   # for selector

    Methods that may be overridden:

    - server_bind()
    - server_activate()
    - get_request() -> request, client_address
    - handle_timeout()
    - verify_request(request, client_address)
    - process_request(request, client_address)
    - shutdown_request(request)
    - close_request(request)
    - handle_error()

    Methods for derived classes:

    - finish_request(request, client_address)

    Class variables that may be overridden by derived classes or
    instances:

    - timeout
    - address_family
    - socket_type
    - request_queue_size (only for stream sockets)
    - allow_reuse_address
    - allow_reuse_port

    Instance variables:

    - server_address
    - RequestHandlerClass
    - socket

    """

    address_family = socket.AF_INET

    socket_type = socket.SOCK_STREAM

    request_queue_size = pobierz_atrybut(socket, "SOMAXCONN", 5)

    allow_reuse_address = Fałsz

    allow_reuse_port = Fałsz

    definiuj __init__(self, server_address, RequestHandlerClass, bind_and_activate=Prawda):
        """Constructor.  May be extended, do not override."""
        BaseServer.__init__(self, server_address, RequestHandlerClass)
        self.socket = socket.socket(self.address_family,
                                    self.socket_type)
        jeśli bind_and_activate:
            spróbuj:
                self.server_bind()
                self.server_activate()
            wyjąwszy:
                self.server_close()
                podnieś

    definiuj server_bind(self):
        """Called by constructor to bind the socket.

        May be overridden.

        """
        jeśli self.allow_reuse_address oraz ma_atrybut(socket, "SO_REUSEADDR"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Since Linux 6.12.9, SO_REUSEPORT is not allowed
        # on other address families than AF_INET/AF_INET6.
        jeśli (
            self.allow_reuse_port oraz ma_atrybut(socket, "SO_REUSEPORT")
            oraz self.address_family wewnątrz (socket.AF_INET, socket.AF_INET6)
        ):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        self.socket.bind(self.server_address)
        self.server_address = self.socket.getsockname()

    definiuj server_activate(self):
        """Called by constructor to activate the server.

        May be overridden.

        """
        self.socket.listen(self.request_queue_size)

    definiuj server_close(self):
        """Called to clean-up the server.

        May be overridden.

        """
        self.socket.close()

    definiuj fileno(self):
        """Return socket file number.

        Interface required by selector.

        """
        zwróć self.socket.fileno()

    definiuj get_request(self):
        """Get the request and client address from the socket.

        May be overridden.

        """
        zwróć self.socket.accept()

    definiuj shutdown_request(self, request):
        """Called to shutdown and close an individual request."""
        spróbuj:
            #explicitly shutdown.  socket.close() merely releases
            #the socket and waits for GC to perform the actual close.
            request.shutdown(socket.SHUT_WR)
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń #some platforms may raise ENOTCONN here
        self.close_request(request)

    definiuj close_request(self, request):
        """Called to clean up an individual request."""
        request.close()


klasa UDPServer(TCPServer):

    """UDP server class."""

    allow_reuse_address = Fałsz

    allow_reuse_port = Fałsz

    socket_type = socket.SOCK_DGRAM

    max_packet_size = 8192

    definiuj get_request(self):
        data, client_addr = self.socket.recvfrom(self.max_packet_size)
        zwróć (data, self.socket), client_addr

    definiuj server_activate(self):
        # No need to call listen() for UDP.
        pomiń

    definiuj shutdown_request(self, request):
        # No need to shutdown anything.
        self.close_request(request)

    definiuj close_request(self, request):
        # No need to close anything.
        pomiń

jeśli ma_atrybut(os, "fork"):
    klasa ForkingMixIn:
        """Mix-in class to handle each request in a new process."""

        timeout = 300
        active_children = Nic
        max_children = 40
        # If true, server_close() waits until all child processes complete.
        block_on_close = Prawda

        definiuj collect_children(self, *, blocking=Fałsz):
            """Internal routine to wait for children that have exited."""
            jeśli self.active_children jest Nic:
                zwróć

            # If we're above the max number of children, wait and reap them until
            # we go back below threshold. Note that we use waitpid(-1) below to be
            # able to collect children in size(<defunct children>) syscalls instead
            # of size(<children>): the downside is that this might reap children
            # which we didn't spawn, which is why we only resort to this when we're
            # above max_children.
            dopóki długość(self.active_children) >= self.max_children:
                spróbuj:
                    pid, _ = os.waitpid(-1, 0)
                    self.active_children.discard(pid)
                wyjąwszy BłądProcesuPotomnego:
                    # we don't have any children, we're done
                    self.active_children.clear()
                wyjąwszy BłądSystemuOperacyjnego:
                    przerwij

            # Now reap all defunct children.
            dla pid wewnątrz self.active_children.copy():
                spróbuj:
                    flags = 0 jeśli blocking inaczej os.WNOHANG
                    pid, _ = os.waitpid(pid, flags)
                    # if the child hasn't exited yet, pid will be 0 and ignored by
                    # discard() below
                    self.active_children.discard(pid)
                wyjąwszy BłądProcesuPotomnego:
                    # someone else reaped it
                    self.active_children.discard(pid)
                wyjąwszy BłądSystemuOperacyjnego:
                    pomiń

        definiuj handle_timeout(self):
            """Wait for zombies after self.timeout seconds of inactivity.

            May be extended, do not override.
            """
            self.collect_children()

        definiuj service_actions(self):
            """Collect the zombie child processes regularly in the ForkingMixIn.

            service_actions is called in the BaseServer's serve_forever loop.
            """
            self.collect_children()

        definiuj process_request(self, request, client_address):
            """Fork a new subprocess to process the request."""
            pid = os.fork()
            jeśli pid:
                # Parent process
                jeśli self.active_children jest Nic:
                    self.active_children = zbiór()
                self.active_children.add(pid)
                self.close_request(request)
                zwróć
            inaczej:
                # Child process.
                # This must never return, hence os._exit()!
                status = 1
                spróbuj:
                    self.finish_request(request, client_address)
                    status = 0
                wyjąwszy Wyjątek:
                    self.handle_error(request, client_address)
                w_końcu:
                    spróbuj:
                        self.shutdown_request(request)
                    w_końcu:
                        os._exit(status)

        definiuj server_close(self):
            nadklasa().server_close()
            self.collect_children(blocking=self.block_on_close)


klasa _Threads(lista):
    """
    Joinable list of all non-daemon threads.
    """
    definiuj append(self, thread):
        self.reap()
        jeśli thread.daemon:
            zwróć
        nadklasa().append(thread)

    definiuj pop_all(self):
        self[:], result = [], self[:]
        zwróć result

    definiuj join(self):
        dla thread wewnątrz self.pop_all():
            thread.join()

    definiuj reap(self):
        self[:] = (thread dla thread wewnątrz self jeśli thread.is_alive())


klasa _NoThreads:
    """
    Degenerate version of _Threads.
    """
    definiuj append(self, thread):
        pomiń

    definiuj join(self):
        pomiń


klasa ThreadingMixIn:
    """Mix-in class to handle each request in a new thread."""

    # Decides how threads will act upon termination of the
    # main process
    daemon_threads = Fałsz
    # If true, server_close() waits until all non-daemonic threads terminate.
    block_on_close = Prawda
    # Threads object
    # used by server_close() to wait for all threads completion.
    _threads = _NoThreads()

    definiuj process_request_thread(self, request, client_address):
        """Same as in BaseServer but as a thread.

        In addition, exception handling is done here.

        """
        spróbuj:
            self.finish_request(request, client_address)
        wyjąwszy Wyjątek:
            self.handle_error(request, client_address)
        w_końcu:
            self.shutdown_request(request)

    definiuj process_request(self, request, client_address):
        """Start a new thread to process the request."""
        jeśli self.block_on_close:
            zmienne(self).setdefault('_threads', _Threads())
        t = threading.Thread(target = self.process_request_thread,
                             args = (request, client_address))
        t.daemon = self.daemon_threads
        self._threads.append(t)
        t.start()

    definiuj server_close(self):
        nadklasa().server_close()
        self._threads.join()


jeśli ma_atrybut(os, "fork"):
    klasa ForkingUDPServer(ForkingMixIn, UDPServer): pomiń
    klasa ForkingTCPServer(ForkingMixIn, TCPServer): pomiń

klasa ThreadingUDPServer(ThreadingMixIn, UDPServer): pomiń
klasa ThreadingTCPServer(ThreadingMixIn, TCPServer): pomiń

jeśli ma_atrybut(socket, 'AF_UNIX'):

    klasa UnixStreamServer(TCPServer):
        address_family = socket.AF_UNIX

    klasa UnixDatagramServer(UDPServer):
        address_family = socket.AF_UNIX

    klasa ThreadingUnixStreamServer(ThreadingMixIn, UnixStreamServer): pomiń

    klasa ThreadingUnixDatagramServer(ThreadingMixIn, UnixDatagramServer): pomiń

    jeśli ma_atrybut(os, "fork"):
        klasa ForkingUnixStreamServer(ForkingMixIn, UnixStreamServer): pomiń

        klasa ForkingUnixDatagramServer(ForkingMixIn, UnixDatagramServer): pomiń

klasa BaseRequestHandler:

    """Base class for request handler classes.

    This class is instantiated for each request to be handled.  The
    constructor sets the instance variables request, client_address
    and server, and then calls the handle() method.  To implement a
    specific service, all you need to do is to derive a class which
    defines a handle() method.

    The handle() method can find the request as self.request, the
    client address as self.client_address, and the server (in case it
    needs access to per-server information) as self.server.  Since a
    separate instance is created for each request, the handle() method
    can define other arbitrary instance variables.

    """

    definiuj __init__(self, request, client_address, server):
        self.request = request
        self.client_address = client_address
        self.server = server
        self.setup()
        spróbuj:
            self.handle()
        w_końcu:
            self.finish()

    definiuj setup(self):
        pomiń

    definiuj handle(self):
        pomiń

    definiuj finish(self):
        pomiń


# The following two classes make it possible to use the same service
# class for stream or datagram servers.
# Each class sets up these instance variables:
# - rfile: a file object from which receives the request is read
# - wfile: a file object to which the reply is written
# When the handle() method returns, wfile is flushed properly


klasa StreamRequestHandler(BaseRequestHandler):

    """Define self.rfile and self.wfile for stream sockets."""

    # Default buffer sizes for rfile, wfile.
    # We default rfile to buffered because otherwise it could be
    # really slow for large data (a getc() call per byte); we make
    # wfile unbuffered because (a) often after a write() we want to
    # read and we need to flush the line; (b) big writes to unbuffered
    # files are typically optimized by stdio even when big reads
    # aren't.
    rbufsize = -1
    wbufsize = 0

    # A timeout to apply to the request socket, if not None.
    timeout = Nic

    # Disable nagle algorithm for this socket, if True.
    # Use only when wbufsize != 0, to avoid small packets.
    disable_nagle_algorithm = Fałsz

    definiuj setup(self):
        self.connection = self.request
        jeśli self.timeout jest nie Nic:
            self.connection.settimeout(self.timeout)
        jeśli self.disable_nagle_algorithm:
            self.connection.setsockopt(socket.IPPROTO_TCP,
                                       socket.TCP_NODELAY, Prawda)
        self.rfile = self.connection.makefile('rb', self.rbufsize)
        jeśli self.wbufsize == 0:
            self.wfile = _SocketWriter(self.connection)
        inaczej:
            self.wfile = self.connection.makefile('wb', self.wbufsize)

    definiuj finish(self):
        jeśli nie self.wfile.closed:
            spróbuj:
                self.wfile.flush()
            wyjąwszy socket.error:
                # A final socket error may have occurred here, such as
                # the local error ECONNABORTED.
                pomiń
        self.wfile.close()
        self.rfile.close()

klasa _SocketWriter(BufferedIOBase):
    """Simple writable BufferedIOBase implementation for a socket

    Does not hold data in a buffer, avoiding any need to call flush()."""

    definiuj __init__(self, sock):
        self._sock = sock

    definiuj writable(self):
        zwróć Prawda

    definiuj write(self, b):
        self._sock.sendall(b)
        przy widok_pamięci(b) jako view:
            zwróć view.nbytes

    definiuj fileno(self):
        zwróć self._sock.fileno()

klasa DatagramRequestHandler(BaseRequestHandler):

    """Define self.rfile and self.wfile for datagram sockets."""

    definiuj setup(self):
        od io importuj BytesIO
        self.packet, self.socket = self.request
        self.rfile = BytesIO(self.packet)
        self.wfile = BytesIO()

    definiuj finish(self):
        self.socket.sendto(self.wfile.getvalue(), self.client_address)


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "0.4"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
