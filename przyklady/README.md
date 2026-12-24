# Przykłady — PythonPoPolsku

Katalog z przykładami programów pisanych w w pełni polskiej składni.
Każdy z nich używa polskich słów kluczowych (`jeśli`, `dla`, `definiuj`,
`klasa`, `spróbuj`/`wyjąwszy`, `podnieś`, `zwróć`, …) oraz polskich nazw
wbudowanych funkcji i typów (`wyświetl`, `długość`, `tekst`, `lista`,
`zakres`, `BłądWartości`, …).

## Uruchamianie

Przykłady uruchamiamy interpreterem z tego repozytorium (z katalogu
głównego projektu):

```sh
./cpython-3.15.3/python przyklady/witaj.py
```

Można też wejść do katalogu `cpython-3.15.3/` i uruchomić bezpośrednio:

```sh
cd cpython-3.15.3
./python ../przyklady/witaj.py
```

## Spis przykładów

| Plik | Zakres |
|------|--------|
| [`witaj.py`](witaj.py) | Witaj Świecie, stałe `Prawda`/`Fałsz`/`Nic`, podstawowe wbudowane |
| [`sterowanie.py`](sterowanie.py) | `jeśli`/`albo_jeśli`/`inaczej`, `dopóki`, `dla … wewnątrz`, `przerwij`/`kontynuuj`/`pomiń` |
| [`funkcje.py`](funkcje.py) | `definiuj`, argumenty, `lambda`, dekoratory, generatory (`wydaj`) |
| [`klasy.py`](klasy.py) | `klasa`, dziedziczenie (`nadklasa()`), `__repr__`, `spróbuj`/`wyjąwszy`/`w_końcu` |
| [`biblioteka.py`](biblioteka.py) | Przetłumaczona biblioteka standardowa (`json`, `re`, `statistics`) i polskie komunikaty błędów |

## Uwagi

* Słowa kluczowe w gramatyce istnieją w dwóch wersjach — angielskiej i
  polskiej — więc przykłady działają dzięki aliasom dodanym w fazie 1.
  Usunięcie angielskich aliasów to faza 4 (jeszcze nierobiona).
* Komunikaty błędów po polsku pochodzą z fal tłumaczeniowych biblioteki
  standardowej (fale 1–25 i 25b). Komunikaty poziomu C (np. błędy
  systemowe, `gcd()`) są jeszcze angielskie — ich tłumaczenie to faza C.
* Przykłady są celowo krótkie i samowystarczalne — każdy można uruchomić
  osobno i obserwuje w pełni polski wynik.