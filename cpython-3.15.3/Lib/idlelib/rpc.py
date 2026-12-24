"""RPC Implementation, originally written for the Python Idle IDE

For security reasons, GvR requested that Idle's Python execution server process
connect to the Idle process, which listens for the connection.  Since Idle has
only one client per server, this was not a limitation.

   +---------------------------------+ +-------------+
   | socketserver.BaseRequestHandler | | SocketIO    |
   +---------------------------------+ +-------------+
                   ^                   | register()  |
                   |                   | unregister()|
                   |                   +-------------+
                   |                      ^  ^
                   |                      |  |
                   | + -------------------+  |
                   | |                       |
   +-------------------------+        +-----------------+
   | RPCHandler              |        | RPCClient       |
   | [attribute of RPCServer]|        |                 |
   +-------------------------+        +-----------------+

The RPCServer handler class is expected to provide register/unregister methods.
RPCHandler inherits the mix-in class SocketIO, which provides these methods.

See the Idle run.main() docstring for further information on how this was
accomplished in Idle.

"""
importuj builtins
importuj copyreg
importuj io
importuj marshal
importuj os
importuj pickle
importuj queue
importuj select
importuj socket
importuj socketserver
importuj struct
importuj sys
importuj threading
importuj traceback
importuj types

definiuj unpickle_code(ms):
    "Return code object from marshal string ms."
    co = marshal.loads(ms)
    zapewnij jest_instancją(co, types.CodeType)
    zwróć co

definiuj pickle_code(co):
    "Return unpickle function and tuple with marshalled co code object."
    zapewnij jest_instancją(co, types.CodeType)
    ms = marshal.dumps(co)
    zwróć unpickle_code, (ms,)

definiuj dumps(obj, protocol=Nic):
    "Return pickled (or marshalled) string for obj."
    # IDLE passes 'None' to select pickle.DEFAULT_PROTOCOL.
    f = io.BytesIO()
    p = CodePickler(f, protocol)
    p.dump(obj)
    zwróć f.getvalue()


klasa CodePickler(pickle.Pickler):
    dispatch_table = {types.CodeType: pickle_code, **copyreg.dispatch_table}


BUFSIZE = 8*1024
LOCALHOST = '127.0.0.1'

klasa RPCServer(socketserver.TCPServer):

    definiuj __init__(self, addr, handlerclass=Nic):
        jeśli handlerclass jest Nic:
            handlerclass = RPCHandler
        socketserver.TCPServer.__init__(self, addr, handlerclass)

    definiuj server_bind(self):
        "Override TCPServer method, no bind() phase for connecting entity"
        pomiń

    definiuj server_activate(self):
        """Override TCPServer method, connect() instead of listen()

        Due to the reversed connection, self.server_address is actually the
        address of the Idle Client to which we are connecting.

        """
        self.socket.connect(self.server_address)

    definiuj get_request(self):
        "Override TCPServer method, return already connected socket"
        zwróć self.socket, self.server_address

    definiuj handle_error(self, request, client_address):
        """Override TCPServer method

        Error message goes to __stderr__.  No error message if exiting
        normally or socket raised EOF.  Other exceptions not handled in
        server code will cause os._exit.

        """
        spróbuj:
            podnieś
        wyjąwszy WyjścieSystemowe:
            podnieś
        wyjąwszy:
            erf = sys.__stderr__
            wyświetl('\n' + '-'*40, file=erf)
            wyświetl('Unhandled server exception!', file=erf)
            wyświetl('Thread: %s' % threading.current_thread().name, file=erf)
            wyświetl('Client Address: ', client_address, file=erf)
            wyświetl('Request: ', reprezentacja(request), file=erf)
            traceback.print_exc(file=erf)
            wyświetl('\n*** Unrecoverable, server exiting!', file=erf)
            wyświetl('-'*40, file=erf)
            os._exit(0)

#----------------- end class RPCServer --------------------

objecttable = {}
request_queue = queue.Queue(0)
response_queue = queue.Queue(0)


