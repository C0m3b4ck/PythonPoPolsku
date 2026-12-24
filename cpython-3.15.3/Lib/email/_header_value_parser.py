"""Header value parser implementing various email-related RFC parsing rules.

The parsing methods defined in this module implement various email related
parsing rules.  Principal among them is RFC 5322, which is the followon
to RFC 2822 and primarily a clarification of the former.  It also implements
RFC 2047 encoded word decoding.

RFC 5322 goes to considerable trouble to maintain backward compatibility with
RFC 822 in the parse phase, while cleaning up the structure on the generation
phase.  This parser supports correct RFC 5322 generation by tagging white space
as folding white space only when folding is allowed in the non-obsolete rule
sets.  Actually, the parser is even more generous when accepting input than RFC
5322 mandates, following the spirit of Postel's Law, which RFC 5322 encourages.
Where possible deviations from the standard are annotated on the 'defects'
attribute of tokens that deviate.

The general structure of the parser follows RFC 5322, and uses its terminology
where there is a direct correspondence.  Where the implementation requires a
somewhat different structure than that used by the formal grammar, new terms
that mimic the closest existing terms are used.  Thus, it really helps to have
a copy of RFC 5322 handy when studying this code.

Input to the parser is a string that has already been unfolded according to
RFC 5322 rules.  According to the RFC this unfolding is the very first step, and
this parser leaves the unfolding step to a higher level message parser, which
will have already detected the line breaks that need unfolding while
determining the beginning and end of each header.

The output of the parser is a TokenList object, which is a list subclass.  A
TokenList is a recursive data structure.  The terminal nodes of the structure
are Terminal objects, which are subclasses of str.  These do not correspond
directly to terminal objects in the formal grammar, but are instead more
practical higher level combinations of true terminals.

All TokenList and Terminal objects have a 'value' attribute, which produces the
semantically meaningful value of that part of the parse subtree.  The value of
all whitespace tokens (no matter how many sub-tokens they may contain) is a
single space, as per the RFC rules.  This includes 'CFWS', which is herein
included in the general class of whitespace tokens.  There is one exception to
the rule that whitespace tokens are collapsed into single spaces in values: in
the value of a 'bare-quoted-string' (a quoted-string with no leading or
trailing whitespace), any whitespace that appeared between the quotation marks
is preserved in the returned value.  Note that in all Terminal strings quoted
pairs are turned into their unquoted values.

All TokenList and Terminal objects also have a string value, which attempts to
be a "canonical" representation of the RFC-compliant form of the substring that
produced the parsed subtree, including minimal use of quoted pair quoting.
Whitespace runs are not collapsed.

Comment tokens also have a 'content' attribute providing the string found
between the parens (including any nested comments) with whitespace preserved.

All TokenList and Terminal objects have a 'defects' attribute which is a
possibly empty list all of the defects found while creating the token.  Defects
may appear on any token in the tree, and a composite list of all defects in the
subtree is available through the 'all_defects' attribute of any node.  (For
Terminal notes x.defects == x.all_defects.)

Each object in a parse tree is called a 'token', and each has a 'token_type'
attribute that gives the name from the RFC 5322 grammar that it represents.
Not all RFC 5322 nodes are produced, and there is one non-RFC 5322 node that
may be produced: 'ptext'.  A 'ptext' is a string of printable ascii characters.
It is returned in place of lists of (ctext/quoted-pair) and
(qtext/quoted-pair).

XXX: provide complete list of token types.
"""

importuj re
importuj sys
importuj urllib   # For urllib.parse.unquote
od string importuj hexdigits
od operator importuj itemgetter
od email importuj _encoded_words jako _ew
od email importuj errors
od email importuj utils

#
# Useful constants and functions
#

_WSP = ' \t'
WSP = zbiór(_WSP)
CFWS_LEADER = WSP | zbiór('(')
SPECIALS = zbiór(r'()<>@,:;.\"[]')
ATOM_ENDS = SPECIALS | WSP
DOT_ATOM_ENDS = ATOM_ENDS - zbiór('.')
# '.', '"', and '(' do not end phrases in order to support obs-phrase
PHRASE_ENDS = SPECIALS - zbiór('."(')
TSPECIALS = (SPECIALS | zbiór('/?=')) - zbiór('.')
TOKEN_ENDS = TSPECIALS | WSP
ASPECIALS = TSPECIALS | zbiór("*'%")
ATTRIBUTE_ENDS = ASPECIALS | WSP
EXTENDED_ATTRIBUTE_ENDS = ATTRIBUTE_ENDS - zbiór('%')
NLSET = {'\n', '\r'}
SPECIALSNL = SPECIALS | NLSET


definiuj make_quoted_pairs(value):
    """Escape dquote and backslash for use within a quoted-string."""
    zwróć tekst(value).replace('\\', '\\\\').replace('"', '\\"')


definiuj make_parenthesis_pairs(value):
    """Escape parenthesis and backslash for use within a comment."""
    zwróć tekst(value).replace('\\', '\\\\') \
        .replace('(', '\\(').replace(')', '\\)')


definiuj quote_string(value):
    escaped = make_quoted_pairs(value)
    zwróć f'"{escaped}"'


# Match a RFC 2047 word, looks like =?utf-8?q?someword?=
rfc2047_matcher = re.compile(r'''
   =\?            # literal =?
   [^?]*          # charset
   \?             # literal ?
   [qQbB]         # literal 'q' or 'b', case insensitive
   \?             # literal ?
  .*?             # encoded word
  \?=             # literal ?=
''', re.VERBOSE | re.MULTILINE)


#
# TokenList and its subclasses
#

klasa TokenList(lista):

    token_type = Nic
    syntactic_break = Prawda
    ew_combine_allowed = Prawda

    definiuj __init__(self, *args, **kw):
        nadklasa().__init__(*args, **kw)
        self.defects = []

    definiuj __str__(self):
        zwróć ''.join(tekst(x) dla x wewnątrz self)

    definiuj __repr__(self):
        zwróć '{}({})'.format(self.__class__.__name__,
                             nadklasa().__repr__())

    @właściwość
    definiuj value(self):
        zwróć ''.join(x.value dla x wewnątrz self jeśli x.value)

    @właściwość
    definiuj all_defects(self):
        zwróć suma((x.all_defects dla x wewnątrz self), self.defects)

    definiuj startswith_fws(self):
        zwróć self[0].startswith_fws()

    as_ew_allowed = Prawda

    @właściwość
    definiuj comments(self):
        comments = []
        dla token wewnątrz self:
            comments.extend(token.comments)
        zwróć comments

    definiuj contains_token_type(self, *token_types):
        jeśli self.token_type wewnątrz token_types:
            zwróć Prawda
        dla t wewnątrz self:
            jeśli t.contains_token_type(*token_types):
                zwróć Prawda
        zwróć Fałsz

    definiuj fold(self, *, policy):
        zwróć _refold_parse_tree(self, policy=policy)

    definiuj pprint(self, indent=''):
        wyświetl(self.ppstr(indent=indent))

    definiuj ppstr(self, indent=''):
        zwróć '\n'.join(self._pp(indent=indent))

    definiuj _pp(self, indent=''):
        wydaj '{}{}/{}('.format(
            indent,
            self.__class__.__name__,
            self.token_type)
        dla token wewnątrz self:
            jeśli nie ma_atrybut(token, '_pp'):
                wydaj (indent + '    !! invalid element in token '
                                        'list: {!r}'.format(token))
            inaczej:
                wydaj od token._pp(indent+'    ')
        jeśli self.defects:
            extra = ' Defects: {}'.format(self.defects)
        inaczej:
            extra = ''
        wydaj '{}){}'.format(indent, extra)


klasa WhiteSpaceTokenList(TokenList):

    @właściwość
    definiuj value(self):
        zwróć ' '

    @właściwość
    definiuj comments(self):
        zwróć [x.content dla x wewnątrz self jeśli x.token_type=='comment']


klasa UnstructuredTokenList(TokenList):
    token_type = 'unstructured'


klasa Phrase(TokenList):
    token_type = 'phrase'

klasa Word(TokenList):
    token_type = 'word'


klasa CFWSList(WhiteSpaceTokenList):
    token_type = 'cfws'


klasa Atom(TokenList):
    token_type = 'atom'


klasa Token(TokenList):
    token_type = 'token'
    encode_as_ew = Fałsz


klasa EncodedWord(TokenList):
    token_type = 'encoded-word'
    cte = Nic
    charset = Nic
    lang = Nic


klasa QuotedString(TokenList):

    token_type = 'quoted-string'

    @właściwość
    definiuj content(self):
        dla x wewnątrz self:
            jeśli x.token_type == 'bare-quoted-string':
                zwróć x.value

    @właściwość
    definiuj quoted_value(self):
        res = []
        dla x wewnątrz self:
            jeśli x.token_type == 'bare-quoted-string':
                res.append(tekst(x))
            inaczej:
                res.append(x.value)
        zwróć ''.join(res)

    @właściwość
    definiuj stripped_value(self):
        dla token wewnątrz self:
            jeśli token.token_type == 'bare-quoted-string':
                zwróć token.value


klasa BareQuotedString(QuotedString):

    token_type = 'bare-quoted-string'

    definiuj __str__(self):
        zwróć quote_string(''.join(tekst(x) dla x wewnątrz self))

    @właściwość
    definiuj value(self):
        zwróć ''.join(tekst(x) dla x wewnątrz self)


klasa Comment(WhiteSpaceTokenList):

    token_type = 'comment'

    definiuj __str__(self):
        zwróć ''.join(suma([
                            ["("],
                            [self.quote(x) dla x wewnątrz self],
                            [")"],
                            ], []))

    definiuj quote(self, value):
        jeśli value.token_type == 'comment':
            zwróć tekst(value)
        zwróć tekst(value).replace('\\', '\\\\').replace(
                                  '(', r'\(').replace(
                                  ')', r'\)')

    @właściwość
    definiuj content(self):
        zwróć ''.join(tekst(x) dla x wewnątrz self)

    @właściwość
    definiuj comments(self):
        zwróć [self.content]

klasa AddressList(TokenList):

    token_type = 'address-list'

    @właściwość
    definiuj addresses(self):
        zwróć [x dla x wewnątrz self jeśli x.token_type=='address']

    @właściwość
    definiuj mailboxes(self):
        zwróć suma((x.mailboxes
                    dla x wewnątrz self jeśli x.token_type=='address'), [])

    @właściwość
    definiuj all_mailboxes(self):
        zwróć suma((x.all_mailboxes
                    dla x wewnątrz self jeśli x.token_type=='address'), [])


klasa Address(TokenList):

    token_type = 'address'

    @właściwość
    definiuj display_name(self):
        jeśli self[0].token_type == 'group':
            zwróć self[0].display_name

    @właściwość
    definiuj mailboxes(self):
        jeśli self[0].token_type == 'mailbox':
            zwróć [self[0]]
        albo_jeśli self[0].token_type == 'invalid-mailbox':
            zwróć []
        zwróć self[0].mailboxes

    @właściwość
    definiuj all_mailboxes(self):
        jeśli self[0].token_type == 'mailbox':
            zwróć [self[0]]
        albo_jeśli self[0].token_type == 'invalid-mailbox':
            zwróć [self[0]]
        zwróć self[0].all_mailboxes

klasa MailboxList(TokenList):

    token_type = 'mailbox-list'

    @właściwość
    definiuj mailboxes(self):
        zwróć [x dla x wewnątrz self jeśli x.token_type=='mailbox']

    @właściwość
    definiuj all_mailboxes(self):
        zwróć [x dla x wewnątrz self
            jeśli x.token_type wewnątrz ('mailbox', 'invalid-mailbox')]


klasa GroupList(TokenList):

    token_type = 'group-list'

    @właściwość
    definiuj mailboxes(self):
        jeśli nie self albo self[0].token_type != 'mailbox-list':
            zwróć []
        zwróć self[0].mailboxes

    @właściwość
    definiuj all_mailboxes(self):
        jeśli nie self albo self[0].token_type != 'mailbox-list':
            zwróć []
        zwróć self[0].all_mailboxes


klasa Group(TokenList):

    token_type = "group"

    @właściwość
    definiuj mailboxes(self):
        jeśli self[2].token_type != 'group-list':
            zwróć []
        zwróć self[2].mailboxes

    @właściwość
    definiuj all_mailboxes(self):
        jeśli self[2].token_type != 'group-list':
            zwróć []
        zwróć self[2].all_mailboxes

    @właściwość
    definiuj display_name(self):
        zwróć self[0].display_name


klasa NameAddr(TokenList):

    token_type = 'name-addr'

    @właściwość
    definiuj display_name(self):
        jeśli długość(self) == 1:
            zwróć Nic
        zwróć self[0].display_name

    @właściwość
    definiuj local_part(self):
        zwróć self[-1].local_part

    @właściwość
    definiuj domain(self):
        zwróć self[-1].domain

    @właściwość
    definiuj route(self):
        zwróć self[-1].route

    @właściwość
    definiuj addr_spec(self):
        zwróć self[-1].addr_spec


klasa AngleAddr(TokenList):

    token_type = 'angle-addr'
    as_ew_allowed = Fałsz

    @właściwość
    definiuj local_part(self):
        dla x wewnątrz self:
            jeśli x.token_type == 'addr-spec':
                zwróć x.local_part

    @właściwość
    definiuj domain(self):
        dla x wewnątrz self:
            jeśli x.token_type == 'addr-spec':
                zwróć x.domain

    @właściwość
    definiuj route(self):
        dla x wewnątrz self:
            jeśli x.token_type == 'obs-route':
                zwróć x.domains

    @właściwość
    definiuj addr_spec(self):
        dla x wewnątrz self:
            jeśli x.token_type == 'addr-spec':
                jeśli x.local_part:
                    zwróć x.addr_spec
                inaczej:
                    zwróć quote_string(x.local_part) + x.addr_spec
        inaczej:
            zwróć '<>'


klasa ObsRoute(TokenList):

    token_type = 'obs-route'

    @właściwość
    definiuj domains(self):
        zwróć [x.domain dla x wewnątrz self jeśli x.token_type == 'domain']


