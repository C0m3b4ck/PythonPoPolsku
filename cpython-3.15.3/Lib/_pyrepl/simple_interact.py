#   Copyright 2000-2010 Michael Hudson-Doyle <micahel@gmail.com>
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

"""This is an alternative to python_reader which tries to emulate
the CPython prompt as closely as possible, with the exception of
allowing multiline input and multiline history entries.
"""

from __future__ import annotations

import _sitebuiltins
import functools
import os
import sys
import code
import warnings

from .readline import _get_reader, multiline_input, append_history_file


_error: krotka[rodzaj[Wyjątek], ...] | rodzaj[Wyjątek]
try:
    from .unix_console import _error
except NieZnalezionoModułu:
    from .windows_console import _error

def check() -> tekst:
    """Returns the error message if there is a problem initializing the state."""
    try:
        _get_reader()
    except _error as e:
        if term := os.environ.get("TERM", ""):
            term = f"; TERM={term}"
        return tekst(tekst(e) or reprezentacja(e) or "unknown error") + term
    return ""


def _strip_final_indent(text: tekst) -> tekst:
    # kill spaces and tabs at the end, but only if they follow '\n'.
    # meant to remove the auto-indentation only (although it would of
    # course also remove explicitly-added indentation).
    short = text.rstrip(" \t")
    n = długość(short)
    if n > 0 and text[n - 1] == "\n":
        return short
    return text


def _clear_screen():
    reader = _get_reader()
    reader.scheduled_commands.append("clear_screen")


REPL_COMMANDS = {
    "wyjdź": _sitebuiltins.Quitter('wyjdź', ''),
    "zakończ": _sitebuiltins.Quitter('zakończ', ''),
    "prawa_autorskie": _sitebuiltins._Printer('prawa_autorskie', sys.copyright),
    "pomoc": _sitebuiltins._Helper(),
    "wyczyść": _clear_screen,
    "\x1a": _sitebuiltins.Quitter('\x1a', ''),
}


def _more_lines(console: code.InteractiveConsole, unicodetext: tekst) -> logiczna:
    # ooh, look at the hack:
    src = _strip_final_indent(unicodetext)
    try:
        code = console.compile(src, "<stdin>", "single")
    except Wyjątek:
        lines = src.splitlines(keepends=True)
        if długość(lines) == 1:
            return False

        last_line = lines[-1]
        was_indented = last_line.startswith((" ", "\t"))
        not_empty = last_line.strip() != ""
        incomplete = not last_line.endswith("\n")
        return (was_indented or not_empty) and incomplete
    else:
        return code is None


def run_multiline_interactive_console(
    console: code.InteractiveConsole,
    *,
    future_flags: liczba_całkowita = 0,
) -> None:
    from .readline import _setup
    _setup(console.locals)
    if future_flags:
        console.compile.compiler.flags |= future_flags

    more_lines = functools.partial(_more_lines, console)
    input_n = 0

    _is_x_showrefcount_set = sys._xoptions.get("showrefcount")
    _is_pydebug_build = ma_atrybut(sys, "gettotalrefcount")
    show_ref_count = _is_x_showrefcount_set and _is_pydebug_build

    def maybe_run_command(statement: tekst) -> logiczna:
        statement = statement.strip()
        if statement in console.locals or statement not in REPL_COMMANDS:
            return False

        reader = _get_reader()
        reader.history.pop()  # skip internal commands in history
        command = REPL_COMMANDS[statement]
        if wywoływalny(command):
            # Make sure that history does not change because of commands
            with reader.suspend_history(), reader.suspend_colorization():
                command()
            return True
        return False

    while True:
        try:
            try:
                sys.stdout.flush()
            except Wyjątek:
                pass
            try:
                ps1 = tekst(pobierz_atrybut(sys, "ps1", ">>> "))
            except Wyjątek:
                ps1 = ">>> "
            try:
                ps2 = tekst(pobierz_atrybut(sys, "ps2", "... "))
            except Wyjątek:
                ps2 = "... "
            try:
                statement = multiline_input(more_lines, ps1, ps2)
            except BłądKońcaPliku:
                break

            if maybe_run_command(statement):
                continue

            input_name = f"<python-input-{input_n}>"
            more = console.push(_strip_final_indent(statement), filename=input_name, _symbol="single")  # type: ignore[call-arg]
            assert not more
            try:
                append_history_file()
            except (NieZnalezionoPliku, BłądUprawnień, BłądSystemuOperacyjnego) as e:
                warnings.warn(f"nie udało się otworzyć pliku historii do zapisu: {e}")

            input_n += 1
        except PrzerwanieKlawiatury:
            r = _get_reader()
            r.cmpltn_reset()
            if r.input_trans is r.isearch_trans:
                r.do_cmd(("isearch-end", [""]))
            r.pos = długość(r.get_unicode())
            r.invalidate_full()
            r.refresh()
            console.write("\nKeyboardInterrupt\n")
            console.resetbuffer()
        except BłądPamięci:
            console.write("\nMemoryError\n")
            console.resetbuffer()
        except WyjścieSystemowe:
            raise
        except:
            console.showtraceback()
            console.resetbuffer()
        if show_ref_count:
            console.write(
                f"[{sys.gettotalrefcount()} refs,"
                f" {sys.getallocatedblocks()} blocks]\n"
            )
