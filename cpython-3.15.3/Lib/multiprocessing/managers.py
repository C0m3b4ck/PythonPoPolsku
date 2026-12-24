#
# Module providing manager classes for dealing
# with shared objects
#
# multiprocessing/managers.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

__all__ = [ 'BaseManager', 'SyncManager', 'BaseProxy', 'Token' ]

#
# Imports
#

importuj sys
importuj threading
importuj signal
importuj array
importuj collections.abc
importuj queue
importuj time
importuj types
importuj os
od os importuj getpid

od traceback importuj format_exc

od . importuj connection
od .context importuj reduction, get_spawning_popen, ProcessError
od . importuj pool
od . importuj process
od . importuj util
od . importuj get_context
spróbuj:
    od . importuj shared_memory
wyjąwszy BłądImportu:
    HAS_SHMEM = Fałsz
inaczej:
    HAS_SHMEM = Prawda
    __all__.append('SharedMemoryManager')

#
# Register some things for pickling
#

definiuj reduce_array(a):
    zwróć array.array, (a.typecode, a.tobytes())
reduction.register(array.array, reduce_array)

view_types = [rodzaj(pobierz_atrybut({}, name)()) dla name wewnątrz ('items','keys','values')]
definiuj rebuild_as_list(obj):
    zwróć lista, (lista(obj),)
dla view_type wewnątrz view_types:
    reduction.register(view_type, rebuild_as_list)
usuń view_type, view_types

#
# Type for identifying shared objects
#

klasa Token(obiekt):
    '''
    Type to uniquely identify a shared object
    '''
    __slots__ = ('typeid', 'address', 'id')

    definiuj __init__(self, typeid, address, id):
        (self.typeid, self.address, self.id) = (typeid, address, id)

    definiuj __getstate__(self):
        zwróć (self.typeid, self.address, self.id)

    definiuj __setstate__(self, state):
        (self.typeid, self.address, self.id) = state

    definiuj __repr__(self):
        zwróć '%s(typeid=%r, address=%r, id=%r)' % \
               (self.__class__.__name__, self.typeid, self.address, self.id)

#
# Function for communication with a manager's server process
#

definiuj dispatch(c, id, methodname, args=(), kwds={}):
    '''
    Send a message to manager using connection `c` and return response
    '''
    c.send((id, methodname, args, kwds))
    kind, result = c.recv()
    jeśli kind == '#RETURN':
        zwróć result
    spróbuj:
        podnieś convert_to_error(kind, result)
    w_końcu:
        usuń result  # break reference cycle

definiuj convert_to_error(kind, result):
    jeśli kind == '#ERROR':
        zwróć result
    albo_jeśli kind wewnątrz ('#TRACEBACK', '#UNSERIALIZABLE'):
        jeśli nie jest_instancją(result, tekst):
            podnieś BłądTypu(
                "Result {0!r} (kind '{1}') ma typ {2}, a nie str".format(
                    result, kind, rodzaj(result)))
        jeśli kind == '#UNSERIALIZABLE':
            zwróć RemoteError('Unserializable message: %s\n' % result)
        inaczej:
            zwróć RemoteError(result)
    inaczej:
        zwróć BłądWartości('Unrecognized message type {!r}'.format(kind))

klasa RemoteError(Wyjątek):
    definiuj __str__(self):
        zwróć ('\n' + '-'*75 + '\n' + tekst(self.args[0]) + '-'*75)

#
# Functions for finding the method names of an object
#

definiuj all_methods(obj):
    '''
    Return a list of names of methods of `obj`
    '''
    temp = []
    dla name wewnątrz spis_atrybutów(obj):
        func = pobierz_atrybut(obj, name)
        jeśli wywoływalny(func):
            temp.append(name)
    zwróć temp

definiuj public_methods(obj):
    '''
    Return a list of names of methods of `obj` which do not start with '_'
    '''
    zwróć [name dla name wewnątrz all_methods(obj) jeśli name[0] != '_']

#
# Server which is run in a process controlled by a manager
#

