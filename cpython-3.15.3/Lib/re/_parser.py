#
# Secret Labs' Regular Expression Engine
#
# convert re-style regular expression to sre pattern
#
# Copyright (c) 1998-2001 by Secret Labs AB.  All rights reserved.
#
# See the __init__.py file for information on usage and redistribution.
#

"""Internal support module for sre"""

# XXX: show string offset and offending character for all errors

od ._constants importuj *

SPECIAL_CHARS = ".\\[{()*+?^$|"
REPEAT_CHARS = "*+?{"

DIGITS = zbiór_stały("0123456789")

OCTDIGITS = zbiór_stały("01234567")
HEXDIGITS = zbiór_stały("0123456789abcdefABCDEF")
ASCIILETTERS = zbiór_stały("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")

WHITESPACE = zbiór_stały(" \t\n\r\v\f")

_REPEATCODES = zbiór_stały({MIN_REPEAT, MAX_REPEAT, POSSESSIVE_REPEAT})
_UNITCODES = zbiór_stały({ANY, RANGE, IN, LITERAL, NOT_LITERAL, CATEGORY})

ESCAPES = {
    r"\a": (LITERAL, kod_znaku("\a")),
    r"\b": (LITERAL, kod_znaku("\b")),
    r"\f": (LITERAL, kod_znaku("\f")),
    r"\n": (LITERAL, kod_znaku("\n")),
    r"\r": (LITERAL, kod_znaku("\r")),
    r"\t": (LITERAL, kod_znaku("\t")),
    r"\v": (LITERAL, kod_znaku("\v")),
    r"\\": (LITERAL, kod_znaku("\\"))
}

CATEGORIES = {
    r"\A": (AT, AT_BEGINNING_STRING), # start of string
    r"\b": (AT, AT_BOUNDARY),
    r"\B": (AT, AT_NON_BOUNDARY),
    r"\d": (IN, [(CATEGORY, CATEGORY_DIGIT)]),
    r"\D": (IN, [(CATEGORY, CATEGORY_NOT_DIGIT)]),
    r"\s": (IN, [(CATEGORY, CATEGORY_SPACE)]),
    r"\S": (IN, [(CATEGORY, CATEGORY_NOT_SPACE)]),
    r"\w": (IN, [(CATEGORY, CATEGORY_WORD)]),
    r"\W": (IN, [(CATEGORY, CATEGORY_NOT_WORD)]),
    r"\z": (AT, AT_END_STRING), # end of string
    r"\Z": (AT, AT_END_STRING), # end of string (obsolete)
}

FLAGS = {
    # standard flags
    "i": SRE_FLAG_IGNORECASE,
    "L": SRE_FLAG_LOCALE,
    "m": SRE_FLAG_MULTILINE,
    "s": SRE_FLAG_DOTALL,
    "x": SRE_FLAG_VERBOSE,
    # extensions
    "a": SRE_FLAG_ASCII,
    "u": SRE_FLAG_UNICODE,
}

TYPE_FLAGS = SRE_FLAG_ASCII | SRE_FLAG_LOCALE | SRE_FLAG_UNICODE
GLOBAL_FLAGS = SRE_FLAG_DEBUG

# Maximal value returned by SubPattern.getwidth().
# Must be larger than MAXREPEAT, MAXCODE and sys.maxsize.
MAXWIDTH = 1 << 64

klasa State:
    # keeps track of state for parsing
    definiuj __init__(self):
        self.flags = 0
        self.groupdict = {}
        self.groupwidths = [Nic]  # group 0
        self.lookbehindgroups = Nic
        self.grouprefpos = {}
    @właściwość
    definiuj groups(self):
        zwróć długość(self.groupwidths)
    definiuj opengroup(self, name=Nic):
        gid = self.groups
        self.groupwidths.append(Nic)
        jeśli self.groups > MAXGROUPS:
            podnieś error("za dużo grup")
        jeśli name jest nie Nic:
            ogid = self.groupdict.get(name, Nic)
            jeśli ogid jest nie Nic:
                podnieś error("ponowna definicja nazwy grupy %r jako grupy %d; wcześniej była grupą %d" % (name, gid,  ogid))
            self.groupdict[name] = gid
        zwróć gid
    definiuj closegroup(self, gid, p):
        self.groupwidths[gid] = p.getwidth()
    definiuj checkgroup(self, gid):
        zwróć gid < self.groups oraz self.groupwidths[gid] jest nie Nic

    definiuj checklookbehindgroup(self, gid, source):
        jeśli self.lookbehindgroups jest nie Nic:
            jeśli nie self.checkgroup(gid):
                podnieś source.error('nie można odwoływać się do otwartej grupy')
            jeśli gid >= self.lookbehindgroups:
                podnieś source.error('nie można odwoływać się do grupy zdefiniowanej w tym samym podwzorcu wglądu wstecznego')