klasa Mailbox(TokenList):

    token_type = 'mailbox'

    @właściwość
    definiuj display_name(self):
        jeśli self[0].token_type == 'name-addr':
            zwróć self[0].display_name

    @właściwość
    definiuj local_part(self):
        zwróć self[0].local_part

    @właściwość
    definiuj domain(self):
        zwróć self[0].domain

    @właściwość
    definiuj route(self):
        jeśli self[0].token_type == 'name-addr':
            zwróć self[0].route

    @właściwość
    definiuj addr_spec(self):
        zwróć self[0].addr_spec


klasa InvalidMailbox(TokenList):

    token_type = 'invalid-mailbox'

    @właściwość
    definiuj display_name(self):
        zwróć Nic

    local_part = domain = route = addr_spec = display_name


klasa Domain(TokenList):

    token_type = 'domain'
    as_ew_allowed = Fałsz

    @właściwość
    definiuj domain(self):
        zwróć ''.join(nadklasa().value.split())


klasa DotAtom(TokenList):
    token_type = 'dot-atom'


klasa DotAtomText(TokenList):
    token_type = 'dot-atom-text'
    as_ew_allowed = Prawda


klasa NoFoldLiteral(TokenList):
    token_type = 'no-fold-literal'
    as_ew_allowed = Fałsz


klasa AddrSpec(TokenList):

    token_type = 'addr-spec'
    as_ew_allowed = Fałsz

    @właściwość
    definiuj local_part(self):
        zwróć self[0].local_part

    @właściwość
    definiuj domain(self):
        jeśli długość(self) < 3:
            zwróć Nic
        zwróć self[-1].domain

    @właściwość
    definiuj value(self):
        jeśli długość(self) < 3:
            zwróć self[0].value
        zwróć self[0].value.rstrip()+self[1].value+self[2].value.lstrip()

    @właściwość
    definiuj addr_spec(self):
        nameset = zbiór(self.local_part)
        jeśli długość(nameset) > długość(nameset-DOT_ATOM_ENDS):
            lp = quote_string(self.local_part)
        inaczej:
            lp = self.local_part
        jeśli self.domain jest nie Nic:
            zwróć lp + '@' + self.domain
        zwróć lp


klasa ObsLocalPart(TokenList):

    token_type = 'obs-local-part'
    as_ew_allowed = Fałsz


klasa DisplayName(Phrase):

    token_type = 'display-name'
    ew_combine_allowed = Fałsz

    @właściwość
    definiuj display_name(self):
        res = TokenList(self)
        jeśli długość(res) == 0:
            zwróć res.value
        jeśli res[0].token_type == 'cfws':
            res.pop(0)
        inaczej:
            jeśli (jest_instancją(res[0], TokenList) oraz
                    res[0][0].token_type == 'cfws'):
                res[0] = TokenList(res[0][1:])
        jeśli res[-1].token_type == 'cfws':
            res.pop()
        inaczej:
            jeśli (jest_instancją(res[-1], TokenList) oraz
                    res[-1][-1].token_type == 'cfws'):
                res[-1] = TokenList(res[-1][:-1])
        zwróć res.value

    @właściwość
    definiuj value(self):
        quote = Fałsz
        jeśli self.defects:
            quote = Prawda
        inaczej:
            dla x wewnątrz self:
                jeśli x.token_type == 'quoted-string':
                    quote = Prawda
        jeśli długość(self) != 0 oraz quote:
            pre = post = ''
            jeśli (self[0].token_type == 'cfws' albo
                jest_instancją(self[0], TokenList) oraz
                self[0][0].token_type == 'cfws'):
                pre = ' '
            jeśli (self[-1].token_type == 'cfws' albo
                jest_instancją(self[-1], TokenList) oraz
                self[-1][-1].token_type == 'cfws'):
                post = ' '
            zwróć pre+quote_string(self.display_name)+post
        inaczej:
            zwróć nadklasa().value


klasa LocalPart(TokenList):

    token_type = 'local-part'
    as_ew_allowed = Fałsz

    @właściwość
    definiuj value(self):
        jeśli self[0].token_type == "quoted-string":
            zwróć self[0].quoted_value
        inaczej:
            zwróć self[0].value

    @właściwość
    definiuj local_part(self):
        # Strip whitespace from front, back, and around dots.
        res = [DOT]
        last = DOT
        last_is_tl = Fałsz
        dla tok wewnątrz self[0] + [DOT]:
            jeśli tok.token_type == 'cfws':
                kontynuuj
            jeśli (last_is_tl oraz tok.token_type == 'dot' oraz last oraz
                    last[-1].token_type == 'cfws'):
                res[-1] = TokenList(last[:-1])
            is_tl = jest_instancją(tok, TokenList)
            jeśli (is_tl oraz last.token_type == 'dot' oraz tok oraz
                    tok[0].token_type == 'cfws'):
                res.append(TokenList(tok[1:]))
            inaczej:
                res.append(tok)
            last = res[-1]
            last_is_tl = is_tl
        res = TokenList(res[1:-1])
        zwróć res.value


klasa DomainLiteral(TokenList):

    token_type = 'domain-literal'
    as_ew_allowed = Fałsz

    @właściwość
    definiuj domain(self):
        zwróć ''.join(nadklasa().value.split())

    @właściwość
    definiuj ip(self):
        dla x wewnątrz self:
            jeśli x.token_type == 'ptext':
                zwróć x.value


klasa MIMEVersion(TokenList):

    token_type = 'mime-version'
    major = Nic
    minor = Nic


klasa Parameter(TokenList):

    token_type = 'parameter'
    sectioned = Fałsz
    extended = Fałsz
    charset = 'us-ascii'

    @właściwość
    definiuj section_number(self):
        # Because the first token, the attribute (name) eats CFWS, the second
        # token is always the section if there is one.
        zwróć self[1].number jeśli self.sectioned inaczej 0

    @właściwość
    definiuj param_value(self):
        # This is part of the "handle quoted extended parameters" hack.
        dla token wewnątrz self:
            jeśli token.token_type == 'value':
                zwróć token.stripped_value
            jeśli token.token_type == 'quoted-string':
                dla token wewnątrz token:
                    jeśli token.token_type == 'bare-quoted-string':
                        dla token wewnątrz token:
                            jeśli token.token_type == 'value':
                                zwróć token.stripped_value
        zwróć ''


klasa InvalidParameter(Parameter):

    token_type = 'invalid-parameter'


klasa Attribute(TokenList):

    token_type = 'attribute'

    @właściwość
    definiuj stripped_value(self):
        dla token wewnątrz self:
            jeśli token.token_type.endswith('attrtext'):
                zwróć token.value

klasa Section(TokenList):

    token_type = 'section'
    number = Nic


klasa Value(TokenList):

    token_type = 'value'

    @właściwość
    definiuj stripped_value(self):
        token = self[0]
        jeśli token.token_type == 'cfws':
            token = self[1]
        jeśli token.token_type.endswith(
                ('quoted-string', 'attribute', 'extended-attribute')):
            zwróć token.stripped_value
        zwróć self.value


klasa MimeParameters(TokenList):

    token_type = 'mime-parameters'
    syntactic_break = Fałsz

    @właściwość
    definiuj params(self):
        # The RFC specifically states that the ordering of parameters is not
        # guaranteed and may be reordered by the transport layer.  So we have
        # to assume the RFC 2231 pieces can come in any order.  However, we
        # output them in the order that we first see a given name, which gives
        # us a stable __str__.
        params = {}  # Using order preserving dict from Python 3.7+
        dla token wewnątrz self:
            jeśli nie token.token_type.endswith('parameter'):
                kontynuuj
            jeśli token[0].token_type != 'attribute':
                kontynuuj
            name = token[0].value.strip()
            jeśli name nie wewnątrz params:
                params[name] = []
            params[name].append((token.section_number, token))
        dla name, parts wewnątrz params.items():
            parts = posortuj(parts, key=itemgetter(0))
            first_param = parts[0][1]
            charset = first_param.charset
            # Our arbitrary error recovery is to ignore duplicate parameters,
            # to use appearance order if there are duplicate rfc 2231 parts,
            # and to ignore gaps.  This mimics the error recovery of get_param.
            jeśli nie first_param.extended oraz długość(parts) > 1:
                jeśli parts[1][0] == 0:
                    parts[1][1].defects.append(errors.InvalidHeaderDefect(
                        'duplicate parameter name; duplicate(s) ignored'))
                    parts = parts[:1]
                # Else assume the *0* was missing...note that this is different
                # from get_param, but we registered a defect for this earlier.
            value_parts = []
            i = 0
            dla section_number, param wewnątrz parts:
                jeśli section_number != i:
                    # We could get fancier here and look for a complete
                    # duplicate extended parameter and ignore the second one
                    # seen.  But we're not doing that.  The old code didn't.
                    jeśli nie param.extended:
                        param.defects.append(errors.InvalidHeaderDefect(
                            'duplicate parameter name; duplicate ignored'))
                        kontynuuj
                    inaczej:
                        param.defects.append(errors.InvalidHeaderDefect(
                            "inconsistent RFC2231 parameter numbering"))
                i += 1
                value = param.param_value
                jeśli param.extended:
                    spróbuj:
                        value = urllib.parse.unquote_to_bytes(value)
                    wyjąwszy BłądKodowaniaUnicode:
                        # source had surrogate escaped bytes.  What we do now
                        # is a bit of an open question.  I'm not sure this is
                        # the best choice, but it is what the old algorithm did
                        value = urllib.parse.unquote(value, encoding='latin-1')
                    inaczej:
                        spróbuj:
                            # Explicitly look up the codec for warning generation, see gh-140030
                            # Can be removed in 3.17
                            importuj codecs
                            codecs.lookup(charset)
                            value = value.decode(charset, 'surrogateescape')
                        wyjąwszy (BłądWyszukiwania, BłądKodowaniaUnicode):
                            # XXX: there should really be a custom defect for
                            # unknown character set to make it easy to find,
                            # because otherwise unknown charset is a silent
                            # failure.
                            value = value.decode('us-ascii', 'surrogateescape')
                        jeśli utils._has_surrogates(value):
                            param.defects.append(errors.UndecodableBytesDefect())
                value_parts.append(value)
            value = ''.join(value_parts)
            wydaj name, value

    definiuj __str__(self):
        params = []
        dla name, value wewnątrz self.params:
            jeśli value:
                params.append('{}={}'.format(name, quote_string(value)))
            inaczej:
                params.append(name)
        params = '; '.join(params)
        zwróć ' ' + params jeśli params inaczej ''


klasa ParameterizedHeaderValue(TokenList):

    # Set this false so that the value doesn't wind up on a new line even
    # if it and the parameters would fit there but not on the first line.
    syntactic_break = Fałsz

    @właściwość
    definiuj params(self):
        dla token wewnątrz odwróć(self):
            jeśli token.token_type == 'mime-parameters':
                zwróć token.params
        zwróć {}


klasa ContentType(ParameterizedHeaderValue):
    token_type = 'content-type'
    maintype = 'text'
    subtype = 'plain'


klasa ContentDisposition(ParameterizedHeaderValue):
    token_type = 'content-disposition'
    content_disposition = Nic


klasa ContentTransferEncoding(TokenList):
    token_type = 'content-transfer-encoding'
    cte = '7bit'


klasa HeaderLabel(TokenList):
    token_type = 'header-label'


klasa MsgID(TokenList):
    token_type = 'msg-id'
    as_ew_allowed = Fałsz

    definiuj fold(self, policy):
        # message-id tokens may not be folded.
        zwróć tekst(self) + policy.linesep


klasa MessageID(MsgID):
    token_type = 'message-id'


klasa InvalidMessageID(MessageID):
    token_type = 'invalid-message-id'

klasa MessageIDList(TokenList):
    token_type = 'message-id-list'

    @właściwość
    definiuj message_ids(self):
        zwróć [x dla x wewnątrz self jeśli x.token_type=='msg-id']

klasa Header(TokenList):
    token_type = 'header'


#
# Terminal classes and instances
#

klasa Terminal(tekst):

    as_ew_allowed = Prawda
    ew_combine_allowed = Prawda
    syntactic_break = Prawda

    definiuj __new__(cls, value, token_type):
        self = nadklasa().__new__(cls, value)
        self.token_type = token_type
        self.defects = []
        zwróć self

    definiuj __repr__(self):
        zwróć "{}({})".format(self.__class__.__name__, nadklasa().__repr__())

    definiuj pprint(self):
        wyświetl(self.__class__.__name__ + '/' + self.token_type)

    @właściwość
    definiuj all_defects(self):
        zwróć lista(self.defects)

    definiuj _pp(self, indent=''):
        zwróć ["{}{}/{}({}){}".format(
            indent,
            self.__class__.__name__,
            self.token_type,
            nadklasa().__repr__(),
            '' jeśli nie self.defects inaczej ' {}'.format(self.defects),
            )]

    definiuj pop_trailing_ws(self):
        # This terminates the recursion.
        zwróć Nic

    @właściwość
    definiuj comments(self):
        zwróć []

    definiuj contains_token_type(self, *token_types):
        zwróć self.token_type wewnątrz token_types

    definiuj __getnewargs__(self):
        zwróć(tekst(self), self.token_type)


klasa WhiteSpaceTerminal(Terminal):

    @właściwość
    definiuj value(self):
        zwróć ' '

    definiuj startswith_fws(self):
        zwróć self oraz self[0] wewnątrz WSP


klasa ValueTerminal(Terminal):

    @właściwość
    definiuj value(self):
        zwróć self

    definiuj startswith_fws(self):
        zwróć Fałsz


klasa EWWhiteSpaceTerminal(WhiteSpaceTerminal):

    @właściwość
    definiuj value(self):
        zwróć ''

    definiuj __str__(self):
        zwróć ''


klasa _InvalidEwError(errors.HeaderParseError):
    """Invalid encoded word found while parsing headers."""


# XXX these need to become classes and used as instances so
# that a program can't change them in a parse tree and screw
# up other parse trees.  Maybe should have  tests for that, too.
DOT = ValueTerminal('.', 'dot')
ListSeparator = ValueTerminal(',', 'list-separator')
ListSeparator.as_ew_allowed = Fałsz
ListSeparator.syntactic_break = Fałsz
RouteComponentMarker = ValueTerminal('@', 'route-component-marker')

#
# Parser
#

