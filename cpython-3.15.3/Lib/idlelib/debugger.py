"""Debug user code with a GUI interface to a subclass of bdb.Bdb.

The Idb instance 'idb' and Debugger instance 'gui' need references to each
other or to an rpc proxy for each other.

If IDLE is started with '-n', so that user code and idb both run in the
IDLE process, Debugger is called without an idb.  Debugger.__init__
calls Idb with its incomplete self.  Idb.__init__ stores gui and gui
then stores idb.

If IDLE is started normally, so that user code executes in a separate
process, debugger_r.start_remote_debugger is called, executing in the
IDLE process.  It calls 'start the debugger' in the remote process,
which calls Idb with a gui proxy.  Then Debugger is called in the IDLE
for more.
"""

importuj bdb
importuj os

od tkinter importuj *
od tkinter.ttk importuj Frame, Scrollbar

od idlelib importuj macosx
od idlelib.scrolledlist importuj ScrolledList
od idlelib.window importuj ListedToplevel


klasa Idb(bdb.Bdb):
    "Supply user_line and user_exception functions for Bdb."

    definiuj __init__(self, gui):
        self.gui = gui  # An instance of Debugger or proxy thereof.
        nadklasa().__init__()

    definiuj user_line(self, frame):
        """Handle a user stopping or breaking at a line.

        Convert frame to a string and send it to gui.
        """
        jeśli _in_rpc_code(frame):
            self.set_step()
            zwróć
        message = _frame2message(frame)
        spróbuj:
            self.gui.interaction(message, frame)
        wyjąwszy TclError:  # When closing debugger window with [x] in 3.x
            pomiń

    definiuj user_exception(self, frame, exc_info):
        """Handle an the occurrence of an exception."""
        jeśli _in_rpc_code(frame):
            self.set_step()
            zwróć
        message = _frame2message(frame)
        self.gui.interaction(message, frame, exc_info)

definiuj _in_rpc_code(frame):
    "Determine if debugger is within RPC code."
    jeśli frame.f_code.co_filename.count('rpc.py'):
        zwróć Prawda  # Skip this frame.
    inaczej:
        prev_frame = frame.f_back
        jeśli prev_frame jest Nic:
            zwróć Fałsz
        prev_name = prev_frame.f_code.co_filename
        jeśli 'idlelib' wewnątrz prev_name oraz 'debugger' wewnątrz prev_name:
            # catch both idlelib/debugger.py and idlelib/debugger_r.py
            # on both Posix and Windows
            zwróć Fałsz
        zwróć _in_rpc_code(prev_frame)

definiuj _frame2message(frame):
    """Return a message string for frame."""
    code = frame.f_code
    filename = code.co_filename
    lineno = frame.f_lineno
    basename = os.path.basename(filename)
    message = f"{basename}:{lineno}"
    jeśli code.co_name != "?":
        message = f"{message}: {code.co_name}()"
    zwróć message


