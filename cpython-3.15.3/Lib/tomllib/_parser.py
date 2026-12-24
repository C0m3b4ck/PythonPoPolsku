# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2021 Taneli Hukkinen
# Licensed to PSF under a Contributor Agreement.

od __future__ importuj annotations

# Defer loading regular expressions until we actually need them in
# parse_value().
__lazy_modules__ = ["tomllib._re"]

importuj sys

od ._re importuj (
    RE_DATETIME,
    RE_LOCALTIME,
    RE_NUMBER,
    match_to_datetime,
    match_to_localtime,
    match_to_number,
)

jeśli sys.version_info < (3, 15):
    od types importuj MappingProxyType jako frozendict

TYPE_CHECKING = Fałsz
jeśli TYPE_CHECKING:
    od collections.abc importuj Iterable
    od typing importuj IO, Any, Final

    od ._types importuj Key, ParseFloat, Pos

# Pathologically excessive number of parts in a key runs into quadratic
# behavior (e.g. in Flags.is_).
# Even if keys aren't currently parsed using recursion, they name a
# recursive structure, so it makes sense to limit it using getrecursionlimit()
# and RecursionError.
MAX_KEY_PARTS: Final = sys.getrecursionlimit()

ASCII_CTRL: Final = zbiór_stały(znak(i) dla i wewnątrz zakres(32)) | zbiór_stały(znak(127))

# Neither of these sets include quotation mark or backslash. They are
# currently handled as separate cases in the parser functions.
ILLEGAL_BASIC_STR_CHARS: Final = ASCII_CTRL - zbiór_stały("\t")
ILLEGAL_MULTILINE_BASIC_STR_CHARS: Final = ASCII_CTRL - zbiór_stały("\t\n")

ILLEGAL_LITERAL_STR_CHARS: Final = ILLEGAL_BASIC_STR_CHARS
ILLEGAL_MULTILINE_LITERAL_STR_CHARS: Final = ILLEGAL_MULTILINE_BASIC_STR_CHARS

ILLEGAL_COMMENT_CHARS: Final = ILLEGAL_BASIC_STR_CHARS

TOML_WS: Final = zbiór_stały(" \t")
TOML_WS_AND_NEWLINE: Final = TOML_WS | zbiór_stały("\n")
BARE_KEY_CHARS: Final = zbiór_stały(
    "abcdefghijklmnopqrstuvwxyz" "ABCDEFGHIJKLMNOPQRSTUVWXYZ" "0123456789" "-_"
)
KEY_INITIAL_CHARS: Final = BARE_KEY_CHARS | zbiór_stały("\"'")
HEXDIGIT_CHARS: Final = zbiór_stały("abcdef" "ABCDEF" "0123456789")

BASIC_STR_ESCAPE_REPLACEMENTS: Final = słownik_stały(
    {
        "\\b": "\u0008",  # backspace
        "\\t": "\u0009",  # tab
        "\\n": "\u000a",  # linefeed
        "\\f": "\u000c",  # form feed
        "\\r": "\u000d",  # carriage return
        "\\e": "\u001b",  # escape
        '\\"': "\u0022",  # quote
        "\\\\": "\u005c",  # backslash
    }
)


klasa DEPRECATED_DEFAULT:
    """Sentinel to be used as default arg during deprecation
    period of TOMLDecodeError's free-form arguments."""


