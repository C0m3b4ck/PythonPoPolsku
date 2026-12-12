#!/usr/bin/env python3
"""Zamienia `builtins.nazwa` i `from builtins import nazwa` na polskie nazwy.

`zmien_nazwy.py` podmienia tylko same nazwy (np. `print(...)`), a nie atrybuty
modułu `builtins` (np. `builtins.print`). Ten skrypt uzupełnia tamtą lukę.

Użycie:
    python3 narzedzia/zmien_atrybuty.py --zastosuj Lib
    python3 narzedzia/zmien_atrybuty.py Lib            # tylko raport
"""

from __future__ import annotations

import argparse
import ast
import sys
import tokenize
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nazwy import MAPOWANIE  # noqa: E402

from zmien_nazwy import _apply  # noqa: E402


def _module_aliases(tree: ast.AST) -> set[str]:
    """Nazwy lokalne oznaczające moduł `builtins`."""
    aliases = {"builtins"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "builtins":
                    aliases.add(alias.asname or "builtins")
    return aliases


def collect(tree: ast.AST, mapping: dict[str, str]):
    builtins_names = _module_aliases(tree)
    replacements = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in mapping:
            if isinstance(node.value, ast.Name) and node.value.id in builtins_names:
                old = f"{node.value.id}.{node.attr}"
                new = f"{node.value.id}.{mapping[node.attr]}"
                replacements.append(
                    (node.lineno, node.col_offset, node.end_col_offset, old, new)
                )
        elif isinstance(node, ast.ImportFrom) and node.module == "builtins":
            for alias in node.names:
                if alias.name in mapping:
                    old = alias.name
                    new = mapping[alias.name]
                    if alias.asname:
                        old = f"{old} as {alias.asname}"
                        new = f"{new} as {alias.asname}"
                    replacements.append(
                        (alias.lineno, alias.col_offset, alias.end_col_offset,
                         old, new)
                    )
    return replacements


def process_file(path: Path, mapping: dict[str, str], apply: bool):
    raw = path.read_bytes()
    try:
        encoding, _ = tokenize.detect_encoding(iter(raw.splitlines(keepends=True)).__next__)
        text = raw.decode(encoding)
        tree = ast.parse(text, filename=str(path))
    except (SyntaxError, UnicodeDecodeError) as exc:
        return 0, f"pominięto ({type(exc).__name__})"
    replacements = collect(tree, mapping)
    if not replacements:
        return 0, None
    new_text = _apply(text, replacements)
    if new_text != text and apply:
        path.write_bytes(new_text.encode(encoding))
    return len(replacements), None


def iter_py(paths):
    for path in paths:
        if path.is_file():
            yield path
        else:
            yield from sorted(path.rglob("*.py"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sciezki", nargs="+", type=Path)
    parser.add_argument("--zastosuj", action="store_true", help="zapisz zmiany")
    args = parser.parse_args()

    total = files = skipped = 0
    for path in iter_py(args.sciezki):
        count, error = process_file(path, MAPOWANIE, args.zastosuj)
        if error:
            skipped += 1
            print(f"    {path}: {error}")
            continue
        if count:
            files += 1
            total += count
            print(f"{count:6d}  {path}")
    mode = "zapisano" if args.zastosuj else "tryb sprawdzania — nic nie zapisano"
    print(f"\nPliki: {files}, podmiany: {total}, pominięte: {skipped} ({mode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
