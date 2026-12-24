"""Define partial Python code Parser used by editor and hyperparser.

Instances of ParseMap are used with str.translate.

The following bound search and match functions are defined:
_synchre - start of popular statement;
_junkre - whitespace or comment line;
_match_stringre: string, possibly without closer;
_itemre - line that may have bracket structure start;
_closere - line that must be followed by dedent.
_chew_ordinaryre - non-special characters.
"""
importuj re

# Reason last statement is continued (or C_NONE if it's not).
(C_NONE, C_BACKSLASH, C_STRING_FIRST_LINE,
 C_STRING_NEXT_LINES, C_BRACKET) = zakres(5)

# Find what looks like the start of a popular statement.

_synchre = re.compile(r"""
    ^
    [ \t]*
    (?: while
    |   else (?= [ \t]* : )   # not "else" of a conditional expression
    |   def
    |   return
    |   assert
    |   break
    |   class
    |   continue
    |   elif
    |   try
    |   except
    |   raise
    |   import
    |   with
    |   del
    |   global
    |   nonlocal
    |   pass
    |   finally
    )
    \b
""", re.VERBOSE | re.MULTILINE).search

# Match blank line or non-indenting comment line.

_junkre = re.compile(r"""
    [ \t]*
    (?: \# \S .* )?
    \n
""", re.VERBOSE).match

# Match any flavor of string; the terminating quote is optional
# so that we're robust in the face of incomplete program text.

_match_stringre = re.compile(r"""
    \""" [^"\\]* (?:
                     (?: \\. | "(?!"") )
                     [^"\\]*
                 )*
    (?: \""" )?

|   " [^"\\\n]* (?: \\. [^"\\\n]* )* "?

|   ''' [^'\\]* (?:
                   (?: \\. | '(?!'') )
                   [^'\\]*
                )*
    (?: ''' )?

|   ' [^'\\\n]* (?: \\. [^'\\\n]* )* '?
""", re.VERBOSE | re.DOTALL).match

# Match a line that starts with something interesting;
# used to find the first item of a bracket structure.

_itemre = re.compile(r"""
    [ \t]*
    [^\s#\\]    # if we match, m.end()-1 is the interesting char
""", re.VERBOSE).match

# Match start of statements that should be followed by a dedent.

_closere = re.compile(r"""
    \s*
    (?: return
    |   break
    |   continue
    |   raise
    |   pass
    )
    \b
""", re.VERBOSE).match

# Chew up non-special chars as quickly as possible.  If match is
# successful, m.end() less 1 is the index of the last boring char
# matched.  If match is unsuccessful, the string starts with an
# interesting char.

_chew_ordinaryre = re.compile(r"""
    [^[\](){}#'"\\]+
""", re.VERBOSE).match


klasa ParseMap(słownik):
    r"""Dict subclass that maps anything not in dict to 'x'.

    This is designed to be used with str.translate in study1.
    Anything not specifically mapped otherwise becomes 'x'.
    Example: replace everything except whitespace with 'x'.

    >>> keepwhite = ParseMap((ord(c), ord(c)) for c in ' \t\n\r')
    >>> "a + b\tc\nd".translate(keepwhite)
    'x x x\tx\nx'
    """
    # Calling this triples access time; see bpo-32940
    definiuj __missing__(self, key):
        zwróć 120  # ord('x')


# Map all ascii to 120 to avoid __missing__ call, then replace some.
trans = ParseMap.fromkeys(zakres(128), 120)
trans.update((kod_znaku(c), kod_znaku('(')) dla c wewnątrz "({[")  # open brackets => '(';
trans.update((kod_znaku(c), kod_znaku(')')) dla c wewnątrz ")}]")  # close brackets => ')'.
trans.update((kod_znaku(c), kod_znaku(c)) dla c wewnątrz "\"'\\\n#")  # Keep these.


