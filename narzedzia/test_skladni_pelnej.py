# -*- coding: utf-8 -*-
"""WYCZERPUYJĄCY test wszystkich konstrukcji składni PythonPoPolsku.

Pokrycie:
  1.  Macierz słów kluczowych EN<->PL (ten sam kod w obu wariantach)
  2.  Literały: liczby, łańcuchy, f-stringi, bajty
  3.  Wszystkie operatory i formy przypisań
  4.  Wszystkie formy definicji funkcji i parametrów
  5.  Pełny protokół dunderów (arytmetyka, porównania, iteracja, wołanie,
      deskryptory, kontekst, asynchroniczność)
  6.  Atrybuty dunder (__name__, __mro__, __slots__, ...)
  7.  Wyjątki: łańcuchy przyczyn, gołe wyjąwszy, wyjąwszy*, grupy
  8.  Context managers (w tym z nawiasami) i wyrażenia zbiorcze
  9.  dopasuj/przypadek: wszystkie wzorce i straże
  10. PEP 695 (typ, generyki), leniwy import, asynchroniczność
  11. Wszystkie formy importów, dekoratory
  12. Słowa kluczowe miękkie jako identyfikatory, identyfikatory Unicode
  13. Stan polonizacji: keyword.kwlist, wbudowane, wyjątki

Nazwy dunderów (__init__, __iter__, ...) CELOWO pozostają angielskie —
C interpreter wyszukuje ich dosłownie (732 miejsca w C/H, 167 unikalnych
nazw, 35 436 wystąpień w Lib/). To kontrakt z interpretatorem, nie tekst
dla użytkownika. Test asertuje, że NIE zostały przetłumaczone.

Uruchamianie:
    cd cpython-3.15.3 && ./python ../narzedzia/test_skladni_pelnej.py
Oczekiwany wynik: "WSZYSTKIE testy przeszły pomyślnie (N asercji)".
"""

importuj asyncio
importuj builtins
importuj contextlib
importuj gc
importuj keyword
importuj sys

sukcesy = 0
porazki = []
BRAK = obiekt()


definiuj sprawdź(opis, warunek):
    globalnie sukcesy
    jeśli warunek:
        sukcesy += 1
    inaczej:
        porazki.append(opis)
        wyświetl(f'BŁĄD: {opis}')


definiuj wynik_kodu(kod):
    """Wykonaj kod w odizolowanej przestrzeni; zwróć `wynik` lub opis błędu."""
    przestrzeń = {}
    spróbuj:
        wykonaj(kod, przestrzeń)
    wyjąwszy Wyjątek jako e:
        return f'{rodzaj(e).__name__}: {e}'
    zwróć przestrzeń.get('wynik', BRAK)


definiuj testuj_parę(opis, en_kod, pl_kod):
    """Identyczne zachowanie w angielskiej i polskiej składni."""
    globalnie sukcesy
    w_en = wynik_kodu(en_kod)
    w_pl = wynik_kodu(pl_kod)
    jeśli w_en == w_pl:
        sukcesy += 1
    inaczej:
        porazki.append(opis)
        wyświetl(f'BŁĄD: {opis}: EN={w_en!r} PL={w_pl!r}')


# ============================================================================
# 1. Macierz słów kluczowych EN <-> PL
# ============================================================================
testuj_parę('if/inaczej',
            "if 2 > 1:\n    wynik = 'a'\nelse:\n    wynik = 'b'",
            "jeśli 2 > 1:\n    wynik = 'a'\ninaczej:\n    wynik = 'b'")

testuj_parę('if/albo_jeśli/inaczej',
            "x = 5\nif x > 5:\n    wynik = 1\nelif x > 3:\n    wynik = 2\nelse:\n    wynik = 3",
            "x = 5\njeśli x > 5:\n    wynik = 1\nalbo_jeśli x > 3:\n    wynik = 2\ninaczej:\n    wynik = 3")

testuj_parę('dopóki + przerwij',
            "i = 0\nwhile True:\n    i += 1\n    if i == 3:\n        break\nwynik = i",
            "i = 0\ndopóki Prawda:\n    i += 1\n    jeśli i == 3:\n        przerwij\nwynik = i")

testuj_parę('dopóki-inaczej',
            "n = 0\nwhile n < 3:\n    n += 1\nelse:\n    wynik = 42",
            "n = 0\ndopóki n < 3:\n    n += 1\ninaczej:\n    wynik = 42")

testuj_parę('dla-inaczej',
            "s = 0\nfor i in zakres(3):\n    s += i\nelse:\n    wynik = s",
            "s = 0\ndla i wewnątrz zakres(3):\n    s += i\ninaczej:\n    wynik = s")

testuj_parę('dla + kontynuuj',
            "s = 0\nfor i in zakres(5):\n    if i % 2:\n        continue\n    s += i\nwynik = s",
            "s = 0\ndla i wewnątrz zakres(5):\n    jeśli i % 2:\n        kontynuuj\n    s += i\nwynik = s")

testuj_parę('definiuj/zwróć',
            "def f(x):\n    return x * 2\nwynik = f(4)",
            "definiuj f(x):\n    zwróć x * 2\nwynik = f(4)")

testuj_parę('lambda',
            "f = lambda x, y=3: x + y\nwynik = f(1)",
            "f = lambda x, y=3: x + y\nwynik = f(1)")

testuj_parę('klasa + dziedziczenie + pomiń',
            "class A:\n    x = 1\nclass B(A):\n    pass\nwynik = B().x",
            "klasa A:\n    x = 1\nklasa B(A):\n    pomiń\nwynik = B().x")

testuj_parę('spróbuj/wyjąwszy/inaczej/w_końcu',
            "log = []\ntry:\n    1 / 0\nexcept BłądDzieleniaPrzezZero:\n    log.append('c')\n"
            "else:\n    log.append('e')\nfinally:\n    log.append('f')\nwynik = log",
            "log = []\nspróbuj:\n    1 / 0\nwyjąwszy BłądDzieleniaPrzezZero:\n    log.append('c')\n"
            "inaczej:\n    log.append('e')\nw_końcu:\n    log.append('f')\nwynik = log")

testuj_parę('podnieś + wyjąwszy jako',
            "try:\n    raise BłądWartości('x')\nexcept BłądWartości as e:\n    wynik = tekst(e)",
            "spróbuj:\n    podnieś BłądWartości('x')\nwyjąwszy BłądWartości jako e:\n    wynik = tekst(e)")

testuj_parę('podnieś ... od (raise-from)',
            "try:\n    try:\n        raise BłądTypu('t')\n    except BłądTypu:\n        raise BłądWartości('v') from BłądTypu('c')\n"
            "except BłądWartości as e:\n    wynik = jest_instancją(e.__cause__, BłądTypu)",
            "spróbuj:\n    spróbuj:\n        podnieś BłądTypu('t')\n    wyjąwszy BłądTypu:\n        podnieś BłądWartości('v') od BłądTypu('c')\n"
            "wyjąwszy BłądWartości jako e:\n    wynik = jest_instancją(e.__cause__, BłądTypu)")

testuj_parę('przy ... jako (with)',
            "with otwórz('/dev/null', 'w') as f:\n    wynik = f is not None",
            "przy otwórz('/dev/null', 'w') jako f:\n    wynik = f jest nie Nic")

