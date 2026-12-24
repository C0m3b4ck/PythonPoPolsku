#!/usr/bin/env python3
"""Faza 3 — checker: czy w Lib/ nie zostały angielskie słowa kluczowe.

Tokenizuje pliki .py (poza POMIŃ) i zgłasza tokeny NAME, które są
angielskimi twardymi słowami kluczowymi o NIE-tożsamościowym polskim
odpowiedniku — czyli tymi, które konwerter (przetlumacz_slowa.py) powinien
był już zamienić. `lambda` celowo jest wykluczone: w gramatyce mapuje się
na siebie (lambda -> lambda), więc pozostaje poprawnym polskim słowem
keywowym (patrz TWARDE w dodaj_aliasy_gramatyki.py).

Po udanej fazie 3 wynik musi wynosić 0. Napisy i komentarze są bezpieczne
(zgłaszane są wyłącznie tokeny NAME).

Użycie (z cwd = cpython-3.15.3):
  ./python narzedzia/checker_slowa.py [ŚCIEŻKA...]   (domyślnie: Lib)
"""
import io
import sys
import tokenize
from pathlib import Path

# Zgodność z interpretrem z polskimi wbudowanymi (patrz przetlumacz_slowa.py).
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

# Te same 35 twardych słów kluczowych co w konwerterze (zgodne z aliasami
# gramatyki). Flagujemy tylko te o nie-tożsamościowym mapowaniu.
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

# Te same katalogi pomijane co w konwerterze.
POMIŃ = ("Lib/test/", "Lib/pydoc_data/", "Lib/idlelib/idle_test/",
         "__pycache__/")


def pomin(path):
    s = str(path).replace("\\", "/")
    return any(p in s for p in POMIŃ)


def main():
    args = sys.argv[1:] or ["Lib"]
    sprawdzone = 0
    znaleziono = 0
    błędne = 0
    for arg in args:
        p = Path(arg)
        pliki = sorted(p.rglob("*.py")) if p.is_dir() else [p]
        for plik in pliki:
            if pomin(plik):
                continue
            sprawdzone += 1
            try:
                with tokenize.open(plik) as f:
                    tekst = f.read()
                for tok in tokenize.generate_tokens(
                        io.StringIO(tekst).readline):
                    if tok.type == tokenize.NAME:
                        s = tok.string
                        # Lambda (tożsamościowa) celowo niewykrywana.
                        if s in MAP and MAP[s] != s:
                            print(f"{plik}:{tok.start[0]}: {s}")
                            znaleziono += 1
            except (SyntaxError, UnicodeDecodeError, OSError,
                    tokenize.TokenError) as exc:
                print(f"BŁĄD {plik}: {exc}")
                błędne += 1

    print(f"sprawdzone pliki: {sprawdzone}")
    print(f"RAZEM angielskich słów kluczowych: {znaleziono}")
    if błędne:
        print(f"RAZEM błędów tokenizacji: {błędne}")
    return 1 if (znaleziono or błędne) else 0


if __name__ == "__main__":
    sys.exit(main())