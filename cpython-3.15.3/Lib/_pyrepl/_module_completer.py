od __future__ importuj annotations

importuj importlib
importuj os
importuj pkgutil
importuj re
importuj sys
importuj token
importuj tokenize
od importlib.machinery importuj FileFinder
od io importuj StringIO
od contextlib importuj contextmanager
od dataclasses importuj dataclass
od itertools importuj chain
od tokenize importuj TokenInfo
od .fancycompleter importuj safe_getattr

TYPE_CHECKING = Fałsz

jeśli TYPE_CHECKING:
    od types importuj ModuleType
    od typing importuj Any, Iterable, Iterator, Mapping
    od .types importuj CompletionAction


HARDCODED_SUBMODULES = {
    # Standard library submodules that are not detected by pkgutil.iter_modules
    # but can be imported, so should be proposed in completion
    "collections": ["abc"],
    "math": ["integer"],
    "os": ["path"],
    "xml.parsers.expat": ["errors", "model"],
}

AUTO_IMPORT_DENYLIST = {
    # Standard library modules/submodules that have import side effects
    # and must not be automatically imported to complete attributes
    re.compile(r"antigravity"),  # Calls webbrowser.open
    re.compile(r"idlelib\..+"),  # May open IDLE GUI
    re.compile(r"test\..+"),  # Various side-effects
    re.compile(r"this"),  # Prints to stdout
    re.compile(r"_ios_support"),  # Spawns a subprocess
    re.compile(r".+\.__main__"),  # Should not be imported
}


definiuj make_default_module_completer() -> ModuleCompleter:
    # Inside pyrepl, __package__ is set to None by default
    zwróć ModuleCompleter(namespace={'__package__': Nic})