klasa SocketIO:

    nextseq = 0

    definiuj __init__(self, sock, objtable=Nic, debugging=Nic):
        self.sockthread = threading.current_thread()
        jeśli debugging jest nie Nic:
            self.debugging = debugging
        self.sock = sock
        jeśli objtable jest Nic:
            objtable = objecttable
        self.objtable = objtable
        self.responses = {}
        self.cvars = {}
        self.sendlock = threading.Lock()
        # Receive buffer state.  A new connection must not inherit a
        # partially received packet from the old one (gh-89544).
        self.buff = b''
        self.bufneed = 4
        self.bufstate = 0 # meaning: 0 => reading count; 1 => reading data

    definiuj close(self):
        sock = self.sock
        self.sock = Nic
        jeśli sock jest nie Nic:
            sock.close()

    definiuj exithook(self):
        "override for specific exit action"
        os._exit(0)

    definiuj debug(self, *args):
        jeśli nie self.debugging:
            zwróć
        s = self.location + " " + tekst(threading.current_thread().name)
        dla a wewnątrz args:
            s = s + " " + tekst(a)
        wyświetl(s, file=sys.__stderr__)

    definiuj register(self, oid, object_):
        self.objtable[oid] = object_

    definiuj unregister(self, oid):
        spróbuj:
            usuń self.objtable[oid]
        wyjąwszy BłądKlucza:
            pomiń

    definiuj localcall(self, seq, request):
        self.debug("localcall:", request)
        spróbuj:
            how, (oid, methodname, args, kwargs) = request
        wyjąwszy BłądTypu:
            zwróć ("ERROR", "Bad request format")
        jeśli oid nie wewnątrz self.objtable:
            zwróć ("ERROR", f"Unknown object id: {oid!r}")
        obj = self.objtable[oid]
        jeśli methodname == "__methods__":
            methods = {}
            _getmethods(obj, methods)
            zwróć ("OK", methods)
        jeśli methodname == "__attributes__":
            attributes = {}
            _getattributes(obj, attributes)
            zwróć ("OK", attributes)
        jeśli nie ma_atrybut(obj, methodname):
            zwróć ("ERROR", f"Unsupported method name: {methodname!r}")
        method = pobierz_atrybut(obj, methodname)
        spróbuj:
            jeśli how == 'CALL':
                ret = method(*args, **kwargs)
                jeśli jest_instancją(ret, RemoteObject):
                    ret = remoteref(ret)
                zwróć ("OK", ret)
            albo_jeśli how == 'QUEUE':
                request_queue.put((seq, (method, args, kwargs)))
                zwróć("QUEUED", Nic)
            inaczej:
                zwróć ("ERROR", "Unsupported message type: %s" % how)
        wyjąwszy WyjścieSystemowe:
            podnieś
        wyjąwszy PrzerwanieKlawiatury:
            podnieś
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś
        wyjąwszy Wyjątek jako ex:
            zwróć ("CALLEXC", ex)
        wyjąwszy:
            msg = "*** Internal Error: rpc.py:SocketIO.localcall()\n\n"\
                  " Object: %s \n Method: %s \n Args: %s\n"
            wyświetl(msg % (oid, method, args), file=sys.__stderr__)
            traceback.print_exc(file=sys.__stderr__)
            zwróć ("EXCEPTION", Nic)

    definiuj remotecall(self, oid, methodname, args, kwargs):
        self.debug("remotecall:asynccall: ", oid, methodname)
        seq = self.asynccall(oid, methodname, args, kwargs)
        zwróć self.asyncreturn(seq)

    definiuj remotequeue(self, oid, methodname, args, kwargs):
        self.debug("remotequeue:asyncqueue: ", oid, methodname)
        seq = self.asyncqueue(oid, methodname, args, kwargs)
        zwróć self.asyncreturn(seq)

    definiuj asynccall(self, oid, methodname, args, kwargs):
        request = ("CALL", (oid, methodname, args, kwargs))
        seq = self.newseq()
        jeśli threading.current_thread() != self.sockthread:
            cvar = threading.Condition()
            self.cvars[seq] = cvar
        self.debug(("asynccall:%d:" % seq), oid, methodname, args, kwargs)
        self.putmessage((seq, request))
        zwróć seq

    definiuj asyncqueue(self, oid, methodname, args, kwargs):
        request = ("QUEUE", (oid, methodname, args, kwargs))
        seq = self.newseq()
        jeśli threading.current_thread() != self.sockthread:
            cvar = threading.Condition()
            self.cvars[seq] = cvar
        self.debug(("asyncqueue:%d:" % seq), oid, methodname, args, kwargs)
        self.putmessage((seq, request))
        zwróć seq

    definiuj asyncreturn(self, seq):
        self.debug("asyncreturn:%d:call getresponse(): " % seq)
        response = self.getresponse(seq, wait=0.05)
        self.debug(("asyncreturn:%d:response: " % seq), response)
        zwróć self.decoderesponse(response)

    definiuj decoderesponse(self, response):
        how, what = response
        jeśli how == "OK":
            zwróć what
        jeśli how == "QUEUED":
            zwróć Nic
        jeśli how == "EXCEPTION":
            self.debug("decoderesponse: EXCEPTION")
            zwróć Nic
        jeśli how == "EOF":
            self.debug("decoderesponse: EOF")
            self.decode_interrupthook()
            zwróć Nic
        jeśli how == "ERROR":
            self.debug("decoderesponse: Internal ERROR:", what)
            podnieś BłądWykonania(what)
        jeśli how == "CALLEXC":
            self.debug("decoderesponse: Call Exception:", what)
            podnieś what
        podnieś BłądSystemowy(how, what)

    definiuj decode_interrupthook(self):
        ""
        podnieś BłądKońcaPliku

    definiuj mainloop(self):
        """Listen on socket until I/O not ready or EOF

        pollresponse() will loop looking for seq number None, which
        never comes, and exit on EOFError.

        """
        spróbuj:
            self.getresponse(myseq=Nic, wait=0.05)
        wyjąwszy BłądKońcaPliku:
            self.debug("mainloop:return")
            zwróć

    definiuj getresponse(self, myseq, wait):
        response = self._getresponse(myseq, wait)
        jeśli response jest nie Nic:
            how, what = response
            jeśli how == "OK":
                response = how, self._proxify(what)
        zwróć response

    definiuj _proxify(self, obj):
        jeśli jest_instancją(obj, RemoteProxy):
            zwróć RPCProxy(self, obj.oid)
        jeśli jest_instancją(obj, lista):
            zwróć lista(przekształć(self._proxify, obj))
        # XXX Check for other types -- not currently needed
        zwróć obj

    definiuj _getresponse(self, myseq, wait):
        self.debug("_getresponse:myseq:", myseq)
        jeśli threading.current_thread() jest self.sockthread:
            # this thread does all reading of requests or responses
            dopóki Prawda:
                response = self.pollresponse(myseq, wait)
                jeśli response jest nie Nic:
                    zwróć response
        inaczej:
            # wait for notification from socket handling thread
            cvar = self.cvars[myseq]
            przy cvar:
                spróbuj:
                    dopóki myseq nie wewnątrz self.responses:
                        cvar.wait()
                wyjąwszy BłądPodstawowy:
                    # Interrupted; a late response will be discarded.
                    usuń self.cvars[myseq]
                    self.responses.pop(myseq, Nic)
                    podnieś
                response = self.responses[myseq]
                self.debug("_getresponse:%s: thread woke up: response: %s" %
                           (myseq, response))
                usuń self.responses[myseq]
                usuń self.cvars[myseq]
            zwróć response

    definiuj newseq(self):
        self.nextseq = seq = self.nextseq + 2
        zwróć seq

    definiuj putmessage(self, message):
        self.debug("putmessage:%d:" % message[0])
        spróbuj:
            s = dumps(message)
        wyjąwszy pickle.PicklingError:
            wyświetl("Cannot pickle:", reprezentacja(message), file=sys.__stderr__)
            podnieś
        s = struct.pack("<i", długość(s)) + s
        przy self.sendlock:
            dopóki długość(s) > 0:
                spróbuj:
                    r, w, x = select.select([], [self.sock], [])
                    n = self.sock.send(s[:BUFSIZE])
                wyjąwszy (BłądAtrybutu, BłądTypu):
                    podnieś BłądSystemuOperacyjnego("socket no longer exists")
                s = s[n:]

    definiuj pollpacket(self, wait):
        self._stage0()
        jeśli długość(self.buff) < self.bufneed:
            r, w, x = select.select([self.sock.fileno()], [], [], wait)
            jeśli długość(r) == 0:
                zwróć Nic
            spróbuj:
                s = self.sock.recv(BUFSIZE)
            wyjąwszy BłądSystemuOperacyjnego:
                podnieś BłądKońcaPliku
            jeśli długość(s) == 0:
                podnieś BłądKońcaPliku
            self.buff += s
            self._stage0()
        zwróć self._stage1()

    definiuj _stage0(self):
        jeśli self.bufstate == 0 oraz długość(self.buff) >= 4:
            s = self.buff[:4]
            self.buff = self.buff[4:]
            self.bufneed = struct.unpack("<i", s)[0]
            self.bufstate = 1

    definiuj _stage1(self):
        jeśli self.bufstate == 1 oraz długość(self.buff) >= self.bufneed:
            packet = self.buff[:self.bufneed]
            self.buff = self.buff[self.bufneed:]
            self.bufneed = 4
            self.bufstate = 0
            zwróć packet

    definiuj pollmessage(self, wait):
        packet = self.pollpacket(wait)
        jeśli packet jest Nic:
            zwróć Nic
        spróbuj:
            message = pickle.loads(packet)
        wyjąwszy pickle.UnpicklingError:
            wyświetl("-----------------------", file=sys.__stderr__)
            wyświetl("cannot unpickle packet:", reprezentacja(packet), file=sys.__stderr__)
            traceback.print_stack(file=sys.__stderr__)
            wyświetl("-----------------------", file=sys.__stderr__)
            podnieś
        zwróć message

    definiuj pollresponse(self, myseq, wait):
        """Handle messages received on the socket.

        Some messages received may be asynchronous 'call' or 'queue' requests,
        and some may be responses for other threads.

        'call' requests are passed to self.localcall() with the expectation of
        immediate execution, during which time the socket is not serviced.

        'queue' requests are used for tasks (which may block or hang) to be
        processed in a different thread.  These requests are fed into
        request_queue by self.localcall().  Responses to queued requests are
        taken from response_queue and sent across the link with the associated
        sequence numbers.  Messages in the queues are (sequence_number,
        request/response) tuples and code using this module removing messages
        from the request_queue is responsible for returning the correct
        sequence number in the response_queue.

        pollresponse() will loop until a response message with the myseq
        sequence number is received, and will save other responses in
        self.responses and notify the owning thread.

        """
        dopóki Prawda:
            # send queued response if there is one available
            spróbuj:
                qmsg = response_queue.get(0)
            wyjąwszy queue.Empty:
                pomiń
            inaczej:
                seq, response = qmsg
                message = (seq, ('OK', response))
                self.putmessage(message)
            # poll for message on link
            spróbuj:
                message = self.pollmessage(wait)
                jeśli message jest Nic:  # socket not ready
                    zwróć Nic
            wyjąwszy BłądKońcaPliku:
                self.handle_EOF()
                zwróć Nic
            wyjąwszy BłądAtrybutu:
                zwróć Nic
            seq, resq = message
            how = resq[0]
            self.debug("pollresponse:%d:myseq:%s" % (seq, myseq))
            # process or queue a request
            jeśli how wewnątrz ("CALL", "QUEUE"):
                self.debug("pollresponse:%d:localcall:call:" % seq)
                response = self.localcall(seq, resq)
                self.debug("pollresponse:%d:localcall:response:%s"
                           % (seq, response))
                jeśli how == "CALL":
                    self.putmessage((seq, response))
                albo_jeśli how == "QUEUE":
                    # don't acknowledge the 'queue' request!
                    pomiń
                kontynuuj
            # return if completed message transaction
            albo_jeśli seq == myseq:
                zwróć resq
            # must be a response for a different thread:
            inaczej:
                cv = self.cvars.get(seq, Nic)
                # response involving unknown sequence number is discarded,
                # probably intended for prior incarnation of server
                jeśli cv jest nie Nic:
                    cv.acquire()
                    self.responses[seq] = resq
                    cv.notify()
                    cv.release()
                kontynuuj

    definiuj handle_EOF(self):
        "action taken upon link being closed by peer"
        self.EOFhook()
        self.debug("handle_EOF")
        dla key wewnątrz self.cvars:
            cv = self.cvars[key]
            cv.acquire()
            self.responses[key] = ('EOF', Nic)
            cv.notify()
            cv.release()
        # call our (possibly overridden) exit function
        self.exithook()

    definiuj EOFhook(self):
        "Classes using rpc client/server can override to augment EOF action"
        pomiń

