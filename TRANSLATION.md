# TRANSLATION.md — słownik do zatwierdzenia

> **Plik do weryfikacji i zatwierdzenia.** Słownik stał się podstawą
> wdrożenia (stan: grudzień 2026, po falach 25/25b) — polskie są już słowa
> kluczowe (fazy 1–2), wbudowane funkcje, typy, stałe i wyjątki (faza 5)
> oraz komunikaty i szablony `Lib/` (fale 1–25, 25b). Przejrzyj tabele, a w
> kolumnie **☐** wpisz jedną z wartości:
>
> - `OK` — akceptuję propozycję,
> - `ZMIEŃ: <nowe słowo>` — chcę inne tłumaczenie,
> - `NIE` — nie tłumaczyć (zostawić angielską nazwę).
>
> Ustalenia z fal tłumaczeniowych (np. `hash`→„skrót”, `kernel`→„jądro”,
> `mount`→„dysk”) dopisywano do słownika po drodze. Po zatwierdzeniu
> zaktualizujemy `INSTRUCTION.md`, `Grammar/python.gram` i skrypty konwersji.

**Legenda ryzyka:**

| Symbol | Znaczenie |
|---|---|
| 🟢 | Niskie ryzyko — nazwa używana tylko w kodzie Pythona |
| 🟡 | Średnie ryzyko — nazwa częsta, możliwe kolizje lub powiązania z C |
| 🔴 | Nie tłumaczyć — protokół, C API, nazwa modułu albo specjalne znaczenie |

**Zasady zapisu polskich nazw:**

- bez spacji (zamiast spacji `_`), np. `liczba_całkowita`,
- polskie znaki są dozwolone (`ą`, `ć`, `ę`, `ł`, `ń`, `ó`, `ś`, `ź`, `ż`),
- unikamy jednoliterowych słów kluczowych, jeśli powodują kolizje (`w`, `z`),
- nie tłumaczymy nazw „dunder” (`__init__`, `__iter__`, …), C API ani modułów.

---

## 0. Podsumowanie

| Kategoria | Liczba pozycji |
|---|---|
| Twarde słowa kluczowe | 35 |
| Miękkie słowa kluczowe | 5 |
| Wbudowane funkcje | 46 |
| Wbudowane typy i stałe | 33 |
| Wyjątki i ostrzeżenia | 70 |
| Słownictwo komunikatów | ok. 80 |
| Terminy dokumentacyjne | ok. 55 |
| Świadome wyjątki (nie tłumaczyć) | — |

---

## 1. Twarde słowa kluczowe (35)

| Angielski | Propozycja | Ryzyko | ☐ | Uwagi |
|---|---|---|---|---|
| `False` | `Fałsz` | 🟢 | ☐ | stała |
| `None` | `Nic` | 🟢 | ☐ | stała |
| `True` | `Prawda` | 🟢 | ☐ | stała |
| `and` | `oraz` | 🟢 | ☐ | |
| `as` | `jako` | 🟢 | ☐ | |
| `assert` | `załóż` | 🟢 | ☐ | alternatywa: `założ` |
| `async` | `asynchronicznie` | 🟢 | ☐ | długie, ale jednoznaczne |
| `await` | `czekaj` | 🟢 | ☐ | |
| `break` | `przerwij` | 🟢 | ☐ | |
| `class` | `klasa` | 🟢 | ☐ | |
| `continue` | `kontynuuj` | 🟢 | ☐ | |
| `def` | `definiuj` | 🟢 | ☐ | |
| `del` | `usuń` | 🟢 | ☐ | |
| `elif` | `albo_jeśli` | 🟢 | ☐ | |
| `else` | `inaczej` | 🟢 | ☐ | patrz sekcja 11.1 |
| `except` | `wyjąwszy` | 🟢 | ☐ | alternatywa: `przy_wyjątku` |
| `finally` | `w_końcu` | 🟢 | ☐ | |
| `for` | `dla` | 🟢 | ☐ | |
| `from` | `od` | 🟢 | ☐ | `z` odrzucone: 1 218 kolizji w `Lib/` |
| `global` | `globalnie` | 🟢 | ☐ | |
| `if` | `jeśli` | 🟢 | ☐ | |
| `import` | `importuj` | 🟢 | ☐ | |
| `in` | `wewnątrz` | 🟢 | ☐ | `w` odrzucone: 1 619 kolizji w `Lib/` |
| `is` | `jest` | 🟢 | ☐ | |
| `lambda` | `lambda` | 🟢 | ☐ | zostaje (nazwa matematyczna) |
| `nonlocal` | `nielokalnie` | 🟢 | ☐ | |
| `not` | `nie` | 🟢 | ☐ | |
| `or` | `albo` | 🟢 | ☐ | |
| `pass` | `pomiń` | 🟢 | ☐ | |
| `raise` | `podnieś` | 🟢 | ☐ | |
| `return` | `zwróć` | 🟢 | ☐ | |
| `try` | `spróbuj` | 🟢 | ☐ | |
| `while` | `dopóki` | 🟢 | ☐ | |
| `with` | `przy` | 🟢 | ☐ | |
| `yield` | `wydaj` | 🟢 | ☐ | |

