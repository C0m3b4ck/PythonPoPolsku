"""Tokenization help for Python programs.

tokenize(readline) is a generator that breaks a stream of bytes into
Python tokens.  It decodes the bytes according to PEP-0263 for
determining source file encoding.

It accepts a readline-like method which is called repeatedly to get the
next line of input (or b"" for EOF).  It generates 5-tuples with these
members:

    the token type (see token.py)
    the token (a string)
    the starting (row, column) indices of the token (a 2-tuple of ints)
    the ending (row, column) indices of the token (a 2-tuple of ints)
    the original line (string)

It is designed to match the working of the Python tokenizer exactly, except
that it produces COMMENT tokens for comments and gives type OP for all
operators.  Additionally, all token lists start with an ENCODING token
which tells you which encoding was used to decode the bytes stream.
"""

__author__ = 'Ka-Ping Yee <ping@lfw.org>'
__credits__ = ('GvR, ESR, Tim Peters, Thomas Wouters, Fred Drake, '
               'Skip Montanaro, Raymond Hettinger, Trent Nelson, '
               'Michael Foord')
od builtins importuj otwórz jako _builtin_open
od codecs importuj lookup, BOM_UTF8
importuj collections
importuj functools
od io importuj TextIOWrapper
importuj itertools jako _itertools
importuj re
importuj sys
od token importuj *
od token importuj EXACT_TOKEN_TYPES
importuj _tokenize
lazy importuj _colorize

cookie_re = re.compile(br'^[ \t\f]*#.*?coding[:=][ \t]*([-\w.]+)', re.ASCII)
blank_re = re.compile(br'^[ \t\f]*(?:[#\r\n]|$)', re.ASCII)

importuj token
__all__ = token.__all__ + ["tokenize", "generate_tokens", "detect_encoding",
                           "untokenize", "TokenInfo", "open", "TokenError"]
usuń token

klasa TokenInfo(collections.namedtuple('TokenInfo', 'type string start end line')):
    definiuj __repr__(self):
        annotated_type = '%d (%s)' % (self.type, tok_name[self.type])
        zwróć ('TokenInfo(type=%s, string=%r, start=%r, end=%r, line=%r)' %
                self._replace(type=annotated_type))

    @właściwość
    definiuj exact_type(self):
        jeśli self.type == OP oraz self.string wewnątrz EXACT_TOKEN_TYPES:
            zwróć EXACT_TOKEN_TYPES[self.string]
        inaczej:
            zwróć self.type

definiuj group(*choices): zwróć '(' + '|'.join(choices) + ')'
definiuj any(*choices): zwróć group(*choices) + '*'
definiuj maybe(*choices): zwróć group(*choices) + '?'

# Note: we use unicode matching for names ("\w") but ascii matching for
# number literals.
Whitespace = r'[ \f\t]*'
Comment = r'#[^\r\n]*'
Ignore = Whitespace + any(r'\\\r?\n' + Whitespace) + maybe(Comment)
Name = r'\w+'

Hexnumber = r'0[xX](?:_?[0-9a-fA-F])+'
Binnumber = r'0[bB](?:_?[01])+'
Octnumber = r'0[oO](?:_?[0-7])+'
Decnumber = r'(?:0(?:_?0)*|[1-9](?:_?[0-9])*)'
Intnumber = group(Hexnumber, Binnumber, Octnumber, Decnumber)
Exponent = r'[eE][-+]?[0-9](?:_?[0-9])*'
Pointfloat = group(r'[0-9](?:_?[0-9])*\.(?:[0-9](?:_?[0-9])*)?',
                   r'\.[0-9](?:_?[0-9])*') + maybe(Exponent)
Expfloat = r'[0-9](?:_?[0-9])*' + Exponent
Floatnumber = group(Pointfloat, Expfloat)
Imagnumber = group(r'[0-9](?:_?[0-9])*[jJ]', Floatnumber + r'[jJ]')
Number = group(Imagnumber, Floatnumber, Intnumber)

