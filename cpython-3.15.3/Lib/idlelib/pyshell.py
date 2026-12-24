#! /usr/bin/env python3

importuj sys
jeśli __name__ == "__main__":
    sys.modules['idlelib.pyshell'] = sys.modules['__main__']
    jeśli __spec__ jest nie Nic oraz nie sys.flags.safe_path:
        # Remove the current directory, prepended by "python -m", so that
        # user files do not shadow IDLE's imports (gh-70331).
        usuń sys.path[0]

spróbuj:
    od tkinter importuj *
wyjąwszy BłądImportu:
    wyświetl("** IDLE can't import Tkinter.\n"
          "Your Python may not be configured for Tk. **", file=sys.__stderr__)
    podnieś WyjścieSystemowe(1)

jeśli sys.platform == 'win32':
    od idlelib.util importuj fix_win_hidpi
    fix_win_hidpi()

od tkinter importuj messagebox

od code importuj InteractiveInterpreter
importuj itertools
importuj linecache
importuj os
importuj os.path
importuj re
importuj socket
importuj subprocess
od textwrap importuj TextWrapper
importuj threading
importuj time
importuj tokenize
importuj warnings

od idlelib.colorizer importuj ColorDelegator
od idlelib.config importuj idleConf
od idlelib.delegator importuj Delegator
od idlelib importuj debugger
od idlelib importuj debugger_r
od idlelib.editor importuj EditorWindow
od idlelib.filelist importuj FileList
od idlelib.outwin importuj OutputWindow
od idlelib importuj replace
od idlelib importuj rpc
od idlelib.run importuj idle_formatwarning, StdInputFile, StdOutputFile
od idlelib.undo importuj UndoDelegator
od idlelib.util importuj fix_word_breaks

# Default for testing; defaults to True in main() for running.
use_subprocess = Fałsz

HOST = '127.0.0.1' # python execution server on localhost loopback
PORT = 0  # someday pass in host, port for remote debug capability

spróbuj:  # In case IDLE started with -n.
    eof = 'Ctrl-D (end-of-file)'
    wyjdź.eof = eof
    zakończ.eof = eof
wyjąwszy BłądNazwy: # In case python started with -S.
    pomiń

# Override warnings module to write to warning_stream.  Initialize to send IDLE
# internal warnings to the console.  ScriptBinding.check_syntax() will
# temporarily redirect the stream to the shell window to display warnings when
# checking user's code.
warning_stream = sys.__stderr__  # None, at least on Windows, if no console.

definiuj idle_showwarning(
        message, category, filename, lineno, file=Nic, line=Nic):
    """Show Idle-format warning (after replacing warnings.showwarning).

    The differences are the formatter called, the file=None replacement,
    which can be None, the capture of the consequence AttributeError,
    and the output of a hard-coded prompt.
    """
    jeśli file jest Nic:
        file = warning_stream
    spróbuj:
        file.write(idle_formatwarning(
                message, category, filename, lineno, line=line))
        file.write(">>> ")
    wyjąwszy (BłądAtrybutu, BłądSystemuOperacyjnego):
        pomiń  # if file (probably __stderr__) is invalid, skip warning.

_warnings_showwarning = Nic

definiuj capture_warnings(capture):
    "Replace warning.showwarning with idle_showwarning, or reverse."

    globalnie _warnings_showwarning
    jeśli capture:
        jeśli _warnings_showwarning jest Nic:
            _warnings_showwarning = warnings.showwarning
            warnings.showwarning = idle_showwarning
    inaczej:
        jeśli _warnings_showwarning jest nie Nic:
            warnings.showwarning = _warnings_showwarning
            _warnings_showwarning = Nic

capture_warnings(Prawda)

definiuj extended_linecache_checkcache(filename=Nic,
                                  orig_checkcache=linecache.checkcache):
    """Extend linecache.checkcache to preserve the <pyshell#...> entries

    Rather than repeating the linecache code, patch it to save the
    <pyshell#...> entries, call the original linecache.checkcache()
    (skipping them), and then restore the saved entries.

    orig_checkcache is bound at definition time to the original
    method, allowing it to be patched.
    """
    cache = linecache.cache
    save = {}
    dla key wewnątrz lista(cache):
        jeśli key[:1] + key[-1:] == '<>':
            save[key] = cache.pop(key)
    orig_checkcache(filename)
    cache.update(save)

# Patch linecache.checkcache():
linecache.checkcache = extended_linecache_checkcache


klasa PyShellEditorWindow(EditorWindow):
    "Regular text edit window in IDLE, supports breakpoints"

    definiuj __init__(self, *args):
        self.breakpoints = []
        EditorWindow.__init__(self, *args)
        self.text.bind("<<set-breakpoint>>", self.set_breakpoint_event)
        self.text.bind("<<clear-breakpoint>>", self.clear_breakpoint_event)
        self.text.bind("<<open-python-shell>>", self.flist.open_shell)

        #TODO: don't read/write this from/to .idlerc when testing
        self.breakpointPath = os.path.join(
                idleConf.userdir, 'breakpoints.lst')
        # whenever a file is changed, restore breakpoints
        definiuj filename_changed_hook(old_hook=self.io.filename_change_hook,
                                  self=self):
            self.restore_file_breaks()
            old_hook()
        self.io.set_filename_change_hook(filename_changed_hook)
        jeśli self.io.filename:
            self.restore_file_breaks()
        self.color_breakpoint_text()

    rmenu_specs = [
        ("Cut", "<<cut>>", "rmenu_check_cut"),
        ("Copy", "<<copy>>", "rmenu_check_copy"),
        ("Paste", "<<paste>>", "rmenu_check_paste"),
        (Nic, Nic, Nic),
        ("Set Breakpoint", "<<set-breakpoint>>", Nic),
        ("Clear Breakpoint", "<<clear-breakpoint>>", Nic)
    ]

    definiuj color_breakpoint_text(self, color=Prawda):
        "Turn colorizing of breakpoint text on or off"
        jeśli self.io jest Nic:
            # possible due to update in restore_file_breaks
            zwróć
        jeśli color:
            theme = idleConf.CurrentTheme()
            cfg = idleConf.GetHighlight(theme, "break")
        inaczej:
            cfg = {'foreground': '', 'background': ''}
        self.text.tag_config('BREAK', cfg)

    definiuj set_breakpoint(self, lineno):
        text = self.text
        filename = self.io.filename
        text.tag_add("BREAK", "%d.0" % lineno, "%d.0" % (lineno+1))
        spróbuj:
            self.breakpoints.index(lineno)
        wyjąwszy BłądWartości:  # only add if missing, i.e. do once
            self.breakpoints.append(lineno)
        spróbuj:    # update the subprocess debugger
            debug = self.flist.pyshell.interp.debugger
            debug.set_breakpoint(filename, lineno)
        wyjąwszy: # but debugger may not be active right now....
            pomiń

    definiuj set_breakpoint_event(self, event=Nic):
        text = self.text
        filename = self.io.filename
        jeśli nie filename:
            text.bell()
            zwróć
        lineno = liczba_całkowita(liczba_zmiennoprzecinkowa(text.index("insert")))
        self.set_breakpoint(lineno)

    definiuj clear_breakpoint_event(self, event=Nic):
        text = self.text
        filename = self.io.filename
        jeśli nie filename:
            text.bell()
            zwróć
        lineno = liczba_całkowita(liczba_zmiennoprzecinkowa(text.index("insert")))
        spróbuj:
            self.breakpoints.remove(lineno)
        wyjąwszy:
            pomiń
        text.tag_remove("BREAK", "insert linestart",\
                        "insert lineend +1char")
        spróbuj:
            debug = self.flist.pyshell.interp.debugger
            debug.clear_breakpoint(filename, lineno)
        wyjąwszy:
            pomiń

    definiuj clear_file_breaks(self):
        jeśli self.breakpoints:
            text = self.text
            filename = self.io.filename
            jeśli nie filename:
                text.bell()
                zwróć
            self.breakpoints = []
            text.tag_remove("BREAK", "1.0", END)
            spróbuj:
                debug = self.flist.pyshell.interp.debugger
                debug.clear_file_breaks(filename)
            wyjąwszy:
                pomiń

    definiuj store_file_breaks(self):
        "Save breakpoints when file is saved"
        # XXX 13 Dec 2002 KBK Currently the file must be saved before it can
        #     be run.  The breaks are saved at that time.  If we introduce
        #     a temporary file save feature the save breaks functionality
        #     needs to be re-verified, since the breaks at the time the
        #     temp file is created may differ from the breaks at the last
        #     permanent save of the file.  Currently, a break introduced
        #     after a save will be effective, but not persistent.
        #     This is necessary to keep the saved breaks synched with the
        #     saved file.
        #
        #     Breakpoints are set as tagged ranges in the text.
        #     Since a modified file has to be saved before it is
        #     run, and since self.breakpoints (from which the subprocess
        #     debugger is loaded) is updated during the save, the visible
        #     breaks stay synched with the subprocess even if one of these
        #     unexpected breakpoint deletions occurs.
        breaks = self.breakpoints
        filename = self.io.filename
        spróbuj:
            przy otwórz(self.breakpointPath,
                      encoding='utf-8', errors='replace') jako fp:
                lines = fp.readlines()
        wyjąwszy BłądSystemuOperacyjnego:
            lines = []
        spróbuj:
            przy otwórz(self.breakpointPath, "w", encoding='utf-8') jako new_file:
                dla line wewnątrz lines:
                    jeśli nie line.startswith(filename + '='):
                        new_file.write(line)
                self.update_breakpoints()
                breaks = self.breakpoints
                jeśli breaks:
                    new_file.write(filename + '=' + tekst(breaks) + '\n')
        wyjąwszy BłądSystemuOperacyjnego jako err:
            jeśli nie pobierz_atrybut(self.root, "breakpoint_error_displayed", Fałsz):
                self.root.breakpoint_error_displayed = Prawda
                messagebox.showerror(title='IDLE Error',
                    message='Unable to update breakpoint list:\n%s'
                        % tekst(err),
                    parent=self.text)

    definiuj restore_file_breaks(self):
        self.text.update()   # this enables setting "BREAK" tags to be visible
        jeśli self.io jest Nic:
            # can happen if IDLE closes due to the .update() call
            zwróć
        filename = self.io.filename
        jeśli filename jest Nic:
            zwróć
        jeśli os.path.isfile(self.breakpointPath):
            przy otwórz(self.breakpointPath,
                      encoding='utf-8', errors='replace') jako fp:
                lines = fp.readlines()
            dla line wewnątrz lines:
                jeśli line.startswith(filename + '='):
                    breakpoint_linenumbers = oblicz(line[długość(filename)+1:])
                    dla breakpoint_linenumber wewnątrz breakpoint_linenumbers:
                        self.set_breakpoint(breakpoint_linenumber)

    definiuj update_breakpoints(self):
        "Retrieves all the breakpoints in the current window"
        text = self.text
        ranges = text.tag_ranges("BREAK")
        linenumber_list = self.ranges_to_linenumbers(ranges)
        self.breakpoints = linenumber_list

    definiuj ranges_to_linenumbers(self, ranges):
        lines = []
        dla index wewnątrz zakres(0, długość(ranges), 2):
            lineno = liczba_całkowita(liczba_zmiennoprzecinkowa(ranges[index].string))
            end = liczba_całkowita(liczba_zmiennoprzecinkowa(ranges[index+1].string))
            dopóki lineno < end:
                lines.append(lineno)
                lineno += 1
        zwróć lines

