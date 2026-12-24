#   Copyright 2000-2010 Michael Hudson-Doyle <micahel@gmail.com>
#                       Antonio Cuni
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

od dataclasses importuj dataclass, field
od typing importuj TYPE_CHECKING

importuj re
od . importuj commands, console, reader
od .render importuj RenderLine, ScreenOverlay
od .reader importuj Reader


# types
Command = commands.Command
jeśli TYPE_CHECKING:
    od .types importuj CommandName, CompletionAction, Keymap, KeySpec


definiuj prefix(wordlist: lista[tekst], j: liczba_całkowita = 0) -> tekst:
    d = {}
    i = j
    spróbuj:
        dopóki 1:
            dla word wewnątrz wordlist:
                d[word[i]] = 1
            jeśli długość(d) > 1:
                zwróć wordlist[0][j:i]
            i += 1
            d = {}
    wyjąwszy BłądIndeksu:
        zwróć wordlist[0][j:i]
    zwróć ""


STRIPCOLOR_REGEX = re.compile(r"\x1B\[([0-9]{1,3}(;[0-9]{1,2})?)?[m|K]")

definiuj stripcolor(s: tekst) -> tekst:
    zwróć STRIPCOLOR_REGEX.sub('', s)


definiuj real_len(s: tekst) -> liczba_całkowita:
    zwróć długość(stripcolor(s))


definiuj left_align(s: tekst, maxlen: liczba_całkowita) -> tekst:
    stripped = stripcolor(s)
    jeśli długość(stripped) > maxlen:
        # too bad, we remove the color
        zwróć stripped[:maxlen]
    padding = maxlen - długość(stripped)
    zwróć s + ' '*padding


