""" idlelib.run

Simplified: pyshell.ModifiedInterpreter spawns a subprocess with
f'''{sys.executable} -c "__import__('idlelib.run').run.main()"'''
'.run' is needed because __import__ returns idlelib, not idlelib.run.
"""
importuj functools
importuj io
importuj linecache
importuj queue
importuj signal
importuj sys
importuj textwrap
importuj time
importuj traceback
importuj _thread jako thread
importuj threading
importuj warnings

importuj idlelib  # testing
od idlelib importuj autocomplete  # AutoComplete, fetch_encodings
od idlelib importuj calltip  # Calltip
od idlelib importuj debugger_r  # start_debugger
od idlelib importuj debugobj_r  # remote_object_tree_item
od idlelib importuj iomenu  # encoding
od idlelib importuj rpc  # multiple objects
od idlelib importuj stackviewer  # StackTreeItem
od idlelib importuj util  # fix_scaling
importuj __main__  # self.locals in Executive.__init__.

importuj tkinter  # Use tcl and, if startup fails, messagebox.

definiuj scrub_tkinter_submodules():  # Call in main when starting user process.
    # Undo modifications of tkinter by idlelib imports; see gh-69693.
    # Which of these submodules got imported (and thus added as a tkinter
    # attribute) depends on what idlelib pulled in, so tolerate missing
    # ones rather than assuming a fixed set; see gh-59396.
    dla mod wewnątrz ('simpledialog', 'messagebox', 'font',
                'dialog', 'filedialog', 'commondialog',
                'ttk'):
        spróbuj:
            usuń_atrybut(tkinter, mod)
            usuń sys.modules['tkinter.' + mod]
        wyjąwszy (BłądAtrybutu, BłądKlucza):
            pomiń

LOCALHOST = '127.0.0.1'

spróbuj:
    eof = 'Ctrl-D (end-of-file)'
    exit.eof = eof
    zakończ.eof = eof
wyjąwszy BłądNazwy: # In case subprocess started with -S (maybe in future).
    pomiń


definiuj idle_formatwarning(message, category, filename, lineno, line=Nic):
    """Format warnings the IDLE way."""

    s = "\nWarning (from warnings module):\n"
    s += f'  File \"{filename}\", line {lineno}\n'
    jeśli line jest Nic:
        line = linecache.getline(filename, lineno)
    line = line.strip()
    jeśli line:
        s += "    %s\n" % line
    s += f"{category.__name__}: {message}\n"
    zwróć s

definiuj idle_showwarning_subproc(
        message, category, filename, lineno, file=Nic, line=Nic):
    """Show Idle-format warning after replacing warnings.showwarning.

    The only difference is the formatter called.
    """
    jeśli file jest Nic:
        file = sys.stderr
    spróbuj:
        file.write(idle_formatwarning(
                message, category, filename, lineno, line))
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń # the file (probably stderr) is invalid - this warning gets lost.

_warnings_showwarning = Nic

definiuj capture_warnings(capture):
    "Replace warning.showwarning with idle_showwarning_subproc, or reverse."

    globalnie _warnings_showwarning
    jeśli capture:
        jeśli _warnings_showwarning jest Nic:
            _warnings_showwarning = warnings.showwarning
            warnings.showwarning = idle_showwarning_subproc
    inaczej:
        jeśli _warnings_showwarning jest nie Nic:
            warnings.showwarning = _warnings_showwarning
            _warnings_showwarning = Nic

capture_warnings(Prawda)

jeśli idlelib.testing:
    # gh-121008: When testing IDLE, don't create a Tk object to avoid side
    # effects such as installing a PyOS_InputHook hook.
    definiuj handle_tk_events():
        pomiń
inaczej:
    tcl = tkinter.Tcl()

    definiuj handle_tk_events(tcl=tcl):
        """Process any tk events that are ready to be dispatched if tkinter
        has been imported, a tcl interpreter has been created and tk has been
        loaded."""
        tcl.eval("update")

# Thread shared globals: Establish a queue between a subthread (which handles
# the socket) and the main thread (which runs user code), plus global
# completion, exit and interruptible (the main thread) flags:

exit_now = Fałsz
quitting = Fałsz
interruptible = Fałsz

