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

od __future__ importuj annotations

importuj _sitebuiltins
importuj functools
importuj os
importuj sys
importuj code
importuj warnings

od .readline importuj _get_reader, multiline_input, append_history_file


_error: krotka[rodzaj[Wyjątek], ...] | rodzaj[Wyjątek]
spróbuj:
    od .unix_console importuj _error
wyjąwszy NieZnalezionoModułu:
    od .windows_console importuj _error

definiuj check() -> tekst:
    """Returns the error message if there is a problem initializing the state."""
    spróbuj:
        _get_reader()
    wyjąwszy _error jako e:
        jeśli term := os.environ.get("TERM", ""):
            term = f"; TERM={term}"
        zwróć tekst(tekst(e) albo reprezentacja(e) albo "unknown error") + term
    zwróć ""


definiuj _strip_final_indent(text: tekst) -> tekst:
    # kill spaces and tabs at the end, but only if they follow '\n'.
    # meant to remove the auto-indentation only (although it would of
    # course also remove explicitly-added indentation).
    short = text.rstrip(" \t")
    n = długość(short)
    jeśli n > 0 oraz text[n - 1] == "\n":
        zwróć short
    zwróć text


definiuj _clear_screen():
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


definiuj _more_lines(console: code.InteractiveConsole, unicodetext: tekst) -> logiczna:
    # ooh, look at the hack:
    src = _strip_final_indent(unicodetext)
    spróbuj:
        code = console.compile(src, "<stdin>", "single")
    wyjąwszy Wyjątek:
        lines = src.splitlines(keepends=Prawda)
        jeśli długość(lines) == 1:
            zwróć Fałsz

        last_line = lines[-1]
        was_indented = last_line.startswith((" ", "\t"))
        not_empty = last_line.strip() != ""
        incomplete = nie last_line.endswith("\n")
        zwróć (was_indented albo not_empty) oraz incomplete
    inaczej:
        zwróć code jest Nic


definiuj run_multiline_interactive_console(
    console: code.InteractiveConsole,
    *,
    future_flags: liczba_całkowita = 0,
) -> Nic:
    od .readline importuj _setup
    _setup(console.locals)
    jeśli future_flags:
        console.compile.compiler.flags |= future_flags

    more_lines = functools.partial(_more_lines, console)
    input_n = 0

    _is_x_showrefcount_set = sys._xoptions.get("showrefcount")
    _is_pydebug_build = ma_atrybut(sys, "gettotalrefcount")
    show_ref_count = _is_x_showrefcount_set oraz _is_pydebug_build

    definiuj maybe_run_command(statement: tekst) -> logiczna:
        statement = statement.strip()
        jeśli statement wewnątrz console.locals albo statement nie wewnątrz REPL_COMMANDS:
            zwróć Fałsz

        reader = _get_reader()
        reader.history.pop()  # skip internal commands in history
        command = REPL_COMMANDS[statement]
        jeśli wywoływalny(command):
            # Make sure that history does not change because of commands
            przy reader.suspend_history(), reader.suspend_colorization():
                command()
            zwróć Prawda
        zwróć Fałsz

    dopóki Prawda:
        spróbuj:
            spróbuj:
                sys.stdout.flush()
            wyjąwszy Wyjątek:
                pomiń
            spróbuj:
                ps1 = tekst(pobierz_atrybut(sys, "ps1", ">>> "))
            wyjąwszy Wyjątek:
                ps1 = ">>> "
            spróbuj:
                ps2 = tekst(pobierz_atrybut(sys, "ps2", "... "))
            wyjąwszy Wyjątek:
                ps2 = "... "
            spróbuj:
                statement = multiline_input(more_lines, ps1, ps2)
            wyjąwszy BłądKońcaPliku:
                przerwij

            jeśli maybe_run_command(statement):
                kontynuuj

            input_name = f"<python-input-{input_n}>"
            more = console.push(_strip_final_indent(statement), filename=input_name, _symbol="single")  # type: ignore[call-arg]
            zapewnij nie more
            spróbuj:
                append_history_file()
            wyjąwszy (NieZnalezionoPliku, BłądUprawnień, BłądSystemuOperacyjnego) jako e:
                warnings.warn(f"nie udało się otworzyć pliku historii do zapisu: {e}")

            input_n += 1
        wyjąwszy PrzerwanieKlawiatury:
            r = _get_reader()
            r.cmpltn_reset()
            jeśli r.input_trans jest r.isearch_trans:
                r.do_cmd(("isearch-end", [""]))
            r.pos = długość(r.get_unicode())
            r.invalidate_full()
            r.refresh()
            console.write("\nKeyboardInterrupt\n")
            console.resetbuffer()
        wyjąwszy BłądPamięci:
            console.write("\nMemoryError\n")
            console.resetbuffer()
        wyjąwszy WyjścieSystemowe:
            podnieś
        wyjąwszy:
            console.showtraceback()
            console.resetbuffer()
        jeśli show_ref_count:
            console.write(
                f"[{sys.gettotalrefcount()} refs,"
                f" {sys.getallocatedblocks()} blocks]\n"
            )
