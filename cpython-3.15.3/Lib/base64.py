"""Base16, Base32, Base64 (RFC 4648), Base85 and Ascii85 data encodings"""

# Modified 04-Oct-1995 by Jack Jansen to use binascii module
# Modified 30-Dec-2003 by Barry Warsaw to add full RFC 3548 support
# Modified 22-May-2007 by Guido van Rossum to use bytes everywhere

importuj binascii


__all__ = [
    # Legacy interface exports traditional RFC 2045 Base64 encodings
    'encode', 'decode', 'encodebytes', 'decodebytes',
    # Generalized interface for other encodings
    'b64encode', 'b64decode', 'b32encode', 'b32decode',
    'b32hexencode', 'b32hexdecode', 'b16encode', 'b16decode',
    # Base85 and Ascii85 encodings
    'b85encode', 'b85decode', 'a85encode', 'a85decode', 'z85encode', 'z85decode',
    # Standard Base64 encoding
    'standard_b64encode', 'standard_b64decode',
    # Some common Base64 alternatives.  As referenced by RFC 3458, see thread
    # starting at:
    #
    # http://zgp.org/pipermail/p2p-hackers/2001-September/000316.html
    'urlsafe_b64encode', 'urlsafe_b64decode',
    ]


_NOT_SPECIFIED = ['NOT SPECIFIED']

bytes_types = (bajty, tablica_bajtów)  # Types acceptable as binary data

definiuj _bytes_from_decode_data(s):
    jeśli jest_instancją(s, tekst):
        spróbuj:
            zwróć s.encode('ascii')
        wyjąwszy BłądKodowaniaUnicode:
            podnieś BłądWartości('argument tekstowy powinien zawierać tylko znaki ASCII')
    jeśli jest_instancją(s, bytes_types):
        zwróć s
    spróbuj:
        zwróć widok_pamięci(s).tobytes()
    wyjąwszy BłądTypu:
        podnieś BłądTypu("argument powinien być obiektem przypominającym bajty albo tekstem ASCII, nie %r" % s.__class__.__name__) od Nic


# Base64 encoding/decoding uses binascii

definiuj b64encode(s, altchars=Nic, *, padded=Prawda, wrapcol=0):
    """Encode the bytes-like object s using Base64 and return a bytes object.

    Optional altchars should be a byte string of length 2 which specifies an
    alternative alphabet for the '+' and '/' characters.  This allows an
    application to e.g. generate url or filesystem safe Base64 strings.

    If padded is false, omit padding in the output.

    If wrapcol is non-zero, insert a newline (b'\\n') character after at most
    every wrapcol characters.
    """
    jeśli altchars jest nie Nic:
        jeśli długość(altchars) != 2:
            podnieś BłądWartości(f'nieprawidłowe altchars: {altchars!r}')
        alphabet = binascii.BASE64_ALPHABET[:-2] + altchars
        zwróć binascii.b2a_base64(s, padded=padded, wrapcol=wrapcol, newline=Fałsz,
                                   alphabet=alphabet)
    zwróć binascii.b2a_base64(s, padded=padded, wrapcol=wrapcol, newline=Fałsz)


