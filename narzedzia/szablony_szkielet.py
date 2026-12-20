#!/usr/bin/env python3
"""Generator szkieletu wpisów SZABLONY dla wybranej fali (modułów).

Wyciąga szablony (ekstraktor_szablony) dla wskazanych modułów i wypisuje
wpisy słownika z DOKŁADNYMI kluczami (repr(), więc wielolinijkowe f-stringi
mają poprawne escapowanie) i pustymi wartościami do ręcznego wypełnienia:

    ./cpython-3.15.3/python narzedzia/szablony_szkielet.py _py_warnings.py _pydatetime.py

Filtr: argumenty to podłańcówki ścieżek (dopasowane jako podłańcugo);
bez argumentów — wszystkie szablony. Wynik trafia na stdout (wklej do
slownik_komunikatow_py.py pod komentarzem FALA, wypełnij wartości).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ekstraktor_szablony import ekstrakty_z_pliku, POMIŃ

# Zgodność z interpretrem z polskimi wbudowanymi (jak tlumacz_komunikaty_py):
# na systemowym python3 pierwszy alias rzuci AttributeError i reszta zostanie
# nietknięta; na interpreterze łatanym wszystko wiąże się z polskimi nazwami.
import builtins as _wb
try:
    print = _wb.wyświetl
    open = _wb.otwórz
    len = _wb.długość
    sorted = _wb.posortuj
    enumerate = _wb.wylicz
    id = _wb.identyfikator
    isinstance = _wb.jest_instancją
    zip = _wb.spakuj
    set = _wb.zbiór
    str = _wb.tekst
    OSError = _wb.BłądSystemuOperacyjnego
    SyntaxError = _wb.BłądSkładni
    ValueError = _wb.BłądWartości
except Exception:
    pass


def zbierz(filtry):
    pary = set()
    lib = "cpython-3.15.3/Lib"
    for root, dirs, fs in os.walk(lib):
        dirs[:] = sorted(d for d in dirs if d not in POMIŃ)
        for f in sorted(fs):
            if not f.endswith(".py"):
                continue
            p = os.path.join(root, f)
            rel = p.replace(lib + "/", "")
            if filtry:
                pasuje = False
                for ft in filtry:
                    if ft in rel:
                        pasuje = True
                        break
                if not pasuje:
                    continue
            try:
                for typ, ś, treść in ekstrakty_z_pliku(p):
                    pary.add((treść, typ, rel))
            except (SyntaxError, OSError, ValueError):
                continue
    return pary


def main():
    filtry = sys.argv[1:]
    pary = zbierz(filtry)
    for treść, typ, rel in sorted(pary):
        sys.stdout.write(f"    {treść!r}: '',  # {typ} | {rel}\n")
    sys.stdout.write(f"# RAZEM: {len(pary)} szablonów\n")


if __name__ == "__main__":
    main()