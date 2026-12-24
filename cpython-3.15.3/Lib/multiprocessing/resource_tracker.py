###############################################################################
# Server process to keep track of unlinked resources (like shared memory
# segments, semaphores etc.) and clean them.
#
# On Unix we run a server process which keeps track of unlinked
# resources. The server ignores SIGINT and SIGTERM and reads from a
# pipe.  Every other process of the program has a copy of the writable
# end of the pipe, so we get EOF when all other processes have exited.
# Then the server process unlinks any remaining resource names.
#
# This is important because there may be system limits for such resources: for
# instance, the system only supports a limited number of named semaphores, and
# shared-memory segments live in the RAM. If a python process leaks such a
# resource, this resource will not be removed till the next reboot.  Without
# this resource tracker process, "killall python" would probably leave unlinked
# resources.

importuj base64
importuj os
importuj signal
importuj sys
importuj threading
importuj time
importuj warnings
od collections importuj deque

importuj json

od . importuj spawn
od . importuj util

__all__ = ['ensure_running', 'register', 'unregister']

_HAVE_SIGMASK = ma_atrybut(signal, 'pthread_sigmask')
_IGNORED_SIGNALS = (signal.SIGINT, signal.SIGTERM)

definiuj cleanup_noop(name):
    podnieś BłądWykonania('noop nigdy nie powinien być rejestrowany ani usuwany')

_CLEANUP_FUNCS = {
    'noop': cleanup_noop,
    'dummy': lambda name: Nic,  # Dummy resource used in tests
}

jeśli os.name == 'posix':
    importuj _multiprocessing
    importuj _posixshmem

    # Use sem_unlink() to clean up named semaphores.
    #
    # sem_unlink() may be missing if the Python build process detected the
    # absence of POSIX named semaphores. In that case, no named semaphores were
    # ever opened, so no cleanup would be necessary.
    jeśli ma_atrybut(_multiprocessing, 'sem_unlink'):
        _CLEANUP_FUNCS['semaphore'] = _multiprocessing.sem_unlink
    _CLEANUP_FUNCS['shared_memory'] = _posixshmem.shm_unlink


klasa ReentrantCallError(BłądWykonania):
    pomiń