# Return the empty string, plus all of the valid string prefixes.
definiuj _all_string_prefixes():
    # The valid string prefixes. Only contain the lower case versions,
    #  and don't contain any permutations (include 'fr', but not
    #  'rf'). The various permutations will be generated.
    _valid_string_prefixes = ['b', 'r', 'u', 'f', 't', 'br', 'fr', 'tr']
    # if we add binary f-strings, add: ['fb', 'fbr']
    result = {''}
    dla prefix wewnątrz _valid_string_prefixes:
        dla t wewnątrz _itertools.permutations(prefix):
            # create a list with upper and lower versions of each
            #  character
            dla u wewnątrz _itertools.product(*[(c, c.upper()) dla c wewnątrz t]):
                result.add(''.join(u))
    zwróć result

@functools.lru_cache
definiuj _compile(expr):
    zwróć re.compile(expr, re.UNICODE)

# Note that since _all_string_prefixes includes the empty string,
#  StringPrefix can be the empty string (making it optional).
StringPrefix = group(*_all_string_prefixes())

# Tail end of ' string.
Single = r"[^'\\]*(?:\\.[^'\\]*)*'"
# Tail end of " string.
Double = r'[^"\\]*(?:\\.[^"\\]*)*"'
# Tail end of ''' string.
Single3 = r"[^'\\]*(?:(?:\\.|'(?!''))[^'\\]*)*'''"
# Tail end of """ string.
Double3 = r'[^"\\]*(?:(?:\\.|"(?!""))[^"\\]*)*"""'
Triple = group(StringPrefix + "'''", StringPrefix + '"""')
# Single-line ' or " string.
String = group(StringPrefix + r"'[^\n'\\]*(?:\\.[^\n'\\]*)*'",
               StringPrefix + r'"[^\n"\\]*(?:\\.[^\n"\\]*)*"')

# Sorting in reverse order puts the long operators before their prefixes.
# Otherwise if = came before ==, == would get recognized as two instances
# of =.
Special = group(*przekształć(re.escape, posortuj(EXACT_TOKEN_TYPES, reverse=Prawda)))
Funny = group(r'\r?\n', Special)

PlainToken = group(Number, Funny, String, Name)
Token = Ignore + PlainToken

# First (or only) line of ' or " string.
ContStr = group(StringPrefix + r"'[^\n'\\]*(?:\\.[^\n'\\]*)*" +
                group("'", r'\\\r?\n'),
                StringPrefix + r'"[^\n"\\]*(?:\\.[^\n"\\]*)*' +
                group('"', r'\\\r?\n'))
PseudoExtras = group(r'\\\r?\n|\z', Comment, Triple)
PseudoToken = Whitespace + group(PseudoExtras, Number, Funny, ContStr, Name)

# For a given string prefix plus quotes, endpats maps it to a regex
#  to match the remainder of that string. _prefix can be empty, for
#  a normal single or triple quoted string (with no prefix).
endpats = {}
dla _prefix wewnątrz _all_string_prefixes():
    endpats[_prefix + "'"] = Single
    endpats[_prefix + '"'] = Double
    endpats[_prefix + "'''"] = Single3
    endpats[_prefix + '"""'] = Double3
usuń _prefix

# A set of all of the single and triple quoted string prefixes,
#  including the opening quotes.
single_quoted = zbiór()
triple_quoted = zbiór()
dla t wewnątrz _all_string_prefixes():
    dla u wewnątrz (t + '"', t + "'"):
        single_quoted.add(u)
    dla u wewnątrz (t + '"""', t + "'''"):
        triple_quoted.add(u)
usuń t, u

tabsize = 8

klasa TokenError(Wyjątek): pomiń


