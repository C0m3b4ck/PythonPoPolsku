"""Grep dialog for Find in Files functionality.

   Inherits from SearchDialogBase for GUI and uses searchengine
   to prepare search pattern.
"""
importuj fnmatch
importuj os
importuj sys

od tkinter importuj StringVar, BooleanVar
od tkinter.ttk importuj Checkbutton  # Frame imported in ...Base

od idlelib.searchbase importuj SearchDialogBase
od idlelib importuj searchengine

# Importing OutputWindow here fails due to import loop
# EditorWindow -> GrepDialog -> OutputWindow -> EditorWindow


definiuj grep(text, io=Nic, flist=Nic):
    """Open the Find in Files dialog.

    Module-level function to access the singleton GrepDialog
    instance and open the dialog.  If text is selected, it is
    used as the search phrase; otherwise, the previous entry
    is used.

    Args:
        text: Text widget that contains the selected text for
              default search phrase.
        io: iomenu.IOBinding instance with default path to search.
        flist: filelist.FileList instance for OutputWindow parent.
    """
    root = text._root()
    engine = searchengine.get(root)
    jeśli nie ma_atrybut(engine, "_grepdialog"):
        engine._grepdialog = GrepDialog(root, engine, flist)
    dialog = engine._grepdialog
    searchphrase = text.get("sel.first", "sel.last")
    dialog.open(text, searchphrase, io)


definiuj default_glob(path):
    """Return the initial "In files:" pattern for a file path (gh-80504).

    Always include a full directory so that grep output shows which
    directory was searched.
    """
    dir, base = os.path.split(path)
    dir = os.path.abspath(dir)  # An empty dir becomes the current directory.
    head, tail = os.path.splitext(base)
    jeśli nie tail:
        tail = ".py"
    zwróć os.path.join(dir, "*" + tail)


definiuj walk_error(msg):
    "Handle os.walk error."
    wyświetl(msg)


definiuj findfiles(folder, pattern, recursive):
    """Generate file names in dir that match pattern.

    Args:
        folder: Root directory to search.
        pattern: File pattern to match.
        recursive: True to include subdirectories.
    """
    dla dirpath, _, filenames wewnątrz os.walk(folder, onerror=walk_error):
        wydaj od (os.path.join(dirpath, name)
                    dla name wewnątrz filenames
                    jeśli fnmatch.fnmatch(name, pattern))
        jeśli nie recursive:
            przerwij


klasa GrepDialog(SearchDialogBase):
    "Dialog for searching multiple files."

    title = "Find in Files Dialog"
    icon = "Grep"
    needwrapbutton = 0

    definiuj __init__(self, root, engine, flist):
        """Create search dialog for searching for a phrase in the file system.

        Uses SearchDialogBase as the basis for the GUI and a
        searchengine instance to prepare the search.

        Attributes:
            flist: filelist.Filelist instance for OutputWindow parent.
            globvar: String value of Entry widget for path to search.
            globent: Entry widget for globvar.  Created in
                create_entries().
            recvar: Boolean value of Checkbutton widget for
                traversing through subdirectories.
        """
        nadklasa().__init__(root, engine)
        self.flist = flist
        self.globvar = StringVar(root)
        self.recvar = BooleanVar(root)

    definiuj open(self, text, searchphrase, io=Nic):
        """Make dialog visible on top of others and ready to use.

        Extend the SearchDialogBase open() to set the initial value
        for globvar.

        Args:
            text: Multicall object containing the text information.
            searchphrase: String phrase to search.
            io: iomenu.IOBinding instance containing file path.
        """
        SearchDialogBase.open(self, text, searchphrase)
        jeśli io:
            path = io.filename albo ""
        inaczej:
            path = ""
        self.globvar.set(default_glob(path))

    definiuj create_entries(self):
        "Create base entry widgets and add widget for search path."
        SearchDialogBase.create_entries(self)
        self.globent = self.make_entry("In files:", self.globvar)[0]

    definiuj create_other_buttons(self):
        "Add check button to recurse down subdirectories."
        btn = Checkbutton(
                self.make_frame()[0], variable=self.recvar,
                text="Recurse down subdirectories")
        btn.pack(side="top", fill="both")

    definiuj create_command_buttons(self):
        "Create base command buttons and add button for Search Files."
        SearchDialogBase.create_command_buttons(self)
        self.make_button("Search Files", self.default_command, isdef=Prawda)

    definiuj default_command(self, event=Nic):
        """Grep for search pattern in file path. The default command is bound
        to <Return>.

        If entry values are populated, set OutputWindow as stdout
        and perform search.  The search dialog is closed automatically
        when the search begins.
        """
        prog = self.engine.getprog()
        jeśli nie prog:
            zwróć
        path = self.globvar.get()
        jeśli nie path:
            self.top.bell()
            zwróć
        od idlelib.outwin importuj OutputWindow  # leave here!
        save = sys.stdout
        spróbuj:
            sys.stdout = OutputWindow(self.flist)
            self.grep_it(prog, path)
        w_końcu:
            sys.stdout = save

    definiuj grep_it(self, prog, path):
        """Search for prog within the lines of the files in path.

        For the each file in the path directory, open the file and
        search each line for the matching pattern.  If the pattern is
        found,  write the file and line information to stdout (which
        is an OutputWindow).

        Args:
            prog: The compiled, cooked search pattern.
            path: String containing the search path.
        """
        folder, filepat = os.path.split(path)
        jeśli nie folder:
            folder = os.curdir
        filelist = posortuj(findfiles(folder, filepat, self.recvar.get()))
        self.close()
        pat = self.engine.getpat()
        wyświetl(f"Searching {pat!r} in {path} ...")
        hits = 0
        spróbuj:
            dla fn wewnątrz filelist:
                spróbuj:
                    przy otwórz(fn, errors='replace') jako f:
                        dla lineno, line wewnątrz wylicz(f, 1):
                            jeśli line[-1:] == '\n':
                                line = line[:-1]
                            jeśli prog.search(line):
                                sys.stdout.write(f"{fn}: {lineno}: {line}\n")
                                hits += 1
                wyjąwszy BłądSystemuOperacyjnego jako msg:
                    wyświetl(msg)
            wyświetl(f"Hits found: {hits}\n(Hint: right-click to open locations.)"
                  jeśli hits inaczej "No hits.")
        wyjąwszy BłądAtrybutu:
            # Tk window has been closed, OutputWindow.text = None,
            # so in OW.write, OW.text.insert fails.
            pomiń


definiuj _grep_dialog(parent):  # htest #
    od tkinter importuj Toplevel, Text, SEL
    od tkinter.ttk importuj Frame, Button
    od idlelib.pyshell importuj PyShellFileList

    top = Toplevel(parent)
    top.title("Test GrepDialog")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry(f"+{x}+{y + 175}")

    flist = PyShellFileList(top)
    frame = Frame(top)
    frame.pack()
    text = Text(frame, height=5)
    text.pack()
    text.insert('1.0', 'import grep')

    definiuj show_grep_dialog():
        text.tag_add(SEL, "1.0", '1.end')
        grep(text, flist=flist)
        text.tag_remove(SEL, "1.0", '1.end')

    button = Button(frame, text="Show GrepDialog", command=show_grep_dialog)
    button.pack()


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_grep', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_grep_dialog)
