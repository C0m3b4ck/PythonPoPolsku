# -*- coding: utf-8 -*-
"""Przetłumaczona biblioteka standardowa: json, re, statistics
oraz polskie komunikaty błędów wywoływane realnymi błędami.

Uruchamianie:  ./cpython-3.15.3/python przyklady/biblioteka.py
"""

importuj json
importuj pkgutil
importuj re
importuj statistics

# json — serializacja i deskryptyzacja (polskie klucze działają)
dane = {"imię": "Reksio", "lat": 5, "umie": ["hau", "hau"]}
tekst_json = json.dumps(dane, ensure_ascii=False)
wyświetl(f"json.dumps:  {tekst_json}")
wyświetl(f"json.loads:   {json.loads(tekst_json)}")

# re — wyrażenia regularne
wyrażenie = re.compile(r"\d+")
dopasowanie = wyrażenie.search("Zamówienie 123 z dnia 2024")
jeśli dopasowanie:
    wyświetl(f"re.search:   znaleziono liczbę {dopasowanie.group()}")

# statistics
liczby = [1, 2, 3, 4, 5]
wyświetl(f"statistics.median: {statistics.median(liczby)}")
wyświetl(f"statistics.fmean:  {statistics.fmean(liczby)}")

# ============================================================================
# Polskie komunikaty błędów — realne wywołane błędy z biblioteki standardowej
# (uwaga: komunikaty poziomu C, np. gcd() czy błędy systemu, są jeszcze
#  angielskie — ich tłumaczenie to faza C)
# ============================================================================
wyświetl("\nPolskie komunikaty błędów:")


definiuj pokaż_błąd(opis, wywołanie):
    spróbuj:
        wywołanie()
    wyjąwszy Wyjątek jako e:
        wyświetl(f"  {rodzaj(e).__name__}: {e}")
    inaczej:
        wyświetl(f"  {opis}: brak wyjątku")


pokaż_błąd("pkgutil — nieprawidłowa nazwa",
           lambda: pkgutil.resolve_name("niepoprawna!!!nazwa"))

pokaż_błąd("re — niezamknięty zbiór znaków",
           lambda: re.compile("["))

pokaż_błąd("statistics — nieznane jądro",
           lambda: statistics.kde([1.0, 2.0], 0.5, kernel="nieznane"))