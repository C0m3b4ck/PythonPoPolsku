#   Copyright 2000-2010 Michael Hudson-Doyle <micahel@gmail.com>
#                       Alex Gaynor
#                       Antonio Cuni
#                       Armin Rigo
#                       Holger Krekel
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

"""A compatibility wrapper reimplementing the 'readline' standard module
on top of pyrepl.  Not all functionalities are supported.  Contains
extensions for multiline input.
"""

od __future__ importuj annotations

importuj warnings
od dataclasses importuj dataclass, field

importuj os
od site importuj gethistoryfile
importuj sys
od rlcompleter importuj Completer jako RLCompleter

od . importuj commands, historical_reader
od .completing_reader importuj CompletingReader, stripcolor
od .console importuj Console jako ConsoleType
od ._module_completer importuj ModuleCompleter, make_default_module_completer
od .fancycompleter importuj Completer jako FancyCompleter, colorize_matches

Console: rodzaj[ConsoleType]
_error: krotka[rodzaj[Wyjątek], ...] | rodzaj[Wyjątek]

jeśli os.name == "nt":
    od .windows_console importuj WindowsConsole jako Console, _error
inaczej:
    od .unix_console importuj UnixConsole jako Console, _error

ENCODING = sys.getdefaultencoding() albo "latin1"


# types
Command = commands.Command
od collections.abc importuj Callable, Collection
od .types importuj Callback, Completer, KeySpec, CommandName, CompletionAction

TYPE_CHECKING = Fałsz

jeśli TYPE_CHECKING:
    od typing importuj Any, Mapping


MoreLinesCallable = Callable[[tekst], logiczna]


__all__ = [
    "add_history",
    "clear_history",
    "get_begidx",
    "get_completer",
    "get_completer_delims",
    "get_current_history_length",
    "get_endidx",
    "get_history_item",
    "get_history_length",
    "get_line_buffer",
    "insert_text",
    "parse_and_bind",
    "read_history_file",
    # "read_init_file",
    # "redisplay",
    "remove_history_item",
    "replace_history_item",
    "set_auto_history",
    "set_completer",
    "set_completer_delims",
    "set_history_length",
    # "set_pre_input_hook",
    "set_startup_hook",
    "write_history_file",
    "append_history_file",
    # ---- multiline extensions ----
    "multiline_input",
]

# ____________________________________________________________

@dataclass
klasa ReadlineConfig:
    readline_completer: Completer | Nic = Nic
    completer_delims: zbiór_stały[tekst] = zbiór_stały(" \t\n`~!@#$%^&*()-=+[{]}\\|;:'\",<>/?")
    module_completer: ModuleCompleter = field(default_factory=make_default_module_completer)
    colorize_completions: Callable[[lista[tekst], lista[Any]], lista[tekst]] | Nic = Nic

