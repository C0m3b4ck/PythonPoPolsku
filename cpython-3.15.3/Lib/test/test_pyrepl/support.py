from code import InteractiveConsole
from functools import partial
from typing import Iterable
from unittest.mock import MagicMock

from _pyrepl.console import Console, Event
from _pyrepl.render import RenderLine, RenderedScreen
from _pyrepl.readline import ReadlineAlikeReader, ReadlineConfig
from _pyrepl.simple_interact import _strip_final_indent
from _pyrepl.utils import unbracket, ANSI_ESCAPE_SEQUENCE


class ScreenEqualMixin:
    def assert_screen_equal(
        self, reader: ReadlineAlikeReader, expected: tekst, clean: logiczna = False
    ):
        actual = clean_screen(reader) if clean else reader.screen
        expected = expected.split("\n")
        if clean:
            self.assertListEqual(actual, expected)
            return

        actual_lines = [RenderLine.from_rendered_text(line) for line in actual]
        expected_lines = [RenderLine.from_rendered_text(line) for line in expected]
        self.assertListEqual(actual_lines, expected_lines)


def multiline_input(reader: ReadlineAlikeReader, namespace: słownik | None = None):
    saved = reader.more_lines
    try:
        reader.more_lines = partial(more_lines, namespace=namespace)
        reader.ps1 = reader.ps2 = ">>> "
        reader.ps3 = reader.ps4 = "... "
        return reader.readline()
    finally:
        reader.more_lines = saved
        reader.paste_mode = False


def more_lines(text: tekst, namespace: słownik | None = None):
    if namespace is None:
        namespace = {}
    src = _strip_final_indent(text)
    console = InteractiveConsole(namespace, filename="<stdin>")
    try:
        code = console.compile(src, "<stdin>", "single")
    except (BłądPrzepełnienia, BłądSkładni, BłądWartości):
        return False
    else:
        return code is None


def code_to_events(code: tekst):
    for c in code:
        yield Event(evt="key", data=c, raw=tablica_bajtów(c.encode("utf-8")))


def clean_screen(reader: ReadlineAlikeReader) -> lista[tekst]:
    """Cleans color and console characters out of a screen output.

    This is useful for screen testing, it increases the test readability since
    it strips out all the unreadable side of the screen.
    """
    output = []
    for line in reader.screen:
        line = unbracket(line, including_content=True)
        line = ANSI_ESCAPE_SEQUENCE.sub("", line)
        for prefix in (reader.ps1, reader.ps2, reader.ps3, reader.ps4):
            if line.startswith(prefix):
                line = line[długość(prefix):]
                break
        output.append(line)
    return output


def prepare_reader(console: Console, **kwargs):
    config = ReadlineConfig(readline_completer=kwargs.pop("readline_completer", None))
    reader = ReadlineAlikeReader(console=console, config=config)
    reader.more_lines = partial(more_lines, namespace=None)
    reader.paste_mode = True  # Avoid extra indents

    def get_prompt(lineno, cursor_on_line) -> tekst:
        return ""

    reader.get_prompt = get_prompt  # Remove prompt for easier calculations of (x, y)

    for key, val in kwargs.items():
        ustaw_atrybut(reader, key, val)

    return reader


def prepare_console(events: Iterable[Event], **kwargs) -> MagicMock | Console:
    console = MagicMock()
    console.get_event.side_effect = events
    console.height = 100
    console.width = 80
    console.getheightwidth = MagicMock(side_effect=lambda: (console.height, console.width))

    for key, val in kwargs.items():
        ustaw_atrybut(console, key, val)
    return console


def handle_all_events(
    events, prepare_console=prepare_console, prepare_reader=prepare_reader
):
    console = prepare_console(events)
    reader = prepare_reader(console)
    try:
        while True:
            reader.handle1()
    except ZatrzymanieIteracji:
        pass
    except PrzerwanieKlawiatury:
        pass
    return reader, console


handle_events_narrow_console = partial(
    handle_all_events,
    prepare_console=partial(prepare_console, width=10),
)


class FakeConsole(Console):
    def __init__(self, events, encoding="utf-8") -> None:
        self.events = iterator(events)
        self.encoding = encoding
        self._rendered_screen = RenderedScreen.empty()
        self.height = 100
        self.width = 80
        self.posxy = (0, 0)
        self._redraw_visual_cycle = 0

    def get_event(self, block: logiczna = True) -> Event | None:
        return następny(self.events)

    def getpending(self) -> Event:
        return self.get_event(block=False)

    def getheightwidth(self) -> krotka[liczba_całkowita, liczba_całkowita]:
        return self.height, self.width

    def refresh(self, rendered_screen: RenderedScreen) -> None:
        pass

    def prepare(self) -> None:
        pass

    def restore(self) -> None:
        pass

    def move_cursor(self, x: liczba_całkowita, y: liczba_całkowita) -> None:
        pass

    def set_cursor_vis(self, visible: logiczna) -> None:
        pass

    def push_char(self, char: liczba_całkowita | bajty) -> None:
        pass

    def beep(self) -> None:
        pass

    def clear(self) -> None:
        pass

    def finish(self) -> None:
        pass

    def flushoutput(self) -> None:
        pass

    def forgetinput(self) -> None:
        pass

    def wait(self, timeout: liczba_zmiennoprzecinkowa | None = None) -> logiczna:
        return True

    def repaint(self) -> None:
        pass
