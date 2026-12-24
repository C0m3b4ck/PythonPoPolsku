""" Codec for the Punycode encoding, as specified in RFC 3492

Written by Martin v. Löwis.
"""

importuj codecs

##################### Encoding #####################################

definiuj segregate(str):
    """3.1 Basic code point segregation"""
    base = tablica_bajtów()
    extended = zbiór()
    dla c wewnątrz str:
        jeśli kod_znaku(c) < 128:
            base.append(kod_znaku(c))
        inaczej:
            extended.add(c)
    extended = posortuj(extended)
    zwróć base.take_bytes(), extended

definiuj selective_len(str, max):
    """Return the length of str, considering only characters below max."""
    res = 0
    dla c wewnątrz str:
        jeśli kod_znaku(c) < max:
            res += 1
    zwróć res

definiuj selective_find(str, char, index, pos):
    """Return a pair (index, pos), indicating the next occurrence of
    char in str. index is the position of the character considering
    only ordinals up to and including char, and pos is the position in
    the full string. index/pos is the starting position in the full
    string."""

    l = długość(str)
    dopóki 1:
        pos += 1
        jeśli pos == l:
            zwróć (-1, -1)
        c = str[pos]
        jeśli c == char:
            zwróć index+1, pos
        albo_jeśli c < char:
            index += 1

definiuj insertion_unsort(str, extended):
    """3.2 Insertion unsort coding"""
    oldchar = 0x80
    result = []
    oldindex = -1
    dla c wewnątrz extended:
        index = pos = -1
        char = kod_znaku(c)
        curlen = selective_len(str, char)
        delta = (curlen+1) * (char - oldchar)
        dopóki 1:
            index,pos = selective_find(str,c,index,pos)
            jeśli index == -1:
                przerwij
            delta += index - oldindex
            result.append(delta-1)
            oldindex = index
            delta = 0
        oldchar = char

    zwróć result

definiuj T(j, bias):
    # Punycode parameters: tmin = 1, tmax = 26, base = 36
    res = 36 * (j + 1) - bias
    jeśli res < 1: zwróć 1
    jeśli res > 26: zwróć 26
    zwróć res

digits = b"abcdefghijklmnopqrstuvwxyz0123456789"
definiuj generate_generalized_integer(N, bias):
    """3.3 Generalized variable-length integers"""
    result = tablica_bajtów()
    j = 0
    dopóki 1:
        t = T(j, bias)
        jeśli N < t:
            result.append(digits[N])
            zwróć result.take_bytes()
        result.append(digits[t + ((N - t) % (36 - t))])
        N = (N - t) // (36 - t)
        j += 1

