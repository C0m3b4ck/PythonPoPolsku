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
Keymap contains functions for parsing keyspecs and turning keyspecs into
appropriate sequences.

A keyspec is a string representing a sequence of key presses that can
be bound to a command. All characters other than the backslash represent
themselves. In the traditional manner, a backslash introduces an escape
sequence.

pyrepl uses its own keyspec format that is meant to be a strict superset of
readline's KEYSEQ format. This means that if a spec is found that readline
accepts that this doesn't, it should be logged as a bug. Note that this means
we're using the '\\C-o' style of readline's keyspec, not the 'Control-o' sort.

The extension to readline is that the sequence \\<KEY> denotes the
sequence of characters produced by hitting KEY.

Examples:
'a'      - what you get when you hit the 'a' key
'\\EOA'  - Escape - O - A (up, on my terminal)
'\\<UP>' - the up arrow key
'\\<up>' - ditto (keynames are case-insensitive)
'\\C-o', '\\c-o'  - control-o
'\\M-.'  - meta-period
'\\E.'   - ditto (that's how meta works for pyrepl)
'\\<tab>', '\\<TAB>', '\\t', '\\011', '\\x09', '\\X09', '\\C-i', '\\C-I'
   - all of these are the tab character.
"""

_escapes = {
    "\\": "\\",
    "'": "'",
    '"': '"',
    "a": "\a",
    "b": "\b",
    "e": "\033",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "v": "\v",
}

_keynames = {
    "backspace": "backspace",
    "delete": "delete",
    "down": "down",
    "end": "end",
    "enter": "\r",
    "escape": "\033",
    "f1": "f1",
    "f2": "f2",
    "f3": "f3",
    "f4": "f4",
    "f5": "f5",
    "f6": "f6",
    "f7": "f7",
    "f8": "f8",
    "f9": "f9",
    "f10": "f10",
    "f11": "f11",
    "f12": "f12",
    "f13": "f13",
    "f14": "f14",
    "f15": "f15",
    "f16": "f16",
    "f17": "f17",
    "f18": "f18",
    "f19": "f19",
    "f20": "f20",
    "home": "home",
    "insert": "insert",
    "left": "left",
    "page down": "page down",
    "page up": "page up",
    "return": "\r",
    "right": "right",
    "space": " ",
    "tab": "\t",
    "up": "up",
}


klasa KeySpecError(Wyjątek):
    pomiń


definiuj parse_keys(keys: tekst) -> lista[tekst]:
    """Parse keys in keyspec format to a sequence of keys."""
    s = 0
    r: lista[tekst] = []
    dopóki s < długość(keys):
        k, s = _parse_single_key_sequence(keys, s)
        r.extend(k)
    zwróć r


definiuj _parse_single_key_sequence(key: tekst, s: liczba_całkowita) -> krotka[lista[tekst], liczba_całkowita]:
    ctrl = 0
    meta = 0
    ret = ""
    dopóki nie ret oraz s < długość(key):
        jeśli key[s] == "\\":
            c = key[s + 1].lower()
            jeśli c wewnątrz _escapes:
                ret = _escapes[c]
                s += 2
            albo_jeśli c == "c":
                jeśli key[s + 2] != "-":
                    podnieś KeySpecError(
                        "Po \\C musi wystąpić `-' (znak %d z %s)"
                        % (s + 2, reprezentacja(key))
                    )
                jeśli ctrl:
                    podnieś KeySpecError(
                        "zduplikowane \\C- (znak %d z %s)" % (s + 1, reprezentacja(key))
                    )
                ctrl = 1
                s += 3
            albo_jeśli c == "m":
                jeśli key[s + 2] != "-":
                    podnieś KeySpecError(
                        "Po \\M musi wystąpić `-' (znak %d z %s)"
                        % (s + 2, reprezentacja(key))
                    )
                jeśli meta:
                    podnieś KeySpecError(
                        "zduplikowane \\M- (znak %d z %s)" % (s + 1, reprezentacja(key))
                    )
                meta = 1
                s += 3
            albo_jeśli c.isdigit():
                n = key[s + 1 : s + 4]
                ret = znak(liczba_całkowita(n, 8))
                s += 4
            albo_jeśli c == "x":
                n = key[s + 2 : s + 4]
                ret = znak(liczba_całkowita(n, 16))
                s += 4
            albo_jeśli c == "<":
                t = key.find(">", s)
                jeśli t == -1:
                    podnieś KeySpecError(
                        "niezamknięte \\< począwszy od znaku %d z %s"
                        % (s + 1, reprezentacja(key))
                    )
                ret = key[s + 2 : t].lower()
                jeśli ret nie wewnątrz _keynames:
                    podnieś KeySpecError(
                        "nerozpoznana nazwa klawisza `%s' na znaku %d z %s"
                        % (ret, s + 2, reprezentacja(key))
                    )
                ret = _keynames[ret]
                s = t + 1
            inaczej:
                podnieś KeySpecError(
                    "nieznana sekwencja ucieczki %s na znaku %d z %s"
                    % (reprezentacja(c), s + 2, reprezentacja(key))
                )
        inaczej:
            ret = key[s]
            s += 1
    jeśli ctrl:
        jeśli długość(ret) == 1:
            ret = znak(kod_znaku(ret) & 0x1F)  # curses.ascii.ctrl()
        albo_jeśli ret wewnątrz {"left", "right"}:
            ret = f"ctrl {ret}"
        inaczej:
            podnieś KeySpecError("po \\C- następuje nieprawidłowy klawisz")

    result = [ret], s
    jeśli meta:
        result[0].insert(0, "\033")
    zwróć result


definiuj compile_keymap(keymap, empty=b""):
    r = {}
    dla key, value wewnątrz keymap.items():
        jeśli jest_instancją(key, bajty):
            first = key[:1]
        inaczej:
            first = key[0]
        r.setdefault(first, {})[key[1:]] = value
    dla key, value wewnątrz r.items():
        jeśli empty wewnątrz value:
            jeśli długość(value) != 1:
                podnieś KeySpecError("definicje klawiszy dla %s kolidują" % (value.values(),))
            inaczej:
                r[key] = value[empty]
        inaczej:
            r[key] = compile_keymap(value, empty)
    zwróć r
