"""Representing and manipulating email headers via custom objects.

This module provides an implementation of the HeaderRegistry API.
The implementation is designed to flexibly follow RFC5322 rules.
"""
od email importuj utils
od email importuj errors
od email importuj _header_value_parser jako parser

klasa Address:

    definiuj __init__(self, display_name='', username='', domain='', addr_spec=Nic):
        """Create an object representing a full email address.

        An address can have a 'display_name', a 'username', and a 'domain'.  In
        addition to specifying the username and domain separately, they may be
        specified together by using the addr_spec keyword *instead of* the
        username and domain keywords.  If an addr_spec string is specified it
        must be properly quoted according to RFC 5322 rules; an error will be
        raised if it is not.

        An Address object has display_name, username, domain, and addr_spec
        attributes, all of which are read-only.  The addr_spec and the string
        value of the object are both quoted according to RFC5322 rules, but
        without any Content Transfer Encoding.

        """

        inputs = ''.join(filtruj(Nic, (display_name, username, domain, addr_spec)))
        jeśli '\r' wewnątrz inputs albo '\n' wewnątrz inputs:
            podnieś BłądWartości("nieprawidłowe argumenty; części adresu nie mogą zawierać CR lub LF")

        # This clause with its potential 'raise' may only happen when an
        # application program creates an Address object using an addr_spec
        # keyword.  The email library code itself must always supply username
        # and domain.
        jeśli addr_spec jest nie Nic:
            jeśli username albo domain:
                podnieś BłądTypu("addrspec podano, gdy username i/lub domain również podano")
            a_s, rest = parser.get_addr_spec(addr_spec)
            jeśli rest:
                podnieś BłądWartości("Nieprawidłowy addr_spec; tylko '{}' można sparsować z '{}'".format(
                                    a_s, addr_spec))
            jeśli a_s.all_defects:
                podnieś a_s.all_defects[0]
            username = a_s.local_part
            domain = a_s.domain
        self._display_name = display_name
        self._username = username
        self._domain = domain

    @właściwość
    definiuj display_name(self):
        zwróć self._display_name

    @właściwość
    definiuj username(self):
        zwróć self._username

    @właściwość
    definiuj domain(self):
        zwróć self._domain

    @właściwość
    definiuj addr_spec(self):
        """The addr_spec (username@domain) portion of the address, quoted
        according to RFC 5322 rules, but with no Content Transfer Encoding.
        """
        lp = self.username
        jeśli nie parser.DOT_ATOM_ENDS.isdisjoint(lp):
            lp = parser.quote_string(lp)
        jeśli self.domain:
            zwróć lp + '@' + self.domain
        jeśli nie lp:
            zwróć '<>'
        zwróć lp

    definiuj __repr__(self):
        zwróć "{}(display_name={!r}, username={!r}, domain={!r})".format(
                        self.__class__.__name__,
                        self.display_name, self.username, self.domain)

    definiuj __str__(self):
        disp = self.display_name
        jeśli nie parser.SPECIALS.isdisjoint(disp):
            disp = parser.quote_string(disp)
        jeśli disp:
            addr_spec = '' jeśli self.addr_spec=='<>' inaczej self.addr_spec
            zwróć "{} <{}>".format(disp, addr_spec)
        zwróć self.addr_spec

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Address):
            zwróć Niezaimplementowane
        zwróć (self.display_name == other.display_name oraz
                self.username == other.username oraz
                self.domain == other.domain)