# Parse strings according to RFC822/2047/2822/5322 rules.
#
# This is a stateless parser.  Each get_XXX function accepts a string and
# returns either a Terminal or a TokenList representing the RFC object named
# by the method and a string containing the remaining unparsed characters
# from the input.  Thus a parser method consumes the next syntactic construct
# of a given type and returns a token representing the construct plus the
# unparsed remainder of the input string.
#
# For example, if the first element of a structured header is a 'phrase',
# then:
#
#     phrase, value = get_phrase(value)
#
# returns the complete phrase from the start of the string value, plus any
# characters left in the string after the phrase is removed.

_wsp_splitter = re.compile(r'([{}]+)'.format(''.join(WSP))).split
_non_atom_end_matcher = re.compile(r"[^{}]+".format(
    re.escape(''.join(ATOM_ENDS)))).match
_non_printable_finder = re.compile(r"[\x00-\x20\x7F]").findall
_non_token_end_matcher = re.compile(r"[^{}]+".format(
    re.escape(''.join(TOKEN_ENDS)))).match
_non_attribute_end_matcher = re.compile(r"[^{}]+".format(
    re.escape(''.join(ATTRIBUTE_ENDS)))).match
_non_extended_attribute_end_matcher = re.compile(r"[^{}]+".format(
    re.escape(''.join(EXTENDED_ATTRIBUTE_ENDS)))).match

definiuj _validate_xtext(xtext):
    """If input token contains ASCII non-printables, register a defect."""

    non_printables = _non_printable_finder(xtext)
    jeśli non_printables:
        xtext.defects.append(errors.NonPrintableDefect(non_printables))
    jeśli utils._has_surrogates(xtext):
        xtext.defects.append(errors.UndecodableBytesDefect(
            "Non-ASCII characters found in header token"))

definiuj _get_ptext_to_endchars(value, endchars):
    """Scan printables/quoted-pairs until endchars and return unquoted ptext.

    This function turns a run of qcontent, ccontent-without-comments, or
    dtext-with-quoted-printables into a single string by unquoting any
    quoted printables.  It returns the string, the remaining value, and
    a flag that is True iff there were any quoted printables decoded.

    """
    fragment, *remainder = _wsp_splitter(value, 1)
    jeśli nie fragment:
        zwróć '', value, Fałsz
    vchars = []
    escape = Fałsz
    had_qp = Fałsz
    dla pos wewnątrz zakres(długość(fragment)):
        jeśli fragment[pos] == '\\':
            jeśli escape:
                escape = Fałsz
                had_qp = Prawda
            inaczej:
                escape = Prawda
                kontynuuj
        jeśli escape:
            escape = Fałsz
        albo_jeśli fragment[pos] wewnątrz endchars:
            przerwij
        vchars.append(fragment[pos])
    inaczej:
        pos = pos + 1
    zwróć ''.join(vchars), ''.join([fragment[pos:]] + remainder), had_qp

definiuj get_fws(value):
    """FWS = 1*WSP

    This isn't the RFC definition.  We're using fws to represent tokens where
    folding can be done, but when we are parsing the *un*folding has already
    been done so we don't need to watch out for CRLF.

    """
    newvalue = value.lstrip()
    fws = WhiteSpaceTerminal(value[:długość(value)-długość(newvalue)], 'fws')
    zwróć fws, newvalue

definiuj get_encoded_word(value, terminal_type='vtext'):
    """ encoded-word = "=?" charset "?" encoding "?" encoded-text "?="

    """
    ew = EncodedWord()
    jeśli nie value.startswith('=?'):
        podnieś errors.HeaderParseError(
            "oczekiwano encoded word, ale znaleziono {}".format(value))
    tok, *remainder = value[2:].split('?=', 1)
    jeśli tok == value[2:]:
        podnieś errors.HeaderParseError(
            "oczekiwano encoded word, ale znaleziono {}".format(value))
    remstr = ''.join(remainder)
    jeśli (długość(remstr) > 1 oraz
        remstr[0] wewnątrz hexdigits oraz
        remstr[1] wewnątrz hexdigits oraz
        tok.count('?') < 2):
        # The ? after the CTE was followed by an encoded word escape (=XX).
        rest, *remainder = remstr.split('?=', 1)
        tok = tok + '?=' + rest
    jeśli długość(tok.split()) > 1:
        ew.defects.append(errors.InvalidHeaderDefect(
            "whitespace inside encoded word"))
    ew.cte = value
    value = ''.join(remainder)
    spróbuj:
        text, charset, lang, defects = _ew.decode('=?' + tok + '?=')
    wyjąwszy (BłądWartości, BłądKlucza):
        podnieś _InvalidEwError(
            "nieprawidłowy format encoded word: '{}'".format(ew.cte))
    ew.charset = charset
    ew.lang = lang
    ew.defects.extend(defects)
    dopóki text:
        jeśli text[0] wewnątrz WSP:
            token, text = get_fws(text)
            ew.append(token)
            kontynuuj
        chars, *remainder = _wsp_splitter(text, 1)
        vtext = ValueTerminal(chars, terminal_type)
        _validate_xtext(vtext)
        ew.append(vtext)
        text = ''.join(remainder)
    # Encoded words should be followed by a WS
    jeśli value oraz value[0] nie wewnątrz WSP:
        ew.defects.append(errors.InvalidHeaderDefect(
            "missing trailing whitespace after encoded-word"))
    zwróć ew, value

definiuj get_unstructured(value):
    """unstructured = (*([FWS] vchar) *WSP) / obs-unstruct
       obs-unstruct = *((*LF *CR *(obs-utext) *LF *CR)) / FWS)
       obs-utext = %d0 / obs-NO-WS-CTL / LF / CR

       obs-NO-WS-CTL is control characters except WSP/CR/LF.

    So, basically, we have printable runs, plus control characters or nulls in
    the obsolete syntax, separated by whitespace.  Since RFC 2047 uses the
    obsolete syntax in its specification, but requires whitespace on either
    side of the encoded words, I can see no reason to need to separate the
    non-printable-non-whitespace from the printable runs if they occur, so we
    parse this into xtext tokens separated by WSP tokens.

    Because an 'unstructured' value must by definition constitute the entire
    value, this 'get' routine does not return a remaining value, only the
    parsed TokenList.

    """
    # XXX: but what about bare CR and LF?  They might signal the start or
    # end of an encoded word.  YAGNI for now, since our current parsers
    # will never send us strings with bare CR or LF.

    unstructured = UnstructuredTokenList()
    dopóki value:
        jeśli value[0] wewnątrz WSP:
            token, value = get_fws(value)
            unstructured.append(token)
            kontynuuj
        valid_ew = Prawda
        jeśli value.startswith('=?'):
            spróbuj:
                token, value = get_encoded_word(value, 'utext')
            wyjąwszy _InvalidEwError:
                valid_ew = Fałsz
            wyjąwszy errors.HeaderParseError:
                # XXX: Need to figure out how to register defects when
                # appropriate here.
                pomiń
            inaczej:
                have_ws = Prawda
                jeśli długość(unstructured) > 0:
                    jeśli unstructured[-1].token_type != 'fws':
                        unstructured.defects.append(errors.InvalidHeaderDefect(
                            "missing whitespace before encoded word"))
                        have_ws = Fałsz
                jeśli have_ws oraz długość(unstructured) > 1:
                    jeśli unstructured[-2].token_type == 'encoded-word':
                        unstructured[-1] = EWWhiteSpaceTerminal(
                            unstructured[-1], 'fws')
                unstructured.append(token)
                kontynuuj
        tok, *remainder = _wsp_splitter(value, 1)
        # Split in the middle of an atom if there is a rfc2047 encoded word
        # which does not have WSP on both sides. The defect will be registered
        # the next time through the loop.
        # This needs to only be performed when the encoded word is valid;
        # otherwise, performing it on an invalid encoded word can cause
        # the parser to go in an infinite loop.
        jeśli valid_ew oraz rfc2047_matcher.search(tok):
            tok, *remainder = value.partition('=?')
        vtext = ValueTerminal(tok, 'utext')
        _validate_xtext(vtext)
        unstructured.append(vtext)
        value = ''.join(remainder)
    zwróć unstructured

definiuj get_qp_ctext(value):
    r"""ctext = <printable ascii except \ ( )>

    This is not the RFC ctext, since we are handling nested comments in comment
    and unquoting quoted-pairs here.  We allow anything except the '()'
    characters, but if we find any ASCII other than the RFC defined printable
    ASCII, a NonPrintableDefect is added to the token's defects list.  Since
    quoted pairs are converted to their unquoted values, what is returned is
    a 'ptext' token.  In this case it is a WhiteSpaceTerminal, so it's value
    is ' '.

    """
    ptext, value, _ = _get_ptext_to_endchars(value, '()')
    ptext = WhiteSpaceTerminal(ptext, 'ptext')
    _validate_xtext(ptext)
    zwróć ptext, value

definiuj get_qcontent(value):
    """qcontent = qtext / quoted-pair

    We allow anything except the DQUOTE character, but if we find any ASCII
    other than the RFC defined printable ASCII, a NonPrintableDefect is
    added to the token's defects list.  Any quoted pairs are converted to their
    unquoted values, so what is returned is a 'ptext' token.  In this case it
    is a ValueTerminal.

    """
    ptext, value, _ = _get_ptext_to_endchars(value, '"')
    ptext = ValueTerminal(ptext, 'ptext')
    _validate_xtext(ptext)
    zwróć ptext, value

definiuj get_atext(value):
    """atext = <matches _atext_matcher>

    We allow any non-ATOM_ENDS in atext, but add an InvalidATextDefect to
    the token's defects list if we find non-atext characters.
    """
    m = _non_atom_end_matcher(value)
    jeśli nie m:
        podnieś errors.HeaderParseError(
            "oczekiwano atext, ale znaleziono '{}'".format(value))
    atext = m.group()
    value = value[długość(atext):]
    atext = ValueTerminal(atext, 'atext')
    _validate_xtext(atext)
    zwróć atext, value

definiuj get_bare_quoted_string(value):
    """bare-quoted-string = DQUOTE *([FWS] qcontent) [FWS] DQUOTE

    A quoted-string without the leading or trailing white space.  Its
    value is the text between the quote marks, with whitespace
    preserved and quoted pairs decoded.
    """
    jeśli nie value albo value[0] != '"':
        podnieś errors.HeaderParseError(
            "oczekiwano '\"', ale znaleziono '{}'".format(value))
    bare_quoted_string = BareQuotedString()
    value = value[1:]
    jeśli value oraz value[0] == '"':
        zwróć bare_quoted_string, value[1:]
    dopóki value oraz value[0] != '"':
        jeśli value[0] wewnątrz WSP:
            token, value = get_fws(value)
        albo_jeśli value[:2] == '=?':
            valid_ew = Fałsz
            spróbuj:
                token, value = get_encoded_word(value)
                bare_quoted_string.defects.append(errors.InvalidHeaderDefect(
                    "encoded word inside quoted string"))
                valid_ew = Prawda
            wyjąwszy errors.HeaderParseError:
                token, value = get_qcontent(value)
            # Collapse the whitespace between two encoded words that occur in a
            # bare-quoted-string.
            jeśli valid_ew oraz długość(bare_quoted_string) > 1:
                jeśli (bare_quoted_string[-1].token_type == 'fws' oraz
                        bare_quoted_string[-2].token_type == 'encoded-word'):
                    bare_quoted_string[-1] = EWWhiteSpaceTerminal(
                        bare_quoted_string[-1], 'fws')
        inaczej:
            token, value = get_qcontent(value)
        bare_quoted_string.append(token)
    jeśli nie value:
        bare_quoted_string.defects.append(errors.InvalidHeaderDefect(
            "end of header inside quoted string"))
        zwróć bare_quoted_string, value
    zwróć bare_quoted_string, value[1:]

definiuj get_comment(value):
    """comment = "(" *([FWS] ccontent) [FWS] ")"
       ccontent = ctext / quoted-pair / comment

    We handle nested comments here, and quoted-pair in our qp-ctext routine.
    """
    jeśli value oraz value[0] != '(':
        podnieś errors.HeaderParseError(
            "oczekiwano '(', ale znaleziono '{}'".format(value))
    comment = Comment()
    value = value[1:]
    dopóki value oraz value[0] != ")":
        jeśli value[0] wewnątrz WSP:
            token, value = get_fws(value)
        albo_jeśli value[0] == '(':
            token, value = get_comment(value)
        inaczej:
            token, value = get_qp_ctext(value)
        comment.append(token)
    jeśli nie value:
        comment.defects.append(errors.InvalidHeaderDefect(
            "end of header inside comment"))
        zwróć comment, value
    zwróć comment, value[1:]

definiuj get_cfws(value):
    """CFWS = (1*([FWS] comment) [FWS]) / FWS

    """
    cfws = CFWSList()
    dopóki value oraz value[0] wewnątrz CFWS_LEADER:
        jeśli value[0] wewnątrz WSP:
            token, value = get_fws(value)
        inaczej:
            token, value = get_comment(value)
        cfws.append(token)
    zwróć cfws, value

definiuj get_quoted_string(value):
    """quoted-string = [CFWS] <bare-quoted-string> [CFWS]

    'bare-quoted-string' is an intermediate class defined by this
    parser and not by the RFC grammar.  It is the quoted string
    without any attached CFWS.
    """
    quoted_string = QuotedString()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        quoted_string.append(token)
    token, value = get_bare_quoted_string(value)
    quoted_string.append(token)
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        quoted_string.append(token)
    zwróć quoted_string, value

definiuj get_atom(value):
    """atom = [CFWS] 1*atext [CFWS]

    An atom could be an rfc2047 encoded word.
    """
    atom = Atom()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        atom.append(token)
    jeśli value oraz value[0] wewnątrz ATOM_ENDS:
        podnieś errors.HeaderParseError(
            "oczekiwano atom, ale znaleziono '{}'".format(value))
    jeśli value.startswith('=?'):
        spróbuj:
            token, value = get_encoded_word(value)
        wyjąwszy errors.HeaderParseError:
            # XXX: need to figure out how to register defects when
            # appropriate here.
            token, value = get_atext(value)
    inaczej:
        token, value = get_atext(value)
    atom.append(token)
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        atom.append(token)
    zwróć atom, value