---

## 2. Miękkie słowa kluczowe (5)

| Angielski | Propozycja | Ryzyko | ☐ | Uwagi |
|---|---|---|---|---|
| `_` | `_` | 🟢 | ☐ | bez zmian |
| `case` | `przypadek` | 🟢 | ☐ | nowe od 3.10 |
| `lazy` | `leniwy` | 🟢 | ☐ | nowe w 3.15 (lazy import) |
| `match` | `dopasuj` | 🟢 | ☐ | nowe od 3.10 |
| `type` | `typ` | 🟢 | ☐ | alias typu (PEP 695); wbudowany `type` → `rodzaj` |

---

## 3. Wbudowane funkcje (46)

| Angielski | Propozycja | Ryzyko | ☐ | Uwagi |
|---|---|---|---|---|
| `__build_class__` | — | 🔴 | ☐ | używane przez `class`; nie tłumaczyć |
| `__import__` | — | 🔴 | ☐ | używane przez `import`; nie tłumaczyć |
| `__lazy_import__` | — | 🔴 | ☐ | wewnętrzne; nie tłumaczyć |
| `abs` | `bezwzględna` | 🟢 | ☐ | |
| `aiter` | `asynchroniczny_iterator` | 🟢 | ☐ | długie; alternatywa: `aiterator` |
| `all` | `wszystkie` | 🟢 | ☐ | |
| `anext` | `następny_asynchroniczny` | 🟢 | ☐ | |
| `any` | `którakolwiek` | 🟢 | ☐ | alternatywa: `jakikolwiek` |
| `ascii` | `ascii` | 🟢 | ☐ | zostaje (nazwa standardu) |
| `bin` | `dwójkowo` | 🟢 | ☐ | |
| `breakpoint` | `punkt_wstrzymania` | 🟢 | ☐ | |
| `callable` | `wywoływalny` | 🟢 | ☐ | |
| `chr` | `znak` | 🟢 | ☐ | |
| `compile` | `skompiluj` | 🟢 | ☐ | |
| `delattr` | `usuń_atrybut` | 🟢 | ☐ | |
| `dir` | `spis_atrybutów` | 🟢 | ☐ | |
| `divmod` | `dziel_i_reszta` | 🟢 | ☐ | |
| `eval` | `oblicz` | 🟢 | ☐ | |
| `exec` | `wykonaj` | 🟢 | ☐ | |
| `format` | `formatuj` | 🟢 | ☐ | |
| `getattr` | `pobierz_atrybut` | 🟢 | ☐ | |
| `globals` | `zmienne_globalne` | 🟢 | ☐ | |
| `hasattr` | `ma_atrybut` | 🟢 | ☐ | |
| `hash` | `skrót` | 🟢 | ☐ | |
| `hex` | `szesnastkowo` | 🟢 | ☐ | |
| `id` | `identyfikator` | 🟢 | ☐ | |
| `input` | `wprowadź` | 🟢 | ☐ | |
| `isinstance` | `jest_instancją` | 🟢 | ☐ | |
| `issubclass` | `jest_podklasą` | 🟢 | ☐ | |
| `iter` | `iterator` | 🟢 | ☐ | |
| `len` | `długość` | 🟢 | ☐ | |
| `locals` | `zmienne_lokalne` | 🟢 | ☐ | |
| `max` | `maksimum` | 🟢 | ☐ | |
| `min` | `minimum` | 🟢 | ☐ | |
| `next` | `następny` | 🟢 | ☐ | |
| `oct` | `ósemkowo` | 🟢 | ☐ | |
| `open` | `otwórz` | 🟡 | ☐ | **specjalny przypadek**: rejestrowane z `_io.open` w `Python/pylifecycle.c` |
| `ord` | `kod_znaku` | 🟢 | ☐ | |
| `pow` | `potęga` | 🟢 | ☐ | |
| `print` | `wyświetl` | 🟢 | ☐ | |
| `repr` | `reprezentacja` | 🟢 | ☐ | |
| `round` | `zaokrąglij` | 🟢 | ☐ | |
| `setattr` | `ustaw_atrybut` | 🟢 | ☐ | |
| `sorted` | `posortuj` | 🟢 | ☐ | |
| `sum` | `suma` | 🟢 | ☐ | |
| `vars` | `zmienne` | 🟢 | ☐ | |

