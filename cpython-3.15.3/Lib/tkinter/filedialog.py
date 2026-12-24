"""File selection dialog classes.

Classes:

- FileDialog
- LoadFileDialog
- SaveFileDialog

This module also presents tk common file dialogues, it provides interfaces
to the native file dialogues available in Tk 4.2 and newer, and the
directory dialogue available in Tk 8.3 and newer.
These interfaces were written by Fredrik Lundh, May 1997.
"""
__all__ = ["FileDialog", "LoadFileDialog", "SaveFileDialog",
           "Open", "SaveAs", "Directory",
           "askopenfilename", "asksaveasfilename", "askopenfilenames",
           "askopenfile", "askopenfiles", "asksaveasfile", "askdirectory"]

importuj fnmatch
importuj os
od tkinter importuj (
    Frame, LEFT, YES, BOTTOM, Entry, TOP, Button, Tk, X,
    Toplevel, RIGHT, Y, END, Listbox, BOTH, Scrollbar,
)
od tkinter.dialog importuj Dialog
od tkinter importuj commondialog
od tkinter.simpledialog importuj _setup_dialog


dialogstates = {}


klasa FileDialog:

    """Standard file selection dialog -- no checks on selected file.

    Usage:

        d = FileDialog(master)
        fname = d.go(dir_or_file, pattern, default, key)
        if fname is None: ...canceled...
        else: ...open file...

    All arguments to go() are optional.

    The 'key' argument specifies a key in the global dictionary
    'dialogstates', which keeps track of the values for the directory
    and pattern arguments, overriding the values passed in (it does
    not keep track of the default argument!).  If no key is specified,
    the dialog keeps no memory of previous state.  Note that memory is
    kept even when the dialog is canceled.  (All this emulates the
    behavior of the Macintosh file selection dialogs.)

    """

    title = "File Selection Dialog"

    definiuj __init__(self, master, title=Nic):
        jeśli title jest Nic: title = self.title
        self.master = master
        self.directory = Nic

        self.top = Toplevel(master)
        self.top.title(title)
        self.top.iconname(title)
        _setup_dialog(self.top)

        self.botframe = Frame(self.top)
        self.botframe.pack(side=BOTTOM, fill=X)

        self.selection = Entry(self.top)
        self.selection.pack(side=BOTTOM, fill=X)
        self.selection.bind('<Return>', self.ok_event)

        self.filter = Entry(self.top)
        self.filter.pack(side=TOP, fill=X)
        self.filter.bind('<Return>', self.filter_command)

        self.midframe = Frame(self.top)
        self.midframe.pack(expand=YES, fill=BOTH)

        self.filesbar = Scrollbar(self.midframe)
        self.filesbar.pack(side=RIGHT, fill=Y)
        self.files = Listbox(self.midframe, exportselection=0,
                             yscrollcommand=(self.filesbar, 'set'))
        self.files.pack(side=RIGHT, expand=YES, fill=BOTH)
        btags = self.files.bindtags()
        self.files.bindtags(btags[1:] + btags[:1])
        self.files.bind('<ButtonRelease-1>', self.files_select_event)
        self.files.bind('<Double-ButtonRelease-1>', self.files_double_event)
        self.filesbar.config(command=(self.files, 'yview'))

        self.dirsbar = Scrollbar(self.midframe)
        self.dirsbar.pack(side=LEFT, fill=Y)
        self.dirs = Listbox(self.midframe, exportselection=0,
                            yscrollcommand=(self.dirsbar, 'set'))
        self.dirs.pack(side=LEFT, expand=YES, fill=BOTH)
        self.dirsbar.config(command=(self.dirs, 'yview'))
        btags = self.dirs.bindtags()
        self.dirs.bindtags(btags[1:] + btags[:1])
        self.dirs.bind('<ButtonRelease-1>', self.dirs_select_event)
        self.dirs.bind('<Double-ButtonRelease-1>', self.dirs_double_event)

        self.ok_button = Button(self.botframe,
                                 text="OK",
                                 command=self.ok_command)
        self.ok_button.pack(side=LEFT)
        self.filter_button = Button(self.botframe,
                                    text="Filter",
                                    command=self.filter_command)
        self.filter_button.pack(side=LEFT, expand=YES)
        self.cancel_button = Button(self.botframe,
                                    text="Cancel",
                                    command=self.cancel_command)
        self.cancel_button.pack(side=RIGHT)

        self.top.protocol('WM_DELETE_WINDOW', self.cancel_command)
        # XXX Are the following okay for a general audience?
        self.top.bind('<Alt-w>', self.cancel_command)
        self.top.bind('<Alt-W>', self.cancel_command)

    definiuj go(self, dir_or_file=os.curdir, pattern="*", default="", key=Nic):
        jeśli key oraz key wewnątrz dialogstates:
            self.directory, pattern = dialogstates[key]
        inaczej:
            dir_or_file = os.path.expanduser(dir_or_file)
            jeśli os.path.isdir(dir_or_file):
                self.directory = dir_or_file
            inaczej:
                self.directory, default = os.path.split(dir_or_file)
        self.set_filter(self.directory, pattern)
        self.set_selection(default)
        self.filter_command()
        self.selection.focus_set()
        self.top.wait_visibility() # window needs to be visible for the grab
        self.top.grab_set()
        self.how = Nic
        self.master.mainloop()          # Exited by self.quit(how)
        jeśli key:
            directory, pattern = self.get_filter()
            jeśli self.how:
                directory = os.path.dirname(self.how)
            dialogstates[key] = directory, pattern
        self.top.destroy()
        zwróć self.how

    definiuj quit(self, how=Nic):
        self.how = how
        self.master.quit()              # Exit mainloop()

    definiuj dirs_double_event(self, event):
        self.filter_command()

    definiuj dirs_select_event(self, event):
        dir, pat = self.get_filter()
        subdir = self.dirs.get('active')
        dir = os.path.normpath(os.path.join(self.directory, subdir))
        self.set_filter(dir, pat)

    definiuj files_double_event(self, event):
        self.ok_command()

    definiuj files_select_event(self, event):
        file = self.files.get('active')
        self.set_selection(file)

    definiuj ok_event(self, event):
        self.ok_command()

    definiuj ok_command(self):
        self.quit(self.get_selection())

    definiuj filter_command(self, event=Nic):
        dir, pat = self.get_filter()
        spróbuj:
            names = os.listdir(dir)
        wyjąwszy BłądSystemuOperacyjnego:
            self.master.bell()
            zwróć
        self.directory = dir
        self.set_filter(dir, pat)
        names.sort()
        subdirs = [os.pardir]
        matchingfiles = []
        dla name wewnątrz names:
            fullname = os.path.join(dir, name)
            jeśli os.path.isdir(fullname):
                subdirs.append(name)
            albo_jeśli fnmatch.fnmatch(name, pat):
                matchingfiles.append(name)
        self.dirs.delete(0, END)
        dla name wewnątrz subdirs:
            self.dirs.insert(END, name)
        self.files.delete(0, END)
        dla name wewnątrz matchingfiles:
            self.files.insert(END, name)
        head, tail = os.path.split(self.get_selection())
        jeśli tail == os.curdir: tail = ''
        self.set_selection(tail)

    definiuj get_filter(self):
        filter = self.filter.get()
        filter = os.path.expanduser(filter)
        jeśli filter[-1:] == os.sep albo os.path.isdir(filter):
            filter = os.path.join(filter, "*")
        zwróć os.path.split(filter)

    definiuj get_selection(self):
        file = self.selection.get()
        file = os.path.expanduser(file)
        zwróć file

    definiuj cancel_command(self, event=Nic):
        self.quit()

    definiuj set_filter(self, dir, pat):
        jeśli nie os.path.isabs(dir):
            spróbuj:
                pwd = os.getcwd()
            wyjąwszy BłądSystemuOperacyjnego:
                pwd = Nic
            jeśli pwd:
                dir = os.path.join(pwd, dir)
                dir = os.path.normpath(dir)
        self.filter.delete(0, END)
        self.filter.insert(END, os.path.join(dir albo os.curdir, pat albo "*"))

    definiuj set_selection(self, file):
        self.selection.delete(0, END)
        self.selection.insert(END, os.path.join(self.directory, file))