klasa Group:

    definiuj __init__(self, display_name=Nic, addresses=Nic):
        """Create an object representing an address group.

        An address group consists of a display_name followed by colon and a
        list of addresses (see Address) terminated by a semi-colon.  The Group
        is created by specifying a display_name and a possibly empty list of
        Address objects.  A Group can also be used to represent a single
        address that is not in a group, which is convenient when manipulating
        lists that are a combination of Groups and individual Addresses.  In
        this case the display_name should be set to None.  In particular, the
        string representation of a Group whose display_name is None is the same
        as the Address object, if there is one and only one Address object in
        the addresses list.

        """
        self._display_name = display_name
        self._addresses = krotka(addresses) jeśli addresses inaczej krotka()

    @właściwość
    definiuj display_name(self):
        zwróć self._display_name

    @właściwość
    definiuj addresses(self):
        zwróć self._addresses

    definiuj __repr__(self):
        zwróć "{}(display_name={!r}, addresses={!r}".format(
                 self.__class__.__name__,
                 self.display_name, self.addresses)

    definiuj __str__(self):
        jeśli self.display_name jest Nic oraz długość(self.addresses)==1:
            zwróć tekst(self.addresses[0])
        disp = self.display_name
        jeśli disp jest nie Nic oraz nie parser.SPECIALS.isdisjoint(disp):
            disp = parser.quote_string(disp)
        adrstr = ", ".join(tekst(x) dla x wewnątrz self.addresses)
        adrstr = ' ' + adrstr jeśli adrstr inaczej adrstr
        zwróć "{}:{};".format(disp, adrstr)

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Group):
            zwróć Niezaimplementowane
        zwróć (self.display_name == other.display_name oraz
                self.addresses == other.addresses)


# Header Classes #

klasa BaseHeader(tekst):

    """Base class for message headers.

    Implements generic behavior and provides tools for subclasses.

    A subclass must define a classmethod named 'parse' that takes an unfolded
    value string and a dictionary as its arguments.  The dictionary will
    contain one key, 'defects', initialized to an empty list.  After the call
    the dictionary must contain two additional keys: parse_tree, set to the
    parse tree obtained from parsing the header, and 'decoded', set to the
    string value of the idealized representation of the data from the value.
    (That is, encoded words are decoded, and values that have canonical
    representations are so represented.)

    The defects key is intended to collect parsing defects, which the message
    parser will subsequently dispose of as appropriate.  The parser should not,
    insofar as practical, raise any errors.  Defects should be added to the
    list instead.  The standard header parsers register defects for RFC
    compliance issues, for obsolete RFC syntax, and for unrecoverable parsing
    errors.

    The parse method may add additional keys to the dictionary.  In this case
    the subclass must define an 'init' method, which will be passed the
    dictionary as its keyword arguments.  The method should use (usually by
    setting them as the value of similarly named attributes) and remove all the
    extra keys added by its parse method, and then use super to call its parent
    class with the remaining arguments and keywords.

    The subclass should also make sure that a 'max_count' attribute is defined
    that is either None or 1. XXX: need to better define this API.

    """

    definiuj __new__(cls, name, value):
        kwds = {'defects': []}
        cls.parse(value, kwds)
        jeśli utils._has_surrogates(kwds['decoded']):
            kwds['decoded'] = utils._sanitize(kwds['decoded'])
        self = tekst.__new__(cls, kwds['decoded'])
        usuń kwds['decoded']
        self.init(name, **kwds)
        zwróć self

    definiuj init(self, name, *, parse_tree, defects):
        self._name = name
        self._parse_tree = parse_tree
        self._defects = defects

    @właściwość
    definiuj name(self):
        zwróć self._name

    @właściwość
    definiuj defects(self):
        zwróć krotka(self._defects)

    definiuj __reduce__(self):
        zwróć (
            _reconstruct_header,
            (
                self.__class__.__name__,
                self.__class__.__bases__,
                tekst(self),
            ),
            self.__getstate__())

    @metoda_klasowa
    definiuj _reconstruct(cls, value):
        zwróć tekst.__new__(cls, value)

    definiuj fold(self, *, policy):
        """Fold header according to policy.

        The parsed representation of the header is folded according to
        RFC5322 rules, as modified by the policy.  If the parse tree
        contains surrogateescaped bytes, the bytes are CTE encoded using
        the charset 'unknown-8bit".

        Any non-ASCII characters in the parse tree are CTE encoded using
        charset utf-8. XXX: make this a policy setting.

        The returned value is an ASCII-only string possibly containing linesep
        characters, and ending with a linesep character.  The string includes
        the header name and the ': ' separator.

        """
        # At some point we need to put fws here if it was in the source.
        header = parser.Header([
            parser.HeaderLabel([
                parser.ValueTerminal(self.name, 'header-name'),
                parser.ValueTerminal(':', 'header-sep')]),
            ])
        jeśli self._parse_tree:
            header.append(
                parser.CFWSList([parser.WhiteSpaceTerminal(' ', 'fws')]))
        header.append(self._parse_tree)
        zwróć header.fold(policy=policy)


