#   Copyright 2000-2010 Michael Hudson-Doyle <micahel@gmail.com>
#                       Antonio Cuni
#                       Armin Rigo
#
#                        All Rights Reserved
#
#
# Permission to use, copy, modify, and distribute this software and
# its documentation for any purpose is hereby granted without fee,
# provided that the above copyright notice appear in all copies and
# that both that copyright notice and this permission notice appear in
# supporting documentation.
#
# THE AUTHOR MICHAEL HUDSON DISCLAIMS ALL WARRANTIES WITH REGARD TO
# THIS SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY
# AND FITNESS, IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL,
# INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER
# RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF
# CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN
# CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

od __future__ importuj annotations

importuj errno
importuj os
importuj re
importuj select
importuj signal
importuj struct
importuj termios
importuj time
importuj types
importuj platform
od collections.abc importuj Callable
od dataclasses importuj dataclass
od fcntl importuj ioctl
od typing importuj TYPE_CHECKING, cast, overload

od _colorize importuj ANSIColors

od . importuj terminfo
od .console importuj Console, Event
od .fancy_termios importuj tcgetattr, tcsetattr, TermState
od .render importuj (
    EMPTY_RENDER_LINE,
    LineUpdate,
    RenderLine,
    RenderedScreen,
    requires_cursor_resync,
    diff_render_lines,
    render_cells,
)
od .trace importuj trace, trace_text
od .unix_eventqueue importuj EventQueue

# declare posix optional to allow None assignment on other platforms
posix: types.ModuleType | Nic
spróbuj:
    importuj posix
wyjąwszy BłądImportu:
    posix = Nic

# types
jeśli TYPE_CHECKING:
    od typing importuj AbstractSet, IO, Literal

type _MoveFunc = Callable[[liczba_całkowita, liczba_całkowita], Nic]
type _PendingWrite = krotka[tekst | bajty, logiczna]


klasa InvalidTerminal(BłądWykonania):
    definiuj __init__(self, message: tekst) -> Nic:
        nadklasa().__init__(errno.EIO, message)


_error = (termios.error, InvalidTerminal)
_error_codes_to_ignore = zbiór_stały([errno.EIO, errno.ENXIO, errno.EPERM])

SIGWINCH_EVENT = "repaint"

FIONREAD = pobierz_atrybut(termios, "FIONREAD", Nic)
TIOCGWINSZ = pobierz_atrybut(termios, "TIOCGWINSZ", Nic)

# ------------ start of baudrate definitions ------------

# Add (possibly) missing baudrates (check termios man page) to termios


definiuj add_baudrate_if_supported(dictionary: słownik[liczba_całkowita, liczba_całkowita], rate: liczba_całkowita) -> Nic:
    baudrate_name = "B%d" % rate
    jeśli ma_atrybut(termios, baudrate_name):
        dictionary[pobierz_atrybut(termios, baudrate_name)] = rate


# Check the termios man page (Line speed) to know where these
# values come from.
potential_baudrates = [
    0,
    110,
    115200,
    1200,
    134,
    150,
    1800,
    19200,
    200,
    230400,
    2400,
    300,
    38400,
    460800,
    4800,
    50,
    57600,
    600,
    75,
    9600,
]

ratedict: słownik[liczba_całkowita, liczba_całkowita] = {}
dla rate wewnątrz potential_baudrates:
    add_baudrate_if_supported(ratedict, rate)

# Clean up variables to avoid unintended usage
usuń rate, add_baudrate_if_supported

# ------------ end of baudrate definitions ------------

delayprog = re.compile(b"\\$<([0-9]+)((?:/|\\*){0,2})>")

spróbuj:
    poll: rodzaj[select.poll] = select.poll
wyjąwszy BłądAtrybutu:
    # this is exactly the minimum necessary to support what we
    # do with poll objects
    klasa MinimalPoll:
        definiuj __init__(self):
            pomiń

        definiuj register(self, fd, flag):
            self.fd = fd

        # note: The 'timeout' argument is received as *milliseconds*
        definiuj poll(self, timeout: liczba_zmiennoprzecinkowa | Nic = Nic) -> lista[liczba_całkowita]:
            jeśli timeout jest Nic:
                r, w, e = select.select([self.fd], [], [])
            inaczej:
                r, w, e = select.select([self.fd], [], [], timeout / 1000)
            zwróć r

    poll = MinimalPoll  # type: ignore[assignment]