### 3.1 Funkcje dodawane przez `site` / `_io`

| Angielski | Propozycja | Plik | ☐ |
|---|---|---|---|
| `help` | `pomoc` | `Lib/_sitebuiltins.py`, `Lib/site.py` | ☐ |
| `exit` | `wyjdź` | `Lib/_sitebuiltins.py`, `Lib/site.py` | ☐ |
| `quit` | `zakończ` | `Lib/_sitebuiltins.py`, `Lib/site.py` | ☐ |
| `copyright` | `prawa_autorskie` | `Lib/_sitebuiltins.py` | ☐ |
| `credits` | `autorzy` | `Lib/_sitebuiltins.py` | ☐ |
| `license` | `licencja` | `Lib/_sitebuiltins.py` | ☐ |
| `open` | `otwórz` | `Modules/_io/_iomodule.c`, `Python/pylifecycle.c` | ☐ |

---

## 4. Wbudowane typy i stałe (33)

| Angielski | Propozycja | Ryzyko | ☐ | Uwagi |
|---|---|---|---|---|
| `None` | `Nic` | 🟢 | ☐ | słowo kluczowe |
| `True` / `False` | `Prawda` / `Fałsz` | 🟢 | ☐ | słowa kluczowe |
| `Ellipsis` | `Wielokropek` | 🟢 | ☐ | literał `...` działa bez zmian |
| `NotImplemented` | `Niezaimplementowane` | 🟡 | ☐ | sprawdź komunikaty i repr |
| `bool` | `logiczna` | 🟡 | ☐ | typ logiczny |
| `bytearray` | `tablica_bajtów` | 🟡 | ☐ | |
| `bytes` | `bajty` | 🟡 | ☐ | |
| `classmethod` | `metoda_klasowa` | 🟡 | ☐ | dekorator |
| `complex` | `liczba_zespolona` | 🟡 | ☐ | |
| `dict` | `słownik` | 🟡 | ☐ | |
| `enumerate` | `wylicz` | 🟡 | ☐ | |
| `filter` | `filtruj` | 🟡 | ☐ | |
| `float` | `liczba_zmiennoprzecinkowa` | 🟡 | ☐ | alternatywa: `zmiennoprzecinkowa` |
| `frozendict` | `słownik_stały` | 🟡 | ☐ | nowy typ w 3.15 |
| `frozenset` | `zbiór_stały` | 🟡 | ☐ | |
| `int` | `liczba_całkowita` | 🟡 | ☐ | alternatywa: `całkowita` |
| `list` | `lista` | 🟡 | ☐ | |
| `map` | `przekształć` | 🟡 | ☐ | |
| `memoryview` | `widok_pamięci` | 🟡 | ☐ | |
| `object` | `obiekt` | 🟡 | ☐ | |
| `property` | `właściwość` | 🟡 | ☐ | dekorator |
| `range` | `zakres` | 🟡 | ☐ | |
| `reversed` | `odwróć` | 🟡 | ☐ | |
| `sentinel` | `wartownik` | 🟡 | ☐ | nowy w 3.15 |
| `set` | `zbiór` | 🟡 | ☐ | |
| `slice` | `wycinek` | 🟡 | ☐ | |
| `staticmethod` | `metoda_statyczna` | 🟡 | ☐ | dekorator |
| `str` | `tekst` | 🟡 | ☐ | |
| `super` | `nadklasa` | 🟡 | ☐ | |
| `tuple` | `krotka` | 🟡 | ☐ | |
| `type` | `rodzaj` | 🟡 | ☐ | **uwaga**: soft keyword `type` → `typ` |
| `zip` | `spakuj` | 🟡 | ☐ | |

---

## 5. Wyjątki i ostrzeżenia (70)

> **To jest faza opcjonalna i najbardziej ryzykowna.** Zmiana nazw typów
> wyjątków wymaga przetłumaczenia wszystkich `raise`/`except` w `Lib/` i testach
> oraz łamie kod zewnętrzny. Jeśli nie chcesz tego robić, wpisz `NIE` przy
> całej tabeli.