definiuj b64decode(s, altchars=Nic, validate=_NOT_SPECIFIED,
              *, padded=Prawda, ignorechars=_NOT_SPECIFIED, canonical=Fałsz):
    """Decode the Base64 encoded bytes-like object or ASCII string s.

    Optional altchars must be a bytes-like object or ASCII string of length 2
    which specifies the alternative alphabet used instead of the '+' and '/'
    characters.

    If padded is false, padding in input is not required.

    The result is returned as a bytes object.  A binascii.Error is raised if
    s is incorrectly padded.

    If ignorechars is specified, it should be a byte string containing
    characters to ignore from the input.  The default value of validate is
    True if ignorechars is specified, False otherwise.

    If validate is false, characters that are neither in the normal base-64
    alphabet nor the alternative alphabet are discarded prior to the
    padding check.  If validate is true, these non-alphabet characters in
    the input result in a binascii.Error if they are not in ignorechars.
    For more information about the strict base64 check, see:

    https://docs.python.org/3.11/library/binascii.html#binascii.a2b_base64
    """
    s = _bytes_from_decode_data(s)
    jeśli validate jest _NOT_SPECIFIED:
        validate = ignorechars jest nie _NOT_SPECIFIED
    badchar = Nic
    jeśli altchars jest nie Nic:
        altchars = _bytes_from_decode_data(altchars)
        jeśli długość(altchars) != 2:
            podnieś BłądWartości(f'nieprawidłowe altchars: {altchars!r}')
        jeśli ignorechars jest _NOT_SPECIFIED:
            dla b wewnątrz b'+/':
                jeśli b nie wewnątrz altchars oraz b wewnątrz s:
                    badchar = b
                    przerwij
            s = s.translate(bajty.maketrans(altchars, b'+/'))
        inaczej:
            alphabet = binascii.BASE64_ALPHABET[:-2] + altchars
            zwróć binascii.a2b_base64(s, strict_mode=validate,
                                       alphabet=alphabet,
                                       padded=padded, ignorechars=ignorechars,
                                       canonical=canonical)
    jeśli ignorechars jest _NOT_SPECIFIED:
        ignorechars = b''
    result = binascii.a2b_base64(s, strict_mode=validate,
                                 padded=padded, ignorechars=ignorechars,
                                 canonical=canonical)
    jeśli badchar jest nie Nic:
        importuj warnings
        jeśli validate:
            warnings.warn(f'nieprawidłowy znak {znak(badchar)!a} w danych Base64 z altchars={altchars!r} i validate=True będzie błędem w przyszłych wersjach Pythona',
                          OstrzeżeniePrzestarzenia, stacklevel=2)
        inaczej:
            warnings.warn(f'nieprawidłowy znak {znak(badchar)!a} w danych Base64 z altchars={altchars!r} i validate=False zostanie odrzucony w przyszłych wersjach Pythona',
                          OstrzeżenieOPrzyszłości, stacklevel=2)
    zwróć result


definiuj standard_b64encode(s):
    """Encode bytes-like object s using the standard Base64 alphabet.

    The result is returned as a bytes object.
    """
    zwróć b64encode(s)

definiuj standard_b64decode(s):
    """Decode bytes encoded with the standard Base64 alphabet.

    Argument s is a bytes-like object or ASCII string to decode.  The result
    is returned as a bytes object.  A binascii.Error is raised if the input
    is incorrectly padded.  Characters that are not in the standard alphabet
    are discarded prior to the padding check.
    """
    zwróć b64decode(s)


_urlsafe_decode_translation = bajty.maketrans(b'-_', b'+/')

definiuj urlsafe_b64encode(s, *, padded=Prawda):
    """Encode bytes using the URL- and filesystem-safe Base64 alphabet.

    Argument s is a bytes-like object to encode.  The result is returned as a
    bytes object.  The alphabet uses '-' instead of '+' and '_' instead of
    '/'.

    If padded is false, omit padding in the output.
    """
    zwróć binascii.b2a_base64(s, padded=padded, newline=Fałsz,
                               alphabet=binascii.URLSAFE_BASE64_ALPHABET)

definiuj urlsafe_b64decode(s, *, padded=Fałsz):
    """Decode bytes using the URL- and filesystem-safe Base64 alphabet.

    Argument s is a bytes-like object or ASCII string to decode.  The result
    is returned as a bytes object.  A binascii.Error is raised if the input
    is incorrectly padded.  Characters that are not in the URL-safe base-64
    alphabet, and are not a plus '+' or slash '/', are discarded prior to the
    padding check.

    If padded is false, padding in input is not required.

    The alphabet uses '-' instead of '+' and '_' instead of '/'.
    """
    s = _bytes_from_decode_data(s)
    badchar = Nic
    dla b wewnątrz b'+/':
        jeśli b wewnątrz s:
            badchar = b
            przerwij
    s = s.translate(_urlsafe_decode_translation)
    result = binascii.a2b_base64(s, strict_mode=Fałsz, padded=padded)
    jeśli badchar jest nie Nic:
        importuj warnings
        warnings.warn(f'nieprawidłowy znak {znak(badchar)!a} w danych URL-safe Base64 zostanie odrzucony w przyszłych wersjach Pythona',
                      OstrzeżenieOPrzyszłości, stacklevel=2)
    zwróć result