klasa Server(obiekt):
    '''
    Server class which runs in a process controlled by a manager object
    '''
    public = ['shutdown', 'create', 'accept_connection', 'get_methods',
              'debug_info', 'number_of_objects', 'dummy', 'incref', 'decref']

    definiuj __init__(self, registry, address, authkey, serializer):
        jeśli nie jest_instancją(authkey, bajty):
            podnieś BłądTypu(
                "Authkey {0!r} ma typ {1!s}, a nie bytes".format(
                    authkey, rodzaj(authkey)))
        self.registry = registry
        self.authkey = process.AuthenticationString(authkey)
        Listener, Client = listener_client[serializer]

        # do authentication later
        self.listener = Listener(address=address, backlog=128)
        self.address = self.listener.address

        self.id_to_obj = {'0': (Nic, ())}
        self.id_to_refcount = {}
        self.id_to_local_proxy_obj = {}
        self.mutex = threading.Lock()

    definiuj serve_forever(self):
        '''
        Run the server forever
        '''
        self.stop_event = threading.Event()
        process.current_process()._manager_server = self
        spróbuj:
            accepter = threading.Thread(target=self.accepter)
            accepter.daemon = Prawda
            accepter.start()
            spróbuj:
                dopóki nie self.stop_event.is_set():
                    self.stop_event.wait(1)
            wyjąwszy (PrzerwanieKlawiatury, WyjścieSystemowe):
                pomiń
        w_końcu:
            jeśli sys.stdout != sys.__stdout__: # what about stderr?
                util.debug('resetting stdout, stderr')
                sys.stdout = sys.__stdout__
                sys.stderr = sys.__stderr__
            sys.exit(0)

    definiuj accepter(self):
        dopóki Prawda:
            spróbuj:
                c = self.listener.accept()
            wyjąwszy BłądSystemuOperacyjnego:
                kontynuuj
            t = threading.Thread(target=self.handle_request, args=(c,))
            t.daemon = Prawda
            t.start()

    definiuj _handle_request(self, c):
        request = Nic
        spróbuj:
            connection.deliver_challenge(c, self.authkey)
            connection.answer_challenge(c, self.authkey)
            request = c.recv()
            ignore, funcname, args, kwds = request
            zapewnij funcname wewnątrz self.public, '%r unrecognized' % funcname
            func = pobierz_atrybut(self, funcname)
        wyjąwszy Wyjątek:
            msg = ('#TRACEBACK', format_exc())
        inaczej:
            spróbuj:
                result = func(c, *args, **kwds)
            wyjąwszy Wyjątek:
                msg = ('#TRACEBACK', format_exc())
            inaczej:
                msg = ('#RETURN', result)

        spróbuj:
            c.send(msg)
        wyjąwszy Wyjątek jako e:
            spróbuj:
                c.send(('#TRACEBACK', format_exc()))
            wyjąwszy Wyjątek:
                pomiń
            util.info('Failure to send message: %r', msg)
            util.info(' ... request was %r', request)
            util.info(' ... exception was %r', e)

    definiuj handle_request(self, conn):
        '''
        Handle a new connection
        '''
        spróbuj:
            self._handle_request(conn)
        wyjąwszy WyjścieSystemowe:
            # Server.serve_client() calls sys.exit(0) on EOF
            pomiń
        w_końcu:
            conn.close()

    definiuj serve_client(self, conn):
        '''
        Handle requests from the proxies in a particular process/thread
        '''
        util.debug('starting server thread to service %r',
                   threading.current_thread().name)

        recv = conn.recv
        send = conn.send
        id_to_obj = self.id_to_obj

        dopóki nie self.stop_event.is_set():

            spróbuj:
                methodname = obj = Nic
                request = recv()
                ident, methodname, args, kwds = request
                spróbuj:
                    obj, exposed, gettypeid = id_to_obj[ident]
                wyjąwszy BłądKlucza jako ke:
                    spróbuj:
                        obj, exposed, gettypeid = \
                            self.id_to_local_proxy_obj[ident]
                    wyjąwszy BłądKlucza:
                        podnieś ke

                jeśli methodname nie wewnątrz exposed:
                    podnieś BłądAtrybutu(
                        'metoda %r obiektu %r nie znajduje się w exposed=%r' %
                        (methodname, rodzaj(obj), exposed)
                        )

                function = pobierz_atrybut(obj, methodname)

                spróbuj:
                    res = function(*args, **kwds)
                wyjąwszy Wyjątek jako e:
                    msg = ('#ERROR', e)
                inaczej:
                    typeid = gettypeid oraz gettypeid.get(methodname, Nic)
                    jeśli typeid:
                        rident, rexposed = self.create(conn, typeid, res)
                        token = Token(typeid, self.address, rident)
                        msg = ('#PROXY', (rexposed, token))
                    inaczej:
                        msg = ('#RETURN', res)

            wyjąwszy BłądAtrybutu:
                jeśli methodname jest Nic:
                    msg = ('#TRACEBACK', format_exc())
                inaczej:
                    spróbuj:
                        fallback_func = self.fallback_mapping[methodname]
                        result = fallback_func(
                            self, conn, ident, obj, *args, **kwds
                            )
                        msg = ('#RETURN', result)
                    wyjąwszy Wyjątek:
                        msg = ('#TRACEBACK', format_exc())

            wyjąwszy BłądKońcaPliku:
                util.debug('got EOF -- exiting thread serving %r',
                           threading.current_thread().name)
                sys.exit(0)

            wyjąwszy Wyjątek:
                msg = ('#TRACEBACK', format_exc())

            spróbuj:
                spróbuj:
                    send(msg)
                wyjąwszy Wyjątek:
                    send(('#UNSERIALIZABLE', format_exc()))
            wyjąwszy Wyjątek jako e:
                util.info('exception in thread serving %r',
                        threading.current_thread().name)
                util.info(' ... message was %r', msg)
                util.info(' ... exception was %r', e)
                conn.close()
                sys.exit(1)

    definiuj fallback_getvalue(self, conn, ident, obj):
        zwróć obj

    definiuj fallback_str(self, conn, ident, obj):
        zwróć tekst(obj)

    definiuj fallback_repr(self, conn, ident, obj):
        zwróć reprezentacja(obj)

    fallback_mapping = {
        '__str__':fallback_str,
        '__repr__':fallback_repr,
        '#GETVALUE':fallback_getvalue
        }

    definiuj dummy(self, c):
        pomiń

    definiuj debug_info(self, c):
        '''
        Return some info --- useful to spot problems with refcounting
        '''
        # Perhaps include debug info about 'c'?
        przy self.mutex:
            result = []
            keys = lista(self.id_to_refcount.keys())
            keys.sort()
            dla ident wewnątrz keys:
                jeśli ident != '0':
                    result.append('  %s:       refcount=%s\n    %s' %
                                  (ident, self.id_to_refcount[ident],
                                   tekst(self.id_to_obj[ident][0])[:75]))
            zwróć '\n'.join(result)

    definiuj number_of_objects(self, c):
        '''
        Number of shared objects
        '''
        # Doesn't use (len(self.id_to_obj) - 1) as we shouldn't count ident='0'
        zwróć długość(self.id_to_refcount)

    definiuj shutdown(self, c):
        '''
        Shutdown this process
        '''
        spróbuj:
            util.debug('manager received shutdown message')
            c.send(('#RETURN', Nic))
        wyjąwszy:
            importuj traceback
            traceback.print_exc()
        w_końcu:
            self.stop_event.set()

    definiuj create(self, c, typeid, /, *args, **kwds):
        '''
        Create a new shared object and return its id
        '''
        przy self.mutex:
            callable, exposed, method_to_typeid, proxytype = \
                      self.registry[typeid]

            jeśli callable jest Nic:
                jeśli kwds albo (długość(args) != 1):
                    podnieś BłądWartości(
                        "bez wywoływalnego musi być jeden argument pozycyjny")
                obj = args[0]
            inaczej:
                obj = callable(*args, **kwds)

            jeśli exposed jest Nic:
                exposed = public_methods(obj)
            jeśli method_to_typeid jest nie Nic:
                jeśli nie jest_instancją(method_to_typeid, słownik):
                    podnieś BłądTypu(
                        "Method_to_typeid {0!r}: typ {1!s}, a nie dict".format(
                            method_to_typeid, rodzaj(method_to_typeid)))
                exposed = lista(exposed) + lista(method_to_typeid)

            ident = '%x' % identyfikator(obj)  # convert to string because xmlrpclib
                                    # only has 32 bit signed integers
            util.debug('%r callable returned object with id %r', typeid, ident)

            self.id_to_obj[ident] = (obj, zbiór(exposed), method_to_typeid)
            jeśli ident nie wewnątrz self.id_to_refcount:
                self.id_to_refcount[ident] = 0

        self.incref(c, ident)
        zwróć ident, krotka(exposed)

    definiuj get_methods(self, c, token):
        '''
        Return the methods of the shared object indicated by token
        '''
        zwróć krotka(self.id_to_obj[token.id][1])

    definiuj accept_connection(self, c, name):
        '''
        Spawn a new thread to serve this connection
        '''
        threading.current_thread().name = name
        c.send(('#RETURN', Nic))
        self.serve_client(c)

    definiuj incref(self, c, ident):
        przy self.mutex:
            spróbuj:
                self.id_to_refcount[ident] += 1
            wyjąwszy BłądKlucza jako ke:
                # If no external references exist but an internal (to the
                # manager) still does and a new external reference is created
                # from it, restore the manager's tracking of it from the
                # previously stashed internal ref.
                jeśli ident wewnątrz self.id_to_local_proxy_obj:
                    self.id_to_refcount[ident] = 1
                    self.id_to_obj[ident] = \
                        self.id_to_local_proxy_obj[ident]
                    util.debug('Server re-enabled tracking & INCREF %r', ident)
                inaczej:
                    podnieś ke

    definiuj decref(self, c, ident):
        jeśli ident nie wewnątrz self.id_to_refcount oraz \
            ident wewnątrz self.id_to_local_proxy_obj:
            util.debug('Server DECREF skipping %r', ident)
            zwróć

        przy self.mutex:
            jeśli self.id_to_refcount[ident] <= 0:
                podnieś BłądWarunku(
                    "Id {0!s} ({1!r}) ma refcount {2:n}, a nie 1+".format(
                        ident, self.id_to_obj[ident],
                        self.id_to_refcount[ident]))
            self.id_to_refcount[ident] -= 1
            jeśli self.id_to_refcount[ident] == 0:
                usuń self.id_to_refcount[ident]

        jeśli ident nie wewnątrz self.id_to_refcount:
            # Two-step process in case the object turns out to contain other
            # proxy objects (e.g. a managed list of managed lists).
            # Otherwise, deleting self.id_to_obj[ident] would trigger the
            # deleting of the stored value (another managed object) which would
            # in turn attempt to acquire the mutex that is already held here.
            self.id_to_obj[ident] = (Nic, (), Nic)  # thread-safe
            util.debug('disposing of obj with id %r', ident)
            przy self.mutex:
                usuń self.id_to_obj[ident]


