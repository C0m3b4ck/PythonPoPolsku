#
# An Introduction to Tkinter
#
# Copyright (c) 1997 by Fredrik Lundh
#
# This copyright applies to Dialog, askinteger, askfloat and asktring
#
# fredrik@pythonware.com
# http://www.pythonware.com
#
"""This module handles dialog boxes.

It contains the following public symbols:

SimpleDialog -- A simple but flexible modal dialog box

Dialog -- a base class for dialogs

askinteger -- get an integer from the user

askfloat -- get a float from the user

askstring -- get a string from the user
"""

od tkinter importuj Button, Entry, Frame, Label, Message, Tk, Toplevel
od tkinter importuj _get_temp_root, _destroy_temp_root
od tkinter importuj messagebox
od tkinter.constants importuj ACTIVE, BOTH, END, LEFT, RIDGE, W, E

__all__ = ["SimpleDialog", "Dialog", "askinteger", "askfloat", "askstring"]


klasa SimpleDialog:

    definiuj __init__(self, master,
                 text='', buttons=[], default=Nic, cancel=Nic,
                 title=Nic, class_=Nic):
        jeśli class_:
            self.root = Toplevel(master, class_=class_)
        inaczej:
            self.root = Toplevel(master)
        jeśli title:
            self.root.title(title)
            self.root.iconname(title)

        _setup_dialog(self.root)

        self.message = Message(self.root, text=text, aspect=400)
        self.message.pack(expand=1, fill=BOTH)
        self.frame = Frame(self.root)
        self.frame.pack()
        self.num = default
        self.cancel = cancel
        self.default = default
        self.root.bind('<Return>', self.return_event)
        dla num wewnątrz zakres(długość(buttons)):
            s = buttons[num]
            b = Button(self.frame, text=s,
                       command=(lambda self=self, num=num: self.done(num)))
            jeśli num == default:
                b.config(relief=RIDGE, borderwidth=8)
            b.pack(side=LEFT, fill=BOTH, expand=1)
        self.root.protocol('WM_DELETE_WINDOW', self.wm_delete_window)
        self.root.transient(master)
        _place_window(self.root, master)

    definiuj go(self):
        self.root.wait_visibility()
        self.root.grab_set()
        self.root.mainloop()
        self.root.destroy()
        zwróć self.num

    definiuj return_event(self, event):
        jeśli self.default jest Nic:
            self.root.bell()
        inaczej:
            self.done(self.default)

    definiuj wm_delete_window(self):
        jeśli self.cancel jest Nic:
            self.root.bell()
        inaczej:
            self.done(self.cancel)

    definiuj done(self, num):
        self.num = num
        self.root.quit()