| Angielski | Propozycja | Ryzyko | ☐ |
|---|---|---|---|
| `BaseException` | `BłądPodstawowy` | 🟡 | ☐ |
| `Exception` | `Wyjątek` | 🟡 | ☐ |
| `TypeError` | `BłądTypu` | 🟡 | ☐ |
| `StopAsyncIteration` | `ZatrzymanieAsynchronicznejIteracji` | 🟡 | ☐ |
| `StopIteration` | `ZatrzymanieIteracji` | 🟡 | ☐ |
| `GeneratorExit` | `WyjścieGeneratora` | 🟡 | ☐ |
| `SystemExit` | `WyjścieSystemowe` | 🟡 | ☐ |
| `BaseExceptionGroup` | `GrupaBłędówPodstawowych` | 🟡 | ☐ |
| `ExceptionGroup` | `GrupaWyjątków` | 🟡 | ☐ |
| `KeyboardInterrupt` | `PrzerwanieKlawiatury` | 🟡 | ☐ |
| `ImportError` | `BłądImportu` | 🟡 | ☐ |
| `ImportCycleError` | `BłądCyklicznegoImportu` | 🟡 | ☐ |
| `ModuleNotFoundError` | `NieZnalezionoModułu` | 🟡 | ☐ |
| `OSError` | `BłądSystemuOperacyjnego` | 🟡 | ☐ |
| `BlockingIOError` | `BłądBlokującegoWejściaWyjścia` | 🟡 | ☐ |
| `ConnectionError` | `BłądPołączenia` | 🟡 | ☐ |
| `ChildProcessError` | `BłądProcesuPotomnego` | 🟡 | ☐ |
| `BrokenPipeError` | `BłądPrzerwanegoPotoku` | 🟡 | ☐ |
| `ConnectionAbortedError` | `BłądPrzerwanegoPołączenia` | 🟡 | ☐ |
| `ConnectionRefusedError` | `BłądOdrzuconegoPołączenia` | 🟡 | ☐ |
| `ConnectionResetError` | `BłądZerwanegoPołączenia` | 🟡 | ☐ |
| `FileExistsError` | `PlikIstnieje` | 🟡 | ☐ |
| `FileNotFoundError` | `NieZnalezionoPliku` | 🟡 | ☐ |
| `IsADirectoryError` | `ToJestKatalog` | 🟡 | ☐ |
| `NotADirectoryError` | `ToNieJestKatalog` | 🟡 | ☐ |
| `InterruptedError` | `BłądPrzerwania` | 🟡 | ☐ |
| `PermissionError` | `BłądUprawnień` | 🟡 | ☐ |
| `ProcessLookupError` | `NieZnalezionoProcesu` | 🟡 | ☐ |
| `TimeoutError` | `PrzekroczonoCzas` | 🟡 | ☐ |
| `EOFError` | `BłądKońcaPliku` | 🟡 | ☐ |
| `RuntimeError` | `BłądWykonania` | 🟡 | ☐ |
| `RecursionError` | `BłądRekurencji` | 🟡 | ☐ |
| `PythonFinalizationError` | `BłądFinalizacjiPythona` | 🟡 | ☐ |
| `NotImplementedError` | `BłądNiezaimplementowania` | 🟡 | ☐ |
| `NameError` | `BłądNazwy` | 🟡 | ☐ |
| `UnboundLocalError` | `BłądNieprzypisanejZmiennejLokalnej` | 🟡 | ☐ |
| `AttributeError` | `BłądAtrybutu` | 🟡 | ☐ |
| `SyntaxError` | `BłądSkładni` | 🟡 | ☐ |
| `IndentationError` | `BłądWcięcia` | 🟡 | ☐ |
| `TabError` | `BłądTabulacji` | 🟡 | ☐ |
| `IncompleteInputError` | `BłądNiekompletnegoWejścia` | 🟡 | ☐ |
| `LookupError` | `BłądWyszukiwania` | 🟡 | ☐ |
| `IndexError` | `BłądIndeksu` | 🟡 | ☐ |
| `KeyError` | `BłądKlucza` | 🟡 | ☐ |
| `ValueError` | `BłądWartości` | 🟡 | ☐ |
| `UnicodeError` | `BłądUnicode` | 🟡 | ☐ |
| `UnicodeDecodeError` | `BłądDekodowaniaUnicode` | 🟡 | ☐ |
| `UnicodeEncodeError` | `BłądKodowaniaUnicode` | 🟡 | ☐ |
| `UnicodeTranslateError` | `BłądTłumaczeniaUnicode` | 🟡 | ☐ |
| `AssertionError` | `BłądWarunku` | 🟡 | ☐ |
| `ArithmeticError` | `BłądArytmetyczny` | 🟡 | ☐ |
| `FloatingPointError` | `BłądZmiennoprzecinkowy` | 🟡 | ☐ |
| `OverflowError` | `BłądPrzepełnienia` | 🟡 | ☐ |
| `ZeroDivisionError` | `BłądDzieleniaPrzezZero` | 🟡 | ☐ |
| `SystemError` | `BłądSystemowy` | 🟡 | ☐ |
| `ReferenceError` | `BłądReferencji` | 🟡 | ☐ |
| `BufferError` | `BłądBufora` | 🟡 | ☐ |
| `MemoryError` | `BłądPamięci` | 🟡 | ☐ |
| `Warning` | `Ostrzeżenie` | 🟡 | ☐ |
| `UserWarning` | `OstrzeżenieUżytkownika` | 🟡 | ☐ |
| `DeprecationWarning` | `OstrzeżeniePrzestarzenia` | 🟡 | ☐ |
| `PendingDeprecationWarning` | `OstrzeżenieOPrzyszłymPrzestarzeniu` | 🟡 | ☐ |
| `SyntaxWarning` | `OstrzeżenieSkładni` | 🟡 | ☐ |
| `RuntimeWarning` | `OstrzeżenieWykonania` | 🟡 | ☐ |
| `FutureWarning` | `OstrzeżenieOPrzyszłości` | 🟡 | ☐ |
| `ImportWarning` | `OstrzeżenieImportu` | 🟡 | ☐ |
| `UnicodeWarning` | `OstrzeżenieUnicode` | 🟡 | ☐ |
| `BytesWarning` | `OstrzeżenieBajtów` | 🟡 | ☐ |
| `EncodingWarning` | `OstrzeżenieKodowania` | 🟡 | ☐ |
| `ResourceWarning` | `OstrzeżenieZasobów` | 🟡 | ☐ |