klasa LoadFileDialog(FileDialog):

    """File selection dialog which checks that the file exists."""

    title = "Load File Selection Dialog"

    definiuj ok_command(self):
        file = self.get_selection()
        jeśli nie os.path.isfile(file):
            self.master.bell()
        inaczej:
            self.quit(file)


klasa SaveFileDialog(FileDialog):

    """File selection dialog which checks that the file may be created."""

    title = "Save File Selection Dialog"

    definiuj ok_command(self):
        file = self.get_selection()
        jeśli os.path.exists(file):
            jeśli os.path.isdir(file):
                self.master.bell()
                zwróć
            d = Dialog(self.top,
                       title="Overwrite Existing File Question",
                       text="Overwrite existing file %r?" % (file,),
                       bitmap='questhead',
                       default=1,
                       strings=("Yes", "Cancel"))
            jeśli d.num != 0:
                zwróć
        inaczej:
            head, tail = os.path.split(file)
            jeśli nie os.path.isdir(head):
                self.master.bell()
                zwróć
        self.quit(file)


# For the following classes and modules:
#
# options (all have default values):
#
# - defaultextension: added to filename if not explicitly given
#
# - filetypes: sequence of (label, pattern) tuples.  the same pattern
#   may occur with several patterns.  use "*" as pattern to indicate
#   all files.
#
# - initialdir: initial directory.  preserved by dialog instance.
#
# - initialfile: initial file (ignored by the open dialog).  preserved
#   by dialog instance.
#
# - parent: which window to place the dialog on top of
#
# - title: dialog title
#
# - multiple: if true user may select more than one file
#
# options for the directory chooser:
#
# - initialdir, parent, title: see above
#
# - mustexist: if true, user must pick an existing directory
#


