__all__ = (
    'StreamReader', 'StreamWriter', 'StreamReaderProtocol',
    'open_connection', 'start_server')

importuj collections
importuj socket
importuj sys
importuj warnings
importuj weakref

jeśli ma_atrybut(socket, 'AF_UNIX'):
    __all__ += ('open_unix_connection', 'start_unix_server')

od . importuj coroutines
od . importuj events
od . importuj exceptions
od . importuj format_helpers
od . importuj protocols
od .log importuj logger
od .tasks importuj sleep


_DEFAULT_LIMIT = 2 ** 16  # 64 KiB


asynchronicznie definiuj open_connection(host=Nic, port=Nic, *,
                          limit=_DEFAULT_LIMIT, **kwds):
    """A wrapper for create_connection() returning a (reader, writer) pair.

    The reader returned is a StreamReader instance; the writer is a
    StreamWriter instance.

    The arguments are all the usual arguments to create_connection()
    except protocol_factory; most common are positional host and port,
    with various optional keyword arguments following.

    Additional optional keyword arguments are loop (to set the event loop
    instance to use) and limit (to set the buffer limit passed to the
    StreamReader).

    (If you want to customize the StreamReader and/or
    StreamReaderProtocol classes, just copy the code -- there's
    really nothing special here except some convenience.)
    """
    loop = events.get_running_loop()
    reader = StreamReader(limit=limit, loop=loop)
    protocol = StreamReaderProtocol(reader, loop=loop)
    transport, _ = czekaj loop.create_connection(
        lambda: protocol, host, port, **kwds)
    writer = StreamWriter(transport, protocol, reader, loop)
    zwróć reader, writer


asynchronicznie definiuj start_server(client_connected_cb, host=Nic, port=Nic, *,
                       limit=_DEFAULT_LIMIT, **kwds):
    """Start a socket server, call back for each client connected.

    The first parameter, `client_connected_cb`, takes two parameters:
    client_reader, client_writer.  client_reader is a StreamReader
    object, while client_writer is a StreamWriter object.  This
    parameter can either be a plain callback function or a coroutine;
    if it is a coroutine, it will be automatically converted into a
    Task.

    The rest of the arguments are all the usual arguments to
    loop.create_server() except protocol_factory; most common are
    positional host and port, with various optional keyword arguments
    following.  The return value is the same as loop.create_server().

    Additional optional keyword argument is limit (to set the buffer
    limit passed to the StreamReader).

    The return value is the same as loop.create_server(), i.e. a
    Server object which can be used to stop the service.
    """
    loop = events.get_running_loop()

    definiuj factory():
        reader = StreamReader(limit=limit, loop=loop)
        protocol = StreamReaderProtocol(reader, client_connected_cb,
                                        loop=loop)
        zwróć protocol

    zwróć czekaj loop.create_server(factory, host, port, **kwds)


jeśli ma_atrybut(socket, 'AF_UNIX'):
    # UNIX Domain Sockets are supported on this platform

    asynchronicznie definiuj open_unix_connection(path=Nic, *,
                                   limit=_DEFAULT_LIMIT, **kwds):
        """Similar to `open_connection` but works with UNIX Domain Sockets."""
        loop = events.get_running_loop()

        reader = StreamReader(limit=limit, loop=loop)
        protocol = StreamReaderProtocol(reader, loop=loop)
        transport, _ = czekaj loop.create_unix_connection(
            lambda: protocol, path, **kwds)
        writer = StreamWriter(transport, protocol, reader, loop)
        zwróć reader, writer

    asynchronicznie definiuj start_unix_server(client_connected_cb, path=Nic, *,
                                limit=_DEFAULT_LIMIT, **kwds):
        """Similar to `start_server` but works with UNIX Domain Sockets."""
        loop = events.get_running_loop()

        definiuj factory():
            reader = StreamReader(limit=limit, loop=loop)
            protocol = StreamReaderProtocol(reader, client_connected_cb,
                                            loop=loop)
            zwróć protocol

        zwróć czekaj loop.create_unix_server(factory, path, **kwds)