klasa TOMLDecodeError(BłądWartości):
    """An error raised if a document is not valid TOML.

    Adds the following attributes to ValueError:
    msg: The unformatted error message
    doc: The TOML document being parsed
    pos: The index of doc where parsing failed
    lineno: The line corresponding to pos
    colno: The column corresponding to pos
    """

    definiuj __init__(
        self,
        msg: tekst = DEPRECATED_DEFAULT,  # type: ignore[assignment]
        doc: tekst = DEPRECATED_DEFAULT,  # type: ignore[assignment]
        pos: Pos = DEPRECATED_DEFAULT,  # type: ignore[assignment]
        *args: Any,
    ):
        jeśli (
            args
            albo nie jest_instancją(msg, tekst)
            albo nie jest_instancją(doc, tekst)
            albo nie jest_instancją(pos, liczba_całkowita)
        ):
            importuj warnings

            warnings.warn(
                "Free-form arguments for TOMLDecodeError are deprecated. "
                "Please set 'msg' (str), 'doc' (str) and 'pos' (int) arguments only.",
                OstrzeżeniePrzestarzenia,
                stacklevel=2,
            )
            jeśli pos jest nie DEPRECATED_DEFAULT:  # type: ignore[comparison-overlap]
                args = pos, *args
            jeśli doc jest nie DEPRECATED_DEFAULT:  # type: ignore[comparison-overlap]
                args = doc, *args
            jeśli msg jest nie DEPRECATED_DEFAULT:  # type: ignore[comparison-overlap]
                args = msg, *args
            BłądWartości.__init__(self, *args)
            zwróć

        lineno = doc.count("\n", 0, pos) + 1
        jeśli lineno == 1:
            colno = pos + 1
        inaczej:
            colno = pos - doc.rindex("\n", 0, pos)

        jeśli pos >= długość(doc):
            coord_repr = "end of document"
        inaczej:
            coord_repr = f"line {lineno}, column {colno}"
        errmsg = f"{msg} (at {coord_repr})"
        BłądWartości.__init__(self, errmsg)

        self.msg = msg
        self.doc = doc
        self.pos = pos
        self.lineno = lineno
        self.colno = colno


definiuj load(fp: IO[bajty], /, *, parse_float: ParseFloat = liczba_zmiennoprzecinkowa) -> słownik[tekst, Any]:
    """Parse TOML from a binary file object."""
    b = fp.read()
    spróbuj:
        s = b.decode()
    wyjąwszy BłądAtrybutu:
        podnieś BłądTypu(
            "plik musi zostać otwarty w trybie binarnym, np. `open('foo.toml', 'rb')`"
        ) od Nic
    zwróć loads(s, parse_float=parse_float)


definiuj loads(s: tekst, /, *, parse_float: ParseFloat = liczba_zmiennoprzecinkowa) -> słownik[tekst, Any]:
    """Parse TOML from a string."""

    # The spec allows converting "\r\n" to "\n", even in string
    # literals. Let's do so to simplify parsing.
    spróbuj:
        src = s.replace("\r\n", "\n")
    wyjąwszy (BłądAtrybutu, BłądTypu):
        podnieś BłądTypu(
            f"Oczekiwano obiektu str, nie '{rodzaj(s).__qualname__}'"
        ) od Nic
    pos = 0
    out = Output()
    header: Key = ()
    parse_float = make_safe_parse_float(parse_float)

    # Parse one statement at a time
    # (typically means one line in TOML source)
    dopóki Prawda:
        # 1. Skip line leading whitespace
        pos = skip_chars(src, pos, TOML_WS)

        # 2. Parse rules. Expect one of the following:
        #    - end of file
        #    - end of line
        #    - comment
        #    - key/value pair
        #    - append dict to list (and move to its namespace)
        #    - create dict (and move to its namespace)
        # Skip trailing whitespace when applicable.
        spróbuj:
            char = src[pos]
        wyjąwszy BłądIndeksu:
            przerwij
        jeśli char == "\n":
            pos += 1
            kontynuuj
        jeśli char wewnątrz KEY_INITIAL_CHARS:
            pos = key_value_rule(src, pos, out, header, parse_float)
            pos = skip_chars(src, pos, TOML_WS)
        albo_jeśli char == "[":
            spróbuj:
                second_char: tekst | Nic = src[pos + 1]
            wyjąwszy BłądIndeksu:
                second_char = Nic
            out.flags.finalize_pending()
            jeśli second_char == "[":
                pos, header = create_list_rule(src, pos, out)
            inaczej:
                pos, header = create_dict_rule(src, pos, out)
            pos = skip_chars(src, pos, TOML_WS)
        albo_jeśli char != "#":
            podnieś TOMLDecodeError("nieprawidłowa instrukcja", src, pos)

        # 3. Skip comment
        pos = skip_comment(src, pos)

        # 4. Expect end of line or end of file
        spróbuj:
            char = src[pos]
        wyjąwszy BłądIndeksu:
            przerwij
        jeśli char != "\n":
            podnieś TOMLDecodeError(
                "oczekiwano nowego wiersza lub końca dokumentu po instrukcji", src, pos
            )
        pos += 1

    zwróć out.data.dict


