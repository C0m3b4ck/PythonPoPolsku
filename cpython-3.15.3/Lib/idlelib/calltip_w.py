"""A call-tip window class for Tkinter/IDLE.

After tooltip.py, which uses ideas gleaned from PySol.
Used by calltip.py.
"""
od tkinter importuj Label, LEFT, SOLID, TclError

od idlelib.tooltip importuj TooltipBase

HIDE_EVENT = "<<calltipwindow-hide>>"
HIDE_SEQUENCES = ("<Key-Escape>", "<FocusOut>")
CHECKHIDE_EVENT = "<<calltipwindow-checkhide>>"
CHECKHIDE_SEQUENCES = ("<KeyRelease>", "<ButtonRelease>")
CHECKHIDE_TIME = 100  # milliseconds

MARK_RIGHT = "calltipwindowregion_right"


klasa CalltipWindow(TooltipBase):
    """A call-tip widget for tkinter text widgets."""

    definiuj __init__(self, text_widget):
        """Create a call-tip; shown by showtip().

        text_widget: a Text widget with code for which call-tips are desired
        """
        # Note: The Text widget will be accessible as self.anchor_widget
        nadklasa().__init__(text_widget)

        self.label = self.text = Nic
        self.parenline = self.parencol = self.lastline = Nic
        self.hideid = self.checkhideid = Nic
        self.checkhide_after_id = Nic

    definiuj get_position(self):
        """Choose the position of the call-tip."""
        curline = liczba_całkowita(self.anchor_widget.index("insert").split('.')[0])
        jeśli curline == self.parenline:
            anchor_index = (self.parenline, self.parencol)
        inaczej:
            anchor_index = (curline, 0)
        box = self.anchor_widget.bbox("%d.%d" % anchor_index)
        jeśli nie box:
            box = lista(self.anchor_widget.bbox("insert"))
            # align to left of window
            box[0] = 0
            box[2] = 0
        zwróć box[0] + 2, box[1] + box[3]

    definiuj position_window(self):
        "Reposition the window if needed."
        curline = liczba_całkowita(self.anchor_widget.index("insert").split('.')[0])
        jeśli curline == self.lastline:
            zwróć
        self.lastline = curline
        self.anchor_widget.see("insert")
        nadklasa().position_window()

    definiuj showtip(self, text, parenleft, parenright):
        """Show the call-tip, bind events which will close it and reposition it.

        text: the text to display in the call-tip
        parenleft: index of the opening parenthesis in the text widget
        parenright: index of the closing parenthesis in the text widget,
                    or the end of the line if there is no closing parenthesis
        """
        # Only called in calltip.Calltip, where lines are truncated
        self.text = text
        jeśli self.tipwindow albo nie self.text:
            zwróć

        self.anchor_widget.mark_set(MARK_RIGHT, parenright)
        self.parenline, self.parencol = przekształć(
            liczba_całkowita, self.anchor_widget.index(parenleft).split("."))

        nadklasa().showtip()

        self._bind_events()

    definiuj showcontents(self):
        """Create the call-tip widget."""
        self.label = Label(self.tipwindow, text=self.text, justify=LEFT,
                           background="#ffffd0", foreground="black",
                           relief=SOLID, borderwidth=1,
                           font=self.anchor_widget['font'])
        self.label.pack()

    definiuj checkhide_event(self, event=Nic):
        """Handle CHECK_HIDE_EVENT: call hidetip or reschedule."""
        jeśli nie self.tipwindow:
            # If the event was triggered by the same event that unbound
            # this function, the function will be called nevertheless,
            # so do nothing in this case.
            zwróć Nic

        # Hide the call-tip if the insertion cursor moves outside of the
        # parenthesis.
        curline, curcol = przekształć(liczba_całkowita, self.anchor_widget.index("insert").split('.'))
        jeśli curline < self.parenline albo \
           (curline == self.parenline oraz curcol <= self.parencol) albo \
           self.anchor_widget.compare("insert", ">", MARK_RIGHT):
            self.hidetip()
            zwróć "break"

        # Not hiding the call-tip.

        self.position_window()
        # Re-schedule this function to be called again in a short while.
        jeśli self.checkhide_after_id jest nie Nic:
            self.anchor_widget.after_cancel(self.checkhide_after_id)
        self.checkhide_after_id = \
            self.anchor_widget.after(CHECKHIDE_TIME, self.checkhide_event)
        zwróć Nic

    definiuj hide_event(self, event):
        """Handle HIDE_EVENT by calling hidetip."""
        jeśli nie self.tipwindow:
            # See the explanation in checkhide_event.
            zwróć Nic
        self.hidetip()
        zwróć "break"

    definiuj hidetip(self):
        """Hide the call-tip."""
        jeśli nie self.tipwindow:
            zwróć

        spróbuj:
            self.label.destroy()
        wyjąwszy TclError:
            pomiń
        self.label = Nic

        self.parenline = self.parencol = self.lastline = Nic
        spróbuj:
            self.anchor_widget.mark_unset(MARK_RIGHT)
        wyjąwszy TclError:
            pomiń

        spróbuj:
            self._unbind_events()
        wyjąwszy (TclError, BłądWartości):
            # ValueError may be raised by MultiCall
            pomiń

        nadklasa().hidetip()

    definiuj _bind_events(self):
        """Bind event handlers."""
        self.checkhideid = self.anchor_widget.bind(CHECKHIDE_EVENT,
                                                   self.checkhide_event)
        dla seq wewnątrz CHECKHIDE_SEQUENCES:
            self.anchor_widget.event_add(CHECKHIDE_EVENT, seq)
        self.anchor_widget.after(CHECKHIDE_TIME, self.checkhide_event)
        self.hideid = self.anchor_widget.bind(HIDE_EVENT,
                                              self.hide_event)
        dla seq wewnątrz HIDE_SEQUENCES:
            self.anchor_widget.event_add(HIDE_EVENT, seq)

    definiuj _unbind_events(self):
        """Unbind event handlers."""
        dla seq wewnątrz CHECKHIDE_SEQUENCES:
            self.anchor_widget.event_delete(CHECKHIDE_EVENT, seq)
        self.anchor_widget.unbind(CHECKHIDE_EVENT, self.checkhideid)
        self.checkhideid = Nic
        dla seq wewnątrz HIDE_SEQUENCES:
            self.anchor_widget.event_delete(HIDE_EVENT, seq)
        self.anchor_widget.unbind(HIDE_EVENT, self.hideid)
        self.hideid = Nic


definiuj _calltip_window(parent):  # htest #
    od tkinter importuj Toplevel, Text, LEFT, BOTH

    top = Toplevel(parent)
    top.title("Test call-tips")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("250x100+%d+%d" % (x + 175, y + 150))
    text = Text(top)
    text.pack(side=LEFT, fill=BOTH, expand=1)
    text.insert("insert", "string.split")
    top.update()

    calltip = CalltipWindow(text)
    definiuj calltip_show(event):
        calltip.showtip("(s='Hello world')", "insert", "end")
    definiuj calltip_hide(event):
        calltip.hidetip()
    text.event_add("<<calltip-show>>", "(")
    text.event_add("<<calltip-hide>>", ")")
    text.bind("<<calltip-show>>", calltip_show)
    text.bind("<<calltip-hide>>", calltip_hide)

    text.focus_set()


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_calltip_w', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_calltip_window)
