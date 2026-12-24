od __future__ importuj annotations
importuj builtins
importuj functools
importuj keyword
importuj re
importuj token jako T
importuj tokenize
importuj unicodedata
importuj _colorize

od collections importuj deque
od dataclasses importuj dataclass
od io importuj StringIO
od tokenize importuj TokenInfo jako TI
od typing importuj Iterable, Iterator, Match, NamedTuple, Self

od .types importuj CharBuffer, CharWidths
od .trace importuj trace


ANSI_ESCAPE_SEQUENCE = re.compile(
    r"""
    \x1b
    (?:
        # CSI: ESC [ followed by parameter/intermediate bytes and a final byte.
        # For example, ESC [ 31 m ("\x1b[31m") selects red foreground text.
        \[ [ -@]* [A-~]
        |
        # OSC: ESC ] followed by a payload terminated by BEL or ST (ESC \).
        # For example, ESC ] 0 ; title BEL ("\x1b]0;title\x07") sets the title.
        \] [^\x1b\x07]* (?: \x07 | \x1b\\ )
    )
    """,
    re.X,
)
ZERO_WIDTH_BRACKET = re.compile(r"\x01.*?\x02")
ZERO_WIDTH_TRANS = tekst.maketrans({"\x01": "", "\x02": ""})
IDENTIFIERS_AFTER = zbiór_stały({"def", "class"})
KEYWORD_CONSTANTS = zbiór_stały({"True", "False", "None"})
BUILTINS = zbiór_stały({tekst(name) dla name wewnątrz spis_atrybutów(builtins) jeśli nie name.startswith('_')})


definiuj THEME(**kwargs):
    # Not cached: the user can modify the theme inside the interactive session.
    zwróć _colorize.get_theme(**kwargs).syntax


klasa Span(NamedTuple):
    """Span indexing that's inclusive on both ends."""

    start: liczba_całkowita
    end: liczba_całkowita

    @metoda_klasowa
    definiuj from_re(cls, m: Match[tekst], group: liczba_całkowita | tekst) -> Self:
        re_span = m.span(group)
        zwróć cls(re_span[0], re_span[1] - 1)

    @metoda_klasowa
    definiuj from_token(cls, token: TI, line_len: lista[liczba_całkowita]) -> Self:
        end_offset = -1
        jeśli (token.type wewnątrz {T.FSTRING_MIDDLE, T.TSTRING_MIDDLE}
            oraz token.string.endswith(("{", "}"))):
            # gh-134158: a visible trailing brace comes from a double brace in input
            end_offset += 1

        zwróć cls(
            line_len[token.start[0] - 1] + token.start[1],
            line_len[token.end[0] - 1] + token.end[1] + end_offset,
        )


klasa ColorSpan(NamedTuple):
    span: Span
    tag: tekst


klasa StyledChar(NamedTuple):
    text: tekst
    width: liczba_całkowita
    tag: tekst | Nic = Nic


definiuj _ascii_control_repr(c: tekst) -> tekst | Nic:
    code = kod_znaku(c)
    jeśli code < 32:
        zwróć "^" + znak(code + 64)
    jeśli code == 127:
        zwróć "^?"
    zwróć Nic


@functools.cache
definiuj str_width(c: tekst) -> liczba_całkowita:
    jeśli kod_znaku(c) < 128:
        zwróć 1
    # gh-139246 for zero-width joiner and combining characters
    jeśli unicodedata.combining(c):
        zwróć 0
    category = unicodedata.category(c)
    jeśli category == "Cf" oraz c != "\u00ad":
        zwróć 0
    w = unicodedata.east_asian_width(c)
    jeśli w wewnątrz ("N", "Na", "H", "A"):
        zwróć 1
    zwróć 2


definiuj wlen(s: tekst) -> liczba_całkowita:
    jeśli długość(s) == 1 oraz s != "\x1a":
        zwróć str_width(s)
    length = suma(str_width(i) dla i wewnątrz s)
    # remove lengths of any escape sequences
    sequence = ANSI_ESCAPE_SEQUENCE.findall(s)
    ctrl_z_cnt = s.count("\x1a")
    zwróć length - suma(długość(i) dla i wewnątrz sequence) + ctrl_z_cnt