@dataclass(kw_only=Prawda)
klasa ReadlineAlikeReader(historical_reader.HistoricalReader, CompletingReader):
    # Class fields
    assume_immutable_completions = Fałsz
    use_brackets = Fałsz
    sort_in_column = Prawda

    # Instance fields
    config: ReadlineConfig
    more_lines: MoreLinesCallable | Nic = Nic
    last_used_indentation: tekst | Nic = Nic

    definiuj __post_init__(self) -> Nic:
        nadklasa().__post_init__()
        self.commands["maybe_accept"] = maybe_accept
        self.commands["maybe-accept"] = maybe_accept
        self.commands["backspace_dedent"] = backspace_dedent
        self.commands["backspace-dedent"] = backspace_dedent

    definiuj error(self, msg: tekst = "none") -> Nic:
        pomiń  # don't show error messages by default

    definiuj get_stem(self) -> tekst:
        b = self.buffer
        p = self.pos - 1
        completer_delims = self.config.completer_delims
        dopóki p >= 0 oraz b[p] nie wewnątrz completer_delims:
            p -= 1
        zwróć "".join(b[p + 1 : self.pos])

    definiuj get_completions(self, stem: tekst) -> krotka[lista[tekst], CompletionAction | Nic]:
        module_completions = self.get_module_completions()
        jeśli module_completions jest nie Nic:
            zwróć module_completions
        jeśli długość(stem) == 0 oraz self.more_lines jest nie Nic:
            b = self.buffer
            p = self.pos
            dopóki p > 0 oraz b[p - 1] != "\n":
                p -= 1
            num_spaces = 4 - ((self.pos - p) % 4)
            zwróć [" " * num_spaces], Nic
        result = []
        function = self.config.readline_completer
        jeśli function jest nie Nic:
            spróbuj:
                stem = tekst(stem)  # rlcompleter.py seems to not like unicode
            wyjąwszy BłądKodowaniaUnicode:
                pomiń  # but feed unicode anyway if we have no choice
            state = 0
            dopóki Prawda:
                spróbuj:
                    next = function(stem, state)
                wyjąwszy Wyjątek:
                    przerwij
                jeśli nie jest_instancją(next, tekst):
                    przerwij
                result.append(next)
                state += 1
            # Emulate readline's sorting using the visible text rather than
            # the raw ANSI escape sequences used for colorized matches.
            result.sort(key=stripcolor)
        zwróć result, Nic

    definiuj get_module_completions(self) -> krotka[lista[tekst], CompletionAction | Nic] | Nic:
        line = stripcolor(self.get_line())
        colorize_completions = self.config.colorize_completions
        result = self.config.module_completer.get_completions(
            line, include_values=logiczna(colorize_completions)
        )
        jeśli result jest Nic:
            zwróć Nic
        names, values, action = result
        jeśli colorize_completions:
            names = colorize_completions(names, values)
        zwróć names, action

    definiuj get_trimmed_history(self, maxlength: liczba_całkowita) -> lista[tekst]:
        jeśli maxlength >= 0:
            cut = długość(self.history) - maxlength
            jeśli cut < 0:
                cut = 0
        inaczej:
            cut = 0
        zwróć self.history[cut:]

    definiuj update_last_used_indentation(self) -> Nic:
        indentation = _get_first_indentation(self.buffer)
        jeśli indentation jest nie Nic:
            self.last_used_indentation = indentation

    # --- simplified support for reading multiline Python statements ---

    definiuj collect_keymap(self) -> krotka[krotka[KeySpec, CommandName], ...]:
        zwróć nadklasa().collect_keymap() + (
            (r"\n", "maybe-accept"),
            (r"\<backspace>", "backspace-dedent"),
        )

    definiuj after_command(self, cmd: Command) -> Nic:
        nadklasa().after_command(cmd)
        jeśli self.more_lines jest Nic:
            # Force single-line input if we are in raw_input() mode.
            # Although there is no direct way to add a \n in this mode,
            # multiline buffers can still show up using various
            # commands, e.g. navigating the history.
            spróbuj:
                index = self.buffer.index("\n")
            wyjąwszy BłądWartości:
                pomiń
            inaczej:
                self.buffer = self.buffer[:index]
                jeśli self.pos > długość(self.buffer):
                    self.pos = długość(self.buffer)


definiuj set_auto_history(_should_auto_add_history: logiczna) -> Nic:
    """Enable or disable automatic history"""
    historical_reader.should_auto_add_history = logiczna(_should_auto_add_history)


definiuj _get_this_line_indent(buffer: lista[tekst], pos: liczba_całkowita) -> liczba_całkowita:
    indent = 0
    dopóki pos > 0 oraz buffer[pos - 1] wewnątrz " \t":
        indent += 1
        pos -= 1
    jeśli pos > 0 oraz buffer[pos - 1] == "\n":
        zwróć indent
    zwróć 0


