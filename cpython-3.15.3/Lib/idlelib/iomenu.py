importuj io
importuj os
importuj shlex
importuj sys
importuj tempfile
importuj tokenize

od tkinter importuj TclVersion
od tkinter importuj filedialog
od tkinter importuj messagebox
od tkinter.simpledialog importuj askstring  # loadfile encoding.

od idlelib.config importuj idleConf
od idlelib importuj macosx
od idlelib.util importuj py_extensions

py_extensions = ' '.join("*"+ext dla ext wewnątrz py_extensions)
encoding = 'utf-8'
errors = 'surrogatepass' jeśli sys.platform == 'win32' inaczej 'surrogateescape'


klasa IOBinding:
# One instance per editor Window so methods know which to save, close.
# Open returns focus to self.editwin if aborted.
# EditorWindow.open_module, others, belong here.

    definiuj __init__(self, editwin):
        self.editwin = editwin
        self.text = editwin.text
        self.__id_open = self.text.bind("<<open-window-from-file>>", self.open)
        self.__id_save = self.text.bind("<<save-window>>", self.save)
        self.__id_saveas = self.text.bind("<<save-window-as-file>>",
                                          self.save_as)
        self.__id_savecopy = self.text.bind("<<save-copy-of-window-as-file>>",
                                            self.save_a_copy)
        self.fileencoding = 'utf-8'
        self.__id_print = self.text.bind("<<print-window>>", self.print_window)

    definiuj close(self):
        # Undo command bindings
        self.text.unbind("<<open-window-from-file>>", self.__id_open)
        self.text.unbind("<<save-window>>", self.__id_save)
        self.text.unbind("<<save-window-as-file>>",self.__id_saveas)
        self.text.unbind("<<save-copy-of-window-as-file>>", self.__id_savecopy)
        self.text.unbind("<<print-window>>", self.__id_print)
        # Break cycles
        self.editwin = Nic
        self.text = Nic
        self.filename_change_hook = Nic

    definiuj get_saved(self):
        zwróć self.editwin.get_saved()

    definiuj set_saved(self, flag):
        self.editwin.set_saved(flag)

    definiuj reset_undo(self):
        self.editwin.reset_undo()

    filename_change_hook = Nic

    definiuj set_filename_change_hook(self, hook):
        self.filename_change_hook = hook

    filename = Nic
    file_timestamp = Nic
    dirname = Nic

    definiuj set_filename(self, filename):
        jeśli filename oraz os.path.isdir(filename):
            self.filename = Nic
            self.dirname = filename
        inaczej:
            self.filename = filename
            self.dirname = Nic
            self.set_saved(1)
            jeśli self.filename_change_hook:
                self.filename_change_hook()

    definiuj open(self, event=Nic, editFile=Nic):
        flist = self.editwin.flist
        # Save in case parent window is closed (ie, during askopenfile()).
        jeśli flist:
            jeśli nie editFile:
                filename = self.askopenfile()
            inaczej:
                filename=editFile
            jeśli filename:
                # If editFile is valid and already open, flist.open will
                # shift focus to its existing window.
                # If the current window exists and is a fresh unnamed,
                # unmodified editor window (not an interpreter shell),
                # pass self.loadfile to flist.open so it will load the file
                # in the current window (if the file is not already open)
                # instead of a new window.
                jeśli (self.editwin oraz
                        nie pobierz_atrybut(self.editwin, 'interp', Nic) oraz
                        nie self.filename oraz
                        self.get_saved()):
                    flist.open(filename, self.loadfile)
                inaczej:
                    flist.open(filename)
            inaczej:
                jeśli self.text:
                    self.text.focus_set()
            zwróć "break"

        # Code for use outside IDLE:
        jeśli self.get_saved():
            reply = self.maybesave()
            jeśli reply == "cancel":
                self.text.focus_set()
                zwróć "break"
        jeśli nie editFile:
            filename = self.askopenfile()
        inaczej:
            filename=editFile
        jeśli filename:
            self.loadfile(filename)
        inaczej:
            self.text.focus_set()
        zwróć "break"

    eol_convention = os.linesep  # default

    definiuj loadfile(self, filename):
        spróbuj:
            spróbuj:
                przy tokenize.open(filename) jako f:
                    chars = f.read()
                    fileencoding = f.encoding
                    eol_convention = f.newlines
                    file_timestamp = self.getmtime(filename)
                    converted = Fałsz
            wyjąwszy (BłądDekodowaniaUnicode, BłądSkładni):
                # Wait for the editor window to appear
                self.editwin.text.update()
                enc = askstring(
                    "Specify file encoding",
                    "The file's encoding is invalid for Python 3.x.\n"
                    "IDLE will convert it to UTF-8.\n"
                    "What is the current encoding of the file?",
                    initialvalue='utf-8',
                    parent=self.editwin.text)
                przy otwórz(filename, encoding=enc) jako f:
                    chars = f.read()
                    fileencoding = f.encoding
                    eol_convention = f.newlines
                    file_timestamp = self.getmtime(filename)
                    converted = Prawda
        wyjąwszy BłądSystemuOperacyjnego jako err:
            messagebox.showerror("I/O Error", tekst(err), parent=self.text)
            zwróć Fałsz
        wyjąwszy BłądDekodowaniaUnicode:
            messagebox.showerror("Decoding Error",
                                   "File %s\nFailed to Decode" % filename,
                                   parent=self.text)
            zwróć Fałsz

        jeśli nie jest_instancją(eol_convention, tekst):
            # If the file does not contain line separators, it is None.
            # If the file contains mixed line separators, it is a tuple.
            jeśli eol_convention jest nie Nic:
                messagebox.showwarning("Mixed Newlines",
                                         "Mixed newlines detected.\n"
                                         "The file will be changed on save.",
                                         parent=self.text)
                converted = Prawda
            eol_convention = os.linesep  # default

        self.text.delete("1.0", "end")
        self.set_filename(Nic)
        self.fileencoding = fileencoding
        self.eol_convention = eol_convention
        self.text.insert("1.0", chars)
        self.reset_undo()
        self.set_filename(filename)
        self.file_timestamp = file_timestamp
        jeśli converted:
            # We need to save the conversion results first
            # before being able to execute the code
            self.set_saved(Fałsz)
        self.text.mark_set("insert", "1.0")
        self.text.yview("insert")
        self.updaterecentfileslist(filename)
        zwróć Prawda

    definiuj maybesave(self):
        """Return 'yes', 'no', 'cancel' as appropriate.

        Tkinter messagebox.askyesnocancel converts these tk responses
        to True, False, None.  Convert back, as now expected elsewhere.
        """
        jeśli self.get_saved():
            zwróć "yes"
        message = ("Do you want to save "
                   f"{self.filename albo 'this untitled document'}"
                   " before closing?")
        confirm = messagebox.askyesnocancel(
                  title="Save On Close",
                  message=message,
                  default=messagebox.YES,
                  parent=self.text)
        jeśli confirm:
            self.save(Nic)
            reply = "yes" jeśli self.get_saved() inaczej "cancel"
        inaczej:  reply = "cancel" jeśli confirm jest Nic inaczej "no"
        self.text.focus_set()
        zwróć reply

    definiuj save(self, event):
        jeśli nie self.filename:
            self.save_as(event)
        inaczej:
            # Check the time of most recent content modification so the
            # user doesn't accidentally overwrite a newer version of the file.
            spróbuj:
                file_timestamp = self.getmtime(self.filename)
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                jeśli self.file_timestamp != file_timestamp:
                    confirm = messagebox.askokcancel(
                        title="File has changed",
                        message=(
                            "The file has changed on disk since reading it!\n\n"
                            "Do you really want to overwrite it?"),
                        default=messagebox.CANCEL,
                        parent=self.text)
                    jeśli nie confirm:
                        zwróć "break"

            jeśli self.writefile(self.filename):
                self.file_timestamp = self.getmtime(self.filename)
                self.set_saved(Prawda)
                spróbuj:
                    self.editwin.store_file_breaks()
                wyjąwszy BłądAtrybutu:  # may be a PyShell
                    pomiń
        self.text.focus_set()
        zwróć "break"

    definiuj save_as(self, event):
        filename = self.asksavefile()
        jeśli filename:
            jeśli self.writefile(filename):
                self.file_timestamp = self.getmtime(filename)
                self.set_filename(filename)
                self.set_saved(1)
                spróbuj:
                    self.editwin.store_file_breaks()
                wyjąwszy BłądAtrybutu:
                    pomiń
        self.text.focus_set()
        self.updaterecentfileslist(filename)
        zwróć "break"

    definiuj save_a_copy(self, event):
        filename = self.asksavefile()
        jeśli filename:
            self.writefile(filename)
        self.text.focus_set()
        self.updaterecentfileslist(filename)
        zwróć "break"

    definiuj writefile(self, filename):
        text = self.fixnewlines()
        chars = self.encode(text)
        spróbuj:
            przy otwórz(filename, "wb") jako f:
                f.write(chars)
                f.flush()
                os.fsync(f.fileno())
            zwróć Prawda
        wyjąwszy BłądSystemuOperacyjnego jako msg:
            messagebox.showerror("I/O Error", tekst(msg),
                                   parent=self.text)
            zwróć Fałsz

    definiuj getmtime(self, filename):
        zwróć os.stat(filename).st_mtime

    definiuj fixnewlines(self):
        """Return text with os eols.

        Add prompts if shell else final \n if missing.
        """

        jeśli ma_atrybut(self.editwin, "interp"):  # Saving shell.
            text = self.editwin.get_prompt_text('1.0', self.text.index('end-1c'))
        inaczej:
            jeśli self.text.get("end-2c") != '\n':
                self.text.insert("end-1c", "\n")  # Changes 'end-1c' value.
            text = self.text.get('1.0', "end-1c")
        jeśli self.eol_convention != "\n":
            text = text.replace("\n", self.eol_convention)
        zwróć text

    definiuj encode(self, chars):
        jeśli jest_instancją(chars, bajty):
            # This is either plain ASCII, or Tk was returning mixed-encoding
            # text to us. Don't try to guess further.
            zwróć chars
        # Preserve a BOM that might have been present on opening
        jeśli self.fileencoding == 'utf-8-sig':
            zwróć chars.encode('utf-8-sig')
        # See whether there is anything non-ASCII in it.
        # If not, no need to figure out the encoding.
        spróbuj:
            zwróć chars.encode('ascii')
        wyjąwszy BłądKodowaniaUnicode:
            pomiń
        # Check if there is an encoding declared
        spróbuj:
            encoded = chars.encode('ascii', 'replace')
            enc, _ = tokenize.detect_encoding(io.BytesIO(encoded).readline)
            zwróć chars.encode(enc)
        wyjąwszy BłądSkładni jako err:
            failed = tekst(err)
        wyjąwszy BłądKodowaniaUnicode:
            failed = "Invalid encoding '%s'" % enc
        messagebox.showerror(
            "I/O Error",
            "%s.\nSaving as UTF-8" % failed,
            parent=self.text)
        # Fallback: save as UTF-8, with BOM - ignoring the incorrect
        # declared encoding
        zwróć chars.encode('utf-8-sig')

    definiuj print_window(self, event):
        confirm = messagebox.askokcancel(
                  title="Print",
                  message="Print to Default Printer",
                  default=messagebox.OK,
                  parent=self.text)
        jeśli nie confirm:
            self.text.focus_set()
            zwróć "break"
        tempfilename = Nic
        saved = self.get_saved()
        jeśli saved:
            filename = self.filename
        # shell undo is reset after every prompt, looks saved, probably isn't
        jeśli nie saved albo filename jest Nic:
            (tfd, tempfilename) = tempfile.mkstemp(prefix='IDLE_tmp_')
            filename = tempfilename
            os.close(tfd)
            jeśli nie self.writefile(tempfilename):
                os.unlink(tempfilename)
                zwróć "break"
        platform = os.name
        printPlatform = Prawda
        jeśli platform == 'posix': #posix platform
            command = idleConf.GetOption('main','General',
                                         'print-command-posix')
            command = command + " 2>&1"
        albo_jeśli platform == 'nt': #win32 platform
            command = idleConf.GetOption('main','General','print-command-win')
        inaczej: #no printing for this platform
            printPlatform = Fałsz
        jeśli printPlatform:  #we can try to print for this platform
            command = command % shlex.quote(filename)
            pipe = os.popen(command, "r")
            # things can get ugly on NT if there is no printer available.
            output = pipe.read().strip()
            status = pipe.close()
            jeśli status:
                output = "Printing failed (exit status 0x%x)\n" % \
                         status + output
            jeśli output:
                output = "Printing command: %s\n" % reprezentacja(command) + output
                messagebox.showerror("Print status", output, parent=self.text)
        inaczej:  #no printing for this platform
            message = "Printing is not enabled for this platform: %s" % platform
            messagebox.showinfo("Print status", message, parent=self.text)
        jeśli tempfilename:
            os.unlink(tempfilename)
        zwróć "break"

    opendialog = Nic
    savedialog = Nic

    filetypes = (
        ("Python files", py_extensions, "TEXT"),
        ("Text files", "*.txt", "TEXT"),
        ("All files", "*"),
        )

    save_filetypes = filetypes

    # Output windows (Shell, Output) are not Python source, so they save
    # with text files listed first and default to ".txt" (gh-65339).
    text_filetypes = (
        ("Text files", "*.txt", "TEXT"),
        ("Python files", py_extensions, "TEXT"),
        ("All files", "*"),
        )

    defaultextension = '.py' jeśli sys.platform == 'darwin' inaczej ''
    text_defaultextension = '.txt'

    definiuj askopenfile(self):
        dir, base = self.defaultfilename("open")
        jeśli nie self.opendialog:
            self.opendialog = filedialog.Open(parent=self.text,
                                                filetypes=self.filetypes)
        filename = self.opendialog.show(initialdir=dir, initialfile=base)
        zwróć filename

    definiuj defaultfilename(self, mode="open"):
        jeśli self.filename:
            dirname, base = os.path.split(self.filename)
            jeśli base[:1] == '~' oraz TclVersion < 9 oraz nie macosx.isAquaTk():
                # Tcl before version 9 substitutes a leading tilde in
                # a file name (gh-59568).  The macOS dialog does not.
                base = os.path.join(os.curdir, base)
            zwróć dirname, base
        albo_jeśli self.dirname:
            zwróć self.dirname, ""
        inaczej:
            spróbuj:
                pwd = os.getcwd()
            wyjąwszy BłądSystemuOperacyjnego:
                pwd = ""
            zwróć pwd, ""

    definiuj asksavefile(self):
        dir, base = self.defaultfilename("save")
        jeśli nie self.savedialog:
            self.savedialog = filedialog.SaveAs(
                    parent=self.text,
                    filetypes=self.save_filetypes,
                    defaultextension=self.defaultextension)
        filename = self.savedialog.show(initialdir=dir, initialfile=base)
        zwróć filename

    definiuj updaterecentfileslist(self,filename):
        "Update recent file list on all editor windows"
        jeśli self.editwin.flist:
            self.editwin.update_recent_files_list(filename)


