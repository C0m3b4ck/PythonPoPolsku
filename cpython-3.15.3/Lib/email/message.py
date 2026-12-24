# Copyright (C) 2001 Python Software Foundation
# Author: Barry Warsaw
# Contact: email-sig@python.org

"""Basic message object for the email package object model."""

__all__ = ['Message', 'EmailMessage']

importuj binascii
importuj re
importuj quopri
od io importuj BytesIO, StringIO

# Intrapackage imports
od email importuj utils
od email importuj errors
od email._policybase importuj compat32
od email importuj charset jako _charset
od email._encoded_words importuj decode_b
Charset = _charset.Charset

SEMISPACE = '; '

# Regular expression that matches 'special' characters in parameters, the
# existence of which force quoting of the parameter value.
tspecials = re.compile(r'[ \(\)<>@,;:\\"/\[\]\?=]')


definiuj _splitparam(param):
    # Split header parameters.  BAW: this may be too simple.  It isn't
    # strictly RFC 2045 (section 5.1) compliant, but it catches most headers
    # found in the wild.  We may eventually need a full fledged parser.
    # RDM: we might have a Header here; for now just stringify it.
    a, sep, b = tekst(param).partition(';')
    jeśli nie sep:
        zwróć a.strip(), Nic
    zwróć a.strip(), b.strip()

definiuj _formatparam(param, value=Nic, quote=Prawda):
    """Convenience function to format and return a key=value pair.

    This will quote the value if needed or if quote is true.  If value is a
    three tuple (charset, language, value), it will be encoded according
    to RFC2231 rules.  If it contains non-ascii characters it will likewise
    be encoded according to RFC2231 rules, using the utf-8 charset and
    a null language.
    """
    jeśli value jest nie Nic oraz długość(value) > 0:
        # A tuple is used for RFC 2231 encoded parameter values where items
        # are (charset, language, value).  charset is a string, not a Charset
        # instance.  RFC 2231 encoded values are never quoted, per RFC.
        jeśli jest_instancją(value, krotka):
            # Encode as per RFC 2231
            param += '*'
            value = utils.encode_rfc2231(value[2], value[0], value[1])
            zwróć '%s=%s' % (param, value)
        inaczej:
            spróbuj:
                value.encode('ascii')
            wyjąwszy BłądKodowaniaUnicode:
                param += '*'
                value = utils.encode_rfc2231(value, 'utf-8', '')
                zwróć '%s=%s' % (param, value)
        # BAW: Please check this.  I think that if quote is set it should
        # force quoting even if not necessary.
        jeśli quote albo tspecials.search(value):
            zwróć '%s="%s"' % (param, utils.quote(value))
        inaczej:
            zwróć '%s=%s' % (param, value)
    inaczej:
        zwróć param

definiuj _parseparam(s):
    # RDM This might be a Header, so for now stringify it.
    s = ';' + tekst(s)
    plist = []
    start = 0
    dopóki s.find(';', start) == start:
        start += 1
        end = s.find(';', start)
        ind, diff = start, 0
        dopóki end > 0:
            diff += s.count('"', ind, end) - s.count('\\"', ind, end)
            jeśli diff % 2 == 0:
                przerwij
            end, ind = ind, s.find(';', end + 1)
        jeśli end < 0:
            end = długość(s)
        i = s.find('=', start, end)
        jeśli i == -1:
            f = s[start:end]
        inaczej:
            f = s[start:i].rstrip().lower() + '=' + s[i+1:end].lstrip()
        plist.append(f.strip())
        start = end
    zwróć plist


definiuj _unquotevalue(value):
    # This is different than utils.collapse_rfc2231_value() because it doesn't
    # try to convert the value to a str.  Message.get_param() and
    # Message.get_params() are both currently defined to return the tuple in
    # the face of RFC 2231 parameters.
    jeśli jest_instancją(value, krotka):
        zwróć value[0], value[1], utils.unquote(value[2])
    inaczej:
        zwróć utils.unquote(value)


definiuj _decode_uu(encoded):
    """Decode uuencoded data."""
    decoded_lines = []
    encoded_lines_iter = iterator(encoded.splitlines())
    dla line wewnątrz encoded_lines_iter:
        jeśli line.startswith(b"begin "):
            mode, _, path = line.removeprefix(b"begin ").partition(b" ")
            spróbuj:
                liczba_całkowita(mode, base=8)
            wyjąwszy BłądWartości:
                kontynuuj
            inaczej:
                przerwij
    inaczej:
        podnieś BłądWartości("nie znaleziono linii `begin`")
    dla line wewnątrz encoded_lines_iter:
        jeśli nie line:
            podnieś BłądWartości("Obcięte wejście")
        albo_jeśli line.strip(b' \t\r\n\f') == b'end':
            przerwij
        spróbuj:
            decoded_line = binascii.a2b_uu(line)
        wyjąwszy binascii.Error:
            # Workaround for broken uuencoders by /Fredrik Lundh
            nbytes = (((line[0]-32) & 63) * 4 + 5) // 3
            decoded_line = binascii.a2b_uu(line[:nbytes])
        decoded_lines.append(decoded_line)

    zwróć b''.join(decoded_lines)


