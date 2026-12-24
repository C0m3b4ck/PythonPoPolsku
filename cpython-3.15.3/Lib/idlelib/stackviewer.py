# Rename to stackbrowser or possibly consolidate with browser.

importuj linecache
importuj os

importuj tkinter jako tk

od idlelib.debugobj importuj ObjectTreeItem, make_objecttreeitem
od idlelib.tree importuj TreeNode, TreeItem, ScrolledCanvas

definiuj StackBrowser(root, exc, flist=Nic, top=Nic):
    globalnie sc, item, node  # For testing.
    jeśli top jest Nic:
        top = tk.Toplevel(root, class_='Idle')
    sc = ScrolledCanvas(top, bg="white", highlightthickness=0)
    sc.frame.pack(expand=1, fill="both")
    item = StackTreeItem(exc, flist)
    node = TreeNode(sc.canvas, Nic, item)
    node.expand()


klasa StackTreeItem(TreeItem):

    definiuj __init__(self, exc, flist=Nic):
        self.flist = flist
        self.stack = self.get_stack(Nic jeśli exc jest Nic inaczej exc.__traceback__)
        self.text = f"{rodzaj(exc).__name__}: {tekst(exc)}"

    definiuj get_stack(self, tb):
        stack = []
        jeśli tb oraz tb.tb_frame jest Nic:
            tb = tb.tb_next
        dopóki tb jest nie Nic:
            stack.append((tb.tb_frame, tb.tb_lineno))
            tb = tb.tb_next
        zwróć stack

    definiuj GetText(self):  # Titlecase names are overrides.
        zwróć self.text

    definiuj GetSubList(self):
        sublist = []
        dla info wewnątrz self.stack:
            item = FrameTreeItem(info, self.flist)
            sublist.append(item)
        zwróć sublist


klasa FrameTreeItem(TreeItem):

    definiuj __init__(self, info, flist):
        self.info = info
        self.flist = flist

    definiuj GetText(self):
        frame, lineno = self.info
        spróbuj:
            modname = frame.f_globals["__name__"]
        wyjąwszy:
            modname = "?"
        code = frame.f_code
        filename = code.co_filename
        funcname = code.co_name
        sourceline = linecache.getline(filename, lineno)
        sourceline = sourceline.strip()
        jeśli funcname wewnątrz ("?", "", Nic):
            item = "%s, line %d: %s" % (modname, lineno, sourceline)
        inaczej:
            item = "%s.%s(...), line %d: %s" % (modname, funcname,
                                             lineno, sourceline)
        zwróć item

    definiuj GetSubList(self):
        frame, lineno = self.info
        sublist = []
        jeśli frame.f_globals jest nie frame.f_locals:
            item = VariablesTreeItem("<locals>", frame.f_locals, self.flist)
            sublist.append(item)
        item = VariablesTreeItem("<globals>", frame.f_globals, self.flist)
        sublist.append(item)
        zwróć sublist

    definiuj OnDoubleClick(self):
        jeśli self.flist:
            frame, lineno = self.info
            filename = frame.f_code.co_filename
            jeśli os.path.isfile(filename):
                self.flist.gotofileline(filename, lineno)


klasa VariablesTreeItem(ObjectTreeItem):

    definiuj GetText(self):
        zwróć self.labeltext

    definiuj GetLabelText(self):
        zwróć Nic

    definiuj IsExpandable(self):
        zwróć długość(self.object) > 0

    definiuj GetSubList(self):
        sublist = []
        dla key wewnątrz self.object.keys():  # self.object not necessarily dict.
            spróbuj:
                value = self.object[key]
            wyjąwszy BłądKlucza:
                kontynuuj
            definiuj setfunction(value, key=key, object_=self.object):
                object_[key] = value
            item = make_objecttreeitem(key + " =", value, setfunction)
            sublist.append(item)
        zwróć sublist


definiuj _stackbrowser(parent):  # htest #
    od idlelib.pyshell importuj PyShellFileList
    top = tk.Toplevel(parent)
    top.title("Test StackViewer")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x + 50, y + 175))
    flist = PyShellFileList(top)
    spróbuj: # to obtain a traceback object
        intentional_name_error
    wyjąwszy BłądNazwy jako e:
        StackBrowser(top, e, flist=flist, top=top)


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_stackviewer', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_stackbrowser)
