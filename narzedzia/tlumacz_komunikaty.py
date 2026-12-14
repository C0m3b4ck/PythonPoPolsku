"""Aplikator tłumaczeń komunikatów (faza 6 + 8).

Dla każdego pliku z listy `PLIKI_C` zamienia literały C (i .gram) których treść
(jawna, między cudzysłowami, z sekwencjami C takimi jak są w źródle) znajduje
się w `slownik_komunikatow.py` na tłumaczenie.

Zasady (INSTRUCTION.md):
- specyfikatory formatu nie mogą zostać dodane ani przestawione; tłumaczenie
  może tylko pominąć końcowe `%s` odmiany liczby mnogiej (np. `argument%s`);
  każdy przypadek pominięcia jest zgłaszany,
- tłumaczymy tylko pełne literały; literały składane (fragmenty) pomijamy,
- skrypt jest idempotentny (tłumaczeń nie ma w słowniku jako klucze).

Użycie:  python3 tlumacz_komunikaty.py [--katalog=cpython-3.15.3] [--suchy-bieg]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slownik_komunikatow import PLIKI_C, slownik_dla_pliku  # noqa: E402

# Multiset specyfikatorów formatu (C + rozszerzenia PyErr_Format).
_SPEC_RE = re.compile(
    r"%%"
    r"|%[-+ #0]*\d*(?:\.\d+)?(?:hh|ll|h|l|L|q|j|z|t)?"
    r"[diUxXoefEgGaAcCsSpPNnVTR%]"
)

# Heurystyka „kandydatów”: literał wygląda jak angielski komunikat, ale go nie
# tłumaczymy (brak w słowniku) — raportowane do ręcznej weryfikacji.
_KANDYDACI_RE = re.compile(
    r"\b(must|expected|invalid|cannot|unexpected|missing|too|bad|not|error|"
    r"unhashable|unsupported|deprecated|overflow)\b",
)


def specyfikatory(tekst: str) -> list[str]:
    return _SPEC_RE.findall(tekst)


def czy_podciagiem(mlodszy: list[str], starszy: list[str]) -> bool:
    """Czy `mlodszy` jest zachowującym kolejność podciągiem `starszych`?"""
    it = iter(starszy)
    return all(x in it for x in mlodszy)


def znajdz_literaly(tekst: str, literaly_znakowe: bool) -> list[tuple[int, int, str]]:
    """Zwraca (początek, koniec, treść) dla pełnych literałów C w tekście.

    Zakresy obejmują cudzysłowy; treść to to, co między nimi (z sekwencjami
    C w postaci jawnej). Literały wieloliniowe są odrzucane (żaden klucz
    słownika nie zawiera nowego wiersza). Gdy `literaly_znakowe` jest False
    (plik .gram), apostrofy są traktowane jak zwykłe znaki — w gramatyce
    `'` ogranicza literały tokenów, a nie znaki C.
    """
    wyniki = []
    i = 0
    n = len(tekst)
    while i < n:
        c = tekst[i]
        if c == '"':
            start = i
            i += 1
            zamkniety = False
            while i < n:
                if tekst[i] == "\\":
                    i += 2
                    continue
                if tekst[i] == '"':
                    i += 1
                    zamkniety = True
                    break
                if tekst[i] == "\n":
                    break
                i += 1
            if not zamkniety:
                continue
            tresc = tekst[start + 1 : i - 1]
            if "\n" not in tresc:
                wyniki.append((start, i, tresc))
        elif c == "'" and literaly_znakowe:
            # Literał znakowy C ('x') — przeskocz, by nie mylić z tekstem.
            i += 1
            while i < n:
                if tekst[i] == "\\":
                    i += 2
                    continue
                if tekst[i] in "'\n":
                    i += 1
                    break
                i += 1
        elif c == "#" and not literaly_znakowe:
            # Komentarz w gramatyce (.gram) — do końca linii.
            j = tekst.find("\n", i)
            i = n if j == -1 else j
        elif c == "/" and i + 1 < n and tekst[i + 1] == "/":
            j = tekst.find("\n", i)
            i = n if j == -1 else j
        elif c == "/" and i + 1 < n and tekst[i + 1] == "*":
            j = tekst.find("*/", i + 2)
            i = n if j == -1 else j + 2
        else:
            i += 1
    return wyniki


def przetworz_plik(sciezka: Path, slownik: dict, suchy_bieg: bool) -> int:
    tekst = sciezka.read_text(encoding="utf-8")
    literaly = znajdz_literaly(tekst, literaly_znakowe=not sciezka.name.endswith(".gram"))
    podmiany: list[tuple[int, int, str]] = []
    kandydaci: list[str] = []
    for start, koniec, tresc in literaly:
        if tresc not in slownik:
            if len(tresc) > 8 and _KANDYDACI_RE.search(tresc):
                kandydaci.append(tresc)
            continue
        tlumaczenie = slownik[tresc]
        spec_o, spec_t = specyfikatory(tresc), specyfikatory(tlumaczenie)
        if spec_o != spec_t:
            if czy_podciagiem(spec_t, spec_o):
                print(f"  UWAGA {sciezka}: pominięto specyfikatory {spec_t} z {spec_o} w {tresc!r}")
            else:
                print(f"  BŁĄD specyfikatorów w {sciezka}: {tresc!r}", file=sys.stderr)
                print(f"    oczekiwane: {spec_o}", file=sys.stderr)
                print(f"    otrzymane:  {spec_t}", file=sys.stderr)
                continue
        podmiany.append((start, koniec, tlumaczenie))
    if podmiany and not suchy_bieg:
        for start, koniec, tlumaczenie in reversed(podmiany):
            tekst = tekst[:start] + '"' + tlumaczenie + '"' + tekst[koniec:]
        sciezka.write_text(tekst, encoding="utf-8")
    for k in kandydaci[:40]:
        print(f"  kandydat ({sciezka.name}): {k!r}")
    if len(kandydaci) > 40:
        print(f"  … i {len(kandydaci) - 40} więcej")
    return len(podmiany)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--katalog", default="cpython-3.15.3", help="katalog CPython")
    parser.add_argument("--suchy-bieg", action="store_true", help="nie zapisuj zmian")
    args = parser.parse_args()
    katalog = Path(args.katalog)

    lacznie = 0
    for rel in PLIKI_C:
        sciezka = katalog / rel
        if not sciezka.exists():
            print(f"PUSTO: {rel}", file=sys.stderr)
            continue
        liczba = przetworz_plik(sciezka, slownik_dla_pliku(rel), args.suchy_bieg)
        lacznie += liczba
        print(f"{rel}: {liczba} podmian")

    print(f"RAZEM: {lacznie} podmian")
    return 0


if __name__ == "__main__":
    sys.exit(main())