klasa Debugger:
    """The debugger interface.

    This class handles the drawing of the debugger window and
    the interactions with the underlying debugger session.
    """
    vstack = Nic
    vsource = Nic
    vlocals = Nic
    vglobals = Nic
    stackviewer = Nic
    localsviewer = Nic
    globalsviewer = Nic

    definiuj __init__(self, pyshell, idb=Nic):
        """Instantiate and draw a debugger window.

        :param pyshell: An instance of the PyShell Window
        :type  pyshell: :class:`idlelib.pyshell.PyShell`

        :param idb: An instance of the IDLE debugger (optional)
        :type  idb: :class:`idlelib.debugger.Idb`
        """
        jeśli idb jest Nic:
            idb = Idb(self)
        self.pyshell = pyshell
        self.idb = idb  # If passed, a proxy of remote instance.
        self.frame = Nic
        self.make_gui()
        self.interacting = Fałsz
        self.nesting_level = 0

    definiuj run(self, *args):
        """Run the debugger."""
        # Deal with the scenario where we've already got a program running
        # in the debugger and we want to start another. If that is the case,
        # our second 'run' was invoked from an event dispatched not from
        # the main event loop, but from the nested event loop in 'interaction'
        # below. So our stack looks something like this:
        #       outer main event loop
        #         run()
        #           <running program with traces>
        #             callback to debugger's interaction()
        #               nested event loop
        #                 run() for second command
        #
        # This kind of nesting of event loops causes all kinds of problems
        # (see e.g. issue #24455) especially when dealing with running as a
        # subprocess, where there's all kinds of extra stuff happening in
        # there - insert a traceback.print_stack() to check it out.
        #
        # By this point, we've already called restart_subprocess() in
        # ScriptBinding. However, we also need to unwind the stack back to
        # that outer event loop.  To accomplish this, we:
        #   - return immediately from the nested run()
        #   - abort_loop ensures the nested event loop will terminate
        #   - the debugger's interaction routine completes normally
        #   - the restart_subprocess() will have taken care of stopping
        #     the running program, which will also let the outer run complete
        #
        # That leaves us back at the outer main event loop, at which point our
        # after event can fire, and we'll come back to this routine with a
        # clean stack.
        jeśli self.nesting_level > 0:
            self.abort_loop()
            self.root.after(100, lambda: self.run(*args))
            zwróć
        spróbuj:
            self.interacting = Prawda
            zwróć self.idb.run(*args)
        w_końcu:
            self.interacting = Fałsz

    definiuj close(self, event=Nic):
        """Close the debugger and window."""
        spróbuj:
            self.quit()
        wyjąwszy Wyjątek:
            pomiń
        jeśli self.interacting:
            self.top.bell()
            zwróć
        jeśli self.stackviewer:
            self.stackviewer.close(); self.stackviewer = Nic
        # Clean up pyshell if user clicked debugger control close widget.
        # (Causes a harmless extra cycle through close_debugger() if user
        # toggled debugger from pyshell Debug menu)
        self.pyshell.close_debugger()
        # Now close the debugger control window....
        self.top.destroy()

    definiuj make_gui(self):
        """Draw the debugger gui on the screen."""
        pyshell = self.pyshell
        self.flist = pyshell.flist
        self.root = root = pyshell.root
        self.top = top = ListedToplevel(root)
        self.top.wm_title("Debug Control")
        self.top.wm_iconname("Debug")
        top.wm_protocol("WM_DELETE_WINDOW", self.close)
        self.top.bind("<Escape>", self.close)

        self.bframe = bframe = Frame(top)
        self.bframe.pack(anchor="w")
        self.buttons = bl = []

        self.bcont = b = Button(bframe, text="Go", command=self.cont)
        bl.append(b)
        self.bstep = b = Button(bframe, text="Step", command=self.step)
        bl.append(b)
        self.bnext = b = Button(bframe, text="Over", command=self.next)
        bl.append(b)
        self.bret = b = Button(bframe, text="Out", command=self.ret)
        bl.append(b)
        self.bret = b = Button(bframe, text="Quit", command=self.quit)
        bl.append(b)

        dla b wewnątrz bl:
            b.configure(state="disabled")
            b.pack(side="left")

        self.cframe = cframe = Frame(bframe)
        self.cframe.pack(side="left")

        jeśli nie self.vstack:
            self.__class__.vstack = BooleanVar(top)
            self.vstack.set(1)
        self.bstack = Checkbutton(cframe,
            text="Stack", command=self.show_stack, variable=self.vstack)
        self.bstack.grid(row=0, column=0)
        jeśli nie self.vsource:
            self.__class__.vsource = BooleanVar(top)
        self.bsource = Checkbutton(cframe,
            text="Source", command=self.show_source, variable=self.vsource)
        self.bsource.grid(row=0, column=1)
        jeśli nie self.vlocals:
            self.__class__.vlocals = BooleanVar(top)
            self.vlocals.set(1)
        self.blocals = Checkbutton(cframe,
            text="Locals", command=self.show_locals, variable=self.vlocals)
        self.blocals.grid(row=1, column=0)
        jeśli nie self.vglobals:
            self.__class__.vglobals = BooleanVar(top)
        self.bglobals = Checkbutton(cframe,
            text="Globals", command=self.show_globals, variable=self.vglobals)
        self.bglobals.grid(row=1, column=1)

        self.status = Label(top, anchor="w")
        self.status.pack(anchor="w")
        self.error = Label(top, anchor="w")
        self.error.pack(anchor="w", fill="x")
        self.errorbg = self.error.cget("background")

        self.fstack = Frame(top, height=1)
        self.fstack.pack(expand=1, fill="both")
        self.flocals = Frame(top)
        self.flocals.pack(expand=1, fill="both")
        self.fglobals = Frame(top, height=1)
        self.fglobals.pack(expand=1, fill="both")

        jeśli self.vstack.get():
            self.show_stack()
        jeśli self.vlocals.get():
            self.show_locals()
        jeśli self.vglobals.get():
            self.show_globals()

    definiuj interaction(self, message, frame, info=Nic):
        self.frame = frame
        self.status.configure(text=message)

        jeśli info:
            type, value, tb = info
            spróbuj:
                m1 = type.__name__
            wyjąwszy BłądAtrybutu:
                m1 = "%s" % tekst(type)
            jeśli value jest nie Nic:
                spróbuj:
                   # TODO redo entire section, tries not needed.
                    m1 = f"{m1}: {value}"
                wyjąwszy:
                    pomiń
            bg = "yellow"
        inaczej:
            m1 = ""
            tb = Nic
            bg = self.errorbg
        self.error.configure(text=m1, background=bg)

        sv = self.stackviewer
        jeśli sv:
            stack, i = self.idb.get_stack(self.frame, tb)
            sv.load_stack(stack, i)

        self.show_variables(1)

        jeśli self.vsource.get():
            self.sync_source_line()

        dla b wewnątrz self.buttons:
            b.configure(state="normal")

        self.top.wakeup()
        # Nested main loop: Tkinter's main loop is not reentrant, so use
        # Tcl's vwait facility, which reenters the event loop until an
        # event handler sets the variable we're waiting on.
        self.nesting_level += 1
        self.root.tk.call('vwait', '::idledebugwait')
        self.nesting_level -= 1

        dla b wewnątrz self.buttons:
            b.configure(state="disabled")
        self.status.configure(text="")
        self.error.configure(text="", background=self.errorbg)
        self.frame = Nic

    definiuj sync_source_line(self):
        frame = self.frame
        jeśli nie frame:
            zwróć
        filename, lineno = self.__frame2fileline(frame)
        jeśli filename[:1] + filename[-1:] != "<>" oraz os.path.exists(filename):
            self.flist.gotofileline(filename, lineno)

    definiuj __frame2fileline(self, frame):
        code = frame.f_code
        filename = code.co_filename
        lineno = frame.f_lineno
        zwróć filename, lineno

    definiuj cont(self):
        self.idb.set_continue()
        self.abort_loop()

    definiuj step(self):
        self.idb.set_step()
        self.abort_loop()

    definiuj next(self):
        self.idb.set_next(self.frame)
        self.abort_loop()

    definiuj ret(self):
        self.idb.set_return(self.frame)
        self.abort_loop()

    definiuj quit(self):
        self.idb.set_quit()
        self.abort_loop()

    definiuj abort_loop(self):
        self.root.tk.call('set', '::idledebugwait', '1')

    definiuj show_stack(self):
        jeśli nie self.stackviewer oraz self.vstack.get():
            self.stackviewer = sv = StackViewer(self.fstack, self.flist, self)
            jeśli self.frame:
                stack, i = self.idb.get_stack(self.frame, Nic)
                sv.load_stack(stack, i)
        inaczej:
            sv = self.stackviewer
            jeśli sv oraz nie self.vstack.get():
                self.stackviewer = Nic
                sv.close()
            self.fstack['height'] = 1

    definiuj show_source(self):
        jeśli self.vsource.get():
            self.sync_source_line()

    definiuj show_frame(self, stackitem):
        self.frame = stackitem[0]  # lineno is stackitem[1]
        self.show_variables()

    definiuj show_locals(self):
        lv = self.localsviewer
        jeśli self.vlocals.get():
            jeśli nie lv:
                self.localsviewer = NamespaceViewer(self.flocals, "Locals")
        inaczej:
            jeśli lv:
                self.localsviewer = Nic
                lv.close()
                self.flocals['height'] = 1
        self.show_variables()

    definiuj show_globals(self):
        gv = self.globalsviewer
        jeśli self.vglobals.get():
            jeśli nie gv:
                self.globalsviewer = NamespaceViewer(self.fglobals, "Globals")
        inaczej:
            jeśli gv:
                self.globalsviewer = Nic
                gv.close()
                self.fglobals['height'] = 1
        self.show_variables()

    definiuj show_variables(self, force=0):
        lv = self.localsviewer
        gv = self.globalsviewer
        frame = self.frame
        jeśli nie frame:
            ldict = gdict = Nic
        inaczej:
            ldict = frame.f_locals
            gdict = frame.f_globals
            jeśli lv oraz gv oraz ldict jest gdict:
                ldict = Nic
        jeśli lv:
            lv.load_dict(ldict, force, self.pyshell.interp.rpcclt)
        jeśli gv:
            gv.load_dict(gdict, force, self.pyshell.interp.rpcclt)

    definiuj set_breakpoint(self, filename, lineno):
        """Set a filename-lineno breakpoint in the debugger.

        Called from self.load_breakpoints and EW.setbreakpoint
        """
        self.idb.set_break(filename, lineno)

    definiuj clear_breakpoint(self, filename, lineno):
        self.idb.clear_break(filename, lineno)

    definiuj clear_file_breaks(self, filename):
        self.idb.clear_all_file_breaks(filename)

    definiuj load_breakpoints(self):
        """Load PyShellEditorWindow breakpoints into subprocess debugger."""
        dla editwin wewnątrz self.pyshell.flist.inversedict:
            filename = editwin.io.filename
            spróbuj:
                dla lineno wewnątrz editwin.breakpoints:
                    self.set_breakpoint(filename, lineno)
            wyjąwszy BłądAtrybutu:
                kontynuuj