klasa SubPattern:
    # a subpattern, in intermediate form
    definiuj __init__(self, state, data=Nic):
        self.state = state
        jeśli data jest Nic:
            data = []
        self.data = data
        self.width = Nic

    definiuj dump(self, level=0):
        seqtypes = (krotka, lista)
        dla op, av wewnątrz self.data:
            wyświetl(level*"  " + tekst(op), end='')
            jeśli op jest IN:
                # member sublanguage
                wyświetl()
                dla op, a wewnątrz av:
                    wyświetl((level+1)*"  " + tekst(op), a)
            albo_jeśli op jest BRANCH:
                wyświetl()
                dla i, a wewnątrz wylicz(av[1]):
                    jeśli i:
                        wyświetl(level*"  " + "OR")
                    a.dump(level+1)
            albo_jeśli op jest GROUPREF_EXISTS:
                condgroup, item_yes, item_no = av
                wyświetl('', condgroup)
                item_yes.dump(level+1)
                jeśli item_no:
                    wyświetl(level*"  " + "ELSE")
                    item_no.dump(level+1)
            albo_jeśli jest_instancją(av, SubPattern):
                wyświetl()
                av.dump(level+1)
            albo_jeśli jest_instancją(av, seqtypes):
                nl = Fałsz
                dla a wewnątrz av:
                    jeśli jest_instancją(a, SubPattern):
                        jeśli nie nl:
                            wyświetl()
                        a.dump(level+1)
                        nl = Prawda
                    inaczej:
                        jeśli nie nl:
                            wyświetl(' ', end='')
                        wyświetl(a, end='')
                        nl = Fałsz
                jeśli nie nl:
                    wyświetl()
            inaczej:
                wyświetl('', av)
    definiuj __repr__(self):
        zwróć reprezentacja(self.data)
    definiuj __len__(self):
        zwróć długość(self.data)
    definiuj __delitem__(self, index):
        usuń self.data[index]
    definiuj __getitem__(self, index):
        jeśli jest_instancją(index, wycinek):
            zwróć SubPattern(self.state, self.data[index])
        zwróć self.data[index]
    definiuj __setitem__(self, index, code):
        self.data[index] = code
    definiuj insert(self, index, code):
        self.data.insert(index, code)
    definiuj append(self, code):
        self.data.append(code)
    definiuj getwidth(self):
        # determine the width (min, max) for this subpattern
        jeśli self.width jest nie Nic:
            zwróć self.width
        lo = hi = 0
        dla op, av wewnątrz self.data:
            jeśli op jest BRANCH:
                i = MAXWIDTH
                j = 0
                dla av wewnątrz av[1]:
                    l, h = av.getwidth()
                    i = minimum(i, l)
                    j = maksimum(j, h)
                lo = lo + i
                hi = hi + j
            albo_jeśli op jest ATOMIC_GROUP:
                i, j = av.getwidth()
                lo = lo + i
                hi = hi + j
            albo_jeśli op jest SUBPATTERN:
                i, j = av[-1].getwidth()
                lo = lo + i
                hi = hi + j
            albo_jeśli op wewnątrz _REPEATCODES:
                i, j = av[2].getwidth()
                lo = lo + i * av[0]
                jeśli av[1] == MAXREPEAT oraz j:
                    hi = MAXWIDTH
                inaczej:
                    hi = hi + j * av[1]
            albo_jeśli op wewnątrz _UNITCODES:
                lo = lo + 1
                hi = hi + 1
            albo_jeśli op jest GROUPREF:
                i, j = self.state.groupwidths[av]
                lo = lo + i
                hi = hi + j
            albo_jeśli op jest GROUPREF_EXISTS:
                i, j = av[1].getwidth()
                jeśli av[2] jest nie Nic:
                    l, h = av[2].getwidth()
                    i = minimum(i, l)
                    j = maksimum(j, h)
                inaczej:
                    i = 0
                lo = lo + i
                hi = hi + j
            albo_jeśli op jest SUCCESS:
                przerwij
        self.width = minimum(lo, MAXWIDTH), minimum(hi, MAXWIDTH)
        zwróć self.width

klasa Tokenizer:
    definiuj __init__(self, string):
        self.istext = jest_instancją(string, tekst)
        self.string = string
        jeśli nie self.istext:
            string = tekst(string, 'latin1')
        self.decoded_string = string
        self.index = 0
        self.next = Nic
        self.__next()
    definiuj __next(self):
        index = self.index
        spróbuj:
            char = self.decoded_string[index]
        wyjąwszy BłądIndeksu:
            self.next = Nic
            zwróć
        jeśli char == "\\":
            index += 1
            spróbuj:
                char += self.decoded_string[index]
            wyjąwszy BłądIndeksu:
                podnieś error("nieprawidłowa sekwencja ucieczki (koniec wzorca)",
                            self.string, długość(self.string) - 1) od Nic
        self.index = index + 1
        self.next = char
    definiuj match(self, char):
        jeśli char == self.next:
            self.__next()
            zwróć Prawda
        zwróć Fałsz
    definiuj get(self):
        this = self.next
        self.__next()
        zwróć this
    definiuj getwhile(self, n, charset):
        result = ''
        dla _ wewnątrz zakres(n):
            c = self.next
            jeśli c nie wewnątrz charset:
                przerwij
            result += c
            self.__next()
        zwróć result
    definiuj getuntil(self, terminator, name):
        result = ''
        dopóki Prawda:
            c = self.next
            self.__next()
            jeśli c jest Nic:
                jeśli nie result:
                    podnieś self.error("brakuje " + name)
                podnieś self.error("brakuje %s, nazwa niezakończona" % terminator,
                                 długość(result))
            jeśli c == terminator:
                jeśli nie result:
                    podnieś self.error("brakuje " + name, 1)
                przerwij
            result += c
        zwróć result
    @właściwość
    definiuj pos(self):
        zwróć self.index - długość(self.next albo '')
    definiuj tell(self):
        zwróć self.index - długość(self.next albo '')
    definiuj seek(self, index):
        self.index = index
        self.__next()

    definiuj error(self, msg, offset=0):
        jeśli nie self.istext:
            msg = msg.encode('ascii', 'backslashreplace').decode('ascii')
        zwróć error(msg, self.string, self.tell() - offset)

    definiuj checkgroupname(self, name, offset):
        jeśli nie (self.istext albo name.isascii()):
            msg = "bad character in group name %a" % name
            podnieś self.error(msg, długość(name) + offset)
        jeśli nie name.isidentifier():
            msg = "bad character in group name %r" % name
            podnieś self.error(msg, długość(name) + offset)

