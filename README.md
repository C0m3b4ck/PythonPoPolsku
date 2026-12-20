<a href=https://github.com/C0m3b4ck/Bookworm-VisualBasic/blob/main/README_EN.md>README in English</a>
<br>![GitHub All Releases](https://img.shields.io/github/downloads/C0m3b4ck/PythonPoPolsku/total)
# PythonPoPolsku
CPython z pełnym wsparciem pisania po polsku - nie wymaga importowania żadnych zewnętrznych bibliotek, gdyż obsługa języka polskiego jest wbudowana w samego Pythona.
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
* ~~przetłumaczenie komunikatów biblioteki standardowej (`Lib/`)~~ — DONE: 19 fal,
  1671 podmian w 245 plikach, słownik `narzedzia/slownik_komunikatow_py.py`
  (1339 wpisów); suchy bieg `narzedzia/tlumacz_komunikaty_py.py` = 0, testy
  99+156 asercji, audyt specyfikatorów = 0. Pozostałe 369 nieprzetłumaczonych
  literal to udokumentowane wykluczenia (tokeny protokołów, nazwy stanów, formaty,
  regexy, URLe, nazwy kodowań) — opisane w komentarzach słownika.
  Odłożone na osobne fale: szablony z placeholderami (`%`-format, `.format()`,
  f-stringi), komunikaty poziomu C (faza C), przebudowa interpretera dla modułów
  frozen (`ntpath`, `posixpath`, `genericpath`, `os`, `zipimport`,
  `_collections_abc`, `runpy`, `linecache`, `stat`, `site`, `io`, `abc`, `codecs`,
  `importlib.util`/`machinery` — ich tłumaczenia wejdą do runtime po `make`)
* częściowo: przeprowadzenie testów nowej, przetłumaczonej wersji (testy składni
  gotowe: 99+156 asercji; pełna suite testów CPython — do zrobienia)
* tłumaczenie słów kluczowych w ciele biblioteki standardowej (Lib/ ma polskie
  nazwy wbudowanych funkcji, ale słowa kluczowe w ciele modułów — do zrobienia)
* usunięcie angielskich aliasów ze składni (faza 4)
* automatyzacja tłumaczeń, aby ułatwić tłumaczenie innych (przyszłych i przeszłych) wersji Pythona
# Autor
Rozpoczęte przez C0m3b4ck 11 grudnia 2026. Inspiracja od <a href=https://www.youtube.com/@krzysiekcode>KrzysiekCode</a>