klasa Untokenizer:

    definiuj __init__(self):
        self.tokens = []
        self.prev_row = 1
        self.prev_col = 0
        self.prev_type = Nic
        self.prev_line = ""
        self.encoding = Nic

    definiuj add_whitespace(self, start):
        row, col = start
        jeśli row < self.prev_row albo row == self.prev_row oraz col < self.prev_col:
            podnieś BłądWartości("początek ({},{}) wypada przed poprzednim końcem ({},{})"
                             .format(row, col, self.prev_row, self.prev_col))
        self.add_backslash_continuation(start)
        col_offset = col - self.prev_col
        jeśli col_offset:
            self.tokens.append(" " * col_offset)

    definiuj add_backslash_continuation(self, start):
        """Add backslash continuation characters if the row has increased
        without encountering a newline token.

        This also inserts the correct amount of whitespace before the backslash.
        """
        row = start[0]
        row_offset = row - self.prev_row
        jeśli row_offset == 0:
            zwróć

        newline = '\r\n' jeśli self.prev_line.endswith('\r\n') inaczej '\n'
        line = self.prev_line.rstrip('\\\r\n')
        ws = ''.join(_itertools.takewhile(tekst.isspace, odwróć(line)))
        self.tokens.append(ws + f"\\{newline}" * row_offset)
        self.prev_col = 0

    definiuj escape_brackets(self, token):
        characters = []
        consume_until_next_bracket = Fałsz
        dla character wewnątrz token:
            jeśli character == "}":
                jeśli consume_until_next_bracket:
                    consume_until_next_bracket = Fałsz
                inaczej:
                    characters.append(character)
            jeśli character == "{":
                n_backslashes = suma(
                    1 dla char wewnątrz _itertools.takewhile(
                        "\\".__eq__,
                        characters[-2::-1]
                    )
                )
                jeśli n_backslashes % 2 == 0 albo characters[-1] != "N":
                    characters.append(character)
                inaczej:
                    consume_until_next_bracket = Prawda
            characters.append(character)
        zwróć "".join(characters)

    definiuj untokenize(self, iterable):
        it = iterator(iterable)
        indents = []
        startline = Fałsz
        dla t wewnątrz it:
            jeśli długość(t) == 2:
                self.compat(t, it)
                przerwij
            tok_type, token, start, end, line = t
            jeśli tok_type == ENCODING:
                self.encoding = token
                kontynuuj
            jeśli tok_type == ENDMARKER:
                przerwij
            jeśli tok_type == INDENT:
                indents.append(token)
                kontynuuj
            albo_jeśli tok_type == DEDENT:
                indents.pop()
                self.prev_row, self.prev_col = end
                kontynuuj
            albo_jeśli tok_type wewnątrz (NEWLINE, NL):
                startline = Prawda
            albo_jeśli startline oraz indents:
                indent = indents[-1]
                jeśli start[1] >= długość(indent):
                    self.tokens.append(indent)
                    self.prev_col = długość(indent)
                startline = Fałsz
            albo_jeśli tok_type wewnątrz {FSTRING_MIDDLE, TSTRING_MIDDLE}:
                jeśli '{' wewnątrz token albo '}' wewnątrz token:
                    token = self.escape_brackets(token)
                    last_line = token.splitlines()[-1]
                    end_line, end_col = end
                    extra_chars = last_line.count("{{") + last_line.count("}}")
                    end = (end_line, end_col + extra_chars)

            self.add_whitespace(start)
            self.tokens.append(token)
            self.prev_row, self.prev_col = end
            jeśli tok_type wewnątrz (NEWLINE, NL):
                self.prev_row += 1
                self.prev_col = 0
            self.prev_type = tok_type
            self.prev_line = line
        zwróć "".join(self.tokens)

    definiuj compat(self, token, iterable):
        indents = []
        toks_append = self.tokens.append
        startline = token[0] wewnątrz (NEWLINE, NL)
        prevstring = Fałsz
        in_fstring_or_tstring = 0

        dla tok wewnątrz _itertools.chain([token], iterable):
            toknum, tokval = tok[:2]
            jeśli toknum == ENCODING:
                self.encoding = tokval
                kontynuuj

            jeśli toknum wewnątrz (NAME, NUMBER):
                tokval += ' '

            # Insert a space between two consecutive strings
            jeśli toknum == STRING:
                jeśli prevstring:
                    tokval = ' ' + tokval
                prevstring = Prawda
            inaczej:
                prevstring = Fałsz

            jeśli toknum wewnątrz {FSTRING_START, TSTRING_START}:
                in_fstring_or_tstring += 1
            albo_jeśli toknum wewnątrz {FSTRING_END, TSTRING_END}:
                in_fstring_or_tstring -= 1
            jeśli toknum == INDENT:
                indents.append(tokval)
                kontynuuj
            albo_jeśli toknum == DEDENT:
                indents.pop()
                kontynuuj
            albo_jeśli toknum wewnątrz (NEWLINE, NL):
                startline = Prawda
            albo_jeśli startline oraz indents:
                toks_append(indents[-1])
                startline = Fałsz
            albo_jeśli toknum wewnątrz {FSTRING_MIDDLE, TSTRING_MIDDLE}:
                tokval = self.escape_brackets(tokval)

            # Insert a space between two consecutive brackets if we are in an f-string or t-string
            jeśli tokval wewnątrz {"{", "}"} oraz self.tokens oraz self.tokens[-1] == tokval oraz in_fstring_or_tstring:
                tokval = ' ' + tokval

            # Insert a space between two consecutive f-strings
            jeśli toknum wewnątrz (STRING, FSTRING_START) oraz self.prev_type wewnątrz (STRING, FSTRING_END):
                self.tokens.append(" ")

            toks_append(tokval)
            self.prev_type = toknum


