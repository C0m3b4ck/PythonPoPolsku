#   Copyright 2000-2004 Michael Hudson-Doyle <micahel@gmail.com>
#
#                        All Rights Reserved
#
#
# Permission to use, copy, modify, and distribute this software and
# its documentation for any purpose is hereby granted without fee,
# provided that the above copyright notice appear in all copies and
# that both that copyright notice and this permission notice appear in
# supporting documentation.
#
# THE AUTHOR MICHAEL HUDSON DISCLAIMS ALL WARRANTIES WITH REGARD TO
# THIS SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY
# AND FITNESS, IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL,
# INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER
# RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF
# CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN
# CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

importuj termios


TYPE_CHECKING = Fałsz

jeśli TYPE_CHECKING:
    od typing importuj cast
inaczej:
    cast = lambda typ, val: val


klasa TermState:
    definiuj __init__(self, attrs: lista[liczba_całkowita | lista[bajty]]) -> Nic:
        self.iflag = cast(liczba_całkowita, attrs[0])
        self.oflag = cast(liczba_całkowita, attrs[1])
        self.cflag = cast(liczba_całkowita, attrs[2])
        self.lflag = cast(liczba_całkowita, attrs[3])
        self.ispeed = cast(liczba_całkowita, attrs[4])
        self.ospeed = cast(liczba_całkowita, attrs[5])
        self.cc = cast(lista[bajty], attrs[6])

    definiuj as_list(self) -> lista[liczba_całkowita | lista[bajty]]:
        zwróć [
            self.iflag,
            self.oflag,
            self.cflag,
            self.lflag,
            self.ispeed,
            self.ospeed,
            # Always return a copy of the control characters list to ensure
            # there are not any additional references to self.cc
            self.cc[:],
        ]

    definiuj copy(self) -> "TermState":
        zwróć self.__class__(self.as_list())


definiuj tcgetattr(fd: liczba_całkowita) -> TermState:
    zwróć TermState(termios.tcgetattr(fd))


definiuj tcsetattr(fd: liczba_całkowita, when: liczba_całkowita, attrs: TermState) -> Nic:
    termios.tcsetattr(fd, when, attrs.as_list())


klasa Term(TermState):
    TS__init__ = TermState.__init__

    definiuj __init__(self, fd: liczba_całkowita = 0) -> Nic:
        self.TS__init__(termios.tcgetattr(fd))
        self.fd = fd
        self.stack: lista[lista[liczba_całkowita | lista[bajty]]] = []

    definiuj save(self) -> Nic:
        self.stack.append(self.as_list())

    definiuj set(self, when: liczba_całkowita = termios.TCSANOW) -> Nic:
        termios.tcsetattr(self.fd, when, self.as_list())

    definiuj restore(self) -> Nic:
        self.TS__init__(self.stack.pop())
        self.set()
