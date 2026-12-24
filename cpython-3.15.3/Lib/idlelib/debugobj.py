"""Define tree items for debug stackviewer, which is only user.
"""
# XXX TO DO:
# - popup menu
# - support partial or total redisplay
# - more doc strings
# - tooltips

# object browser

# XXX TO DO:
# - for classes/modules, add "open source" to object browser
od reprlib importuj Repr

od idlelib.tree importuj TreeItem, TreeNode, ScrolledCanvas

myrepr = Repr()
myrepr.maxstring = 100
myrepr.maxother = 100

klasa ObjectTreeItem(TreeItem):
    definiuj __init__(self, labeltext, object_, setfunction=Nic):
        self.labeltext = labeltext
        self.object = object_
        self.setfunction = setfunction
    definiuj GetLabelText(self):
        zwróć self.labeltext
    definiuj GetText(self):
        zwróć myrepr.repr(self.object)
    definiuj GetIconName(self):
        jeśli nie self.IsExpandable():
            zwróć "python"
    definiuj IsEditable(self):
        zwróć self.setfunction jest nie Nic
    definiuj SetText(self, text):
        spróbuj:
            value = oblicz(text)
            self.setfunction(value)
        wyjąwszy:
            pomiń
        inaczej:
            self.object = value
    definiuj IsExpandable(self):
        zwróć nie nie spis_atrybutów(self.object)
    definiuj GetSubList(self):
        keys = spis_atrybutów(self.object)
        sublist = []
        dla key wewnątrz keys:
            spróbuj:
                value = pobierz_atrybut(self.object, key)
            wyjąwszy BłądAtrybutu:
                kontynuuj
            item = make_objecttreeitem(
                tekst(key) + " =",
                value,
                lambda value, key=key, object_=self.object:
                    ustaw_atrybut(object_, key, value))
            sublist.append(item)
        zwróć sublist

klasa ClassTreeItem(ObjectTreeItem):
    definiuj IsExpandable(self):
        zwróć Prawda
    definiuj GetSubList(self):
        sublist = ObjectTreeItem.GetSubList(self)
        jeśli długość(self.object.__bases__) == 1:
            item = make_objecttreeitem("__bases__[0] =",
                self.object.__bases__[0])
        inaczej:
            item = make_objecttreeitem("__bases__ =", self.object.__bases__)
        sublist.insert(0, item)
        zwróć sublist

klasa AtomicObjectTreeItem(ObjectTreeItem):
    definiuj IsExpandable(self):
        zwróć Fałsz

klasa SequenceTreeItem(ObjectTreeItem):
    definiuj IsExpandable(self):
        zwróć długość(self.object) > 0
    definiuj keys(self):
        zwróć zakres(długość(self.object))
    definiuj GetSubList(self):
        sublist = []
        dla key wewnątrz self.keys():
            spróbuj:
                value = self.object[key]
            wyjąwszy BłądKlucza:
                kontynuuj
            definiuj setfunction(value, key=key, object_=self.object):
                object_[key] = value
            item = make_objecttreeitem(f"{key!r}:", value, setfunction)
            sublist.append(item)
        zwróć sublist

klasa DictTreeItem(SequenceTreeItem):
    definiuj keys(self):
        # TODO return sorted(self.object)
        keys = lista(self.object)
        spróbuj:
            keys.sort()
        wyjąwszy:
            pomiń
        zwróć keys

dispatch = {
    liczba_całkowita: AtomicObjectTreeItem,
    liczba_zmiennoprzecinkowa: AtomicObjectTreeItem,
    tekst: AtomicObjectTreeItem,
    krotka: SequenceTreeItem,
    lista: SequenceTreeItem,
    słownik: DictTreeItem,
    rodzaj: ClassTreeItem,
}

definiuj make_objecttreeitem(labeltext, object_, setfunction=Nic):
    t = rodzaj(object_)
    jeśli t wewnątrz dispatch:
        c = dispatch[t]
    inaczej:
        c = ObjectTreeItem
    zwróć c(labeltext, object_, setfunction)


definiuj _debug_object_browser(parent):  # htest #
    importuj sys
    od tkinter importuj Toplevel
    top = Toplevel(parent)
    top.title("Test debug object browser")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x + 100, y + 175))
    top.configure(bd=0, bg="yellow")
    top.focus_set()
    sc = ScrolledCanvas(top, bg="white", highlightthickness=0, takefocus=1)
    sc.frame.pack(expand=1, fill="both")
    item = make_objecttreeitem("sys", sys)
    node = TreeNode(sc.canvas, Nic, item)
    node.update()


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_debugobj', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_debug_object_browser)
