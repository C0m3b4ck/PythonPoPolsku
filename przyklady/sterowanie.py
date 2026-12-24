# -*- coding: utf-8 -*-
"""Sterowanie przepływem: instrukcje warunkowe, pętle, przerwij/kontynuuj.

Uruchamianie:  ./cpython-3.15.3/python przyklady/sterowanie.py
"""

# Instrukcja warunkowa: jeśli / albo_jeśli / inaczej
liczba = 7
jeśli liczba < 5:
    wyświetl("mała liczba")
albo_jeśli liczba < 10:
    wyświetl(f"{liczba} to liczba pośrednia")
inaczej:
    wyświetl("duża liczba")

# Pętla dopóki (while) z przerwij (break)
i = 0
dopóki Prawda:
    i += 1
    jeśli i == 5:
        przerwij
wyświetl(f"dopóki z przerwij: i = {i}")

# Pętla dla ... wewnątrz (for ... in) z kontynuuj (continue) i pomiń (pass)
parzyste = []
dla n wewnątrz zakres(10):
    jeśli n % 2 != 0:
        kontynuuj
    parzyste.append(n)
wyświetl(f"parzyste z zakres(10): {parzyste}")

# Pętla dla ... z clause inaczej (else) — wykonuje się bez przerwij
dla x wewnątrz zakres(3):
    pomiń
inaczej:
    wyświetl("dla...inaczej: pętla zakończona bez przerwij")

# Wyrażenie trójargumentowe (jeśli ... inaczej)
status = "dorosły" jeśli liczba >= 18 inaczej "dziecko"
wyświetl(f"status dla {liczba}: {status}")