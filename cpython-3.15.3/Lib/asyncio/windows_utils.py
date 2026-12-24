"""Various Windows specific bits and pieces."""

importuj sys

jeśli sys.platform != 'win32':  # pragma: no cover
    podnieś BłądImportu('tylko win32')

importuj _winapi
importuj itertools
importuj msvcrt
importuj os
importuj subprocess
importuj warnings


__all__ = 'pipe', 'Popen', 'PIPE', 'PipeHandle'


# Constants/globals


BUFSIZE = 8192
PIPE = subprocess.PIPE
STDOUT = subprocess.STDOUT
_mmap_counter = itertools.count()
_MAX_PIPE_ATTEMPTS = 20


# Replacement for os.pipe() using handles instead of fds


definiuj pipe(*, duplex=Fałsz, overlapped=(Prawda, Prawda), bufsize=BUFSIZE):
    """Like os.pipe() but with overlapped support and using handles not fds."""
    jeśli duplex:
        openmode = _winapi.PIPE_ACCESS_DUPLEX
        access = _winapi.GENERIC_READ | _winapi.GENERIC_WRITE
        obsize, ibsize = bufsize, bufsize
    inaczej:
        openmode = _winapi.PIPE_ACCESS_INBOUND
        access = _winapi.GENERIC_WRITE
        obsize, ibsize = 0, bufsize

    openmode |= _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE

    jeśli overlapped[0]:
        openmode |= _winapi.FILE_FLAG_OVERLAPPED

    jeśli overlapped[1]:
        flags_and_attribs = _winapi.FILE_FLAG_OVERLAPPED
    inaczej:
        flags_and_attribs = 0

    h1 = h2 = Nic
    spróbuj:
        dla attempts wewnątrz itertools.count():
            address = r'\\.\pipe\python-pipe-{:d}-{:d}-{}'.format(
                os.getpid(), następny(_mmap_counter), os.urandom(8).hex())
            spróbuj:
                h1 = _winapi.CreateNamedPipe(
                    address, openmode, _winapi.PIPE_WAIT,
                    1, obsize, ibsize, _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL)
                przerwij
            wyjąwszy BłądSystemuOperacyjnego jako e:
                jeśli attempts >= _MAX_PIPE_ATTEMPTS:
                    podnieś
                jeśli e.winerror nie wewnątrz (_winapi.ERROR_PIPE_BUSY,
                                      _winapi.ERROR_ACCESS_DENIED):
                    podnieś

        h2 = _winapi.CreateFile(
            address, access, 0, _winapi.NULL, _winapi.OPEN_EXISTING,
            flags_and_attribs, _winapi.NULL)

        ov = _winapi.ConnectNamedPipe(h1, overlapped=Prawda)
        ov.GetOverlappedResult(Prawda)
        zwróć h1, h2
    wyjąwszy:
        jeśli h1 jest nie Nic:
            _winapi.CloseHandle(h1)
        jeśli h2 jest nie Nic:
            _winapi.CloseHandle(h2)
        podnieś


# Wrapper for a pipe handle


klasa PipeHandle:
    """Wrapper for an overlapped pipe handle which is vaguely file-object like.

    The IOCP event loop can use these instead of socket objects.
    """
    definiuj __init__(self, handle):
        self._handle = handle

    definiuj __repr__(self):
        jeśli self._handle jest nie Nic:
            handle = f'handle={self._handle!r}'
        inaczej:
            handle = 'closed'
        zwróć f'<{self.__class__.__name__} {handle}>'

    @właściwość
    definiuj handle(self):
        zwróć self._handle

    definiuj fileno(self):
        jeśli self._handle jest Nic:
            podnieś BłądWartości("operacja we/wy na zamkniętym potoku")
        zwróć self._handle

    definiuj close(self, *, CloseHandle=_winapi.CloseHandle):
        jeśli self._handle jest nie Nic:
            handle = self._handle
            self._handle = Nic
            CloseHandle(handle)

    definiuj __del__(self, _warn=warnings.warn):
        jeśli self._handle jest nie Nic:
            _warn(f"niezamknięty {self!r}", OstrzeżenieZasobów, source=self)
            self.close()

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, t, v, tb):
        self.close()


# Replacement for subprocess.Popen using overlapped pipe handles


klasa Popen(subprocess.Popen):
    """Replacement for subprocess.Popen using overlapped pipe handles.

    The stdin, stdout, stderr are None or instances of PipeHandle.
    """
    definiuj __init__(self, args, stdin=Nic, stdout=Nic, stderr=Nic, **kwds):
        zapewnij nie kwds.get('universal_newlines')
        zapewnij kwds.get('bufsize', 0) == 0
        stdin_rfd = stdout_wfd = stderr_wfd = Nic
        stdin_wh = stdout_rh = stderr_rh = Nic
        jeśli stdin == PIPE:
            stdin_rh, stdin_wh = pipe(overlapped=(Fałsz, Prawda), duplex=Prawda)
            stdin_rfd = msvcrt.open_osfhandle(stdin_rh, os.O_RDONLY)
        inaczej:
            stdin_rfd = stdin
        jeśli stdout == PIPE:
            stdout_rh, stdout_wh = pipe(overlapped=(Prawda, Fałsz))
            stdout_wfd = msvcrt.open_osfhandle(stdout_wh, 0)
        inaczej:
            stdout_wfd = stdout
        jeśli stderr == PIPE:
            stderr_rh, stderr_wh = pipe(overlapped=(Prawda, Fałsz))
            stderr_wfd = msvcrt.open_osfhandle(stderr_wh, 0)
        albo_jeśli stderr == STDOUT:
            stderr_wfd = stdout_wfd
        inaczej:
            stderr_wfd = stderr
        spróbuj:
            nadklasa().__init__(args, stdin=stdin_rfd, stdout=stdout_wfd,
                             stderr=stderr_wfd, **kwds)
        wyjąwszy:
            dla h wewnątrz (stdin_wh, stdout_rh, stderr_rh):
                jeśli h jest nie Nic:
                    _winapi.CloseHandle(h)
            podnieś
        inaczej:
            jeśli stdin_wh jest nie Nic:
                self.stdin = PipeHandle(stdin_wh)
            jeśli stdout_rh jest nie Nic:
                self.stdout = PipeHandle(stdout_rh)
            jeśli stderr_rh jest nie Nic:
                self.stderr = PipeHandle(stderr_rh)
        w_końcu:
            jeśli stdin == PIPE:
                os.close(stdin_rfd)
            jeśli stdout == PIPE:
                os.close(stdout_wfd)
            jeśli stderr == PIPE:
                os.close(stderr_wfd)
