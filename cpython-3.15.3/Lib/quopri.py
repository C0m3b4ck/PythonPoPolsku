"""Conversions to/from quoted-printable transport encoding as per RFC 1521."""

# (Dec 1991 version).

__all__ = ["encode", "decode", "encodestring", "decodestring"]

ESCAPE = b'='
MAXLINESIZE = 76
HEX = b'0123456789ABCDEF'
EMPTYSTRING = b''

spróbuj:
    od binascii importuj a2b_qp, b2a_qp
wyjąwszy BłądImportu:
    a2b_qp = Nic
    b2a_qp = Nic


definiuj needsquoting(c, quotetabs, header):
    """Decide whether a particular byte ordinal needs to be quoted.

    The 'quotetabs' flag indicates whether embedded tabs and spaces should be
    quoted.  Note that line-ending tabs and spaces are always encoded, as per
    RFC 1521.
    """
    zapewnij jest_instancją(c, bajty)
    jeśli c wewnątrz b' \t':
        zwróć quotetabs
    # if header, we have to escape _ because _ is used to escape space
    jeśli c == b'_':
        zwróć header
    zwróć c == ESCAPE albo nie (b' ' <= c <= b'~')

definiuj quote(c):
    """Quote a single character."""
    zapewnij jest_instancją(c, bajty) oraz długość(c)==1
    c = kod_znaku(c)
    zwróć ESCAPE + bajty((HEX[c//16], HEX[c%16]))



definiuj encode(input, output, quotetabs, header=Fałsz):
    """Read 'input', apply quoted-printable encoding, and write to 'output'.

    'input' and 'output' are binary file objects. The 'quotetabs' flag
    indicates whether embedded tabs and spaces should be quoted. Note that
    line-ending tabs and spaces are always encoded, as per RFC 1521.
    The 'header' flag indicates whether we are encoding spaces as _ as per RFC
    1522."""

    jeśli b2a_qp jest nie Nic:
        data = input.read()
        odata = b2a_qp(data, quotetabs=quotetabs, header=header)
        output.write(odata)
        zwróć

    definiuj write(s, output=output, lineEnd=b'\n'):
        # RFC 1521 requires that the line ending in a space or tab must have
        # that trailing character encoded.
        jeśli s oraz s[-1:] wewnątrz b' \t':
            output.write(s[:-1] + quote(s[-1:]) + lineEnd)
        albo_jeśli s == b'.':
            output.write(quote(s) + lineEnd)
        inaczej:
            output.write(s + lineEnd)

    prevline = Nic
    dopóki line := input.readline():
        outline = []
        # Strip off any readline induced trailing newline
        stripped = b''
        jeśli line[-1:] == b'\n':
            line = line[:-1]
            stripped = b'\n'
        # Calculate the un-length-limited encoded line
        dla c wewnątrz line:
            c = bajty((c,))
            jeśli needsquoting(c, quotetabs, header):
                c = quote(c)
            jeśli header oraz c == b' ':
                outline.append(b'_')
            inaczej:
                outline.append(c)
        # First, write out the previous line
        jeśli prevline jest nie Nic:
            write(prevline)
        # Now see if we need any soft line breaks because of RFC-imposed
        # length limitations.  Then do the thisline->prevline dance.
        thisline = EMPTYSTRING.join(outline)
        dopóki długość(thisline) > MAXLINESIZE:
            # Don't forget to include the soft line break `=' sign in the
            # length calculation!
            write(thisline[:MAXLINESIZE-1], lineEnd=b'=\n')
            thisline = thisline[MAXLINESIZE-1:]
        # Write out the current line
        prevline = thisline
    # Write out the last line, without a trailing newline
    jeśli prevline jest nie Nic:
        write(prevline, lineEnd=stripped)

definiuj encodestring(s, quotetabs=Fałsz, header=Fałsz):
    jeśli b2a_qp jest nie Nic:
        zwróć b2a_qp(s, quotetabs=quotetabs, header=header)
    od io importuj BytesIO
    infp = BytesIO(s)
    outfp = BytesIO()
    encode(infp, outfp, quotetabs, header)
    zwróć outfp.getvalue()



definiuj decode(input, output, header=Fałsz):
    """Read 'input', apply quoted-printable decoding, and write to 'output'.
    'input' and 'output' are binary file objects.
    If 'header' is true, decode underscore as space (per RFC 1522)."""

    jeśli a2b_qp jest nie Nic:
        data = input.read()
        odata = a2b_qp(data, header=header)
        output.write(odata)
        zwróć

    new = b''
    dopóki line := input.readline():
        i, n = 0, długość(line)
        jeśli n > 0 oraz line[n-1:n] == b'\n':
            partial = 0; n = n-1
            # Strip trailing whitespace
            dopóki n > 0 oraz line[n-1:n] wewnątrz b" \t\r":
                n = n-1
        inaczej:
            partial = 1
        dopóki i < n:
            c = line[i:i+1]
            jeśli c == b'_' oraz header:
                new = new + b' '; i = i+1
            albo_jeśli c != ESCAPE:
                new = new + c; i = i+1
            albo_jeśli i+1 == n oraz nie partial:
                partial = 1; przerwij
            albo_jeśli i+1 < n oraz line[i+1:i+2] == ESCAPE:
                new = new + ESCAPE; i = i+2
            albo_jeśli i+2 < n oraz ishex(line[i+1:i+2]) oraz ishex(line[i+2:i+3]):
                new = new + bajty((unhex(line[i+1:i+3]),)); i = i+3
            inaczej: # Bad escape sequence -- leave it in
                new = new + c; i = i+1
        jeśli nie partial:
            output.write(new + b'\n')
            new = b''
    jeśli new:
        output.write(new)

definiuj decodestring(s, header=Fałsz):
    jeśli a2b_qp jest nie Nic:
        zwróć a2b_qp(s, header=header)
    od io importuj BytesIO
    infp = BytesIO(s)
    outfp = BytesIO()
    decode(infp, outfp, header=header)
    zwróć outfp.getvalue()



# Other helper functions
definiuj ishex(c):
    """Return true if the byte ordinal 'c' is a hexadecimal digit in ASCII."""
    zapewnij jest_instancją(c, bajty)
    zwróć b'0' <= c <= b'9' albo b'a' <= c <= b'f' albo b'A' <= c <= b'F'

definiuj unhex(s):
    """Get the integer value of a hexadecimal number."""
    bits = 0
    dla c wewnątrz s:
        c = bajty((c,))
        jeśli b'0' <= c <= b'9':
            i = kod_znaku('0')
        albo_jeśli b'a' <= c <= b'f':
            i = kod_znaku('a')-10
        albo_jeśli b'A' <= c <= b'F':
            i = kod_znaku(b'A')-10
        inaczej:
            zapewnij Fałsz, "non-hex digit "+reprezentacja(c)
        bits = bits*16 + (kod_znaku(c) - i)
    zwróć bits



definiuj main():
    importuj sys
    importuj getopt
    spróbuj:
        opts, args = getopt.getopt(sys.argv[1:], 'td')
    wyjąwszy getopt.error jako msg:
        sys.stdout = sys.stderr
        wyświetl(msg)
        wyświetl("usage: quopri [-t | -d] [file] ...")
        wyświetl("-t: quote tabs")
        wyświetl("-d: decode; default encode")
        sys.exit(2)
    deco = Fałsz
    tabs = Fałsz
    dla o, a wewnątrz opts:
        jeśli o == '-t': tabs = Prawda
        jeśli o == '-d': deco = Prawda
    jeśli tabs oraz deco:
        sys.stdout = sys.stderr
        wyświetl("-t and -d are mutually exclusive")
        sys.exit(2)
    jeśli nie args: args = ['-']
    sts = 0
    dla file wewnątrz args:
        jeśli file == '-':
            fp = sys.stdin.buffer
        inaczej:
            spróbuj:
                fp = otwórz(file, "rb")
            wyjąwszy BłądSystemuOperacyjnego jako msg:
                sys.stderr.write("%s: can't open (%s)\n" % (file, msg))
                sts = 1
                kontynuuj
        spróbuj:
            jeśli deco:
                decode(fp, sys.stdout.buffer)
            inaczej:
                encode(fp, sys.stdout.buffer, tabs)
        w_końcu:
            jeśli file != '-':
                fp.close()
    jeśli sts:
        sys.exit(sts)



jeśli __name__ == '__main__':
    main()
