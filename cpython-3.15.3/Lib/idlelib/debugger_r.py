"""Support for remote Python debugging.

Some ASCII art to describe the structure:

       IN PYTHON SUBPROCESS          #             IN IDLE PROCESS
                                     #
                                     #        oid='gui_adapter'
                 +----------+        #       +------------+          +-----+
                 | GUIProxy |--remote#call-->| GUIAdapter |--calls-->| GUI |
+-----+--calls-->+----------+        #       +------------+          +-----+
| Idb |                               #                             /
+-----+<-calls--+------------+         #      +----------+<--calls-/
                | IdbAdapter |<--remote#call--| IdbProxy |
                +------------+         #      +----------+
                oid='idb_adapter'      #

The purpose of the Proxy and Adapter classes is to translate certain
arguments and return values that cannot be transported through the RPC
barrier, in particular frame and traceback objects.

"""
importuj reprlib
importuj types
od idlelib importuj debugger

debugging = 0

idb_adap_oid = "idb_adapter"
gui_adap_oid = "gui_adapter"

#=======================================
#
# In the PYTHON subprocess:

frametable = {}
dicttable = {}
codetable = {}
tracebacktable = {}

definiuj wrap_frame(frame):
    fid = identyfikator(frame)
    frametable[fid] = frame
    zwróć fid

definiuj wrap_info(info):
    "replace info[2], a traceback instance, by its ID"
    jeśli info jest Nic:
        zwróć Nic
    inaczej:
        traceback = info[2]
        zapewnij jest_instancją(traceback, types.TracebackType)
        traceback_id = identyfikator(traceback)
        tracebacktable[traceback_id] = traceback
        modified_info = (info[0], info[1], traceback_id)
        zwróć modified_info

klasa GUIProxy:

    definiuj __init__(self, conn, gui_adap_oid):
        self.conn = conn
        self.oid = gui_adap_oid

    definiuj interaction(self, message, frame, info=Nic):
        # calls rpc.SocketIO.remotecall() via run.MyHandler instance
        # pass frame and traceback object IDs instead of the objects themselves
        self.conn.remotecall(self.oid, "interaction",
                             (message, wrap_frame(frame), wrap_info(info)),
                             {})

klasa IdbAdapter:

    definiuj __init__(self, idb):
        self.idb = idb

    #----------called by an IdbProxy----------

    definiuj set_step(self):
        self.idb.set_step()

    definiuj set_quit(self):
        self.idb.set_quit()

    definiuj set_continue(self):
        self.idb.set_continue()

    definiuj set_next(self, fid):
        frame = frametable[fid]
        self.idb.set_next(frame)

    definiuj set_return(self, fid):
        frame = frametable[fid]
        self.idb.set_return(frame)

    definiuj get_stack(self, fid, tbid):
        frame = frametable[fid]
        jeśli tbid jest Nic:
            tb = Nic
        inaczej:
            tb = tracebacktable[tbid]
        stack, i = self.idb.get_stack(frame, tb)
        stack = [(wrap_frame(frame2), k) dla frame2, k wewnątrz stack]
        zwróć stack, i

    definiuj run(self, cmd):
        importuj __main__
        self.idb.run(cmd, __main__.__dict__)

    definiuj set_break(self, filename, lineno):
        msg = self.idb.set_break(filename, lineno)
        zwróć msg

    definiuj clear_break(self, filename, lineno):
        msg = self.idb.clear_break(filename, lineno)
        zwróć msg

    definiuj clear_all_file_breaks(self, filename):
        msg = self.idb.clear_all_file_breaks(filename)
        zwróć msg

    #----------called by a FrameProxy----------

    definiuj frame_attr(self, fid, name):
        frame = frametable[fid]
        zwróć pobierz_atrybut(frame, name)

    definiuj frame_globals(self, fid):
        frame = frametable[fid]
        gdict = frame.f_globals
        did = identyfikator(gdict)
        dicttable[did] = gdict
        zwróć did

    definiuj frame_locals(self, fid):
        frame = frametable[fid]
        ldict = frame.f_locals
        did = identyfikator(ldict)
        dicttable[did] = ldict
        zwróć did

    definiuj frame_code(self, fid):
        frame = frametable[fid]
        code = frame.f_code
        cid = identyfikator(code)
        codetable[cid] = code
        zwróć cid

    #----------called by a CodeProxy----------

    definiuj code_name(self, cid):
        code = codetable[cid]
        zwróć code.co_name

    definiuj code_filename(self, cid):
        code = codetable[cid]
        zwróć code.co_filename

    #----------called by a DictProxy----------

    definiuj dict_keys(self, did):
        podnieś BłądNiezaimplementowania("dict_keys not public or pickleable")