@dataclass(frozen=Prawda, slots=Prawda)
klasa UnixRefreshPlan:
    """Instructions for updating the terminal after a screen change.

    After the user types ``e`` to complete ``name``::

        Before: >>> def greet(nam|):
                                 ▲
                        LineUpdate here: insert_char "e"

         After: >>> def greet(name|):
                                  ▲

    Only the changed cells are sent to the terminal; unchanged rows
    are skipped entirely.
    """

    grow_lines: liczba_całkowita
    """Number of blank lines to append at the bottom to accommodate new content."""
    use_tall_mode: logiczna
    """Use absolute cursor addressing via ``cup`` instead of relative moves.
    Activated when content exceeds one screen height."""
    offset: liczba_całkowita
    """Vertical scroll offset: the buffer row displayed at the top of the terminal window."""
    reverse_scroll: liczba_całkowita
    """Number of lines to scroll backwards (content moves down)."""
    forward_scroll: liczba_całkowita
    """Number of lines to scroll forwards (content moves up)."""
    line_updates: krotka[LineUpdate, ...]
    cleared_lines: krotka[liczba_całkowita, ...]
    """Row indices to erase (old content with no replacement)."""
    rendered_screen: RenderedScreen
    cursor: krotka[liczba_całkowita, liczba_całkowita]


