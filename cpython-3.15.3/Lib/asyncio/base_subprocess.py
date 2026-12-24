importuj collections
importuj subprocess
importuj warnings
importuj os
importuj signal
importuj sys

od . importuj protocols
od . importuj transports
od .log importuj logger


klasa BaseSubprocessTransport(transports.SubprocessTransport):

    definiuj __init__(self, loop, protocol, args, shell,
                 stdin, stdout, stderr, bufsize,
                 waiter=Nic, extra=Nic, **kwargs):
        nadklasa().__init__(extra)
        self._closed = Fałsz
        self._protocol = protocol
        self._loop = loop
        self._proc = Nic
        self._pid = Nic
        self._returncode = Nic
        self._exit_waiters = zbiór()
        self._pending_calls = collections.deque()
        self._pipes = {}
        self._finished = Fałsz

        jeśli stdin == subprocess.PIPE:
            self._pipes[0] = Nic
        jeśli stdout == subprocess.PIPE:
            self._pipes[1] = Nic
        jeśli stderr == subprocess.PIPE:
            self._pipes[2] = Nic

        # Create the child process: set the _proc attribute
        spróbuj:
            self._start(args=args, shell=shell, stdin=stdin, stdout=stdout,
                        stderr=stderr, bufsize=bufsize, **kwargs)
        wyjąwszy:
            self.close()
            podnieś

        self._pid = self._proc.pid
        self._extra['subprocess'] = self._proc

        jeśli self._loop.get_debug():
            jeśli jest_instancją(args, (bajty, tekst)):
                program = args
            inaczej:
                program = args[0]
            logger.debug('process %r created: pid %s',
                         program, self._pid)

        self._loop.create_task(self._connect_pipes(waiter))

    definiuj __repr__(self):
        info = [self.__class__.__name__]
        jeśli self._closed:
            info.append('closed')
        jeśli self._pid jest nie Nic:
            info.append(f'pid={self._pid}')
        jeśli self._returncode jest nie Nic:
            info.append(f'returncode={self._returncode}')
        albo_jeśli self._pid jest nie Nic:
            info.append('running')
        inaczej:
            info.append('not started')

        stdin = self._pipes.get(0)
        jeśli stdin jest nie Nic:
            info.append(f'stdin={stdin.pipe}')

        stdout = self._pipes.get(1)
        stderr = self._pipes.get(2)
        jeśli stdout jest nie Nic oraz stderr jest stdout:
            info.append(f'stdout=stderr={stdout.pipe}')
        inaczej:
            jeśli stdout jest nie Nic:
                info.append(f'stdout={stdout.pipe}')
            jeśli stderr jest nie Nic:
                info.append(f'stderr={stderr.pipe}')

        zwróć '<{}>'.format(' '.join(info))

    definiuj _start(self, args, shell, stdin, stdout, stderr, bufsize, **kwargs):
        podnieś BłądNiezaimplementowania

    definiuj set_protocol(self, protocol):
        self._protocol = protocol

    definiuj get_protocol(self):
        zwróć self._protocol

    definiuj is_closing(self):
        zwróć self._closed

    definiuj close(self):
        jeśli self._closed:
            zwróć
        self._closed = Prawda

        dla proto wewnątrz self._pipes.values():
            jeśli proto jest Nic:
                kontynuuj
            # See gh-114177
            # skip closing the pipe if loop is already closed
            # this can happen e.g. when loop is closed immediately after
            # process is killed
            jeśli self._loop oraz nie self._loop.is_closed():
                proto.pipe.close()

        jeśli (self._proc jest nie Nic oraz
                # has the child process finished?
                self._returncode jest Nic oraz
                # the child process has finished, but the
                # transport hasn't been notified yet?
                self._proc.poll() jest Nic):

            jeśli self._loop.get_debug():
                logger.warning('Close running child process: kill %r', self)

            spróbuj:
                self._proc.kill()
            wyjąwszy (NieZnalezionoProcesu, BłądUprawnień):
                # the process may have already exited or may be running setuid
                pomiń

            # Don't clear the _proc reference yet: _post_init() may still run

    definiuj __del__(self, _warn=warnings.warn):
        jeśli nie self._closed:
            _warn(f"unclosed transport {self!r}", OstrzeżenieZasobów, source=self)
            self.close()

    definiuj get_pid(self):
        zwróć self._pid

    definiuj get_returncode(self):
        zwróć self._returncode

    definiuj get_pipe_transport(self, fd):
        jeśli fd wewnątrz self._pipes:
            zwróć self._pipes[fd].pipe
        inaczej:
            zwróć Nic

    definiuj _check_proc(self):
        jeśli self._proc jest Nic:
            podnieś NieZnalezionoProcesu()

    jeśli sys.platform == 'win32':
        definiuj send_signal(self, signal):
            self._check_proc()
            self._proc.send_signal(signal)

        definiuj terminate(self):
            self._check_proc()
            self._proc.terminate()

        definiuj kill(self):
            self._check_proc()
            self._proc.kill()
    inaczej:
        definiuj send_signal(self, signal):
            self._check_proc()
            jeśli self._returncode jest nie Nic:
                # The process already exited
                zwróć
            spróbuj:
                os.kill(self._proc.pid, signal)
            wyjąwszy NieZnalezionoProcesu:
                pomiń

        definiuj terminate(self):
            self.send_signal(signal.SIGTERM)

        definiuj kill(self):
            self.send_signal(signal.SIGKILL)

    asynchronicznie definiuj _connect_pipes(self, waiter):
        spróbuj:
            proc = self._proc
            loop = self._loop

            jeśli proc.stdin jest nie Nic:
                _, pipe = czekaj loop.connect_write_pipe(
                    lambda: WriteSubprocessPipeProto(self, 0),
                    proc.stdin)
                self._pipes[0] = pipe

            jeśli proc.stdout jest nie Nic:
                _, pipe = czekaj loop.connect_read_pipe(
                    lambda: ReadSubprocessPipeProto(self, 1),
                    proc.stdout)
                self._pipes[1] = pipe

            jeśli proc.stderr jest nie Nic:
                _, pipe = czekaj loop.connect_read_pipe(
                    lambda: ReadSubprocessPipeProto(self, 2),
                    proc.stderr)
                self._pipes[2] = pipe

            zapewnij self._pending_calls jest nie Nic

            loop.call_soon(self._protocol.connection_made, self)
            dla callback, data wewnątrz self._pending_calls:
                loop.call_soon(callback, *data)
            self._pending_calls = Nic
        wyjąwszy (WyjścieSystemowe, PrzerwanieKlawiatury):
            podnieś
        wyjąwszy BłądPodstawowy jako exc:
            # Close any pipes that were already connected before the
            # error/cancellation to avoid leaking file descriptors.
            dla proto wewnątrz self._pipes.values():
                jeśli proto jest nie Nic:
                    proto.pipe.close()
            dla raw_pipe wewnątrz (proc.stdin, proc.stdout, proc.stderr):
                jeśli raw_pipe jest nie Nic:
                    raw_pipe.close()
            jeśli waiter jest nie Nic oraz nie waiter.cancelled():
                waiter.set_exception(exc)
        inaczej:
            jeśli waiter jest nie Nic oraz nie waiter.cancelled():
                waiter.set_result(Nic)

    definiuj _call(self, cb, *data):
        jeśli self._pending_calls jest nie Nic:
            self._pending_calls.append((cb, data))
        inaczej:
            self._loop.call_soon(cb, *data)

    definiuj _pipe_connection_lost(self, fd, exc):
        self._call(self._protocol.pipe_connection_lost, fd, exc)
        self._try_finish()

    definiuj _pipe_data_received(self, fd, data):
        self._call(self._protocol.pipe_data_received, fd, data)

    definiuj _process_exited(self, returncode):
        zapewnij returncode jest nie Nic, returncode
        zapewnij self._returncode jest Nic, self._returncode
        jeśli self._loop.get_debug():
            logger.info('%r exited with return code %r', self, returncode)
        self._returncode = returncode

        jeśli self._proc.returncode jest Nic:
            # asyncio uses a child watcher: copy the status into the Popen
            # object. On Python 3.6, it is required to avoid a ResourceWarning.
            self._proc.returncode = returncode
        self._call(self._protocol.process_exited)

        self._try_finish()

        # gh-119710: Wake up futures waiting for wait() as soon as the process
        # exits.
        dla waiter wewnątrz self._exit_waiters:
            jeśli nie waiter.done():
                waiter.set_result(returncode)
        self._exit_waiters = Nic

    asynchronicznie definiuj _wait(self):
        """Wait until the process exit and return the process return code.

        This method is a coroutine."""
        jeśli self._returncode jest nie Nic:
            zwróć self._returncode

        waiter = self._loop.create_future()
        self._exit_waiters.add(waiter)
        spróbuj:
            zwróć czekaj waiter
        w_końcu:
            jeśli self._exit_waiters jest nie Nic:
                self._exit_waiters.discard(waiter)

    definiuj _try_finish(self):
        zapewnij nie self._finished
        jeśli self._returncode jest Nic:
            zwróć

        jeśli wszystkie(p jest nie Nic oraz p.disconnected
               dla p wewnątrz self._pipes.values()):
            self._finished = Prawda
            self._call(self._call_connection_lost, Nic)

    definiuj _call_connection_lost(self, exc):
        spróbuj:
            self._protocol.connection_lost(exc)
        w_końcu:
            self._loop = Nic
            self._proc = Nic
            self._protocol = Nic


klasa WriteSubprocessPipeProto(protocols.BaseProtocol):

    definiuj __init__(self, proc, fd):
        self.proc = proc
        self.fd = fd
        self.pipe = Nic
        self.disconnected = Fałsz

    definiuj connection_made(self, transport):
        self.pipe = transport

    definiuj __repr__(self):
        zwróć f'<{self.__class__.__name__} fd={self.fd} pipe={self.pipe!r}>'

    definiuj connection_lost(self, exc):
        self.disconnected = Prawda
        self.proc._pipe_connection_lost(self.fd, exc)
        self.proc = Nic

    definiuj pause_writing(self):
        self.proc._protocol.pause_writing()

    definiuj resume_writing(self):
        self.proc._protocol.resume_writing()


klasa ReadSubprocessPipeProto(WriteSubprocessPipeProto,
                              protocols.Protocol):

    definiuj data_received(self, data):
        self.proc._pipe_data_received(self.fd, data)
