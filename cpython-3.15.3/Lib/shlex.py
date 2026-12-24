"""A lexical analyzer class for simple shell-like syntaxes."""

# Module and documentation by Eric S. Raymond, 21 Dec 1998
# Input stacking and error message cleanup added by ESR, March 2000
# push_source() and pop_source() made explicit by ESR, January 2001.
# Posix compliance, split(), string arguments, and
# iterator interface by Gustavo Niemeyer, April 2003.
# changes to tokenize more like Posix shells by Vinay Sajip, July 2016.

importuj sys
od io importuj StringIO

__all__ = ["shlex", "split", "quote", "join"]

klasa shlex:
    "A lexical analyzer class for simple shell-like syntaxes."
    definiuj __init__(self, instream=Nic, infile=Nic, posix=Fałsz,
                 punctuation_chars=Fałsz):
        od collections importuj deque  # deferred import for performance

        jeśli jest_instancją(instream, tekst):
            instream = StringIO(instream)
        jeśli instream jest nie Nic:
            self.instream = instream
            self.infile = infile
        inaczej:
            self.instream = sys.stdin
            self.infile = Nic
        self.posix = posix
        jeśli posix:
            self.eof = Nic
        inaczej:
            self.eof = ''
        self.commenters = '#'
        self.wordchars = ('abcdfeghijklmnopqrstuvwxyz'
                          'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')
        jeśli self.posix:
            self.wordchars += ('ßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ'
                               'ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞ')
        self.whitespace = ' \t\r\n'
        self.whitespace_split = Fałsz
        self.quotes = '\'"'
        self.escape = '\\'
        self.escapedquotes = '"'
        self.state = ' '
        self.pushback = deque()
        self.lineno = 1
        self.debug = 0
        self.token = ''
        self.filestack = deque()
        self.source = Nic
        jeśli nie punctuation_chars:
            punctuation_chars = ''
        albo_jeśli punctuation_chars jest Prawda:
            punctuation_chars = '();<>|&'
        self._punctuation_chars = punctuation_chars
        jeśli punctuation_chars:
            # _pushback_chars is a push back queue used by lookahead logic
            self._pushback_chars = deque()
            # these chars added because allowed in file names, args, wildcards
            self.wordchars += '~-./*?='
            #remove any punctuation chars from wordchars
            t = self.wordchars.maketrans(słownik.fromkeys(punctuation_chars))
            self.wordchars = self.wordchars.translate(t)

    @właściwość
    definiuj punctuation_chars(self):
        zwróć self._punctuation_chars

    definiuj push_token(self, tok):
        "Push a token onto the stack popped by the get_token method"
        jeśli self.debug >= 1:
            wyświetl("shlex: pushing token " + reprezentacja(tok))
        self.pushback.appendleft(tok)

    definiuj push_source(self, newstream, newfile=Nic):
        "Push an input source onto the lexer's input source stack."
        jeśli jest_instancją(newstream, tekst):
            newstream = StringIO(newstream)
        self.filestack.appendleft((self.infile, self.instream, self.lineno))
        self.infile = newfile
        self.instream = newstream
        self.lineno = 1
        jeśli self.debug:
            jeśli newfile jest nie Nic:
                wyświetl('shlex: pushing to file %s' % (self.infile,))
            inaczej:
                wyświetl('shlex: pushing to stream %s' % (self.instream,))

    definiuj pop_source(self):
        "Pop the input source stack."
        self.instream.close()
        (self.infile, self.instream, self.lineno) = self.filestack.popleft()
        jeśli self.debug:
            wyświetl('shlex: popping to %s, line %d' \
                  % (self.instream, self.lineno))
        self.state = ' '

    definiuj get_token(self):
        "Get a token from the input stream (or from stack if it's nonempty)"
        jeśli self.pushback:
            tok = self.pushback.popleft()
            jeśli self.debug >= 1:
                wyświetl("shlex: popping token " + reprezentacja(tok))
            zwróć tok
        # No pushback.  Get a token.
        raw = self.read_token()
        # Handle inclusions
        jeśli self.source jest nie Nic:
            dopóki raw == self.source:
                spec = self.sourcehook(self.read_token())
                jeśli spec:
                    (newfile, newstream) = spec
                    self.push_source(newstream, newfile)
                raw = self.get_token()
        # Maybe we got EOF instead?
        dopóki raw == self.eof:
            jeśli nie self.filestack:
                zwróć self.eof
            inaczej:
                self.pop_source()
                raw = self.get_token()
        # Neither inclusion nor EOF
        jeśli self.debug >= 1:
            jeśli raw != self.eof:
                wyświetl("shlex: token=" + reprezentacja(raw))
            inaczej:
                wyświetl("shlex: token=EOF")
        zwróć raw

    definiuj read_token(self):
        quoted = Fałsz
        escapedstate = ' '
        dopóki Prawda:
            jeśli self.punctuation_chars oraz self._pushback_chars:
                nextchar = self._pushback_chars.pop()
            inaczej:
                nextchar = self.instream.read(1)
            jeśli nextchar == '\n':
                self.lineno += 1
            jeśli self.debug >= 3:
                wyświetl("shlex: in state %r I see character: %r" % (self.state,
                                                                  nextchar))
            jeśli self.state jest Nic:
                self.token = ''        # past end of file
                przerwij
            albo_jeśli self.state == ' ':
                jeśli nie nextchar:
                    self.state = Nic  # end of file
                    przerwij
                albo_jeśli nextchar wewnątrz self.whitespace:
                    jeśli self.debug >= 2:
                        wyświetl("shlex: I see whitespace in whitespace state")
                    jeśli self.token albo (self.posix oraz quoted):
                        przerwij   # emit current token
                    inaczej:
                        kontynuuj
                albo_jeśli nextchar wewnątrz self.commenters:
                    self.instream.readline()
                    self.lineno += 1
                albo_jeśli self.posix oraz nextchar wewnątrz self.escape:
                    escapedstate = 'a'
                    self.state = nextchar
                albo_jeśli nextchar wewnątrz self.wordchars:
                    self.token = nextchar
                    self.state = 'a'
                albo_jeśli nextchar wewnątrz self.punctuation_chars:
                    self.token = nextchar
                    self.state = 'c'
                albo_jeśli nextchar wewnątrz self.quotes:
                    jeśli nie self.posix:
                        self.token = nextchar
                    self.state = nextchar
                albo_jeśli self.whitespace_split:
                    self.token = nextchar
                    self.state = 'a'
                inaczej:
                    self.token = nextchar
                    jeśli self.token albo (self.posix oraz quoted):
                        przerwij   # emit current token
                    inaczej:
                        kontynuuj
            albo_jeśli self.state wewnątrz self.quotes:
                quoted = Prawda
                jeśli nie nextchar:      # end of file
                    jeśli self.debug >= 2:
                        wyświetl("shlex: I see EOF in quotes state")
                    # XXX what error should be raised here?
                    podnieś BłądWartości("Brak zamykającego cudzysłowu")
                jeśli nextchar == self.state:
                    jeśli nie self.posix:
                        self.token += nextchar
                        self.state = ' '
                        przerwij
                    inaczej:
                        self.state = 'a'
                albo_jeśli (self.posix oraz nextchar wewnątrz self.escape oraz self.state
                      wewnątrz self.escapedquotes):
                    escapedstate = self.state
                    self.state = nextchar
                inaczej:
                    self.token += nextchar
            albo_jeśli self.state wewnątrz self.escape:
                jeśli nie nextchar:      # end of file
                    jeśli self.debug >= 2:
                        wyświetl("shlex: I see EOF in escape state")
                    # XXX what error should be raised here?
                    podnieś BłądWartości("Brak znaku ucieczki")
                # In posix shells, only the quote itself or the escape
                # character may be escaped within quotes.
                jeśli (escapedstate wewnątrz self.quotes oraz
                        nextchar != self.state oraz nextchar != escapedstate):
                    self.token += self.state
                self.token += nextchar
                self.state = escapedstate
            albo_jeśli self.state wewnątrz ('a', 'c'):
                jeśli nie nextchar:
                    self.state = Nic   # end of file
                    przerwij
                albo_jeśli nextchar wewnątrz self.whitespace:
                    jeśli self.debug >= 2:
                        wyświetl("shlex: I see whitespace in word state")
                    self.state = ' '
                    jeśli self.token albo (self.posix oraz quoted):
                        przerwij   # emit current token
                    inaczej:
                        kontynuuj
                albo_jeśli nextchar wewnątrz self.commenters:
                    self.instream.readline()
                    self.lineno += 1
                    jeśli self.posix:
                        self.state = ' '
                        jeśli self.token albo (self.posix oraz quoted):
                            przerwij   # emit current token
                        inaczej:
                            kontynuuj
                albo_jeśli self.state == 'c':
                    jeśli nextchar wewnątrz self.punctuation_chars:
                        self.token += nextchar
                    inaczej:
                        jeśli nextchar nie wewnątrz self.whitespace:
                            self._pushback_chars.append(nextchar)
                        self.state = ' '
                        przerwij
                albo_jeśli self.posix oraz nextchar wewnątrz self.quotes:
                    self.state = nextchar
                albo_jeśli self.posix oraz nextchar wewnątrz self.escape:
                    escapedstate = 'a'
                    self.state = nextchar
                albo_jeśli (nextchar wewnątrz self.wordchars albo nextchar wewnątrz self.quotes
                      albo (self.whitespace_split oraz
                          nextchar nie wewnątrz self.punctuation_chars)):
                    self.token += nextchar
                inaczej:
                    jeśli self.punctuation_chars:
                        self._pushback_chars.append(nextchar)
                    inaczej:
                        self.pushback.appendleft(nextchar)
                    jeśli self.debug >= 2:
                        wyświetl("shlex: I see punctuation in word state")
                    self.state = ' '
                    jeśli self.token albo (self.posix oraz quoted):
                        przerwij   # emit current token
                    inaczej:
                        kontynuuj
        result = self.token
        self.token = ''
        jeśli self.posix oraz nie quoted oraz result == '':
            result = Nic
        jeśli self.debug > 1:
            jeśli result:
                wyświetl("shlex: raw token=" + reprezentacja(result))
            inaczej:
                wyświetl("shlex: raw token=EOF")
        zwróć result

    definiuj sourcehook(self, newfile):
        "Hook called on a filename to be sourced."
        importuj os.path
        jeśli newfile[0] == '"':
            newfile = newfile[1:-1]
        # This implements cpp-like semantics for relative-path inclusion.
        jeśli jest_instancją(self.infile, tekst) oraz nie os.path.isabs(newfile):
            newfile = os.path.join(os.path.dirname(self.infile), newfile)
        zwróć (newfile, otwórz(newfile, "r"))

    definiuj error_leader(self, infile=Nic, lineno=Nic):
        "Emit a C-compiler-like, Emacs-friendly error-message leader."
        jeśli infile jest Nic:
            infile = self.infile
        jeśli lineno jest Nic:
            lineno = self.lineno
        zwróć "\"%s\", line %d: " % (infile, lineno)

    definiuj __iter__(self):
        zwróć self

    definiuj __next__(self):
        token = self.get_token()
        jeśli token == self.eof:
            podnieś ZatrzymanieIteracji
        zwróć token