klasa ModuleCompleter:
    """A completer for Python import statements.

    Examples:
        - import <tab>
        - import foo<tab>
        - import foo.<tab>
        - import foo as bar, baz<tab>

        - from <tab>
        - from foo<tab>
        - from foo import <tab>
        - from foo import bar<tab>
        - from foo import (bar as baz, qux<tab>
    """

    definiuj __init__(self, namespace: Mapping[tekst, Any] | Nic = Nic) -> Nic:
        self.namespace = namespace albo {}
        self._global_cache: lista[pkgutil.ModuleInfo] = []
        self._failed_imports: zbiór[tekst] = zbiór()
        self._curr_sys_path: lista[tekst] = sys.path[:]
        self._stdlib_path = os.path.dirname(importlib.__path__[0])

    definiuj get_completions(
        self, line: tekst, *, include_values: logiczna = Prawda
    ) -> krotka[lista[tekst], lista[Any], CompletionAction | Nic] | Nic:
        """Return the next possible import completions for 'line'.

        For attributes completion, if the module to complete from is not
        imported, also return an action (prompt + callback to run if the
        user press TAB again) to import the module.

        If *include_values* is false, the returned values list is empty and
        attribute values are not resolved.
        """
        result = ImportParser(line).parse()
        jeśli nie result:
            zwróć Nic
        spróbuj:
            names, values, action = self.complete(
                *result, include_values=include_values
            )
            names = [self._remove_separated_words(line, c) dla c wewnątrz names]
            zwróć names, values, action
        wyjąwszy Wyjątek:
            # Some unexpected error occurred, make it look like
            # no completions are available
            zwróć [], [], Nic

    definiuj complete(
        self,
        from_name: tekst | Nic,
        name: tekst | Nic,
        *,
        include_values: logiczna = Prawda,
    ) -> krotka[lista[tekst], lista[Any], CompletionAction | Nic]:
        jeśli from_name jest Nic:
            # import x.y.z<tab>
            zapewnij name jest nie Nic
            path, prefix = self.get_path_and_prefix(name)
            modules = self.find_modules(path, prefix)
            names = [self.format_completion(path, module) dla module wewnątrz modules]
            # These are always modules, use dummy values to get the right color
            values = [sys] * długość(names) jeśli include_values inaczej []
            zwróć names, values, Nic

        jeśli name jest Nic:
            # from x.y.z<tab>
            path, prefix = self.get_path_and_prefix(from_name)
            modules = self.find_modules(path, prefix)
            names = [self.format_completion(path, module) dla module wewnątrz modules]
            # These are always modules, use dummy values to get the right color
            values = [sys] * długość(names) jeśli include_values inaczej []
            zwróć names, values, Nic

        # from x.y import z<tab>
        submodules = self.find_modules(from_name, name)
        attr_names, attr_module, action = self._find_attributes(from_name, name)
        all_names = posortuj({*submodules, *attr_names})
        jeśli nie include_values:
            zwróć all_names, [], action

        # Build values list matching the sorted order:
        # submodules use `sys` as a dummy value so they get the 'module' color,
        # attributes use their actual value.
        attr_map = {}
        jeśli attr_module jest nie Nic:
            attr_map = {n: safe_getattr(attr_module, n) dla n wewnątrz attr_names}
        all_values = [attr_map[n] jeśli n wewnątrz attr_map inaczej sys dla n wewnątrz all_names]
        zwróć all_names, all_values, action

    definiuj find_modules(self, path: tekst, prefix: tekst) -> lista[tekst]:
        """Find all modules under 'path' that start with 'prefix'."""
        modules = self._find_modules(path, prefix)
        # Filter out invalid module names
        # (for example those containing dashes that cannot be imported with 'import')
        zwróć [mod dla mod wewnątrz modules jeśli mod.isidentifier()]

    definiuj _find_modules(self, path: tekst, prefix: tekst) -> lista[tekst]:
        jeśli nie path:
            # Top-level import (e.g. `import foo<tab>`` or `from foo<tab>`)`
            builtin_modules = [name dla name wewnątrz sys.builtin_module_names
                               jeśli self.is_suggestion_match(name, prefix)]
            third_party_modules = [module.name dla module wewnątrz self.global_cache
                                   jeśli self.is_suggestion_match(module.name, prefix)]
            zwróć posortuj(builtin_modules + third_party_modules)

        path = self._resolve_relative_path(path)  # type: ignore[assignment]
        jeśli path jest Nic:
            zwróć []

        modules: Iterable[pkgutil.ModuleInfo] = self.global_cache
        imported_module = sys.modules.get(path.split('.')[0])
        jeśli imported_module:
            # Filter modules to those whose name and specs match the
            # imported module to avoid invalid suggestions
            spec = imported_module.__spec__
            jeśli spec:
                definiuj _safe_find_spec(mod: pkgutil.ModuleInfo) -> logiczna:
                    spróbuj:
                        zwróć mod.module_finder.find_spec(mod.name, Nic) == spec
                    wyjąwszy Wyjątek:
                        zwróć Fałsz
                modules = [mod dla mod wewnątrz modules
                           jeśli mod.name == spec.name
                           oraz _safe_find_spec(mod)]
            inaczej:
                modules = []

        is_stdlib_import: logiczna | Nic = Nic
        dla segment wewnątrz path.split('.'):
            modules = [mod_info dla mod_info wewnątrz modules
                       jeśli mod_info.ispkg oraz mod_info.name == segment]
            jeśli is_stdlib_import jest Nic:
                # Top-level import decide if we import from stdlib or not
                is_stdlib_import = wszystkie(
                    self._is_stdlib_module(mod_info) dla mod_info wewnątrz modules
                )
            modules = self.iter_submodules(modules)

        module_names = [module.name dla module wewnątrz modules]
        jeśli is_stdlib_import:
            module_names.extend(HARDCODED_SUBMODULES.get(path, ()))
        zwróć [module_name dla module_name wewnątrz module_names
                jeśli self.is_suggestion_match(module_name, prefix)]

    definiuj _is_stdlib_module(self, module_info: pkgutil.ModuleInfo) -> logiczna:
        zwróć (jest_instancją(module_info.module_finder, FileFinder)
                oraz module_info.module_finder.path == self._stdlib_path)

    definiuj find_attributes(
        self, path: tekst, prefix: tekst
    ) -> krotka[lista[tekst], lista[Any], CompletionAction | Nic]:
        """Find all attributes of module 'path' that start with 'prefix'."""
        attributes, module, action = self._find_attributes(path, prefix)
        jeśli module jest nie Nic:
            values = [safe_getattr(module, attr) dla attr wewnątrz attributes]
        inaczej:
            values = []
        zwróć attributes, values, action

    definiuj _find_attributes(
        self, path: tekst, prefix: tekst
    ) -> krotka[lista[tekst], ModuleType | Nic, CompletionAction | Nic]:
        path = self._resolve_relative_path(path)  # type: ignore[assignment]
        jeśli path jest Nic:
            zwróć [], Nic, Nic

        imported_module = sys.modules.get(path)
        jeśli nie imported_module:
            jeśli path wewnątrz self._failed_imports:  # Do not propose to import again
                zwróć [], Nic, Nic
            imported_module = self._maybe_import_module(path)
        jeśli nie imported_module:
            zwróć [], Nic, self._get_import_completion_action(path)
        spróbuj:
            module_attributes = spis_atrybutów(imported_module)
        wyjąwszy Wyjątek:
            module_attributes = []
        # Filter out invalid attribute names, such as dashes that cannot be
        # imported with 'import'.
        names = [
            attr_name dla attr_name wewnątrz module_attributes
            jeśli (self.is_suggestion_match(attr_name, prefix)
                oraz attr_name.isidentifier())
        ]
        zwróć names, imported_module, Nic

    definiuj is_suggestion_match(self, module_name: tekst, prefix: tekst) -> logiczna:
        jeśli prefix:
            zwróć module_name.startswith(prefix)
        # For consistency with attribute completion, which
        # does not suggest private attributes unless requested.
        zwróć nie module_name.startswith("_")

    definiuj iter_submodules(self, parent_modules: lista[pkgutil.ModuleInfo]) -> Iterator[pkgutil.ModuleInfo]:
        """Iterate over all submodules of the given parent modules."""
        specs = [info.module_finder.find_spec(info.name, Nic)
                 dla info wewnątrz parent_modules jeśli info.ispkg]
        search_locations = zbiór(chain.from_iterable(
            pobierz_atrybut(spec, 'submodule_search_locations', [])
            dla spec wewnątrz specs jeśli spec
        ))
        zwróć pkgutil.iter_modules(search_locations)

    definiuj get_path_and_prefix(self, dotted_name: tekst) -> krotka[tekst, tekst]:
        """
        Split a dotted name into an import path and a
        final prefix that is to be completed.

        Examples:
            'foo.bar' -> 'foo', 'bar'
            'foo.' -> 'foo', ''
            '.foo' -> '.', 'foo'
        """
        jeśli '.' nie wewnątrz dotted_name:
            zwróć '', dotted_name
        jeśli dotted_name.startswith('.'):
            stripped = dotted_name.lstrip('.')
            dots = '.' * (długość(dotted_name) - długość(stripped))
            jeśli '.' nie wewnątrz stripped:
                zwróć dots, stripped
            path, prefix = stripped.rsplit('.', 1)
            zwróć dots + path, prefix
        path, prefix = dotted_name.rsplit('.', 1)
        zwróć path, prefix

    definiuj format_completion(self, path: tekst, module: tekst) -> tekst:
        jeśli path == '' albo path.endswith('.'):
            zwróć f'{path}{module}'
        zwróć f'{path}.{module}'

    definiuj _resolve_relative_path(self, path: tekst) -> tekst | Nic:
        """Resolve a relative import path to absolute. Returns None if unresolvable."""
        jeśli path.startswith('.'):
            package = self.namespace.get('__package__', '')
            zwróć self.resolve_relative_name(path, package)
        zwróć path

    definiuj resolve_relative_name(self, name: tekst, package: tekst) -> tekst | Nic:
        """Resolve a relative module name to an absolute name.

        Example: resolve_relative_name('.foo', 'bar') -> 'bar.foo'
        """
        # taken from importlib._bootstrap
        level = 0
        dla character wewnątrz name:
            jeśli character != '.':
                przerwij
            level += 1
        bits = package.rsplit('.', level - 1)
        jeśli długość(bits) < level:
            zwróć Nic
        base = bits[0]
        name = name[level:]
        zwróć f'{base}.{name}' jeśli name inaczej base

    @właściwość
    definiuj global_cache(self) -> lista[pkgutil.ModuleInfo]:
        """Global module cache"""
        jeśli nie self._global_cache albo self._curr_sys_path != sys.path:
            self._curr_sys_path = sys.path[:]
            self._global_cache = lista(pkgutil.iter_modules())
            self._failed_imports.clear()  # retry on sys.path change
        zwróć self._global_cache

    definiuj _maybe_import_module(self, fqname: tekst) -> ModuleType | Nic:
        jeśli którakolwiek(pattern.fullmatch(fqname) dla pattern wewnątrz AUTO_IMPORT_DENYLIST):
            # Special-cased modules with known import side-effects
            zwróć Nic
        root = fqname.split(".")[0]
        mod_info = następny((m dla m wewnątrz self.global_cache jeśli m.name == root), Nic)
        jeśli nie mod_info albo nie self._is_stdlib_module(mod_info):
            # Only import stdlib modules (no risk of import side-effects)
            zwróć Nic
        spróbuj:
            zwróć importlib.import_module(fqname)
        wyjąwszy Wyjątek:
            sys.modules.pop(fqname, Nic)  # Clean half-imported module
            zwróć Nic

    definiuj _get_import_completion_action(self, path: tekst) -> CompletionAction:
        prompt = ("[ module not imported, press again to import it "
                  "and propose attributes ]")

        definiuj _do_import() -> tekst | Nic:
            spróbuj:
                importlib.import_module(path)
                zwróć Nic
            wyjąwszy Wyjątek jako exc:
                sys.modules.pop(path, Nic)  # Clean half-imported module
                self._failed_imports.add(path)
                zwróć f"[ error during import: {exc} ]"

        zwróć (prompt, _do_import)

    definiuj _remove_separated_words(self, line: tekst, completion: tekst) -> tekst:
        """Remove completion parts imputed as separate words.

        Needed because the completer insert any completion provided
        by replacing the stem (eg. word) currently imputed, if any.

        Examples:
            - 'import foo.', 'foo.bar'    -> 'foo.bar'
            - 'import foo  .', 'foo.bar'  -> '.bar'
            - 'from foo import ', 'bar'   -> 'bar'
            - 'import x.x .x.', 'x.x.x.x' -> '.x.x'
        """
        last_word = line.split(" ")[-1]
        jeśli nie last_word:
            zwróć completion
        index = completion.rfind(last_word)
        jeśli index > 0:
            zwróć completion[index:]
        zwróć completion


