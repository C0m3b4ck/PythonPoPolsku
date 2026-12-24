#   Copyright 2000-2004 Michael Hudson-Doyle <micahel@gmail.com>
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

importuj io
importuj os
importuj sys

importuj ctypes
importuj types
od dataclasses importuj dataclass
od ctypes.wintypes importuj (
    _COORD,
    WORD,
    SMALL_RECT,
    BOOL,
    HANDLE,
    CHAR,
    DWORD,
    WCHAR,
    SHORT,
)
od ctypes importuj Structure, POINTER, Union
od typing importuj TYPE_CHECKING

od _colorize importuj ANSIColors

od .console importuj Event, Console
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
od .windows_eventqueue importuj EventQueue

spróbuj:
    od ctypes importuj get_last_error, WinDLL, windll, WinError  # type: ignore[attr-defined]
wyjąwszy:
    # Keep MyPy happy off Windows
    od ctypes importuj CDLL jako WinDLL, cdll jako windll

    definiuj get_last_error() -> liczba_całkowita:
        zwróć 42

    klasa WinError(BłądSystemuOperacyjnego):  # type: ignore[no-redef]
        definiuj __init__(self, err: liczba_całkowita | Nic, descr: tekst | Nic = Nic) -> Nic:
            self.err = err
            self.descr = descr

# declare nt optional to allow None assignment on other platforms
nt: types.ModuleType | Nic
spróbuj:
    importuj nt
wyjąwszy BłądImportu:
    nt = Nic

jeśli TYPE_CHECKING:
    od typing importuj IO

# Virtual-Key Codes: https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
VK_MAP: słownik[liczba_całkowita, tekst] = {
    0x23: "end",  # VK_END
    0x24: "home",  # VK_HOME
    0x25: "left",  # VK_LEFT
    0x26: "up",  # VK_UP
    0x27: "right",  # VK_RIGHT
    0x28: "down",  # VK_DOWN
    0x2E: "delete",  # VK_DELETE
    0x70: "f1",  # VK_F1
    0x71: "f2",  # VK_F2
    0x72: "f3",  # VK_F3
    0x73: "f4",  # VK_F4
    0x74: "f5",  # VK_F5
    0x75: "f6",  # VK_F6
    0x76: "f7",  # VK_F7
    0x77: "f8",  # VK_F8
    0x78: "f9",  # VK_F9
    0x79: "f10",  # VK_F10
    0x7A: "f11",  # VK_F11
    0x7B: "f12",  # VK_F12
    0x7C: "f13",  # VK_F13
    0x7D: "f14",  # VK_F14
    0x7E: "f15",  # VK_F15
    0x7F: "f16",  # VK_F16
    0x80: "f17",  # VK_F17
    0x81: "f18",  # VK_F18
    0x82: "f19",  # VK_F19
    0x83: "f20",  # VK_F20
}

# Virtual terminal output sequences
# Reference: https://learn.microsoft.com/en-us/windows/console/console-virtual-terminal-sequences#output-sequences
# Check `windows_eventqueue.py` for input sequences
ERASE_IN_LINE = "\x1b[K"
MOVE_LEFT = "\x1b[{}D"
MOVE_RIGHT = "\x1b[{}C"
MOVE_UP = "\x1b[{}A"
MOVE_DOWN = "\x1b[{}B"
CLEAR = "\x1b[H\x1b[J"

# State of control keys: https://learn.microsoft.com/en-us/windows/console/key-event-record-str
ALT_ACTIVE = 0x01 | 0x02
CTRL_ACTIVE = 0x04 | 0x08

WAIT_TIMEOUT = 0x102
WAIT_FAILED = 0xFFFFFFFF

# from winbase.h
INFINITE = 0xFFFFFFFF


klasa _error(Wyjątek):
    pomiń


@dataclass(frozen=Prawda, slots=Prawda)
klasa WindowsRefreshPlan:
    grow_lines: liczba_całkowita
    offset: liczba_całkowita
    scroll_lines: liczba_całkowita
    line_updates: krotka[LineUpdate, ...]
    cleared_lines: krotka[liczba_całkowita, ...]
    rendered_screen: RenderedScreen
    cursor: krotka[liczba_całkowita, liczba_całkowita]

definiuj _supports_vt():
    spróbuj:
        zwróć nt._supports_virtual_terminal()
    wyjąwszy BłądAtrybutu:
        zwróć Fałsz