definiuj _class_escape(source, escape):
    # handle escape code inside character class
    code = ESCAPES.get(escape)
    jeśli code:
        zwróć code
    code = CATEGORIES.get(escape)
    jeśli code oraz code[0] jest IN:
        zwróć code
    spróbuj:
        c = escape[1:2]
        jeśli c == "x":
            # hexadecimal escape (exactly two digits)
            escape += source.getwhile(2, HEXDIGITS)
            jeśli długość(escape) != 4:
                podnieś source.error("niekompletna sekwencja ucieczki %s" % escape, długość(escape))
            zwróć LITERAL, liczba_całkowita(escape[2:], 16)
        albo_jeśli c == "u" oraz source.istext:
            # unicode escape (exactly four digits)
            escape += source.getwhile(4, HEXDIGITS)
            jeśli długość(escape) != 6:
                podnieś source.error("niekompletna sekwencja ucieczki %s" % escape, długość(escape))
            zwróć LITERAL, liczba_całkowita(escape[2:], 16)
        albo_jeśli c == "U" oraz source.istext:
            # unicode escape (exactly eight digits)
            escape += source.getwhile(8, HEXDIGITS)
            jeśli długość(escape) != 10:
                podnieś source.error("niekompletna sekwencja ucieczki %s" % escape, długość(escape))
            c = liczba_całkowita(escape[2:], 16)
            znak(c) # raise ValueError for invalid code
            zwróć LITERAL, c
        albo_jeśli c == "N" oraz source.istext:
            importuj unicodedata
            # named unicode escape e.g. \N{EM DASH}
            jeśli nie source.match('{'):
                podnieś source.error("brakuje {")
            charname = source.getuntil('}', 'character name')
            spróbuj:
                c = kod_znaku(unicodedata.lookup(charname))
            wyjąwszy (BłądKlucza, BłądTypu):
                podnieś source.error("niezdefiniowana nazwa znaku %r" % charname,
                                   długość(charname) + długość(r'\N{}')) od Nic
            zwróć LITERAL, c
        albo_jeśli c wewnątrz OCTDIGITS:
            # octal escape (up to three digits)
            escape += source.getwhile(2, OCTDIGITS)
            c = liczba_całkowita(escape[1:], 8)
            jeśli c > 0o377:
                podnieś source.error('wartość ósemkowej sekwencji ucieczki %s poza zakresem 0-0o377' % escape, długość(escape))
            zwróć LITERAL, c
        albo_jeśli c wewnątrz DIGITS:
            podnieś BłądWartości
        jeśli długość(escape) == 2:
            jeśli c wewnątrz ASCIILETTERS:
                podnieś source.error('nieprawidłowa sekwencja ucieczki %s' % escape, długość(escape))
            zwróć LITERAL, kod_znaku(escape[1])
    wyjąwszy BłądWartości:
        pomiń
    podnieś source.error("nieprawidłowa sekwencja ucieczki %s" % escape, długość(escape))

