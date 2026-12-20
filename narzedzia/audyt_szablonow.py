#!/usr/bin/env python3
"""Audyt specyfikatorów w SZABLONY (fale „szablony”).

Sprawdza, że każde tłumaczenie w `slownik_komunikatow_py.SZABLONY` zachowuje
placeholdery 1:1 (liczba i kolejność) względem klucza:

  * `f-string` (klucz zaczyna się od `f"` / `f'`) — oba źródła parsowane
    jako wyrażenia; porównywane sekwencje FormattedValue (źródło wyrażenia,
    konwersja `!r/!s/!a`, spec formatu) oraz liczba części literałowych.
  * `%` (klucz zawiera specyfikatory `%s`, `%r`, `%d`, `%(name)s`, `%%`…) —
    porównywane listy specyfikatorów (kolejność znacząca).
  * `.format` (klucz zawiera `{...}`) — porównywane pola `{...}`
    (pola zagnieżdżone oznaczane do ręcznej weryfikacji).

Użycie:
    python3 narzedzia/audyt_szablonow.py          # cały słownik
    python3 narzedzia/audyt_szablonow.py --suchy  # tylko raport, kod 0 zawsze

Kod wyjścia 1 jeśli naruszenia (poza --suchy).
"""
import argparse
import ast
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slownik_komunikatow_py import SZABLONY

# Specyfikatory printf (% + opcje + konwersja).
_SPEC_RE = re.compile(
    r"%%"
    r"|%[-+ #0]*\d*(?:\.\d+)?(?:hh|ll|h|l|L|q|j|z|t)?"
    r"[diUxXoefEgGaAcCsSpPNnVTR%]"
)
# Pola .format: {...} bez zagnieżdżenia (uproszczone; zagnieżdżone → ręcznie).
_FIELD_RE = re.compile(r"\{([^{}]*)\}")


def _jest_fstring(tekst):
    # Źródłowy f-string zaczyna się od prefiksu f/F (opcjonalnie z r) bezpośrednio
    # przed cudzysłowem lub apostrofem; samo f/F na początku (np. "Failed ...")
    # to zwykły komunikat %/format, nie f-string.
    return bool(re.match("^(?:[rR][fF]|[fF][rR]?)['\"]", tekst))


def _parsuj_fstring(tekst):
    """Parsuje źródło f-stringa; zawinięcie w nawiasy obsługuje wielolinijkowe
    literały składane (nowa linia + wcięcie między fragmentami)."""
    return ast.parse("(" + tekst + ")", mode="eval").body


def _audit_fstring(klucz, tlumaczenie):
    """Porównanie sekwencji FormattedValue klucz vs tłumaczenie.

    Części literałowe (Constant) mogą się różnić (tłumaczenie) i łączyć się
    inaczej, więc liczy się tylko liczba i treść wstawek: wyrażenie,
    konwersja (!r/!s/!a) i spec formatu.
    """
    try:
        k_drzewo = _parsuj_fstring(klucz)
        t_drzewo = _parsuj_fstring(tlumaczenie)
    except SyntaxError as exc:
        return [f"składnia f-stringa: {exc}"]
    if not (isinstance(k_drzewo, ast.JoinedStr) and isinstance(t_drzewo, ast.JoinedStr)):
        return ["klucz lub tłumaczenie nie jest JoinedStr"]
    k_wst = [v for v in k_drzewo.values if isinstance(v, ast.FormattedValue)]
    t_wst = [v for v in t_drzewo.values if isinstance(v, ast.FormattedValue)]
    problemy = []
    if len(k_wst) != len(t_wst):
        problemy.append(f"inna liczba wstawek: {len(k_wst)} vs {len(t_wst)}")
        return problemy
    for i, (kv, tv) in enumerate(zip(k_wst, t_wst)):
        if ast.dump(kv.value) != ast.dump(tv.value):
            problemy.append(f"wstawka {i}: inne wyrażenie")
        if kv.conversion != tv.conversion:
            problemy.append(f"wstawka {i}: inna konwersja ({kv.conversion} vs {tv.conversion})")
        kspec = ast.dump(kv.format_spec) if kv.format_spec else None
        tspec = ast.dump(tv.format_spec) if tv.format_spec else None
        if kspec != tspec:
            problemy.append(f"wstawka {i}: inny spec formatu")
    return problemy


def _audit_procent(klucz, tlumaczenie):
    so = _SPEC_RE.findall(klucz)
    st = _SPEC_RE.findall(tlumaczenie)
    if so == st:
        return []
    return [f"specyfikatory %: {so} vs {st}"]


def _audit_format(klucz, tlumaczenie):
    fo = _FIELD_RE.findall(klucz)
    ft = _FIELD_RE.findall(tlumaczenie)
    if fo == ft:
        return []
    return [f"pola .format: {fo} vs {ft} (pola zagnieżdżone — ręcznie)"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suchy", action="store_true", help="zawsze zwracaj 0")
    args = ap.parse_args()

    naruszenia = 0
    for klucz, tlumaczenie in SZABLONY.items():
        if _jest_fstring(klucz):
            problemy = _audit_fstring(klucz, tlumaczenie)
        elif "%" in klucz and _SPEC_RE.search(klucz):
            problemy = _audit_procent(klucz, tlumaczenie)
        elif "{" in klucz:
            problemy = _audit_format(klucz, tlumaczenie)
        else:
            problemy = []
        if problemy:
            naruszenia += 1
            print(f"NARUSZENIE {klucz!r}:")
            for p in problemy:
                print(f"    {p}")
    print(f"RAZEM naruszeń: {naruszenia} (sprawdzono {len(SZABLONY)} szablonów)")
    return 0 if args.suchy or naruszenia == 0 else 1


if __name__ == "__main__":
    sys.exit(main())