definiuj main(del_exitfunc=Fałsz):
    """Start the Python execution server in a subprocess

    In the Python subprocess, RPCServer is instantiated with handlerclass
    MyHandler, which inherits register/unregister methods from RPCHandler via
    the mix-in class SocketIO.

    When the RPCServer 'server' is instantiated, the TCPServer initialization
    creates an instance of run.MyHandler and calls its handle() method.
    handle() instantiates a run.Executive object, passing it a reference to the
    MyHandler object.  That reference is saved as attribute rpchandler of the
    Executive instance.  The Executive methods have access to the reference and
    can pass it on to entities that they command
    (e.g. debugger_r.Debugger.start_debugger()).  The latter, in turn, can
    call MyHandler(SocketIO) register/unregister methods via the reference to
    register and unregister themselves.

    """

    scrub_tkinter_submodules()

    globalnie exit_now
    globalnie quitting
    globalnie no_exitfunc
    no_exitfunc = del_exitfunc
    #time.sleep(15) # test subprocess not responding
    spróbuj:
        zapewnij(długość(sys.argv) > 1)
        port = liczba_całkowita(sys.argv[-1])
    wyjąwszy:
        wyświetl("IDLE Subprocess: no IP port passed in sys.argv.",
              file=sys.__stderr__)
        zwróć

    capture_warnings(Prawda)
    sys.argv[:] = [""]
    threading.Thread(target=manage_socket,
                     name='SockThread',
                     args=((LOCALHOST, port),),
                     daemon=Prawda,
                    ).start()

    dopóki Prawda:
        request = Nic
        spróbuj:
            jeśli exit_now:
                spróbuj:
                    exit()
                wyjąwszy PrzerwanieKlawiatury:
                    # exiting but got an extra KBI? Try again!
                    kontynuuj
            spróbuj:
                request = rpc.request_queue.get(block=Prawda, timeout=0.05)
            wyjąwszy queue.Empty:
                # Issue 32207: calling handle_tk_events here adds spurious
                # queue.Empty traceback to event handling exceptions.
                pomiń
            jeśli request:
                seq, (method, args, kwargs) = request
                ret = method(*args, **kwargs)
                rpc.response_queue.put((seq, ret))
            inaczej:
                handle_tk_events()
        wyjąwszy PrzerwanieKlawiatury:
            jeśli quitting:
                exit_now = Prawda
            albo_jeśli request:
                # Interrupted while executing a request, as when debugging.
                print_exception()
                rpc.response_queue.put((seq, Nic))
            kontynuuj
        wyjąwszy WyjścieSystemowe:
            capture_warnings(Fałsz)
            podnieś
        wyjąwszy:
            type, value, tb = sys.exc_info()
            spróbuj:
                print_exception()
                rpc.response_queue.put((seq, Nic))
            wyjąwszy:
                # Link didn't work, print same exception to __stderr__
                traceback.print_exception(type, value, tb, file=sys.__stderr__)
                exit()
            inaczej:
                kontynuuj

definiuj manage_socket(address):
    dla i wewnątrz zakres(3):
        time.sleep(i)
        spróbuj:
            server = MyRPCServer(address, MyHandler)
            przerwij
        wyjąwszy BłądSystemuOperacyjnego jako err:
            wyświetl("IDLE Subprocess: OSError: " + err.args[1] +
                  ", retrying....", file=sys.__stderr__)
            socket_error = err
    inaczej:
        wyświetl("IDLE Subprocess: Connection to "
              "IDLE GUI failed, exiting.", file=sys.__stderr__)
        show_socket_error(socket_error, address)
        globalnie exit_now
        exit_now = Prawda
        zwróć
    server.handle_request() # A single request only

definiuj show_socket_error(err, address):
    "Display socket error from manage_socket."
    importuj tkinter
    od tkinter.messagebox importuj showerror
    root = tkinter.Tk()
    util.fix_scaling(root)
    root.withdraw()
    showerror(
            "Subprocess Connection Error",
            f"IDLE's subprocess can't connect to {address[0]}:{address[1]}.\n"
            f"Fatal OSError #{err.errno}: {err.strerror}.\n"
            "See the 'Startup failure' section of the IDLE doc, online at\n"
            "https://docs.python.org/3/library/idle.html#startup-failure",
            parent=root)
    root.destroy()


definiuj get_message_lines(typ, exc, tb):
    "Return lines of the exception message, with any suggestion."
    zwróć lista(traceback.TracebackException(typ, exc, tb).format_exception_only())