klasa FlowControlMixin(protocols.Protocol):
    """Reusable flow control logic for StreamWriter.drain().

    This implements the protocol methods pause_writing(),
    resume_writing() and connection_lost().  If the subclass overrides
    these it must call the super methods.

    StreamWriter.drain() must wait for _drain_helper() coroutine.
    """

    definiuj __init__(self, loop=Nic):
        jeśli loop jest Nic:
            self._loop = events.get_event_loop()
        inaczej:
            self._loop = loop
        self._paused = Fałsz
        self._drain_waiters = collections.deque()
        self._connection_lost = Fałsz

    definiuj pause_writing(self):
        zapewnij nie self._paused
        self._paused = Prawda
        jeśli self._loop.get_debug():
            logger.debug("%r pauses writing", self)

    definiuj resume_writing(self):
        zapewnij self._paused
        self._paused = Fałsz
        jeśli self._loop.get_debug():
            logger.debug("%r resumes writing", self)

        dla waiter wewnątrz self._drain_waiters:
            jeśli nie waiter.done():
                waiter.set_result(Nic)

    definiuj connection_lost(self, exc):
        self._connection_lost = Prawda
        # Wake up the writer(s) if currently paused.
        jeśli nie self._paused:
            zwróć

        dla waiter wewnątrz self._drain_waiters:
            jeśli nie waiter.done():
                jeśli exc jest Nic:
                    waiter.set_result(Nic)
                inaczej:
                    waiter.set_exception(exc)

    asynchronicznie definiuj _drain_helper(self):
        jeśli self._connection_lost:
            podnieś BłądZerwanegoPołączenia('połączenie utracone')
        jeśli nie self._paused:
            zwróć
        waiter = self._loop.create_future()
        self._drain_waiters.append(waiter)
        spróbuj:
            czekaj waiter
        w_końcu:
            self._drain_waiters.remove(waiter)

    definiuj _get_close_waiter(self, stream):
        podnieś BłądNiezaimplementowania


klasa StreamReaderProtocol(FlowControlMixin, protocols.Protocol):
    """Helper class to adapt between Protocol and StreamReader.

    (This is a helper class instead of making StreamReader itself a
    Protocol subclass, because the StreamReader has other potential
    uses, and to prevent the user of the StreamReader to accidentally
    call inappropriate methods of the protocol.)
    """

    _source_traceback = Nic

    definiuj __init__(self, stream_reader, client_connected_cb=Nic, loop=Nic):
        nadklasa().__init__(loop=loop)
        jeśli stream_reader jest nie Nic:
            self._stream_reader_wr = weakref.ref(stream_reader)
            self._source_traceback = stream_reader._source_traceback
        inaczej:
            self._stream_reader_wr = Nic
        jeśli client_connected_cb jest nie Nic:
            # This is a stream created by the `create_server()` function.
            # Keep a strong reference to the reader until a connection
            # is established.
            self._strong_reader = stream_reader
        self._reject_connection = Fałsz
        self._task = Nic
        self._transport = Nic
        self._client_connected_cb = client_connected_cb
        self._over_ssl = Fałsz
        self._closed = self._loop.create_future()

    @właściwość
    definiuj _stream_reader(self):
        jeśli self._stream_reader_wr jest Nic:
            zwróć Nic
        zwróć self._stream_reader_wr()

    definiuj _replace_transport(self, transport):
        self._transport = transport
        self._over_ssl = transport.get_extra_info('sslcontext') jest nie Nic
        reader = self._stream_reader
        jeśli reader jest nie Nic:
            reader._replace_transport(transport)

    definiuj connection_made(self, transport):
        jeśli self._reject_connection:
            context = {
                'message': ('An open stream was garbage collected prior to '
                            'establishing network connection; '
                            'call "stream.close()" explicitly.')
            }
            jeśli self._source_traceback:
                context['source_traceback'] = self._source_traceback
            self._loop.call_exception_handler(context)
            transport.abort()
            zwróć
        self._transport = transport
        reader = self._stream_reader
        jeśli reader jest nie Nic:
            reader.set_transport(transport)
        self._over_ssl = transport.get_extra_info('sslcontext') jest nie Nic
        jeśli self._client_connected_cb jest nie Nic:
            writer = StreamWriter(transport, self, reader, self._loop)
            spróbuj:
                res = self._client_connected_cb(reader, writer)
            wyjąwszy Wyjątek jako exc:
                self._loop.call_exception_handler({
                    'message': 'Unhandled exception in client_connected_cb',
                    'exception': exc,
                    'transport': transport,
                })
                transport.close()
                self._strong_reader = Nic
                zwróć
            jeśli coroutines.iscoroutine(res):
                definiuj callback(task):
                    jeśli task.cancelled():
                        transport.close()
                        zwróć
                    exc = task.exception()
                    jeśli exc jest nie Nic:
                        self._loop.call_exception_handler({
                            'message': 'Unhandled exception in client_connected_cb',
                            'exception': exc,
                            'transport': transport,
                        })
                        transport.close()

                self._task = self._loop.create_task(res)
                self._task.add_done_callback(callback)

            self._strong_reader = Nic

    definiuj connection_lost(self, exc):
        reader = self._stream_reader
        jeśli reader jest nie Nic:
            jeśli exc jest Nic:
                reader.feed_eof()
            inaczej:
                reader.set_exception(exc)
        jeśli nie self._closed.done():
            jeśli exc jest Nic:
                self._closed.set_result(Nic)
            inaczej:
                self._closed.set_exception(exc)
        nadklasa().connection_lost(exc)
        self._stream_reader_wr = Nic
        self._task = Nic
        self._transport = Nic

    definiuj data_received(self, data):
        reader = self._stream_reader
        jeśli reader jest nie Nic:
            reader.feed_data(data)

    definiuj eof_received(self):
        reader = self._stream_reader
        jeśli reader jest nie Nic:
            reader.feed_eof()
        jeśli self._over_ssl:
            # Prevent a warning in SSLProtocol.eof_received:
            # "returning true from eof_received()
            # has no effect when using ssl"
            zwróć Fałsz
        zwróć Prawda

    definiuj _get_close_waiter(self, stream):
        zwróć self._closed

    definiuj __del__(self):
        # Prevent reports about unhandled exceptions.
        # Better than self._closed._log_traceback = False hack
        spróbuj:
            closed = self._closed
        wyjąwszy BłądAtrybutu:
            pomiń  # failed constructor
        inaczej:
            jeśli closed.done() oraz nie closed.cancelled():
                closed.exception()


