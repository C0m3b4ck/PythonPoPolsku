# Copyright (C) 2002 Python Software Foundation
# Author: Ben Gertzfield, Barry Warsaw
# Contact: email-sig@python.org

"""Header encoding and decoding functionality."""

__all__ = [
    'Header',
    'decode_header',
    'make_header',
    ]

importuj re
importuj binascii

importuj email.quoprimime
importuj email.base64mime

od email.errors importuj HeaderParseError
od email importuj charset jako _charset
Charset = _charset.Charset

NL = '\n'
SPACE = ' '
BSPACE = b' '
SPACE8 = ' ' * 8
EMPTYSTRING = ''
MAXLINELEN = 78
FWS = ' \t'

USASCII = Charset('us-ascii')
UTF8 = Charset('utf-8')

# Match encoded-word strings in the form =?charset?q?Hello_World?=
ecre = re.compile(r'''
  =\?                   # literal =?
  (?P<charset>[^?]*?)   # non-greedy up to the next ? is the charset
  \?                    # literal ?
  (?P<encoding>[qQbB])  # either a "q" or a "b", case insensitive
  \?                    # literal ?
  (?P<encoded>.*?)      # non-greedy up to the next ?= is the encoded string
  \?=                   # literal ?=
  ''', re.VERBOSE | re.MULTILINE)

# Field name regexp, including trailing colon, but not separating whitespace,
# according to RFC 2822.  Character range is from tilde to exclamation mark.
# For use with .match()
fcre = re.compile(r'[\041-\176]+:$')

# Find a header embedded in a putative header value.  Used to check for
# header injection attack.
_embedded_header = re.compile(r'\n[^ \t]+:')


# Helpers
_max_append = email.quoprimime._max_append


definiuj decode_header(header):
    """Decode a message header value without converting charset.

    For historical reasons, this function may return either:

    1. A list of length 1 containing a pair (str, None).
    2. A list of (bytes, charset) pairs containing each of the decoded
       parts of the header.  Charset is None for non-encoded parts of the header,
       otherwise a lower-case string containing the name of the character set
       specified in the encoded string.

    header may be a string that may or may not contain RFC2047 encoded words,
    or it may be a Header object.

    An email.errors.HeaderParseError may be raised when certain decoding error
    occurs (e.g. a base64 decoding exception).

    This function exists for backwards compatibility only. For new code, we
    recommend using email.headerregistry.HeaderRegistry instead.
    """
    # If it is a Header object, we can just return the encoded chunks.
    jeśli ma_atrybut(header, '_chunks'):
        zwróć [(_charset._encode(string, tekst(charset)), tekst(charset))
                    dla string, charset wewnątrz header._chunks]
    # If no encoding, just return the header with no charset.
    jeśli nie ecre.search(header):
        zwróć [(header, Nic)]
    # First step is to parse all the encoded parts into triplets of the form
    # (encoded_string, encoding, charset).  For unencoded strings, the last
    # two parts will be None.
    words = []
    dla line wewnątrz header.splitlines():
        parts = ecre.split(line)
        first = Prawda
        dopóki parts:
            unencoded = parts.pop(0)
            jeśli first:
                unencoded = unencoded.lstrip()
                first = Fałsz
            jeśli unencoded:
                words.append((unencoded, Nic, Nic))
            jeśli parts:
                charset = parts.pop(0).lower()
                encoding = parts.pop(0).lower()
                encoded = parts.pop(0)
                words.append((encoded, encoding, charset))
    # Now loop over words and remove words that consist of whitespace
    # between two encoded strings.
    droplist = []
    dla n, w wewnątrz wylicz(words):
        jeśli n>1 oraz w[1] oraz words[n-2][1] oraz words[n-1][0].isspace():
            droplist.append(n-1)
    dla d wewnątrz odwróć(droplist):
        usuń words[d]

    # The next step is to decode each encoded word by applying the reverse
    # base64 or quopri transformation.  decoded_words is now a list of the
    # form (decoded_word, charset).
    decoded_words = []
    dla encoded_string, encoding, charset wewnątrz words:
        jeśli encoding jest Nic:
            # This is an unencoded word.
            decoded_words.append((encoded_string, charset))
        albo_jeśli encoding == 'q':
            word = email.quoprimime.header_decode(encoded_string)
            decoded_words.append((word, charset))
        albo_jeśli encoding == 'b':
            paderr = długość(encoded_string) % 4   # Postel's law: add missing padding
            jeśli paderr:
                encoded_string += '==='[:4 - paderr]
            spróbuj:
                word = email.base64mime.decode(encoded_string)
            wyjąwszy binascii.Error:
                podnieś HeaderParseError('Błąd dekodowania Base64')
            inaczej:
                decoded_words.append((word, charset))
        inaczej:
            podnieś BłądWarunku('Nieoczekiwane kodowanie: ' + encoding)
    # Now convert all words to bytes and collapse consecutive runs of
    # similarly encoded words.
    collapsed = []
    last_word = last_charset = Nic
    dla word, charset wewnątrz decoded_words:
        jeśli jest_instancją(word, tekst):
            word = bajty(word, 'raw-unicode-escape')
        jeśli last_word jest Nic:
            last_word = word
            last_charset = charset
        albo_jeśli charset != last_charset:
            collapsed.append((last_word, last_charset))
            last_word = word
            last_charset = charset
        albo_jeśli last_charset jest Nic:
            last_word += BSPACE + word
        inaczej:
            last_word += word
    collapsed.append((last_word, last_charset))
    zwróć collapsed


