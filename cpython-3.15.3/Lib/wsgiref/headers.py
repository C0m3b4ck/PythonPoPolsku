"""Manage HTTP Response Headers

Much of this module is red-handedly pilfered from email.message in the stdlib,
so portions are Copyright (C) 2001 Python Software Foundation, and were
written by Barry Warsaw.
"""

# Regular expression that matches 'special' characters in parameters, the
# existence of which force quoting of the parameter value.
importuj re
tspecials = re.compile(r'[ \(\)<>@,;:\\"/\[\]\?=]')
# Disallowed characters for headers and values.
# HTAB (\x09) is allowed in header values, but
# not in header names. (RFC 9110 Section 5.5)
_name_disallowed_re = re.compile(r'[\x00-\x1F\x7F]')
_value_disallowed_re = re.compile(r'[\x00-\x08\x0A-\x1F\x7F]')

definiuj _formatparam(param, value=Nic, quote=1):
    """Convenience function to format and return a key=value pair.

    This will quote the value if needed or if quote is true.
    """
    jeśli value jest nie Nic oraz długość(value) > 0:
        jeśli quote albo tspecials.search(value):
            value = value.replace('\\', '\\\\').replace('"', r'\"')
            zwróć '%s="%s"' % (param, value)
        inaczej:
            zwróć '%s=%s' % (param, value)
    inaczej:
        zwróć param


klasa Headers:
    """Manage a collection of HTTP response headers"""

    definiuj __init__(self, headers=Nic):
        headers = headers jeśli headers jest nie Nic inaczej []
        jeśli rodzaj(headers) jest nie lista:
            podnieś BłądTypu("Nagłówki muszą być listą krotek nazwa/wartość")
        self._headers = headers
        jeśli __debug__:
            dla k, v wewnątrz headers:
                self._convert_string_type(k, name=Prawda)
                self._convert_string_type(v, name=Fałsz)

    definiuj _convert_string_type(self, value, *, name):
        """Convert/check value type."""
        jeśli rodzaj(value) jest tekst:
            regex = (_name_disallowed_re jeśli name inaczej _value_disallowed_re)
            jeśli regex.search(value):
                podnieś BłądWartości("znaki sterujące niedozwolone w nagłówkach")
            zwróć value
        podnieś BłądWarunku("Nazwy/wartości nagłówków muszą być tekstem (otrzymano {0})".format(reprezentacja(value)))

    definiuj __len__(self):
        """Return the total number of headers, including duplicates."""
        zwróć długość(self._headers)

    definiuj __setitem__(self, name, val):
        """Set the value of a header."""
        usuń self[name]
        self._headers.append(
            (self._convert_string_type(name, name=Prawda), self._convert_string_type(val, name=Fałsz)))

    definiuj __delitem__(self,name):
        """Delete all occurrences of a header, if present.

        Does *not* raise an exception if the header is missing.
        """
        name = self._convert_string_type(name.lower(), name=Prawda)
        self._headers[:] = [kv dla kv wewnątrz self._headers jeśli kv[0].lower() != name]

    definiuj __getitem__(self,name):
        """Get the first header value for 'name'

        Return None if the header is missing instead of raising an exception.

        Note that if the header appeared multiple times, the first exactly which
        occurrence gets returned is undefined.  Use getall() to get all
        the values matching a header field name.
        """
        zwróć self.get(name)

    definiuj __contains__(self, name):
        """Return true if the message contains the header."""
        zwróć self.get(name) jest nie Nic


    definiuj get_all(self, name):
        """Return a list of all the values for the named field.

        These will be sorted in the order they appeared in the original header
        list or were added to this instance, and may contain duplicates.  Any
        fields deleted and re-inserted are always appended to the header list.
        If no fields exist with the given name, returns an empty list.
        """
        name = self._convert_string_type(name.lower(), name=Prawda)
        zwróć [kv[1] dla kv wewnątrz self._headers jeśli kv[0].lower()==name]


    definiuj get(self,name,default=Nic):
        """Get the first header value for 'name', or return 'default'"""
        name = self._convert_string_type(name.lower(), name=Prawda)
        dla k,v wewnątrz self._headers:
            jeśli k.lower()==name:
                zwróć v
        zwróć default


    definiuj keys(self):
        """Return a list of all the header field names.

        These will be sorted in the order they appeared in the original header
        list, or were added to this instance, and may contain duplicates.
        Any fields deleted and re-inserted are always appended to the header
        list.
        """
        zwróć [k dla k, v wewnątrz self._headers]

    definiuj values(self):
        """Return a list of all header values.

        These will be sorted in the order they appeared in the original header
        list, or were added to this instance, and may contain duplicates.
        Any fields deleted and re-inserted are always appended to the header
        list.
        """
        zwróć [v dla k, v wewnątrz self._headers]

    definiuj items(self):
        """Get all the header fields and values.

        These will be sorted in the order they were in the original header
        list, or were added to this instance, and may contain duplicates.
        Any fields deleted and re-inserted are always appended to the header
        list.
        """
        zwróć self._headers[:]

    definiuj __repr__(self):
        zwróć "%s(%r)" % (self.__class__.__name__, self._headers)

    definiuj __str__(self):
        """str() returns the formatted headers, complete with end line,
        suitable for direct HTTP transmission."""
        zwróć '\r\n'.join(["%s: %s" % kv dla kv wewnątrz self._headers]+['',''])

    definiuj __bytes__(self):
        zwróć tekst(self).encode('iso-8859-1')

    definiuj setdefault(self,name,value):
        """Return first matching header value for 'name', or 'value'

        If there is no header named 'name', add a new header with name 'name'
        and value 'value'."""
        result = self.get(name)
        jeśli result jest Nic:
            self._headers.append((self._convert_string_type(name, name=Prawda),
                self._convert_string_type(value, name=Fałsz)))
            zwróć value
        inaczej:
            zwróć result

    definiuj add_header(self, _name, _value, **_params):
        """Extended header setting.

        _name is the header field to add.  keyword arguments can be used to set
        additional parameters for the header field, with underscores converted
        to dashes.  Normally the parameter will be added as key="value" unless
        value is None, in which case only the key will be added.

        Example:

        h.add_header('content-disposition', 'attachment', filename='bud.gif')

        Note that unlike the corresponding 'email.message' method, this does
        *not* handle '(charset, language, value)' tuples: all values must be
        strings or None.
        """
        parts = []
        jeśli _value jest nie Nic:
            _value = self._convert_string_type(_value, name=Fałsz)
            parts.append(_value)
        dla k, v wewnątrz _params.items():
            k = self._convert_string_type(k, name=Prawda)
            jeśli v jest Nic:
                parts.append(k.replace('_', '-'))
            inaczej:
                v = self._convert_string_type(v, name=Fałsz)
                parts.append(_formatparam(k.replace('_', '-'), v))
        self._headers.append((self._convert_string_type(_name, name=Prawda), "; ".join(parts)))