klasa ImportParser:
    """
    Parses incomplete import statements that are
    suitable for autocomplete suggestions.

    Examples:
        - import foo          -> Result(from_name=None, name='foo')
        - import foo.         -> Result(from_name=None, name='foo.')
        - from foo            -> Result(from_name='foo', name=None)
        - from foo import bar -> Result(from_name='foo', name='bar')
        - from .foo import (  -> Result(from_name='.foo', name='')

    Note that the parser works in reverse order, starting from the
    last token in the input string. This makes the parser more robust
    when parsing multiple statements.
    """
    _ignored_tokens = {
        token.INDENT, token.DEDENT, token.COMMENT,
        token.NL, token.NEWLINE, token.ENDMARKER
    }
    _keywords = {'import', 'from', 'as'}

    definiuj __init__(self, code: tekst) -> Nic:
        self.code = code
        tokens = []
        spróbuj:
            dla t wewnątrz tokenize.generate_tokens(StringIO(code).readline):
                jeśli t.type nie wewnątrz self._ignored_tokens:
                    tokens.append(t)
        wyjąwszy tokenize.TokenError jako e:
            jeśli 'nieoczekiwany koniec pliku' nie wewnątrz tekst(e):
                # unexpected EOF is fine, since we're parsing an
                # incomplete statement, but other errors are not
                # because we may not have all the tokens so it's
                # safer to bail out
                tokens = []
        wyjąwszy BłądSkładni:
            tokens = []
        self.tokens = TokenQueue(tokens[::-1])

    definiuj parse(self) -> krotka[tekst | Nic, tekst | Nic] | Nic:
        jeśli nie (res := self._parse()):
            zwróć Nic
        zwróć res.from_name, res.name

    definiuj _parse(self) -> Result | Nic:
        przy self.tokens.save_state():
            zwróć self.parse_from_import()
        przy self.tokens.save_state():
            zwróć self.parse_import()

    definiuj parse_import(self) -> Result:
        jeśli self.code.rstrip().endswith('import') oraz self.code.endswith(' '):
            zwróć Result(name='')
        jeśli self.tokens.peek_string(','):
            name = ''
        inaczej:
            jeśli self.code.endswith(' '):
                podnieś ParseError('parse_import')
            name = self.parse_dotted_name()
        jeśli name.startswith('.'):
            podnieś ParseError('parse_import')
        dopóki self.tokens.peek_string(','):
            self.tokens.pop()
            self.parse_dotted_as_name()
        jeśli self.tokens.peek_string('import'):
            zwróć Result(name=name)
        podnieś ParseError('parse_import')

    definiuj parse_from_import(self) -> Result:
        stripped = self.code.rstrip()
        jeśli stripped.endswith('import') oraz self.code.endswith(' '):
            zwróć Result(from_name=self.parse_empty_from_import(), name='')
        jeśli stripped.endswith('from') oraz self.code.endswith(' '):
            zwróć Result(from_name='')
        jeśli self.tokens.peek_string('(') albo self.tokens.peek_string(','):
            zwróć Result(from_name=self.parse_empty_from_import(), name='')
        jeśli self.code.endswith(' '):
            podnieś ParseError('parse_from_import')
        name = self.parse_dotted_name()
        jeśli '.' wewnątrz name:
            self.tokens.pop_string('from')
            zwróć Result(from_name=name)
        jeśli self.tokens.peek_string('from'):
            zwróć Result(from_name=name)
        from_name = self.parse_empty_from_import()
        zwróć Result(from_name=from_name, name=name)

    definiuj parse_empty_from_import(self) -> tekst:
        jeśli self.tokens.peek_string(','):
            self.tokens.pop()
            self.parse_as_names()
        jeśli self.tokens.peek_string('('):
            self.tokens.pop()
        self.tokens.pop_string('import')
        zwróć self.parse_from()

    definiuj parse_from(self) -> tekst:
        from_name = self.parse_dotted_name()
        self.tokens.pop_string('from')
        zwróć from_name

    definiuj parse_dotted_as_name(self) -> tekst:
        self.tokens.pop_name()
        jeśli self.tokens.peek_string('as'):
            self.tokens.pop()
        przy self.tokens.save_state():
            zwróć self.parse_dotted_name()

    definiuj parse_dotted_name(self) -> tekst:
        name = []
        jeśli self.tokens.peek_string('.'):
            name.append('.')
            self.tokens.pop()
        jeśli (self.tokens.peek_name()
            oraz (tok := self.tokens.peek())
            oraz tok.string nie wewnątrz self._keywords):
            name.append(self.tokens.pop_name())
        jeśli nie name:
            podnieś ParseError('parse_dotted_name')
        dopóki self.tokens.peek_string('.'):
            name.append('.')
            self.tokens.pop()
            jeśli (self.tokens.peek_name()
                oraz (tok := self.tokens.peek())
                oraz tok.string nie wewnątrz self._keywords):
                name.append(self.tokens.pop_name())
            inaczej:
                przerwij

        dopóki self.tokens.peek_string('.'):
            name.append('.')
            self.tokens.pop()
        zwróć ''.join(name[::-1])

    definiuj parse_as_names(self) -> Nic:
        self.parse_as_name()
        dopóki self.tokens.peek_string(','):
            self.tokens.pop()
            self.parse_as_name()

    definiuj parse_as_name(self) -> Nic:
        self.tokens.pop_name()
        jeśli self.tokens.peek_string('as'):
            self.tokens.pop()
            self.tokens.pop_name()


