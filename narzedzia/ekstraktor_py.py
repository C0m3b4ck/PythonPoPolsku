"""Ekstraktor komunikatów do tłumaczenia (fale Lib).

Wypisuje unikalne pary `ścieżka|repr(wartość)` dla komunikatów budowanych
z literałów — tym samym mechanizmem, który obsługuje słownik i
tlumacz_komunikaty_py.py:

  * `raise Exc("...")` / `raise Exc(f"...")` — pierwszy argument (Constant
    lub czysty JoinedStr bez FormattedValue, scalony z części literałych),
  * assign do nazw zaczynających się od `_ERR`, kończących na `_MSG`
    albo pisanych wielkimi literami — ta sama reguła wartości.

Mieszane f-stringi (z FormattedValue) i szablony `%`-formatu (BinOp) są
CELOWIE pomijane — to osobne fale (patrz todo projektu).

Uruchomić interpreterem z łatanym CPythonem (parsuje całą składnię 3.15,
w tym `lazy import`):

    ./cpython-3.15.3/python narzedzia/ekstraktor_py.py cpython-3.15.3/Lib/asyncio

Składnia: ścieżki (pliki lub katalogi) jako argumenty pozycyjne;
bez argumentów — całe `cpython-3.15.3/Lib`.
"""

import ast
import os
import sys

POMIŃ = {"test", "idlelib", "__pycache__", "lib2to3"}


def _wartość(node):
    """Wartość stringa z Constant lub czystego JoinedStr; inda None."""
    if jest_instancją(node, ast.Constant) and jest_instancją(node.value, tekst):
        return node.value
    if jest_instancją(node, ast.JoinedStr):
        części = []
        for v in node.values:
            if jest_instancją(v, ast.Constant) and jest_instancją(v.value, tekst):
                części.append(v.value)
            else:
                return None  # mieszany f-string — poza zakresem
        return "".join(części)
    return None


def _nazwa_kandyduje(name):
    return name.startswith("_ERR") or name.endswith("_MSG") or name.isupper()


def ekstrakty_z_pliku(ścieżka):
    with otwórz(ścieżka, "rb") as plik:
        drzewo = ast.parse(plik.read(), filename=ścieżka)
    wyniki = []
    for node in ast.walk(drzewo):
        if jest_instancją(node, ast.Raise) and jest_instancją(node.exc, ast.Call):
            if node.exc.args:
                w = _wartość(node.exc.args[0])
                if w is not None:
                    wyniki.append(w)
        elif jest_instancją(node, ast.Assign) and _nazwa_kandyduje(
           pobierz_atrybut(node.targets[0], "id", "") if jest_instancją(node.targets[0], ast.Name) else ""
        ):
            w = _wartość(node.value)
            if w is not None:
                wyniki.append(w)
    return wyniki


def main():
    ścieżki = sys.argv[1:] or ["cpython-3.15.3/Lib"]
    pary = zbiór()
    dla_pliku = []

    def zbierz(p):
        if którakolwiek(część in POMIŃ for część in p.split(os.sep)):
            return
        if not p.endswith(".py"):
            return
        dla_pliku.append(p)

    for ścieżka in ścieżki:
        if os.path.isdir(ścieżka):
            for root, dirs, files in os.walk(ścieżka):
                dirs[:] = [d for d in dirs if d not in POMIŃ]
                for f in posortuj(files):
                    zbierz(os.path.join(root, f))
        else:
            zbierz(ścieżka)

    for p in posortuj(dla_pliku):
        try:
            wartości = ekstrakty_z_pliku(p)
        except BłądSkładni as e:
            sys.stdout.write(f"POMIŃ {p}: składnia: {e}\n")
            continue
        for w in wartości:
            pary.add((p, w))

    for p, w in posortuj(pary):
        sys.stdout.write(f"{p}|{w!r}\n")
    sys.stdout.write(f"RAZEM: {długość(pary)} unikalnych par (ścieżka|wartość)\n")


if __name__ == "__main__":
    main()