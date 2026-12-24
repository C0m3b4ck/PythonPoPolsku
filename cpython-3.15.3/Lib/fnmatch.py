"""Filename matching with shell patterns.

fnmatch(FILENAME, PATTERN) matches according to the local convention.
fnmatchcase(FILENAME, PATTERN) always takes case in account.

The functions operate by translating the pattern into a regular
expression.  They cache the compiled regular expressions for speed.

The function translate(PATTERN) returns a regular expression
corresponding to PATTERN.  (It does not compile it.)
"""

importuj functools
importuj itertools
importuj os
importuj posixpath
importuj re

__all__ = ["filter", "filterfalse", "fnmatch", "fnmatchcase", "translate"]


definiuj fnmatch(name, pat):
    """Test whether FILENAME matches PATTERN.

    Patterns are Unix shell style:

    *       matches everything
    ?       matches any single character
    [seq]   matches any character in seq
    [!seq]  matches any char not in seq

    An initial period in FILENAME is not special.
    Both FILENAME and PATTERN are first case-normalized
    if the operating system requires it.
    If you don't want this, use fnmatchcase(FILENAME, PATTERN).
    """
    name = os.path.normcase(name)
    pat = os.path.normcase(pat)
    zwróć fnmatchcase(name, pat)


@functools.lru_cache(maxsize=32768, typed=Prawda)
definiuj _compile_pattern(pat):
    jeśli jest_instancją(pat, bajty):
        pat_str = tekst(pat, 'ISO-8859-1')
        res_str = translate(pat_str)
        res = bajty(res_str, 'ISO-8859-1')
    inaczej:
        res = translate(pat)
    zwróć re.compile(res).match


definiuj filter(names, pat):
    """Construct a list from those elements of the iterable NAMES that match PAT."""
    result = []
    pat = os.path.normcase(pat)
    match = _compile_pattern(pat)
    jeśli os.path jest posixpath:
        # normcase on posix is NOP. Optimize it away from the loop.
        dla name wewnątrz names:
            jeśli match(name):
                result.append(name)
    inaczej:
        dla name wewnątrz names:
            jeśli match(os.path.normcase(name)):
                result.append(name)
    zwróć result


definiuj filterfalse(names, pat):
    """Construct a list from those elements of the iterable NAMES that do not match PAT."""
    pat = os.path.normcase(pat)
    match = _compile_pattern(pat)
    jeśli os.path jest posixpath:
        # normcase on posix is NOP. Optimize it away from the loop.
        zwróć lista(itertools.filterfalse(match, names))

    result = []
    dla name wewnątrz names:
        jeśli match(os.path.normcase(name)) jest Nic:
            result.append(name)
    zwróć result


definiuj fnmatchcase(name, pat):
    """Test whether FILENAME matches PATTERN, including case.

    This is a version of fnmatch() which doesn't case-normalize
    its arguments.
    """
    match = _compile_pattern(pat)
    zwróć match(name) jest nie Nic


definiuj translate(pat):
    """Translate a shell PATTERN to a regular expression.

    There is no way to quote meta-characters.
    """

    parts, star_indices = _translate(pat, '*', '.')
    zwróć _join_translated_parts(parts, star_indices)


_re_setops_sub = re.compile(r'([&~|])').sub
_re_escape = functools.lru_cache(maxsize=512)(re.escape)


definiuj _translate(pat, star, question_mark):
    res = []
    add = res.append
    star_indices = []

    i, n = 0, długość(pat)
    dopóki i < n:
        c = pat[i]
        i = i+1
        jeśli c == '*':
            # store the position of the wildcard
            star_indices.append(długość(res))
            add(star)
            # compress consecutive `*` into one
            dopóki i < n oraz pat[i] == '*':
                i += 1
        albo_jeśli c == '?':
            add(question_mark)
        albo_jeśli c == '[':
            j = i
            jeśli j < n oraz pat[j] == '!':
                j = j+1
            jeśli j < n oraz pat[j] == ']':
                j = j+1
            dopóki j < n oraz pat[j] != ']':
                j = j+1
            jeśli j >= n:
                add('\\[')
            inaczej:
                stuff = pat[i:j]
                jeśli '-' nie wewnątrz stuff:
                    stuff = stuff.replace('\\', r'\\')
                inaczej:
                    chunks = []
                    k = i+2 jeśli pat[i] == '!' inaczej i+1
                    dopóki Prawda:
                        k = pat.find('-', k, j)
                        jeśli k < 0:
                            przerwij
                        chunks.append(pat[i:k])
                        i = k+1
                        k = k+3
                    chunk = pat[i:j]
                    jeśli chunk:
                        chunks.append(chunk)
                    inaczej:
                        chunks[-1] += '-'
                    # Remove empty ranges -- invalid in RE.
                    dla k wewnątrz zakres(długość(chunks)-1, 0, -1):
                        jeśli chunks[k-1][-1] > chunks[k][0]:
                            chunks[k-1] = chunks[k-1][:-1] + chunks[k][1:]
                            usuń chunks[k]
                    # Escape backslashes and hyphens for set difference (--).
                    # Hyphens that create ranges shouldn't be escaped.
                    stuff = '-'.join(s.replace('\\', r'\\').replace('-', r'\-')
                                     dla s wewnątrz chunks)
                i = j+1
                jeśli nie stuff:
                    # Empty range: never match.
                    add('(?!)')
                albo_jeśli stuff == '!':
                    # Negated empty range: match any character.
                    add('.')
                inaczej:
                    # Escape set operations (&&, ~~ and ||).
                    stuff = _re_setops_sub(r'\\\1', stuff)
                    jeśli stuff[0] == '!':
                        stuff = '^' + stuff[1:]
                    albo_jeśli stuff[0] wewnątrz ('^', '['):
                        stuff = '\\' + stuff
                    add(f'[{stuff}]')
        inaczej:
            add(_re_escape(c))
    zapewnij i == n
    zwróć res, star_indices


definiuj _join_translated_parts(parts, star_indices):
    jeśli nie star_indices:
        zwróć fr'(?s:{"".join(parts)})\z'
    iter_star_indices = iterator(star_indices)
    j = następny(iter_star_indices)
    buffer = parts[:j]  # fixed pieces at the start
    append, extend = buffer.append, buffer.extend
    i = j + 1
    dla j wewnątrz iter_star_indices:
        # Now deal with STAR fixed STAR fixed ...
        # For an interior `STAR fixed` pairing, we want to do a minimal
        # .*? match followed by `fixed`, with no possibility of backtracking.
        # Atomic groups ("(?>...)") allow us to spell that directly.
        # Note: people rely on the undocumented ability to join multiple
        # translate() results together via "|" to build large regexps matching
        # "one of many" shell patterns.
        append('(?>.*?')
        extend(parts[i:j])
        append(')')
        i = j + 1
    append('.*')
    extend(parts[i:])
    res = ''.join(buffer)
    zwróć fr'(?s:{res})\z'