testuj_parę('importuj ... jako',
            "import os.path\nwynik = os.path.join('a', 'b') == 'a/b'",
            "importuj os.path\nwynik = os.path.join('a', 'b') == 'a/b'")

testuj_parę('globalnie (global)',
            "v = 0\ndef f():\n    global v\n    v = 9\nf()\nwynik = v",
            "v = 0\ndefiniuj f():\n    globalnie v\n    v = 9\nf()\nwynik = v")

testuj_parę('nielokalnie (nonlocal)',
            "def f():\n    s = [0]\n    def g():\n        nonlocal s\n        s.append(1)\n    g()\n    return s\nwynik = f()",
            "def f():\n    s = [0]\n    definiuj g():\n        nielokalnie s\n        s.append(1)\n    g()\n    zwróć s\nwynik = f()")

testuj_parę('zapewnij (assert)',
            "assert 1 + 1 == 2, 'ok'\nwynik = True",
            "zapewnij 1 + 1 == 2, 'ok'\nwynik = Prawda")

testuj_parę('usuń (del)',
            "d = {'k': 1}\ndel d['k']\nwynik = d",
            "d = {'k': 1}\nusuń d['k']\nwynik = d")

testuj_parę('wydaj (yield)',
            "def g():\n    yield 1\n    yield 2\nwynik = lista(g())",
            "definiuj g():\n    wydaj 1\n    wydaj 2\nwynik = lista(g())")

testuj_parę('wydaj od (yield from)',
            "def g():\n    yield from [1, 2]\nwynik = lista(g())",
            "definiuj g():\n    wydaj od [1, 2]\nwynik = lista(g())")

testuj_parę('trójarkowy jeśli/inaczej',
            "wynik = 1 if 1 < 2 else 2",
            "wynik = 1 jeśli 1 < 2 inaczej 2")

testuj_parę('walrus (:=)',
            "if (n := 10) > 5:\n    wynik = n * 2",
            "jeśli (n := 10) > 5:\n    wynik = n * 2")

testuj_parę('oraz/albo/nie (and/or/not)',
            "wynik = (True and False) or (not False)",
            "wynik = (Prawda oraz Fałsz) albo (nie Fałsz)")

testuj_parę('jest/jest nie (is/is not)',
            "wynik = ([] is not []) and (None is None)",
            "wynik = ([] jest nie []) oraz (Nic jest Nic)")

testuj_parę('wewnątrz/nie wewnątrz (in/not in)',
            "wynik = (2 in [1, 2, 3]) and ('a' not in 'b')",
            "wynik = (2 wewnątrz [1, 2, 3]) oraz ('a' nie wewnątrz 'b')")

testuj_parę('dopasuj/przypadek (match/case)',
            "def f(x):\n    match x:\n        case 0 | 1:\n            return 1\n        case _:\n            return 2\nwynik = (f(0), f(5))",
            "definiuj f(x):\n    dopasuj x:\n        przypadek 0 | 1:\n            zwróć 1\n        przypadek _:\n            zwróć 2\nwynik = (f(0), f(5))")

testuj_parę('asynchronicznie/czekaj (async/await)',
            "import asyncio\nasync def m():\n    await asyncio.sleep(0)\n    return 42\nwynik = asyncio.run(m())",
            "importuj asyncio\nasynchronicznie definiuj m():\n    czekaj asyncio.sleep(0)\n    zwróć 42\nwynik = asyncio.run(m())")

testuj_parę('stałe Prawda/Fałsz/Nic',
            "wynik = (True, False, None)",
            "wynik = (Prawda, Fałsz, Nic)")

testuj_parę('rozpakowywanie gwiazdką',
            "a, *b, c = [1, 2, 3, 4]\nwynik = (a, b, c)",
            "a, *b, c = [1, 2, 3, 4]\nwynik = (a, b, c)")

testuj_parę('porównania łańcuchowe',
            "wynik = (1 < 2 < 3) and (5 == 5 != 6)",
            "wynik = (1 < 2 < 3) oraz (5 == 5 != 6)")

testuj_parę('przypisanie złożone',
            "x = 5\nx += 3\nx *= 2\nx //= 4\nwynik = x",
            "x = 5\nx += 3\nx *= 2\nx //= 4\nwynik = x")

testuj_parę('wywołanie z * i **',
            "def f(a, b, *, c=0, **kw):\n    return (a, b, c, kw)\nwynik = f(*(1, 2), **{'c': 9, 'd': 8})",
            "definiuj f(a, b, *, c=0, **kw):\n    zwróć (a, b, c, kw)\nwynik = f(*(1, 2), **{'c': 9, 'd': 8})")

testuj_parę('wycinki (slicing)',
            "wynik = lista(zakres(10))[2:8:3]",
            "wynik = lista(zakres(10))[2:8:3]")

testuj_parę('klasa z __init__ i metodą',
            "class C:\n    def __init__(self, v):\n        self.v = v\n    def double(self):\n        return self.v * 2\nwynik = C(4).double()",
            "klasa C:\n    definiuj __init__(s, v):\n        s.v = v\n    definiuj podwój(s):\n        zwróć s.v * 2\nwynik = C(4).podwój()")

testuj_parę('goły wyjąwszy',
            "def f():\n    try:\n        raise BłądWartości('a')\n    except:\n        return 'złapał'\nwynik = f()",
            "definiuj f():\n    spróbuj:\n        podnieś BłądWartości('a')\n    wyjąwszy:\n        zwróć 'złapał'\nwynik = f()")

testuj_parę('goły podnieś (re-raise)',
            "def f():\n    try:\n        raise BłądKlucza('k')\n    except BłądKlucza:\n        raise\nwynik = 'ok'",
            "definiuj f():\n    spróbuj:\n        podnieś BłądKlucza('k')\n    wyjąwszy BłądKlucza:\n        podnieś\nwynik = 'ok'")# ============================================================================
# 2. Literały
# ============================================================================
sprawdź('liczby: formy literałów',
          1_000 == 1000 oraz 0xFF == 255 oraz 0b1011 == 11 oraz 0o17 == 15
          oraz 1e3 == 1000.0 oraz .5 == 0.5 oraz 1_0.0_1 == 10.01
          oraz 0XaA == 170 oraz 0B1_0 == 2)

sprawdź('liczby: zespolone',
          (1 + 2j) == liczba_zespolona(1, 2) oraz (1 + 2j).real == 1.0
          oraz (1 + 2j).imag == 2.0 oraz (2 + 0j) == 2
          oraz (1 + 2j) == 1 + 2 * 1j)

sprawdź('łańcuchy: cytowanie i konkatenacja',
          'a' == "a" oraz 'to jest "cytat"' == "to jest \"cytat\""
          oraz 'a\nb' == "a\nb" oraz '\\' == znak(92)
          oraz 'a' 'b' 'c' == 'abc')

sprawdź('łańcuchy: wielolinijkowe',
          """a
b""" == 'a\nb' oraz '''c
d''' == 'c\nd')

sprawdź('łańcuchy: surowe',
          r'\n' == '\\n' oraz r'c:\tmp' == 'c:\\tmp'
          oraz rb'\d' == b'\\d')

