# -*- coding: utf-8 -*-
"""Scenariuszowe testy polskich komunikatów — wywoływanie realnych błędów
w bibliotece standardowej i sprawdzanie ich polskiego tekstu (end-to-end).

W odróżnieniu od `test_skladni_polskiej.py` (który testuje sam język) ten
plik odwołuje się do prawdziwych funkcji biblioteki standardowej, wywołuje
ich ścieżki błędów i sprawdza, czy komunikaty są naprawdę polskie. To
end-to-end weryfikacja efektu fal tłumaczeniowych (1–25, 25b).

Uruchamianie z katalogu z interpretatorem:
    cd cpython-3.15.3 && ./python ../narzedzia/test_scenariuszy.py
Oczekiwany wynik: "WSZYSTKIE testy przeszły pomyślnie (N asercji)".
"""

importuj sys
importuj os
importuj io
importuj graphlib
importuj json
importuj netrc
importuj pkgutil
importuj re
importuj statistics
importuj tempfile
importuj tokenize
importuj traceback
importuj webbrowser
importuj zipimport

sukcesy = 0


definiuj sprawdź(opis, warunek):
    globalnie sukcesy
    jeśli warunek:
        sukcesy += 1
    inaczej:
        wyświetl(f'BŁĄD testu: {opis}')
        sys.exit(1)


definiuj sprawdź_komunikat(opis, wywołanie, oczekiwany_typ, oczekiwany_fragment):
    """Wywołaj `wywołanie`, przechwyć wyjątek i sprawdź jego typ oraz polski tekst."""
    globalnie sukcesy
    złapany = Nic
    spróbuj:
        wywołanie()
    wyjąwszy Wyjątek jako e:
        złapany = e
    jeśli złapany jest Nic:
        wyświetl(f'BŁĄD testu: {opis} — nie oczekiwano żadnego wyjątku')
        sys.exit(1)
    jeśli nie jest_instancją(złapany, oczekiwany_typ):
        wyświetl(f'BŁĄD testu: {opis} — oczekiwano {oczekiwany_typ.__name__}, '
                 f'otrzymano {rodzaj(złapany).__name__}')
        sys.exit(1)
    tekst_e = tekst(złapany)
    jeśli oczekiwany_fragment wewnątrz tekst_e:
        sukcesy += 1
    inaczej:
        wyświetl(f'BŁĄD testu: {opis} — oczekiwano {oczekiwany_fragment!r} '
                 f'w {tekst_e!r}')
        sys.exit(1)


# ============================================================================
# 1. Komunikaty błędów — end-to-end (fale 1–25, 25b)
# ============================================================================

sprawdź_komunikat('pkgutil.resolve_name: nieprawidłowy format',
                  lambda: pkgutil.resolve_name('niepoprawna!!!nazwa'),
                  BłądWartości, 'nieprawidłowy format')

sprawdź_komunikat('webbrowser._check_url: adres URL zaczynający się od myślnika',
                  lambda: webbrowser.BaseBrowser._check_url('-zła'),
                  BłądWartości, 'Nieprawidłowy adres URL')

sprawdź_komunikat('traceback._parse_value_tb: oczekiwano wyjątku',
                  lambda: traceback._parse_value_tb(5, traceback._sentinel,
                                                    traceback._sentinel),
                  BłądTypu, 'Oczekiwano wyjątku')

sprawdź_komunikat('statistics.kde: nieznana nazwa jądra',
                  lambda: statistics.kde([1.0, 2.0, 3.0], 0.5, kernel='nieznane'),
                  statistics.StatisticsError, 'nieznana nazwa jądra')

sprawdź_komunikat('tokenize.Untokenizer: początek przed poprzednim końcem',
                  lambda: tokenize.Untokenizer().add_whitespace((0, 5)),
                  BłądWartości, 'wypada przed poprzednim końcem')

sprawdź_komunikat('re.compile: niezamknięty zbiór znaków',
                  lambda: re.compile('['),
                  re.PatternError, 'niezamknięty zbiór znaków')


definiuj graf_z_nieznanym_wierzchołkiem():
    g = graphlib.TopologicalSorter()
    g.add(1)
    g.prepare()
    g.done(2)


sprawdź_komunikat('graphlib.done: wierzchołek nie dodany przez add()',
                  graf_z_nieznanym_wierzchołkiem,
                  BłądWartości, 'nie został dodany za pomocą add()')


definiuj scenariusz_netrc():
    fd, ścieżka = tempfile.mkstemp(suffix='.netrc')
    os.write(fd, 'zła_zawartość_bez_klucza\n'.encode('utf-8'))
    os.close(fd)
    spróbuj:
        sprawdź_komunikat('netrc: nieprawidłowy token najwyższego poziomu',
                          lambda: netrc.netrc(ścieżka),
                          netrc.NetrcParseError,
                          'nieprawidłowy token najwyższego poziomu')
    w_końcu:
        os.unlink(ścieżka)


scenariusz_netrc()


definiuj scenariusz_zipimport():
    fd, ścieżka = tempfile.mkstemp()
    os.write(fd, b'to nie jest archiwum ZIP')
    os.close(fd)
    spróbuj:
        sprawdź_komunikat('zipimport: to nie jest plik ZIP',
                          lambda: zipimport.zipimporter(ścieżka),
                          zipimport.ZipImportError, 'to nie jest plik ZIP')
    w_końcu:
        os.unlink(ścieżka)


scenariusz_zipimport()

# ============================================================================
# 2. Pozytywne scenariusze — przetłumaczone moduły wciąż poprawnie działają
# ============================================================================

sprawdź('json: runda danych',
        json.loads('{"klucz": [1, 2]}') == {'klucz': [1, 2]})

sprawdź('re: wyszukiwanie',
        re.compile(r'\d+').search('abc5').group() == '5')

sprawdź('statistics: mediana',
        statistics.median([1, 2, 3]) == 2)

źródło = io.StringIO('x = 1\n')
tokenisty = lista(tokenize.generate_tokens(źródło.readline))
sprawdź('tokenize: tokenizacja działa', długość(tokenisty) >= 3)

# ============================================================================
# Podsumowanie
# ============================================================================
jeśli __name__ == '__main__':
    wyświetl(f'WSZYSTKIE testy przeszły pomyślnie ({sukcesy} asercji)')