klasa Flags:
    """Flags that map to parsed keys/namespaces."""

    # Marks an immutable namespace (inline array or inline table).
    FROZEN: Final = 0
    # Marks a nest that has been explicitly created and can no longer
    # be opened using the "[table]" syntax.
    EXPLICIT_NEST: Final = 1

    definiuj __init__(self) -> Nic:
        self._flags: słownik[tekst, słownik[Any, Any]] = {}
        self._pending_flags: zbiór[krotka[Key, liczba_całkowita]] = zbiór()

    definiuj add_pending(self, key: Key, flag: liczba_całkowita) -> Nic:
        self._pending_flags.add((key, flag))

    definiuj finalize_pending(self) -> Nic:
        dla key, flag wewnątrz self._pending_flags:
            self.set(key, flag, recursive=Fałsz)
        self._pending_flags.clear()

    definiuj unset_all(self, key: Key) -> Nic:
        cont = self._flags
        dla k wewnątrz key[:-1]:
            jeśli k nie wewnątrz cont:
                zwróć
            cont = cont[k]["nested"]
        cont.pop(key[-1], Nic)

    definiuj set(self, key: Key, flag: liczba_całkowita, *, recursive: logiczna) -> Nic:  # noqa: A003
        cont = self._flags
        key_parent, key_stem = key[:-1], key[-1]
        dla k wewnątrz key_parent:
            jeśli k nie wewnątrz cont:
                cont[k] = {"flags": zbiór(), "recursive_flags": zbiór(), "nested": {}}
            cont = cont[k]["nested"]
        jeśli key_stem nie wewnątrz cont:
            cont[key_stem] = {"flags": zbiór(), "recursive_flags": zbiór(), "nested": {}}
        cont[key_stem]["recursive_flags" jeśli recursive inaczej "flags"].add(flag)

    definiuj is_(self, key: Key, flag: liczba_całkowita) -> logiczna:
        jeśli nie key:
            zwróć Fałsz  # document root has no flags
        cont = self._flags
        dla k wewnątrz key[:-1]:
            jeśli k nie wewnątrz cont:
                zwróć Fałsz
            inner_cont = cont[k]
            jeśli flag wewnątrz inner_cont["recursive_flags"]:
                zwróć Prawda
            cont = inner_cont["nested"]
        key_stem = key[-1]
        jeśli key_stem wewnątrz cont:
            inner_cont = cont[key_stem]
            zwróć flag wewnątrz inner_cont["flags"] albo flag wewnątrz inner_cont["recursive_flags"]
        zwróć Fałsz


klasa NestedDict:
    definiuj __init__(self) -> Nic:
        # The parsed content of the TOML document
        self.dict: słownik[tekst, Any] = {}

    definiuj get_or_create_nest(
        self,
        key: Key,
        *,
        access_lists: logiczna = Prawda,
    ) -> słownik[tekst, Any]:
        cont: Any = self.dict
        dla k wewnątrz key:
            jeśli k nie wewnątrz cont:
                cont[k] = {}
            cont = cont[k]
            jeśli access_lists oraz jest_instancją(cont, lista):
                cont = cont[-1]
            jeśli nie jest_instancją(cont, słownik):
                podnieś BłądKlucza("za tym kluczem nie ma zagnieżdżenia")
        zwróć cont  # type: ignore[no-any-return]

    definiuj append_nest_to_list(self, key: Key) -> Nic:
        cont = self.get_or_create_nest(key[:-1])
        last_key = key[-1]
        jeśli last_key wewnątrz cont:
            list_ = cont[last_key]
            jeśli nie jest_instancją(list_, lista):
                podnieś BłądKlucza("za tym kluczem znaleziono obiekt inny niż lista")
            list_.append({})
        inaczej:
            cont[last_key] = [{}]