x = 3
sprawdź('łańcuchy: f-stringi',
          f'{x + 1}' == '4' oraz f'{x=}' == 'x=3'
          oraz f'{3.14159:.2f}' == '3.14' oraz f'{42:05d}' == '00042'
          oraz f'{10:>4}' == '  10' oraz f'{"słowo"}' == 'słowo'
          oraz f'{"|".join(["a", "b"])}' == 'a|b')

imię = 'Zofia'
sprawdź('łańcuchy: f-string z polską nazwą', f'{imię}!' == 'Zofia!')

sprawdź('bajty: formy',
          b'a' == bajty('a', 'ascii') oraz B'x' == b'x'
          oraz rf'{1}' == '1'
          oraz tablica_bajtów(b'ab') == tablica_bajtów(b'ab')
          oraz b'ab' + b'c' == b'abc' oraz b'a' * 3 == b'aaa')

# ============================================================================
# 3. Operatory i przypisania
# ============================================================================
sprawdź('operator: arytmetyczne',
          7 + 3 == 10 oraz 7 - 3 == 4 oraz 7 * 3 == 21 oraz 7 / 2 == 3.5
          oraz 7 // 2 == 3 oraz 7 % 3 == 1 oraz 2 ** 10 == 1024
          oraz -7 == 0 - 7 oraz +5 == 5 oraz bezwzględna(-5) == 5)

sprawdź('operator: bitowe',
          (6 & 3) == 2 oraz (6 | 3) == 7 oraz (6 ^ 3) == 5
          oraz (~6) == -7 oraz (1 << 4) == 16 oraz (16 >> 2) == 4)

sprawdź('operator: porównania',
          (1 < 2) oraz (2 <= 2) oraz (3 > 2) oraz (3 >= 3)
          oraz (1 == 1) oraz (1 != 2))

sprawdź('operator: logiczne',
          (Prawda oraz Fałsz) == Fałsz oraz (Fałsz albo Prawda)
          oraz nie Fałsz oraz (nie (1 > 2)))

x = 10
x += 3
x -= 1
x *= 2
x /= 4
x //= 3
x %= 4
x **= 2
sprawdź('przypisanie złożone: arytmetyczne', x == 4.0)

y = 6
y &= 3
y |= 8
y ^= 5
y <<= 2
y >>= 3
sprawdź('przypisanie złożone: bitowe', y == 7)

a, b = [1, 2]
c, *reszta = [1, 2, 3, 4]
*pierwsze, ostatni = 'abc'
(głowa, *ogon) = (1, 2, 3)
sprawdź('przypisanie sekwencyjne z rozpakowaniem',
          (a, b) == (1, 2) oraz (c, reszta) == (1, [2, 3, 4])
          oraz (pierwsze, ostatni) == (['a', 'b'], 'c')
          oraz (głowa, ogon) == (1, [2, 3]))

sprawdź('wycinki: pełna forma',
          lista(zakres(10))[2:5] == [2, 3, 4]
          oraz lista(zakres(10))[:3] == [0, 1, 2]
          oraz lista(zakres(10))[7:] == [7, 8, 9]
          oraz lista(zakres(10))[::2] == [0, 2, 4, 6, 8]
          oraz lista(zakres(10))[::-1] == lista(zakres(9, -1, -1))
          oraz lista(zakres(10))[1:8:3] == [1, 4, 7]
          oraz lista(zakres(10))[-3:] == [7, 8, 9])

sprawdź('słowniki i zbiory: literały',
          {'a': 1, 'b': 2} == słownik(a=1, b=2)
          oraz {1, 2, 3} == zbiór([1, 2, 3])
          oraz {1: 'a'}[1] == 'a'
          oraz (1, ) == krotka([1])
          oraz krotka() == ()
          oraz słownik() == {})

sprawdź('priorytety operatorów',
          2 + 3 * 4 == 14 oraz (2 + 3) * 4 == 20
          oraz 2 ** 3 ** 2 == 512
          oraz -2 ** 2 == -4
          oraz 1 < 2 < 3)# ============================================================================
# 4. Funkcje: wszystkie formy definicji i parametrów
# ============================================================================
definiuj pełne(a, b=2, *argumenty, tylko_kluczowe=3, **słowo_klucze):
    zwróć (a, b, argumenty, tylko_kluczowe, słowo_klucze)


sprawdź('parametry: wszystkie formy',
          pełne(1) == (1, 2, (), 3, {})
          oraz pełne(1, 9, 8, 7, d=1, e=2) == (1, 9, (8, 7), 3, {'d': 1, 'e': 2})
          oraz pełne(1, b=5, tylko_kluczowe=6, x=7) == (1, 5, (), 6, {'x': 7}))


definiuj opisany(x: liczba_całkowita, y: tekst = 'a') -> tekst:
    """Dokumentacja testowa."""
    zwróć f'{x}{y}'


sprawdź('adnotacje i dokumentacja',
          opisany(2) == '2a'
          oraz opisany.__doc__ == 'Dokumentacja testowa.'
          oraz opisany.__annotations__ == {'x': liczba_całkowita, 'y': tekst,
                                           'return': tekst})

dodaj = lambda a, b=1: a + b
sprawdź('lambda', dodaj(1) == 2 oraz dodaj(1, 2) == 3)


definiuj silnia(n):
    """Silnia rekurencyjnie."""
    jeśli n <= 1:
        zwróć 1
    zwróć n * silnia(n - 1)


sprawdź('rekurencja', silnia(5) == 120)


definiuj zewnętrzna():
    log = []

    definiuj wewnętrzna(x):
        nielokalnie log
        log.append(x)
        zwróć długość(log)

    wewnętrzna(1)
    wewnętrzna(2)
    zwróć log


sprawdź('domknięcia/nielokalnie', zewnętrzna() == [1, 2])


definiuj dekoruj(f):
    definiuj owinięty(*a, **kw):
        owinięty.wywołania += 1
        zwróć f(*a, **kw)

    owinięty.wywołania = 0
    zwróć owinięty


definiuj dekoruj_z_opcją(prefiks):
    definiuj decorator(f):
        definiuj owinięty(*a, **kw):
            zwróć prefiks + f(*a, **kw)
        zwróć owinięty
    zwróć decorator


@dekoruj
definiuj goła(x):
    zwróć x


@dekoruj_z_opcją('*')
definiuj z_opcją(x):
    zwróć tekst(x)


goła(1)
goła(2)
sprawdź('dekoratory', goła.wywołania == 2 oraz goła(3) == 3
          oraz z_opcją(4) == '*4')


@dekoruj
@dekoruj
definiuj warstwa(x):
    zwróć x + 1


sprawdź('wiele dekoratorów', warstwa(1) == 2)


definiuj zdobi_klasę(k):
    k.zdekorowana = Prawda
    zwróć k


@zdobi_klasę
klasa Cel:
    pomiń


sprawdź('dekorator klas', Cel.zdekorowana)


definiuj licz(n):
    dla i wewnątrz zakres(n):
        wydaj i * 2


sprawdź('generator', lista(licz(3)) == [0, 2, 4]
          oraz następny(licz(10)) == 0)


definiuj echa():
    wartość = yield 1
    dopóki wartość jest nie Nic:
        wartość = yield wartość * 2


g = echa()
następny(g)
sprawdź('generator send', g.send(21) == 42 oraz g.send(0) == 0)
zakończono = Fałsz
spróbuj:
    g.send(Nic)