definiuj _io_binding(parent):  # htest #
    od tkinter importuj Toplevel, Text

    top = Toplevel(parent)
    top.title("Test IOBinding")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x, y + 175))

    klasa MyEditWin:
        definiuj __init__(self, text):
            self.text = text
            self.flist = Nic
            self.text.bind("<Control-o>", self.open)
            self.text.bind('<Control-p>', self.print)
            self.text.bind("<Control-s>", self.save)
            self.text.bind("<Alt-s>", self.saveas)
            self.text.bind('<Control-c>', self.savecopy)
        definiuj get_saved(self): zwróć 0
        definiuj set_saved(self, flag): pomiń
        definiuj reset_undo(self): pomiń
        definiuj open(self, event):
            self.text.event_generate("<<open-window-from-file>>")
        definiuj print(self, event):
            self.text.event_generate("<<print-window>>")
        definiuj save(self, event):
            self.text.event_generate("<<save-window>>")
        definiuj saveas(self, event):
            self.text.event_generate("<<save-window-as-file>>")
        definiuj savecopy(self, event):
            self.text.event_generate("<<save-copy-of-window-as-file>>")

    text = Text(top)
    text.pack()
    text.focus_set()
    editwin = MyEditWin(text)
    IOBinding(editwin)


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_iomenu', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_io_binding)