#
# Class to represent state of a manager
#

klasa State(obiekt):
    __slots__ = ['value']
    INITIAL = 0
    STARTED = 1
    SHUTDOWN = 2

#
# Mapping from serializer name to Listener and Client types
#

listener_client = {
    'pickle' : (connection.Listener, connection.Client),
    'xmlrpclib' : (connection.XmlListener, connection.XmlClient)
    }

#
# Definition of BaseManager
#

klasa BaseManager(obiekt):
    '''
    Base class for managers
    '''
    _registry = {}
    _Server = Server

    definiuj __init__(self, address=Nic, authkey=Nic, serializer='pickle',
                 ctx=Nic, *, shutdown_timeout=1.0):
        jeśli authkey jest Nic:
            authkey = process.current_process().authkey
        self._address = address     # XXX not final address if eg ('', 0)
        self._authkey = process.AuthenticationString(authkey)
        self._state = State()
        self._state.value = State.INITIAL
        self._serializer = serializer
        self._Listener, self._Client = listener_client[serializer]
        self._ctx = ctx albo get_context()
        self._shutdown_timeout = shutdown_timeout

    definiuj get_server(self):
        '''
        Return server object with serve_forever() method and address attribute
        '''
        jeśli self._state.value != State.INITIAL:
            jeśli self._state.value == State.STARTED:
                podnieś ProcessError("serwer został już uruchomiony")
            albo_jeśli self._state.value == State.SHUTDOWN:
                podnieś ProcessError("Manager został wyłączony")
            inaczej:
                podnieś ProcessError(
                    "Nieznany stan {!r}".format(self._state.value))
        zwróć Server(self._registry, self._address,
                      self._authkey, self._serializer)

    definiuj connect(self):
        '''
        Connect manager object to the server process
        '''
        Listener, Client = listener_client[self._serializer]
        conn = Client(self._address, authkey=self._authkey)
        dispatch(conn, Nic, 'dummy')
        self._state.value = State.STARTED

    definiuj start(self, initializer=Nic, initargs=()):
        '''
        Spawn a server process for this manager object
        '''
        jeśli self._state.value != State.INITIAL:
            jeśli self._state.value == State.STARTED:
                podnieś ProcessError("serwer został już uruchomiony")
            albo_jeśli self._state.value == State.SHUTDOWN:
                podnieś ProcessError("Manager został wyłączony")
            inaczej:
                podnieś ProcessError(
                    "Nieznany stan {!r}".format(self._state.value))

        jeśli initializer jest nie Nic oraz nie wywoływalny(initializer):
            podnieś BłądTypu('initializer musi być wywoływalny')

        # pipe over which we will retrieve address of server
        reader, writer = connection.Pipe(duplex=Fałsz)

        # spawn process which runs a server
        self._process = self._ctx.Process(
            target=rodzaj(self)._run_server,
            args=(self._registry, self._address, self._authkey,
                  self._serializer, writer, initializer, initargs),
            )
        ident = ':'.join(tekst(i) dla i wewnątrz self._process._identity)
        self._process.name = rodzaj(self).__name__  + '-' + ident
        self._process.start()

        # get address of server
        writer.close()
        self._address = reader.recv()
        reader.close()

        # register a finalizer
        self._state.value = State.STARTED
        self.shutdown = util.Finalize(
            self, rodzaj(self)._finalize_manager,
            args=(self._process, self._address, self._authkey, self._state,
                  self._Client, self._shutdown_timeout),
            exitpriority=0
            )

    @metoda_klasowa
    definiuj _run_server(cls, registry, address, authkey, serializer, writer,
                    initializer=Nic, initargs=()):
        '''
        Create a server, report its address and run it
        '''
        # bpo-36368: protect server process from KeyboardInterrupt signals
        signal.signal(signal.SIGINT, signal.SIG_IGN)

        jeśli initializer jest nie Nic:
            initializer(*initargs)

        # create server
        server = cls._Server(registry, address, authkey, serializer)

        # inform parent process of the server's address
        writer.send(server.address)
        writer.close()

        # run the manager
        util.info('manager serving at %r', server.address)
        server.serve_forever()

    definiuj _create(self, typeid, /, *args, **kwds):
        '''
        Create a new shared object; return the token and exposed tuple
        '''
        zapewnij self._state.value == State.STARTED, 'server not yet started'
        conn = self._Client(self._address, authkey=self._authkey)
        spróbuj:
            id, exposed = dispatch(conn, Nic, 'create', (typeid,)+args, kwds)
        w_końcu:
            conn.close()
        zwróć Token(typeid, self._address, id), exposed

    definiuj join(self, timeout=Nic):
        '''
        Join the manager process (if it has been spawned)
        '''
        jeśli self._process jest nie Nic:
            self._process.join(timeout)
            jeśli nie self._process.is_alive():
                self._process = Nic

    definiuj _debug_info(self):
        '''
        Return some info about the servers shared objects and connections
        '''
        conn = self._Client(self._address, authkey=self._authkey)
        spróbuj:
            zwróć dispatch(conn, Nic, 'debug_info')
        w_końcu:
            conn.close()

    definiuj _number_of_objects(self):
        '''
        Return the number of shared objects
        '''
        conn = self._Client(self._address, authkey=self._authkey)
        spróbuj:
            zwróć dispatch(conn, Nic, 'number_of_objects')
        w_końcu:
            conn.close()

    definiuj __enter__(self):
        jeśli self._state.value == State.INITIAL:
            self.start()
        jeśli self._state.value != State.STARTED:
            jeśli self._state.value == State.INITIAL:
                podnieś ProcessError("nie udało się uruchomić serwera")
            albo_jeśli self._state.value == State.SHUTDOWN:
                podnieś ProcessError("Manager został wyłączony")
            inaczej:
                podnieś ProcessError(
                    "Nieznany stan {!r}".format(self._state.value))
        zwróć self

    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        self.shutdown()

    @metoda_statyczna
    definiuj _finalize_manager(process, address, authkey, state, _Client,
                          shutdown_timeout):
        '''
        Shutdown the manager process; will be registered as a finalizer
        '''
        jeśli process.is_alive():
            util.info('sending shutdown message to manager')
            spróbuj:
                conn = _Client(address, authkey=authkey)
                spróbuj:
                    dispatch(conn, Nic, 'shutdown')
                w_końcu:
                    conn.close()
            wyjąwszy Wyjątek:
                pomiń

            process.join(timeout=shutdown_timeout)
            jeśli process.is_alive():
                util.info('manager still alive')
                jeśli ma_atrybut(process, 'terminate'):
                    util.info('trying to `terminate()` manager process')
                    process.terminate()
                    process.join(timeout=shutdown_timeout)
                    jeśli process.is_alive():
                        util.info('manager still alive after terminate')
                        process.kill()
                        process.join()

        state.value = State.SHUTDOWN
        spróbuj:
            usuń BaseProxy._address_to_local[address]
        wyjąwszy BłądKlucza:
            pomiń

    @właściwość
    definiuj address(self):
        zwróć self._address

    @metoda_klasowa
    definiuj register(cls, typeid, callable=Nic, proxytype=Nic, exposed=Nic,
                 method_to_typeid=Nic, create_method=Prawda):
        '''
        Register a typeid with the manager type
        '''
        jeśli '_registry' nie wewnątrz cls.__dict__:
            cls._registry = cls._registry.copy()

        jeśli proxytype jest Nic:
            proxytype = AutoProxy

        exposed = exposed albo pobierz_atrybut(proxytype, '_exposed_', Nic)

        method_to_typeid = method_to_typeid albo \
                           pobierz_atrybut(proxytype, '_method_to_typeid_', Nic)

        jeśli method_to_typeid:
            dla key, value wewnątrz lista(method_to_typeid.items()): # isinstance?
                zapewnij rodzaj(key) jest tekst, '%r nie jest tekstem' % key
                zapewnij rodzaj(value) jest tekst, '%r nie jest tekstem' % value

        cls._registry[typeid] = (
            callable, exposed, method_to_typeid, proxytype
            )

        jeśli create_method:
            definiuj temp(self, /, *args, **kwds):
                util.debug('requesting creation of a shared %r object', typeid)
                token, exp = self._create(typeid, *args, **kwds)
                proxy = proxytype(
                    token, self._serializer, manager=self,
                    authkey=self._authkey, exposed=exp
                    )
                conn = self._Client(token.address, authkey=self._authkey)
                dispatch(conn, Nic, 'decref', (token.id,))
                zwróć proxy
            temp.__name__ = typeid
            ustaw_atrybut(cls, typeid, temp)

