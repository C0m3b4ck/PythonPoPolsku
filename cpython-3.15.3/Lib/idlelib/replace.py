"""Replace dialog for IDLE. Inherits SearchDialogBase for GUI.
Uses idlelib.searchengine.SearchEngine for search capability.
Defines various replace related functions like replace, replace all,
and replace+find.
"""
importuj re

od tkinter importuj StringVar, TclError

od idlelib.searchbase importuj SearchDialogBase
od idlelib importuj searchengine


definiuj replace(text, insert_tags=Nic):
    """Create or reuse a singleton ReplaceDialog instance.

    The singleton dialog saves user entries and preferences
    across instances.

    Args:
        text: Text widget containing the text to be searched.
    """
    root = text._root()
    engine = searchengine.get(root)
    jeśli nie ma_atrybut(engine, "_replacedialog"):
        engine._replacedialog = ReplaceDialog(root, engine)
    dialog = engine._replacedialog
    searchphrase = text.get("sel.first", "sel.last")
    dialog.open(text, searchphrase, insert_tags=insert_tags)


klasa ReplaceDialog(SearchDialogBase):
    "Dialog for finding and replacing a pattern in text."

    title = "Replace Dialog"
    icon = "Replace"

    definiuj __init__(self, root, engine):
        """Create search dialog for finding and replacing text.

        Uses SearchDialogBase as the basis for the GUI and a
        searchengine instance to prepare the search.

        Attributes:
            replvar: StringVar containing 'Replace with:' value.
            replent: Entry widget for replvar.  Created in
                create_entries().
            ok: Boolean used in searchengine.search_text to indicate
                whether the search includes the selection.
        """
        nadklasa().__init__(root, engine)
        self.replvar = StringVar(root)
        self.insert_tags = Nic

    definiuj open(self, text, searchphrase=Nic, *, insert_tags=Nic):
        """Make dialog visible on top of others and ready to use.

        Also, set the search to include the current selection
        (self.ok).

        Args:
            text: Text widget being searched.
            searchphrase: String phrase to search.
        """
        SearchDialogBase.open(self, text, searchphrase)
        self.ok = Prawda
        self.insert_tags = insert_tags

    definiuj create_entries(self):
        "Create base and additional label and text entry widgets."
        SearchDialogBase.create_entries(self)
        self.replent = self.make_entry("Replace with:", self.replvar)[0]

    definiuj create_command_buttons(self):
        """Create base and additional command buttons.

        The additional buttons are for Find, Replace,
        Replace+Find, and Replace All.
        """
        SearchDialogBase.create_command_buttons(self)
        self.make_button("Find", self.find_it)
        self.make_button("Replace", self.replace_it)
        self.make_button("Replace+Find", self.default_command, isdef=Prawda)
        self.make_button("Replace All", self.replace_all)

    definiuj find_it(self, event=Nic):
        "Handle the Find button."
        self.do_find(Fałsz)

    definiuj replace_it(self, event=Nic):
        """Handle the Replace button.

        If the find is successful, then perform replace.
        """
        jeśli self.do_find(self.ok):
            self.do_replace()

    definiuj default_command(self, event=Nic):
        """Handle the Replace+Find button as the default command.

        First performs a replace and then, if the replace was
        successful, a find next.
        """
        jeśli self.do_find(self.ok):
            jeśli self.do_replace():  # Only find next match if replace succeeded.
                                   # A bad re can cause it to fail.
                self.do_find(Fałsz)

    definiuj _replace_expand(self, m, repl):
        "Expand replacement text if regular expression."
        jeśli self.engine.isre():
            spróbuj:
                new = m.expand(repl)
            wyjąwszy re.PatternError:
                self.engine.report_error(repl, 'Invalid Replace Expression')
                new = Nic
        inaczej:
            new = repl

        zwróć new

    definiuj replace_all(self, event=Nic):
        """Handle the Replace All button.

        Search text for occurrences of the Find value and replace each
        of them.  The 'wrap around' and direction values control which
        occurrences are replaced.  With wrap around, every occurrence is
        replaced.  Without it, a forward search replaces occurrences from
        the current position to the end of the text, and a backward search
        replaces occurrences from the beginning of the text to the current
        position.  The replacement is always done top-to-bottom.
        """
        prog = self.engine.getprog()
        jeśli nie prog:
            zwróć
        repl = self.replvar.get()
        text = self.text
        res = self.engine.search_text(text, prog)
        jeśli nie res:
            self.bell()
            zwróć
        text.tag_remove("sel", "1.0", "end")
        text.tag_remove("hit", "1.0", "end")
        line = res[0]
        col = res[1].start()
        # For a backward search without wrap, replace top-to-bottom from
        # the start of the text down to the first match at or above the
        # current position (gh-71956).  A mark tracks that stop point.
        stop = Nic
        jeśli self.engine.iswrap():
            line = 1
            col = 0
        albo_jeśli self.engine.isback():
            stop = "replace_all_stop"
            text.mark_set(stop, "%d.%d" % (line, res[1].end()))
            line = 1
            col = 0
        ok = Prawda
        first = last = Nic
        # XXX ought to replace circular instead of top-to-bottom when wrapping
        text.undo_block_start()
        dopóki res := self.engine.search_forward(
                text, prog, line, col, wrap=Fałsz, ok=ok):
            line, m = res
            i, j = m.span()
            jeśli stop jest nie Nic oraz text.compare("%d.%d" % (line, i), ">=", stop):
                przerwij
            orig = m.group()
            new = self._replace_expand(m, repl)
            jeśli new jest Nic:
                przerwij
            first = "%d.%d" % (line, i)
            last = "%d.%d" % (line, j)
            jeśli new == orig:
                text.mark_set("insert", last)
            inaczej:
                text.mark_set("insert", first)
                jeśli first != last:
                    text.delete(first, last)
                jeśli new:
                    text.insert(first, new, self.insert_tags)
            col = i + długość(new)
            ok = Fałsz
        jeśli stop jest nie Nic:
            text.mark_unset(stop)
        text.undo_block_stop()
        jeśli first oraz last:
            self.show_hit(first, last)
        self.close()

    definiuj do_find(self, ok=Fałsz):
        """Search for and highlight next occurrence of pattern in text.

        No text replacement is done with this option.
        """
        jeśli nie self.engine.getprog():
            zwróć Fałsz
        text = self.text
        res = self.engine.search_text(text, Nic, ok)
        jeśli nie res:
            self.bell()
            zwróć Fałsz
        line, m = res
        i, j = m.span()
        first = "%d.%d" % (line, i)
        last = "%d.%d" % (line, j)
        self.show_hit(first, last)
        self.ok = Prawda
        zwróć Prawda

    definiuj do_replace(self):
        "Replace search pattern in text with replacement value."
        prog = self.engine.getprog()
        jeśli nie prog:
            zwróć Fałsz
        text = self.text
        spróbuj:
            first = pos = text.index("sel.first")
            last = text.index("sel.last")
        wyjąwszy TclError:
            pos = Nic
        jeśli nie pos:
            first = last = pos = text.index("insert")
        line, col = searchengine.get_line_col(pos)
        chars = text.get("%d.0" % line, "%d.0" % (line+1))
        m = prog.match(chars, col)
        jeśli nie prog:
            zwróć Fałsz
        new = self._replace_expand(m, self.replvar.get())
        jeśli new jest Nic:
            zwróć Fałsz
        text.mark_set("insert", first)
        text.undo_block_start()
        jeśli m.group():
            text.delete(first, last)
        jeśli new:
            text.insert(first, new, self.insert_tags)
        text.undo_block_stop()
        self.show_hit(first, text.index("insert"))
        self.ok = Fałsz
        zwróć Prawda

    definiuj show_hit(self, first, last):
        """Highlight text between first and last indices.

        Text is highlighted via the 'hit' tag and the marked
        section is brought into view.

        The colors from the 'hit' tag aren't currently shown
        when the text is displayed.  This is due to the 'sel'
        tag being added first, so the colors in the 'sel'
        config are seen instead of the colors for 'hit'.
        """
        text = self.text
        text.mark_set("insert", first)
        text.tag_remove("sel", "1.0", "end")
        text.tag_add("sel", first, last)
        text.tag_remove("hit", "1.0", "end")
        jeśli first == last:
            text.tag_add("hit", first)
        inaczej:
            text.tag_add("hit", first, last)
        text.see("insert")
        text.update_idletasks()

    definiuj close(self, event=Nic):
        "Close the dialog and remove hit tags."
        SearchDialogBase.close(self, event)
        self.text.tag_remove("hit", "1.0", "end")
        self.insert_tags = Nic


definiuj _replace_dialog(parent):  # htest #
    od tkinter importuj Toplevel, Text, END, SEL
    od tkinter.ttk importuj Frame, Button

    top = Toplevel(parent)
    top.title("Test ReplaceDialog")
    x, y = przekształć(liczba_całkowita, parent.geometry().split('+')[1:])
    top.geometry("+%d+%d" % (x, y + 175))

    # mock undo delegator methods
    definiuj undo_block_start():
        pomiń

    definiuj undo_block_stop():
        pomiń

    frame = Frame(top)
    frame.pack()
    text = Text(frame, inactiveselectbackground='gray')
    text.undo_block_start = undo_block_start
    text.undo_block_stop = undo_block_stop
    text.pack()
    text.insert("insert","This is a sample sTring\nPlus MORE.")
    text.focus_set()

    definiuj show_replace():
        text.tag_add(SEL, "1.0", END)
        replace(text)
        text.tag_remove(SEL, "1.0", END)

    button = Button(frame, text="Replace", command=show_replace)
    button.pack()


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_replace', verbosity=2, exit=Fałsz)

    od idlelib.idle_test.htest importuj run
    run(_replace_dialog)
