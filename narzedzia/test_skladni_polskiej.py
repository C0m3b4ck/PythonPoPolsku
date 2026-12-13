# -*- coding: utf-8 -*-
"""Pełny test polskiej składni PythonPoPolsku — wszystkie konstrukcje języka.

Uruchamianie z katalogu z interpretatorem:
    cd cpython-3.15.3 && ./python ../narzedzia/test_skladni_polskiej.py
Oczekiwany wynik: "WSZYSTKIE testy przeszły pomyślnie (N asercji)".
"""

importuj sys
importuj os
importuj os.path
importuj tempfile
importuj abc
importuj asyncio
importuj contextlib
importuj json
od math import sqrt jako pierwiastek
od collections import OrderedDict jako MapaUporządkowana
od dataclasses import dataclass jako dane

sukcesy = 0


definiuj sprawdź(opis, warunek):
    globalnie sukcesy
    jeśli warunek:
        sukcesy += 1
    inaczej:
        wyświetl(f'BŁĄD testu: {opis}')
        sys.exit(1)


# ============================================================================
# 1. Stałe, operatory, wyrażenia
# ============================================================================
sprawdź('Prawda', Prawda jest True)
sprawdź('Fałsz', Fałsz jest False)
sprawdź('Nic', Nic jest None)
sprawdź('Wielokropek', (...) jest Wielokropek)
sprawdź('arytmetyka', 2 + 3 == 5 oraz 5 - 2 == 3 oraz 3 * 4 == 12
          oraz 12 / 4 == 3.0 oraz 7 // 2 == 3 oraz 7 % 2 == 1 oraz 2 ** 10 == 1024)
sprawdź('porównania', 1 < 2 oraz 2 <= 2 oraz 3 != 4 oraz Nic jest nie lista() oraz 5 wewnątrz zakres(10))
sprawdź('logika', (Prawda oraz Fałsz) albo Prawda oraz nie Fałsz)
sprawdź('trzynarkowy', ('tak' jeśli 1 < 2 inaczej 'nie') == 'tak')
sprawdź('walrus', (x := 10) == 10)
sprawdź('łańcuchy', f'{x}{"!" * 2}' == '10!!' oraz 'a' * 3 == 'aaa'
          oraz 'Żółć'.lower() == 'żółć' oraz 'ab'.upper() == 'AB')
sprawdź('slicing', lista(zakres(10))[2:5] == [2, 3, 4]
          oraz lista(zakres(10))[::2][0] == 0
          oraz {1: 'a', 2: 'b'}[1] == 'a'
          oraz (1, 2, 3)[1:] == (2, 3))
sprawdź('rozpakowywanie', (*zakres(3), 3) == (0, 1, 2, 3)
          oraz {**{'a': 1}, 'b': 2} == {'a': 1, 'b': 2}
          oraz [*zakres(2), 9] == [0, 1, 9])
sprawdź('f-string', f'{pierwiastek(16):.0f}' == '4' oraz f'{"x":>2}!' == ' x!')
sprawdź('przypisanie łańcuchowe', (a := (b := 1)) == 1)

# ============================================================================
# 2. Wbudowane funkcje i typy — polskie nazwy
# ============================================================================
sprawdź('długość', długość('zażółć gęślą jaźń') == 17)
sprawdź('zakres', lista(zakres(3)) == [0, 1, 2] oraz lista(zakres(1, 6, 2)) == [1, 3, 5])
sprawdź('tekst', tekst(42) == '42' oraz tekst() == '')
sprawdź('liczby', liczba_całkowita('123') == 123
          oraz liczba_zmiennoprzecinkowa('1.5') == 1.5
          oraz liczba_zespolona(1, 2) == 1 + 2j
          oraz logiczna(0) jest Fałsz)
sprawdź('kolekcje', lista([1, 2]) == [1, 2]
          oraz słownik(a=1) == {'a': 1}
          oraz zbiór([1, 1, 2]) == {1, 2}
          oraz krotka((1,)) == (1,)
          oraz słownik_stały(a=1) == {'a': 1}
          oraz zbiór_stały([1, 1]) == {1}
          oraz bajty('x', 'utf-8') == b'x'
          oraz tablica_bajtów(b'ab')[0] == 97
          oraz widok_pamięci(bajty('abc', 'utf-8'))[1] == 98)
sprawdź('funkcje', maksimum(1, 5, 3) == 5 oraz minimum([4, 2, 9]) == 2
          oraz suma(zakres(11)) == 55
          oraz posortuj([3, 1, 2]) == [1, 2, 3]
          oraz lista(odwróć([1, 2])) == [2, 1])
sprawdź('iteratory', lista(iterator(zakres(2))) == [0, 1]
          oraz następny(iterator([9])) == 9
          oraz lista(wylicz(['a', 'b'])) == [(0, 'a'), (1, 'b')]
          oraz lista(spakuj([1, 2], 'ab')) == [(1, 'a'), (2, 'b')])
sprawdź('przekształcenia', lista(przekształć(bezwzględna, [0, -1, 2])) == [0, 1, 2]
          oraz lista(filtruj(lambda x: x % 2, zakres(5))) == [1, 3]
          oraz wszystkie([1, Prawda]) oraz którakolwiek([Fałsz, 1]))
sprawdź('reprezentacja', reprezentacja('x') == "'x'" oraz ascii('x') == "'x'"
          oraz formatuj(tekst(1), '>4') == '   1')
sprawdź('konwersje', dwójkowo(5) == '0b101' oraz szesnastkowo(255) == '0xff'
          oraz ósemkowo(8) == '0o10' oraz kod_znaku('A') == 65 oraz znak(65) == 'A')
sprawdź('matematyka', bezwzględna(-3) == 3 oraz potęga(2, 10) == 1024
          oraz dziel_i_reszta(7, 3) == (2, 1)
          oraz zaokrąglij(3.14159, 2) == 3.14
          oraz pierwiastek(4) == 2.0)
sprawdź('hash', skrót('abc') == skrót('abc') oraz jest_instancją(skrót('a'), liczba_całkowita))
sprawdź('atrybuty', ma_atrybut(pierwiastek, '__name__')
          oraz pobierz_atrybut(MapaUporządkowana, '__name__') == 'OrderedDict')
ustaw_atrybut(sys, '_testowy', 42)
sprawdź('ustaw/pobierz atrybut', pobierz_atrybut(sys, '_testowy') == 42)
usuń_atrybut(sys, '_testowy')
sprawdź('usuń atrybut', not ma_atrybut(sys, '_testowy'))
sprawdź('wywoływalny', wywoływalny(pierwiastek) oraz not wywoływalny(42))
sprawdź('jest_instancją', jest_instancją(1, liczba_całkowita)
          oraz jest_instancją(True, logiczna))
sprawdź('jest_podklasą', jest_podklasą(logiczna, liczba_całkowita))
sprawdź('spis_atrybutów', 'join' in spis_atrybutów(os.path))
sprawdź('rodzaj', rodzaj(1) jest liczba_całkowita oraz jest_instancją(tekst(''), obiekt))
sprawdź('wycinek', wycinek(1, 5, 2).indices(10) == (1, 5, 2))

# ============================================================================
# 3. Sterowanie przepływem
# ============================================================================
i = 0
dopóki i < 3:
    i += 1
sprawdź('dopóki', i == 3)

i = 0
dopóki Prawda:
    i += 1
    jeśli i == 5:
        przerwij
inaczej:
    wyświetl('BŁĄD: while-else nie powinno się wykonć')
    sys.exit(1)
sprawdź('dopóki z przerwij', i == 5)

i = 0
dla i wewnątrz zakres(5):
    jeśli i == 2:
        kontynuuj
    jeśli i == 4:
        przerwij
    pomiń
sprawdź('dla z kontynuuj/przerwij', i == 4)

zbrane = []
dla x wewnątrz zakres(3):
    pomiń
inaczej:
    zbrane.append('dla-inaczej')
sprawdź('dla-inaczej', zbrane == ['dla-inaczej'])

# ============================================================================
# 4. Funkcje
# ============================================================================
definiuj fibonacci(n):
    """Ciąg Fibonacciego (rekurencja)."""
    jeśli n < 2:
        zwróć n
    zwróć fibonacci(n - 1) + fibonacci(n - 2)


sprawdź('rekurencja', fibonacci(10) == 55)


definiuj pełna(a, b=2, *argumenty, tylko_słownikowe=3, **słowo_klucze):
    zwróć (a, b, argumenty, tylko_słownikowe, słowo_klucze)


sprawdź('parametry', pełna(1, c=4, tylko_słownikowe=9, d=5)
          == (1, 2, (), 9, {'c': 4, 'd': 5}))
sprawdź('rozpakowanie wywołania', pełna(*(1, 2), **{'c': 1})[0] == 1)

dodać = lambda a, b=1: a + b
sprawdź('lambda', dodać(1) == 2 oraz dodać(1, 2) == 3)


definiuj zewnętrzna():
    stan = [0]

    definiuj wewnętrzna():
        nielokalnie stan
        stan.extend([1, 2])

    wewnętrzna()
    zwróć stan


sprawdź('zamknięcia/nielokalnie', zewnętrzna() == [0, 1, 2])

globalna_zmienna = 0


definiuj ustaw_globalną():
    globalnie globalna_zmienna
    globalna_zmienna = 7


ustaw_globalną()
sprawdź('globalnie', globalna_zmienna == 7)


definiuj z_adnotacjami(x: liczba_całkowita, y: tekst = 'a') -> tekst:
    zwróć f'{x}{y}'


sprawdź('adnotacje typów', z_adnotacjami(1) == '1a')


definiuj licz_do(n):
    """Generator."""
    dla i wewnątrz zakres(n):
        wydaj i * 2


sprawdź('generator', lista(licz_do(3)) == [0, 2, 4])


definiuj scal(a, b):
    wydaj od a
    wydaj od b


sprawdź('wydaj od', lista(scal([1], [2])) == [1, 2])


definiuj dekoruj(funkcja):
    definiuj owinięty(*a, **kw):
        owinięty.wywołania += 1
        zwróć funkcja(*a, **kw)

    owinięty.wywołania = 0
    zwróć owinięty


@dekoruj
definiuj podwójne(x):
    zwróć x * 2


podwójne(3)
podwójne(4)
sprawdź('dekorator', podwójne.wywołania == 2)


@dekoruj
@dekoruj
definiuj dwa_dekoratory(x):
    zwróć x + 1


sprawdź('wiele dekoratorów', dwa_dekoratory(1) == 2)

# ============================================================================
# 5. Klasy
# ============================================================================
klasa Zwierzę:
    gatunek = 'nieznany'

    definiuj __init__(s, imie, wiek=0):
        s.imie = imie
        s.wiek = wiek

    definiuj __repr__(s):
        zwróć f'{s.__class__.__name__}({s.imie!r})'

    definiuj __eq__(s, inna):
        zwróć jest_instancją(inna, Zwierzę) oraz s.imie == inna.imie

    definiuj odezwij_sie(s):
        podnieś BłądNiezaimplementowania('nie zaimplementowano')


klasa Pies(Zwierzę):
    gatunek = 'pies'

    definiuj __init__(s, imie, wiek=0, rasa='bydło'):
        nadklasa().__init__(imie, wiek)
        s.rasa = rasa

    definiuj odezwij_sie(s):
        zwróć f'{s.imie}: Haw!'


pies = Pies('Reksio', 5, 'owczarek')
sprawdź('klasa/dziedziczenie', pies.gatunek == 'pies' oraz pies.rasa == 'owczarek')
sprawdź('metody', pies.odezwij_sie() == 'Reksio: Haw!')
sprawdź('dunder __repr__', reprezentacja(pies) == "Pies('Reksio')")
sprawdź('dunder __eq__', Pies('A') == Pies('A'))


definiuj czy_wyjątek(f):
    spróbuj:
        f()
    wyjąwszy BłądNiezaimplementowania:
        zwróć Prawda
    zwróć Fałsz


sprawdź('podnieś BłądNiezaimplementowania', czy_wyjątek(Zwierzę('x').odezwij_sie))


klasa Kolor:
    definiuj __init__(s, r, g, b):
        s.r, s.g, s.b = r, g, b

    definiuj __repr__(s):
        zwróć f'Kolor({s.r}, {s.g}, {s.b})'

    definiuj __eq__(s, inna):
        zwróć (s.r, s.g, s.b) == (inna.r, inna.g, inna.b)

    definiuj __hash__(s):
        zwróć skrót((s.r, s.g, s.b))

    definiuj __add__(s, inna):
        zwróć Kolor(s.r + inna.r, s.g + inna.g, s.b + inna.b)


c1 = Kolor(1, 2, 3)
c2 = Kolor(10, 20, 30)
sprawdź('operatory na klasie', (c1 + c2) == Kolor(11, 22, 33))
sprawdź('hash w zbiorze', długość({c1, c2, c1}) == 2)


klasa Okrąg:
    definiuj __init__(s, promień):
        s._promień = promień

    @właściwość
    definiuj pole(s):
        zwróć 3.0 * s._promień ** 2

    @pole.setter
    definiuj pole(s, nowa_wartość):
        s._promień = nowa_wartość / 3.0


k = Okrąg(2)
sprawdź('właściwość', k.pole == 12.0)
k.pole = 6.0
sprawdź('właściwość setter', k._promień == 2.0)


klasa Licznik:
    definiuj __init__(s):
        s.n = 0

    @metoda_klasowa
    definiuj utwórz(klasa_):
        s = klasa_()
        s.n = 99
        zwróć s

    @metoda_statyczna
    definiuj opis():
        zwróć 'Licznik'


l = Licznik.utwórz()
sprawdź('metoda_klasowa', l.n == 99)
sprawdź('metoda_statyczna', Licznik.opis() == 'Licznik')

# MRO / super
klasa A:
    definiuj polish(s):
        zwróć 'A'


klasa B(A):
    definiuj polish(s):
        zwróć 'B+' + nadklasa().polish()


klasa C(A):
    definiuj polish(s):
        zwróć 'C'


klasa D(B, C):
    definiuj polish(s):
        zwróć nadklasa().polish()


sprawdź('MRO/super', D().polish() == 'B+C')
sprawdź('MRO kolejność', [k.__name__ for k in D.__mro__] == ['D', 'B', 'C', 'A', 'obiekt'])

# ABC
klasa Forma(abc.ABC):
    @abc.abstractmethod
    definiuj opis(s):
        ...


passes_abc = Fałsz
spróbuj:
    Forma()
wyjąwszy BłądTypu:
    passes_abc = Prawda
sprawdź('ABC nie tworzy instancji', passes_abc)


# dataclasses
@dane
klasa Punkt:
    x: liczba_zmiennoprzecinkowa
    y: liczba_zmiennoprzecinkowa = 0.0


p = Punkt(1.0)
sprawdź('dataclass', p.x == 1.0 oraz p.y == 0.0)

# ============================================================================
# 6. Wyjątki
# ============================================================================
spróbuj:
    podnieś BłądWartości('zła wartość')
wyjąwszy BłądWartości jako e:
    sprawdź('wyjątek BłądWartości', tekst(e) == 'zła wartość')
inaczej:
    wyświetl('BŁĄD: złapano inny wyjątek')
    sys.exit(1)
w_końcu:
    passes = True

sprawdź('w_końcu', passes)

spróbuj:
    x = 1 / 1
wyjąwszy BłądDzieleniaPrzezZero:
    wyświetl('BŁĄD: nie powinno tu być')
    sys.exit(1)
inaczej:
    passes2 = True
sprawdź('spróbuj-inaczej', passes2)


definiuj podział(a, b):
    spróbuj:
        zwróć a / b
    wyjąwszy BłądDzieleniaPrzezZero:
        podnieś BłądWartości('dzielenie przez zero') od Nic
    w_końcu:
        pomiń


spróbuj:
    podział(1, 0)
wyjąwszy BłądWartości:
    passes3 = True
sprawdź('podnieś od (raise-from)', passes3)

# własne wyjątki
klasa BłądAplikacji(BłądWykonania):
    definiuj __init__(s, msg, kod):
        nadklasa().__init__(msg)
        s.kod = kod


spróbuj:
    podnieś BłądAplikacji('coś', 42)
wyjąwszy BłądAplikacji jako b:
    sprawdź('własny wyjątek', b.kod == 42 oraz tekst(b) == 'coś')

spróbuj:
    x = [] + 1
wyjąwszy BłądTypu:
    passes4 = True
sprawdź('BłądTypu', passes4)

spróbuj:
    importuj nieistniejący_moduł_xyz
wyjąwszy NieZnalezionoModułu:
    passes5 = True
sprawdź('NieZnalezionoModułu', passes5)

spróbuj:
    x = {}['klucz']
wyjąwszy BłądKlucza:
    passes6 = True
sprawdź('BłądKlucza', passes6)

# grupy wyjątków (wyjąwszy*)
passes7a = Fałsz
passes7b = Fałsz
spróbuj:
    podnieś GrupaWyjątków('grupa', [BłądWartości('jeden'), BłądTypu('dwa')])
wyjąwszy* BłądWartości jako e1:
    passes7a = długość(e1.exceptions) == 1 oraz tekst(e1.exceptions[0]) == 'jeden'
wyjąwszy* BłądTypu:
    passes7b = Prawda
sprawdź('wyjąwszy* (grupy wyjątków)', passes7a oraz passes7b)

# zapewnij (assert)
zapewnij 1 + 1 == 2, 'matematyka'
zapewnij tekst(1) == '1'
sprawdź('zapewnij (assert)', Prawda)

# ============================================================================
# 7. Context managers
# ============================================================================
przy tempfile.TemporaryDirectory() jako katalog:
    ścieżka = os.path.join(katalog, 'plik.txt')
    przy otwórz(ścieżka, 'w', encoding='utf-8') jako f:
        f.write('zażółć gęślą jaźń')
    przy otwórz(ścieżka, 'r', encoding='utf-8') jako f1, otwórz(ścieżka, 'r') jako f2:
        zawartość = f1.read()
        sprawdź('przy wiele menedżerów', f2.read() == zawartość)

sprawdź('pliki', zawartość == 'zażółć gęślą jaźń')


@contextlib.contextmanager
definiuj zbieraj(wykaz):
    wykaz.append('start')
    spróbuj:
        wydaj wykaz
    w_końcu:
        wykaz.append('koniec')


wykaz = []
przy zbieraj(wykaz) jako w:
    w.append('środek')
sprawdź('contextmanager', wykaz == ['start', 'środek', 'koniec'])

# ============================================================================
# 8. Wyrażenia zbiorcze
# ============================================================================
kwadraty = [x * x dla x wewnątrz zakres(5) jeśli x % 2 == 0]
słownik = {x: x ** 2 dla x wewnątrz zakres(3)}
zbiór = {x % 3 dla x wewnątrz zakres(10)}
generator = (x + 1 dla x wewnątrz zakres(3))
sprawdź('lista zbiorcza', kwadraty == [0, 4, 16])
sprawdź('słownik zbiorczy', słownik == {0: 0, 1: 1, 2: 4})
sprawdź('zbiór zbiorczy', zbiór == {0, 1, 2})
sprawdź('generator wyrażenie', lista(generator) == [1, 2, 3])

zagnieżdżone = [[x + y dla y wewnątrz zakres(3)] dla x wewnątrz zakres(3)]
sprawdź('zagnieżdżone', zagnieżdżone == [[0, 1, 2], [1, 2, 3], [2, 3, 4]])

# ============================================================================
# 9. dopasuj / przypadek (słowa kluczowe miękkie)
# ============================================================================
definiuj rozmiar(x):
    dopasuj x:
        przypadek 0 | 1:
            zwróć 'mały'
        przypadek [pierwszy, *reszta]:
            zwróć ('lista', pierwszy, długość(reszta))
        przypadek {'klucz': wartość}:
            zwróć ('słownik', wartość)
        przypadek tekst() jako s:
            zwróć ('tekst', s)
        przypadek _:
            zwróć 'nieznany'


sprawdź('dopasuj 0', rozmiar(0) == 'mały')
sprawdź('dopasuj lista', rozmiar([1, 2, 3]) == ('lista', 1, 2))
sprawdź('dopasuj słownik', rozmiar({'klucz': 9}) == ('słownik', 9))
sprawdź('dopasuj tekst', rozmiar('abc') == ('tekst', 'abc'))
sprawdź('dopasuj domyślny', rozmiar(3.5) == 'nieznany')

# ============================================================================
# 10. Typy uogólnione (PEP 695)
# ============================================================================
typ Lista = lista[liczba_całkowita]
Liczby = lista[liczba_całkowita | liczba_zmiennoprzecinkowa]


definiuj tożsame[T](wartość: T) -> T:
    zwróć wartość


sprawdź('PEP 695 typ', tożsame(5) == 5)

# ============================================================================
# 11. Leniwy import (3.15)
# ============================================================================
leniwy importuj json
sprawdź('leniwy import', json.dumps({'a': 1}) == '{"a": 1}')

# ============================================================================
# 12. Asynchroniczność
# ============================================================================
asynchronicznie definiuj główna():
    czekaj asyncio.sleep(0)
    zwróć 'async działa'


wynik_async = asyncio.run(główna())
sprawdź('asynchronicznie/czekaj', wynik_async == 'async działa')


asynchronicznie definiuj producer():
    dla i wewnątrz zakres(2):
        wydaj i


asynchronicznie definiuj konsument(queues):
    results = []
    asynchronicznie dla q wewnątrz queues:
        results.append(q)
    zwróć results


asynchronicznie definiuj main2():
    zwróć czekaj konsument(producer())


sprawdź('asynchronicznie dla', asyncio.run(main2()) == [0, 1])

# ============================================================================
# 13. oblicz / wykonaj / skompiluj / zmienne
# ============================================================================
sprawdź('oblicz (eval)', oblicz('1 + 2 * 3') == 7)
wykonaj('x_exec = 99')
sprawdź('wykonaj (exec)', zmienne_globalne()['x_exec'] == 99)
kod = skompiluj('1 + 1', '<test>', 'eval')
sprawdź('skompiluj (compile)', oblicz(kod) == 2)

lokalna = 5
sprawdź('zmienne (vars)', 'lokalna' in zmienne())
sprawdź('zmienne_lokalne', 'lokalna' in zmienne_lokalne())
sprawdź('zmienne_globalne', 'sukcesy' in zmienne_globalne())

# ============================================================================
# 14. usuń (del)
# ============================================================================
tymczasowa = 1
usuń tymczasowa
sprawdź('usuń (del)', 'tymczasowa' nie wewnątrz spis_atrybutów())

# ============================================================================
# Podsumowanie
# ============================================================================
jeśli __name__ == '__main__':
    wyświetl(f'WSZYSTKIE testy przeszły pomyślnie ({sukcesy} asercji)')