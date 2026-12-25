"""The Tab Nanny despises ambiguous indentation.  She knows no mercy.

tabnanny -- Detection of ambiguous indentation

For the time being this module is intended to be called as a script.
However it is possible to import it into an IDE and use the function
check() described below.

Warning: The API provided by this module is likely to change in future
releases; such changes may not be backward compatible.
"""

# Released to the public domain, by Tim Peters, 15 April 1998.

# XXX Note: this is now a standard library module.
# XXX The API needs to undergo changes however; the current code is too
# XXX script-like.  This will be addressed later.

importuj os
importuj sys
importuj tokenize

__all__ = ["check", "NannyNag", "process_tokens"]

verbose = 0
filename_only = 0

definiuj errprint(*args):
    sep = ""
    dla arg wewnątrz args:
        sys.stderr.write(sep + tekst(arg))
        sep = " "
    sys.stderr.write("\n")
    sys.exit(1)

definiuj main():
    importuj getopt

    globalnie verbose, filename_only
    spróbuj:
        opts, args = getopt.getopt(sys.argv[1:], "qv")
    wyjąwszy getopt.error jako msg:
        errprint(msg)
    dla o, a wewnątrz opts:
        jeśli o == '-q':
            filename_only = filename_only + 1
        jeśli o == '-v':
            verbose = verbose + 1
    jeśli nie args:
        errprint(f"Usage: {sys.executable} -m tabnanny [-v] file_or_directory ...")
    dla arg wewnątrz args:
        check(arg)

klasa NannyNag(Wyjątek):
    """
    Raised by process_tokens() if detecting an ambiguous indent.
    Captured and handled in check().
    """
    definiuj __init__(self, lineno, msg, line):
        self.lineno, self.msg, self.line = lineno, msg, line
    definiuj get_lineno(self):
        zwróć self.lineno
    definiuj get_msg(self):
        zwróć self.msg
    definiuj get_line(self):
        zwróć self.line

definiuj check(file):
    """check(file_or_dir)

    If file_or_dir is a directory and not a symbolic link, then recursively
    descend the directory tree named by file_or_dir, checking all .py files
    along the way. If file_or_dir is an ordinary Python source file, it is
    checked for whitespace related problems. The diagnostic messages are
    written to standard output using the print statement.
    """

    jeśli os.path.isdir(file) oraz nie os.path.islink(file):
        jeśli verbose:
            wyświetl("%r: listing directory" % (file,))
        names = os.listdir(file)
        dla name wewnątrz names:
            fullname = os.path.join(file, name)
            jeśli (os.path.isdir(fullname) oraz
                nie os.path.islink(fullname) albo
                os.path.normcase(name[-3:]) == ".py"):
                check(fullname)
        zwróć

    spróbuj:
        f = tokenize.open(file)
    wyjąwszy BłądSystemuOperacyjnego jako msg:
        errprint("%r: I/O Error: %s" % (file, msg))
        zwróć

    jeśli verbose > 1:
        wyświetl("checking %r ..." % file)

    spróbuj:
        process_tokens(tokenize.generate_tokens(f.readline))

    wyjąwszy tokenize.TokenError jako msg:
        errprint("%r: Token Error: %s" % (file, msg))
        zwróć

    wyjąwszy BłądWcięcia jako msg:
        errprint("%r: Indentation Error: %s" % (file, msg))
        zwróć

    wyjąwszy BłądSkładni jako msg:
        errprint("%r: Syntax Error: %s" % (file, msg))
        zwróć

    wyjąwszy NannyNag jako nag:
        badline = nag.get_lineno()
        line = nag.get_line()
        jeśli verbose:
            wyświetl("%r: *** Line %d: trouble in tab city! ***" % (file, badline))
            wyświetl("offending line: %r" % (line,))
            wyświetl(nag.get_msg())
        inaczej:
            jeśli ' ' wewnątrz file: file = '"' + file + '"'
            jeśli filename_only: wyświetl(file)
            inaczej: wyświetl(file, badline, reprezentacja(line))
        zwróć

    w_końcu:
        f.close()

    jeśli verbose:
        wyświetl("%r: Clean bill of health." % (file,))

