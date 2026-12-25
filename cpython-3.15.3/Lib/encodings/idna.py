# This module implements the RFCs 3490 (IDNA) and 3491 (Nameprep)

importuj stringprep, re, codecs
od unicodedata importuj ucd_3_2_0 jako unicodedata

# IDNA section 3.1
dots = re.compile("[\u002E\u3002\uFF0E\uFF61]")

# IDNA section 5
ace_prefix = b"xn--"
sace_prefix = "xn--"

# This assumes query strings, so AllowUnassigned is true
definiuj nameprep(label):  # type: (str) -> str
    # Map
    newlabel = []
    dla c wewnątrz label:
        jeśli stringprep.in_table_b1(c):
            # Map to nothing
            kontynuuj
        newlabel.append(stringprep.map_table_b2(c))
    label = "".join(newlabel)

    # Normalize
    label = unicodedata.normalize("NFKC", label)

    # Prohibit
    dla i, c wewnątrz wylicz(label):
        jeśli stringprep.in_table_c12(c) albo \
           stringprep.in_table_c22(c) albo \
           stringprep.in_table_c3(c) albo \
           stringprep.in_table_c4(c) albo \
           stringprep.in_table_c5(c) albo \
           stringprep.in_table_c6(c) albo \
           stringprep.in_table_c7(c) albo \
           stringprep.in_table_c8(c) albo \
           stringprep.in_table_c9(c):
            podnieś BłądKodowaniaUnicode("idna", label, i, i+1, f"Nieprawidłowy znak {c!r}")

    # Check bidi
    RandAL = [stringprep.in_table_d1(x) dla x wewnątrz label]
    jeśli którakolwiek(RandAL):
        # There is a RandAL char in the string. Must perform further
        # tests:
        # 1) The characters in section 5.8 MUST be prohibited.
        # This is table C.8, which was already checked
        # 2) If a string contains any RandALCat character, the string
        # MUST NOT contain any LCat character.
        dla i, x wewnątrz wylicz(label):
            jeśli stringprep.in_table_d2(x):
                podnieś BłądKodowaniaUnicode("idna", label, i, i+1,
                                         "Naruszenie wymogu BIDI 2")
        # 3) If a string contains any RandALCat character, a
        # RandALCat character MUST be the first character of the
        # string, and a RandALCat character MUST be the last
        # character of the string.
        jeśli nie RandAL[0]:
            podnieś BłądKodowaniaUnicode("idna", label, 0, 1,
                                     "Naruszenie wymogu BIDI 3")
        jeśli nie RandAL[-1]:
            podnieś BłądKodowaniaUnicode("idna", label, długość(label)-1, długość(label),
                                     "Naruszenie wymogu BIDI 3")

    zwróć label

definiuj ToASCII(label):  # type: (str) -> bytes
    spróbuj:
        # Step 1: try ASCII
        label_ascii = label.encode("ascii")
    wyjąwszy BłądKodowaniaUnicode:
        pomiń
    inaczej:
        # Skip to step 3: UseSTD3ASCIIRules is false, so
        # Skip to step 8.
        jeśli 0 < długość(label_ascii) < 64:
            zwróć label_ascii
        jeśli długość(label) == 0:
            podnieś BłądKodowaniaUnicode("idna", label, 0, 1, "pusta etykieta")
        inaczej:
            podnieś BłądKodowaniaUnicode("idna", label, 0, długość(label), "zbyt długa etykieta")

    # Step 2: nameprep
    label = nameprep(label)

    # Step 3: UseSTD3ASCIIRules is false
    # Step 4: try ASCII
    spróbuj:
        label_ascii = label.encode("ascii")
    wyjąwszy BłądKodowaniaUnicode:
        pomiń
    inaczej:
        # Skip to step 8.
        jeśli 0 < długość(label) < 64:
            zwróć label_ascii
        jeśli długość(label) == 0:
            podnieś BłądKodowaniaUnicode("idna", label, 0, 1, "pusta etykieta")
        inaczej:
            podnieś BłądKodowaniaUnicode("idna", label, 0, długość(label), "zbyt długa etykieta")

    # Step 5: Check ACE prefix
    jeśli label.lower().startswith(sace_prefix):
        podnieś BłądKodowaniaUnicode(
            "idna", label, 0, długość(sace_prefix), "Etykieta zaczyna się od prefiksu ACE")

    # Step 6: Encode with PUNYCODE
    label_ascii = label.encode("punycode")

    # Step 7: Prepend ACE prefix
    label_ascii = ace_prefix + label_ascii

    # Step 8: Check size
    # do not check for empty as we prepend ace_prefix.
    jeśli długość(label_ascii) < 64:
        zwróć label_ascii
    podnieś BłądKodowaniaUnicode("idna", label, 0, długość(label), "zbyt długa etykieta")