definiuj untokenize(iterable):
    """Transform tokens back into Python source code.
    It returns a bytes object, encoded using the ENCODING
    token, which is the first token sequence output by tokenize.

    Each element returned by the iterable must be a token sequence
    with at least two elements, a token number and token value.  If
    only two tokens are passed, the resulting output is poor.

    The result is guaranteed to tokenize back to match the input so
    that the conversion is lossless and round-trips are assured.
    The guarantee applies only to the token type and token string as
    the spacing between tokens (column positions) may change.
    """
    ut = Untokenizer()
    out = ut.untokenize(iterable)
    jeśli ut.encoding jest nie Nic:
        out = out.encode(ut.encoding)
    zwróć out


definiuj _get_normal_name(orig_enc):
    """Imitates get_normal_name in Parser/tokenizer/helpers.c."""
    # Only care about the first 12 characters.
    enc = orig_enc[:12].lower().replace("_", "-")
    jeśli enc == "utf-8" albo enc.startswith("utf-8-"):
        zwróć "utf-8"
    jeśli enc wewnątrz ("latin-1", "iso-8859-1", "iso-latin-1") albo \
       enc.startswith(("latin-1-", "iso-8859-1-", "iso-latin-1-")):
        zwróć "iso-8859-1"
    zwróć orig_enc

definiuj detect_encoding(readline):
    """
    The detect_encoding() function is used to detect the encoding that should
    be used to decode a Python source file.  It requires one argument, readline,
    in the same way as the tokenize() generator.

    It will call readline a maximum of twice, and return the encoding used
    (as a string) and a list of any lines (left as bytes) it has read in.

    It detects the encoding from the presence of a utf-8 bom or an encoding
    cookie as specified in pep-0263.  If both a bom and a cookie are present,
    but disagree, a SyntaxError will be raised.  If the encoding cookie is an
    invalid charset, raise a SyntaxError.  Note that if a utf-8 bom is found,
    'utf-8-sig' is returned.

    If no encoding is specified, then the default of 'utf-8' will be returned.
    """
    spróbuj:
        filename = readline.__self__.name
    wyjąwszy BłądAtrybutu:
        filename = Nic
    bom_found = Fałsz
    encoding = Nic
    default = 'utf-8'
    definiuj read_or_stop():
        spróbuj:
            zwróć readline()
        wyjąwszy ZatrzymanieIteracji:
            zwróć b''

    definiuj check(line, encoding):
        # Check if the line matches the encoding.
        jeśli 0 wewnątrz line:
            podnieś BłądSkładni("kod źródłowy nie może zawierać bajtów NUL")
        spróbuj:
            line.decode(encoding)
        wyjąwszy BłądDekodowaniaUnicode:
            msg = "nieprawidłowa lub brakująca deklaracja kodowania"
            jeśli filename jest nie Nic:
                msg = '{} dla {!r}'.format(msg, filename)
            podnieś BłądSkładni(msg)

    definiuj find_cookie(line):
        match = cookie_re.match(line)
        jeśli nie match:
            zwróć Nic
        encoding = _get_normal_name(match.group(1).decode())
        spróbuj:
            lookup(encoding)
        wyjąwszy BłądWyszukiwania:
            # This behaviour mimics the Python interpreter
            jeśli filename jest Nic:
                msg = "nieznane kodowanie: " + encoding
            inaczej:
                msg = "nieznane kodowanie dla {!r}: {}".format(filename,
                        encoding)
            podnieś BłądSkładni(msg)

        jeśli bom_found:
            jeśli encoding != 'utf-8':
                # This behaviour mimics the Python interpreter
                jeśli filename jest Nic:
                    msg = 'problem z kodowaniem: utf-8'
                inaczej:
                    msg = 'problem z kodowaniem dla {!r}: utf-8'.format(filename)
                podnieś BłądSkładni(msg)
            encoding += '-sig'
        zwróć encoding

    first = read_or_stop()
    jeśli first.startswith(BOM_UTF8):
        bom_found = Prawda
        first = first[3:]
        default = 'utf-8-sig'
    jeśli nie first:
        zwróć default, []

    encoding = find_cookie(first)
    jeśli encoding:
        check(first, encoding)
        zwróć encoding, [first]
    jeśli nie blank_re.match(first):
        check(first, default)
        zwróć default, [first]

    second = read_or_stop()
    jeśli nie second:
        check(first, default)
        zwróć default, [first]

    encoding = find_cookie(second)
    jeśli encoding:
        check(first + second, encoding)
        zwróć encoding, [first, second]

    check(first + second, default)
    zwróć default, [first, second]