# Base32 encoding/decoding must be done in Python
_B32_ENCODE_DOCSTRING = '''
Encode the bytes-like objects using {encoding} and return a bytes object.

If padded is false, omit padding in the output.

If wrapcol is non-zero, insert a newline (b'\\n') character after at most
every wrapcol characters.
'''
_B32_DECODE_DOCSTRING = '''
Decode the {encoding} encoded bytes-like object or ASCII string s.

Optional casefold is a flag specifying whether a lowercase alphabet is
acceptable as input.  For security purposes, the default is False.

If padded is false, padding in input is not required.

ignorechars should be a byte string containing characters to ignore
from the input.
{extra_args}
The result is returned as a bytes object.  A binascii.Error is raised if
the input is incorrectly padded or if there are non-alphabet
characters present in the input.
'''
_B32_DECODE_MAP01_DOCSTRING = '''
RFC 4648 allows for optional mapping of the digit 0 (zero) to the
letter O (oh), and for optional mapping of the digit 1 (one) to
either the letter I (eye) or letter L (el).  The optional argument
map01 when not None, specifies which letter the digit 1 should be
mapped to (when map01 is not None, the digit 0 is always mapped to
the letter O).  For security purposes the default is None, so that
0 and 1 are not allowed in the input.
'''

definiuj b32encode(s, *, padded=Prawda, wrapcol=0):
    zwróć binascii.b2a_base32(s, padded=padded, wrapcol=wrapcol)
b32encode.__doc__ = _B32_ENCODE_DOCSTRING.format(encoding='base32')

definiuj b32decode(s, casefold=Fałsz, map01=Nic, *, padded=Prawda, ignorechars=b'',
              canonical=Fałsz):
    s = _bytes_from_decode_data(s)
    # Handle section 2.4 zero and one mapping.  The flag map01 will be either
    # False, or the character to map the digit 1 (one) to.  It should be
    # either L (el) or I (eye).
    jeśli map01 jest nie Nic:
        map01 = _bytes_from_decode_data(map01)
        s = s.translate(bajty.maketrans(b'01', b'O' + map01))
    jeśli casefold:
        s = s.upper()
    zwróć binascii.a2b_base32(s, padded=padded, ignorechars=ignorechars,
                               canonical=canonical)
b32decode.__doc__ = _B32_DECODE_DOCSTRING.format(encoding='base32',
                                        extra_args=_B32_DECODE_MAP01_DOCSTRING)

definiuj b32hexencode(s, *, padded=Prawda, wrapcol=0):
    zwróć binascii.b2a_base32(s, padded=padded, wrapcol=wrapcol,
                               alphabet=binascii.BASE32HEX_ALPHABET)
b32hexencode.__doc__ = _B32_ENCODE_DOCSTRING.format(encoding='base32hex')

definiuj b32hexdecode(s, casefold=Fałsz, *, padded=Prawda, ignorechars=b'',
                 canonical=Fałsz):
    s = _bytes_from_decode_data(s)
    # base32hex does not have the 01 mapping
    jeśli casefold:
        s = s.upper()
    zwróć binascii.a2b_base32(s, alphabet=binascii.BASE32HEX_ALPHABET,
                               padded=padded, ignorechars=ignorechars,
                               canonical=canonical)
b32hexdecode.__doc__ = _B32_DECODE_DOCSTRING.format(encoding='base32hex',
                                                    extra_args='')