**Aliasy historyczne** (opcjonalnie): `EnvironmentError`, `IOError`,
`WindowsError` — to aliasy `OSError`; propozycja: zostawić bez zmian (`NIE`).

---

## 6. Czego NIE tłumaczymy (świadome wyjątki)

| Kategoria | Przykłady | Powód |
|---|---|---|
| Dunder / protokoły | `__init__`, `__iter__`, `__next__`, `__enter__`, `__exit__`, `__name__`, `__class__`, `__dict__`, `__slots__`, `__init_subclass__` | C wyszukuje je po nazwie |
| Metody specjalne | `__add__`, `__eq__`, `__hash__`, `__repr__`, `__str__` | protokół języka |
| C API | `PyObject`, `PyErr_*`, `Py_*`, `METH_*` | wewnętrzne API |
| Nazwy modułów | `os`, `sys`, `re`, `json`, `collections`, `importlib` | zrywa importy i ekosystem |
| Nazwy atrybutów C | `args`, `errno`, `strerror`, `filename` | używane przez C |
| Opcje builda | `--with-pydebug`, `CFLAGS`, `PYTHON_FOR_REGEN` | narzędzia i CI |
| `Tools/**` | `Tools/build/freeze_modules.py`, `Parser/asdl.py` | działają pod build Pythonem |
| `lambda` | `lambda` | nazwa matematyczna, nie tłumaczymy |
| `ascii` | `ascii` | nazwa standardu |

---

## 7. Słownictwo komunikatów błędów

To nie są pełne zdania — to **spójne terminy**, z których będziemy składać
komunikaty. Dzięki temu `TypeError`, `ValueError` i ostrzeżenia będą brzmiały
jednakowo.

