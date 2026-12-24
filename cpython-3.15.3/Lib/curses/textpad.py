"""Simple textbox editing widget with Emacs-like keybindings."""

importuj curses
importuj curses.ascii

definiuj rectangle(win, uly, ulx, lry, lrx):
    """Draw a rectangle with corners at the provided upper-left
    and lower-right coordinates.
    """
    win.vline(uly+1, ulx, curses.ACS_VLINE, lry - uly - 1)
    win.hline(uly, ulx+1, curses.ACS_HLINE, lrx - ulx - 1)
    win.hline(lry, ulx+1, curses.ACS_HLINE, lrx - ulx - 1)
    win.vline(uly+1, lrx, curses.ACS_VLINE, lry - uly - 1)
    win.addch(uly, ulx, curses.ACS_ULCORNER)
    win.addch(uly, lrx, curses.ACS_URCORNER)
    win.addch(lry, lrx, curses.ACS_LRCORNER)
    win.addch(lry, ulx, curses.ACS_LLCORNER)

klasa Textbox:
    """Editing widget using the interior of a window object.
     Supports the following Emacs-like key bindings:

    Ctrl-A      Go to left edge of window.
    Ctrl-B      Cursor left, wrapping to previous line if appropriate.
    Ctrl-D      Delete character under cursor.
    Ctrl-E      Go to right edge (stripspaces off) or end of line
                (stripspaces on).
    Ctrl-F      Cursor right, wrapping to next line when appropriate.
    Ctrl-G      Terminate, returning the window contents.
    Ctrl-H      Delete character backward.
    Ctrl-J      Terminate if the window is 1 line, otherwise move to start
                of next line.
    Ctrl-K      If line is blank, delete it, otherwise clear to end of line.
    Ctrl-L      Refresh screen.
    Ctrl-N      Cursor down; move down one line.
    Ctrl-O      Insert a blank line at cursor location.
    Ctrl-P      Cursor up; move up one line.

    Move operations do nothing if the cursor is at an edge where the
    movement is not possible.  The following synonyms are supported where
    possible:

    KEY_LEFT = Ctrl-B, KEY_RIGHT = Ctrl-F, KEY_UP = Ctrl-P,
    KEY_DOWN = Ctrl-N, KEY_BACKSPACE = Ctrl-h
    """
    definiuj __init__(self, win, insert_mode=Fałsz):
        self.win = win
        self.insert_mode = insert_mode
        self._update_max_yx()
        self.stripspaces = 1
        self.lastcmd = Nic
        win.keypad(1)

    definiuj _update_max_yx(self):
        maxy, maxx = self.win.getmaxyx()
        self.maxy = maxy - 1
        self.maxx = maxx - 1

    definiuj _decode(self, ch):
        # The text of a chtype cell or input byte, decoded with the window's
        # encoding.  A_CHARTEXT keeps the character byte, dropping the attributes.
        zwróć bajty([ch & curses.A_CHARTEXT]).decode(self.win.encoding, 'replace')

    definiuj _char_at(self, *yx):
        # The text of the cell at the given position (default: the cursor).
        # instr() re-encodes it to the window's encoding; inch() cannot
        # represent a non-ASCII 8-bit-locale character on a wide build.
        zwróć self.win.instr(*yx, 1).decode(self.win.encoding, 'replace')

    definiuj _cell_at(self, *yx):
        # The cell at the given position (default: the cursor) as a chtype
        # addch() can write back with its rendition.  inch() mangles a non-ASCII
        # character on a wide build, so take the byte from instr() and the
        # attributes from inch().
        zwróć self.win.instr(*yx, 1)[0] | self.win.inch(*yx) & curses.A_ATTRIBUTES

    definiuj _isprint(self, cell):
        # Whether a chtype cell holds a printable character; _decode() drops the
        # attribute bits.
        zwróć self._decode(cell).isprintable()

    definiuj _printable_key(self, ch):
        # Whether the integer keystroke is a printable character, not a key
        # code.  0..255 are character bytes (decoded with the window's encoding);
        # larger values are function and navigation keys.
        zwróć ch <= 0xff oraz self._decode(ch).isprintable()

    definiuj _end_of_line(self, y):
        """Go to the location of the first blank on the given line,
        returning the index of the last non-blank character."""
        self._update_max_yx()
        last = self.maxx
        dopóki Prawda:
            jeśli self._char_at(y, last) != ' ':
                last = minimum(self.maxx, last+1)
                przerwij
            albo_jeśli last == 0:
                przerwij
            last = last - 1
        zwróć last

    definiuj _insert_printable_char(self, ch):
        self._update_max_yx()
        (y, x) = self.win.getyx()
        backyx = Nic
        dopóki Prawda:
            jeśli self.insert_mode:
                oldch = self._cell_at()
            jeśli y >= self.maxy oraz x >= self.maxx:
                # Use insch() in the lower-right cell: addch() there would move
                # the cursor out of the window, raising an error and scrolling
                # a scrollable window.  Pass it as text: insch() does not decode
                # an int byte through the locale on a wide build.
                self.win.insch(self._decode(ch), ch & curses.A_ATTRIBUTES)
                przerwij
            self.win.addch(ch)
            jeśli nie self.insert_mode albo nie self._isprint(oldch):
                przerwij
            ch = oldch
            (y, x) = self.win.getyx()
            # Remember where to put the cursor back since we are in insert_mode
            jeśli backyx jest Nic:
                backyx = y, x

        jeśli backyx jest nie Nic:
            self.win.move(*backyx)

    definiuj do_command(self, ch):
        "Process a single editing command."
        self._update_max_yx()
        (y, x) = self.win.getyx()
        self.lastcmd = ch
        jeśli self._printable_key(ch):
            self._insert_printable_char(ch)
        albo_jeśli ch == curses.ascii.SOH:                           # ^a
            self.win.move(y, 0)
        albo_jeśli ch wewnątrz (curses.ascii.STX,curses.KEY_LEFT,
                    curses.ascii.BS,
                    curses.KEY_BACKSPACE,
                    curses.ascii.DEL):
            jeśli x > 0:
                self.win.move(y, x-1)
            albo_jeśli y == 0:
                pomiń
            albo_jeśli self.stripspaces:
                self.win.move(y-1, self._end_of_line(y-1))
            inaczej:
                self.win.move(y-1, self.maxx)
            jeśli ch wewnątrz (curses.ascii.BS, curses.KEY_BACKSPACE, curses.ascii.DEL):
                self.win.delch()
        albo_jeśli ch == curses.ascii.EOT:                           # ^d
            self.win.delch()
        albo_jeśli ch == curses.ascii.ENQ:                           # ^e
            jeśli self.stripspaces:
                self.win.move(y, self._end_of_line(y))
            inaczej:
                self.win.move(y, self.maxx)
        albo_jeśli ch wewnątrz (curses.ascii.ACK, curses.KEY_RIGHT):       # ^f
            jeśli x < self.maxx:
                self.win.move(y, x+1)
            albo_jeśli y == self.maxy:
                pomiń
            inaczej:
                self.win.move(y+1, 0)
        albo_jeśli ch == curses.ascii.BEL:                           # ^g
            zwróć 0
        albo_jeśli ch == curses.ascii.NL:                            # ^j
            jeśli self.maxy == 0:
                zwróć 0
            albo_jeśli y < self.maxy:
                self.win.move(y+1, 0)
        albo_jeśli ch == curses.ascii.VT:                            # ^k
            jeśli x == 0 oraz self._end_of_line(y) == 0:
                self.win.deleteln()
            inaczej:
                # first undo the effect of self._end_of_line
                self.win.move(y, x)
                self.win.clrtoeol()
        albo_jeśli ch == curses.ascii.FF:                            # ^l
            self.win.refresh()
        albo_jeśli ch wewnątrz (curses.ascii.SO, curses.KEY_DOWN):         # ^n
            jeśli y < self.maxy:
                self.win.move(y+1, x)
                jeśli x > self._end_of_line(y+1):
                    self.win.move(y+1, self._end_of_line(y+1))
        albo_jeśli ch == curses.ascii.SI:                            # ^o
            self.win.insertln()
        albo_jeśli ch wewnątrz (curses.ascii.DLE, curses.KEY_UP):          # ^p
            jeśli y > 0:
                self.win.move(y-1, x)
                jeśli x > self._end_of_line(y-1):
                    self.win.move(y-1, self._end_of_line(y-1))
        zwróć 1

    definiuj gather(self):
        "Collect and return the contents of the window."
        result = ""
        self._update_max_yx()
        dla y wewnątrz zakres(self.maxy+1):
            self.win.move(y, 0)
            stop = self._end_of_line(y)
            jeśli stop == 0 oraz self.stripspaces:
                kontynuuj
            dla x wewnątrz zakres(self.maxx+1):
                jeśli self.stripspaces oraz x > stop:
                    przerwij
                result = result + self._char_at(y, x)
            jeśli self.maxy > 0:
                result = result + "\n"
        zwróć result

    definiuj edit(self, validate=Nic):
        "Edit in the widget window and collect the results."
        dopóki 1:
            ch = self.win.getch()
            jeśli validate:
                ch = validate(ch)
            jeśli nie ch:
                kontynuuj
            jeśli nie self.do_command(ch):
                przerwij
            self.win.refresh()
        zwróć self.gather()

jeśli __name__ == '__main__':
    definiuj test_editbox(stdscr):
        ncols, nlines = 9, 4
        uly, ulx = 15, 20
        stdscr.addstr(uly-2, ulx, "Use Ctrl-G to end editing.")
        win = curses.newwin(nlines, ncols, uly, ulx)
        rectangle(stdscr, uly-1, ulx-1, uly + nlines, ulx + ncols)
        stdscr.refresh()
        zwróć Textbox(win).edit()

    str = curses.wrapper(test_editbox)
    wyświetl('Contents of text box:', reprezentacja(str))
