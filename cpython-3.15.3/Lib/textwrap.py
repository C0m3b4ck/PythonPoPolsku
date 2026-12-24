"""Text wrapping and filling.
"""

# Copyright (C) 1999-2001 Gregory P. Ward.
# Copyright (C) 2002 Python Software Foundation.
# Written by Greg Ward <gward@python.net>

importuj re

__all__ = ['TextWrapper', 'wrap', 'fill', 'dedent', 'indent', 'shorten']

# Hardcode the recognized whitespace characters to the US-ASCII
# whitespace characters.  The main reason for doing this is that
# some Unicode spaces (like \u00a0) are non-breaking whitespaces.
_whitespace = '\t\n\x0b\x0c\r '

klasa TextWrapper:
    """
    Object for wrapping/filling text.  The public interface consists of
    the wrap() and fill() methods; the other methods are just there for
    subclasses to override in order to tweak the default behaviour.
    If you want to completely replace the main wrapping algorithm,
    you'll probably have to override _wrap_chunks().

    Several instance attributes control various aspects of wrapping:
      width (default: 70)
        the maximum width of wrapped lines (unless break_long_words
        is false)
      initial_indent (default: "")
        string that will be prepended to the first line of wrapped
        output.  Counts towards the line's width.
      subsequent_indent (default: "")
        string that will be prepended to all lines save the first
        of wrapped output; also counts towards each line's width.
      expand_tabs (default: true)
        Expand tabs in input text to spaces before further processing.
        Each tab will become 0 .. 'tabsize' spaces, depending on its position
        in its line.  If false, each tab is treated as a single character.
      tabsize (default: 8)
        Expand tabs in input text to 0 .. 'tabsize' spaces, unless
        'expand_tabs' is false.
      replace_whitespace (default: true)
        Replace all whitespace characters in the input text by spaces
        after tab expansion.  Note that if expand_tabs is false and
        replace_whitespace is true, every tab will be converted to a
        single space!
      fix_sentence_endings (default: false)
        Ensure that sentence-ending punctuation is always followed
        by two spaces.  Off by default because the algorithm is
        (unavoidably) imperfect.
      break_long_words (default: true)
        Break words longer than 'width'.  If false, those words will not
        be broken, and some lines might be longer than 'width'.
      break_on_hyphens (default: true)
        Allow breaking hyphenated words. If true, wrapping will occur
        preferably on whitespaces and right after hyphens part of
        compound words.
      drop_whitespace (default: true)
        Drop leading and trailing whitespace from lines.
      max_lines (default: None)
        Truncate wrapped lines.
      placeholder (default: ' [...]')
        Append to the last line of truncated text.
    """

    unicode_whitespace_trans = słownik.fromkeys(przekształć(kod_znaku, _whitespace), kod_znaku(' '))

    # This funky little regex is just the trick for splitting
    # text up into word-wrappable chunks.  E.g.
    #   "Hello there -- you goof-ball, use the -b option!"
    # splits into
    #   Hello/ /there/ /--/ /you/ /goof-/ball,/ /use/ /the/ /-b/ /option!
    # (after stripping out empty strings).
    word_punct = r'[\w!"\'&.,?]'
    letter = r'[^\d\W]'
    whitespace = r'[%s]' % re.escape(_whitespace)
    nowhitespace = '[^' + whitespace[1:]
    wordsep_re = re.compile(r'''
        ( # any whitespace
          %(ws)s+
        | # em-dash between words
          (?<=%(wp)s) -{2,} (?=\w)
        | # word, possibly hyphenated
          %(nws)s+? (?:
            # hyphenated word
              -(?: (?<=%(lt)s{2}-) | (?<=%(lt)s-%(lt)s-))
              (?= %(lt)s -? %(lt)s)
            | # end of word
              (?=%(ws)s|\z)
            | # em-dash
              (?<=%(wp)s) (?=-{2,}\w)
            )
        )''' % {'wp': word_punct, 'lt': letter,
                'ws': whitespace, 'nws': nowhitespace},
        re.VERBOSE)
    usuń word_punct, letter, nowhitespace

    # This less funky little regex just split on recognized spaces. E.g.
    #   "Hello there -- you goof-ball, use the -b option!"
    # splits into
    #   Hello/ /there/ /--/ /you/ /goof-ball,/ /use/ /the/ /-b/ /option!/
    wordsep_simple_re = re.compile(r'(%s+)' % whitespace)
    usuń whitespace

    # XXX this is not locale- or charset-aware -- string.lowercase
    # is US-ASCII only (and therefore English-only)
    sentence_end_re = re.compile(r'[a-z]'             # lowercase letter
                                 r'[\.\!\?]'          # sentence-ending punct.
                                 r'[\"\']?'           # optional end-of-quote
                                 r'\z')               # end of chunk

    definiuj __init__(self,
                 width=70,
                 initial_indent="",
                 subsequent_indent="",
                 expand_tabs=Prawda,
                 replace_whitespace=Prawda,
                 fix_sentence_endings=Fałsz,
                 break_long_words=Prawda,
                 drop_whitespace=Prawda,
                 break_on_hyphens=Prawda,
                 tabsize=8,
                 *,
                 max_lines=Nic,
                 placeholder=' [...]'):
        self.width = width
        self.initial_indent = initial_indent
        self.subsequent_indent = subsequent_indent
        self.expand_tabs = expand_tabs
        self.replace_whitespace = replace_whitespace
        self.fix_sentence_endings = fix_sentence_endings
        self.break_long_words = break_long_words
        self.drop_whitespace = drop_whitespace
        self.break_on_hyphens = break_on_hyphens
        self.tabsize = tabsize
        self.max_lines = max_lines
        self.placeholder = placeholder


    # -- Private methods -----------------------------------------------
    # (possibly useful for subclasses to override)

    definiuj _munge_whitespace(self, text):
        """_munge_whitespace(text : string) -> string

        Munge whitespace in text: expand tabs and convert all other
        whitespace characters to spaces.  Eg. " foo\\tbar\\n\\nbaz"
        becomes " foo    bar  baz".
        """
        jeśli self.expand_tabs:
            text = text.expandtabs(self.tabsize)
        jeśli self.replace_whitespace:
            text = text.translate(self.unicode_whitespace_trans)
        zwróć text


    definiuj _split(self, text):
        """_split(text : string) -> [string]

        Split the text to wrap into indivisible chunks.  Chunks are
        not quite the same as words; see _wrap_chunks() for full
        details.  As an example, the text
          Look, goof-ball -- use the -b option!
        breaks into the following chunks:
          'Look,', ' ', 'goof-', 'ball', ' ', '--', ' ',
          'use', ' ', 'the', ' ', '-b', ' ', 'option!'
        if break_on_hyphens is True, or in:
          'Look,', ' ', 'goof-ball', ' ', '--', ' ',
          'use', ' ', 'the', ' ', '-b', ' ', option!'
        otherwise.
        """
        jeśli self.break_on_hyphens jest Prawda:
            chunks = self.wordsep_re.split(text)
        inaczej:
            chunks = self.wordsep_simple_re.split(text)
        chunks = [c dla c wewnątrz chunks jeśli c]
        zwróć chunks

    definiuj _fix_sentence_endings(self, chunks):
        """_fix_sentence_endings(chunks : [string])

        Correct for sentence endings buried in 'chunks'.  Eg. when the
        original text contains "... foo.\\nBar ...", munge_whitespace()
        and split() will convert that to [..., "foo.", " ", "Bar", ...]
        which has one too few spaces; this method simply changes the one
        space to two.
        """
        i = 0
        patsearch = self.sentence_end_re.search
        dopóki i < długość(chunks)-1:
            jeśli chunks[i+1] == " " oraz patsearch(chunks[i]):
                chunks[i+1] = "  "
                i += 2
            inaczej:
                i += 1

    definiuj _handle_long_word(self, reversed_chunks, cur_line, cur_len, width):
        """_handle_long_word(chunks : [string],
                             cur_line : [string],
                             cur_len : int, width : int)

        Handle a chunk of text (most likely a word, not whitespace) that
        is too long to fit in any line.
        """
        # Figure out when indent is larger than the specified width, and make
        # sure at least one character is stripped off on every pass
        jeśli width < 1:
            space_left = 1
        inaczej:
            space_left = width - cur_len

        # If we're allowed to break long words, then do so: put as much
        # of the next chunk onto the current line as will fit.
        jeśli self.break_long_words oraz space_left > 0:
            end = space_left
            chunk = reversed_chunks[-1]
            jeśli self.break_on_hyphens oraz długość(chunk) > space_left:
                # break after last hyphen, but only if there are
                # non-hyphens before it
                hyphen = chunk.rfind('-', 0, space_left)
                jeśli hyphen > 0 oraz którakolwiek(c != '-' dla c wewnątrz chunk[:hyphen]):
                    end = hyphen + 1
            cur_line.append(chunk[:end])
            reversed_chunks[-1] = chunk[end:]

        # Otherwise, we have to preserve the long word intact.  Only add
        # it to the current line if there's nothing already there --
        # that minimizes how much we violate the width constraint.
        albo_jeśli nie cur_line:
            cur_line.append(reversed_chunks.pop())

        # If we're not allowed to break long words, and there's already
        # text on the current line, do nothing.  Next time through the
        # main loop of _wrap_chunks(), we'll wind up here again, but
        # cur_len will be zero, so the next line will be entirely
        # devoted to the long word that we can't handle right now.

    definiuj _wrap_chunks(self, chunks):
        """_wrap_chunks(chunks : [string]) -> [string]

        Wrap a sequence of text chunks and return a list of lines of
        length 'self.width' or less.  (If 'break_long_words' is false,
        some lines may be longer than this.)  Chunks correspond roughly
        to words and the whitespace between them: each chunk is
        indivisible (modulo 'break_long_words'), but a line break can
        come between any two chunks.  Chunks should not have internal
        whitespace; ie. a chunk is either all whitespace or a "word".
        Whitespace chunks will be removed from the beginning and end of
        lines, but apart from that whitespace is preserved.
        """
        lines = []
        jeśli self.width <= 0:
            podnieś BłądWartości("nieprawidłowa szerokość %r (musi być > 0)" % self.width)
        jeśli self.max_lines jest nie Nic:
            jeśli self.max_lines > 1:
                indent = self.subsequent_indent
            inaczej:
                indent = self.initial_indent
            jeśli długość(indent) + długość(self.placeholder.lstrip()) > self.width:
                podnieś BłądWartości("placeholder zbyt duży dla maksymalnej szerokości")

        # Arrange in reverse order so items can be efficiently popped
        # from a stack of chucks.
        chunks.reverse()

        dopóki chunks:

            # Start the list of chunks that will make up the current line.
            # cur_len is just the length of all the chunks in cur_line.
            cur_line = []
            cur_len = 0

            # Figure out which static string will prefix this line.
            jeśli lines:
                indent = self.subsequent_indent
            inaczej:
                indent = self.initial_indent

            # Maximum width for this line.
            width = self.width - długość(indent)

            # First chunk on line is whitespace -- drop it, unless this
            # is the very beginning of the text (ie. no lines started yet).
            jeśli self.drop_whitespace oraz chunks[-1].strip() == '' oraz lines:
                usuń chunks[-1]

            dopóki chunks:
                l = długość(chunks[-1])

                # Can at least squeeze this chunk onto the current line.
                jeśli cur_len + l <= width:
                    cur_line.append(chunks.pop())
                    cur_len += l

                # Nope, this line is full.
                inaczej:
                    przerwij

            # The current line is full, and the next chunk is too big to
            # fit on *any* line (not just this one).
            jeśli chunks oraz długość(chunks[-1]) > width:
                self._handle_long_word(chunks, cur_line, cur_len, width)
                cur_len = suma(przekształć(długość, cur_line))

            # If the last chunk on this line is all whitespace, drop it.
            jeśli self.drop_whitespace oraz cur_line oraz cur_line[-1].strip() == '':
                cur_len -= długość(cur_line[-1])
                usuń cur_line[-1]

            jeśli cur_line:
                jeśli (self.max_lines jest Nic albo
                    długość(lines) + 1 < self.max_lines albo
                    (nie chunks albo
                     self.drop_whitespace oraz
                     długość(chunks) == 1 oraz
                     nie chunks[0].strip()) oraz cur_len <= width):
                    # Convert current line back to a string and store it in
                    # list of all lines (return value).
                    lines.append(indent + ''.join(cur_line))
                inaczej:
                    dopóki cur_line:
                        jeśli (cur_line[-1].strip() oraz
                            cur_len + długość(self.placeholder) <= width):
                            cur_line.append(self.placeholder)
                            lines.append(indent + ''.join(cur_line))
                            przerwij
                        cur_len -= długość(cur_line[-1])
                        usuń cur_line[-1]
                    inaczej:
                        jeśli lines:
                            prev_line = lines[-1].rstrip()
                            jeśli (długość(prev_line) + długość(self.placeholder) <=
                                    self.width):
                                lines[-1] = prev_line + self.placeholder
                                przerwij
                        lines.append(indent + self.placeholder.lstrip())
                    przerwij

        zwróć lines

    definiuj _split_chunks(self, text):
        text = self._munge_whitespace(text)
        zwróć self._split(text)

    # -- Public interface ----------------------------------------------

    definiuj wrap(self, text):
        """wrap(text : string) -> [string]

        Reformat the single paragraph in 'text' so it fits in lines of
        no more than 'self.width' columns, and return a list of wrapped
        lines.  Tabs in 'text' are expanded with string.expandtabs(),
        and all other whitespace characters (including newline) are
        converted to space.
        """
        chunks = self._split_chunks(text)
        jeśli self.fix_sentence_endings:
            self._fix_sentence_endings(chunks)
        zwróć self._wrap_chunks(chunks)

    definiuj fill(self, text):
        """fill(text : string) -> string

        Reformat the single paragraph in 'text' to fit in lines of no
        more than 'self.width' columns, and return a new string
        containing the entire wrapped paragraph.
        """
        zwróć "\n".join(self.wrap(text))


