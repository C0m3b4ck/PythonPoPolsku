"""Ekstraktor szablonów komunikatów do tłumaczenia (fale Lib — szablony).

Uzupełnia `ekstraktor_py.py` o komunikaty budowane z placeholderów, które
tamten celowo pomija:

  * `raise Exc("... %s ..." % args)` / `raise Exc(warn)("...")` — literał po
    lewej stronie BinOp `%` (treść = zdekodowana wartość),
  * `raise Exc("... {}".format(x))` — nadawca wywołania `.format()`
    (treść = zdekodowana wartość),
  * `raise Exc(f"... {x!r} ...")` — JoinedStr z co najmniej jedną
    FormattedValue (treść = pełny wycinek źródła węzła, z prefiksem `f`
    i cudzysłowami — klucz do podmiany całego węzła).

Kontekst: wyłącznie literały wewnątrz `raise` albo wywołań `warn`/`warning`
(to użytkowe komunikaty). Szablony spoza tych kontekstów (polecenia shelowe,
specyfikatory formatu, repr-y) są celowo pomijane.

Uruchomić interpreterem z łatanym CPythonem (parsuje całą składnię 3.15):

    ./cpython-3.15.3/python narzedzia/ekstraktor_szablony.py

Składnia: ścieżki (pliki lub katalogi) jako argumenty pozycyjne;
bez argumentów — całe `cpython-3.15.3/Lib`.

Format wiersza: `typ|ścieżka|repr(treść)` (typ ∈ {`%`, `.format`, `f-string`}).
"""

import ast
import os
import sys

# Zgodność z interpreterem z polskimi wbudowanymi: aliasy angielskich
# nazw użytych w tym skrypcie (ten sam wzorzec co w tlumacz_komunikaty_py.py).
# Na systemowym python3 pierwszy alias rzuci AttributeError i reszta
# zostaje nietknięta; na interpeterze łatanym wszystko wiąże się z polskimi.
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

POMIŃ = {"test", "idlelib", "__pycache__", "lib2to3"}


def _kontekst_wezel(node, rodzice):
    """'raise' / 'warn' / None — czy węzeł jest wewnątrz raise albo warn()."""
    x = node
    while x is not None:
        if isinstance(x, ast.Raise):
            return "raise"
        if isinstance(x, ast.Call):
            fn = x.func
            nazwa = fn.attr if isinstance(fn, ast.Attribute) else (
                fn.id if isinstance(fn, ast.Name) else "")
            if nazwa in ("warn", "warning"):
                return "warn"
        x = rodzice.get(id(x))
    return None


def _zbuduj_rodziców(drzewo):
    """Mapa `id(dziecko) -> węzeł-rodzic` (stos jawny, bez NodeVisitor)."""
    rodzice = {}
    stos = [drzewo]
    while stos:
        node = stos.pop()
        for child in ast.iter_child_nodes(node):
            rodzice[id(child)] = node
            stos.append(child)
    return rodzice


def ekstrakty_z_pliku(ścieżka):
    with open(ścieżka, "rb") as plik:
        bajty = plik.read()
    drzewo = ast.parse(bajty, filename=ścieżka)
    źródło = bajty.decode("utf-8", "replace")
    r = _zbuduj_rodziców(drzewo)
    wyniki = []
    for node in ast.walk(drzewo):
        typ = None
        treść = None
        if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod)
                and isinstance(node.left, ast.Constant)
                and isinstance(node.left.value, str)):
            typ, treść = "%", node.left.value
        elif (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "format"
                and isinstance(node.func.value, ast.Constant)
                and isinstance(node.func.value.value, str)):
            typ, treść = ".format", node.func.value.value
        elif isinstance(node, ast.JoinedStr):
            ma_wstawkę = False
            for v in node.values:
                if isinstance(v, ast.FormattedValue):
                    ma_wstawkę = True
                    break
            if ma_wstawkę:
                typ = "f-string"
                treść = ast.get_source_segment(źródło, node)
                if treść is None:
                    continue
        if typ is None:
            continue
        if _kontekst_wezel(node, r) is None:
            continue
        wyniki.append((typ, ścieżka, treść))
    return wyniki


def main():
    ścieżki = sys.argv[1:] or ["cpython-3.15.3/Lib"]
    pary = set()
    dla_pliku = []
    for ścieżka in ścieżki:
        if os.path.isdir(ścieżka):
            for root, dirs, fs in os.walk(ścieżka):
                dirs[:] = sorted(d for d in dirs if d not in POMIŃ)
                for f in sorted(fs):
                    if f.endswith(".py"):
                        dla_pliku.append(os.path.join(root, f))
        else:
            dla_pliku.append(ścieżka)
    for p in dla_pliku:
        try:
            for typ, ś, treść in ekstrakty_z_pliku(p):
                pary.add((typ, ś, treść))
        except (SyntaxError, OSError, ValueError):
            continue
    for typ, ś, treść in sorted(pary):
        sys.stdout.write(f"{typ}|{ś}|{treść!r}\n")
    sys.stdout.write(f"RAZEM: {len(pary)} unikalnych szablonów\n")


if __name__ == "__main__":
    main()