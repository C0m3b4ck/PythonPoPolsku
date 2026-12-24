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
importuj os
importuj time
od typing importuj TYPE_CHECKING

# Categories of actions:
#  killing
#  yanking
#  motion
#  editing
#  history
#  finishing
# [completion]

od .render importuj RenderedScreen
od .trace importuj trace

# types
jeśli TYPE_CHECKING:
    od .historical_reader importuj HistoricalReader


klasa Command:
    finish: logiczna = Fałsz
    kills_digit_arg: logiczna = Prawda

    definiuj __init__(
        self, reader: HistoricalReader, event_name: tekst, event: lista[tekst]
    ) -> Nic:
        # Reader should really be "any reader" but there's too much usage of
        # HistoricalReader methods and fields in the code below for us to
        # refactor at the moment.

        self.reader = reader
        self.event = event
        self.event_name = event_name

    definiuj do(self) -> Nic:
        pomiń


klasa KillCommand(Command):
    definiuj kill_range(self, start: liczba_całkowita, end: liczba_całkowita) -> Nic:
        jeśli start == end:
            zwróć
        r = self.reader
        b = r.buffer
        text = b[start:end]
        usuń b[start:end]
        jeśli is_kill(r.last_command):
            jeśli start < r.pos:
                r.kill_ring[-1] = text + r.kill_ring[-1]
            inaczej:
                r.kill_ring[-1] = r.kill_ring[-1] + text
        inaczej:
            r.kill_ring.append(text)
        r.pos = start
        r.invalidate_buffer(start)


klasa YankCommand(Command):
    pomiń


klasa MotionCommand(Command):
    pomiń


klasa EditCommand(Command):
    pomiń


klasa FinishCommand(Command):
    finish = Prawda
    pomiń


definiuj is_kill(command: rodzaj[Command] | Nic) -> logiczna:
    zwróć command jest nie Nic oraz jest_podklasą(command, KillCommand)


definiuj is_yank(command: rodzaj[Command] | Nic) -> logiczna:
    zwróć command jest nie Nic oraz jest_podklasą(command, YankCommand)


# etc


klasa digit_arg(Command):
    kills_digit_arg = Fałsz

    definiuj do(self) -> Nic:
        r = self.reader
        c = self.event[-1]
        jeśli c == "-":
            jeśli r.arg jest nie Nic:
                r.arg = -r.arg
            inaczej:
                r.arg = -1
        inaczej:
            d = liczba_całkowita(c)
            jeśli r.arg jest Nic:
                r.arg = d
            inaczej:
                jeśli r.arg < 0:
                    r.arg = 10 * r.arg - d
                inaczej:
                    r.arg = 10 * r.arg + d
        r.invalidate_prompt()


klasa clear_screen(Command):
    definiuj do(self) -> Nic:
        r = self.reader
        trace("command.clear_screen")
        r.console.clear()
        r.invalidate_full()


klasa refresh(Command):
    definiuj do(self) -> Nic:
        trace("command.refresh")
        self.reader.invalidate_full()


klasa repaint(Command):
    definiuj do(self) -> Nic:
        trace("command.repaint")
        self.reader.invalidate_full()
        self.reader.console.repaint()