#
# Subclass of set which get cleared after a fork
#

klasa ProcessLocalSet(zbiór):
    definiuj __init__(self):
        util.register_after_fork(self, lambda obj: obj.clear())
    definiuj __reduce__(self):
        zwróć rodzaj(self), ()

#
# Definition of BaseProxy
#

klasa BaseProxy(obiekt):
    '''
    A base for proxies of shared objects
    '''
    _address_to_local = {}
    _mutex = util.ForkAwareThreadLock()

    # Each instance gets a `_serial` number. Unlike `id(...)`, this number
    # is never reused.
    _next_serial = 1

    definiuj __init__(self, token, serializer, manager=Nic,
                 authkey=Nic, exposed=Nic, incref=Prawda, manager_owned=Fałsz):
        przy BaseProxy._mutex:
            tls_serials = BaseProxy._address_to_local.get(token.address, Nic)
            jeśli tls_serials jest Nic:
                tls_serials = util.ForkAwareLocal(), ProcessLocalSet()
                BaseProxy._address_to_local[token.address] = tls_serials

            self._serial = BaseProxy._next_serial
            BaseProxy._next_serial += 1

        # self._tls is used to record the connection used by this
        # thread to communicate with the manager at token.address
        self._tls = tls_serials[0]

        # self._all_serials is a set used to record the identities of all
        # shared objects for which the current process owns references and
        # which are in the manager at token.address
        self._all_serials = tls_serials[1]

        self._token = token
        self._id = self._token.id
        self._manager = manager
        self._serializer = serializer
        self._Client = listener_client[serializer][1]

        # Should be set to True only when a proxy object is being created
        # on the manager server; primary use case: nested proxy objects.
        # RebuildProxy detects when a proxy is being created on the manager
        # and sets this value appropriately.
        self._owned_by_manager = manager_owned

        jeśli authkey jest nie Nic:
            self._authkey = process.AuthenticationString(authkey)
        albo_jeśli self._manager jest nie Nic:
            self._authkey = self._manager._authkey
        inaczej:
            self._authkey = process.current_process().authkey

        jeśli incref:
            self._incref()

        util.register_after_fork(self, BaseProxy._after_fork)

    definiuj _connect(self):
        util.debug('making connection to manager')
        name = process.current_process().name
        jeśli threading.current_thread().name != 'MainThread':
            name += '|' + threading.current_thread().name
        conn = self._Client(self._token.address, authkey=self._authkey)
        dispatch(conn, Nic, 'accept_connection', (name,))
        self._tls.connection = conn

    definiuj _callmethod(self, methodname, args=(), kwds={}):
        '''
        Try to call a method of the referent and return a copy of the result
        '''
        spróbuj:
            conn = self._tls.connection
        wyjąwszy BłądAtrybutu:
            util.debug('thread %r does not own a connection',
                       threading.current_thread().name)
            self._connect()
            conn = self._tls.connection

        conn.send((self._id, methodname, args, kwds))
        kind, result = conn.recv()

        jeśli kind == '#RETURN':
            zwróć result
        albo_jeśli kind == '#PROXY':
            exposed, token = result
            proxytype = self._manager._registry[token.typeid][-1]
            token.address = self._token.address
            proxy = proxytype(
                token, self._serializer, manager=self._manager,
                authkey=self._authkey, exposed=exposed
                )
            conn = self._Client(token.address, authkey=self._authkey)
            dispatch(conn, Nic, 'decref', (token.id,))
            zwróć proxy
        spróbuj:
            podnieś convert_to_error(kind, result)
        w_końcu:
            usuń result   # break reference cycle

    definiuj _getvalue(self):
        '''
        Get a copy of the value of the referent
        '''
        zwróć self._callmethod('#GETVALUE')

    definiuj _incref(self):
        jeśli self._owned_by_manager:
            util.debug('owned_by_manager skipped INCREF of %r', self._token.id)
            zwróć

        conn = self._Client(self._token.address, authkey=self._authkey)
        dispatch(conn, Nic, 'incref', (self._id,))
        util.debug('INCREF %r', self._token.id)

        self._all_serials.add(self._serial)

        state = self._manager oraz self._manager._state

        self._close = util.Finalize(
            self, BaseProxy._decref,
            args=(self._token, self._serial, self._authkey, state,
                  self._tls, self._all_serials, self._Client),
            exitpriority=10
            )

    @metoda_statyczna
    definiuj _decref(token, serial, authkey, state, tls, idset, _Client):
        idset.discard(serial)

        # check whether manager is still alive
        jeśli state jest Nic albo state.value == State.STARTED:
            # tell manager this process no longer cares about referent
            spróbuj:
                util.debug('DECREF %r', token.id)
                conn = _Client(token.address, authkey=authkey)
                dispatch(conn, Nic, 'decref', (token.id,))
            wyjąwszy Wyjątek jako e:
                util.debug('... decref failed %s', e)

        inaczej:
            util.debug('DECREF %r -- manager already shutdown', token.id)

        # check whether we can close this thread's connection because
        # the process owns no more references to objects for this manager
        jeśli nie idset oraz ma_atrybut(tls, 'connection'):
            util.debug('thread %r has no more proxies so closing conn',
                       threading.current_thread().name)
            tls.connection.close()
            usuń tls.connection

    definiuj _after_fork(self):
        self._manager = Nic
        spróbuj:
            self._incref()
        wyjąwszy Wyjątek jako e:
            # the proxy may just be for a manager which has shutdown
            util.info('incref failed: %s' % e)

    definiuj __reduce__(self):
        kwds = {}
        jeśli get_spawning_popen() jest nie Nic:
            kwds['authkey'] = self._authkey

        jeśli pobierz_atrybut(self, '_isauto', Fałsz):
            kwds['exposed'] = self._exposed_
            zwróć (RebuildProxy,
                    (AutoProxy, self._token, self._serializer, kwds))
        inaczej:
            zwróć (RebuildProxy,
                    (rodzaj(self), self._token, self._serializer, kwds))

    definiuj __deepcopy__(self, memo):
        zwróć self._getvalue()

    definiuj __repr__(self):
        zwróć '<%s object, typeid %r at %#x>' % \
               (rodzaj(self).__name__, self._token.typeid, identyfikator(self))

    definiuj __str__(self):
        '''
        Return representation of the referent (or a fall-back if that fails)
        '''
        spróbuj:
            zwróć self._callmethod('__repr__')
        wyjąwszy Wyjątek:
            zwróć reprezentacja(self)[:-1] + "; '__str__()' failed>"

