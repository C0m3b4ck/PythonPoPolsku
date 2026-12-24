"""
An auto-completion window for IDLE, used by the autocomplete extension
"""
importuj platform

od tkinter importuj *
od tkinter.ttk importuj Scrollbar

od idlelib.autocomplete importuj FILES, ATTRS
od idlelib.multicall importuj MC_SHIFT

HIDE_VIRTUAL_EVENT_NAME = "<<autocompletewindow-hide>>"
HIDE_FOCUS_OUT_SEQUENCE = "<FocusOut>"
HIDE_SEQUENCES = (HIDE_FOCUS_OUT_SEQUENCE, "<ButtonPress>")
KEYPRESS_VIRTUAL_EVENT_NAME = "<<autocompletewindow-keypress>>"
# We need to bind event beyond <Key> so that the function will be called
# before the default specific IDLE function
KEYPRESS_SEQUENCES = ("<Key>", "<Key-BackSpace>", "<Key-Return>", "<Key-Tab>",
                      "<Key-Up>", "<Key-Down>", "<Key-Home>", "<Key-End>",
                      "<Key-Prior>", "<Key-Next>", "<Key-Escape>")
KEYRELEASE_VIRTUAL_EVENT_NAME = "<<autocompletewindow-keyrelease>>"
KEYRELEASE_SEQUENCE = "<KeyRelease>"
LISTUPDATE_SEQUENCE = "<B1-ButtonRelease>"
WINCONFIG_SEQUENCE = "<Configure>"
DOUBLECLICK_SEQUENCE = "<B1-Double-ButtonRelease>"