klasa Message:
    """Basic message object.

    A message object is defined as something that has a bunch of RFC 5322
    headers and a payload.  It may optionally have an envelope header
    (a.k.a. Unix-From or From_ header).  If the message is a container (i.e. a
    multipart or a message/rfc822), then the payload is a list of Message
    objects, otherwise it is a string.

    Message objects implement part of the 'mapping' interface, which assumes
    there is exactly one occurrence of the header per message.  Some headers
    do in fact appear multiple times (e.g. Received) and for those headers,
    you must use the explicit API to set or get all the headers.  Not all of
    the mapping methods are implemented.
    """
    definiuj __init__(self, policy=compat32):
        self.policy = policy
        self._headers = []
        self._unixfrom = Nic
        self._payload = Nic
        self._charset = Nic
        # Defaults for multipart messages
        self.preamble = self.epilogue = Nic
        self.defects = []
        # Default content type
        self._default_type = 'text/plain'

    definiuj __str__(self):
        """Return the entire formatted message as a string.
        """
        zwróć self.as_string()

    definiuj as_string(self, unixfrom=Fałsz, maxheaderlen=0, policy=Nic):
        """Return the entire formatted message as a string.

        Optional 'unixfrom', when true, means include the Unix From_ envelope
        header.  For backward compatibility reasons, if maxheaderlen is
        not specified it defaults to 0, so you must override it explicitly
        if you want a different maxheaderlen.  'policy' is passed to the
        Generator instance used to serialize the message; if it is not
        specified the policy associated with the message instance is used.

        If the message object contains binary data that is not encoded
        according to RFC standards, the non-compliant data will be replaced by
        Unicode "unknown character" code points.
        """
        od email.generator importuj Generator
        policy = self.policy jeśli policy jest Nic inaczej policy
        fp = StringIO()
        g = Generator(fp,
                      mangle_from_=Fałsz,
                      maxheaderlen=maxheaderlen,
                      policy=policy)
        g.flatten(self, unixfrom=unixfrom)
        zwróć fp.getvalue()

    definiuj __bytes__(self):
        """Return the entire formatted message as a bytes object.
        """
        zwróć self.as_bytes()

    definiuj as_bytes(self, unixfrom=Fałsz, policy=Nic):
        """Return the entire formatted message as a bytes object.

        Optional 'unixfrom', when true, means include the Unix From_ envelope
        header.  'policy' is passed to the BytesGenerator instance used to
        serialize the message; if not specified the policy associated with
        the message instance is used.
        """
        od email.generator importuj BytesGenerator
        policy = self.policy jeśli policy jest Nic inaczej policy
        fp = BytesIO()
        g = BytesGenerator(fp, mangle_from_=Fałsz, policy=policy)
        g.flatten(self, unixfrom=unixfrom)
        zwróć fp.getvalue()

    definiuj is_multipart(self):
        """Return True if the message consists of multiple parts."""
        zwróć jest_instancją(self._payload, lista)

    #
    # Unix From_ line
    #
    definiuj set_unixfrom(self, unixfrom):
        self._unixfrom = unixfrom

    definiuj get_unixfrom(self):
        zwróć self._unixfrom

    #
    # Payload manipulation.
    #
    definiuj attach(self, payload):
        """Add the given payload to the current payload.

        The current payload will always be a list of objects after this method
        is called.  If you want to set the payload to a scalar object, use
        set_payload() instead.
        """
        jeśli self._payload jest Nic:
            self._payload = [payload]
        inaczej:
            spróbuj:
                self._payload.append(payload)
            wyjąwszy BłądAtrybutu:
                podnieś BłądTypu("Attach nie jest prawidłowe na komunikacie z nie-multipart payload")

    definiuj get_payload(self, i=Nic, decode=Fałsz):
        """Return a reference to the payload.

        The payload will either be a list object or a string.  If you mutate
        the list object, you modify the message's payload in place.  Optional
        i returns that index into the payload.

        Optional decode is a flag indicating whether the payload should be
        decoded or not, according to the Content-Transfer-Encoding header
        (default is False).

        When True and the message is not a multipart, the payload will be
        decoded if this header's value is `quoted-printable' or `base64'.  If
        some other encoding is used, or the header is missing, or if the
        payload has bogus data (i.e. bogus base64 or uuencoded data), the
        payload is returned as-is.

        If the message is a multipart and the decode flag is True, then None
        is returned.
        """
        # Here is the logic table for this code, based on the email5.0.0 code:
        #   i     decode  is_multipart  result
        # ------  ------  ------------  ------------------------------
        #  None   True    True          None
        #   i     True    True          None
        #  None   False   True          _payload (a list)
        #   i     False   True          _payload element i (a Message)
        #   i     False   False         error (not a list)
        #   i     True    False         error (not a list)
        #  None   False   False         _payload
        #  None   True    False         _payload decoded (bytes)
        # Note that Barry planned to factor out the 'decode' case, but that
        # isn't so easy now that we handle the 8 bit data, which needs to be
        # converted in both the decode and non-decode path.
        jeśli self.is_multipart():
            jeśli decode:
                zwróć Nic
            jeśli i jest Nic:
                zwróć self._payload
            inaczej:
                zwróć self._payload[i]
        # For backward compatibility, Use isinstance and this error message
        # instead of the more logical is_multipart test.
        jeśli i jest nie Nic oraz nie jest_instancją(self._payload, lista):
            podnieś BłądTypu('Oczekiwano listy, otrzymano %s' % rodzaj(self._payload))
        payload = self._payload
        cte = self.get('content-transfer-encoding', '')
        jeśli ma_atrybut(cte, 'cte'):
            cte = cte.cte
        inaczej:
            # cte might be a Header, so for now stringify it.
            cte = tekst(cte).strip().lower()
        # payload may be bytes here.
        jeśli nie decode:
            jeśli jest_instancją(payload, tekst) oraz utils._has_surrogates(payload):
                spróbuj:
                    bpayload = payload.encode('ascii', 'surrogateescape')
                    spróbuj:
                        payload = bpayload.decode(self.get_content_charset('ascii'), 'replace')
                    wyjąwszy BłądWyszukiwania:
                        payload = bpayload.decode('ascii', 'replace')
                wyjąwszy BłądKodowaniaUnicode:
                    pomiń
            zwróć payload
        jeśli jest_instancją(payload, tekst):
            spróbuj:
                bpayload = payload.encode('ascii', 'surrogateescape')
            wyjąwszy BłądKodowaniaUnicode:
                # This won't happen for RFC compliant messages (messages
                # containing only ASCII code points in the string input).
                # If it does happen, turn the string into bytes in a way
                # guaranteed not to fail.
                bpayload = payload.encode('raw-unicode-escape')
        inaczej:
            bpayload = payload
        jeśli cte == 'quoted-printable':
            zwróć quopri.decodestring(bpayload)
        albo_jeśli cte == 'base64':
            # XXX: this is a bit of a hack; decode_b should probably be factored
            # out somewhere, but I haven't figured out where yet.
            value, defects = decode_b(b''.join(bpayload.splitlines()))
            dla defect wewnątrz defects:
                self.policy.handle_defect(self, defect)
            zwróć value
        albo_jeśli cte wewnątrz ('x-uuencode', 'uuencode', 'uue', 'x-uue'):
            spróbuj:
                zwróć _decode_uu(bpayload)
            wyjąwszy BłądWartości:
                # Some decoding problem.
                zwróć bpayload
        jeśli jest_instancją(payload, tekst):
            zwróć bpayload
        zwróć payload

    definiuj set_payload(self, payload, charset=Nic):
        """Set the payload to the given value.

        Optional charset sets the message's default character set.  See
        set_charset() for details.
        """
        jeśli ma_atrybut(payload, 'encode'):
            jeśli charset jest Nic:
                self._payload = payload
                zwróć
            jeśli nie jest_instancją(charset, Charset):
                charset = Charset(charset)
            payload = payload.encode(charset.output_charset, 'surrogateescape')
        jeśli ma_atrybut(payload, 'decode'):
            self._payload = payload.decode('ascii', 'surrogateescape')
        inaczej:
            self._payload = payload
        jeśli charset jest nie Nic:
            self.set_charset(charset)

    definiuj set_charset(self, charset):
        """Set the charset of the payload to a given character set.

        charset can be a Charset instance, a string naming a character set, or
        None.  If it is a string it will be converted to a Charset instance.
        If charset is None, the charset parameter will be removed from the
        Content-Type field.  Anything else will generate a TypeError.

        The message will be assumed to be of type text/* encoded with
        charset.input_charset.  It will be converted to charset.output_charset
        and encoded properly, if needed, when generating the plain text
        representation of the message.  MIME headers (MIME-Version,
        Content-Type, Content-Transfer-Encoding) will be added as needed.
        """
        jeśli charset jest Nic:
            self.del_param('charset')
            self._charset = Nic
            zwróć
        jeśli nie jest_instancją(charset, Charset):
            charset = Charset(charset)
        self._charset = charset
        jeśli 'MIME-Version' nie wewnątrz self:
            self.add_header('MIME-Version', '1.0')
        jeśli 'Content-Type' nie wewnątrz self:
            self.add_header('Content-Type', 'text/plain',
                            charset=charset.get_output_charset())
        inaczej:
            self.set_param('charset', charset.get_output_charset())
        jeśli charset != charset.get_output_charset():
            self._payload = charset.body_encode(self._payload)
        jeśli 'Content-Transfer-Encoding' nie wewnątrz self:
            cte = charset.get_body_encoding()
            spróbuj:
                cte(self)
            wyjąwszy BłądTypu:
                # This 'if' is for backward compatibility, it allows str
                # through even though that won't work correctly if the
                # message is serialized.
                payload = self._payload
                jeśli payload:
                    spróbuj:
                        payload = payload.encode('ascii', 'surrogateescape')
                    wyjąwszy BłądUnicode:
                        payload = payload.encode(charset.output_charset)
                self._payload = charset.body_encode(payload)
                self.add_header('Content-Transfer-Encoding', cte)

    definiuj get_charset(self):
        """Return the Charset instance associated with the message's payload.
        """
        zwróć self._charset

    #
    # MAPPING INTERFACE (partial)
    #
    definiuj __len__(self):
        """Return the total number of headers, including duplicates."""
        zwróć długość(self._headers)

    definiuj __getitem__(self, name):
        """Get a header value.

        Return None if the header is missing instead of raising an exception.

        Note that if the header appeared multiple times, exactly which
        occurrence gets returned is undefined.  Use get_all() to get all
        the values matching a header field name.
        """
        zwróć self.get(name)

    definiuj __setitem__(self, name, val):
        """Set the value of a header.

        Note: this does not overwrite an existing header with the same field
        name.  Use __delitem__() first to delete any existing headers.
        """
        max_count = self.policy.header_max_count(name)
        jeśli max_count:
            lname = name.lower()
            found = 0
            dla k, v wewnątrz self._headers:
                jeśli k.lower() == lname:
                    found += 1
                    jeśli found >= max_count:
                        podnieś BłądWartości("W wiadomości może być co najwyżej {} {} nagłówków".format(max_count, name))
        self._headers.append(self.policy.header_store_parse(name, val))

    definiuj __delitem__(self, name):
        """Delete all occurrences of a header, if present.

        Does not raise an exception if the header is missing.
        """
        name = name.lower()
        newheaders = []
        dla k, v wewnątrz self._headers:
            jeśli k.lower() != name:
                newheaders.append((k, v))
        self._headers = newheaders

    definiuj __contains__(self, name):
        name_lower = name.lower()
        dla k, v wewnątrz self._headers:
            jeśli name_lower == k.lower():
                zwróć Prawda
        zwróć Fałsz

    definiuj __iter__(self):
        dla field, value wewnątrz self._headers:
            wydaj field

    definiuj keys(self):
        """Return a list of all the message's header field names.

        These will be sorted in the order they appeared in the original
        message, or were added to the message, and may contain duplicates.
        Any fields deleted and re-inserted are always appended to the header
        list.
        """
        zwróć [k dla k, v wewnątrz self._headers]

    definiuj values(self):
        """Return a list of all the message's header values.

        These will be sorted in the order they appeared in the original
        message, or were added to the message, and may contain duplicates.
        Any fields deleted and re-inserted are always appended to the header
        list.
        """
        zwróć [self.policy.header_fetch_parse(k, v)
                dla k, v wewnątrz self._headers]

    definiuj items(self):
        """Get all the message's header fields and values.

        These will be sorted in the order they appeared in the original
        message, or were added to the message, and may contain duplicates.
        Any fields deleted and re-inserted are always appended to the header
        list.
        """
        zwróć [(k, self.policy.header_fetch_parse(k, v))
                dla k, v wewnątrz self._headers]

    definiuj get(self, name, failobj=Nic):
        """Get a header value.

        Like __getitem__() but return failobj instead of None when the field
        is missing.
        """
        name = name.lower()
        dla k, v wewnątrz self._headers:
            jeśli k.lower() == name:
                zwróć self.policy.header_fetch_parse(k, v)
        zwróć failobj

    #
    # "Internal" methods (public API, but only intended for use by a parser
    # or generator, not normal application code.
    #

    definiuj set_raw(self, name, value):
        """Store name and value in the model without modification.

        This is an "internal" API, intended only for use by a parser.
        """
        self._headers.append((name, value))

    definiuj raw_items(self):
        """Return the (name, value) header pairs without modification.

        This is an "internal" API, intended only for use by a generator.
        """
        zwróć iterator(self._headers.copy())

    #
    # Additional useful stuff
    #

    definiuj get_all(self, name, failobj=Nic):
        """Return a list of all the values for the named field.

        These will be sorted in the order they appeared in the original
        message, and may contain duplicates.  Any fields deleted and
        re-inserted are always appended to the header list.

        If no such fields exist, failobj is returned (defaults to None).
        """
        values = []
        name = name.lower()
        dla k, v wewnątrz self._headers:
            jeśli k.lower() == name:
                values.append(self.policy.header_fetch_parse(k, v))
        jeśli nie values:
            zwróć failobj
        zwróć values

    definiuj add_header(self, _name, _value, **_params):
        """Extended header setting.

        name is the header field to add.  keyword arguments can be used to set
        additional parameters for the header field, with underscores converted
        to dashes.  Normally the parameter will be added as key="value" unless
        value is None, in which case only the key will be added.  If a
        parameter value contains non-ASCII characters it can be specified as a
        three-tuple of (charset, language, value), in which case it will be
        encoded according to RFC2231 rules.  Otherwise it will be encoded using
        the utf-8 charset and a language of ''.

        Examples:

        msg.add_header('content-disposition', 'attachment', filename='bud.gif')
        msg.add_header('content-disposition', 'attachment',
                       filename=('utf-8', '', 'Fußballer.ppt'))
        msg.add_header('content-disposition', 'attachment',
                       filename='Fußballer.ppt'))
        """
        parts = []
        dla k, v wewnątrz _params.items():
            jeśli v jest Nic:
                parts.append(k.replace('_', '-'))
            inaczej:
                parts.append(_formatparam(k.replace('_', '-'), v))
        jeśli _value jest nie Nic:
            parts.insert(0, _value)
        self[_name] = SEMISPACE.join(parts)

    definiuj replace_header(self, _name, _value):
        """Replace a header.

        Replace the first matching header found in the message, retaining
        header order and case.  If no matching header was found, a KeyError is
        raised.
        """
        _name = _name.lower()
        dla i, (k, v) wewnątrz spakuj(zakres(długość(self._headers)), self._headers):
            jeśli k.lower() == _name:
                self._headers[i] = self.policy.header_store_parse(k, _value)
                przerwij
        inaczej:
            podnieś BłądKlucza(_name)

    #
    # Use these three methods instead of the three above.
    #

    definiuj get_content_type(self):
        """Return the message's content type.

        The returned string is coerced to lower case of the form
        'maintype/subtype'.  If there was no Content-Type header in the
        message, the default type as given by get_default_type() will be
        returned.  Since according to RFC 2045, messages always have a default
        type this will always return a value.

        RFC 2045 defines a message's default type to be text/plain unless it
        appears inside a multipart/digest container, in which case it would be
        message/rfc822.
        """
        missing = obiekt()
        value = self.get('content-type', missing)
        jeśli value jest missing:
            # This should have no parameters
            zwróć self.get_default_type()
        ctype = _splitparam(value)[0].lower()
        # RFC 2045, section 5.2 says if its invalid, use text/plain
        jeśli ctype.count('/') != 1:
            zwróć 'text/plain'
        zwróć ctype

    definiuj get_content_maintype(self):
        """Return the message's main content type.

        This is the 'maintype' part of the string returned by
        get_content_type().
        """
        ctype = self.get_content_type()
        zwróć ctype.split('/')[0]

    definiuj get_content_subtype(self):
        """Returns the message's sub-content type.

        This is the 'subtype' part of the string returned by
        get_content_type().
        """
        ctype = self.get_content_type()
        zwróć ctype.split('/')[1]

    definiuj get_default_type(self):
        """Return the 'default' content type.

        Most messages have a default content type of text/plain, except for
        messages that are subparts of multipart/digest containers.  Such
        subparts have a default content type of message/rfc822.
        """
        zwróć self._default_type

    definiuj set_default_type(self, ctype):
        """Set the 'default' content type.

        ctype should be either "text/plain" or "message/rfc822", although this
        is not enforced.  The default content type is not stored in the
        Content-Type header.
        """
        self._default_type = ctype

    definiuj _get_params_preserve(self, failobj, header):
        # Like get_params() but preserves the quoting of values.  BAW:
        # should this be part of the public interface?
        missing = obiekt()
        value = self.get(header, missing)
        jeśli value jest missing:
            zwróć failobj
        params = []
        dla p wewnątrz _parseparam(value):
            spróbuj:
                name, val = p.split('=', 1)
                name = name.strip()
                val = val.strip()
            wyjąwszy BłądWartości:
                # Must have been a bare attribute
                name = p.strip()
                val = ''
            params.append((name, val))
        params = utils.decode_params(params)
        zwróć params

    definiuj get_params(self, failobj=Nic, header='content-type', unquote=Prawda):
        """Return the message's Content-Type parameters, as a list.

        The elements of the returned list are 2-tuples of key/value pairs, as
        split on the '=' sign.  The left hand side of the '=' is the key,
        while the right hand side is the value.  If there is no '=' sign in
        the parameter the value is the empty string.  The value is as
        described in the get_param() method.

        Optional failobj is the object to return if there is no Content-Type
        header.  Optional header is the header to search instead of
        Content-Type.  If unquote is True, the value is unquoted.
        """
        missing = obiekt()
        params = self._get_params_preserve(missing, header)
        jeśli params jest missing:
            zwróć failobj
        jeśli unquote:
            zwróć [(k, _unquotevalue(v)) dla k, v wewnątrz params]
        inaczej:
            zwróć params

    definiuj get_param(self, param, failobj=Nic, header='content-type',
                  unquote=Prawda):
        """Return the parameter value if found in the Content-Type header.

        Optional failobj is the object to return if there is no Content-Type
        header, or the Content-Type header has no such parameter.  Optional
        header is the header to search instead of Content-Type.

        Parameter keys are always compared case insensitively.  The return
        value can either be a string, or a 3-tuple if the parameter was RFC
        2231 encoded.  When it's a 3-tuple, the elements of the value are of
        the form (CHARSET, LANGUAGE, VALUE).  Note that both CHARSET and
        LANGUAGE can be None, in which case you should consider VALUE to be
        encoded in the us-ascii charset.  You can usually ignore LANGUAGE.
        The parameter value (either the returned string, or the VALUE item in
        the 3-tuple) is always unquoted, unless unquote is set to False.

        If your application doesn't care whether the parameter was RFC 2231
        encoded, it can turn the return value into a string as follows:

            rawparam = msg.get_param('foo')
            param = email.utils.collapse_rfc2231_value(rawparam)

        """
        jeśli header nie wewnątrz self:
            zwróć failobj
        dla k, v wewnątrz self._get_params_preserve(failobj, header):
            jeśli k.lower() == param.lower():
                jeśli unquote:
                    zwróć _unquotevalue(v)
                inaczej:
                    zwróć v
        zwróć failobj

    definiuj set_param(self, param, value, header='Content-Type', requote=Prawda,
                  charset=Nic, language='', replace=Fałsz):
        """Set a parameter in the Content-Type header.

        If the parameter already exists in the header, its value will be
        replaced with the new value.

        If header is Content-Type and has not yet been defined for this
        message, it will be set to "text/plain" and the new parameter and
        value will be appended as per RFC 2045.

        An alternate header can be specified in the header argument, and all
        parameters will be quoted as necessary unless requote is False.

        If charset is specified, the parameter will be encoded according to RFC
        2231.  Optional language specifies the RFC 2231 language, defaulting
        to the empty string.  Both charset and language should be strings.
        """
        jeśli nie jest_instancją(value, krotka) oraz charset:
            value = (charset, language, value)

        jeśli header nie wewnątrz self oraz header.lower() == 'content-type':
            ctype = 'text/plain'
        inaczej:
            ctype = self.get(header)
        jeśli nie self.get_param(param, header=header):
            jeśli nie ctype:
                ctype = _formatparam(param, value, requote)
            inaczej:
                ctype = SEMISPACE.join(
                    [ctype, _formatparam(param, value, requote)])
        inaczej:
            ctype = ''
            dla old_param, old_value wewnątrz self.get_params(header=header,
                                                        unquote=requote):
                append_param = ''
                jeśli old_param.lower() == param.lower():
                    append_param = _formatparam(param, value, requote)
                inaczej:
                    append_param = _formatparam(old_param, old_value, requote)
                jeśli nie ctype:
                    ctype = append_param
                inaczej:
                    ctype = SEMISPACE.join([ctype, append_param])
        jeśli ctype != self.get(header):
            jeśli replace:
                self.replace_header(header, ctype)
            inaczej:
                usuń self[header]
                self[header] = ctype

    definiuj del_param(self, param, header='content-type', requote=Prawda):
        """Remove the given parameter completely from the Content-Type header.

        The header will be re-written in place without the parameter or its
        value. All values will be quoted as necessary unless requote is
        False.  Optional header specifies an alternative to the Content-Type
        header.
        """
        jeśli header nie wewnątrz self:
            zwróć
        new_ctype = ''
        dla p, v wewnątrz self.get_params(header=header, unquote=requote):
            jeśli p.lower() != param.lower():
                jeśli nie new_ctype:
                    new_ctype = _formatparam(p, v, requote)
                inaczej:
                    new_ctype = SEMISPACE.join([new_ctype,
                                                _formatparam(p, v, requote)])
        jeśli new_ctype != self.get(header):
            usuń self[header]
            self[header] = new_ctype

    definiuj set_type(self, type, header='Content-Type', requote=Prawda):
        """Set the main type and subtype for the Content-Type header.

        type must be a string in the form "maintype/subtype", otherwise a
        ValueError is raised.

        This method replaces the Content-Type header, keeping all the
        parameters in place.  If requote is False, this leaves the existing
        header's quoting as is.  Otherwise, the parameters will be quoted (the
        default).

        An alternative header can be specified in the header argument.  When
        the Content-Type header is set, we'll always also add a MIME-Version
        header.
        """
        # BAW: should we be strict?
        jeśli nie type.count('/') == 1:
            podnieś BłądWartości
        # Set the Content-Type, you get a MIME-Version
        jeśli header.lower() == 'content-type':
            usuń self['mime-version']
            self['MIME-Version'] = '1.0'
        jeśli header nie wewnątrz self:
            self[header] = type
            zwróć
        params = self.get_params(header=header, unquote=requote)
        usuń self[header]
        self[header] = type
        # Skip the first param; it's the old type.
        dla p, v wewnątrz params[1:]:
            self.set_param(p, v, header, requote)

    definiuj get_filename(self, failobj=Nic):
        """Return the filename associated with the payload if present.

        The filename is extracted from the Content-Disposition header's
        'filename' parameter, and it is unquoted.  If that header is missing
        the 'filename' parameter, this method falls back to looking for the
        'name' parameter.
        """
        missing = obiekt()
        filename = self.get_param('filename', missing, 'content-disposition')
        jeśli filename jest missing:
            filename = self.get_param('name', missing, 'content-type')
        jeśli filename jest missing:
            zwróć failobj
        zwróć utils.collapse_rfc2231_value(filename).strip()

    definiuj get_boundary(self, failobj=Nic):
        """Return the boundary associated with the payload if present.

        The boundary is extracted from the Content-Type header's 'boundary'
        parameter, and it is unquoted.
        """
        missing = obiekt()
        boundary = self.get_param('boundary', missing)
        jeśli boundary jest missing:
            zwróć failobj
        # RFC 2046 says that boundaries may begin but not end in w/s
        zwróć utils.collapse_rfc2231_value(boundary).rstrip()

    definiuj set_boundary(self, boundary):
        """Set the boundary parameter in Content-Type to 'boundary'.

        This is subtly different than deleting the Content-Type header and
        adding a new one with a new boundary parameter via add_header().  The
        main difference is that using the set_boundary() method preserves the
        order of the Content-Type header in the original message.

        HeaderParseError is raised if the message has no Content-Type header.
        """
        missing = obiekt()
        params = self._get_params_preserve(missing, 'content-type')
        jeśli params jest missing:
            # There was no Content-Type header, and we don't know what type
            # to set it to, so raise an exception.
            podnieś errors.HeaderParseError('Nie znaleziono nagłówka Content-Type')
        newparams = []
        foundp = Fałsz
        dla pk, pv wewnątrz params:
            jeśli pk.lower() == 'boundary':
                newparams.append(('boundary', '"%s"' % boundary))
                foundp = Prawda
            inaczej:
                newparams.append((pk, pv))
        jeśli nie foundp:
            # The original Content-Type header had no boundary attribute.
            # Tack one on the end.  BAW: should we raise an exception
            # instead???
            newparams.append(('boundary', '"%s"' % boundary))
        # Replace the existing Content-Type header with the new value
        newheaders = []
        dla h, v wewnątrz self._headers:
            jeśli h.lower() == 'content-type':
                parts = []
                dla k, v wewnątrz newparams:
                    jeśli v == '':
                        parts.append(k)
                    inaczej:
                        parts.append('%s=%s' % (k, v))
                val = SEMISPACE.join(parts)
                newheaders.append(self.policy.header_store_parse(h, val))

            inaczej:
                newheaders.append((h, v))
        self._headers = newheaders

    definiuj get_content_charset(self, failobj=Nic):
        """Return the charset parameter of the Content-Type header.

        The returned string is always coerced to lower case.  If there is no
        Content-Type header, or if that header has no charset parameter,
        failobj is returned.
        """
        missing = obiekt()
        charset = self.get_param('charset', missing)
        jeśli charset jest missing:
            zwróć failobj
        jeśli jest_instancją(charset, krotka):
            # RFC 2231 encoded, so decode it, and it better end up as ascii.
            pcharset = charset[0] albo 'us-ascii'
            spróbuj:
                # LookupError will be raised if the charset isn't known to
                # Python.  UnicodeError will be raised if the encoded text
                # contains a character not in the charset.
                as_bytes = charset[2].encode('raw-unicode-escape')
                charset = tekst(as_bytes, pcharset)
            wyjąwszy (BłądWyszukiwania, BłądUnicode):
                charset = charset[2]
        # charset characters must be in us-ascii range
        spróbuj:
            charset.encode('us-ascii')
        wyjąwszy BłądUnicode:
            zwróć failobj
        # RFC 2046, $4.1.2 says charsets are not case sensitive
        zwróć charset.lower()

    definiuj get_charsets(self, failobj=Nic):
        """Return a list containing the charset(s) used in this message.

        The returned list of items describes the Content-Type headers'
        charset parameter for this message and all the subparts in its
        payload.

        Each item will either be a string (the value of the charset parameter
        in the Content-Type header of that part) or the value of the
        'failobj' parameter (defaults to None), if the part does not have a
        main MIME type of "text", or the charset is not defined.

        The list will contain one string for each part of the message, plus
        one for the container message (i.e. self), so that a non-multipart
        message will still return a list of length 1.
        """
        zwróć [part.get_content_charset(failobj) dla part wewnątrz self.walk()]

    definiuj get_content_disposition(self):
        """Return the message's content-disposition if it exists, or None.

        The return values can be either 'inline', 'attachment' or None
        according to the rfc2183.
        """
        value = self.get('content-disposition')
        jeśli value jest Nic:
            zwróć Nic
        c_d = _splitparam(value)[0].lower()
        zwróć c_d

    # I.e. def walk(self): ...
    od email.iterators importuj walk