definiuj _reconstruct_header(cls_name, bases, value):
    zwróć rodzaj(cls_name, bases, {})._reconstruct(value)


klasa UnstructuredHeader:

    max_count = Nic
    value_parser = metoda_statyczna(parser.get_unstructured)

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        kwds['parse_tree'] = cls.value_parser(value)
        kwds['decoded'] = tekst(kwds['parse_tree'])


klasa UniqueUnstructuredHeader(UnstructuredHeader):

    max_count = 1


klasa DateHeader:

    """Header whose value consists of a single timestamp.

    Provides an additional attribute, datetime, which is either an aware
    datetime using a timezone, or a naive datetime if the timezone
    in the input string is -0000.  Also accepts a datetime as input.
    The 'value' attribute is the normalized form of the timestamp,
    which means it is the output of format_datetime on the datetime.
    """

    max_count = Nic

    # This is used only for folding, not for creating 'decoded'.
    value_parser = metoda_statyczna(parser.get_unstructured)

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        jeśli nie value:
            kwds['defects'].append(errors.HeaderMissingRequiredValue())
            kwds['datetime'] = Nic
            kwds['decoded'] = ''
            kwds['parse_tree'] = parser.TokenList()
            zwróć
        jeśli jest_instancją(value, tekst):
            kwds['decoded'] = value
            spróbuj:
                value = utils.parsedate_to_datetime(value)
            wyjąwszy BłądWartości:
                kwds['defects'].append(errors.InvalidDateDefect('Invalid date value or format'))
                kwds['datetime'] = Nic
                kwds['parse_tree'] = parser.TokenList()
                zwróć
        kwds['datetime'] = value
        kwds['decoded'] = utils.format_datetime(kwds['datetime'])
        kwds['parse_tree'] = cls.value_parser(kwds['decoded'])

    definiuj init(self, *args, **kw):
        self._datetime = kw.pop('datetime')
        nadklasa().init(*args, **kw)

    @właściwość
    definiuj datetime(self):
        zwróć self._datetime


klasa UniqueDateHeader(DateHeader):

    max_count = 1


klasa AddressHeader:

    max_count = Nic

    @metoda_statyczna
    definiuj value_parser(value):
        address_list, value = parser.get_address_list(value)
        zapewnij nie value, 'this should not happen'
        zwróć address_list

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        jeśli jest_instancją(value, tekst):
            # We are translating here from the RFC language (address/mailbox)
            # to our API language (group/address).
            kwds['parse_tree'] = address_list = cls.value_parser(value)
            groups = []
            dla addr wewnątrz address_list.addresses:
                groups.append(Group(addr.display_name,
                                    [Address(mb.display_name albo '',
                                             mb.local_part albo '',
                                             mb.domain albo '')
                                     dla mb wewnątrz addr.all_mailboxes]))
            defects = lista(address_list.all_defects)
        inaczej:
            # Assume it is Address/Group stuff
            jeśli nie ma_atrybut(value, '__iter__'):
                value = [value]
            groups = [Group(Nic, [item]) jeśli nie ma_atrybut(item, 'addresses')
                                          inaczej item
                                    dla item wewnątrz value]
            defects = []
        kwds['groups'] = groups
        kwds['defects'] = defects
        kwds['decoded'] = ', '.join([tekst(item) dla item wewnątrz groups])
        jeśli 'parse_tree' nie wewnątrz kwds:
            kwds['parse_tree'] = cls.value_parser(kwds['decoded'])

    definiuj init(self, *args, **kw):
        self._groups = krotka(kw.pop('groups'))
        self._addresses = Nic
        nadklasa().init(*args, **kw)

    @właściwość
    definiuj groups(self):
        zwróć self._groups

    @właściwość
    definiuj addresses(self):
        jeśli self._addresses jest Nic:
            self._addresses = krotka(address dla group wewnątrz self._groups
                                            dla address wewnątrz group.addresses)
        zwróć self._addresses