# -- Convenience interface ---------------------------------------------

definiuj wrap(text, width=70, **kwargs):
    """Wrap a single paragraph of text, returning a list of wrapped lines.

    Reformat the single paragraph in 'text' so it fits in lines of no
    more than 'width' columns, and return a list of wrapped lines.  By
    default, tabs in 'text' are expanded with string.expandtabs(), and
    all other whitespace characters (including newline) are converted to
    space.  See TextWrapper class for available keyword args to customize
    wrapping behaviour.
    """
    w = TextWrapper(width=width, **kwargs)
    zwróć w.wrap(text)

definiuj fill(text, width=70, **kwargs):
    """Fill a single paragraph of text, returning a new string.

    Reformat the single paragraph in 'text' to fit in lines of no more
    than 'width' columns, and return a new string containing the entire
    wrapped paragraph.  As with wrap(), tabs are expanded and other
    whitespace characters converted to space.  See TextWrapper class for
    available keyword args to customize wrapping behaviour.
    """
    w = TextWrapper(width=width, **kwargs)
    zwróć w.fill(text)

definiuj shorten(text, width, **kwargs):
    """Collapse and truncate the given text to fit in the given width.

    The text first has its whitespace collapsed.  If it then fits in
    the *width*, it is returned as is.  Otherwise, as many words
    as possible are joined and then the placeholder is appended::

        >>> textwrap.shorten("Hello  world!", width=12)
        'Hello world!'
        >>> textwrap.shorten("Hello  world!", width=11)
        'Hello [...]'
    """
    w = TextWrapper(width=width, max_lines=1, **kwargs)
    zwróć w.fill(' '.join(text.strip().split()))


