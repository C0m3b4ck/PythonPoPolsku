####
# Copyright 2000 by Timothy O'Malley <timo@alum.mit.edu>
#
#                All Rights Reserved
#
# Permission to use, copy, modify, and distribute this software
# and its documentation for any purpose and without fee is hereby
# granted, provided that the above copyright notice appear in all
# copies and that both that copyright notice and this permission
# notice appear in supporting documentation, and that the name of
# Timothy O'Malley  not be used in advertising or publicity
# pertaining to distribution of the software without specific, written
# prior permission.
#
# Timothy O'Malley DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS
# SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY
# AND FITNESS, IN NO EVENT SHALL Timothy O'Malley BE LIABLE FOR
# ANY SPECIAL, INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
# WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
# WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS
# ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR
# PERFORMANCE OF THIS SOFTWARE.
#
####
#
# Id: Cookie.py,v 2.29 2000/08/23 05:28:49 timo Exp
#   by Timothy O'Malley <timo@alum.mit.edu>
#
#  Cookie.py is a Python module for the handling of HTTP
#  cookies as a Python dictionary.  See RFC 2109 for more
#  information on cookies.
#
#  The original idea to treat Cookies as a dictionary came from
#  Dave Mitchell (davem@magnet.com) in 1995, when he released the
#  first version of nscookie.py.
#
####

r"""
Here's a sample session to show how to use this module.
At the moment, this is the only documentation.

The Basics
----------

Importing is easy...

   >>> from http import cookies

Most of the time you start by creating a cookie.

   >>> C = cookies.SimpleCookie()

Once you've created your Cookie, you can add values just as if it were
a dictionary.

   >>> C = cookies.SimpleCookie()
   >>> C["fig"] = "newton"
   >>> C["sugar"] = "wafer"
   >>> C.output()
   'Set-Cookie: fig=newton\r\nSet-Cookie: sugar=wafer'

Notice that the printable representation of a Cookie is the
appropriate format for a Set-Cookie: header.  This is the
default behavior.  You can change the header and printed
attributes by using the .output() function

   >>> C = cookies.SimpleCookie()
   >>> C["rocky"] = "road"
   >>> C["rocky"]["path"] = "/cookie"
   >>> print(C.output(header="Cookie:"))
   Cookie: rocky=road; Path=/cookie
   >>> print(C.output(attrs=[], header="Cookie:"))
   Cookie: rocky=road

The load() method of a Cookie extracts cookies from a string.  In a
CGI script, you would use this method to extract the cookies from the
HTTP_COOKIE environment variable.

   >>> C = cookies.SimpleCookie()
   >>> C.load("chips=ahoy; vienna=finger")
   >>> C.output()
   'Set-Cookie: chips=ahoy\r\nSet-Cookie: vienna=finger'

The load() method is darn-tootin smart about identifying cookies
within a string.  Escaped quotation marks, nested semicolons, and other
such trickeries do not confuse it.

   >>> C = cookies.SimpleCookie()
   >>> C.load('keebler="E=everybody; L=\\"Loves\\"; fudge=;";')
   >>> print(C)
   Set-Cookie: keebler="E=everybody; L=\"Loves\"; fudge=;"

Each element of the Cookie also supports all of the RFC 2109
Cookie attributes.  Here's an example which sets the Path
attribute.

   >>> C = cookies.SimpleCookie()
   >>> C["oreo"] = "doublestuff"
   >>> C["oreo"]["path"] = "/"
   >>> print(C)
   Set-Cookie: oreo=doublestuff; Path=/

Each dictionary element has a 'value' attribute, which gives you
back the value associated with the key.

   >>> C = cookies.SimpleCookie()
   >>> C["twix"] = "none for you"
   >>> C["twix"].value
   'none for you'

The SimpleCookie expects that all values should be standard strings.
Just to be sure, SimpleCookie invokes the str() builtin to convert
the value to a string, when the values are set dictionary-style.

   >>> C = cookies.SimpleCookie()
   >>> C["number"] = 7
   >>> C["string"] = "seven"
   >>> C["number"].value
   '7'
   >>> C["string"].value
   'seven'
   >>> C.output()
   'Set-Cookie: number=7\r\nSet-Cookie: string=seven'

Finis.
"""

#
# Import our required modules
#
importuj re
importuj string
importuj types
lazy importuj warnings

__all__ = ["CookieError", "BaseCookie", "SimpleCookie"]

_nulljoin = ''.join
_semispacejoin = '; '.join
_spacejoin = ' '.join

