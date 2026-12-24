# -*- coding: utf-8 -*-
"""Klasy: definicje, dziedziczenie, metody, obsługa wyjątków.

Uruchamianie:  ./cpython-3.15.3/python przyklady/klasy.py
"""


klasa Zwierzę:
    gatunek = "nieznany"

    definiuj __init__(s, imie, wiek=0):
        s.imie = imie
        s.wiek = wiek

    definiuj __repr__(s):
        zwróć f"{s.__class__.__name__}(imie={s.imie!r}, wiek={s.wiek})"

    definiuj odezwij_sie(s):
        podnieś BłądNiezaimplementowania("tę metodę trzeba nadpisać w podklasie")


klasa Pies(Zwierzę):
    gatunek = "pies"

    definiuj __init__(s, imie, wiek=0, rasa="mieszaniec"):
        nadklasa().__init__(imie, wiek)  # super().__init__
        s.rasa = rasa

    definiuj odezwij_sie(s):
        zwróć f"{s.imie}: Hau!"


pies = Pies("Reksio", 5, "owczarek")
wyświetl(pies)
wyświetl(pies.odezwij_sie())

# Dziedziczenie + sprawdzanie typu (jest_instancją)
dla zwierzak wewnątrz [Zwierzę("Ktoś"), Pies("Reksio")]:
    jeśli jest_instancją(zwierzak, Pies):
        wyświetl(f"{zwierzak.imie} to podklasa Pies")
    inaczej:
        wyświetl(f"{zwierzak.imie} to zwykłe Zwierzę")


# Obsługa wyjątków: spróbuj / wyjąwszy / w_końcu
definiuj bezpieczne_odezwanie(zwierzę):
    spróbuj:
        zwróć zwierzę.odezwij_sie()
    wyjąwszy BłądNiezaimplementowania jako e:
        zwróć f"nie można zwrócić głosu: {e}"
    w_końcu:
        wyświetl("(bezpieczne_odezwanie zakończone)")


wyświetl(bezpieczne_odezwanie(Zwierzę("Nieznajomy")))