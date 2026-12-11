#!/usr/bin/env python3
"""Zamienia angielskie nazwy wbudowanych i wyjątków na polskie.

Działa na drzewie AST, więc nie rusza napisów, komentarzy ani atrybutów
(`obj.print`). Nazwa jest zmieniana tylko wtedy, gdy w danym zakresie
**nie jest związana lokalnie** — czyli faktycznie odwołuje się do wbudowanej.
To chroni przed podmianą zmiennych użytkownika o nazwach `list`, `str`, `len`.

Użycie:
    python3 narzedzia/zmien_nazwy.py --zastosuj Lib
    python3 narzedzia/zmien_nazwy.py --zastosuj --tylko-wyjatki Lib
    python3 narzedzia/zmien_nazwy.py --sprawdz Lib     # tylko raport
"""

from __future__ import annotations

import argparse
import ast
import sys
import tokenize
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nazwy import MAPOWANIE, NIETYKALNE, WYJATKI  # noqa: E402


class Scope:
    __slots__ = ("kind", "parent", "bindings", "globals", "nonlocals")

    def __init__(self, kind: str, parent: "Scope | None") -> None:
        self.kind = kind
        self.parent = parent
        self.bindings: set[str] = set()
        self.globals: set[str] = set()
        self.nonlocals: set[str] = set()