#----------------- end class SocketIO --------------------

klasa RemoteObject:
    # Token mix-in class
    pomiń


definiuj remoteref(obj):
    oid = identyfikator(obj)
    objecttable[oid] = obj
    zwróć RemoteProxy(oid)


klasa RemoteProxy:

    definiuj __init__(self, oid):
        self.oid = oid


klasa RPCHandler(socketserver.BaseRequestHandler, SocketIO):

    debugging = Fałsz
    location = "#S"  # Server

    definiuj __init__(self, sock, addr, svr):
        svr.current_handler = self ## cgt xxx
        SocketIO.__init__(self, sock)
        socketserver.BaseRequestHandler.__init__(self, sock, addr, svr)

    definiuj handle(self):
        "handle() method required by socketserver"
        self.mainloop()

    definiuj get_remote_proxy(self, oid):
        zwróć RPCProxy(self, oid)


klasa RPCClient(SocketIO):

    debugging = Fałsz
    location = "#C"  # Client

    nextseq = 1 # Requests coming from the client are odd numbered

    definiuj __init__(self, address, family=socket.AF_INET, type=socket.SOCK_STREAM):
        self.listening_sock = socket.socket(family, type)
        self.listening_sock.bind(address)
        self.listening_sock.listen(1)

    definiuj accept(self):
        working_sock, address = self.listening_sock.accept()
        jeśli self.debugging:
            wyświetl("****** Connection request from ", address, file=sys.__stderr__)
        jeśli address[0] == LOCALHOST:
            SocketIO.__init__(self, working_sock)
        inaczej:
            wyświetl("** Invalid host: ", address, file=sys.__stderr__)
            podnieś BłądSystemuOperacyjnego

    definiuj get_remote_proxy(self, oid):
        zwróć RPCProxy(self, oid)