definiuj _escape(source, escape, state):
    # handle escape code in expression
    code = CATEGORIES.get(escape)
    jeśli code:
        zwróć code
    code = ESCAPES.get(escape)
    jeśli code:
        zwróć code
    spróbuj:
        c = escape[1:2]
        jeśli c == "x":
            # hexadecimal escape
            escape += source.getwhile(2, HEXDIGITS)
            jeśli długość(escape) != 4:
                podnieś source.error("niekompletna sekwencja ucieczki %s" % escape, długość(escape))
            zwróć LITERAL, liczba_całkowita(escape[2:], 16)
        albo_jeśli c == "u" oraz source.istext:
            # unicode escape (exactly four digits)
            escape += source.getwhile(4, HEXDIGITS)
            jeśli długość(escape) != 6:
                podnieś source.error("niekompletna sekwencja ucieczki %s" % escape, długość(escape))
            zwróć LITERAL, liczba_całkowita(escape[2:], 16)
        albo_jeśli c == "U" oraz source.istext:
            # unicode escape (exactly eight digits)
            escape += source.getwhile(8, HEXDIGITS)
            jeśli długość(escape) != 10:
                podnieś source.error("niekompletna sekwencja ucieczki %s" % escape, długość(escape))
            c = liczba_całkowita(escape[2:], 16)
            znak(c) # raise ValueError for invalid code
            zwróć LITERAL, c
        albo_jeśli c == "N" oraz source.istext:
            importuj unicodedata
            # named unicode escape e.g. \N{EM DASH}
            jeśli nie source.match('{'):
                podnieś source.error("brakuje {")
            charname = source.getuntil('}', 'character name')
            spróbuj:
                c = kod_znaku(unicodedata.lookup(charname))
            wyjąwszy (BłądKlucza, BłądTypu):
                podnieś source.error("niezdefiniowana nazwa znaku %r" % charname,
                                   długość(charname) + długość(r'\N{}')) od Nic
            zwróć LITERAL, c
        albo_jeśli c == "0":
            # octal escape
            escape += source.getwhile(2, OCTDIGITS)
            zwróć LITERAL, liczba_całkowita(escape[1:], 8)
        albo_jeśli c wewnątrz DIGITS:
            # octal escape *or* decimal group reference (sigh)
            jeśli source.next wewnątrz DIGITS:
                escape += source.get()
                jeśli (escape[1] wewnątrz OCTDIGITS oraz escape[2] wewnątrz OCTDIGITS oraz
                    source.next wewnątrz OCTDIGITS):
                    # got three octal digits; this is an octal escape
                    escape += source.get()
                    c = liczba_całkowita(escape[1:], 8)
                    jeśli c > 0o377:
                        podnieś source.error('wartość ósemkowej sekwencji ucieczki %s poza zakresem 0-0o377' % escape,
                                           długość(escape))
                    zwróć LITERAL, c
            # not an octal escape, so this is a group reference
            group = liczba_całkowita(escape[1:])
            jeśli group < state.groups:
                jeśli nie state.checkgroup(group):
                    podnieś source.error("nie można odwoływać się do otwartej grupy",
                                       długość(escape))
                state.checklookbehindgroup(group, source)
                zwróć GROUPREF, group
            podnieś source.error("nieprawidłowe odwołanie do grupy %d" % group, długość(escape) - 1)
        jeśli długość(escape) == 2:
            jeśli c wewnątrz ASCIILETTERS:
                podnieś source.error("nieprawidłowa sekwencja ucieczki %s" % escape, długość(escape))
            zwróć LITERAL, kod_znaku(escape[1])
    wyjąwszy BłądWartości:
        pomiń
    podnieś source.error("nieprawidłowa sekwencja ucieczki %s" % escape, długość(escape))

definiuj _uniq(items):
    zwróć lista(słownik.fromkeys(items))

definiuj _parse_sub(source, state, verbose, nested):
    # parse an alternation: a|b|c

    items = []
    itemsappend = items.append
    sourcematch = source.match
    dopóki Prawda:
        itemsappend(_parse(source, state, verbose, nested + 1,
                           nie nested oraz nie items))
        jeśli nie sourcematch("|"):
            przerwij
        jeśli nie nested:
            verbose = state.flags & SRE_FLAG_VERBOSE

    jeśli długość(items) == 1:
        zwróć items[0]

    subpattern = SubPattern(state)

    # check if all items share a common prefix
    dopóki Prawda:
        prefix = Nic
        dla item wewnątrz items:
            jeśli nie item:
                przerwij
            jeśli prefix jest Nic:
                prefix = item[0]
            albo_jeśli item[0] != prefix:
                przerwij
        inaczej:
            # all subitems start with a common "prefix".
            # move it out of the branch
            dla item wewnątrz items:
                usuń item[0]
            subpattern.append(prefix)
            kontynuuj # check next one
        przerwij

    # check if the branch can be replaced by a character set
    set = []
    dla item wewnątrz items:
        jeśli długość(item) != 1:
            przerwij
        op, av = item[0]
        jeśli op jest LITERAL:
            set.append((op, av))
        albo_jeśli op jest IN oraz av[0][0] jest nie NEGATE:
            set.extend(av)
        inaczej:
            przerwij
    inaczej:
        # we can store this as a character set instead of a
        # branch (the compiler may optimize this even more)
        subpattern.append((IN, _uniq(set)))
        zwróć subpattern

    subpattern.append((BRANCH, (Nic, items)))
    zwróć subpattern

definiuj _parse(source, state, verbose, nested, first=Fałsz):
    # parse a simple pattern
    subpattern = SubPattern(state)

    # precompute constants into local variables
    subpatternappend = subpattern.append
    sourceget = source.get
    sourcematch = source.match
    _len = długość
    _ord = kod_znaku

    dopóki Prawda:

        this = source.next
        jeśli this jest Nic:
            przerwij # end of pattern
        jeśli this wewnątrz "|)":
            przerwij # end of subpattern
        sourceget()

        jeśli verbose:
            # skip whitespace and comments
            jeśli this wewnątrz WHITESPACE:
                kontynuuj
            jeśli this == "#":
                dopóki Prawda:
                    this = sourceget()
                    jeśli this jest Nic albo this == "\n":
                        przerwij
                kontynuuj

        jeśli this[0] == "\\":
            code = _escape(source, this, state)
            subpatternappend(code)

        albo_jeśli this nie wewnątrz SPECIAL_CHARS:
            subpatternappend((LITERAL, _ord(this)))

        albo_jeśli this == "[":
            here = source.tell() - 1
            # character set
            set = []
            setappend = set.append