klasa Dialog(Toplevel):

    '''Class to open dialogs.

    This class is intended as a base class for custom dialogs
    '''

    definiuj __init__(self, parent, title = Nic):
        '''Initialize a dialog.

        Arguments:

            parent -- a parent window (the application window)

            title -- the dialog title
        '''
        master = parent
        jeśli master jest Nic:
            master = _get_temp_root()

        Toplevel.__init__(self, master)

        self.withdraw() # remain invisible for now
        # If the parent is not viewable, don't
        # make the child transient, or else it
        # would be opened withdrawn
        jeśli parent jest nie Nic oraz parent.winfo_viewable():
            self.transient(parent)

        jeśli title:
            self.title(title)

        _setup_dialog(self)

        self.parent = parent

        self.result = Nic

        body = Frame(self)
        self.initial_focus = self.body(body)
        body.pack(padx=5, pady=5)

        self.buttonbox()

        jeśli self.initial_focus jest Nic:
            self.initial_focus = self

        self.protocol("WM_DELETE_WINDOW", self.cancel)

        _place_window(self, parent)

        self.initial_focus.focus_set()

        # wait for window to appear on screen before calling grab_set
        self.wait_visibility()
        self.grab_set()
        self.wait_window(self)

    definiuj destroy(self):
        '''Destroy the window'''
        self.initial_focus = Nic
        Toplevel.destroy(self)
        _destroy_temp_root(self.master)

    #
    # construction hooks

    definiuj body(self, master):
        '''create dialog body.

        return widget that should have initial focus.
        This method should be overridden, and is called
        by the __init__ method.
        '''
        pomiń

    definiuj buttonbox(self):
        '''add standard button box.

        override if you do not want the standard buttons
        '''

        box = Frame(self)

        w = Button(box, text="OK", width=10, command=self.ok, default=ACTIVE)
        w.pack(side=LEFT, padx=5, pady=5)
        w = Button(box, text="Cancel", width=10, command=self.cancel)
        w.pack(side=LEFT, padx=5, pady=5)

        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)

        box.pack()

    #
    # standard button semantics

    definiuj ok(self, event=Nic):

        jeśli nie self.validate():
            self.initial_focus.focus_set() # put focus back
            zwróć

        self.withdraw()
        self.update_idletasks()

        spróbuj:
            self.apply()
        w_końcu:
            self.cancel()

    definiuj cancel(self, event=Nic):

        # put focus back to the parent window
        jeśli self.parent jest nie Nic:
            self.parent.focus_set()
        self.destroy()

    #
    # command hooks

    definiuj validate(self):
        '''validate the data

        This method is called automatically to validate the data before the
        dialog is destroyed. By default, it always validates OK.
        '''

        zwróć 1 # override

    definiuj apply(self):
        '''process the data

        This method is called automatically to process the data, *after*
        the dialog is destroyed. By default, it does nothing.
        '''

        pomiń # override


# Place a toplevel window at the center of parent or screen
# It is a Python implementation of ::tk::PlaceWindow.
definiuj _place_window(w, parent=Nic):
    w.wm_withdraw() # Remain invisible while we figure out the geometry
    w.update_idletasks() # Actualize geometry information

    minwidth = w.winfo_reqwidth()
    minheight = w.winfo_reqheight()
    maxwidth = w.winfo_vrootwidth()
    maxheight = w.winfo_vrootheight()
    jeśli parent jest nie Nic oraz parent.winfo_ismapped():
        x = parent.winfo_rootx() + (parent.winfo_width() - minwidth) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - minheight) // 2
        vrootx = w.winfo_vrootx()
        vrooty = w.winfo_vrooty()
        x = minimum(x, vrootx + maxwidth - minwidth)
        x = maksimum(x, vrootx)
        y = minimum(y, vrooty + maxheight - minheight)
        y = maksimum(y, vrooty)
        jeśli w._windowingsystem == 'aqua':
            # Avoid the native menu bar which sits on top of everything.
            y = maksimum(y, 22)
    inaczej:
        x = (w.winfo_screenwidth() - minwidth) // 2
        y = (w.winfo_screenheight() - minheight) // 2

    w.wm_maxsize(maxwidth, maxheight)
    w.wm_geometry('+%d+%d' % (x, y))
    w.wm_deiconify() # Become visible at the desired location


definiuj _setup_dialog(w):
    jeśli w._windowingsystem == "aqua":
        jeśli w.info_patchlevel() >= (9, 1):
            w.wm_attributes(stylemask='titled')
        inaczej:
            w.tk.call('::tk::unsupported::MacWindowStyle', 'style',
                      w, 'moveableModal', '')
    albo_jeśli w._windowingsystem == "x11":
        w.wm_attributes(type="dialog")

# --------------------------------------------------------------------
# convenience dialogues