definiuj adapt(delta, first, numchars):
    jeśli first:
        delta //= 700
    inaczej:
        delta //= 2
    delta += delta // numchars
    # ((base - tmin) * tmax) // 2 == 455
    divisions = 0
    dopóki delta > 455:
        delta = delta // 35 # base - tmin
        divisions += 36
    bias = divisions + (36 * delta // (delta + 38))
    zwróć bias


definiuj generate_integers(baselen, deltas):
    """3.4 Bias adaptation"""
    # Punycode parameters: initial bias = 72, damp = 700, skew = 38
    result = tablica_bajtów()
    bias = 72
    dla points, delta wewnątrz wylicz(deltas):
        s = generate_generalized_integer(delta, bias)
        result.extend(s)
        bias = adapt(delta, points==0, baselen+points+1)
    zwróć result.take_bytes()

definiuj punycode_encode(text):
    base, extended = segregate(text)
    deltas = insertion_unsort(text, extended)
    extended = generate_integers(długość(base), deltas)
    jeśli base:
        zwróć base + b"-" + extended
    zwróć extended

##################### Decoding #####################################

definiuj decode_generalized_number(extended, extpos, bias, errors):
    """3.3 Generalized variable-length integers"""
    result = 0
    w = 1
    j = 0
    dopóki 1:
        spróbuj:
            char = extended[extpos]
        wyjąwszy BłądIndeksu:
            jeśli errors == "strict":
                podnieś BłądDekodowaniaUnicode("punycode", extended, extpos, extpos+1,
                                         "incomplete punycode string")
            zwróć extpos + 1, Nic
        extpos += 1
        jeśli 0x41 <= char <= 0x5A: # A-Z
            digit = char - 0x41
        albo_jeśli 0x30 <= char <= 0x39:
            digit = char - 22 # 0x30-26
        albo_jeśli errors == "strict":
            podnieś BłądDekodowaniaUnicode("punycode", extended, extpos-1, extpos,
                                     f"Nieprawidłowy rozszerzony punkt kodowy '{extended[extpos-1]}'")
        inaczej:
            zwróć extpos, Nic
        t = T(j, bias)
        result += digit * w
        jeśli digit < t:
            zwróć extpos, result
        w = w * (36 - t)
        j += 1


definiuj insertion_sort(base, extended, errors):
    """3.2 Insertion sort coding"""
    # This function raises UnicodeDecodeError with position in the extended.
    # Caller should add the offset.
    char = 0x80
    pos = -1
    bias = 72
    extpos = 0

    dopóki extpos < długość(extended):
        newpos, delta = decode_generalized_number(extended, extpos,
                                                  bias, errors)
        jeśli delta jest Nic:
            # There was an error in decoding. We can't continue because
            # synchronization is lost.
            zwróć base
        pos += delta+1
        char += pos // (długość(base) + 1)
        jeśli char > 0x10FFFF:
            jeśli errors == "strict":
                podnieś BłądDekodowaniaUnicode(
                    "punycode", extended, pos-1, pos,
                    f"Nieprawidłowy znak U+{char:x}")
            char = kod_znaku('?')
        pos = pos % (długość(base) + 1)
        base = base[:pos] + znak(char) + base[pos:]
        bias = adapt(delta, (extpos == 0), długość(base))
        extpos = newpos
    zwróć base

definiuj punycode_decode(text, errors):
    jeśli jest_instancją(text, tekst):
        text = text.encode("ascii")
    jeśli jest_instancją(text, widok_pamięci):
        text = bajty(text)
    pos = text.rfind(b"-")
    jeśli pos == -1:
        base = ""
        extended = text.upper()
    inaczej:
        spróbuj:
            base = tekst(text[:pos], "ascii", errors)
        wyjąwszy BłądDekodowaniaUnicode jako exc:
            podnieś BłądDekodowaniaUnicode("ascii", text, exc.start, exc.end,
                                     exc.reason) od Nic
        extended = text[pos+1:].upper()
    spróbuj:
        zwróć insertion_sort(base, extended, errors)
    wyjąwszy BłądDekodowaniaUnicode jako exc:
        offset = pos + 1
        podnieś BłądDekodowaniaUnicode("punycode", text,
                                 offset+exc.start, offset+exc.end,
                                 exc.reason) od Nic

### Codec APIs

klasa Codec(codecs.Codec):

    definiuj encode(self, input, errors='strict'):
        res = punycode_encode(input)
        zwróć res, długość(input)

    definiuj decode(self, input, errors='strict'):
        jeśli errors nie wewnątrz ('strict', 'replace', 'ignore'):
            podnieś BłądUnicode(f"Nieobsługiwana obsługa błędów: {errors}")
        res = punycode_decode(input, errors)
        zwróć res, długość(input)

klasa IncrementalEncoder(codecs.IncrementalEncoder):
    definiuj encode(self, input, final=Fałsz):
        zwróć punycode_encode(input)

klasa IncrementalDecoder(codecs.IncrementalDecoder):
    definiuj decode(self, input, final=Fałsz):
        jeśli self.errors nie wewnątrz ('strict', 'replace', 'ignore'):
            podnieś BłądUnicode(f"Nieobsługiwana obsługa błędów: {self.errors}")
        zwróć punycode_decode(input, self.errors)

klasa StreamWriter(Codec,codecs.StreamWriter):
    pomiń

klasa StreamReader(Codec,codecs.StreamReader):
    pomiń

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='punycode',
        encode=Codec().encode,
        decode=Codec().decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
    )