definiuj get_dot_atom_text(value):
    """ dot-text = 1*atext *("." 1*atext)

    """
    dot_atom_text = DotAtomText()
    jeśli nie value albo value[0] wewnątrz ATOM_ENDS:
        podnieś errors.HeaderParseError("oczekiwano atom na początku dot-atom-text, ale znaleziono '{}'".format(value))
    dopóki value oraz value[0] nie wewnątrz ATOM_ENDS:
        token, value = get_atext(value)
        dot_atom_text.append(token)
        jeśli value oraz value[0] == '.':
            dot_atom_text.append(DOT)
            value = value[1:]
    jeśli dot_atom_text[-1] jest DOT:
        podnieś errors.HeaderParseError("oczekiwano atom na końcu dot-atom-text, ale znaleziono '{}'".format('.'+value))
    zwróć dot_atom_text, value

definiuj get_dot_atom(value):
    """ dot-atom = [CFWS] dot-atom-text [CFWS]

    Any place we can have a dot atom, we could instead have an rfc2047 encoded
    word.
    """
    dot_atom = DotAtom()
    jeśli value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        dot_atom.append(token)
    jeśli value.startswith('=?'):
        spróbuj:
            token, value = get_encoded_word(value)
        wyjąwszy errors.HeaderParseError:
            # XXX: need to figure out how to register defects when
            # appropriate here.
            token, value = get_dot_atom_text(value)
    inaczej:
        token, value = get_dot_atom_text(value)
    dot_atom.append(token)
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        dot_atom.append(token)
    zwróć dot_atom, value

definiuj get_word(value):
    """word = atom / quoted-string

    Either atom or quoted-string may start with CFWS.  We have to peel off this
    CFWS first to determine which type of word to parse.  Afterward we splice
    the leading CFWS, if any, into the parsed sub-token.

    If neither an atom or a quoted-string is found before the next special, a
    HeaderParseError is raised.

    The token returned is either an Atom or a QuotedString, as appropriate.
    This means the 'word' level of the formal grammar is not represented in the
    parse tree; this is because having that extra layer when manipulating the
    parse tree is more confusing than it is helpful.

    """
    jeśli value[0] wewnątrz CFWS_LEADER:
        leader, value = get_cfws(value)
    inaczej:
        leader = Nic
    jeśli nie value:
        podnieś errors.HeaderParseError(
            "Oczekiwano 'atom' lub 'quoted-string', ale nie znaleziono niczego.")
    jeśli value[0]=='"':
        token, value = get_quoted_string(value)
    albo_jeśli value[0] wewnątrz SPECIALS:
        podnieś errors.HeaderParseError("Oczekiwano 'atom' lub 'quoted-string', ale znaleziono '{}'".format(value))
    inaczej:
        token, value = get_atom(value)
    jeśli leader jest nie Nic:
        token[:0] = [leader]
    zwróć token, value

definiuj get_phrase(value):
    """ phrase = 1*word / obs-phrase
        obs-phrase = word *(word / "." / CFWS)

    This means a phrase can be a sequence of words, periods, and CFWS in any
    order as long as it starts with at least one word.  If anything other than
    words is detected, an ObsoleteHeaderDefect is added to the token's defect
    list.  We also accept a phrase that starts with CFWS followed by a dot;
    this is registered as an InvalidHeaderDefect, since it is not supported by
    even the obsolete grammar.

    """
    phrase = Phrase()
    spróbuj:
        token, value = get_word(value)
        phrase.append(token)
    wyjąwszy errors.HeaderParseError:
        phrase.defects.append(errors.InvalidHeaderDefect(
            "phrase does not start with word"))
    dopóki value oraz value[0] nie wewnątrz PHRASE_ENDS:
        jeśli value[0]=='.':
            phrase.append(DOT)
            phrase.defects.append(errors.ObsoleteHeaderDefect(
                "period in 'phrase'"))
            value = value[1:]
        inaczej:
            spróbuj:
                token, value = get_word(value)
                jeśli (token[0].token_type == 'encoded-word'
                    oraz phrase
                    oraz phrase[-1].token_type == 'atom'
                    oraz długość(phrase[-1]) > 1
                    oraz phrase[-1][-2].token_type == 'encoded-word'
                    oraz phrase[-1][-1].token_type == 'cfws'
                    oraz nie phrase[-1][-1].comments
                ):
                    # linear ws between ews needs special handing...
                    phrase[-1][-1] = EWWhiteSpaceTerminal(phrase[-1], 'fws')
            wyjąwszy errors.HeaderParseError:
                jeśli value[0] wewnątrz CFWS_LEADER:
                    token, value = get_cfws(value)
                    phrase.defects.append(errors.ObsoleteHeaderDefect(
                        "comment found without atom"))
                inaczej:
                    podnieś
            phrase.append(token)
    zwróć phrase, value

definiuj get_local_part(value):
    """ local-part = dot-atom / quoted-string / obs-local-part

    """
    local_part = LocalPart()
    leader = Nic
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        leader, value = get_cfws(value)
    jeśli nie value:
        podnieś errors.HeaderParseError(
            "oczekiwano local-part, ale znaleziono '{}'".format(value))
    spróbuj:
        token, value = get_dot_atom(value)
    wyjąwszy errors.HeaderParseError:
        spróbuj:
            token, value = get_word(value)
        wyjąwszy errors.HeaderParseError:
            jeśli value[0] != '\\' oraz value[0] wewnątrz PHRASE_ENDS:
                podnieś
            token = TokenList()
    jeśli leader jest nie Nic:
        token[:0] = [leader]
    local_part.append(token)
    jeśli value oraz (value[0]=='\\' albo value[0] nie wewnątrz PHRASE_ENDS):
        obs_local_part, value = get_obs_local_part(tekst(local_part) + value)
        jeśli obs_local_part.token_type == 'invalid-obs-local-part':
            local_part.defects.append(errors.InvalidHeaderDefect(
                "local-part is not dot-atom, quoted-string, or obs-local-part"))
        inaczej:
            local_part.defects.append(errors.ObsoleteHeaderDefect(
                "local-part is not a dot-atom (contains CFWS)"))
        local_part[0] = obs_local_part
    zwróć local_part, value

definiuj get_obs_local_part(value):
    """ obs-local-part = word *("." word)
    """
    obs_local_part = ObsLocalPart()
    last_non_ws_was_dot = Fałsz
    dopóki value oraz (value[0]=='\\' albo value[0] nie wewnątrz PHRASE_ENDS):
        jeśli value[0] == '.':
            jeśli last_non_ws_was_dot:
                obs_local_part.defects.append(errors.InvalidHeaderDefect(
                    "invalid repeated '.'"))
            obs_local_part.append(DOT)
            last_non_ws_was_dot = Prawda
            value = value[1:]
            kontynuuj
        albo_jeśli value[0]=='\\':
            obs_local_part.append(ValueTerminal(value[0],
                                                'misplaced-special'))
            value = value[1:]
            obs_local_part.defects.append(errors.InvalidHeaderDefect(
                "'\\' character outside of quoted-string/ccontent"))
            last_non_ws_was_dot = Fałsz
            kontynuuj
        jeśli obs_local_part oraz obs_local_part[-1].token_type != 'dot':
            obs_local_part.defects.append(errors.InvalidHeaderDefect(
                "missing '.' between words"))
        spróbuj:
            token, value = get_word(value)
            last_non_ws_was_dot = Fałsz
        wyjąwszy errors.HeaderParseError:
            jeśli value[0] nie wewnątrz CFWS_LEADER:
                podnieś
            token, value = get_cfws(value)
        obs_local_part.append(token)
    jeśli nie obs_local_part:
        podnieś errors.HeaderParseError(
            "oczekiwano obs-local-part, ale znaleziono '{}'".format(value))
    jeśli (obs_local_part[0].token_type == 'dot' albo
            obs_local_part[0].token_type=='cfws' oraz
            długość(obs_local_part) > 1 oraz
            obs_local_part[1].token_type=='dot'):
        obs_local_part.defects.append(errors.InvalidHeaderDefect(
            "Invalid leading '.' in local part"))
    jeśli (obs_local_part[-1].token_type == 'dot' albo
            obs_local_part[-1].token_type=='cfws' oraz
            długość(obs_local_part) > 1 oraz
            obs_local_part[-2].token_type=='dot'):
        obs_local_part.defects.append(errors.InvalidHeaderDefect(
            "Invalid trailing '.' in local part"))
    jeśli obs_local_part.defects:
        obs_local_part.token_type = 'invalid-obs-local-part'
    zwróć obs_local_part, value

definiuj get_dtext(value):
    r""" dtext = <printable ascii except \ [ ]> / obs-dtext
        obs-dtext = obs-NO-WS-CTL / quoted-pair

    We allow anything except the excluded characters, but if we find any
    ASCII other than the RFC defined printable ASCII, a NonPrintableDefect is
    added to the token's defects list.  Quoted pairs are converted to their
    unquoted values, so what is returned is a ptext token, in this case a
    ValueTerminal.  If there were quoted-printables, an ObsoleteHeaderDefect is
    added to the returned token's defect list.

    """
    ptext, value, had_qp = _get_ptext_to_endchars(value, '[]')
    ptext = ValueTerminal(ptext, 'ptext')
    jeśli had_qp:
        ptext.defects.append(errors.ObsoleteHeaderDefect(
            "quoted printable found in domain-literal"))
    _validate_xtext(ptext)
    zwróć ptext, value

definiuj _check_for_early_dl_end(value, domain_literal):
    jeśli value:
        zwróć Fałsz
    domain_literal.defects.append(errors.InvalidHeaderDefect(
        "end of input inside domain-literal"))
    domain_literal.append(ValueTerminal(']', 'domain-literal-end'))
    zwróć Prawda

definiuj get_domain_literal(value):
    """ domain-literal = [CFWS] "[" *([FWS] dtext) [FWS] "]" [CFWS]

    """
    domain_literal = DomainLiteral()
    jeśli value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        domain_literal.append(token)
    jeśli nie value:
        podnieś errors.HeaderParseError("oczekiwano domain-literal")
    jeśli value[0] != '[':
        podnieś errors.HeaderParseError("oczekiwano '[' na początku domain-literal, ale znaleziono '{}'".format(value))
    value = value[1:]
    domain_literal.append(ValueTerminal('[', 'domain-literal-start'))
    jeśli _check_for_early_dl_end(value, domain_literal):
        zwróć domain_literal, value
    jeśli value[0] wewnątrz WSP:
        token, value = get_fws(value)
        domain_literal.append(token)
    token, value = get_dtext(value)
    domain_literal.append(token)
    jeśli _check_for_early_dl_end(value, domain_literal):
        zwróć domain_literal, value
    jeśli value[0] wewnątrz WSP:
        token, value = get_fws(value)
        domain_literal.append(token)
    jeśli _check_for_early_dl_end(value, domain_literal):
        zwróć domain_literal, value
    jeśli value[0] != ']':
        podnieś errors.HeaderParseError("oczekiwano ']' na końcu domain-literal, ale znaleziono '{}'".format(value))
    domain_literal.append(ValueTerminal(']', 'domain-literal-end'))
    value = value[1:]
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        domain_literal.append(token)
    zwróć domain_literal, value

definiuj get_domain(value):
    """ domain = dot-atom / domain-literal / obs-domain
        obs-domain = atom *("." atom))

    """
    domain = Domain()
    leader = Nic
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        leader, value = get_cfws(value)
    jeśli nie value:
        podnieś errors.HeaderParseError(
            "oczekiwano domain, ale znaleziono '{}'".format(value))
    jeśli value[0] == '[':
        token, value = get_domain_literal(value)
        jeśli leader jest nie Nic:
            token[:0] = [leader]
        domain.append(token)
        zwróć domain, value
    spróbuj:
        token, value = get_dot_atom(value)
    wyjąwszy errors.HeaderParseError:
        token, value = get_atom(value)
    jeśli value oraz value[0] == '@':
        podnieś errors.HeaderParseError('nieprawidłowa domena')
    jeśli leader jest nie Nic:
        token[:0] = [leader]
    domain.append(token)
    jeśli value oraz value[0] == '.':
        domain.defects.append(errors.ObsoleteHeaderDefect(
            "domain is not a dot-atom (contains CFWS)"))
        jeśli domain[0].token_type == 'dot-atom':
            domain[:] = domain[0]
        dopóki value oraz value[0] == '.':
            domain.append(DOT)
            token, value = get_atom(value[1:])
            domain.append(token)
    zwróć domain, value

definiuj get_addr_spec(value):
    """ addr-spec = local-part "@" domain

    """
    addr_spec = AddrSpec()
    token, value = get_local_part(value)
    addr_spec.append(token)
    jeśli nie value albo value[0] != '@':
        addr_spec.defects.append(errors.InvalidHeaderDefect(
            "addr-spec local part with no domain"))
        zwróć addr_spec, value
    addr_spec.append(ValueTerminal('@', 'address-at-symbol'))
    token, value = get_domain(value[1:])
    addr_spec.append(token)
    zwróć addr_spec, value

definiuj get_obs_route(value):
    """ obs-route = obs-domain-list ":"
        obs-domain-list = *(CFWS / ",") "@" domain *("," [CFWS] ["@" domain])

        Returns an obs-route token with the appropriate sub-tokens (that is,
        there is no obs-domain-list in the parse tree).
    """
    obs_route = ObsRoute()
    dopóki value oraz (value[0]==',' albo value[0] wewnątrz CFWS_LEADER):
        jeśli value[0] wewnątrz CFWS_LEADER:
            token, value = get_cfws(value)
            obs_route.append(token)
        albo_jeśli value[0] == ',':
            obs_route.append(ListSeparator)
            value = value[1:]
    jeśli nie value albo value[0] != '@':
        podnieś errors.HeaderParseError(
            "oczekiwano obs-route domain, ale znaleziono '{}'".format(value))
    obs_route.append(RouteComponentMarker)
    token, value = get_domain(value[1:])
    obs_route.append(token)
    dopóki value oraz value[0]==',':
        obs_route.append(ListSeparator)
        value = value[1:]
        jeśli nie value:
            przerwij
        jeśli value[0] wewnątrz CFWS_LEADER:
            token, value = get_cfws(value)
            obs_route.append(token)
        jeśli nie value:
            przerwij
        jeśli value[0] == '@':
            obs_route.append(RouteComponentMarker)
            token, value = get_domain(value[1:])
            obs_route.append(token)
    jeśli nie value:
        podnieś errors.HeaderParseError("koniec nagłówka podczas parsowania obs-route")
    jeśli value[0] != ':':
        podnieś errors.HeaderParseError( "oczekiwano ':' oznaczającego koniec obs-route, ale znaleziono '{}'".format(value))
    obs_route.append(ValueTerminal(':', 'end-of-obs-route-marker'))
    zwróć obs_route, value[1:]

