#!/usr/bin/env python3
"""Fala 26 — ekstraktor komunikatów pomijanych przez ekstraktor_py.py.

Trzy kategorie (README, „fala 26"):

  BINOP     — konkatenacja `+` (BinOp Add) w argumentach `raise Exc(...)`
              oraz `warn(...)`/`warn_explicit(...)`: każdy fragment
              literałowy łańcucha (applier podmienia fragmenty osobno,
              jak przy częściach f-stringów);
  MULTIARG  — komunikaty (stały napis / czysty f-string / BinOp) w
              argumentach >= 1 wieloargumentowych `raise`
              (np. `raise UnicodeDecodeError(enc, obj, s, e, 'reason')`);
  POSREDNI  — assign do małych nazw komunikatów (`msg`, `err`, `errormsg`,
              `error`, ...) — spoza konwencji _ERR*/*_MSG/VELIKIE
              obsługiwanej przez ekstraktor_py.py.

Filtry: wartości już obecne w słowniku (KOMUNIKATY/SZABLONY) albo
zawierające polskie diakrytyki (już przetłumaczone) są pomijane.
Kolumna `xN` to liczba wystąpień wartości w całym Lib/ — applier
podmienia globalnie po wartości, więc kolumna pokazuje zasięg zmiany.

Uruchamiać łatanym interpeterem (parsuje polską składnię 3.15;
polskie wbudowane bez warstwy zgodności — jak ekstraktor_py.py):

    ./cpython-3.15.3/python narzedzia/ekstraktor_fala26.py [ścieżki...]

bez argumentów — całe `cpython-3.15.3/Lib`.
"""

import ast
import os
import sys

POMIŃ = {"test", "idlelib", "__pycache__", "lib2to3"}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slownik_komunikatow_py import KOMUNIKATY, SZABLONY

# Małe nazwy, pod które bywają podstawiane komunikaty (poza konwencją
# _ERR*/*_MSG/VELIKIE z ekstraktora_py.py).
MAŁE_NAZWY = {
    "msg", "err", "error", "errmsg", "errormsg", "message",
    "reason", "detail", "details", "description",
}
NAZWY_WARN = {"warn", "warn_explicit"}
DIACRYTYKI = zbiór("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")


def _zgłasza_się(wartość):
    """Prawda, jeśli wartość nadaje się do zgłoszenia jako kandydat."""
    if not wartość or not wartość.strip():
        return False
    if wartość in KOMUNIKATY or wartość in SZABLONY:
        return False
    if DIACRYTYKI & zbiór(wartość):
        return False  # już polska
    if not którakolwiek("a" <= c <= "z" or "A" <= c <= "Z" for c in wartość):
        return False  # same cyfry/symbole — nie komunikat
    return True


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
                return None  # mieszany f-string — poza tym ekstraktorem
        return "".join(części)
    return None


def _fragmenty(node):
    """(linia, wartość) dla każdego literału napisowego w poddrzewie."""
    return [(n.lineno, n.value) for n in ast.walk(node)
            if jest_instancją(n, ast.Constant) and jest_instancją(n.value, tekst)]


def _nazwa_funkcji(node):
    """`warn` / `warn_explicit` dla Call o Nazwie lub atrybucie o tej nazwie."""
    f = node.func
    if jest_instancją(f, ast.Name):
        return f.id
    if jest_instancją(f, ast.Attribute):
        return f.attr
    return None


def przetwarzaj(ścieżka, licznik, kandydaci):
    """Jeden przebieg: zliczaj literały i zbieraj kandydatów z pliku."""
    with otwórz(ścieżka, "rb") as plik:
        drzewo = ast.parse(plik.read(), filename=ścieżka)
    for node in ast.walk(drzewo):
        if jest_instancją(node, ast.Constant) and jest_instancją(node.value, tekst):
            licznik[node.value] = licznik.get(node.value, 0) + 1
        if jest_instancją(node, ast.Raise) and jest_instancją(node.exc, ast.Call):
            for i, arg in wylicz(node.exc.args):
                if (jest_instancją(arg, ast.BinOp)
                        and jest_instancją(arg.op, ast.Add)):
                    for linia, frag in _fragmenty(arg):
                        if _zgłasza_się(frag):
                            kandydaci.append(("BINOP", ścieżka, linia, frag))
                elif i >= 1:
                    w = _wartość(arg)
                    if w is not None:
                        if _zgłasza_się(w):
                            kandydaci.append(("MULTIARG", ścieżka, arg.lineno, w))
                    elif jest_instancją(arg, ast.BinOp):
                        for linia, frag in _fragmenty(arg):
                            if _zgłasza_się(frag):
                                kandydaci.append(("MULTIARG", ścieżka, linia, frag))
        elif (jest_instancją(node, ast.Call)
                and _nazwa_funkcji(node) in NAZWY_WARN):
            if node.args:
                arg = node.args[0]
                if (jest_instancją(arg, ast.BinOp)
                        and jest_instancją(arg.op, ast.Add)):
                    for linia, frag in _fragmenty(arg):
                        if _zgłasza_się(frag):
                            kandydaci.append(("BINOP", ścieżka, linia, frag))
        elif jest_instancją(node, ast.Assign) and node.targets:
            cel = node.targets[0]
            if jest_instancją(cel, ast.Name) and cel.id in MAŁE_NAZWY:
                w = _wartość(node.value)
                if w is not None:
                    if _zgłasza_się(w):
                        kandydaci.append(("POSREDNI", ścieżka, node.lineno, w))
                elif (jest_instancją(node.value, ast.BinOp)
                        and jest_instancją(node.value.op, ast.Add)):
                    for linia, frag in _fragmenty(node.value):
                        if _zgłasza_się(frag):
                            kandydaci.append(("POSREDNI-BINOP", ścieżka, linia, frag))


def pliki_ścieżki(ścieżki):
    lista = []

    def zbierz(p):
        if którakolwiek(część in POMIŃ for część in p.split(os.sep)):
            return
        if p.endswith(".py"):
            lista.append(p)

    for ścieżka in ścieżki:
        if os.path.isdir(ścieżka):
            for root, dirs, files in os.walk(ścieżka):
                dirs[:] = [d for d in dirs if d not in POMIŃ]
                for f in posortuj(files):
                    zbierz(os.path.join(root, f))
        else:
            zbierz(ścieżka)
    return posortuj(lista)


def main():
    ścieżki = sys.argv[1:] or ["cpython-3.15.3/Lib"]
    licznik = {}
    kandydaci = []  # (kategoria, ścieżka, linia, wartość)

    for p in pliki_ścieżki(ścieżki):
        try:
            przetwarzaj(p, licznik, kandydaci)
        except BłądSkładni as e:
            sys.stdout.write(f"POMIŃ {p}: składnia: {e}\n")

    kandydaci.sort()
    for kategoria, p, linia, wartość in kandydaci:
        sys.stdout.write(
            f"{kategoria}|{p}:{linia}|x{licznik.get(wartość, 0)}|{wartość!r}\n")
    sys.stdout.write(f"RAZEM: {długość(kandydaci)} kandydatów\n")


if __name__ == "__main__":
    main()