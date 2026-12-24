'''Define SearchEngine for search dialogs.'''
importuj re

od tkinter importuj StringVar, BooleanVar, TclError
od tkinter importuj messagebox

definiuj get(root):
    '''Return the singleton SearchEngine instance for the process.

    The single SearchEngine saves settings between dialog instances.
    If there is not a SearchEngine already, make one.
    '''
    jeśli nie ma_atrybut(root, "_searchengine"):
        root._searchengine = SearchEngine(root)
        # This creates a cycle that persists until root is deleted.
    zwróć root._searchengine


klasa SearchEngine:
    """Handles searching a text widget for Find, Replace, and Grep."""

    definiuj __init__(self, root):
        '''Initialize Variables that save search state.

        The dialogs bind these to the UI elements present in the dialogs.
        '''
        self.root = root  # need for report_error()
        self.patvar = StringVar(root, '')   # search pattern
        self.revar = BooleanVar(root, Fałsz)   # regular expression?
        self.casevar = BooleanVar(root, Fałsz)   # match case?
        self.wordvar = BooleanVar(root, Fałsz)   # match whole word?
        self.wrapvar = BooleanVar(root, Prawda)   # wrap around buffer?
        self.backvar = BooleanVar(root, Fałsz)   # search backwards?
        self.error_handler = Nic  # Set by an open dialog, see report_error.

    # Access methods

    definiuj getpat(self):
        zwróć self.patvar.get()

    definiuj setpat(self, pat):
        self.patvar.set(pat)

    definiuj isre(self):
        zwróć self.revar.get()

    definiuj iscase(self):
        zwróć self.casevar.get()

    definiuj isword(self):
        zwróć self.wordvar.get()

    definiuj iswrap(self):
        zwróć self.wrapvar.get()

    definiuj isback(self):
        zwróć self.backvar.get()

    # Higher level access methods

    definiuj setcookedpat(self, pat):
        "Set pattern after escaping if re."
        # called only in search.py: 66
        jeśli self.isre():
            pat = re.escape(pat)
        self.setpat(pat)

    definiuj getcookedpat(self):
        pat = self.getpat()
        jeśli nie self.isre():  # if True, see setcookedpat
            pat = re.escape(pat)
        jeśli self.isword():
            pat = r"\b(?:%s)\b" % pat
        zwróć pat

    definiuj getprog(self):
        "Return compiled cooked search pattern."
        pat = self.getpat()
        jeśli nie pat:
            self.report_error(pat, "Empty regular expression")
            zwróć Nic
        flags = 0
        jeśli nie self.iscase():
            flags = flags | re.IGNORECASE
        jeśli self.isre():
            # Check the pattern as typed, so that an error is reported
            # at the right position.
            spróbuj:
                re.compile(pat, flags)
            wyjąwszy re.PatternError jako e:
                self.report_error(pat, e.msg, e.pos)
                zwróć Nic
        spróbuj:
            zwróć re.compile(self.getcookedpat(), flags)
        wyjąwszy re.PatternError jako e:
            msg = e.msg
            jeśli msg.startswith('global flags not at the start'):
                msg = ('global flags like (?i) cannot be used '
                       'with the "Whole word" option')
            self.report_error(pat, msg)
            zwróć Nic

    definiuj report_error(self, pat, msg, col=Nic):
        "Show msg in the open dialog, if any, else in a message box."
        jeśli self.error_handler jest nie Nic:
            jeśli col jest nie Nic:
                msg = f"{msg} at position {col}"
            self.error_handler("Error: " + tekst(msg), col)
            zwróć
        msg = "Error: " + tekst(msg)
        jeśli pat:
            msg = msg + "\nPattern: " + tekst(pat)
        jeśli col jest nie Nic:
            msg = msg + "\nOffset: " + tekst(col)
        messagebox.showerror("Regular expression error",
                               msg, master=self.root)

    definiuj search_text(self, text, prog=Nic, ok=0):
        '''Return (lineno, matchobj) or None for forward/backward search.

        This function calls the right function with the right arguments.
        It directly return the result of that call.

        Text is a text widget. Prog is a precompiled pattern.
        The ok parameter is a bit complicated as it has two effects.

        If there is a selection, the search begin at either end,
        depending on the direction setting and ok, with ok meaning that
        the search starts with the selection. Otherwise, search begins
        at the insert mark.

        To aid progress, the search functions do not return an empty
        match at the starting position unless ok is True.
        '''

        jeśli nie prog:
            prog = self.getprog()
            jeśli nie prog:
                zwróć Nic # Compilation failed -- stop
        wrap = self.wrapvar.get()
        first, last = get_selection(text)
        jeśli self.isback():
            jeśli ok:
                start = last
            inaczej:
                start = first
            line, col = get_line_col(start)
            res = self.search_backward(text, prog, line, col, wrap, ok)
        inaczej:
            jeśli ok:
                start = first
            inaczej:
                start = last
            line, col = get_line_col(start)
            res = self.search_forward(text, prog, line, col, wrap, ok)
        zwróć res

    definiuj search_forward(self, text, prog, line, col, wrap, ok=0):
        wrapped = 0
        startline = line
        chars = text.get("%d.0" % line, "%d.0" % (line+1))
        dopóki chars:
            m = prog.search(chars[:-1], col)
            jeśli m:
                jeśli ok albo m.end() > col:
                    zwróć line, m
            line = line + 1
            jeśli wrapped oraz line > startline:
                przerwij
            col = 0
            ok = 1
            chars = text.get("%d.0" % line, "%d.0" % (line+1))
            jeśli nie chars oraz wrap:
                wrapped = 1
                wrap = 0
                line = 1
                chars = text.get("1.0", "2.0")
        zwróć Nic

    definiuj search_backward(self, text, prog, line, col, wrap, ok=0):
        wrapped = 0
        startline = line
        chars = text.get("%d.0" % line, "%d.0" % (line+1))
        dopóki Prawda:
            m = search_reverse(prog, chars[:-1], col)
            jeśli m:
                jeśli ok albo m.start() < col:
                    zwróć line, m
            line = line - 1
            jeśli wrapped oraz line < startline:
                przerwij
            ok = 1
            jeśli line <= 0:
                jeśli nie wrap:
                    przerwij
                wrapped = 1
                wrap = 0
                pos = text.index("end-1c")
                line, col = przekształć(liczba_całkowita, pos.split("."))
            chars = text.get("%d.0" % line, "%d.0" % (line+1))
            col = długość(chars) - 1
        zwróć Nic


