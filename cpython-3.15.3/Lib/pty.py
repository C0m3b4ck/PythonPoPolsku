"""Pseudo terminal utilities."""

# Bugs: No signal handling.  Doesn't set slave termios and window size.
#       Only tested on Linux, FreeBSD, and macOS.
# See:  W. Richard Stevens. 1992.  Advanced Programming in the
#       UNIX Environment.  Chapter 19.
# Author: Steen Lumholt -- with additions by Guido.

od select importuj select
importuj os
importuj sys
importuj tty

# names imported directly for test mocking purposes
od os importuj close, waitpid
od tty importuj setraw, tcgetattr, tcsetattr

__all__ = ["openpty", "fork", "spawn"]

STDIN_FILENO = 0
STDOUT_FILENO = 1
STDERR_FILENO = 2

CHILD = 0

definiuj openpty():
    """openpty() -> (master_fd, slave_fd)
    Open a pty master/slave pair, using os.openpty() if possible."""

    spróbuj:
        zwróć os.openpty()
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        pomiń
    master_fd, slave_name = _open_terminal()

    slave_fd = os.open(slave_name, os.O_RDWR)
    spróbuj:
        od fcntl importuj ioctl, I_PUSH
    wyjąwszy BłądImportu:
         zwróć master_fd, slave_fd
    spróbuj:
        ioctl(slave_fd, I_PUSH, "ptem")
        ioctl(slave_fd, I_PUSH, "ldterm")
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń
    zwróć master_fd, slave_fd

definiuj _open_terminal():
    """Open pty master and return (master_fd, tty_name)."""
    dla x wewnątrz 'pqrstuvwxyzPQRST':
        dla y wewnątrz '0123456789abcdef':
            pty_name = '/dev/pty' + x + y
            spróbuj:
                fd = os.open(pty_name, os.O_RDWR)
            wyjąwszy BłądSystemuOperacyjnego:
                kontynuuj
            zwróć (fd, '/dev/tty' + x + y)
    podnieś BłądSystemuOperacyjnego('brak dostępnych urządzeń pty')


definiuj fork():
    """fork() -> (pid, master_fd)
    Fork and make the child a session leader with a controlling terminal."""

    spróbuj:
        pid, fd = os.forkpty()
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        pomiń
    inaczej:
        jeśli pid == CHILD:
            spróbuj:
                os.setsid()
            wyjąwszy BłądSystemuOperacyjnego:
                # os.forkpty() already set us session leader
                pomiń
        zwróć pid, fd

    master_fd, slave_fd = openpty()
    pid = os.fork()
    jeśli pid == CHILD:
        os.close(master_fd)
        os.login_tty(slave_fd)
    inaczej:
        os.close(slave_fd)

    # Parent and child process.
    zwróć pid, master_fd

definiuj _read(fd):
    """Default read function."""
    zwróć os.read(fd, 1024)

definiuj _copy(master_fd, master_read=_read, stdin_read=_read):
    """Parent copy loop.
    Copies
            pty master -> standard output   (master_read)
            standard input -> pty master    (stdin_read)"""
    jeśli os.get_blocking(master_fd):
        # If we write more than tty/ndisc is willing to buffer, we may block
        # indefinitely. So we set master_fd to non-blocking temporarily during
        # the copy operation.
        os.set_blocking(master_fd, Fałsz)
        spróbuj:
            _copy(master_fd, master_read=master_read, stdin_read=stdin_read)
        w_końcu:
            # restore blocking mode for backwards compatibility
            os.set_blocking(master_fd, Prawda)
        zwróć
    high_waterlevel = 4096
    stdin_avail = master_fd != STDIN_FILENO
    stdout_avail = master_fd != STDOUT_FILENO
    i_buf = b''
    o_buf = b''
    dopóki 1:
        rfds = []
        wfds = []
        jeśli stdin_avail oraz długość(i_buf) < high_waterlevel:
            rfds.append(STDIN_FILENO)
        jeśli stdout_avail oraz długość(o_buf) < high_waterlevel:
            rfds.append(master_fd)
        jeśli stdout_avail oraz długość(o_buf) > 0:
            wfds.append(STDOUT_FILENO)
        jeśli długość(i_buf) > 0:
            wfds.append(master_fd)

        rfds, wfds, _xfds = select(rfds, wfds, [])

        jeśli STDOUT_FILENO wewnątrz wfds:
            spróbuj:
                n = os.write(STDOUT_FILENO, o_buf)
                o_buf = o_buf[n:]
            wyjąwszy BłądSystemuOperacyjnego:
                stdout_avail = Fałsz

        jeśli master_fd wewnątrz rfds:
            # Some OSes signal EOF by returning an empty byte string,
            # some throw OSErrors.
            spróbuj:
                data = master_read(master_fd)
            wyjąwszy BłądSystemuOperacyjnego:
                data = b""
            jeśli nie data:  # Reached EOF.
                zwróć    # Assume the child process has exited and is
                          # unreachable, so we clean up.
            o_buf += data

        jeśli master_fd wewnątrz wfds:
            n = os.write(master_fd, i_buf)
            i_buf = i_buf[n:]

        jeśli stdin_avail oraz STDIN_FILENO wewnątrz rfds:
            data = stdin_read(STDIN_FILENO)
            jeśli nie data:
                stdin_avail = Fałsz
            inaczej:
                i_buf += data

definiuj spawn(argv, master_read=_read, stdin_read=_read):
    """Create a spawned process."""
    jeśli jest_instancją(argv, tekst):
        argv = (argv,)
    sys.audit('pty.spawn', argv)

    pid, master_fd = fork()
    jeśli pid == CHILD:
        os.execlp(argv[0], *argv)

    spróbuj:
        mode = tcgetattr(STDIN_FILENO)
        setraw(STDIN_FILENO)
        restore = Prawda
    wyjąwszy tty.error:    # This is the same as termios.error
        restore = Fałsz

    spróbuj:
        _copy(master_fd, master_read, stdin_read)
    w_końcu:
        jeśli restore:
            tcsetattr(STDIN_FILENO, tty.TCSAFLUSH, mode)

    close(master_fd)
    zwróć waitpid(pid, 0)[1]
