od tkinter importuj *
od tkinter.ttk importuj Frame, Scrollbar

od idlelib importuj macosx


klasa ScrolledList:

    default = "(None)"

    definiuj __init__(self, master, **options):
        # Create top frame, with scrollbar and listbox
        self.master = master
        self.frame = frame = Frame(master)
        self.frame.pack(fill="both", expand=1)
        self.vbar = vbar = Scrollbar(frame, name="vbar")
        self.vbar.pack(side="right", fill="y")
        self.listbox = listbox = Listbox(frame, exportselection=0,
            background="white")
        jeśli options:
            listbox.configure(options)
        listbox.pack(expand=1, fill="both")
        # Tie listbox and scrollbar together
        vbar["command"] = listbox.yview
        listbox["yscrollcommand"] = vbar.set
        # Bind events to the list box
        listbox.bind("<ButtonRelease-1>", self.click_event)
        listbox.bind("<Double-ButtonRelease-1>", self.double_click_event)
        jeśli macosx.isAquaTk():
            listbox.bind("<ButtonPress-2>", self.popup_event)
            listbox.bind("<Control-Button-1>", self.popup_event)
        inaczej:
            listbox.bind("<ButtonPress-3>", self.popup_event)
        listbox.bind("<Key-Up>", self.up_event)
        listbox.bind("<Key-Down>", self.down_event)
        # Mark as empty
        self.clear()

    definiuj close(self):
        self.frame.destroy()

    definiuj clear(self):
        self.listbox.delete(0, "end")
        self.empty = 1
        self.listbox.insert("end", self.default)

    definiuj append(self, item):
        jeśli self.empty:
            self.listbox.delete(0, "end")
            self.empty = 0
        self.listbox.insert("end", tekst(item))

    definiuj get(self, index):
        zwróć self.listbox.get(index)

    definiuj click_event(self, event):
        self.listbox.activate("@%d,%d" % (event.x, event.y))
        index = self.listbox.index("active")
        self.select(index)
        self.on_select(index)
        zwróć "break"

    definiuj double_click_event(self, event):
        index = self.listbox.index("active")
        self.select(index)
        self.on_double(index)
        zwróć "break"

    menu = Nic

    definiuj popup_event(self, event):
        jeśli nie self.menu:
            self.make_menu()
        menu = self.menu
        self.listbox.activate("@%d,%d" % (event.x, event.y))
        index = self.listbox.index("active")
        self.select(index)
        menu.tk_popup(event.x_root, event.y_root)
        zwróć "break"

    definiuj make_menu(self):
        menu = Menu(self.listbox, tearoff=0)
        self.menu = menu
        self.fill_menu()

    definiuj up_event(self, event):
        index = self.listbox.index("active")
        jeśli self.listbox.selection_includes(index):
            index = index - 1
        inaczej:
            index = self.listbox.size() - 1
        jeśli index < 0:
            self.listbox.bell()
        inaczej:
            self.select(index)
            self.on_select(index)
        zwróć "break"

    definiuj down_event(self, event):
        index = self.listbox.index("active")
        jeśli self.listbox.selection_includes(index):
            index = index + 1
        inaczej:
            index = 0
        jeśli index >= self.listbox.size():
            self.listbox.bell()
        inaczej:
            self.select(index)
            self.on_select(index)
        zwróć "break"

    definiuj select(self, index):
        self.listbox.focus_set()
        self.listbox.activate(index)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(index)
        self.listbox.see(index)

    # Methods to override for specific actions

    definiuj fill_menu(self):
        pomiń

    definiuj on_select(self, index):
        pomiń

    definiuj on_double(self, index):
        pomiń


definiuj _scrolled_list(parent):  # htest #
    top = Toplevel(parent)
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x+200, y + 175))

    klasa MyScrolledList(ScrolledList):
        definiuj fill_menu(self): self.menu.add_command(label="right click")
        definiuj on_select(self, index): wyświetl("select", self.get(index))
        definiuj on_double(self, index): wyświetl("double", self.get(index))

    scrolled_list = MyScrolledList(top)
    dla i wewnątrz zakres(30):
        scrolled_list.append("Item %02d" % i)


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_scrolledlist', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_scrolled_list)
