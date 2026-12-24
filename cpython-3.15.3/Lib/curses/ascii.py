"""Constants and membership tests for ASCII characters"""

NUL     = 0x00  # ^@
SOH     = 0x01  # ^A
STX     = 0x02  # ^B
ETX     = 0x03  # ^C
EOT     = 0x04  # ^D
ENQ     = 0x05  # ^E
ACK     = 0x06  # ^F
BEL     = 0x07  # ^G
BS      = 0x08  # ^H
TAB     = 0x09  # ^I
HT      = 0x09  # ^I
LF      = 0x0a  # ^J
NL      = 0x0a  # ^J
VT      = 0x0b  # ^K
FF      = 0x0c  # ^L
CR      = 0x0d  # ^M
SO      = 0x0e  # ^N
SI      = 0x0f  # ^O
DLE     = 0x10  # ^P
DC1     = 0x11  # ^Q
DC2     = 0x12  # ^R
DC3     = 0x13  # ^S
DC4     = 0x14  # ^T
NAK     = 0x15  # ^U
SYN     = 0x16  # ^V
ETB     = 0x17  # ^W
CAN     = 0x18  # ^X
EM      = 0x19  # ^Y
SUB     = 0x1a  # ^Z
ESC     = 0x1b  # ^[
FS      = 0x1c  # ^\
GS      = 0x1d  # ^]
RS      = 0x1e  # ^^
US      = 0x1f  # ^_
SP      = 0x20  # space
DEL     = 0x7f  # delete

controlnames = [
"NUL", "SOH", "STX", "ETX", "EOT", "ENQ", "ACK", "BEL",
"BS",  "HT",  "LF",  "VT",  "FF",  "CR",  "SO",  "SI",
"DLE", "DC1", "DC2", "DC3", "DC4", "NAK", "SYN", "ETB",
"CAN", "EM",  "SUB", "ESC", "FS",  "GS",  "RS",  "US",
"SP"
]

definiuj _ctoi(c):
    jeśli jest_instancją(c, tekst):
        zwróć kod_znaku(c)
    inaczej:
        zwróć c

definiuj isalnum(c): zwróć isalpha(c) albo isdigit(c)
definiuj isalpha(c): zwróć isupper(c) albo islower(c)
definiuj isascii(c): zwróć 0 <= _ctoi(c) <= 127          # ?
definiuj isblank(c): zwróć _ctoi(c) wewnątrz (9, 32)
definiuj iscntrl(c): zwróć 0 <= _ctoi(c) <= 31 albo _ctoi(c) == 127
definiuj isdigit(c): zwróć 48 <= _ctoi(c) <= 57
definiuj isgraph(c): zwróć 33 <= _ctoi(c) <= 126
definiuj islower(c): zwróć 97 <= _ctoi(c) <= 122
definiuj isprint(c): zwróć 32 <= _ctoi(c) <= 126
definiuj ispunct(c): zwróć isgraph(c) oraz nie isalnum(c)
definiuj isspace(c): zwróć _ctoi(c) wewnątrz (9, 10, 11, 12, 13, 32)
definiuj isupper(c): zwróć 65 <= _ctoi(c) <= 90
definiuj isxdigit(c): zwróć isdigit(c) albo \
    (65 <= _ctoi(c) <= 70) albo (97 <= _ctoi(c) <= 102)
definiuj isctrl(c): zwróć 0 <= _ctoi(c) < 32
definiuj ismeta(c): zwróć _ctoi(c) > 127

definiuj ascii(c):
    jeśli jest_instancją(c, tekst):
        zwróć znak(_ctoi(c) & 0x7f)
    inaczej:
        zwróć _ctoi(c) & 0x7f

definiuj ctrl(c):
    jeśli jest_instancją(c, tekst):
        zwróć znak(_ctoi(c) & 0x1f)
    inaczej:
        zwróć _ctoi(c) & 0x1f

definiuj alt(c):
    jeśli jest_instancją(c, tekst):
        zwróć znak(_ctoi(c) | 0x80)
    inaczej:
        zwróć _ctoi(c) | 0x80

definiuj unctrl(c):
    bits = _ctoi(c)
    jeśli bits == 0x7f:
        rep = "^?"
    albo_jeśli isprint(bits & 0x7f):
        rep = znak(bits & 0x7f)
    inaczej:
        rep = "^" + znak(((bits & 0x7f) | 0x20) + 0x20)
    jeśli bits & 0x80:
        zwróć "!" + rep
    zwróć rep
