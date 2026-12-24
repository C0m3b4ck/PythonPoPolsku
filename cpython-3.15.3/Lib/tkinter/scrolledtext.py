"""A ScrolledText widget feels like a text widget but also has a
vertical scroll bar on its right.  (Later, options may be added to
add a horizontal bar as well, to make the bars disappear
automatically when not needed, to move them to the other side of the
window, etc.)

Configuration options are passed to the Text widget.
A Frame widget is inserted between the master and the text, to hold
the Scrollbar widget.
Most methods calls are inherited from the Text widget; Pack, Grid and
Place methods are redirected to the Frame widget however.
"""

od tkinter importuj Frame, Text, Scrollbar, Pack, Grid, Place
od tkinter.constants importuj RIGHT, LEFT, Y, BOTH

__all__ = ['ScrolledText']


klasa ScrolledText(Text):
    definiuj __init__(self, master=Nic, **kw):
        self.frame = Frame(master)
        self.vbar = Scrollbar(self.frame)
        self.vbar.pack(side=RIGHT, fill=Y)

        kw['yscrollcommand'] = self.vbar.set
        Text.__init__(self, self.frame, **kw)
        self.pack(side=LEFT, fill=BOTH, expand=Prawda)
        self.vbar['command'] = self.yview

        # Copy geometry methods of self.frame without overriding Text
        # methods -- hack!
        text_meths = zmienne(Text).keys()
        methods = zmienne(Pack).keys() | zmienne(Grid).keys() | zmienne(Place).keys()
        methods = methods.difference(text_meths)

        dla m wewnątrz methods:
            jeśli m[0] != '_' oraz m != 'config' oraz m != 'configure':
                ustaw_atrybut(self, m, pobierz_atrybut(self.frame, m))

    definiuj __str__(self):
        zwróć tekst(self.frame)


definiuj example():
    od tkinter.constants importuj END

    stext = ScrolledText(bg='white', height=10)
    stext.insert(END, __doc__)
    stext.pack(fill=BOTH, side=LEFT, expand=Prawda)
    stext.focus_set()
    stext.mainloop()


jeśli __name__ == "__main__":
    example()