klasa Output:
    definiuj __init__(self) -> Nic:
        self.data = NestedDict()
        self.flags = Flags()


definiuj skip_chars(src: tekst, pos: Pos, chars: Iterable[tekst]) -> Pos:
    spróbuj:
        dopóki src[pos] wewnątrz chars:
            pos += 1
    wyjąwszy BłądIndeksu:
        pomiń
    zwróć pos


definiuj skip_until(
    src: tekst,
    pos: Pos,
    expect: tekst,
    *,
    error_on: zbiór_stały[tekst],
    error_on_eof: logiczna,
) -> Pos:
    spróbuj:
        new_pos = src.index(expect, pos)
    wyjąwszy BłądWartości:
        new_pos = długość(src)
        jeśli error_on_eof:
            podnieś TOMLDecodeError(f"Oczekiwano {expect!r}", src, new_pos) od Nic

    jeśli nie error_on.isdisjoint(src[pos:new_pos]):
        dopóki src[pos] nie wewnątrz error_on:
            pos += 1
        podnieś TOMLDecodeError(f"Znaleziono nieprawidłowy znak {src[pos]!r}", src, pos)
    zwróć new_pos


definiuj skip_comment(src: tekst, pos: Pos) -> Pos:
    spróbuj:
        char: tekst | Nic = src[pos]
    wyjąwszy BłądIndeksu:
        char = Nic
    jeśli char == "#":
        zwróć skip_until(
            src, pos + 1, "\n", error_on=ILLEGAL_COMMENT_CHARS, error_on_eof=Fałsz
        )
    zwróć pos


definiuj skip_comments_and_array_ws(src: tekst, pos: Pos) -> Pos:
    dopóki Prawda:
        pos_before_skip = pos
        pos = skip_chars(src, pos, TOML_WS_AND_NEWLINE)
        pos = skip_comment(src, pos)
        jeśli pos == pos_before_skip:
            zwróć pos


definiuj create_dict_rule(src: tekst, pos: Pos, out: Output) -> krotka[Pos, Key]:
    pos += 1  # Skip "["
    pos = skip_chars(src, pos, TOML_WS)
    pos, key = parse_key(src, pos)

    jeśli out.flags.is_(key, Flags.EXPLICIT_NEST) albo out.flags.is_(key, Flags.FROZEN):
        podnieś TOMLDecodeError(f"Nie można dwukrotnie zadeklarować {key}", src, pos)
    out.flags.set(key, Flags.EXPLICIT_NEST, recursive=Fałsz)
    spróbuj:
        out.data.get_or_create_nest(key)
    wyjąwszy BłądKlucza:
        podnieś TOMLDecodeError("nie można nadpisać wartości", src, pos) od Nic

    jeśli nie src.startswith("]", pos):
        podnieś TOMLDecodeError(
            "oczekiwano ']' na końcu deklaracji tabeli", src, pos
        )
    zwróć pos + 1, key


definiuj create_list_rule(src: tekst, pos: Pos, out: Output) -> krotka[Pos, Key]:
    pos += 2  # Skip "[["
    pos = skip_chars(src, pos, TOML_WS)
    pos, key = parse_key(src, pos)

    jeśli out.flags.is_(key, Flags.FROZEN):
        podnieś TOMLDecodeError(f"Nie można mutować niezmiennnej przestrzeni nazw {key}", src, pos)
    # Free the namespace now that it points to another empty list item...
    out.flags.unset_all(key)
    # ...but this key precisely is still prohibited from table declaration
    out.flags.set(key, Flags.EXPLICIT_NEST, recursive=Fałsz)
    spróbuj:
        out.data.append_nest_to_list(key)
    wyjąwszy BłądKlucza:
        podnieś TOMLDecodeError("nie można nadpisać wartości", src, pos) od Nic

    jeśli nie src.startswith("]]", pos):
        podnieś TOMLDecodeError(
            "oczekiwano ']]' na końcu deklaracji tablicy", src, pos
        )
    zwróć pos + 2, key