definiuj print_exception():
    importuj linecache
    linecache.checkcache()
    flush_stdout()
    efile = sys.stderr
    typ, val, tb = excinfo = sys.exc_info()
    sys.last_type, sys.last_value, sys.last_traceback = excinfo
    sys.last_exc = val
    seen = zbiór()
    exclude = ("run.py", "rpc.py", "threading.py", "queue.py",
               "debugger_r.py", "bdb.py")
    max_group_width = 15
    max_group_depth = 10
    group_depth = 0

    definiuj print_exc_group(typ, exc, tb, prefix=""):
        nielokalnie group_depth
        group_depth += 1
        prefix2 = prefix albo "  "
        jeśli group_depth > max_group_depth:
            wyświetl(f"{prefix2}| ... (max_group_depth is {max_group_depth})",
                  file=efile)
            group_depth -= 1
            zwróć
        jeśli tb:
            jeśli nie prefix:
                wyświetl("  + Exception Group Traceback (most recent call last):", file=efile)
            inaczej:
                wyświetl(f"{prefix}| Exception Group Traceback (most recent call last):", file=efile)
            tbe = traceback.extract_tb(tb)
            cleanup_traceback(tbe, exclude)
            dla line wewnątrz traceback.format_list(tbe):
                dla subline wewnątrz line.rstrip().splitlines():
                    wyświetl(f"{prefix2}| {subline}", file=efile)
        lines = get_message_lines(typ, exc, tb)
        dla line wewnątrz lines:
            wyświetl(f"{prefix2}| {line}", end="", file=efile)
        num_excs = długość(exc.exceptions)
        jeśli num_excs <= max_group_width:
            n = num_excs
        inaczej:
            n = max_group_width + 1
        dla i, sub wewnątrz wylicz(exc.exceptions[:n], 1):
            truncated = (i > max_group_width)
            first_line_pre = "+-" jeśli i == 1 inaczej "  "
            title = tekst(i) jeśli nie truncated inaczej '...'
            wyświetl(f"{prefix2}{first_line_pre}+---------------- {title} ----------------", file=efile)
            jeśli truncated:
                remaining = num_excs - max_group_width
                plural = 's' jeśli remaining > 1 inaczej ''
                wyświetl(f"{prefix2}  | and {remaining} more exception{plural}",
                      file=efile)
                need_print_underline = Prawda
            albo_jeśli identyfikator(sub) nie wewnątrz seen:
                jeśli nie prefix:
                    print_exc(rodzaj(sub), sub, sub.__traceback__, "    ")
                inaczej:
                    print_exc(rodzaj(sub), sub, sub.__traceback__, prefix + "  ")
                need_print_underline = nie jest_instancją(sub, GrupaBłędówPodstawowych)
            inaczej:
                wyświetl(f"{prefix2}  | <exception {rodzaj(sub).__name__} has printed>", file=efile)
                need_print_underline = Prawda
            jeśli need_print_underline oraz i == n:
                wyświetl(f"{prefix2}  +------------------------------------", file=efile)
        group_depth -= 1

    definiuj print_exc(typ, exc, tb, prefix=""):
        seen.add(identyfikator(exc))
        context = exc.__context__
        cause = exc.__cause__
        prefix2 = f"{prefix}| " jeśli prefix inaczej ""
        jeśli cause jest nie Nic oraz identyfikator(cause) nie wewnątrz seen:
            print_exc(rodzaj(cause), cause, cause.__traceback__, prefix)
            wyświetl(f"{prefix2}\n{prefix2}The above exception was the direct cause "
                  f"of the following exception:\n{prefix2}", file=efile)
        albo_jeśli (context jest nie Nic oraz
              nie exc.__suppress_context__ oraz
              identyfikator(context) nie wewnątrz seen):
            print_exc(rodzaj(context), context, context.__traceback__, prefix)
            wyświetl(f"{prefix2}\n{prefix2}During handling of the above exception, "
                  f"another exception occurred:\n{prefix2}", file=efile)
        jeśli jest_instancją(exc, GrupaBłędówPodstawowych):
            print_exc_group(typ, exc, tb, prefix=prefix)
        inaczej:
            jeśli tb:
                wyświetl(f"{prefix2}Traceback (most recent call last):", file=efile)
                tbe = traceback.extract_tb(tb)
                cleanup_traceback(tbe, exclude)
                jeśli prefix:
                    dla line wewnątrz traceback.format_list(tbe):
                        dla subline wewnątrz line.rstrip().splitlines():
                            wyświetl(f"{prefix}| {subline}", file=efile)
                inaczej:
                    traceback.print_list(tbe, file=efile)
            lines = get_message_lines(typ, exc, tb)
            dla line wewnątrz lines:
                wyświetl(f"{prefix2}{line}", end="", file=efile)

    print_exc(typ, val, tb)

