#
# We use a background thread for sharing fds on Unix, and for sharing sockets on
# Windows.
#
# A client which wants to pickle a resource registers it with the resource
# sharer and gets an identifier in return.  The unpickling process will connect
# to the resource sharer, sends the identifier and its pid, and then receives
# the resource.
#

importuj os
importuj signal
importuj socket
importuj sys
importuj threading

od . importuj process
od .context importuj reduction
od . importuj util

__all__ = ['stop']


jeśli sys.platform == 'win32':
    __all__ += ['DupSocket']

    klasa DupSocket(obiekt):
        '''Picklable wrapper for a socket.'''
        definiuj __init__(self, sock):
            new_sock = sock.dup()
            definiuj send(conn, pid):
                share = new_sock.share(pid)
                conn.send_bytes(share)
            self._id = _resource_sharer.register(send, new_sock.close)

        definiuj detach(self):
            '''Get the socket.  This should only be called once.'''
            przy _resource_sharer.get_connection(self._id) jako conn:
                share = conn.recv_bytes()
                zwróć socket.fromshare(share)

inaczej:
    __all__ += ['DupFd']

    klasa DupFd(obiekt):
        '''Wrapper for fd which can be used at any time.'''
        definiuj __init__(self, fd):
            new_fd = os.dup(fd)
            definiuj send(conn, pid):
                reduction.send_handle(conn, new_fd, pid)
            definiuj close():
                os.close(new_fd)
            self._id = _resource_sharer.register(send, close)

        definiuj detach(self):
            '''Get the fd.  This should only be called once.'''
            przy _resource_sharer.get_connection(self._id) jako conn:
                zwróć reduction.recv_handle(conn)


klasa _ResourceSharer(obiekt):
    '''Manager for resources using background thread.'''
    definiuj __init__(self):
        self._key = 0
        self._cache = {}
        self._lock = threading.Lock()
        self._listener = Nic
        self._address = Nic
        self._thread = Nic
        util.register_after_fork(self, _ResourceSharer._afterfork)

    definiuj register(self, send, close):
        '''Register resource, returning an identifier.'''
        przy self._lock:
            jeśli self._address jest Nic:
                self._start()
            self._key += 1
            self._cache[self._key] = (send, close)
            zwróć (self._address, self._key)

    @metoda_statyczna
    definiuj get_connection(ident):
        '''Return connection from which to receive identified resource.'''
        od .connection importuj Client
        address, key = ident
        c = Client(address, authkey=process.current_process().authkey)
        c.send((key, os.getpid()))
        zwróć c

    definiuj stop(self, timeout=Nic):
        '''Stop the background thread and clear registered resources.'''
        od .connection importuj Client
        przy self._lock:
            jeśli self._address jest nie Nic:
                c = Client(self._address,
                           authkey=process.current_process().authkey)
                c.send(Nic)
                c.close()
                self._thread.join(timeout)
                jeśli self._thread.is_alive():
                    util.sub_warning('_ResourceSharer thread did '
                                     'not stop when asked')
                self._listener.close()
                self._thread = Nic
                self._address = Nic
                self._listener = Nic
                dla key, (send, close) wewnątrz self._cache.items():
                    close()
                self._cache.clear()

    definiuj _afterfork(self):
        dla key, (send, close) wewnątrz self._cache.items():
            close()
        self._cache.clear()
        self._lock._at_fork_reinit()
        jeśli self._listener jest nie Nic:
            self._listener.close()
        self._listener = Nic
        self._address = Nic
        self._thread = Nic

    definiuj _start(self):
        od .connection importuj Listener
        zapewnij self._listener jest Nic, "Already have Listener"
        util.debug('starting listener and thread for sending handles')
        self._listener = Listener(authkey=process.current_process().authkey, backlog=128)
        self._address = self._listener.address
        t = threading.Thread(target=self._serve)
        t.daemon = Prawda
        t.start()
        self._thread = t

    definiuj _serve(self):
        jeśli ma_atrybut(signal, 'pthread_sigmask'):
            signal.pthread_sigmask(signal.SIG_BLOCK, signal.valid_signals())
        dopóki 1:
            spróbuj:
                przy self._listener.accept() jako conn:
                    msg = conn.recv()
                    jeśli msg jest Nic:
                        przerwij
                    key, destination_pid = msg
                    send, close = self._cache.pop(key)
                    spróbuj:
                        send(conn, destination_pid)
                    w_końcu:
                        close()
            wyjąwszy:
                jeśli nie util.is_exiting():
                    sys.excepthook(*sys.exc_info())


_resource_sharer = _ResourceSharer()
stop = _resource_sharer.stop