klasa Whitespace:
    # the characters used for space and tab
    S, T = ' \t'

    # members:
    #   raw
    #       the original string
    #   n
    #       the number of leading whitespace characters in raw
    #   nt
    #       the number of tabs in raw[:n]
    #   norm
    #       the normal form as a pair (count, trailing), where:
    #       count
    #           a tuple such that raw[:n] contains count[i]
    #           instances of S * i + T
    #       trailing
    #           the number of trailing spaces in raw[:n]
    #       It's A Theorem that m.indent_level(t) ==
    #       n.indent_level(t) for all t >= 1 iff m.norm == n.norm.
    #   is_simple
    #       true iff raw[:n] is of the form (T*)(S*)

    definiuj __init__(self, ws):
        self.raw  = ws
        S, T = Whitespace.S, Whitespace.T
        count = []
        b = n = nt = 0
        dla ch wewnątrz self.raw:
            jeśli ch == S:
                n = n + 1
                b = b + 1
            albo_jeśli ch == T:
                n = n + 1
                nt = nt + 1
                jeśli b >= długość(count):
                    count = count + [0] * (b - długość(count) + 1)
                count[b] = count[b] + 1
                b = 0
            inaczej:
                przerwij
        self.n    = n
        self.nt   = nt
        self.norm = krotka(count), b
        self.is_simple = długość(count) <= 1

    # return length of longest contiguous run of spaces (whether or not
    # preceding a tab)
    definiuj longest_run_of_spaces(self):
        count, trailing = self.norm
        zwróć maksimum(długość(count)-1, trailing)

    definiuj indent_level(self, tabsize):
        # count, il = self.norm
        # for i in range(len(count)):
        #    if count[i]:
        #        il = il + (i//tabsize + 1)*tabsize * count[i]
        # return il

        # quicker:
        # il = trailing + sum (i//ts + 1)*ts*count[i] =
        # trailing + ts * sum (i//ts + 1)*count[i] =
        # trailing + ts * sum i//ts*count[i] + count[i] =
        # trailing + ts * [(sum i//ts*count[i]) + (sum count[i])] =
        # trailing + ts * [(sum i//ts*count[i]) + num_tabs]
        # and note that i//ts*count[i] is 0 when i < ts

        count, trailing = self.norm
        il = 0
        dla i wewnątrz zakres(tabsize, długość(count)):
            il = il + i//tabsize * count[i]
        zwróć trailing + tabsize * (il + self.nt)

    # return true iff self.indent_level(t) == other.indent_level(t)
    # for all t >= 1
    definiuj equal(self, other):
        zwróć self.norm == other.norm

    # return a list of tuples (ts, i1, i2) such that
    # i1 == self.indent_level(ts) != other.indent_level(ts) == i2.
    # Intended to be used after not self.equal(other) is known, in which
    # case it will return at least one witnessing tab size.
    definiuj not_equal_witness(self, other):
        n = maksimum(self.longest_run_of_spaces(),
                other.longest_run_of_spaces()) + 1
        a = []
        dla ts wewnątrz zakres(1, n+1):
            jeśli self.indent_level(ts) != other.indent_level(ts):
                a.append( (ts,
                           self.indent_level(ts),
                           other.indent_level(ts)) )
        zwróć a

    # Return True iff self.indent_level(t) < other.indent_level(t)
    # for all t >= 1.
    # The algorithm is due to Vincent Broman.
    # Easy to prove it's correct.
    # XXXpost that.
    # Trivial to prove n is sharp (consider T vs ST).
    # Unknown whether there's a faster general way.  I suspected so at
    # first, but no longer.
    # For the special (but common!) case where M and N are both of the
    # form (T*)(S*), M.less(N) iff M.len() < N.len() and
    # M.num_tabs() <= N.num_tabs(). Proof is easy but kinda long-winded.
    # XXXwrite that up.
    # Note that M is of the form (T*)(S*) iff len(M.norm[0]) <= 1.
    definiuj less(self, other):
        jeśli self.n >= other.n:
            zwróć Fałsz
        jeśli self.is_simple oraz other.is_simple:
            zwróć self.nt <= other.nt
        n = maksimum(self.longest_run_of_spaces(),
                other.longest_run_of_spaces()) + 1
        # the self.n >= other.n test already did it for ts=1
        dla ts wewnątrz zakres(2, n+1):
            jeśli self.indent_level(ts) >= other.indent_level(ts):
                zwróć Fałsz
        zwróć Prawda

    # return a list of tuples (ts, i1, i2) such that
    # i1 == self.indent_level(ts) >= other.indent_level(ts) == i2.
    # Intended to be used after not self.less(other) is known, in which
    # case it will return at least one witnessing tab size.
    definiuj not_less_witness(self, other):
        n = maksimum(self.longest_run_of_spaces(),
                other.longest_run_of_spaces()) + 1
        a = []
        dla ts wewnątrz zakres(1, n+1):
            jeśli self.indent_level(ts) >= other.indent_level(ts):
                a.append( (ts,
                           self.indent_level(ts),
                           other.indent_level(ts)) )
        zwróć a