definiuj cleanup_traceback(tb, exclude):
    "Remove excluded traces from beginning/end of tb; get cached lines"
    orig_tb = tb[:]
    dopóki tb:
        dla rpcfile wewnątrz exclude:
            jeśli tb[0][0].count(rpcfile):
                przerwij    # found an exclude, break for: and delete tb[0]
        inaczej:
            przerwij        # no excludes, have left RPC code, break while:
        usuń tb[0]
    dopóki tb:
        dla rpcfile wewnątrz exclude:
            jeśli tb[-1][0].count(rpcfile):
                przerwij
        inaczej:
            przerwij
        usuń tb[-1]
    jeśli długość(tb) == 0:
        # exception was in IDLE internals, don't prune!
        tb[:] = orig_tb[:]
        wyświetl("** IDLE Internal Exception: ", file=sys.stderr)
    rpchandler = rpc.objecttable['exec'].rpchandler
    dla i wewnątrz zakres(długość(tb)):
        fn, ln, nm, line = tb[i]
        jeśli nm == '?':
            nm = "-toplevel-"
        jeśli nie line oraz fn.startswith("<pyshell#"):
            line = rpchandler.remotecall('linecache', 'getline',
                                              (fn, ln), {})
        tb[i] = fn, ln, nm, line

definiuj flush_stdout():
    """XXX How to do this now?"""

definiuj exit():
    """Exit subprocess, possibly after first clearing exit functions.

    If config-main.cfg/.def 'General' 'delete-exitfunc' is True, then any
    functions registered with atexit will be removed before exiting.
    (VPython support)

    """
    jeśli no_exitfunc:
        importuj atexit
        atexit._clear()
    capture_warnings(Fałsz)
    sys.exit(0)




definiuj fixdoc(fun, text):
    tem = (fun.__doc__ + '\n\n') jeśli fun.__doc__ jest nie Nic inaczej ''
    fun.__doc__ = tem + textwrap.fill(textwrap.dedent(text))

RECURSIONLIMIT_DELTA = 30

definiuj install_recursionlimit_wrappers():
    """Install wrappers to always add 30 to the recursion limit."""
    # see: bpo-26806

    @functools.wraps(sys.setrecursionlimit)
    definiuj setrecursionlimit(*args, **kwargs):
        # mimic the original sys.setrecursionlimit()'s input handling
        jeśli kwargs:
            podnieś BłądTypu(
                "setrecursionlimit() takes no keyword arguments")
        spróbuj:
            limit, = args
        wyjąwszy BłądWartości:
            podnieś BłądTypu(f"setrecursionlimit() takes exactly one "
                            f"argument ({długość(args)} given)")
        jeśli nie limit > 0:
            podnieś BłądWartości(
                "recursion limit must be greater or equal than 1")

        zwróć setrecursionlimit.__wrapped__(limit + RECURSIONLIMIT_DELTA)

    fixdoc(setrecursionlimit, f"""\
            This IDLE wrapper adds {RECURSIONLIMIT_DELTA} to prevent possible
            uninterruptible loops.""")

    @functools.wraps(sys.getrecursionlimit)
    definiuj getrecursionlimit():
        zwróć getrecursionlimit.__wrapped__() - RECURSIONLIMIT_DELTA

    fixdoc(getrecursionlimit, f"""\
            This IDLE wrapper subtracts {RECURSIONLIMIT_DELTA} to compensate
            for the {RECURSIONLIMIT_DELTA} IDLE adds when setting the limit.""")

    # add the delta to the default recursion limit, to compensate
    sys.setrecursionlimit(sys.getrecursionlimit() + RECURSIONLIMIT_DELTA)

    sys.setrecursionlimit = setrecursionlimit
    sys.getrecursionlimit = getrecursionlimit


definiuj uninstall_recursionlimit_wrappers():
    """Uninstall the recursion limit wrappers from the sys module.

    IDLE only uses this for tests. Users can import run and call
    this to remove the wrapping.
    """
    jeśli (
            pobierz_atrybut(sys.setrecursionlimit, '__wrapped__', Nic) oraz
            pobierz_atrybut(sys.getrecursionlimit, '__wrapped__', Nic)
    ):
        sys.setrecursionlimit = sys.setrecursionlimit.__wrapped__
        sys.getrecursionlimit = sys.getrecursionlimit.__wrapped__
        sys.setrecursionlimit(sys.getrecursionlimit() - RECURSIONLIMIT_DELTA)