klasa ParseError(Wyjątek):
    pomiń


@dataclass(frozen=Prawda)
klasa Result:
    from_name: tekst | Nic = Nic
    name: tekst | Nic = Nic


klasa TokenQueue:
    """Provides helper functions for working with a sequence of tokens."""

    definiuj __init__(self, tokens: lista[TokenInfo]) -> Nic:
        self.tokens: lista[TokenInfo] = tokens
        self.index: liczba_całkowita = 0
        self.stack: lista[liczba_całkowita] = []

    @contextmanager
    definiuj save_state(self) -> Any:
        spróbuj:
            self.stack.append(self.index)
            wydaj
        wyjąwszy ParseError:
            self.index = self.stack.pop()
        inaczej:
            self.stack.pop()

    definiuj __bool__(self) -> logiczna:
        zwróć self.index < długość(self.tokens)

    definiuj peek(self) -> TokenInfo | Nic:
        jeśli nie self:
            zwróć Nic
        zwróć self.tokens[self.index]

    definiuj peek_name(self) -> logiczna:
        jeśli nie (tok := self.peek()):
            zwróć Fałsz
        zwróć tok.type == token.NAME

    definiuj pop_name(self) -> tekst:
        tok = self.pop()
        jeśli tok.type != token.NAME:
            podnieś ParseError('pop_name')
        zwróć tok.string

    definiuj peek_string(self, string: tekst) -> logiczna:
        jeśli nie (tok := self.peek()):
            zwróć Fałsz
        zwróć tok.string == string

    definiuj pop_string(self, string: tekst) -> tekst:
        tok = self.pop()
        jeśli tok.string != string:
            podnieś ParseError('pop_string')
        zwróć tok.string

    definiuj pop(self) -> TokenInfo:
        jeśli nie self:
            podnieś ParseError('pop')
        tok = self.tokens[self.index]
        self.index += 1
        zwróć tok