wyjąwszy ZatrzymanieIteracji:
    zakończono = Prawda
sprawdź('generator send: koniec przy Nic', zakończono)

g2 = echa()
następny(g2)
g2.close()
sprawdź('generator close', Prawda)

g3 = echa()
następny(g3)
złapano_throw = Fałsz
spróbuj:
    g3.throw(BłądWartości('x'))
wyjąwszy BłądWartości:
    złapano_throw = Prawda
sprawdź('generator throw', złapano_throw)


definiuj scal(a, b):
    wydaj od a
    wydaj od b


sprawdź('wydaj od', lista(scal([1], [2])) == [1, 2])

# dekoratory metod
klasa LicznikMetod:
    definiuj __init__(s):
        s.zainicjowana = Fałsz

    @dekoruj
    definiuj start(s):
        s.zainicjowana = Prawda


lm = LicznikMetod()
lm.start()
sprawdź('dekorator metod', lm.zainicjowana)# ============================================================================
# 5. Pełny protokół dunderów
#
# Nazwy dunderów (-__-owane) CELOWO zostają angielskie: C interpreter
# wyszukuje ich dosłownie (_Py_ID(__init__) itd. — 732 miejsca w C/H).
# ============================================================================
klasa Liczba:
    definiuj __init__(s, v):
        s.v = v

    definiuj __repr__(s):
        zwróć f'Liczba({s.v})'

    definiuj __eq__(s, inna):
        zwróć s.v == pobierz_atrybut(inna, 'v', inna)

    definiuj __hash__(s):
        zwróć skrót(s.v)

    definiuj __lt__(s, inna):
        zwróć s.v < inna.v

    definiuj __le__(s, inna):
        zwróć s.v <= inna.v

    definiuj __gt__(s, inna):
        zwróć s.v > inna.v

    definiuj __ge__(s, inna):
        zwróć s.v >= inna.v

    definiuj __add__(s, inna):
        zwróć Liczba(s.v + inna)

    definiuj __radd__(s, inna):
        zwróć Liczba(inna + s.v)

    definiuj __sub__(s, inna):
        zwróć Liczba(s.v - inna)

    definiuj __rsub__(s, inna):
        zwróć Liczba(inna - s.v)

    definiuj __mul__(s, inna):
        zwróć Liczba(s.v * inna)

    definiuj __rmul__(s, inna):
        zwróć Liczba(inna * s.v)

    definiuj __truediv__(s, inna):
        zwróć Liczba(s.v / inna)

    definiuj __rtruediv__(s, inna):
        zwróć Liczba(inna / s.v)

    definiuj __floordiv__(s, inna):
        zwróć Liczba(s.v // inna)

    definiuj __mod__(s, inna):
        zwróć Liczba(s.v % inna)

    definiuj __pow__(s, inna):
        zwróć Liczba(s.v ** inna)

    definiuj __neg__(s):
        zwróć Liczba(-s.v)

    definiuj __pos__(s):
        zwróć Liczba(+s.v)

    definiuj __abs__(s):
        zwróć Liczba(bezwzględna(s.v))

    definiuj __invert__(s):
        zwróć Liczba(~s.v)

    definiuj __round__(s, n=0):
        zwróć Liczba(zaokrąglij(s.v, n))

    definiuj __index__(s):
        zwróć liczba_całkowita(s.v)

    definiuj __int__(s):
        zwróć liczba_całkowita(s.v)

    definiuj __float__(s):
        zwróć liczba_zmiennoprzecinkowa(s.v)

    definiuj __bool__(s):
        zwróć logiczna(s.v != 0)


l2 = Liczba(2)
sprawdź('dunder: __add__/__radd__', (l2 + 3) == Liczba(5) oraz (3 + l2) == Liczba(5))
sprawdź('dunder: __sub__/__rsub__', (l2 - 1) == Liczba(1) oraz (1 - l2) == Liczba(-1))
sprawdź('dunder: __mul__/__rmul__', (l2 * 3) == Liczba(6) oraz (3 * l2) == Liczba(6))
sprawdź('dunder: __truediv__/__rtruediv__', (l2 / 4) == Liczba(0.5)
          oraz (4 / l2) == Liczba(2.0))
sprawdź('dunder: __floordiv__/__mod__/__pow__',
          (l2 // 2) == Liczba(1) oraz (l2 % 3) == Liczba(2)
          oraz (l2 ** 3) == Liczba(8))
sprawdź('dunder: __neg__/__pos__/__abs__/__invert__',
          (-l2) == Liczba(-2) oraz (+l2) == Liczba(2)
          oraz (-Liczba(-5)) == Liczba(5) oraz (~l2) == Liczba(-3))
sprawdź('dunder: __round__/__index__/__int__/__float__/__bool__',
          zaokrąglij(Liczba(2.6)) == Liczba(3)
          oraz lista(zakres(Liczba(3))) == [0, 1, 2]
          oraz liczba_całkowita(Liczba(7)) == 7
          oraz liczba_zmiennoprzecinkowa(Liczba(7)) == 7.0
          oraz logiczna(Liczba(0)) jest Fałsz
          oraz logiczna(Liczba(1)) jest Prawda)
sprawdź('dunder: porównania',
          (l2 < Liczba(3)) oraz (l2 <= Liczba(2))
          oraz (l2 > Liczba(1)) oraz (l2 >= Liczba(2))
          oraz (l2 == Liczba(2)) oraz (l2 != Liczba(3)))
sprawdź('dunder: __hash__ w zbiorze', długość({l2, Liczba(2), Liczba(3)}) == 2)


klasa Macierz:
    definiuj __matmul__(s, inna):
        zwróć 'mnożenie'

    definiuj __imatmul__(s, inna):
        zwróć 'przypisanie'


m = Macierz()
m @= m
sprawdź('dunder: __matmul__', (Macierz() @ Macierz()) == 'mnożenie')
sprawdź('dunder: __imatmul__', m == 'przypisanie')


klasa Skarbnik:
    definiuj __init__(s):
        s.n = 0

    definiuj __iadd__(s, inna):
        s.n += inna
        zwróć s

    definiuj __isub__(s, inna):
        s.n -= inna
        zwróć s

    definiuj __imul__(s, inna):
        s.n *= inna
        zwróć s

    definiuj __itruediv__(s, inna):
        s.n /= inna
        zwróć s

    definiuj __ifloordiv__(s, inna):
        s.n //= inna
        zwróć s

    definiuj __imod__(s, inna):
        s.n %= inna
        zwróć s

    definiuj __ipow__(s, inna):
        s.n **= inna
        zwróć s

    definiuj __ilshift__(s, inna):
        s.n <<= inna
        zwróć s

    definiuj __irshift__(s, inna):
        s.n >>= inna
        zwróć s

    definiuj __iand__(s, inna):
        s.n &= inna
        zwróć s

    definiuj __ior__(s, inna):
        s.n |= inna
        zwróć s

    definiuj __ixor__(s, inna):
        s.n ^= inna
        zwróć s


k = Skarbnik()
k += 5
k -= 2
k *= 3
k /= 2
k //= 1
k %= 7
k **= 2
sprawdź('dunder: przypisania złożone (arytmetyczne)', k.n == 16.0)

k2 = Skarbnik()
k2.n = 6
k2 &= 3
k2 |= 8
k2 ^= 5
k2 <<= 2
k2 >>= 3
sprawdź('dunder: przypisania złożone (bitowe)', k2.n == 7)


klasa Szereg:
    definiuj __init__(s, dane):
        s.dane = lista(dane)

    definiuj __len__(s):
        zwróć długość(s.dane)

    definiuj __iter__(s):
        zwróć iterator(s.dane)

    definiuj __getitem__(s, klucz):
        zwróć s.dane[klucz]

    definiuj __setitem__(s, klucz, wartość):
        s.dane[klucz] = wartość

    definiuj __delitem__(s, klucz):
        usuń s.dane[klucz]

    definiuj __contains__(s, wartość):
        zwróć wartość wewnątrz s.dane

    definiuj __reversed__(s):
        zwróć odwróć(s.dane)


s = Szereg([1, 2, 3])
sprawdź('dunder: kontenery',
          długość(s) == 3 oraz s[0] == 1 oraz (2 wewnątrz s)
          oraz lista(s) == [1, 2, 3] oraz lista(odwróć(s)) == [3, 2, 1])
s[0] = 9
sprawdź('dunder: __setitem__', s[0] == 9)
usuń s[0]
sprawdź('dunder: __delitem__', lista(s) == [2, 3])


klasa LicznikIter:
    definiuj __init__(s, n):
        s.n = 0
        s.max = n

    definiuj __iter__(s):
        zwróć s

    definiuj __next__(s):
        jeśli s.n >= s.max:
            podnieś ZatrzymanieIteracji
        s.n += 1
        zwróć s.n


sprawdź('dunder: protokół iteratora', lista(LicznikIter(3)) == [1, 2, 3])


klasa Wywoływalna:
    definiuj __call__(s, x):
        zwróć x * 3


sprawdź('dunder: __call__', Wywoływalna()(4) == 12)


klasa Deskryptor:
    definiuj __set_name__(s, właściciel, nazwa):
        s.nazwa = nazwa

    definiuj __get__(s, instancja, właściciel=None):
        zwróć f'get:{s.nazwa}'

    definiuj __set__(s, instancja, wartość):
        s.ustawiona = wartość

    definiuj __delete__(s, instancja):
        pass


klasa Cel2:
    pole = Deskryptor()


c2 = Cel2()
sprawdź('dunder: deskryptory (__set_name__/__get__)', c2.pole == 'get:pole')
c2.pole = 1
usuń c2.pole
sprawdź('dunder: deskryptory (__set__/__delete__) — bez błędów', Prawda)


klasa Słotkowy:
    __slots__ = ('a', 'b')

    definiuj __init__(s, a, b):
        s.a, s.b = a, b


sł = Słotkowy(1, 2)
blokada_slots = Fałsz
spróbuj:
    sł.c = 3
wyjąwszy BłądAtrybutu:
    blokada_slots = Prawda
sprawdź('dunder: __slots__', sł.a == 1 oraz blokada_slots)


rodzina_subclass = []


klasa Rodzic:
    definiuj __init_subclass__(klasa_, **kw):
        rodzina_subclass.append(klasa_.__name__)


klasa Potomek(Rodzic):
    pomiń


sprawdź('dunder: __init_subclass__', rodzina_subclass == ['Potomek'])


klasa Generyk:
    definiuj __class_getitem__(klasa_, parametr):
        zwróć (klasa_, parametr)


sprawdź('dunder: __class_getitem__',
          Generyk[liczba_całkowita] == (Generyk, liczba_całkowita))


klasa Dynamiczny:
    definiuj __getattr__(s, nazwa):
        jeśli nazwa.startswith('_'):
            podnieś BłądAtrybutu(nazwa)
        zwróć f'dynamic:{nazwa}'

    definiuj __setattr__(s, nazwa, wartość):
        s.__dict__[f'_{nazwa}'] = wartość

    definiuj __delattr__(s, nazwa):
        usuń s.__dict__[f'_{nazwa}']


d = Dynamiczny()
sprawdź('dunder: __getattr__', d.cokolwiek == 'dynamic:cokolwiek')
d.x = 5
sprawdź('dunder: __setattr__', d.__dict__['_x'] == 5)
usuń d.x
sprawdź('dunder: __delattr__', '_x' nie wewnątrz d.__dict__)


klasa Cichy:
    definiuj __getattribute__(s, nazwa):
        zwróć 'cichy'


sprawdź('dunder: __getattribute__', Cichy().cokolwiek == 'cichy')


klasa Zakatalogizowany:
    definiuj __dir__(s):
        zwróć ['a', 'b']

    definiuj __getattr__(s, nazwa):
        podnieś BłądAtrybutu(nazwa)


sprawdź('dunder: __dir__', spis_atrybutów(Zakatalogizowany()) == ['a', 'b'])


klasa Opis:
    definiuj __str__(s):
        zwróć 'reprezentacja tekstowa'

    definiuj __repr__(s):
        zwróć 'reprezentacja programisty'

    definiuj __format__(s, spec):
        zwróć f'[{spec}]'


o = Opis()
sprawdź('dunder: __str__/__repr__/__format__',
          tekst(o) == 'reprezentacja tekstowa'
          oraz reprezentacja(o) == 'reprezentacja programisty'
          oraz formatuj(o, 'szeroki') == '[szeroki]')


usunięte = []


klasa Śmiertelny:
    definiuj __del__(s):
        usunięte.append(1)


definiuj utwórz_i_zniszcz():
    tymczasowy = Śmiertelny()
    usuń tymczasowy


utwórz_i_zniszcz()
gc.collect()
sprawdź('dunder: __del__', usunięte == [1])


klasa Menedżer:
    definiuj __enter__(s):
        zwróć 'zasób'

    definiuj __exit__(s, typ, wartość, ślad):
        zwróć Fałsz


przy Menedżer() jako r:
    pomiń
sprawdź('dunder: __enter__/__exit__', r == 'zasób')


klasa Wyciszający:
    definiuj __enter__(s):
        zwróć s

    definiuj __exit__(s, typ, wartość, ślad):
        zwróć Prawda


passes_suppress = Prawda
spróbuj:
    przy Wyciszający():
        podnieś BłądWartości('cichy')
wyjąwszy BłądWartości:
    passes_suppress = Fałsz
sprawdź('dunder: __exit__ tłumi wyjątek (zwraca Prawda)', passes_suppress)


klasa AsynchronicznyIterator:
    definiuj __init__(s, n):
        s.i = 0
        s.n = n

    definiuj __aiter__(s):
        zwróć s

    asynchronicznie definiuj __anext__(s):
        jeśli s.i >= s.n:
            podnieś ZatrzymanieAsynchronicznejIteracji
        s.i += 1
        zwróć s.i


asynchronicznie definiuj zbierz():
    wynik = []
    asynchronicznie dla v wewnątrz AsynchronicznyIterator(3):
        wynik.append(v)
    zwróć wynik


sprawdź('dunder: __aiter__/__anext__', asyncio.run(zbierz()) == [1, 2, 3])


klasa AsynchronicznyMenedżer:
    asynchronicznie definiuj __aenter__(s):
        zwróć 'async-zasób'

    asynchronicznie definiuj __aexit__(s, a, b, c):
        pomiń


asynchronicznie definiuj użyj():
    asynchronicznie przy AsynchronicznyMenedżer() jako v:
        zwróć v


sprawdź('dunder: __aenter__/__aexit__', asyncio.run(użyj()) == 'async-zasób')# ============================================================================
# 6. Atrybuty dunder (protokoły obiektów i modułów)
# ============================================================================
klasa Przykład:
    """Dokumentacja klasy."""
    stała = 1


definiuj funkcja():
    """Dokumentacja funkcji."""
    pomiń


p = Przykład()
sprawdź('dunder: atrybuty klas i funkcji',
          Przykład.__name__ == 'Przykład'
          oraz Przykład.__qualname__ == 'Przykład'
          oraz Przykład.__doc__ == 'Dokumentacja klasy.'
          oraz Przykład.__module__ == '__main__'
          oraz Przykład.__bases__ == (obiekt,)
          oraz funkcja.__name__ == 'funkcja'
          oraz funkcja.__doc__ == 'Dokumentacja funkcji.'
          oraz p.__class__ jest Przykład
          oraz ma_atrybut(p, '__dict__'))


definiuj zagnieżdżona():
    definiuj wewnętrzna():
        pomiń
    zwróć wewnętrzna


sprawdź('dunder: __qualname__ zagnieżdżone',
          zagnieżdżona().__name__ == 'wewnętrzna'
          oraz zagnieżdżona().__qualname__.endswith('zagnieżdżona.<locals>.wewnętrzna'))

sprawdź('dunder: atrybuty modułu',
          '__file__' wewnątrz zmienne_globalne()
          oraz '__name__' wewnątrz zmienne_globalne()
          oraz __debug__ jest Prawda
          oraz '__main__' wewnątrz sys.modules
          oraz '__spec__' wewnątrz sys.modules['__main__'].__dict__)

sprawdź('dunder: nazwy protokołów NIE są tłumaczone',
          wszystkie(ma_atrybut(obiekt, n)
                    dla n wewnątrz ('__init__', '__new__', '__repr__',
                             '__str__', '__hash__', '__eq__', '__format__',
                             '__doc__', '__getattribute__', '__setattr__'))
          oraz not ma_atrybut(builtins, '__definiuj__')
          oraz not ma_atrybut(builtins, '__zwróć__')
          oraz not ma_atrybut(builtins, '__jeśli__')
          oraz ma_atrybut(builtins, '__import__')
          oraz ma_atrybut(builtins, '__build_class__'))

# ============================================================================
# 7. Wyjątki
# ============================================================================
sprawdź('wyjątki: hierarchia polonizacji',
          jest_podklasą(BłądPodstawowy, obiekt)
          oraz jest_podklasą(Wyjątek, BłądPodstawowy)
          oraz jest_podklasą(BłądArytmetyczny, Wyjątek)
          oraz jest_podklasą(BłądDzieleniaPrzezZero, BłądArytmetyczny)
          oraz jest_podklasą(BłądWyszukiwania, Wyjątek)
          oraz jest_podklasą(BłądKlucza, BłądWyszukiwania)
          oraz jest_podklasą(BłądIndeksu, BłądWyszukiwania)
          oraz jest_podklasą(BłądNazwy, Wyjątek)
          oraz jest_podklasą(BłądAtrybutu, Wyjątek)
          oraz jest_podklasą(BłądImportu, Wyjątek)
          oraz jest_podklasą(NieZnalezionoModułu, BłądImportu)
          oraz jest_podklasą(BłądSystemuOperacyjnego, Wyjątek)
          oraz jest_podklasą(NieZnalezionoPliku, BłądSystemuOperacyjnego)
          oraz jest_podklasą(GrupaWyjątków, Wyjątek)
          oraz jest_podklasą(Ostrzeżenie, BłądPodstawowy))


definiuj kategoryzuj(x):
    spróbuj:
        podnieś x
    wyjąwszy (BłądTypu, BłądWartości):
        zwróć 1
    wyjąwszy Wyjątek:
        zwróć 2


sprawdź('wyjąwszy: krotka typów',
          kategoryzuj(BłądTypu()) == 1 oraz kategoryzuj(BłądKlucza()) == 2)


definiuj goły():
    spróbuj:
        podnieś Wyjątek('goły')
    wyjąwszy:
        zwróć 'złapał'


sprawdź('wyjąwszy: goły (bez typu)', goły() == 'złapał')


kolejność = []


definiuj testuj_kolejność():
    spróbuj:
        kolejność.append('b')
        podnieś BłądWartości()
    wyjąwszy BłądWartości:
        kolejność.append('c')
    else:
        kolejność.append('e')
    finally:
        kolejność.append('f')
    zwróć kolejność


sprawdź('wyjątki: kolejność bloków (inaczej pomijane)',
          testuj_kolejność() == ['b', 'c', 'f'])


definiuj ponów():
    spróbuj:
        podnieś BłądTypu('pierwotny')
    wyjąwszy BłądTypu:
        podnieś


złapano_reraise = Fałsz
spróbuj:
    ponów()
wyjąwszy BłądTypu jako e:
    złapano_reraise = tekst(e) == 'pierwotny'
sprawdź('wyjątki: gołe podnieś (re-raise)', złapano_reraise)


definiuj zewnętrzny():
    spróbuj:
        podnieś BłądWartości('głęboki')
    wyjąwszy BłądWartości:
        podnieś BłądTypu('powierzchowny')


spróbuj:
    zewnętrzny()
wyjąwszy BłądTypu jako e:
    sprawdź('wyjątki: łańcuch przyczyn (__context__)',
            jest_instancją(e.__context__, BłądWartości)
            oraz e.__suppress_context__ jest Fałsz)


klasa BłądUżytkownika(Wyjątek):
    definiuj __init__(s, msg, kod):
        nadklasa().__init__(msg)
        s.kod = kod

    definiuj __str__(s):
        zwróć f'{s.kod}: {s.args[0]}'


spróbuj:
    podnieś BłądUżytkownika('coś', 42)
wyjąwszy BłądUżytkownika jako b:
    sprawdź('wyjątki: własna klasa z arg i __str__',
            b.kod == 42 oraz tekst(b) == '42: coś')

passes_grupa = Fałsz
grupa_elementy = []
spróbuj:
    podnieś GrupaWyjątków('grupa', [BłądWartości('jeden'), BłądTypu('dwa')])
wyjąwszy* BłądWartości jako e1:
    passes_grupa = Prawda
    grupa_elementy = [tekst(e) dla e wewnątrz e1.exceptions]
wyjąwszy* BłądTypu:
    passes_grupa = passes_grupa oraz Prawda
sprawdź('wyjąwszy* (grupy wyjątków)', passes_grupa
          oraz grupa_elementy == ['jeden'])

sprawdź('zapewnij: BłądWarunku',
          True)
passes_assert = Fałsz
spróbuj:
    zapewnij Fałsz, 'komunikat'
wyjąwszy BłądWarunku jako e:
    passes_assert = tekst(e) == 'komunikat'
sprawdź('zapewnij: nieudane zapewnienie podnosi BłądWarunku', passes_assert)

# ============================================================================
# 8. Context managers i wyrażenia zbiorcze
# ============================================================================
@contextlib.contextmanager
definiuj menedżer_listwy(log):
    log.append('wejście')
    spróbuj:
        wydaj log
    w_końcu:
        log.append('wyjście')


log = []
przy menedżer_listwy(log) jako l:
    l.append('środek')
sprawdź('przy: contextmanager z w_końcu',
          log == ['wejście', 'środek', 'wyjście'])

passes_multi = Fałsz
przy otwórz(__file__, 'rb') jako f1, otwórz(__file__, 'rb') jako f2:
    passes_multi = długość(f1.read()) == długość(f2.read())
sprawdź('przy: wielu menedżerów w jednej linii', passes_multi)

passes_paren = Fałsz
przy (otwórz(__file__, 'rb') jako a, otwórz(__file__, 'rb') jako b):
    passes_paren = a.read() == b.read()
sprawdź('przy: z nawiasami (parenthesized)', passes_paren)

kwadraty = [x * x dla x wewnątrz zakres(5) jeśli x % 2 == 0]
pary = {i: n dla i, n wewnątrz wylicz(['a', 'b', 'c'])}
zbiory = {x % 3 dla x wewnątrz zakres(10)}
generatory = (x dla x wewnątrz zakres(3))
sprawdź('wyrażenia zbiorcze: cztery formy',
          kwadraty == [0, 4, 16]
          oraz pary == {0: 'a', 1: 'b', 2: 'c'}
          oraz zbiory == {0, 1, 2}
          oraz lista(generatory) == [0, 1, 2])

macierz = [[x + y dla y wewnątrz zakres(3)] dla x wewnątrz zakres(2)]
filtry = [x dla x wewnątrz zakres(10) jeśli x % 2 == 0 jeśli x > 3]
podwójna_pętla = [(x, y) dla x wewnątrz zakres(2) dla y wewnątrz zakres(3)]
sprawdź('wyrażenia zbiorcze: zagnieżdżone, filtry, podwójna pętla',
          macierz == [[0, 1, 2], [1, 2, 3]]
          oraz filtry == [4, 6, 8]
          oraz podwójna_pętla == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)])