#
# Function used for unpickling
#

definiuj RebuildProxy(func, token, serializer, kwds):
    '''
    Function used for unpickling proxy objects.
    '''
    server = pobierz_atrybut(process.current_process(), '_manager_server', Nic)
    jeśli server oraz server.address == token.address:
        util.debug('Rebuild a proxy owned by manager, token=%r', token)
        kwds['manager_owned'] = Prawda
        jeśli token.id nie wewnątrz server.id_to_local_proxy_obj:
            server.id_to_local_proxy_obj[token.id] = \
                server.id_to_obj[token.id]
    incref = (
        kwds.pop('incref', Prawda) oraz
        nie pobierz_atrybut(process.current_process(), '_inheriting', Fałsz)
        )
    zwróć func(token, serializer, incref=incref, **kwds)

#
# Functions to create proxies and proxy types
#

definiuj MakeProxyType(name, exposed, _cache={}):
    '''
    Return a proxy type whose methods are given by `exposed`
    '''
    exposed = krotka(exposed)
    spróbuj:
        zwróć _cache[(name, exposed)]
    wyjąwszy BłądKlucza:
        pomiń

    dic = {}

    dla meth wewnątrz exposed:
        wykonaj('''def %s(self, /, *args, **kwds):
        return self._callmethod(%r, args, kwds)''' % (meth, meth), dic)

    ProxyType = rodzaj(name, (BaseProxy,), dic)
    ProxyType._exposed_ = exposed
    _cache[(name, exposed)] = ProxyType
    zwróć ProxyType