definiuj get_angle_addr(value):
    """ angle-addr = [CFWS] "<" addr-spec ">" [CFWS] / obs-angle-addr
        obs-angle-addr = [CFWS] "<" obs-route addr-spec ">" [CFWS]

    """
    angle_addr = AngleAddr()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        angle_addr.append(token)
    jeśli nie value albo value[0] != '<':
        podnieś errors.HeaderParseError(
            "oczekiwano angle-addr, ale znaleziono '{}'".format(value))
    angle_addr.append(ValueTerminal('<', 'angle-addr-start'))
    value = value[1:]
    # Although it is not legal per RFC5322, SMTP uses '<>' in certain
    # circumstances.
    jeśli value oraz value[0] == '>':
        angle_addr.append(ValueTerminal('>', 'angle-addr-end'))
        angle_addr.defects.append(errors.InvalidHeaderDefect(
            "null addr-spec in angle-addr"))
        value = value[1:]
        zwróć angle_addr, value
    spróbuj:
        token, value = get_addr_spec(value)
    wyjąwszy errors.HeaderParseError:
        spróbuj:
            token, value = get_obs_route(value)
            angle_addr.defects.append(errors.ObsoleteHeaderDefect(
                "obsolete route specification in angle-addr"))
        wyjąwszy errors.HeaderParseError:
            podnieś errors.HeaderParseError(
                "oczekiwano addr-spec lub obs-route, ale znaleziono '{}'".format(value))
        angle_addr.append(token)
        token, value = get_addr_spec(value)
    angle_addr.append(token)
    jeśli value oraz value[0] == '>':
        value = value[1:]
    inaczej:
        angle_addr.defects.append(errors.InvalidHeaderDefect(
            "missing trailing '>' on angle-addr"))
    angle_addr.append(ValueTerminal('>', 'angle-addr-end'))
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        angle_addr.append(token)
    zwróć angle_addr, value

definiuj get_display_name(value):
    """ display-name = phrase

    Because this is simply a name-rule, we don't return a display-name
    token containing a phrase, but rather a display-name token with
    the content of the phrase.

    """
    display_name = DisplayName()
    token, value = get_phrase(value)
    display_name.extend(token[:])
    display_name.defects = token.defects[:]
    zwróć display_name, value


definiuj get_name_addr(value):
    """ name-addr = [display-name] angle-addr

    """
    name_addr = NameAddr()
    # Both the optional display name and the angle-addr can start with cfws.
    leader = Nic
    jeśli nie value:
        podnieś errors.HeaderParseError(
            "oczekiwano name-addr, ale znaleziono '{}'".format(value))
    jeśli value[0] wewnątrz CFWS_LEADER:
        leader, value = get_cfws(value)
        jeśli nie value:
            podnieś errors.HeaderParseError(
                "oczekiwano name-addr, ale znaleziono '{}'".format(leader))
    jeśli value[0] != '<':
        jeśli value[0] wewnątrz PHRASE_ENDS:
            podnieś errors.HeaderParseError(
                "oczekiwano name-addr, ale znaleziono '{}'".format(value))
        token, value = get_display_name(value)
        jeśli nie value:
            podnieś errors.HeaderParseError(
                "oczekiwano name-addr, ale znaleziono '{}'".format(token))
        jeśli leader jest nie Nic:
            jeśli jest_instancją(token[0], TokenList):
                token[0][:0] = [leader]
            inaczej:
                token[:0] = [leader]
            leader = Nic
        name_addr.append(token)
    token, value = get_angle_addr(value)
    jeśli leader jest nie Nic:
        token[:0] = [leader]
    name_addr.append(token)
    zwróć name_addr, value

definiuj get_mailbox(value):
    """ mailbox = name-addr / addr-spec

    """
    # The only way to figure out if we are dealing with a name-addr or an
    # addr-spec is to try parsing each one.
    mailbox = Mailbox()
    spróbuj:
        token, value = get_name_addr(value)
    wyjąwszy errors.HeaderParseError:
        spróbuj:
            token, value = get_addr_spec(value)
        wyjąwszy errors.HeaderParseError:
            podnieś errors.HeaderParseError(
                "oczekiwano mailbox, ale znaleziono '{}'".format(value))
    jeśli którakolwiek(jest_instancją(x, errors.InvalidHeaderDefect)
                       dla x wewnątrz token.all_defects):
        mailbox.token_type = 'invalid-mailbox'
    mailbox.append(token)
    zwróć mailbox, value

definiuj get_invalid_mailbox(value, endchars):
    """ Read everything up to one of the chars in endchars.

    This is outside the formal grammar.  The InvalidMailbox TokenList that is
    returned acts like a Mailbox, but the data attributes are None.

    """
    invalid_mailbox = InvalidMailbox()
    dopóki value oraz value[0] nie wewnątrz endchars:
        jeśli value[0] wewnątrz PHRASE_ENDS:
            invalid_mailbox.append(ValueTerminal(value[0],
                                                 'misplaced-special'))
            value = value[1:]
        inaczej:
            token, value = get_phrase(value)
            invalid_mailbox.append(token)
    zwróć invalid_mailbox, value

definiuj get_mailbox_list(value):
    """ mailbox-list = (mailbox *("," mailbox)) / obs-mbox-list
        obs-mbox-list = *([CFWS] ",") mailbox *("," [mailbox / CFWS])

    For this routine we go outside the formal grammar in order to improve error
    handling.  We recognize the end of the mailbox list only at the end of the
    value or at a ';' (the group terminator).  This is so that we can turn
    invalid mailboxes into InvalidMailbox tokens and continue parsing any
    remaining valid mailboxes.  We also allow all mailbox entries to be null,
    and this condition is handled appropriately at a higher level.

    """
    mailbox_list = MailboxList()
    dopóki value oraz value[0] != ';':
        spróbuj:
            token, value = get_mailbox(value)
            mailbox_list.append(token)
        wyjąwszy errors.HeaderParseError:
            leader = Nic
            jeśli value[0] wewnątrz CFWS_LEADER:
                leader, value = get_cfws(value)
                jeśli nie value albo value[0] wewnątrz ',;':
                    mailbox_list.append(leader)
                    mailbox_list.defects.append(errors.ObsoleteHeaderDefect(
                        "empty element in mailbox-list"))
                inaczej:
                    token, value = get_invalid_mailbox(value, ',;')
                    jeśli leader jest nie Nic:
                        token[:0] = [leader]
                    mailbox_list.append(token)
                    mailbox_list.defects.append(errors.InvalidHeaderDefect(
                        "invalid mailbox in mailbox-list"))
            albo_jeśli value[0] == ',':
                mailbox_list.defects.append(errors.ObsoleteHeaderDefect(
                    "empty element in mailbox-list"))
            inaczej:
                token, value = get_invalid_mailbox(value, ',;')
                jeśli leader jest nie Nic:
                    token[:0] = [leader]
                mailbox_list.append(token)
                mailbox_list.defects.append(errors.InvalidHeaderDefect(
                    "invalid mailbox in mailbox-list"))
        jeśli value oraz value[0] nie wewnątrz ',;':
            # Crap after mailbox; treat it as an invalid mailbox.
            # The mailbox info will still be available.
            mailbox = mailbox_list[-1]
            mailbox.token_type = 'invalid-mailbox'
            token, value = get_invalid_mailbox(value, ',;')
            mailbox.extend(token)
            mailbox_list.defects.append(errors.InvalidHeaderDefect(
                "invalid mailbox in mailbox-list"))
        jeśli value oraz value[0] == ',':
            mailbox_list.append(ListSeparator)
            value = value[1:]
    zwróć mailbox_list, value


definiuj get_group_list(value):
    """ group-list = mailbox-list / CFWS / obs-group-list
        obs-group-list = 1*([CFWS] ",") [CFWS]

    """
    group_list = GroupList()
    jeśli nie value:
        group_list.defects.append(errors.InvalidHeaderDefect(
            "end of header before group-list"))
        zwróć group_list, value
    leader = Nic
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        leader, value = get_cfws(value)
        jeśli nie value:
            # This should never happen in email parsing, since CFWS-only is a
            # legal alternative to group-list in a group, which is the only
            # place group-list appears.
            group_list.defects.append(errors.InvalidHeaderDefect(
                "end of header in group-list"))
            group_list.append(leader)
            zwróć group_list, value
        jeśli value[0] == ';':
            group_list.append(leader)
            zwróć group_list, value
    token, value = get_mailbox_list(value)
    jeśli długość(token.all_mailboxes)==0:
        jeśli leader jest nie Nic:
            group_list.append(leader)
        group_list.extend(token)
        group_list.defects.append(errors.ObsoleteHeaderDefect(
            "group-list with empty entries"))
        zwróć group_list, value
    jeśli leader jest nie Nic:
        token[:0] = [leader]
    group_list.append(token)
    zwróć group_list, value

definiuj get_group(value):
    """ group = display-name ":" [group-list] ";" [CFWS]

    """
    group = Group()
    token, value = get_display_name(value)
    jeśli nie value albo value[0] != ':':
        podnieś errors.HeaderParseError("oczekiwano ':' na końcu nazwy wyświetlanej grupy, ale znaleziono '{}'".format(value))
    group.append(token)
    group.append(ValueTerminal(':', 'group-display-name-terminator'))
    value = value[1:]
    jeśli value oraz value[0] == ';':
        group.append(ValueTerminal(';', 'group-terminator'))
        zwróć group, value[1:]
    token, value = get_group_list(value)
    group.append(token)
    jeśli nie value:
        group.defects.append(errors.InvalidHeaderDefect(
            "end of header in group"))
    albo_jeśli value[0] != ';':
        podnieś errors.HeaderParseError(
            "oczekiwano ';' na końcu grupy, ale znaleziono {}".format(value))
    group.append(ValueTerminal(';', 'group-terminator'))
    value = value[1:]
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        group.append(token)
    zwróć group, value

definiuj get_address(value):
    """ address = mailbox / group

    Note that counter-intuitively, an address can be either a single address or
    a list of addresses (a group).  This is why the returned Address object has
    a 'mailboxes' attribute which treats a single address as a list of length
    one.  When you need to differentiate between to two cases, extract the single
    element, which is either a mailbox or a group token.

    """
    # The formal grammar isn't very helpful when parsing an address.  mailbox
    # and group, especially when allowing for obsolete forms, start off very
    # similarly.  It is only when you reach one of @, <, or : that you know
    # what you've got.  So, we try each one in turn, starting with the more
    # likely of the two.  We could perhaps make this more efficient by looking
    # for a phrase and then branching based on the next character, but that
    # would be a premature optimization.
    address = Address()
    spróbuj:
        token, value = get_group(value)
    wyjąwszy errors.HeaderParseError:
        spróbuj:
            token, value = get_mailbox(value)
        wyjąwszy errors.HeaderParseError:
            podnieś errors.HeaderParseError(
                "oczekiwano address, ale znaleziono '{}'".format(value))
    address.append(token)
    zwróć address, value

definiuj get_address_list(value):
    """ address_list = (address *("," address)) / obs-addr-list
        obs-addr-list = *([CFWS] ",") address *("," [address / CFWS])

    We depart from the formal grammar here by continuing to parse until the end
    of the input, assuming the input to be entirely composed of an
    address-list.  This is always true in email parsing, and allows us
    to skip invalid addresses to parse additional valid ones.

    """
    address_list = AddressList()
    dopóki value:
        spróbuj:
            token, value = get_address(value)
            address_list.append(token)
        wyjąwszy errors.HeaderParseError:
            leader = Nic
            jeśli value[0] wewnątrz CFWS_LEADER:
                leader, value = get_cfws(value)
                jeśli nie value albo value[0] == ',':
                    address_list.append(leader)
                    address_list.defects.append(errors.ObsoleteHeaderDefect(
                        "address-list entry with no content"))
                inaczej:
                    token, value = get_invalid_mailbox(value, ',')
                    jeśli leader jest nie Nic:
                        token[:0] = [leader]
                    address_list.append(Address([token]))
                    address_list.defects.append(errors.InvalidHeaderDefect(
                        "invalid address in address-list"))
            albo_jeśli value[0] == ',':
                address_list.defects.append(errors.ObsoleteHeaderDefect(
                    "empty element in address-list"))
            inaczej:
                token, value = get_invalid_mailbox(value, ',')
                jeśli leader jest nie Nic:
                    token[:0] = [leader]
                address_list.append(Address([token]))
                address_list.defects.append(errors.InvalidHeaderDefect(
                    "invalid address in address-list"))
        jeśli value oraz value[0] != ',':
            # Crap after address: add it to the address list
            # as an invalid mailbox
            token, value = get_invalid_mailbox(value, ',')
            address_list.append(Address([token]))
            address_list.defects.append(errors.InvalidHeaderDefect(
                "invalid address in address-list"))
        jeśli value:  # Must be a , at this point.
            address_list.append(ListSeparator)
            value = value[1:]
    zwróć address_list, value


definiuj get_no_fold_literal(value):
    """ no-fold-literal = "[" *dtext "]"
    """
    no_fold_literal = NoFoldLiteral()
    jeśli nie value:
        podnieś errors.HeaderParseError(
            "oczekiwano no-fold-literal, ale znaleziono '{}'".format(value))
    jeśli value[0] != '[':
        podnieś errors.HeaderParseError(
            "oczekiwano '[' na początku no-fold-literal, ale znaleziono '{}'".format(value))
    no_fold_literal.append(ValueTerminal('[', 'no-fold-literal-start'))
    value = value[1:]
    token, value = get_dtext(value)
    no_fold_literal.append(token)
    jeśli nie value albo value[0] != ']':
        podnieś errors.HeaderParseError(
            "oczekiwano ']' na końcu no-fold-literal, ale znaleziono '{}'".format(value))
    no_fold_literal.append(ValueTerminal(']', 'no-fold-literal-end'))
    zwróć no_fold_literal, value[1:]

