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
    return tekst[:1] in ("f", "F") or tekst[:2].lower() in ("rf", "fr")


def _audit_fstring(klucz, tlumaczenie):
    """Porównanie struktury JoinedStr klucz vs tłumaczenie."""
    try:
        k_drzewo = ast.parse(klucz, mode="eval").body
        t_drzewo = ast.parse(tlumaczenie, mode="eval").body
    except SyntaxError as exc:
        return [f"składnia f-stringa: {exc}"]
    if not (isinstance(k_drzewo, ast.JoinedStr) and isinstance(t_drzewo, ast.JoinedStr)):
        return ["klucz lub tłumaczenie nie jest JoinedStr"]
    problemy = []
    if len(k_drzewo.values) != len(t_drzewo.values):
        problemy.append(f"inna liczba części: {len(k_drzewo.values)} vs {len(t_drzewo.values)}")
        return problemy
    for i, (kv, tv) in enumerate(zip(k_drzewo.values, t_drzewo.values)):
        k_fv = isinstance(kv, ast.FormattedValue)
        t_fv = isinstance(tv, ast.FormattedValue)
        if k_fv != t_fv:
            problemy.append(f"część {i}: typ {type(kv).__name__} vs {type(tv).__name__}")
            continue
        if k_fv:
            # Źródła wyrażeń — porównaj przez ast.dump (bez zależności od tekstu).
            kd = ast.dump(kv.value)
            td = ast.dump(tv.value)
            if kd != td:
                problemy.append(f"część {i}: inne wyrażenie wstawki")
            if kv.conversion != tv.conversion:
                problemy.append(f"część {i}: inna konwersja ({kv.conversion} vs {tv.conversion})")
            kspec = ast.dump(kv.format_spec) if kv.format_spec else None
            tspec = ast.dump(tv.format_spec) if tv.format_spec else None
            if kspec != tspec:
                problemy.append(f"część {i}: inny spec formatu")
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