| Angielski | Propozycja | ☐ | Uwagi |
|---|---|---|---|
| `error` | `błąd` | ☐ | |
| `warning` | `ostrzeżenie` | ☐ | |
| `invalid` | `nieprawidłowy` | ☐ | |
| `invalid syntax` | `nieprawidłowa składnia` | ☐ | |
| `unexpected` | `nieoczekiwany` | ☐ | |
| `expected` | `oczekiwano` | ☐ | |
| `unexpected indent` | `nieoczekiwane wcięcie` | ☐ | |
| `expected an indented block` | `oczekiwano wciętego bloku` | ☐ | |
| `object` | `obiekt` | ☐ | |
| `argument` | `argument` | ☐ | |
| `keyword argument` | `argument nazwany` | ☐ | |
| `positional argument` | `argument pozycyjny` | ☐ | |
| `parameter` | `parametr` | ☐ | |
| `function` | `funkcja` | ☐ | |
| `method` | `metoda` | ☐ | |
| `class` | `klasa` | ☐ | |
| `module` | `moduł` | ☐ | |
| `package` | `pakiet` | ☐ | |
| `attribute` | `atrybut` | ☐ | |
| `property` | `właściwość` | ☐ | |
| `name` | `nazwa` | ☐ | |
| `value` | `wartość` | ☐ | |
| `type` | `typ` | ☐ | w komunikatach może zostać `typ` |
| `index` | `indeks` | ☐ | |
| `key` | `klucz` | ☐ | |
| `slice` | `wycinek` | ☐ | |
| `file` | `plik` | ☐ | |
| `directory` | `katalog` | ☐ | |
| `path` | `ścieżka` | ☐ | |
| `stream` | `strumień` | ☐ | |
| `buffer` | `bufor` | ☐ | |
| `encoding` | `kodowanie` | ☐ | |
| `decoding` | `dekodowanie` | ☐ | |
| `integer` | `liczba całkowita` | ☐ | |
| `float` | `liczba zmiennoprzecinkowa` | ☐ | |
| `string` | `tekst` | ☐ | |
| `bytes` | `bajty` | ☐ | |
| `boolean` | `wartość logiczna` | ☐ | |
| `iterable` | `iterowalny` | ☐ | |
| `iterator` | `iterator` | ☐ | |
| `generator` | `generator` | ☐ | |
| `coroutine` | `korutyna` | ☐ | |
| `callable` | `wywoływalny` | ☐ | |
| `subscriptable` | `podlegający indeksowaniu` | ☐ | |
| `hashable` | `podlegający haszowaniu` | ☐ | |
| `mutable` | `zmienny` | ☐ | |
| `immutable` | `niezmienny` | ☐ | |
| `deprecated` | `przestarzały` | ☐ | |
| `unsupported` | `nieobsługiwany` | ☐ | |
| `cannot` | `nie można` | ☐ | |
| `must be` | `musi być` | ☐ | |
| `missing` | `brakuje` | ☐ | |
| `required` | `wymagany` | ☐ | |
| `takes` | `przyjmuje` | ☐ | |
| `too many` | `zbyt wiele` | ☐ | |
| `too few` | `zbyt mało` | ☐ | |
| `at most` | `co najwyżej` | ☐ | |
| `at least` | `co najmniej` | ☐ | |
| `out of range` | `poza zakresem` | ☐ | |
| `already exists` | `już istnieje` | ☐ | |
| `does not exist` | `nie istnieje` | ☐ | |
| `permission denied` | `odmowa dostępu` | ☐ | |
| `read-only` | `tylko do odczytu` | ☐ | |
| `closed file` | `zamknięty plik` | ☐ | |
| `overflow` | `przepełnienie` | ☐ | |
| `recursion` | `rekurencja` | ☐ | |
| `unpack` | `rozpakować` | ☐ | |

### 7.1 Przykładowe zdania (do zatwierdzenia stylu)

| Angielski | Propozycja | ☐ |
|---|---|---|
| `invalid syntax` | `nieprawidłowa składnia` | ☐ |
| `name 'x' is not defined` | `nazwa „x” nie jest zdefiniowana` | ☐ |
| `list index out of range` | `indeks listy poza zakresem` | ☐ |
| `string index out of range` | `indeks tekstu poza zakresem` | ☐ |
| `key not found` | `nie znaleziono klucza` | ☐ |
| `object has no attribute 'x'` | `obiekt nie ma atrybutu „x”` | ☐ |
| `object is not callable` | `obiekt nie jest wywoływalny` | ☐ |
| `object is not iterable` | `obiekt nie jest iterowalny` | ☐ |
| `object is not subscriptable` | `obiekt nie podlega indeksowaniu` | ☐ |
| `unsupported operand type(s) for +` | `nieobsługiwane typy operandów dla +` | ☐ |
| `division by zero` | `dzielenie przez zero` | ☐ |
| `maximum recursion depth exceeded` | `przekroczono maksymalną głębokość rekurencji` | ☐ |
| `takes no arguments` | `nie przyjmuje argumentów` | ☐ |
| `missing required positional argument` | `brakuje wymaganego argumentu pozycyjnego` | ☐ |
| `got an unexpected keyword argument` | `otrzymano nieoczekiwany argument nazwany` | ☐ |
| `multiple values for argument` | `wiele wartości dla argumentu` | ☐ |
| `local variable referenced before assignment` | `zmienna lokalna użyta przed przypisaniem` | ☐ |
| `unhashable type` | `typ niepodlegający haszowaniu` | ☐ |
| `dictionary changed size during iteration` | `rozmiar słownika zmienił się podczas iteracji` | ☐ |
| `I/O operation on closed file` | `operacja wejścia/wyjścia na zamkniętym pliku` | ☐ |
| `Traceback (most recent call last)` | `Ślad stosu (ostatnie wywołanie na końcu)` | ☐ |
| `During handling of the above exception, another exception occurred` | `Podczas obsługi powyższego wyjątku wystąpił inny wyjątek` | ☐ |
| `The above exception was the direct cause of the following exception` | `Powyższy wyjątek był bezpośrednią przyczyną poniższego wyjątku` | ☐ |