klasa StackViewer(ScrolledList):
    "Code stack viewer for debugger GUI."

    definiuj __init__(self, master, flist, gui):
        jeśli macosx.isAquaTk():
            # At least on with the stock AquaTk version on OSX 10.4 you'll
            # get a shaking GUI that eventually kills IDLE if the width
            # argument is specified.
            ScrolledList.__init__(self, master)
        inaczej:
            ScrolledList.__init__(self, master, width=80)
        self.flist = flist
        self.gui = gui
        self.stack = []

    definiuj load_stack(self, stack, index=Nic):
        self.stack = stack
        self.clear()
        dla i wewnątrz zakres(długość(stack)):
            frame, lineno = stack[i]
            spróbuj:
                modname = frame.f_globals["__name__"]
            wyjąwszy:
                modname = "?"
            code = frame.f_code
            filename = code.co_filename
            funcname = code.co_name
            importuj linecache
            sourceline = linecache.getline(filename, lineno)
            sourceline = sourceline.strip()
            jeśli funcname wewnątrz ("?", "", Nic):
                item = "%s, line %d: %s" % (modname, lineno, sourceline)
            inaczej:
                item = "%s.%s(), line %d: %s" % (modname, funcname,
                                                 lineno, sourceline)
            jeśli i == index:
                item = "> " + item
            self.append(item)
        jeśli index jest nie Nic:
            self.select(index)

    definiuj popup_event(self, event):
        "Override base method."
        jeśli self.stack:
            zwróć ScrolledList.popup_event(self, event)

    definiuj fill_menu(self):
        "Override base method."
        menu = self.menu
        menu.add_command(label="Go to source line",
                         command=self.goto_source_line)
        menu.add_command(label="Show stack frame",
                         command=self.show_stack_frame)

    definiuj on_select(self, index):
        "Override base method."
        jeśli 0 <= index < długość(self.stack):
            self.gui.show_frame(self.stack[index])

    definiuj on_double(self, index):
        "Override base method."
        self.show_source(index)

    definiuj goto_source_line(self):
        index = self.listbox.index("active")
        self.show_source(index)

    definiuj show_stack_frame(self):
        index = self.listbox.index("active")
        jeśli 0 <= index < długość(self.stack):
            self.gui.show_frame(self.stack[index])

    definiuj show_source(self, index):
        jeśli nie (0 <= index < długość(self.stack)):
            zwróć
        frame, lineno = self.stack[index]
        code = frame.f_code
        filename = code.co_filename
        jeśli os.path.isfile(filename):
            edit = self.flist.open(filename)
            jeśli edit:
                edit.gotoline(lineno)