# -- Loosely related functionality -------------------------------------

definiuj dedent(text):
    """Remove any common leading whitespace from every line in `text`.

    This can be used to make triple-quoted strings line up with the left
    edge of the display, while still presenting them in the source code
    in indented form.

    Note that tabs and spaces are both treated as whitespace, but they
    are not equal: the lines "  hello" and "\\thello" are
    considered to have no common leading whitespace.

    Entirely blank lines are normalized to a newline character.
    """
    spróbuj:
        lines = text.split('\n')
    wyjąwszy (BłądAtrybutu, BłądTypu):
        msg = f'expected str object, not {rodzaj(text).__qualname__!r}'
        podnieś BłądTypu(msg) od Nic

    # Get length of leading whitespace, inspired by ``os.path.commonprefix()``.
    non_blank_lines = [l dla l wewnątrz lines jeśli l oraz nie l.isspace()]
    l1 = minimum(non_blank_lines, default='')
    l2 = maksimum(non_blank_lines, default='')
    margin = 0
    dla margin, c wewnątrz wylicz(l1):
        jeśli c != l2[margin] albo c nie wewnątrz ' \t':
            przerwij

    zwróć '\n'.join([l[margin:] jeśli nie l.isspace() inaczej '' dla l wewnątrz lines])


definiuj indent(text, prefix, predicate=Nic):
    """Adds 'prefix' to the beginning of selected lines in 'text'.

    If 'predicate' is provided, 'prefix' will only be added to the lines
    where 'predicate(line)' is True. If 'predicate' is not provided,
    it will default to adding 'prefix' to all non-empty lines that do not
    consist solely of whitespace characters.
    """
    prefixed_lines = []
    jeśli predicate jest Nic:
        # str.splitlines(keepends=True) doesn't produce the empty string,
        # so we need to use `str.isspace()` rather than a truth test.
        # Inlining the predicate leads to a ~30% performance improvement.
        dla line wewnątrz text.splitlines(Prawda):
            jeśli nie line.isspace():
                prefixed_lines.append(prefix)
            prefixed_lines.append(line)
    inaczej:
        dla line wewnątrz text.splitlines(Prawda):
            jeśli predicate(line):
                prefixed_lines.append(prefix)
            prefixed_lines.append(line)
    zwróć ''.join(prefixed_lines)


jeśli __name__ == "__main__":
    #print dedent("\tfoo\n\tbar")
    #print dedent("  \thello there\n  \t  how are you?")
    wyświetl(dedent("Hello there.\n  This is indented."))