# XXX 13 Dec 2002 KBK Not used currently
#    def saved_change_hook(self):
#        "Extend base method - clear breaks if module is modified"
#        if not self.get_saved():
#            self.clear_file_breaks()
#        EditorWindow.saved_change_hook(self)

    definiuj _close(self):
        "Extend base method - clear breaks when module is closed"
        self.clear_file_breaks()
        EditorWindow._close(self)


klasa PyShellFileList(FileList):
    "Extend base class: IDLE supports a shell and breakpoints"

    # override FileList's class variable, instances return PyShellEditorWindow
    # instead of EditorWindow when new edit windows are created.
    EditorWindow = PyShellEditorWindow

    pyshell = Nic

    definiuj open_shell(self, event=Nic):
        jeśli self.pyshell:
            self.pyshell.top.wakeup()
        inaczej:
            self.pyshell = PyShell(self)
            jeśli self.pyshell:
                jeśli nie self.pyshell.begin():
                    zwróć Nic
        zwróć self.pyshell


klasa ModifiedColorDelegator(ColorDelegator):
    "Extend base class: colorizer for the shell window itself"
    reading = Fałsz  # True while the user enters input for input().

    definiuj recolorize_main(self):
        # Do not colorize output, nor input for input() (gh-64007).
        end = "end" jeśli self.reading inaczej "iomark"
        self.tag_remove("TODO", "1.0", end)
        self.tag_add("SYNC", "1.0", end)
        ColorDelegator.recolorize_main(self)

    definiuj removecolors(self):
        # Don't remove shell color tags before "iomark"
        dla tag wewnątrz self.tagdefs:
            self.tag_remove(tag, "iomark", "end")


klasa ModifiedUndoDelegator(UndoDelegator):
    "Extend base class: forbid insert/delete before the I/O mark"
    definiuj insert(self, index, chars, tags=Nic):
        spróbuj:
            jeśli self.delegate.compare(index, "<", "iomark"):
                self.delegate.bell()
                zwróć
        wyjąwszy TclError:
            pomiń
        UndoDelegator.insert(self, index, chars, tags)

    definiuj delete(self, index1, index2=Nic):
        spróbuj:
            jeśli self.delegate.compare(index1, "<", "iomark"):
                self.delegate.bell()
                zwróć
        wyjąwszy TclError:
            pomiń
        UndoDelegator.delete(self, index1, index2)

    definiuj undo_event(self, event):
        # Temporarily monkey-patch the delegate's .insert() method to
        # always use the "stdin" tag.  This is needed for undo-ing
        # deletions to preserve the "stdin" tag, because UndoDelegator
        # doesn't preserve tags for deleted text.
        orig_insert = self.delegate.insert
        self.delegate.insert = \
            lambda index, chars: orig_insert(index, chars, "stdin")
        spróbuj:
            nadklasa().undo_event(event)
        w_końcu:
            self.delegate.insert = orig_insert


klasa UserInputTaggingDelegator(Delegator):
    """Delegator used to tag user input with "stdin"."""
    definiuj insert(self, index, chars, tags=Nic):
        jeśli tags jest Nic:
            tags = "stdin"
        self.delegate.insert(index, chars, tags)


klasa MyRPCClient(rpc.RPCClient):

    definiuj handle_EOF(self):
        "Override the base class - just re-raise EOFError"
        podnieś BłądKońcaPliku

definiuj restart_line(width, filename):  # See bpo-38141.
    """Return width long restart line formatted with filename.

    Fill line with balanced '='s, with any extras and at least one at
    the beginning.  Do not end with a trailing space.
    """
    tag = f"= RESTART: {filename albo 'Shell'} ="
    jeśli width >= długość(tag):
        div, mod = dziel_i_reszta((width -długość(tag)), 2)
        zwróć f"{(div+mod)*'='}{tag}{div*'='}"
    inaczej:
        zwróć tag[:-2]  # Remove ' ='.


definiuj fix_user_path(path):
    """Return path without the idlelib directory (gh-134300).

    That directory is on sys.path when idle.py is run as a script.
    Otherwise user code could import idlelib submodules as top-level
    modules, such as "import help".
    """
    idlelib_dir = os.path.dirname(os.path.abspath(__file__))
    zwróć [p dla p wewnątrz path jeśli p != idlelib_dir]