#
# Define an exception visible to External modules
#
klasa CookieError(Wyjątek):
    pomiń


# These quoting routines conform to the RFC2109 specification, which in
# turn references the character definitions from RFC2068.  They provide
# a two-way quoting algorithm.  Any non-text character is translated
# into a 4 character sequence: a forward-slash followed by the
# three-digit octal equivalent of the character.  Any '\' or '"' is
# quoted with a preceding '\' slash.
# Because of the way browsers really handle cookies (as opposed to what
# the RFC says) we also encode "," and ";".
#
# These are taken from RFC2068 and RFC2109.
#       _LegalChars       is the list of chars which don't require "'s
#       _Translator       hash-table for fast quoting
#
_LegalChars = string.ascii_letters + string.digits + "!#$%&'*+-.^_`|~:"
_UnescapedChars = _LegalChars + ' ()/<=>?@[]{}'

_Translator = {n: '\\%03o' % n
               dla n wewnątrz zbiór(zakres(256)) - zbiór(przekształć(kod_znaku, _UnescapedChars))}
_Translator.update({
    kod_znaku('"'): '\\"',
    kod_znaku('\\'): '\\\\',
})

_is_legal_key = re.compile('[%s]+' % re.escape(_LegalChars)).fullmatch
_control_character_re = re.compile(r'[\x00-\x1F\x7F]')


definiuj _has_control_character(*val):
    """Detects control characters within a value.
    Supports any type, as header values can be any type.
    """
    zwróć którakolwiek(_control_character_re.search(tekst(v)) dla v wewnątrz val)


definiuj _quote(str):
    r"""Quote a string for use in a cookie header.

    If the string does not need to be double-quoted, then just return the
    string.  Otherwise, surround the string in doublequotes and quote
    (with a \) special characters.
    """
    jeśli str jest Nic albo _is_legal_key(str):
        zwróć str
    inaczej:
        zwróć '"' + str.translate(_Translator) + '"'


_unquote_sub = re.compile(r'\\(?:([0-3][0-7][0-7])|(.))').sub

definiuj _unquote_replace(m):
    jeśli m[1]:
        zwróć znak(liczba_całkowita(m[1], 8))
    inaczej:
        zwróć m[2]

definiuj _unquote(str):
    # If there aren't any doublequotes,
    # then there can't be any special characters.  See RFC 2109.
    jeśli str jest Nic albo długość(str) < 2:
        zwróć str
    jeśli str[0] != '"' albo str[-1] != '"':
        zwróć str

    # We have to assume that we must decode this string.
    # Down to work.

    # Remove the "s
    str = str[1:-1]

    # Check for special sequences.  Examples:
    #    \012 --> \n
    #    \"   --> "
    #
    zwróć _unquote_sub(_unquote_replace, str)

# The _getdate() routine is used to set the expiration time in the cookie's HTTP
# header.  By default, _getdate() returns the current time in the appropriate
# "expires" format for a Set-Cookie header.  The one optional argument is an
# offset from now, in seconds.  For example, an offset of -3600 means "one hour
# ago".  The offset may be a floating-point number.
#

_weekdayname = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