klasa StreamWriter:
    """Wraps a Transport.

    This exposes write(), writelines(), [can_]write_eof(),
    get_extra_info() and close().  It adds drain() which returns an
    optional Future on which you can wait for flow control.  It also
    adds a transport property which references the Transport
    directly.
    """

    definiuj __init__(self, transport, protocol, reader, loop):
        self._transport = transport
        self._protocol = protocol
        # drain() expects that the reader has an exception() method
        zapewnij reader jest Nic albo jest_instancją(reader, StreamReader)
        self._reader = reader
        self._loop = loop
        self._complete_fut = self._loop.create_future()
        self._complete_fut.set_result(Nic)

    definiuj __repr__(self):
        info = [self.__class__.__name__, f'transport={self._transport!r}']
        jeśli self._reader jest nie Nic:
            info.append(f'reader={self._reader!r}')
        zwróć '<{}>'.format(' '.join(info))

    @właściwość
    definiuj transport(self):
        zwróć self._transport

    definiuj write(self, data):
        self._transport.write(data)

    definiuj writelines(self, data):
        self._transport.writelines(data)

    definiuj write_eof(self):
        zwróć self._transport.write_eof()

    definiuj can_write_eof(self):
        zwróć self._transport.can_write_eof()

    definiuj close(self):
        zwróć self._transport.close()

    definiuj is_closing(self):
        zwróć self._transport.is_closing()

    asynchronicznie definiuj wait_closed(self):
        czekaj self._protocol._get_close_waiter(self)

    definiuj get_extra_info(self, name, default=Nic):
        zwróć self._transport.get_extra_info(name, default)

    asynchronicznie definiuj drain(self):
        """Flush the write buffer.

        The intended use is to write

          w.write(data)
          await w.drain()
        """
        jeśli self._reader jest nie Nic:
            exc = self._reader.exception()
            jeśli exc jest nie Nic:
                podnieś exc
        jeśli self._transport.is_closing():
            # Wait for protocol.connection_lost() call
            # Raise connection closing error if any,
            # ConnectionResetError otherwise
            # Yield to the event loop so connection_lost() may be
            # called.  Without this, _drain_helper() would return
            # immediately, and code that calls
            #     write(...); await drain()
            # in a loop would never call connection_lost(), so it
            # would not see an error when the socket is closed.
            czekaj sleep(0)
        czekaj self._protocol._drain_helper()

    asynchronicznie definiuj start_tls(self, sslcontext, *,
                        server_hostname=Nic,
                        ssl_handshake_timeout=Nic,
                        ssl_shutdown_timeout=Nic):
        """Upgrade an existing stream-based connection to TLS."""
        server_side = self._protocol._client_connected_cb jest nie Nic
        protocol = self._protocol
        czekaj self.drain()
        new_transport = czekaj self._loop.start_tls(  # type: ignore
            self._transport, protocol, sslcontext,
            server_side=server_side, server_hostname=server_hostname,
            ssl_handshake_timeout=ssl_handshake_timeout,
            ssl_shutdown_timeout=ssl_shutdown_timeout)
        self._transport = new_transport
        protocol._replace_transport(new_transport)

    definiuj __del__(self, warnings=warnings):
        jeśli nie self._transport.is_closing():
            jeśli self._loop.is_closed():
                warnings.warn("loop is closed", OstrzeżenieZasobów)
            inaczej:
                self.close()
                warnings.warn(f"niezamknięty {self!r}", OstrzeżenieZasobów)