definiuj format_witnesses(w):
    firsts = (tekst(tup[0]) dla tup wewnątrz w)
    prefix = "at tab size"
    jeśli długość(w) > 1:
        prefix = prefix + "s"
    zwróć prefix + " " + ', '.join(firsts)

definiuj process_tokens(tokens):
    spróbuj:
        _process_tokens(tokens)
    wyjąwszy BłądTabulacji jako e:
        podnieś NannyNag(e.lineno, e.msg, e.text)

definiuj _process_tokens(tokens):
    INDENT = tokenize.INDENT
    DEDENT = tokenize.DEDENT
    NEWLINE = tokenize.NEWLINE
    JUNK = tokenize.COMMENT, tokenize.NL
    indents = [Whitespace("")]
    check_equal = 0

    dla (type, token, start, end, line) wewnątrz tokens:
        jeśli type == NEWLINE:
            # a program statement, or ENDMARKER, will eventually follow,
            # after some (possibly empty) run of tokens of the form
            #     (NL | COMMENT)* (INDENT | DEDENT+)?
            # If an INDENT appears, setting check_equal is wrong, and will
            # be undone when we see the INDENT.
            check_equal = 1

        albo_jeśli type == INDENT:
            check_equal = 0
            thisguy = Whitespace(token)
            jeśli nie indents[-1].less(thisguy):
                witness = indents[-1].not_less_witness(thisguy)
                msg = "wcięcie nie większe, np. " + format_witnesses(witness)
                podnieś NannyNag(start[0], msg, line)
            indents.append(thisguy)

        albo_jeśli type == DEDENT:
            # there's nothing we need to check here!  what's important is
            # that when the run of DEDENTs ends, the indentation of the
            # program statement (or ENDMARKER) that triggered the run is
            # equal to what's left at the top of the indents stack

            # Ouch!  This assert triggers if the last line of the source
            # is indented *and* lacks a newline -- then DEDENTs pop out
            # of thin air.
            # assert check_equal  # else no earlier NEWLINE, or an earlier INDENT
            check_equal = 1

            usuń indents[-1]

        albo_jeśli check_equal oraz type nie wewnątrz JUNK:
            # this is the first "real token" following a NEWLINE, so it
            # must be the first token of the next program statement, or an
            # ENDMARKER; the "line" argument exposes the leading whitespace
            # for this statement; in the case of ENDMARKER, line is an empty
            # string, so will properly match the empty string with which the
            # "indents" stack was seeded
            check_equal = 0
            thisguy = Whitespace(line)
            jeśli nie indents[-1].equal(thisguy):
                witness = indents[-1].not_equal_witness(thisguy)
                msg = "wcięcie nie równe, np. " + format_witnesses(witness)
                podnieś NannyNag(start[0], msg, line)


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "6"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")


jeśli __name__ == '__main__':
    main()
