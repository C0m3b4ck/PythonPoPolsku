# -*- coding: utf-8 -*-
"""Funkcje: definicje, argumenty, lambda, dekoratory, generatory.

Uruchamianie:  ./cpython-3.15.3/python przyklady/funkcje.py
"""


definiuj pole_prostokąta(długość, szerokość):
    """Oblicza pole prostokąta."""
    zwróć długość * szerokość


wyświetl(f"pole prostokąta 3×4: {pole_prostokąta(3, 4)}")


# Argumenty domyślne, *argumenty oraz **słowo_klucze
definiuj opisz(funkcja, *argumenty, **słowo_klucze):
    części = [tekst(funkcja)]
    dla a wewnątrz argumenty:
        części.append(tekst(a))
    dla klucz wewnątrz słowo_klucze:
        części.append(f"{klucz}={słowo_klucze[klucz]}")
    zwróć ", ".join(części)


wyświetl(opisz("test", 1, 2, klucz="wartość"))


# lambda — słowo kluczowe lambda zostaje bez zmian
podwójne = lambda x: x * 2
wyświetl(f"lambda: podwójne(21) = {podwójne(21)}")


# Dekorator
definiuj dekoruj(f):
    definiuj owinięty(*a, **kw):
        wyświetl(f"wywołuję {f.__name__}(...)")
        zwróć f(*a, **kw)
    zwróć owinięty


@dekoruj
definiuj powitanie(imie):
    zwróć f"Witaj, {imie}!"


wyświetl(powitanie("Aniu"))


# Generator — słowo kluczowe wydaj (yield)
definiuj licz_do(n):
    i = 0
    dopóki i < n:
        wydaj i
        i += 1


wyświetl(f"generator licz_do(4): {lista(licz_do(4))}")