klasa StreamReader:

    _source_traceback = Nic

    definiuj __init__(self, limit=_DEFAULT_LIMIT, loop=Nic):
        # The line length limit is  a security feature;
        # it also doubles as half the buffer limit.

        jeśli limit <= 0:
            podnieś BłądWartości('limit nie może wynosić <= 0')

        self._limit = limit
        jeśli loop jest Nic:
            self._loop = events.get_event_loop()
        inaczej:
            self._loop = loop
        self._buffer = tablica_bajtów()
        self._eof = Fałsz    # Whether we're done.
        self._waiter = Nic  # A future used by _wait_for_data()
        self._exception = Nic
        self._transport = Nic
        self._paused = Fałsz
        jeśli self._loop.get_debug():
            self._source_traceback = format_helpers.extract_stack(
                sys._getframe(1))

    definiuj __repr__(self):
        info = ['StreamReader']
        jeśli self._buffer:
            info.append(f'{długość(self._buffer)} bytes')
        jeśli self._eof:
            info.append('eof')
        jeśli self._limit != _DEFAULT_LIMIT:
            info.append(f'limit={self._limit}')
        jeśli self._waiter:
            info.append(f'waiter={self._waiter!r}')
        jeśli self._exception:
            info.append(f'exception={self._exception!r}')
        jeśli self._transport:
            info.append(f'transport={self._transport!r}')
        jeśli self._paused:
            info.append('paused')
        zwróć '<{}>'.format(' '.join(info))

    definiuj exception(self):
        zwróć self._exception

    definiuj set_exception(self, exc):
        self._exception = exc

        waiter = self._waiter
        jeśli waiter jest nie Nic:
            self._waiter = Nic
            jeśli nie waiter.cancelled():
                waiter.set_exception(exc)

    definiuj _wakeup_waiter(self):
        """Wakeup read*() functions waiting for data or EOF."""
        waiter = self._waiter
        jeśli waiter jest nie Nic:
            self._waiter = Nic
            jeśli nie waiter.cancelled():
                waiter.set_result(Nic)

    definiuj set_transport(self, transport):
        zapewnij self._transport jest Nic, 'Transport already set'
        self._transport = transport

    definiuj _replace_transport(self, transport):
        zapewnij self._transport jest nie Nic, 'Transport not set'
        self._transport = transport

    definiuj _maybe_resume_transport(self):
        jeśli self._paused oraz długość(self._buffer) <= self._limit:
            self._paused = Fałsz
            self._transport.resume_reading()

    definiuj feed_eof(self):
        self._eof = Prawda
        self._wakeup_waiter()

    definiuj at_eof(self):
        """Return True if the buffer is empty and 'feed_eof' was called."""
        zwróć self._eof oraz nie self._buffer

    definiuj feed_data(self, data):
        zapewnij nie self._eof, 'feed_data after feed_eof'

        jeśli nie data:
            zwróć

        self._buffer.extend(data)
        self._wakeup_waiter()

        jeśli (self._transport jest nie Nic oraz
                nie self._paused oraz
                długość(self._buffer) > 2 * self._limit):
            spróbuj:
                self._transport.pause_reading()
            wyjąwszy BłądNiezaimplementowania:
                # The transport can't be paused.
                # We'll just have to buffer all data.
                # Forget the transport so we don't keep trying.
                self._transport = Nic
            inaczej:
                self._paused = Prawda

    asynchronicznie definiuj _wait_for_data(self, func_name):
        """Wait until feed_data() or feed_eof() is called.

        If stream was paused, automatically resume it.
        """
        # StreamReader uses a future to link the protocol feed_data() method
        # to a read coroutine. Running two read coroutines at the same time
        # would have an unexpected behaviour. It would not possible to know
        # which coroutine would get the next data.
        jeśli self._waiter jest nie Nic:
            podnieś BłądWykonania(
                f'{func_name}() wywołano, gdy inna korutyna już oczekiwała na przychodzące dane')

        zapewnij nie self._eof, '_wait_for_data after EOF'

        # Waiting for data while paused will make deadlock, so prevent it.
        # This is essential for readexactly(n) for case when n > self._limit.
        jeśli self._paused:
            self._paused = Fałsz
            self._transport.resume_reading()

        self._waiter = self._loop.create_future()
        spróbuj:
            czekaj self._waiter
        w_końcu:
            self._waiter = Nic

    asynchronicznie definiuj readline(self):
        r"""Read chunk of data from the stream until newline (b'\n') is found.

        On success, return chunk that ends with newline.  If only partial
        line can be read due to EOF, return incomplete line without
        terminating newline.  When EOF was reached while no bytes read,
        empty bytes object is returned.

        If limit is reached, ValueError will be raised.  In that case, if
        newline was found, complete line including newline will be removed
        from internal buffer.  Else, internal buffer will be cleared.
        Limit is compared against part of the line without newline.

        If stream was paused, this function will automatically resume it if
        needed.
        """
        sep = b'\n'
        seplen = długość(sep)
        spróbuj:
            line = czekaj self.readuntil(sep)
        wyjąwszy exceptions.IncompleteReadError jako e:
            zwróć e.partial
        wyjąwszy exceptions.LimitOverrunError jako e:
            jeśli self._buffer.startswith(sep, e.consumed):
                usuń self._buffer[:e.consumed + seplen]
            inaczej:
                self._buffer.clear()
            self._maybe_resume_transport()
            podnieś BłądWartości(e.args[0])
        zwróć line

    asynchronicznie definiuj readuntil(self, separator=b'\n'):
        """Read data from the stream until ``separator`` is found.

        On success, the data and separator will be removed from the
        internal buffer (consumed). Returned data will include the
        separator at the end.

        Configured stream limit is used to check result. Limit sets the
        maximal length of data that can be returned, not counting the
        separator.

        If an EOF occurs and the complete separator is still not found,
        an IncompleteReadError exception will be raised, and the internal
        buffer will be reset.  The IncompleteReadError.partial attribute
        may contain the separator partially.

        If the data cannot be read because of over limit, a
        LimitOverrunError exception  will be raised, and the data
        will be left in the internal buffer, so it can be read again.

        The ``separator`` may also be a tuple of separators. In this
        case the return value will be the shortest possible that has any
        separator as the suffix. For the purposes of LimitOverrunError,
        the shortest possible separator is considered to be the one that
        matched.
        """
        jeśli jest_instancją(separator, krotka):
            # Makes sure shortest matches wins
            separator = posortuj(separator, key=długość)
        inaczej:
            separator = [separator]
        jeśli nie separator:
            podnieś BłądWartości('separator powinien zawierać co najmniej jeden element')
        min_seplen = długość(separator[0])
        max_seplen = długość(separator[-1])
        jeśli min_seplen == 0:
            podnieś BłądWartości('separator powinien być co najmniej jedno-bajtowym łańcuchem')

        jeśli self._exception jest nie Nic:
            podnieś self._exception

        # Consume whole buffer except last bytes, which length is
        # one less than max_seplen. Let's check corner cases with
        # separator[-1]='SEPARATOR':
        # * we have received almost complete separator (without last
        #   byte). i.e buffer='some textSEPARATO'. In this case we
        #   can safely consume max_seplen - 1 bytes.
        # * last byte of buffer is first byte of separator, i.e.
        #   buffer='abcdefghijklmnopqrS'. We may safely consume
        #   everything except that last byte, but this require to
        #   analyze bytes of buffer that match partial separator.
        #   This is slow and/or require FSM. For this case our
        #   implementation is not optimal, since require rescanning
        #   of data that is known to not belong to separator. In
        #   real world, separator will not be so long to notice
        #   performance problems. Even when reading MIME-encoded
        #   messages :)

        # `offset` is the number of bytes from the beginning of the buffer
        # where there is no occurrence of any `separator`.
        offset = 0

        # Loop until we find a `separator` in the buffer, exceed the buffer size,
        # or an EOF has happened.
        dopóki Prawda:
            buflen = długość(self._buffer)

            # Check if we now have enough data in the buffer for shortest
            # separator to fit.
            jeśli buflen - offset >= min_seplen:
                match_start = Nic
                match_end = Nic
                dla sep wewnątrz separator:
                    isep = self._buffer.find(sep, offset)

                    jeśli isep != -1:
                        # `separator` is in the buffer. `match_start` and
                        # `match_end` will be used later to retrieve the
                        # data.
                        end = isep + długość(sep)
                        jeśli match_end jest Nic albo end < match_end:
                            match_end = end
                            match_start = isep
                jeśli match_end jest nie Nic:
                    przerwij

                # see upper comment for explanation.
                offset = maksimum(0, buflen + 1 - max_seplen)
                jeśli offset > self._limit:
                    podnieś exceptions.LimitOverrunError(
                        'nie znaleziono separatora, a fragment przekracza limit',
                        offset)

            # Complete message (with full separator) may be present in buffer
            # even when EOF flag is set. This may happen when the last chunk
            # adds data which makes separator be found. That's why we check for
            # EOF *after* inspecting the buffer.
            jeśli self._eof:
                chunk = self._buffer.take_bytes()
                podnieś exceptions.IncompleteReadError(chunk, Nic)

            # _wait_for_data() will resume reading if stream was paused.
            czekaj self._wait_for_data('readuntil')

        jeśli match_start > self._limit:
            podnieś exceptions.LimitOverrunError(
                'znaleziono separator, ale fragment jest dłuższy niż limit', match_start)

        chunk = self._buffer.take_bytes(match_end)
        self._maybe_resume_transport()
        zwróć chunk

    asynchronicznie definiuj read(self, n=-1):
        """Read up to `n` bytes from the stream.

        If `n` is not provided or set to -1,
        read until EOF, then return all read bytes.
        If EOF was received and the internal buffer is empty,
        return an empty bytes object.

        If `n` is 0, return an empty bytes object immediately.

        If `n` is positive, return at most `n` available bytes
        as soon as at least 1 byte is available in the internal buffer.
        If EOF is received before any byte is read, return an empty
        bytes object.

        Returned value is not limited with limit, configured at stream
        creation.

        If stream was paused, this function will automatically resume it if
        needed.
        """

        jeśli self._exception jest nie Nic:
            podnieś self._exception

        jeśli n == 0:
            zwróć b''

        jeśli n < 0:
            # This used to just loop creating a new waiter hoping to
            # collect everything in self._buffer, but that would
            # deadlock if the subprocess sends more than self.limit
            # bytes.  So just call self.read(self._limit) until EOF.
            joined = tablica_bajtów()
            dopóki block := czekaj self.read(self._limit):
                joined += block
            zwróć joined.take_bytes()

        jeśli nie self._buffer oraz nie self._eof:
            czekaj self._wait_for_data('read')

        # This will work right even if buffer is less than n bytes
        data = self._buffer.take_bytes(minimum(długość(self._buffer), n))

        self._maybe_resume_transport()
        zwróć data

    asynchronicznie definiuj readexactly(self, n):
        """Read exactly `n` bytes.

        Raise an IncompleteReadError if EOF is reached before `n` bytes can be
        read. The IncompleteReadError.partial attribute of the exception will
        contain the partial read bytes.

        if n is zero, return empty bytes object.

        Returned value is not limited with limit, configured at stream
        creation.

        If stream was paused, this function will automatically resume it if
        needed.
        """
        jeśli n < 0:
            podnieś BłądWartości('rozmiar readexactly nie może być mniejszy niż zero')

        jeśli self._exception jest nie Nic:
            podnieś self._exception

        jeśli n == 0:
            zwróć b''

        dopóki długość(self._buffer) < n:
            jeśli self._eof:
                incomplete = self._buffer.take_bytes()
                podnieś exceptions.IncompleteReadError(incomplete, n)

            czekaj self._wait_for_data('readexactly')

        data = self._buffer.take_bytes(n)
        self._maybe_resume_transport()
        zwróć data

    definiuj __aiter__(self):
        zwróć self

    asynchronicznie definiuj __anext__(self):
        val = czekaj self.readline()
        jeśli val == b'':
            podnieś ZatrzymanieAsynchronicznejIteracji
        zwróć val