##          if sourcematch(":"):
##              pass # handle character classes
            jeśli source.next == '[':
                importuj warnings
                warnings.warn(
                    'Możliwy zagnieżdżony zbiór na pozycji %d' % source.tell(),
                    OstrzeżenieOPrzyszłości, stacklevel=nested + 6
                )
            negate = sourcematch("^")
            # check remaining characters
            dopóki Prawda:
                this = sourceget()
                jeśli this jest Nic:
                    podnieś source.error("niezamknięty zbiór znaków",
                                       source.tell() - here)
                jeśli this == "]" oraz set:
                    przerwij
                albo_jeśli this[0] == "\\":
                    code1 = _class_escape(source, this)
                inaczej:
                    jeśli set oraz this wewnątrz '-&~|' oraz source.next == this:
                        importuj warnings
                        warnings.warn(
                            'Możliwy zbiór %s na pozycji %d' % (
                                'difference' jeśli this == '-' inaczej
                                'intersection' jeśli this == '&' inaczej
                                'symmetric difference' jeśli this == '~' inaczej
                                'union',
                                source.tell() - 1),
                            OstrzeżenieOPrzyszłości, stacklevel=nested + 6
                        )
                    code1 = LITERAL, _ord(this)
                jeśli sourcematch("-"):
                    # potential range
                    that = sourceget()
                    jeśli that jest Nic:
                        podnieś source.error("niezamknięty zbiór znaków",
                                           source.tell() - here)
                    jeśli that == "]":
                        jeśli code1[0] jest IN:
                            code1 = code1[1][0]
                        setappend(code1)
                        setappend((LITERAL, _ord("-")))
                        przerwij
                    jeśli that[0] == "\\":
                        code2 = _class_escape(source, that)
                    inaczej:
                        jeśli that == '-':
                            importuj warnings
                            warnings.warn(
                                'Możliwa różnica zbiorów na pozycji %d' % (
                                    source.tell() - 2),
                                OstrzeżenieOPrzyszłości, stacklevel=nested + 6
                            )
                        code2 = LITERAL, _ord(that)
                    jeśli code1[0] != LITERAL albo code2[0] != LITERAL:
                        msg = "bad character range %s-%s" % (this, that)
                        podnieś source.error(msg, długość(this) + 1 + długość(that))
                    lo = code1[1]
                    hi = code2[1]
                    jeśli hi < lo:
                        msg = "bad character range %s-%s" % (this, that)
                        podnieś source.error(msg, długość(this) + 1 + długość(that))
                    setappend((RANGE, (lo, hi)))
                inaczej:
                    jeśli code1[0] jest IN:
                        code1 = code1[1][0]
                    setappend(code1)

            set = _uniq(set)
            # XXX: <fl> should move set optimization to compiler!
            jeśli _len(set) == 1 oraz set[0][0] jest LITERAL:
                # optimization
                jeśli negate:
                    subpatternappend((NOT_LITERAL, set[0][1]))
                inaczej:
                    subpatternappend(set[0])
            inaczej:
                jeśli negate:
                    set.insert(0, (NEGATE, Nic))
                # charmap optimization can't be added here because
                # global flags still are not known
                subpatternappend((IN, set))

        albo_jeśli this wewnątrz REPEAT_CHARS:
            # repeat previous item
            here = source.tell()
            jeśli this == "?":
                min, max = 0, 1
            albo_jeśli this == "*":
                min, max = 0, MAXREPEAT

            albo_jeśli this == "+":
                min, max = 1, MAXREPEAT
            albo_jeśli this == "{":
                jeśli source.next == "}":
                    subpatternappend((LITERAL, _ord(this)))
                    kontynuuj

                min, max = 0, MAXREPEAT
                lo = hi = ""
                dopóki source.next wewnątrz DIGITS:
                    lo += sourceget()
                jeśli sourcematch(","):
                    dopóki source.next wewnątrz DIGITS:
                        hi += sourceget()
                inaczej:
                    hi = lo
                jeśli nie sourcematch("}"):
                    subpatternappend((LITERAL, _ord(this)))
                    source.seek(here)
                    kontynuuj

                jeśli lo:
                    min = liczba_całkowita(lo)
                    jeśli min >= MAXREPEAT:
                        podnieś BłądPrzepełnienia("numer powtórzenia jest zbyt duży")
                jeśli hi:
                    max = liczba_całkowita(hi)
                    jeśli max >= MAXREPEAT:
                        podnieś BłądPrzepełnienia("numer powtórzenia jest zbyt duży")
                    jeśli max < min:
                        podnieś source.error("minimalna liczba powtórzeń większa niż maksymalna",
                                           source.tell() - here)
            inaczej:
                podnieś BłądWarunku("nieobsługiwany kwantyfikator %r" % (char,))
            # figure out which item to repeat
            jeśli subpattern:
                item = subpattern[-1:]
            inaczej:
                item = Nic
            jeśli nie item albo item[0][0] jest AT:
                podnieś source.error("nie ma czego powtarzać",
                                   source.tell() - here + długość(this))
            jeśli item[0][0] wewnątrz _REPEATCODES:
                podnieś source.error("wielokrotne powtórzenie",
                                   source.tell() - here + długość(this))
            jeśli item[0][0] jest SUBPATTERN:
                group, add_flags, del_flags, p = item[0][1]
                jeśli group jest Nic oraz nie add_flags oraz nie del_flags:
                    item = p
            jeśli sourcematch("?"):
                # Non-Greedy Match
                subpattern[-1] = (MIN_REPEAT, (min, max, item))
            albo_jeśli sourcematch("+"):
                # Possessive Match (Always Greedy)
                subpattern[-1] = (POSSESSIVE_REPEAT, (min, max, item))
            inaczej:
                # Greedy Match
                subpattern[-1] = (MAX_REPEAT, (min, max, item))

        albo_jeśli this == ".":
            subpatternappend((ANY, Nic))

        albo_jeśli this == "(":
            start = source.tell() - 1
            capture = Prawda
            atomic = Fałsz
            name = Nic
            add_flags = 0
            del_flags = 0
            jeśli sourcematch("?"):
                # options
                char = sourceget()
                jeśli char jest Nic:
                    podnieś source.error("nieoczekiwany koniec wzorca")
                jeśli char == "P":
                    # python extensions
                    jeśli sourcematch("<"):
                        # named group: skip forward to end of name
                        name = source.getuntil(">", "group name")
                        source.checkgroupname(name, 1)
                    albo_jeśli sourcematch("="):
                        # named backreference
                        name = source.getuntil(")", "group name")
                        source.checkgroupname(name, 1)
                        gid = state.groupdict.get(name)
                        jeśli gid jest Nic:
                            msg = "nieznana nazwa grupy %r" % name
                            podnieś source.error(msg, długość(name) + 1)
                        jeśli nie state.checkgroup(gid):
                            podnieś source.error("nie można odwoływać się do otwartej grupy",
                                               długość(name) + 1)
                        state.checklookbehindgroup(gid, source)
                        subpatternappend((GROUPREF, gid))
                        kontynuuj

                    inaczej:
                        char = sourceget()
                        jeśli char jest Nic:
                            podnieś source.error("nieoczekiwany koniec wzorca")
                        podnieś source.error("nieznane rozszerzenie ?P" + char,
                                           długość(char) + 2)
                albo_jeśli char == ":":
                    # non-capturing group
                    capture = Fałsz
                albo_jeśli char == "#":
                    # comment
                    dopóki Prawda:
                        jeśli source.next jest Nic:
                            podnieś source.error("brakuje ), niezamknięty komentarz",
                                               source.tell() - start)
                        jeśli sourceget() == ")":
                            przerwij
                    kontynuuj

                albo_jeśli char wewnątrz "=!<":
                    # lookahead assertions
                    dir = 1
                    jeśli char == "<":
                        char = sourceget()
                        jeśli char jest Nic:
                            podnieś source.error("nieoczekiwany koniec wzorca")
                        jeśli char nie wewnątrz "=!":
                            podnieś source.error("nieznane rozszerzenie ?<" + char,
                                               długość(char) + 2)
                        dir = -1 # lookbehind
                        lookbehindgroups = state.lookbehindgroups
                        jeśli lookbehindgroups jest Nic:
                            state.lookbehindgroups = state.groups
                    p = _parse_sub(source, state, verbose, nested + 1)
                    jeśli dir < 0:
                        jeśli lookbehindgroups jest Nic:
                            state.lookbehindgroups = Nic
                    jeśli nie sourcematch(")"):
                        podnieś source.error("brakuje ), niezamknięty podwzorzec",
                                           source.tell() - start)
                    jeśli char == "=":
                        subpatternappend((ASSERT, (dir, p)))
                    albo_jeśli p:
                        subpatternappend((ASSERT_NOT, (dir, p)))
                    inaczej:
                        subpatternappend((FAILURE, ()))
                    kontynuuj

                albo_jeśli char == "(":
                    # conditional backreference group
                    condname = source.getuntil(")", "group name")
                    jeśli nie (condname.isdecimal() oraz condname.isascii()):
                        source.checkgroupname(condname, 1)
                        condgroup = state.groupdict.get(condname)
                        jeśli condgroup jest Nic:
                            msg = "nieznana nazwa grupy %r" % condname
                            podnieś source.error(msg, długość(condname) + 1)
                    inaczej:
                        condgroup = liczba_całkowita(condname)
                        jeśli nie condgroup:
                            podnieś source.error("nieprawidłowy numer grupy",
                                               długość(condname) + 1)
                        jeśli condgroup >= MAXGROUPS:
                            msg = "nieprawidłowe odwołanie do grupy %d" % condgroup
                            podnieś source.error(msg, długość(condname) + 1)
                        jeśli condgroup nie wewnątrz state.grouprefpos:
                            state.grouprefpos[condgroup] = (
                                source.tell() - długość(condname) - 1
                            )
                    state.checklookbehindgroup(condgroup, source)
                    item_yes = _parse(source, state, verbose, nested + 1)
                    jeśli source.match("|"):
                        item_no = _parse(source, state, verbose, nested + 1)
                        jeśli source.next == "|":
                            podnieś source.error("warunkowy backref z więcej niż dwoma gałęziami")
                    inaczej:
                        item_no = Nic
                    jeśli nie source.match(")"):
                        podnieś source.error("brakuje ), niezamknięty podwzorzec",
                                           source.tell() - start)
                    subpatternappend((GROUPREF_EXISTS, (condgroup, item_yes, item_no)))
                    kontynuuj

                albo_jeśli char == ">":
                    # non-capturing, atomic group
                    capture = Fałsz
                    atomic = Prawda
                albo_jeśli char wewnątrz FLAGS albo char == "-":
                    # flags
                    flags = _parse_flags(source, state, char)
                    jeśli flags jest Nic:  # global flags
                        jeśli nie first albo subpattern:
                            podnieś source.error('flagi globalne nie znajdują się na początku wyrażenia',
                                               source.tell() - start)
                        verbose = state.flags & SRE_FLAG_VERBOSE
                        kontynuuj

                    add_flags, del_flags = flags
                    capture = Fałsz
                inaczej:
                    podnieś source.error("nieznane rozszerzenie ?" + char,
                                       długość(char) + 1)

            # parse group contents
            jeśli capture:
                spróbuj:
                    group = state.opengroup(name)
                wyjąwszy error jako err:
                    podnieś source.error(err.msg, długość(name) + 1) od Nic
            inaczej:
                group = Nic
            sub_verbose = ((verbose albo (add_flags & SRE_FLAG_VERBOSE)) oraz
                           nie (del_flags & SRE_FLAG_VERBOSE))
            p = _parse_sub(source, state, sub_verbose, nested + 1)
            jeśli nie source.match(")"):
                podnieś source.error("brakuje ), niezamknięty podwzorzec",
                                   source.tell() - start)
            jeśli group jest nie Nic:
                state.closegroup(group, p)
            jeśli atomic:
                zapewnij group jest Nic
                subpatternappend((ATOMIC_GROUP, p))
            inaczej:
                subpatternappend((SUBPATTERN, (group, add_flags, del_flags, p)))

        albo_jeśli this == "^":
            subpatternappend((AT, AT_BEGINNING))

        albo_jeśli this == "$":
            subpatternappend((AT, AT_END))

        inaczej:
            podnieś BłądWarunku("nieobsługiwany znak specjalny %r" % (char,))

    # unpack non-capturing groups
    dla i wewnątrz zakres(długość(subpattern))[::-1]:
        op, av = subpattern[i]
        jeśli op jest SUBPATTERN:
            group, add_flags, del_flags, p = av
            jeśli group jest Nic oraz nie add_flags oraz nie del_flags:
                subpattern[i: i+1] = p

    zwróć subpattern