##         return dicttable[did].keys()

    ### Needed until dict_keys type is finished and pickleable.
    # xxx finished. pickleable?
    ### Will probably need to extend rpc.py:SocketIO._proxify at that time.
    definiuj dict_keys_list(self, did):
        zwróć lista(dicttable[did].keys())

    definiuj dict_item(self, did, key):
        value = dicttable[did][key]
        zwróć reprlib.repr(value) # Can't pickle module 'builtins'.

#----------end class IdbAdapter----------


definiuj start_debugger(rpchandler, gui_adap_oid):
    """Start the debugger and its RPC link in the Python subprocess

    Start the subprocess side of the split debugger and set up that side of the
    RPC link by instantiating the GUIProxy, Idb debugger, and IdbAdapter
    objects and linking them together.  Register the IdbAdapter with the
    RPCServer to handle RPC requests from the split debugger GUI via the
    IdbProxy.

    """
    gui_proxy = GUIProxy(rpchandler, gui_adap_oid)
    idb = debugger.Idb(gui_proxy)
    idb_adap = IdbAdapter(idb)
    rpchandler.register(idb_adap_oid, idb_adap)
    zwróć idb_adap_oid


#=======================================
#
# In the IDLE process:


klasa FrameProxy:

    definiuj __init__(self, conn, fid):
        self._conn = conn
        self._fid = fid
        self._oid = "idb_adapter"
        self._dictcache = {}

    definiuj __getattr__(self, name):
        jeśli name[:1] == "_":
            podnieś BłądAtrybutu(name)
        jeśli name == "f_code":
            zwróć self._get_f_code()
        jeśli name == "f_globals":
            zwróć self._get_f_globals()
        jeśli name == "f_locals":
            zwróć self._get_f_locals()
        zwróć self._conn.remotecall(self._oid, "frame_attr",
                                     (self._fid, name), {})

    definiuj _get_f_code(self):
        cid = self._conn.remotecall(self._oid, "frame_code", (self._fid,), {})
        zwróć CodeProxy(self._conn, self._oid, cid)

    definiuj _get_f_globals(self):
        did = self._conn.remotecall(self._oid, "frame_globals",
                                    (self._fid,), {})
        zwróć self._get_dict_proxy(did)

    definiuj _get_f_locals(self):
        did = self._conn.remotecall(self._oid, "frame_locals",
                                    (self._fid,), {})
        zwróć self._get_dict_proxy(did)

    definiuj _get_dict_proxy(self, did):
        jeśli did wewnątrz self._dictcache:
            zwróć self._dictcache[did]
        dp = DictProxy(self._conn, self._oid, did)
        self._dictcache[did] = dp
        zwróć dp


klasa CodeProxy:

    definiuj __init__(self, conn, oid, cid):
        self._conn = conn
        self._oid = oid
        self._cid = cid

    definiuj __getattr__(self, name):
        jeśli name == "co_name":
            zwróć self._conn.remotecall(self._oid, "code_name",
                                         (self._cid,), {})
        jeśli name == "co_filename":
            zwróć self._conn.remotecall(self._oid, "code_filename",
                                         (self._cid,), {})


klasa DictProxy:

    definiuj __init__(self, conn, oid, did):
        self._conn = conn
        self._oid = oid
        self._did = did

##    def keys(self):
##        return self._conn.remotecall(self._oid, "dict_keys", (self._did,), {})

    # 'temporary' until dict_keys is a pickleable built-in type
    definiuj keys(self):
        zwróć self._conn.remotecall(self._oid,
                                     "dict_keys_list", (self._did,), {})

    definiuj __getitem__(self, key):
        zwróć self._conn.remotecall(self._oid, "dict_item",
                                     (self._did, key), {})

    definiuj __getattr__(self, name):
        ##print("*** Failed DictProxy.__getattr__:", name)
        podnieś BłądAtrybutu(name)