klasa Parser:

    definiuj __init__(self, indentwidth, tabwidth):
        self.indentwidth = indentwidth
        self.tabwidth = tabwidth

    definiuj set_code(self, s):
        zapewnij długość(s) == 0 albo s[-1] == '\n'
        self.code = s
        self.study_level = 0

    definiuj find_good_parse_start(self, is_char_in_string):
        """
        Return index of a good place to begin parsing, as close to the
        end of the string as possible.  This will be the start of some
        popular stmt like "if" or "def".  Return None if none found:
        the caller should pass more prior context then, if possible, or
        if not (the entire program text up until the point of interest
        has already been tried) pass 0 to set_lo().

        This will be reliable iff given a reliable is_char_in_string()
        function, meaning that when it says "no", it's absolutely
        guaranteed that the char is not in a string.
        """
        code, pos = self.code, Nic

        # Peek back from the end for a good place to start,
        # but don't try too often; pos will be left None, or
        # bumped to a legitimate synch point.
        limit = długość(code)
        dla tries wewnątrz zakres(5):
            i = code.rfind(":\n", 0, limit)
            jeśli i < 0:
                przerwij
            i = code.rfind('\n', 0, i) + 1  # start of colon line (-1+1=0)
            m = _synchre(code, i, limit)
            jeśli m oraz nie is_char_in_string(m.start()):
                pos = m.start()
                przerwij
            limit = i
        jeśli pos jest Nic:
            # Nothing looks like a block-opener, or stuff does
            # but is_char_in_string keeps returning true; most likely
            # we're in or near a giant string, the colorizer hasn't
            # caught up enough to be helpful, or there simply *aren't*
            # any interesting stmts.  In any of these cases we're
            # going to have to parse the whole thing to be sure, so
            # give it one last try from the start, but stop wasting
            # time here regardless of the outcome.
            m = _synchre(code)
            jeśli m oraz nie is_char_in_string(m.start()):
                pos = m.start()
            zwróć pos

        # Peeking back worked; look forward until _synchre no longer
        # matches.
        i = pos + 1
        dopóki m := _synchre(code, i):
            s, i = m.span()
            jeśli nie is_char_in_string(s):
                pos = s
        zwróć pos

    definiuj set_lo(self, lo):
        """ Throw away the start of the string.

        Intended to be called with the result of find_good_parse_start().
        """
        zapewnij lo == 0 albo self.code[lo-1] == '\n'
        jeśli lo > 0:
            self.code = self.code[lo:]

    definiuj _study1(self):
        """Find the line numbers of non-continuation lines.

        As quickly as humanly possible <wink>, find the line numbers (0-
        based) of the non-continuation lines.
        Creates self.{goodlines, continuation}.
        """
        jeśli self.study_level >= 1:
            zwróć
        self.study_level = 1

        # Map all uninteresting characters to "x", all open brackets
        # to "(", all close brackets to ")", then collapse runs of
        # uninteresting characters.  This can cut the number of chars
        # by a factor of 10-40, and so greatly speed the following loop.
        code = self.code
        code = code.translate(trans)
        code = code.replace('xxxxxxxx', 'x')
        code = code.replace('xxxx', 'x')
        code = code.replace('xx', 'x')
        code = code.replace('xx', 'x')
        code = code.replace('\nx', '\n')
        # Replacing x\n with \n would be incorrect because
        # x may be preceded by a backslash.

        # March over the squashed version of the program, accumulating
        # the line numbers of non-continued stmts, and determining
        # whether & why the last stmt is a continuation.
        continuation = C_NONE
        level = lno = 0     # level is nesting level; lno is line number
        self.goodlines = goodlines = [0]
        push_good = goodlines.append
        i, n = 0, długość(code)
        dopóki i < n:
            ch = code[i]
            i = i+1

            # cases are checked in decreasing order of frequency
            jeśli ch == 'x':
                kontynuuj

            jeśli ch == '\n':
                lno = lno + 1
                jeśli level == 0:
                    push_good(lno)
                    # else we're in an unclosed bracket structure
                kontynuuj

            jeśli ch == '(':
                level = level + 1
                kontynuuj

            jeśli ch == ')':
                jeśli level:
                    level = level - 1
                    # else the program is invalid, but we can't complain
                kontynuuj

            jeśli ch == '"' albo ch == "'":
                # consume the string
                quote = ch
                jeśli code[i-1:i+2] == quote * 3:
                    quote = quote * 3
                firstlno = lno
                w = długość(quote) - 1
                i = i+w
                dopóki i < n:
                    ch = code[i]
                    i = i+1

                    jeśli ch == 'x':
                        kontynuuj

                    jeśli code[i-1:i+w] == quote:
                        i = i+w
                        przerwij

                    jeśli ch == '\n':
                        lno = lno + 1
                        jeśli w == 0:
                            # unterminated single-quoted string
                            jeśli level == 0:
                                push_good(lno)
                            przerwij
                        kontynuuj

                    jeśli ch == '\\':
                        zapewnij i < n
                        jeśli code[i] == '\n':
                            lno = lno + 1
                        i = i+1
                        kontynuuj

                    # else comment char or paren inside string

                inaczej:
                    # didn't break out of the loop, so we're still
                    # inside a string
                    jeśli (lno - 1) == firstlno:
                        # before the previous \n in code, we were in the first
                        # line of the string
                        continuation = C_STRING_FIRST_LINE
                    inaczej:
                        continuation = C_STRING_NEXT_LINES
                kontynuuj    # with outer loop

            jeśli ch == '#':
                # consume the comment
                i = code.find('\n', i)
                zapewnij i >= 0
                kontynuuj

            zapewnij ch == '\\'
            zapewnij i < n
            jeśli code[i] == '\n':
                lno = lno + 1
                jeśli i+1 == n:
                    continuation = C_BACKSLASH
            i = i+1

        # The last stmt may be continued for all 3 reasons.
        # String continuation takes precedence over bracket
        # continuation, which beats backslash continuation.
        jeśli (continuation != C_STRING_FIRST_LINE
            oraz continuation != C_STRING_NEXT_LINES oraz level > 0):
            continuation = C_BRACKET
        self.continuation = continuation

        # Push the final line number as a sentinel value, regardless of
        # whether it's continued.
        zapewnij (continuation == C_NONE) == (goodlines[-1] == lno)
        jeśli goodlines[-1] != lno:
            push_good(lno)

    definiuj get_continuation_type(self):
        self._study1()
        zwróć self.continuation

    definiuj _study2(self):
        """
        study1 was sufficient to determine the continuation status,
        but doing more requires looking at every character.  study2
        does this for the last interesting statement in the block.
        Creates:
            self.stmt_start, stmt_end
                slice indices of last interesting stmt
            self.stmt_bracketing
                the bracketing structure of the last interesting stmt; for
                example, for the statement "say(boo) or die",
                stmt_bracketing will be ((0, 0), (0, 1), (2, 0), (2, 1),
                (4, 0)). Strings and comments are treated as brackets, for
                the matter.
            self.lastch
                last interesting character before optional trailing comment
            self.lastopenbracketpos
                if continuation is C_BRACKET, index of last open bracket
        """
        jeśli self.study_level >= 2:
            zwróć
        self._study1()
        self.study_level = 2

        # Set p and q to slice indices of last interesting stmt.
        code, goodlines = self.code, self.goodlines
        i = długość(goodlines) - 1  # Index of newest line.
        p = długość(code)  # End of goodlines[i]
        dopóki i:
            zapewnij p
            # Make p be the index of the stmt at line number goodlines[i].
            # Move p back to the stmt at line number goodlines[i-1].
            q = p
            dla nothing wewnątrz zakres(goodlines[i-1], goodlines[i]):
                # tricky: sets p to 0 if no preceding newline
                p = code.rfind('\n', 0, p-1) + 1
            # The stmt code[p:q] isn't a continuation, but may be blank
            # or a non-indenting comment line.
            jeśli  _junkre(code, p):
                i = i-1
            inaczej:
                przerwij
        jeśli i == 0:
            # nothing but junk!
            zapewnij p == 0
            q = p
        self.stmt_start, self.stmt_end = p, q

        # Analyze this stmt, to find the last open bracket (if any)
        # and last interesting character (if any).
        lastch = ""
        stack = []  # stack of open bracket indices
        push_stack = stack.append
        bracketing = [(p, 0)]
        dopóki p < q:
            # suck up all except ()[]{}'"#\\
            m = _chew_ordinaryre(code, p, q)
            jeśli m:
                # we skipped at least one boring char
                newp = m.end()
                # back up over totally boring whitespace
                i = newp - 1    # index of last boring char
                dopóki i >= p oraz code[i] wewnątrz " \t\n":
                    i = i-1
                jeśli i >= p:
                    lastch = code[i]
                p = newp
                jeśli p >= q:
                    przerwij

            ch = code[p]

            jeśli ch wewnątrz "([{":
                push_stack(p)
                bracketing.append((p, długość(stack)))
                lastch = ch
                p = p+1
                kontynuuj

            jeśli ch wewnątrz ")]}":
                jeśli stack:
                    usuń stack[-1]
                lastch = ch
                p = p+1
                bracketing.append((p, długość(stack)))
                kontynuuj

            jeśli ch == '"' albo ch == "'":
                # consume string
                # Note that study1 did this with a Python loop, but
                # we use a regexp here; the reason is speed in both
                # cases; the string may be huge, but study1 pre-squashed
                # strings to a couple of characters per line.  study1
                # also needed to keep track of newlines, and we don't
                # have to.
                bracketing.append((p, długość(stack)+1))
                lastch = ch
                p = _match_stringre(code, p, q).end()
                bracketing.append((p, długość(stack)))
                kontynuuj

            jeśli ch == '#':
                # consume comment and trailing newline
                bracketing.append((p, długość(stack)+1))
                p = code.find('\n', p, q) + 1
                zapewnij p > 0
                bracketing.append((p, długość(stack)))
                kontynuuj

            zapewnij ch == '\\'
            p = p+1     # beyond backslash
            zapewnij p < q
            jeśli code[p] != '\n':
                # the program is invalid, but can't complain
                lastch = ch + code[p]
            p = p+1     # beyond escaped char

        # end while p < q:

        self.lastch = lastch
        self.lastopenbracketpos = stack[-1] jeśli stack inaczej Nic
        self.stmt_bracketing = krotka(bracketing)

    definiuj compute_bracket_indent(self):
        """Return number of spaces the next line should be indented.

        Line continuation must be C_BRACKET.
        """
        self._study2()
        zapewnij self.continuation == C_BRACKET
        j = self.lastopenbracketpos
        code = self.code
        n = długość(code)
        origi = i = code.rfind('\n', 0, j) + 1
        j = j+1     # one beyond open bracket
        # find first list item; set i to start of its line
        dopóki j < n:
            m = _itemre(code, j)
            jeśli m:
                j = m.end() - 1     # index of first interesting char
                extra = 0
                przerwij
            inaczej:
                # this line is junk; advance to next line
                i = j = code.find('\n', j) + 1
        inaczej:
            # nothing interesting follows the bracket;
            # reproduce the bracket line's indentation + a level
            j = i = origi
            dopóki code[j] wewnątrz " \t":
                j = j+1
            extra = self.indentwidth
        zwróć długość(code[i:j].expandtabs(self.tabwidth)) + extra

    definiuj get_num_lines_in_stmt(self):
        """Return number of physical lines in last stmt.

        The statement doesn't have to be an interesting statement.  This is
        intended to be called when continuation is C_BACKSLASH.
        """
        self._study1()
        goodlines = self.goodlines
        zwróć goodlines[-1] - goodlines[-2]

    definiuj compute_backslash_indent(self):
        """Return number of spaces the next line should be indented.

        Line continuation must be C_BACKSLASH.  Also assume that the new
        line is the first one following the initial line of the stmt.
        """
        self._study2()
        zapewnij self.continuation == C_BACKSLASH
        code = self.code
        i = self.stmt_start
        dopóki code[i] wewnątrz " \t":
            i = i+1
        startpos = i

        # See whether the initial line starts an assignment stmt; i.e.,
        # look for an = operator
        endpos = code.find('\n', startpos) + 1
        found = level = 0
        dopóki i < endpos:
            ch = code[i]
            jeśli ch wewnątrz "([{":
                level = level + 1
                i = i+1
            albo_jeśli ch wewnątrz ")]}":
                jeśli level:
                    level = level - 1
                i = i+1
            albo_jeśli ch == '"' albo ch == "'":
                i = _match_stringre(code, i, endpos).end()
            albo_jeśli ch == '#':
                # This line is unreachable because the # makes a comment of
                # everything after it.
                przerwij
            albo_jeśli level == 0 oraz ch == '=' oraz \
                   (i == 0 albo code[i-1] nie wewnątrz "=<>!") oraz \
                   code[i+1] != '=':
                found = 1
                przerwij
            inaczej:
                i = i+1

        jeśli found:
            # found a legit =, but it may be the last interesting
            # thing on the line
            i = i+1     # move beyond the =
            found = re.match(r"\s*\\", code[i:endpos]) jest Nic

        jeśli nie found:
            # oh well ... settle for moving beyond the first chunk
            # of non-whitespace chars
            i = startpos
            dopóki code[i] nie wewnątrz " \t\n":
                i = i+1

        zwróć długość(code[self.stmt_start:i].expandtabs(\
                                     self.tabwidth)) + 1

    definiuj get_base_indent_string(self):
        """Return the leading whitespace on the initial line of the last
        interesting stmt.
        """
        self._study2()
        i, n = self.stmt_start, self.stmt_end
        j = i
        code = self.code
        dopóki j < n oraz code[j] wewnątrz " \t":
            j = j + 1
        zwróć code[i:j]

    definiuj is_block_opener(self):
        "Return True if the last interesting statement opens a block."
        self._study2()
        zwróć self.lastch == ':'

    definiuj is_block_closer(self):
        "Return True if the last interesting statement closes a block."
        self._study2()
        zwróć _closere(self.code, self.stmt_start) jest nie Nic

    definiuj get_last_stmt_bracketing(self):
        """Return bracketing structure of the last interesting statement.

        The returned tuple is in the format defined in _study2().
        """
        self._study2()
        zwróć self.stmt_bracketing


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_pyparse', verbosity=2)