definiuj AutoProxy(token, serializer, manager=Nic, authkey=Nic,
              exposed=Nic, incref=Prawda, manager_owned=Fałsz):
    '''
    Return an auto-proxy for `token`
    '''
    _Client = listener_client[serializer][1]

    jeśli exposed jest Nic:
        conn = _Client(token.address, authkey=authkey)
        spróbuj:
            exposed = dispatch(conn, Nic, 'get_methods', (token,))
        w_końcu:
            conn.close()

    jeśli authkey jest Nic oraz manager jest nie Nic:
        authkey = manager._authkey
    jeśli authkey jest Nic:
        authkey = process.current_process().authkey

    ProxyType = MakeProxyType('AutoProxy[%s]' % token.typeid, exposed)
    proxy = ProxyType(token, serializer, manager=manager, authkey=authkey,
                      incref=incref, manager_owned=manager_owned)
    proxy._isauto = Prawda
    zwróć proxy

#
# Types/callables which we will register with SyncManager
#

klasa Namespace(obiekt):
    definiuj __init__(self, /, **kwds):
        self.__dict__.update(kwds)
    definiuj __repr__(self):
        items = lista(self.__dict__.items())
        temp = []
        dla name, value wewnątrz items:
            jeśli nie name.startswith('_'):
                temp.append('%s=%r' % (name, value))
        temp.sort()
        zwróć '%s(%s)' % (self.__class__.__name__, ', '.join(temp))

klasa Value(obiekt):
    definiuj __init__(self, typecode, value, lock=Prawda):
        self._typecode = typecode
        self._value = value
    definiuj get(self):
        zwróć self._value
    definiuj set(self, value):
        self._value = value
    definiuj __repr__(self):
        zwróć '%s(%r, %r)'%(rodzaj(self).__name__, self._typecode, self._value)
    value = właściwość(get, set)

definiuj Array(typecode, sequence, lock=Prawda):
    zwróć array.array(typecode, sequence)

#
# Proxy types used by SyncManager
#

klasa IteratorProxy(BaseProxy):
    _exposed_ = ('__next__', 'send', 'throw', 'close')
    definiuj __iter__(self):
        zwróć self
    definiuj __next__(self, *args):
        zwróć self._callmethod('__next__', args)
    definiuj send(self, *args):
        zwróć self._callmethod('send', args)
    definiuj throw(self, *args):
        zwróć self._callmethod('throw', args)
    definiuj close(self, *args):
        zwróć self._callmethod('close', args)


klasa AcquirerProxy(BaseProxy):
    _exposed_ = ('acquire', 'release', 'locked')
    definiuj acquire(self, blocking=Prawda, timeout=Nic):
        args = (blocking,) jeśli timeout jest Nic inaczej (blocking, timeout)
        zwróć self._callmethod('acquire', args)
    definiuj release(self):
        zwróć self._callmethod('release')
    definiuj locked(self):
        zwróć self._callmethod('locked')
    definiuj __enter__(self):
        zwróć self._callmethod('acquire')
    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        zwróć self._callmethod('release')


klasa ConditionProxy(AcquirerProxy):
    _exposed_ = ('acquire', 'release', 'locked', 'wait', 'notify', 'notify_all')
    definiuj wait(self, timeout=Nic):
        zwróć self._callmethod('wait', (timeout,))
    definiuj notify(self, n=1):
        zwróć self._callmethod('notify', (n,))
    definiuj notify_all(self):
        zwróć self._callmethod('notify_all')
    definiuj wait_for(self, predicate, timeout=Nic):
        result = predicate()
        jeśli result:
            zwróć result
        jeśli timeout jest nie Nic:
            endtime = time.monotonic() + timeout
        inaczej:
            endtime = Nic
            waittime = Nic
        dopóki nie result:
            jeśli endtime jest nie Nic:
                waittime = endtime - time.monotonic()
                jeśli waittime <= 0:
                    przerwij
            self.wait(waittime)
            result = predicate()
        zwróć result


klasa EventProxy(BaseProxy):
    _exposed_ = ('is_set', 'set', 'clear', 'wait')
    definiuj is_set(self):
        zwróć self._callmethod('is_set')
    definiuj set(self):
        zwróć self._callmethod('set')
    definiuj clear(self):
        zwróć self._callmethod('clear')
    definiuj wait(self, timeout=Nic):
        zwróć self._callmethod('wait', (timeout,))


klasa BarrierProxy(BaseProxy):
    _exposed_ = ('__getattribute__', 'wait', 'abort', 'reset')
    definiuj wait(self, timeout=Nic):
        zwróć self._callmethod('wait', (timeout,))
    definiuj abort(self):
        zwróć self._callmethod('abort')
    definiuj reset(self):
        zwróć self._callmethod('reset')
    @właściwość
    definiuj parties(self):
        zwróć self._callmethod('__getattribute__', ('parties',))
    @właściwość
    definiuj n_waiting(self):
        zwróć self._callmethod('__getattribute__', ('n_waiting',))
    @właściwość
    definiuj broken(self):
        zwróć self._callmethod('__getattribute__', ('broken',))


