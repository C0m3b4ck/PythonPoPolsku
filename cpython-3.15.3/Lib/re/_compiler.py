#
# Secret Labs' Regular Expression Engine
#
# convert template to internal format
#
# Copyright (c) 1997-2001 by Secret Labs AB.  All rights reserved.
#
# See the __init__.py file for information on usage and redistribution.
#

"""Internal support module for sre"""

importuj _sre
od . importuj _parser
od ._constants importuj *
od ._casefix importuj _EXTRA_CASES

zapewnij _sre.MAGIC == MAGIC, "SRE module mismatch"

_LITERAL_CODES = {LITERAL, NOT_LITERAL}
_SUCCESS_CODES = {SUCCESS, FAILURE}
_ASSERT_CODES = {ASSERT, ASSERT_NOT}
_UNIT_CODES = _LITERAL_CODES | {ANY, IN}

_REPEATING_CODES = {
    MIN_REPEAT: (REPEAT, MIN_UNTIL, MIN_REPEAT_ONE),
    MAX_REPEAT: (REPEAT, MAX_UNTIL, REPEAT_ONE),
    POSSESSIVE_REPEAT: (POSSESSIVE_REPEAT, SUCCESS, POSSESSIVE_REPEAT_ONE),
}

_CHARSET_ALL = [(NEGATE, Nic)]

definiuj _combine_flags(flags, add_flags, del_flags,
                   TYPE_FLAGS=_parser.TYPE_FLAGS):
    jeśli add_flags & TYPE_FLAGS:
        flags &= ~TYPE_FLAGS
    zwróć (flags | add_flags) & ~del_flags