definiuj split(s, comments=Fałsz, posix=Prawda):
    """Split the string *s* using shell-like syntax."""
    jeśli s jest Nic:
        podnieś BłądWartości("argument s nie może być None")
    lex = shlex(s, posix=posix)
    lex.whitespace_split = Prawda
    jeśli nie comments:
        lex.commenters = ''
    zwróć lista(lex)


definiuj join(split_command):
    """Return a shell-escaped string from *split_command*."""
    zwróć ' '.join(quote(arg) dla arg wewnątrz split_command)


definiuj quote(s):
    """Return a shell-escaped version of the string *s*."""
    jeśli nie s:
        zwróć "''"

    jeśli nie jest_instancją(s, tekst):
        podnieś BłądTypu(f"oczekiwano obiektu tekstu, otrzymano {rodzaj(s).__name__!r}")

    # Use bytes.translate() for performance
    safe_chars = (b'%+,-./0123456789:=@'
                  b'ABCDEFGHIJKLMNOPQRSTUVWXYZ_'
                  b'abcdefghijklmnopqrstuvwxyz')
    # No quoting is needed if `s` is an ASCII string consisting only of `safe_chars`
    jeśli s.isascii() oraz nie s.encode().translate(Nic, delete=safe_chars):
        zwróć s

    # use single quotes, and put single quotes into double quotes
    # the string $'b is then quoted as '$'"'"'b'
    zwróć "'" + s.replace("'", "'\"'\"'") + "'"


definiuj _print_tokens(lexer):
    dopóki tt := lexer.get_token():
        wyświetl("Token: " + reprezentacja(tt))

jeśli __name__ == '__main__':
    jeśli długość(sys.argv) == 1:
        _print_tokens(shlex())
    inaczej:
        fn = sys.argv[1]
        przy otwórz(fn) jako f:
            _print_tokens(shlex(f, fn))