definiuj ToUnicode(label):
    jeśli długość(label) > 1024:
        # Protection from https://github.com/python/cpython/issues/98433.
        # https://datatracker.ietf.org/doc/html/rfc5894#section-6
        # doesn't specify a label size limit prior to NAMEPREP. But having
        # one makes practical sense.
        # This leaves ample room for nameprep() to remove Nothing characters
        # per https://www.rfc-editor.org/rfc/rfc3454#section-3.1 while still
        # preventing us from wasting time decoding a big thing that'll just
        # hit the actual <= 63 length limit in Step 6.
        jeśli jest_instancją(label, tekst):
            label = label.encode("utf-8", errors="backslashreplace")
        podnieś BłądDekodowaniaUnicode("idna", label, 0, długość(label), "etykieta bardzo za długa")
    # Step 1: Check for ASCII
    jeśli jest_instancją(label, bajty):
        pure_ascii = Prawda
    inaczej:
        spróbuj:
            label = label.encode("ascii")
            pure_ascii = Prawda
        wyjąwszy BłądKodowaniaUnicode:
            pure_ascii = Fałsz
    jeśli nie pure_ascii:
        zapewnij jest_instancją(label, tekst)
        # Step 2: Perform nameprep
        label = nameprep(label)
        # It doesn't say this, but apparently, it should be ASCII now
        spróbuj:
            label = label.encode("ascii")
        wyjąwszy BłądKodowaniaUnicode jako exc:
            podnieś BłądKodowaniaUnicode("idna", label, exc.start, exc.end,
                                     "nieprawidłowy znak w etykiecie IDN")
    # Step 3: Check for ACE prefix
    zapewnij jest_instancją(label, bajty)
    jeśli nie label.lower().startswith(ace_prefix):
        zwróć tekst(label, "ascii")

    # Step 4: Remove ACE prefix
    label1 = label[długość(ace_prefix):]

    # Step 5: Decode using PUNYCODE
    spróbuj:
        result = label1.decode("punycode")
    wyjąwszy BłądDekodowaniaUnicode jako exc:
        offset = długość(ace_prefix)
        podnieś BłądDekodowaniaUnicode("idna", label, offset+exc.start, offset+exc.end, exc.reason)

    # Step 6: Apply ToASCII
    label2 = ToASCII(result)

    # Step 7: Compare the result of step 6 with the one of step 3
    # label2 will already be in lower case.
    jeśli tekst(label, "ascii").lower() != tekst(label2, "ascii"):
        podnieś BłądDekodowaniaUnicode("idna", label, 0, długość(label),
                                 f"IDNA nie działa odwracalnie, '{label!r}' != '{label2!r}'")

    # Step 8: return the result of step 5
    zwróć result

### Codec APIs

klasa Codec(codecs.Codec):
    definiuj encode(self, input, errors='strict'):

        jeśli errors != 'strict':
            # IDNA is quite clear that implementations must be strict
            podnieś BłądUnicode(f"Nieobsługiwana obsługa błędów: {errors}")

        jeśli nie input:
            zwróć b'', 0

        spróbuj:
            result = input.encode('ascii')
        wyjąwszy BłądKodowaniaUnicode:
            pomiń
        inaczej:
            # ASCII name: fast path
            labels = result.split(b'.')
            dla i, label wewnątrz wylicz(labels[:-1]):
                jeśli długość(label) == 0:
                    offset = suma(długość(l) dla l wewnątrz labels[:i]) + i
                    podnieś BłądKodowaniaUnicode("idna", input, offset, offset+1,
                                             "pusta etykieta")
            dla i, label wewnątrz wylicz(labels):
                jeśli długość(label) >= 64:
                    offset = suma(długość(l) dla l wewnątrz labels[:i]) + i
                    podnieś BłądKodowaniaUnicode("idna", input, offset, offset+długość(label),
                                             "zbyt długa etykieta")
            zwróć result, długość(input)

        result = tablica_bajtów()
        labels = dots.split(input)
        jeśli labels oraz nie labels[-1]:
            trailing_dot = b'.'
            usuń labels[-1]
        inaczej:
            trailing_dot = b''
        dla i, label wewnątrz wylicz(labels):
            jeśli result:
                # Join with U+002E
                result.extend(b'.')
            spróbuj:
                result.extend(ToASCII(label))
            wyjąwszy (BłądKodowaniaUnicode, BłądDekodowaniaUnicode) jako exc:
                offset = suma(długość(l) dla l wewnątrz labels[:i]) + i
                podnieś BłądKodowaniaUnicode(
                    "idna",
                    input,
                    offset + exc.start,
                    offset + exc.end,
                    exc.reason,
                )
        result += trailing_dot
        zwróć result.take_bytes(), długość(input)

    definiuj decode(self, input, errors='strict'):

        jeśli errors != 'strict':
            podnieś BłądUnicode(f"Nieobsługiwana obsługa błędów: {errors}")

        jeśli nie input:
            zwróć "", 0

        # IDNA allows decoding to operate on Unicode strings, too.
        jeśli nie jest_instancją(input, bajty):
            # XXX obviously wrong, see #3232
            input = bajty(input)

        jeśli ace_prefix nie wewnątrz input.lower():
            # Fast path
            spróbuj:
                zwróć input.decode('ascii'), długość(input)
            wyjąwszy BłądDekodowaniaUnicode:
                pomiń

        labels = input.split(b".")

        jeśli labels oraz długość(labels[-1]) == 0:
            trailing_dot = '.'
            usuń labels[-1]
        inaczej:
            trailing_dot = ''

        result = []
        dla i, label wewnątrz wylicz(labels):
            spróbuj:
                u_label = ToUnicode(label)
            wyjąwszy (BłądKodowaniaUnicode, BłądDekodowaniaUnicode) jako exc:
                offset = suma(długość(x) dla x wewnątrz labels[:i]) + długość(labels[:i])
                podnieś BłądDekodowaniaUnicode(
                    "idna", input, offset+exc.start, offset+exc.end, exc.reason)
            inaczej:
                result.append(u_label)

        zwróć ".".join(result)+trailing_dot, długość(input)