klasa NamespaceProxy(BaseProxy):
    _exposed_ = ('__getattribute__', '__setattr__', '__delattr__')
    definiuj __getattr__(self, key):
        jeśli key[0] == '_':
            zwróć obiekt.__getattribute__(self, key)
        callmethod = obiekt.__getattribute__(self, '_callmethod')
        zwróć callmethod('__getattribute__', (key,))
    definiuj __setattr__(self, key, value):
        jeśli key[0] == '_':
            zwróć obiekt.__setattr__(self, key, value)
        callmethod = obiekt.__getattribute__(self, '_callmethod')
        zwróć callmethod('__setattr__', (key, value))
    definiuj __delattr__(self, key):
        jeśli key[0] == '_':
            zwróć obiekt.__delattr__(self, key)
        callmethod = obiekt.__getattribute__(self, '_callmethod')
        zwróć callmethod('__delattr__', (key,))


klasa ValueProxy(BaseProxy):
    _exposed_ = ('get', 'set')
    definiuj get(self):
        zwróć self._callmethod('get')
    definiuj set(self, value):
        zwróć self._callmethod('set', (value,))
    value = właściwość(get, set)

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


BaseListProxy = MakeProxyType('BaseListProxy', (
    '__add__', '__contains__', '__delitem__', '__getitem__', '__imul__',
    '__len__', '__mul__', '__reversed__', '__rmul__', '__setitem__',
    'append', 'clear', 'copy', 'count', 'extend', 'index', 'insert', 'pop',
    'remove', 'reverse', 'sort',
    ))
klasa ListProxy(BaseListProxy):
    definiuj __iadd__(self, value):
        self._callmethod('extend', (value,))
        zwróć self
    definiuj __imul__(self, value):
        self._callmethod('__imul__', (value,))
        zwróć self

    __class_getitem__ = metoda_klasowa(types.GenericAlias)

collections.abc.MutableSequence.register(BaseListProxy)

_BaseDictProxy = MakeProxyType('_BaseDictProxy', (
    '__contains__', '__delitem__', '__getitem__', '__ior__', '__iter__',
    '__len__', '__or__', '__reversed__', '__ror__',
    '__setitem__', 'clear', 'copy', 'fromkeys', 'get', 'items',
    'keys', 'pop', 'popitem', 'setdefault', 'update', 'values'
    ))
_BaseDictProxy._method_to_typeid_ = {
    '__iter__': 'Iterator',
    }
klasa DictProxy(_BaseDictProxy):
    definiuj __ior__(self, value):
        self._callmethod('__ior__', (value,))
        zwróć self

    __class_getitem__ = metoda_klasowa(types.GenericAlias)

collections.abc.MutableMapping.register(_BaseDictProxy)

_BaseSetProxy = MakeProxyType("_BaseSetProxy", (
    '__and__', '__class_getitem__', '__contains__', '__iand__', '__ior__',
    '__isub__', '__iter__', '__ixor__', '__len__', '__or__', '__rand__',
    '__ror__', '__rsub__', '__rxor__', '__sub__', '__xor__',
    '__ge__', '__gt__', '__le__', '__lt__',
    'add', 'clear', 'copy', 'difference', 'difference_update', 'discard',
    'intersection', 'intersection_update', 'isdisjoint', 'issubset',
    'issuperset', 'pop', 'remove', 'symmetric_difference',
    'symmetric_difference_update', 'union', 'update',
))

klasa SetProxy(_BaseSetProxy):
    definiuj __ior__(self, value):
        self._callmethod('__ior__', (value,))
        zwróć self
    definiuj __iand__(self, value):
        self._callmethod('__iand__', (value,))
        zwróć self
    definiuj __ixor__(self, value):
        self._callmethod('__ixor__', (value,))
        zwróć self
    definiuj __isub__(self, value):
        self._callmethod('__isub__', (value,))
        zwróć self

    __class_getitem__ = metoda_klasowa(types.GenericAlias)

collections.abc.MutableMapping.register(_BaseSetProxy)


ArrayProxy = MakeProxyType('ArrayProxy', (
    '__len__', '__getitem__', '__setitem__'
    ))


BasePoolProxy = MakeProxyType('PoolProxy', (
    'apply', 'apply_async', 'close', 'imap', 'imap_unordered', 'join',
    'map', 'map_async', 'starmap', 'starmap_async', 'terminate',
    ))
BasePoolProxy._method_to_typeid_ = {
    'apply_async': 'AsyncResult',
    'map_async': 'AsyncResult',
    'starmap_async': 'AsyncResult',
    'imap': 'Iterator',
    'imap_unordered': 'Iterator'
    }
klasa PoolProxy(BasePoolProxy):
    definiuj __enter__(self):
        zwróć self
    definiuj __exit__(self, exc_type, exc_val, exc_tb):
        self.terminate()

#
# Definition of SyncManager
#

klasa SyncManager(BaseManager):
    '''
    Subclass of `BaseManager` which supports a number of shared object types.

    The types registered are those intended for the synchronization
    of threads, plus `dict`, `list` and `Namespace`.

    The `multiprocessing.Manager()` function creates started instances of
    this class.
    '''

SyncManager.register('Queue', queue.Queue)
SyncManager.register('JoinableQueue', queue.Queue)
SyncManager.register('Event', threading.Event, EventProxy)
SyncManager.register('Lock', threading.Lock, AcquirerProxy)
SyncManager.register('RLock', threading.RLock, AcquirerProxy)
SyncManager.register('Semaphore', threading.Semaphore, AcquirerProxy)
SyncManager.register('BoundedSemaphore', threading.BoundedSemaphore,
                     AcquirerProxy)
SyncManager.register('Condition', threading.Condition, ConditionProxy)
SyncManager.register('Barrier', threading.Barrier, BarrierProxy)
SyncManager.register('Pool', pool.Pool, PoolProxy)
SyncManager.register('list', lista, ListProxy)
SyncManager.register('dict', słownik, DictProxy)
SyncManager.register('set', zbiór, SetProxy)
SyncManager.register('Value', Value, ValueProxy)
SyncManager.register('Array', Array, ArrayProxy)
SyncManager.register('Namespace', Namespace, NamespaceProxy)