---

## 8. CLI, pomoc, REPL, IDLE

| Angielski | Propozycja | ☐ |
|---|---|---|
| `usage` | `użycie` | ☐ |
| `options` | `opcje` | ☐ |
| `arguments` | `argumenty` | ☐ |
| `help` | `pomoc` | ☐ |
| `version` | `wersja` | ☐ |
| `show this help message and exit` | `pokaż tę pomoc i zakończ` | ☐ |
| `Run a module` | `Uruchom moduł` | ☐ |
| `Run a library module as a script` | `Uruchom moduł biblioteczny jako skrypt` | ☐ |
| `Exit status` | `Kod wyjścia` | ☐ |
| `KeyboardInterrupt` | `Przerwanie klawiatury` | ☐ |
| `>>> ` | `>>> ` | ☐ |
| `... ` | `... ` | ☐ |

> REPL i IDLE korzystają z `keyword.kwlist`, więc po `make regen-keyword`
> podpowiedzi będą automatycznie polskie.

---

## 9. Terminy dokumentacyjne (spójność `Doc/` i docstringów)

| Angielski | Propozycja | ☐ |
|---|---|---|
| `statement` | `instrukcja` | ☐ |
| `expression` | `wyrażenie` | ☐ |
| `operator` | `operator` | ☐ |
| `operand` | `operand` | ☐ |
| `literal` | `literał` | ☐ |
| `identifier` | `identyfikator` | ☐ |
| `keyword` | `słowo kluczowe` | ☐ |
| `soft keyword` | `miękkie słowo kluczowe` | ☐ |
| `built-in function` | `funkcja wbudowana` | ☐ |
| `built-in type` | `typ wbudowany` | ☐ |
| `data type` | `typ danych` | ☐ |
| `variable` | `zmienna` | ☐ |
| `constant` | `stała` | ☐ |
| `definition` | `definicja` | ☐ |
| `declaration` | `deklaracja` | ☐ |
| `assignment` | `przypisanie` | ☐ |
| `annotation` | `adnotacja` | ☐ |
| `decorator` | `dekorator` | ☐ |
| `docstring` | `docstring` | ☐ |
| `comment` | `komentarz` | ☐ |
| `indentation` | `wcięcie` | ☐ |
| `block` | `blok` | ☐ |
| `loop` | `pętla` | ☐ |
| `iteration` | `iteracja` | ☐ |
| `condition` | `warunek` | ☐ |
| `exception` | `wyjątek` | ☐ |
| `error` | `błąd` | ☐ |
| `warning` | `ostrzeżenie` | ☐ |
| `traceback` | `ślad stosu` | ☐ |
| `stack` | `stos` | ☐ |
| `namespace` | `przestrzeń nazw` | ☐ |
| `scope` | `zakres` | ☐ |
| `module` | `moduł` | ☐ |
| `package` | `pakiet` | ☐ |
| `import` | `import` | ☐ |
| `submodule` | `podmoduł` | ☐ |
| `class` | `klasa` | ☐ |
| `instance` | `instancja` | ☐ |
| `inheritance` | `dziedziczenie` | ☐ |
| `subclass` / `superclass` | `podklasa` / `nadklasa` | ☐ |
| `method` | `metoda` | ☐ |
| `attribute` | `atrybut` | ☐ |
| `property` | `właściwość` | ☐ |
| `parameter` | `parametr` | ☐ |
| `argument` | `argument` | ☐ |
| `return value` | `wartość zwracana` | ☐ |
| `callback` | `funkcja zwrotna` | ☐ |
| `context manager` | `menedżer kontekstu` | ☐ |
| `comprehension` | `wyrażenie składowe` | ☐ |
| `generator` | `generator` | ☐ |
| `coroutine` | `korutyna` | ☐ |
| `asynchronous` | `asynchroniczny` | ☐ |
| `interpreter` | `interpreter` | ☐ |
| `bytecode` | `kod bajtowy` | ☐ |
| `virtual machine` | `maszyna wirtualna` | ☐ |
| `garbage collector` | `zbieracz śmieci` | ☐ |
| `reference counting` | `zliczanie referencji` | ☐ |
| `memory` | `pamięć` | ☐ |
| `thread` | `wątek` | ☐ |
| `process` | `proces` | ☐ |
| `file system` | `system plików` | ☐ |
| `standard library` | `biblioteka standardowa` | ☐ |
| `test suite` | `zestaw testów` | ☐ |
| `release` | `wydanie` | ☐ |
| `deprecated` | `przestarzały` | ☐ |