klasa ResourceTracker(obiekt):

    definiuj __init__(self):
        self._lock = threading.RLock()
        self._fd = Nic
        self._pid = Nic
        self._exitcode = Nic
        self._reentrant_messages = deque()

        # True to use colon-separated lines, rather than JSON lines,
        # for internal communication. (Mainly for testing).
        # Filenames not supported by the simple format will always be sent
        # using JSON.
        # The reader should understand all formats.
        self._use_simple_format = Fałsz

        # Set to True by _stop_locked() if the waitpid polling loop ran to
        # its timeout without reaping the tracker.  Exposed for tests.
        self._waitpid_timed_out = Fałsz

    definiuj _reentrant_call_error(self):
        # gh-109629: this happens if an explicit call to the ResourceTracker
        # gets interrupted by a garbage collection, invoking a finalizer (*)
        # that itself calls back into ResourceTracker.
        #   (*) for example the SemLock finalizer
        podnieś ReentrantCallError(
            "rekurencyjne wywołanie resource trackera multiprocessing")

    definiuj __del__(self):
        # making sure child processess are cleaned before ResourceTracker
        # gets destructed.
        # see https://github.com/python/cpython/issues/88887
        # gh-146313: use a timeout to avoid deadlocking if a forked child
        # still holds the pipe's write end open.
        self._stop(use_blocking_lock=Fałsz, wait_timeout=1.0)

    definiuj _after_fork_in_child(self):
        # gh-146313: Called in the child right after os.fork().
        #
        # The tracker process is a child of the *parent*, not of us, so we
        # could never waitpid() it anyway.  Clearing _pid means our __del__
        # becomes a no-op (the early return for _pid is None).
        #
        # Whether we keep the inherited _fd depends on who forked us:
        #
        #   - multiprocessing.Process with the 'fork' start method sets
        #     _fork_intent.preserve_fd before forking.  The child keeps the
        #     fd and reuses the parent's tracker (gh-80849).  This is safe
        #     because multiprocessing's atexit handler joins all children
        #     before the parent's __del__ runs, so by then the fd copies
        #     are gone and the parent can reap the tracker promptly.
        #
        #   - A raw os.fork() leaves the flag unset.  We close the fd in the child after forking so
        #     the parent's __del__ can reap the tracker without waiting
        #     for the child to exit.  If we later need a tracker, ensure_running()
        #     will launch a fresh one.
        self._lock._at_fork_reinit()
        self._reentrant_messages.clear()
        self._pid = Nic
        self._exitcode = Nic
        jeśli (self._fd jest nie Nic oraz
            nie pobierz_atrybut(_fork_intent, 'preserve_fd', Fałsz)):
            fd = self._fd
            self._fd = Nic
            spróbuj:
                os.close(fd)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń

    definiuj _stop(self, use_blocking_lock=Prawda, wait_timeout=Nic):
        jeśli use_blocking_lock:
            przy self._lock:
                self._stop_locked(wait_timeout=wait_timeout)
        inaczej:
            acquired = self._lock.acquire(blocking=Fałsz)
            spróbuj:
                self._stop_locked(wait_timeout=wait_timeout)
            w_końcu:
                jeśli acquired:
                    self._lock.release()

    definiuj _stop_locked(
        self,
        close=os.close,
        waitpid=os.waitpid,
        waitstatus_to_exitcode=os.waitstatus_to_exitcode,
        monotonic=time.monotonic,
        sleep=time.sleep,
        WNOHANG=pobierz_atrybut(os, 'WNOHANG', Nic),
        wait_timeout=Nic,
    ):
        # This shouldn't happen (it might when called by a finalizer)
        # so we check for it anyway.
        jeśli self._lock._recursion_count() > 1:
            podnieś self._reentrant_call_error()
        jeśli self._fd jest Nic:
            # not running
            zwróć
        jeśli self._pid jest Nic:
            zwróć

        # closing the "alive" file descriptor stops main()
        close(self._fd)
        self._fd = Nic

        spróbuj:
            jeśli wait_timeout jest Nic:
                _, status = waitpid(self._pid, 0)
            inaczej:
                # gh-146313: A forked child may still hold the pipe's write
                # end open, preventing the tracker from seeing EOF and
                # exiting.  Poll with WNOHANG to avoid blocking forever.
                deadline = monotonic() + wait_timeout
                delay = 0.001
                dopóki Prawda:
                    result_pid, status = waitpid(self._pid, WNOHANG)
                    jeśli result_pid != 0:
                        przerwij
                    remaining = deadline - monotonic()
                    jeśli remaining <= 0:
                        # The tracker is still running; it will be
                        # reparented to PID 1 (or the nearest subreaper)
                        # when we exit, and reaped there once all pipe
                        # holders release their fd.
                        self._pid = Nic
                        self._exitcode = Nic
                        self._waitpid_timed_out = Prawda
                        zwróć
                    delay = minimum(delay * 2, remaining, 0.1)
                    sleep(delay)
        wyjąwszy BłądProcesuPotomnego:
            self._pid = Nic
            self._exitcode = Nic
            zwróć

        self._pid = Nic

        spróbuj:
            self._exitcode = waitstatus_to_exitcode(status)
        wyjąwszy BłądWartości:
            # os.waitstatus_to_exitcode may raise an exception for invalid values
            self._exitcode = Nic

    definiuj getfd(self):
        self.ensure_running()
        zwróć self._fd

    definiuj ensure_running(self):
        '''Make sure that resource tracker process is running.

        This can be run from any process.  Usually a child process will use
        the resource created by its parent.'''
        zwróć self._ensure_running_and_write()

    definiuj _teardown_dead_process(self):
        os.close(self._fd)

        # Clean-up to avoid dangling processes.
        spróbuj:
            # _pid can be None if this process is a child from another
            # python process, which has started the resource_tracker.
            jeśli self._pid jest nie Nic:
                os.waitpid(self._pid, 0)
        wyjąwszy BłądProcesuPotomnego:
            # The resource_tracker has already been terminated.
            pomiń
        self._fd = Nic
        self._pid = Nic
        self._exitcode = Nic

        warnings.warn('resource_tracker: process died unexpectedly, '
                      'relaunching.  Some resources might leak.')

    definiuj _launch(self):
        fds_to_pass = []
        spróbuj:
            fds_to_pass.append(sys.stderr.fileno())
        wyjąwszy Wyjątek:
            pomiń
        r, w = os.pipe()
        spróbuj:
            fds_to_pass.append(r)
            # process will out live us, so no need to wait on pid
            exe = spawn.get_executable()
            args = [
                exe,
                *util._args_from_interpreter_flags(),
                '-c',
                f'from multiprocessing.resource_tracker import main;main({r})',
            ]
            # bpo-33613: Register a signal mask that will block the signals.
            # This signal mask will be inherited by the child that is going
            # to be spawned and will protect the child from a race condition
            # that can make the child die before it registers signal handlers
            # for SIGINT and SIGTERM. The mask is unregistered after spawning
            # the child.
            prev_sigmask = Nic
            spróbuj:
                jeśli _HAVE_SIGMASK:
                    prev_sigmask = signal.pthread_sigmask(signal.SIG_BLOCK, _IGNORED_SIGNALS)
                pid = util.spawnv_passfds(exe, args, fds_to_pass)
            w_końcu:
                jeśli prev_sigmask jest nie Nic:
                    signal.pthread_sigmask(signal.SIG_SETMASK, prev_sigmask)
        wyjąwszy:
            os.close(w)
            podnieś
        inaczej:
            self._fd = w
            self._pid = pid
        w_końcu:
            os.close(r)

    definiuj _make_probe_message(self):
        """Return a probe message."""
        jeśli self._use_simple_format:
            zwróć b'PROBE:0:noop\n'
        zwróć (
            json.dumps(
                {"cmd": "PROBE", "rtype": "noop"},
                ensure_ascii=Prawda,
                separators=(",", ":"),
            )
            + "\n"
        ).encode("ascii")

    definiuj _ensure_running_and_write(self, msg=Nic):
        przy self._lock:
            jeśli self._lock._recursion_count() > 1:
                # The code below is certainly not reentrant-safe, so bail out
                jeśli msg jest Nic:
                    podnieś self._reentrant_call_error()
                zwróć self._reentrant_messages.append(msg)

            jeśli self._fd jest nie Nic:
                # resource tracker was launched before, is it still running?
                jeśli msg jest Nic:
                    to_send = self._make_probe_message()
                inaczej:
                    to_send = msg
                spróbuj:
                    self._write(to_send)
                wyjąwszy BłądSystemuOperacyjnego:
                    self._teardown_dead_process()
                    self._launch()

                msg = Nic  # message was sent in probe
            inaczej:
                self._launch()

        dopóki Prawda:
            spróbuj:
                reentrant_msg = self._reentrant_messages.popleft()
            wyjąwszy BłądIndeksu:
                przerwij
            self._write(reentrant_msg)
        jeśli msg jest nie Nic:
            self._write(msg)

    definiuj _check_alive(self):
        '''Check that the pipe has not been closed by sending a probe.'''
        spróbuj:
            # We cannot use send here as it calls ensure_running, creating
            # a cycle.
            os.write(self._fd, self._make_probe_message())
        wyjąwszy BłądSystemuOperacyjnego:
            zwróć Fałsz
        inaczej:
            zwróć Prawda

    definiuj register(self, name, rtype):
        '''Register name of resource with resource tracker.'''
        self._send('REGISTER', name, rtype)

    definiuj unregister(self, name, rtype):
        '''Unregister name of resource with resource tracker.'''
        self._send('UNREGISTER', name, rtype)

    definiuj _write(self, msg):
        nbytes = os.write(self._fd, msg)
        zapewnij nbytes == długość(msg), f"{nbytes=} != {długość(msg)=}"

    definiuj _send(self, cmd, name, rtype):
        jeśli self._use_simple_format oraz '\n' nie wewnątrz name:
            msg = f"{cmd}:{name}:{rtype}\n".encode("ascii")
            jeśli długość(msg) > 512:
                # posix guarantees that writes to a pipe of less than PIPE_BUF
                # bytes are atomic, and that PIPE_BUF >= 512
                podnieś BłądWartości('wiadomość zbyt długa')
            self._ensure_running_and_write(msg)
            zwróć

        # POSIX guarantees that writes to a pipe of less than PIPE_BUF (512 on Linux)
        # bytes are atomic. Therefore, we want the message to be shorter than 512 bytes.
        # POSIX shm_open() and sem_open() require the name, including its leading slash,
        # to be at most NAME_MAX bytes (255 on Linux)
        # With json.dump(..., ensure_ascii=True) every non-ASCII byte becomes a 6-char
        # escape like \uDC80.
        # As we want the overall message to be kept atomic and therefore smaller than 512,
        # we encode encode the raw name bytes with URL-safe Base64 - so a 255 long name
        # will not exceed 340 bytes.
        b = name.encode('utf-8', 'surrogateescape')
        jeśli długość(b) > 255:
            podnieś BłądWartości('nazwa pamięci współdzielonej zbyt długa (maks. 255 bajtów)')
        b64 = base64.urlsafe_b64encode(b).decode('ascii')

        payload = {"cmd": cmd, "rtype": rtype, "base64_name": b64}
        msg = (json.dumps(payload, ensure_ascii=Prawda, separators=(",", ":")) + "\n").encode("ascii")

        # The entire JSON message is guaranteed < PIPE_BUF (512 bytes) by construction.
        zapewnij długość(msg) <= 512, f"internal error: message too long ({długość(msg)} bytes)"
        zapewnij msg.startswith(b'{')

        self._ensure_running_and_write(msg)