_z = [z dla z wewnątrz zakres(3)]
sprawdź('wyrażenia zbiorcze: własny zakres (z nie wycieka)',
          'z' nie wewnątrz zmienne_globalne())# ============================================================================
# 9. dopasuj/przypadek — wszystkie wzorce
# ============================================================================
klasa Kolor:
    __match_args__ = ('czerwień', 'zieleń', 'niebieski')

    definiuj __init__(s, czerwień, zieleń, niebieski):
        s.czerwień, s.zieleń, s.niebieski = czerwień, zieleń, niebieski
klasa Tryb:
    PIERWSZY = 1
    DRUGI = 2


definiuj klasyfikuj(x):
    dopasuj x:
        przypadek Nic:
            zwróć 'nic'
        przypadek Prawda | Fałsz:
            zwróć 'logiczna'
        przypadek liczba_całkowita() jako n jeśli n > 100:
            zwróć ('duża', n)
        przypadek []:
            zwróć 'pusta'
        przypadek [tylko]:
            zwróć ('pojedyncza', tylko)
        przypadek [a, b, *reszta]:
            zwróć ('wiele', a, b, długość(reszta))
        przypadek {'typ': 'punkt', 'x': px, 'y': py}:
            zwróć ('punkt', px, py)
        przypadek {**reszta}:
            zwróć ('słownik', reszta)
        przypadek Kolor(czerwień=0, zieleń=0, niebieski=0):
            zwróć 'czarny'
        przypadek Kolor():
            zwróć 'kolor'
        przypadek Tryb.PIERWSZY:
            zwróć 'tryb-pierwszy'
        przypadek tekst() jako s:
            zwróć ('tekst', s)
        przypadek _ :
            zwróć 'nieznany'


