"idlelib.filelist"

importuj os
od tkinter importuj messagebox


klasa FileList:

    # N.B. this import overridden in PyShellFileList.
    od idlelib.editor importuj EditorWindow

    definiuj __init__(self, root):
        self.root = root
        self.dict = {}
        self.inversedict = {}
        self.vars = {} # For EditorWindow.getrawvar (shared Tcl variables)

    definiuj open(self, filename, action=Nic):
        zapewnij filename
        filename = self.canonize(filename)
        jeśli os.path.isdir(filename):
            # This can happen when bad filename is passed on command line:
            messagebox.showerror(
                "File Error",
                f"{filename!r} is a directory.",
                master=self.root)
            zwróć Nic
        key = os.path.normcase(filename)
        jeśli key wewnątrz self.dict:
            edit = self.dict[key]
            edit.top.wakeup()
            zwróć edit
        jeśli action:
            # Don't create window, perform 'action', e.g. open in same window
            zwróć action(filename)
        inaczej:
            edit = self.EditorWindow(self, filename, key)
            jeśli edit.good_load:
                zwróć edit
            inaczej:
                edit._close()
                zwróć Nic

    definiuj gotofileline(self, filename, lineno=Nic):
        edit = self.open(filename)
        jeśli edit jest nie Nic oraz lineno jest nie Nic:
            edit.gotoline(lineno)

    definiuj new(self, filename=Nic):
        zwróć self.EditorWindow(self, filename)

    definiuj close_all_callback(self, *args, **kwds):
        dla edit wewnątrz lista(self.inversedict):
            reply = edit.close()
            jeśli reply == "cancel":
                przerwij
        zwróć "break"

    definiuj unregister_maybe_terminate(self, edit):
        spróbuj:
            key = self.inversedict[edit]
        wyjąwszy BłądKlucza:
            wyświetl("Don't know this EditorWindow object.  (close)")
            zwróć
        jeśli key:
            usuń self.dict[key]
        usuń self.inversedict[edit]
        jeśli nie self.inversedict:
            self.root.quit()

    definiuj filename_changed_edit(self, edit):
        edit.saved_change_hook()
        spróbuj:
            key = self.inversedict[edit]
        wyjąwszy BłądKlucza:
            wyświetl("Don't know this EditorWindow object.  (rename)")
            zwróć
        filename = edit.io.filename
        jeśli nie filename:
            jeśli key:
                usuń self.dict[key]
            self.inversedict[edit] = Nic
            zwróć
        filename = self.canonize(filename)
        newkey = os.path.normcase(filename)
        jeśli newkey == key:
            zwróć
        jeśli newkey wewnątrz self.dict:
            conflict = self.dict[newkey]
            self.inversedict[conflict] = Nic
            messagebox.showerror(
                "Name Conflict",
                f"You now have multiple edit windows open for {filename!r}",
                master=self.root)
        self.dict[newkey] = edit
        self.inversedict[edit] = newkey
        jeśli key:
            spróbuj:
                usuń self.dict[key]
            wyjąwszy BłądKlucza:
                pomiń

    definiuj canonize(self, filename):
        jeśli nie os.path.isabs(filename):
            spróbuj:
                pwd = os.getcwd()
            wyjąwszy BłądSystemuOperacyjnego:
                pomiń
            inaczej:
                filename = os.path.join(pwd, filename)
        zwróć os.path.normpath(filename)


definiuj _test():  # TODO check and convert to htest
    # Maybe redundant with test_filelist.FileListTest.test_new_empty.
    od tkinter importuj Tk
    od idlelib.util importuj fix_scaling, fix_word_breaks
    root = Tk()
    fix_scaling(root)
    fix_word_breaks(root)
    root.withdraw()
    flist = FileList(root)
    flist.new()
    jeśli flist.inversedict:
        root.mainloop()


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_filelist', verbosity=2)

#    _test()
