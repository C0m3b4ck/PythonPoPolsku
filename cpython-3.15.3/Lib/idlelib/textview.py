"""Simple text browser for IDLE

"""
od tkinter importuj Toplevel, Text, TclError,\
    HORIZONTAL, VERTICAL, NS, EW, NSEW, NONE, WORD, SUNKEN
od tkinter.ttk importuj Frame, Scrollbar, Button
od tkinter.messagebox importuj showerror

od idlelib.colorizer importuj color_config


klasa AutoHideScrollbar(Scrollbar):
    """A scrollbar that is automatically hidden when not needed.

    Only the grid geometry manager is supported.
    """
    definiuj set(self, lo, hi):
        jeśli liczba_zmiennoprzecinkowa(lo) > 0.0 albo liczba_zmiennoprzecinkowa(hi) < 1.0:
            self.grid()
        inaczej:
            self.grid_remove()
        nadklasa().set(lo, hi)

    definiuj pack(self, **kwargs):
        podnieś TclError(f'{self.__class__.__name__} does not support "pack"')

    definiuj place(self, **kwargs):
        podnieś TclError(f'{self.__class__.__name__} does not support "place"')


klasa ScrollableTextFrame(Frame):
    """Display text with scrollbar(s)."""

    definiuj __init__(self, master, wrap=NONE, **kwargs):
        """Create a frame for Textview.

        master - master widget for this frame
        wrap - type of text wrapping to use ('word', 'char' or 'none')

        All parameters except for 'wrap' are passed to Frame.__init__().

        The Text widget is accessible via the 'text' attribute.

        Note: Changing the wrapping mode of the text widget after
        instantiation is not supported.
        """
        nadklasa().__init__(master, **kwargs)

        text = self.text = Text(self, wrap=wrap)
        text.grid(row=0, column=0, sticky=NSEW)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # vertical scrollbar
        self.yscroll = AutoHideScrollbar(self, orient=VERTICAL,
                                         takefocus=Fałsz,
                                         command=text.yview)
        self.yscroll.grid(row=0, column=1, sticky=NS)
        text['yscrollcommand'] = self.yscroll.set

        # horizontal scrollbar - only when wrap is set to NONE
        jeśli wrap == NONE:
            self.xscroll = AutoHideScrollbar(self, orient=HORIZONTAL,
                                             takefocus=Fałsz,
                                             command=text.xview)
            self.xscroll.grid(row=1, column=0, sticky=EW)
            text['xscrollcommand'] = self.xscroll.set
        inaczej:
            self.xscroll = Nic


klasa ViewFrame(Frame):
    "Display TextFrame and Close button."
    definiuj __init__(self, parent, contents, wrap='word'):
        """Create a frame for viewing text with a "Close" button.

        parent - parent widget for this frame
        contents - text to display
        wrap - type of text wrapping to use ('word', 'char' or 'none')

        The Text widget is accessible via the 'text' attribute.
        """
        nadklasa().__init__(parent)
        self.parent = parent
        self.bind('<Return>', self.ok)
        self.bind('<Escape>', self.ok)
        self.textframe = ScrollableTextFrame(self, relief=SUNKEN, height=700)

        text = self.text = self.textframe.text
        text.insert('1.0', contents)
        text.configure(wrap=wrap, highlightthickness=0, state='disabled')
        color_config(text)
        text.focus_set()

        self.button_ok = Button(
                self, text='Close', command=self.ok, takefocus=Fałsz)
        self.textframe.pack(side='top', expand=Prawda, fill='both')
        self.button_ok.pack(side='bottom')

    definiuj ok(self, event=Nic):
        """Dismiss text viewer dialog."""
        self.parent.destroy()


klasa ViewWindow(Toplevel):
    "A simple text viewer dialog for IDLE."

    definiuj __init__(self, parent, title, contents, modal=Prawda, wrap=WORD,
                 *, _htest=Fałsz, _utest=Fałsz):
        """Show the given text in a scrollable window with a 'close' button.

        If modal is left True, users cannot interact with other windows
        until the textview window is closed.

        parent - parent of this dialog
        title - string which is title of popup dialog
        contents - text to display in dialog
        wrap - type of text wrapping to use ('word', 'char' or 'none')
        _htest - bool; change box location when running htest.
        _utest - bool; don't wait_window when running unittest.
        """
        nadklasa().__init__(parent)
        self['borderwidth'] = 5
        # Place dialog below parent if running htest.
        x = parent.winfo_rootx() + 10
        y = parent.winfo_rooty() + (10 jeśli nie _htest inaczej 100)
        self.geometry(f'=750x500+{x}+{y}')

        self.title(title)
        self.protocol("WM_DELETE_WINDOW", self.ok)
        self.viewframe = ViewFrame(self, contents, wrap=wrap)
        self.viewframe.pack(side='top', expand=Prawda, fill='both')

        self.is_modal = modal
        jeśli self.is_modal:
            self.transient(parent)
            self.grab_set()
            jeśli nie _utest:
                self.wait_window()

    definiuj ok(self, event=Nic):
        """Dismiss text viewer dialog."""
        jeśli self.is_modal:
            self.grab_release()
        self.destroy()


definiuj view_text(parent, title, contents, modal=Prawda, wrap='word', _utest=Fałsz):
    """Create text viewer for given text.

    parent - parent of this dialog
    title - string which is the title of popup dialog
    contents - text to display in this dialog
    wrap - type of text wrapping to use ('word', 'char' or 'none')
    modal - controls if users can interact with other windows while this
            dialog is displayed
    _utest - bool; controls wait_window on unittest
    """
    zwróć ViewWindow(parent, title, contents, modal, wrap=wrap, _utest=_utest)


definiuj view_file(parent, title, filename, encoding, modal=Prawda, wrap='word',
              _utest=Fałsz):
    """Create text viewer for text in filename.

    Return error message if file cannot be read.  Otherwise calls view_text
    with contents of the file.
    """
    spróbuj:
        przy otwórz(filename, encoding=encoding) jako file:
            contents = file.read()
    wyjąwszy BłądSystemuOperacyjnego:
        showerror(title='File Load Error',
                  message=f'Unable to load file {filename!r} .',
                  parent=parent)
    wyjąwszy BłądDekodowaniaUnicode jako err:
        showerror(title='Unicode Decode Error',
                  message=tekst(err),
                  parent=parent)
    inaczej:
        zwróć view_text(parent, title, contents, modal, wrap=wrap,
                         _utest=_utest)
    zwróć Nic


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_textview', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(ViewWindow)