class Renamer(ast.NodeVisitor):
    def __init__(self, mapping: dict[str, str]) -> None:
        self.mapping = mapping
        self.scopes: dict[int, Scope] = {}
        self.module_scope: Scope | None = None
        self.replacements: list[tuple[int, int, int, str, str]] = []

    # ------------------------------------------------------------------
    # pass 1: zbieranie powiązań
    # ------------------------------------------------------------------
    def analyze(self, tree: ast.Module) -> None:
        module = Scope("module", None)
        self.module_scope = module
        self.scopes[id(tree)] = module
        self._collect_body(tree.body, module)

    def _new_scope(self, kind: str, parent: Scope) -> Scope:
        return Scope(kind, parent)

    def _binding_scope(self, scope: Scope) -> Scope:
        # Zapis w rozumieniu PEP 572 (:=) wiąże w najbliższym zakresie,
        # który nie jest wyrażeniem comprehension.
        while scope.kind == "comprehension" and scope.parent is not None:
            scope = scope.parent
        return scope

    def _bind(self, target: ast.AST, scope: Scope) -> None:
        if isinstance(target, ast.Name):
            scope.bindings.add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                self._bind(elt, scope)
        elif isinstance(target, ast.Starred):
            self._bind(target.value, scope)
        elif isinstance(target, ast.Attribute):
            self._collect_expr(target.value, scope)
        elif isinstance(target, ast.Subscript):
            self._collect_expr(target.value, scope)
            self._collect_expr(target.slice, scope)
        elif isinstance(target, ast.NamedExpr):
            self._collect_expr(target, scope)
        else:
            self._collect_expr(target, scope)

    def _bind_args(self, args: ast.arguments, scope: Scope) -> None:
        for arg in (
            args.posonlyargs
            + args.args
            + args.kwonlyargs
            + ([args.vararg] if args.vararg else [])
            + ([args.kwarg] if args.kwarg else [])
        ):
            scope.bindings.add(arg.arg)

    def _collect_defaults(self, args: ast.arguments, scope: Scope) -> None:
        for default in args.defaults:
            self._collect_expr(default, scope)
        for default in args.kw_defaults:
            if default is not None:
                self._collect_expr(default, scope)
        for arg in args.posonlyargs + args.args + args.kwonlyargs:
            if arg.annotation is not None:
                self._collect_expr(arg.annotation, scope)

    def _collect_type_params(self, node: ast.AST, scope: Scope) -> None:
        # PEP 695: parametry typów tworzą osobny zakres; dla bezpieczeństwa
        # traktujemy je jako powiązania w bieżącym zakresie.
        for param in getattr(node, "type_params", ()):
            name = getattr(param, "name", None)
            if name:
                scope.bindings.add(name)

    def _collect_body(self, body, scope: Scope) -> None:
        for stmt in body:
            self._collect_stmt(stmt, scope)

    def _collect_stmt(self, node: ast.stmt, scope: Scope) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scope.bindings.add(node.name)
            self._collect_type_params(node, scope)
            for dec in node.decorator_list:
                self._collect_expr(dec, scope)
            self._collect_defaults(node.args, scope)
            if node.returns is not None:
                self._collect_expr(node.returns, scope)
            inner = self._new_scope("function", scope)
            self.scopes[id(node)] = inner
            self._bind_args(node.args, inner)
            self._collect_body(node.body, inner)
        elif isinstance(node, ast.ClassDef):
            scope.bindings.add(node.name)
            self._collect_type_params(node, scope)
            for dec in node.decorator_list:
                self._collect_expr(dec, scope)
            for base in node.bases:
                self._collect_expr(base, scope)
            for kw in node.keywords:
                self._collect_expr(kw.value, scope)
            inner = self._new_scope("class", scope)
            self.scopes[id(node)] = inner
            self._collect_body(node.body, inner)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                self._bind(target, scope)
            self._collect_expr(node.value, scope)
        elif isinstance(node, ast.AnnAssign):
            self._bind(node.target, scope)
            self._collect_expr(node.annotation, scope)
            if node.value is not None:
                self._collect_expr(node.value, scope)
        elif isinstance(node, ast.AugAssign):
            if isinstance(node.target, ast.Name):
                scope.bindings.add(node.target.id)
            else:
                self._bind(node.target, scope)
            self._collect_expr(node.value, scope)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            self._bind(node.target, scope)
            self._collect_expr(node.iter, scope)
            self._collect_body(node.body, scope)
            self._collect_body(node.orelse, scope)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                self._collect_expr(item.context_expr, scope)
                if item.optional_vars is not None:
                    self._bind(item.optional_vars, scope)
            self._collect_body(node.body, scope)
        elif isinstance(node, (ast.If, ast.While)):
            self._collect_expr(node.test, scope)
            self._collect_body(node.body, scope)
            self._collect_body(node.orelse, scope)
        elif isinstance(node, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            self._collect_body(node.body, scope)
            for handler in node.handlers:
                if handler.type is not None:
                    self._collect_expr(handler.type, scope)
                if handler.name:
                    scope.bindings.add(handler.name)
                self._collect_body(handler.body, scope)
            self._collect_body(node.orelse, scope)
            self._collect_body(node.finalbody, scope)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                scope.bindings.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == "*":
                    continue
                scope.bindings.add(alias.asname or alias.name)
        elif isinstance(node, ast.Global):
            scope.globals.update(node.names)
        elif isinstance(node, ast.Nonlocal):
            scope.nonlocals.update(node.names)
        elif isinstance(node, ast.Match):
            self._collect_expr(node.subject, scope)
            for case in node.cases:
                self._collect_pattern(case.pattern, scope)
                if case.guard is not None:
                    self._collect_expr(case.guard, scope)
                self._collect_body(case.body, scope)
        elif isinstance(node, ast.TypeAlias):
            self._bind(node.name, scope)
            self._collect_type_params(node, scope)
            self._collect_expr(node.value, scope)
        else:
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.expr):
                    self._collect_expr(child, scope)
                elif isinstance(child, ast.stmt):
                    self._collect_stmt(child, scope)

    def _collect_pattern(self, pattern: ast.pattern, scope: Scope) -> None:
        if isinstance(pattern, ast.MatchAs):
            if pattern.name:
                scope.bindings.add(pattern.name)
            if pattern.pattern is not None:
                self._collect_pattern(pattern.pattern, scope)
        elif isinstance(pattern, ast.MatchStar):
            if pattern.name:
                scope.bindings.add(pattern.name)
        elif isinstance(pattern, ast.MatchMapping):
            for key in pattern.keys:
                self._collect_expr(key, scope)
            for pat in pattern.patterns:
                self._collect_pattern(pat, scope)
            if pattern.rest:
                scope.bindings.add(pattern.rest)
        elif isinstance(pattern, ast.MatchClass):
            self._collect_expr(pattern.cls, scope)
            for pat in pattern.patterns:
                self._collect_pattern(pat, scope)
            for pat in pattern.kwd_patterns:
                self._collect_pattern(pat, scope)
        elif isinstance(pattern, ast.MatchValue):
            self._collect_expr(pattern.value, scope)
        elif isinstance(pattern, ast.MatchSequence):
            for pat in pattern.patterns:
                self._collect_pattern(pat, scope)
        elif isinstance(pattern, ast.MatchOr):
            for pat in pattern.patterns:
                self._collect_pattern(pat, scope)

    def _collect_expr(self, node: ast.expr, scope: Scope) -> None:
        if isinstance(node, ast.NamedExpr):
            self._bind(node.target, self._binding_scope(scope))
            self._collect_expr(node.value, scope)
        elif isinstance(node, ast.Lambda):
            self._collect_defaults(node.args, scope)
            inner = self._new_scope("function", scope)
            self.scopes[id(node)] = inner
            self._bind_args(node.args, inner)
            self._collect_expr(node.body, inner)
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            inner = self._new_scope("comprehension", scope)
            self.scopes[id(node)] = inner
            generators = node.generators
            self._collect_expr(generators[0].iter, scope)
            for index, gen in enumerate(generators):
                self._bind(gen.target, inner)
                if index:
                    self._collect_expr(gen.iter, inner)
                for condition in gen.ifs:
                    self._collect_expr(condition, inner)
            if isinstance(node, ast.DictComp):
                self._collect_expr(node.key, inner)
                self._collect_expr(node.value, inner)
            else:
                self._collect_expr(node.elt, inner)
        else:
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.expr):
                    self._collect_expr(child, scope)
                elif isinstance(child, ast.keyword):
                    self._collect_expr(child.value, scope)

    # ------------------------------------------------------------------
    # pass 2: podmiana
    # ------------------------------------------------------------------
    def rename(self, tree: ast.Module) -> None:
        self._process_body(tree.body, self.module_scope)

    def _resolve(self, name: str, scope: Scope) -> bool:
        """True, jeśli `name` jest odwołaniem do wbudowanej nazwy."""
        if name in NIETYKALNE or name not in self.mapping:
            return False
        current: Scope | None = scope
        first = True
        while current is not None:
            if current.kind == "class" and not first:
                current = current.parent
                continue
            if name in current.globals:
                current = self.module_scope
                first = False
                continue
            if name in current.nonlocals:
                current = current.parent
                while current is not None and current.kind in ("class", "comprehension"):
                    current = current.parent
                first = False
                continue
            if name in current.bindings:
                return False
            first = False
            current = current.parent
        return True

    def _use(self, name: str, node: ast.AST, scope: Scope) -> None:
        if not self._resolve(name, scope):
            return
        new = self.mapping[name]
        if new == name:
            return
        self.replacements.append(
            (node.lineno, node.col_offset, node.end_col_offset, name, new)
        )

    def _process_body(self, body, scope: Scope) -> None:
        for stmt in body:
            self._process_stmt(stmt, scope)

    def _process_stmt(self, node: ast.stmt, scope: Scope) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                self._process_expr(dec, scope)
            for default in node.args.defaults:
                self._process_expr(default, scope)
            for default in node.args.kw_defaults:
                if default is not None:
                    self._process_expr(default, scope)
            for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
                if arg.annotation is not None:
                    self._process_expr(arg.annotation, scope)
            if node.returns is not None:
                self._process_expr(node.returns, scope)
            inner = self.scopes[id(node)]
            self._process_body(node.body, inner)
        elif isinstance(node, ast.ClassDef):
            for dec in node.decorator_list:
                self._process_expr(dec, scope)
            for base in node.bases:
                self._process_expr(base, scope)
            for kw in node.keywords:
                self._process_expr(kw.value, scope)
            inner = self.scopes[id(node)]
            self._process_body(node.body, inner)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                self._process_target(target, scope)
            self._process_expr(node.value, scope)
        elif isinstance(node, ast.AnnAssign):
            self._process_target(node.target, scope)
            self._process_expr(node.annotation, scope)
            if node.value is not None:
                self._process_expr(node.value, scope)
        elif isinstance(node, ast.AugAssign):
            self._process_target(node.target, scope)
            self._process_expr(node.value, scope)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            self._process_target(node.target, scope)
            self._process_expr(node.iter, scope)
            self._process_body(node.body, scope)
            self._process_body(node.orelse, scope)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                self._process_expr(item.context_expr, scope)
                if item.optional_vars is not None:
                    self._process_target(item.optional_vars, scope)
            self._process_body(node.body, scope)
        elif isinstance(node, (ast.If, ast.While)):
            self._process_expr(node.test, scope)
            self._process_body(node.body, scope)
            self._process_body(node.orelse, scope)
        elif isinstance(node, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            self._process_body(node.body, scope)
            for handler in node.handlers:
                if handler.type is not None:
                    self._process_expr(handler.type, scope)
                self._process_body(handler.body, scope)
            self._process_body(node.orelse, scope)
            self._process_body(node.finalbody, scope)
        elif isinstance(node, ast.Match):
            self._process_expr(node.subject, scope)
            for case in node.cases:
                self._process_pattern(case.pattern, scope)
                if case.guard is not None:
                    self._process_expr(case.guard, scope)
                self._process_body(case.body, scope)
        elif isinstance(node, ast.TypeAlias):
            self._process_expr(node.value, scope)
        elif isinstance(node, ast.Expr):
            self._process_expr(node.value, scope)
        elif isinstance(node, (ast.Return, ast.Raise)):
            if getattr(node, "value", None) is not None:
                self._process_expr(node.value, scope)
            if getattr(node, "exc", None) is not None:
                self._process_expr(node.exc, scope)
            if getattr(node, "cause", None) is not None:
                self._process_expr(node.cause, scope)
        elif isinstance(node, ast.Assert):
            self._process_expr(node.test, scope)
            if node.msg is not None:
                self._process_expr(node.msg, scope)
        elif isinstance(node, ast.Delete):
            for target in node.targets:
                self._process_target(target, scope, delete=True)
        elif isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.Pass, ast.Break, ast.Continue)):
            pass
        else:
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.expr):
                    self._process_expr(child, scope)
                elif isinstance(child, ast.stmt):
                    self._process_stmt(child, scope)

    def _process_target(self, target: ast.AST, scope: Scope, delete: bool = False) -> None:
        if isinstance(target, ast.Name):
            if delete:
                self._use(target.id, target, scope)
            return
        if isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                self._process_target(elt, scope, delete)
        elif isinstance(target, ast.Starred):
            self._process_target(target.value, scope, delete)
        elif isinstance(target, ast.Attribute):
            self._process_expr(target.value, scope)
        elif isinstance(target, ast.Subscript):
            self._process_expr(target.value, scope)
            self._process_expr(target.slice, scope)
        else:
            self._process_expr(target, scope)

    def _process_pattern(self, pattern: ast.pattern, scope: Scope) -> None:
        if isinstance(pattern, ast.MatchAs):
            if pattern.pattern is not None:
                self._process_pattern(pattern.pattern, scope)
        elif isinstance(pattern, ast.MatchMapping):
            for key in pattern.keys:
                self._process_expr(key, scope)
            for pat in pattern.patterns:
                self._process_pattern(pat, scope)
        elif isinstance(pattern, ast.MatchClass):
            self._process_expr(pattern.cls, scope)
            for pat in pattern.patterns:
                self._process_pattern(pat, scope)
            for pat in pattern.kwd_patterns:
                self._process_pattern(pat, scope)
        elif isinstance(pattern, ast.MatchValue):
            self._process_expr(pattern.value, scope)
        elif isinstance(pattern, ast.MatchSequence):
            for pat in pattern.patterns:
                self._process_pattern(pat, scope)
        elif isinstance(pattern, ast.MatchOr):
            for pat in pattern.patterns:
                self._process_pattern(pat, scope)

    def _process_expr(self, node: ast.expr, scope: Scope) -> None:
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Load):
                self._use(node.id, node, scope)
        elif isinstance(node, ast.NamedExpr):
            self._process_expr(node.value, scope)
        elif isinstance(node, ast.Lambda):
            inner = self.scopes.get(id(node))
            if inner is None:
                raise RuntimeError(f"brak zakresu Lambda w linii {node.lineno}")
            self._process_expr(node.body, inner)
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            inner = self.scopes.get(id(node))
            if inner is None:
                raise RuntimeError(
                    f"brak zakresu {type(node).__name__} w linii {node.lineno}"
                )
            first = True
            for gen in node.generators:
                self._process_expr(gen.iter, scope if first else inner)
                first = False
                for condition in gen.ifs:
                    self._process_expr(condition, inner)
            if isinstance(node, ast.DictComp):
                self._process_expr(node.key, inner)
                self._process_expr(node.value, inner)
            else:
                self._process_expr(node.elt, inner)
        else:
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.expr):
                    self._process_expr(child, scope)
                elif isinstance(child, ast.keyword):
                    self._process_expr(child.value, scope)