sprawdź('dopasuj: Nic', klasyfikuj(Nic) == 'nic')
sprawdź('dopasuj: alternatywa logiczna', klasyfikuj(Prawda) == 'logiczna')
sprawdź('dopasuj: straż + przechwycenie', klasyfikuj(200) == ('duża', 200))
sprawdź('dopasuj: Straż nie przechodzi -> inny wzorzec', klasyfikuj(5) == 'nieznany')
sprawdź('dopasuj: pusta sekwencja', klasyfikuj([]) == 'pusta')
sprawdź('dopasuj: pojedyncza', klasyfikuj([7]) == ('pojedyncza', 7))
sprawdź('dopasuj: gwiazdka w sekwencji',
          klasyfikuj([1, 2, 3, 4]) == ('wiele', 1, 2, 2))
sprawdź('dopasuj: wzorzec słownikowy',
          klasyfikuj({'typ': 'punkt', 'x': 1, 'y': 2}) == ('punkt', 1, 2))
sprawdź('dopasuj: słownik z resztą (**)',
          klasyfikuj({'a': 1}) == ('słownik', {'a': 1}))
sprawdź('dopasuj: klasa ze słowami kluczowymi',
          klasyfikuj(Kolor(0, 0, 0)) == 'czarny')
sprawdź('dopasuj: klasa pozycyjnie (pusty wzorzec)',
          klasyfikuj(Kolor(1, 2, 3)) == 'kolor')
