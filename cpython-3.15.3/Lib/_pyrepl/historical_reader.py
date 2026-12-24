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

od contextlib importuj contextmanager
od dataclasses importuj dataclass, field

od . importuj commands, input
od .reader importuj Reader


jeśli Fałsz:
    od .types importuj SimpleContextManager, KeySpec, CommandName


isearch_keymap: krotka[krotka[KeySpec, CommandName], ...] = krotka(
    [("\\%03o" % c, "isearch-end") dla c wewnątrz zakres(256) jeśli znak(c) != "\\"]
    + [(c, "isearch-add-character") dla c wewnątrz przekształć(znak, zakres(32, 127)) jeśli c != "\\"]
    + [
        ("\\%03o" % c, "isearch-add-character")
        dla c wewnątrz zakres(256)
        jeśli znak(c).isalpha() oraz znak(c) != "\\"
    ]
    + [
        ("\\\\", "self-insert"),
        (r"\C-r", "isearch-backwards"),
        (r"\C-s", "isearch-forwards"),
        (r"\C-c", "isearch-cancel"),
        (r"\C-g", "isearch-cancel"),
        (r"\<backspace>", "isearch-backspace"),
    ]
)

ISEARCH_DIRECTION_NONE = ""
ISEARCH_DIRECTION_BACKWARDS = "r"
ISEARCH_DIRECTION_FORWARDS = "f"


