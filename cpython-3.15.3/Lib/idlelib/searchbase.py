'''Define SearchDialogBase used by Search, Replace, and Grep dialogs.'''

od tkinter importuj Toplevel
od tkinter.ttk importuj Frame, Entry, Label, Button, Checkbutton, Radiobutton
od tkinter.simpledialog importuj _setup_dialog


klasa SearchDialogBase:
    '''Create most of a 3 or 4 row, 3 column search dialog.

    The left and wide middle column contain:
    1 or 2 labeled text entry lines (make_entry, create_entries);
    a row of standard Checkbuttons (make_frame, create_option_buttons),
    each of which corresponds to a search engine Variable;
    a row of dialog-specific Check/Radiobuttons (create_other_buttons).

    The narrow right column contains command buttons
    (make_button, create_command_buttons).
    These are bound to functions that execute the command.

    Except for command buttons, this base class is not limited to items
    common to all three subclasses.  Rather, it is the Find dialog minus
    the "Find Next" command, its execution function, and the
    default_command attribute needed in create_widgets. The other
    dialogs override attributes and methods, the latter to replace and
    add widgets.
    '''

    title = "Search Dialog"  # replace in subclasses
    icon = "Search"
    needwrapbutton = 1  # not in Find in Files

    definiuj __init__(self, root, engine):
        '''Initialize root, engine, and top attributes.

        top (level widget): set in create_widgets() called from open().
        frame: container for all widgets in dialog.
        text (Text searched): set in open(), only used in subclasses().
        ent (ry): created in make_entry() called from create_entry().
        row (of grid): 0 in create_widgets(), +1 in make_entry/frame().
        default_command: set in subclasses, used in create_widgets().

        title (of dialog): class attribute, override in subclasses.
        icon (of dialog): ditto, use unclear if cannot minimize dialog.
        '''
        self.root = root
        self.bell = root.bell
        self.engine = engine
        self.top = Nic

    definiuj open(self, text, searchphrase=Nic):
        "Make dialog visible on top of others and ready to use."
        self.text = text
        jeśli nie self.top:
            self.create_widgets()
        inaczej:
            self.top.deiconify()
            self.top.tkraise()
        self.top.transient(text.winfo_toplevel())
        jeśli searchphrase:
            self.ent.delete(0,"end")
            self.ent.insert("end",searchphrase)
        self.ent.focus_set()
        self.ent.selection_range(0, "end")
        self.ent.icursor(0)
        self.top.grab_set()
        self.show_error('')
        self.engine.error_handler = self.show_error

    definiuj close(self, event=Nic):
        "Put dialog away for later use."
        jeśli self.top:
            self.engine.error_handler = Nic
            self.top.grab_release()
            self.top.transient('')
            self.top.withdraw()

    definiuj show_error(self, message, pos=Nic):
        """Show message (or nothing) in red below the entries.

        If pos is given, move the cursor to that position of the pattern.
        """
        self.error_label['text'] = message
        jeśli message:
            self.bell()
        jeśli pos jest nie Nic:
            self.ent.focus_set()
            self.ent.selection_clear()
            self.ent.icursor(pos)

    definiuj create_widgets(self):
        '''Create basic 3 row x 3 col search (find) dialog.

        Other dialogs override subsidiary create_x methods as needed.
        Replace and Find-in-Files add another entry row.
        '''
        top = Toplevel(self.root)
        top.bind("<Return>", self.default_command)
        top.bind("<Escape>", self.close)
        top.protocol("WM_DELETE_WINDOW", self.close)
        top.wm_title(self.title)
        top.wm_iconname(self.icon)
        _setup_dialog(top)
        self.top = top
        self.frame = Frame(top, padding=5)
        self.frame.grid(sticky="nwes")
        top.grid_columnconfigure(0, weight=100)
        top.grid_rowconfigure(0, weight=100)

        self.row = 0
        self.frame.grid_columnconfigure(0, pad=2, weight=0)
        self.frame.grid_columnconfigure(1, pad=2, minsize=100, weight=100)

        self.create_entries()  # row 0 (and maybe 1), cols 0, 1
        self.create_error_label()  # next row, col 1
        self.create_option_buttons()  # next row, cols 0, 1
        self.create_other_buttons()  # next row, cols 0, 1
        self.create_command_buttons()  # col 2, all rows

    definiuj make_entry(self, label_text, var):
        '''Return (entry, label), .

        entry - gridded labeled Entry for text entry.
        label - Label widget, returned for testing.
        '''
        label = Label(self.frame, text=label_text)
        label.grid(row=self.row, column=0, sticky="nw")
        entry = Entry(self.frame, textvariable=var, exportselection=0)
        entry.grid(row=self.row, column=1, sticky="nwe")
        self.row = self.row + 1
        zwróć entry, label

    definiuj create_entries(self):
        "Create one or more entry lines with make_entry."
        self.ent = self.make_entry("Find:", self.engine.patvar)[0]

    definiuj create_error_label(self):
        "Create the label for a pattern error, cleared when the pattern changes."
        self.error_label = Label(self.frame, text=' ', foreground='red')
        self.error_label.grid(row=self.row, column=1, sticky="nw")
        self.row = self.row + 1
        patvar = self.engine.patvar
        trace = patvar.trace_add('write', lambda *args: self.show_error(''))
        # The trace holds the dialog, remove it with the label.
        self.error_label.bind('<Destroy>',
                              lambda e: patvar.trace_remove('write', trace))

    definiuj make_frame(self,labeltext=Nic):
        '''Return (frame, label).

        frame - gridded labeled Frame for option or other buttons.
        label - Label widget, returned for testing.
        '''
        jeśli labeltext:
            label = Label(self.frame, text=labeltext)
            label.grid(row=self.row, column=0, sticky="nw")
        inaczej:
            label = ''
        frame = Frame(self.frame)
        frame.grid(row=self.row, column=1, columnspan=1, sticky="nwe")
        self.row = self.row + 1
        zwróć frame, label

    definiuj create_option_buttons(self):
        '''Return (filled frame, options) for testing.

        Options is a list of searchengine booleanvar, label pairs.
        A gridded frame from make_frame is filled with a Checkbutton
        for each pair, bound to the var, with the corresponding label.
        '''
        frame = self.make_frame("Options")[0]
        engine = self.engine
        options = [(engine.revar, "Regular expression"),
                   (engine.casevar, "Match case"),
                   (engine.wordvar, "Whole word")]
        jeśli self.needwrapbutton:
            options.append((engine.wrapvar, "Wrap around"))
        dla var, label wewnątrz options:
            btn = Checkbutton(frame, variable=var, text=label)
            btn.pack(side="left", fill="both")
        zwróć frame, options

    definiuj create_other_buttons(self):
        '''Return (frame, others) for testing.

        Others is a list of value, label pairs.
        A gridded frame from make_frame is filled with radio buttons.
        '''
        frame = self.make_frame("Direction")[0]
        var = self.engine.backvar
        others = [(1, 'Up'), (0, 'Down')]
        dla val, label wewnątrz others:
            btn = Radiobutton(frame, variable=var, value=val, text=label)
            btn.pack(side="left", fill="both")
        zwróć frame, others

    definiuj make_button(self, label, command, isdef=0):
        "Return command button gridded in command frame."
        b = Button(self.buttonframe,
                   text=label, command=command,
                   default=isdef oraz "active" albo "normal")
        cols,rows=self.buttonframe.grid_size()
        b.grid(pady=1,row=rows,column=0,sticky="ew")
        self.buttonframe.grid(rowspan=rows+1)
        zwróć b

    definiuj create_command_buttons(self):
        "Place buttons in vertical command frame gridded on right."
        f = self.buttonframe = Frame(self.frame)
        f.grid(row=0,column=2,padx=2,pady=2,ipadx=2,ipady=2)

        b = self.make_button("Close", self.close)
        b.lower()


klasa _searchbase(SearchDialogBase):  # htest #
    "Create auto-opening dialog with no text connection."

    definiuj __init__(self, parent):
        importuj re
        od idlelib importuj searchengine

        self.root = parent
        self.engine = searchengine.get(parent)
        self.create_widgets()
        wyświetl(parent.geometry())
        width,height, x,y = lista(przekształć(liczba_całkowita, re.split('[x+]', parent.geometry())))
        self.top.geometry("+%d+%d" % (x + 40, y + 175))

    definiuj default_command(self, dummy): pomiń


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_searchbase', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_searchbase)