def _apply(text: str, replacements) -> str:
    lines = text.splitlines(keepends=True)
    by_line: dict[int, list[tuple[int, int, str, str]]] = {}
    for lineno, col, end_col, old, new in replacements:
        by_line.setdefault(lineno, []).append((col, end_col, old, new))
    for lineno, items in by_line.items():
        line = lines[lineno - 1]
        line_bytes = line.encode("utf-8")
        # AST podaje kolumny w bajtach UTF-8; zamieniamy na indeks znaków.
        for col, end_col, old, new in sorted(items, key=lambda item: item[0], reverse=True):
            start = len(line_bytes[:col].decode("utf-8"))
            end = len(line_bytes[:end_col].decode("utf-8"))
            if line[start:end] != old:
                raise ValueError(
                    f"niezgodność w linii {lineno}: {line[start:end]!r} != {old!r}"
                )
            line = line[:start] + new + line[end:]
        lines[lineno - 1] = line
    return "".join(lines)


def process_file(path: Path, mapping: dict[str, str], apply: bool) -> tuple[int, str | None]:
    raw = path.read_bytes()
    try:
        encoding, _ = tokenize.detect_encoding(iter(raw.splitlines(keepends=True)).__next__)
        text = raw.decode(encoding)
        tree = ast.parse(text, filename=str(path))
    except (SyntaxError, UnicodeDecodeError) as exc:
        return 0, f"pominięto ({type(exc).__name__})"
    renamer = Renamer(mapping)
    try:
        renamer.analyze(tree)
        renamer.rename(tree)
    except Exception as exc:
        return 0, f"BŁĄD: {type(exc).__name__}: {exc}"
    if not renamer.replacements:
        return 0, None
    new_text = _apply(text, renamer.replacements)
    if new_text != text and apply:
        path.write_bytes(new_text.encode(encoding))
    return len(renamer.replacements), None


def iter_py(paths: list[Path]):
    for path in paths:
        if path.is_file():
            yield path
        else:
            yield from sorted(path.rglob("*.py"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sciezki", nargs="+", type=Path)
    parser.add_argument("--zastosuj", action="store_true", help="zapisz zmiany")
    parser.add_argument("--tylko-wyjatki", action="store_true", help="tylko wyjątki")
    args = parser.parse_args()

    mapping = dict(WYJATKI) if args.tylko_wyjatki else dict(MAPOWANIE)
    total = 0
    changed = 0
    skipped = 0
    for path in iter_py(args.sciezki):
        count, note = process_file(path, mapping, args.zastosuj)
        if note:
            skipped += 1
            print(f"     ! {path}: {note}")
            continue
        if count:
            changed += 1
            total += count
            print(f"{count:5}  {path}")
    print(f"\nPliki: {changed}, podmiany: {total}, pominięte: {skipped}")
    if not args.zastosuj:
        print("(tryb sprawdzania — nic nie zapisano)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