definiuj key_value_rule(
    src: tekst, pos: Pos, out: Output, header: Key, parse_float: ParseFloat
) -> Pos:
    pos, key, value = parse_key_value_pair(src, pos, parse_float)
    key_parent, key_stem = key[:-1], key[-1]
    abs_key_parent = header + key_parent

    relative_path_cont_keys = (header + key[:i] dla i wewnątrz zakres(1, długość(key)))
    dla cont_key wewnątrz relative_path_cont_keys:
        # Check that dotted key syntax does not redefine an existing table
        jeśli out.flags.is_(cont_key, Flags.EXPLICIT_NEST):
            podnieś TOMLDecodeError(f"Nie można ponownie zdefiniować przestrzeni nazw {cont_key}", src, pos)
        # Containers in the relative path can't be opened with the table syntax or
        # dotted key/value syntax in following table sections.
        out.flags.add_pending(cont_key, Flags.EXPLICIT_NEST)

    jeśli out.flags.is_(abs_key_parent, Flags.FROZEN):
        podnieś TOMLDecodeError(
            f"Nie można mutować niezmiennnej przestrzeni nazw {abs_key_parent}", src, pos
        )

    spróbuj:
        nest = out.data.get_or_create_nest(abs_key_parent)
    wyjąwszy BłądKlucza:
        podnieś TOMLDecodeError("nie można nadpisać wartości", src, pos) od Nic
    jeśli key_stem wewnątrz nest:
        podnieś TOMLDecodeError("nie można nadpisać wartości", src, pos)
    # Mark inline table and array namespaces recursively immutable
    jeśli jest_instancją(value, (słownik, lista)):
        out.flags.set(header + key, Flags.FROZEN, recursive=Prawda)
    nest[key_stem] = value
    zwróć pos


definiuj parse_key_value_pair(
    src: tekst, pos: Pos, parse_float: ParseFloat
) -> krotka[Pos, Key, Any]:
    pos, key = parse_key(src, pos)
    spróbuj:
        char: tekst | Nic = src[pos]
    wyjąwszy BłądIndeksu:
        char = Nic
    jeśli char != "=":
        podnieś TOMLDecodeError("oczekiwano '=' po kluczu w parze klucz/wartość", src, pos)
    pos += 1
    pos = skip_chars(src, pos, TOML_WS)
    pos, value = parse_value(src, pos, parse_float)
    zwróć pos, key, value


definiuj parse_key(src: tekst, pos: Pos) -> krotka[Pos, Key]:
    pos, key_part = parse_key_part(src, pos)
    key: Key = (key_part,)
    pos = skip_chars(src, pos, TOML_WS)
    dopóki Prawda:
        spróbuj:
            char: tekst | Nic = src[pos]
        wyjąwszy BłądIndeksu:
            char = Nic
        jeśli char != ".":
            zwróć pos, key
        pos += 1
        pos = skip_chars(src, pos, TOML_WS)
        pos, key_part = parse_key_part(src, pos)
        key += (key_part,)
        jeśli długość(key) > MAX_KEY_PARTS:
            podnieś BłądRekurencji(
                f"Klucz TOML ma więcej niż dozwolone {MAX_KEY_PARTS} części"
            )
        pos = skip_chars(src, pos, TOML_WS)