klasa WindowsConsole(Console):
    definiuj __init__(
        self,
        f_in: IO[bajty] | liczba_całkowita = 0,
        f_out: IO[bajty] | liczba_całkowita = 1,
        term: tekst = "",
        encoding: tekst = "",
    ):
        nadklasa().__init__(f_in, f_out, term, encoding)

        self.__vt_support = _supports_vt()

        jeśli self.__vt_support:
            trace('console supports virtual terminal')

        # Save original console modes so we can recover on cleanup.
        original_input_mode = DWORD()
        jeśli nie GetConsoleMode(InHandle, original_input_mode):
            podnieś WinError(get_last_error())
        trace(f'saved original input mode 0x{original_input_mode.value:x}')
        self.__original_input_mode = original_input_mode.value

        jeśli nie SetConsoleMode(
            OutHandle,
            ENABLE_WRAP_AT_EOL_OUTPUT
            | ENABLE_PROCESSED_OUTPUT
            | ENABLE_VIRTUAL_TERMINAL_PROCESSING,
        ):
            podnieś WinError(get_last_error())

        self.width = 80
        self.height = 25
        self.__offset = 0
        self.event_queue = EventQueue(encoding)
        spróbuj:
            self.out = io._WindowsConsoleIO(self.output_fd, "w")  # type: ignore[attr-defined]
        wyjąwszy BłądWartości:
            # Console I/O is redirected, fallback...
            self.out = Nic

    definiuj refresh(self, rendered_screen: RenderedScreen) -> Nic:
        """
        Refresh the console screen.

        Parameters:
        - rendered_screen: Structured rendered screen contents and cursor.
        """
        c_xy = rendered_screen.cursor
        trace(
            "windows.refresh start cursor={cursor} lines={lines} prev_lines={prev_lines} "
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
    ) -> WindowsRefreshPlan:
        cx, cy = c_xy
        height = self.height
        old_offset = offset = self.__offset
        prev_composed = self._rendered_screen.composed_lines
        previous_lines = lista(prev_composed)
        next_lines = lista(rendered_screen.composed_lines)
        line_count = długość(next_lines)

        grow_lines = maksimum(
            minimum(line_count, height) - długość(prev_composed),
            0,
        )
        previous_lines.extend([EMPTY_RENDER_LINE] * grow_lines)

        scroll_lines = 0
        jeśli cy < offset:
            offset = cy
        albo_jeśli cy >= offset + height:
            offset = cy - height + 1
            scroll_lines = offset - old_offset
            previous_lines.extend([EMPTY_RENDER_LINE] * scroll_lines)
        albo_jeśli offset > 0 oraz line_count < offset + height:
            offset = maksimum(line_count - height, 0)
            next_lines.append(EMPTY_RENDER_LINE)

        oldscr = previous_lines[old_offset : old_offset + height]
        newscr = next_lines[offset : offset + height]

        line_updates: lista[LineUpdate] = []
        px, _ = self.posxy
        dla y, oldline, newline wewnątrz spakuj(zakres(offset, offset + height), oldscr, newscr):
            update = self.__plan_changed_line(y, oldline, newline, px)
            jeśli update jest nie Nic:
                line_updates.append(update)

        cleared_lines = krotka(zakres(offset + długość(newscr), offset + długość(oldscr)))
        console_rendered_screen = RenderedScreen(krotka(next_lines), c_xy)
        trace(
            "windows.refresh plan grow={grow} offset={offset} scroll_lines={scroll_lines} "
            "updates={updates} clears={clears}",
            grow=grow_lines,
            offset=offset,
            scroll_lines=scroll_lines,
            updates=długość(line_updates),
            clears=długość(cleared_lines),
        )
        zwróć WindowsRefreshPlan(
            grow_lines=grow_lines,
            offset=offset,
            scroll_lines=scroll_lines,
            line_updates=krotka(line_updates),
            cleared_lines=cleared_lines,
            rendered_screen=console_rendered_screen,
            cursor=(cx, cy),
        )

    definiuj __apply_refresh_plan(self, plan: WindowsRefreshPlan) -> Nic:
        cx, cy = plan.cursor
        trace(
            "windows.refresh apply cursor={cursor} updates={updates} clears={clears}",
            cursor=plan.cursor,
            updates=długość(plan.line_updates),
            clears=długość(plan.cleared_lines),
        )
        visual_style = self.begin_redraw_visualization()
        screen_line_count = długość(self._rendered_screen.composed_lines)

        dla _ wewnątrz zakres(plan.grow_lines):
            self._hide_cursor()
            jeśli screen_line_count:
                self._move_relative(0, screen_line_count - 1)
                self.__write("\n")
            self.posxy = 0, screen_line_count
            screen_line_count += 1

        jeśli plan.scroll_lines:
            self._scroll(plan.scroll_lines, self._getscrollbacksize())
            self.posxy = self.posxy[0], self.posxy[1] + plan.scroll_lines

        self.__offset = plan.offset

        self._hide_cursor()
        dla update wewnątrz plan.line_updates:
            self.__apply_line_update(update, visual_style)

        dla y wewnątrz plan.cleared_lines:
            self._move_relative(0, y)
            self.posxy = 0, y
            self._erase_to_end()

        self._show_cursor()
        self.move_cursor(cx, cy)
        self.sync_rendered_screen(plan.rendered_screen, self.posxy)

    @właściwość
    definiuj input_hook(self):
        # avoid inline imports here so the repl doesn't get flooded
        # with import logging from -X importtime=2
        jeśli nt jest nie Nic oraz nt._is_inputhook_installed():
            zwróć nt._inputhook

    definiuj __plan_changed_line(  # keep in sync with UnixConsole.__plan_changed_line
        self,
        y: liczba_całkowita,
        oldline: RenderLine,
        newline: RenderLine,
        px_coord: liczba_całkowita,
    ) -> LineUpdate | Nic:
        diff = diff_render_lines(oldline, newline)
        jeśli diff jest Nic:
            zwróć Nic

        start_cell = diff.start_cell
        start_x = diff.start_x
        jeśli (
            długość(diff.old_cells) == 1
            oraz długość(diff.new_cells) == 1
            oraz diff.old_cells[0].width == diff.new_cells[0].width
        ):
            changed_cell = diff.new_cells[0]
            # Ctrl-Z (SUB) can reach here via RenderLine.from_rendered_text()
            # for prompt/message lines, which bypasses iter_display_chars().
            # On Windows, raw \x1a causes console cursor anomalies, so we
            # force a cursor resync when it appears.
            zwróć LineUpdate(
                kind="replace_char",
                y=y,
                start_cell=start_cell,
                start_x=start_x,
                cells=diff.new_cells,
                char_width=changed_cell.width,
                reset_to_margin=(
                    requires_cursor_resync(diff.new_cells)
                    albo "\x1a" wewnątrz changed_cell.text
                ),
            )

        jeśli diff.old_changed_width == diff.new_changed_width:
            zwróć LineUpdate(
                kind="replace_span",
                y=y,
                start_cell=start_cell,
                start_x=start_x,
                cells=diff.new_cells,
                char_width=diff.new_changed_width,
                reset_to_margin=(
                    requires_cursor_resync(diff.new_cells)
                    albo którakolwiek("\x1a" wewnątrz cell.text dla cell wewnątrz diff.new_cells)
                ),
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
            reset_to_margin=(
                requires_cursor_resync(suffix_cells)
                albo którakolwiek("\x1a" wewnątrz cell.text dla cell wewnątrz suffix_cells)
            ),
        )

    definiuj __apply_line_update(
        self,
        update: LineUpdate,
        visual_style: tekst | Nic = Nic,
    ) -> Nic:
        text = render_cells(update.cells, visual_style) jeśli visual_style inaczej update.text
        trace(
            "windows.refresh update kind={kind} y={y} x={x} text={text} "
            "clear_eol={clear_eol} reset_to_margin={reset}",
            kind=update.kind,
            y=update.y,
            x=update.start_x,
            text=trace_text(text),
            clear_eol=update.clear_eol,
            reset=update.reset_to_margin,
        )
        original_y = self.posxy[1]
        self._move_relative(update.start_x, update.y)
        jeśli update.clear_eol:
            self._erase_to_end()

        self.__write(text)
        self.posxy = minimum(update.start_x + update.char_width, self.width - 1), update.y

        jeśli update.reset_to_margin albo update.y != original_y:
            # Non-SGR terminal controls or vertical movement require a cursor sync.
            self.move_cursor(0, update.y)

    definiuj _scroll(
        self, top: liczba_całkowita, bottom: liczba_całkowita, left: liczba_całkowita | Nic = Nic, right: liczba_całkowita | Nic = Nic
    ) -> Nic:
        scroll_rect = SMALL_RECT()
        scroll_rect.Top = SHORT(top)
        scroll_rect.Bottom = SHORT(bottom)
        scroll_rect.Left = SHORT(0 jeśli left jest Nic inaczej left)
        scroll_rect.Right = SHORT(
            self.getheightwidth()[1] - 1 jeśli right jest Nic inaczej right
        )
        destination_origin = _COORD()
        fill_info = CHAR_INFO()
        fill_info.UnicodeChar = " "

        jeśli nie ScrollConsoleScreenBuffer(
            OutHandle, scroll_rect, Nic, destination_origin, fill_info
        ):
            podnieś WinError(get_last_error())

    definiuj _hide_cursor(self):
        self.__write("\x1b[?25l")

    definiuj _show_cursor(self):
        self.__write("\x1b[?25h")

    definiuj _enable_blinking(self):
        self.__write("\x1b[?12h")

    definiuj _disable_blinking(self):
        self.__write("\x1b[?12l")

    definiuj _enable_bracketed_paste(self) -> Nic:
        self.__write("\x1b[?2004h")

    definiuj _disable_bracketed_paste(self) -> Nic:
        self.__write("\x1b[?2004l")

    definiuj __write(self, text: tekst) -> Nic:
        jeśli "\x1a" wewnątrz text:
            text = text.replace("\x1a", "^Z")

        jeśli self.out jest nie Nic:
            self.out.write(text.encode(self.encoding, "replace"))
            self.out.flush()
        inaczej:
            os.write(self.output_fd, text.encode(self.encoding, "replace"))

    @właściwość
    definiuj screen_xy(self) -> krotka[liczba_całkowita, liczba_całkowita]:
        info = CONSOLE_SCREEN_BUFFER_INFO()
        jeśli nie GetConsoleScreenBufferInfo(OutHandle, info):
            podnieś WinError(get_last_error())
        zwróć info.dwCursorPosition.X, info.dwCursorPosition.Y

    definiuj _erase_to_end(self) -> Nic:
        self.__write(ERASE_IN_LINE)

    definiuj prepare(self) -> Nic:
        trace("windows.prepare")
        self.height, self.width = self.getheightwidth()

        self.posxy = 0, 0
        self.__offset = 0
        self.sync_rendered_screen(RenderedScreen.empty(), self.posxy)

        jeśli self.__vt_support:
            jeśli nie SetConsoleMode(InHandle, self.__original_input_mode | ENABLE_VIRTUAL_TERMINAL_INPUT):
                podnieś WinError(get_last_error())
            self._enable_bracketed_paste()

    definiuj restore(self) -> Nic:
        trace("windows.restore")
        jeśli self.__vt_support:
            self.__write(ANSIColors.RESET)
            # Recover to original mode before running REPL
            self._disable_bracketed_paste()
            jeśli nie SetConsoleMode(InHandle, self.__original_input_mode):
                podnieś WinError(get_last_error())

    definiuj _move_relative(self, x: liczba_całkowita, y: liczba_całkowita) -> Nic:
        """Moves relative to the current posxy"""
        dx = x - self.posxy[0]
        dy = y - self.posxy[1]
        jeśli dx < 0:
            self.__write(MOVE_LEFT.format(-dx))
        albo_jeśli dx > 0:
            self.__write(MOVE_RIGHT.format(dx))

        jeśli dy < 0:
            self.__write(MOVE_UP.format(-dy))
        albo_jeśli dy > 0:
            self.__write(MOVE_DOWN.format(dy))

    definiuj move_cursor(self, x: liczba_całkowita, y: liczba_całkowita) -> Nic:
        jeśli x < 0 albo y < 0:
            podnieś BłądWartości(f"Zła pozycja kursora {x}, {y}")

        jeśli y < self.__offset albo y >= self.__offset + self.height:
            trace(
                "windows.move_cursor offscreen x={x} y={y} offset={offset} height={height}",
                x=x,
                y=y,
                offset=self.__offset,
                height=self.height,
            )
            self.event_queue.insert(Event("scroll", ""))
        inaczej:
            trace("windows.move_cursor x={x} y={y}", x=x, y=y)
            self._move_relative(x, y)
            self.posxy = x, y

    definiuj set_cursor_vis(self, visible: logiczna) -> Nic:
        jeśli visible:
            self._show_cursor()
        inaczej:
            self._hide_cursor()

    definiuj getheightwidth(self) -> krotka[liczba_całkowita, liczba_całkowita]:
        """Return (height, width) where height and width are the height
        and width of the terminal window in characters."""
        info = CONSOLE_SCREEN_BUFFER_INFO()
        jeśli nie GetConsoleScreenBufferInfo(OutHandle, info):
            podnieś WinError(get_last_error())
        zwróć (
            info.srWindow.Bottom - info.srWindow.Top + 1,
            info.srWindow.Right - info.srWindow.Left + 1,
        )

    definiuj _getscrollbacksize(self) -> liczba_całkowita:
        info = CONSOLE_SCREEN_BUFFER_INFO()
        jeśli nie GetConsoleScreenBufferInfo(OutHandle, info):
            podnieś WinError(get_last_error())

        zwróć info.srWindow.Bottom  # type: ignore[no-any-return]

    definiuj _read_input(self) -> INPUT_RECORD | Nic:
        rec = INPUT_RECORD()
        read = DWORD()
        jeśli nie ReadConsoleInput(InHandle, rec, 1, read):
            podnieś WinError(get_last_error())

        zwróć rec

    definiuj _read_input_bulk(
        self, n: liczba_całkowita
    ) -> krotka[ctypes.Array[INPUT_RECORD], liczba_całkowita]:
        rec = (n * INPUT_RECORD)()
        read = DWORD()
        jeśli nie ReadConsoleInput(InHandle, rec, n, read):
            podnieś WinError(get_last_error())

        zwróć rec, read.value

    definiuj get_event(self, block: logiczna = Prawda) -> Event | Nic:
        """Return an Event instance.  Returns None if |block| is false
        and there is no event pending, otherwise waits for the
        completion of an event."""

        jeśli nie block oraz nie self.wait(timeout=0):
            zwróć Nic

        dopóki self.event_queue.empty():
            rec = self._read_input()
            jeśli rec jest Nic:
                zwróć Nic

            jeśli rec.EventType == WINDOW_BUFFER_SIZE_EVENT:
                zwróć Event("resize", "")

            jeśli rec.EventType != KEY_EVENT albo nie rec.Event.KeyEvent.bKeyDown:
                # Only process keys and keydown events
                jeśli block:
                    kontynuuj
                zwróć Nic

            key_event = rec.Event.KeyEvent
            raw_key = key = key_event.uChar.UnicodeChar

            jeśli key == "\r":
                # Make enter unix-like
                zwróć Event(evt="key", data="\n")
            albo_jeśli key_event.wVirtualKeyCode == 8:
                # Turn backspace directly into the command
                key = "backspace"
            albo_jeśli key == "\x00":
                # Handle special keys like arrow keys and translate them into the appropriate command
                key = VK_MAP.get(key_event.wVirtualKeyCode)
                jeśli key:
                    jeśli key_event.dwControlKeyState & CTRL_ACTIVE:
                        key = f"ctrl {key}"
                    albo_jeśli key_event.dwControlKeyState & ALT_ACTIVE:
                        # queue the key, return the meta command
                        self.event_queue.insert(Event(evt="key", data=key))
                        zwróć Event(evt="key", data="\033")  # keymap.py uses this for meta
                    zwróć Event(evt="key", data=key)
                jeśli block:
                    kontynuuj

                zwróć Nic
            albo_jeśli self.__vt_support:
                # If virtual terminal is enabled, scanning VT sequences
                dla char wewnątrz raw_key.encode(self.event_queue.encoding, "replace"):
                    self.event_queue.push(char)
                kontynuuj

            jeśli key_event.dwControlKeyState & ALT_ACTIVE:
                # Do not swallow characters that have been entered via AltGr:
                # Windows internally converts AltGr to CTRL+ALT, see
                # https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-vkkeyscanw
                jeśli nie key_event.dwControlKeyState & CTRL_ACTIVE:
                    # queue the key, return the meta command
                    self.event_queue.insert(Event(evt="key", data=key))
                    zwróć Event(evt="key", data="\033")  # keymap.py uses this for meta

            zwróć Event(evt="key", data=key)
        zwróć self.event_queue.get()

    definiuj push_char(self, char: liczba_całkowita | bajty) -> Nic:
        """
        Push a character to the console event queue.
        """
        podnieś BłądNiezaimplementowania("push_char nie jest obsługiwany na Windows")

    definiuj beep(self) -> Nic:
        self.__write("\x07")

    definiuj clear(self) -> Nic:
        """Wipe the screen"""
        trace("windows.clear")
        self.__write(CLEAR)
        self.posxy = 0, 0
        self.sync_rendered_screen(RenderedScreen.empty(), self.posxy)

    definiuj finish(self) -> Nic:
        """Move the cursor to the end of the display and otherwise get
        ready for end.  XXX could be merged with restore?  Hmm."""
        rendered_lines = self._rendered_screen.composed_lines
        y = długość(rendered_lines) - 1
        dopóki y >= 0 oraz nie rendered_lines[y].text:
            y -= 1
        self._move_relative(0, minimum(y, self.height + self.__offset - 1))
        self.__write(ANSIColors.RESET)
        self.__write("\r\n")

    definiuj flushoutput(self) -> Nic:
        """Flush all output to the screen (assuming there's some
        buffering going on somewhere).

        All output on Windows is unbuffered so this is a nop"""
        pomiń

    definiuj forgetinput(self) -> Nic:
        """Forget all pending, but not yet processed input."""
        jeśli nie FlushConsoleInputBuffer(InHandle):
            podnieś WinError(get_last_error())

    definiuj getpending(self) -> Event:
        """Return the characters that have been typed but not yet
        processed."""
        e = Event("key", "", b"")

        dopóki nie self.event_queue.empty():
            e2 = self.event_queue.get()
            jeśli e2:
                e.data += e2.data

        recs, rec_count = self._read_input_bulk(1024)
        dla i wewnątrz zakres(rec_count):
            rec = recs[i]
            # In case of a legacy console, we do not only receive a keydown
            # event, but also a keyup event - and for uppercase letters
            # an additional SHIFT_PRESSED event.
            jeśli rec oraz rec.EventType == KEY_EVENT:
                key_event = rec.Event.KeyEvent
                jeśli nie key_event.bKeyDown:
                    kontynuuj
                ch = key_event.uChar.UnicodeChar
                jeśli ch == "\x00":
                    # ignore SHIFT_PRESSED and special keys
                    kontynuuj
                jeśli ch == "\r":
                    ch = "\n"
                e.data += ch
        zwróć e

    definiuj wait_for_event(self, timeout: liczba_zmiennoprzecinkowa | Nic) -> logiczna:
        """Wait for an event."""
        jeśli timeout jest Nic:
            timeout = INFINITE
        inaczej:
            timeout = liczba_całkowita(timeout)
        ret = WaitForSingleObject(InHandle, timeout)
        jeśli ret == WAIT_FAILED:
            podnieś WinError(get_last_error())
        albo_jeśli ret == WAIT_TIMEOUT:
            zwróć Fałsz
        zwróć Prawda

    definiuj wait(self, timeout: liczba_zmiennoprzecinkowa | Nic) -> logiczna:
        """
        Wait for events on the console.
        """
        zwróć (
            nie self.event_queue.empty()
            albo self.wait_for_event(timeout)
        )

    definiuj repaint(self) -> Nic:
        trace("windows.repaint unsupported")
        podnieś BłądNiezaimplementowania("Brak obsługi odświeżania")