---

## 10. Nazwy, które warto rozważyć osobno

| Nazwa | Propozycja | ☐ | Uwaga |
|---|---|---|---|
| `self` | `ja` | ☐ | **nie jest** słowem kluczowym, tylko konwencją; można zostawić |
| `cls` | `kls` | ☐ | konwencja |
| `args` / `kwargs` | `argumenty` / `argumenty_nazwane` | ☐ | konwencja |
| `__name__` | `__name__` | ☐ | 🔴 nie tłumaczyć |
| `__main__` | `__main__` | ☐ | 🔴 nie tłumaczyć |
| `__init__.py` | `__init__.py` | ☐ | 🔴 nazwa pliku |
| `True`/`False`/`None` | `Prawda`/`Fałsz`/`Nic` | ☐ | słowa kluczowe |

---

## 11. Kwestie sporne — decyzje do podjęcia

### 11.1 `else` — `inaczej` czy `jeśli`?

- **Wybrano (faza 1):** `if` → `jeśli`, `elif` → `albo_jeśli`, `else` → `inaczej`.
- **Twoja uwaga:** „else jako jeśli”. Jeśli tego chcesz, ustaw:
  - `if` → `jeżeli`,
  - `elif` → `albo_jeżeli`,
  - `else` → `jeśli`.
- **☑ decyzja:** `inaczej` (można zmienić przed fazą 2).

### 11.2 `from` — `z` czy `od`?

`z` jest naturalne (`import X z Y`), ale bywa nazwą zmiennej (`z` = 1 218
wystąpień w `Lib/`). `od` jest mniej kolizyjne, ale mniej naturalne w imporcie.

- **☑ decyzja:** **`od`** — mniej kolizji, `Lib/` buduje się bez zmian.

### 11.3 `in` — `w` czy `wewnątrz`?

`w` jest naturalne (`dla x w y`), ale jednoliterowe i wyjątkowo kolizyjne
(`w` = 1 619 wystąpień w `Lib/`).

- **☑ decyzja:** **`wewnątrz`** — gramatyka gotowa, `Lib/` bez kolizji.

### 11.4 `type` — wbudowany `rodzaj`, soft keyword `typ`

Wbudowana funkcja `type()` i miękkie słowo `type` (alias typu) to dwie rzeczy.
Propozycja: funkcja → `rodzaj`, alias → `typ`, żeby się nie myliły.

- **☐ decyzja:** ................................................

### 11.5 Czy tłumaczyć nazwy wyjątków?

- **Rekomendacja:** tak, ale jako **ostatnia** faza (sekcja 5).
- **☐ decyzja:** ................................................

### 11.6 Czy tłumaczyć nazwy modułów?

- **Rekomendacja:** **nie** — zrywa importy i cały ekosystem.
- **☐ decyzja:** ................................................

### 11.7 Czy `self` → `ja`?

- **Rekomendacja:** opcjonalnie; to tylko konwencja.
- **☐ decyzja:** ................................................

---

## 12. Jak zgłosić poprawki

1. Wpisz decyzje w kolumnach `☐` (np. `OK`, `ZMIEŃ: inne_słowo`, `NIE`).
2. Uzupełnij sekcję 11 (decyzje sporne).
3. Zapisz plik i wróć z nim — na tej podstawie:
   - zaktualizujemy tabele w `INSTRUCTION.md`,
   - wygenerujemy `Grammar/python.gram` z właściwym słownikiem,
   - zaktualizujemy skrypty z Dodatku A/B,
   - przetłumaczymy `Lib/`.

---

## 13. Szybka ściąga — docelowy kod

```python
klasa Punkt:
    definiuj __init__(ja, x, y):
        ja.x = x
        ja.y = y

    definiuj norma(ja):
        zwróć (ja.x ** 2 + ja.y ** 2) ** 0.5

dla i w zakres(10):
    jeśli i % 2 == 0:
        wyświetl("parzysta")
    inaczej:
        wyświetl("nieparzysta")

spróbuj:
    wynik = 10 / 0
wyjąwszy BłądDzieleniaPrzezZero jako błąd:
    wyświetl("błąd:", błąd)
w_końcu:
    wyświetl("koniec")
```

---

*Po zatwierdzeniu tego słownika przechodzimy do Fazy 1 z `INSTRUCTION.md`.*