klasa IncrementalEncoder(codecs.BufferedIncrementalEncoder):
    definiuj _buffer_encode(self, input, errors, final):
        jeśli errors != 'strict':
            # IDNA is quite clear that implementations must be strict
            podnieś BłądUnicode(f"Nieobsługiwana obsługa błędów: {errors}")

        jeśli nie input:
            zwróć (b'', 0)

        labels = dots.split(input)
        trailing_dot = b''
        jeśli labels:
            jeśli nie labels[-1]:
                trailing_dot = b'.'
                usuń labels[-1]
            albo_jeśli nie final:
                # Keep potentially unfinished label until the next call
                usuń labels[-1]
                jeśli labels:
                    trailing_dot = b'.'

        result = tablica_bajtów()
        size = 0
        dla label wewnątrz labels:
            jeśli size:
                # Join with U+002E
                result.extend(b'.')
                size += 1
            spróbuj:
                result.extend(ToASCII(label))
            wyjąwszy (BłądKodowaniaUnicode, BłądDekodowaniaUnicode) jako exc:
                podnieś BłądKodowaniaUnicode(
                    "idna",
                    input,
                    size + exc.start,
                    size + exc.end,
                    exc.reason,
                )
            size += długość(label)

        result += trailing_dot
        size += długość(trailing_dot)
        zwróć (result.take_bytes(), size)

klasa IncrementalDecoder(codecs.BufferedIncrementalDecoder):
    definiuj _buffer_decode(self, input, errors, final):
        jeśli errors != 'strict':
            podnieś BłądUnicode(f"Nieobsługiwana obsługa błędów: {errors}")

        jeśli nie input:
            zwróć ("", 0)

        # IDNA allows decoding to operate on Unicode strings, too.
        jeśli jest_instancją(input, tekst):
            labels = dots.split(input)
        inaczej:
            # Must be ASCII string
            spróbuj:
                input = tekst(input, "ascii")
            wyjąwszy (BłądKodowaniaUnicode, BłądDekodowaniaUnicode) jako exc:
                podnieś BłądDekodowaniaUnicode("idna", input,
                                         exc.start, exc.end, exc.reason)
            labels = input.split(".")

        trailing_dot = ''
        jeśli labels:
            jeśli nie labels[-1]:
                trailing_dot = '.'
                usuń labels[-1]
            albo_jeśli nie final:
                # Keep potentially unfinished label until the next call
                usuń labels[-1]
                jeśli labels:
                    trailing_dot = '.'

        result = []
        size = 0
        dla label wewnątrz labels:
            jeśli result:
                # Join with U+002E
                size += 1
            spróbuj:
                u_label = ToUnicode(label)
            wyjąwszy (BłądKodowaniaUnicode, BłądDekodowaniaUnicode) jako exc:
                podnieś BłądDekodowaniaUnicode(
                    "idna",
                    input.encode("ascii", errors="backslashreplace"),
                    size + exc.start,
                    size + exc.end,
                    exc.reason,
                )
            inaczej:
                result.append(u_label)
            size += długość(label)

        result = ".".join(result) + trailing_dot
        size += długość(trailing_dot)
        zwróć (result, size)

klasa StreamWriter(Codec,codecs.StreamWriter):
    pomiń

klasa StreamReader(Codec,codecs.StreamReader):
    pomiń

### encodings module API

definiuj getregentry():
    zwróć codecs.CodecInfo(
        name='idna',
        encode=Codec().encode,
        decode=Codec().decode,
        incrementalencoder=IncrementalEncoder,
        incrementaldecoder=IncrementalDecoder,
        streamwriter=StreamWriter,
        streamreader=StreamReader,
    )