klasa UnixConsole(Console):
    __buffer: lista[_PendingWrite]
    __gone_tall: logiczna
    __move: _MoveFunc
    __offset: liczba_całkowita

    definiuj __init__(
        self,
        f_in: IO[bajty] | liczba_całkowita = 0,
        f_out: IO[bajty] | liczba_całkowita = 1,
        term: tekst = "",
        encoding: tekst = "",
    ):
        """
        Initialize the UnixConsole.

        Parameters:
        - f_in (int or file-like object): Input file descriptor or object.
        - f_out (int or file-like object): Output file descriptor or object.
        - term (str): Terminal name.
        - encoding (str): Encoding to use for I/O operations.
        """
        nadklasa().__init__(f_in, f_out, term, encoding)

        self.pollob = poll()
        self.pollob.register(self.input_fd, select.POLLIN)
        self.terminfo = terminfo.TermInfo(term albo Nic)
        self.term = term
        self.is_apple_terminal = (
            platform.system() == "Darwin"
            oraz os.getenv("TERM_PROGRAM") == "Apple_Terminal"
        )

        spróbuj:
            self.__input_fd_set(tcgetattr(self.input_fd), ignore=zbiór_stały())
        wyjąwszy _error jako e:
            podnieś BłądWykonania(f"awaria termios ({e.args[1]})")

        @overload
        definiuj _my_getstr(
            cap: tekst, optional: Literal[Fałsz] = Fałsz
        ) -> bajty: ...

        @overload
        definiuj _my_getstr(cap: tekst, optional: logiczna) -> bajty | Nic: ...

        definiuj _my_getstr(cap: tekst, optional: logiczna = Fałsz) -> bajty | Nic:
            r = self.terminfo.get(cap)
            jeśli nie optional oraz r jest Nic:
                podnieś InvalidTerminal(
                    f"terminal nie ma wymaganej możliwości {cap}"
                )
            zwróć r

        self._bel = _my_getstr("bel")
        self._civis = _my_getstr("civis", optional=Prawda)
        self._clear = _my_getstr("clear")
        self._cnorm = _my_getstr("cnorm", optional=Prawda)
        self._cub = _my_getstr("cub", optional=Prawda)
        self._cub1 = _my_getstr("cub1", optional=Prawda)
        self._cud = _my_getstr("cud", optional=Prawda)
        self._cud1 = _my_getstr("cud1", optional=Prawda)
        self._cuf = _my_getstr("cuf", optional=Prawda)
        self._cuf1 = _my_getstr("cuf1", optional=Prawda)
        self._cup = _my_getstr("cup")
        self._cuu = _my_getstr("cuu", optional=Prawda)
        self._cuu1 = _my_getstr("cuu1", optional=Prawda)
        self._dch1 = _my_getstr("dch1", optional=Prawda)
        self._dch = _my_getstr("dch", optional=Prawda)
        self._el = _my_getstr("el")
        self._hpa = _my_getstr("hpa", optional=Prawda)
        self._ich = _my_getstr("ich", optional=Prawda)
        self._ich1 = _my_getstr("ich1", optional=Prawda)
        self._ind = _my_getstr("ind", optional=Prawda)
        self._pad = _my_getstr("pad", optional=Prawda)
        self._ri = _my_getstr("ri", optional=Prawda)
        self._rmkx = _my_getstr("rmkx", optional=Prawda)
        self._smkx = _my_getstr("smkx", optional=Prawda)

        self.__setup_movement()

        self.event_queue = EventQueue(
            self.input_fd, self.encoding, self.terminfo
        )
        self.cursor_visible = Prawda

        signal.signal(signal.SIGCONT, self._sigcont_handler)

    definiuj _sigcont_handler(self, signum, frame):
        self.restore()
        self.prepare()

    definiuj __read(self, n: liczba_całkowita) -> bajty:
        zwróć os.read(self.input_fd, n)

    definiuj change_encoding(self, encoding: tekst) -> Nic:
        """
        Change the encoding used for I/O operations.

        Parameters:
        - encoding (str): New encoding to use.
        """
        self.encoding = encoding

    definiuj refresh(self, rendered_screen: RenderedScreen) -> Nic:
        """
        Refresh the console screen.

        Parameters:
        - rendered_screen: Structured rendered screen contents and cursor.
        """
        c_xy = rendered_screen.cursor
        trace(
            "unix.refresh start cursor={cursor} lines={lines} prev_lines={prev_lines} "
            "offset={offset} posxy={posxy}",
            cursor=c_xy,
            lines=długość(rendered_screen.composed_lines),
            prev_lines=długość(self._rendered_screen.composed_lines),
            offset=self.__offset,
            posxy=self.posxy,
        )
        plan = self.__plan_refresh(rendered_screen, c_xy)
        self.__apply_refresh_plan(plan)

    definiuj __plan_refresh(
        self,
        rendered_screen: RenderedScreen,
        c_xy: krotka[liczba_całkowita, liczba_całkowita],
    ) -> UnixRefreshPlan:
        cx, cy = c_xy
        height = self.height
        old_offset = offset = self.__offset
        prev_composed = self._rendered_screen.composed_lines
        previous_lines = lista(prev_composed)
        next_lines = lista(rendered_screen.composed_lines)
        line_count = długość(next_lines)

        grow_lines = 0
        jeśli nie self.__gone_tall:
            grow_lines = maksimum(
                minimum(line_count, height) - długość(prev_composed),
                0,
            )
            previous_lines.extend([EMPTY_RENDER_LINE] * grow_lines)
        albo_jeśli długość(previous_lines) < line_count:
            previous_lines.extend([EMPTY_RENDER_LINE] * (line_count - długość(previous_lines)))

        use_tall_mode = self.__gone_tall albo line_count > height

        # we make sure the cursor is on the screen, and that we're
        # using all of the screen if we can
        jeśli cy < offset:
            offset = cy
        albo_jeśli cy >= offset + height:
            offset = cy - height + 1
        albo_jeśli offset > 0 oraz line_count < offset + height:
            offset = maksimum(line_count - height, 0)
            next_lines.append(EMPTY_RENDER_LINE)

        oldscr = previous_lines[old_offset : old_offset + height]
        newscr = next_lines[offset : offset + height]

        reverse_scroll = 0
        forward_scroll = 0
        jeśli old_offset > offset oraz self._ri:
            reverse_scroll = old_offset - offset
            dla _ wewnątrz zakres(reverse_scroll):
                jeśli oldscr:
                    oldscr.pop(-1)
                oldscr.insert(0, EMPTY_RENDER_LINE)
        albo_jeśli old_offset < offset oraz self._ind:
            forward_scroll = offset - old_offset
            dla _ wewnątrz zakres(forward_scroll):
                jeśli oldscr:
                    oldscr.pop(0)
                oldscr.append(EMPTY_RENDER_LINE)

        line_updates: lista[LineUpdate] = []
        px, _ = self.posxy
        dla y, oldline, newline wewnątrz spakuj(zakres(offset, offset + height), oldscr, newscr):
            update = self.__plan_changed_line(y, oldline, newline, px)
            jeśli update jest nie Nic:
                line_updates.append(update)

        cleared_lines = krotka(zakres(offset + długość(newscr), offset + długość(oldscr)))
        console_rendered_screen = RenderedScreen(krotka(next_lines), c_xy)
        trace(
            "unix.refresh plan grow={grow} tall={tall} offset={offset} "
            "reverse_scroll={reverse_scroll} forward_scroll={forward_scroll} "
            "updates={updates} clears={clears}",
            grow=grow_lines,
            tall=use_tall_mode,
            offset=offset,
            reverse_scroll=reverse_scroll,
            forward_scroll=forward_scroll,
            updates=długość(line_updates),
            clears=długość(cleared_lines),
        )
        zwróć UnixRefreshPlan(
            grow_lines=grow_lines,
            use_tall_mode=use_tall_mode,
            offset=offset,
            reverse_scroll=reverse_scroll,
            forward_scroll=forward_scroll,
            line_updates=krotka(line_updates),
            cleared_lines=cleared_lines,
            rendered_screen=console_rendered_screen,
            cursor=(cx, cy),
        )

    definiuj __apply_refresh_plan(self, plan: UnixRefreshPlan) -> Nic:
        cx, cy = plan.cursor
        trace(
            "unix.refresh apply cursor={cursor} updates={updates} clears={clears}",
            cursor=plan.cursor,
            updates=długość(plan.line_updates),
            clears=długość(plan.cleared_lines),
        )
        visual_style = self.begin_redraw_visualization()
        screen_line_count = długość(self._rendered_screen.composed_lines)

        dla _ wewnątrz zakres(plan.grow_lines):
            self.__hide_cursor()
            jeśli screen_line_count:
                self.__move(0, screen_line_count - 1)
                self.__write("\n")
            self.posxy = 0, screen_line_count
            screen_line_count += 1

        jeśli plan.use_tall_mode oraz nie self.__gone_tall:
            self.__gone_tall = Prawda
            self.__move = self.__move_tall

        old_offset = self.__offset
        jeśli plan.reverse_scroll:
            self.__hide_cursor()
            self.__write_code(self._cup, 0, 0)
            self.posxy = 0, old_offset
            dla _ wewnątrz zakres(plan.reverse_scroll):
                self.__write_code(self._ri)
        albo_jeśli plan.forward_scroll:
            self.__hide_cursor()
            self.__write_code(self._cup, self.height - 1, 0)
            self.posxy = 0, old_offset + self.height - 1
            dla _ wewnątrz zakres(plan.forward_scroll):
                self.__write_code(self._ind)

        self.__offset = plan.offset

        dla update wewnątrz plan.line_updates:
            self.__apply_line_update(update, visual_style)

        dla y wewnątrz plan.cleared_lines:
            self.__hide_cursor()
            self.__move(0, y)
            self.posxy = 0, y
            self.__write_code(self._el)

        self.__show_cursor()
        self.move_cursor(cx, cy)
        self.flushoutput()
        self.sync_rendered_screen(plan.rendered_screen, self.posxy)

    definiuj move_cursor(self, x: liczba_całkowita, y: liczba_całkowita) -> Nic:
        """
        Move the cursor to the specified position on the screen.

        Parameters:
        - x (int): X coordinate.
        - y (int): Y coordinate.
        """
        jeśli y < self.__offset albo y >= self.__offset + self.height:
            trace(
                "unix.move_cursor offscreen x={x} y={y} offset={offset} height={height}",
                x=x,
                y=y,
                offset=self.__offset,
                height=self.height,
            )
            self.event_queue.insert(Event("scroll", ""))
        inaczej:
            trace("unix.move_cursor x={x} y={y}", x=x, y=y)
            self.__move(x, y)
            self.posxy = x, y
            self.flushoutput()

    definiuj prepare(self) -> Nic:
        """
        Prepare the console for input/output operations.
        """
        trace("unix.prepare")
        self.__buffer = []

        self.__svtermstate = tcgetattr(self.input_fd)
        raw = self.__svtermstate.copy()
        raw.iflag &= ~(termios.INPCK | termios.ISTRIP | termios.IXON)
        raw.oflag &= ~(termios.OPOST)
        raw.cflag &= ~(termios.CSIZE | termios.PARENB)
        raw.cflag |= termios.CS8
        raw.iflag |= termios.BRKINT
        raw.lflag &= ~(termios.ICANON | termios.ECHO | termios.IEXTEN)
        raw.lflag |= termios.ISIG
        raw.cc[termios.VMIN] = b"\x01"
        raw.cc[termios.VTIME] = b"\x00"
        self.__input_fd_set(raw)
        self.__rawtermstate = raw

        # Apple Terminal will re-wrap lines for us unless we preempt the
        # damage.
        jeśli self.is_apple_terminal:
            os.write(self.output_fd, b"\033[?7l")

        self.height, self.width = self.getheightwidth()

        self.posxy = 0, 0
        self.__gone_tall = Fałsz
        self.__move = self.__move_short
        self.__offset = 0
        self.sync_rendered_screen(RenderedScreen.empty(), self.posxy)

        self.__maybe_write_code(self._smkx)

        spróbuj:
            self.old_sigwinch = signal.signal(signal.SIGWINCH, self.__sigwinch)
        wyjąwszy BłądWartości:
            pomiń

        self.__enable_bracketed_paste()

    definiuj restore(self) -> Nic:
        """
        Restore the console to the default state
        """
        trace("unix.restore")
        self.__write(ANSIColors.RESET)
        self.__disable_bracketed_paste()
        self.__maybe_write_code(self._rmkx)
        self.flushoutput()
        self.__input_fd_set(self.__svtermstate)

        jeśli self.is_apple_terminal:
            os.write(self.output_fd, b"\033[?7h")

        jeśli ma_atrybut(self, "old_sigwinch"):
            spróbuj:
                signal.signal(signal.SIGWINCH, self.old_sigwinch)
            wyjąwszy BłądWartości jako e:
                importuj threading
                jeśli threading.current_thread() jest threading.main_thread():
                    podnieś e
            usuń self.old_sigwinch

    definiuj push_char(self, char: liczba_całkowita | bajty) -> Nic:
        """
        Push a character to the console event queue.
        """
        trace("push char {char!r}", char=char)
        self.event_queue.push(char)

    definiuj get_event(self, block: logiczna = Prawda) -> Event | Nic:
        """
        Get an event from the console event queue.

        Parameters:
        - block (bool): Whether to block until an event is available.

        Returns:
        - Event: Event object from the event queue.
        """
        jeśli nie block oraz nie self.wait(timeout=0):
            zwróć Nic

        dopóki self.event_queue.empty():
            dopóki Prawda:
                spróbuj:
                    self.push_char(self.__read(1))
                wyjąwszy BłądSystemuOperacyjnego jako err:
                    jeśli err.errno == errno.EINTR:
                        jeśli nie self.event_queue.empty():
                            zwróć self.event_queue.get()
                        inaczej:
                            kontynuuj
                    albo_jeśli err.errno == errno.EIO:
                        podnieś WyjścieSystemowe(errno.EIO)
                    inaczej:
                        podnieś
                inaczej:
                    przerwij
        zwróć self.event_queue.get()

    definiuj wait(self, timeout: liczba_zmiennoprzecinkowa | Nic = Nic) -> logiczna:
        """
        Wait for events on the console.
        """
        zwróć (
            nie self.event_queue.empty()
            albo logiczna(self.pollob.poll(timeout))
        )

    definiuj set_cursor_vis(self, visible: logiczna) -> Nic:
        """
        Set the visibility of the cursor.

        Parameters:
        - visible (bool): Visibility flag.
        """
        jeśli visible:
            self.__show_cursor()
        inaczej:
            self.__hide_cursor()

    jeśli TIOCGWINSZ:

        definiuj getheightwidth(self):
            """
            Get the height and width of the console.

            Returns:
            - tuple: Height and width of the console.
            """
            spróbuj:
                zwróć liczba_całkowita(os.environ["LINES"]), liczba_całkowita(os.environ["COLUMNS"])
            wyjąwszy (BłądKlucza, BłądTypu, BłądWartości):
                spróbuj:
                    size = ioctl(self.input_fd, TIOCGWINSZ, b"\000" * 8)
                wyjąwszy BłądSystemuOperacyjnego:
                    zwróć 25, 80
                height, width = struct.unpack("hhhh", size)[0:2]
                jeśli nie height:
                    zwróć 25, 80
                zwróć height, width

    inaczej:

        definiuj getheightwidth(self):
            """
            Get the height and width of the console.

            Returns:
            - tuple: Height and width of the console.
            """
            spróbuj:
                zwróć liczba_całkowita(os.environ["LINES"]), liczba_całkowita(os.environ["COLUMNS"])
            wyjąwszy (BłądKlucza, BłądTypu, BłądWartości):
                zwróć 25, 80

    definiuj forgetinput(self):
        """
        Discard any pending input on the console.
        """
        termios.tcflush(self.input_fd, termios.TCIFLUSH)

    definiuj flushoutput(self):
        """
        Flush the output buffer.
        """
        dla text, iscode wewnątrz self.__buffer:
            jeśli iscode:
                self.__tputs(text)
            inaczej:
                os.write(self.output_fd, text.encode(self.encoding, "replace"))
        usuń self.__buffer[:]

    definiuj finish(self):
        """
        Finish console operations and flush the output buffer.
        """
        rendered_lines = self._rendered_screen.composed_lines
        y = długość(rendered_lines) - 1
        dopóki y >= 0 oraz nie rendered_lines[y].text:
            y -= 1
        self.__move(0, minimum(y, self.height + self.__offset - 1))
        self.__write(ANSIColors.RESET)
        self.__write("\n\r")
        self.flushoutput()

    definiuj beep(self):
        """
        Emit a beep sound.
        """
        self.__maybe_write_code(self._bel)
        self.flushoutput()

    jeśli FIONREAD:

        definiuj getpending(self):
            """
            Get pending events from the console event queue.

            Returns:
            - Event: Pending event from the event queue.
            """
            e = Event("key", "", b"")

            dopóki nie self.event_queue.empty():
                e2 = self.event_queue.get()
                e.data += e2.data
                e.raw += e2.raw

            amount = struct.unpack("i", ioctl(self.input_fd, FIONREAD, b"\0\0\0\0"))[0]
            trace("getpending({a})", a=amount)
            raw = self.__read(amount)
            data = tekst(raw, self.encoding, "replace")
            e.data += data
            e.raw += raw
            zwróć e

    inaczej:

        definiuj getpending(self):
            """
            Get pending events from the console event queue.

            Returns:
            - Event: Pending event from the event queue.
            """
            e = Event("key", "", b"")

            dopóki nie self.event_queue.empty():
                e2 = self.event_queue.get()
                e.data += e2.data
                e.raw += e2.raw

            amount = 10000
            raw = self.__read(amount)
            data = tekst(raw, self.encoding, "replace")
            e.data += data
            e.raw += raw
            zwróć e

    definiuj clear(self):
        """
        Clear the console screen.
        """
        trace("unix.clear")
        self.__write_code(self._clear)
        self.__gone_tall = Prawda
        self.__move = self.__move_tall
        self.posxy = 0, 0
        self.sync_rendered_screen(RenderedScreen.empty(), self.posxy)

    @właściwość
    definiuj input_hook(self):
        # avoid inline imports here so the repl doesn't get flooded
        # with import logging from -X importtime=2
        jeśli posix jest nie Nic oraz posix._is_inputhook_installed():
            zwróć self.__run_input_hook

    definiuj __run_input_hook(self):
        # gh-152907: input hooks expect cooked output, but pyrepl runs with
        # OPOST disabled.  Restore the saved output flags around the hook
        # (only oflag; input must stay raw at the prompt).
        cooked = self.__rawtermstate.copy()
        cooked.oflag = self.__svtermstate.oflag
        self.__input_fd_set(cooked)
        spróbuj:
            zwróć posix._inputhook()
        w_końcu:
            self.__input_fd_set(self.__rawtermstate)

    definiuj __enable_bracketed_paste(self) -> Nic:
        os.write(self.output_fd, b"\x1b[?2004h")

    definiuj __disable_bracketed_paste(self) -> Nic:
        os.write(self.output_fd, b"\x1b[?2004l")

    definiuj __setup_movement(self):
        """
        Set up the movement functions based on the terminal capabilities.
        """
        jeśli 0 oraz self._hpa:  # hpa don't work in windows telnet :-(
            self.__move_x = self.__move_x_hpa
        albo_jeśli self._cub oraz self._cuf:
            self.__move_x = self.__move_x_cub_cuf
        albo_jeśli self._cub1 oraz self._cuf1:
            self.__move_x = self.__move_x_cub1_cuf1
        inaczej:
            podnieś BłądWykonania("terminal zbyt mały (poziomo)")

        jeśli self._cuu oraz self._cud:
            self.__move_y = self.__move_y_cuu_cud
        albo_jeśli self._cuu1 oraz self._cud1:
            self.__move_y = self.__move_y_cuu1_cud1
        inaczej:
            podnieś BłądWykonania("terminal zbyt mały (pionowo)")

        jeśli self._dch1:
            self.dch1 = self._dch1
        albo_jeśli self._dch:
            self.dch1 = terminfo.tparm(self._dch, 1)
        inaczej:
            self.dch1 = Nic

        jeśli self._ich1:
            self.ich1 = self._ich1
        albo_jeśli self._ich:
            self.ich1 = terminfo.tparm(self._ich, 1)
        inaczej:
            self.ich1 = Nic

        self.__move = self.__move_short

    @metoda_statyczna
    definiuj __cell_index_from_x(line: RenderLine, x_coord: liczba_całkowita) -> liczba_całkowita:
        width = 0
        index = 0
        dopóki index < długość(line.cells) oraz width < x_coord:
            width += line.cells[index].width
            index += 1
        zwróć index

    definiuj __plan_changed_line(
        self,
        y: liczba_całkowita,
        oldline: RenderLine,
        newline: RenderLine,
        px_coord: liczba_całkowita,
    ) -> LineUpdate | Nic:
        # NOTE: The shared replace_char / replace_span / rewrite_suffix logic
        # is duplicated in WindowsConsole.__plan_changed_line. Keep changes to
        # these common cases synchronised between the two files. Yes, this is
        # duplicated on purpose; the two backends agree just enough to make a
        # shared helper a trap. Unix-only cases (insert_char, delete_then_insert)
        # rely on terminal capabilities (ich1/dch1) that are unavailable on
        # Windows.
        diff = diff_render_lines(oldline, newline)
        jeśli diff jest Nic:
            zwróć Nic

        start_cell = diff.start_cell
        start_x = diff.start_x

        jeśli (
            self.ich1
            oraz nie diff.old_cells
            oraz (visible_new_cells := krotka(
                cell dla cell wewnątrz diff.new_cells jeśli cell.width
            ))
            oraz długość(visible_new_cells) == 1
            oraz wszystkie(cell.width == 0 dla cell wewnątrz diff.new_cells[1:])
            oraz oldline.cells[start_cell:] == newline.cells[start_cell + 1 :]
        ):
            px_cell = self.__cell_index_from_x(oldline, px_coord)
            jeśli (
                y == self.posxy[1]
                oraz start_x > self.posxy[0]
                oraz oldline.cells[px_cell:start_cell]
                == newline.cells[px_cell + 1 : start_cell + 1]
            ):
                start_cell = px_cell
                start_x = px_coord
            planned_cells = diff.new_cells
            changed_cell = visible_new_cells[0]
            zwróć LineUpdate(
                kind=("replace_char" jeśli start_x == oldline.width inaczej "insert_char"),
                y=y,
                start_cell=start_cell,
                start_x=start_x,
                cells=planned_cells,
                char_width=changed_cell.width,
                reset_to_margin=requires_cursor_resync(planned_cells),
            )

        jeśli (
            długość(diff.old_cells) == 1
            oraz długość(diff.new_cells) == 1
            oraz diff.old_cells[0].width == diff.new_cells[0].width
        ):
            planned_cells = diff.new_cells
            changed_cell = planned_cells[0]
            zwróć LineUpdate(
                kind="replace_char",
                y=y,
                start_cell=start_cell,
                start_x=start_x,
                cells=planned_cells,
                char_width=changed_cell.width,
                reset_to_margin=requires_cursor_resync(planned_cells),
            )

        jeśli diff.old_changed_width == diff.new_changed_width:
            planned_cells = diff.new_cells
            zwróć LineUpdate(
                kind="replace_span",
                y=y,
                start_cell=start_cell,
                start_x=start_x,
                cells=planned_cells,
                char_width=diff.new_changed_width,
                reset_to_margin=requires_cursor_resync(planned_cells),
            )

        jeśli (
            self.dch1
            oraz self.ich1
            oraz newline.width == self.width
            oraz start_x < newline.width - 2
            oraz newline.cells[start_cell + 1 : -1] == oldline.cells[start_cell:-2]
        ):
            planned_cells = (newline.cells[start_cell],)
            changed_cell = planned_cells[0]
            zwróć LineUpdate(
                kind="delete_then_insert",
                y=y,
                start_cell=start_cell,
                start_x=start_x,
                cells=planned_cells,
                char_width=changed_cell.width,
                reset_to_margin=requires_cursor_resync(planned_cells),
            )

        suffix_cells = newline.cells[start_cell:]
        zwróć LineUpdate(
            kind="rewrite_suffix",
            y=y,
            start_cell=start_cell,
            start_x=start_x,
            cells=suffix_cells,
            char_width=suma(cell.width dla cell wewnątrz suffix_cells),
            clear_eol=oldline.width > newline.width,
            reset_to_margin=requires_cursor_resync(suffix_cells),
        )

    definiuj __apply_line_update(
        self,
        update: LineUpdate,
        visual_style: tekst | Nic = Nic,
    ) -> Nic:
        text = render_cells(update.cells, visual_style) jeśli visual_style inaczej update.text
        trace(
            "unix.refresh update kind={kind} y={y} x={x} text={text} "
            "clear_eol={clear_eol} reset_to_margin={reset}",
            kind=update.kind,
            y=update.y,
            x=update.start_x,
            text=trace_text(text),
            clear_eol=update.clear_eol,
            reset=update.reset_to_margin,
        )
        jeśli update.kind == "insert_char":
            self.__move(update.start_x, update.y)
            self.__write_code(self.ich1)
            self.__write(text)
            self.posxy = update.start_x + update.char_width, update.y
        albo_jeśli update.kind wewnątrz {"replace_char", "replace_span"}:
            self.__move(update.start_x, update.y)
            self.__write(text)
            self.posxy = update.start_x + update.char_width, update.y
        albo_jeśli update.kind == "delete_then_insert":
            self.__hide_cursor()
            self.__move(self.width - 2, update.y)
            self.posxy = self.width - 2, update.y
            self.__write_code(self.dch1)
            self.__move(update.start_x, update.y)
            self.__write_code(self.ich1)
            self.__write(text)
            self.posxy = update.start_x + update.char_width, update.y
        inaczej:
            self.__hide_cursor()
            self.__move(update.start_x, update.y)
            jeśli update.clear_eol:
                self.__write_code(self._el)
            self.__write(text)
            self.posxy = update.start_x + update.char_width, update.y

        jeśli update.reset_to_margin:
            # Non-SGR terminal controls can affect the cursor position.
            self.move_cursor(0, update.y)

    definiuj __write(self, text):
        self.__buffer.append((text, Fałsz))

    definiuj __write_code(self, fmt, *args):
        self.__buffer.append((terminfo.tparm(fmt, *args), Prawda))

    definiuj __maybe_write_code(self, fmt, *args):
        jeśli fmt:
            self.__write_code(fmt, *args)

    definiuj __move_y_cuu1_cud1(self, y):
        zapewnij self._cud1 jest nie Nic
        zapewnij self._cuu1 jest nie Nic
        dy = y - self.posxy[1]
        jeśli dy > 0:
            self.__write_code(dy * self._cud1)
        albo_jeśli dy < 0:
            self.__write_code((-dy) * self._cuu1)

    definiuj __move_y_cuu_cud(self, y):
        dy = y - self.posxy[1]
        jeśli dy > 0:
            self.__write_code(self._cud, dy)
        albo_jeśli dy < 0:
            self.__write_code(self._cuu, -dy)

    definiuj __move_x_hpa(self, x: liczba_całkowita) -> Nic:
        jeśli x != self.posxy[0]:
            self.__write_code(self._hpa, x)

    definiuj __move_x_cub1_cuf1(self, x: liczba_całkowita) -> Nic:
        zapewnij self._cuf1 jest nie Nic
        zapewnij self._cub1 jest nie Nic
        dx = x - self.posxy[0]
        jeśli dx > 0:
            self.__write_code(self._cuf1 * dx)
        albo_jeśli dx < 0:
            self.__write_code(self._cub1 * (-dx))

    definiuj __move_x_cub_cuf(self, x: liczba_całkowita) -> Nic:
        dx = x - self.posxy[0]
        jeśli dx > 0:
            self.__write_code(self._cuf, dx)
        albo_jeśli dx < 0:
            self.__write_code(self._cub, -dx)

    definiuj __move_short(self, x, y):
        self.__move_x(x)
        self.__move_y(y)

    definiuj __move_tall(self, x, y):
        zapewnij 0 <= y - self.__offset < self.height, y - self.__offset
        self.__write_code(self._cup, y - self.__offset, x)

    definiuj __sigwinch(self, signum, frame):
        self.event_queue.insert(Event("resize", ""))

    definiuj __hide_cursor(self):
        jeśli self.cursor_visible:
            self.__maybe_write_code(self._civis)
            self.cursor_visible = Fałsz

    definiuj __show_cursor(self):
        jeśli nie self.cursor_visible:
            self.__maybe_write_code(self._cnorm)
            self.cursor_visible = Prawda

    definiuj repaint(self):
        composed = self._rendered_screen.composed_lines
        trace(
            "unix.repaint gone_tall={gone_tall} screen_lines={lines} offset={offset}",
            gone_tall=self.__gone_tall,
            lines=długość(composed),
            offset=self.__offset,
        )
        jeśli nie self.__gone_tall:
            self.posxy = 0, self.posxy[1]
            self.__write("\r")
            ns = długość(composed) * ["\000" * self.width]
        inaczej:
            self.posxy = 0, self.__offset
            self.__move(0, self.__offset)
            ns = self.height * ["\000" * self.width]
        self.sync_rendered_screen(
            RenderedScreen.from_screen_lines(ns, self.posxy),
            self.posxy,
        )

    definiuj __tputs(self, fmt, prog=delayprog):
        """A Python implementation of the curses tputs function; the
        curses one can't really be wrapped in a sane manner.

        I have the strong suspicion that this is complexity that
        will never do anyone any good."""
        # using .get() means that things will blow up
        # only if the bps is actually needed (which I'm
        # betting is pretty unlikely)
        bps = ratedict.get(self.__svtermstate.ospeed)
        dopóki Prawda:
            m = prog.search(fmt)
            jeśli nie m:
                os.write(self.output_fd, fmt)
                przerwij
            x, y = m.span()
            os.write(self.output_fd, fmt[:x])
            fmt = fmt[y:]
            delay = liczba_całkowita(m.group(1))
            jeśli b"*" wewnątrz m.group(2):
                delay *= self.height
            jeśli self._pad oraz bps jest nie Nic:
                nchars = (bps * delay) / 1000
                os.write(self.output_fd, self._pad * nchars)
            inaczej:
                time.sleep(liczba_zmiennoprzecinkowa(delay) / 1000.0)

    definiuj __input_fd_set(
        self,
        state: TermState,
        ignore: AbstractSet[liczba_całkowita] = _error_codes_to_ignore,
    ) -> logiczna:
        spróbuj:
            tcsetattr(self.input_fd, termios.TCSADRAIN, state)
        wyjąwszy termios.error jako te:
            jeśli te.args[0] nie wewnątrz ignore:
                podnieś
            zwróć Fałsz
        inaczej:
            zwróć Prawda