klasa _Dialog(commondialog.Dialog):

    definiuj _fixoptions(self):
        spróbuj:
            # make sure "filetypes" is a tuple
            self.options["filetypes"] = krotka(self.options["filetypes"])
        wyjąwszy BłądKlucza:
            pomiń

    definiuj _fixresult(self, widget, result):
        jeśli result:
            # keep directory and filename until next time
            # convert Tcl path objects to strings
            spróbuj:
                result = result.string
            wyjąwszy BłądAtrybutu:
                # it already is a string
                pomiń
            path, file = os.path.split(result)
            self.options["initialdir"] = path
            self.options["initialfile"] = file
        self.filename = result # compatibility
        zwróć result


#
# file dialogs

klasa Open(_Dialog):
    "Ask for a filename to open"

    command = "tk_getOpenFile"

    definiuj _fixresult(self, widget, result):
        jeśli jest_instancją(result, krotka):
            # multiple results:
            result = krotka([pobierz_atrybut(r, "string", r) dla r wewnątrz result])
            jeśli result:
                path, file = os.path.split(result[0])
                self.options["initialdir"] = path
                # don't set initialfile or filename, as we have multiple of these
            zwróć result
        jeśli nie widget.tk.wantobjects() oraz "multiple" wewnątrz self.options:
            # Need to split result explicitly
            zwróć self._fixresult(widget, widget.tk.splitlist(result))
        zwróć _Dialog._fixresult(self, widget, result)


klasa SaveAs(_Dialog):
    "Ask for a filename to save as"

    command = "tk_getSaveFile"


# the directory dialog has its own _fix routines.
klasa Directory(commondialog.Dialog):
    "Ask for a directory"

    command = "tk_chooseDirectory"

    definiuj _fixresult(self, widget, result):
        jeśli result:
            # convert Tcl path objects to strings
            spróbuj:
                result = result.string
            wyjąwszy BłądAtrybutu:
                # it already is a string
                pomiń
            # keep directory until next time
            self.options["initialdir"] = result
        self.directory = result # compatibility
        zwróć result

#
# convenience stuff


definiuj askopenfilename(**options):
    "Ask for a filename to open"

    zwróć Open(**options).show()


definiuj asksaveasfilename(**options):
    "Ask for a filename to save as"

    zwróć SaveAs(**options).show()


definiuj askopenfilenames(**options):
    """Ask for multiple filenames to open

    Returns a list of filenames or empty list if
    cancel button selected
    """
    options["multiple"]=1
    zwróć Open(**options).show()

# FIXME: are the following  perhaps a bit too convenient?


definiuj askopenfile(mode = "r", **options):
    "Ask for a filename to open, and returned the opened file"

    filename = Open(**options).show()
    jeśli filename:
        zwróć otwórz(filename, mode)
    zwróć Nic


definiuj askopenfiles(mode = "r", **options):
    """Ask for multiple filenames and return the open file
    objects

    returns a list of open file objects or an empty list if
    cancel selected
    """

    files = askopenfilenames(**options)
    jeśli files:
        ofiles=[]
        dla filename wewnątrz files:
            ofiles.append(otwórz(filename, mode))
        files=ofiles
    zwróć files


definiuj asksaveasfile(mode = "w", **options):
    "Ask for a filename to save as, and returned the opened file"

    filename = SaveAs(**options).show()
    jeśli filename:
        zwróć otwórz(filename, mode)
    zwróć Nic


definiuj askdirectory (**options):
    "Ask for a directory, and return the file name"
    zwróć Directory(**options).show()


# --------------------------------------------------------------------
# test stuff

definiuj test():
    """Simple test program."""
    root = Tk()
    root.withdraw()
    fd = LoadFileDialog(root)
    loadfile = fd.go(key="test")
    fd = SaveFileDialog(root)
    savefile = fd.go(key="test")
    wyświetl(loadfile, savefile)

    # Since the file name may contain non-ASCII characters, we need
    # to find an encoding that likely supports the file name, and
    # displays correctly on the terminal.

    # Start off with UTF-8
    enc = "utf-8"

    # See whether CODESET is defined
    spróbuj:
        importuj locale
        locale.setlocale(locale.LC_ALL,'')
        enc = locale.nl_langinfo(locale.CODESET)
    wyjąwszy (BłądImportu, BłądAtrybutu):
        pomiń

    # dialog for opening files

    openfilename=askopenfilename(filetypes=[("all files", "*")])
    spróbuj:
        fp=otwórz(openfilename,"r")
        fp.close()
    wyjąwszy BłądPodstawowy jako exc:
        wyświetl("Could not open File: ")
        wyświetl(exc)

    wyświetl("open", openfilename.encode(enc))

    # dialog for saving files

    saveasfilename=asksaveasfilename()
    wyświetl("saveas", saveasfilename.encode(enc))


jeśli __name__ == '__main__':
    test()
