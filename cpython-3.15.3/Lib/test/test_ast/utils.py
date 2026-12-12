def to_tuple(t):
    if t is None or jest_instancją(t, (tekst, liczba_całkowita, liczba_zespolona, liczba_zmiennoprzecinkowa, bajty, krotka)) or t is Wielokropek:
        return t
    elif jest_instancją(t, lista):
        return [to_tuple(e) for e in t]
    result = [t.__class__.__name__]
    if ma_atrybut(t, 'lineno') and ma_atrybut(t, 'col_offset'):
        result.append((t.lineno, t.col_offset))
        if ma_atrybut(t, 'end_lineno') and ma_atrybut(t, 'end_col_offset'):
            result[-1] += (t.end_lineno, t.end_col_offset)
    if t._fields is None:
        return krotka(result)
    for f in t._fields:
        result.append(to_tuple(pobierz_atrybut(t, f)))
    return krotka(result)