klasa ModifiedInterpreter(InteractiveInterpreter):

    definiuj __init__(self, tkconsole):
        self.tkconsole = tkconsole
        locals = sys.modules['__main__'].__dict__
        InteractiveInterpreter.__init__(self, locals=locals)
        self.restarting = Fałsz
        self.subprocess_arglist = Nic
        self.port = PORT
        self.original_compiler_flags = self.compile.compiler.flags

    _afterid = Nic
    rpcclt = Nic
    rpcsubproc = Nic

    definiuj spawn_subprocess(self):
        jeśli self.subprocess_arglist jest Nic:
            self.subprocess_arglist = self.build_subprocess_arglist()
        # gh-127060: Disable traceback colors
        env = słownik(os.environ, TERM='dumb')
        self.rpcsubproc = subprocess.Popen(self.subprocess_arglist, env=env)

    definiuj build_subprocess_arglist(self):
        zapewnij (self.port!=0), (
            "Socket should have been assigned a port number.")
        w = ['-W' + s dla s wewnątrz sys.warnoptions]
        # Maybe IDLE is installed and is being accessed via sys.path,
        # or maybe it's not installed and the idle.py script is being
        # run from the IDLE source directory.
        del_exitf = idleConf.GetOption('main', 'General', 'delete-exitfunc',
                                       default=Fałsz, type='bool')
        command = f"__import__('idlelib.run').run.main({del_exitf!r})"
        # -P keeps the current directory off sys.path, so that user files
        # do not shadow run's imports (gh-70331).  transfer_path() sets
        # sys.path later.
        zwróć [sys.executable, '-P'] + w + ["-c", command, tekst(self.port)]

    definiuj start_subprocess(self):
        addr = (HOST, self.port)
        # GUI makes several attempts to acquire socket, listens for connection
        dla i wewnątrz zakres(3):
            time.sleep(i)
            spróbuj:
                self.rpcclt = MyRPCClient(addr)
                przerwij
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
        inaczej:
            self.display_port_binding_error()
            zwróć Nic
        # if PORT was 0, system will assign an 'ephemeral' port. Find it out:
        self.port = self.rpcclt.listening_sock.getsockname()[1]
        # if PORT was not 0, probably working with a remote execution server
        jeśli PORT != 0:
            # To allow reconnection within the 2MSL wait (cf. Stevens TCP
            # V1, 18.6),  set SO_REUSEADDR.  Note that this can be problematic
            # on Windows since the implementation allows two active sockets on
            # the same address!
            self.rpcclt.listening_sock.setsockopt(socket.SOL_SOCKET,
                                           socket.SO_REUSEADDR, 1)
        self.spawn_subprocess()
        #time.sleep(20) # test to simulate GUI not accepting connection
        # Accept the connection from the Python execution server
        self.rpcclt.listening_sock.settimeout(10)
        spróbuj:
            self.rpcclt.accept()
        wyjąwszy PrzekroczonoCzas:
            self.display_no_subprocess_error()
            zwróć Nic
        self.rpcclt.register("console", self.tkconsole)
        self.rpcclt.register("stdin", self.tkconsole.stdin)
        self.rpcclt.register("stdout", self.tkconsole.stdout)
        self.rpcclt.register("stderr", self.tkconsole.stderr)
        self.rpcclt.register("flist", self.tkconsole.flist)
        self.rpcclt.register("linecache", linecache)
        self.rpcclt.register("interp", self)
        self.transfer_path(with_cwd=Prawda)
        self.poll_subprocess()
        zwróć self.rpcclt

    definiuj restart_subprocess(self, with_cwd=Fałsz, filename=''):
        jeśli self.restarting:
            zwróć self.rpcclt
        self.restarting = Prawda
        # close only the subprocess debugger
        debug = self.getdebugger()
        jeśli debug:
            spróbuj:
                # Only close subprocess debugger, don't unregister gui_adap!
                debugger_r.close_subprocess_debugger(self.rpcclt)
            wyjąwszy:
                pomiń
        # Kill subprocess, spawn a new one, accept connection.
        self.rpcclt.close()
        self.terminate_subprocess()
        console = self.tkconsole
        console.executing = Fałsz
        self.spawn_subprocess()
        spróbuj:
            self.rpcclt.accept()
        wyjąwszy PrzekroczonoCzas:
            self.display_no_subprocess_error()
            zwróć Nic
        self.transfer_path(with_cwd=with_cwd)
        console.stop_readline()
        # annotate restart in shell window and mark it
        console.text.delete("iomark", "end-1c")
        console.write('\n')
        console.write(restart_line(console.width, filename))
        console.text.mark_set("restart", "end-1c")
        console.text.mark_gravity("restart", "left")
        jeśli nie filename:
            console.showprompt()
        # restart subprocess debugger
        jeśli debug:
            # Restarted debugger connects to current instance of debug GUI
            debugger_r.restart_subprocess_debugger(self.rpcclt)
            # reload remote debugger breakpoints for all PyShellEditWindows
            debug.load_breakpoints()
        self.compile.compiler.flags = self.original_compiler_flags
        self.restarting = Fałsz
        zwróć self.rpcclt

    definiuj __request_interrupt(self):
        self.rpcclt.remotecall("exec", "interrupt_the_server", (), {})

    definiuj interrupt_subprocess(self):
        threading.Thread(target=self.__request_interrupt).start()

    definiuj kill_subprocess(self):
        jeśli self._afterid jest nie Nic:
            self.tkconsole.text.after_cancel(self._afterid)
        spróbuj:
            self.rpcclt.listening_sock.close()
        wyjąwszy BłądAtrybutu:  # no socket
            pomiń
        spróbuj:
            self.rpcclt.close()
        wyjąwszy BłądAtrybutu:  # no socket
            pomiń
        self.terminate_subprocess()
        self.tkconsole.executing = Fałsz
        self.rpcclt = Nic

    definiuj terminate_subprocess(self):
        "Make sure subprocess is terminated"
        spróbuj:
            self.rpcsubproc.kill()
        wyjąwszy BłądSystemuOperacyjnego:
            # process already terminated
            zwróć
        inaczej:
            spróbuj:
                self.rpcsubproc.wait()
            wyjąwszy BłądSystemuOperacyjnego:
                zwróć

    definiuj transfer_path(self, with_cwd=Fałsz):
        jeśli with_cwd:        # Issue 13506
            path = ['']     # include Current Working Directory
            path.extend(sys.path)
        inaczej:
            path = sys.path
        path = fix_user_path(path)  # gh-134300

        self.runcommand("""if 1:
        import sys as _sys
        _sys.path = {!r}
        del _sys
        \n""".format(path))

    active_seq = Nic

    definiuj poll_subprocess(self):
        clt = self.rpcclt
        jeśli clt jest Nic:
            zwróć
        spróbuj:
            response = clt.pollresponse(self.active_seq, wait=0.05)
        wyjąwszy (BłądKońcaPliku, BłądSystemuOperacyjnego, PrzerwanieKlawiatury):
            # lost connection or subprocess terminated itself, restart
            # [the KBI is from rpc.SocketIO.handle_EOF()]
            jeśli self.tkconsole.closing:
                zwróć
            response = Nic
            self.restart_subprocess()
        jeśli response:
            self.tkconsole.resetoutput()
            self.active_seq = Nic
            how, what = response
            console = self.tkconsole.console
            jeśli how == "OK":
                jeśli what jest nie Nic:
                    wyświetl(reprezentacja(what), file=console)
            albo_jeśli how == "EXCEPTION":
                jeśli self.tkconsole.getvar("<<toggle-jit-stack-viewer>>"):
                    self.remote_stack_viewer()
            albo_jeśli how == "ERROR":
                errmsg = "pyshell.ModifiedInterpreter: Subprocess ERROR:\n"
                wyświetl(errmsg, what, file=sys.__stderr__)
                wyświetl(errmsg, what, file=console)
            # we received a response to the currently active seq number:
            spróbuj:
                self.tkconsole.endexecuting()
            wyjąwszy BłądAtrybutu:  # shell may have closed
                pomiń
        # Reschedule myself
        jeśli nie self.tkconsole.closing:
            self._afterid = self.tkconsole.text.after(
                self.tkconsole.pollinterval, self.poll_subprocess)

    debugger = Nic

    definiuj setdebugger(self, debugger):
        self.debugger = debugger

    definiuj getdebugger(self):
        zwróć self.debugger

    definiuj open_remote_stack_viewer(self):
        """Initiate the remote stack viewer from a separate thread.

        This method is called from the subprocess, and by returning from this
        method we allow the subprocess to unblock.  After a bit the shell
        requests the subprocess to open the remote stack viewer which returns a
        static object looking at the last exception.  It is queried through
        the RPC mechanism.

        """
        self.tkconsole.text.after(300, self.remote_stack_viewer)
        zwróć

    definiuj remote_stack_viewer(self):
        od idlelib importuj debugobj_r
        oid = self.rpcclt.remotequeue("exec", "stackviewer", ("flist",), {})
        jeśli oid jest Nic:
            self.tkconsole.root.bell()
            zwróć
        item = debugobj_r.StubObjectTreeItem(self.rpcclt, oid)
        od idlelib.tree importuj ScrolledCanvas, TreeNode
        top = Toplevel(self.tkconsole.root, class_='Idle')
        theme = idleConf.CurrentTheme()
        background = idleConf.GetHighlight(theme, 'normal')['background']
        sc = ScrolledCanvas(top, bg=background, highlightthickness=0)
        sc.frame.pack(expand=1, fill="both")
        node = TreeNode(sc.canvas, Nic, item)
        node.expand()
        # XXX Should GC the remote tree when closing the window

    gid = 0

    definiuj execsource(self, source):
        "Like runsource() but assumes complete exec source"
        filename = self.stuffsource(source)
        self.execfile(filename, source)

    definiuj execfile(self, filename, source=Nic):
        "Execute an existing file"
        jeśli source jest Nic:
            przy tokenize.open(filename) jako fp:
                source = fp.read()
                jeśli use_subprocess:
                    source = (f"__file__ = r'''{os.path.abspath(filename)}'''\n"
                              + source + "\ndel __file__")
        spróbuj:
            code = skompiluj(source, filename, "exec")
        wyjąwszy Wyjątek:
            self.tkconsole.resetoutput()
            wyświetl('*** Error in script or command!\n'
                 'Traceback (most recent call last):',
                  file=self.tkconsole.stderr)
            InteractiveInterpreter.showsyntaxerror(self, filename)
            self.tkconsole.showprompt()
        inaczej:
            self.runcode(code)

    definiuj runsource(self, source):
        "Extend base class method: Stuff the source in the line cache first"
        # Remove the highlighting of a previous syntax error (gh-93966).
        self.tkconsole.text.tag_remove("ERROR", "1.0", "end")
        filename = self.stuffsource(source)
        # at the moment, InteractiveInterpreter expects str
        zapewnij jest_instancją(source, tekst)
        # InteractiveInterpreter.runsource() calls its runcode() method,
        # which is overridden (see below)
        zwróć InteractiveInterpreter.runsource(self, source, filename)

    definiuj stuffsource(self, source):
        "Stuff source in the filename cache"
        filename = "<pyshell#%d>" % self.gid
        self.gid = self.gid + 1
        lines = source.split("\n")
        linecache.cache[filename] = długość(source)+1, 0, lines, filename
        zwróć filename

    definiuj prepend_syspath(self, filename):
        "Prepend sys.path with file's directory if not already included"
        self.runcommand("""if 1:
            _filename = {!r}
            import sys as _sys
            from os.path import dirname as _dirname
            _dir = _dirname(_filename)
            if not _dir in _sys.path:
                _sys.path.insert(0, _dir)
            del _filename, _sys, _dirname, _dir
            \n""".format(filename))

    definiuj showsyntaxerror(self, filename=Nic, **kwargs):
        """Override Interactive Interpreter method: Use Colorizing

        Color the offending position instead of printing it and pointing at it
        with a caret.

        """
        tkconsole = self.tkconsole
        text = tkconsole.text
        type, value, tb = sys.exc_info()
        jeśli nie jest_podklasą(type, BłądSkładni):
            tkconsole.resetoutput()
            InteractiveInterpreter.showsyntaxerror(self, filename, **kwargs)
            tkconsole.showprompt()
            zwróć
        msg = value.msg albo "<no detail available>"
        lineno = value.lineno albo 1
        offset = value.offset albo 0
        jeśli offset == 0:
            lineno += 1 #mark end of offending line
        jeśli lineno == 1:
            pos = f"iomark + {offset-1} chars"
        inaczej:
            pos = f"iomark linestart + {lineno-1} lines + {offset-1} chars"
        tkconsole.colorize_syntax_error(text, pos)
        tkconsole.resetoutput()
        self.write(f"{type.__name__}: {msg}\n")
        tkconsole.showprompt()

    definiuj showtraceback(self):
        "Extend base class method to reset output properly"
        self.tkconsole.resetoutput()
        self.checklinecache()
        InteractiveInterpreter.showtraceback(self)
        jeśli self.tkconsole.getvar("<<toggle-jit-stack-viewer>>"):
            self.tkconsole.open_stack_viewer()

    definiuj checklinecache(self):
        "Remove keys other than '<pyshell#n>'."
        cache = linecache.cache
        dla key wewnątrz lista(cache):  # Iterate list because mutate cache.
            jeśli key[:1] + key[-1:] != "<>":
                usuń cache[key]

    definiuj runcommand(self, code):
        "Run the code without invoking the debugger"
        # The code better not raise an exception!
        jeśli self.tkconsole.executing:
            self.display_executing_dialog()
            zwróć 0
        jeśli self.rpcclt:
            self.rpcclt.remotequeue("exec", "runcode", (code,), {})
        inaczej:
            wykonaj(code, self.locals)
        zwróć 1

    definiuj runcode(self, code):
        "Override base class method"
        jeśli self.tkconsole.executing:
            self.restart_subprocess()
        self.checklinecache()
        debugger = self.debugger
        spróbuj:
            self.tkconsole.beginexecuting()
            jeśli nie debugger oraz self.rpcclt jest nie Nic:
                self.active_seq = self.rpcclt.asyncqueue("exec", "runcode",
                                                        (code,), {})
            albo_jeśli debugger:
                debugger.run(code, self.locals)
            inaczej:
                wykonaj(code, self.locals)
        wyjąwszy WyjścieSystemowe:
            jeśli nie self.tkconsole.closing:
                jeśli messagebox.askyesno(
                    "Exit?",
                    "Do you want to exit altogether?",
                    default="yes",
                    parent=self.tkconsole.text):
                    podnieś
                inaczej:
                    self.showtraceback()
            inaczej:
                podnieś
        wyjąwszy:
            jeśli use_subprocess:
                wyświetl("IDLE internal error in runcode()",
                      file=self.tkconsole.stderr)
                self.showtraceback()
                self.tkconsole.endexecuting()
            inaczej:
                jeśli self.tkconsole.canceled:
                    self.tkconsole.canceled = Fałsz
                    wyświetl("KeyboardInterrupt", file=self.tkconsole.stderr)
                inaczej:
                    self.showtraceback()
        w_końcu:
            jeśli nie use_subprocess:
                spróbuj:
                    self.tkconsole.endexecuting()
                wyjąwszy BłądAtrybutu:  # shell may have closed
                    pomiń

    definiuj write(self, s):
        "Override base class method"
        zwróć self.tkconsole.stderr.write(s)

    definiuj display_port_binding_error(self):
        messagebox.showerror(
            "Port Binding Error",
            "IDLE can't bind to a TCP/IP port, which is necessary to "
            "communicate with its Python execution server.  This might be "
            "because no networking is installed on this computer.  "
            "Run IDLE with the -n command line switch to start without a "
            "subprocess and refer to Help/IDLE Help 'Running without a "
            "subprocess' for further details.",
            parent=self.tkconsole.text)

    definiuj display_no_subprocess_error(self):
        messagebox.showerror(
            "Subprocess Connection Error",
            "IDLE's subprocess didn't make connection.\n"
            "See the 'Startup failure' section of the IDLE doc, online at\n"
            "https://docs.python.org/3/library/idle.html#startup-failure",
            parent=self.tkconsole.text)

    definiuj display_executing_dialog(self):
        messagebox.showerror(
            "Already executing",
            "The Python Shell window is already executing a command; "
            "please wait until it is finished.",
            parent=self.tkconsole.text)