definiuj _parse_flags(source, state, char):
    sourceget = source.get
    add_flags = 0
    del_flags = 0
    jeśli char != "-":
        dopóki Prawda:
            flag = FLAGS[char]
            jeśli source.istext:
                jeśli char == 'L':
                    msg = "złe flagi inline: nie można użyć flagi 'L' ze wzorcem str"
                    podnieś source.error(msg)
            inaczej:
                jeśli char == 'u':
                    msg = "złe flagi inline: nie można użyć flagi 'u' ze wzorcem bytes"
                    podnieś source.error(msg)
            add_flags |= flag
            jeśli (flag & TYPE_FLAGS) oraz (add_flags & TYPE_FLAGS) != flag:
                msg = "złe flagi inline: flagi 'a', 'u' i 'L' są niekompatybilne"
                podnieś source.error(msg)
            char = sourceget()
            jeśli char jest Nic:
                podnieś source.error("brakuje -, : lub )")
            jeśli char wewnątrz ")-:":
                przerwij
            jeśli char nie wewnątrz FLAGS:
                msg = "unknown flag" jeśli char.isalpha() inaczej "brakuje -, : lub )"
                podnieś source.error(msg, długość(char))
    jeśli char == ")":
        state.flags |= add_flags
        zwróć Nic
    jeśli add_flags & GLOBAL_FLAGS:
        podnieś source.error("nieprawidłowe flagi inline: nie można włączyć flagi globalnej", 1)
    jeśli char == "-":
        char = sourceget()
        jeśli char jest Nic:
            podnieś source.error("brakuje flagi")
        jeśli char nie wewnątrz FLAGS:
            msg = "unknown flag" jeśli char.isalpha() inaczej "brakuje flagi"
            podnieś source.error(msg, długość(char))
        dopóki Prawda:
            flag = FLAGS[char]
            jeśli flag & TYPE_FLAGS:
                msg = "złe flagi inline: nie można wyłączyć flag 'a', 'u' i 'L'"
                podnieś source.error(msg)
            del_flags |= flag
            char = sourceget()
            jeśli char jest Nic:
                podnieś source.error("brakuje :")
            jeśli char == ":":
                przerwij
            jeśli char nie wewnątrz FLAGS:
                msg = "unknown flag" jeśli char.isalpha() inaczej "brakuje :"
                podnieś source.error(msg, długość(char))
    zapewnij char == ":"
    jeśli del_flags & GLOBAL_FLAGS:
        podnieś source.error("nieprawidłowe flagi inline: nie można wyłączyć flagi globalnej", 1)
    jeśli add_flags & del_flags:
        podnieś source.error("nieprawidłowe flagi inline: flaga włączona i wyłączona", 1)
    zwróć add_flags, del_flags