definiuj parse_key_part(src: tekst, pos: Pos) -> krotka[Pos, tekst]:
    spróbuj:
        char: tekst | Nic = src[pos]
    wyjąwszy BłądIndeksu:
        char = Nic
    jeśli char wewnątrz BARE_KEY_CHARS:
        start_pos = pos
        pos = skip_chars(src, pos, BARE_KEY_CHARS)
        zwróć pos, src[start_pos:pos]
    jeśli char == "'":
        zwróć parse_literal_str(src, pos)
    jeśli char == '"':
        zwróć parse_one_line_basic_str(src, pos)
    podnieś TOMLDecodeError("nieprawidłowy znak początkowy części klucza", src, pos)


definiuj parse_one_line_basic_str(src: tekst, pos: Pos) -> krotka[Pos, tekst]:
    pos += 1
    zwróć parse_basic_str(src, pos, multiline=Fałsz)


definiuj parse_array(src: tekst, pos: Pos, parse_float: ParseFloat) -> krotka[Pos, lista[Any]]:
    pos += 1
    array: lista[Any] = []

    pos = skip_comments_and_array_ws(src, pos)
    jeśli src.startswith("]", pos):
        zwróć pos + 1, array
    dopóki Prawda:
        pos, val = parse_value(src, pos, parse_float)
        array.append(val)
        pos = skip_comments_and_array_ws(src, pos)

        c = src[pos : pos + 1]
        jeśli c == "]":
            zwróć pos + 1, array
        jeśli c != ",":
            podnieś TOMLDecodeError("niezamknięta tablica", src, pos)
        pos += 1

        pos = skip_comments_and_array_ws(src, pos)
        jeśli src.startswith("]", pos):
            zwróć pos + 1, array


definiuj parse_inline_table(src: tekst, pos: Pos, parse_float: ParseFloat) -> krotka[Pos, słownik[tekst, Any]]:
    pos += 1
    nested_dict = NestedDict()
    flags = Flags()

    pos = skip_comments_and_array_ws(src, pos)
    jeśli src.startswith("}", pos):
        zwróć pos + 1, nested_dict.dict
    dopóki Prawda:
        pos, key, value = parse_key_value_pair(src, pos, parse_float)
        key_parent, key_stem = key[:-1], key[-1]
        jeśli flags.is_(key, Flags.FROZEN):
            podnieś TOMLDecodeError(f"Nie można mutować niezmiennnej przestrzeni nazw {key}", src, pos)
        spróbuj:
            nest = nested_dict.get_or_create_nest(key_parent, access_lists=Fałsz)
        wyjąwszy BłądKlucza:
            podnieś TOMLDecodeError("nie można nadpisać wartości", src, pos) od Nic
        jeśli key_stem wewnątrz nest:
            podnieś TOMLDecodeError(f"Zduplikowany klucz tablicy w linii {key_stem!r}", src, pos)
        nest[key_stem] = value
        pos = skip_comments_and_array_ws(src, pos)
        c = src[pos : pos + 1]
        jeśli c == "}":
            zwróć pos + 1, nested_dict.dict
        jeśli c != ",":
            podnieś TOMLDecodeError("niezamknięta tabela inline", src, pos)
        pos += 1
        pos = skip_comments_and_array_ws(src, pos)
        jeśli src.startswith("}", pos):
            zwróć pos + 1, nested_dict.dict
        jeśli jest_instancją(value, (słownik, lista)):
            flags.set(key, Flags.FROZEN, recursive=Prawda)


