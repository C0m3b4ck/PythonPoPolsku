#!/usr/bin/env python3
"""Słownik komunikatów dla biblioteki standardowej (Lib/*.py).

Klucze to DOKŁADNE wartości napisów (bez cudzysłowów, po odszyfrowaniu
ewentualnych sekwencji ucieczki) — applier tlumacz_komunikaty_py.py
dopasowuje je przez AST, więc klucze muszą równać się wartościom
ast.Constant, nie tekstowi źródłowemu.

Zasady (jak w slownik_komunikatow.py dla jądra C):
- tylko pełne komunikaty — nigdy krótkie tokeny ('idna' to nazwa
  kodowania, nie komunikat!);
- fragmenty f-stringów tylko wraz z zapewnieniem, że polski szyk
  zdania działa na złączonych częściach;
- nazwy techniczne przy identyfikatorach kodu (loader, exec_module,
  __spec__, spec) zostają po angielsku.
"""

KOMUNIKATY = {
    # --- Lib/importlib/_bootstrap.py -------------------------------
    'No module named ': 'Brak modułu o nazwie ',
    ' is not a package': ' nie jest pakietem',  # część f-stringa
    'Empty module name': 'pusta nazwa modułu',
    '__package__ not set to a string': '__package__ nie jest ustawione na tekst',
    'attempted relative import with no known parent package':
        'podowano względny import bez znanego pakietu macierzystego',
    'attempted relative import beyond top-level package':
        'podowano względny import poza pakiet najwyższego poziomu',
    'level must be >= 0': 'poziom musi być >= 0',
    'cannot release un-acquired lock':
        'nie można zwolnić blokady, która nie została zdobyta',
    'missing loader': 'brak loadera',
    'loaders that define exec_module() must also define create_module()':
        'loadery, które definiują exec_module(), muszą także definiować create_module()',
    'sys.meta_path is None, Python is likely shutting down':
        'sys.meta_path wynosi None, Python najprawdopodobniej zakończy działanie',

    # --- Lib/importlib/_bootstrap_external.py ----------------------
    'Module globals is missing a __spec__.loader':
        'W zmiennych globalnych modułu brakuje __spec__.loader',
    'only directories are supported': 'obsługiwane są tylko katalogi',
    'source not available through get_data()':
        'źródło niedostępne przez get_data()',
    'spec missing loader': 'brak loadera w spec',
    'sys.implementation.cache_tag is None':
        'sys.implementation.cache_tag wynosi None',

    # --- Lib/importlib/__init__.py ---------------------------------
    'reload() argument must be a module':
        'argument reload() musi być modułem',

    # --- Lib/importlib/util.py -------------------------------------
    'loader must define exec_module()':
        'loader musi definiować exec_module()',

    # --- Lib/importlib/metadata/__init__.py ------------------------
    '"dist" is not suitable for matching. Instead, use '
    'Distribution.entry_points.select() on a located distribution.':
        '"dist" nie nadaje się do dopasowywania. Zamiast tego użyj '
        'Distribution.entry_points.select() na zlokalizowanej dystrybucji.',
    'A distribution name is required.': 'Wymagana jest nazwa dystrybucji.',
    'EntryPoint objects are immutable.': 'Obiekty EntryPoint są niezmienne.',
    'Invalid object reference. See https://packaging.python.org/en/latest/'
    'specifications/entry-points/#data-model':
        'Nieprawidłowe odwołanie do obiektu. Zobacz https://packaging.python.'
        'org/en/latest/specifications/entry-points/#data-model',
    'cannot accept context and kwargs':
        'nie można przyjmować kontekstu ani kwargs',
    'No package metadata was found.': 'Nie znaleziono metadanych pakietu.',

    # --- Lib/importlib/resources/_functional.py --------------------
    "'encoding' argument required with multiple path names":
        'argument "encoding" jest wymagany przy wielu nazwach ścieżek',
    'anchor must be module or string, got None':
        'anchor musi być modułem lub tekstem, otrzymano None',

    # --- Lib/importlib/resources/_adapters.py ----------------------
    "Can't open orphan path": 'Nie można otworzyć osieroconej ścieżki',
    'Need at least one path part to construct a path':
        'Potrzeba co najmniej jednego elementu ścieżki, aby skonstruować ścieżkę',

    # --- Lib/importlib/resources/simple.py -------------------------
    'Cannot traverse into a resource':
        'Nie można przeszukiwać w głąb zasobu',

    # --- Lib/importlib/resources/readers.py ------------------------
    'Invalid path': 'Nieprawidłowa ścieżka',
    'MultiplexedPath only supports directories':
        'MultiplexedPath obsługuje tylko katalogi',

    # --- Lib/importlib/resources/abc.py ----------------------------
    'Target not found during traversal.':
        'Nie znaleziono celu podczas przeszukiwania.',
}

# Katalogi Lib do przejścia (względem katalogu głównego CPythona).
# Pominiete: test (asercje angielskie — osobny projekt), idlelib,
# __pycache__, lib2to3 ( przestarzały).
KATALOG_Lib = "Lib"
POMIŃ = {"test", "idlelib", "__pycache__", "lib2to3"}