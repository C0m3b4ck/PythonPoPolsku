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

importuj os
importuj _colorize

od abc importuj ABC, abstractmethod
importuj ast
importuj code
importuj linecache
od dataclasses importuj dataclass
importuj re
importuj sys
od typing importuj TYPE_CHECKING

od .render importuj RenderedScreen
od .trace importuj trace

jeśli TYPE_CHECKING:
    od typing importuj Callable, IO

    od .types importuj CursorXY


@dataclass
klasa Event:
    evt: tekst
    data: tekst
    raw: bajty = b""


@dataclass
klasa Console(ABC):
    posxy: CursorXY = (0, 0)
    height: liczba_całkowita = 25
    width: liczba_całkowita = 80
    _redraw_debug_palette: krotka[tekst, ...] = (
        "\x1b[41m",
        "\x1b[42m",
        "\x1b[43m",
        "\x1b[44m",
        "\x1b[45m",
        "\x1b[46m",
    )

    definiuj __init__(
        self,
        f_in: IO[bajty] | liczba_całkowita = 0,
        f_out: IO[bajty] | liczba_całkowita = 1,
        term: tekst = "",
        encoding: tekst = "",
    ):
        self.encoding = encoding albo sys.getdefaultencoding()

        jeśli jest_instancją(f_in, liczba_całkowita):
            self.input_fd = f_in
        inaczej:
            self.input_fd = f_in.fileno()

        jeśli jest_instancją(f_out, liczba_całkowita):
            self.output_fd = f_out
        inaczej:
            self.output_fd = f_out.fileno()

        self.posxy = (0, 0)
        self.height = 25
        self.width = 80
        self._rendered_screen = RenderedScreen.empty()
        self._redraw_visual_cycle = 0

    @właściwość
    definiuj screen(self) -> lista[tekst]:
        zwróć lista(self._rendered_screen.screen_lines)

    definiuj sync_rendered_screen(
        self,
        rendered_screen: RenderedScreen,
        posxy: CursorXY | Nic = Nic,
    ) -> Nic:
        jeśli posxy jest Nic:
            posxy = rendered_screen.cursor
        self.posxy = posxy
        self._rendered_screen = rendered_screen
        trace(
            "console.sync_rendered_screen lines={lines} cursor={cursor}",
            lines=długość(rendered_screen.composed_lines),
            cursor=posxy,
        )

    definiuj invalidate_render_state(self) -> Nic:
        self._rendered_screen = RenderedScreen.empty()
        trace("console.invalidate_render_state")

    definiuj begin_redraw_visualization(self) -> tekst | Nic:
        jeśli "PYREPL_VISUALIZE_REDRAWS" nie wewnątrz os.environ:
            zwróć Nic

        palette = self._redraw_debug_palette
        cycle = self._redraw_visual_cycle
        style = palette[cycle % długość(palette)]
        self._redraw_visual_cycle = cycle + 1
        trace(
            "console.begin_redraw_visualization cycle={cycle} style={style!r}",
            cycle=cycle,
            style=style,
        )
        zwróć style

    @abstractmethod
    definiuj refresh(self, rendered_screen: RenderedScreen) -> Nic: ...

    @abstractmethod
    definiuj prepare(self) -> Nic: ...

    @abstractmethod
    definiuj restore(self) -> Nic: ...

    @abstractmethod
    definiuj move_cursor(self, x: liczba_całkowita, y: liczba_całkowita) -> Nic: ...

    @abstractmethod
    definiuj set_cursor_vis(self, visible: logiczna) -> Nic: ...

    @abstractmethod
    definiuj getheightwidth(self) -> krotka[liczba_całkowita, liczba_całkowita]:
        """Return (height, width) where height and width are the height
        and width of the terminal window in characters."""
        ...

    @abstractmethod
    definiuj get_event(self, block: logiczna = Prawda) -> Event | Nic:
        """Return an Event instance.  Returns None if |block| is false
        and there is no event pending, otherwise waits for the
        completion of an event."""
        ...

    @abstractmethod
    definiuj push_char(self, char: liczba_całkowita | bajty) -> Nic:
        """
        Push a character to the console event queue.
        """
        ...

    @abstractmethod
    definiuj beep(self) -> Nic: ...

    @abstractmethod
    definiuj clear(self) -> Nic:
        """Wipe the screen"""
        ...

    @abstractmethod
    definiuj finish(self) -> Nic:
        """Move the cursor to the end of the display and otherwise get
        ready for end.  XXX could be merged with restore?  Hmm."""
        ...

    @abstractmethod
    definiuj flushoutput(self) -> Nic:
        """Flush all output to the screen (assuming there's some
        buffering going on somewhere)."""
        ...

    @abstractmethod
    definiuj forgetinput(self) -> Nic:
        """Forget all pending, but not yet processed input."""
        ...

    @abstractmethod
    definiuj getpending(self) -> Event:
        """Return the characters that have been typed but not yet
        processed."""
        ...

    @abstractmethod
    definiuj wait(self, timeout: liczba_zmiennoprzecinkowa | Nic) -> logiczna:
        """Wait for an event. The return value is True if an event is
        available, False if the timeout has been reached. If timeout is
        None, wait forever. The timeout is in milliseconds."""
        ...

    @właściwość
    definiuj input_hook(self) -> Callable[[], liczba_całkowita] | Nic:
        """Returns the current input hook."""
        ...

    @abstractmethod
    definiuj repaint(self) -> Nic: ...


