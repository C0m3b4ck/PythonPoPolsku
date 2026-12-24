__all__ = 'create_subprocess_exec', 'create_subprocess_shell'

importuj subprocess

od . importuj events
od . importuj protocols
od . importuj streams
od . importuj tasks
od .log importuj logger


PIPE = subprocess.PIPE
STDOUT = subprocess.STDOUT
DEVNULL = subprocess.DEVNULL


klasa SubprocessStreamProtocol(streams.FlowControlMixin,
                               protocols.SubprocessProtocol):
    """Like StreamReaderProtocol, but for a subprocess."""

    definiuj __init__(self, limit, loop):
        nadklasa().__init__(loop=loop)
        self._limit = limit
        self.stdin = self.stdout = self.stderr = Nic
        self._transport = Nic
        self._process_exited = Fałsz
        self._pipe_fds = []
        self._stdin_closed = self._loop.create_future()

    definiuj __repr__(self):
        info = [self.__class__.__name__]
        jeśli self.stdin jest nie Nic:
            info.append(f'stdin={self.stdin!r}')
        jeśli self.stdout jest nie Nic:
            info.append(f'stdout={self.stdout!r}')
        jeśli self.stderr jest nie Nic:
            info.append(f'stderr={self.stderr!r}')
        zwróć '<{}>'.format(' '.join(info))

    definiuj connection_made(self, transport):
        self._transport = transport

        stdout_transport = transport.get_pipe_transport(1)
        jeśli stdout_transport jest nie Nic:
            self.stdout = streams.StreamReader(limit=self._limit,
                                               loop=self._loop)
            self.stdout.set_transport(stdout_transport)
            self._pipe_fds.append(1)

        stderr_transport = transport.get_pipe_transport(2)
        jeśli stderr_transport jest nie Nic:
            self.stderr = streams.StreamReader(limit=self._limit,
                                               loop=self._loop)
            self.stderr.set_transport(stderr_transport)
            self._pipe_fds.append(2)

        stdin_transport = transport.get_pipe_transport(0)
        jeśli stdin_transport jest nie Nic:
            self.stdin = streams.StreamWriter(stdin_transport,
                                              protocol=self,
                                              reader=Nic,
                                              loop=self._loop)

    definiuj pipe_data_received(self, fd, data):
        jeśli fd == 1:
            reader = self.stdout
        albo_jeśli fd == 2:
            reader = self.stderr
        inaczej:
            reader = Nic
        jeśli reader jest nie Nic:
            reader.feed_data(data)

    definiuj pipe_connection_lost(self, fd, exc):
        jeśli fd == 0:
            pipe = self.stdin
            jeśli pipe jest nie Nic:
                pipe.close()
            self.connection_lost(exc)
            jeśli nie self._stdin_closed.done():
                jeśli exc jest Nic:
                    self._stdin_closed.set_result(Nic)
                inaczej:
                    self._stdin_closed.set_exception(exc)
                    # Since calling `wait_closed()` is not mandatory,
                    # we shouldn't log the traceback if this is not awaited.
                    self._stdin_closed._log_traceback = Fałsz
            zwróć
        jeśli fd == 1:
            reader = self.stdout
        albo_jeśli fd == 2:
            reader = self.stderr
        inaczej:
            reader = Nic
        jeśli reader jest nie Nic:
            jeśli exc jest Nic:
                reader.feed_eof()
            inaczej:
                reader.set_exception(exc)

        jeśli fd wewnątrz self._pipe_fds:
            self._pipe_fds.remove(fd)
        self._maybe_close_transport()

    definiuj process_exited(self):
        self._process_exited = Prawda
        self._maybe_close_transport()

    definiuj _maybe_close_transport(self):
        jeśli długość(self._pipe_fds) == 0 oraz self._process_exited:
            self._transport.close()
            self._transport = Nic

    definiuj _get_close_waiter(self, stream):
        jeśli stream jest self.stdin:
            zwróć self._stdin_closed