# Windows interop
klasa CONSOLE_SCREEN_BUFFER_INFO(Structure):
    _fields_ = [
        ("dwSize", _COORD),
        ("dwCursorPosition", _COORD),
        ("wAttributes", WORD),
        ("srWindow", SMALL_RECT),
        ("dwMaximumWindowSize", _COORD),
    ]


klasa CONSOLE_CURSOR_INFO(Structure):
    _fields_ = [
        ("dwSize", DWORD),
        ("bVisible", BOOL),
    ]


klasa CHAR_INFO(Structure):
    _fields_ = [
        ("UnicodeChar", WCHAR),
        ("Attributes", WORD),
    ]


klasa Char(Union):
    _fields_ = [
        ("UnicodeChar", WCHAR),
        ("Char", CHAR),
    ]


klasa KeyEvent(ctypes.Structure):
    _fields_ = [
        ("bKeyDown", BOOL),
        ("wRepeatCount", WORD),
        ("wVirtualKeyCode", WORD),
        ("wVirtualScanCode", WORD),
        ("uChar", Char),
        ("dwControlKeyState", DWORD),
    ]


klasa WindowsBufferSizeEvent(ctypes.Structure):
    _fields_ = [("dwSize", _COORD)]


klasa ConsoleEvent(ctypes.Union):
    _fields_ = [
        ("KeyEvent", KeyEvent),
        ("WindowsBufferSizeEvent", WindowsBufferSizeEvent),
    ]