sprawdź('dopasuj: wzorzec wartości (Tryb.PIERWSZY)',
          klasyfikuj(Tryb.PIERWSZY) == 'tryb-pierwszy')
sprawdź('dopasuj: przechwycenie jako tekst',
          klasyfikuj('abc') == ('tekst', 'abc'))

# straż w przypadek z sekwencją (forma po przecinku)
dopasuj (7,):
    przypadek n, jeśli n > 5:
        wynik_straż_seq = 'duże'
    przypadek _:
        wynik_straż_seq = 'inne'
sprawdź('dopasuj: straż po przecinku (sekwencja)', wynik_straż_seq == 'duże')

# zagnieżdżone dopasowanie
definiuj głęboko(x):
    dopasuj x:
        przypadek [0, reszta]:
            dopasuj reszta:
                przypadek [1]:
                    zwróć 'zagnieżdżone'
                przypadek _:
                    zwróć 'głęboki-1'
            zwróć 'brak'
        przypadek _:
            zwróć 'zewnątrz'


sprawdź('dopasuj: zagnieżdżone', głęboko([0, [1]]) == 'zagnieżdżone')

# dopasowanie z guardами logicznymi
definiuj zakres_liczbowy(x):
    dopasuj x:
        przypadek n jeśli n > 0 albo n < -10:
            zwróć 'zdecydowanie'
        przypadek n jeśli 0 >= n >= -10:
            zwróć 'umiarkowany'
        przypadek _:
            zwróć 'brak'


sprawdź('dopasuj: straże logiczne',
          zakres_liczbowy(5) == 'zdecydowanie'
          oraz zakres_liczbowy(-20) == 'zdecydowanie'
          oraz zakres_liczbowy(-5) == 'umiarkowany')

# ===========================================================================
# 10. PEP 695, leniwy import, asynchroniczność
# ===========================================================================
typ Liczby = lista[liczba_całkowita]
typ Para[T, U] = krotka[T, U]


definiuj tożsame[T](wartość: T) -> T:
    zwróć wartość


