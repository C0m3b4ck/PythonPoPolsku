# INSTRUKCJA — pełna polonizacja CPython 3.15.3

> **Status:** **faza 1 wykonana** — gramatyka przyjmuje polskie *i* angielskie
> słowa kluczowe, interpreter buduje się i przechodzi testy dymne.
> Fazy 2–4 (tłumaczenie `Lib/`, usunięcie angielskich aliasów) — do zrobienia.
>
> **Repozytorium:** `PythonPoPolsku`
> **Źródła CPython:** `cpython-3.15.3/`
> **Wszystkie ścieżki w tym dokumencie są względne** — komendy budowania wykonuj
> wewnątrz `cpython-3.15.3/`.
>
> **Cel:** interpreter Pythona, w którym **składnia, wbudowane funkcje, komunikaty,
> pomoc, dokumentacja i testy są po polsku** — bez importowania żadnych bibliotek.

---

## 1. Najważniejsza decyzja: zamiana, nie aliasy

Docelowo język ma być **polski**, więc na końcu angielskie słowa kluczowe zostaną
**usunięte**, a nie tylko dodane obok polskich.

Jednak w trakcie prac potrzebujesz **etapu przejściowego z aliasami**, bo inaczej
zbudowanie interpretera jest niemożliwe: podczas budowania CPython sam siebie
uruchamia i wczytuje moduły rozruchowe (`importlib`, `os`, `site`, …). Jeśli
gramatyka zna wyłącznie polskie słowa, a `Lib/` jest jeszcze po angielsku, build
padnie na pierwszym `if` w `importlib/_bootstrap.py`.

Dlatego kolejność jest taka:

1. Gramatyka przyjmuje **oba** zestawy słów (`if` **i** `jeśli`).
2. Budujesz działający interpreter.
3. Tłumaczysz całą bibliotekę standardową.
4. **Usuwasz** angielskie warianty z gramatyki.
5. Rebuild + testy.

To pozwala mieć działający build na każdym etapie i uniknąć „jajka i kury”.

---

## 2. Zakres i świadome wyjątki

Po polsku mają być:

- słowa kluczowe składni (twarde i miękkie),
- wbudowane funkcje, typy i stałe,
- komunikaty błędów i ostrzeżeń,
- treść `raise`/`assert` w bibliotece standardowej,
- `--help`, komunikaty CLI, REPL, IDLE, `argparse`, `pydoc`,
- docstringi, dokumentacja `Doc/`, testy.

**Nie tłumaczymy** (bo to nie tekst dla użytkownika, tylko protokół interpretera):

- nazw „dunder” i protokołów: `__init__`, `__iter__`, `__name__`, `__class__`, …
- nazw C API: `PyObject`, `PyErr_*`, typów C,
- nazw modułów (`os`, `sys`, …) — chyba że świadomie zdecydujesz się na osobną,
  bardzo ryzykowną fazę,
- nazw opcji `./configure` i zmiennych `Makefile`,
- zawartości `Tools/**`, `Parser/asdl*.py`, `Tools/build/**` — te skrypty muszą
  działać pod **systemowym, angielskim** Pythonem (`PYTHON_FOR_REGEN`).

---

## 3. Zasady pracy

1. Pracuj na gałęzi: `git switch -c polonizacja`.
2. Commituj **osobno** zmiany źródeł i pliki generowane (np. `Grammar/python.gram`
   osobno, `Parser/parser.c` osobno). Diff `parser.c` będzie ogromny — to normalne.
3. **Nigdy nie edytuj ręcznie** plików z sekcji 8. Generuj je komendami.
4. Zachowaj kodowanie **UTF-8**; polskie znaki są w pełni dozwolone (PEP 3131,
   składnia źródła = UTF-8 od Pythona 3).
5. Po każdej fazie: `make -j"$(nproc)"` i test dymny.
6. Utrzymuj `PYTHON_FOR_REGEN=python3` (systemowy Python). Nie wskazuj na `./python`.
7. Pracę rób **etapami** — nie usuwaj angielskich aliasów, dopóki `Lib/` nie jest
   w całości przetłumaczone.

---

## 4. Słownik słów kluczowych (propozycja do zatwierdzenia)

### 4.1 Twarde słowa kluczowe (35)

| Angielski | Polski | Uwagi |
|---|---|---|
| `False` | `Fałsz` | stała |
| `None` | `Nic` | stała |
| `True` | `Prawda` | stała |
| `and` | `oraz` | |
| `as` | `jako` | |
| `assert` | `zapewnij` | albo `założ` |
| `async` | `asynchronicznie` | długie, ale jednoznaczne |
| `await` | `czekaj` | |
| `break` | `przerwij` | |
| `class` | `klasa` | |
| `continue` | `kontynuuj` | |
| `def` | `definiuj` | |
| `del` | `usuń` | |
| `elif` | `albo_jeśli` | podkreślenie zamiast spacji |
| `else` | `inaczej` | patrz uwaga niżej |
| `except` | `wyjąwszy` | albo `przy_wyjątku` |
| `finally` | `w_końcu` | |
| `for` | `dla` | |
| `from` | `od` | 🟡 | kolizja: `z` występuje 1 218× jako nazwa w `Lib/`; patrz 9.3 |
| `global` | `globalnie` | |
| `if` | `jeśli` | |
| `import` | `importuj` | |
| `in` | `wewnątrz` | 🟡 | kolizja: `w` występuje 1 619× jako nazwa w `Lib/`; patrz 9.3 |
| `is` | `jest` | |
| `lambda` | `lambda` | zostaje (nazwa matematyczna) |
| `nonlocal` | `nielokalna` | |
| `not` | `nie` | |
| `or` | `albo` | |
| `pass` | `pomiń` | |
| `raise` | `podnieś` | |
| `return` | `zwróć` | |
| `try` | `spróbuj` | |
| `while` | `dopóki` | |
| `with` | `przy` | |
| `yield` | `wydaj` | |