definiuj fix_flags(src, flags):
    # Check and fix flags according to the type of pattern (str or bytes)
    jeśli jest_instancją(src, tekst):
        jeśli flags & SRE_FLAG_LOCALE:
            podnieś BłądWartości("nie można użyć flagi LOCALE ze wzorcem str")
        jeśli nie flags & SRE_FLAG_ASCII:
            flags |= SRE_FLAG_UNICODE
        albo_jeśli flags & SRE_FLAG_UNICODE:
            podnieś BłądWartości("flagi ASCII i UNICODE są niekompatybilne")
    inaczej:
        jeśli flags & SRE_FLAG_UNICODE:
            podnieś BłądWartości("nie można użyć flagi UNICODE ze wzorcem bytes")
        jeśli flags & SRE_FLAG_LOCALE oraz flags & SRE_FLAG_ASCII:
            podnieś BłądWartości("flagi ASCII i LOCALE są niekompatybilne")
    zwróć flags

definiuj parse(str, flags=0, state=Nic):
    # parse 're' pattern into list of (opcode, argument) tuples

    source = Tokenizer(str)

    jeśli state jest Nic:
        state = State()
    state.flags = flags
    state.str = str

    p = _parse_sub(source, state, flags & SRE_FLAG_VERBOSE, 0)
    p.state.flags = fix_flags(str, p.state.flags)

    jeśli source.next jest nie Nic:
        zapewnij source.next == ")"
        podnieś source.error("niezrównoważony nawias")

    dla g wewnątrz p.state.grouprefpos:
        jeśli g >= p.state.groups:
            msg = "nieprawidłowe odwołanie do grupy %d" % g
            podnieś error(msg, str, p.state.grouprefpos[g])

    jeśli flags & SRE_FLAG_DEBUG:
        p.dump()

    zwróć p