klasa UniqueAddressHeader(AddressHeader):

    max_count = 1


klasa SingleAddressHeader(AddressHeader):

    @właściwość
    definiuj address(self):
        jeśli długość(self.addresses)!=1:
            podnieś BłądWartości(("wartość nagłówka z pojedynczym adresem {} nie jest pojedynczym adresem").format(self.name))
        zwróć self.addresses[0]


klasa UniqueSingleAddressHeader(SingleAddressHeader):

    max_count = 1


klasa MIMEVersionHeader:

    max_count = 1

    value_parser = metoda_statyczna(parser.parse_mime_version)

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        kwds['parse_tree'] = parse_tree = cls.value_parser(value)
        kwds['decoded'] = tekst(parse_tree)
        kwds['defects'].extend(parse_tree.all_defects)
        kwds['major'] = Nic jeśli parse_tree.minor jest Nic inaczej parse_tree.major
        kwds['minor'] = parse_tree.minor
        jeśli parse_tree.minor jest nie Nic:
            kwds['version'] = '{}.{}'.format(kwds['major'], kwds['minor'])
        inaczej:
            kwds['version'] = Nic

    definiuj init(self, *args, **kw):
        self._version = kw.pop('version')
        self._major = kw.pop('major')
        self._minor = kw.pop('minor')
        nadklasa().init(*args, **kw)

    @właściwość
    definiuj major(self):
        zwróć self._major

    @właściwość
    definiuj minor(self):
        zwróć self._minor

    @właściwość
    definiuj version(self):
        zwróć self._version


klasa ParameterizedMIMEHeader:

    # Mixin that handles the params dict.  Must be subclassed and
    # a property value_parser for the specific header provided.

    max_count = 1

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        kwds['parse_tree'] = parse_tree = cls.value_parser(value)
        kwds['decoded'] = tekst(parse_tree)
        kwds['defects'].extend(parse_tree.all_defects)
        jeśli parse_tree.params jest Nic:
            kwds['params'] = {}
        inaczej:
            # The MIME RFCs specify that parameter ordering is arbitrary.
            kwds['params'] = {utils._sanitize(name).lower():
                                    utils._sanitize(value)
                               dla name, value wewnątrz parse_tree.params}

    definiuj init(self, *args, **kw):
        self._params = kw.pop('params')
        nadklasa().init(*args, **kw)

    @właściwość
    definiuj params(self):
        zwróć słownik_stały(self._params)


klasa ContentTypeHeader(ParameterizedMIMEHeader):

    value_parser = metoda_statyczna(parser.parse_content_type_header)

    definiuj init(self, *args, **kw):
        nadklasa().init(*args, **kw)
        self._maintype = utils._sanitize(self._parse_tree.maintype)
        self._subtype = utils._sanitize(self._parse_tree.subtype)

    @właściwość
    definiuj maintype(self):
        zwróć self._maintype

    @właściwość
    definiuj subtype(self):
        zwróć self._subtype

    @właściwość
    definiuj content_type(self):
        zwróć self.maintype + '/' + self.subtype


klasa ContentDispositionHeader(ParameterizedMIMEHeader):

    value_parser = metoda_statyczna(parser.parse_content_disposition_header)

    definiuj init(self, *args, **kw):
        nadklasa().init(*args, **kw)
        cd = self._parse_tree.content_disposition
        self._content_disposition = cd jeśli cd jest Nic inaczej utils._sanitize(cd)

    @właściwość
    definiuj content_disposition(self):
        zwróć self._content_disposition


