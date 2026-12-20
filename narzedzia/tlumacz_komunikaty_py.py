#!/usr/bin/env python3
"""Applier komunikatów dla Lib/*.py — sterowany AST.

Działa na wartościach ast.Constant (nie na tekście źródłowym), więc
cudzysłowy, prefiksy (r/f/b/u) i Concat across lines nie mają znaczenia.
Zastępowane fragmenty:
  - zwykłe literały napisowe (w tym z Concat — węzeł obejmuje całość),
  - "czyste" f-stringi (bez FormattedValue) — zastąpione jako zwykły
    literał (prefiks f znika, semantyka ta sama),
  - części literałowe w f-stringach z FormattedValue — zastępowane
    osobno (składnia {} jest przechowywana).

Użycie:
  python3 narzedzia/tlumacz_komunikaty_py.py [--suchy-bieg] [--plik=P.py ...]
"""
import argparse
import ast
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slownik_komunikatow_py import KOMUNIKATY, SZABLONY, KATALOG_Lib, POMIŃ

# Zgodność z interpretrem z polskimi wbudowanymi: aliasy angielskich nazw
# użytych w tym skrypcie. Na systemowym python3 pierwszy alias rzuci
# AttributeError i reszta zostaje nietknięta (działają prawdziwe wbudowane);
# na interpeterze łatanym wszystko wiąże się z polskimi nazwami.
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
    OSError = _wb.BłądSystemowy
    UnicodeDecodeError = _wb.BłądKodowaniaUnicode
    SyntaxError = _wb.BłądSkładni
except Exception:
    pass


def byte_offsets(data):
    """Początki linii w domenie bajtów (col_offset AST to bajty UTF-8)."""
    offs = [0]
    start = 0
    while True:
        i = data.find(b"\n", start)
        if i < 0:
            break
        offs.append(i + 1)
        start = i + 1
    return offs


def to_off(offs, lineno, col):
    return offs[lineno - 1] + col


def quote_of(text):
    """Znak cudzysłowu (lub potrojony) rozpoczynający literał w wycinku."""
    for i, ch in enumerate(text):
        if ch in "\"'":
            if text[i:i + 3] in ('"""', "'''"):
                return text[i:i + 3]
            return ch
    return '"'


def render(value, quote):
    """Otwiera/camyje i escapuje nową wartość jako literał o danym cudzysłowie."""
    if len(quote) == 3:
        return quote + value.replace("\\", "\\\\") + quote
    body = (value.replace("\\", "\\\\")
                 .replace("\n", "\\n")
                 .replace("\r", "\\r")
                 .replace("\t", "\\t"))
    body = body.replace(quote, "\\" + quote)
    return quote + body + quote


def collect_edits(data, tree, kom, szablony):
    """Zwraca listę (start, end, nowy_tekst) w domenie bajtów."""
    src = data.decode("utf-8", "replace")  # odczyt cudzysłowów + wycinki
    offs = byte_offsets(data)
    edits = []
    # Stałe będące częściami JoinedStr obsługujemy w gałęzi JoinedStr.
    inner = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            for v in node.values:
                if isinstance(v, ast.Constant):
                    inner.add(id(v))

    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) in inner:
                continue
            new = kom.get(node.value)
            if new is None:
                new = szablony.get(node.value)
            if new is None:
                continue
            s = to_off(offs, node.lineno, node.col_offset)
            e = to_off(offs, node.end_lineno, node.end_col_offset)
            edits.append((s, e, render(new, quote_of(data[s:e].decode("utf-8", "replace")))))
        elif isinstance(node, ast.JoinedStr):
            parts = [v for v in node.values if isinstance(v, ast.Constant)]
            fmts = [v for v in node.values if isinstance(v, ast.FormattedValue)]
            if not fmts:
                # f-string bez wstawień: zastąp cały węzeł zwykłym literałem
                if not parts:
                    continue
                new = kom.get(parts[0].value)
                if new is None:
                    continue
                s = to_off(offs, node.lineno, node.col_offset)
                e = to_off(offs, node.end_lineno, node.end_col_offset)
                edits.append((s, e, render(new, quote_of(data[s:e].decode("utf-8", "replace")))))
            else:
                # f-string ze wstawkami: najpierw próba podmiany CAŁEGO węzła
                # po wycinku źródła (klucz = pełne źródło JoinedStr z prefiksem
                # f); w razie braku — zastąp tylko części literałowe.
                seg = ast.get_source_segment(src, node)
                new = szablony.get(seg) if seg is not None else None
                if new is not None:
                    s = to_off(offs, node.lineno, node.col_offset)
                    e = to_off(offs, node.end_lineno, node.end_col_offset)
                    edits.append((s, e, new))
                    continue
                for v in parts:
                    new = kom.get(v.value)
                    if new is None:
                        continue
                    s = to_off(offs, v.lineno, v.col_offset)
                    e = to_off(offs, v.end_lineno, v.end_col_offset)
                    body = new.replace("{", "{{").replace("}", "}}")
                    edits.append((s, e, body))
    return edits


def process_file(path, kom, dry):
    try:
        data = open(path, "rb").read()
        src = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"POMIŃ {path}: {exc}")
        return 0
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        print(f"POMIŃ {path}: składnia: {exc}")
        return 0
    edits = collect_edits(data, tree, kom, SZABLONY)
    if not edits:
        return 0
    # brak nakładania się
    edits.sort(key=lambda x: x[0])
    for (s1, e1, _), (s2, _, _) in zip(edits, edits[1:]):
        if s2 < e1:
            print(f"BŁĄD {path}: nakładające się edycje @ {s1}-{e1}, {s2}")
            return 0
    if dry:
        for s, e, txt in edits:
            line = data.count(b"\n", 0, s) + 1
            print(f"{path}:{line}: -> {txt[:70]}")
        return len(edits)
    out = data
    for s, e, txt in sorted(edits, key=lambda x: -x[0]):
        out = out[:s] + txt.encode("utf-8") + out[e:]
    try:
        ast.parse(out.decode("utf-8"))  # weryfikacja po zmianach
    except SyntaxError as exc:
        print(f"BŁĄD {path}: po podmianie składnia: {exc} — plik nietknięty")
        return 0
    with open(path, "wb") as fh:
        fh.write(out)
    return len(edits)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--katalog", default="cpython-3.15.3")
    ap.add_argument("--suchy-bieg", action="store_true")
    ap.add_argument("--plik", action="append", default=[])
    args = ap.parse_args()

    lib = os.path.join(args.katalog, KATALOG_Lib)
    files = args.plik
    if not files:
        for root, dirs, fs in os.walk(lib):
            dirs[:] = sorted(d for d in dirs if d not in POMIŃ)
            for f in sorted(fs):
                if f.endswith(".py"):
                    files.append(os.path.join(root, f))

    razem = 0
    pliki = 0
    for path in files:
        n = process_file(path, KOMUNIKATY, args.suchy_bieg)
        if n:
            pliki += 1
            razem += n
            if not args.suchy_bieg:
                print(f"{path}: {n} podmian")
    print(f"RAZEM: {razem} podmian w {pliki} plikach"
          + (" (suchy bieg)" if args.suchy_bieg else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())