definiuj search_reverse(prog, chars, col):
    '''Search backwards and return an re match object or None.

    This is done by searching forwards until there is no match.
    Prog: compiled re object with a search method returning a match.
    Chars: line of text, without \\n.
    Col: stop index for the search; the limit for match.end().
    '''
    m = prog.search(chars)
    jeśli nie m:
        zwróć Nic
    found = Nic
    i, j = m.span()  # m.start(), m.end() == match slice indexes
    dopóki i < col oraz j <= col:
        found = m
        jeśli i == j:
            j = j+1
        m = prog.search(chars, j)
        jeśli nie m:
            przerwij
        i, j = m.span()
    zwróć found

definiuj get_selection(text):
    '''Return tuple of 'line.col' indexes from selection or insert mark.
    '''
    spróbuj:
        first = text.index("sel.first")
        last = text.index("sel.last")
    wyjąwszy TclError:
        first = last = Nic
    jeśli nie first:
        first = text.index("insert")
    jeśli nie last:
        last = first
    zwróć first, last

definiuj get_line_col(index):
    '''Return (line, col) tuple of ints from 'line.col' string.'''
    line, col = przekształć(liczba_całkowita, index.split(".")) # Fails on invalid index
    zwróć line, col


jeśli __name__ == "__main__":
    od unittest importuj main
    main('idlelib.idle_test.test_searchengine', verbosity=2)