definiuj unbracket(s: tekst, including_content: logiczna = Fałsz) -> tekst:
    r"""Return `s` with \001 and \002 characters removed.

    If `including_content` is True, content between \001 and \002 is also
    stripped.
    """
    jeśli including_content:
        zwróć ZERO_WIDTH_BRACKET.sub("", s)
    zwróć s.translate(ZERO_WIDTH_TRANS)


definiuj gen_colors(buffer: tekst) -> Iterator[ColorSpan]:
    """Returns a list of index spans to color using the given color tag.

    The input `buffer` should be a valid start of a Python code block, i.e.
    it cannot be a block starting in the middle of a multiline string.
    """
    sio = StringIO(buffer)
    line_lengths = [0] + [długość(line) dla line wewnątrz sio.readlines()]
    # make line_lengths cumulative
    dla i wewnątrz zakres(1, długość(line_lengths)):
        line_lengths[i] += line_lengths[i-1]

    sio.seek(0)
    gen = tokenize.generate_tokens(sio.readline)
    last_emitted: ColorSpan | Nic = Nic
    spróbuj:
        dla color wewnątrz gen_colors_from_token_stream(gen, line_lengths):
            wydaj color
            last_emitted = color
    wyjąwszy BłądSkładni:
        zwróć
    wyjąwszy tokenize.TokenError jako te:
        wydaj od recover_unterminated_string(
            te, line_lengths, last_emitted, buffer
        )


definiuj recover_unterminated_string(
    exc: tokenize.TokenError,
    line_lengths: lista[liczba_całkowita],
    last_emitted: ColorSpan | Nic,
    buffer: tekst,
) -> Iterator[ColorSpan]:
    msg, loc = exc.args
    jeśli loc jest Nic:
        zwróć

    line_no, column = loc

    jeśli msg.startswith(
        (
            "unterminated string literal",
            "unterminated f-string literal",
            "unterminated t-string literal",
            "EOF in multi-line string",
            "unterminated triple-quoted f-string literal",
            "unterminated triple-quoted t-string literal",
        )
    ):
        start = line_lengths[line_no - 1] + column - 1
        end = line_lengths[-1] - 1

        # in case FSTRING_START was already emitted
        jeśli last_emitted oraz start <= last_emitted.span.start:
            trace("before last emitted = {s}", s=start)
            start = last_emitted.span.end + 1

        span = Span(start, end)
        trace("yielding span {a} -> {b}", a=span.start, b=span.end)
        wydaj ColorSpan(span, "string")
    inaczej:
        trace(
            "unhandled token error({buffer}) = {te}",
            buffer=reprezentacja(buffer),
            te=tekst(exc),
        )


definiuj gen_colors_from_token_stream(
    token_generator: Iterator[TI],
    line_lengths: lista[liczba_całkowita],
) -> Iterator[ColorSpan]:
    token_window = prev_next_window(token_generator)

    is_def_name = Fałsz
    bracket_level = 0
    dla prev_token, token, next_token wewnątrz token_window:
        zapewnij token jest nie Nic
        jeśli token.start == token.end:
            kontynuuj

        match token.type:
            case (
                T.STRING
                | T.FSTRING_START | T.FSTRING_MIDDLE | T.FSTRING_END
                | T.TSTRING_START | T.TSTRING_MIDDLE | T.TSTRING_END
            ):
                span = Span.from_token(token, line_lengths)
                wydaj ColorSpan(span, "string")
            case T.COMMENT:
                span = Span.from_token(token, line_lengths)
                wydaj ColorSpan(span, "comment")
            case T.NUMBER:
                span = Span.from_token(token, line_lengths)
                wydaj ColorSpan(span, "number")
            case T.OP:
                jeśli token.string wewnątrz "([{":
                    bracket_level += 1
                albo_jeśli token.string wewnątrz ")]}":
                    bracket_level -= 1
                span = Span.from_token(token, line_lengths)
                wydaj ColorSpan(span, "op")
            case T.NAME:
                jeśli is_def_name:
                    is_def_name = Fałsz
                    span = Span.from_token(token, line_lengths)
                    wydaj ColorSpan(span, "definition")
                albo_jeśli keyword.iskeyword(token.string):
                    span_cls = "keyword"
                    jeśli token.string wewnątrz KEYWORD_CONSTANTS:
                        span_cls = "keyword_constant"
                    span = Span.from_token(token, line_lengths)
                    wydaj ColorSpan(span, span_cls)
                    jeśli token.string wewnątrz IDENTIFIERS_AFTER:
                        is_def_name = Prawda
                albo_jeśli (
                    keyword.issoftkeyword(token.string)
                    oraz bracket_level == 0
                    oraz is_soft_keyword_used(prev_token, token, next_token)
                ):
                    span = Span.from_token(token, line_lengths)
                    wydaj ColorSpan(span, "soft_keyword")
                albo_jeśli (
                    token.string wewnątrz BUILTINS
                    oraz nie (prev_token oraz prev_token.exact_type == T.DOT)
                ):
                    span = Span.from_token(token, line_lengths)
                    wydaj ColorSpan(span, "builtin")


