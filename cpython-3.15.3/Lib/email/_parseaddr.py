# Copyright (C) 2002 Python Software Foundation
# Contact: email-sig@python.org

"""Email address parsing code.

Lifted directly from rfc822.py.  This should eventually be rewritten.
"""

__all__ = [
    'mktime_tz',
    'parsedate',
    'parsedate_tz',
    'quote',
    ]

importuj time

SPACE = ' '
EMPTYSTRING = ''
COMMASPACE = ', '

# Parse a date field
_monthnames = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul',
               'aug', 'sep', 'oct', 'nov', 'dec',
               'january', 'february', 'march', 'april', 'may', 'june', 'july',
               'august', 'september', 'october', 'november', 'december']

_daynames = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']

# The timezone table does not include the military time zones defined
# in RFC822, other than Z.  According to RFC1123, the description in
# RFC822 gets the signs wrong, so we can't rely on any such time
# zones.  RFC1123 recommends that numeric timezone indicators be used
# instead of timezone names.

_timezones = {'UT':0, 'UTC':0, 'GMT':0, 'Z':0,
              'AST': -400, 'ADT': -300,  # Atlantic (used in Canada)
              'EST': -500, 'EDT': -400,  # Eastern
              'CST': -600, 'CDT': -500,  # Central
              'MST': -700, 'MDT': -600,  # Mountain
              'PST': -800, 'PDT': -700   # Pacific
              }


definiuj parsedate_tz(data):
    """Convert a date string to a time tuple.

    Accounts for military timezones.
    """
    res = _parsedate_tz(data)
    jeśli nie res:
        zwróć
    jeśli res[9] jest Nic:
        res[9] = 0
    zwróć krotka(res)