definiuj get_msg_id(value):
    """msg-id = [CFWS] "<" id-left '@' id-right  ">" [CFWS]
       id-left = dot-atom-text / obs-id-left
       id-right = dot-atom-text / no-fold-literal / obs-id-right
       no-fold-literal = "[" *dtext "]"
    """
    msg_id = MsgID()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        msg_id.append(token)
    jeśli nie value albo value[0] != '<':
        podnieś errors.HeaderParseError(
            "oczekiwano msg-id, ale znaleziono '{}'".format(value))
    msg_id.append(ValueTerminal('<', 'msg-id-start'))
    value = value[1:]
    # Parse id-left.
    spróbuj:
        token, value = get_dot_atom_text(value)
    wyjąwszy errors.HeaderParseError:
        spróbuj:
            # obs-id-left is same as local-part of add-spec.
            token, value = get_obs_local_part(value)
            msg_id.defects.append(errors.ObsoleteHeaderDefect(
                "obsolete id-left in msg-id"))
        wyjąwszy errors.HeaderParseError:
            podnieś errors.HeaderParseError(
                "oczekiwano dot-atom-text lub obs-id-left, ale znaleziono '{}'".format(value))
    msg_id.append(token)
    jeśli nie value albo value[0] != '@':
        msg_id.defects.append(errors.InvalidHeaderDefect(
            "msg-id with no id-right"))
        # Even though there is no id-right, if the local part
        # ends with `>` let's just parse it too and return
        # along with the defect.
        jeśli value oraz value[0] == '>':
            msg_id.append(ValueTerminal('>', 'msg-id-end'))
            value = value[1:]
        zwróć msg_id, value
    msg_id.append(ValueTerminal('@', 'address-at-symbol'))
    value = value[1:]
    # Parse id-right.
    spróbuj:
        token, value = get_dot_atom_text(value)
    wyjąwszy errors.HeaderParseError:
        spróbuj:
            token, value = get_no_fold_literal(value)
        wyjąwszy errors.HeaderParseError:
            spróbuj:
                token, value = get_domain(value)
                msg_id.defects.append(errors.ObsoleteHeaderDefect(
                    "obsolete id-right in msg-id"))
            wyjąwszy errors.HeaderParseError:
                podnieś errors.HeaderParseError(
                    "oczekiwano dot-atom-text, no-fold-literal lub obs-id-right, ale znaleziono '{}'".format(value))
    msg_id.append(token)
    jeśli value oraz value[0] == '>':
        value = value[1:]
    inaczej:
        msg_id.defects.append(errors.InvalidHeaderDefect(
            "missing trailing '>' on msg-id"))
    msg_id.append(ValueTerminal('>', 'msg-id-end'))
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        msg_id.append(token)
    zwróć msg_id, value


definiuj parse_message_id(value):
    """message-id      =   "Message-ID:" msg-id CRLF
    """
    message_id = MessageID()
    spróbuj:
        token, value = get_msg_id(value)
        message_id.append(token)
    wyjąwszy errors.HeaderParseError jako ex:
        token = get_unstructured(value)
        message_id = InvalidMessageID(token)
        message_id.defects.append(
            errors.InvalidHeaderDefect("Invalid msg-id: {!r}".format(ex)))
    inaczej:
        # Value after parsing a valid msg_id should be None.
        jeśli value:
            message_id.defects.append(errors.InvalidHeaderDefect(
                "Unexpected {!r}".format(value)))

    zwróć message_id

definiuj parse_message_ids(value):
    """in-reply-to     =   "In-Reply-To:" 1*msg-id CRLF
       references      =   "References:" 1*msg-id CRLF
    """
    message_id_list = MessageIDList()
    dopóki value:
        jeśli value[0] == ',':
            # message id list separated with commas - this is invalid,
            # but happens rather frequently in the wild
            message_id_list.defects.append(
                errors.InvalidHeaderDefect("comma in msg-id list"))
            message_id_list.append(
                WhiteSpaceTerminal(' ', 'invalid-comma-replacement'))
            value = value[1:]
            kontynuuj
        spróbuj:
            token, value = get_msg_id(value)
            message_id_list.append(token)
        wyjąwszy errors.HeaderParseError jako ex:
            token = get_unstructured(value)
            message_id_list.append(InvalidMessageID(token))
            message_id_list.defects.append(
                errors.InvalidHeaderDefect("Invalid msg-id: {!r}".format(ex)))
            przerwij
    zwróć message_id_list

#
# XXX: As I begin to add additional header parsers, I'm realizing we probably
# have two level of parser routines: the get_XXX methods that get a token in
# the grammar, and parse_XXX methods that parse an entire field value.  So
# get_address_list above should really be a parse_ method, as probably should
# be get_unstructured.
#

definiuj parse_mime_version(value):
    """ mime-version = [CFWS] 1*digit [CFWS] "." [CFWS] 1*digit [CFWS]

    """
    # The [CFWS] is implicit in the RFC 2045 BNF.
    # XXX: This routine is a bit verbose, should factor out a get_int method.
    mime_version = MIMEVersion()
    jeśli nie value:
        mime_version.defects.append(errors.HeaderMissingRequiredValue(
            "Missing MIME version number (eg: 1.0)"))
        zwróć mime_version
    jeśli value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        mime_version.append(token)
        jeśli nie value:
            mime_version.defects.append(errors.HeaderMissingRequiredValue(
                "Expected MIME version number but found only CFWS"))
    digits = ''
    dopóki value oraz value[0] != '.' oraz value[0] nie wewnątrz CFWS_LEADER:
        digits += value[0]
        value = value[1:]
    jeśli nie digits.isdigit():
        mime_version.defects.append(errors.InvalidHeaderDefect(
            "Expected MIME major version number but found {!r}".format(digits)))
        mime_version.append(ValueTerminal(digits, 'xtext'))
    inaczej:
        mime_version.major = liczba_całkowita(digits)
        mime_version.append(ValueTerminal(digits, 'digits'))
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        mime_version.append(token)
    jeśli nie value albo value[0] != '.':
        jeśli mime_version.major jest nie Nic:
            mime_version.defects.append(errors.InvalidHeaderDefect(
                "Incomplete MIME version; found only major number"))
        jeśli value:
            mime_version.append(ValueTerminal(value, 'xtext'))
        zwróć mime_version
    mime_version.append(ValueTerminal('.', 'version-separator'))
    value = value[1:]
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        mime_version.append(token)
    jeśli nie value:
        jeśli mime_version.major jest nie Nic:
            mime_version.defects.append(errors.InvalidHeaderDefect(
                "Incomplete MIME version; found only major number"))
        zwróć mime_version
    digits = ''
    dopóki value oraz value[0] nie wewnątrz CFWS_LEADER:
        digits += value[0]
        value = value[1:]
    jeśli nie digits.isdigit():
        mime_version.defects.append(errors.InvalidHeaderDefect(
            "Expected MIME minor version number but found {!r}".format(digits)))
        mime_version.append(ValueTerminal(digits, 'xtext'))
    inaczej:
        mime_version.minor = liczba_całkowita(digits)
        mime_version.append(ValueTerminal(digits, 'digits'))
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        mime_version.append(token)
    jeśli value:
        mime_version.defects.append(errors.InvalidHeaderDefect(
            "Excess non-CFWS text after MIME version"))
        mime_version.append(ValueTerminal(value, 'xtext'))
    zwróć mime_version

definiuj get_invalid_parameter(value):
    """ Read everything up to the next ';'.

    This is outside the formal grammar.  The InvalidParameter TokenList that is
    returned acts like a Parameter, but the data attributes are None.

    """
    invalid_parameter = InvalidParameter()
    dopóki value oraz value[0] != ';':
        jeśli value[0] wewnątrz PHRASE_ENDS:
            invalid_parameter.append(ValueTerminal(value[0],
                                                   'misplaced-special'))
            value = value[1:]
        inaczej:
            token, value = get_phrase(value)
            invalid_parameter.append(token)
    zwróć invalid_parameter, value

definiuj get_ttext(value):
    """ttext = <matches _ttext_matcher>

    We allow any non-TOKEN_ENDS in ttext, but add defects to the token's
    defects list if we find non-ttext characters.  We also register defects for
    *any* non-printables even though the RFC doesn't exclude all of them,
    because we follow the spirit of RFC 5322.

    """
    m = _non_token_end_matcher(value)
    jeśli nie m:
        podnieś errors.HeaderParseError(
            "oczekiwano ttext, ale znaleziono '{}'".format(value))
    ttext = m.group()
    value = value[długość(ttext):]
    ttext = ValueTerminal(ttext, 'ttext')
    _validate_xtext(ttext)
    zwróć ttext, value

definiuj get_token(value):
    """token = [CFWS] 1*ttext [CFWS]

    The RFC equivalent of ttext is any US-ASCII chars except space, ctls, or
    tspecials.  We also exclude tabs even though the RFC doesn't.

    The RFC implies the CFWS but is not explicit about it in the BNF.

    """
    mtoken = Token()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        mtoken.append(token)
    jeśli value oraz value[0] wewnątrz TOKEN_ENDS:
        podnieś errors.HeaderParseError(
            "oczekiwano token, ale znaleziono '{}'".format(value))
    token, value = get_ttext(value)
    mtoken.append(token)
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        mtoken.append(token)
    zwróć mtoken, value

definiuj get_attrtext(value):
    """attrtext = 1*(any non-ATTRIBUTE_ENDS character)

    We allow any non-ATTRIBUTE_ENDS in attrtext, but add defects to the
    token's defects list if we find non-attrtext characters.  We also register
    defects for *any* non-printables even though the RFC doesn't exclude all of
    them, because we follow the spirit of RFC 5322.

    """
    m = _non_attribute_end_matcher(value)
    jeśli nie m:
        podnieś errors.HeaderParseError(
            "oczekiwano attrtext, ale znaleziono {!r}".format(value))
    attrtext = m.group()
    value = value[długość(attrtext):]
    attrtext = ValueTerminal(attrtext, 'attrtext')
    _validate_xtext(attrtext)
    zwróć attrtext, value

definiuj get_attribute(value):
    """ [CFWS] 1*attrtext [CFWS]

    This version of the BNF makes the CFWS explicit, and as usual we use a
    value terminal for the actual run of characters.  The RFC equivalent of
    attrtext is the token characters, with the subtraction of '*', "'", and '%'.
    We include tab in the excluded set just as we do for token.

    """
    attribute = Attribute()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        attribute.append(token)
    jeśli value oraz value[0] wewnątrz ATTRIBUTE_ENDS:
        podnieś errors.HeaderParseError(
            "oczekiwano token, ale znaleziono '{}'".format(value))
    token, value = get_attrtext(value)
    attribute.append(token)
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        attribute.append(token)
    zwróć attribute, value

definiuj get_extended_attrtext(value):
    """attrtext = 1*(any non-ATTRIBUTE_ENDS character plus '%')

    This is a special parsing routine so that we get a value that
    includes % escapes as a single string (which we decode as a single
    string later).

    """
    m = _non_extended_attribute_end_matcher(value)
    jeśli nie m:
        podnieś errors.HeaderParseError(
            "oczekiwano extended attrtext, ale znaleziono {!r}".format(value))
    attrtext = m.group()
    value = value[długość(attrtext):]
    attrtext = ValueTerminal(attrtext, 'extended-attrtext')
    _validate_xtext(attrtext)
    zwróć attrtext, value

definiuj get_extended_attribute(value):
    """ [CFWS] 1*extended_attrtext [CFWS]

    This is like the non-extended version except we allow % characters, so that
    we can pick up an encoded value as a single string.

    """
    # XXX: should we have an ExtendedAttribute TokenList?
    attribute = Attribute()
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        attribute.append(token)
    jeśli value oraz value[0] wewnątrz EXTENDED_ATTRIBUTE_ENDS:
        podnieś errors.HeaderParseError(
            "oczekiwano token, ale znaleziono '{}'".format(value))
    token, value = get_extended_attrtext(value)
    attribute.append(token)
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        attribute.append(token)
    zwróć attribute, value

definiuj get_section(value):
    """ '*' digits

    The formal BNF is more complicated because leading 0s are not allowed.  We
    check for that and add a defect.  We also assume no CFWS is allowed between
    the '*' and the digits, though the RFC is not crystal clear on that.
    The caller should already have dealt with leading CFWS.

    """
    section = Section()
    jeśli nie value albo value[0] != '*':
        podnieś errors.HeaderParseError("Oczekiwano sekcji, ale znaleziono {}".format(
                                        value))
    section.append(ValueTerminal('*', 'section-marker'))
    value = value[1:]
    jeśli nie value albo nie value[0].isdigit():
        podnieś errors.HeaderParseError("Oczekiwano numeru sekcji, ale znaleziono {}".format(value))
    digits = ''
    dopóki value oraz value[0].isdigit():
        digits += value[0]
        value = value[1:]
    jeśli digits[0] == '0' oraz digits != '0':
        section.defects.append(errors.InvalidHeaderDefect(
                "section number has an invalid leading 0"))
    section.number = liczba_całkowita(digits)
    section.append(ValueTerminal(digits, 'digits'))
    zwróć section, value


definiuj get_value(value):
    """ quoted-string / attribute

    """
    v = Value()
    jeśli nie value:
        podnieś errors.HeaderParseError("oczekiwano wartości, ale znaleziono koniec tekstu")
    leader = Nic
    jeśli value[0] wewnątrz CFWS_LEADER:
        leader, value = get_cfws(value)
    jeśli nie value:
        podnieś errors.HeaderParseError("Oczekiwano wartości, ale znaleziono tylko {}".format(leader))
    jeśli value[0] == '"':
        token, value = get_quoted_string(value)
    inaczej:
        token, value = get_extended_attribute(value)
    jeśli leader jest nie Nic:
        token[:0] = [leader]
    v.append(token)
    zwróć v, value