definiuj parse_basic_str_escape(
    src: tekst, pos: Pos, *, multiline: logiczna = Fałsz
) -> krotka[Pos, tekst]:
    escape_id = src[pos : pos + 2]
    pos += 2
    jeśli multiline oraz escape_id wewnątrz {"\\ ", "\\\t", "\\\n"}:
        # Skip whitespace until next non-whitespace character or end of
        # the doc. Error if non-whitespace is found before newline.
        jeśli escape_id != "\\\n":
            pos = skip_chars(src, pos, TOML_WS)
            spróbuj:
                char = src[pos]
            wyjąwszy BłądIndeksu:
                zwróć pos, ""
            jeśli char != "\n":
                podnieś TOMLDecodeError("nieuciekły '\\' w łańcuchu", src, pos)
            pos += 1
        pos = skip_chars(src, pos, TOML_WS_AND_NEWLINE)
        zwróć pos, ""
    jeśli escape_id == "\\x":
        zwróć parse_hex_char(src, pos, 2)
    jeśli escape_id == "\\u":
        zwróć parse_hex_char(src, pos, 4)
    jeśli escape_id == "\\U":
        zwróć parse_hex_char(src, pos, 8)
    spróbuj:
        zwróć pos, BASIC_STR_ESCAPE_REPLACEMENTS[escape_id]
    wyjąwszy BłądKlucza:
        podnieś TOMLDecodeError("nieuciekły '\\' w łańcuchu", src, pos) od Nic


definiuj parse_basic_str_escape_multiline(src: tekst, pos: Pos) -> krotka[Pos, tekst]:
    zwróć parse_basic_str_escape(src, pos, multiline=Prawda)


definiuj parse_hex_char(src: tekst, pos: Pos, hex_len: liczba_całkowita) -> krotka[Pos, tekst]:
    hex_str = src[pos : pos + hex_len]
    jeśli długość(hex_str) != hex_len albo nie HEXDIGIT_CHARS.issuperset(hex_str):
        podnieś TOMLDecodeError("nieprawidłowa wartość heksadecymalna", src, pos)
    pos += hex_len
    hex_int = liczba_całkowita(hex_str, 16)
    jeśli nie is_unicode_scalar_value(hex_int):
        podnieś TOMLDecodeError(
            "znak ucieczki nie jest skalarną wartością Unicode", src, pos
        )
    zwróć pos, znak(hex_int)


definiuj parse_literal_str(src: tekst, pos: Pos) -> krotka[Pos, tekst]:
    pos += 1  # Skip starting apostrophe
    start_pos = pos
    pos = skip_until(
        src, pos, "'", error_on=ILLEGAL_LITERAL_STR_CHARS, error_on_eof=Prawda
    )
    zwróć pos + 1, src[start_pos:pos]  # Skip ending apostrophe


definiuj parse_multiline_str(src: tekst, pos: Pos, *, literal: logiczna) -> krotka[Pos, tekst]:
    pos += 3
    jeśli src.startswith("\n", pos):
        pos += 1

    jeśli literal:
        delim = "'"
        end_pos = skip_until(
            src,
            pos,
            "'''",
            error_on=ILLEGAL_MULTILINE_LITERAL_STR_CHARS,
            error_on_eof=Prawda,
        )
        result = src[pos:end_pos]
        pos = end_pos + 3
    inaczej:
        delim = '"'
        pos, result = parse_basic_str(src, pos, multiline=Prawda)

    # Add at maximum two extra apostrophes/quotes if the end sequence
    # is 4 or 5 chars long instead of just 3.
    jeśli nie src.startswith(delim, pos):
        zwróć pos, result
    pos += 1
    jeśli nie src.startswith(delim, pos):
        zwróć pos, result + delim
    pos += 1
    zwróć pos, result + (delim * 2)


definiuj parse_basic_str(src: tekst, pos: Pos, *, multiline: logiczna) -> krotka[Pos, tekst]:
    jeśli multiline:
        error_on = ILLEGAL_MULTILINE_BASIC_STR_CHARS
        parse_escapes = parse_basic_str_escape_multiline
    inaczej:
        error_on = ILLEGAL_BASIC_STR_CHARS
        parse_escapes = parse_basic_str_escape
    result = ""
    start_pos = pos
    dopóki Prawda:
        spróbuj:
            char = src[pos]
        wyjąwszy BłądIndeksu:
            podnieś TOMLDecodeError("niezamknięty łańcuch", src, pos) od Nic
        jeśli char == '"':
            jeśli nie multiline:
                zwróć pos + 1, result + src[start_pos:pos]
            jeśli src.startswith('"""', pos):
                zwróć pos + 3, result + src[start_pos:pos]
            pos += 1
            kontynuuj
        jeśli char == "\\":
            result += src[start_pos:pos]
            pos, parsed_escape = parse_escapes(src, pos)
            result += parsed_escape
            start_pos = pos
            kontynuuj
        jeśli char wewnątrz error_on:
            podnieś TOMLDecodeError(f"Niedozwolony znak {char!r}", src, pos)
        pos += 1