definiuj make_header(decoded_seq, maxlinelen=Nic, header_name=Nic,
                continuation_ws=' '):
    """Create a Header from a sequence of pairs as returned by decode_header()

    decode_header() takes a header value string and returns a sequence of
    pairs of the format (decoded_string, charset) where charset is the string
    name of the character set.

    This function takes one of those sequence of pairs and returns a Header
    instance.  Optional maxlinelen, header_name, and continuation_ws are as in
    the Header constructor.

    This function exists for backwards compatibility only, and is not
    recommended for use in new code.
    """
    h = Header(maxlinelen=maxlinelen, header_name=header_name,
               continuation_ws=continuation_ws)
    dla s, charset wewnątrz decoded_seq:
        # None means us-ascii but we can simply pass it on to h.append()
        jeśli charset jest nie Nic oraz nie jest_instancją(charset, Charset):
            charset = Charset(charset)
        h.append(s, charset)
    zwróć h


klasa Header:
    definiuj __init__(self, s=Nic, charset=Nic,
                 maxlinelen=Nic, header_name=Nic,
                 continuation_ws=' ', errors='strict'):
        """Create a MIME-compliant header that can contain many character sets.

        Optional s is the initial header value.  If None, the initial header
        value is not set.  You can later append to the header with .append()
        method calls.  s may be a byte string or a string, but see the
        .append() documentation for semantics.

        Optional charset serves two purposes: it has the same meaning as the
        charset argument to the .append() method.  It also sets the default
        character set for all subsequent .append() calls that omit the charset
        argument.  If charset is not provided in the constructor, the us-ascii
        charset is used both as s's initial charset and as the default for
        subsequent .append() calls.

        The maximum line length can be specified explicitly via maxlinelen. For
        splitting the first line to a shorter value (to account for the field
        header which isn't included in s, e.g. 'Subject') pass in the name of
        the field in header_name.  The default maxlinelen is 78 as recommended
        by RFC 2822.

        continuation_ws must be RFC 2822 compliant folding whitespace (usually
        either a space or a hard tab) which will be prepended to continuation
        lines.

        errors is passed through to the .append() call.
        """
        jeśli charset jest Nic:
            charset = USASCII
        albo_jeśli nie jest_instancją(charset, Charset):
            charset = Charset(charset)
        self._charset = charset
        self._continuation_ws = continuation_ws
        self._chunks = []
        jeśli s jest nie Nic:
            self.append(s, charset, errors)
        jeśli maxlinelen jest Nic:
            maxlinelen = MAXLINELEN
        self._maxlinelen = maxlinelen
        jeśli header_name jest Nic:
            self._headerlen = 0
        inaczej:
            # Take the separating colon and space into account.
            self._headerlen = długość(header_name) + 2

    definiuj __str__(self):
        """Return the string value of the header."""
        self._normalize()
        uchunks = []
        lastcs = Nic
        lastspace = Nic
        dla string, charset wewnątrz self._chunks:
            # We must preserve spaces between encoded and non-encoded word
            # boundaries, which means for us we need to add a space when we go
            # from a charset to None/us-ascii, or from None/us-ascii to a
            # charset.  Only do this for the second and subsequent chunks.
            # Don't add a space if the None/us-ascii string already has
            # a space (trailing or leading depending on transition)
            nextcs = charset
            jeśli nextcs == _charset.UNKNOWN8BIT:
                original_bytes = string.encode('ascii', 'surrogateescape')
                string = original_bytes.decode('ascii', 'replace')
            jeśli uchunks:
                hasspace = string oraz self._nonctext(string[0])
                jeśli lastcs nie wewnątrz (Nic, 'us-ascii'):
                    jeśli nextcs wewnątrz (Nic, 'us-ascii') oraz nie hasspace:
                        uchunks.append(SPACE)
                        nextcs = Nic
                albo_jeśli nextcs nie wewnątrz (Nic, 'us-ascii') oraz nie lastspace:
                    uchunks.append(SPACE)
            lastspace = string oraz self._nonctext(string[-1])
            lastcs = nextcs
            uchunks.append(string)
        zwróć EMPTYSTRING.join(uchunks)

    # Rich comparison operators for equality only.  BAW: does it make sense to
    # have or explicitly disable <, <=, >, >= operators?
    definiuj __eq__(self, other):
        # other may be a Header or a string.  Both are fine so coerce
        # ourselves to a str (of the unencoded header value), swap the
        # args and do another comparison.
        zwróć other == tekst(self)

    definiuj append(self, s, charset=Nic, errors='strict'):
        """Append a string to the MIME header.

        Optional charset, if given, should be a Charset instance or the name
        of a character set (which will be converted to a Charset instance).  A
        value of None (the default) means that the charset given in the
        constructor is used.

        s may be a byte string or a string.  If it is a byte string
        (i.e. isinstance(s, str) is false), then charset is the encoding of
        that byte string, and a UnicodeError will be raised if the string
        cannot be decoded with that charset.  If s is a string, then
        charset is a hint specifying the character set of the characters in
        the string.  In either case, when producing an RFC 2822 compliant
        header using RFC 2047 rules, the string will be encoded using the
        output codec of the charset.  If the string cannot be encoded to the
        output codec, a UnicodeError will be raised.

        Optional 'errors' is passed as the errors argument to the decode
        call if s is a byte string.
        """
        jeśli charset jest Nic:
            charset = self._charset
        albo_jeśli nie jest_instancją(charset, Charset):
            charset = Charset(charset)
        jeśli nie jest_instancją(s, tekst):
            input_charset = charset.input_codec albo 'us-ascii'
            jeśli input_charset == _charset.UNKNOWN8BIT:
                s = s.decode('us-ascii', 'surrogateescape')
            inaczej:
                s = s.decode(input_charset, errors)
        # Ensure that the bytes we're storing can be decoded to the output
        # character set, otherwise an early error is raised.
        output_charset = charset.output_codec albo 'us-ascii'
        jeśli output_charset != _charset.UNKNOWN8BIT:
            spróbuj:
                s.encode(output_charset, errors)
            wyjąwszy BłądKodowaniaUnicode:
                jeśli output_charset!='us-ascii':
                    podnieś
                charset = UTF8
        self._chunks.append((s, charset))

    definiuj _nonctext(self, s):
        """True if string s is not a ctext character of RFC822.
        """
        zwróć s.isspace() albo s wewnątrz ('(', ')', '\\')

    definiuj encode(self, splitchars=';, \t', maxlinelen=Nic, linesep='\n'):
        r"""Encode a message header into an RFC-compliant format.

        There are many issues involved in converting a given string for use in
        an email header.  Only certain character sets are readable in most
        email clients, and as header strings can only contain a subset of
        7-bit ASCII, care must be taken to properly convert and encode (with
        Base64 or quoted-printable) header strings.  In addition, there is a
        75-character length limit on any given encoded header field, so
        line-wrapping must be performed, even with double-byte character sets.

        Optional maxlinelen specifies the maximum length of each generated
        line, exclusive of the linesep string.  Individual lines may be longer
        than maxlinelen if a folding point cannot be found.  The first line
        will be shorter by the length of the header name plus ": " if a header
        name was specified at Header construction time.  The default value for
        maxlinelen is determined at header construction time.

        Optional splitchars is a string containing characters which should be
        given extra weight by the splitting algorithm during normal header
        wrapping.  This is in very rough support of RFC 2822's 'higher level
        syntactic breaks':  split points preceded by a splitchar are preferred
        during line splitting, with the characters preferred in the order in
        which they appear in the string.  Space and tab may be included in the
        string to indicate whether preference should be given to one over the
        other as a split point when other split chars do not appear in the line
        being split.  Splitchars does not affect RFC 2047 encoded lines.

        Optional linesep is a string to be used to separate the lines of
        the value.  The default value is the most useful for typical
        Python applications, but it can be set to \r\n to produce RFC-compliant
        line separators when needed.
        """
        self._normalize()
        jeśli maxlinelen jest Nic:
            maxlinelen = self._maxlinelen
        # A maxlinelen of 0 means don't wrap.  For all practical purposes,
        # choosing a huge number here accomplishes that and makes the
        # _ValueFormatter algorithm much simpler.
        jeśli maxlinelen == 0:
            maxlinelen = 1000000
        formatter = _ValueFormatter(self._headerlen, maxlinelen,
                                    self._continuation_ws, splitchars)
        lastcs = Nic
        hasspace = lastspace = Nic
        dla string, charset wewnątrz self._chunks:
            jeśli hasspace jest nie Nic:
                hasspace = string oraz self._nonctext(string[0])
                jeśli lastcs nie wewnątrz (Nic, 'us-ascii'):
                    jeśli nie hasspace albo charset nie wewnątrz (Nic, 'us-ascii'):
                        formatter.add_transition()
                albo_jeśli charset nie wewnątrz (Nic, 'us-ascii') oraz nie lastspace:
                    formatter.add_transition()
            lastspace = string oraz self._nonctext(string[-1])
            lastcs = charset
            hasspace = Fałsz
            lines = string.splitlines()
            jeśli lines:
                formatter.feed('', lines[0], charset)
            inaczej:
                formatter.feed('', '', charset)
            dla line wewnątrz lines[1:]:
                formatter.newline()
                jeśli charset.header_encoding jest nie Nic:
                    formatter.feed(self._continuation_ws, ' ' + line.lstrip(),
                                   charset)
                inaczej:
                    sline = line.lstrip()
                    fws = line[:długość(line)-długość(sline)]
                    formatter.feed(fws, sline, charset)
            jeśli długość(lines) > 1:
                formatter.newline()
        jeśli self._chunks:
            formatter.add_transition()
        value = formatter._str(linesep)
        jeśli _embedded_header.search(value):
            podnieś HeaderParseError("wartość nagłówka wydaje się zawierać osadzony nagłówek: {!r}".format(value))
        zwróć value

    definiuj _normalize(self):
        # Step 1: Normalize the chunks so that all runs of identical charsets
        # get collapsed into a single string.
        chunks = []
        last_charset = Nic
        last_chunk = []
        dla string, charset wewnątrz self._chunks:
            jeśli charset == last_charset:
                last_chunk.append(string)
            inaczej:
                jeśli last_charset jest nie Nic:
                    chunks.append((SPACE.join(last_chunk), last_charset))
                last_chunk = [string]
                last_charset = charset
        jeśli last_chunk:
            chunks.append((SPACE.join(last_chunk), last_charset))
        self._chunks = chunks