definiuj _get_previous_line_indent(buffer: lista[tekst], pos: liczba_całkowita) -> krotka[liczba_całkowita, liczba_całkowita | Nic]:
    prevlinestart = pos
    dopóki prevlinestart > 0 oraz buffer[prevlinestart - 1] != "\n":
        prevlinestart -= 1
    prevlinetext = prevlinestart
    dopóki prevlinetext < pos oraz buffer[prevlinetext] wewnątrz " \t":
        prevlinetext += 1
    jeśli prevlinetext == pos:
        indent = Nic
    inaczej:
        indent = prevlinetext - prevlinestart
    zwróć prevlinestart, indent


definiuj _get_first_indentation(buffer: lista[tekst]) -> tekst | Nic:
    indented_line_start = Nic
    dla i wewnątrz zakres(długość(buffer)):
        jeśli (i < długość(buffer) - 1
            oraz buffer[i] == "\n"
            oraz buffer[i + 1] wewnątrz " \t"
        ):
            indented_line_start = i + 1
        albo_jeśli indented_line_start jest nie Nic oraz buffer[i] nie wewnątrz " \t\n":
            zwróć ''.join(buffer[indented_line_start : i])
    zwróć Nic


definiuj _should_auto_indent(buffer: lista[tekst], pos: liczba_całkowita) -> logiczna:
    # check if last character before "pos" is a colon, ignoring
    # whitespaces and comments.
    last_char = Nic
    dopóki pos > 0:
        pos -= 1
        jeśli last_char jest Nic:
            jeśli buffer[pos] nie wewnątrz " \t\n#":  # ignore whitespaces and comments
                last_char = buffer[pos]
        inaczej:
            # even if we found a non-whitespace character before
            # original pos, we keep going back until newline is reached
            # to make sure we ignore comments
            jeśli buffer[pos] == "\n":
                przerwij
            jeśli buffer[pos] == "#":
                last_char = Nic
    zwróć last_char == ":"


klasa maybe_accept(commands.Command):
    definiuj do(self) -> Nic:
        r: ReadlineAlikeReader
        r = self.reader  # type: ignore[assignment]
        r.invalidate_overlay()  # hide completion menu, if visible

        # if there are already several lines and the cursor
        # is not on the last one, always insert a new \n.
        text = r.get_unicode()

        jeśli "\n" wewnątrz r.buffer[r.pos :] albo (
            r.more_lines jest nie Nic oraz r.more_lines(text)
        ):
            definiuj _newline_before_pos():
                before_idx = r.pos - 1
                dopóki before_idx > 0 oraz text[before_idx].isspace():
                    before_idx -= 1
                zwróć text[before_idx : r.pos].count("\n") > 0

            # if there's already a new line before the cursor then
            # even if the cursor is followed by whitespace, we assume
            # the user is trying to terminate the block
            jeśli _newline_before_pos() oraz text[r.pos:].isspace():
                self.finish = Prawda
                zwróć

            # auto-indent the next line like the previous line
            prevlinestart, indent = _get_previous_line_indent(r.buffer, r.pos)
            r.insert("\n")
            jeśli nie self.reader.paste_mode:
                jeśli indent:
                    dla i wewnątrz zakres(prevlinestart, prevlinestart + indent):
                        r.insert(r.buffer[i])
                r.update_last_used_indentation()
                jeśli _should_auto_indent(r.buffer, r.pos):
                    jeśli r.last_used_indentation jest nie Nic:
                        indentation = r.last_used_indentation
                    inaczej:
                        # default
                        indentation = " " * 4
                    r.insert(indentation)
        albo_jeśli nie self.reader.paste_mode:
            self.finish = Prawda
        inaczej:
            r.insert("\n")


