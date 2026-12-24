# -*- coding: utf-8 -*-
"""Witaj Świecie i podstawy polskiej składni PythonPoPolsku.

Uruchamianie:  ./cpython-3.15.3/python przyklady/witaj.py
"""

importuj sys

imie = "Pierwszy Użytkowniku"

# Polskie nazwy wbudowanych funkcji: wyświetl (print), długość (len), tekst (str)
wyświetl(f"Witaj, {imie}!")
wyświetl(f"Twoje imię ma {długość(imie)} znaków.")
wyświetl(f"2 + 2 = {2 + 2}, a 10 % 3 = {10 % 3}.")

# Stałe Prawda / Fałsz / Nic (odpowiedniki True / False / None)
jeśli Prawda oraz nie Fałsz:
    wyświetl("Prawda oraz nie Fałsz — działa!")

jeśli Nic jest Nic:
    wyświetl("Nic jest Nic — działa!")

# Argumenty z wiersza poleceń
jeśli długość(sys.argv) > 1:
    wyświetl("Argumenty z wiersza poleceń:", sys.argv[1:])
inaczej:
    wyświetl("(nie podano argumentów z wiersza poleceń)")