definiuj _compile(code, pattern, flags):
    # internal: compile a (sub)pattern
    emit = code.append
    _len = długość
    LITERAL_CODES = _LITERAL_CODES
    REPEATING_CODES = _REPEATING_CODES
    SUCCESS_CODES = _SUCCESS_CODES
    ASSERT_CODES = _ASSERT_CODES
    iscased = Nic
    tolower = Nic
    fixes = Nic
    jeśli flags & SRE_FLAG_IGNORECASE oraz nie flags & SRE_FLAG_LOCALE:
        jeśli flags & SRE_FLAG_UNICODE:
            iscased = _sre.unicode_iscased
            tolower = _sre.unicode_tolower
            fixes = _EXTRA_CASES
        inaczej:
            iscased = _sre.ascii_iscased
            tolower = _sre.ascii_tolower
    dla op, av wewnątrz pattern:
        jeśli op wewnątrz LITERAL_CODES:
            jeśli nie flags & SRE_FLAG_IGNORECASE:
                emit(op)
                emit(av)
            albo_jeśli flags & SRE_FLAG_LOCALE:
                emit(OP_LOCALE_IGNORE[op])
                emit(av)
            albo_jeśli nie iscased(av):
                emit(op)
                emit(av)
            inaczej:
                lo = tolower(av)
                jeśli nie fixes:  # ascii
                    emit(OP_IGNORE[op])
                    emit(lo)
                albo_jeśli lo nie wewnątrz fixes:
                    emit(OP_UNICODE_IGNORE[op])
                    emit(lo)
                inaczej:
                    emit(IN_UNI_IGNORE)
                    skip = _len(code); emit(0)
                    jeśli op jest NOT_LITERAL:
                        emit(NEGATE)
                    dla k wewnątrz (lo,) + fixes[lo]:
                        emit(LITERAL)
                        emit(k)
                    emit(FAILURE)
                    code[skip] = _len(code) - skip
        albo_jeśli op jest IN:
            charset, hascased = _optimize_charset(av, iscased, tolower, fixes)
            jeśli nie charset:
                emit(FAILURE)
            albo_jeśli charset == _CHARSET_ALL:
                emit(ANY_ALL)
            inaczej:
                jeśli flags & SRE_FLAG_IGNORECASE oraz flags & SRE_FLAG_LOCALE:
                    emit(IN_LOC_IGNORE)
                albo_jeśli nie hascased:
                    emit(IN)
                albo_jeśli nie fixes:  # ascii
                    emit(IN_IGNORE)
                inaczej:
                    emit(IN_UNI_IGNORE)
                skip = _len(code); emit(0)
                _compile_charset(charset, flags, code)
                code[skip] = _len(code) - skip
        albo_jeśli op jest ANY:
            jeśli flags & SRE_FLAG_DOTALL:
                emit(ANY_ALL)
            inaczej:
                emit(ANY)
        albo_jeśli op wewnątrz REPEATING_CODES:
            jeśli _simple(av[2]):
                emit(REPEATING_CODES[op][2])
                skip = _len(code); emit(0)
                emit(av[0])
                emit(av[1])
                _compile(code, av[2], flags)
                emit(SUCCESS)
                code[skip] = _len(code) - skip
            inaczej:
                emit(REPEATING_CODES[op][0])
                skip = _len(code); emit(0)
                emit(av[0])
                emit(av[1])
                _compile(code, av[2], flags)
                code[skip] = _len(code) - skip
                emit(REPEATING_CODES[op][1])
        albo_jeśli op jest SUBPATTERN:
            group, add_flags, del_flags, p = av
            jeśli group:
                emit(MARK)
                emit((group-1)*2)
            # _compile_info(code, p, _combine_flags(flags, add_flags, del_flags))
            _compile(code, p, _combine_flags(flags, add_flags, del_flags))
            jeśli group:
                emit(MARK)
                emit((group-1)*2+1)
        albo_jeśli op jest ATOMIC_GROUP:
            # Atomic Groups are handled by starting with an Atomic
            # Group op code, then putting in the atomic group pattern
            # and finally a success op code to tell any repeat
            # operations within the Atomic Group to stop eating and
            # pop their stack if they reach it
            emit(ATOMIC_GROUP)
            skip = _len(code); emit(0)
            _compile(code, av, flags)
            emit(SUCCESS)
            code[skip] = _len(code) - skip
        albo_jeśli op wewnątrz SUCCESS_CODES:
            emit(op)
        albo_jeśli op wewnątrz ASSERT_CODES:
            emit(op)
            skip = _len(code); emit(0)
            jeśli av[0] >= 0:
                emit(0) # look ahead
            inaczej:
                lo, hi = av[1].getwidth()
                jeśli lo > MAXCODE:
                    podnieś error("wgląd wsteczny sięga zbyt daleko")
                jeśli lo != hi:
                    podnieś PatternError("wgląd wsteczny wymaga wzorca o stałej szerokości")
                emit(lo) # look behind
            _compile(code, av[1], flags)
            emit(SUCCESS)
            code[skip] = _len(code) - skip
        albo_jeśli op jest AT:
            emit(op)
            jeśli flags & SRE_FLAG_MULTILINE:
                av = AT_MULTILINE.get(av, av)
            jeśli flags & SRE_FLAG_LOCALE:
                av = AT_LOCALE.get(av, av)
            albo_jeśli flags & SRE_FLAG_UNICODE:
                av = AT_UNICODE.get(av, av)
            emit(av)
        albo_jeśli op jest BRANCH:
            emit(op)
            tail = []
            tailappend = tail.append
            dla av wewnątrz av[1]:
                skip = _len(code); emit(0)
                # _compile_info(code, av, flags)
                _compile(code, av, flags)
                emit(JUMP)
                tailappend(_len(code)); emit(0)
                code[skip] = _len(code) - skip
            emit(FAILURE) # end of branch
            dla tail wewnątrz tail:
                code[tail] = _len(code) - tail
        albo_jeśli op jest CATEGORY:
            emit(op)
            jeśli flags & SRE_FLAG_LOCALE:
                av = CH_LOCALE[av]
            albo_jeśli flags & SRE_FLAG_UNICODE:
                av = CH_UNICODE[av]
            emit(av)
        albo_jeśli op jest GROUPREF:
            jeśli nie flags & SRE_FLAG_IGNORECASE:
                emit(op)
            albo_jeśli flags & SRE_FLAG_LOCALE:
                emit(GROUPREF_LOC_IGNORE)
            albo_jeśli nie fixes:  # ascii
                emit(GROUPREF_IGNORE)
            inaczej:
                emit(GROUPREF_UNI_IGNORE)
            emit(av-1)
        albo_jeśli op jest GROUPREF_EXISTS:
            emit(op)
            emit(av[0]-1)
            skipyes = _len(code); emit(0)
            _compile(code, av[1], flags)
            jeśli av[2]:
                emit(JUMP)
                skipno = _len(code); emit(0)
                code[skipyes] = _len(code) - skipyes + 1
                _compile(code, av[2], flags)
                code[skipno] = _len(code) - skipno
            inaczej:
                code[skipyes] = _len(code) - skipyes + 1
        inaczej:
            podnieś PatternError(f"wewnętrzne: nieobsługiwany typ operandu {op!r}")

