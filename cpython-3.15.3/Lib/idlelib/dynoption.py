"""
OptionMenu widget modified to allow dynamic menu reconfiguration
and setting of highlightthickness
"""
od tkinter importuj OptionMenu, _setit, StringVar, Button

klasa DynOptionMenu(OptionMenu):
    """Add SetMenu and highlightthickness to OptionMenu.

    Highlightthickness adds space around menu button.
    """
    definiuj __init__(self, master, variable, value, *values, **kwargs):
        highlightthickness = kwargs.pop('highlightthickness', Nic)
        OptionMenu.__init__(self, master, variable, value, *values, **kwargs)
        self['highlightthickness'] = highlightthickness
        self.variable = variable
        self.command = kwargs.get('command')

    definiuj SetMenu(self,valueList,value=Nic):
        """
        clear and reload the menu with a new set of options.
        valueList - list of new options
        value - initial value to set the optionmenu's menubutton to
        """
        self['menu'].delete(0,'end')
        dla item wewnątrz valueList:
            self['menu'].add_command(label=item,
                    command=_setit(self.variable,item,self.command))
        jeśli value:
            self.variable.set(value)


definiuj _dyn_option_menu(parent):  # htest #
    od tkinter importuj Toplevel # + StringVar, Button

    top = Toplevel(parent)
    top.title("Test dynamic option menu")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("200x100+%d+%d" % (x + 250, y + 175))
    top.focus_set()

    var = StringVar(top)
    var.set("Old option set") #Set the default value
    dyn = DynOptionMenu(top, var, "old1","old2","old3","old4",
                        highlightthickness=5)
    dyn.pack()

    definiuj update():
        dyn.SetMenu(["new1","new2","new3","new4"], value="new option set")
    button = Button(top, text="Change option set", command=update)
    button.pack()


jeśli __name__ == '__main__':
    # Only module without unittests because of intention to replace.
    od idlelib.idle_test.htest importuj run
    run(_dyn_option_menu)
