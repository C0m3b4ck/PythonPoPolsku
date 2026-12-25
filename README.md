<a href=https://github.com/C0m3b4ck/Bookworm-VisualBasic/blob/main/README_EN.md>README in English</a>
<br>![GitHub All Releases](https://img.shields.io/github/downloads/C0m3b4ck/PythonPoPolsku/total)
# PythonPoPolsku
CPython z pełnym wsparciem pisania po polsku - nie wymaga importowania żadnych zewnętrznych bibliotek, gdyż obsługa języka polskiego jest wbudowana w samego Pythona.

# ⚠️ Ważne: niezgodność z ekosystemem Pythona

To eksperymentalny fork języka, nie zamiennik CPythona. Wbudowane funkcje, typy,
wyjątki i komunikaty mają polskie nazwy (`wyświetl`, `długość`, `tekst`,
`BłądWartości`, …), więc angielskich nazw (`print`, `len`, `list`, `ValueError`,
…) już nie ma. Dlatego:

* **pakiety z PyPI nie zadziałają** — kod w nich użyty jest w angielskich
  wbudowanych, które ten interpreter odrzuca;
* **większość istniejącego kodu po angielsku się nie uruchomi**;
* projekt służy do nauki i eksperymentów z językiem, nie do produkcji zależnej
  od pakietów z PyPI.

# Wspierane systemy operacyjne
Wspierane te same systemy co zwykły Python:
* Android
* Microsoft Windows (im starsza wersja PythonPoPolsku, tym starsza wersja systemu Windows spierana)
* iOS
* macOS
* Dystrybucje Linuxa (m.in. Ubuntu)
# Błędy
Na razie brak.
# Do zrobienia:
* ~~przetłumaczenie składni języka na język polski~~ — DONE: wszystkie 35 twardych
  i 5 miękkich słów kluczowych, wbudowane funkcje, typy, stałe i wyjątki mają polskie
  nazwy; zweryfikowane testem `narzedzia/test_skladni_polskiej.py` (99 asercji)
* ~~przetłumaczenie komunikatów biblioteki standardowej (`Lib/`)~~ — DONE:
  * komunikaty zwykłe: 19 fal, 1671 podmian w 245 plikach;
  * szablony z placeholderami (`%`-format, `.format()`, f-stringi): seria
    „Lib szablony” (fale 1–25), domknięta falą 25+25b — 1170 wpisów SZABLONY,
    w tym szablony z plików `lazy import` (tokenize, pkgutil, traceback,
    webbrowser), niewidoczne dla systemowego python3;
  * słownik `narzedzia/slownik_komunikatow_py.py` (1170 SZABLONY + 1361
    KOMUNIKATY); suchy bieg `narzedzia/tlumacz_komunikaty_py.py` = 0,
    audyt szablonów i audyt specyfikatorów = 0, testy 99+156 asercji;
  * pozostałe 13 szablonów w źródle to udokumentowane wykluczenia (warunkowe
    wstrzykiwania z angielskimi słowami, dunder-str, identyczność AST) —
    opisane w komentarzach słownika; 369 zwykłych literal to również
    udokumentowane wykluczenia (tokeny protokołów, nazwy stanów, formaty,
    regexy, URLe, nazwy kodowań);
  * przebudowa interpretera dla modułów frozen wykonana (`make regen-frozen
    && make`; zbiór frozen = `_bootstrap`, `_bootstrap_external`, `zipimport`)
    — polskie komunikaty zweryfikowane w runtime.
* fala 26 — nowe klasy komunikatów wykryte po falach 25/25b (do zrobienia):
  * konkatenacja `BinOp +` w `raise`/`warn` (~40 angielskich literałów: os.py,
    tarfile, _pydecimal, xml/dom, zipfile, ssl, smtplib, logging, json, csv…),
  * komunikaty w argumentach ≥ 1 wieloargumentowych `raise` (10 miejsc:
    gettext, doctest, _pyio, idna, utf_16/utf_32),
  * komunikaty pośrednie — zmienne poza konwencją `_ERR`/`_MSG`/wielkimi
    literami (`msg =`, `err =`, `errormsg =`, `error =`: inspect, weakref,
    typing, _strptime, pdb, pickletools, timeit).
  Ekstraktory je celowo pomijają — trzeba rozszerzyć `narzedzia/ekstraktor_py.py`
  (albo napisać nowy extractor), dodać wpisy do słownika i aplicar.
* komunikaty poziomu C (faza C) — do zrobienia
* ~~szerokie testy~~ — DONE (część scenariuszowa): `narzedzia/test_scenariuszy.py`
  (13 asercji) wywołuje realne błędy biblioteki standardowej (pkgutil, re,
  statistics, tokenize, graphlib, netrc, zipimport, traceback, webbrowser) i
  sprawdza ich polskie komunikaty end-to-end. Razem z `test_skladni_polskiej.py`
  (99 asercji), `test_skladni_pelnej.py` (156 asercji) i audytami (szablony,
  specyfikatory — po 0 naruszeń) daje to 268 asercji. Uwaga: pełna suite CPython
  nie jest tu wiarygodną weryfikacją — `Lib/test` pozostaje po angielsku
  (wbudowane `dict`, `list`, …), a interpreter ma wyłącznie polskie wbudowane,
  więc 281 modułów testów kończy się błędem `BłądNazwy` (`Lib/test` jest celowo
  nietłumaczone; objęcie nim suite wymagałoby osobnego, ogromnego etapu).
* ~~skrypty przykładów po polsku~~ — DONE: katalog `przyklady/` (5 programów +
  README) używających polskich słów kluczowych i wbudowanych (`jeśli`,
  `importuj`, `dla`, `definiuj`, `klasa`, `spróbuj`/`wyjąwszy`, `długość`,
  `wyświetl`, `tekst`, `BłądWartości`, …); każdy zweryfikowany uruchomieniem
  przez `./cpython-3.15.3/python`.
* aktualizacja całej dokumentacji (w toku): synchronizacja README.md,
  INSTRUCTION.md i TRANSLATION.md ze stanem po falach 25/25b
* ~~tłumaczenie słów kluczowych w ciele biblioteki standardowej~~ — DONE
  (faza 3): 670 plików `Lib/` (poza `Lib/test`, `Lib/pydoc_data`,
  `Lib/idlelib/idle_test`), 135 119 podmian twardych słów kluczowych
  (`jeśli`, `dla`, `definiuj`, `spróbuj`/`wyjąwszy`, …); `lambda` celowo
  bez zmian (tożsamość w gramatyce). Weryfikacja: 0 błędów składni,
  checker słów kluczowych (`narzedzia/checker_slowa.py`) = 0, 268 asercji
  `narzedzia/`, import 87/87 modułów.
* usunięcie angielskich aliasów ze składni (faza 4)
* automatyzacja tłumaczeń, aby ułatwić tłumaczenie innych (przyszłych i przeszłych) wersji Pythona
# Autor
Rozpoczęte przez C0m3b4ck 11 grudnia 2026. Inspiracja od <a href=https://www.youtube.com/@krzysiekcode>KrzysiekCode</a>

