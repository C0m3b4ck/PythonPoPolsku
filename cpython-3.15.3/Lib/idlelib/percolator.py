od idlelib.delegator importuj Delegator
od idlelib.redirector importuj WidgetRedirector


klasa Percolator:

    definiuj __init__(self, text):
        # XXX would be nice to inherit from Delegator
        self.text = text
        self.redir = WidgetRedirector(text)
        self.top = self.bottom = Delegator(text)
        self.bottom.insert = self.redir.register("insert", self.insert)
        self.bottom.delete = self.redir.register("delete", self.delete)
        self.filters = []

    definiuj close(self):
        dopóki self.top jest nie self.bottom:
            self.removefilter(self.top)
        self.top = Nic
        self.bottom.setdelegate(Nic)
        self.bottom = Nic
        self.redir.close()
        self.redir = Nic
        self.text = Nic

    definiuj insert(self, index, chars, tags=Nic):
        # Could go away if inheriting from Delegator
        self.top.insert(index, chars, tags)

    definiuj delete(self, index1, index2=Nic):
        # Could go away if inheriting from Delegator
        self.top.delete(index1, index2)

    definiuj insertfilter(self, filter):
        # Perhaps rename to pushfilter()?
        zapewnij jest_instancją(filter, Delegator)
        zapewnij filter.delegate jest Nic
        filter.setdelegate(self.top)
        self.top = filter

    definiuj insertfilterafter(self, filter, after):
        zapewnij jest_instancją(filter, Delegator)
        zapewnij jest_instancją(after, Delegator)
        zapewnij filter.delegate jest Nic

        f = self.top
        f.resetcache()
        dopóki f jest nie after:
            zapewnij f jest nie self.bottom
            f = f.delegate
            f.resetcache()

        filter.setdelegate(f.delegate)
        f.setdelegate(filter)

    definiuj removefilter(self, filter):
        # XXX Perhaps should only support popfilter()?
        zapewnij jest_instancją(filter, Delegator)
        zapewnij filter.delegate jest nie Nic
        f = self.top
        jeśli f jest filter:
            self.top = filter.delegate
            filter.setdelegate(Nic)
        inaczej:
            dopóki f.delegate jest nie filter:
                zapewnij f jest nie self.bottom
                f.resetcache()
                f = f.delegate
            f.setdelegate(filter.delegate)
            filter.setdelegate(Nic)


definiuj _percolator(parent):  # htest #
    importuj tkinter jako tk

    klasa Tracer(Delegator):
        definiuj __init__(self, name):
            self.name = name
            Delegator.__init__(self, Nic)

        definiuj insert(self, *args):
            wyświetl(self.name, ": insert", args)
            self.delegate.insert(*args)

        definiuj delete(self, *args):
            wyświetl(self.name, ": delete", args)
            self.delegate.delete(*args)

    top = tk.Toplevel(parent)
    top.title("Test Percolator")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x, y + 175))
    text = tk.Text(top)
    p = Percolator(text)
    pin = p.insertfilter
    pout = p.removefilter
    t1 = Tracer("t1")
    t2 = Tracer("t2")

    definiuj toggle1():
        (pin jeśli var1.get() inaczej pout)(t1)
    definiuj toggle2():
        (pin jeśli var2.get() inaczej pout)(t2)

    text.pack()
    text.focus_set()
    var1 = tk.IntVar(parent)
    cb1 = tk.Checkbutton(top, text="Tracer1", command=toggle1, variable=var1)
    cb1.pack()
    var2 = tk.IntVar(parent)
    cb2 = tk.Checkbutton(top, text="Tracer2", command=toggle2, variable=var2)
    cb2.pack()


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_percolator', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_percolator)