klasa AutoCompleteWindow:

    definiuj __init__(self, widget, tags):
        # The widget (Text) on which we place the AutoCompleteWindow
        self.widget = widget
        # Tags to mark inserted text with
        self.tags = tags
        # The widgets we create
        self.autocompletewindow = self.listbox = self.scrollbar = Nic
        # The default foreground and background of a selection. Saved because
        # they are changed to the regular colors of list items when the
        # completion start is not a prefix of the selected completion
        self.origselforeground = self.origselbackground = Nic
        # The list of completions
        self.completions = Nic
        # A list with more completions, or None
        self.morecompletions = Nic
        # The completion mode, either autocomplete.ATTRS or .FILES.
        self.mode = Nic
        # The current completion start, on the text box (a string)
        self.start = Nic
        # The index of the start of the completion
        self.startindex = Nic
        # The last typed start, used so that when the selection changes,
        # the new start will be as close as possible to the last typed one.
        self.lasttypedstart = Nic
        # Do we have an indication that the user wants the completion window
        # (for example, he clicked the list)
        self.userwantswindow = Nic
        # event ids
        self.hideid = self.keypressid = self.listupdateid = \
            self.winconfigid = self.keyreleaseid = self.doubleclickid = Nic
        # Flag set if last keypress was a tab
        self.lastkey_was_tab = Fałsz
        # Flag set to avoid recursive <Configure> callback invocations.
        self.is_configuring = Fałsz

    definiuj _change_start(self, newstart):
        min_len = minimum(długość(self.start), długość(newstart))
        i = 0
        dopóki i < min_len oraz self.start[i] == newstart[i]:
            i += 1
        jeśli i < długość(self.start):
            self.widget.delete("%s+%dc" % (self.startindex, i),
                               "%s+%dc" % (self.startindex, długość(self.start)))
        jeśli i < długość(newstart):
            self.widget.insert("%s+%dc" % (self.startindex, i),
                               newstart[i:],
                               self.tags)
        self.start = newstart

    definiuj _binary_search(self, s):
        """Find the first index in self.completions where completions[i] is
        greater or equal to s, or the last index if there is no such.
        """
        i = 0; j = długość(self.completions)
        dopóki j > i:
            m = (i + j) // 2
            jeśli self.completions[m] >= s:
                j = m
            inaczej:
                i = m + 1
        zwróć minimum(i, długość(self.completions)-1)

    definiuj _complete_string(self, s):
        """Assuming that s is the prefix of a string in self.completions,
        return the longest string which is a prefix of all the strings which
        s is a prefix of them. If s is not a prefix of a string, return s.
        """
        first = self._binary_search(s)
        jeśli self.completions[first][:długość(s)] != s:
            # There is not even one completion which s is a prefix of.
            zwróć s
        # Find the end of the range of completions where s is a prefix of.
        i = first + 1
        j = długość(self.completions)
        dopóki j > i:
            m = (i + j) // 2
            jeśli self.completions[m][:długość(s)] != s:
                j = m
            inaczej:
                i = m + 1
        last = i-1

        jeśli first == last: # only one possible completion
            zwróć self.completions[first]

        # We should return the maximum prefix of first and last
        first_comp = self.completions[first]
        last_comp = self.completions[last]
        min_len = minimum(długość(first_comp), długość(last_comp))
        i = długość(s)
        dopóki i < min_len oraz first_comp[i] == last_comp[i]:
            i += 1
        zwróć first_comp[:i]

    definiuj _selection_changed(self):
        """Call when the selection of the Listbox has changed.

        Updates the Listbox display and calls _change_start.
        """
        cursel = liczba_całkowita(self.listbox.curselection()[0])

        self.listbox.see(cursel)

        lts = self.lasttypedstart
        selstart = self.completions[cursel]
        jeśli self._binary_search(lts) == cursel:
            newstart = lts
        inaczej:
            min_len = minimum(długość(lts), długość(selstart))
            i = 0
            dopóki i < min_len oraz lts[i] == selstart[i]:
                i += 1
            newstart = selstart[:i]
        self._change_start(newstart)

        jeśli self.completions[cursel][:długość(self.start)] == self.start:
            # start is a prefix of the selected completion
            self.listbox.configure(selectbackground=self.origselbackground,
                                   selectforeground=self.origselforeground)
        inaczej:
            self.listbox.configure(selectbackground=self.listbox.cget("bg"),
                                   selectforeground=self.listbox.cget("fg"))
            # If there are more completions, show them, and call me again.
            jeśli self.morecompletions:
                self.completions = self.morecompletions
                self.morecompletions = Nic
                self.listbox.delete(0, END)
                dla item wewnątrz self.completions:
                    self.listbox.insert(END, item)
                self.listbox.select_set(self._binary_search(self.start))
                self._selection_changed()

    definiuj show_window(self, comp_lists, index, complete, mode, userWantsWin):
        """Show the autocomplete list, bind events.

        If complete is True, complete the text, and if there is exactly
        one matching completion, don't open a list.
        """
        # Handle the start we already have
        self.completions, self.morecompletions = comp_lists
        self.mode = mode
        self.startindex = self.widget.index(index)
        self.start = self.widget.get(self.startindex, "insert")
        jeśli complete:
            completed = self._complete_string(self.start)
            start = self.start
            self._change_start(completed)
            i = self._binary_search(completed)
            jeśli self.completions[i] == completed oraz \
               (i == długość(self.completions)-1 albo
                self.completions[i+1][:długość(completed)] != completed):
                # There is exactly one matching completion
                zwróć completed == start
        self.userwantswindow = userWantsWin
        self.lasttypedstart = self.start

        self.autocompletewindow = acw = Toplevel(self.widget)
        acw.withdraw()
        acw.wm_overrideredirect(1)
        jeśli acw._windowingsystem == 'aqua':
            # Prevent grabbing focus on macOS.
            jeśli acw.info_patchlevel() >= (9, 1):
                acw.update_idletasks()
                acw.wm_attributes(stylemask='docmodal')
            inaczej:
                acw.tk.call('::tk::unsupported::MacWindowStyle', 'style',
                            acw._w, 'help', 'noActivates')
        self.scrollbar = scrollbar = Scrollbar(acw, orient=VERTICAL)
        self.listbox = listbox = Listbox(acw, yscrollcommand=scrollbar.set,
                                         exportselection=Fałsz)
        dla item wewnątrz self.completions:
            listbox.insert(END, item)
        self.origselforeground = listbox.cget("selectforeground")
        self.origselbackground = listbox.cget("selectbackground")
        scrollbar.config(command=listbox.yview)
        scrollbar.pack(side=RIGHT, fill=Y)
        listbox.pack(side=LEFT, fill=BOTH, expand=Prawda)
        #acw.update_idletasks() # Need for tk8.6.8 on macOS: #40128.
        acw.lift()  # work around bug in Tk 8.5.18+ (issue #24570)

        # Initialize the listbox selection
        self.listbox.select_set(self._binary_search(self.start))
        self._selection_changed()

        # bind events
        self.hideaid = acw.bind(HIDE_VIRTUAL_EVENT_NAME, self.hide_event)
        self.hidewid = self.widget.bind(HIDE_VIRTUAL_EVENT_NAME, self.hide_event)
        acw.event_add(HIDE_VIRTUAL_EVENT_NAME, HIDE_FOCUS_OUT_SEQUENCE)
        dla seq wewnątrz HIDE_SEQUENCES:
            self.widget.event_add(HIDE_VIRTUAL_EVENT_NAME, seq)

        self.keypressid = self.widget.bind(KEYPRESS_VIRTUAL_EVENT_NAME,
                                           self.keypress_event)
        dla seq wewnątrz KEYPRESS_SEQUENCES:
            self.widget.event_add(KEYPRESS_VIRTUAL_EVENT_NAME, seq)
        self.keyreleaseid = self.widget.bind(KEYRELEASE_VIRTUAL_EVENT_NAME,
                                             self.keyrelease_event)
        self.widget.event_add(KEYRELEASE_VIRTUAL_EVENT_NAME,KEYRELEASE_SEQUENCE)
        self.listupdateid = listbox.bind(LISTUPDATE_SEQUENCE,
                                         self.listselect_event)
        self.is_configuring = Fałsz
        self.winconfigid = acw.bind(WINCONFIG_SEQUENCE, self.winconfig_event)
        self.doubleclickid = listbox.bind(DOUBLECLICK_SEQUENCE,
                                          self.doubleclick_event)
        zwróć Nic

    definiuj winconfig_event(self, event):
        jeśli self.is_configuring:
            # Avoid running on recursive <Configure> callback invocations.
            zwróć

        self.is_configuring = Prawda
        jeśli nie self.is_active():
            zwróć

        # Since the <Configure> event may occur after the completion window is gone,
        # catch potential TclError exceptions when accessing acw.  See: bpo-41611.
        spróbuj:
            # Position the completion list window
            text = self.widget
            text.see(self.startindex)
            x, y, cx, cy = text.bbox(self.startindex)
            acw = self.autocompletewindow
            jeśli platform.system().startswith('Windows'):
                # On Windows an update() call is needed for the completion
                # list window to be created, so that we can fetch its width
                # and height.  However, this is not needed on other platforms
                # (tested on Ubuntu and macOS) but at one point began
                # causing freezes on macOS.  See issues 37849 and 41611.
                acw.update()
            acw_width, acw_height = acw.winfo_width(), acw.winfo_height()
            text_width, text_height = text.winfo_width(), text.winfo_height()
            new_x = text.winfo_rootx() + minimum(x, maksimum(0, text_width - acw_width))
            new_y = text.winfo_rooty() + y
            jeśli (text_height - (y + cy) >= acw_height # enough height below
                albo y < acw_height): # not enough height above
                # place acw below current line
                new_y += cy
            inaczej:
                # place acw above current line
                new_y -= acw_height
            acw.wm_geometry("+%d+%d" % (new_x, new_y))
            acw.deiconify()
            acw.update_idletasks()
        wyjąwszy TclError:
            pomiń

        jeśli platform.system().startswith('Windows'):
            # See issue 15786.  When on Windows platform, Tk will misbehave
            # to call winconfig_event multiple times, we need to prevent this,
            # otherwise mouse button double click will not be able to used.
            spróbuj:
                acw.unbind(WINCONFIG_SEQUENCE, self.winconfigid)
            wyjąwszy TclError:
                pomiń
            self.winconfigid = Nic

        self.is_configuring = Fałsz

    definiuj _hide_event_check(self):
        jeśli nie self.autocompletewindow:
            zwróć

        spróbuj:
            jeśli nie self.autocompletewindow.focus_get():
                self.hide_window()
        wyjąwszy BłądKlucza:
            # See issue 734176, when user click on menu, acw.focus_get()
            # will get KeyError.
            self.hide_window()

    definiuj hide_event(self, event):
        # Hide autocomplete list if it exists and does not have focus or
        # mouse click on widget / text area.
        jeśli self.is_active():
            jeśli event.type == EventType.FocusOut:
                # On Windows platform, it will need to delay the check for
                # acw.focus_get() when click on acw, otherwise it will return
                # None and close the window
                self.widget.after(1, self._hide_event_check)
            albo_jeśli event.type == EventType.ButtonPress:
                # ButtonPress event only bind to self.widget
                self.hide_window()

    definiuj listselect_event(self, event):
        jeśli self.is_active():
            self.userwantswindow = Prawda
            cursel = liczba_całkowita(self.listbox.curselection()[0])
            self._change_start(self.completions[cursel])

    definiuj doubleclick_event(self, event):
        # Put the selected completion in the text, and close the list
        cursel = liczba_całkowita(self.listbox.curselection()[0])
        self._change_start(self.completions[cursel])
        self.hide_window()

    definiuj keypress_event(self, event):
        jeśli nie self.is_active():
            zwróć Nic
        keysym = event.keysym
        jeśli ma_atrybut(event, "mc_state"):
            state = event.mc_state
        inaczej:
            state = 0
        jeśli keysym != "Tab":
            self.lastkey_was_tab = Fałsz
        jeśli (długość(keysym) == 1 albo keysym wewnątrz ("underscore", "BackSpace")
            albo (self.mode == FILES oraz keysym wewnątrz
                ("period", "minus"))) \
           oraz nie (state & ~MC_SHIFT):
            # Normal editing of text
            jeśli długość(keysym) == 1:
                self._change_start(self.start + keysym)
            albo_jeśli keysym == "underscore":
                self._change_start(self.start + '_')
            albo_jeśli keysym == "period":
                self._change_start(self.start + '.')
            albo_jeśli keysym == "minus":
                self._change_start(self.start + '-')
            inaczej:
                # keysym == "BackSpace"
                jeśli długość(self.start) == 0:
                    self.hide_window()
                    zwróć Nic
                self._change_start(self.start[:-1])
            self.lasttypedstart = self.start
            self.listbox.select_clear(0, liczba_całkowita(self.listbox.curselection()[0]))
            self.listbox.select_set(self._binary_search(self.start))
            self._selection_changed()
            zwróć "break"

        albo_jeśli keysym == "Return":
            self.complete()
            self.hide_window()
            zwróć 'break'

        albo_jeśli (self.mode == ATTRS oraz keysym wewnątrz
              ("period", "space", "parenleft", "parenright", "bracketleft",
               "bracketright")) albo \
             (self.mode == FILES oraz keysym wewnątrz
              ("slash", "backslash", "quotedbl", "apostrophe")) \
             oraz nie (state & ~MC_SHIFT):
            # If start is a prefix of the selection, but is not '' when
            # completing file names, put the whole
            # selected completion. Anyway, close the list.
            cursel = liczba_całkowita(self.listbox.curselection()[0])
            jeśli self.completions[cursel][:długość(self.start)] == self.start \
               oraz (self.mode == ATTRS albo self.start):
                self._change_start(self.completions[cursel])
            self.hide_window()
            zwróć Nic

        albo_jeśli keysym wewnątrz ("Home", "End", "Prior", "Next", "Up", "Down") oraz \
             nie state:
            # Move the selection in the listbox
            self.userwantswindow = Prawda
            cursel = liczba_całkowita(self.listbox.curselection()[0])
            jeśli keysym == "Home":
                newsel = 0
            albo_jeśli keysym == "End":
                newsel = długość(self.completions)-1
            albo_jeśli keysym wewnątrz ("Prior", "Next"):
                jump = self.listbox.nearest(self.listbox.winfo_height()) - \
                       self.listbox.nearest(0)
                jeśli keysym == "Prior":
                    newsel = maksimum(0, cursel-jump)
                inaczej:
                    zapewnij keysym == "Next"
                    newsel = minimum(długość(self.completions)-1, cursel+jump)
            albo_jeśli keysym == "Up":
                newsel = maksimum(0, cursel-1)
            inaczej:
                zapewnij keysym == "Down"
                newsel = minimum(długość(self.completions)-1, cursel+1)
            self.listbox.select_clear(cursel)
            self.listbox.select_set(newsel)
            self._selection_changed()
            self._change_start(self.completions[newsel])
            zwróć "break"

        albo_jeśli (keysym == "Tab" oraz nie state):
            jeśli self.lastkey_was_tab:
                # two tabs in a row; insert current selection and close acw
                cursel = liczba_całkowita(self.listbox.curselection()[0])
                self._change_start(self.completions[cursel])
                self.hide_window()
                zwróć "break"
            inaczej:
                # first tab; let AutoComplete handle the completion
                self.userwantswindow = Prawda
                self.lastkey_was_tab = Prawda
                zwróć Nic

        albo_jeśli którakolwiek(s wewnątrz keysym dla s wewnątrz ("Shift", "Control", "Alt",
                                       "Meta", "Command", "Option")):
            # A modifier key, so ignore
            zwróć Nic

        albo_jeśli event.char oraz event.char >= ' ':
            # Regular character with a non-length-1 keycode
            self._change_start(self.start + event.char)
            self.lasttypedstart = self.start
            self.listbox.select_clear(0, liczba_całkowita(self.listbox.curselection()[0]))
            self.listbox.select_set(self._binary_search(self.start))
            self._selection_changed()
            zwróć "break"

        inaczej:
            # Unknown event, close the window and let it through.
            self.hide_window()
            zwróć Nic

    definiuj keyrelease_event(self, event):
        jeśli nie self.is_active():
            zwróć
        jeśli self.widget.index("insert") != \
           self.widget.index("%s+%dc" % (self.startindex, długość(self.start))):
            # If we didn't catch an event which moved the insert, close window
            self.hide_window()

    definiuj is_active(self):
        zwróć self.autocompletewindow jest nie Nic

    definiuj complete(self):
        self._change_start(self._complete_string(self.start))
        # The selection doesn't change.

    definiuj hide_window(self):
        jeśli nie self.is_active():
            zwróć

        # unbind events
        self.autocompletewindow.event_delete(HIDE_VIRTUAL_EVENT_NAME,
                                             HIDE_FOCUS_OUT_SEQUENCE)
        dla seq wewnątrz HIDE_SEQUENCES:
            self.widget.event_delete(HIDE_VIRTUAL_EVENT_NAME, seq)

        self.autocompletewindow.unbind(HIDE_VIRTUAL_EVENT_NAME, self.hideaid)
        self.widget.unbind(HIDE_VIRTUAL_EVENT_NAME, self.hidewid)
        self.hideaid = Nic
        self.hidewid = Nic
        dla seq wewnątrz KEYPRESS_SEQUENCES:
            self.widget.event_delete(KEYPRESS_VIRTUAL_EVENT_NAME, seq)
        self.widget.unbind(KEYPRESS_VIRTUAL_EVENT_NAME, self.keypressid)
        self.keypressid = Nic
        self.widget.event_delete(KEYRELEASE_VIRTUAL_EVENT_NAME,
                                 KEYRELEASE_SEQUENCE)
        self.widget.unbind(KEYRELEASE_VIRTUAL_EVENT_NAME, self.keyreleaseid)
        self.keyreleaseid = Nic
        self.listbox.unbind(LISTUPDATE_SEQUENCE, self.listupdateid)
        self.listupdateid = Nic
        jeśli self.winconfigid:
            self.autocompletewindow.unbind(WINCONFIG_SEQUENCE, self.winconfigid)
            self.winconfigid = Nic

        # Re-focusOn frame.text (See issue #15786)
        self.widget.focus_set()

        # destroy widgets
        self.scrollbar.destroy()
        self.scrollbar = Nic
        self.listbox.destroy()
        self.listbox = Nic
        self.autocompletewindow.destroy()
        self.autocompletewindow = Nic


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_autocomplete_w', verbosity=2, exit=Fałsz)

# TODO: autocomplete/w htest here