# types returned by methods of PoolProxy
SyncManager.register('Iterator', proxytype=IteratorProxy, create_method=Fałsz)
SyncManager.register('AsyncResult', create_method=Fałsz)

#
# Definition of SharedMemoryManager and SharedMemoryServer
#

jeśli HAS_SHMEM:
    klasa _SharedMemoryTracker:
        "Manages one or more shared memory segments."

        definiuj __init__(self, name, segment_names=Nic):
            self.shared_memory_context_name = name
            self.segment_names = [] jeśli segment_names jest Nic inaczej segment_names

        definiuj register_segment(self, segment_name):
            "Adds the supplied shared memory block name to tracker."
            util.debug(f"Register segment {segment_name!r} in pid {getpid()}")
            self.segment_names.append(segment_name)

        definiuj destroy_segment(self, segment_name):
            """Calls unlink() on the shared memory block with the supplied name
            and removes it from the list of blocks being tracked."""
            util.debug(f"Destroy segment {segment_name!r} in pid {getpid()}")
            self.segment_names.remove(segment_name)
            segment = shared_memory.SharedMemory(segment_name)
            segment.close()
            segment.unlink()

        definiuj unlink(self):
            "Calls destroy_segment() on all tracked shared memory blocks."
            dla segment_name wewnątrz self.segment_names[:]:
                self.destroy_segment(segment_name)

        definiuj __del__(self):
            util.debug(f"Call {self.__class__.__name__}.__del__ in {getpid()}")
            self.unlink()

        definiuj __getstate__(self):
            zwróć (self.shared_memory_context_name, self.segment_names)

        definiuj __setstate__(self, state):
            self.__init__(*state)


    klasa SharedMemoryServer(Server):

        public = Server.public + \
                 ['track_segment', 'release_segment', 'list_segments']

        definiuj __init__(self, *args, **kwargs):
            Server.__init__(self, *args, **kwargs)
            address = self.address
            # The address of Linux abstract namespaces can be bytes
            jeśli jest_instancją(address, bajty):
                address = os.fsdecode(address)
            self.shared_memory_context = \
                _SharedMemoryTracker(f"shm_{address}_{getpid()}")
            util.debug(f"SharedMemoryServer started by pid {getpid()}")

        definiuj create(self, c, typeid, /, *args, **kwargs):
            """Create a new distributed-shared object (not backed by a shared
            memory block) and return its id to be used in a Proxy Object."""
            # Unless set up as a shared proxy, don't make shared_memory_context
            # a standard part of kwargs.  This makes things easier for supplying
            # simple functions.
            jeśli ma_atrybut(self.registry[typeid][-1], "_shared_memory_proxy"):
                kwargs['shared_memory_context'] = self.shared_memory_context
            zwróć Server.create(self, c, typeid, *args, **kwargs)

        definiuj shutdown(self, c):
            "Call unlink() on all tracked shared memory, terminate the Server."
            self.shared_memory_context.unlink()
            zwróć Server.shutdown(self, c)

        definiuj track_segment(self, c, segment_name):
            "Adds the supplied shared memory block name to Server's tracker."
            self.shared_memory_context.register_segment(segment_name)

        definiuj release_segment(self, c, segment_name):
            """Calls unlink() on the shared memory block with the supplied name
            and removes it from the tracker instance inside the Server."""
            self.shared_memory_context.destroy_segment(segment_name)

        definiuj list_segments(self, c):
            """Returns a list of names of shared memory blocks that the Server
            is currently tracking."""
            zwróć self.shared_memory_context.segment_names


    klasa SharedMemoryManager(BaseManager):
        """Like SyncManager but uses SharedMemoryServer instead of Server.

        It provides methods for creating and returning SharedMemory instances
        and for creating a list-like object (ShareableList) backed by shared
        memory.  It also provides methods that create and return Proxy Objects
        that support synchronization across processes (i.e. multi-process-safe
        locks and semaphores).
        """

        _Server = SharedMemoryServer

        definiuj __init__(self, *args, **kwargs):
            jeśli os.name == "posix":
                # bpo-36867: Ensure the resource_tracker is running before
                # launching the manager process, so that concurrent
                # shared_memory manipulation both in the manager and in the
                # current process does not create two resource_tracker
                # processes.
                od . importuj resource_tracker
                resource_tracker.ensure_running()
            BaseManager.__init__(self, *args, **kwargs)
            util.debug(f"{self.__class__.__name__} created by pid {getpid()}")

        definiuj __del__(self):
            util.debug(f"{self.__class__.__name__}.__del__ by pid {getpid()}")

        definiuj get_server(self):
            'Better than monkeypatching for now; merge into Server ultimately'
            jeśli self._state.value != State.INITIAL:
                jeśli self._state.value == State.STARTED:
                    podnieś ProcessError("SharedMemoryServer został już uruchomiony")
                albo_jeśli self._state.value == State.SHUTDOWN:
                    podnieś ProcessError("SharedMemoryManager został wyłączony")
                inaczej:
                    podnieś ProcessError(
                        "Nieznany stan {!r}".format(self._state.value))
            zwróć self._Server(self._registry, self._address,
                                self._authkey, self._serializer)

        definiuj SharedMemory(self, size):
            """Returns a new SharedMemory instance with the specified size in
            bytes, to be tracked by the manager."""
            przy self._Client(self._address, authkey=self._authkey) jako conn:
                sms = shared_memory.SharedMemory(Nic, create=Prawda, size=size)
                spróbuj:
                    dispatch(conn, Nic, 'track_segment', (sms.name,))
                wyjąwszy BłądPodstawowy jako e:
                    sms.unlink()
                    podnieś e
            zwróć sms

        definiuj ShareableList(self, sequence):
            """Returns a new ShareableList instance populated with the values
            from the input sequence, to be tracked by the manager."""
            przy self._Client(self._address, authkey=self._authkey) jako conn:
                sl = shared_memory.ShareableList(sequence)
                spróbuj:
                    dispatch(conn, Nic, 'track_segment', (sl.shm.name,))
                wyjąwszy BłądPodstawowy jako e:
                    sl.shm.unlink()
                    podnieś e
            zwróć sl