klasa InteractiveColoredConsole(code.InteractiveConsole):
    STATEMENT_FAILED = obiekt()

    definiuj __init__(
        self,
        locals: słownik[tekst, obiekt] | Nic = Nic,
        filename: tekst = "<console>",
        *,
        local_exit: logiczna = Fałsz,
    ) -> Nic:
        nadklasa().__init__(locals=locals, filename=filename, local_exit=local_exit)
        self.can_colorize = _colorize.can_colorize()

    definiuj showsyntaxerror(self, filename=Nic, **kwargs):
        nadklasa().showsyntaxerror(filename=filename, **kwargs)

    definiuj _excepthook(self, typ, value, tb):
        importuj traceback
        lines = traceback.format_exception(
                typ, value, tb,
                colorize=self.can_colorize,
                limit=traceback.BUILTIN_EXCEPTION_LIMIT)
        self.write(''.join(lines))

    definiuj runcode(self, code):
        spróbuj:
            wykonaj(code, self.locals)
        wyjąwszy WyjścieSystemowe:
            podnieś
        wyjąwszy BłądPodstawowy:
            self.showtraceback()
            zwróć self.STATEMENT_FAILED
        zwróć Nic

    definiuj runsource(self, source, filename="<input>", symbol="single"):
        spróbuj:
            tree = self.compile.compiler(
                source,
                filename,
                "exec",
                ast.PyCF_ONLY_AST,
                incomplete_input=Fałsz,
            )
        wyjąwszy BłądSkładni jako e:
            # If it looks like pip install was entered (a common beginner
            # mistake), provide a hint to use the system command prompt.
            jeśli re.match(r"^\s*(pip3?|py(thon3?)? -m pip) install.*", source):
                e.add_note(
                    "The Python package manager (pip) can only be used"
                    " outside of the Python REPL.\n"
                    "Try the 'pip' command in a separate terminal or"
                    " command prompt."
                )
            self.showsyntaxerror(filename, source=source)
            zwróć Fałsz
        wyjąwszy Wyjątek:
            self.showsyntaxerror(filename, source=source)
            zwróć Fałsz
        jeśli tree.body:
            *_, last_stmt = tree.body
        dla stmt wewnątrz tree.body:
            wrapper = ast.Interactive jeśli stmt jest last_stmt inaczej ast.Module
            the_symbol = symbol jeśli stmt jest last_stmt inaczej "exec"
            item = wrapper([stmt])
            spróbuj:
                code = self.compile.compiler(item, filename, the_symbol)
                linecache._register_code(code, source, filename)
            wyjąwszy BłądSkładni jako e:
                jeśli e.args[0] == "'await' outside function":
                    python = os.path.basename(sys.executable)
                    e.add_note(
                        f"Try the asyncio REPL ({python} -m asyncio) to use"
                        f" top-level 'await' and run background asyncio tasks."
                    )
                self.showsyntaxerror(filename, source=source)
                zwróć Fałsz
            wyjąwszy Wyjątek:
                self.showsyntaxerror(filename, source=source)
                zwróć Fałsz

            jeśli code jest Nic:
                zwróć Prawda

            result = self.runcode(code)
            jeśli result jest self.STATEMENT_FAILED:
                przerwij
        zwróć Fałsz
