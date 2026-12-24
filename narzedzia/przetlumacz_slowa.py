#!/usr/bin/env python3
"""Faza 3: zamiana twardych słów kluczowych Pythona na polskie w ciele
plików .py biblioteki standardowej (Lib/).

Tokenizuje plik (tokenize) i podmienia wyłącznie tokeny NAME, które są
twardymi słowami kluczowymi. Nie dotyka napisów, komentarzy ani miękkich
słów kluczowych (match, case, type, lazy, _). Lambda mapuje się na lambdę
(działanie tożsamościowe — pomijane).

Uruchamiaj PRZED usunięciem angielskich aliasów z gramatyki (faza 4) —
w fazie 3 gramatyka akceptuje oba języki, więc kod z polskimi słowami
keywowymi działa obok nieprzetłumaczonego (Lib/test, exec w napisach).

Użycie:
  ./cpython-3.15.3/python narzedzia/przetlumacz_slowa.py [--suchy-bieg] ŚCIEŻKA...
"""
import io
import sys
import tokenize
from pathlib import Path

# Zgodność z interpretrem z polskimi wbudowanymi: aliasy angielskich nazw
# użytych w tym skrypcie. Na systemowym python3 pierwszy alias rzuci
# AttributeError i reszta zostaje nietknięta (działają prawdziwe wbudowane);
# na interpeterze łatanym wszystko wiąże się z polskimi nazwami.
import builtins as _wb
try:
    print = _wb.wyświetl
    len = _wb.długość
    sorted = _wb.posortuj
    str = _wb.tekst
    any = _wb.którakolwiek
    list = _wb.lista
    OSError = _wb.BłądSystemowy
    UnicodeDecodeError = _wb.BłądKodowaniaUnicode
    SyntaxError = _wb.BłądSkładni
except Exception:
    pass

# 35 twardych słów kluczowych — zgodne z aliasami gramatyki (faza 1,
# dodaj_aliasy_gramatyki.py) i z MAP z Dodatu A INSTRUCTION.md.
MAP = {
    "False": "Fałsz", "None": "Nic", "True": "Prawda",
    "and": "oraz", "as": "jako", "assert": "zapewnij",
    "async": "asynchronicznie", "await": "czekaj",
    "break": "przerwij", "class": "klasa", "continue": "kontynuuj",
    "def": "definiuj", "del": "usuń", "elif": "albo_jeśli",
    "else": "inaczej", "except": "wyjąwszy", "finally": "w_końcu",
    "for": "dla", "from": "od", "global": "globalnie", "if": "jeśli",
    "import": "importuj", "in": "wewnątrz", "is": "jest", "lambda": "lambda",
    "nonlocal": "nielokalnie", "not": "nie", "or": "albo",
    "pass": "pomiń", "raise": "podnieś", "return": "zwróć",
    "try": "spróbuj", "while": "dopóki", "with": "przy",
    "yield": "wydaj",
}

# Katalogi pomijane: testy (ang., celowo nietłumaczone), dane dokumentacji
# (treść w napisach — konwerter i tak ich nie rusza), testy IDLE, cache
# kompilacji (brak .py). Zgodnie z planem fazy 3 (INSTRUCTION, Next Steps).
POMIŃ = ("Lib/test/", "Lib/pydoc_data/", "Lib/idlelib/idle_test/",
         "__pycache__/")


def pomin(path):
    s = str(path).replace("\\", "/")
    return any(p in s for p in POMIŃ)


def przetlumacz(path, suchy=False):
    """Zwraca liczbę podmian (0 = brak zmian lub plik pominięty/błędny)."""
    try:
        with tokenize.open(path) as f:
            tekst = f.read()
        tokeny = list(tokenize.generate_tokens(io.StringIO(tekst).readline))
    except (OSError, UnicodeDecodeError, SyntaxError,
            tokenize.TokenError) as exc:
        print(f"POMINIĘTY {path}: {exc}", file=sys.stderr)
        return 0

    zmiany = []
    for tok in tokeny:
        if tok.type == tokenize.NAME and tok.string in MAP:
            (r1, c1), (r2, c2) = tok.start, tok.end
            if r1 == r2:
                nowy = MAP[tok.string]
                if nowy != tok.string:  # pomiń tożsamościowe (lambda)
                    zmiany.append((r1, c1, c2, nowy))

    n = len(zmiany)
    if n == 0:
        return 0
    if suchy:
        return n

    linie = tekst.splitlines(keepends=True)
    for r, c1, c2, nowy in sorted(zmiany, reverse=True):
        linia = linie[r - 1]
        linie[r - 1] = linia[:c1] + nowy + linia[c2:]

    path.write_text("".join(linie), encoding="utf-8")
    return n


def main():
    args = sys.argv[1:]
    suchy = "--suchy-bieg" in args
    args = [a for a in args if a != "--suchy-bieg"]
    if len(args) < 1:
        print("użycie: przetlumacz_slowa.py [--suchy-bieg] ŚCIEŻKA...",
              file=sys.stderr)
        return 2

    pliki_razem = 0
    zmienione = 0
    zmian_razem = 0
    for arg in args:
        p = Path(arg)
        pliki = sorted(p.rglob("*.py")) if p.is_dir() else [p]
        for plik in pliki:
            if pomin(plik):
                continue
            pliki_razem += 1
            n = przetlumacz(plik, suchy)
            if n:
                zmienione += 1
                zmian_razem += n
                if not suchy:
                    print(f"zmieniono: {plik} ({n})")

    tryb = "[SUCHY BIEG] " if suchy else ""
    print(f"{tryb}pliki (po pominięciu POMIŃ): {pliki_razem}")
    print(f"{tryb}pliki ze zmianami: {zmienione}")
    print(f"{tryb}razem podmian słów kluczowych: {zmian_razem}")
    return 0


if __name__ == "__main__":
    sys.exit(main())