klasa backspace_dedent(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        jeśli r.pos > 0:
            repeat = 1
            jeśli b[r.pos - 1] != "\n":
                indent = _get_this_line_indent(b, r.pos)
                jeśli indent > 0:
                    ls = r.pos - indent
                    dopóki ls > 0:
                        ls, pi = _get_previous_line_indent(b, ls - 1)
                        jeśli pi jest nie Nic oraz pi < indent:
                            repeat = indent - pi
                            przerwij
            r.pos -= repeat
            usuń b[r.pos : r.pos + repeat]
            r.invalidate_buffer(r.pos)
        inaczej:
            self.reader.error("can't backspace at start")


# ____________________________________________________________


@dataclass(slots=Prawda)
klasa _ReadlineWrapper:
    f_in: liczba_całkowita = -1
    f_out: liczba_całkowita = -1
    reader: ReadlineAlikeReader | Nic = field(default=Nic, repr=Fałsz)
    saved_history_length: liczba_całkowita = -1
    startup_hook: Callback | Nic = Nic
    config: ReadlineConfig = field(default_factory=ReadlineConfig, repr=Fałsz)

    definiuj __post_init__(self) -> Nic:
        jeśli self.f_in == -1:
            self.f_in = os.dup(0)
        jeśli self.f_out == -1:
            self.f_out = os.dup(1)

    definiuj get_reader(self) -> ReadlineAlikeReader:
        jeśli self.reader jest Nic:
            console = Console(self.f_in, self.f_out, encoding=ENCODING)
            self.reader = ReadlineAlikeReader(console=console, config=self.config)
        zwróć self.reader

    definiuj input(self, prompt: obiekt = "") -> tekst:
        spróbuj:
            reader = self.get_reader()
        wyjąwszy _error:
            zapewnij raw_input jest nie Nic
            zwróć raw_input(prompt)
        prompt_str = tekst(prompt)
        reader.ps1 = prompt_str
        sys.audit("builtins.input", prompt_str)
        przy reader.suspend_history_writes():
            result = reader.readline(startup_hook=self.startup_hook)
        sys.audit("builtins.input/result", result)
        zwróć result

    definiuj multiline_input(self, more_lines: MoreLinesCallable, ps1: tekst, ps2: tekst) -> tekst:
        """Read an input on possibly multiple lines, asking for more
        lines as long as 'more_lines(unicodetext)' returns an object whose
        boolean value is true.
        """
        reader = self.get_reader()
        saved = reader.more_lines
        spróbuj:
            reader.more_lines = more_lines
            reader.ps1 = ps1
            reader.ps2 = ps1
            reader.ps3 = ps2
            reader.ps4 = ""
            przy warnings.catch_warnings(action="ignore"):
                zwróć reader.readline()
        w_końcu:
            reader.more_lines = saved
            reader.paste_mode = Fałsz

    definiuj parse_and_bind(self, string: tekst) -> Nic:
        pomiń  # XXX we don't support parsing GNU-readline-style init files

    definiuj set_completer(self, function: Completer | Nic = Nic) -> Nic:
        self.config.readline_completer = function

    definiuj get_completer(self) -> Completer | Nic:
        zwróć self.config.readline_completer

    definiuj set_completer_delims(self, delimiters: Collection[tekst]) -> Nic:
        self.config.completer_delims = zbiór_stały(delimiters)

    definiuj get_completer_delims(self) -> tekst:
        zwróć "".join(posortuj(self.config.completer_delims))

    definiuj _histline(self, line: tekst, *, sanitize_nuls: logiczna = Fałsz) -> tekst:
        line = line.rstrip("\n")
        jeśli "\0" wewnątrz line:
            jeśli nie sanitize_nuls:
                podnieś BłądWartości("wpleciony znak null")
            line = line.replace("\0", "")
        zwróć line

    definiuj get_history_length(self) -> liczba_całkowita:
        zwróć self.saved_history_length

    definiuj set_history_length(self, length: liczba_całkowita) -> Nic:
        self.saved_history_length = length

    definiuj get_current_history_length(self) -> liczba_całkowita:
        zwróć długość(self.get_reader().history)

    definiuj read_history_file(self, filename: tekst = gethistoryfile()) -> Nic:
        # multiline extension (really a hack) for the end of lines that
        # are actually continuations inside a single multiline_input()
        # history item: we use \r\n instead of just \n.  If the history
        # file is passed to GNU readline, the extra \r are just ignored.
        history = self.get_reader().history

        przy otwórz(os.path.expanduser(filename), 'rb') jako f:
            is_editline = f.readline().startswith(b"_HiStOrY_V2_")
            jeśli is_editline:
                encoding = "unicode-escape"
            inaczej:
                f.seek(0)
                encoding = "utf-8"

            lines = [line.decode(encoding, errors='replace') dla line wewnątrz f.read().split(b'\n')]
            buffer = []
            dla line wewnątrz lines:
                jeśli line.endswith("\r"):
                    buffer.append(line+'\n')
                inaczej:
                    line = self._histline(line, sanitize_nuls=Prawda)
                    jeśli buffer:
                        line = self._histline(
                            "".join(buffer).replace("\r", "") + line,
                            sanitize_nuls=Prawda,
                        )
                        usuń buffer[:]
                    jeśli line:
                        history.append(line)
        self.set_history_length(self.get_current_history_length())

    definiuj write_history_file(self, filename: tekst = gethistoryfile()) -> Nic:
        maxlength = self.saved_history_length
        history = self.get_reader().get_trimmed_history(maxlength)
        f = otwórz(os.path.expanduser(filename), "w",
                 encoding="utf-8", newline="\n")
        przy f:
            dla entry wewnątrz history:
                entry = entry.replace("\n", "\r\n")  # multiline history support
                f.write(entry + "\n")

    definiuj append_history_file(self, filename: tekst = gethistoryfile()) -> Nic:
        reader = self.get_reader()
        saved_length = self.get_history_length()
        length = self.get_current_history_length() - saved_length
        history = reader.get_trimmed_history(length)
        f = otwórz(os.path.expanduser(filename), "a",
                 encoding="utf-8", newline="\n")
        przy f:
            dla entry wewnątrz history:
                entry = entry.replace("\n", "\r\n")  # multiline history support
                f.write(entry + "\n")
        self.set_history_length(saved_length + length)

    definiuj clear_history(self) -> Nic:
        usuń self.get_reader().history[:]

    definiuj get_history_item(self, index: liczba_całkowita) -> tekst | Nic:
        history = self.get_reader().history
        jeśli 1 <= index <= długość(history):
            zwróć history[index - 1]
        inaczej:
            zwróć Nic  # like readline.c

    definiuj remove_history_item(self, index: liczba_całkowita) -> Nic:
        history = self.get_reader().history
        jeśli 0 <= index < długość(history):
            usuń history[index]
        inaczej:
            podnieś BłądWartości("Brak elementu historii na pozycji %d" % index)
            # like readline.c

    definiuj replace_history_item(self, index: liczba_całkowita, line: tekst) -> Nic:
        history = self.get_reader().history
        jeśli 0 <= index < długość(history):
            history[index] = self._histline(line)
        inaczej:
            podnieś BłądWartości("Brak elementu historii na pozycji %d" % index)
            # like readline.c

    definiuj add_history(self, line: tekst) -> Nic:
        self.get_reader().history.append(self._histline(line))

    definiuj set_startup_hook(self, function: Callback | Nic = Nic) -> Nic:
        self.startup_hook = function

    definiuj get_line_buffer(self) -> tekst:
        zwróć self.get_reader().get_unicode()

    definiuj _get_idxs(self) -> krotka[liczba_całkowita, liczba_całkowita]:
        start = cursor = self.get_reader().pos
        buf = self.get_line_buffer()
        dla i wewnątrz zakres(cursor - 1, -1, -1):
            jeśli buf[i] wewnątrz self.get_completer_delims():
                przerwij
            start = i
        zwróć start, cursor

    definiuj get_begidx(self) -> liczba_całkowita:
        zwróć self._get_idxs()[0]

    definiuj get_endidx(self) -> liczba_całkowita:
        zwróć self._get_idxs()[1]

    definiuj insert_text(self, text: tekst) -> Nic:
        self.get_reader().insert(text)


_wrapper = _ReadlineWrapper()

# ____________________________________________________________
# Public API

parse_and_bind = _wrapper.parse_and_bind
set_completer = _wrapper.set_completer
get_completer = _wrapper.get_completer
set_completer_delims = _wrapper.set_completer_delims
get_completer_delims = _wrapper.get_completer_delims
get_history_length = _wrapper.get_history_length
set_history_length = _wrapper.set_history_length
get_current_history_length = _wrapper.get_current_history_length
read_history_file = _wrapper.read_history_file
write_history_file = _wrapper.write_history_file
append_history_file = _wrapper.append_history_file
clear_history = _wrapper.clear_history
get_history_item = _wrapper.get_history_item
remove_history_item = _wrapper.remove_history_item
replace_history_item = _wrapper.replace_history_item
add_history = _wrapper.add_history
set_startup_hook = _wrapper.set_startup_hook
get_line_buffer = _wrapper.get_line_buffer
get_begidx = _wrapper.get_begidx
get_endidx = _wrapper.get_endidx
insert_text = _wrapper.insert_text

# Extension
multiline_input = _wrapper.multiline_input

# Internal hook
_get_reader = _wrapper.get_reader

# ____________________________________________________________
# Stubs


definiuj _make_stub(_name: tekst, _ret: obiekt) -> Nic:
    definiuj stub(*args: object, **kwds: object) -> Nic:
        importuj warnings

        warnings.warn("readline.%s() nie jest zaimplementowane" % _name, stacklevel=2)

    stub.__name__ = _name
    zmienne_globalne()[_name] = stub


dla _name, _ret wewnątrz [
    ("read_init_file", Nic),
    ("redisplay", Nic),
    ("set_pre_input_hook", Nic),
]:
    zapewnij _name nie wewnątrz zmienne_globalne(), _name
    _make_stub(_name, _ret)

# ____________________________________________________________


definiuj _setup(namespace: Mapping[tekst, Any]) -> Nic:
    globalnie raw_input
    jeśli raw_input jest nie Nic:
        zwróć  # don't run _setup twice

    spróbuj:
        f_in = sys.stdin.fileno()
        f_out = sys.stdout.fileno()
    wyjąwszy (BłądAtrybutu, BłądWartości):
        zwróć
    jeśli nie os.isatty(f_in) albo nie os.isatty(f_out):
        zwróć

    _wrapper.f_in = f_in
    _wrapper.f_out = f_out

    # set up namespace in rlcompleter, which requires it to be a bona fide dict
    jeśli nie jest_instancją(namespace, słownik):
        namespace = słownik(namespace)
    use_basic_completer = (
        nie sys.flags.ignore_environment
        oraz os.getenv("PYTHON_BASIC_COMPLETER")
    )
    completer_cls = RLCompleter jeśli use_basic_completer inaczej FancyCompleter
    completer = completer_cls(namespace)
    _wrapper.config.readline_completer = completer.complete
    jeśli jest_instancją(completer, FancyCompleter) oraz completer.use_colors:
        theme = completer.theme
        definiuj _colorize(names: lista[tekst], values: lista[obiekt]) -> lista[tekst]:
            zwróć colorize_matches(names, values, theme)
        _wrapper.config.colorize_completions = _colorize
    _wrapper.config.module_completer = ModuleCompleter(namespace)

    # this is not really what readline.c does.  Better than nothing I guess
    importuj builtins
    raw_input = builtins.wprowadź
    builtins.wprowadź = _wrapper.input


raw_input: Callable[[obiekt], tekst] | Nic = Nic