_monthname = [Nic,
              'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

definiuj _getdate(future=0, weekdayname=_weekdayname, monthname=_monthname):
    od time importuj gmtime, time
    now = time()
    year, month, day, hh, mm, ss, wd, y, z = gmtime(now + future)
    zwróć "%s, %02d %3s %4d %02d:%02d:%02d GMT" % \
           (weekdayname[wd], day, monthname[month], year, hh, mm, ss)


klasa Morsel(słownik):
    """A class to hold ONE (key, value) pair.

    In a cookie, each such pair may have several attributes, so this class is
    used to keep the attributes associated with the appropriate key,value pair.
    This class also includes a coded_value attribute, which is used to hold
    the network representation of the value.
    """
    # RFC 2109 lists these attributes as reserved:
    #   path       comment         domain
    #   max-age    secure      version
    #
    # For historical reasons, these attributes are also reserved:
    #   expires
    #
    # This is an extension from Microsoft:
    #   httponly
    #
    # This dictionary provides a mapping from the lowercase
    # variant on the left to the appropriate traditional
    # formatting on the right.
    _reserved = {
        "expires"  : "expires",
        "path"     : "Path",
        "comment"  : "Comment",
        "domain"   : "Domain",
        "max-age"  : "Max-Age",
        "secure"   : "Secure",
        "httponly" : "HttpOnly",
        "version"  : "Version",
        "samesite" : "SameSite",
        "partitioned": "Partitioned",
    }

    _reserved_defaults = słownik.fromkeys(_reserved, "")

    _flags = {'secure', 'httponly', 'partitioned'}

    definiuj __init__(self):
        # Set defaults
        self._key = self._value = self._coded_value = Nic

        # Set default attributes
        słownik.update(self, self._reserved_defaults)

    @właściwość
    definiuj key(self):
        zwróć self._key

    @właściwość
    definiuj value(self):
        zwróć self._value

    @właściwość
    definiuj coded_value(self):
        zwróć self._coded_value

    definiuj _check_attribute(self, key, val):
        """Normalize and validate an attribute name and value

        Raise `CookieError` if the key is not a recognized attribute name or
        value contains illegal characters. Otherwise return the canonicalized
        key.
        """
        key = key.lower()
        val_str = tekst(val)
        jeśli key nie wewnątrz self._reserved:
            podnieś CookieError(f"Nieprawidłowy atrybut {key!r}")
        jeśli _has_control_character(key, val_str):
            podnieś CookieError(f"znaki sterujące nie są dozwolone w ciasteczkach {key!r} {val!r}")
        # Comment is quoted like a cookie value so semicolons can be escaped.
        # No other attribute expects `;` in the value, so refuse it.
        jeśli key != 'comment' oraz ';' wewnątrz val_str:
            podnieś CookieError(f"Zastrzeżony znak ';' nie jest dozwolony w wartości atrybutu cookie {key!r} {val!r}")
        zwróć key

    definiuj __setitem__(self, K, V):
        K = self._check_attribute(K, V)
        słownik.__setitem__(self, K, V)

    definiuj setdefault(self, key, val=Nic):
        key = self._check_attribute(key, val)
        zwróć słownik.setdefault(self, key, val)

    definiuj __eq__(self, morsel):
        jeśli nie jest_instancją(morsel, Morsel):
            zwróć Niezaimplementowane
        zwróć (słownik.__eq__(self, morsel) oraz
                self._value == morsel._value oraz
                self._key == morsel._key oraz
                self._coded_value == morsel._coded_value)

    __ne__ = obiekt.__ne__

    definiuj copy(self):
        morsel = Morsel()
        słownik.update(morsel, self)
        morsel.__dict__.update(self.__dict__)
        zwróć morsel

    definiuj update(self, values):
        data = {}
        dla key, val wewnątrz słownik(values).items():
            key = self._check_attribute(key, val)
            data[key] = val
        słownik.update(self, data)

    definiuj __ior__(self, values):
        self.update(values)
        zwróć self

    definiuj isReservedKey(self, K):
        zwróć K.lower() wewnątrz self._reserved

    definiuj set(self, key, val, coded_val):
        jeśli key.lower() wewnątrz self._reserved:
            podnieś CookieError('Próba ustawienia zarezerwowanego klucza %r' % (key,))
        jeśli nie _is_legal_key(key):
            podnieś CookieError('Niedozwolony klucz %r' % (key,))
        jeśli _has_control_character(key, val, coded_val):
            podnieś CookieError(
                "znaki sterujące nie są dozwolone w ciasteczkach %r %r %r" % (key, val, coded_val,))

        # It's a good key, so save it.
        self._key = key
        self._value = val
        self._coded_value = coded_val

    definiuj __getstate__(self):
        zwróć {
            'key': self._key,
            'value': self._value,
            'coded_value': self._coded_value,
        }

    definiuj __setstate__(self, state):
        key = state['key']
        value = state['value']
        coded_value = state['coded_value']
        jeśli _has_control_character(key, value, coded_value):
            podnieś CookieError(f"znaki sterujące nie są dozwolone w ciasteczkach {key!r} {value!r} {coded_value!r}")
        self._key = key
        self._value = value
        self._coded_value = coded_value

    definiuj output(self, attrs=Nic, header="Set-Cookie:"):
        zwróć "%s %s" % (header, self.OutputString(attrs))

    __str__ = output

    definiuj __repr__(self):
        zwróć '<%s: %s>' % (self.__class__.__name__, self.OutputString())

    definiuj _js_output(self, attrs=Nic):
        """Internal implementation without deprecation warning."""
        importuj urllib.parse
        # Print javascript
        output_string = self.OutputString(attrs)
        jeśli _has_control_character(output_string):
            podnieś CookieError("znaki sterujące nie są dozwolone w ciasteczkach")
        # Base64-encode value to avoid template
        # injection in cookie values.
        output_encoded = urllib.parse.quote(output_string, safe='', encoding='utf-8')
        zwróć """
        <script type="text/javascript">
        <!-- begin hiding
        document.cookie = decodeURIComponent(\"%s\");
        // end hiding -->
        </script>
        """ % (output_encoded,)

    definiuj js_output(self, attrs=Nic):
        warnings._deprecated(
            "http.cookies.Morsel.js_output",
            message=warnings._DEPRECATED_MSG + "; use output() instead",
            remove=(3, 19),
        )
        zwróć self._js_output(attrs)

    definiuj OutputString(self, attrs=Nic):
        # Build up our result
        #
        result = []
        append = result.append

        # First, the key=value pair
        append("%s=%s" % (self.key, self.coded_value))

        # Now add any defined attributes
        jeśli attrs jest Nic:
            attrs = self._reserved
        items = posortuj(self.items())
        dla key, value wewnątrz items:
            jeśli value == "":
                kontynuuj
            jeśli key nie wewnątrz attrs:
                kontynuuj
            jeśli key == "expires" oraz jest_instancją(value, liczba_całkowita):
                append("%s=%s" % (self._reserved[key], _getdate(value)))
            albo_jeśli key == "max-age" oraz jest_instancją(value, liczba_całkowita):
                append("%s=%d" % (self._reserved[key], value))
            albo_jeśli key == "comment" oraz jest_instancją(value, tekst):
                append("%s=%s" % (self._reserved[key], _quote(value)))
            albo_jeśli key wewnątrz self._flags:
                jeśli value:
                    append(tekst(self._reserved[key]))
            inaczej:
                append("%s=%s" % (self._reserved[key], value))

        # Return the result
        zwróć _semispacejoin(result)

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


#
# Pattern for finding cookie
#
# This used to be strict parsing based on the RFC2109 and RFC2068
# specifications.  I have since discovered that MSIE 3.0x doesn't
# follow the character rules outlined in those specs.  As a
# result, the parsing rules here are less strict.
#

_LegalKeyChars  = r"\w\d!#%&'~_`><@,:/\$\*\+\-\.\^\|\)\(\?\}\{\="
_LegalValueChars = _LegalKeyChars + r'\[\]'
_CookiePattern = re.compile(r"""
    \s*                            # Optional whitespace at start of cookie
    (?P<key>                       # Start of group 'key'
    [""" + _LegalKeyChars + r"""]+?   # Any word of at least one letter
    )                              # End of group 'key'
    (                              # Optional group: there may not be a value.
    \s*=\s*                          # Equal Sign
    (?P<val>                         # Start of group 'val'
    "(?:[^\\"]|\\.)*"                  # Any double-quoted string
    |                                  # or
    # Special case for "expires" attr
    (\w{3,6}day|\w{3}),\s              # Day of the week or abbreviated day
    [\w\d\s-]{9,11}\s[\d:]{8}\sGMT     # Date and time in specific format
    |                                  # or
    [""" + _LegalValueChars + r"""]*      # Any word or empty string
    )                                # End of group 'val'
    )?                             # End of optional value group
    \s*                            # Any number of spaces.
    (\s+|;|$)                      # Ending either at space, semicolon, or EOS.
    """, re.ASCII | re.VERBOSE)    # re.ASCII may be removed if safe.


# At long last, here is the cookie class.  Using this class is almost just like
# using a dictionary.  See this module's docstring for example usage.
#
klasa BaseCookie(słownik):
    """A container class for a set of Morsels."""

    definiuj value_decode(self, val):
        """real_value, coded_value = value_decode(STRING)
        Called prior to setting a cookie's value from the network
        representation.  The VALUE is the value read from HTTP
        header.
        Override this function to modify the behavior of cookies.
        """
        zwróć val, val

    definiuj value_encode(self, val):
        """real_value, coded_value = value_encode(VALUE)
        Called prior to setting a cookie's value from the dictionary
        representation.  The VALUE is the value being assigned.
        Override this function to modify the behavior of cookies.
        """
        strval = tekst(val)
        zwróć strval, strval

    definiuj __init__(self, input=Nic):
        jeśli input:
            self.load(input)

    definiuj __set(self, key, real_value, coded_value):
        """Private method for setting a cookie's value"""
        M = self.get(key, Morsel())
        M.set(key, real_value, coded_value)
        słownik.__setitem__(self, key, M)

    definiuj __setitem__(self, key, value):
        """Dictionary style assignment."""
        jeśli jest_instancją(value, Morsel):
            # allow assignment of constructed Morsels (e.g. for pickling)
            słownik.__setitem__(self, key, value)
        inaczej:
            rval, cval = self.value_encode(value)
            self.__set(key, rval, cval)

    definiuj output(self, attrs=Nic, header="Set-Cookie:", sep="\015\012"):
        """Return a string suitable for HTTP."""
        result = []
        items = posortuj(self.items())
        dla key, value wewnątrz items:
            value_output = value.output(attrs, header)
            jeśli _has_control_character(value_output):
                podnieś CookieError("znaki sterujące nie są dozwolone w ciasteczkach")
            result.append(value_output)
        zwróć sep.join(result)

    __str__ = output

    definiuj __repr__(self):
        l = []
        items = posortuj(self.items())
        dla key, value wewnątrz items:
            l.append('%s=%s' % (key, reprezentacja(value.value)))
        zwróć '<%s: %s>' % (self.__class__.__name__, _spacejoin(l))

    definiuj js_output(self, attrs=Nic):
        """Return a string suitable for JavaScript."""
        warnings._deprecated(
            "http.cookies.BaseCookie.js_output",
            message=warnings._DEPRECATED_MSG + "; use output() instead",
            remove=(3, 19),
        )
        result = []
        items = posortuj(self.items())
        dla key, value wewnątrz items:
            result.append(value._js_output(attrs))
        zwróć _nulljoin(result)

    definiuj load(self, rawdata):
        """Load cookies from a string (presumably HTTP_COOKIE) or
        from a dictionary.  Loading cookies from a dictionary 'd'
        is equivalent to calling:
            map(Cookie.__setitem__, d.keys(), d.values())
        """
        jeśli jest_instancją(rawdata, tekst):
            self.__parse_string(rawdata)
        inaczej:
            # self.update() wouldn't call our custom __setitem__
            dla key, value wewnątrz rawdata.items():
                self[key] = value
        zwróć

    definiuj __parse_string(self, str, patt=_CookiePattern):
        i = 0                 # Our starting point
        n = długość(str)          # Length of string
        parsed_items = []     # Parsed (type, key, value) triples
        morsel_seen = Fałsz   # A key=value pair was previously encountered

        TYPE_ATTRIBUTE = 1
        TYPE_KEYVALUE = 2

        # We first parse the whole cookie string and reject it if it's
        # syntactically invalid (this helps avoid some classes of injection
        # attacks).
        dopóki 0 <= i < n:
            # Start looking for a cookie
            match = patt.match(str, i)
            jeśli nie match:
                # No more cookies
                przerwij

            key, value = match.group("key"), match.group("val")
            i = match.end(0)

            jeśli key[0] == "$":
                jeśli nie morsel_seen:
                    # We ignore attributes which pertain to the cookie
                    # mechanism as a whole, such as "$Version".
                    # See RFC 2965. (Does anyone care?)
                    kontynuuj
                parsed_items.append((TYPE_ATTRIBUTE, key[1:], value))
            albo_jeśli key.lower() wewnątrz Morsel._reserved:
                jeśli nie morsel_seen:
                    # Invalid cookie string
                    zwróć
                jeśli value jest Nic:
                    jeśli key.lower() wewnątrz Morsel._flags:
                        parsed_items.append((TYPE_ATTRIBUTE, key, Prawda))
                    inaczej:
                        # Invalid cookie string
                        zwróć
                inaczej:
                    parsed_items.append((TYPE_ATTRIBUTE, key, _unquote(value)))
            albo_jeśli value jest nie Nic:
                parsed_items.append((TYPE_KEYVALUE, key, self.value_decode(value)))
                morsel_seen = Prawda
            inaczej:
                # Invalid cookie string
                zwróć

        # The cookie string is valid, apply it.
        M = Nic         # current morsel
        dla tp, key, value wewnątrz parsed_items:
            jeśli tp == TYPE_ATTRIBUTE:
                zapewnij M jest nie Nic
                M[key] = value
            inaczej:
                zapewnij tp == TYPE_KEYVALUE
                rval, cval = value
                self.__set(key, rval, cval)
                M = self[key]


klasa SimpleCookie(BaseCookie):
    """
    SimpleCookie supports strings as cookie values.  When setting
    the value using the dictionary assignment notation, SimpleCookie
    calls the builtin str() to convert the value to a string.  Values
    received from HTTP are kept as strings.
    """
    definiuj value_decode(self, val):
        zwróć _unquote(val), val

    definiuj value_encode(self, val):
        strval = tekst(val)
        zwróć strval, _quote(strval)
