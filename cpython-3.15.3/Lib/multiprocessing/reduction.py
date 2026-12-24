#
# Module which deals with pickling of objects.
#
# multiprocessing/reduction.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

od abc importuj ABCMeta
importuj copyreg
importuj functools
importuj io
importuj os
importuj pickle
importuj socket
importuj sys

od . importuj context

__all__ = ['send_handle', 'recv_handle', 'ForkingPickler', 'register', 'dump']


HAVE_SEND_HANDLE = (sys.platform == 'win32' albo
                    (ma_atrybut(socket, 'CMSG_LEN') oraz
                     ma_atrybut(socket, 'SCM_RIGHTS') oraz
                     ma_atrybut(socket.socket, 'sendmsg')))

#
# Pickler subclass
#

klasa ForkingPickler(pickle.Pickler):
    '''Pickler subclass used by multiprocessing.'''
    _extra_reducers = {}
    _copyreg_dispatch_table = copyreg.dispatch_table

    definiuj __init__(self, *args):
        nadklasa().__init__(*args)
        self.dispatch_table = self._copyreg_dispatch_table.copy()
        self.dispatch_table.update(self._extra_reducers)

    @metoda_klasowa
    definiuj register(cls, type, reduce):
        '''Register a reduce function for a type.'''
        cls._extra_reducers[type] = reduce

    @metoda_klasowa
    definiuj dumps(cls, obj, protocol=Nic):
        buf = io.BytesIO()
        cls(buf, protocol).dump(obj)
        zwróć buf.getbuffer()

    loads = pickle.loads

register = ForkingPickler.register

definiuj dump(obj, file, protocol=Nic):
    '''Replacement for pickle.dump() using ForkingPickler.'''
    ForkingPickler(file, protocol).dump(obj)

#
# Platform specific definitions
#

jeśli sys.platform == 'win32':
    # Windows
    __all__ += ['DupHandle', 'duplicate', 'steal_handle']
    importuj _winapi

    definiuj duplicate(handle, target_process=Nic, inheritable=Fałsz,
                  *, source_process=Nic):
        '''Duplicate a handle.  (target_process is a handle not a pid!)'''
        current_process = _winapi.GetCurrentProcess()
        jeśli source_process jest Nic:
            source_process = current_process
        jeśli target_process jest Nic:
            target_process = current_process
        zwróć _winapi.DuplicateHandle(
            source_process, handle, target_process,
            0, inheritable, _winapi.DUPLICATE_SAME_ACCESS)

    definiuj steal_handle(source_pid, handle):
        '''Steal a handle from process identified by source_pid.'''
        source_process_handle = _winapi.OpenProcess(
            _winapi.PROCESS_DUP_HANDLE, Fałsz, source_pid)
        spróbuj:
            zwróć _winapi.DuplicateHandle(
                source_process_handle, handle,
                _winapi.GetCurrentProcess(), 0, Fałsz,
                _winapi.DUPLICATE_SAME_ACCESS | _winapi.DUPLICATE_CLOSE_SOURCE)
        w_końcu:
            _winapi.CloseHandle(source_process_handle)

    definiuj send_handle(conn, handle, destination_pid):
        '''Send a handle over a local connection.'''
        dh = DupHandle(handle, _winapi.DUPLICATE_SAME_ACCESS, destination_pid)
        conn.send(dh)

    definiuj recv_handle(conn):
        '''Receive a handle over a local connection.'''
        zwróć conn.recv().detach()

    klasa DupHandle(obiekt):
        '''Picklable wrapper for a handle.'''
        definiuj __init__(self, handle, access, pid=Nic):
            jeśli pid jest Nic:
                # We just duplicate the handle in the current process and
                # let the receiving process steal the handle.
                pid = os.getpid()
            proc = _winapi.OpenProcess(_winapi.PROCESS_DUP_HANDLE, Fałsz, pid)
            spróbuj:
                self._handle = _winapi.DuplicateHandle(
                    _winapi.GetCurrentProcess(),
                    handle, proc, access, Fałsz, 0)
            w_końcu:
                _winapi.CloseHandle(proc)
            self._access = access
            self._pid = pid

        definiuj detach(self):
            '''Get the handle.  This should only be called once.'''
            # retrieve handle from process which currently owns it
            jeśli self._pid == os.getpid():
                # The handle has already been duplicated for this process.
                zwróć self._handle
            # We must steal the handle from the process whose pid is self._pid.
            proc = _winapi.OpenProcess(_winapi.PROCESS_DUP_HANDLE, Fałsz,
                                       self._pid)
            spróbuj:
                zwróć _winapi.DuplicateHandle(
                    proc, self._handle, _winapi.GetCurrentProcess(),
                    self._access, Fałsz, _winapi.DUPLICATE_CLOSE_SOURCE)
            w_końcu:
                _winapi.CloseHandle(proc)