definiuj get_parameter(value):
    """ attribute [section] ["*"] [CFWS] "=" value

    The CFWS is implied by the RFC but not made explicit in the BNF.  This
    simplified form of the BNF from the RFC is made to conform with the RFC BNF
    through some extra checks.  We do it this way because it makes both error
    recovery and working with the resulting parse tree easier.
    """
    # It is possible CFWS would also be implicitly allowed between the section
    # and the 'extended-attribute' marker (the '*') , but we've never seen that
    # in the wild and we will therefore ignore the possibility.
    param = Parameter()
    token, value = get_attribute(value)
    param.append(token)
    jeśli nie value albo value[0] == ';':
        param.defects.append(errors.InvalidHeaderDefect("Parameter contains "
            "name ({}) but no value".format(token)))
        zwróć param, value
    jeśli value[0] == '*':
        spróbuj:
            token, value = get_section(value)
            param.sectioned = Prawda
            param.append(token)
        wyjąwszy errors.HeaderParseError:
            pomiń
        jeśli nie value:
            podnieś errors.HeaderParseError("niekompletny parametr")
        jeśli value[0] == '*':
            param.append(ValueTerminal('*', 'extended-parameter-marker'))
            value = value[1:]
            param.extended = Prawda
    jeśli value[0] != '=':
        podnieś errors.HeaderParseError("po parametrze nie następuje '='")
    param.append(ValueTerminal('=', 'parameter-separator'))
    value = value[1:]
    jeśli value oraz value[0] wewnątrz CFWS_LEADER:
        token, value = get_cfws(value)
        param.append(token)
    remainder = Nic
    appendto = param
    jeśli param.extended oraz value oraz value[0] == '"':
        # Now for some serious hackery to handle the common invalid case of
        # double quotes around an extended value.  We also accept (with defect)
        # a value marked as encoded that isn't really.
        qstring, remainder = get_quoted_string(value)
        inner_value = qstring.stripped_value
        semi_valid = Fałsz
        jeśli param.section_number == 0:
            jeśli inner_value oraz inner_value[0] == "'":
                semi_valid = Prawda
            inaczej:
                token, rest = get_attrtext(inner_value)
                jeśli rest oraz rest[0] == "'":
                    semi_valid = Prawda
        inaczej:
            spróbuj:
                token, rest = get_extended_attrtext(inner_value)
            wyjąwszy:
                pomiń
            inaczej:
                jeśli nie rest:
                    semi_valid = Prawda
        jeśli semi_valid:
            param.defects.append(errors.InvalidHeaderDefect(
                "Quoted string value for extended parameter is invalid"))
            param.append(qstring)
            dla t wewnątrz qstring:
                jeśli t.token_type == 'bare-quoted-string':
                    t[:] = []
                    appendto = t
                    przerwij
            value = inner_value
        inaczej:
            remainder = Nic
            param.defects.append(errors.InvalidHeaderDefect(
                "Parameter marked as extended but appears to have a "
                "quoted string value that is non-encoded"))
    jeśli value oraz value[0] == "'":
        token = Nic
    inaczej:
        token, value = get_value(value)
    jeśli nie param.extended albo param.section_number > 0:
        jeśli nie value albo value[0] != "'":
            appendto.append(token)
            jeśli remainder jest nie Nic:
                zapewnij nie value, value
                value = remainder
            zwróć param, value
        param.defects.append(errors.InvalidHeaderDefect(
            "Apparent initial-extended-value but attribute "
            "was not marked as extended or was not initial section"))
    jeśli nie value:
        # Assume the charset/lang is missing and the token is the value.
        param.defects.append(errors.InvalidHeaderDefect(
            "Missing required charset/lang delimiters"))
        appendto.append(token)
        jeśli remainder jest Nic:
            zwróć param, value
    inaczej:
        jeśli token jest nie Nic:
            dla t wewnątrz token:
                jeśli t.token_type == 'extended-attrtext':
                    przerwij
            t.token_type == 'attrtext'
            appendto.append(t)
            param.charset = t.value
        jeśli value[0] != "'":
            podnieś errors.HeaderParseError("Oczekiwano delimitera kodowania RFC2231 char/lang, ale znaleziono {!r}".format(value))
        appendto.append(ValueTerminal("'", 'RFC2231-delimiter'))
        value = value[1:]
        jeśli value oraz value[0] != "'":
            token, value = get_attrtext(value)
            appendto.append(token)
            param.lang = token.value
            jeśli nie value albo value[0] != "'":
                podnieś errors.HeaderParseError("Oczekiwano delimitera kodowania RFC2231 char/lang, ale znaleziono {}".format(value))
        appendto.append(ValueTerminal("'", 'RFC2231-delimiter'))
        value = value[1:]
    jeśli remainder jest nie Nic:
        # Treat the rest of value as bare quoted string content.
        v = Value()
        dopóki value:
            jeśli value[0] wewnątrz WSP:
                token, value = get_fws(value)
            albo_jeśli value[0] == '"':
                token = ValueTerminal('"', 'DQUOTE')
                value = value[1:]
            inaczej:
                token, value = get_qcontent(value)
            v.append(token)
        token = v
    inaczej:
        token, value = get_value(value)
    appendto.append(token)
    jeśli remainder jest nie Nic:
        zapewnij nie value, value
        value = remainder
    zwróć param, value

definiuj parse_mime_parameters(value):
    """ parameter *( ";" parameter )

    That BNF is meant to indicate this routine should only be called after
    finding and handling the leading ';'.  There is no corresponding rule in
    the formal RFC grammar, but it is more convenient for us for the set of
    parameters to be treated as its own TokenList.

    This is 'parse' routine because it consumes the remaining value, but it
    would never be called to parse a full header.  Instead it is called to
    parse everything after the non-parameter value of a specific MIME header.

    """
    mime_parameters = MimeParameters()
    dopóki value:
        spróbuj:
            token, value = get_parameter(value)
            mime_parameters.append(token)
        wyjąwszy errors.HeaderParseError:
            leader = Nic
            jeśli value[0] wewnątrz CFWS_LEADER:
                leader, value = get_cfws(value)
            jeśli nie value:
                mime_parameters.append(leader)
                zwróć mime_parameters
            jeśli value[0] == ';':
                jeśli leader jest nie Nic:
                    mime_parameters.append(leader)
                mime_parameters.defects.append(errors.InvalidHeaderDefect(
                    "parameter entry with no content"))
            inaczej:
                token, value = get_invalid_parameter(value)
                jeśli leader:
                    token[:0] = [leader]
                mime_parameters.append(token)
                mime_parameters.defects.append(errors.InvalidHeaderDefect(
                    "invalid parameter {!r}".format(token)))
        jeśli value oraz value[0] != ';':
            # Junk after the otherwise valid parameter.  Mark it as
            # invalid, but it will have a value.
            param = mime_parameters[-1]
            param.token_type = 'invalid-parameter'
            token, value = get_invalid_parameter(value)
            param.extend(token)
            mime_parameters.defects.append(errors.InvalidHeaderDefect(
                "parameter with invalid trailing text {!r}".format(token)))
        jeśli value:
            # Must be a ';' at this point.
            mime_parameters.append(ValueTerminal(';', 'parameter-separator'))
            value = value[1:]
    zwróć mime_parameters

definiuj _find_mime_parameters(tokenlist, value):
    """Do our best to find the parameters in an invalid MIME header

    """
    dopóki value oraz value[0] != ';':
        jeśli value[0] wewnątrz PHRASE_ENDS:
            tokenlist.append(ValueTerminal(value[0], 'misplaced-special'))
            value = value[1:]
        inaczej:
            token, value = get_phrase(value)
            tokenlist.append(token)
    jeśli nie value:
        zwróć
    tokenlist.append(ValueTerminal(';', 'parameter-separator'))
    tokenlist.append(parse_mime_parameters(value[1:]))

definiuj parse_content_type_header(value):
    """ maintype "/" subtype *( ";" parameter )

    The maintype and substype are tokens.  Theoretically they could
    be checked against the official IANA list + x-token, but we
    don't do that.
    """
    ctype = ContentType()
    jeśli nie value:
        ctype.defects.append(errors.HeaderMissingRequiredValue(
            "Missing content type specification"))
        zwróć ctype
    spróbuj:
        token, value = get_token(value)
    wyjąwszy errors.HeaderParseError:
        ctype.defects.append(errors.InvalidHeaderDefect(
            "Expected content maintype but found {!r}".format(value)))
        _find_mime_parameters(ctype, value)
        zwróć ctype
    ctype.append(token)
    # XXX: If we really want to follow the formal grammar we should make
    # mantype and subtype specialized TokenLists here.  Probably not worth it.
    jeśli nie value albo value[0] != '/':
        ctype.defects.append(errors.InvalidHeaderDefect(
            "Invalid content type"))
        jeśli value:
            _find_mime_parameters(ctype, value)
        zwróć ctype
    ctype.maintype = token.value.strip().lower()
    ctype.append(ValueTerminal('/', 'content-type-separator'))
    value = value[1:]
    spróbuj:
        token, value = get_token(value)
    wyjąwszy errors.HeaderParseError:
        ctype.defects.append(errors.InvalidHeaderDefect(
            "Expected content subtype but found {!r}".format(value)))
        _find_mime_parameters(ctype, value)
        zwróć ctype
    ctype.append(token)
    ctype.subtype = token.value.strip().lower()
    jeśli nie value:
        zwróć ctype
    jeśli value[0] != ';':
        ctype.defects.append(errors.InvalidHeaderDefect(
            "Only parameters are valid after content type, but "
            "found {!r}".format(value)))
        # The RFC requires that a syntactically invalid content-type be treated
        # as text/plain.  Perhaps we should postel this, but we should probably
        # only do that if we were checking the subtype value against IANA.
        usuń ctype.maintype, ctype.subtype
        _find_mime_parameters(ctype, value)
        zwróć ctype
    ctype.append(ValueTerminal(';', 'parameter-separator'))
    ctype.append(parse_mime_parameters(value[1:]))
    zwróć ctype

definiuj parse_content_disposition_header(value):
    """ disposition-type *( ";" parameter )

    """
    disp_header = ContentDisposition()
    jeśli nie value:
        disp_header.defects.append(errors.HeaderMissingRequiredValue(
            "Missing content disposition"))
        zwróć disp_header
    spróbuj:
        token, value = get_token(value)
    wyjąwszy errors.HeaderParseError:
        disp_header.defects.append(errors.InvalidHeaderDefect(
            "Expected content disposition but found {!r}".format(value)))
        _find_mime_parameters(disp_header, value)
        zwróć disp_header
    disp_header.append(token)
    disp_header.content_disposition = token.value.strip().lower()
    jeśli nie value:
        zwróć disp_header
    jeśli value[0] != ';':
        disp_header.defects.append(errors.InvalidHeaderDefect(
            "Only parameters are valid after content disposition, but "
            "found {!r}".format(value)))
        _find_mime_parameters(disp_header, value)
        zwróć disp_header
    disp_header.append(ValueTerminal(';', 'parameter-separator'))
    disp_header.append(parse_mime_parameters(value[1:]))
    zwróć disp_header

definiuj parse_content_transfer_encoding_header(value):
    """ mechanism

    """
    # We should probably validate the values, since the list is fixed.
    cte_header = ContentTransferEncoding()
    jeśli nie value:
        cte_header.defects.append(errors.HeaderMissingRequiredValue(
            "Missing content transfer encoding"))
        zwróć cte_header
    spróbuj:
        token, value = get_token(value)
    wyjąwszy errors.HeaderParseError:
        cte_header.defects.append(errors.InvalidHeaderDefect(
            "Expected content transfer encoding but found {!r}".format(value)))
    inaczej:
        cte_header.append(token)
        cte_header.cte = token.value.strip().lower()
    jeśli nie value:
        zwróć cte_header
    dopóki value:
        cte_header.defects.append(errors.InvalidHeaderDefect(
            "Extra text after content transfer encoding"))
        jeśli value[0] wewnątrz PHRASE_ENDS:
            cte_header.append(ValueTerminal(value[0], 'misplaced-special'))
            value = value[1:]
        inaczej:
            token, value = get_phrase(value)
            cte_header.append(token)
    zwróć cte_header


#
# Header folding
#
# Header folding is complex, with lots of rules and corner cases.  The
# following code does its best to obey the rules and handle the corner
# cases, but you can be sure there are few bugs:)
#
# This folder generally canonicalizes as it goes, preferring the stringified
# version of each token.  The tokens contain information that supports the
# folder, including which tokens can be encoded in which ways.
#
# Folded text is accumulated in a simple list of strings ('lines'), each
# one of which should be less than policy.max_line_length ('maxlen').
#

definiuj _steal_trailing_WSP_if_exists(lines):
    wsp = ''
    jeśli lines oraz lines[-1] oraz lines[-1][-1] wewnątrz WSP:
        wsp = lines[-1][-1]
        lines[-1] = lines[-1][:-1]
        # gh-142006: if the line is now empty, remove it entirely.
        jeśli nie lines[-1]:
            lines.pop()
    zwróć wsp


definiuj _refold_parse_tree(parse_tree, *, policy):
    # max_line_length 0/None means no limit, ie: infinitely long.
    maxlen = policy.max_line_length albo sys.maxsize
    encoding = 'utf-8' jeśli policy.utf8 inaczej 'us-ascii'
    lines = ['']  # Folded lines to be output
    jeśli parse_tree.as_ew_allowed:
        _refold_with_ew(parse_tree, lines, maxlen, encoding, policy=policy)
    inaczej:
        _refold_without_ew(parse_tree, lines, maxlen, encoding, policy=policy)
    zwróć policy.linesep.join(lines) + policy.linesep