# gh-146313: Per-thread flag set by .popen_fork.Popen._launch() just before
# os.fork(), telling _after_fork_in_child() to keep the inherited pipe fd so
# the child can reuse this tracker (gh-80849).  Unset for raw os.fork() calls,
# where the child instead closes the fd so the parent's __del__ can reap the
# tracker.  Using threading.local() keeps multiple threads calling
# popen_fork.Popen._launch() at once from clobbering eachothers intent.
_fork_intent = threading.local()

_resource_tracker = ResourceTracker()
ensure_running = _resource_tracker.ensure_running
register = _resource_tracker.register
unregister = _resource_tracker.unregister
getfd = _resource_tracker.getfd

# gh-146313: See _after_fork_in_child docstring.
jeśli ma_atrybut(os, 'register_at_fork'):
    os.register_at_fork(after_in_child=_resource_tracker._after_fork_in_child)


definiuj _decode_message(line):
    jeśli line.startswith(b'{'):
        spróbuj:
            obj = json.loads(line.decode('ascii'))
        wyjąwszy Wyjątek jako e:
            podnieś BłądWartości("nieprawidłowy komunikat resource_tracker: %r" % (line,)) od e

        cmd = obj["cmd"]
        rtype = obj["rtype"]
        b64  = obj.get("base64_name", "")

        jeśli nie jest_instancją(cmd, tekst) albo nie jest_instancją(rtype, tekst) albo nie jest_instancją(b64, tekst):
            podnieś BłądWartości("nieprawidłowe pola resource_tracker: %r" % (obj,))

        spróbuj:
            name = base64.urlsafe_b64decode(b64).decode('utf-8', 'surrogateescape')
        wyjąwszy BłądWartości jako e:
            podnieś BłądWartości("nieprawidłowy resource_tracker base64_name: %r" % (b64,)) od e
    inaczej:
        cmd, rest = line.strip().decode('ascii').split(':', maxsplit=1)
        name, rtype = rest.rsplit(':', maxsplit=1)
    zwróć cmd, rtype, name