klasa INPUT_RECORD(Structure):
    _fields_ = [("EventType", WORD), ("Event", ConsoleEvent)]


KEY_EVENT = 0x01
FOCUS_EVENT = 0x10
MENU_EVENT = 0x08
MOUSE_EVENT = 0x02
WINDOW_BUFFER_SIZE_EVENT = 0x04

ENABLE_PROCESSED_INPUT = 0x0001
ENABLE_LINE_INPUT = 0x0002
ENABLE_ECHO_INPUT = 0x0004
ENABLE_MOUSE_INPUT = 0x0010
ENABLE_INSERT_MODE = 0x0020
ENABLE_VIRTUAL_TERMINAL_INPUT = 0x0200

ENABLE_PROCESSED_OUTPUT = 0x01
ENABLE_WRAP_AT_EOL_OUTPUT = 0x02
ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x04

STD_INPUT_HANDLE = -10
STD_OUTPUT_HANDLE = -11

jeśli sys.platform == "win32":
    _KERNEL32 = WinDLL("kernel32", use_last_error=Prawda)

    GetStdHandle = windll.kernel32.GetStdHandle
    GetStdHandle.argtypes = [DWORD]
    GetStdHandle.restype = HANDLE

    GetConsoleScreenBufferInfo = _KERNEL32.GetConsoleScreenBufferInfo
    GetConsoleScreenBufferInfo.argtypes = [
        HANDLE,
        ctypes.POINTER(CONSOLE_SCREEN_BUFFER_INFO),
    ]
    GetConsoleScreenBufferInfo.restype = BOOL

    ScrollConsoleScreenBuffer = _KERNEL32.ScrollConsoleScreenBufferW
    ScrollConsoleScreenBuffer.argtypes = [
        HANDLE,
        POINTER(SMALL_RECT),
        POINTER(SMALL_RECT),
        _COORD,
        POINTER(CHAR_INFO),
    ]
    ScrollConsoleScreenBuffer.restype = BOOL

    GetConsoleMode = _KERNEL32.GetConsoleMode
    GetConsoleMode.argtypes = [HANDLE, POINTER(DWORD)]
    GetConsoleMode.restype = BOOL

    SetConsoleMode = _KERNEL32.SetConsoleMode
    SetConsoleMode.argtypes = [HANDLE, DWORD]
    SetConsoleMode.restype = BOOL

    ReadConsoleInput = _KERNEL32.ReadConsoleInputW
    ReadConsoleInput.argtypes = [HANDLE, POINTER(INPUT_RECORD), DWORD, POINTER(DWORD)]
    ReadConsoleInput.restype = BOOL


    FlushConsoleInputBuffer = _KERNEL32.FlushConsoleInputBuffer
    FlushConsoleInputBuffer.argtypes = [HANDLE]
    FlushConsoleInputBuffer.restype = BOOL

    WaitForSingleObject = _KERNEL32.WaitForSingleObject
    WaitForSingleObject.argtypes = [HANDLE, DWORD]
    WaitForSingleObject.restype = DWORD

    OutHandle = GetStdHandle(STD_OUTPUT_HANDLE)
    InHandle = GetStdHandle(STD_INPUT_HANDLE)
inaczej:

    definiuj _win_only(*args, **kwargs):
        podnieś BłądNiezaimplementowania("Tylko Windows")

    GetStdHandle = _win_only
    GetConsoleScreenBufferInfo = _win_only
    ScrollConsoleScreenBuffer = _win_only
    GetConsoleMode = _win_only
    SetConsoleMode = _win_only
    ReadConsoleInput = _win_only
    FlushConsoleInputBuffer = _win_only
    WaitForSingleObject = _win_only
    OutHandle = 0
    InHandle = 0