klasa PyShell(OutputWindow):
    is_shell = Prawda
    od idlelib.squeezer importuj Squeezer

    shell_title = "IDLE Shell"

    # Override classes
    ColorDelegator = ModifiedColorDelegator
    UndoDelegator = ModifiedUndoDelegator

    # Override menus
    menu_specs = [
        ("file", "_File"),
        ("edit", "_Edit"),
        ("debug", "_Debug"),
        ("options", "_Options"),
        ("window", "_Window"),
        ("help", "_Help"),
    ]

    # Extend right-click context menu
    rmenu_specs = OutputWindow.rmenu_specs + [
        ("Squeeze", "<<squeeze-current-text>>"),
    ]
    _idx = 1 + długość(lista(itertools.takewhile(
        lambda rmenu_item: rmenu_item[0] != "Copy", rmenu_specs)
    ))
    rmenu_specs.insert(_idx, ("Copy with prompts",
                              "<<copy-with-prompts>>",
                              "rmenu_check_copy"))
    usuń _idx

    allow_line_numbers = Fałsz
    user_input_insert_tags = "stdin"

    # New classes
    od idlelib.history importuj History
    od idlelib.sidebar importuj ShellSidebar

    definiuj __init__(self, flist=Nic):
        ms = self.menu_specs
        jeśli ms[2][0] != "shell":
            ms.insert(2, ("shell", "She_ll"))
        self.interp = ModifiedInterpreter(self)
        jeśli flist jest Nic:  # TODO possible? root and flist in main.
            root = Tk()
            fix_word_breaks(root)
            root.withdraw()
            flist = PyShellFileList(root)

        self.shell_sidebar = Nic  # initialized below

        OutputWindow.__init__(self, flist, Nic, Nic)

        self.usetabs = Fałsz
        # indentwidth must be 8 when using tabs.  See note in EditorWindow:
        self.indentwidth = 4

        self.sys_ps1 = sys.ps1 jeśli ma_atrybut(sys, 'ps1') inaczej '>>>\n'
        self.prompt = self.sys_ps1  # Changes when debug active

        text = self.text
        text.configure(wrap="char")
        text.bind("<<newline-and-indent>>", self.enter_callback)
        text.bind("<<plain-newline-and-indent>>", self.linefeed_callback)
        text.bind("<<interrupt-execution>>", self.cancel_callback)
        text.bind("<<end-of-file>>", self.eof_callback)
        text.bind("<<open-stack-viewer>>", self.open_stack_viewer)
        text.bind("<<toggle-debugger>>", self.toggle_debugger)
        text.bind("<<toggle-jit-stack-viewer>>", self.toggle_jit_stack_viewer)
        text.bind("<<copy-with-prompts>>", self.copy_with_prompts_callback)
        jeśli use_subprocess:
            text.bind("<<view-restart>>", self.view_restart_mark)
            text.bind("<<restart-shell>>", self.restart_shell)
        self.squeezer = self.Squeezer(self)
        text.bind("<<squeeze-current-text>>",
                  self.squeeze_current_text_event)

        self.save_stdout = sys.stdout
        self.save_stderr = sys.stderr
        self.save_stdin = sys.stdin
        od idlelib importuj iomenu
        self.stdin = StdInputFile(self, "stdin",
                                  iomenu.encoding, iomenu.errors)
        self.stdout = StdOutputFile(self, "stdout",
                                    iomenu.encoding, iomenu.errors)
        self.stderr = StdOutputFile(self, "stderr",
                                    iomenu.encoding, "backslashreplace")
        self.console = StdOutputFile(self, "console",
                                     iomenu.encoding, iomenu.errors)
        jeśli nie use_subprocess:
            sys.stdout = self.stdout
            sys.stderr = self.stderr
            sys.stdin = self.stdin
        spróbuj:
            # page help() text to shell.
            importuj pydoc # import must be done here to capture i/o rebinding.
            # XXX KBK 27Dec07 use text viewer someday, but must work w/o subproc
            pydoc.pager = pydoc.plainpager
        wyjąwszy:
            sys.stderr = sys.__stderr__
            podnieś
        #
        self.history = self.History(self.text)
        #
        self.pollinterval = 50  # millisec

        self.shell_sidebar = self.ShellSidebar(self)

        # Insert UserInputTaggingDelegator at the top of the percolator,
        # but make calls to text.insert() skip it.  This causes only insert
        # events generated in Tcl/Tk to go through this delegator.
        self.text.insert = self.per.top.insert
        self.per.insertfilter(UserInputTaggingDelegator())

        jeśli nie use_subprocess:
            # Menu options "View Last Restart" and "Restart Shell" are disabled
            self.update_menu_state("shell", 0, "disabled")
            self.update_menu_state("shell", 1, "disabled")

    definiuj ResetFont(self):
        nadklasa().ResetFont()

        jeśli self.shell_sidebar jest nie Nic:
            self.shell_sidebar.update_font()

    definiuj ResetColorizer(self):
        nadklasa().ResetColorizer()

        theme = idleConf.CurrentTheme()
        tag_colors = {
          "stdin": {'background': Nic, 'foreground': Nic},
          "stdout": idleConf.GetHighlight(theme, "stdout"),
          "stderr": idleConf.GetHighlight(theme, "stderr"),
          "console": idleConf.GetHighlight(theme, "normal"),
        }
        dla tag, tag_colors_config wewnątrz tag_colors.items():
            self.text.tag_configure(tag, **tag_colors_config)

        jeśli self.shell_sidebar jest nie Nic:
            self.shell_sidebar.update_colors()

    definiuj replace_event(self, event):
        replace.replace(self.text, insert_tags="stdin")
        zwróć "break"

    definiuj get_standard_extension_names(self):
        zwróć idleConf.GetExtensions(shell_only=Prawda)

    definiuj get_prompt_text(self, first, last):
        """Return text between first and last with prompts added."""
        text = self.text.get(first, last)
        lineno_range = zakres(
            liczba_całkowita(liczba_zmiennoprzecinkowa(first)),
            liczba_całkowita(liczba_zmiennoprzecinkowa(last))
         )
        prompts = [
            self.shell_sidebar.line_prompts.get(lineno)
            dla lineno wewnątrz lineno_range
        ]
        zwróć "\n".join(
            line jeśli prompt jest Nic inaczej f"{prompt} {line}"
            dla prompt, line wewnątrz spakuj(prompts, text.splitlines())
        ) + "\n"


    definiuj copy_with_prompts_callback(self, event=Nic):
        """Copy selected lines to the clipboard, with prompts.

        This makes the copied text useful for doc-tests and interactive
        shell code examples.

        This always copies entire lines, even if only part of the first
        and/or last lines is selected.
        """
        text = self.text
        selfirst = text.index('sel.first linestart')
        jeśli selfirst jest Nic:  # Should not be possible.
            zwróć  # No selection, do nothing.
        sellast = text.index('sel.last')
        jeśli sellast[-1] != '0':
            sellast = text.index("sel.last+1line linestart")
        text.clipboard_clear()
        prompt_text = self.get_prompt_text(selfirst, sellast)
        text.clipboard_append(prompt_text)

    reading = Fałsz
    executing = Fałsz
    canceled = Fałsz
    endoffile = Fałsz
    closing = Fałsz
    _stop_readline_flag = Fałsz

    definiuj set_warning_stream(self, stream):
        globalnie warning_stream
        warning_stream = stream

    definiuj get_warning_stream(self):
        zwróć warning_stream

    definiuj toggle_debugger(self, event=Nic):
        jeśli self.executing:
            messagebox.showerror("Don't debug now",
                "You can only toggle the debugger when idle",
                parent=self.text)
            self.set_debugger_indicator()
            zwróć "break"
        inaczej:
            db = self.interp.getdebugger()
            jeśli db:
                self.close_debugger()
            inaczej:
                self.open_debugger()

    definiuj set_debugger_indicator(self):
        db = self.interp.getdebugger()
        self.setvar("<<toggle-debugger>>", nie nie db)

    definiuj toggle_jit_stack_viewer(self, event=Nic):
        pomiń # All we need is the variable

    definiuj close_debugger(self):
        db = self.interp.getdebugger()
        jeśli db:
            self.interp.setdebugger(Nic)
            db.close()
            jeśli self.interp.rpcclt:
                debugger_r.close_remote_debugger(self.interp.rpcclt)
            self.resetoutput()
            self.console.write("[DEBUG OFF]\n")
            self.prompt = self.sys_ps1
            self.showprompt()
        self.set_debugger_indicator()

    definiuj open_debugger(self):
        jeśli self.interp.rpcclt:
            dbg_gui = debugger_r.start_remote_debugger(self.interp.rpcclt,
                                                           self)
        inaczej:
            dbg_gui = debugger.Debugger(self)
        self.interp.setdebugger(dbg_gui)
        dbg_gui.load_breakpoints()
        self.prompt = "[DEBUG ON]\n" + self.sys_ps1
        self.showprompt()
        self.set_debugger_indicator()

    definiuj debug_menu_postcommand(self):
        state = 'disabled' jeśli self.executing inaczej 'normal'
        self.update_menu_state('debug', '*ebugger', state)
        self.update_menu_state('debug', '*tack*iewer', state)

    definiuj beginexecuting(self):
        "Helper for ModifiedInterpreter"
        self.resetoutput()
        self.executing = Prawda

    definiuj endexecuting(self):
        "Helper for ModifiedInterpreter"
        self.executing = Fałsz
        self.canceled = Fałsz
        self.showprompt()

    definiuj close(self):
        "Extend EditorWindow.close()"
        jeśli self.executing:
            response = messagebox.askokcancel(
                "Kill?",
                "Your program is still running!\n Do you want to kill it?",
                default="ok",
                parent=self.text)
            jeśli response jest Fałsz:
                zwróć "cancel"
        self.stop_readline()
        self.canceled = Prawda
        self.closing = Prawda
        zwróć EditorWindow.close(self)

    definiuj _close(self):
        "Extend EditorWindow._close(), shut down debugger and execution server"
        self.close_debugger()
        jeśli use_subprocess:
            self.interp.kill_subprocess()
        # Restore std streams
        sys.stdout = self.save_stdout
        sys.stderr = self.save_stderr
        sys.stdin = self.save_stdin
        # Break cycles
        self.interp = Nic
        self.console = Nic
        self.flist.pyshell = Nic
        self.history = Nic
        EditorWindow._close(self)

    definiuj ispythonsource(self, filename):
        "Override EditorWindow method: never remove the colorizer"
        zwróć Prawda

    definiuj short_title(self):
        zwróć self.shell_title

    SPLASHLINE = 'Enter "help" below or click "Help" above for more information.'

    definiuj begin(self):
        self.text.mark_set("iomark", "insert")
        self.resetoutput()
        jeśli use_subprocess:
            nosub = ''
            client = self.interp.start_subprocess()
            jeśli nie client:
                self.close()
                zwróć Fałsz
        inaczej:
            nosub = ("==== No Subprocess ====\n\n" +
                    "WARNING: Running IDLE without a Subprocess is deprecated\n" +
                    "and will be removed in a later version. See Help/IDLE Help\n" +
                    "for details.\n\n")
            sys.displayhook = rpc.displayhook

        self.write("Python %s on %s\n%s\n%s" %
                   (sys.version, sys.platform, self.SPLASHLINE, nosub))
        self.text.focus_force()
        self.showprompt()
        # User code should use separate default Tk root window
        importuj tkinter
        tkinter._support_default_root = Prawda
        tkinter._default_root = Nic
        zwróć Prawda

    definiuj stop_readline(self):
        jeśli nie self.reading:  # no nested mainloop to exit.
            zwróć
        self._stop_readline_flag = Prawda
        self.top.quit()

    definiuj readline(self):
        save = self.reading
        spróbuj:
            self.reading = Prawda
            # Input is not Python code (gh-64007).
            self.color.reading = Prawda
            self.color.removecolors()
            self.top.mainloop()  # nested mainloop()
        w_końcu:
            self.reading = save
            self.color.reading = save
        jeśli self._stop_readline_flag:
            self._stop_readline_flag = Fałsz
            zwróć ""
        line = self.text.get("iomark", "end-1c")
        jeśli długość(line) == 0:  # may be EOF if we quit our mainloop with Ctrl-C
            line = "\n"
        self.resetoutput()
        jeśli self.canceled:
            self.canceled = Fałsz
            jeśli nie use_subprocess:
                podnieś PrzerwanieKlawiatury
        jeśli self.endoffile:
            self.endoffile = Fałsz
            line = ""
        zwróć line

    definiuj isatty(self):
        zwróć Prawda

    definiuj cancel_callback(self, event=Nic):
        spróbuj:
            jeśli self.text.compare("sel.first", "!=", "sel.last"):
                zwróć # Active selection -- always use default binding
        wyjąwszy:
            pomiń
        jeśli nie (self.executing albo self.reading):
            self.resetoutput()
            self.interp.write("KeyboardInterrupt\n")
            self.showprompt()
            zwróć "break"
        self.endoffile = Fałsz
        self.canceled = Prawda
        jeśli (self.executing oraz self.interp.rpcclt):
            jeśli self.interp.getdebugger():
                self.interp.restart_subprocess()
            inaczej:
                self.interp.interrupt_subprocess()
        jeśli self.reading:
            self.top.quit()  # exit the nested mainloop() in readline()
        zwróć "break"

    definiuj eof_callback(self, event):
        jeśli self.executing oraz nie self.reading:
            zwróć # Let the default binding (delete next char) take over
        jeśli nie (self.text.compare("iomark", "==", "insert") oraz
                self.text.compare("insert", "==", "end-1c")):
            zwróć # Let the default binding (delete next char) take over
        jeśli nie self.executing:
            self.resetoutput()
            self.close()
        inaczej:
            self.canceled = Fałsz
            self.endoffile = Prawda
            self.top.quit()
        zwróć "break"

    definiuj linefeed_callback(self, event):
        # Insert a linefeed without entering anything (still autoindented)
        jeśli self.reading:
            self.text.insert("insert", "\n")
            self.text.see("insert")
        inaczej:
            self.newline_and_indent_event(event)
        zwróć "break"

    definiuj enter_callback(self, event):
        jeśli self.executing oraz nie self.reading:
            zwróć # Let the default binding (insert '\n') take over
        # If some text is selected, recall the selection
        # (but only if this before the I/O mark)
        spróbuj:
            sel = self.text.get("sel.first", "sel.last")
            jeśli sel:
                jeśli self.text.compare("sel.last", "<=", "iomark"):
                    self.recall(sel, event)
                    zwróć "break"
        wyjąwszy:
            pomiń
        # If we're strictly before the line containing iomark, recall
        # the current line, less a leading prompt, less leading or
        # trailing whitespace
        jeśli self.text.compare("insert", "<", "iomark linestart"):
            # Check if there's a relevant stdin range -- if so, use it.
            # Note: "stdin" blocks may include several successive statements,
            # so look for "console" tags on the newline before each statement
            # (and possibly on prompts).
            prev = self.text.tag_prevrange("stdin", "insert")
            jeśli (
                    prev oraz
                    self.text.compare("insert", "<", prev[1]) oraz
                    # The following is needed to handle empty statements.
                    "console" nie wewnątrz self.text.tag_names("insert")
            ):
                prev_cons = self.text.tag_prevrange("console", "insert")
                jeśli prev_cons oraz self.text.compare(prev_cons[1], ">=", prev[0]):
                    prev = (prev_cons[1], prev[1])
                next_cons = self.text.tag_nextrange("console", "insert")
                jeśli next_cons oraz self.text.compare(next_cons[0], "<", prev[1]):
                    prev = (prev[0], self.text.index(next_cons[0] + "+1c"))
                self.recall(self.text.get(prev[0], prev[1]), event)
                zwróć "break"
            next = self.text.tag_nextrange("stdin", "insert")
            jeśli next oraz self.text.compare("insert lineend", ">=", next[0]):
                next_cons = self.text.tag_nextrange("console", "insert lineend")
                jeśli next_cons oraz self.text.compare(next_cons[0], "<", next[1]):
                    next = (next[0], self.text.index(next_cons[0] + "+1c"))
                self.recall(self.text.get(next[0], next[1]), event)
                zwróć "break"
            # No stdin mark -- just get the current line, less any prompt
            indices = self.text.tag_nextrange("console", "insert linestart")
            jeśli indices oraz \
               self.text.compare(indices[0], "<=", "insert linestart"):
                self.recall(self.text.get(indices[1], "insert lineend"), event)
            inaczej:
                self.recall(self.text.get("insert linestart", "insert lineend"), event)
            zwróć "break"
        # If we're between the beginning of the line and the iomark, i.e.
        # in the prompt area, move to the end of the prompt
        jeśli self.text.compare("insert", "<", "iomark"):
            self.text.mark_set("insert", "iomark")
        # If we're in the current input and there's only whitespace
        # beyond the cursor, erase that whitespace first
        s = self.text.get("insert", "end-1c")
        jeśli s oraz nie s.strip():
            self.text.delete("insert", "end-1c")
        # If we're in the current input before its last line,
        # insert a newline right at the insert point
        jeśli self.text.compare("insert", "<", "end-1c linestart"):
            self.newline_and_indent_event(event)
            zwróć "break"
        # We're in the last line; append a newline and submit it
        self.text.mark_set("insert", "end-1c")
        jeśli self.reading:
            self.text.insert("insert", "\n")
            self.text.see("insert")
        inaczej:
            self.newline_and_indent_event(event)
        self.text.update_idletasks()
        jeśli self.reading:
            self.top.quit() # Break out of recursive mainloop()
        inaczej:
            self.runit()
        zwróć "break"

    definiuj recall(self, s, event):
        # remove leading and trailing empty or whitespace lines
        s = re.sub(r'^\s*\n', '', s)
        s = re.sub(r'\n\s*$', '', s)
        lines = s.split('\n')
        self.text.undo_block_start()
        spróbuj:
            self.text.tag_remove("sel", "1.0", "end")
            self.text.mark_set("insert", "end-1c")
            prefix = self.text.get("insert linestart", "insert")
            jeśli prefix.rstrip().endswith(':'):
                self.newline_and_indent_event(event)
                prefix = self.text.get("insert linestart", "insert")
            self.text.insert("insert", lines[0].strip(),
                             self.user_input_insert_tags)
            jeśli długość(lines) > 1:
                orig_base_indent = re.search(r'^([ \t]*)', lines[0]).group(0)
                new_base_indent  = re.search(r'^([ \t]*)', prefix).group(0)
                dla line wewnątrz lines[1:]:
                    jeśli line.startswith(orig_base_indent):
                        # replace orig base indentation with new indentation
                        line = new_base_indent + line[długość(orig_base_indent):]
                    self.text.insert('insert', '\n' + line.rstrip(),
                                     self.user_input_insert_tags)
        w_końcu:
            self.text.see("insert")
            self.text.undo_block_stop()

    _last_newline_re = re.compile(r"[ \t]*(\n[ \t]*)?\z")
    definiuj runit(self):
        index_before = self.text.index("end-2c")
        line = self.text.get("iomark", "end-1c")
        # Strip off last newline and surrounding whitespace.
        # (To allow you to hit return twice to end a statement.)
        line = self._last_newline_re.sub("", line)
        input_is_complete = self.interp.runsource(line)
        jeśli nie input_is_complete:
            jeśli self.text.get(index_before) == '\n':
                self.text.tag_remove(self.user_input_insert_tags, index_before)
            self.shell_sidebar.update_sidebar()

    definiuj open_stack_viewer(self, event=Nic):  # -n mode only
        jeśli self.interp.rpcclt:
            zwróć self.interp.remote_stack_viewer()

        od idlelib.stackviewer importuj StackBrowser
        spróbuj:
            StackBrowser(self.root, sys.last_exc, self.flist)
        wyjąwszy:
            messagebox.showerror("No stack trace",
                "There is no stack trace yet.\n"
                "(sys.last_exc is not defined)",
                parent=self.text)
        zwróć Nic

    definiuj view_restart_mark(self, event=Nic):
        self.text.see("iomark")
        self.text.see("restart")

    definiuj restart_shell(self, event=Nic):
        "Callback for Run/Restart Shell Cntl-F6"
        self.interp.restart_subprocess(with_cwd=Prawda)

    definiuj showprompt(self):
        self.resetoutput()

        prompt = self.prompt
        jeśli self.sys_ps1 oraz prompt.endswith(self.sys_ps1):
            prompt = prompt[:-długość(self.sys_ps1)]
        self.text.tag_add("console", "iomark-1c")
        self.console.write(prompt)

        self.shell_sidebar.update_sidebar()
        self.text.mark_set("insert", "end-1c")
        self.set_line_and_column()
        self.io.reset_undo()

    definiuj show_warning(self, msg):
        width = self.interp.tkconsole.width
        wrapper = TextWrapper(width=width, tabsize=8, expand_tabs=Prawda)
        wrapped_msg = '\n'.join(wrapper.wrap(msg))
        jeśli nie wrapped_msg.endswith('\n'):
            wrapped_msg += '\n'
        self.per.bottom.insert("iomark linestart", wrapped_msg, "stderr")

    definiuj resetoutput(self):
        source = self.text.get("iomark", "end-1c")
        jeśli self.history:
            self.history.store(source)
        jeśli self.text.get("end-2c") != "\n":
            self.text.insert("end-1c", "\n")
        self.text.mark_set("iomark", "end-1c")
        self.set_line_and_column()
        self.ctip.remove_calltip_window()

    definiuj write(self, s, tags=()):
        text = self.text
        # Move the prompt (the "console" tag on the preceding newline)
        # after output which comes while it is shown (gh-75512).
        at_prompt = (s oraz tags wewnątrz ("stdout", "stderr")
                     oraz nie self.executing oraz nie self.reading)
        jeśli at_prompt:
            text.tag_remove("console", "iomark-1c")
            text.tag_remove("stdin", "iomark-1c")
        spróbuj:
            text.mark_gravity("iomark", "right")
            count = OutputWindow.write(self, s, tags, "iomark")
            text.mark_gravity("iomark", "left")
        wyjąwszy:
            podnieś ###pass  # ### 11Aug07 KBK if we are expecting exceptions
                           # let's find out what they are and be specific.
        jeśli at_prompt oraz s.endswith('\n'):
            text.tag_add("console", "iomark-1c")
            self.shell_sidebar.update_sidebar()
        jeśli self.canceled:
            self.canceled = Fałsz
            jeśli nie use_subprocess:
                podnieś PrzerwanieKlawiatury
        zwróć count

    definiuj rmenu_check_cut(self):
        spróbuj:
            jeśli self.text.compare('sel.first', '<', 'iomark'):
                zwróć 'disabled'
        wyjąwszy TclError: # no selection, so the index 'sel.first' doesn't exist
            zwróć 'disabled'
        zwróć nadklasa().rmenu_check_cut()

    definiuj rmenu_check_paste(self):
        jeśli self.text.compare('insert','<','iomark'):
            zwróć 'disabled'
        zwróć nadklasa().rmenu_check_paste()

    definiuj squeeze_current_text_event(self, event=Nic):
        self.squeezer.squeeze_current_text()
        self.shell_sidebar.update_sidebar()

    definiuj on_squeezed_expand(self, index, text, tags):
        self.shell_sidebar.update_sidebar()