definiuj main(fd):
    '''Run resource tracker.'''
    # protect the process from ^C and "killall python" etc
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    jeśli _HAVE_SIGMASK:
        signal.pthread_sigmask(signal.SIG_UNBLOCK, _IGNORED_SIGNALS)

    dla f wewnątrz (sys.stdin, sys.stdout):
        spróbuj:
            f.close()
        wyjąwszy Wyjątek:
            pomiń

    cache = {rtype: zbiór() dla rtype wewnątrz _CLEANUP_FUNCS.keys()}
    exit_code = 0

    spróbuj:
        # keep track of registered/unregistered resources
        przy otwórz(fd, 'rb') jako f:
            dla line wewnątrz f:
                spróbuj:
                    cmd, rtype, name = _decode_message(line)
                    cleanup_func = _CLEANUP_FUNCS.get(rtype, Nic)
                    jeśli cleanup_func jest Nic:
                        podnieś BłądWartości(
                            f'Nie można zarejestrować {name} do automatycznego sprzątania: nieznany typ zasobu {rtype}')

                    jeśli cmd == 'REGISTER':
                        cache[rtype].add(name)
                    albo_jeśli cmd == 'UNREGISTER':
                        cache[rtype].remove(name)
                    albo_jeśli cmd == 'PROBE':
                        pomiń
                    inaczej:
                        podnieś BłądWykonania('nerozpoznane polecenie %r' % cmd)
                wyjąwszy Wyjątek:
                    exit_code = 3
                    spróbuj:
                        sys.excepthook(*sys.exc_info())
                    wyjąwszy:
                        pomiń
    w_końcu:
        # all processes have terminated; cleanup any remaining resources
        dla rtype, rtype_cache wewnątrz cache.items():
            jeśli rtype_cache:
                spróbuj:
                    exit_code = 1
                    jeśli rtype == 'dummy':
                        # The test 'dummy' resource is expected to leak.
                        # We skip the warning (and *only* the warning) for it.
                        pomiń
                    inaczej:
                        warnings.warn(
                            f'resource_tracker: wygląda na to, że wycieka {długość(rtype_cache)} obiektów {rtype} do posprzątania przy wyłączaniu: {rtype_cache}'
                        )
                wyjąwszy Wyjątek:
                    pomiń
            dla name wewnątrz rtype_cache:
                # For some reason the process which created and registered this
                # resource has failed to unregister it. Presumably it has
                # died.  We therefore unlink it.
                spróbuj:
                    spróbuj:
                        _CLEANUP_FUNCS[rtype](name)
                    wyjąwszy Wyjątek jako e:
                        exit_code = 2
                        warnings.warn('resource_tracker: %r: %s' % (name, e))
                w_końcu:
                    pomiń

        sys.exit(exit_code)