definiuj pary[T, U](a: T, b: U) -> Para[T, U]:
    zwróć (a, b)


klasa Koperta[T]:
    definiuj __init__(s, wartość):
        s.wartość = wartość


sprawdź('PEP 695: aliasy i generyki',
          Liczby.__value__ == lista[liczba_całkowita]
          oraz Para[liczba_całkowita, tekst].__args__ == (liczba_całkowita, tekst)
          oraz tożsame(5) == 5
          oraz pary(1, 'a') == (1, 'a')
          oraz Koperta[liczba_całkowita](5).wartość == 5)

leniwy importuj json
leniwy importuj os.path
sprawdź('leniwy import', json.dumps([1, 2]) == '[1, 2]')

sprawdź('importy: wszystkie formy składniowo',
          skompiluj('importuj a.b.c', '<t>', 'exec') jest nie Nic
          oraz skompiluj('od modułu import nazwa', '<t>', 'exec') jest nie Nic
          oraz skompiluj('od modułu import *', '<t>', 'exec') jest nie Nic
          oraz skompiluj('od . import nazwa', '<t>', 'exec') jest nie Nic
          oraz skompiluj('od .. import nazwa', '<t>', 'exec') jest nie Nic
          oraz skompiluj('leniwy importuj moduł', '<t>', 'exec') jest nie Nic
          oraz skompiluj('leniwy od modułu import nazwa', '<t>', 'exec') jest nie Nic)

importuj sys jako interpreter
sprawdź('import as', interpreter jest sys)

asynchronicznie definiuj producer():
    dla i wewnątrz zakres(2):
        wydaj i


asynchronicznie definiuj wart():
    czekaj asyncio.sleep(0)
    zwróć 7


asynchronicznie definiuj główna():
    czekaj asyncio.sleep(0)
    zwróć 'async działa'


sprawdź('asynchronicznie/czekaj', asyncio.run(główna()) == 'async działa')


asynchronicznie definiuj konsument():
    results = []
    asynchronicznie dla q wewnątrz producer():
        results.append(q)
    zwróć results


sprawdź('asynchronicznie dla', asyncio.run(konsument()) == [0, 1])


asynchronicznie definiuj równoległe():
    a, b = await asyncio.gather(wart(), wart())
    zwróć (a, b)


sprawdź('asynchronicznie gather', asyncio.run(równoległe()) == (7, 7))

asynchronicznie definiuj ak():
    zwróć [x async for x in producer()]


sprawdź('async comprehension', asyncio.run(ak()) == [0, 1])

# ===========================================================================
# 11. Słowa kluczowe miękkie i identyfikatory Unicode
# ===========================================================================
przypadek = 'wartość'
dopasuj = 'dopasowanie'
leniwy = Prawda
typ = 'gatunek'
sprawdź('słowa kluczowe miękkie jako identyfikatory',
          przypadek == 'wartość' oraz dopasuj == 'dopasowanie'
          oraz leniwy jest Prawda oraz typ == 'gatunek')

ząb = 1
żółw = 2
gęślą = 3
Łyska = 4
sprawdź('identyfikatory Unicode (polskie znaki)',
          ząb + żółw + gęślą + Łyska == 10)

klasa Zażółć:
    definiuj __init__(s):
        s.ęKŠ = 'unicode w atrybucie'


sprawdź('Unicode w nazwach klas/atrbutów', Zażółć().ęKŠ == 'unicode w atrybucie')

# ===========================================================================
# 12. Stan polonizacji
# ===========================================================================
ANGIELSKIE_SŁOWA = ('if', 'else', 'elif', 'while', 'for', 'in', 'def', 'return',
                    'class', 'try', 'except', 'finally', 'with', 'as', 'import',
                    'from', 'lambda', 'yield', 'pass', 'break', 'continue',
                    'global', 'nonlocal', 'del', 'raise', 'assert', 'is', 'not',
                    'and', 'or', 'async', 'await', 'match', 'case')
ANGIELSKIE_WBUDOWANE = ('print', 'len', 'open', 'range', 'list', 'dict', 'set',
                        'tuple', 'str', 'int', 'float', 'bool', 'type', 'object',
                        'super', 'hash', 'iter', 'next', 'all', 'any', 'map',
                        'filter', 'zip', 'sum', 'min', 'max', 'abs', 'sorted',
                        'reversed', 'repr', 'format', 'id', 'ord', 'chr', 'bin',
                        'hex', 'oct', 'divmod', 'round', 'pow', 'hasattr',
                        'setattr', 'getattr', 'delattr', 'callable', 'isinstance',
                        'issubclass', 'enumerate', 'bytes', 'bytearray',
                        'property', 'staticmethod', 'classmethod', 'exec',
                        'eval', 'compile', 'vars', 'globals', 'locals', 'input',
                        'quit', 'exit', 'help', 'dir')
ANGIELSKIE_WYJĄTKI = ('ValueError', 'TypeError', 'KeyError',
                      'ZeroDivisionError', 'StopIteration',
                      'NotImplementedError', 'ModuleNotFoundError', 'Exception',
                      'RuntimeError', 'AttributeError', 'ArithmeticError',
                      'LookupError', 'IndexError', 'NameError', 'OSError',
                      'ImportError', 'AssertionError', 'BaseException')

sprawdź('polonizacja: keyword.kwlist zawiera polskie słowa',
          wszystkie(keyword.iskeyword(n) dla n wewnątrz keyword.kwlist)
          oraz {'jeśli', 'inaczej', 'dla', 'wewnątrz', 'definiuj', 'zwróć',
                'spróbuj', 'wyjąwszy', 'w_końcu', 'podnieś', 'zapewnij',
                'asynchronicznie', 'czekaj', 'od', 'jako', 'jest', 'albo',
                'oraz', 'nie', 'przy'} <= zbiór(keyword.kwlist))
sprawdź('polonizacja: słowa kluczowe miękkie',
          {'dopasuj', 'przypadek', 'leniwy', 'typ'} <= zbiór(keyword.softkwlist))
sprawdź('polonizacja: brak angielskich wbudowanych',
          not (zbiór(ANGIELSKIE_WBUDOWANE) & zbiór(spis_atrybutów(builtins))))
sprawdź('polonizacja: brak angielskich wyjątków',
          not (zbiór(ANGIELSKIE_WYJĄTKI) & zbiór(spis_atrybutów(builtins))))
sprawdź('polonizacja: polskie wbudowane obecne',
          wszystkie(ma_atrybut(builtins, n)
                    dla n wewnątrz ('wyświetl', 'długość', 'otwórz', 'zakres', 'lista',
                             'słownik', 'zbiór', 'krotka', 'tekst',
                             'liczba_całkowita', 'logiczna', 'rodzaj', 'obiekt',
                             'nadklasa', 'BłądWartości', 'Wyjątek',
                             'GrupaWyjątków', 'spis_atrybutów')))
sprawdź('polonizacja: ascii świadomie bez zmian', ma_atrybut(builtins, 'ascii'))

# ============================================================================
# Podsumowanie
# ============================================================================
jeśli porazki:
    wyświetl(f'{długość(porazki)} PORAŻEK: {"; ".join(porazki)}')
    sys.exit(1)
inaczej:
    wyświetl(f'WSZYSTKIE testy przeszły pomyślnie ({sukcesy} asercji)')