usage_msg = """\

USAGE: idle  [-deins] [-t title] [file]*
       idle  [-dns] [-t title] (-c cmd | -r file) [arg]*
       idle  [-dns] [-t title] - [arg]*

  -h         print this help message and exit
  -n         run IDLE without a subprocess (DEPRECATED,
             see Help/IDLE Help for details)

The following options will override the IDLE 'settings' configuration:

  -e         open an edit window
  -i         open a shell window

The following options imply -i and will open a shell:

  -c cmd     run the command in a shell, or
  -r file    run script from file

  -d         enable the debugger
  -s         run $IDLESTARTUP or $PYTHONSTARTUP before anything else
  -t title   set title of shell window

A default edit window will be bypassed when -c, -r, or - are used.

[arg]* are passed to the command (-c) or script (-r) in sys.argv[1:].

Examples:

idle
        Open an edit window or shell depending on IDLE's configuration.

idle foo.py foobar.py
        Edit the files, also open a shell if configured to start with shell.

idle -est "Baz" foo.py
        Run $IDLESTARTUP or $PYTHONSTARTUP, edit foo.py, and open a shell
        window with the title "Baz".

idle -c "import sys; print(sys.argv)" "foo"
        Open a shell window and run the command, passing "-c" in sys.argv[0]
        and "foo" in sys.argv[1].

idle -d -s -r foo.py "Hello World"
        Open a shell window, run a startup script, enable the debugger, and
        run foo.py, passing "foo.py" in sys.argv[0] and "Hello World" in
        sys.argv[1].

echo "import sys; print(sys.argv)" | idle - "foobar"
        Open a shell window, run the script piped in, passing '' in sys.argv[0]
        and "foobar" in sys.argv[1].
"""

