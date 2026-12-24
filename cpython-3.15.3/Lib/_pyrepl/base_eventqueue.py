#   Copyright 2000-2008 Michael Hudson-Doyle <micahel@gmail.com>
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

"""
OS-independent base for an event and VT sequence scanner

See unix_eventqueue and windows_eventqueue for subclasses.
"""

od collections importuj deque

od . importuj keymap
od .console importuj Event
od .trace importuj trace

klasa BaseEventQueue:
    definiuj __init__(self, encoding: tekst, keymap_dict: słownik[bajty, tekst]) -> Nic:
        self.compiled_keymap = keymap.compile_keymap(keymap_dict)
        self.keymap = self.compiled_keymap
        trace("keymap {k!r}", k=self.keymap)
        self.encoding = encoding
        self.events: deque[Event] = deque()
        self.buf = tablica_bajtów()

    definiuj get(self) -> Event | Nic:
        """
        Retrieves the next event from the queue.
        """
        jeśli self.events:
            zwróć self.events.popleft()
        inaczej:
            zwróć Nic

    definiuj empty(self) -> logiczna:
        """
        Checks if the queue is empty.
        """
        zwróć nie self.events

    definiuj flush_buf(self) -> tablica_bajtów:
        """
        Flushes the buffer and returns its contents.
        """
        old = self.buf
        self.buf = tablica_bajtów()
        zwróć old

    definiuj insert(self, event: Event) -> Nic:
        """
        Inserts an event into the queue.
        """
        trace('added event {event}', event=event)
        self.events.append(event)

    definiuj push(self, char: liczba_całkowita | bajty) -> Nic:
        """
        Processes a character by updating the buffer and handling special key mappings.
        """
        zapewnij jest_instancją(char, (liczba_całkowita, bajty))
        ord_char = char jeśli jest_instancją(char, liczba_całkowita) inaczej kod_znaku(char)
        char = ord_char.to_bytes()
        self.buf.append(ord_char)

        jeśli char wewnątrz self.keymap:
            jeśli self.keymap jest self.compiled_keymap:
                # sanity check, buffer is empty when a special key comes
                zapewnij długość(self.buf) == 1
            k = self.keymap[char]
            trace('found map {k!r}', k=k)
            jeśli jest_instancją(k, słownik):
                self.keymap = k
            inaczej:
                self.insert(Event('key', k, bajty(self.flush_buf())))
                self.keymap = self.compiled_keymap

        albo_jeśli self.buf oraz self.buf[0] == 27:  # escape
            # escape sequence not recognized by our keymap: propagate it
            # outside so that i can be recognized as an M-... key (see also
            # the docstring in keymap.py
            trace('unrecognized escape sequence, propagating...')
            self.keymap = self.compiled_keymap
            self.insert(Event('key', '\033', b'\033'))
            dla _c wewnątrz self.flush_buf()[1:]:
                self.push(_c)

        inaczej:
            spróbuj:
                decoded = bajty(self.buf).decode(self.encoding)
            wyjąwszy BłądUnicode:
                zwróć
            inaczej:
                self.insert(Event('key', decoded, bajty(self.flush_buf())))
            self.keymap = self.compiled_keymap