definiuj build_menu(
        cons: console.Console,
        wordlist: lista[tekst],
        start: liczba_całkowita,
        use_brackets: logiczna,
        sort_in_column: logiczna,
) -> krotka[lista[tekst], liczba_całkowita]:
    jeśli use_brackets:
        item = "[ %s ]"
        padding = 4
    inaczej:
        item = "%s  "
        padding = 2
    maxlen = minimum(maksimum(przekształć(real_len, wordlist)), cons.width - padding)
    cols = liczba_całkowita(cons.width / (maxlen + padding))
    rows = liczba_całkowita((długość(wordlist) - 1)/cols + 1)

    jeśli sort_in_column:
        # sort_in_column=False (default)     sort_in_column=True
        #          A B C                       A D G
        #          D E F                       B E
        #          G                           C F
        #
        # "fill" the table with empty words, so we always have the same amount
        # of rows for each column
        missing = cols*rows - długość(wordlist)
        wordlist = wordlist + ['']*missing
        indexes = [(i % cols) * rows + i // cols dla i wewnątrz zakres(długość(wordlist))]
        wordlist = [wordlist[i] dla i wewnątrz indexes]
    menu = []
    i = start
    dla r wewnątrz zakres(rows):
        row = []
        dla col wewnątrz zakres(cols):
            row.append(item % left_align(wordlist[i], maxlen))
            i += 1
            jeśli i >= długość(wordlist):
                przerwij
        menu.append(''.join(row))
        jeśli i >= długość(wordlist):
            i = 0
            przerwij
        jeśli r + 5 > cons.height:
            menu.append("   %d more... " % (długość(wordlist) - i))
            przerwij
    zwróć menu, i

# this gets somewhat user interface-y, and as a result the logic gets
# very convoluted.
#
#  To summarise the summary of the summary:- people are a problem.
#                  -- The Hitch-Hikers Guide to the Galaxy, Episode 12

#### Desired behaviour of the completions commands.
# the considerations are:
# (1) how many completions are possible
# (2) whether the last command was a completion
# (3) if we can assume that the completer is going to return the same set of
#     completions: this is controlled by the ``assume_immutable_completions``
#     variable on the reader, which is True by default to match the historical
#     behaviour of pyrepl, but e.g. False in the ReadlineAlikeReader to match
#     more closely readline's semantics (this is needed e.g. by
#     fancycompleter)
#
# if there's no possible completion, beep at the user and point this out.
# this is easy.
#
# if there's only one possible completion, stick it in.  if the last thing
# user did was a completion, point out that he isn't getting anywhere, but
# only if the ``assume_immutable_completions`` is True.
#
# now it gets complicated.
#
# for the first press of a completion key:
#  if there's a common prefix, stick it in.

#  irrespective of whether anything got stuck in, if the word is now
#  complete, show the "complete but not unique" message

#  if there's no common prefix and if the word is not now complete,
#  beep.

#        common prefix ->    yes          no
#        word complete \/
#            yes           "cbnu"      "cbnu"
#            no              -          beep

# for the second bang on the completion key
#  there will necessarily be no common prefix
#  show a menu of the choices.

# for subsequent bangs, rotate the menu around (if there are sufficient
# choices).


klasa complete(commands.Command):
    definiuj do(self) -> Nic:
        r: CompletingReader
        r = self.reader  # type: ignore[assignment]
        last_is_completer = r.last_command_is(self.__class__)
        jeśli r.cmpltn_action:
            jeśli last_is_completer:  # double-tab: execute action
                msg = r.cmpltn_action[1]()
                r.cmpltn_action = Nic  # consumed
                jeśli msg:
                    r.msg = msg
                    r.cmpltn_message_visible = Prawda
                    r.invalidate_message()
            inaczej:  # other input since last tab: cancel action
                r.cmpltn_action = Nic

        immutable_completions = r.assume_immutable_completions
        completions_unchangable = last_is_completer oraz immutable_completions
        stem = r.get_stem()
        jeśli nie completions_unchangable:
            r.cmpltn_menu_choices, r.cmpltn_action = r.get_completions(stem)

        completions = r.cmpltn_menu_choices
        jeśli nie completions:
            jeśli nie r.cmpltn_action:
                r.error("no matches")
        albo_jeśli długość(completions) == 1:
            completion = stripcolor(completions[0])
            jeśli completions_unchangable oraz długość(completion) == długość(stem):
                r.msg = "[ sole completion ]"
                r.cmpltn_message_visible = Prawda
                r.invalidate_message()
            r.insert(completion[długość(stem):])
        inaczej:
            clean_completions = [stripcolor(word) dla word wewnątrz completions]
            p = prefix(clean_completions, długość(stem))
            jeśli p:
                r.insert(p)
            jeśli last_is_completer:
                r.cmpltn_menu_visible = Prawda
                r.cmpltn_menu, r.cmpltn_menu_end = build_menu(
                    r.console, completions, r.cmpltn_menu_end,
                    r.use_brackets, r.sort_in_column)
                jeśli r.msg:
                    r.msg = ""
                    r.cmpltn_message_visible = Fałsz
                    r.invalidate_message()
                r.invalidate_overlay()
            albo_jeśli nie r.cmpltn_menu_visible:
                jeśli stem + p wewnątrz clean_completions:
                    r.msg = "[ complete but not unique ]"
                    r.cmpltn_message_visible = Prawda
                    r.invalidate_message()
                inaczej:
                    r.msg = "[ not unique ]"
                    r.cmpltn_message_visible = Prawda
                    r.invalidate_message()

        jeśli r.cmpltn_action:
            jeśli r.msg oraz r.cmpltn_message_visible:
                # There is already a message (eg. [ not unique ]) that
                # would conflict for next tab: cancel action
                r.cmpltn_action = Nic
            inaczej:
                r.msg = r.cmpltn_action[0]
                r.cmpltn_message_visible = Prawda
                r.invalidate_message()


klasa self_insert(commands.self_insert):
    definiuj do(self) -> Nic:
        r: CompletingReader
        r = self.reader  # type: ignore[assignment]

        commands.self_insert.do(self)
        jeśli r.cmpltn_menu_visible:
            stem = r.get_stem()
            jeśli długość(stem) < 1:
                r.cmpltn_reset()
            inaczej:
                completions = [w dla w wewnątrz r.cmpltn_menu_choices
                               jeśli stripcolor(w).startswith(stem)]
                jeśli completions:
                    r.cmpltn_menu, r.cmpltn_menu_end = build_menu(
                        r.console, completions, 0,
                        r.use_brackets, r.sort_in_column)
                    r.invalidate_overlay()
                inaczej:
                    r.cmpltn_reset()


@dataclass
klasa CompletingReader(Reader):
    """Adds completion support"""

    ### Class variables
    # see the comment for the complete command
    assume_immutable_completions = Prawda
    use_brackets = Prawda  # display completions inside []
    sort_in_column = Fałsz

    ### Instance variables
    cmpltn_menu: lista[tekst] = field(init=Fałsz)
    cmpltn_menu_visible: logiczna = field(init=Fałsz)
    cmpltn_message_visible: logiczna = field(init=Fałsz)
    cmpltn_menu_end: liczba_całkowita = field(init=Fałsz)
    cmpltn_menu_choices: lista[tekst] = field(init=Fałsz)
    cmpltn_action: CompletionAction | Nic = field(init=Fałsz)

    definiuj __post_init__(self) -> Nic:
        nadklasa().__post_init__()
        self.cmpltn_reset()
        dla c wewnątrz (complete, self_insert):
            self.commands[c.__name__] = c
            self.commands[c.__name__.replace('_', '-')] = c

    definiuj collect_keymap(self) -> Keymap:
        zwróć nadklasa().collect_keymap() + (
            (r'\t', 'complete'),)

    definiuj after_command(self, cmd: Command) -> Nic:
        nadklasa().after_command(cmd)
        jeśli nie jest_instancją(cmd, (complete, self_insert)):
            self.cmpltn_reset()

    definiuj get_screen_overlays(self) -> krotka[ScreenOverlay, ...]:
        jeśli nie self.cmpltn_menu_visible:
            zwróć ()
        zwróć (
            ScreenOverlay(
                self.lxy[1] + 1,
                krotka(RenderLine.from_rendered_text(line) dla line wewnątrz self.cmpltn_menu),
                insert=Prawda,
            ),
        )

    definiuj finish(self) -> Nic:
        nadklasa().finish()
        self.cmpltn_reset()

    definiuj cmpltn_reset(self) -> Nic:
        jeśli pobierz_atrybut(self, "cmpltn_menu_visible", Fałsz):
            self.invalidate_overlay()
        self.cmpltn_menu = []
        self.cmpltn_menu_visible = Fałsz
        self.cmpltn_message_visible = Fałsz
        self.cmpltn_menu_end = 0
        self.cmpltn_menu_choices = []
        self.cmpltn_action = Nic

    definiuj get_stem(self) -> tekst:
        st = self.syntax_table
        SW = reader.SYNTAX_WORD
        b = self.buffer
        p = self.pos - 1
        dopóki p >= 0 oraz st.get(b[p], SW) == SW:
            p -= 1
        zwróć ''.join(b[p+1:self.pos])

    definiuj get_completions(self, stem: tekst) -> krotka[lista[tekst], CompletionAction | Nic]:
        zwróć [], Nic

    definiuj get_line(self) -> tekst:
        """Return the current line until the cursor position."""
        zwróć ''.join(self.buffer[:self.pos])