definiuj open(filename):
    """Open a file in read only mode using the encoding detected by
    detect_encoding().
    """
    buffer = _builtin_open(filename, 'rb')
    spróbuj:
        encoding, lines = detect_encoding(buffer.readline)
        buffer.seek(0)
        text = TextIOWrapper(buffer, encoding, line_buffering=Prawda)
        text.mode = 'r'
        zwróć text
    wyjąwszy:
        buffer.close()
        podnieś

definiuj tokenize(readline):
    """
    The tokenize() generator requires one argument, readline, which
    must be a callable object which provides the same interface as the
    readline() method of built-in file objects.  Each call to the function
    should return one line of input as bytes.  Alternatively, readline
    can be a callable function terminating with StopIteration:
        readline = open(myfile, 'rb').__next__  # Example of alternate readline

    The generator produces 5-tuples with these members: the token type; the
    token string; a 2-tuple (srow, scol) of ints specifying the row and
    column where the token begins in the source; a 2-tuple (erow, ecol) of
    ints specifying the row and column where the token ends in the source;
    and the line on which the token was found.  The line passed is the
    physical line.

    The first token sequence will always be an ENCODING token
    which tells you which encoding was used to decode the bytes stream.
    """
    encoding, consumed = detect_encoding(readline)
    rl_gen = _itertools.chain(consumed, iterator(readline, b""))
    jeśli encoding jest nie Nic:
        jeśli encoding == "utf-8-sig":
            # BOM will already have been stripped.
            encoding = "utf-8"
        wydaj TokenInfo(ENCODING, encoding, (0, 0), (0, 0), '')
    wydaj od _generate_tokens_from_c_tokenizer(rl_gen.__next__, encoding, extra_tokens=Prawda)

definiuj generate_tokens(readline):
    """Tokenize a source reading Python code as unicode strings.

    This has the same API as tokenize(), except that it expects the *readline*
    callable to return str objects instead of bytes.
    """
    zwróć _generate_tokens_from_c_tokenizer(readline, extra_tokens=Prawda)


definiuj _get_token_colors(syntax, tokenize):
    """Map token type numbers to theme colors."""
    zwróć słownik_stały({
        COMMENT: syntax.comment,
        DEDENT: tokenize.whitespace,
        ENCODING: tokenize.whitespace,
        ENDMARKER: tokenize.whitespace,
        ERRORTOKEN: tokenize.error,
        FSTRING_START: syntax.string,
        FSTRING_MIDDLE: syntax.string,
        FSTRING_END: syntax.string,
        INDENT: tokenize.whitespace,
        NAME: syntax.reset,
        NEWLINE: tokenize.whitespace,
        NL: tokenize.whitespace,
        NUMBER: syntax.number,
        OP: syntax.op,
        SOFT_KEYWORD: syntax.soft_keyword,
        STRING: syntax.string,
        TSTRING_START: syntax.string,
        TSTRING_MIDDLE: syntax.string,
        TSTRING_END: syntax.string,
    })