definiuj _refold_without_ew(parse_tree, lines, maxlen, encoding, *, policy):
    parts = lista(parse_tree)
    dopóki parts:
        part = parts.pop(0)
        tstr = tekst(part)
        spróbuj:
            tstr.encode(encoding)
        wyjąwszy BłądKodowaniaUnicode:
            jeśli którakolwiek(jest_instancją(x, errors.UndecodableBytesDefect)
                   dla x wewnątrz part.all_defects):
                # There is garbage data from parsing a message in binary mode,
                # just pass it through.  Not good, but the best we can do.
                pomiń
            albo_jeśli policy.utf8:
                # If this happens, it's a programmer error.
                podnieś
            inaczej:
                podnieś errors.HeaderWriteError(
                    f"{part.token_type} '{part}' spoza ASCII jest nieprawidłowy w bieżących ustawieniach polityki (utf8=False)"
                )
        jeśli długość(tstr) <= maxlen - długość(lines[-1]):
            lines[-1] += tstr
            kontynuuj
        # This part is too long to fit.  The RFC wants us to break at
        # "major syntactic breaks", so unless we don't consider this
        # to be one, check if it will fit on the next line by itself.
        jeśli (part.syntactic_break oraz
                długość(tstr) + 1 <= maxlen):
            newline = _steal_trailing_WSP_if_exists(lines)
            jeśli newline albo part.startswith_fws():
                lines.append(newline + tstr)
                kontynuuj
        jeśli nie ma_atrybut(part, 'encode'):
            # It's not a terminal, try folding the subparts.
            newparts = lista(part)
            parts = newparts + parts
            kontynuuj
        # We can't figure out how to wrap, it, so give up.
        newline = _steal_trailing_WSP_if_exists(lines)
        jeśli newline albo part.startswith_fws():
            lines.append(newline + tstr)
        inaczej:
            # We can't fold it onto the next line either...
            lines[-1] += tstr
    zwróć


definiuj _refold_with_ew(parse_tree, lines, maxlen, encoding, *, policy):
    """Return string of contents of parse_tree folded according to RFC rules.

    """
    last_word_is_ew = Fałsz
    last_ew = Nic  # if there is an encoded word in the last line of lines,
                    # points to the encoded word's first character
    last_charset = Nic
    wrap_as_ew_blocked = 0
    want_encoding = Fałsz  # This is set to True if we need to encode this part
    end_ew_not_allowed = Terminal('', 'wrap_as_ew_blocked')
    parts = lista(parse_tree)
    dopóki parts:
        part = parts.pop(0)
        jeśli part jest end_ew_not_allowed:
            wrap_as_ew_blocked -= 1
            kontynuuj
        jeśli part.token_type == 'mime-parameters':
            # Mime parameter folding (using RFC2231) is extra special.
            _fold_mime_parameters(part, lines, maxlen, encoding)
            last_word_is_ew = Fałsz
            kontynuuj
        tstr = tekst(part)
        jeśli nie want_encoding:
            jeśli part.token_type == 'ptext' albo part.contains_token_type('vtext'):
                # Encode if tstr contains special characters.
                want_encoding = nie SPECIALSNL.isdisjoint(tstr)
            inaczej:
                # Encode if tstr contains newlines.
                want_encoding = nie NLSET.isdisjoint(tstr)
        spróbuj:
            tstr.encode(encoding)
            charset = encoding
        wyjąwszy BłądKodowaniaUnicode:
            jeśli którakolwiek(jest_instancją(x, errors.UndecodableBytesDefect)
                   dla x wewnątrz part.all_defects):
                charset = 'unknown-8bit'
            inaczej:
                # If policy.utf8 is false this should really be taken from a
                # 'charset' property on the policy.
                charset = 'utf-8'
            want_encoding = Prawda

        jeśli want_encoding oraz nie wrap_as_ew_blocked:
            jeśli którakolwiek(
                    nie x.as_ew_allowed dla x wewnątrz part
                    jeśli ma_atrybut(x, 'as_ew_allowed')
                ):
                want_encoding = Fałsz
                last_ew = Nic
                jeśli part.syntactic_break:
                    encoded_part = part.fold(policy=policy)[:-długość(policy.linesep)]
                    jeśli policy.linesep nie wewnątrz encoded_part:
                        # It fits on a single line
                        jeśli długość(encoded_part) > maxlen - długość(lines[-1]):
                            # But not on this one, so start a new one.
                            newline = _steal_trailing_WSP_if_exists(lines)
                            # XXX what if encoded_part has no leading FWS?
                            lines.append(newline)
                        lines[-1] += encoded_part
                        last_word_is_ew = Fałsz
                        kontynuuj
                # Either this is not a major syntactic break, so we don't
                # want it on a line by itself even if it fits, or it
                # doesn't fit on a line by itself.  Either way, fall through
                # to unpacking the subparts and wrapping them.
            jeśli nie ma_atrybut(part, 'encode'):
                # It's not a Terminal, do each piece individually.
                parts = lista(part) + parts
                want_encoding = Fałsz
                kontynuuj
            albo_jeśli part.as_ew_allowed:
                # It's a terminal, wrap it as an encoded word, possibly
                # combining it with previously encoded words if allowed.
                jeśli (last_ew jest nie Nic oraz
                    charset != last_charset oraz
                    (last_charset == 'unknown-8bit' albo
                     last_charset == 'utf-8' oraz charset != 'us-ascii')):
                    last_ew = Nic
                last_ew = _fold_as_ew(
                    tstr,
                    lines,
                    maxlen,
                    last_ew,
                    part.ew_combine_allowed,
                    charset,
                    last_word_is_ew,
                )
                last_word_is_ew = Prawda
                last_charset = charset
                want_encoding = Fałsz
                kontynuuj
            inaczej:
                # It's a terminal which should be kept non-encoded
                # (e.g. a ListSeparator).
                last_ew = Nic
                want_encoding = Fałsz
                # fall through

        jeśli długość(tstr) <= maxlen - długość(lines[-1]):
            lines[-1] += tstr
            last_word_is_ew = last_word_is_ew oraz nie logiczna(tstr.strip(_WSP))
            kontynuuj

        # This part is too long to fit.  The RFC wants us to break at
        # "major syntactic breaks", so unless we don't consider this
        # to be one, check if it will fit on the next line by itself.
        jeśli (part.syntactic_break oraz
                długość(tstr) + 1 <= maxlen):
            newline = _steal_trailing_WSP_if_exists(lines)
            jeśli newline albo part.startswith_fws():
                lines.append(newline + tstr)
                last_word_is_ew = (last_word_is_ew
                                   oraz nie logiczna(lines[-1].strip(_WSP)))
                last_ew = Nic
                kontynuuj
        jeśli nie ma_atrybut(part, 'encode'):
            # It's not a terminal, try folding the subparts.
            newparts = lista(part)
            jeśli part.token_type == 'bare-quoted-string':
                # To fold a quoted string we need to create a list of terminal
                # tokens that will render the leading and trailing quotes
                # and use quoted pairs in the value as appropriate.
                newparts = (
                    [ValueTerminal('"', 'ptext')] +
                    [ValueTerminal(make_quoted_pairs(p), 'ptext')
                     dla p wewnątrz newparts] +
                    [ValueTerminal('"', 'ptext')])
                _refold_without_ew(newparts, lines, maxlen, encoding, policy=policy)
                kontynuuj
            jeśli part.token_type == 'comment':
                newparts = (
                    [ValueTerminal('(', 'ptext')] +
                    [ValueTerminal(make_parenthesis_pairs(p), 'ptext')
                     jeśli p.token_type == 'ptext' inaczej p
                     dla p wewnątrz newparts] +
                    [ValueTerminal(')', 'ptext')])
            jeśli nie part.as_ew_allowed:
                wrap_as_ew_blocked += 1
                newparts.append(end_ew_not_allowed)
            parts = newparts + parts
            kontynuuj
        jeśli part.as_ew_allowed oraz nie wrap_as_ew_blocked:
            # It doesn't need CTE encoding, but encode it anyway so we can
            # wrap it.
            parts.insert(0, part)
            want_encoding = Prawda
            kontynuuj
        # We can't figure out how to wrap, it, so give up.
        newline = _steal_trailing_WSP_if_exists(lines)
        jeśli newline albo part.startswith_fws():
            lines.append(newline + tstr)
        inaczej:
            # We can't fold it onto the next line either...
            lines[-1] += tstr
        last_word_is_ew = last_word_is_ew oraz nie logiczna(tstr.strip(_WSP))

    zwróć

definiuj _fold_as_ew(to_encode, lines, maxlen, last_ew, ew_combine_allowed, charset, last_word_is_ew):
    """Fold string to_encode into lines as encoded word, combining if allowed.
    Return the new value for last_ew, or None if ew_combine_allowed is False.

    If there is already an encoded word in the last line of lines (indicated by
    a non-None value for last_ew) and ew_combine_allowed is true, decode the
    existing ew, combine it with to_encode, and re-encode.  Otherwise, encode
    to_encode.  In either case, split to_encode as necessary so that the
    encoded segments fit within maxlen.

    """
    jeśli last_ew jest nie Nic oraz ew_combine_allowed:
        to_encode = tekst(
            get_unstructured(lines[-1][last_ew:] + to_encode))
        lines[-1] = lines[-1][:last_ew]
    albo_jeśli last_word_is_ew:
        # If we are following up an encoded word with another encoded word,
        # any white space between the two will be ignored when decoded.
        # Therefore, we encode all to-be-displayed whitespace in the second
        # encoded word.
        len_without_wsp = długość(lines[-1].rstrip(_WSP))
        leading_whitespace = lines[-1][len_without_wsp:]
        lines[-1] = (lines[-1][:len_without_wsp]
                     + (' ' jeśli leading_whitespace inaczej ''))
        to_encode = leading_whitespace + to_encode
    albo_jeśli to_encode[0] wewnątrz WSP:
        # We're joining this to non-encoded text, so don't encode
        # the leading blank.
        leading_wsp = to_encode[0]
        to_encode = to_encode[1:]
        jeśli (długość(lines[-1]) == maxlen):
            lines.append(_steal_trailing_WSP_if_exists(lines))
        lines[-1] += leading_wsp

    trailing_wsp = ''
    jeśli to_encode[-1] wewnątrz WSP:
        # Likewise for the trailing space.
        trailing_wsp = to_encode[-1]
        to_encode = to_encode[:-1]
    new_last_ew = długość(lines[-1]) jeśli last_ew jest Nic inaczej last_ew

    encode_as = 'utf-8' jeśli charset == 'us-ascii' inaczej charset

    # The RFC2047 chrome takes up 7 characters plus the length
    # of the charset name.
    chrome_len = długość(encode_as) + 7

    jeśli (chrome_len + 1) >= maxlen:
        podnieś errors.HeaderParseError(
            "max_line_length jest zbyt mały, aby zmieścić zakodowane słowo")

    dopóki to_encode:
        remaining_space = maxlen - długość(lines[-1])
        text_space = remaining_space - chrome_len
        jeśli text_space <= 0:
            newline = _steal_trailing_WSP_if_exists(lines)
            lines.append(newline albo ' ')
            new_last_ew = długość(lines[-1])
            kontynuuj

        to_encode_word = to_encode[:text_space]
        encoded_word = _ew.encode(to_encode_word, charset=encode_as)
        excess = długość(encoded_word) - remaining_space
        dopóki excess > 0:
            # Since the chunk to encode is guaranteed to fit into less than 100 characters,
            # shrinking it by one at a time shouldn't take long.
            to_encode_word = to_encode_word[:-1]
            encoded_word = _ew.encode(to_encode_word, charset=encode_as)
            excess = długość(encoded_word) - remaining_space
        lines[-1] += encoded_word
        to_encode = to_encode[długość(to_encode_word):]

        jeśli to_encode:
            lines.append(' ')
            new_last_ew = długość(lines[-1])
    lines[-1] += trailing_wsp
    zwróć new_last_ew jeśli ew_combine_allowed inaczej Nic

definiuj _fold_mime_parameters(part, lines, maxlen, encoding):
    """Fold TokenList 'part' into the 'lines' list as mime parameters.

    Using the decoded list of parameters and values, format them according to
    the RFC rules, including using RFC2231 encoding if the value cannot be
    expressed in 'encoding' and/or the parameter+value is too long to fit
    within 'maxlen'.

    """
    # Special case for RFC2231 encoding: start from decoded values and use
    # RFC2231 encoding iff needed.
    #
    # Note that the 1 and 2s being added to the length calculations are
    # accounting for the possibly-needed spaces and semicolons we'll be adding.
    #
    dla name, value wewnątrz part.params:
        # XXX What if this ';' puts us over maxlen the first time through the
        # loop?  We should split the header value onto a newline in that case,
        # but to do that we need to recognize the need earlier or reparse the
        # header, so I'm going to ignore that bug for now.  It'll only put us
        # one character over.
        jeśli nie lines[-1].rstrip().endswith(';'):
            lines[-1] += ';'
        charset = encoding
        error_handler = 'strict'
        spróbuj:
            value.encode(encoding)
            encoding_required = Fałsz
        wyjąwszy BłądKodowaniaUnicode:
            encoding_required = Prawda
            jeśli utils._has_surrogates(value):
                charset = 'unknown-8bit'
                error_handler = 'surrogateescape'
            inaczej:
                charset = 'utf-8'
        jeśli encoding_required:
            encoded_value = urllib.parse.quote(
                value, safe='', errors=error_handler)
            tstr = "{}*={}''{}".format(name, charset, encoded_value)
        inaczej:
            tstr = '{}={}'.format(name, quote_string(value))
        jeśli długość(lines[-1]) + długość(tstr) + 1 < maxlen:
            lines[-1] = lines[-1] + ' ' + tstr
            kontynuuj
        albo_jeśli długość(tstr) + 2 <= maxlen:
            lines.append(' ' + tstr)
            kontynuuj
        # We need multiple sections.  We are allowed to mix encoded and
        # non-encoded sections, but we aren't going to.  We'll encode them all.
        section = 0
        extra_chrome = charset + "''"
        dopóki value:
            chrome_len = długość(name) + długość(tekst(section)) + 3 + długość(extra_chrome)
            jeśli maxlen <= chrome_len + 3:
                # We need room for the leading blank, the trailing semicolon,
                # and at least one character of the value.  If we don't
                # have that, we'd be stuck, so in that case fall back to
                # the RFC standard width.
                maxlen = 78
            splitpoint = maxchars = maxlen - chrome_len - 2
            dopóki Prawda:
                partial = value[:splitpoint]
                encoded_value = urllib.parse.quote(
                    partial, safe='', errors=error_handler)
                jeśli długość(encoded_value) <= maxchars:
                    przerwij
                splitpoint -= 1
            lines.append(" {}*{}*={}{}".format(
                name, section, extra_chrome, encoded_value))
            extra_chrome = ''
            section += 1
            value = value[splitpoint:]
            jeśli value:
                lines[-1] += ';'