klasa ContentTransferEncodingHeader:

    max_count = 1

    value_parser = metoda_statyczna(parser.parse_content_transfer_encoding_header)

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        kwds['parse_tree'] = parse_tree = cls.value_parser(value)
        kwds['decoded'] = tekst(parse_tree)
        kwds['defects'].extend(parse_tree.all_defects)

    definiuj init(self, *args, **kw):
        nadklasa().init(*args, **kw)
        self._cte = utils._sanitize(self._parse_tree.cte)

    @właściwość
    definiuj cte(self):
        zwróć self._cte


klasa MessageIDHeader:

    max_count = 1
    value_parser = metoda_statyczna(parser.parse_message_id)

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        kwds['parse_tree'] = parse_tree = cls.value_parser(value)
        kwds['decoded'] = tekst(parse_tree)
        kwds['defects'].extend(parse_tree.all_defects)


klasa ReferencesHeader:

    max_count = 1
    value_parser = metoda_statyczna(parser.parse_message_ids)

    @metoda_klasowa
    definiuj parse(cls, value, kwds):
        kwds['parse_tree'] = parse_tree = cls.value_parser(value)
        kwds['decoded'] = tekst(parse_tree)
        kwds['defects'].extend(parse_tree.all_defects)


# The header factory #

_default_header_map = {
    'subject':                      UniqueUnstructuredHeader,
    'date':                         UniqueDateHeader,
    'resent-date':                  DateHeader,
    'orig-date':                    UniqueDateHeader,
    'sender':                       UniqueSingleAddressHeader,
    'resent-sender':                SingleAddressHeader,
    'to':                           UniqueAddressHeader,
    'resent-to':                    AddressHeader,
    'cc':                           UniqueAddressHeader,
    'resent-cc':                    AddressHeader,
    'bcc':                          UniqueAddressHeader,
    'resent-bcc':                   AddressHeader,
    'from':                         UniqueAddressHeader,
    'resent-from':                  AddressHeader,
    'reply-to':                     UniqueAddressHeader,
    'mime-version':                 MIMEVersionHeader,
    'content-type':                 ContentTypeHeader,
    'content-disposition':          ContentDispositionHeader,
    'content-transfer-encoding':    ContentTransferEncodingHeader,
    'message-id':                   MessageIDHeader,
    'in-reply-to':                  ReferencesHeader,
    'references':                   ReferencesHeader,
    }

klasa HeaderRegistry:

    """A header_factory and header registry."""

    definiuj __init__(self, base_class=BaseHeader, default_class=UnstructuredHeader,
                       use_default_map=Prawda):
        """Create a header_factory that works with the Policy API.

        base_class is the class that will be the last class in the created
        header class's __bases__ list.  default_class is the class that will be
        used if "name" (see __call__) does not appear in the registry.
        use_default_map controls whether or not the default mapping of names to
        specialized classes is copied in to the registry when the factory is
        created.  The default is True.

        """
        self.registry = {}
        self.base_class = base_class
        self.default_class = default_class
        jeśli use_default_map:
            self.registry.update(_default_header_map)

    definiuj map_to_type(self, name, cls):
        """Register cls as the specialized class for handling "name" headers.

        """
        self.registry[name.lower()] = cls

    definiuj __getitem__(self, name):
        cls = self.registry.get(name.lower(), self.default_class)
        zwróć rodzaj('_'+cls.__name__, (cls, self.base_class), {})

    definiuj __call__(self, name, value):
        """Create a header instance for header 'name' from 'value'.

        Creates a header instance by creating a specialized class for parsing
        and representing the specified header by combining the factory
        base_class with a specialized class from the registry or the
        default_class, and passing the name and value to the constructed
        class's constructor.

        """
        zwróć self[name](name, value)