# RFC 4648, Base 16 Alphabet specifies uppercase, but hexlify() returns
# lowercase.  The RFC also recommends against accepting input case
# insensitively.
definiuj b16encode(s, *, wrapcol=0):
    """Encode the bytes-like object s using Base16 and return a bytes object.

    If wrapcol is non-zero, insert a newline (b'\\n') character after at most
    every wrapcol characters.
    """
    jeśli nie wrapcol:
        zwróć binascii.hexlify(s).upper()
    jeśli wrapcol < 0:
        podnieś BłądWartości('Ujemny wrapcol')
    jeśli wrapcol < 2:
        wrapcol = 2
    zwróć binascii.hexlify(s, bytes_per_sep=-(wrapcol//2), sep=b'\n').upper()


definiuj b16decode(s, casefold=Fałsz, *, ignorechars=b''):
    """Decode the Base16 encoded bytes-like object or ASCII string s.

    Optional casefold is a flag specifying whether a lowercase alphabet is
    acceptable as input.  For security purposes, the default is False.

    ignorechars should be a byte string containing characters to ignore
    from the input.

    The result is returned as a bytes object.  A binascii.Error is raised if
    s is incorrectly padded or if there are non-alphabet characters present
    in the input.
    """
    jeśli nie casefold:
        s = _bytes_from_decode_data(s)
        jeśli nie jest_instancją(ignorechars, bajty):
            ignorechars = bajty(widok_pamięci(ignorechars))
        dla b wewnątrz b'abcdef':
            jeśli b wewnątrz s oraz b nie wewnątrz ignorechars:
                podnieś binascii.Error('Znaleziono cyfrę inną niż base16')
        s = s.translate(Nic, delete=b'abcdef')
    zwróć binascii.unhexlify(s, ignorechars=ignorechars)

#
# Ascii85 encoding/decoding
#
definiuj a85encode(b, *, foldspaces=Fałsz, wrapcol=0, pad=Fałsz, adobe=Fałsz):
    """Encode bytes-like object b using Ascii85 and return a bytes object.

    foldspaces is an optional flag that uses the special short sequence 'y'
    instead of 4 consecutive spaces (ASCII 0x20) as supported by 'btoa'. This
    feature is not supported by the standard encoding used in PDF.

    If wrapcol is non-zero, insert a newline (b'\\n') character after at most
    every wrapcol characters.

    pad controls whether zero-padding applied to the end of the input
    is fully retained in the output encoding, as done by btoa,
    producing an exact multiple of 5 bytes of output.

    adobe controls whether the encoded byte sequence is framed with <~
    and ~>, as in a PostScript base-85 string literal.  Note that
    while ASCII85Decode streams in PDF documents must be terminated
    with ~>, they must not use a leading <~.

    """
    zwróć binascii.b2a_ascii85(b, foldspaces=foldspaces,
                                adobe=adobe, wrapcol=wrapcol, pad=pad)

definiuj a85decode(b, *, foldspaces=Fałsz, adobe=Fałsz, ignorechars=b' \t\n\r\v',
              canonical=Fałsz):
    """Decode the Ascii85 encoded bytes-like object or ASCII string b.

    foldspaces is a flag that specifies whether the 'y' short sequence
    should be accepted as shorthand for 4 consecutive spaces (ASCII
    0x20).  This feature is not supported by the standard Ascii85
    encoding used in PDF and PostScript.

    adobe controls whether the <~ and ~> markers are present. While
    the leading <~ is not required, the input must end with ~>, or a
    ValueError is raised.

    ignorechars should be a byte string containing characters to ignore from the
    input. This should only contain whitespace characters, and by default
    contains all whitespace characters in ASCII.

    If canonical is true, non-canonical encodings are rejected.

    The result is returned as a bytes object.
    """
    zwróć binascii.a2b_ascii85(b, foldspaces=foldspaces,
                                adobe=adobe, ignorechars=ignorechars,
                                canonical=canonical)

definiuj b85encode(b, pad=Fałsz, *, wrapcol=0):
    """Encode bytes-like object b in base85 format and return a bytes object.

    If wrapcol is non-zero, insert a newline (b'\\n') character after at most
    every wrapcol characters.

    The input is padded with b'\0' so its length is a multiple of 4
    bytes before encoding.  If pad is true, all the resulting
    characters are retained in the output, which will always be a
    multiple of 5 bytes.
    """
    zwróć binascii.b2a_base85(b, wrapcol=wrapcol, pad=pad)

definiuj b85decode(b, *, ignorechars=b'', canonical=Fałsz):
    """Decode the base85-encoded bytes-like object or ASCII string b

    If canonical is true, non-canonical encodings are rejected.

    The result is returned as a bytes object.
    """
    zwróć binascii.a2b_base85(b, ignorechars=ignorechars,
                               canonical=canonical)

definiuj z85encode(s, pad=Fałsz, *, wrapcol=0):
    """Encode bytes-like object b in z85 format and return a bytes object.

    If wrapcol is non-zero, insert a newline (b'\\n') character after at most
    every wrapcol characters.

    The input is padded with b'\0' so its length is a multiple of
    bytes before encoding.  If pad is true, all the resulting
    characters are retained in the output, which will always be a
    multiple of 5 bytes, as required by the ZeroMQ standard.
    """
    zwróć binascii.b2a_base85(s, wrapcol=wrapcol, pad=pad,
                               alphabet=binascii.Z85_ALPHABET)

definiuj z85decode(s, *, ignorechars=b'', canonical=Fałsz):
    """Decode the z85-encoded bytes-like object or ASCII string b

    If canonical is true, non-canonical encodings are rejected.

    The result is returned as a bytes object.
    """
    zwróć binascii.a2b_base85(s, alphabet=binascii.Z85_ALPHABET,
                               ignorechars=ignorechars, canonical=canonical)

# Legacy interface.  This code could be cleaned up since I don't believe
# binascii has any line length limitations.  It just doesn't seem worth it
# though.  The files should be opened in binary mode.

MAXLINESIZE = 76 # Excluding the CRLF
MAXBINSIZE = (MAXLINESIZE//4)*3

definiuj encode(input, output):
    """Encode a file; input and output are binary files."""
    dopóki s := input.read(MAXBINSIZE):
        dopóki długość(s) < MAXBINSIZE oraz (ns := input.read(MAXBINSIZE-długość(s))):
            s += ns
        line = binascii.b2a_base64(s)
        output.write(line)


definiuj decode(input, output):
    """Decode a file; input and output are binary files."""
    dopóki line := input.readline():
        s = binascii.a2b_base64(line)
        output.write(s)

definiuj _input_type_check(s):
    spróbuj:
        m = widok_pamięci(s)
    wyjąwszy BłądTypu jako err:
        msg = "expected bytes-like object, not %s" % s.__class__.__name__
        podnieś BłądTypu(msg) od err
    jeśli m.format nie wewnątrz ('c', 'b', 'B'):
        msg = ("expected single byte elements, not %r from %s" %
                                          (m.format, s.__class__.__name__))
        podnieś BłądTypu(msg)
    jeśli m.ndim != 1:
        msg = ("expected 1-D data, not %d-D data from %s" %
                                          (m.ndim, s.__class__.__name__))
        podnieś BłądTypu(msg)


definiuj encodebytes(s):
    """Encode a bytestring into a bytes object containing multiple lines
    of base-64 data."""
    _input_type_check(s)
    result = binascii.b2a_base64(s, wrapcol=MAXLINESIZE)
    jeśli result == b'\n':
        zwróć b''
    zwróć result


definiuj decodebytes(s):
    """Decode a bytestring of base-64 data into a bytes object."""
    _input_type_check(s)
    zwróć binascii.a2b_base64(s)


# Usable as a script...
definiuj main():
    """Small main program"""
    importuj sys, getopt
    usage = f"""usage: {sys.argv[0]} [-h|-d|-e|-u] [file|-]
        -h: print this help message and exit
        -d, -u: decode
        -e: encode (default)"""
    spróbuj:
        opts, args = getopt.getopt(sys.argv[1:], 'hdeu')
    wyjąwszy getopt.error jako msg:
        sys.stdout = sys.stderr
        wyświetl(msg)
        wyświetl(usage)
        sys.exit(2)
    func = encode
    dla o, a wewnątrz opts:
        jeśli o == '-e': func = encode
        jeśli o == '-d': func = decode
        jeśli o == '-u': func = decode
        jeśli o == '-h': wyświetl(usage); zwróć
    jeśli args oraz args[0] != '-':
        przy otwórz(args[0], 'rb') jako f:
            func(f, sys.stdout.buffer)
    inaczej:
        jeśli sys.stdin.isatty():
            # gh-138775: read terminal input data all at once to detect EOF
            importuj io
            data = sys.stdin.buffer.read()
            buffer = io.BytesIO(data)
        inaczej:
            buffer = sys.stdin.buffer
        func(buffer, sys.stdout.buffer)


jeśli __name__ == '__main__':
    main()