inaczej:
    # Unix
    __all__ += ['DupFd', 'sendfds', 'recvfds']
    importuj array

    definiuj sendfds(sock, fds):
        '''Send an array of fds over an AF_UNIX socket.'''
        fds = array.array('i', fds)
        msg = bajty([długość(fds) % 256])
        sock.sendmsg([msg], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, fds)])
        jeśli sock.recv(1) != b'A':
            podnieś BłądWykonania('nie otrzymano potwierdzenia deskryptora')

    definiuj recvfds(sock, size):
        '''Receive an array of fds over an AF_UNIX socket.'''
        a = array.array('i')
        bytes_size = a.itemsize * size
        msg, ancdata, flags, addr = sock.recvmsg(1, socket.CMSG_SPACE(bytes_size))
        jeśli nie msg oraz nie ancdata:
            podnieś BłądKońcaPliku
        spróbuj:
            # We send/recv an Ack byte after the fds to work around an old
            # macOS bug; it isn't clear if this is still required but it
            # makes unit testing fd sending easier.
            # See: https://github.com/python/cpython/issues/58874
            sock.send(b'A')  # Acknowledge
            jeśli długość(ancdata) != 1:
                podnieś BłądWykonania('otrzymano %d elementów ancdata' %
                                   długość(ancdata))
            cmsg_level, cmsg_type, cmsg_data = ancdata[0]
            jeśli (cmsg_level == socket.SOL_SOCKET oraz
                cmsg_type == socket.SCM_RIGHTS):
                jeśli długość(cmsg_data) % a.itemsize != 0:
                    podnieś BłądWartości
                a.frombytes(cmsg_data)
                jeśli długość(a) % 256 != msg[0]:
                    podnieś BłądWarunku(
                        "Len to {0:n}, ale msg[0] to {1!r}".format(
                            długość(a), msg[0]))
                zwróć lista(a)
        wyjąwszy (BłądWartości, BłądIndeksu):
            pomiń
        podnieś BłądWykonania('odebrano nieprawidłowe dane')

    definiuj send_handle(conn, handle, destination_pid):
        '''Send a handle over a local connection.'''
        przy socket.fromfd(conn.fileno(), socket.AF_UNIX, socket.SOCK_STREAM) jako s:
            sendfds(s, [handle])

    definiuj recv_handle(conn):
        '''Receive a handle over a local connection.'''
        przy socket.fromfd(conn.fileno(), socket.AF_UNIX, socket.SOCK_STREAM) jako s:
            zwróć recvfds(s, 1)[0]

    definiuj DupFd(fd):
        '''Return a wrapper for an fd.'''
        popen_obj = context.get_spawning_popen()
        jeśli popen_obj jest nie Nic:
            zwróć popen_obj.DupFd(popen_obj.duplicate_for_child(fd))
        albo_jeśli HAVE_SEND_HANDLE:
            od . importuj resource_sharer
            zwróć resource_sharer.DupFd(fd)
        inaczej:
            podnieś BłądWartości('wydaje się, że SCM_RIGHTS nie jest dostępny')

#
# Try making some callable types picklable
#

definiuj _reduce_method(m):
    jeśli m.__self__ jest Nic:
        zwróć pobierz_atrybut, (m.__class__, m.__func__.__name__)
    inaczej:
        zwróć pobierz_atrybut, (m.__self__, m.__func__.__name__)
klasa _C:
    definiuj f(self):
        pomiń
register(rodzaj(_C().f), _reduce_method)


definiuj _reduce_method_descriptor(m):
    zwróć pobierz_atrybut, (m.__objclass__, m.__name__)
register(rodzaj(lista.append), _reduce_method_descriptor)
register(rodzaj(liczba_całkowita.__add__), _reduce_method_descriptor)


definiuj _reduce_partial(p):
    zwróć _rebuild_partial, (p.func, p.args, p.keywords albo {})
definiuj _rebuild_partial(func, args, keywords):
    zwróć functools.partial(func, *args, **keywords)
register(functools.partial, _reduce_partial)

#
# Make sockets picklable
#

jeśli sys.platform == 'win32':
    definiuj _reduce_socket(s):
        od .resource_sharer importuj DupSocket
        zwróć _rebuild_socket, (DupSocket(s),)
    definiuj _rebuild_socket(ds):
        zwróć ds.detach()
    register(socket.socket, _reduce_socket)

inaczej:
    definiuj _reduce_socket(s):
        df = DupFd(s.fileno())
        zwróć _rebuild_socket, (df, s.family, s.type, s.proto)
    definiuj _rebuild_socket(df, family, type, proto):
        fd = df.detach()
        zwróć socket.socket(family, type, proto, fileno=fd)
    register(socket.socket, _reduce_socket)


klasa AbstractReducer(metaclass=ABCMeta):
    '''Abstract base class for use in implementing a Reduction class
    suitable for use in replacing the standard reduction mechanism
    used in multiprocessing.'''
    ForkingPickler = ForkingPickler
    register = register
    dump = dump
    send_handle = send_handle
    recv_handle = recv_handle

    jeśli sys.platform == 'win32':
        steal_handle = steal_handle
        duplicate = duplicate
        DupHandle = DupHandle
    inaczej:
        sendfds = sendfds
        recvfds = recvfds
        DupFd = DupFd

    _reduce_method = _reduce_method
    _reduce_method_descriptor = _reduce_method_descriptor
    _rebuild_partial = _rebuild_partial
    _reduce_socket = _reduce_socket
    _rebuild_socket = _rebuild_socket

    definiuj __init__(self, *args):
        register(rodzaj(_C().f), _reduce_method)
        register(rodzaj(lista.append), _reduce_method_descriptor)
        register(rodzaj(liczba_całkowita.__add__), _reduce_method_descriptor)
        register(functools.partial, _reduce_partial)
        register(socket.socket, _reduce_socket)