### 4.2 Miękkie słowa kluczowe (5)

| Angielski | Polski | Uwagi |
|---|---|---|
| `_` | `_` | bez zmian |
| `case` | `przypadek` | nowe od 3.10 |
| `lazy` | `leniwy` | nowe w 3.15 (lazy import) |
| `match` | `dopasuj` | nowe od 3.10 |
| `type` | `typ` | alias typu (PEP 695) |

> **Uwaga do Twojego przykładu „else → jeśli”:** po polsku `jeśli` to `if`.
> `else` to `inaczej`. Jeśli naprawdę chcesz `else` → `jeśli`, to ustaw
> `if` → `jeżeli`, `elif` → `albo_jeżeli`, a `else` → `jeśli`. Tabela powyżej
> jest spójną propozycją — możesz ją dowolnie zmienić, byle konsekwentnie
> w całym pliku `Grammar/python.gram`.

Przykład docelowej składni:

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
```

`ja` zamiast `self` to tylko konwencja (nie słowo kluczowe) — opcjonalnie.

---

## 5. Wbudowane funkcje i typy — słownik roboczy

Wszystkie nazwy są w `Python/bltinmodule.c` (tabela `builtin_methods[]`,
makra `BUILTIN_*_METHODDEF` oraz `SETBUILTIN(...)`). Pełna lista to ~50 funkcji
i ~30 typów/stałych. Propozycja dla najczęstszych:

| Angielski | Polski |
|---|---|
| `print` | `wyświetl` |
| `len` | `długość` |
| `input` | `wprowadź` |
| `open` | `otwórz` |
| `range` | `zakres` |
| `enumerate` | `wylicz` |
| `zip` | `spakuj` |
| `map` | `przekształć` |
| `filter` | `filtruj` |
| `sum` | `suma` |
| `min` / `max` | `minimum` / `maksimum` |
| `abs` | `bezwzględna` |
| `all` / `any` | `wszystkie` / `którakolwiek` |
| `sorted` | `posortuj` |
| `reversed` | `odwróć` |
| `iter` / `next` | `iterator` / `następny` |
| `repr` | `reprezentacja` |
| `str` / `int` / `float` / `bool` | `tekst` / `liczba_całkowita` / `liczba_zmiennoprzecinkowa` / `logiczna` |
| `list` / `dict` / `set` / `tuple` | `lista` / `słownik` / `zbiór` / `krotka` |
| `bytes` / `bytearray` | `bajty` / `tablica_bajtów` |
| `object` / `type` | `obiekt` / `rodzaj` |
| `None` / `True` / `False` | `Nic` / `Prawda` / `Fałsz` (słowa kluczowe, nie wbudowane) |

**Nie zmieniaj** `__build_class__`, `__import__`, `__debug__`, `NotImplemented`,
`Ellipsis` bez analizy kodu C — compiler/CEval szukają ich po nazwie
(`Python/ceval.c`, `Python/symtable.c`, `Objects/object.c`).

Nazwy wyjątków (`ValueError`, …) są w `Objects/exceptions.c` (68 definicji) —
to osobna, opcjonalna faza 7.

---

## 6. Fazy wdrożenia

### Faza 0 — przygotowanie (0,5 dnia)

```bash
cd cpython-3.15.3
git switch -c polonizacja
./configure                 # ewentualnie: --with-pydebug (wolniejszy)
make -j"$(nproc)"
./python -m test -j0 -x test_gdb   # baseline: zapisz wynik
```

Zapisz listę znanych błędów baseline, żeby odróżnić je od regresji.

**Kryterium:** czysty build i znany stan testów.

---

### Faza 1 — gramatyka z aliasami (2–3 dni)

**Pliki:**

- `Grammar/python.gram` — jedyne źródło prawdy; ~266 wystąpień literałów
  słów kluczowych (w tym miękkie w cudzysłowach: `"match"`, `"case"`, `"type"`,
  `"lazy"`, `"_"`).
- `Parser/parser.c` — **generowany**, nie edytuj.
- `Lib/keyword.py` — **generowany**, nie edytuj.

**Kroki:**

1. Dla każdego twardego słowa zamień literał na alternatywę, np.:

   ```
   'if'     ->  ('if' | 'jeśli')
   'else'   ->  ('else' | 'inaczej')
   'not'    ->  ('not' | 'nie')
   ```

   Uważaj na złożenia: `'not' 'in'` zamień **osobno** na
   `('not'|'nie') ('in'|'w')` — nie na jeden literał.

2. Miękkie słowa (w cudzysłowach) zamień analogicznie, np.
   `&"type"` → `&("type" | "typ")`, `"lazy"` → `("lazy" | "leniwy")`.
   Grupuj w nawiasach, jeśli występują w lookahead `&(...)`.

3. Wygeneruj pliki:

   ```bash
   make regen-pegen     # Grammar/python.gram + Grammar/Tokens -> Parser/parser.c
   make regen-keyword   # -> Lib/keyword.py
   ```

4. Build i test dymny (angielski wciąż działa):

   ```bash
   make -j"$(nproc)"
   ./python -m test test_grammar test_keyword test_syntax test_tokenize
   ./python -c "jeśli Prawda: print('OK')"
   ```

**Kryterium:** oba języki działają; `keyword.kwlist` zawiera oba zestawy.

**Uwaga:** `Grammar/Tokens` **nie wymaga zmian** przy tłumaczeniu słów
kluczowych. Tokenizer nie klasyfikuje słów kluczowych — robi to tabela
w `Parser/parser.c` (`reserved_keywords[]`, `soft_keywords[]`).

---

### Faza 2 — moduły rozruchowe (3–5 dni)

To moduły, które interpreter parsuje **podczas budowania** (zamrażane do C),
oraz skrypty uruchamiane przez nowy interpreter:

```
Lib/importlib/_bootstrap.py
Lib/importlib/_bootstrap_external.py
Lib/zipimport.py
Lib/abc.py
Lib/codecs.py
Lib/io.py
Lib/_collections_abc.py
Lib/_sitebuiltins.py
Lib/genericpath.py
Lib/ntpath.py
Lib/posixpath.py
Lib/os.py
Lib/site.py
Lib/stat.py
Lib/linecache.py
Lib/importlib/util.py
Lib/importlib/machinery.py
Lib/runpy.py
Lib/__hello__.py
Lib/__phello__/__init__.py
Lib/__phello__/ham/__init__.py
Lib/__phello__/ham/eggs.py
Lib/__phello__/spam.py
Tools/freeze/flag.py
Modules/getpath.py
Programs/_freeze_module.py
```

**Kroki:**

1. Użyj skryptu z Dodatku A na plikach z listy.
2. Ręcznie popraw **kod w napisach** (`exec`, `eval`, `compile`, szablony
   `textwrap.dedent`) — skrypt nie tknie napisów.
3. `Modules/getpath.py` i `Programs/_freeze_module.py` przetłumacz ręcznie
   (są małe i krytyczne dla builda).
4. Build od zera:

   ```bash
   make regen-frozen
   make -j"$(nproc)"
   ./python -c "import importlib, os, site, abc, io; print('rozruch OK')"
   ```

**Kryterium:** czysty build od zera i start `./python` z przetłumaczonymi
modułami rozruchowymi (nadal z aliasami).

---

### Faza 3 — cała biblioteka standardowa (2–6 tygodni)

**Zakres:** `Lib/**/*.py` — **2 062 pliki** (1 840 używa `if`/`def`/`class`).
Bez tej fazy nie da się usunąć angielskich aliasów.

**Kroki:**

1. **Najpierw wykryj kolizje** (Dodatek B): polskie słowa, które już występują
   jako nazwy zmiennych (`w`, `z`, `nie`, `dla`, `jako`, `jest`, `przy`,
   `globalnie`, …). Zmień je przed tłumaczeniem, inaczej po zmianie gramatyki
   staną się błędem składni.
2. Uruchom konwerter (Dodatek A) na `Lib/**/*.py`.
   **Pomiń:** `Lib/test/**` (osobna faza), `Lib/pydoc_data/**` (generowane),
   `Lib/idlelib/idle_test/**`.
3. Ręcznie przetłumacz **kod w napisach**:

   ```bash
   grep -rn --include='*.py' -E '\b(exec|eval|compile)\(' Lib \
     | grep -v '/test/'
   ```

   To m.in. `Lib/dataclasses.py`, `Lib/collections/__init__.py`,
   `Lib/enum.py`, `Lib/pkgutil.py`, `Lib/pdb.py`, `Lib/doctest.py`,
   `Lib/xml/etree/*`. Te miejsca generują kod Pythona w stringach i muszą
   używać polskich słów kluczowych.
4. Przetłumacz `raise ...Error("komunikat")`, docstringi i komentarze.
   Komunikaty są widoczne w tracebackach — to część „wszystko po polsku”.
5. Sprawdź, czy nie zostały angielskie słowa kluczowe (Dodatek C).
6. Build + test dymny:

   ```bash
   make -j"$(nproc)"
   ./python -m test test_importlib test_os test_site test_abc test_io
   ```

**Kryterium:** `Lib/` nie zawiera angielskich słów kluczowych w kodzie
(poza świadomymi wyjątkami), a interpreter startuje.

---

### Faza 4 — usunięcie angielskich aliasów (1 dzień + build)

**Pliki:** `Grammar/python.gram`, generowane `Parser/parser.c`, `Lib/keyword.py`.

**Kroki:**

1. W `Grammar/python.gram` usuń angielskie warianty, zostawiając tylko polskie,
   np. `('if' | 'jeśli')` → `'jeśli'`.
2. `make regen-pegen regen-keyword`
3. `make regen-frozen` (nagłówki `Python/frozen_modules/*.h` zawierają źródła!)
4. Czysty rebuild:

   ```bash
   make clean && make -j"$(nproc)"
   ```

5. Test dymny:

   ```bash
   ./python -c "jeśli Prawda: print('OK')"
   ./python -c "dla i w zakres(3): print(i)"
   ```

**Kryterium:** angielskie słowa kluczowe dają `SyntaxError`, polskie działają,
interpreter startuje bez `Lib/` po angielsku.

---

### Faza 5 — wbudowane funkcje, typy, stałe (1–2 tygodnie)

**Pliki:**

- `Python/bltinmodule.c` — `builtin_methods[]`, `BUILTIN_*_METHODDEF`,
  `SETBUILTIN(...)`.
- `Python/clinic/bltinmodule.c.h` — generowany (`make clinic`), jeśli zmieniasz
  sygnatury/docstringi.
- Cała przetłumaczona `Lib/` — wywołania `print`, `len`, `range`, typów itd.

**Kroki:**

1. Zmień nazwy w tabeli i w `SETBUILTIN`. Funkcje C zostaw bez zmian.
2. `make clinic` (jeśli dotyczy), potem `make regen-global-objects`.
3. Popraw wywołania w `Lib/` (możesz użyć skryptu analogicznego do Dodatku A,
   ale dla nazw wbudowanych — **uwaga na napisy i atrybuty**).
4. Zaktualizuj `Lib/keyword.py`? Nie — to słowa kluczowe, nie wbudowane.
5. Build i test:

   ```bash
   ./python -c "wyświetl(długość([1,2,3]))"
   ```

**Kryterium:** polskie nazwy działają, a angielskie (jeśli je usunąłeś) nie.

> **Rekomendacja:** w tej fazie warto **najpierw dodać aliasy** polskich nazw
> obok angielskich, przetłumaczyć `Lib/`, a dopiero potem usunąć angielskie.
> Inaczej `Lib/` przestanie się uruchamiać w trakcie migracji.

---

### Faza 6 — komunikaty błędów i ostrzeżeń (4–8 tygodni)

CPython **nie ma** warstwy i18n w C. Skala:

- **4 719** wywołań `PyErr_SetString` / `PyErr_Format` w `Objects/`, `Python/`,
  `Modules/`, `Parser/`.
- **5 639** miejsc `raise ...Error` w `Lib/` (tłumaczone w fazie 3).

**Priorytet:**

1. Błędy składni: `Parser/pegen_errors.c`, `Parser/action_helpers.c`,
   `Parser/pegen.c`, `Python/compile.c`, `Python/symtable.c`,
   `Python/ast_preprocess.c`, `Python/future.c`.
2. Typowe błędy runtime: `Objects/exceptions.c`, `Objects/object.c`,
   `Python/errors.c`, `Objects/typeobject.c`, `Python/ceval.c`.
3. Moduły: `Modules/**` — etapami, według użycia.

**Zasady tłumaczenia:**

- Zachowaj **specyfikatory formatu** (`%s`, `%d`, `%zd`, `%R`, `%S`, `%U`,
  `%T`, `%A`, `%p`, `%%`) — ich liczba i kolejność muszą się zgadzać.
- Napisz checker porównujący zbiór specyfikatorów przed/po.
- Uważaj na liczby mnogie (język polski ma inne formy niż angielski).
- Komunikaty systemowe (`os.strerror`) pochodzą z libc i są już lokalizowane
  przez system — nie ruszaj.

**Kryterium:** `./python -c "1/0"`, `./python -c "if"`, `./python nie_ma.py`
dają polskie komunikaty.

---

### Faza 7 — testy (2–4 tygodnie)

**Pliki:** `Lib/test/**` (część `Lib/`, ale pominięta w fazie 3).

**Kroki:**

1. Przetłumacz słowa kluczowe (Dodatek A) w `Lib/test/**/*.py`.
2. Popraw testy oczekujące konkretnych angielskich komunikatów:
   `test_exceptions.py`, `test_syntax.py`, `test_grammar.py`,
   `test_keyword.py` (twarde `'True'`, `'async'`, `'await'`),
   `test_tokenize.py`, `test_unparse.py`, `test_pydoc`, `test_argparse`.
3. Testy generujące kod w stringach (`compile`, `exec`, `doctest`) wymagają
   ręcznej analizy.
4. Uruchamiaj:

   ```bash
   ./python -m test -j0
   ```

**Kryterium:** pełny zestaw testów przechodzi (lub udokumentowana lista
znanych, świadomych niepowodzeń).

---

### Faza 8 — dokumentacja, pomoc, IDLE, CLI (4–8 tygodni)

**Pliki:**

- `Doc/**/*.rst` — **557 plików** + obrazy i przykłady.
- `Lib/pydoc_data/topics.py`, `Lib/pydoc_data/module_docs.py` — **generowane**
  z `Doc/` przez `Doc/Makefile` (Sphinx); nie edytuj ręcznie.
- `Lib/idlelib/**` — menu, dialogi, podpowiedzi.
- `Lib/argparse.py` — teksty pomocy.
- `Modules/main.c` — `usage`, `--help`, `--version`.
- `Python/initconfig.c` — opisy opcji.
- `Misc/python.man` / strony man (jeśli utrzymujesz).
- `Lib/this.py` — „Zen of Python” (utwór w ROT13; edytuj ostrożnie).
- Docstringi w `Lib/` — tłumaczone w fazie 3, ale warto je przejrzeć.

**Kroki:**

1. Przetłumacz `Doc/`, zbuduj dokumentację, wygeneruj `pydoc_data`.
2. Przetłumacz teksty CLI i `argparse`.
3. Przetłumacz IDLE (łącznie z `help.html`, generowanym z `Doc/`).

**Kryterium:** `./python --help`, `help(...)`, `pydoc` i IDLE są po polsku.

---

### Faza 9 — wydanie i CI (1 tydzień)

1. Uruchom pełne testy i build od zera na czystym klonie.
2. Dodaj do CI krok sprawdzający brak angielskich słów kluczowych w `Lib/`.
3. Zaktualizuj `README.md`: jasno napisz, że to **niezgodny z ekosystemem**
   fork języka (pakiety z PyPI używające angielskiej składni nie zadziałają).
4. Oznacz wersję, np. `3.15.3-pl.1`.
5. Sprawdź `make clinic`, `make regen-all` — czy drzewo jest czyste
   (`git diff --exit-code` po regeneracji).

---

## 7. Kolejność zależności (skrót)

```
Faza 1 (aliasy)
   └─> build działa
        └─> Faza 2 (bootstrap)
             └─> Faza 3 (całe Lib)
                  └─> Faza 4 (usunięcie aliasów, rebuild)
                       ├─> Faza 5 (wbudowane)
                       ├─> Faza 6 (komunikaty)
                       ├─> Faza 7 (testy)
                       └─> Faza 8 (docs/CLI/IDLE)
                            └─> Faza 9 (wydanie)
```

Fazy 5–8 mogą częściowo iść równolegle, ale **faza 4 musi być po 3**.

---

## 8. Pliki generowane — nie edytuj ręcznie

| Plik | Generuje | Komenda |
|---|---|---|
| `Parser/parser.c` | z `Grammar/python.gram` + `Grammar/Tokens` | `make regen-pegen` |
| `Lib/keyword.py` | z gramatyki | `make regen-keyword` |
| `Parser/token.c` | z `Grammar/Tokens` | `make regen-token` |
| `Lib/token.py` | z `Grammar/Tokens` | `make regen-token` |
| `Include/internal/pycore_token.h` | z `Grammar/Tokens` | `make regen-token` |
| `Doc/library/token-list.inc` | z `Grammar/Tokens` | `make regen-token` |
| `Python/frozen_modules/*.h` | ze źródeł `.py` | `make regen-frozen` (lub build) |
| `Python/clinic/*.h` | z `Python/*.c` (Argument Clinic) | `make clinic` |
| `Python/Python-ast.c`, `Include/internal/pycore_ast*.h` | z `Parser/Python.asdl` | `make regen-ast` |
| `Lib/pydoc_data/topics.py`, `module_docs.py` | z `Doc/` | build dokumentacji |

Zasada: **zmieniasz źródło → regenerujesz → commit źródła i wynik razem.**

---

## 9. Ryzyka i pułapki

### 9.1 Ekosystem

Polski-only Python **nie uruchomi** pakietów z PyPI ani większości istniejącego
kodu. To fundamentalna konsekwencja „wszystko po polsku”. Jeśli to nie jest
celem, wróć do wariantu z aliasami (sekcja 1).

### 9.2 Kod generowany w stringach

Najczęstsze źródło awarii po mechanicznej zamianie słów: `exec("def ...")`,
`compile("if ...")`, szablony `namedtuple`, `dataclasses`, `doctest`.
Szukaj:

```bash
grep -rn --include='*.py' -E '\b(exec|eval|compile)\(' Lib | grep -v '/test/'
```

### 9.3 Kolizje nazw

Po polonizacji `w`, `z`, `nie`, `dla`, `jako`, `jest`, `przy`, `albo`, `oraz`
stają się słowami kluczowymi. Przed zmianą gramatyki **przemianuj istniejące
zmienne o tych nazwach** (Dodatek B). Szczególnie ryzykowne: `w` i `z`.

### 9.4 Miękkie słowa kluczowe

`match`, `case`, `type`, `lazy`, `_` są kontekstowe. **Nie zamieniaj ich
globalnie** — `type(x)` to wywołanie, a `type X = int` to alias.
Wymagają ręcznej analizy w gramatyce i w kodzie.

### 9.5 Nazwy protokołów

Nie tłumacz `__init__`, `__iter__`, `__enter__`, `__name__` itd. Są wyszukiwane
przez C po nazwie. To samo dotyczy `__build_class__`, `__debug__`, `__import__`.

### 9.6 Formatowanie komunikatów

Tłumacząc `PyErr_Format`, nie zgub `%s`/`%R`/`%zd` itd. — to błędy pamięci
i wyjątki w C.

### 9.7 Windows / macOS

`PCbuild/**` i skrypty pakowania uruchamiają się pod build Pythonem (angielskim),
więc zwykle nie wymagają zmian. Nie tłumacz `Tools/build/**`.

### 9.8 Wydajność prac

Realny czas pełnej polonizacji (składnia + Lib + komunikaty + docs + testy)
to **kilka miesięcy** pracy, nie weekend. Planuj etapy i nie usuwaj aliasów
zbyt wcześnie.

---

## 10. Definicja ukończenia (checklist)

> **Stan (grudzień 2026, po falach 25/25b + faza 3):** gotowe — polska składnia
> (fazy 1–2), polskie wbudowane funkcje/typy/wyjątki (faza 5), komunikaty
> i szablony `Lib/` (fale 1–25, 25b), słowa kluczowe w ciele `Lib/` (faza 3),
> przebudowa modułów frozen, testy `narzedzia/` (268 asercji) i przykłady
> `przyklady/`. Do zrobienia — usunięcie angielskich aliasów (faza 4),
> komunikaty poziomu C (faza C), `Doc/`/IDLE/CLI oraz tłumaczenie `Lib/test`.

- [ ] `Grammar/python.gram` zawiera wyłącznie polskie słowa kluczowe. *(faza 4)*
- [ ] `make regen-pegen regen-keyword` nie zostawia diffu.
- [x] `./python -c "jeśli Prawda: wyświetl('OK')"` działa.
- [ ] `./python -c "if True: print('x')"` daje `SyntaxError`. *(faza 4)*
- [x] `Lib/**/*.py` nie zawiera angielskich słów kluczowych (poza wyjątkami). *(faza 3 — checker `narzedzia/checker_slowa.py` = 0)*
- [ ] `Programs/_freeze_module.py`, `Modules/getpath.py` po polsku. *(świadome
      wyjątki — pliki rozruchowe i `Lib/keyword.py` zostają po angielsku)*
- [x] `make regen-frozen` + czysty rebuild działa.
- [ ] Pełny `./python -m test -j0` przechodzi. *(osiągalne dopiero po
      przetłumaczeniu `Lib/test` — on używa angielskich wbudowanych, więc 281
      modułów kończy się błędem `BłądNazwy`; weryfikacją są testy `narzedzia/`
      i audyty — patrz README)*
- [x] Wbudowane funkcje i typy mają polskie nazwy.
- [ ] Komunikaty błędów są po polsku. *(częściowo — fale 1–25/25b w `Lib/`;
      faza C + fala 26 do zrobienia)*
- [ ] `./python --help`, `pydoc`, IDLE, `argparse` po polsku.
- [ ] `Doc/` po polsku, `Lib/pydoc_data` przegenerowane.
- [x] `README.md` ostrzega o braku zgodności z ekosystemem. *(sekcja „⚠️ Ważne” w
      `README.md` i `README_EN.md`)*
- [ ] Brak niezacommitowanych plików generowanych.

---

## 11. Ocena po fazie 1 — czego nie da się lub nie należy tłumaczyć

Faza 1 pokazała, że **słowa kluczowe da się spolonizować bez przeszkód** (238
literałów, build przechodzi, testy `test_grammar` i `test_keyword` zielone).
Ograniczenia pojawiają się gdzie indziej i dzielą się na cztery grupy.

| Grupa | Przykłady | Czy da się? | Dlaczego |
|---|---|---|---|
| **A. Kontrakt zewnętrzny** | `__init__`, `__name__`, `__main__`, `__debug__`, `__future__`, `tp_*`, `PyObject`, `sys.path`, `sys.argv`, `PYTHONPATH`, `.py`, `-c`, `-m` | **Nie** (bez zepsucia świata) | To nie tekst dla użytkownika, tylko protokół: C porównuje te napisy literalnie, a narzędzia zewnętrzne (pip, setuptools, edytory, debugery, OS) oczekują dokładnie tych wartości. |
| **B. Bootstrap** | `Tools/peg_generator/**`, `PYTHON_FOR_REGEN`, `Programs/_freeze_module.py`, `Modules/getpath.py`, `Lib/keyword.py`, `Parser/parser.c` | **Nie teraz** | Generator parsera i moduły zamrażane uruchamiają się *hostowym* Pythonem albo w trakcie budowy. Muszą zostać po angielsku do momentu, gdy polski interpreter będzie samodzielny; pliki generowane odtwarzamy komendami `make`, nie ręcznie. |
| **C. Atomowa zmiana w C + Lib** | 46 wbudowanych, 70 wyjątków, 4 490 wywołań `PyErr_SetString`/`Format`, 8 881 `raise` w `Lib/` | **Tak, ale etapami** | Nazwy wbudowanych i wyjątków są wpisywane do `builtins` z C, a `Lib/` odwołuje się do nich po nazwie. Zmiana musi objąć C, bibliotekę, komunikaty i testy naraz; inaczej dostajemy `NameError`. |
| **D. Świadoma decyzja** | `lambda`, nazwy modułów (`os`, `sys`, `re`), `self → ja` | **Tak, ale nie warto** | `lambda` jest terminem matematycznym; nazwy modułów to też nazwy plików i klucze `sys.modules`; `self` jest konwencją, którą łamią setki tysięcy przykładów w sieci. |

### 11.1 Co konkretnie blokuje tłumaczenie „na siłę”

1. **Dunders i protokoły** — `Python/symtable.c` i `Python/ast_preprocess.c`
   porównują `"__debug__"` literalnie; import opiera się na `__name__`
   i `__main__`; pickle zapisuje `__module__` i `__qualname__`. Zmiana tych
   napisów psuje import, debugowanie i serializację, a nie tylko wygląd.
2. **C API / ABI** — `PyObject`, `Py_INCREF`, `tp_new`, nazwy symboli w `.so`.
   Zmiana = konieczność rekompilacji każdego rozszerzenia C i utrata ABI.
3. **Nazwy modułów** — to jednocześnie identyfikatory w kodzie i nazwy plików.
   `import os` działa, bo istnieje `Lib/os.py`; po zmianie na `system` trzeba by
   zmienić pliki, wpisy w `sys.modules`, ścieżki w `site-packages` i cały PyPI.
4. **Flagi i zmienne środowiskowe** — `PYTHONPATH`, `PYTHONHOME`, `-c`, `-m`,
   `-O`, rozszerzenia `.py`/`.pyc` są czytane przez powłokę, instalatory
   i edytory, zanim interpreter w ogóle wystartuje.
5. **`from __future__ import ...`** — nazwy funkcji (np. `annotations`) są
   kluczami sprawdzanymi przez kompilator; to napisy protokołu, nie słowa.
6. **Komunikaty błędów** — same w sobie są tłumaczalne, ale część narzędzi
   i testów dopasowuje ich treść. Przykład z fazy 1: `test_syntax` oczekuje
   dokładnie `SyntaxError: invalid syntax`, a dostaje podpowiedź
   `Did you mean 'nie'?` — test trzeba zaktualizować razem z komunikatem.
7. **Miękkie słowa kluczowe** — `match`, `case`, `type`, `lazy`, `_` są
   jednocześnie poprawnymi nazwami zmiennych. Dodanie `dopasuj`/`przypadek`
   działa, ale każdy nowy alias zawęża zbiór legalnych identyfikatorów;
   `_` w `match` dodatkowo koliduje z konwencją „nieużywana zmienna” i i18n.
   Dlatego `match = 1` nadal musi działać — i działa.
8. **Pliki celowo zepsute** — np. `Lib/test/tokenizedata/badsyntax_pep3120.py`
   nie jest UTF-8 i **ma** się nie kompilować. `compileall` zgłasza przy nim
   błąd, ale to oczekiwane dane testowe, nie regresja.

### 11.2 Wnioski techniczne z fazy 1

- Generator `pegen` zakładał, że długość słowa w znakach = długość w bajtach.
  Polskie słowa (`jeśli`, `zwróć`) mają więcej bajtów niż znaków, więc tablica
  słów kluczowych w C musi być grupowana po **długości UTF-8** — inaczej
  `Parser/pegen.c` nigdy nie znajdzie słowa. To poprawiono w
  `Tools/peg_generator/pegen/c_generator.py`.
- Grupa literałów w nawiasach (`('if' | 'jeśli')`) była typowana jako `void *`,
  co psuło `a->lineno` w `RAISE_SYNTAX_ERROR_KNOWN_RANGE`. Trzeba jej nadać
  `Token *` (twarde słowa) albo `expr_ty` (miękkie) — również poprawione.
- Grupy z akcją przypisaną do całości nie wolno spłaszczać do pojedynczych
  alternatyw — inaczej akcja wykonuje się dla każdego wariantu osobno
  (`grammar.py`, metoda `flatten`).
- Kolejność migracji jest wymuszona: **najpierw aliasy, potem tłumaczenie
  `Lib/`, na końcu usunięcie angielskich wariantów**. Próba odwrotnej kolejności
  kończy się na pierwszym `if` w `importlib/_bootstrap.py`.

### 11.3 Czego faza 1 jeszcze nie obejmuje

- 46 wbudowanych i 70 wyjątków — tylko słownik (`TRANSLATION.md`), brak zmian w C.
- Komunikaty błędów, `--help`, `pydoc`, IDLE, REPL — bez zmian.
- `Lib/`, `Doc/`, testy — po angielsku.
- Angielskie aliasy nadal są w gramatyce (celowo, do fazy 4).

To nie jest „nie da się” — to **kolejność i koszt**. Pozycje z grupy A i B
zostają po angielsku na stałe; pozycje z grupy C wymagają skoordynowanej zmiany
w wielu plikach naraz; pozycje z grupy D to wybór, który można podjąć później.

---

## Dodatek A — konwerter twardych słów kluczowych

Skrypt działa na **tokenach**, więc nie rusza napisów ani komentarzy.
Obsługuje **tylko twarde** słowa kluczowe. Miękkie (`match`, `case`, `type`,
`lazy`, `_`) zmieniaj ręcznie.

Zapisz jako `narzedzia/przetlumacz_slowa.py` (w drzewie roboczym, nie w `Lib/`)
i uruchamiaj **zbudowanym interpreterem 3.15** (po fazie 1 przyjmuje oba języki):

```bash
./python narzedzia/przetlumacz_slowa.py Lib
```

Możesz też użyć systemowego Pythona 3.15, ale **nie starszego** niż tłumaczony
(3.14 nie zna wszystkich nowych konstrukcji 3.15). Pliki z kodowaniem innym niż
UTF-8 mają nagłówek `# -*- coding: ... -*-`; w `Lib/` (poza `Lib/test`) ich nie ma,
więc zapis UTF-8 jest bezpieczny. Po konwersji zachowaj oryginalne nagłówki.

```python
#!/usr/bin/env python3
"""Zamienia twarde słowa kluczowe Pythona na polskie w plikach .py.

Nie dotyka napisów, komentarzy ani miękkich słów kluczowych.
Uruchamiaj PRZED usunięciem angielskich aliasów z gramatyki.
"""
import io
import sys
import tokenize
from pathlib import Path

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


def przetlumacz(path: Path) -> bool:
    try:
        with tokenize.open(path) as f:
            tekst = f.read()
    except (SyntaxError, UnicodeDecodeError) as exc:
        print(f"POMINIĘTY {path}: {exc}", file=sys.stderr)
        return False

    zmiany = []  # (wiersz, kol_start, kol_koniec, nowy)
    for tok in tokenize.generate_tokens(io.StringIO(tekst).readline):
        if tok.type == tokenize.NAME and tok.string in MAP:
            (r1, c1), (r2, c2) = tok.start, tok.end
            if r1 == r2:  # NAME nie zawiera znaku nowej linii
                zmiany.append((r1, c1, c2, MAP[tok.string]))

    if not zmiany:
        return False

    linie = tekst.splitlines(keepends=True)
    for r, c1, c2, nowy in sorted(zmiany, reverse=True):
        linia = linie[r - 1]
        linie[r - 1] = linia[:c1] + nowy + linia[c2:]

    path.write_text("".join(linie), encoding="utf-8")
    return True


def main() -> int:
    if len(sys.argv) < 2:
        print("użycie: przetlumacz_slowa.py ŚCIEŻKA...", file=sys.stderr)
        return 2
    zmienione = 0
    for arg in sys.argv[1:]:
        p = Path(arg)
        pliki = sorted(p.rglob("*.py")) if p.is_dir() else [p]
        for plik in pliki:
            if przetlumacz(plik):
                zmienione += 1
                print(f"zmieniono: {plik}")
    print(f"razem: {zmienione}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Praktycznie: uruchom najpierw na `Lib`, ale **pomiń** katalogi, które nie mają
być jeszcze ruszane. Najprościej dodaj listę wykluczeń w `main`:

```python
POMIN = ("Lib/test", "Lib/pydoc_data", "Lib/idlelib/idle_test")
if any(str(plik).startswith(p) for p in POMIN):
    continue
```

Po fazie 1 masz aliasy, więc nawet częściowo przetłumaczone pliki się kompilują.
Weryfikuj składnię nowym interpreterem:

```bash
./python -m compileall -q Lib
```

---

## Dodatek B — wykrywanie kolizji nazw

Uruchom **przed** tłumaczeniem (na angielskim kodzie), żeby znaleźć zmienne,
które po zmianie staną się słowami kluczowymi:

```python
#!/usr/bin/env python3
"""Wypisuje identyfikatory kolidujące z polskimi słowami kluczowymi."""
import io
import tokenize
from pathlib import Path

POLSKIE = {
    "Fałsz", "Nic", "Prawda", "oraz", "jako", "zapewnij",
    "asynchronicznie", "czekaj", "przerwij", "klasa", "kontynuuj",
    "definiuj", "usuń", "albo_jeśli", "inaczej", "wyjąwszy", "w_końcu",
    "dla", "z", "globalnie", "jeśli", "importuj", "w", "jest",
    "lambda", "nielokalnie", "nie", "albo", "pomiń", "podnieś",
    "zwróć", "spróbuj", "dopóki", "przy", "wydaj",
} - {"lambda"}

for path in sorted(Path("Lib").rglob("*.py")):
    try:
        with tokenize.open(path) as f:
            tekst = f.read()
        for tok in tokenize.generate_tokens(io.StringIO(tekst).readline):
            if tok.type == tokenize.NAME and tok.string in POLSKIE:
                print(f"{path}:{tok.start[0]}: {tok.string}")
    except (SyntaxError, UnicodeDecodeError):
        pass
```

Ze względu na kolizje jednoliterowe nazwy odrzucono:
`from` → **`od`**, `in` → **`wewnątrz`** (patrz 9.3).

---

## Dodatek C — checker po tłumaczeniu

Po fazie 3 sprawdź, czy w kodzie nie zostały angielskie słowa kluczowe:

```python
#!/usr/bin/env python3
import io
import tokenize
from pathlib import Path

ANGIELSKIE = {
    "False", "None", "True", "and", "as", "assert", "async", "await",
    "break", "class", "continue", "def", "del", "elif", "else", "except",
    "finally", "for", "from", "global", "if", "import", "in", "is",
    "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
    "while", "with", "yield",
}
POMIN = ("Lib/test", "Lib/pydoc_data", "Lib/idlelib/idle_test")

for path in sorted(Path("Lib").rglob("*.py")):
    if str(path).startswith(POMIN):
        continue
    try:
        with tokenize.open(path) as f:
            tekst = f.read()
        for tok in tokenize.generate_tokens(io.StringIO(tekst).readline):
            if tok.type == tokenize.NAME and tok.string in ANGIELSKIE:
                print(f"{path}:{tok.start[0]}: {tok.string}")
    except (SyntaxError, UnicodeDecodeError) as exc:
        print(f"BŁĄD {path}: {exc}")
```

Uwaga: checker złapie też angielskie słowa użyte jako **napisy**? Nie — tylko
tokeny `NAME`, więc napisy i komentarze są bezpieczne.

---

## Dodatek D — ściąga komend

```bash
cd cpython-3.15.3

# build
./configure
make -j"$(nproc)"

# generatory
make regen-pegen
make regen-keyword
make regen-token          # tylko gdy zmieniasz Grammar/Tokens
make regen-frozen         # po zmianach w Lib (moduły zamrażane)
make regen-ast            # tylko gdy zmieniasz Parser/Python.asdl
make clinic               # po zmianach w sygnaturach/docstringach C
make regen-global-objects # po clinic

# testy
./python -m test test_grammar test_keyword test_syntax test_tokenize
./python -m test -j0

# sprawdzenie składni całej biblioteki nowym interpreterem
./python -m compileall -q Lib

# czysty rebuild po usunięciu aliasów
make clean && make -j"$(nproc)"
```

---

## Dodatek E — gdzie czego szukać

| Zagadnienie | Pliki |
|---|---|
| Gramatyka, słowa kluczowe | `Grammar/python.gram`, `Parser/parser.c` (gen.), `Lib/keyword.py` (gen.) |
| Tokeny | `Grammar/Tokens`, `Parser/token.c` (gen.), `Lib/token.py` (gen.) |
| Tokenizer | `Parser/lexer/lexer.c`, `Parser/tokenizer/` |
| Błędy składni | `Parser/pegen_errors.c`, `Parser/action_helpers.c` |
| AST / unparse | `Lib/_ast_unparse.py`, `Python/ast_unparse.c`, `Parser/Python.asdl` |
| `__future__` | `Python/future.c`, `Lib/__future__.py` |
| Wbudowane | `Python/bltinmodule.c`, `Python/clinic/bltinmodule.c.h` (gen.) |
| Wyjątki | `Objects/exceptions.c`, `Python/errors.c` |
| Kompilator / symtable | `Python/compile.c`, `Python/symtable.c`, `Python/codegen.c`, `Python/flowgraph.c` |
| CLI | `Modules/main.c`, `Python/initconfig.c`, `Lib/argparse.py` |
| REPL | `Lib/_pyrepl/`, `Lib/rlcompleter.py` |
| IDLE | `Lib/idlelib/` |
| Dokumentacja | `Doc/`, `Lib/pydoc_data/` (gen.) |
| Moduły rozruchowe | lista w sekcji 6/Faza 2, `Modules/getpath.py`, `Programs/_freeze_module.py` |
| Testy | `Lib/test/` |

---

## Dodatek F — historia: dlaczego nie kopiować bloga z 2015 r.

Wpis `sireliah.com/niusy/python_po_polsku` dotyczy Pythona 3.5 i starego
parsera LL(1). Wskazane tam pliki **nie istnieją** w 3.15:

```
Grammar/Grammar          -> zastąpione przez Grammar/python.gram (PEG)
Python/graminit.c        -> zastąpione przez Parser/parser.c (generowany)
Modules/parsermodule.c   -> usunięty moduł parser
Lib/lib2to3              -> usunięte
```

Dodatkowo blanket `sed 's/try:/spróbuj:/g'` psuje napisy, komentarze i skrypty
budujące. Używaj konwertera tokenowego (Dodatek A), a narzędzia budujące
(`Tools/**`) zostaw po angielsku.

---

*Dokument jest planem. Zmiany wprowadzaj fazami, commitując każdy etap osobno.*