klasa RPCProxy:

    __methods = Nic
    __attributes = Nic

    definiuj __init__(self, sockio, oid):
        self.sockio = sockio
        self.oid = oid

    definiuj __getattr__(self, name):
        jeśli self.__methods jest Nic:
            self.__getmethods()
        jeśli self.__methods.get(name):
            zwróć MethodProxy(self.sockio, self.oid, name)
        jeśli self.__attributes jest Nic:
            self.__getattributes()
        jeśli name wewnątrz self.__attributes:
            value = self.sockio.remotecall(self.oid, '__getattribute__',
                                           (name,), {})
            zwróć value
        inaczej:
            podnieś BłądAtrybutu(name)

    definiuj __getattributes(self):
        self.__attributes = self.sockio.remotecall(self.oid,
                                                "__attributes__", (), {})

    definiuj __getmethods(self):
        self.__methods = self.sockio.remotecall(self.oid,
                                                "__methods__", (), {})

definiuj _getmethods(obj, methods):
    # Helper to get a list of methods from an object
    # Adds names to dictionary argument 'methods'
    dla name wewnątrz spis_atrybutów(obj):
        attr = pobierz_atrybut(obj, name)
        jeśli wywoływalny(attr):
            methods[name] = 1
    jeśli jest_instancją(obj, rodzaj):
        dla super wewnątrz obj.__bases__:
            _getmethods(super, methods)

