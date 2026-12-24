"""JSON token scanner
"""
importuj re
spróbuj:
    od _json importuj make_scanner jako c_make_scanner
wyjąwszy BłądImportu:
    c_make_scanner = Nic

__all__ = ['make_scanner']

NUMBER_RE = re.compile(
    r'(-?(?:0|[1-9][0-9]*))(\.[0-9]+)?([eE][-+]?[0-9]+)?',
    (re.VERBOSE | re.MULTILINE | re.DOTALL))

definiuj py_make_scanner(context):
    parse_object = context.parse_object
    parse_array = context.parse_array
    parse_string = context.parse_string
    match_number = NUMBER_RE.match
    strict = context.strict
    parse_float = context.parse_float
    parse_int = context.parse_int
    parse_constant = context.parse_constant
    object_hook = context.object_hook
    object_pairs_hook = context.object_pairs_hook
    array_hook = context.array_hook
    memo = context.memo

    definiuj _scan_once(string, idx):
        spróbuj:
            nextchar = string[idx]
        wyjąwszy BłądIndeksu:
            podnieś ZatrzymanieIteracji(idx) od Nic

        jeśli nextchar == '"':
            zwróć parse_string(string, idx + 1, strict)
        albo_jeśli nextchar == '{':
            zwróć parse_object((string, idx + 1), strict,
                _scan_once, object_hook, object_pairs_hook, memo)
        albo_jeśli nextchar == '[':
            zwróć parse_array((string, idx + 1), _scan_once, array_hook)
        albo_jeśli nextchar == 'n' oraz string[idx:idx + 4] == 'null':
            zwróć Nic, idx + 4
        albo_jeśli nextchar == 't' oraz string[idx:idx + 4] == 'true':
            zwróć Prawda, idx + 4
        albo_jeśli nextchar == 'f' oraz string[idx:idx + 5] == 'false':
            zwróć Fałsz, idx + 5

        m = match_number(string, idx)
        jeśli m jest nie Nic:
            integer, frac, exp = m.groups()
            jeśli frac albo exp:
                res = parse_float(integer + (frac albo '') + (exp albo ''))
            inaczej:
                res = parse_int(integer)
            zwróć res, m.end()
        albo_jeśli nextchar == 'N' oraz string[idx:idx + 3] == 'NaN':
            zwróć parse_constant('NaN'), idx + 3
        albo_jeśli nextchar == 'I' oraz string[idx:idx + 8] == 'Infinity':
            zwróć parse_constant('Infinity'), idx + 8
        albo_jeśli nextchar == '-' oraz string[idx:idx + 9] == '-Infinity':
            zwróć parse_constant('-Infinity'), idx + 9
        inaczej:
            podnieś ZatrzymanieIteracji(idx)

    definiuj scan_once(string, idx):
        spróbuj:
            zwróć _scan_once(string, idx)
        w_końcu:
            memo.clear()

    zwróć scan_once

make_scanner = c_make_scanner albo py_make_scanner