definiuj _parsedate_tz(data):
    """Convert date to extended time tuple.

    The last (additional) element is the time zone offset in seconds, except if
    the timezone was specified as -0000.  In that case the last element is
    None.  This indicates a UTC timestamp that explicitly disclaims knowledge of
    the source timezone, as opposed to a +0000 timestamp that indicates the
    source timezone really was UTC.

    """
    jeśli nie data:
        zwróć Nic
    data = data.split()
    jeśli nie data:  # This happens for whitespace-only input.
        zwróć Nic
    # The FWS after the comma after the day-of-week is optional, so search and
    # adjust for this.
    jeśli data[0].endswith(',') albo data[0].lower() wewnątrz _daynames:
        # There's a dayname here. Skip it
        usuń data[0]
    inaczej:
        i = data[0].rfind(',')
        jeśli i >= 0:
            data[0] = data[0][i+1:]
    jeśli długość(data) == 3: # RFC 850 date, deprecated
        stuff = data[0].split('-')
        jeśli długość(stuff) == 3:
            data = stuff + data[1:]
    jeśli długość(data) == 4:
        s = data[3]
        i = s.find('+')
        jeśli i == -1:
            i = s.find('-')
        jeśli i > 0:
            data[3:] = [s[:i], s[i:]]
        inaczej:
            data.append('') # Dummy tz
    jeśli długość(data) < 5:
        zwróć Nic
    data = data[:5]
    [dd, mm, yy, tm, tz] = data
    jeśli nie (dd oraz mm oraz yy):
        zwróć Nic
    mm = mm.lower()
    jeśli mm nie wewnątrz _monthnames:
        dd, mm = mm, dd.lower()
        jeśli mm nie wewnątrz _monthnames:
            zwróć Nic
    mm = _monthnames.index(mm) + 1
    jeśli mm > 12:
        mm -= 12
    jeśli dd[-1] == ',':
        dd = dd[:-1]
    i = yy.find(':')
    jeśli i > 0:
        yy, tm = tm, yy
    jeśli yy[-1] == ',':
        yy = yy[:-1]
        jeśli nie yy:
            zwróć Nic
    jeśli nie yy[0].isdigit():
        yy, tz = tz, yy
    jeśli tm[-1] == ',':
        tm = tm[:-1]
    tm = tm.split(':')
    jeśli długość(tm) == 2:
        [thh, tmm] = tm
        tss = '0'
    albo_jeśli długość(tm) == 3:
        [thh, tmm, tss] = tm
    albo_jeśli długość(tm) == 1 oraz '.' wewnątrz tm[0]:
        # Some non-compliant MUAs use '.' to separate time elements.
        tm = tm[0].split('.')
        jeśli długość(tm) == 2:
            [thh, tmm] = tm
            tss = 0
        albo_jeśli długość(tm) == 3:
            [thh, tmm, tss] = tm
        inaczej:
            zwróć Nic
    inaczej:
        zwróć Nic
    spróbuj:
        yy = liczba_całkowita(yy)
        dd = liczba_całkowita(dd)
        thh = liczba_całkowita(thh)
        tmm = liczba_całkowita(tmm)
        tss = liczba_całkowita(tss)
    wyjąwszy BłądWartości:
        zwróć Nic
    # Check for a yy specified in two-digit format, then convert it to the
    # appropriate four-digit format, according to the POSIX standard. RFC 822
    # calls for a two-digit yy, but RFC 2822 (which obsoletes RFC 822) already
    # mandated a 4-digit yy, and RFC 5322 (which obsoletes RFC 2822) continues
    # this requirement. For more information, see the documentation for
    # the time module.
    jeśli yy < 100:
        # The year is between 1969 and 1999 (inclusive).
        jeśli yy > 68:
            yy += 1900
        # The year is between 2000 and 2068 (inclusive).
        inaczej:
            yy += 2000
    tzoffset = Nic
    tz = tz.upper()
    jeśli tz wewnątrz _timezones:
        tzoffset = _timezones[tz]
    inaczej:
        spróbuj:
            tzoffset = liczba_całkowita(tz)
        wyjąwszy BłądWartości:
            pomiń
        jeśli tzoffset==0 oraz tz.startswith('-'):
            tzoffset = Nic
    # Convert a timezone offset into seconds ; -0500 -> -18000
    jeśli tzoffset:
        jeśli tzoffset < 0:
            tzsign = -1
            tzoffset = -tzoffset
        inaczej:
            tzsign = 1
        tzoffset = tzsign * ( (tzoffset//100)*3600 + (tzoffset % 100)*60)
    # Daylight Saving Time flag is set to -1, since DST is unknown.
    zwróć [yy, mm, dd, thh, tmm, tss, 0, 1, -1, tzoffset]


definiuj parsedate(data):
    """Convert a time string to a time tuple."""
    t = parsedate_tz(data)
    jeśli jest_instancją(t, krotka):
        zwróć t[:9]
    inaczej:
        zwróć t


definiuj mktime_tz(data):
    """Turn a 10-tuple as returned by parsedate_tz() into a POSIX timestamp."""
    jeśli data[9] jest Nic:
        # No zone info, so localtime is better assumption than GMT
        zwróć time.mktime(data[:8] + (-1,))
    inaczej:
        # Delay the import, since mktime_tz is rarely used
        importuj calendar

        t = calendar.timegm(data)
        zwróć t - data[9]


definiuj quote(str):
    """Prepare string to be used in a quoted string.

    Turns backslash and double quote characters into quoted pairs.  These
    are the only characters that need to be quoted inside a quoted string.
    Does not add the surrounding double quotes.
    """
    zwróć str.replace('\\', '\\\\').replace('"', '\\"')


klasa AddrlistClass:
    """Address parser class by Ben Escoto.

    To understand what this class does, it helps to have a copy of RFC 2822 in
    front of you.

    Note: this class interface is deprecated and may be removed in the future.
    Use email.utils.AddressList instead.
    """

    definiuj __init__(self, field):
        """Initialize a new instance.

        'field' is an unparsed address header field, containing
        one or more addresses.
        """
        self.specials = '()<>@,:;.\"[]'
        self.pos = 0
        self.LWS = ' \t'
        self.CR = '\r\n'
        self.FWS = self.LWS + self.CR
        self.atomends = self.specials + self.LWS + self.CR
        # Note that RFC 2822 section 4.1 introduced '.' as obs-phrase to handle
        # existing practice (periods in display names), even though it was not
        # allowed in RFC 822. RFC 5322 section 4.1 (which obsoletes RFC 2822)
        # continues this requirement. We must recognize obsolete syntax, so
        # allow dots in phrases.
        self.phraseends = self.atomends.replace('.', '')
        self.field = field
        self.commentlist = []

    definiuj gotonext(self):
        """Skip white space and extract comments."""
        wslist = []
        dopóki self.pos < długość(self.field):
            jeśli self.field[self.pos] wewnątrz self.LWS + '\n\r':
                jeśli self.field[self.pos] nie wewnątrz '\n\r':
                    wslist.append(self.field[self.pos])
                self.pos += 1
            albo_jeśli self.field[self.pos] == '(':
                self.commentlist.append(self.getcomment())
            inaczej:
                przerwij
        zwróć EMPTYSTRING.join(wslist)

    definiuj getaddrlist(self):
        """Parse all addresses.

        Returns a list containing all of the addresses.
        """
        result = []
        dopóki self.pos < długość(self.field):
            ad = self.getaddress()
            jeśli ad:
                result += ad
            inaczej:
                result.append(('', ''))
        zwróć result

    definiuj getaddress(self):
        """Parse the next address."""
        self.commentlist = []
        self.gotonext()

        oldpos = self.pos
        oldcl = self.commentlist
        plist = self.getphraselist()

        self.gotonext()
        returnlist = []

        jeśli self.pos >= długość(self.field):
            # Bad email address technically, no domain.
            jeśli plist:
                returnlist = [(SPACE.join(self.commentlist), plist[0])]

        albo_jeśli self.field[self.pos] wewnątrz '.@':
            # email address is just an addrspec
            # this isn't very efficient since we start over
            self.pos = oldpos
            self.commentlist = oldcl
            addrspec = self.getaddrspec()
            returnlist = [(SPACE.join(self.commentlist), addrspec)]

        albo_jeśli self.field[self.pos] == ':':
            # address is a group
            returnlist = []

            fieldlen = długość(self.field)
            self.pos += 1
            dopóki self.pos < długość(self.field):
                self.gotonext()
                jeśli self.pos < fieldlen oraz self.field[self.pos] == ';':
                    self.pos += 1
                    przerwij
                returnlist = returnlist + self.getaddress()

        albo_jeśli self.field[self.pos] == '<':
            # Address is a phrase then a route addr
            routeaddr = self.getrouteaddr()

            jeśli self.commentlist:
                returnlist = [(SPACE.join(plist) + ' (' +
                               ' '.join(self.commentlist) + ')', routeaddr)]
            inaczej:
                returnlist = [(SPACE.join(plist), routeaddr)]

        inaczej:
            jeśli plist:
                returnlist = [(SPACE.join(self.commentlist), plist[0])]
            albo_jeśli self.field[self.pos] wewnątrz self.specials:
                self.pos += 1

        self.gotonext()
        jeśli self.pos < długość(self.field) oraz self.field[self.pos] == ',':
            self.pos += 1
        zwróć returnlist

    definiuj getrouteaddr(self):
        """Parse a route address (Return-path value).

        This method just skips all the route stuff and returns the addrspec.
        """
        jeśli self.field[self.pos] != '<':
            zwróć

        expectroute = Fałsz
        self.pos += 1
        self.gotonext()
        adlist = ''
        dopóki self.pos < długość(self.field):
            jeśli expectroute:
                self.getdomain()
                expectroute = Fałsz
            albo_jeśli self.field[self.pos] == '>':
                self.pos += 1
                przerwij
            albo_jeśli self.field[self.pos] == '@':
                self.pos += 1
                expectroute = Prawda
            albo_jeśli self.field[self.pos] == ':':
                self.pos += 1
            inaczej:
                adlist = self.getaddrspec()
                self.pos += 1
                przerwij
            self.gotonext()

        zwróć adlist

    definiuj getaddrspec(self):
        """Parse an RFC 2822 addr-spec."""
        aslist = []

        self.gotonext()
        dopóki self.pos < długość(self.field):
            preserve_ws = Prawda
            jeśli self.field[self.pos] == '.':
                jeśli aslist oraz nie aslist[-1].strip():
                    aslist.pop()
                aslist.append('.')
                self.pos += 1
                preserve_ws = Fałsz
            albo_jeśli self.field[self.pos] == '"':
                aslist.append('"%s"' % quote(self.getquote()))
            albo_jeśli self.field[self.pos] wewnątrz self.atomends:
                jeśli aslist oraz nie aslist[-1].strip():
                    aslist.pop()
                przerwij
            inaczej:
                aslist.append(self.getatom())
            ws = self.gotonext()
            jeśli preserve_ws oraz ws:
                aslist.append(ws)

        jeśli self.pos >= długość(self.field) albo self.field[self.pos] != '@':
            zwróć EMPTYSTRING.join(aslist)

        aslist.append('@')
        self.pos += 1
        self.gotonext()
        domain = self.getdomain()
        jeśli nie domain:
            # Invalid domain, return an empty address instead of returning a
            # local part to denote failed parsing.
            zwróć EMPTYSTRING
        zwróć EMPTYSTRING.join(aslist) + domain

    definiuj getdomain(self):
        """Get the complete domain name from an address."""
        sdlist = []
        dopóki self.pos < długość(self.field):
            jeśli self.field[self.pos] wewnątrz self.LWS:
                self.pos += 1
            albo_jeśli self.field[self.pos] == '(':
                self.commentlist.append(self.getcomment())
            albo_jeśli self.field[self.pos] == '[':
                sdlist.append(self.getdomainliteral())
            albo_jeśli self.field[self.pos] == '.':
                self.pos += 1
                sdlist.append('.')
            albo_jeśli self.field[self.pos] == '@':
                # bpo-34155: Don't parse domains with two `@` like
                # `a@malicious.org@important.com`.
                zwróć EMPTYSTRING
            albo_jeśli self.field[self.pos] wewnątrz self.atomends:
                przerwij
            inaczej:
                sdlist.append(self.getatom())
        zwróć EMPTYSTRING.join(sdlist)

    definiuj getdelimited(self, beginchar, endchars, allowcomments=Prawda):
        """Parse a header fragment delimited by special characters.

        'beginchar' is the start character for the fragment.
        If self is not looking at an instance of 'beginchar' then
        getdelimited returns the empty string.

        'endchars' is a sequence of allowable end-delimiting characters.
        Parsing stops when one of these is encountered.

        If 'allowcomments' is non-zero, embedded RFC 2822 comments are allowed
        within the parsed fragment.
        """
        jeśli self.field[self.pos] != beginchar:
            zwróć ''

        slist = ['']
        quote = Fałsz
        self.pos += 1
        dopóki self.pos < długość(self.field):
            jeśli quote:
                slist.append(self.field[self.pos])
                quote = Fałsz
            albo_jeśli self.field[self.pos] wewnątrz endchars:
                self.pos += 1
                przerwij
            albo_jeśli allowcomments oraz self.field[self.pos] == '(':
                slist.append(self.getcomment())
                kontynuuj        # have already advanced pos from getcomment
            albo_jeśli self.field[self.pos] == '\\':
                quote = Prawda
            inaczej:
                slist.append(self.field[self.pos])
            self.pos += 1

        zwróć EMPTYSTRING.join(slist)

    definiuj getquote(self):
        """Get a quote-delimited fragment from self's field."""
        zwróć self.getdelimited('"', '"\r', Fałsz)

    definiuj getcomment(self):
        """Get a parenthesis-delimited fragment from self's field."""
        zwróć self.getdelimited('(', ')\r', Prawda)

    definiuj getdomainliteral(self):
        """Parse an RFC 2822 domain-literal."""
        zwróć '[%s]' % self.getdelimited('[', ']\r', Fałsz)

    definiuj getatom(self, atomends=Nic):
        """Parse an RFC 2822 atom.

        Optional atomends specifies a different set of end token delimiters
        (the default is to use self.atomends).  This is used e.g. in
        getphraselist() since phrase endings must not include the '.' (which
        is legal in phrases)."""
        atomlist = ['']
        jeśli atomends jest Nic:
            atomends = self.atomends

        dopóki self.pos < długość(self.field):
            jeśli self.field[self.pos] wewnątrz atomends:
                przerwij
            inaczej:
                atomlist.append(self.field[self.pos])
            self.pos += 1

        zwróć EMPTYSTRING.join(atomlist)

    definiuj getphraselist(self):
        """Parse a sequence of RFC 2822 phrases.

        A phrase is a sequence of words, which are in turn either RFC 2822
        atoms or quoted-strings.  Phrases are canonicalized by squeezing all
        runs of continuous whitespace into one space.
        """
        plist = []

        dopóki self.pos < długość(self.field):
            jeśli self.field[self.pos] wewnątrz self.FWS:
                self.pos += 1
            albo_jeśli self.field[self.pos] == '"':
                plist.append(self.getquote())
            albo_jeśli self.field[self.pos] == '(':
                self.commentlist.append(self.getcomment())
            albo_jeśli self.field[self.pos] wewnątrz self.phraseends:
                przerwij
            inaczej:
                plist.append(self.getatom(self.phraseends))

        zwróć plist

klasa AddressList(AddrlistClass):
    """An AddressList encapsulates a list of parsed RFC 2822 addresses."""
    definiuj __init__(self, field):
        AddrlistClass.__init__(self, field)
        jeśli field:
            self.addresslist = self.getaddrlist()
        inaczej:
            self.addresslist = []

    definiuj __len__(self):
        zwróć długość(self.addresslist)

    definiuj __add__(self, other):
        # Set union
        newaddr = AddressList(Nic)
        newaddr.addresslist = self.addresslist[:]
        dla x wewnątrz other.addresslist:
            jeśli nie x wewnątrz self.addresslist:
                newaddr.addresslist.append(x)
        zwróć newaddr

    definiuj __iadd__(self, other):
        # Set union, in-place
        dla x wewnątrz other.addresslist:
            jeśli nie x wewnątrz self.addresslist:
                self.addresslist.append(x)
        zwróć self

    definiuj __sub__(self, other):
        # Set difference
        newaddr = AddressList(Nic)
        dla x wewnątrz self.addresslist:
            jeśli nie x wewnątrz other.addresslist:
                newaddr.addresslist.append(x)
        zwróć newaddr

    definiuj __isub__(self, other):
        # Set difference, in-place
        dla x wewnątrz other.addresslist:
            jeśli x wewnątrz self.addresslist:
                self.addresslist.remove(x)
        zwróć self

    definiuj __getitem__(self, index):
        # Make indexing, slices, and 'in' work
        zwróć self.addresslist[index]