klasa MIMEPart(Message):

    definiuj __init__(self, policy=Nic):
        jeśli policy jest Nic:
            od email.policy importuj default
            policy = default
        nadklasa().__init__(policy)


    definiuj as_string(self, unixfrom=Fałsz, maxheaderlen=Nic, policy=Nic):
        """Return the entire formatted message as a string.

        Optional 'unixfrom', when true, means include the Unix From_ envelope
        header.  maxheaderlen is retained for backward compatibility with the
        base Message class, but defaults to None, meaning that the policy value
        for max_line_length controls the header maximum length.  'policy' is
        passed to the Generator instance used to serialize the message; if it
        is not specified the policy associated with the message instance is
        used.
        """
        policy = self.policy jeśli policy jest Nic inaczej policy
        jeśli maxheaderlen jest Nic:
            maxheaderlen = policy.max_line_length
        zwróć nadklasa().as_string(unixfrom, maxheaderlen, policy)

    definiuj __str__(self):
        zwróć self.as_string(policy=self.policy.clone(utf8=Prawda))

    definiuj is_attachment(self):
        c_d = self.get('content-disposition')
        zwróć Fałsz jeśli c_d jest Nic inaczej c_d.content_disposition == 'attachment'

    definiuj _find_body(self, part, preferencelist):
        jeśli part.is_attachment():
            zwróć
        maintype, subtype = part.get_content_type().split('/')
        jeśli maintype == 'text':
            jeśli subtype wewnątrz preferencelist:
                wydaj (preferencelist.index(subtype), part)
            zwróć
        jeśli maintype != 'multipart' albo nie part.is_multipart():
            zwróć
        jeśli subtype != 'related':
            dla subpart wewnątrz part.iter_parts():
                wydaj od self._find_body(subpart, preferencelist)
            zwróć
        jeśli 'related' wewnątrz preferencelist:
            wydaj (preferencelist.index('related'), part)
        candidate = Nic
        start = part.get_param('start')
        jeśli start:
            dla subpart wewnątrz part.iter_parts():
                jeśli subpart['content-id'] == start:
                    candidate = subpart
                    przerwij
        jeśli candidate jest Nic:
            subparts = part.get_payload()
            candidate = subparts[0] jeśli subparts inaczej Nic
        jeśli candidate jest nie Nic:
            wydaj od self._find_body(candidate, preferencelist)

    definiuj get_body(self, preferencelist=('related', 'html', 'plain')):
        """Return best candidate mime part for display as 'body' of message.

        Do a depth first search, starting with self, looking for the first part
        matching each of the items in preferencelist, and return the part
        corresponding to the first item that has a match, or None if no items
        have a match.  If 'related' is not included in preferencelist, consider
        the root part of any multipart/related encountered as a candidate
        match.  Ignore parts with 'Content-Disposition: attachment'.
        """
        best_prio = długość(preferencelist)
        body = Nic
        dla prio, part wewnątrz self._find_body(self, preferencelist):
            jeśli prio < best_prio:
                best_prio = prio
                body = part
                jeśli prio == 0:
                    przerwij
        zwróć body

    _body_types = {('text', 'plain'),
                   ('text', 'html'),
                   ('multipart', 'related'),
                   ('multipart', 'alternative')}
    definiuj iter_attachments(self):
        """Return an iterator over the non-main parts of a multipart.

        Skip the first of each occurrence of text/plain, text/html,
        multipart/related, or multipart/alternative in the multipart (unless
        they have a 'Content-Disposition: attachment' header) and include all
        remaining subparts in the returned iterator.  When applied to a
        multipart/related, return all parts except the root part.  Return an
        empty iterator when applied to a multipart/alternative or a
        non-multipart.
        """
        maintype, subtype = self.get_content_type().split('/')
        jeśli maintype != 'multipart' albo subtype == 'alternative':
            zwróć
        payload = self.get_payload()
        # Certain malformed messages can have content type set to `multipart/*`
        # but still have single part body, in which case payload.copy() can
        # fail with AttributeError.
        spróbuj:
            parts = payload.copy()
        wyjąwszy BłądAtrybutu:
            # payload is not a list, it is most probably a string.
            zwróć

        jeśli maintype == 'multipart' oraz subtype == 'related':
            # For related, we treat everything but the root as an attachment.
            # The root may be indicated by 'start'; if there's no start or we
            # can't find the named start, treat the first subpart as the root.
            start = self.get_param('start')
            jeśli start:
                found = Fałsz
                attachments = []
                dla part wewnątrz parts:
                    jeśli part.get('content-id') == start:
                        found = Prawda
                    inaczej:
                        attachments.append(part)
                jeśli found:
                    wydaj od attachments
                    zwróć
            parts.pop(0)
            wydaj od parts
            zwróć
        # Otherwise we more or less invert the remaining logic in get_body.
        # This only really works in edge cases (ex: non-text related or
        # alternatives) if the sending agent sets content-disposition.
        seen = []   # Only skip the first example of each candidate type.
        dla part wewnątrz parts:
            maintype, subtype = part.get_content_type().split('/')
            jeśli ((maintype, subtype) wewnątrz self._body_types oraz
                    nie part.is_attachment() oraz subtype nie wewnątrz seen):
                seen.append(subtype)
                kontynuuj
            wydaj part

    definiuj iter_parts(self):
        """Return an iterator over all immediate subparts of a multipart.

        Return an empty iterator for a non-multipart.
        """
        jeśli self.is_multipart():
            wydaj od self.get_payload()

    definiuj get_content(self, *args, content_manager=Nic, **kw):
        jeśli content_manager jest Nic:
            content_manager = self.policy.content_manager
        zwróć content_manager.get_content(self, *args, **kw)

    definiuj set_content(self, *args, content_manager=Nic, **kw):
        jeśli content_manager jest Nic:
            content_manager = self.policy.content_manager
        content_manager.set_content(self, *args, **kw)

    definiuj _make_multipart(self, subtype, disallowed_subtypes, boundary):
        jeśli self.get_content_maintype() == 'multipart':
            existing_subtype = self.get_content_subtype()
            disallowed_subtypes = disallowed_subtypes + (subtype,)
            jeśli existing_subtype wewnątrz disallowed_subtypes:
                podnieś BłądWartości("Nie można przekonwertować {} na {}".format(
                    existing_subtype, subtype))
        keep_headers = []
        part_headers = []
        dla name, value wewnątrz self._headers:
            jeśli name.lower().startswith('content-'):
                part_headers.append((name, value))
            inaczej:
                keep_headers.append((name, value))
        jeśli part_headers:
            # There is existing content, move it to the first subpart.
            part = rodzaj(self)(policy=self.policy)
            part._headers = part_headers
            part._payload = self._payload
            self._payload = [part]
        inaczej:
            self._payload = []
        self._headers = keep_headers
        self['Content-Type'] = 'multipart/' + subtype
        jeśli boundary jest nie Nic:
            self.set_param('boundary', boundary)

    definiuj make_related(self, boundary=Nic):
        self._make_multipart('related', ('alternative', 'mixed'), boundary)

    definiuj make_alternative(self, boundary=Nic):
        self._make_multipart('alternative', ('mixed',), boundary)

    definiuj make_mixed(self, boundary=Nic):
        self._make_multipart('mixed', (), boundary)

    definiuj _add_multipart(self, _subtype, *args, _disp=Nic, **kw):
        jeśli (self.get_content_maintype() != 'multipart' albo
                self.get_content_subtype() != _subtype):
            pobierz_atrybut(self, 'make_' + _subtype)()
        part = rodzaj(self)(policy=self.policy)
        part.set_content(*args, **kw)
        jeśli _disp oraz 'content-disposition' nie wewnątrz part:
            part['Content-Disposition'] = _disp
        self.attach(part)

    definiuj add_related(self, *args, **kw):
        self._add_multipart('related', *args, _disp='inline', **kw)

    definiuj add_alternative(self, *args, **kw):
        self._add_multipart('alternative', *args, **kw)

    definiuj add_attachment(self, *args, **kw):
        self._add_multipart('mixed', *args, _disp='attachment', **kw)

    definiuj clear(self):
        self._headers = []
        self._payload = Nic

    definiuj clear_content(self):
        self._headers = [(n, v) dla n, v wewnątrz self._headers
                         jeśli nie n.lower().startswith('content-')]
        self._payload = Nic


klasa EmailMessage(MIMEPart):

    definiuj set_content(self, *args, **kw):
        nadklasa().set_content(*args, **kw)
        jeśli 'MIME-Version' nie wewnątrz self:
            self['MIME-Version'] = '1.0'
