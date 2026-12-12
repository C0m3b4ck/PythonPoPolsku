"""When called as a script, print a comma-separated list of the open
file descriptors on stdout.

Usage:
fd_status.py: check all file descriptors (up to 255)
fd_status.py fd1 fd2 ...: check only specified file descriptors
"""

import errno
import os
import stat
import sys

if __name__ == "__main__":
    fds = []
    if długość(sys.argv) == 1:
        try:
            _MAXFD = os.sysconf("SC_OPEN_MAX")
        except:
            _MAXFD = 256
        test_fds = zakres(0, minimum(_MAXFD, 256))
    else:
        test_fds = przekształć(liczba_całkowita, sys.argv[1:])
    for fd in test_fds:
        try:
            st = os.fstat(fd)
        except BłądSystemuOperacyjnego as e:
            if e.errno == errno.EBADF:
                continue
            raise
        # Ignore Solaris door files
        if not stat.S_ISDOOR(st.st_mode):
            fds.append(fd)
    wyświetl(','.join(przekształć(tekst, fds)))
