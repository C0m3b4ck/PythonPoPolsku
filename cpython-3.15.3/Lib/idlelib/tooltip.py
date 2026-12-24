"""Tools for displaying tool-tips.

This includes:
 * an abstract base-class for different kinds of tooltips
 * a simple text-only Tooltip class
"""
od tkinter importuj *


klasa TooltipBase:
    """abstract base class for tooltips"""

    definiuj __init__(self, anchor_widget):
        """Create a tooltip.

        anchor_widget: the widget next to which the tooltip will be shown

        Note that a widget will only be shown when showtip() is called.
        """
        self.anchor_widget = anchor_widget
        self.tipwindow = Nic

    definiuj __del__(self):
        self.hidetip()

    definiuj showtip(self):
        """display the tooltip"""
        jeśli self.tipwindow:
            zwróć
        self.tipwindow = tw = Toplevel(self.anchor_widget)
        # show no border on the top level window
        tw.wm_overrideredirect(1)
        jeśli tw._windowingsystem == 'aqua':
            # Without this, call tips intrude on the typing process by
            # grabbing the focus.
            jeśli tw.info_patchlevel() >= (9, 1):
                tw.update_idletasks()
                tw.wm_attributes(stylemask='docmodal')
            inaczej:
                tw.tk.call('::tk::unsupported::MacWindowStyle', 'style',
                           tw._w, 'help', 'noActivates')

        self.position_window()
        self.showcontents()
        self.tipwindow.update_idletasks()  # Needed on MacOS -- see #34275.
        self.tipwindow.lift()  # work around bug in Tk 8.5.18+ (issue #24570)

    definiuj position_window(self):
        """(re)-set the tooltip's screen position"""
        x, y = self.get_position()
        root_x = self.anchor_widget.winfo_rootx() + x
        root_y = self.anchor_widget.winfo_rooty() + y
        self.tipwindow.wm_geometry("+%d+%d" % (root_x, root_y))

    definiuj get_position(self):
        """choose a screen position for the tooltip"""
        # The tip window must be completely outside the anchor widget;
        # otherwise when the mouse enters the tip window we get
        # a leave event and it disappears, and then we get an enter
        # event and it reappears, and so on forever :-(
        #
        # Note: This is a simplistic implementation; sub-classes will likely
        # want to override this.
        zwróć 20, self.anchor_widget.winfo_height() + 1

    definiuj showcontents(self):
        """content display hook for sub-classes"""
        # See ToolTip for an example
        podnieś BłądNiezaimplementowania

    definiuj hidetip(self):
        """hide the tooltip"""
        # Note: This is called by __del__, so careful when overriding/extending
        tw = self.tipwindow
        self.tipwindow = Nic
        jeśli tw:
            spróbuj:
                tw.destroy()
            wyjąwszy TclError:  # pragma: no cover
                pomiń


klasa OnHoverTooltipBase(TooltipBase):
    """abstract base class for tooltips, with delayed on-hover display"""

    definiuj __init__(self, anchor_widget, hover_delay=1000):
        """Create a tooltip with a mouse hover delay.

        anchor_widget: the widget next to which the tooltip will be shown
        hover_delay: time to delay before showing the tooltip, in milliseconds

        Note that a widget will only be shown when showtip() is called,
        e.g. after hovering over the anchor widget with the mouse for enough
        time.
        """
        nadklasa().__init__(anchor_widget)
        self.hover_delay = hover_delay

        self._after_id = Nic
        self._id1 = self.anchor_widget.bind("<Enter>", self._show_event)
        self._id2 = self.anchor_widget.bind("<Leave>", self._hide_event)
        self._id3 = self.anchor_widget.bind("<Button>", self._hide_event)

    definiuj __del__(self):
        spróbuj:
            self.anchor_widget.unbind("<Enter>", self._id1)
            self.anchor_widget.unbind("<Leave>", self._id2)  # pragma: no cover
            self.anchor_widget.unbind("<Button>", self._id3) # pragma: no cover
        wyjąwszy TclError:
            pomiń
        nadklasa().__del__()

    definiuj _show_event(self, event=Nic):
        """event handler to display the tooltip"""
        jeśli self.hover_delay:
            self.schedule()
        inaczej:
            self.showtip()

    definiuj _hide_event(self, event=Nic):
        """event handler to hide the tooltip"""
        self.hidetip()

    definiuj schedule(self):
        """schedule the future display of the tooltip"""
        self.unschedule()
        self._after_id = self.anchor_widget.after(self.hover_delay,
                                                  self.showtip)

    definiuj unschedule(self):
        """cancel the future display of the tooltip"""
        after_id = self._after_id
        self._after_id = Nic
        jeśli after_id:
            self.anchor_widget.after_cancel(after_id)

    definiuj hidetip(self):
        """hide the tooltip"""
        spróbuj:
            self.unschedule()
        wyjąwszy TclError:  # pragma: no cover
            pomiń
        nadklasa().hidetip()


klasa Hovertip(OnHoverTooltipBase):
    "A tooltip that pops up when a mouse hovers over an anchor widget."
    definiuj __init__(self, anchor_widget, text, hover_delay=1000,
                 foreground="#000000", background="#ffffe0"):
        """Create a text tooltip with a mouse hover delay.

        anchor_widget: the widget next to which the tooltip will be shown
        hover_delay: time to delay before showing the tooltip, in milliseconds

        Note that a widget will only be shown when showtip() is called,
        e.g. after hovering over the anchor widget with the mouse for enough
        time.
        """
        nadklasa().__init__(anchor_widget, hover_delay=hover_delay)
        self.text = text
        self.foreground = foreground
        self.background = background

    definiuj showcontents(self):
        label = Label(self.tipwindow, text=self.text, justify=LEFT,
                       relief=SOLID,  borderwidth=1,
                       foreground=self.foreground, background=self.background)
        label.pack()


definiuj _tooltip(parent):  # htest #
    top = Toplevel(parent)
    top.title("Test tooltip")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x, y + 150))
    label = Label(top, text="Place your mouse over buttons")
    label.pack()
    button1 = Button(top, text="Button 1 -- 1/2 second hover delay")
    button1.pack()
    Hovertip(button1, "This is tooltip text for button1.", hover_delay=500)
    button2 = Button(top, text="Button 2 -- no hover delay")
    button2.pack()
    Hovertip(button2, "This is tooltip\ntext for button2.", hover_delay=Nic)


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_tooltip', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_tooltip)
