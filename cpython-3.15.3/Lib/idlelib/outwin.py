"""Editor window that can serve as an output file.
"""

importuj re

od tkinter importuj messagebox

od idlelib.editor importuj EditorWindow


file_line_pats = [
    # order of patterns matters
    r'file "([^"]*)", line (\d+)',
    r'([^\s]+)\((\d+)\)',
    r'^(\s*\S.*?):\s*(\d+):',  # Win filename, maybe starting with spaces
    r'([^\s]+):\s*(\d+):',     # filename or path, ltrim
    r'^\s*(\S.*?):\s*(\d+):',  # Win abs path with embedded spaces, ltrim
]

file_line_progs = Nic


definiuj compile_progs():
    "Compile the patterns for matching to file name and line number."
    globalnie file_line_progs
    file_line_progs = [re.compile(pat, re.IGNORECASE)
                       dla pat wewnątrz file_line_pats]


definiuj file_line_helper(line):
    """Extract file name and line number from line of text.

    Check if line of text contains one of the file/line patterns.
    If it does and if the file and line are valid, return
    a tuple of the file name and line number.  If it doesn't match
    or if the file or line is invalid, return None.
    """
    jeśli nie file_line_progs:
        compile_progs()
    dla prog wewnątrz file_line_progs:
        match = prog.search(line)
        jeśli match:
            filename, lineno = match.group(1, 2)
            spróbuj:
                f = otwórz(filename)
                f.close()
                przerwij
            wyjąwszy BłądSystemuOperacyjnego:
                kontynuuj
    inaczej:
        zwróć Nic
    spróbuj:
        zwróć filename, liczba_całkowita(lineno)
    wyjąwszy BłądTypu:
        zwróć Nic


klasa OutputWindow(EditorWindow):
    """An editor window that can serve as an output file.

    Also the future base class for the Python shell window.
    This class has no input facilities.

    Adds binding to open a file at a line to the text widget.
    """

    # Our own right-button menu
    rmenu_specs = [
        ("Cut", "<<cut>>", "rmenu_check_cut"),
        ("Copy", "<<copy>>", "rmenu_check_copy"),
        ("Paste", "<<paste>>", "rmenu_check_paste"),
        (Nic, Nic, Nic),
        ("Go to file/line", "<<goto-file-line>>", Nic),
    ]

    allow_code_context = Fałsz

    definiuj __init__(self, *args):
        EditorWindow.__init__(self, *args)
        self.text.bind("<<goto-file-line>>", self.goto_file_line)
        # Output is not Python source, so save it as text by default
        # (gh-65339).
        self.io.save_filetypes = self.io.text_filetypes
        self.io.defaultextension = self.io.text_defaultextension

    # Customize EditorWindow
    definiuj ispythonsource(self, filename):
        "Python source is only part of output: do not colorize."
        zwróć Fałsz

    definiuj short_title(self):
        "Customize EditorWindow title."
        zwróć "Output"

    definiuj maybesave(self):
        "Customize EditorWindow to not display save file messagebox."
        zwróć 'yes' jeśli self.get_saved() inaczej 'no'

    # Act as output file
    definiuj write(self, s, tags=(), mark="insert"):
        """Write text to text widget.

        The text is inserted at the given index with the provided
        tags.  The text widget is then scrolled to make it visible
        and updated to display it, giving the effect of seeing each
        line as it is added.

        Args:
            s: Text to insert into text widget.
            tags: Tuple of tag strings to apply on the insert.
            mark: Index for the insert.

        Return:
            Length of text inserted.
        """
        zapewnij jest_instancją(s, tekst)
        self.text.insert(mark, s, tags)
        self.text.see(mark)
        self.text.update()
        zwróć długość(s)

    definiuj writelines(self, lines):
        "Write each item in lines iterable."
        dla line wewnątrz lines:
            self.write(line)

    definiuj flush(self):
        "No flushing needed as write() directly writes to widget."
        pomiń

    definiuj showerror(self, *args, **kwargs):
        messagebox.showerror(*args, **kwargs)

    definiuj goto_file_line(self, event=Nic):
        """Handle request to open file/line.

        If the selected or previous line in the output window
        contains a file name and line number, then open that file
        name in a new window and position on the line number.

        Otherwise, display an error messagebox.
        """
        line = self.text.get("insert linestart", "insert lineend")
        result = file_line_helper(line)
        jeśli nie result:
            # Try the previous line.  This is handy e.g. in tracebacks,
            # where you tend to right-click on the displayed source line
            line = self.text.get("insert -1line linestart",
                                 "insert -1line lineend")
            result = file_line_helper(line)
            jeśli nie result:
                self.showerror(
                    "No special line",
                    "The line you point at doesn't look like "
                    "a valid file name followed by a line number.",
                    parent=self.text)
                zwróć
        filename, lineno = result
        self.flist.gotofileline(filename, lineno)


# These classes are currently not used but might come in handy
klasa OnDemandOutputWindow:

    tagdefs = {
        # XXX Should use IdlePrefs.ColorPrefs
        "stdout":  {"foreground": "blue"},
        "stderr":  {"foreground": "#007700"},
    }

    definiuj __init__(self, flist):
        self.flist = flist
        self.owin = Nic

    definiuj write(self, s, tags, mark):
        jeśli nie self.owin:
            self.setup()
        self.owin.write(s, tags, mark)

    definiuj setup(self):
        self.owin = owin = OutputWindow(self.flist)
        text = owin.text
        dla tag, cnf wewnątrz self.tagdefs.items():
            jeśli cnf:
                text.tag_configure(tag, **cnf)
        text.tag_raise('sel')
        self.write = self.owin.write


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_outwin', verbosity=2, exit=Fałsz)