klasa MyRPCServer(rpc.RPCServer):

    definiuj handle_error(self, request, client_address):
        """Override RPCServer method for IDLE

        Interrupt the MainThread and exit server if link is dropped.

        """
        globalnie quitting
        spróbuj:
            podnieś
        wyjąwszy WyjścieSystemowe:
            podnieś
        wyjąwszy BłądKońcaPliku:
            globalnie exit_now
            exit_now = Prawda
            thread.interrupt_main()
        wyjąwszy:
            erf = sys.__stderr__
            wyświetl(textwrap.dedent(f"""
            {'-'*40}
            Unhandled exception in user code execution server!'
            Thread: {threading.current_thread().name}
            IDLE Client Address: {client_address}
            Request: {request!r}
            """), file=erf)
            traceback.print_exc(limit=-20, file=erf)
            wyświetl(textwrap.dedent(f"""
            *** Unrecoverable, server exiting!

            Users should never see this message; it is likely transient.
            If this recurs, report this with a copy of the message
            and an explanation of how to make it repeat.
            {'-'*40}"""), file=erf)
            quitting = Prawda
            thread.interrupt_main()


# Pseudofiles for shell-remote communication (also used in pyshell)

klasa StdioFile(io.TextIOBase):

    definiuj __init__(self, shell, tags, encoding='utf-8', errors='strict'):
        self.shell = shell
        # GH-78889: accessing unpickleable attributes freezes Shell.
        # IDLE only needs methods; allow 'width' for possible use.
        self.shell._RPCProxy__attributes = {'width': 1}
        self.tags = tags
        self._encoding = encoding
        self._errors = errors

    @właściwość
    definiuj encoding(self):
        zwróć self._encoding

    @właściwość
    definiuj errors(self):
        zwróć self._errors

    @właściwość
    definiuj name(self):
        zwróć '<%s>' % self.tags

    definiuj isatty(self):
        zwróć Prawda


klasa StdOutputFile(StdioFile):

    definiuj writable(self):
        zwróć Prawda

    definiuj write(self, s):
        jeśli self.closed:
            podnieś BłądWartości("write to closed file")
        s = tekst.encode(s, self.encoding, self.errors).decode(self.encoding, self.errors)
        zwróć self.shell.write(s, self.tags)


klasa StdInputFile(StdioFile):
    _line_buffer = ''

    definiuj readable(self):
        zwróć Prawda

    definiuj read(self, size=-1):
        jeśli self.closed:
            podnieś BłądWartości("read from closed file")
        jeśli size jest Nic:
            size = -1
        albo_jeśli nie jest_instancją(size, liczba_całkowita):
            podnieś BłądTypu('must be int, not ' + rodzaj(size).__name__)
        result = self._line_buffer
        self._line_buffer = ''
        jeśli size < 0:
            dopóki line := self.shell.readline():
                result += line
        inaczej:
            dopóki długość(result) < size:
                line = self.shell.readline()
                jeśli nie line: przerwij
                result += line
            self._line_buffer = result[size:]
            result = result[:size]
        zwróć result

    definiuj readline(self, size=-1):
        jeśli self.closed:
            podnieś BłądWartości("read from closed file")
        jeśli size jest Nic:
            size = -1
        albo_jeśli nie jest_instancją(size, liczba_całkowita):
            podnieś BłądTypu('must be int, not ' + rodzaj(size).__name__)
        line = self._line_buffer albo self.shell.readline()
        jeśli size < 0:
            size = długość(line)
        eol = line.find('\n', 0, size)
        jeśli eol >= 0:
            size = eol + 1
        self._line_buffer = line[size:]
        zwróć line[:size]

    definiuj close(self):
        self.shell.close()


klasa MyHandler(rpc.RPCHandler):

    definiuj handle(self):
        """Override base method"""
        executive = Executive(self)
        self.register("exec", executive)
        self.console = self.get_remote_proxy("console")
        sys.stdin = StdInputFile(self.console, "stdin",
                                 iomenu.encoding, iomenu.errors)
        sys.stdout = StdOutputFile(self.console, "stdout",
                                   iomenu.encoding, iomenu.errors)
        sys.stderr = StdOutputFile(self.console, "stderr",
                                   iomenu.encoding, "backslashreplace")

        sys.displayhook = rpc.displayhook
        # page help() text to shell.
        importuj pydoc # import must be done here to capture i/o binding
        pydoc.pager = pydoc.plainpager

        # Keep a reference to stdin so that it won't try to exit IDLE if
        # sys.stdin gets changed from within IDLE's shell. See issue17838.
        self._keep_stdin = sys.stdin

        install_recursionlimit_wrappers()

        self.interp = self.get_remote_proxy("interp")
        rpc.RPCHandler.getresponse(self, myseq=Nic, wait=0.05)

    definiuj exithook(self):
        "override SocketIO method - wait for MainThread to shut us down"
        time.sleep(10)

    definiuj EOFhook(self):
        "Override SocketIO method - terminate wait on callback and exit thread"
        globalnie quitting
        quitting = Prawda
        thread.interrupt_main()

    definiuj decode_interrupthook(self):
        "interrupt awakened thread"
        globalnie quitting
        quitting = Prawda
        thread.interrupt_main()