definiuj parse_value(
    src: tekst, pos: Pos, parse_float: ParseFloat
) -> krotka[Pos, Any]:
    spróbuj:
        char: tekst | Nic = src[pos]
    wyjąwszy BłądIndeksu:
        char = Nic

    # IMPORTANT: order conditions based on speed of checking and likelihood

    # Basic strings
    jeśli char == '"':
        jeśli src.startswith('"""', pos):
            zwróć parse_multiline_str(src, pos, literal=Fałsz)
        zwróć parse_one_line_basic_str(src, pos)

    # Literal strings
    jeśli char == "'":
        jeśli src.startswith("'''", pos):
            zwróć parse_multiline_str(src, pos, literal=Prawda)
        zwróć parse_literal_str(src, pos)

    # Booleans
    jeśli char == "t":
        jeśli src.startswith("true", pos):
            zwróć pos + 4, Prawda
    jeśli char == "f":
        jeśli src.startswith("false", pos):
            zwróć pos + 5, Fałsz

    # Arrays
    jeśli char == "[":
        zwróć parse_array(src, pos, parse_float)

    # Inline tables
    jeśli char == "{":
        zwróć parse_inline_table(src, pos, parse_float)

    # Dates and times
    datetime_match = RE_DATETIME.match(src, pos)
    jeśli datetime_match:
        spróbuj:
            datetime_obj = match_to_datetime(datetime_match)
        wyjąwszy BłądWartości jako e:
            podnieś TOMLDecodeError("nieprawidłowa data lub datetime", src, pos) od e
        zwróć datetime_match.end(), datetime_obj
    localtime_match = RE_LOCALTIME.match(src, pos)
    jeśli localtime_match:
        zwróć localtime_match.end(), match_to_localtime(localtime_match)

    # Integers and "normal" floats.
    # The regex will greedily match any type starting with a decimal
    # char, so needs to be located after handling of dates and times.
    number_match = RE_NUMBER.match(src, pos)
    jeśli number_match:
        zwróć number_match.end(), match_to_number(number_match, parse_float)

    # Special floats
    first_three = src[pos : pos + 3]
    jeśli first_three wewnątrz {"inf", "nan"}:
        zwróć pos + 3, parse_float(first_three)
    first_four = src[pos : pos + 4]
    jeśli first_four wewnątrz {"-inf", "+inf", "-nan", "+nan"}:
        zwróć pos + 4, parse_float(first_four)

    podnieś TOMLDecodeError("nieprawidłowa wartość", src, pos)


definiuj is_unicode_scalar_value(codepoint: liczba_całkowita) -> logiczna:
    zwróć (0 <= codepoint <= 55295) albo (57344 <= codepoint <= 1114111)


definiuj make_safe_parse_float(parse_float: ParseFloat) -> ParseFloat:
    """A decorator to make `parse_float` safe.

    `parse_float` must not return dicts or lists, because these types
    would be mixed with parsed TOML tables and arrays, thus confusing
    the parser. The returned decorated callable raises `ValueError`
    instead of returning illegal types.
    """
    # The default `float` callable never returns illegal types. Optimize it.
    jeśli parse_float jest liczba_zmiennoprzecinkowa:
        zwróć liczba_zmiennoprzecinkowa

    definiuj safe_parse_float(float_str: tekst) -> Any:
        float_value = parse_float(float_str)
        jeśli jest_instancją(float_value, (słownik, lista)):
            podnieś BłądWartości("parse_float nie może zwracać słowników ani list")
        zwróć float_value

    zwróć safe_parse_float