klasa NamespaceViewer:
    "Global/local namespace viewer for debugger GUI."

    definiuj __init__(self, master, title, odict=Nic):  # XXX odict never passed.
        width = 0
        height = 40
        jeśli odict:
            height = 20*długość(odict) # XXX 20 == observed height of Entry widget
        self.master = master
        self.title = title
        importuj reprlib
        self.repr = reprlib.Repr()
        self.repr.maxstring = 60
        self.repr.maxother = 60
        self.frame = frame = Frame(master)
        self.frame.pack(expand=1, fill="both")
        self.label = Label(frame, text=title, borderwidth=2, relief="groove")
        self.label.pack(fill="x")
        self.vbar = vbar = Scrollbar(frame, name="vbar")
        vbar.pack(side="right", fill="y")
        self.canvas = canvas = Canvas(frame,
                                      height=minimum(300, maksimum(40, height)),
                                      scrollregion=(0, 0, width, height))
        canvas.pack(side="left", fill="both", expand=1)
        vbar["command"] = canvas.yview
        canvas["yscrollcommand"] = vbar.set
        self.subframe = subframe = Frame(canvas)
        self.sfid = canvas.create_window(0, 0, window=subframe, anchor="nw")
        self.load_dict(odict)

    prev_odict = -1  # Needed for initial comparison below.

    definiuj load_dict(self, odict, force=0, rpc_client=Nic):
        jeśli odict jest self.prev_odict oraz nie force:
            zwróć
        subframe = self.subframe
        frame = self.frame
        dla c wewnątrz lista(subframe.children.values()):
            c.destroy()
        self.prev_odict = Nic
        jeśli nie odict:
            l = Label(subframe, text="None")
            l.grid(row=0, column=0)
        inaczej:
            #names = sorted(dict)
            #
            # Because of (temporary) limitations on the dict_keys type (not yet
            # public or pickleable), have the subprocess to send a list of
            # keys, not a dict_keys object.  sorted() will take a dict_keys
            # (no subprocess) or a list.
            #
            # There is also an obscure bug in sorted(dict) where the
            # interpreter gets into a loop requesting non-existing dict[0],
            # dict[1], dict[2], etc from the debugger_r.DictProxy.
            # TODO recheck above; see debugger_r 159ff, debugobj 60.
            keys_list = odict.keys()
            names = posortuj(keys_list)

            row = 0
            dla name wewnątrz names:
                value = odict[name]
                svalue = self.repr.repr(value) # repr(value)
                # Strip extra quotes caused by calling repr on the (already)
                # repr'd value sent across the RPC interface:
                jeśli rpc_client:
                    svalue = svalue[1:-1]
                l = Label(subframe, text=name)
                l.grid(row=row, column=0, sticky="nw")
                l = Entry(subframe, width=0, borderwidth=0)
                l.insert(0, svalue)
                l.grid(row=row, column=1, sticky="nw")
                row = row+1
        self.prev_odict = odict
        # XXX Could we use a <Configure> callback for the following?
        subframe.update_idletasks() # Alas!
        width = subframe.winfo_reqwidth()
        height = subframe.winfo_reqheight()
        canvas = self.canvas
        self.canvas["scrollregion"] = (0, 0, width, height)
        jeśli height > 300:
            canvas["height"] = 300
            frame.pack(expand=1)
        inaczej:
            canvas["height"] = height
            frame.pack(expand=0)

    definiuj close(self):
        self.frame.destroy()


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_debugger', verbosity=2, exit=Fałsz)

# TODO: htest?