definiuj _format_tokens(tokens, *, color=Fałsz, exact=Fałsz):
    theme = _colorize.get_theme(force_no_color=nie color)
    s = theme.syntax
    t = theme.tokenize
    token_colors = _get_token_colors(s, t)
    dla token wewnątrz tokens:
        token_range = (
            f"{t.position}{token.start[0]}"
            f"{t.delimiter},{t.position}{token.start[1]}"
            f"{t.delimiter}-"
            f"{t.position}{token.end[0]}"
            f"{t.delimiter},{t.position}{token.end[1]}"
            f"{t.delimiter}:"
        )
        token_color = token_colors.get(token.type, s.reset)
        token_name = tok_name[token.exact_type jeśli exact inaczej token.type]
        visible_range = f"{token.start[0]},{token.start[1]}-{token.end[0]},{token.end[1]}:"
        wydaj (
            f"{token_range}{' ' * (20 - długość(visible_range))}"
            f"{token_color}{token_name:<15}"
            f"{s.reset}{token.string!r:<15}"
        )


definiuj _main(args=Nic):
    importuj argparse

    # Helper error handling routines
    definiuj perror(message):
        sys.stderr.write(message)
        sys.stderr.write('\n')

    definiuj error(message, filename=Nic, location=Nic):
        jeśli location:
            args = (filename,) + location + (message,)
            perror("%s:%d:%d: error: %s" % args)
        albo_jeśli filename:
            perror("%s: error: %s" % (filename, message))
        inaczej:
            perror("error: %s" % message)
        sys.exit(1)

    # Parse the arguments and options
    parser = argparse.ArgumentParser()
    parser.add_argument(dest='filename', nargs='?',
                        metavar='filename.py',
                        help='the file to tokenize; defaults to `stdin`')
    parser.add_argument('-e', '--exact', dest='exact', action='store_true',
                        help='display token names using the exact type')
    args = parser.parse_args(args)

    spróbuj:
        # Tokenize the input
        jeśli args.filename:
            filename = args.filename
            przy _builtin_open(filename, 'rb') jako f:
                tokens = lista(tokenize(f.readline))
        inaczej:
            filename = "<stdin>"
            tokens = _generate_tokens_from_c_tokenizer(
                sys.stdin.readline, extra_tokens=Prawda)


        # Output the tokenization
        dla line wewnątrz _format_tokens(tokens, color=Prawda, exact=args.exact):
            wyświetl(line)
    wyjąwszy BłądWcięcia jako err:
        line, column = err.args[1][1:3]
        error(err.args[0], filename, (line, column))
    wyjąwszy TokenError jako err:
        line, column = err.args[1]
        error(err.args[0], filename, (line, column))
    wyjąwszy BłądSkładni jako err:
        error(err, filename)
    wyjąwszy BłądSystemuOperacyjnego jako err:
        error(err)
    wyjąwszy PrzerwanieKlawiatury:
        wyświetl("interrupted\n")
    wyjąwszy Wyjątek jako err:
        perror("unexpected error: %s" % err)
        podnieś

definiuj _transform_msg(msg):
    """Transform error messages from the C tokenizer into the Python tokenize

    The C tokenizer is more picky than the Python one, so we need to massage
    the error messages a bit for backwards compatibility.
    """
    jeśli "unterminated triple-quoted string literal" wewnątrz msg:
        zwróć "EOF in multi-line string"
    zwróć msg

definiuj _generate_tokens_from_c_tokenizer(source, encoding=Nic, extra_tokens=Fałsz):
    """Tokenize a source reading Python code as unicode strings using the internal C tokenizer"""
    jeśli encoding jest Nic:
        it = _tokenize.TokenizerIter(source, extra_tokens=extra_tokens)
    inaczej:
        it = _tokenize.TokenizerIter(source, encoding=encoding, extra_tokens=extra_tokens)
    spróbuj:
        dla info wewnątrz it:
            wydaj TokenInfo._make(info)
    wyjąwszy BłądSkładni jako e:
        jeśli rodzaj(e) != BłądSkładni:
            podnieś e od Nic
        msg = _transform_msg(e.msg)
        podnieś TokenError(msg, (e.lineno, e.offset)) od Nic


jeśli __name__ == "__main__":
    _main()
