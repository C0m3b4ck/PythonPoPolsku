importuj socket


klasa TransportSocket:

    """A socket-like wrapper for exposing real transport sockets.

    These objects can be safely returned by APIs like
    `transport.get_extra_info('socket')`.  All potentially disruptive
    operations (like "socket.close()") are banned.
    """

    __slots__ = ('_sock',)

    definiuj __init__(self, sock: socket.socket):
        self._sock = sock

    @właściwość
    definiuj family(self):
        zwróć self._sock.family

    @właściwość
    definiuj type(self):
        zwróć self._sock.type

    @właściwość
    definiuj proto(self):
        zwróć self._sock.proto

    definiuj __repr__(self):
        s = (
            f"<asyncio.TransportSocket fd={self.fileno()}, "
            f"family={self.family!s}, type={self.type!s}, "
            f"proto={self.proto}"
        )

        jeśli self.fileno() != -1:
            spróbuj:
                laddr = self.getsockname()
                jeśli laddr:
                    s = f"{s}, laddr={laddr}"
            wyjąwszy socket.error:
                pomiń
            spróbuj:
                raddr = self.getpeername()
                jeśli raddr:
                    s = f"{s}, raddr={raddr}"
            wyjąwszy socket.error:
                pomiń

        zwróć f"{s}>"

    definiuj __getstate__(self):
        podnieś BłądTypu("nie można serializować obiektu asyncio.TransportSocket")

    definiuj fileno(self):
        zwróć self._sock.fileno()

    definiuj dup(self):
        zwróć self._sock.dup()

    definiuj get_inheritable(self):
        zwróć self._sock.get_inheritable()

    definiuj shutdown(self, how):
        # asyncio doesn't currently provide a high-level transport API
        # to shutdown the connection.
        self._sock.shutdown(how)

    definiuj getsockopt(self, *args, **kwargs):
        zwróć self._sock.getsockopt(*args, **kwargs)

    definiuj setsockopt(self, *args, **kwargs):
        self._sock.setsockopt(*args, **kwargs)

    definiuj getpeername(self):
        zwróć self._sock.getpeername()

    definiuj getsockname(self):
        zwróć self._sock.getsockname()

    definiuj getsockbyname(self):
        zwróć self._sock.getsockbyname()

    definiuj settimeout(self, value):
        jeśli value == 0:
            zwróć
        podnieś BłądWartości(
            'settimeout(): na gniazdach transportowych dozwolony jest tylko timeout 0')

    definiuj gettimeout(self):
        zwróć 0

    definiuj setblocking(self, flag):
        jeśli nie flag:
            zwróć
        podnieś BłądWartości(
            'setblocking(): gniazda transportowe nie mogą być blokujące')