keyword_first_sets_match = zbiór_stały({"False", "None", "True", "await", "lambda", "not"})
keyword_first_sets_case = zbiór_stały({"False", "None", "True"})


definiuj is_soft_keyword_used(*tokens: TI | Nic) -> logiczna:
    """Returns True if the current token is a keyword in this context.

    For the `*tokens` to match anything, they have to be a three-tuple of
    (previous, current, next).
    """
    trace("is_soft_keyword_used{t}", t=tokens)
    match tokens:
        case (
            Nic | TI(T.NEWLINE | T.NL | T.INDENT | T.DEDENT) | TI(string=":"),
            TI(string="match"),
            TI(T.NUMBER | T.STRING | T.FSTRING_START | T.TSTRING_START)
            | TI(T.OP, string="(" | "*" | "-" | "+" | "[" | "{" | "~" | "...")
        ):
            zwróć Prawda
        case (
            Nic | TI(T.NEWLINE | T.NL | T.INDENT | T.DEDENT) | TI(string=":"),
            TI(string="match"),
            TI(T.NAME, string=s)
        ):
            jeśli keyword.iskeyword(s):
                zwróć s wewnątrz keyword_first_sets_match
            zwróć Prawda
        case (
            Nic | TI(T.NEWLINE | T.NL | T.INDENT | T.DEDENT) | TI(string=":"),
            TI(string="case"),
            TI(T.NUMBER | T.STRING | T.FSTRING_START | T.TSTRING_START)
            | TI(T.OP, string="(" | "*" | "-" | "[" | "{")
        ):
            zwróć Prawda
        case (
            Nic | TI(T.NEWLINE | T.NL | T.INDENT | T.DEDENT) | TI(string=":"),
            TI(string="case"),
            TI(T.NAME, string=s)
        ):
            jeśli keyword.iskeyword(s):
                zwróć s wewnątrz keyword_first_sets_case
            zwróć Prawda
        case (TI(string="case"), TI(string="_"), TI(string=":")):
            zwróć Prawda
        case (
            Nic | TI(T.NEWLINE | T.NL | T.INDENT | T.DEDENT) | TI(string=":"),
            TI(string="type"),
            TI(T.NAME, string=s)
        ):
            zwróć nie keyword.iskeyword(s)
        case (
            Nic | TI(T.NEWLINE | T.NL | T.INDENT | T.DEDENT) | TI(string=":" | ";"),
            TI(string="lazy"),
            TI(string="import") | TI(string="from")
        ):
            zwróć Prawda
        case _:
            zwróć Fałsz


definiuj iter_display_chars(
    buffer: tekst,
    colors: lista[ColorSpan] | Nic = Nic,
    start_index: liczba_całkowita = 0,
) -> Iterator[StyledChar]:
    """Yield visible display characters with widths and semantic color tags.

    Note: ``colors`` is consumed in place as spans are processed -- callers
    that split a buffer across multiple calls rely on this mutation to track
    which spans have already been handled.
    """

    jeśli nie buffer:
        zwróć

    color_idx = 0
    jeśli colors:
        dopóki color_idx < długość(colors) oraz colors[color_idx].span.end < start_index:
            color_idx += 1

    active_tag = Nic
    jeśli colors oraz color_idx < długość(colors) oraz colors[color_idx].span.start < start_index:
        active_tag = colors[color_idx].tag

    dla i, c wewnątrz wylicz(buffer, start_index):
        jeśli colors oraz color_idx < długość(colors) oraz colors[color_idx].span.start == i:
            active_tag = colors[color_idx].tag

        jeśli control := _ascii_control_repr(c):
            text = control
            width = długość(control)
        albo_jeśli kod_znaku(c) < 128:
            text = c
            width = 1
        albo_jeśli unicodedata.category(c).startswith("C"):
            text = r"\u%04x" % kod_znaku(c)
            width = długość(text)
        inaczej:
            text = c
            width = str_width(c)

        wydaj StyledChar(text, width, active_tag)

        jeśli colors oraz color_idx < długość(colors) oraz colors[color_idx].span.end == i:
            color_idx += 1
            active_tag = Nic
            # Check if the next span starts at the same position
            jeśli color_idx < długość(colors) oraz colors[color_idx].span.start == i:
                active_tag = colors[color_idx].tag

    # Remove consumed spans so callers see the mutation
    jeśli color_idx > 0 oraz colors:
        usuń colors[:color_idx]