klasa _ValueFormatter:
    definiuj __init__(self, headerlen, maxlen, continuation_ws, splitchars):
        self._maxlen = maxlen
        self._continuation_ws = continuation_ws
        self._continuation_ws_len = długość(continuation_ws)
        self._splitchars = splitchars
        self._lines = []
        self._current_line = _Accumulator(headerlen)

    definiuj _str(self, linesep):
        self.newline()
        zwróć linesep.join(self._lines)

    definiuj __str__(self):
        zwróć self._str(NL)

    definiuj newline(self):
        end_of_line = self._current_line.pop()
        jeśli end_of_line != (' ', ''):
            self._current_line.push(*end_of_line)
        jeśli długość(self._current_line) > 0:
            jeśli self._current_line.is_onlyws() oraz self._lines:
                self._lines[-1] += tekst(self._current_line)
            inaczej:
                self._lines.append(tekst(self._current_line))
        self._current_line.reset()

    definiuj add_transition(self):
        self._current_line.push(' ', '')

    definiuj feed(self, fws, string, charset):
        # If the charset has no header encoding (i.e. it is an ASCII encoding)
        # then we must split the header at the "highest level syntactic break"
        # possible. Note that we don't have a lot of smarts about field
        # syntax; we just try to break on semi-colons, then commas, then
        # whitespace.  Eventually, this should be pluggable.
        jeśli charset.header_encoding jest Nic:
            self._ascii_split(fws, string, self._splitchars)
            zwróć
        # Otherwise, we're doing either a Base64 or a quoted-printable
        # encoding which means we don't need to split the line on syntactic
        # breaks.  We can basically just find enough characters to fit on the
        # current line, minus the RFC 2047 chrome.  What makes this trickier
        # though is that we have to split at octet boundaries, not character
        # boundaries but it's only safe to split at character boundaries so at
        # best we can only get close.
        encoded_lines = charset.header_encode_lines(string, self._maxlengths())
        # The first element extends the current line, but if it's None then
        # nothing more fit on the current line so start a new line.
        spróbuj:
            first_line = encoded_lines.pop(0)
        wyjąwszy BłądIndeksu:
            # There are no encoded lines, so we're done.
            zwróć
        jeśli first_line jest nie Nic:
            self._append_chunk(fws, first_line)
        spróbuj:
            last_line = encoded_lines.pop()
        wyjąwszy BłądIndeksu:
            # There was only one line.
            zwróć
        self.newline()
        self._current_line.push(self._continuation_ws, last_line)
        # Everything else are full lines in themselves.
        dla line wewnątrz encoded_lines:
            self._lines.append(self._continuation_ws + line)

    definiuj _maxlengths(self):
        # The first line's length.
        wydaj self._maxlen - długość(self._current_line)
        dopóki Prawda:
            wydaj self._maxlen - self._continuation_ws_len

    definiuj _ascii_split(self, fws, string, splitchars):
        # The RFC 2822 header folding algorithm is simple in principle but
        # complex in practice.  Lines may be folded any place where "folding
        # white space" appears by inserting a linesep character in front of the
        # FWS.  The complication is that not all spaces or tabs qualify as FWS,
        # and we are also supposed to prefer to break at "higher level
        # syntactic breaks".  We can't do either of these without intimate
        # knowledge of the structure of structured headers, which we don't have
        # here.  So the best we can do here is prefer to break at the specified
        # splitchars, and hope that we don't choose any spaces or tabs that
        # aren't legal FWS.  (This is at least better than the old algorithm,
        # where we would sometimes *introduce* FWS after a splitchar, or the
        # algorithm before that, where we would turn all white space runs into
        # single spaces or tabs.)
        parts = re.split("(["+FWS+"]+)", fws+string)
        jeśli parts[0]:
            parts[:0] = ['']
        inaczej:
            parts.pop(0)
        dla fws, part wewnątrz spakuj(*[iterator(parts)]*2):
            self._append_chunk(fws, part)

    definiuj _append_chunk(self, fws, string):
        self._current_line.push(fws, string)
        jeśli długość(self._current_line) > self._maxlen:
            # Find the best split point, working backward from the end.
            # There might be none, on a long first line.
            dla ch wewnątrz self._splitchars:
                dla i wewnątrz zakres(self._current_line.part_count()-1, 0, -1):
                    jeśli ch.isspace():
                        fws = self._current_line[i][0]
                        jeśli fws oraz fws[0]==ch:
                            przerwij
                    prevpart = self._current_line[i-1][1]
                    jeśli prevpart oraz prevpart[-1]==ch:
                        przerwij
                inaczej:
                    kontynuuj
                przerwij
            inaczej:
                fws, part = self._current_line.pop()
                jeśli self._current_line._initial_size > 0:
                    # There will be a header, so leave it on a line by itself.
                    self.newline()
                    jeśli nie fws:
                        # We don't use continuation_ws here because the whitespace
                        # after a header should always be a space.
                        fws = ' '
                self._current_line.push(fws, part)
                zwróć
            remainder = self._current_line.pop_from(i)
            self._lines.append(tekst(self._current_line))
            self._current_line.reset(remainder)


klasa _Accumulator(lista):

    definiuj __init__(self, initial_size=0):
        self._initial_size = initial_size
        nadklasa().__init__()

    definiuj push(self, fws, string):
        self.append((fws, string))

    definiuj pop_from(self, i=0):
        popped = self[i:]
        self[i:] = []
        zwróć popped

    definiuj pop(self):
        jeśli self.part_count()==0:
            zwróć ('', '')
        zwróć nadklasa().pop()

    definiuj __len__(self):
        zwróć suma((długość(fws)+długość(part) dla fws, part wewnątrz self),
                   self._initial_size)

    definiuj __str__(self):
        zwróć EMPTYSTRING.join((EMPTYSTRING.join((fws, part))
                                dla fws, part wewnątrz self))

    definiuj reset(self, startval=Nic):
        jeśli startval jest Nic:
            startval = []
        self[:] = startval
        self._initial_size = 0

    definiuj is_onlyws(self):
        zwróć self._initial_size==0 oraz (nie self albo tekst(self).isspace())

    definiuj part_count(self):
        zwróć nadklasa().__len__()
