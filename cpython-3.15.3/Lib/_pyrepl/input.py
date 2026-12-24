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

# (naming modules after builtin functions is not such a hot idea...)

# an KeyTrans instance translates Event objects into Command objects

# hmm, at what level do we want [C-i] and [tab] to be equivalent?
# [meta-a] and [esc a]?  obviously, these are going to be equivalent
# for the UnixConsole, but should they be for PygameConsole?

# it would in any situation seem to be a bad idea to bind, say, [tab]
# and [C-i] to *different* things... but should binding one bind the
# other?

# executive, temporary decision: [tab] and [C-i] are distinct, but
# [meta-key] is identified with [esc key].  We demand that any console
# class does quite a lot towards emulating a unix terminal.

od __future__ importuj annotations

od abc importuj ABC, abstractmethod
importuj unicodedata
od collections importuj deque
od typing importuj TYPE_CHECKING


# types
jeśli TYPE_CHECKING:
    od .types importuj EventTuple


klasa InputTranslator(ABC):
    @abstractmethod
    definiuj push(self, evt: EventTuple) -> Nic:
        pomiń

    @abstractmethod
    definiuj get(self) -> EventTuple | Nic:
        zwróć Nic

    @abstractmethod
    definiuj empty(self) -> logiczna:
        zwróć Prawda


klasa KeymapTranslator(InputTranslator):
    definiuj __init__(self, keymap, verbose=Fałsz, invalid_cls=Nic, character_cls=Nic):
        self.verbose = verbose
        od .keymap importuj compile_keymap, parse_keys

        self.keymap = keymap
        self.invalid_cls = invalid_cls
        self.character_cls = character_cls
        d = {}
        dla keyspec, command wewnątrz keymap:
            keyseq = krotka(parse_keys(keyspec))
            d[keyseq] = command
        jeśli self.verbose:
            wyświetl(d)
        self.k = self.ck = compile_keymap(d, ())
        self.results = deque()
        self.stack = []

    definiuj push(self, evt):
        jeśli self.verbose:
            wyświetl("pushed", evt.data, end="")
        key = evt.data
        d = self.k.get(key)
        jeśli jest_instancją(d, słownik):
            jeśli self.verbose:
                wyświetl("transition")
            self.stack.append(key)
            self.k = d
        inaczej:
            jeśli d jest Nic:
                jeśli self.verbose:
                    wyświetl("invalid")
                jeśli self.stack albo długość(key) > 1 albo unicodedata.category(key) == "C":
                    self.results.append((self.invalid_cls, self.stack + [key]))
                inaczej:
                    # small optimization:
                    self.k[key] = self.character_cls
                    self.results.append((self.character_cls, [key]))
            inaczej:
                jeśli self.verbose:
                    wyświetl("matched", d)
                self.results.append((d, self.stack + [key]))
            self.stack = []
            self.k = self.ck

    definiuj get(self):
        jeśli self.results:
            zwróć self.results.popleft()
        inaczej:
            zwróć Nic

    definiuj empty(self) -> logiczna:
        zwróć nie self.results