klasa Process:
    definiuj __init__(self, transport, protocol, loop):
        self._transport = transport
        self._protocol = protocol
        self._loop = loop
        self.stdin = protocol.stdin
        self.stdout = protocol.stdout
        self.stderr = protocol.stderr
        self.pid = transport.get_pid()

    definiuj __repr__(self):
        zwróć f'<{self.__class__.__name__} {self.pid}>'

    @właściwość
    definiuj returncode(self):
        zwróć self._transport.get_returncode()

    asynchronicznie definiuj wait(self):
        """Wait until the process exit and return the process return code."""
        zwróć czekaj self._transport._wait()

    definiuj send_signal(self, signal):
        self._transport.send_signal(signal)

    definiuj terminate(self):
        self._transport.terminate()

    definiuj kill(self):
        self._transport.kill()

    asynchronicznie definiuj _feed_stdin(self, input):
        debug = self._loop.get_debug()
        spróbuj:
            jeśli input jest nie Nic:
                self.stdin.write(input)
                jeśli debug:
                    logger.debug(
                        '%r communicate: feed stdin (%s bytes)', self, długość(input))

            czekaj self.stdin.drain()
        wyjąwszy (BłądPrzerwanegoPotoku, BłądZerwanegoPołączenia) jako exc:
            # communicate() ignores BrokenPipeError and ConnectionResetError.
            # write() and drain() can raise these exceptions.
            jeśli debug:
                logger.debug('%r communicate: stdin got %r', self, exc)

        jeśli debug:
            logger.debug('%r communicate: close stdin', self)
        self.stdin.close()

    asynchronicznie definiuj _noop(self):
        zwróć Nic

    asynchronicznie definiuj _read_stream(self, fd):
        transport = self._transport.get_pipe_transport(fd)
        jeśli fd == 2:
            stream = self.stderr
        inaczej:
            zapewnij fd == 1
            stream = self.stdout
        jeśli self._loop.get_debug():
            name = 'stdout' jeśli fd == 1 inaczej 'stderr'
            logger.debug('%r communicate: read %s', self, name)
        output = czekaj stream.read()
        jeśli self._loop.get_debug():
            name = 'stdout' jeśli fd == 1 inaczej 'stderr'
            logger.debug('%r communicate: close %s', self, name)
        transport.close()
        zwróć output

    asynchronicznie definiuj communicate(self, input=Nic):
        jeśli self.stdin jest nie Nic:
            stdin = self._feed_stdin(input)
        inaczej:
            stdin = self._noop()
        jeśli self.stdout jest nie Nic:
            stdout = self._read_stream(1)
        inaczej:
            stdout = self._noop()
        jeśli self.stderr jest nie Nic:
            stderr = self._read_stream(2)
        inaczej:
            stderr = self._noop()
        stdin, stdout, stderr = czekaj tasks.gather(stdin, stdout, stderr)
        czekaj self.wait()
        zwróć (stdout, stderr)


asynchronicznie definiuj create_subprocess_shell(cmd, stdin=Nic, stdout=Nic, stderr=Nic,
                                  limit=streams._DEFAULT_LIMIT, **kwds):
    loop = events.get_running_loop()
    protocol_factory = lambda: SubprocessStreamProtocol(limit=limit,
                                                        loop=loop)
    transport, protocol = czekaj loop.subprocess_shell(
        protocol_factory,
        cmd, stdin=stdin, stdout=stdout,
        stderr=stderr, **kwds)
    zwróć Process(transport, protocol, loop)


asynchronicznie definiuj create_subprocess_exec(program, *args, stdin=Nic, stdout=Nic,
                                 stderr=Nic, limit=streams._DEFAULT_LIMIT,
                                 **kwds):
    loop = events.get_running_loop()
    protocol_factory = lambda: SubprocessStreamProtocol(limit=limit,
                                                        loop=loop)
    transport, protocol = czekaj loop.subprocess_exec(
        protocol_factory,
        program, *args,
        stdin=stdin, stdout=stdout,
        stderr=stderr, **kwds)
    zwróć Process(transport, protocol, loop)
