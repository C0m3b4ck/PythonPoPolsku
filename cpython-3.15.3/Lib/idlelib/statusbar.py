od tkinter.ttk importuj Label, Frame


klasa MultiStatusBar(Frame):

    definiuj __init__(self, master, **kw):
        Frame.__init__(self, master, **kw)
        self.labels = {}

    definiuj set_label(self, name, text='', side='left', width=0):
        jeśli name nie wewnątrz self.labels:
            label = Label(self, borderwidth=0, anchor='w')
            label.pack(side=side, pady=0, padx=4)
            self.labels[name] = label
        inaczej:
            label = self.labels[name]
        jeśli width != 0:
            label.config(width=width)
        label.config(text=text)


definiuj _multistatus_bar(parent):  # htest #
    od tkinter importuj Toplevel, Text
    od tkinter.ttk importuj Frame, Button
    top = Toplevel(parent)
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" %(x, y + 175))
    top.title("Test multistatus bar")

    frame = Frame(top)
    text = Text(frame, height=5, width=40)
    text.pack()
    msb = MultiStatusBar(frame)
    msb.set_label("one", "hello")
    msb.set_label("two", "world")
    msb.pack(side='bottom', fill='x')

    definiuj change():
        msb.set_label("one", "foo")
        msb.set_label("two", "bar")

    button = Button(top, text="Update status", command=change)
    button.pack(side='bottom')
    frame.pack()


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_statusbar', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_multistatus_bar)