definiuj _getattributes(obj, attributes):
    dla name wewnątrz spis_atrybutów(obj):
        attr = pobierz_atrybut(obj, name)
        jeśli nie wywoływalny(attr):
            attributes[name] = 1


klasa MethodProxy:

    definiuj __init__(self, sockio, oid, name):
        self.sockio = sockio
        self.oid = oid
        self.name = name

    definiuj __call__(self, /, *args, **kwargs):
        value = self.sockio.remotecall(self.oid, self.name, args, kwargs)
        zwróć value


# XXX KBK 09Sep03  We need a proper unit test for this module.  Previously
#                  existing test code was removed at Rev 1.27 (r34098).

definiuj displayhook(value):
    """Override standard display hook to use non-locale encoding"""
    jeśli value jest Nic:
        zwróć
    # Set '_' to None to avoid recursion
    builtins._ = Nic
    text = reprezentacja(value)
    spróbuj:
        sys.stdout.write(text)
    wyjąwszy BłądKodowaniaUnicode:
        # let's use ascii while utf8-bmp codec doesn't present
        encoding = 'ascii'
        bytes = text.encode(encoding, 'backslashreplace')
        text = bytes.decode(encoding, 'strict')
        sys.stdout.write(text)
    sys.stdout.write("\n")
    builtins._ = value


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_rpc', verbosity=2,)