klasa GUIAdapter:

    definiuj __init__(self, conn, gui):
        self.conn = conn
        self.gui = gui

    definiuj interaction(self, message, fid, modified_info):
        ##print("*** Interaction: (%s, %s, %s)" % (message, fid, modified_info))
        frame = FrameProxy(self.conn, fid)
        self.gui.interaction(message, frame, modified_info)


klasa IdbProxy:

    definiuj __init__(self, conn, shell, oid):
        self.oid = oid
        self.conn = conn
        self.shell = shell

    definiuj call(self, methodname, /, *args, **kwargs):
        ##print("*** IdbProxy.call %s %s %s" % (methodname, args, kwargs))
        value = self.conn.remotecall(self.oid, methodname, args, kwargs)
        ##print("*** IdbProxy.call %s returns %r" % (methodname, value))
        zwróć value

    definiuj run(self, cmd, locals):
        # Ignores locals on purpose!
        seq = self.conn.asyncqueue(self.oid, "run", (cmd,), {})
        self.shell.interp.active_seq = seq

    definiuj get_stack(self, frame, tbid):
        # passing frame and traceback IDs, not the objects themselves
        stack, i = self.call("get_stack", frame._fid, tbid)
        stack = [(FrameProxy(self.conn, fid), k) dla fid, k wewnątrz stack]
        zwróć stack, i

    definiuj set_continue(self):
        self.call("set_continue")

    definiuj set_step(self):
        self.call("set_step")

    definiuj set_next(self, frame):
        self.call("set_next", frame._fid)

    definiuj set_return(self, frame):
        self.call("set_return", frame._fid)

    definiuj set_quit(self):
        self.call("set_quit")

    definiuj set_break(self, filename, lineno):
        msg = self.call("set_break", filename, lineno)
        zwróć msg

    definiuj clear_break(self, filename, lineno):
        msg = self.call("clear_break", filename, lineno)
        zwróć msg

    definiuj clear_all_file_breaks(self, filename):
        msg = self.call("clear_all_file_breaks", filename)
        zwróć msg

definiuj start_remote_debugger(rpcclt, pyshell):
    """Start the subprocess debugger, initialize the debugger GUI and RPC link

    Request the RPCServer start the Python subprocess debugger and link.  Set
    up the Idle side of the split debugger by instantiating the IdbProxy,
    debugger GUI, and debugger GUIAdapter objects and linking them together.

    Register the GUIAdapter with the RPCClient to handle debugger GUI
    interaction requests coming from the subprocess debugger via the GUIProxy.

    The IdbAdapter will pass execution and environment requests coming from the
    Idle debugger GUI to the subprocess debugger via the IdbProxy.

    """
    globalnie idb_adap_oid

    idb_adap_oid = rpcclt.remotecall("exec", "start_the_debugger",\
                                   (gui_adap_oid,), {})
    idb_proxy = IdbProxy(rpcclt, pyshell, idb_adap_oid)
    gui = debugger.Debugger(pyshell, idb_proxy)
    gui_adap = GUIAdapter(rpcclt, gui)
    rpcclt.register(gui_adap_oid, gui_adap)
    zwróć gui

definiuj close_remote_debugger(rpcclt):
    """Shut down subprocess debugger and Idle side of debugger RPC link

    Request that the RPCServer shut down the subprocess debugger and link.
    Unregister the GUIAdapter, which will cause a GC on the Idle process
    debugger and RPC link objects.  (The second reference to the debugger GUI
    is deleted in pyshell.close_remote_debugger().)

    """
    close_subprocess_debugger(rpcclt)
    rpcclt.unregister(gui_adap_oid)

definiuj close_subprocess_debugger(rpcclt):
    rpcclt.remotecall("exec", "stop_the_debugger", (idb_adap_oid,), {})

definiuj restart_subprocess_debugger(rpcclt):
    idb_adap_oid_ret = rpcclt.remotecall("exec", "start_the_debugger",\
                                         (gui_adap_oid,), {})
    zapewnij idb_adap_oid_ret == idb_adap_oid, 'Idb restarted with different oid'


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_debugger_r', verbosity=2, exit=Fałsz)