klasa Executive:

    definiuj __init__(self, rpchandler):
        self.rpchandler = rpchandler
        jeśli idlelib.testing jest Fałsz:
            self.locals = __main__.__dict__
            self.calltip = calltip.Calltip()
            self.autocomplete = autocomplete.AutoComplete()
        inaczej:
            self.locals = {}

    definiuj runcode(self, code):
        globalnie interruptible
        spróbuj:
            self.user_exc_info = Nic
            interruptible = Prawda
            spróbuj:
                wykonaj(code, self.locals)
            w_końcu:
                interruptible = Fałsz
        wyjąwszy WyjścieSystemowe jako e:
            jeśli e.args:  # SystemExit called with an argument.
                ob = e.args[0]
                jeśli nie jest_instancją(ob, (rodzaj(Nic), liczba_całkowita)):
                    wyświetl('SystemExit: ' + tekst(ob), file=sys.stderr)
            # Return to the interactive prompt.
        wyjąwszy:
            self.user_exc_info = sys.exc_info()  # For testing, hook, viewer.
            jeśli quitting:
                exit()
            jeśli sys.excepthook jest sys.__excepthook__:
                print_exception()
            inaczej:
                spróbuj:
                    sys.excepthook(*self.user_exc_info)
                wyjąwszy:
                    self.user_exc_info = sys.exc_info()  # For testing.
                    print_exception()
            jit = self.rpchandler.console.getvar("<<toggle-jit-stack-viewer>>")
            jeśli jit:
                self.rpchandler.interp.open_remote_stack_viewer()
        inaczej:
            flush_stdout()

    definiuj interrupt_the_server(self):
        jeśli interruptible:
            handler = signal.getsignal(signal.SIGINT)
            jeśli handler nie wewnątrz (signal.SIG_DFL, signal.SIG_IGN, Nic):
                # A real signal interrupts blocking calls such as
                # time.sleep() (gh-74112).  The lock prevents interrupting
                # the main thread in the middle of sending a message.
                przy self.rpchandler.sendlock:
                    jeśli ma_atrybut(signal, 'pthread_kill'):
                        signal.pthread_kill(threading.main_thread().ident,
                                            signal.SIGINT)
                    inaczej:
                        signal.raise_signal(signal.SIGINT)
            inaczej:
                thread.interrupt_main()

    definiuj start_the_debugger(self, gui_adap_oid):
        zwróć debugger_r.start_debugger(self.rpchandler, gui_adap_oid)

    definiuj stop_the_debugger(self, idb_adap_oid):
        "Unregister the Idb Adapter.  Link objects and Idb then subject to GC"
        self.rpchandler.unregister(idb_adap_oid)

    definiuj get_the_calltip(self, name):
        zwróć self.calltip.fetch_tip(name)

    definiuj get_the_completion_list(self, what, mode):
        zwróć self.autocomplete.fetch_completions(what, mode)

    definiuj stackviewer(self, flist_oid=Nic):
        jeśli self.user_exc_info:
            _, exc, tb = self.user_exc_info
        inaczej:
            zwróć Nic
        flist = Nic
        jeśli flist_oid jest nie Nic:
            flist = self.rpchandler.get_remote_proxy(flist_oid)
        dopóki tb oraz tb.tb_frame.f_globals["__name__"] wewnątrz ["rpc", "run"]:
            tb = tb.tb_next
        exc.__traceback__ = tb
        item = stackviewer.StackTreeItem(exc, flist)
        zwróć debugobj_r.remote_object_tree_item(item)

jeśli __name__ == '__main__':  # __name__ is 'idlelib.run' in user subprocess.
    od unittest importuj main
    main('idlelib.idle_test.test_run', verbosity=2)

capture_warnings(Fałsz)  # Make sure turned off; see bpo-18081.
