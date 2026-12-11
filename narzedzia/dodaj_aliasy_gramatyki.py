#!/usr/bin/env python3
"""Dodaje polskie aliasy do słów kluczowych w Grammar/python.gram.

Narzędzie jednorazowe (faza 1). Zamienia literały gramatyki:

    'if'        ->  ('if' | 'jeśli')
    "match"     ->  ("match" | "dopasuj")

Nie rusza kodu akcji w nawiasach { ... } (tam znajdują się komunikaty,
napisy C itp.). Uruchamiaj z katalogu cpython-3.15.3/.

Uwaga: narzędzie nie jest idempotentne — odmawia pracy, jeśli gramatyka
zawiera już polskie słowa kluczowe. Aby powtórzyć migrację, użyj czystego
pliku Grammar/python.gram z gita (np. `git checkout -- Grammar/python.gram`).
"""

from pathlib import Path

PLIK = Path("Grammar/python.gram")
ZNAK_STARTU = "# ========================= START OF THE GRAMMAR ========================="

TWARDE = {
    "False": "Fałsz",
    "None": "Nic",
    "True": "Prawda",
    "and": "oraz",
    "as": "jako",
    "assert": "zapewnij",
    "async": "asynchronicznie",
    "await": "czekaj",
    "break": "przerwij",
    "class": "klasa",
    "continue": "kontynuuj",
    "def": "definiuj",
    "del": "usuń",
    "elif": "albo_jeśli",
    "else": "inaczej",
    "except": "wyjąwszy",
    "finally": "w_końcu",
    "for": "dla",
    "from": "od",
    "global": "globalnie",
    "if": "jeśli",
    "import": "importuj",
    "in": "wewnątrz",
    "is": "jest",
    "lambda": "lambda",
    "nonlocal": "nielokalnie",
    "not": "nie",
    "or": "albo",
    "pass": "pomiń",
    "raise": "podnieś",
    "return": "zwróć",
    "try": "spróbuj",
    "while": "dopóki",
    "with": "przy",
    "yield": "wydaj",
}

MIEKKIE = {
    "_": "_",
    "case": "przypadek",
    "lazy": "leniwy",
    "match": "dopasuj",
    "type": "typ",
}


def przetworz(tekst: str) -> tuple[str, int]:
    wynik: list[str] = []
    i = 0
    n = len(tekst)
    licznik = 0
    stan = "GRAMATYKA"  # albo "AKCJA"
    glebokosc = 0

    while i < n:
        c = tekst[i]

        if stan == "AKCJA":
            if c in "'\"":
                # napis C w akcji — kopiuj bez zmian (łącznie z ucieczkami)
                cudzyslow = c
                wynik.append(c)
                i += 1
                while i < n:
                    wynik.append(tekst[i])
                    if tekst[i] == "\\" and i + 1 < n:
                        wynik.append(tekst[i + 1])
                        i += 2
                        continue
                    if tekst[i] == cudzyslow:
                        i += 1
                        break
                    i += 1
                continue
            wynik.append(c)
            if c == "#":
                i += 1
                while i < n and tekst[i] != "\n":
                    wynik.append(tekst[i])
                    i += 1
                continue
            if c == "/" and i + 1 < n and tekst[i + 1] == "/":
                wynik.append(tekst[i + 1])
                i += 2
                while i < n and tekst[i] != "\n":
                    wynik.append(tekst[i])
                    i += 1
                continue
            if c == "/" and i + 1 < n and tekst[i + 1] == "*":
                wynik.append(tekst[i + 1])
                i += 2
                while i < n and not (tekst[i] == "*" and i + 1 < n and tekst[i + 1] == "/"):
                    wynik.append(tekst[i])
                    i += 1
                if i < n:
                    wynik.append(tekst[i])
                    wynik.append(tekst[i + 1])
                    i += 2
                continue
            if c == "{":
                glebokosc += 1
            elif c == "}":
                glebokosc -= 1
                if glebokosc == 0:
                    stan = "GRAMATYKA"
            i += 1
            continue

        # stan GRAMATYKA
        if c == "#":
            # komentarz gramatyki — kopiuj bez zmian do końca wiersza
            while i < n and tekst[i] != "\n":
                wynik.append(tekst[i])
                i += 1
            continue

        if c in "'\"":
            cudzyslow = c
            j = i + 1
            while j < n and tekst[j] != cudzyslow:
                j += 1
            literal = tekst[i + 1 : j]
            mapa = TWARDE if cudzyslow == "'" else MIEKKIE
            if literal in mapa and mapa[literal] != literal:
                polski = mapa[literal]
                wynik.append(f"({cudzyslow}{literal}{cudzyslow} | {cudzyslow}{polski}{cudzyslow})")
                licznik += 1
            else:
                wynik.append(tekst[i : j + 1])
            i = j + 1
            continue

        if c == "{":
            stan = "AKCJA"
            glebokosc = 1
            wynik.append(c)
            i += 1
            continue

        wynik.append(c)
        i += 1

    return "".join(wynik), licznik


def main() -> int:
    tekst = PLIK.read_text(encoding="utf-8")
    if ZNAK_STARTU not in tekst:
        raise SystemExit(f"Nie znaleziono znacznika startu gramatyki w {PLIK}")
    if "jeśli" in tekst:
        raise SystemExit(
            f"{PLIK} zawiera już polskie słowa kluczowe — narzędzie jest jednorazowe.\n"
            "Użyj czystej gramatyki: git checkout -- Grammar/python.gram"
        )
    naglowek, reszta = tekst.split(ZNAK_STARTU, 1)
    nowa_reszta, licznik = przetworz(reszta)
    PLIK.write_text(naglowek + ZNAK_STARTU + nowa_reszta, encoding="utf-8")
    print(f"Zamieniono {licznik} literałów w {PLIK}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