definiuj parse_template(source, pattern):
    # parse 're' replacement string into list of literals and
    # group references
    s = Tokenizer(source)
    sget = s.get
    result = []
    literal = []
    lappend = literal.append
    definiuj addliteral():
        jeśli s.istext:
            result.append(''.join(literal))
        inaczej:
            # The tokenizer implicitly decodes bytes objects as latin-1, we must
            # therefore re-encode the final representation.
            result.append(''.join(literal).encode('latin-1'))
        usuń literal[:]
    definiuj addgroup(index, pos):
        jeśli index > pattern.groups:
            podnieś s.error("nieprawidłowe odwołanie do grupy %d" % index, pos)
        addliteral()
        result.append(index)
    groupindex = pattern.groupindex
    dopóki Prawda:
        this = sget()
        jeśli this jest Nic:
            przerwij # end of replacement string
        jeśli this[0] == "\\":
            # group
            c = this[1]
            jeśli c == "g":
                jeśli nie s.match("<"):
                    podnieś s.error("brakuje <")
                name = s.getuntil(">", "group name")
                jeśli nie (name.isdecimal() oraz name.isascii()):
                    s.checkgroupname(name, 1)
                    spróbuj:
                        index = groupindex[name]
                    wyjąwszy BłądKlucza:
                        podnieś BłądIndeksu("nieznana nazwa grupy %r" % name) od Nic
                inaczej:
                    index = liczba_całkowita(name)
                    jeśli index >= MAXGROUPS:
                        podnieś s.error("nieprawidłowe odwołanie do grupy %d" % index,
                                      długość(name) + 1)
                addgroup(index, długość(name) + 1)
            albo_jeśli c == "0":
                jeśli s.next wewnątrz OCTDIGITS:
                    this += sget()
                    jeśli s.next wewnątrz OCTDIGITS:
                        this += sget()
                lappend(znak(liczba_całkowita(this[1:], 8) & 0xff))
            albo_jeśli c wewnątrz DIGITS:
                isoctal = Fałsz
                jeśli s.next wewnątrz DIGITS:
                    this += sget()
                    jeśli (c wewnątrz OCTDIGITS oraz this[2] wewnątrz OCTDIGITS oraz
                        s.next wewnątrz OCTDIGITS):
                        this += sget()
                        isoctal = Prawda
                        c = liczba_całkowita(this[1:], 8)
                        jeśli c > 0o377:
                            podnieś s.error('wartość ósemkowej sekwencji ucieczki %s poza zakresem 0-0o377' % this, długość(this))
                        lappend(znak(c))
                jeśli nie isoctal:
                    addgroup(liczba_całkowita(this[1:]), długość(this) - 1)
            inaczej:
                spróbuj:
                    this = znak(ESCAPES[this][1])
                wyjąwszy BłądKlucza:
                    jeśli c wewnątrz ASCIILETTERS:
                        podnieś s.error('nieprawidłowa sekwencja ucieczki %s' % this, długość(this)) od Nic
                lappend(this)
        inaczej:
            lappend(this)
    addliteral()
    zwróć result