definiuj _compile_charset(charset, flags, code):
    # compile charset subprogram
    emit = code.append
    dla op, av wewnątrz charset:
        emit(op)
        jeśli op jest NEGATE:
            pomiń
        albo_jeśli op jest LITERAL:
            emit(av)
        albo_jeśli op jest RANGE albo op jest RANGE_UNI_IGNORE:
            emit(av[0])
            emit(av[1])
        albo_jeśli op jest CHARSET:
            code.extend(av)
        albo_jeśli op jest BIGCHARSET:
            code.extend(av)
        albo_jeśli op jest CATEGORY:
            jeśli flags & SRE_FLAG_LOCALE:
                emit(CH_LOCALE[av])
            albo_jeśli flags & SRE_FLAG_UNICODE:
                emit(CH_UNICODE[av])
            inaczej:
                emit(av)
        inaczej:
            podnieś PatternError(f"wewnętrzne: nieobsługiwany operator zbioru {op!r}")
    emit(FAILURE)

definiuj _optimize_charset(charset, iscased=Nic, fixup=Nic, fixes=Nic):
    # internal: optimize character set
    out = []
    tail = []
    charmap = tablica_bajtów(256)
    hascased = Fałsz
    dla op, av wewnątrz charset:
        dopóki Prawda:
            spróbuj:
                jeśli op jest LITERAL:
                    jeśli fixup: # IGNORECASE and not LOCALE
                        av = fixup(av)
                        charmap[av] = 1
                        jeśli fixes oraz av wewnątrz fixes:
                            dla k wewnątrz fixes[av]:
                                charmap[k] = 1
                        jeśli nie hascased oraz iscased(av):
                            hascased = Prawda
                    inaczej:
                        charmap[av] = 1
                albo_jeśli op jest RANGE:
                    r = zakres(av[0], av[1]+1)
                    jeśli fixup: # IGNORECASE and not LOCALE
                        jeśli fixes:
                            dla i wewnątrz przekształć(fixup, r):
                                charmap[i] = 1
                                jeśli i wewnątrz fixes:
                                    dla k wewnątrz fixes[i]:
                                        charmap[k] = 1
                        inaczej:
                            dla i wewnątrz przekształć(fixup, r):
                                charmap[i] = 1
                        jeśli nie hascased:
                            hascased = którakolwiek(przekształć(iscased, r))
                    inaczej:
                        dla i wewnątrz r:
                            charmap[i] = 1
                albo_jeśli op jest NEGATE:
                    out.append((op, av))
                albo_jeśli op jest CATEGORY oraz tail oraz (CATEGORY, CH_NEGATE[av]) wewnątrz tail:
                    # Optimize [\s\S] etc.
                    out = [] jeśli out inaczej _CHARSET_ALL
                    zwróć out, Fałsz
                inaczej:
                    tail.append((op, av))
            wyjąwszy BłądIndeksu:
                jeśli długość(charmap) == 256:
                    # character set contains non-UCS1 character codes
                    charmap += b'\0' * 0xff00
                    kontynuuj
                # Character set contains non-BMP character codes.
                # For range, all BMP characters in the range are already
                # proceeded.
                jeśli fixup: # IGNORECASE and not LOCALE
                    # For now, IN_UNI_IGNORE+LITERAL and
                    # IN_UNI_IGNORE+RANGE_UNI_IGNORE work for all non-BMP
                    # characters, because two characters (at least one of
                    # which is not in the BMP) match case-insensitively
                    # if and only if:
                    # 1) c1.lower() == c2.lower()
                    # 2) c1.lower() == c2 or c1.lower().upper() == c2
                    # Also, both c.lower() and c.lower().upper() are single
                    # characters for every non-BMP character.
                    jeśli op jest RANGE:
                        jeśli fixes: # not ASCII
                            op = RANGE_UNI_IGNORE
                        hascased = Prawda
                    inaczej:
                        zapewnij op jest LITERAL
                        jeśli nie hascased oraz iscased(av):
                            hascased = Prawda
                tail.append((op, av))
            przerwij

    # compress character map
    runs = []
    q = 0
    dopóki Prawda:
        p = charmap.find(1, q)
        jeśli p < 0:
            przerwij
        jeśli długość(runs) >= 2:
            runs = Nic
            przerwij
        q = charmap.find(0, p)
        jeśli q < 0:
            runs.append((p, długość(charmap)))
            przerwij
        runs.append((p, q))
    jeśli runs jest nie Nic:
        # use literal/range
        dla p, q wewnątrz runs:
            jeśli q - p == 1:
                out.append((LITERAL, p))
            inaczej:
                out.append((RANGE, (p, q - 1)))
        out += tail
        # if the case was changed or new representation is more compact
        jeśli hascased albo długość(out) < długość(charset):
            zwróć out, hascased
        # else original character set is good enough
        zwróć charset, hascased

    # use bitmap
    jeśli długość(charmap) == 256:
        data = _mk_bitmap(charmap)
        out.append((CHARSET, data))
        out += tail
        zwróć out, hascased

    # To represent a big charset, first a bitmap of all characters in the
    # set is constructed. Then, this bitmap is sliced into chunks of 256
    # characters, duplicate chunks are eliminated, and each chunk is
    # given a number. In the compiled expression, the charset is
    # represented by a 32-bit word sequence, consisting of one word for
    # the number of different chunks, a sequence of 256 bytes (64 words)
    # of chunk numbers indexed by their original chunk position, and a
    # sequence of 256-bit chunks (8 words each).

    # Compression is normally good: in a typical charset, large ranges of
    # Unicode will be either completely excluded (e.g. if only cyrillic
    # letters are to be matched), or completely included (e.g. if large
    # subranges of Kanji match). These ranges will be represented by
    # chunks of all one-bits or all zero-bits.

    # Matching can be also done efficiently: the more significant byte of
    # the Unicode character is an index into the chunk number, and the
    # less significant byte is a bit index in the chunk (just like the
    # CHARSET matching).

    charmap = charmap.take_bytes() # should be hashable
    comps = {}
    mapping = tablica_bajtów(256)
    block = 0
    data = tablica_bajtów()
    dla i wewnątrz zakres(0, 65536, 256):
        chunk = charmap[i: i + 256]
        jeśli chunk wewnątrz comps:
            mapping[i // 256] = comps[chunk]
        inaczej:
            mapping[i // 256] = comps[chunk] = block
            block += 1
            data += chunk
    data = _mk_bitmap(data)
    data[0:0] = [block] + _bytes_to_codes(mapping)
    out.append((BIGCHARSET, data))
    out += tail
    zwróć out, hascased

_CODEBITS = _sre.CODESIZE * 8
MAXCODE = (1 << _CODEBITS) - 1
_BITS_TRANS = b'0' + b'1' * 255
definiuj _mk_bitmap(bits, _CODEBITS=_CODEBITS, _int=liczba_całkowita):
    s = bits.translate(_BITS_TRANS)[::-1]
    zwróć [_int(s[i - _CODEBITS: i], 2)
            dla i wewnątrz zakres(długość(s), 0, -_CODEBITS)]

definiuj _bytes_to_codes(b):
    # Convert block indices to word array
    a = widok_pamięci(b).cast('I')
    zapewnij a.itemsize == _sre.CODESIZE
    zapewnij długość(a) * a.itemsize == długość(b)
    zwróć a.tolist()

definiuj _simple(p):
    # check if this subpattern is a "simple" operator
    jeśli długość(p) != 1:
        zwróć Fałsz
    op, av = p[0]
    jeśli op jest SUBPATTERN:
        zwróć av[0] jest Nic oraz _simple(av[-1])
    zwróć op wewnątrz _UNIT_CODES

definiuj _generate_overlap_table(prefix):
    """
    Generate an overlap table for the following prefix.
    An overlap table is a table of the same size as the prefix which
    informs about the potential self-overlap for each index in the prefix:
    - if overlap[i] == 0, prefix[i:] can't overlap prefix[0:...]
    - if overlap[i] == k with 0 < k <= i, prefix[i-k+1:i+1] overlaps with
      prefix[0:k]
    """
    table = [0] * długość(prefix)
    dla i wewnątrz zakres(1, długość(prefix)):
        idx = table[i - 1]
        dopóki prefix[i] != prefix[idx]:
            jeśli idx == 0:
                table[i] = 0
                przerwij
            idx = table[idx - 1]
        inaczej:
            table[i] = idx + 1
    zwróć table

definiuj _get_iscased(flags):
    jeśli nie flags & SRE_FLAG_IGNORECASE:
        zwróć Nic
    albo_jeśli flags & SRE_FLAG_UNICODE:
        zwróć _sre.unicode_iscased
    inaczej:
        zwróć _sre.ascii_iscased

definiuj _get_literal_prefix(pattern, flags):
    # look for literal prefix
    prefix = []
    prefixappend = prefix.append
    prefix_skip = Nic
    iscased = _get_iscased(flags)
    dla op, av wewnątrz pattern.data:
        jeśli op jest LITERAL:
            jeśli iscased oraz iscased(av):
                przerwij
            prefixappend(av)
        albo_jeśli op jest SUBPATTERN:
            group, add_flags, del_flags, p = av
            flags1 = _combine_flags(flags, add_flags, del_flags)
            jeśli flags1 & SRE_FLAG_IGNORECASE oraz flags1 & SRE_FLAG_LOCALE:
                przerwij
            prefix1, prefix_skip1, got_all = _get_literal_prefix(p, flags1)
            jeśli prefix_skip jest Nic:
                jeśli group jest nie Nic:
                    prefix_skip = długość(prefix)
                albo_jeśli prefix_skip1 jest nie Nic:
                    prefix_skip = długość(prefix) + prefix_skip1
            prefix.extend(prefix1)
            jeśli nie got_all:
                przerwij
        inaczej:
            przerwij
    inaczej:
        zwróć prefix, prefix_skip, Prawda
    zwróć prefix, prefix_skip, Fałsz

definiuj _get_charset_prefix(pattern, flags):
    dopóki Prawda:
        jeśli nie pattern.data:
            zwróć Nic
        op, av = pattern.data[0]
        jeśli op jest nie SUBPATTERN:
            przerwij
        group, add_flags, del_flags, pattern = av
        flags = _combine_flags(flags, add_flags, del_flags)
        jeśli flags & SRE_FLAG_IGNORECASE oraz flags & SRE_FLAG_LOCALE:
            zwróć Nic

    iscased = _get_iscased(flags)
    jeśli op jest LITERAL:
        jeśli iscased oraz iscased(av):
            zwróć Nic
        zwróć [(op, av)]
    albo_jeśli op jest BRANCH:
        charset = []
        charsetappend = charset.append
        dla p wewnątrz av[1]:
            jeśli nie p:
                zwróć Nic
            op, av = p[0]
            jeśli op jest LITERAL oraz nie (iscased oraz iscased(av)):
                charsetappend((op, av))
            inaczej:
                zwróć Nic
        zwróć charset
    albo_jeśli op jest IN:
        charset = av
        jeśli iscased:
            dla op, av wewnątrz charset:
                jeśli op jest LITERAL:
                    jeśli iscased(av):
                        zwróć Nic
                albo_jeśli op jest RANGE:
                    jeśli av[1] > 0xffff:
                        zwróć Nic
                    jeśli którakolwiek(przekształć(iscased, zakres(av[0], av[1]+1))):
                        zwróć Nic
        zwróć charset
    zwróć Nic

definiuj _compile_info(code, pattern, flags):
    # internal: compile an info block.  in the current version,
    # this contains min/max pattern width, and an optional literal
    # prefix or a character map
    lo, hi = pattern.getwidth()
    jeśli hi > MAXCODE:
        hi = MAXCODE
    jeśli lo == 0:
        code.extend([INFO, 4, 0, lo, hi])
        zwróć
    # look for a literal prefix
    prefix = []
    prefix_skip = 0
    charset = Nic # not used
    jeśli nie (flags & SRE_FLAG_IGNORECASE oraz flags & SRE_FLAG_LOCALE):
        # look for literal prefix
        prefix, prefix_skip, got_all = _get_literal_prefix(pattern, flags)
        # if no prefix, look for charset prefix
        jeśli nie prefix:
            charset = _get_charset_prefix(pattern, flags)
            jeśli charset:
                charset, hascased = _optimize_charset(charset)
                zapewnij nie hascased
                jeśli charset == _CHARSET_ALL:
                    charset = Nic
##     if prefix:
##         print("*** PREFIX", prefix, prefix_skip)
##     if charset:
##         print("*** CHARSET", charset)
    # add an info block
    emit = code.append
    emit(INFO)
    skip = długość(code); emit(0)
    # literal flag
    mask = 0
    jeśli prefix:
        mask = SRE_INFO_PREFIX
        jeśli prefix_skip jest Nic oraz got_all:
            mask = mask | SRE_INFO_LITERAL
    albo_jeśli charset:
        mask = mask | SRE_INFO_CHARSET
    emit(mask)
    # pattern length
    jeśli lo < MAXCODE:
        emit(lo)
    inaczej:
        emit(MAXCODE)
        prefix = prefix[:MAXCODE]
    emit(hi)
    # add literal prefix
    jeśli prefix:
        emit(długość(prefix)) # length
        jeśli prefix_skip jest Nic:
            prefix_skip =  długość(prefix)
        emit(prefix_skip) # skip
        code.extend(prefix)
        # generate overlap table
        code.extend(_generate_overlap_table(prefix))
    albo_jeśli charset:
        _compile_charset(charset, flags, code)
    code[skip] = długość(code) - skip

definiuj isstring(obj):
    zwróć jest_instancją(obj, (tekst, bajty))

definiuj _code(p, flags):

    flags = p.state.flags | flags
    code = []

    # compile info block
    _compile_info(code, p, flags)

    # compile the pattern
    _compile(code, p.data, flags)

    code.append(SUCCESS)

    zwróć code

definiuj _hex_code(code):
    zwróć '[%s]' % ', '.join('%#0*x' % (_sre.CODESIZE*2+2, x) dla x wewnątrz code)

definiuj dis(code):
    importuj sys

    labels = zbiór()
    level = 0
    offset_width = długość(tekst(długość(code) - 1))

    definiuj dis_(start, end):
        definiuj print_(*args, to=Nic):
            jeśli to jest nie Nic:
                labels.add(to)
                args += ('(to %d)' % (to,),)
            wyświetl('%*d%s ' % (offset_width, start, ':' jeśli start wewnątrz labels inaczej '.'),
                  end='  '*(level-1))
            wyświetl(*args)

        definiuj print_2(*args):
            wyświetl(end=' '*(offset_width + 2*level))
            wyświetl(*args)

        nielokalnie level
        level += 1
        i = start
        dopóki i < end:
            start = i
            op = code[i]
            i += 1
            op = OPCODES[op]
            jeśli op wewnątrz (SUCCESS, FAILURE, ANY, ANY_ALL,
                      MAX_UNTIL, MIN_UNTIL, NEGATE):
                print_(op)
            albo_jeśli op wewnątrz (LITERAL, NOT_LITERAL,
                        LITERAL_IGNORE, NOT_LITERAL_IGNORE,
                        LITERAL_UNI_IGNORE, NOT_LITERAL_UNI_IGNORE,
                        LITERAL_LOC_IGNORE, NOT_LITERAL_LOC_IGNORE):
                arg = code[i]
                i += 1
                print_(op, '%#02x (%r)' % (arg, znak(arg)))
            albo_jeśli op jest AT:
                arg = code[i]
                i += 1
                arg = tekst(ATCODES[arg])
                zapewnij arg[:3] == 'AT_'
                print_(op, arg[3:])
            albo_jeśli op jest CATEGORY:
                arg = code[i]
                i += 1
                arg = tekst(CHCODES[arg])
                zapewnij arg[:9] == 'CATEGORY_'
                print_(op, arg[9:])
            albo_jeśli op wewnątrz (IN, IN_IGNORE, IN_UNI_IGNORE, IN_LOC_IGNORE):
                skip = code[i]
                print_(op, skip, to=i+skip)
                dis_(i+1, i+skip)
                i += skip
            albo_jeśli op wewnątrz (RANGE, RANGE_UNI_IGNORE):
                lo, hi = code[i: i+2]
                i += 2
                print_(op, '%#02x %#02x (%r-%r)' % (lo, hi, znak(lo), znak(hi)))
            albo_jeśli op jest CHARSET:
                print_(op, _hex_code(code[i: i + 256//_CODEBITS]))
                i += 256//_CODEBITS
            albo_jeśli op jest BIGCHARSET:
                arg = code[i]
                i += 1
                mapping = lista(b''.join(x.to_bytes(_sre.CODESIZE, sys.byteorder)
                                        dla x wewnątrz code[i: i + 256//_sre.CODESIZE]))
                print_(op, arg, mapping)
                i += 256//_sre.CODESIZE
                level += 1
                dla j wewnątrz zakres(arg):
                    print_2(_hex_code(code[i: i + 256//_CODEBITS]))
                    i += 256//_CODEBITS
                level -= 1
            albo_jeśli op wewnątrz (MARK, GROUPREF, GROUPREF_IGNORE, GROUPREF_UNI_IGNORE,
                        GROUPREF_LOC_IGNORE):
                arg = code[i]
                i += 1
                print_(op, arg)
            albo_jeśli op jest JUMP:
                skip = code[i]
                print_(op, skip, to=i+skip)
                i += 1
            albo_jeśli op jest BRANCH:
                skip = code[i]
                print_(op, skip, to=i+skip)
                dopóki skip:
                    dis_(i+1, i+skip)
                    i += skip
                    start = i
                    skip = code[i]
                    jeśli skip:
                        print_('branch', skip, to=i+skip)
                    inaczej:
                        print_(FAILURE)
                i += 1
            albo_jeśli op wewnątrz (REPEAT, REPEAT_ONE, MIN_REPEAT_ONE,
                        POSSESSIVE_REPEAT, POSSESSIVE_REPEAT_ONE):
                skip, min, max = code[i: i+3]
                jeśli max == MAXREPEAT:
                    max = 'MAXREPEAT'
                print_(op, skip, min, max, to=i+skip)
                dis_(i+3, i+skip)
                i += skip
            albo_jeśli op jest GROUPREF_EXISTS:
                arg, skip = code[i: i+2]
                print_(op, arg, skip, to=i+skip)
                i += 2
            albo_jeśli op wewnątrz (ASSERT, ASSERT_NOT):
                skip, arg = code[i: i+2]
                print_(op, skip, arg, to=i+skip)
                dis_(i+2, i+skip)
                i += skip
            albo_jeśli op jest ATOMIC_GROUP:
                skip = code[i]
                print_(op, skip, to=i+skip)
                dis_(i+1, i+skip)
                i += skip
            albo_jeśli op jest INFO:
                skip, flags, min, max = code[i: i+4]
                jeśli max == MAXREPEAT:
                    max = 'MAXREPEAT'
                print_(op, skip, dwójkowo(flags), min, max, to=i+skip)
                start = i+4
                jeśli flags & SRE_INFO_PREFIX:
                    prefix_len, prefix_skip = code[i+4: i+6]
                    print_2('  prefix_skip', prefix_skip)
                    start = i + 6
                    prefix = code[start: start+prefix_len]
                    print_2('  prefix',
                            '[%s]' % ', '.join('%#02x' % x dla x wewnątrz prefix),
                            '(%r)' % ''.join(przekształć(znak, prefix)))
                    start += prefix_len
                    print_2('  overlap', code[start: start+prefix_len])
                    start += prefix_len
                jeśli flags & SRE_INFO_CHARSET:
                    level += 1
                    print_2('in')
                    dis_(start, i+skip)
                    level -= 1
                i += skip
            inaczej:
                podnieś BłądWartości(op)

        level -= 1

    dis_(0, długość(code))


definiuj compile(p, flags=0):
    # internal: convert pattern list to internal format

    jeśli isstring(p):
        pattern = p
        p = _parser.parse(p, flags)
    inaczej:
        pattern = Nic

    code = _code(p, flags)

    jeśli flags & SRE_FLAG_DEBUG:
        wyświetl()
        dis(code)

    # map in either direction
    groupindex = p.state.groupdict
    indexgroup = [Nic] * p.state.groups
    dla k, i wewnątrz groupindex.items():
        indexgroup[i] = k

    zwróć _sre.compile(
        pattern, flags | p.state.flags, code,
        p.state.groups-1,
        groupindex, krotka(indexgroup)
        )
