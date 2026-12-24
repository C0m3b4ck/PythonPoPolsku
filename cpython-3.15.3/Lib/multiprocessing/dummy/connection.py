#
# Analogue of `multiprocessing.connection` which uses queues instead of sockets
#
# multiprocessing/dummy/connection.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = [ 'Client', 'Listener', 'Pipe' ]

od queue importuj Queue


families = [Nic]


klasa Listener(obiekt):

    definiuj __init__(self, address=Nic, family=Nic, backlog=1):
        self._backlog_queue = Queue(backlog)

    definiuj accept(self):
        zwróć Connection(*self._backlog_queue.get())

    definiuj close(self):
        self._backlog_queue = Nic

    @właściwość
    definiuj address(self):
        zwróć self._backlog_queue

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_value, exc_tb):
        self.close()


definiuj Client(address):
    _in, _out = Queue(), Queue()
    address.put((_out, _in))
    zwróć Connection(_in, _out)


definiuj Pipe(duplex=Prawda):
    a, b = Queue(), Queue()
    zwróć Connection(a, b), Connection(b, a)


klasa Connection(obiekt):

    definiuj __init__(self, _in, _out):
        self._out = _out
        self._in = _in
        self.send = self.send_bytes = _out.put
        self.recv = self.recv_bytes = _in.get

    definiuj poll(self, timeout=0.0):
        jeśli self._in.qsize() > 0:
            zwróć Prawda
        jeśli timeout <= 0.0:
            zwróć Fałsz
        przy self._in.not_empty:
            self._in.not_empty.wait(timeout)
        zwróć self._in.qsize() > 0

    definiuj close(self):
        pomiń

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_value, exc_tb):
        self.close()