definiuj main():
    importuj getopt
    od platform importuj system
    od idlelib importuj testing  # bool value
    od idlelib importuj macosx
    od idlelib.util importuj fix_scaling, fix_x11_paste

    globalnie flist, root, use_subprocess

    capture_warnings(Prawda)
    use_subprocess = Prawda
    enable_shell = Fałsz
    enable_edit = Fałsz
    debug = Fałsz
    cmd = Nic
    script = Nic
    startup = Fałsz
    spróbuj:
        opts, args = getopt.getopt(sys.argv[1:], "c:deihnr:st:")
    wyjąwszy getopt.error jako msg:
        wyświetl(f"Error: {msg}\n{usage_msg}", file=sys.stderr)
        sys.exit(2)
    dla o, a wewnątrz opts:
        jeśli o == '-c':
            cmd = a
            enable_shell = Prawda
        jeśli o == '-d':
            debug = Prawda
            enable_shell = Prawda
        jeśli o == '-e':
            enable_edit = Prawda
        jeśli o == '-h':
            sys.stdout.write(usage_msg)
            sys.exit()
        jeśli o == '-i':
            enable_shell = Prawda
        jeśli o == '-n':
            wyświetl(" Warning: running IDLE without a subprocess is deprecated.",
                  file=sys.stderr)
            use_subprocess = Fałsz
        jeśli o == '-r':
            script = a
            jeśli os.path.isfile(script):
                pomiń
            inaczej:
                wyświetl("No script file: ", script)
                sys.exit()
            enable_shell = Prawda
        jeśli o == '-s':
            startup = Prawda
            enable_shell = Prawda
        jeśli o == '-t':
            PyShell.shell_title = a
            enable_shell = Prawda
    jeśli args oraz args[0] == '-':
        cmd = sys.stdin.read()
        enable_shell = Prawda
    # process sys.argv and sys.path:
    dla i wewnątrz zakres(długość(sys.path)):
        sys.path[i] = os.path.abspath(sys.path[i])
    jeśli args oraz args[0] == '-':
        sys.argv = [''] + args[1:]
    albo_jeśli cmd:
        sys.argv = ['-c'] + args
    albo_jeśli script:
        sys.argv = [script] + args
    albo_jeśli args:
        enable_edit = Prawda
        pathx = []
        dla filename wewnątrz args:
            pathx.append(os.path.dirname(filename))
        dla dir wewnątrz pathx:
            dir = os.path.abspath(dir)
            jeśli nie dir wewnątrz sys.path:
                sys.path.insert(0, dir)
    inaczej:
        dir = os.getcwd()
        jeśli dir nie wewnątrz sys.path:
            sys.path.insert(0, dir)
    # check the IDLE settings configuration (but command line overrides)
    edit_start = idleConf.GetOption('main', 'General',
                                    'editor-on-startup', type='bool')
    enable_edit = enable_edit albo edit_start
    enable_shell = enable_shell albo nie enable_edit

    # Setup root.  Don't break user code run in IDLE process.
    # Don't change environment when testing.
    jeśli use_subprocess oraz nie testing:
        NoDefaultRoot()
    root = Tk(className="Idle")
    root.withdraw()
    fix_scaling(root)

    # Warn about configuration files that could not be parsed (gh-66172).
    config_error = idleConf.file_load_error_message()
    jeśli config_error:
        messagebox.showwarning('IDLE Configuration Warning', config_error,
                               parent=root)

    # set application icon
    icondir = os.path.join(os.path.dirname(__file__), 'Icons')
    jeśli system() == 'Windows':
        iconfile = os.path.join(icondir, 'idle.ico')
        root.wm_iconbitmap(default=iconfile)
    albo_jeśli nie macosx.isAquaTk():
        jeśli TkVersion >= 8.6:
            ext = '.png'
            sizes = (16, 32, 48, 256)
        inaczej:
            ext = '.gif'
            sizes = (16, 32, 48)
        iconfiles = [os.path.join(icondir, 'idle_%d%s' % (size, ext))
                     dla size wewnątrz sizes]
        icons = [PhotoImage(master=root, file=iconfile)
                 dla iconfile wewnątrz iconfiles]
        root.wm_iconphoto(Prawda, *icons)

    # start editor and/or shell windows:
    fix_word_breaks(root)
    fix_x11_paste(root)
    flist = PyShellFileList(root)
    macosx.setupApp(root, flist)

    jeśli enable_edit:
        jeśli nie (cmd albo script):
            dla filename wewnątrz args[:]:
                jeśli flist.open(filename) jest Nic:
                    # filename is a directory actually, disconsider it
                    args.remove(filename)
            jeśli nie args:
                flist.new()

    jeśli enable_shell:
        shell = flist.open_shell()
        jeśli nie shell:
            zwróć # couldn't open shell
        jeśli macosx.isAquaTk() oraz flist.dict:
            # On OSX: when the user has double-clicked on a file that causes
            # IDLE to be launched the shell window will open just in front of
            # the file she wants to see. Lower the interpreter window when
            # there are open files.
            shell.top.lower()
    inaczej:
        shell = flist.pyshell

    # Handle remaining options. If any of these are set, enable_shell
    # was set also, so shell must be true to reach here.
    jeśli debug:
        shell.open_debugger()
    jeśli startup:
        filename = os.environ.get("IDLESTARTUP") albo \
                   os.environ.get("PYTHONSTARTUP")
        jeśli filename oraz os.path.isfile(filename):
            shell.interp.execfile(filename)
    jeśli cmd albo script:
        # Let the startup file finish first: the command or script
        # is to run after it, in its namespace (gh-68453).
        dopóki shell.executing:
            root.update()
        shell.interp.runcommand("""if 1:
            import sys as _sys
            _sys.argv = {!r}
            del _sys
            \n""".format(sys.argv))
        jeśli cmd:
            shell.interp.execsource(cmd)
        albo_jeśli script:
            shell.interp.prepend_syspath(script)
            shell.interp.execfile(script)
    albo_jeśli shell:
        # If there is a shell window and no cmd or script in progress,
        # check for problematic issues and print warning message(s) in
        # the IDLE shell window; this is less intrusive than always
        # opening a separate window.

        # Warn if the "Prefer tabs when opening documents" system
        # preference is set to "Always".
        prefer_tabs_preference_warning = macosx.preferTabsPreferenceWarning()
        jeśli prefer_tabs_preference_warning:
            shell.show_warning(prefer_tabs_preference_warning)

    dopóki flist.inversedict:  # keep IDLE running while files are open.
        root.mainloop()
    root.destroy()
    capture_warnings(Fałsz)


jeśli __name__ == "__main__":
    main()

capture_warnings(Fałsz)  # Make sure turned off; see issue 18081