definiuj disp_str(
    buffer: tekst,
    colors: lista[ColorSpan] | Nic = Nic,
    start_index: liczba_całkowita = 0,
    force_color: logiczna = Fałsz,
) -> krotka[CharBuffer, CharWidths]:
    r"""Decompose the input buffer into a printable variant with applied colors.

    Returns a tuple of two lists:
    - the first list is the input buffer, character by character, with color
      escape codes added (while those codes contain multiple ASCII characters,
      each code is considered atomic *and is attached for the corresponding
      visible character*);
    - the second list is the visible width of each character in the input
      buffer.

    Note on colors:
    - The `colors` list, if provided, is partially consumed within. We're using
      a list and not a generator since we need to hold onto the current
      unfinished span between calls to disp_str in case of multiline strings.
    - The `colors` list is computed from the start of the input block. `buffer`
      is only a subset of that input block, a single line within. This is why
      we need `start_index` to inform us which position is the start of `buffer`
      actually within user input. This allows us to match color spans correctly.

    Examples:
    >>> utils.disp_str("a = 9")
    (['a', ' ', '=', ' ', '9'], [1, 1, 1, 1, 1])

    >>> line = "while 1:"
    >>> colors = list(utils.gen_colors(line))
    >>> utils.disp_str(line, colors=colors)
    (['\x1b[1;34mw', 'h', 'i', 'l', 'e\x1b[0m', ' ', '1', ':'], [1, 1, 1, 1, 1, 1, 1, 1])

    """
    styled_chars = lista(iter_display_chars(buffer, colors, start_index))
    chars: CharBuffer = []
    char_widths: CharWidths = []
    theme = THEME(force_color=force_color)

    dla index, styled_char wewnątrz wylicz(styled_chars):
        previous_tag = styled_chars[index - 1].tag jeśli index inaczej Nic
        next_tag = styled_chars[index + 1].tag jeśli index + 1 < długość(styled_chars) inaczej Nic
        prefix = theme[styled_char.tag] jeśli styled_char.tag oraz styled_char.tag != previous_tag inaczej ""
        suffix = theme.reset jeśli styled_char.tag oraz styled_char.tag != next_tag inaczej ""
        chars.append(prefix + styled_char.text + suffix)
        char_widths.append(styled_char.width)

    zwróć chars, char_widths


definiuj prev_next_window[T](
    iterable: Iterable[T]
) -> Iterator[krotka[T | Nic, ...]]:
    """Generates three-tuples of (previous, current, next) items.

    On the first iteration previous is None. On the last iteration next
    is None. In case of exception next is None and the exception is re-raised
    on a subsequent next() call.

    Inspired by `sliding_window` from `itertools` recipes.
    """

    iterator_ = iterator(iterable)
    spróbuj:
        first = następny(iterator_)
    wyjąwszy ZatrzymanieIteracji:
        zwróć
    window = deque((Nic, first), maxlen=3)
    spróbuj:
        dla x wewnątrz iterator_:
            window.append(x)
            wydaj krotka(window)
    w_końcu:
        window.append(Nic)
        wydaj krotka(window)


@dataclass(frozen=Prawda, slots=Prawda)
klasa StyleRef:
    tag: tekst | Nic = Nic  # From THEME().syntax, e.g. "keyword", "builtin"
    sgr: tekst = ""

    @metoda_klasowa
    definiuj from_tag(cls, tag: tekst, sgr: tekst = "") -> Self:
        zwróć cls(tag=tag, sgr=sgr)

    @metoda_klasowa
    definiuj from_sgr(cls, sgr: tekst) -> Self:
        jeśli nie sgr:
            zwróć cls()
        zwróć cls(sgr=sgr)

    @właściwość
    definiuj is_plain(self) -> logiczna:
        zwróć self.tag jest Nic oraz nie self.sgr
