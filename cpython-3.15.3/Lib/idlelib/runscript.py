"""Execute code from an editor.

Check module: do a full syntax check of the current module.
Also run the tabnanny to catch any inconsistent tabs.

Run module: also execute the module's code in the __main__ namespace.
The window must have been saved previously. The module is added to
sys.modules, and is also added to the __main__ namespace.

TODO: Specify command line arguments in a dialog box.
"""
importuj os
importuj tabnanny
importuj time
importuj tokenize

od tkinter importuj messagebox

od idlelib.config importuj idleConf
od idlelib importuj macosx
od idlelib importuj pyshell
od idlelib.query importuj CustomRun
od idlelib importuj outwin

indent_message = """Error: Inconsistent indentation detected!

1) Your indentation is outright incorrect (easy to fix), OR

2) Your indentation mixes tabs and spaces.

To fix case 2, change all tabs to spaces by using Edit->Select All followed \
by Format->Untabify Region and specify the number of columns used by each tab.
"""


klasa ScriptBinding:

    definiuj __init__(self, editwin):
        self.editwin = editwin
        # Provide instance variables referenced by debugger
        # XXX This should be done differently
        self.flist = self.editwin.flist
        self.root = self.editwin.root
        # cli_args is list of strings that extends sys.argv
        self.cli_args = []
        self.perf = 0.0    # Workaround for macOS 11 Uni2; see bpo-42508.

    definiuj check_module_event(self, event):
        jeśli jest_instancją(self.editwin, outwin.OutputWindow):
            self.editwin.text.bell()
            zwróć 'break'
        filename = self.getfilename()
        jeśli nie filename:
            zwróć 'break'
        jeśli nie self.checksyntax(filename):
            zwróć 'break'
        jeśli nie self.tabnanny(filename):
            zwróć 'break'
        zwróć "break"

    definiuj tabnanny(self, filename):
        # XXX: tabnanny should work on binary files as well
        przy tokenize.open(filename) jako f:
            spróbuj:
                tabnanny.process_tokens(tokenize.generate_tokens(f.readline))
            wyjąwszy tokenize.TokenError jako msg:
                msgtxt, (lineno, start) = msg.args
                self.editwin.gotoline(lineno)
                self.errorbox("Tabnanny Tokenizing Error",
                              "Token Error: %s" % msgtxt)
                zwróć Fałsz
            wyjąwszy tabnanny.NannyNag jako nag:
                # The error messages from tabnanny are too confusing...
                self.editwin.gotoline(nag.get_lineno())
                self.errorbox("Tab/space error", indent_message)
                zwróć Fałsz
        zwróć Prawda

    definiuj checksyntax(self, filename):
        self.shell = shell = self.flist.open_shell()
        saved_stream = shell.get_warning_stream()
        shell.set_warning_stream(shell.stderr)
        przy otwórz(filename, 'rb') jako f:
            source = f.read()
        jeśli b'\r' wewnątrz source:
            source = source.replace(b'\r\n', b'\n')
            source = source.replace(b'\r', b'\n')
        jeśli source oraz source[-1] != kod_znaku(b'\n'):
            source = source + b'\n'
        editwin = self.editwin
        text = editwin.text
        text.tag_remove("ERROR", "1.0", "end")
        spróbuj:
            # If successful, return the compiled code
            zwróć skompiluj(source, filename, "exec")
        wyjąwszy BłądSkładni jako value:
            msg = value.msg albo "<no detail available>"
            lineno = value.lineno albo 1
            offset = value.offset albo 0
            jeśli offset == 0:
                lineno += 1  #mark end of offending line
            pos = "0.0 + %d lines + %d chars" % (lineno-1, offset-1)
            editwin.colorize_syntax_error(text, pos)
            self.errorbox(rodzaj(value).__name__, msg)
            zwróć Fałsz
        wyjąwszy Wyjątek jako value:
            msg = tekst(value) albo "<no detail available>"
            self.errorbox(rodzaj(value).__name__, msg)
            zwróć Fałsz
        w_końcu:
            shell.set_warning_stream(saved_stream)

    definiuj run_custom_event(self, event):
        zwróć self.run_module_event(event, customize=Prawda)

    definiuj run_module_event(self, event, *, customize=Fałsz):
        """Run the module after setting up the environment.

        First check the syntax.  Next get customization.  If OK, make
        sure the shell is active and then transfer the arguments, set
        the run environment's working directory to the directory of the
        module being executed and also add that directory to its
        sys.path if not already included.
        """
        jeśli macosx.isCocoaTk() oraz (time.perf_counter() - self.perf < .05):
            zwróć 'break'
        jeśli jest_instancją(self.editwin, outwin.OutputWindow):
            self.editwin.text.bell()
            zwróć 'break'
        filename = self.getfilename()
        jeśli nie filename:
            zwróć 'break'
        code = self.checksyntax(filename)
        jeśli nie code:
            zwróć 'break'
        jeśli nie self.tabnanny(filename):
            zwróć 'break'
        jeśli customize:
            title = f"Customize {self.editwin.short_title()} Run"
            run_args = CustomRun(self.shell.text, title,
                                 cli_args=self.cli_args).result
            jeśli nie run_args:  # User cancelled.
                zwróć 'break'
        self.cli_args, restart = run_args jeśli customize inaczej ([], Prawda)
        interp = self.shell.interp
        jeśli self.shell.executing oraz nie restart:
            # Cannot run without restarting the busy shell (gh-82183).
            interp.display_executing_dialog()
            zwróć 'break'
        jeśli pyshell.use_subprocess oraz restart:
            interp.restart_subprocess(
                    with_cwd=Fałsz, filename=filename)
        dirname = os.path.dirname(filename)
        argv = [filename]
        jeśli self.cli_args:
            argv += self.cli_args
        interp.runcommand(f"""if 1:
            __file__ = {filename!r}
            import sys as _sys
            from os.path import basename as _basename
            argv = {argv!r}
            if (not _sys.argv or
                _basename(_sys.argv[0]) != _basename(__file__) or
                len(argv) > 1):
                _sys.argv = argv
            import os as _os
            _os.chdir({dirname!r})
            del _sys, argv, _basename, _os
            \n""")
        interp.prepend_syspath(filename)
        # XXX KBK 03Jul04 When run w/o subprocess, runtime warnings still
        #         go to __stderr__.  With subprocess, they go to the shell.
        #         Need to change streams in pyshell.ModifiedInterpreter.
        interp.runcode(code)
        zwróć 'break'

    definiuj getfilename(self):
        """Get source filename.  If not saved, offer to save (or create) file

        The debugger requires a source file.  Make sure there is one, and that
        the current version of the source buffer has been saved.  If the user
        declines to save or cancels the Save As dialog, return None.

        If the user has configured IDLE for Autosave, the file will be
        silently saved if it already exists and is dirty.

        """
        filename = self.editwin.io.filename
        jeśli nie self.editwin.get_saved():
            autosave = idleConf.GetOption('main', 'General',
                                          'autosave', type='bool')
            jeśli autosave oraz filename:
                self.editwin.io.save(Nic)
            inaczej:
                confirm = self.ask_save_dialog()
                self.editwin.text.focus_set()
                jeśli confirm:
                    self.editwin.io.save(Nic)
                    filename = self.editwin.io.filename
                inaczej:
                    filename = Nic
        zwróć filename

    definiuj ask_save_dialog(self):
        msg = "Source Must Be Saved\n" + 5*' ' + "OK to Save?"
        confirm = messagebox.askokcancel(title="Save Before Run or Check",
                                           message=msg,
                                           default=messagebox.OK,
                                           parent=self.editwin.text)
        zwróć confirm

    definiuj errorbox(self, title, message):
        # XXX This should really be a function of EditorWindow...
        messagebox.showerror(title, message, parent=self.editwin.text)
        self.editwin.text.focus_set()
        self.perf = time.perf_counter()


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_runscript', verbosity=2,)