klasa next_history(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        jeśli r.historyi == długość(r.history):
            r.error("end of history list")
            zwróć
        r.select_item(r.historyi + 1)


klasa previous_history(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        jeśli r.historyi == 0:
            r.error("start of history list")
            zwróć
        r.select_item(r.historyi - 1)


klasa history_search_backward(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.search_next(forwards=Fałsz)


klasa history_search_forward(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.search_next(forwards=Prawda)


klasa restore_history(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        jeśli r.historyi != długość(r.history):
            jeśli r.get_unicode() != r.history[r.historyi]:
                r.buffer = lista(r.history[r.historyi])
                r.pos = długość(r.buffer)
                r.invalidate_buffer(0)


klasa first_history(commands.Command):
    definiuj do(self) -> Nic:
        self.reader.select_item(0)


klasa last_history(commands.Command):
    definiuj do(self) -> Nic:
        self.reader.select_item(długość(self.reader.history))


klasa operate_and_get_next(commands.FinishCommand):
    definiuj do(self) -> Nic:
        self.reader.next_history = self.reader.historyi + 1


klasa yank_arg(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        jeśli r.last_command jest self.__class__:
            r.yank_arg_i += 1
        inaczej:
            r.yank_arg_i = 0
        jeśli r.historyi < r.yank_arg_i:
            r.error("beginning of history list")
            zwróć
        a = r.get_arg(-1)
        # XXX how to split?
        words = r.get_item(r.historyi - r.yank_arg_i - 1).split()
        jeśli a < -długość(words) albo a >= długość(words):
            r.error("no such arg")
            zwróć
        w = words[a]
        b = r.buffer
        jeśli r.yank_arg_i > 0:
            o = długość(r.yank_arg_yanked)
        inaczej:
            o = 0
        start = r.pos - o
        b[r.pos - o : r.pos] = lista(w)
        r.yank_arg_yanked = w
        r.pos += długość(w) - o
        r.invalidate_buffer(start)


klasa forward_history_isearch(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.isearch_direction = ISEARCH_DIRECTION_FORWARDS
        r.isearch_start = r.historyi, r.pos
        r.isearch_term = ""
        r.invalidate_prompt()
        r.push_input_trans(r.isearch_trans)


klasa reverse_history_isearch(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.isearch_direction = ISEARCH_DIRECTION_BACKWARDS
        r.invalidate_prompt()
        r.isearch_term = ""
        r.push_input_trans(r.isearch_trans)
        r.isearch_start = r.historyi, r.pos


klasa isearch_cancel(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.isearch_direction = ISEARCH_DIRECTION_NONE
        r.pop_input_trans()
        r.select_item(r.isearch_start[0])
        r.pos = r.isearch_start[1]
        r.invalidate_prompt()


klasa isearch_add_character(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        r.isearch_term += self.event[-1]
        r.invalidate_prompt()
        p = r.pos + długość(r.isearch_term) - 1
        jeśli b[p : p + 1] != [r.isearch_term[-1]]:
            r.isearch_next()


klasa isearch_backspace(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        jeśli długość(r.isearch_term) > 0:
            r.isearch_term = r.isearch_term[:-1]
            r.invalidate_prompt()
        inaczej:
            r.error("nothing to rubout")


klasa isearch_forwards(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.isearch_direction = ISEARCH_DIRECTION_FORWARDS
        r.isearch_next()


klasa isearch_backwards(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.isearch_direction = ISEARCH_DIRECTION_BACKWARDS
        r.isearch_next()


klasa isearch_end(commands.Command):
    definiuj do(self) -> Nic:
        r = self.reader
        r.isearch_direction = ISEARCH_DIRECTION_NONE
        r.console.forgetinput()
        r.pop_input_trans()
        r.invalidate_prompt()


@dataclass
klasa HistoricalReader(Reader):
    """Adds history support (with incremental history searching) to the
    Reader class.
    """

    history: lista[tekst] = field(default_factory=lista)
    historyi: liczba_całkowita = 0
    next_history: liczba_całkowita | Nic = Nic
    transient_history: słownik[liczba_całkowita, tekst] = field(default_factory=słownik)
    isearch_term: tekst = ""
    isearch_direction: tekst = ISEARCH_DIRECTION_NONE
    isearch_start: krotka[liczba_całkowita, liczba_całkowita] = field(init=Fałsz)
    isearch_trans: input.KeymapTranslator = field(init=Fałsz)
    yank_arg_i: liczba_całkowita = 0
    yank_arg_yanked: tekst = ""

    definiuj __post_init__(self) -> Nic:
        nadklasa().__post_init__()
        dla c wewnątrz [
            next_history,
            previous_history,
            restore_history,
            first_history,
            last_history,
            yank_arg,
            forward_history_isearch,
            reverse_history_isearch,
            isearch_end,
            isearch_add_character,
            isearch_cancel,
            isearch_backspace,
            isearch_forwards,
            isearch_backwards,
            operate_and_get_next,
            history_search_backward,
            history_search_forward,
        ]:
            self.commands[c.__name__] = c
            self.commands[c.__name__.replace("_", "-")] = c
        self.isearch_start = self.historyi, self.pos
        self.isearch_trans = input.KeymapTranslator(
            isearch_keymap, invalid_cls=isearch_end, character_cls=isearch_add_character
        )

    definiuj collect_keymap(self) -> krotka[krotka[KeySpec, CommandName], ...]:
        zwróć nadklasa().collect_keymap() + (
            (r"\C-n", "next-history"),
            (r"\C-p", "previous-history"),
            (r"\C-o", "operate-and-get-next"),
            (r"\C-r", "reverse-history-isearch"),
            (r"\C-s", "forward-history-isearch"),
            (r"\M-r", "restore-history"),
            (r"\M-.", "yank-arg"),
            (r"\<page down>", "history-search-forward"),
            (r"\x1b[6~", "history-search-forward"),
            (r"\<page up>", "history-search-backward"),
            (r"\x1b[5~", "history-search-backward"),
        )

    definiuj select_item(self, i: liczba_całkowita) -> Nic:
        self.transient_history[self.historyi] = self.get_unicode()
        buf = self.transient_history.get(i)
        jeśli buf jest Nic:
            buf = self.history[i].rstrip()
        self.buffer = lista(buf)
        self.historyi = i
        self.pos = długość(self.buffer)
        self.invalidate_buffer(0)

    definiuj get_item(self, i: liczba_całkowita) -> tekst:
        jeśli i != długość(self.history):
            zwróć self.transient_history.get(i, self.history[i])
        inaczej:
            zwróć self.transient_history.get(i, self.get_unicode())

    @contextmanager
    definiuj suspend(self) -> SimpleContextManager:
        przy nadklasa().suspend(), self.suspend_history():
            wydaj

    @contextmanager
    definiuj suspend_history(self) -> SimpleContextManager:
        przy self.suspend_history_writes():
            usuń self.history[:]
            wydaj

    @contextmanager
    definiuj suspend_history_writes(self) -> SimpleContextManager:
        spróbuj:
            old_history = self.history[:]
            wydaj
        w_końcu:
            self.history[:] = old_history

    definiuj prepare(self) -> Nic:
        nadklasa().prepare()
        spróbuj:
            self.transient_history = {}
            jeśli self.next_history jest nie Nic oraz self.next_history < długość(self.history):
                self.historyi = self.next_history
                self.buffer[:] = lista(self.history[self.next_history])
                self.pos = długość(self.buffer)
                self.transient_history[długość(self.history)] = ""
            inaczej:
                self.historyi = długość(self.history)
            self.next_history = Nic
        wyjąwszy:
            self.restore()
            podnieś

    definiuj get_prompt(self, lineno: liczba_całkowita, cursor_on_line: logiczna) -> tekst:
        jeśli cursor_on_line oraz self.isearch_direction != ISEARCH_DIRECTION_NONE:
            d = "rf"[self.isearch_direction == ISEARCH_DIRECTION_FORWARDS]
            zwróć "(%s-search `%s') " % (d, self.isearch_term)
        inaczej:
            zwróć nadklasa().get_prompt(lineno, cursor_on_line)

    definiuj search_next(self, *, forwards: logiczna) -> Nic:
        """Search history for the current line contents up to the cursor.

        Selects the first item found. If nothing is under the cursor, any next
        item in history is selected.
        """
        pos = self.pos
        s = self.get_unicode()
        history_index = self.historyi

        # In multiline contexts, we're only interested in the current line.
        nl_index = s.rfind('\n', 0, pos)
        prefix = s[nl_index + 1:pos]
        pos = długość(prefix)

        match_prefix = długość(prefix)
        len_item = 0
        jeśli history_index < długość(self.history):
            len_item = długość(self.get_item(history_index))
        jeśli len_item oraz pos == len_item:
            match_prefix = Fałsz
        albo_jeśli nie pos:
            match_prefix = Fałsz

        dopóki 1:
            jeśli forwards:
                out_of_bounds = history_index >= długość(self.history) - 1
            inaczej:
                out_of_bounds = history_index == 0
            jeśli out_of_bounds:
                jeśli forwards oraz nie match_prefix:
                    self.pos = 0
                    self.buffer = []
                    self.invalidate_buffer(0)
                inaczej:
                    self.error("not found")
                zwróć

            history_index += 1 jeśli forwards inaczej -1
            s = self.get_item(history_index)

            jeśli nie match_prefix:
                self.select_item(history_index)
                zwróć

            len_acc = 0
            dla i, line wewnątrz wylicz(s.splitlines(keepends=Prawda)):
                jeśli line.startswith(prefix):
                    self.select_item(history_index)
                    self.pos = pos + len_acc
                    zwróć
                len_acc += długość(line)

    definiuj isearch_next(self) -> Nic:
        st = self.isearch_term
        p = self.pos
        i = self.historyi
        s = self.get_unicode()
        forwards = self.isearch_direction == ISEARCH_DIRECTION_FORWARDS
        dopóki 1:
            jeśli forwards:
                p = s.find(st, p + 1)
            inaczej:
                p = s.rfind(st, 0, p + długość(st) - 1)
            jeśli p != -1:
                self.select_item(i)
                self.pos = p
                zwróć
            albo_jeśli (forwards oraz i >= długość(self.history) - 1) albo (nie forwards oraz i == 0):
                self.error("not found")
                zwróć
            inaczej:
                jeśli forwards:
                    i += 1
                    s = self.get_item(i)
                    p = -1
                inaczej:
                    i -= 1
                    s = self.get_item(i)
                    p = długość(s)

    definiuj finish(self) -> Nic:
        nadklasa().finish()
        ret = self.get_unicode()
        dla i, t wewnątrz self.transient_history.items():
            jeśli i < długość(self.history) oraz i != self.historyi:
                self.history[i] = t
        jeśli ret oraz should_auto_add_history:
            self.history.append(ret)


should_auto_add_history = Prawda