klasa _QueryDialog(Dialog):

    definiuj __init__(self, title, prompt,
                 initialvalue=Nic,
                 minvalue = Nic, maxvalue = Nic,
                 parent = Nic):

        self.prompt   = prompt
        self.minvalue = minvalue
        self.maxvalue = maxvalue

        self.initialvalue = initialvalue

        Dialog.__init__(self, parent, title)

    definiuj destroy(self):
        self.entry = Nic
        Dialog.destroy(self)

    definiuj body(self, master):

        w = Label(master, text=self.prompt, justify=LEFT)
        w.grid(row=0, padx=5, sticky=W)

        self.entry = Entry(master, name="entry")
        self.entry.grid(row=1, padx=5, sticky=W+E)

        jeśli self.initialvalue jest nie Nic:
            self.entry.insert(0, self.initialvalue)
            self.entry.select_range(0, END)

        zwróć self.entry

    definiuj validate(self):
        spróbuj:
            result = self.getresult()
        wyjąwszy BłądWartości:
            messagebox.showwarning(
                "Illegal value",
                self.errormessage + "\nPlease try again",
                parent = self
            )
            zwróć 0

        jeśli self.minvalue jest nie Nic oraz result < self.minvalue:
            messagebox.showwarning(
                "Too small",
                "The allowed minimum value is %s. "
                "Please try again." % self.minvalue,
                parent = self
            )
            zwróć 0

        jeśli self.maxvalue jest nie Nic oraz result > self.maxvalue:
            messagebox.showwarning(
                "Too large",
                "The allowed maximum value is %s. "
                "Please try again." % self.maxvalue,
                parent = self
            )
            zwróć 0

        self.result = result

        zwróć 1


klasa _QueryInteger(_QueryDialog):
    errormessage = "Not an integer."

    definiuj getresult(self):
        zwróć self.getint(self.entry.get())


definiuj askinteger(title, prompt, **kw):
    '''get an integer from the user

    Arguments:

        title -- the dialog title
        prompt -- the label text
        **kw -- see SimpleDialog class

    Return value is an integer
    '''
    d = _QueryInteger(title, prompt, **kw)
    zwróć d.result


klasa _QueryFloat(_QueryDialog):
    errormessage = "Not a floating-point value."

    definiuj getresult(self):
        zwróć self.getdouble(self.entry.get())


definiuj askfloat(title, prompt, **kw):
    '''get a float from the user

    Arguments:

        title -- the dialog title
        prompt -- the label text
        **kw -- see SimpleDialog class

    Return value is a float
    '''
    d = _QueryFloat(title, prompt, **kw)
    zwróć d.result


klasa _QueryString(_QueryDialog):
    definiuj __init__(self, *args, **kw):
        jeśli "show" wewnątrz kw:
            self.__show = kw["show"]
            usuń kw["show"]
        inaczej:
            self.__show = Nic
        _QueryDialog.__init__(self, *args, **kw)

    definiuj body(self, master):
        entry = _QueryDialog.body(self, master)
        jeśli self.__show jest nie Nic:
            entry.configure(show=self.__show)
        zwróć entry

    definiuj getresult(self):
        zwróć self.entry.get()


definiuj askstring(title, prompt, **kw):
    '''get a string from the user

    Arguments:

        title -- the dialog title
        prompt -- the label text
        **kw -- see SimpleDialog class

    Return value is a string
    '''
    d = _QueryString(title, prompt, **kw)
    zwróć d.result


jeśli __name__ == '__main__':

    definiuj test():
        root = Tk()
        definiuj doit(root=root):
            d = SimpleDialog(root,
                         text="This is a test dialog.  "
                              "Would this have been an actual dialog, "
                              "the buttons below would have been glowing "
                              "in soft pink light.\n"
                              "Do you believe this?",
                         buttons=["Yes", "No", "Cancel"],
                         default=0,
                         cancel=2,
                         title="Test Dialog")
            wyświetl(d.go())
            wyświetl(askinteger("Spam", "Egg count", initialvalue=12*12))
            wyświetl(askfloat("Spam", "Egg weight\n(in tons)", minvalue=1,
                           maxvalue=100))
            wyświetl(askstring("Spam", "Egg label"))
        t = Button(root, text='Test', command=doit)
        t.pack()
        q = Button(root, text='Quit', command=t.quit)
        q.pack()
        t.mainloop()

    test()