klasa kill_line(KillCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        eol = r.eol()
        dla c wewnątrz b[r.pos : eol]:
            jeśli nie c.isspace():
                self.kill_range(r.pos, eol)
                zwróć
        inaczej:
            self.kill_range(r.pos, eol + 1)


klasa unix_line_discard(KillCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        self.kill_range(r.bol(), r.pos)


klasa unix_word_rubout(KillCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla i wewnątrz zakres(r.get_arg()):
            self.kill_range(r.bow(), r.pos)


klasa kill_word(KillCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla i wewnątrz zakres(r.get_arg()):
            self.kill_range(r.pos, r.eow())


klasa backward_kill_word(KillCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla i wewnątrz zakres(r.get_arg()):
            self.kill_range(r.bow(), r.pos)


klasa yank(YankCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        jeśli nie r.kill_ring:
            r.error("nothing to yank")
            zwróć
        r.insert(r.kill_ring[-1])


klasa yank_pop(YankCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        jeśli nie r.kill_ring:
            r.error("nothing to yank")
            zwróć
        jeśli nie is_yank(r.last_command):
            r.error("previous command was not a yank")
            zwróć
        repl = długość(r.kill_ring[-1])
        r.kill_ring.insert(0, r.kill_ring.pop())
        t = r.kill_ring[-1]
        start = r.pos - repl
        b[r.pos - repl : r.pos] = t
        r.pos = r.pos - repl + długość(t)
        r.invalidate_buffer(start)


klasa interrupt(FinishCommand):
    definiuj do(self) -> Nic:
        importuj signal

        self.reader.console.finish()
        self.reader.finish()
        os.kill(os.getpid(), signal.SIGINT)


klasa ctrl_c(Command):
    definiuj do(self) -> Nic:
        self.reader.console.finish()
        self.reader.finish()
        podnieś PrzerwanieKlawiatury


klasa suspend(Command):
    definiuj do(self) -> Nic:
        importuj signal

        r = self.reader
        p = r.pos
        r.console.finish()
        os.kill(os.getpid(), signal.SIGSTOP)
        ## this should probably be done
        ## in a handler for SIGCONT?
        r.console.prepare()
        r.pos = p
        # r.posxy = 0, 0  # XXX this is invalid
        r.invalidate_full()
        trace("command.suspend sync_rendered_screen")
        r.console.sync_rendered_screen(RenderedScreen.empty(), r.console.posxy)


klasa up(MotionCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla _ wewnątrz zakres(r.get_arg()):
            x, y = r.pos2xy()
            new_y = y - 1

            jeśli r.bol() == 0:
                jeśli r.historyi > 0:
                    r.select_item(r.historyi - 1)
                    zwróć
                r.pos = 0
                r.error("start of buffer")
                zwróć

            jeśli (
                x
                > (
                    new_x := r.max_column(new_y)
                )  # we're past the end of the previous line
                albo x == r.max_column(y)
                oraz którakolwiek(
                    nie i.isspace() dla i wewnątrz r.buffer[r.bol() :]
                )  # move between eols
            ):
                x = new_x

            r.setpos_from_xy(x, new_y)


klasa down(MotionCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        dla _ wewnątrz zakres(r.get_arg()):
            x, y = r.pos2xy()
            new_y = y + 1

            jeśli r.eol() == długość(b):
                jeśli r.historyi < długość(r.history):
                    r.select_item(r.historyi + 1)
                    r.pos = r.eol(0)
                    zwróć
                r.pos = długość(b)
                r.error("end of buffer")
                zwróć

            jeśli (
                x
                > (
                    new_x := r.max_column(new_y)
                )  # we're past the end of the previous line
                albo x == r.max_column(y)
                oraz którakolwiek(
                    nie i.isspace() dla i wewnątrz r.buffer[r.bol() :]
                )  # move between eols
            ):
                x = new_x

            r.setpos_from_xy(x, new_y)


klasa left(MotionCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla _ wewnątrz zakres(r.get_arg()):
            p = r.pos - 1
            jeśli p >= 0:
                r.pos = p
            inaczej:
                self.reader.error("start of buffer")


klasa right(MotionCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        dla _ wewnątrz zakres(r.get_arg()):
            p = r.pos + 1
            jeśli p <= długość(b):
                r.pos = p
            inaczej:
                self.reader.error("end of buffer")


klasa beginning_of_line(MotionCommand):
    definiuj do(self) -> Nic:
        self.reader.pos = self.reader.bol()


klasa end_of_line(MotionCommand):
    definiuj do(self) -> Nic:
        self.reader.pos = self.reader.eol()


klasa home(MotionCommand):
    definiuj do(self) -> Nic:
        self.reader.pos = 0


klasa end(MotionCommand):
    definiuj do(self) -> Nic:
        self.reader.pos = długość(self.reader.buffer)


klasa forward_word(MotionCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla i wewnątrz zakres(r.get_arg()):
            r.pos = r.eow()


klasa backward_word(MotionCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        dla i wewnątrz zakres(r.get_arg()):
            r.pos = r.bow()


klasa self_insert(EditCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        text = self.event * r.get_arg()
        start = r.pos
        r.insert(text)
        jeśli r.paste_mode:
            data = ""
            ev = r.console.getpending()
            data += ev.data
            jeśli data:
                r.insert(data)
                r.invalidate_buffer(start)


klasa insert_nl(EditCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        r.insert("\n" * r.get_arg())


klasa transpose_characters(EditCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        s = r.pos - 1
        jeśli s < 0:
            r.error("cannot transpose at start of buffer")
        inaczej:
            jeśli s == długość(b):
                s -= 1
            t = minimum(s + r.get_arg(), długość(b) - 1)
            c = b[s]
            usuń b[s]
            b.insert(t, c)
            r.pos = t
            r.invalidate_buffer(s)


klasa backspace(EditCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        changed_from: liczba_całkowita | Nic = Nic
        dla i wewnątrz zakres(r.get_arg()):
            jeśli r.pos > 0:
                r.pos -= 1
                usuń b[r.pos]
                changed_from = r.pos jeśli changed_from jest Nic inaczej minimum(changed_from, r.pos)
            inaczej:
                self.reader.error("can't backspace at start")
        jeśli changed_from jest nie Nic:
            r.invalidate_buffer(changed_from)


klasa delete(EditCommand):
    definiuj do(self) -> Nic:
        r = self.reader
        b = r.buffer
        jeśli self.event[-1] == "\004":
            jeśli b oraz b[-1].endswith("\n"):
                self.finish = Prawda
            albo_jeśli (
                r.pos == 0
                oraz długość(b) == 0  # this is something of a hack
            ):
                r.update_screen()
                r.console.finish()
                podnieś BłądKońcaPliku

        changed_from: liczba_całkowita | Nic = Nic
        dla i wewnątrz zakres(r.get_arg()):
            jeśli r.pos != długość(b):
                usuń b[r.pos]
                changed_from = r.pos jeśli changed_from jest Nic inaczej minimum(changed_from, r.pos)
            inaczej:
                self.reader.error("end of buffer")
        jeśli changed_from jest nie Nic:
            r.invalidate_buffer(changed_from)


klasa accept(FinishCommand):
    definiuj do(self) -> Nic:
        pomiń


klasa help(Command):
    definiuj do(self) -> Nic:
        importuj _sitebuiltins

        przy self.reader.suspend():
            self.reader.msg = _sitebuiltins._Helper()()  # type: ignore[assignment]
        self.reader.invalidate_prompt()


klasa invalid_key(Command):
    definiuj do(self) -> Nic:
        pending = self.reader.console.getpending()
        s = "".join(self.event) + pending.data
        self.reader.error("`%r' not bound" % s)


klasa invalid_command(Command):
    definiuj do(self) -> Nic:
        s = self.event_name
        self.reader.error("command `%s' not known" % s)


klasa show_history(Command):
    definiuj do(self) -> Nic:
        od .pager importuj get_pager
        od site importuj gethistoryfile

        # After the pager exits, the screen state is unknown (Unix may
        # restore via alternate screen, Windows shows pager output).
        # Clear and force a full redraw at the end for consistency.
        self.reader.console.clear()

        history = os.linesep.join(self.reader.history[:])
        self.reader.console.restore()
        pager = get_pager()
        pager(history, gethistoryfile())
        self.reader.console.prepare()

        self.reader.invalidate_full()


klasa paste_mode(Command):
    definiuj do(self) -> Nic:
        self.reader.paste_mode = nie self.reader.paste_mode
        self.reader.invalidate_prompt()


klasa perform_bracketed_paste(Command):
    definiuj do(self) -> Nic:
        done = "\x1b[201~"
        data = ""
        start = time.time()
        dopóki done nie wewnątrz data:
            ev = self.reader.console.getpending()
            data += ev.data
        trace(
            "bracketed pasting of {l} chars done in {s:.2f}s",
            l=długość(data),
            s=time.time() - start,
        )
        self.reader.insert(data.replace(done, ""))
