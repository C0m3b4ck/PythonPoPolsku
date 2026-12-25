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

    # =========================== FALA 2 ===========================
    # Komunikaty rdzeniowych modułów biblioteki standardowej.

    # --- Lib/_pyio.py ------------------------------------------------
    '"raw" argument must be readable.':
        '"raw" musi być strumieniem czytelnym',
    '"raw" argument must be writable.':
        '"raw" musi być strumieniem zapisywalnym',
    '"reader" argument must be readable.':
        '"reader" musi być strumieniem czytelnym',
    '"writer" argument must be writable.':
        '"writer" musi być strumieniem zapisywalnym',
    'Cannot use closefd=False with file name':
        'nie można użyć closefd=False z nazwą pliku',
    'File not open for reading': 'plik nie jest otwarty do odczytu',
    'File not open for writing': 'plik nie jest otwarty do zapisu',
    'I/O operation on closed file.': 'operacja we/wy na zamkniętym pliku.',
    'It is not possible to set the encoding or newline of stream after the first read':
        'po pierwszym odczycie nie można ustawić kodowania ani newline strumienia',
    'Must have exactly one of create/read/write/append mode and at most one plus':
        'wymagany jest dokładnie jeden tryb create/read/write/append oraz co najwyżej jeden plus',
    'Read returned None.': 'odczyt zwrócił None.',
    '__getstate__ on closed file': '__getstate__ na zamkniętym pliku',
    'an integer is required': 'wymagana jest liczba całkowita',
    "binary mode doesn't take a newline argument":
        'tryb binarny nie przyjmuje argumentu newline',
    "binary mode doesn't take an encoding argument":
        'tryb binarny nie przyjmuje argumentu encoding',
    "binary mode doesn't take an errors argument":
        'tryb binarny nie przyjmuje argumentu errors',
    'buffer is already detached': 'bufor jest już odłączony',
    "can't do nonzero cur-relative seeks":
        'nie można wykonywać niezerowych pozycjonowań względem bieżącej pozycji',
    "can't do nonzero end-relative seeks":
        'nie można wykonywać niezerowych pozycjonowań względem końca',
    "can't have read/write/append mode at once":
        'nie można mieć jednocześnie trybu odczytu/zapisu/dopisywania',
    "can't have text and binary mode at once":
        'nie można mieć jednocześnie trybu tekstowego i binarnego',
    "can't have unbuffered text I/O":
        'nie można mieć niebuforowanego we/wy tekstowego',
    "can't reconstruct logical file position":
        'nie można odtworzyć logicznej pozycji pliku',
    "can't restore logical file position":
        'nie można przywrócić logicznej pozycji pliku',
    "can't write str to binary stream":
        'nie można zapisać tekstu do strumienia binarnego',
    'expected integer from opener': 'oczekiwano liczby całkowitej z opener',
    'flush on closed file': 'flush na zamkniętym pliku',
    'getbuffer on closed file': 'getbuffer na zamkniętym pliku',
    'getvalue on closed file': 'getvalue na zamkniętym pliku',
    'integer argument expected, got float':
        'oczekiwano argumentu całkowitego, otrzymano liczbę zmiennoprzecinkową',
    'invalid buffer size': 'nieprawidłowy rozmiar bufora',
    'invalid buffering size': 'nieprawidłowy rozmiar buforowania',
    'invalid number of bytes to read': 'nieprawidłowa liczba bajtów do odczytu',
    'invalid whence value': 'nieprawidłowa wartość whence',
    'must have exactly one of read/write/append mode':
        'wymagany jest dokładnie jeden tryb read/write/append',
    'negative file descriptor': 'ujemny deskryptor pliku',
    'no decoder': 'brak dekodera',
    'pending decoded text': 'jest oczekujący zdekodowany tekst',
    'raw stream already detached': 'strumień raw jest już odłączony',
    'read from closed file': 'odczyt z zamkniętego pliku',
    'rewind decoded_chars out of bounds': 'przewinięcie decoded_chars poza granice',
    'seek on closed file': 'seek na zamkniętym pliku',
    'seek() returned an invalid position': 'seek() zwróciła nieprawidłową pozycję',
    'seek() returned invalid position': 'seek() zwróciła nieprawidłową pozycję',
    'self.raw should implement RawIOBase: it should not raise BlockingIOError':
        'self.raw powinna realizować RawIOBase: nie powinna zgłaszać BlockingIOError',
    'tell on closed file': 'tell na zamkniętym pliku',
    'tell() returned an invalid position': 'tell() zwróciła nieprawidłową pozycję',
    'telling position disabled by next() call':
        'określanie pozycji wyłączone przez wywołanie next()',
    'truncate on closed file': 'truncate na zamkniętym pliku',
    'underlying stream is not seekable': 'strumień bazowy nie jest pozycjonowalny',
    'unsupported whence value': 'nieobsługiwana wartość whence',
    'write to closed file': 'zapis do zamkniętego pliku',
    'write() returned incorrect number of bytes':
        'write() zwróciła nieprawidłową liczbę bajtów',

    # --- Lib/os.py ---------------------------------------------------
    'argv first element cannot be empty':
        'pierwszy element argv nie może być pusty',
    'argv must be a tuple or a list': 'argv musi być krotką lub listą',
    "env cannot contain 'PATH' and b'PATH' keys":
        "env nie może zawierać kluczy 'PATH' oraz b'PATH'",
    'no os specific module found': 'nie znaleziono modułu specyficznego dla systemu',
    'popen() does not support unbuffered streams':
        'popen() nie obsługuje strumieni niebuforowanych',

    # --- Lib/pickle.py ------------------------------------------------
    'BINSTRING pickle has negative byte count':
        'pickle BINSTRING ma ujemną liczbę bajtów',
    "Can't load pickle from unicode string":
        'nie można wczytać pickle z łańcucha unicode',
    'EXT specifies code <= 0': 'EXT określa kod <= 0',
    'LONG pickle has negative byte count': 'pickle LONG ma ujemną liczbę bajtów',
    'PickleBuffer can not be pickled when pointing to a non-contiguous buffer':
        'PickleBuffer nie może być zapisany jako pickle, gdy wskazuje na bufor nieciągły',
    'PickleBuffer can only be pickled with protocol >= 5':
        'PickleBuffer może być zapisywany jako pickle tylko w protokole >= 5',
    'STACK_GLOBAL requires str': 'STACK_GLOBAL wymaga tekstu',
    'beginning of a new frame before end of current frame':
        'początek nowej ramki przed końcem bieżącej ramki',
    'buffer_callback needs protocol >= 5': 'buffer_callback wymaga protokołu >= 5',
    'extension code 0 is out of range': 'kod rozszerzenia 0 jest poza zakresem',
    "file must have a 'write' attribute": "plik musi mieć atrybut 'write'",
    'first argument to __newobj__() has no __new__':
        'pierwszy argument __newobj__() nie ma __new__',
    'first argument to __newobj_ex__() has no __new__':
        'pierwszy argument __newobj_ex__() nie ma __new__',
    'negative BINPUT argument': 'ujemny argument BINPUT',
    'negative LONG_BINPUT argument': 'ujemny argument LONG_BINPUT',
    'negative PUT argument': 'ujemny argument PUT',
    'not enough out-of-band buffers': 'za mało buforów out-of-band',
    'persistent IDs in protocol 0 must be ASCII strings':
        'identyfikatory persistent w protokole 0 muszą być tekstami ASCII',
    'pickle exhausted before end of frame': 'pickle wyczerpany przed końcem ramki',
    'pickle stream refers to out-of-band data but no *buffers* argument was given':
        'strumień pickle odnosi się do danych out-of-band, ale nie podano argumentu *buffers*',
    'the STRING opcode argument must be quoted':
        'argument opcode STRING musi być w cudzysłowie',
    'tuple returned by __reduce__ must contain 2 through 6 elements':
        'krotka zwrócona przez __reduce__ musi zawierać od 2 do 6 elementów',
    'unsupported persistent id encountered':
        'napotkano nieobsługiwany identyfikator persistent',

    # --- Lib/random.py -------------------------------------------------
    'Cannot choose from an empty sequence':
        'nie można wybierać z pustej sekwencji',
    'Cannot specify both weights and cumulative weights':
        'nie można podać jednocześnie wag i wag skumulowanych',
    'Counts must be integers': 'liczności muszą być liczbami całkowitymi',
    'Counts must be non-negative': 'liczności muszą być nieujemne',
    'Missing a non-None stop argument': 'brakuje argumentu stop innego niż None',
    'Population must be a sequence.  For dicts or sets, use sorted(d).':
        'populacja musi być sekwencją. Dla słowników lub zbiorów użyj sorted(d).',
    'Sample larger than population or is negative':
        'próba większa niż populacja lub ujemna',
    'System entropy source does not have state.':
        'systemowe źródło entropii nie ma stanu.',
    'The number of counts does not match the population':
        'liczba liczbności nie odpowiada populacji',
    'The number of weights does not match the population':
        'liczba wag nie odpowiada populacji',
    'The only supported seed types are:\nNone, int, float, str, bytes, and bytearray.':
        'Jedyne obsługiwane typy ziarna to:\nNone, int, float, str, bytes oraz bytearray.',
    'Total of weights must be finite': 'suma wag musi być skończona',
    'Total of weights must be greater than zero':
        'suma wag musi być większa od zera',
    'empty range for randrange()': 'pusty zakres dla randrange()',
    'gammavariate: alpha and beta must be > 0.0':
        'gammavariate: alpha i beta muszą być > 0.0',
    'n must be non-negative': 'n musi być nieujemne',
    'number of bits must be non-negative': 'liczba bitów musi być nieujemna',
    'p must be in the range 0.0 <= p <= 1.0':
        'p musi być w zakresie 0.0 <= p <= 1.0',
    'zero step for randrange()': 'zerowy krok dla randrange()',

    # --- Lib/re/__init__.py ---------------------------------------------
    'Cannot use capturing groups in re.Scanner':
        'nie można używać grup przechwytujących w re.Scanner',
    'cannot process flags argument with a compiled pattern':
        'nie można przetwarzać argumentu flags ze skompilowanym wzorcem',
    'first argument must be string or compiled pattern':
        'pierwszy argument musi być tekstem lub skompilowanym wzorcem',
    "split() got multiple values for argument 'flags'":
        "split() otrzymał wiele wartości dla argumentu 'flags'",
    "split() got multiple values for argument 'maxsplit'":
        "split() otrzymał wiele wartości dla argumentu 'maxsplit'",
    "sub() got multiple values for argument 'count'":
        "sub() otrzymał wiele wartości dla argumentu 'count'",
    "sub() got multiple values for argument 'flags'":
        "sub() otrzymał wiele wartości dla argumentu 'flags'",
    "subn() got multiple values for argument 'count'":
        "subn() otrzymał wiele wartości dla argumentu 'count'",
    "subn() got multiple values for argument 'flags'":
        "subn() otrzymał wiele wartości dla argumentu 'flags'",

    # --- Lib/re/_compiler.py --------------------------------------------
    'look-behind requires fixed-width pattern':
        'wgląd wsteczny wymaga wzorca o stałej szerokości',
    'looks too much behind': 'wgląd wsteczny sięga zbyt daleko',

    # --- Lib/re/_parser.py ----------------------------------------------
    'ASCII and LOCALE flags are incompatible':
        'flagi ASCII i LOCALE są niekompatybilne',
    'ASCII and UNICODE flags are incompatible':
        'flagi ASCII i UNICODE są niekompatybilne',
    'bad escape (end of pattern)': 'nieprawidłowa sekwencja ucieczki (koniec wzorca)',
    'bad group number': 'nieprawidłowy numer grupy',
    'bad inline flags: cannot turn off global flag':
        'nieprawidłowe flagi inline: nie można wyłączyć flagi globalnej',
    'bad inline flags: cannot turn on global flag':
        'nieprawidłowe flagi inline: nie można włączyć flagi globalnej',
    'bad inline flags: flag turned on and off':
        'nieprawidłowe flagi inline: flaga włączona i wyłączona',
    'cannot refer to an open group': 'nie można odwoływać się do otwartej grupy',
    'cannot refer to group defined in the same lookbehind subpattern':
        'nie można odwoływać się do grupy zdefiniowanej w tym samym podwzorcu wglądu wstecznego',
    'cannot use LOCALE flag with a str pattern':
        'nie można użyć flagi LOCALE ze wzorcem str',
    'cannot use UNICODE flag with a bytes pattern':
        'nie można użyć flagi UNICODE ze wzorcem bytes',
    'conditional backref with more than two branches':
        'warunkowy backref z więcej niż dwoma gałęziami',
    'global flags not at the start of the expression':
        'flagi globalne nie znajdują się na początku wyrażenia',
    'min repeat greater than max repeat':
        'minimalna liczba powtórzeń większa niż maksymalna',
    'missing ), unterminated comment': 'brakuje ), niezamknięty komentarz',
    'missing ), unterminated subpattern': 'brakuje ), niezamknięty podwzorzec',
    'missing -, : or )': 'brakuje -, : lub )',
    'missing :': 'brakuje :',
    'missing <': 'brakuje <',
    'missing flag': 'brakuje flagi',
    'missing {': 'brakuje {',
    'multiple repeat': 'wielokrotne powtórzenie',
    'nothing to repeat': 'nie ma czego powtarzać',
    'the repetition number is too large': 'numer powtórzenia jest zbyt duży',
    'too many groups': 'za dużo grup',
    'unbalanced parenthesis': 'niezrównoważony nawias',
    'unexpected end of pattern': 'nieoczekiwany koniec wzorca',
    'unterminated character set': 'niezamknięty zbiór znaków',

    # --- Lib/socket.py ---------------------------------------------------
    'I/O operation on closed socket.': 'operacja we/wy na zamkniętym gnieździe.',
    'Only AF_INET and AF_INET6 socket address families are supported':
        'obsługiwane są tylko rodziny adresów AF_INET i AF_INET6',
    'Only SOCK_STREAM socket type is supported':
        'obsługiwany jest tylko typ gniazda SOCK_STREAM',
    'Only protocol zero is supported': 'obsługiwany jest tylko protokół zerowy',
    'SO_REUSEPORT not supported on this platform':
        'SO_REUSEPORT nie jest obsługiwane na tej platformie',
    'Unexpected peer connection': 'nieoczekiwane połączenie peer',
    'cannot read from timed out object':
        'nie można odczytać z obiektu, któremu upłynął czas',
    'create_connection failed': 'create_connection nie powiódł się',
    'dualstack_ipv6 not supported on this platform':
        'dualstack_ipv6 nie jest obsługiwane na tej platformie',
    'dualstack_ipv6 requires AF_INET6 family':
        'dualstack_ipv6 wymaga rodziny AF_INET6',
    'file should be opened in binary mode':
        'plik powinien być otwarty w trybie binarnym',
    'getaddrinfo returns an empty list': 'getaddrinfo zwróciła pustą listę',
    'non-blocking sockets are not supported':
        'nieobsługiwane są gniazda nieblokujące',
    'only SOCK_STREAM type sockets are supported':
        'obsługiwane są tylko gniazda typu SOCK_STREAM',
    'os.sendfile() not available on this platform':
        'os.sendfile() jest niedostępne na tej platformie',
    'timed out': 'upłynął czas oczekiwania',
    'unbuffered streams must be binary': 'strumienie niebuforowane muszą być binarne',

    # --- Lib/statistics.py ------------------------------------------------
    'Data sequence must contain ints or floats':
        'sekwencja danych musi zawierać liczby całkowite lub zmiennoprzecinkowe',
    'Empty data sequence': 'pusta sekwencja danych',
    'Expected another NormalDist instance': 'oczekiwano innej instancji NormalDist',
    'Must have a non-empty dataset': 'wymagany jest niepusty zbiór danych',
    'Number of weights does not match data size':
        'liczba wag nie odpowiada rozmiarowi danych',
    'Value cannot be converted to a float':
        'nie można przekonwertować wartości na liczbę zmiennoprzecinkową',
    'Weighted sum must be positive': 'suma ważona musi być dodatnia',
    'at least one of the inputs is constant':
        'co najmniej jedno z wejść jest stałe',
    'cdf() not defined when sigma is zero':
        'cdf() nie jest zdefiniowane, gdy sigma wynosi zero',
    'correlation requires at least two data points':
        'korelacja wymaga co najmniej dwóch punktów danych',
    'correlation requires that both inputs have same number of data points':
        'korelacja wymaga, aby oba wejścia miały tyle samo punktów danych',
    'covariance requires at least two data points':
        'kowariancja wymaga co najmniej dwóch punktów danych',
    'covariance requires that both inputs have same number of data points':
        'kowariancja wymaga, aby oba wejścia miały tyle samo punktów danych',
    'data and weights must be the same length':
        'dane i wagi muszą mieć tę samą długość',
    'fmean requires at least one data point':
        'fmean wymaga co najmniej jednego punktu danych',
    'harmonic_mean requires at least one data point':
        'harmonic_mean wymaga co najmniej jednego punktu danych',
    'inf or nan encountered in data': 'napotkano inf lub nan w danych',
    'linear regression requires at least two data points':
        'regresja liniowa wymaga co najmniej dwóch punktów danych',
    'linear regression requires that both inputs have same number of data points':
        'regresja liniowa wymaga, aby oba wejścia miały tyle samo punktów danych',
    'mean requires at least one data point':
        'średnia wymaga co najmniej jednego punktu danych',
    'must have at least one data point':
        'wymagany jest co najmniej jeden punkt danych',
    'n must be at least 1': 'n musi wynosić co najmniej 1',
    'no median for empty data': 'brak mediany dla pustych danych',
    'no mode for empty data': 'brak dominanty dla pustych danych',
    'overlap() not defined when sigma is zero':
        'overlap() nie jest zdefiniowane, gdy sigma wynosi zero',
    'p must be in the range 0.0 < p < 1.0': 'p musi być w zakresie 0.0 < p < 1.0',
    'pdf() not defined when sigma is zero':
        'pdf() nie jest zdefiniowane, gdy sigma wynosi zero',
    'pstdev requires at least one data point':
        'pstdev wymaga co najmniej jednego punktu danych',
    'pvariance requires at least one data point':
        'pvariance wymaga co najmniej jednego punktu danych',
    'sigma must be non-negative': 'sigma musi być nieujemna',
    'stdev requires at least two data points':
        'stdev wymaga co najmniej dwóch punktów danych',
    'sum of weights must be non-zero': 'suma wag musi być niezerowa',
    'unsupported type': 'nieobsługiwany typ',
    'variance requires at least two data points':
        'wariancja wymaga co najmniej dwóch punktów danych',
    'x is constant': 'x jest stałe',
    'zscore() not defined when sigma is zero':
        'zscore() nie jest zdefiniowane, gdy sigma wynosi zero',

    # --- Lib/subprocess.py --------------------------------------------------
    'Cannot disambiguate when both text and universal_newlines are supplied but different. Pass one or the other.':
        'nie można rozstrzygnąć, gdy podano jednocześnie text i universal_newlines o różnych wartościach. Należy podać jedno z nich.',
    'Cannot send input after starting communication':
        'nie można wysyłać input po rozpoczęciu komunikacji',
    'Groups must be a list, not a string': 'grupy muszą być listą, a nie tekstem',
    'Items in extra_groups cannot be strings on systems without the grp module':
        'elementy extra_groups nie mogą być tekstami w systemach bez modułu grp',
    'STDOUT can only be used for stderr': 'STDOUT może być użyty tylko dla stderr',
    "The 'extra_groups' parameter is not supported on the current platform":
        "parametr 'extra_groups' nie jest obsługiwany na bieżącej platformie",
    "The 'group' parameter is not supported on the current platform":
        "parametr 'group' nie jest obsługiwany na bieżącej platformie",
    "The 'user' parameter is not supported on the current platform":
        "parametr 'user' nie jest obsługiwany na bieżącej platformie",
    'The group parameter cannot be a string on systems without the grp module':
        'parametr group nie może być tekstem w systemach bez modułu grp',
    'The user parameter cannot be a string on systems without the pwd module':
        'parametr user nie może być tekstem w systemach bez modułu pwd',
    'User must be a string or an integer': 'user musi być tekstem lub liczbą całkowitą',
    '_check_timeout(..., skip_check_and_raise=True) failed to raise TimeoutExpired.':
        '_check_timeout(..., skip_check_and_raise=True) nie zgłosił TimeoutExpired.',
    'already closed': 'już zamknięty',
    'bufsize must be an integer': 'bufsize musi być liczbą całkowitą',
    'bytes args is not allowed on Windows': 'argumenty bytes nie są dozwolone na Windows',
    'creationflags is only supported on Windows platforms':
        'creationflags jest obsługiwane tylko na platformach Windows',
    'illegal environment variable name': 'niedozwolona nazwa zmiennej środowiskowej',
    'path-like args is not allowed when shell is true':
        'nie można używać argumentów podobnych do ścieżek, gdy shell wynosi true',
    'pipesize must be an integer': 'pipesize musi być liczbą całkowitą',
    'preexec_fn is not supported on Windows platforms':
        'preexec_fn nie jest obsługiwane na platformach Windows',
    'shell not found: neither %ComSpec% nor %SystemRoot% is set':
        'nie znaleziono shell: nie ustawiono ani %ComSpec%, ani %SystemRoot%',
    'startupinfo is only supported on Windows platforms':
        'startupinfo jest obsługiwane tylko na platformach Windows',
    'stdin and input arguments may not both be used.':
        'nie można jednocześnie używać argumentów stdin i input.',
    'stdout and stderr arguments may not be used with capture_output.':
        'nie można używać argumentów stdout i stderr z capture_output.',

    # --- Lib/threading.py ----------------------------------------------------
    'Semaphore released too many times': 'semafór zwolniony zbyt wiele razy',
    'Thread.__init__() not called': 'nie wywołano Thread.__init__()',
    "can't register atexit after shutdown": 'nie można zarejestrować atexit po zamknięciu',
    "can't specify timeout for non-blocking acquire":
        'nie można podać timeout dla nieblokującego acquire',
    'cannot join a dummy thread': 'nie można dołączyć do wątku dummy',
    'cannot join current thread': 'nie można dołączyć do bieżącego wątku',
    'cannot join thread before it is started':
        'nie można dołączyć do wątku przed jego uruchomieniem',
    'cannot notify on un-acquired lock':
        'nie można powiadamiać, gdy blokada nie została zdobyta',
    'cannot set daemon status of active thread':
        'nie można ustawić statusu daemon dla aktywnego wątku',
    'cannot wait on un-acquired lock':
        'nie można czekać, gdy blokada nie została zdobyta',
    'daemon threads are disabled in this (sub)interpreter':
        'wątki daemon są wyłączone w tym (sub)interpreterze',
    'daemon threads are disabled in this interpreter':
        'wątki daemon są wyłączone w tym interpreterze',
    'n must be a non-negative integer': 'n musi być nieujemną liczbą całkowitą',
    'n must be one or more': 'n musi wynosić co najmniej 1',
    'parties must be >= 1': 'parties musi wynosić >= 1',
    'semaphore initial value must be >= 0': 'wartość początkowa semafora musi być >= 0',
    'sys.excepthook is None': 'sys.excepthook wynosi None',
    'thread is not alive': 'wątek nie jest żywy',
    'thread.__init__() not called': 'nie wywołano thread.__init__()',
    'threading.excepthook is None': 'threading.excepthook wynosi None',
    'threads can only be started once': 'wątki można uruchamiać tylko raz',

    # --- Lib/tomllib/_parser.py -----------------------------------------------
    'An object other than list found behind this key':
        'za tym kluczem znaleziono obiekt inny niż lista',
    'Cannot overwrite a value': 'nie można nadpisać wartości',
    'Escaped character is not a Unicode scalar value':
        'znak ucieczki nie jest skalarną wartością Unicode',
    "Expected '=' after a key in a key/value pair":
        "oczekiwano '=' po kluczu w parze klucz/wartość",
    "Expected ']' at the end of a table declaration":
        "oczekiwano ']' na końcu deklaracji tabeli",
    "Expected ']]' at the end of an array declaration":
        "oczekiwano ']]' na końcu deklaracji tablicy",
    'Expected newline or end of document after a statement':
        'oczekiwano nowego wiersza lub końca dokumentu po instrukcji',
    "File must be opened in binary mode, e.g. use `open('foo.toml', 'rb')`":
        "plik musi zostać otwarty w trybie binarnym, np. `open('foo.toml', 'rb')`",
    'Invalid date or datetime': 'nieprawidłowa data lub datetime',
    'Invalid hex value': 'nieprawidłowa wartość heksadecymalna',
    'Invalid initial character for a key part':
        'nieprawidłowy znak początkowy części klucza',
    'Invalid statement': 'nieprawidłowa instrukcja',
    'Invalid value': 'nieprawidłowa wartość',
    'There is no nest behind this key': 'za tym kluczem nie ma zagnieżdżenia',
    'Unclosed array': 'niezamknięta tablica',
    'Unclosed inline table': 'niezamknięta tabela inline',
    "Unescaped '\\' in a string": "nieuciekły '\\' w łańcuchu",
    'Unterminated string': 'niezamknięty łańcuch',
    'parse_float must not return dicts or lists':
        'parse_float nie może zwracać słowników ani list',

    # =========================== FALA 3 ===========================
    # asyncio — komunikaty pętli zdarzeń, transportów i synchronizacji.
    # Wykluczone (nie są komunikatami — to wartości stanów maszyn):
    #   base_futures: 'PENDING'/'CANCELLED'/'FINISHED',
    #   locks: 'filling'/'draining'/'resetting'/'broken',
    #   runners: 'created'/'initialized'/'closed',
    #   timeouts: 'created'/'active'/'expiring'/'expired'/'finished',
    #   sslproto: 'STATE_*'/'DO_HANDSHAKE'/'FLUSHING'/'SHUTDOWN'/
    #             'WRAPPED'/'UNWRAPPED'.

    # --- Lib/asyncio/base_events.py ---
    '2-tuple is expected': 'oczekiwano 2-elementowej krotki',
    'Cannot close a running event loop': 'nie można zamknąć działającej pętli zdarzeń',
    'Cannot run the event loop while another loop is running':
        'nie można uruchomić pętli zdarzeń, gdy inna pętla już działa',
    'Connection closed by peer': 'połączenie zamknięte przez drugą stronę',
    'Event loop is closed': 'pętla zdarzeń jest zamknięta',
    'Event loop stopped before Future completed.':
        'pętla zdarzeń zatrzymała się przed ukończeniem Future.',
    'Executor shutdown has been called': 'wywołano shutdown executora',
    'Invalid state: connection should have been established already.':
        'nieprawidłowy stan: połączenie powinno zostać już nawiązane.',
    'Invalid state: reading should be paused': 'nieprawidłowy stan: odczyt powinien być wstrzymany',
    'Neither host/port nor sock were specified': 'nie określono ani host/port, ani sock',
    'Non-thread-safe operation invoked on an event loop other than the current one':
        'wywołano operację niebezpieczną wątkowo na innej pętli zdarzeń niż bieżąca',
    'Python ssl module is not available': 'moduł ssl Pythona nie jest dostępny',
    'Socket cannot be of type SSLSocket': 'gniazdo nie może być typu SSLSocket',
    'This event loop is already running': 'ta pętla zdarzeń już działa',
    'Transport is closing': 'transport jest zamykany',
    'You must set server_hostname when using ssl without a host':
        'należy ustawić server_hostname przy używaniu ssl bez hosta',
    'bufsize must be 0': 'bufsize musi wynosić 0',
    'can not get address information': 'nie można uzyskać informacji o adresie',
    'cmd must be a string': 'cmd musi być łańcuchem',
    'delay must not be None': 'delay nie może być None',
    'encoding must be None': 'encoding musi być None',
    'errors must be None': 'errors musi być None',
    'executor must be ThreadPoolExecutor instance':
        'executor musi być instancją ThreadPoolExecutor',
    'getaddrinfo() returned empty list': 'getaddrinfo() zwróciła pustą listę',
    'host and port was not specified and no sock specified':
        'nie określono host i port oraz nie podano sock',
    'host/port and sock can not be specified at the same time':
        'nie można określić host/port i sock jednocześnie',
    'reuse_port not supported by socket module':
        'reuse_port nie jest obsługiwany przez moduł socket',
    'reuse_port not supported by socket module, SO_REUSEPORT defined but not implemented.':
        'reuse_port nie jest obsługiwany przez moduł socket, SO_REUSEPORT jest zdefiniowany, ale niezaimplementowany.',
    'sendfile syscall is not supported': 'wywołanie systemowe sendfile nie jest obsługiwane',
    'server_hostname is only meaningful with ssl': 'server_hostname ma znaczenie tylko z ssl',
    'shell must be False': 'shell musi być False',
    'shell must be True': 'shell musi być True',
    'ssl argument must be an SSLContext or None': 'argument ssl musi być SSLContext lub None',
    'ssl_handshake_timeout is only meaningful with ssl':
        'ssl_handshake_timeout ma znaczenie tylko z ssl',
    'ssl_shutdown_timeout is only meaningful with ssl':
        'ssl_shutdown_timeout ma znaczenie tylko z ssl',
    'string is expected': 'oczekiwano łańcucha',
    'task factory must be a callable or None': 'task factory musi być wywoływalna lub None',
    'text must be False': 'text musi być False',
    'the socket must be non-blocking': 'gniazdo musi być nieblokujące',
    'transport should be _FlowControlMixin instance':
        'transport powinien być instancją _FlowControlMixin',
    'unexpected address family': 'nieoczekiwana rodzina adresów',
    'universal_newlines must be False': 'universal_newlines musi być False',
    'when cannot be None': 'when nie może być None',

    # --- Lib/asyncio/events.py ---
    'no running event loop': 'brak działającej pętli zdarzeń',

    # --- Lib/asyncio/futures.py ---
    'A future is required for destination argument':
        'dla argumentu destination wymagany jest future',
    'A future is required for source argument': 'dla argumentu source wymagany jest future',
    'Exception is not set.': 'wyjątek nie został ustawiony.',
    'Future object is not initialized.': 'obiekt Future nie jest zainicjowany.',
    'Result is not ready.': 'wynik nie jest gotowy.',
    '_log_traceback can only be set to False': '_log_traceback może być ustawione tylko na False',
    "await wasn't used with future": 'nie użyto await z future',

    # --- Lib/asyncio/graph.py ---
    'capture_call_graph() is called outside of a running event loop and no *future* to introspect was provided':
        'capture_call_graph() wywołano poza działającą pętlą zdarzeń i nie podano *future* do zbadania',

    # --- Lib/asyncio/locks.py ---
    'Abort or reset of barrier': 'bariera przerwana lub zresetowana',
    'Barrier aborted': 'bariera przerwana',
    'BoundedSemaphore released too many times': 'BoundedSemaphore zwolniony zbyt wiele razy',
    'Lock is not acquired.': 'blokada nie została zdobyta.',
    'Semaphore initial value must be >= 0': 'wartość początkowa Semaphore musi wynosić >= 0',

    # --- Lib/asyncio/proactor_events.py / selector_events.py ---
    'Empty waiter is already set': 'pusty waiter jest już ustawiony',
    'not a regular file': 'nie jest zwykłym plikiem',
    'unable to write; sendfile is in progress': 'nie można pisać; sendfile jest w toku',
    'write_eof() already called': 'write_eof() już wywołane',

    # --- Lib/asyncio/protocols.py / selector_events.py ---
    'get_buffer() returned an empty buffer': 'get_buffer() zwrócił pusty bufor',

    # --- Lib/asyncio/queues.py ---
    'task_done() called too many times': 'task_done() wywołane zbyt wiele razy',

    # --- Lib/asyncio/runners.py / tasks.py ---
    'An asyncio.Future, a coroutine or an awaitable is required':
        'wymagany jest asyncio.Future, korutyna lub awaitable',
    'Runner is closed': 'Runner jest zamknięty',
    'Runner.run() cannot be called from a running event loop':
        'nie można wywołać Runner.run() z działającej pętli zdarzeń',
    'asyncio.run() cannot be called from a running event loop':
        'nie można wywołać asyncio.run() z działającej pętli zdarzeń',

    # --- Lib/asyncio/selector_events.py ---
    'Cannot call write() after write_eof()': 'nie można wywołać write() po write_eof()',
    'Cannot call writelines() after write_eof()': 'nie można wywołać writelines() po write_eof()',
    'unable to writelines; sendfile is in progress':
        'nie można pisać linii; sendfile jest w toku',

    # --- Lib/asyncio/sslproto.py ---
    'Creating _SSLProtocolTransport twice': 'dwukrotne tworzenie _SSLProtocolTransport',
    'Server side SSL needs a valid SSLContext':
        'SSL po stronie serwera wymaga prawidłowego SSLContext',
    'stdlib ssl module not available': 'moduł ssl biblioteki standardowej nie jest dostępny',

    # --- Lib/asyncio/staggered.py ---
    'staggered race failed': 'staggered race nie powiódł się',

    # --- Lib/asyncio/streams.py ---
    'Connection lost': 'połączenie utracone',
    'Limit cannot be <= 0': 'limit nie może wynosić <= 0',
    'Separator is found, but chunk is longer than limit':
        'znaleziono separator, ale fragment jest dłuższy niż limit',
    'Separator is not found, and chunk exceed the limit':
        'nie znaleziono separatora, a fragment przekracza limit',
    'Separator should be at least one-byte string':
        'separator powinien być co najmniej jedno-bajtowym łańcuchem',
    'Separator should contain at least one element':
        'separator powinien zawierać co najmniej jeden element',
    'readexactly size can not be less than zero':
        'rozmiar readexactly nie może być mniejszy niż zero',

    # --- Lib/asyncio/taskgroups.py ---
    'unhandled errors in a TaskGroup': 'nieobsłużone błędy w TaskGroup',

    # --- Lib/asyncio/tasks.py ---
    'A coroutine object is required': 'wymagany jest obiekt korutyny',
    'Invalid delay: NaN (not a number)': 'nieprawidłowe opóźnienie: NaN (nie liczba)',
    'Passing coroutines is forbidden, use tasks explicitly.':
        'przekazywanie korutyn jest zabronione, użyj jawnie obiektów Task',
    'Set of Tasks/Futures is empty.': 'zbiór Tasków/Futures jest pusty.',
    'Task does not support set_exception operation':
        'Task nie obsługuje operacji set_exception',
    'Task does not support set_result operation':
        'Task nie obsługuje operacji set_result',
    'The future belongs to a different loop than the one specified as the loop argument':
        'future należy do innej pętli niż ta określona jako argument loop',

    # --- Lib/asyncio/timeouts.py ---
    'Timeout has already been entered': 'Timeout został już otwarty',
    'Timeout has not been entered': 'Timeout nie został otwarty',
    'Timeout should be used inside a task': 'Timeout powinien być używany wewnątrz Taska',

    # --- Lib/asyncio/trsock.py ---
    'Cannot serialize asyncio.TransportSocket object':
        'nie można serializować obiektu asyncio.TransportSocket',
    'setblocking(): transport sockets cannot be blocking':
        'setblocking(): gniazda transportowe nie mogą być blokujące',
    'settimeout(): only 0 timeout is allowed on transport sockets':
        'settimeout(): na gniazdach transportowych dozwolony jest tylko timeout 0',

    # --- Lib/asyncio/unix_events.py ---
    'Pipe transport is for pipes/sockets only.':
        'transport potokowy jest wyłącznie dla potoków/gniazd.',
    'Pipe transport is only for pipes, sockets and character devices':
        'transport potokowy jest tylko dla potoków, gniazd i urządzeń znakowych',
    'Signals are not really supported on Windows':
        'sygnały nie są w pełni obsługiwane na Windows',
    'coroutines cannot be used with add_signal_handler()':
        'korutyny nie można używać z add_signal_handler()',
    'no path and sock were specified': 'nie określono path ani sock',
    'os.sendfile() is not available': 'os.sendfile() nie jest dostępny',
    'path and sock can not be specified at the same time':
        'nie można określić path i sock jednocześnie',
    'path was not specified, and no sock specified':
        'nie określono path oraz nie podano sock',
    'you have to pass server_hostname when using ssl':
        'należy przekazać server_hostname przy używaniu ssl',

    # --- Lib/asyncio/windows_events.py / windows_utils.py ---
    'IocpProactor is closed': 'IocpProactor jest zamknięty',
    '_WaitCancelFuture must not be cancelled': '_WaitCancelFuture nie może zostać anulowany',
    'negative timeout': 'ujemny czas oczekiwania',
    'timeout too big': 'zbyt duży czas oczekiwania',
    'win32 only': 'tylko win32',
    'I/O operation on closed pipe': 'operacja we/wy na zamkniętym potoku',

    # =========================== FALA 4 ===========================
    # xml — DOM (minidom, xmlbuilder, pulldom), etree (ElementTree,
    # ElementPath) oraz sax.
    # Wykluczone (nie są komunikatami): URL-e/przestrzenie nazw
    # (xhtml, xmlns, XML namespace, fragment-builder, XInclude),
    # stałe białe znaki ' \t\r\n' i regex znaków zabronionych
    # (xml/utils.py), stałe zdarzeń pulldom (CHARACTERS, COMMENT,
    # END_DOCUMENT, END_ELEMENT, IGNORABLE_WHITESPACE,
    # PROCESSING_INSTRUCTION, START_DOCUMENT, START_ELEMENT)
    # oraz '__getitem__' (nazwa metody).

    # --- Lib/xml/dom/__init__.py ---
    'DOMException should not be instantiated directly':
        'nie należy tworzyć DOMException bezpośrednio',

    # --- Lib/xml/dom/domreg.py ---
    'no suitable DOM implementation found': 'nie znaleziono odpowiedniej implementacji DOM',

    # --- Lib/xml/dom/minicompat.py ---
    "attempt to modify read-only attribute 'length'":
        "próba modyfikacji atrybutu 'length' tylko do odczytu",

    # --- Lib/xml/dom/minidom.py ---
    "'--' is not allowed in a comment node":
        "'--' nie jest dozwolone w węźle komentarza",
    "'?>' is not allowed in a processing instruction node":
        "'?>' nie jest dozwolone w węźle instrukcji przetwarzania",
    "']]>' not allowed in a CDATA section":
        "']]>' nie jest dozwolone w sekcji CDATA",
    'Element with no name': 'element bez nazwy',
    'NamedNodeMap instance is read-only': 'instancja NamedNodeMap jest tylko do odczytu',
    "a comment node cannot end with '-'":
        "węzeł komentarza nie może kończyć się na '-'",
    'a public identifier requires a system identifier':
        'identyfikator publiczny wymaga identyfikatora systemowego',
    'attribute node already owned': 'węzeł atrybutu jest już posiadany',
    'cannot append children to an entity node':
        'nie można dołączyć dzieci do węzła encji',
    'cannot import document nodes': 'nie można zaimportować węzłów dokumentu',
    'cannot import document type nodes': 'nie można zaimportować węzłów typu dokumentu',
    'cannot insert children below an entity node':
        'nie można wstawić dzieci poniżej węzła encji',
    'cannot remove children from an entity node':
        'nie można usunąć dzieci z węzła encji',
    'cannot replace children of an entity node':
        'nie można zastąpić dzieci węzła encji',
    'count cannot be negative': 'liczba nie może być ujemna',
    'doctype object owned by another DOM tree':
        'obiekt doctype należy do innego drzewa DOM',
    'illegal offset value': 'niedozwolona wartość przesunięcia',
    "illegal use of 'xml' prefix": "niedozwolone użycie prefiksu 'xml'",
    "illegal use of 'xmlns' prefix": "niedozwolone użycie prefiksu 'xmlns'",
    "illegal use of 'xmlns' prefix for the wrong namespace":
        "niedozwolone użycie prefiksu 'xmlns' dla niewłaściwej przestrzeni nazw",
    'illegal use of prefix without namespaces':
        'niedozwolone użycie prefiksu bez przestrzeni nazw',
    "illegal use of the 'xmlns' attribute": "niedozwolone użycie atrybutu 'xmlns'",
    'node contents must be a string': 'zawartość węzła musi być łańcuchem',
    'offset cannot be beyond end of data': 'przesunięcie nie może wykraczać poza koniec danych',
    'offset cannot be negative': 'przesunięcie nie może być ujemne',
    'renameNode() only applies to element and attribute nodes':
        'renameNode() dotyczy tylko węzłów elementów i atrybutów',
    'two document elements disallowed': 'niedozwolone są dwa elementy dokumentu',
    'value must be a string or Attr object': 'wartość musi być łańcuchem lub obiektem Attr',

    # --- Lib/xml/dom/pulldom.py ---
    'Unknown pending event ': 'nieznane oczekujące zdarzenie ',

    # --- Lib/xml/dom/xmlbuilder.py ---
    "Haven't written this yet...": 'jeszcze tego nie napisano...',
    'asynchronous builders are not supported': 'asynchroniczne buildery nie są obsługiwane',
    'asynchronous document loading is not supported':
        'asynchroniczne wczytywanie dokumentu nie jest obsługiwane',
    "haven't figured out what this means yet": 'jeszcze nie ustalono, co to znaczy',
    "haven't written this yet": 'jeszcze tego nie napisano',
    'not a legal action': 'niedozwolona akcja',
    'schemaType not yet supported': 'schemaType nie jest jeszcze obsługiwany',
    "the writer interface hasn't been written yet!":
        'interfejs writer nie został jeszcze napisany!',
    'unknown value for mode': 'nieznana wartość dla mode',

    # --- Lib/xml/etree/ElementPath.py ---
    'XPath offset from last() must be negative':
        'przesunięcie XPath od last() musi być ujemne',
    'XPath position >= 1 expected': 'oczekiwano pozycji XPath >= 1',
    'cannot use absolute path on element':
        'nie można użyć ścieżki bezwzględnej na elemencie',
    'invalid descendant': 'nieprawidłowy descendant',
    'invalid path': 'nieprawidłowa ścieżka',
    'invalid predicate': 'nieprawidłowy predykat',
    'unsupported expression': 'nieobsługiwane wyrażenie',
    'unsupported function': 'nieobsługiwana funkcja',

    # --- Lib/xml/etree/ElementTree.py ---
    "Either 'xml_data' or 'from_file' must be provided as input":
        "należy podać 'xml_data' lub 'from_file' jako dane wejściowe",
    'ElementTree not initialized': 'ElementTree nie jest zainicjowany',
    'No module named expat; use SimpleXMLTreeBuilder instead':
        'Brak modułu o nazwie expat; użyj zamiast tego SimpleXMLTreeBuilder',
    'Prefix format reserved for internal use':
        'format prefiksu zarezerwowany do użytku wewnętrznego',
    'cannot use non-qualified names with default_namespace option':
        'nie można używać nazw niekwalifikowanych z opcją default_namespace',
    'feed() called after end of stream': 'feed() wywołane po zakończeniu strumienia',
    'flush() called after end of stream': 'flush() wywołane po zakończeniu strumienia',

    # --- Lib/xml/sax/__init__.py ---
    'No parsers found': 'nie znaleziono parserów',

    # --- Lib/xml/sax/expatreader.py ---
    'Cannot set features while parsing': 'nie można ustawiać funkcji podczas parsowania',
    'This version of expat does not support getting the XML string':
        'ta wersja expat nie obsługuje pobierania łańcucha XML',
    'XML string cannot be returned when not parsing':
        'nie można zwrócić łańcucha XML, gdy nie trwa parsowanie',
    'expat does not read external parameter entities':
        'expat nie odczytuje zewnętrznych encji parametrycznych',
    'expat does not report namespace prefixes':
        'expat nie zgłasza prefiksów przestrzeni nazw',
    'expat does not support validation': 'expat nie obsługuje walidacji',
    'expat not supported': 'expat nie jest obsługiwany',

    # --- Lib/xml/sax/xmlreader.py ---
    'Locale support not implemented': 'obsługa ustawień regionalnych nie jest zaimplementowana',
    'This method must be implemented!': 'ta metoda musi być zaimplementowana!',
    'prepareParser must be overridden!': 'prepareParser musi zostać nadpisany!',

    # =========================== FALA 5 ===========================
    # multiprocessing — connection, context, forkserver, heap,
    # managers, pool, popen_forkserver, process, reduction,
    # resource_tracker, shared_memory, sharedctypes, spawn,
    # synchronize, util. (Queues: 'task_done() ...' już polski
    # z fali 3.)
    # Wykluczone (nie są komunikatami): stały stanów pool
    # (INIT, RUN, CLOSE, TERMINATE), prefiksy nazw pamięci
    # współdzielonej ('/psm_', 'wnsm_') oraz stałe util.py
    # (format logowania '[%(levelname)s/...', nazwa trackera
    # 'multiprocessing', prefiksy 'pymp-', 'sock-').
    # Celowo POMINIĘTE: 'unexpected EOF' (forkserver) — identyczny
    # łańcuch w _pyrepl/_module_completer.py:399 porównywany jest
    # z komunikatem tokenizera C (po angielsku); tłumaczenie
    # zepsułoby to porównanie.

    # --- Lib/multiprocessing/connection.py ---
    'Should not get here': 'nie powinno tu dochodzić',
    'at least one of `readable` and `writable` must be True':
        'co najmniej jedno z `readable` i `writable` musi wynosić True',
    'authkey should be a byte string': 'authkey powinien być łańcuchem bajtów',
    'bad message length': 'nieprawidłowa długość wiadomości',
    'buffer length < offset': 'długość bufora < przesunięcie',
    'buffer length < offset + size': 'długość bufora < przesunięcie + rozmiar',
    'concurrent send_bytes() calls are not supported':
        'współbieżne wywołania send_bytes() nie są obsługiwane',
    'connection is read-only': 'połączenie jest tylko do odczytu',
    'connection is write-only': 'połączenie jest tylko do zapisu',
    'digest received was wrong': 'odebrany skrót był nieprawidłowy',
    'digest sent was rejected': 'wysłany skrót został odrzucony',
    'got end of file during message': 'napotkano koniec pliku podczas wiadomości',
    'handle is closed': 'uchwyt jest zamknięty',
    'invalid handle': 'nieprawidłowy uchwyt',
    'listener is closed': 'listener jest zamknięty',
    'negative maxlength': 'ujemny maxlength',
    'negative offset': 'ujemne przesunięcie',
    'offset is negative': 'przesunięcie jest ujemne',
    'offset too large': 'przesunięcie jest zbyt duże',
    "shouldn't get here; expected KeyboardInterrupt":
        'nie powinno tu dochodzić; oczekiwano KeyboardInterrupt',
    'size is negative': 'rozmiar jest ujemny',
    'unrecognized family': 'nierozpoznana rodzina',

    # --- Lib/multiprocessing/context.py ---
    'cannot determine number of cpus': 'nie można ustalić liczby procesorów',
    'cannot set start method of concrete context':
        'nie można ustawić metody startu konkretnego kontekstu',
    'context has already been set': 'kontekst został już ustawiony',
    'forkserver start method not available': 'metoda startu forkserver nie jest dostępna',

    # --- Lib/multiprocessing/forkserver.py ---
    'module_names must be a list of strings': 'module_names musi być listą łańcuchów',
    'should not get here': 'nie powinno tu dochodzić',
    'too many fds': 'za dużo deskryptorów',

    # --- Lib/multiprocessing/heap.py ---
    'Arena is unpicklable because forking was enabled when it was created':
        'Arena nie jest picklowalna, ponieważ podczas jej tworzenia włączono forking',
    'Cannot find name for new mmap': 'nie można znaleźć nazwy dla nowego mmap',

    # --- Lib/multiprocessing/managers.py ---
    'Already started SharedMemoryServer': 'SharedMemoryServer został już uruchomiony',
    'Already started server': 'serwer został już uruchomiony',
    'Manager has shut down': 'Manager został wyłączony',
    'SharedMemoryManager has shut down': 'SharedMemoryManager został wyłączony',
    'Unable to start server': 'nie udało się uruchomić serwera',
    'Without callable, must have one non-keyword argument':
        'bez wywoływalnego musi być jeden argument pozycyjny',
    'initializer must be a callable': 'initializer musi być wywoływalny',

    # --- Lib/multiprocessing/pool.py ---
    'Cannot have cache with result_handler not alive':
        'nie można mieć pamięci podręcznej z nieaktywnym result_handler',
    'In unknown state': 'nieznany stan',
    'Number of processes must be at least 1': 'liczba procesów musi wynosić co najmniej 1',
    'Pool is still running': 'Pool nadal działa',
    'Pool not running': 'Pool nie działa',
    'maxtasksperchild must be a positive int or None':
        'maxtasksperchild musi być dodatnią liczbą całkowitą lub None',
    'pool objects cannot be passed between processes or pickled':
        'obiekty pool nie mogą być przekazywane między procesami ani picklowane',

    # --- Lib/multiprocessing/popen_forkserver.py ---
    'No support for sending fds between processes':
        'brak obsługi wysyłania deskryptorów między procesami',

    # --- Lib/multiprocessing/process.py ---
    'Cannot close a process while it is still running. You should first call join() or terminate().':
        'nie można zamknąć procesu, gdy nadal działa. Najpierw należy wywołać join() lub terminate().',
    'Pickling an AuthenticationString object is disallowed for security reasons':
        'picklowanie obiektu AuthenticationString jest zabronione ze względów bezpieczeństwa',
    'process not started': 'proces nie został uruchomiony',
    'process object is closed': 'obiekt Process jest zamknięty',

    # --- Lib/multiprocessing/reduction.py ---
    'Invalid data received': 'odebrano nieprawidłowe dane',
    'SCM_RIGHTS appears not to be available': 'wydaje się, że SCM_RIGHTS nie jest dostępny',
    'did not receive acknowledgement of fd': 'nie otrzymano potwierdzenia deskryptora',

    # --- Lib/multiprocessing/resource_tracker.py ---
    'Reentrant call into the multiprocessing resource tracker':
        'rekurencyjne wywołanie resource trackera multiprocessing',
    'msg too long': 'wiadomość zbyt długa',
    'noop should never be registered or cleaned up':
        'noop nigdy nie powinien być rejestrowany ani usuwany',
    'shared memory name too long (max 255 bytes)':
        'nazwa pamięci współdzielonej zbyt długa (maks. 255 bajtów)',

    # --- Lib/multiprocessing/shared_memory.py ---
    "'name' can only be None if create=True":
        "'name' może wynosić None tylko gdy create=True",
    "'size' must be a positive integer": "'size' musi być dodatnią liczbą całkowitą",
    "'size' must be a positive number different from zero":
        "'size' musi być dodatnią liczbą różną od zera",
    'Requested position out of range.': 'żądana pozycja poza zakresem.',
    'ShareableList.index(x): x not in list': 'ShareableList.index(x): x nie znajduje się w liście',
    'assignment index out of range': 'indeks przypisania poza zakresem',
    'bytes/str item exceeds available storage': 'element bytes/str przekracza dostępną pamięć',
    'index out of range': 'indeks poza zakresem',

    # --- Lib/multiprocessing/sharedctypes.py ---
    'bad typecode (must be a ctypes type or one of c, b, B, u, h, H, i, I, l, L, q, Q, f or d)':
        'nieprawidłowy typecode (musi być typem ctypes lub jednym z c, b, B, u, h, H, i, I, l, L, q, Q, f lub d)',

    # --- Lib/multiprocessing/spawn.py ---
    '\n        An attempt has been made to start a new process before the\n        current process has finished its bootstrapping phase.\n\n        This probably means that you are not using fork to start your\n        child processes and you have forgotten to use the proper idiom\n        in the main module:\n\n            if __name__ == \'__main__\':\n                freeze_support()\n                ...\n\n        The "freeze_support()" line can be omitted if the program\n        is not going to be frozen to produce an executable.\n\n        To fix this issue, refer to the "Safe importing of main module"\n        section in https://docs.python.org/3/library/multiprocessing.html\n        ':
        '''\n        Podjęto próbę uruchomienia nowego procesu, zanim\n        bieżący proces zakończył fazę bootstrappingu.\n\n        Oznacza to prawdopodobnie, że nie używasz forkowania do uruchamiania\n        procesów potomnych i zapomniałeś o właściwej konwencji\n        w module głównym:\n\n            if __name__ == '__main__':\n                freeze_support()\n                ...\n\n        Linijkę "freeze_support()" można pominąć, jeśli program\n        nie ma być zamrażany w celu wytworzenia pliku wykonywalnego.\n\n        Aby naprawić ten problem, zapoznaj się z sekcją "Safe importing of main module"\n        w https://docs.python.org/3/library/multiprocessing.html\n        ''',

    # --- Lib/multiprocessing/synchronize.py ---
    'A SemLock created in a fork context is being shared with a process in a spawn context. This is not supported. Please use the same context to create multiprocessing objects and Process.':
        'SemLock utworzony w kontekście fork jest współdzielony z procesem w kontekście spawn. Nie jest to obsługiwane. Proszę używać tego samego kontekstu do tworzenia obiektów multiprocessing i Process.',
    'cannot find name for semaphore': 'nie można znaleźć nazwy semafora',

    # --- Lib/multiprocessing/util.py ---
    'Without object, exitpriority cannot be None': 'bez obiektu exitpriority nie może wynosić None',

    # ============================================================
    # FALA 6: zipfile + tarfile (Lib/zipfile/**, Lib/tarfile.py)
    # Celowo POMINIĘTE (już polskie, fala 2 — wspólne matchingi):
    # 'operacja we/wy na zamkniętym pliku.',
    # 'strumień bazowy nie jest pozycjonowalny'.
    # Celowo POMINIĘTE (stałe, nie komunikaty): tarfile.ENCODING =
    # "utf-8".
    # ============================================================

    # --- Lib/zipfile/__init__.py ---
    'Attempt to use ZIP archive that was already closed':
        'podjęto próbę użycia archiwum ZIP, które zostało już zamknięte',
    'Attempt to write ZIP archive that was already closed':
        'podjęto próbę zapisu do archiwum ZIP, które zostało już zamknięte',
    'Attempt to write to ZIP archive that was already closed':
        'podjęto próbę zapisu do archiwum ZIP, które zostało już zamknięte',
    'Bad magic number for central directory': 'nieprawidłowa liczba magiczna katalogu centralnego',
    'Bad magic number for file header': 'nieprawidłowa liczba magiczna nagłówka pliku',
    'Bad offset for central directory': 'nieprawidłowe przesunięcie katalogu centralnego',
    "Can't close the ZIP file while there is an open writing handle on it. Close the writing handle before closing the zip.":
        'nie można zamknąć pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed zamknięciem archiwum zip.',
    "Can't read from the ZIP file while there is an open writing handle on it. Close the writing handle before trying to read.":
        'nie można czytać z pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed próbą odczytu.',
    "Can't reposition in the ZIP file while there is an open writing handle on it. Close the writing handle before trying to read.":
        'nie można przestawiać pozycji w pliku ZIP, gdy ma na nim otwarty uchwyt zapisu. Zamknij uchwyt zapisu przed próbą odczytu.',
    "Can't write to ZIP archive while an open writing handle exists":
        'nie można zapisywać do archiwum ZIP, gdy istnieje otwarty uchwyt zapisu',
    "Can't write to ZIP archive while an open writing handle exists.":
        'nie można zapisywać do archiwum ZIP, gdy istnieje otwarty uchwyt zapisu.',
    "Can't write to the ZIP file while there is another write handle open on it. Close the first handle before opening another.":
        'nie można zapisać do pliku ZIP, gdy ma na nim otwarty inny uchwyt zapisu. Zamknij pierwszy uchwyt przed otwarciem kolejnego.',
    'Compressed size too large, try using force_zip64': 'skompresowany rozmiar zbyt duży, użyj force_zip64',
    'Compression requires the (missing) bz2 module': 'kompresja wymaga modułu bz2 (brak)',
    'Compression requires the (missing) compression.zstd module':
        'kompresja wymaga modułu compression.zstd (brak)',
    'Compression requires the (missing) lzma module': 'kompresja wymaga modułu lzma (brak)',
    'Compression requires the (missing) zlib module': 'kompresja wymaga modułu zlib (brak)',
    'Corrupt unicode path extra field (0x7075)': 'uszkodzone dodatkowe pole unicode path (0x7075)',
    'Corrupt unicode path extra field (0x7075): invalid utf-8 bytes':
        'uszkodzone dodatkowe pole unicode path (0x7075): nieprawidłowe bajty utf-8',
    'Corrupt zip64 end of central directory locator': 'uszkodzony lokalizator końca katalogu centralnego zip64',
    'Corrupt zip64 end of central directory record': 'uszkodzony rekord końca katalogu centralnego zip64',
    'Empty filename.': 'pusta nazwa pliku.',
    'Expected type str or ZipInfo': 'oczekiwano typu str lub ZipInfo',
    'File is not a zip file': 'plik nie jest plikiem zip',
    'File size too large, try using force_zip64': 'rozmiar pliku zbyt duży, użyj force_zip64',
    'Files added with writepy() must end with ".py"':
        'pliki dodane za pomocą writepy() muszą kończyć się na ".py"',
    'Filesize would require ZIP64 extensions': 'rozmiar pliku wymagałby rozszerzeń ZIP64',
    "Mode must be 'r', 'w', 'x', or 'a'": "tryb musi wynosić 'r', 'w', 'x' lub 'a'",
    'That compression method is not supported': 'ta metoda kompresji nie jest obsługiwana',
    'The given ZipInfo does not describe a directory': 'podany ZipInfo nie opisuje katalogu',
    'Truncated central directory': 'obcięty katalog centralny',
    'Truncated file header': 'obcięty nagłówek pliku',
    'Unknown I/O error': 'nieznany błąd we/wy',
    'ZIP does not support timestamps before 1980': 'ZIP nie obsługuje sygnatur czasu przed 1980 rokiem',
    'Zip64 end of central directory record not found':
        'nie znaleziono rekordu końca katalogu centralnego Zip64',
    "ZipFile requires mode 'r', 'w', 'x', or 'a'": "ZipFile wymaga trybu 'r', 'w', 'x' lub 'a'",
    'compressed patched data (flag bit 5)': 'skompresowane łatanie danych (bit flagi 5)',
    'force_zip64 is True, but allowZip64 was False when opening the ZIP file.':
        'force_zip64 wynosi True, ale allowZip64 wynosiło False podczas otwierania pliku ZIP.',
    'metadata_encoding is only supported for reading files':
        'metadata_encoding jest obsługiwane tylko do odczytu plików',
    'open() requires mode "r" or "w"': 'open() wymaga trybu "r" lub "w"',
    'pwd is only supported for reading files': 'pwd jest obsługiwane tylko do odczytu plików',
    'read from closed file.': 'odczyt z zamkniętego pliku.',
    'seek on closed file.': 'pozycjonowanie w zamkniętym pliku.',
    'strong encryption (flag bit 6)': 'silne szyfrowanie (bit flagi 6)',
    'tell on closed file.': 'tell na zamkniętym pliku.',
    'whence must be os.SEEK_SET (0), os.SEEK_CUR (1), or os.SEEK_END (2)':
        'whence musi wynosić os.SEEK_SET (0), os.SEEK_CUR (1) lub os.SEEK_END (2)',
    "write() requires mode 'w', 'x', or 'a'": "write() wymaga trybu 'w', 'x' lub 'a'",
    'zipfiles that span multiple disks are not supported':
        'zipfiles rozłożone na wiele dysków nie są obsługiwane',

    # --- Lib/zipfile/_path/__init__.py ---
    "Can't listdir a file": 'nie można wykonać listdir na pliku',
    'encoding args invalid for binary operation': 'argumenty encoding nieprawidłowe dla operacji binarnej',

    # --- Lib/zipfile/_path/glob.py ---
    '** must appear alone in a path segment': '** musi występować samodzielnie w segmencie ścieżki',

    # --- Lib/tarfile.py ---
    'Invalid argument': 'nieprawidłowy argument',
    'TarInfo.type must not be None': 'TarInfo.type nie może wynosić None',
    'bad checksum': 'nieprawidłowa suma kontrolna',
    'bz2 module is not available': 'moduł bz2 nie jest dostępny',
    'cannot extract (sym)link as file object': 'nie można wypakować (sym)linku jako obiektu pliku',
    'compression.zstd module is not available': 'moduł compression.zstd nie jest dostępny',
    'compresslevel is only valid for w|gz and w|bz2 modes':
        'compresslevel jest prawidłowe tylko w trybach w|gz i w|bz2',
    'could not change mode': 'nie udało się zmienić trybu',
    'could not change modification time': 'nie udało się zmienić czasu modyfikacji',
    'could not change owner': 'nie udało się zmienić właściciela',
    'empty file': 'pusty plik',
    'empty header': 'pusty nagłówek',
    'end of file header': 'nagłówek końca pliku',
    'fifo not supported by system': 'fifo nie jest obsługiwany przez system',
    'fileobj not provided for non zero-size regular file':
        'nie podano fileobj dla zwykłego pliku o niezerowym rozmiarze',
    'gzip module is not available': 'moduł gzip nie jest dostępny',
    'invalid compressed data': 'nieprawidłowe skompresowane dane',
    'invalid format': 'nieprawidłowy format',
    'invalid header': 'nieprawidłowy nagłówek',
    'invalid offset': 'nieprawidłowe przesunięcie',
    'linkname is too long': 'nazwa linku zbyt długa',
    'lzma module is not available': 'moduł lzma nie jest dostępny',
    'metadata cannot contain None': 'metadata nie może zawierać None',
    "mode must be 'r' or 'w'": "tryb musi wynosić 'r' lub 'w'",
    "mode must be 'r', 'a', 'w' or 'x'": "tryb musi wynosić 'r', 'a', 'w' lub 'x'",
    "mode must be 'r', 'w' or 'x'": "tryb musi wynosić 'r', 'w' lub 'x'",
    'name is too long': 'nazwa zbyt długa',
    'not a bzip2 file': 'to nie jest plik bzip2',
    'not a gzip file': 'to nie jest plik gzip',
    'not a zstd file': 'to nie jest plik zstd',
    'not an lzma file': 'to nie jest plik lzma',
    'nothing to open': 'nie ma nic do otwarcia',
    'overflow in number field': 'przepełnienie w polu liczbowym',
    'preset is only valid for w|xz mode': 'preset jest prawidłowe tylko w trybie w|xz',
    'seeking backwards is not allowed': 'pozycjonowanie w tył nie jest dozwolone',
    'special devices not supported by system': 'urządzenia specjalne nie są obsługiwane przez system',
    'truncated header': 'obcięty nagłówek',
    'unable to resolve link inside archive': 'nie można rozwiązać linku wewnątrz archiwum',
    'undiscernible mode': 'nieczytelny tryb',
    'unexpected end of data': 'nieoczekiwany koniec danych',
    'unsupported compression method': 'nieobsługiwana metoda kompresji',
    'zlib module is not available': 'moduł zlib nie jest dostępny',

    # ============================================================
    # FALA 7: tkinter (Lib/tkinter/**)
    # Celowo POMINIĘTE (protokół Tcl/Tk — wartości opcji przekazywane
    # do Tcl, nie komunikaty): 71 stałych z tkinter/constants.py
    # ('anchor', 'center', 'nsew', ...), tokeny z dialog.py ('questhead'),
    # font.py ('bold', 'italic', 'normal', 'roman') oraz messagebox.py
    # ('abort', 'ok', 'yesno', ...) — typy ikon, wagi czcionek i zestawy
    # przycisków. Zgodnie z zasadą: tylko pełne komunikaty.
    # ============================================================

    # --- Lib/tkinter/__init__.py ---
    'No master specified and tkinter is configured to not support default root':
        'nie podano mastera, a tkinter jest skonfigurowany bez obsługi domyślnego roota',
    'Tcl list representing a dict is expected to contain an even number of elements':
        'oczekiwano, że lista Tcl reprezentująca słownik będzie zawierała parzystą liczbę elementów',
    'id must be a valid identifier returned from after or after_idle':
        'id musi być prawidłowym identyfikatorem zwróconym przez after lub after_idle',
    'invalid literal for getboolean()': 'nieprawidłowy literał dla getboolean()',
    'name must be a string': 'name musi być tekstem',
    'wm_attributes() options have been specified as positional and keyword arguments':
        'opcje wm_attributes() podano jednocześnie jako argumenty pozycyjne i nazwane',

    # ============================================================
    # FALA 8: email (Lib/email/**)
    # Celowo POMINIĘTE: białe znaki i separatory ('', '\n', '\r\n', ' ',
    # ' \t', '; ', ', ', '_', "'"), nazwy kodowań ('unknown-8bit',
    # 'us-ascii') oraz szablony .format() (np. "Expected 'atom' or
    # 'quoted-string' but found '{}'") — szablony to osobna fala.
    # ============================================================

    # --- Lib/email/_header_value_parser.py ---
    "Expected 'atom' or 'quoted-string' but found nothing.":
        "Oczekiwano 'atom' lub 'quoted-string', ale nie znaleziono niczego.",
    'Expected value but found end of string':
        'oczekiwano wartości, ale znaleziono koniec tekstu',
    'Incomplete parameter': 'niekompletny parametr',
    'Invalid Domain': 'nieprawidłowa domena',
    "Parameter not followed by '='": "po parametrze nie następuje '='",
    'end of header while parsing obs-route':
        'koniec nagłówka podczas parsowania obs-route',
    'expected domain-literal': 'oczekiwano domain-literal',
    'max_line_length is too small to fit an encoded word':
        'max_line_length jest zbyt mały, aby zmieścić zakodowane słowo',

    # --- Lib/email/charset.py ---
    'SHORTEST not allowed for body_enc': 'SHORTEST niedozwolony dla body_enc',

    # --- Lib/email/contentmanager.py ---
    'message/partial is not supported for Message objects':
        'message/partial nie jest obsługiwany dla obiektów Message',
    'set_content not valid on multipart':
        'set_content nie jest prawidłowe na multipart',

    # --- Lib/email/generator.py (template %(type)s/%(filename)s zachowane 1:1) ---
    '[Non-text (%(type)s) part of message omitted, filename %(filename)s]':
        '[Pominięto część komunikatu niebędącą tekstem (%(type)s), nazwa pliku %(filename)s]',

    # --- Lib/email/header.py ---
    'Base64 decoding error': 'Błąd dekodowania Base64',

    # --- Lib/email/headerregistry.py ---
    'addrspec specified when username and/or domain also specified':
        'addrspec podano, gdy username i/lub domain również podano',
    'invalid arguments; address parts cannot contain CR or LF':
        'nieprawidłowe argumenty; części adresu nie mogą zawierać CR lub LF',

    # --- Lib/email/message.py ---
    'Attach is not valid on a message with a non-multipart payload':
        'Attach nie jest prawidłowe na komunikacie z nie-multipart payload',
    'No Content-Type header found': 'Nie znaleziono nagłówka Content-Type',
    'Truncated input': 'Obcięte wejście',
    '`begin` line not found': 'nie znaleziono linii `begin`',

    # --- Lib/email/mime/*.py ---
    'Invalid application MIME subtype': 'Nieprawidłowy podtyp MIME aplikacji',
    'Could not find audio MIME subtype': 'Nie udało się znaleźć podtypu MIME audio',
    'Could not guess image MIME subtype': 'Nie udało się odgadnąć podtypu MIME image',
    'Argument is not an instance of Message': 'Argument nie jest instancją Message',
    'Cannot attach additional subparts to non-multipart/*':
        'Nie można dołączyć dodatkowych podczęści do non-multipart/*',

    # --- Lib/email/policy.py ---
    'Header values may not contain linefeed or carriage return characters':
        'Wartości nagłówków nie mogą zawierać znaków nowej linii ani powrotu karoski',

    # --- Lib/email/quoprimime.py ---
    'maxlinelen must be at least 4': 'maxlinelen musi wynosić co najmniej 4',

    # --- Lib/email/utils.py ---
    'usegmt option requires a UTC datetime':
        'opcja usegmt wymaga obiektu datetime UTC',

    # ============================================================
    # FALA 9: profiling i narzędzia diagnostyczne (Lib/profiling/**,
    # _colorize.py, pstats.py, profile.py, timeit.py, dis.py, traceback.py,
    # tracemalloc.py, trace.py)
    # Celowo POMINIĘTE: 42 kody ANSI z _colorize.py (protokół terminala),
    # nazwy kolumn ('line', 'name', 'nfl', 'pcalls', 'stdname', 'nsamples'),
    # szablon nazwy pliku 'file_{:04d}.html', separator '  --' (dis.py),
    # pragma '#pragma NO COVER' (trace.py).
    # ============================================================

    # --- Lib/dis.py ---
    'no last traceback to disassemble':
        'brak ostatniego śladu stosu do zdisasemblowania',

    # --- Lib/profile.py ---
    'Subclasses must override .calibrate().':
        'Klasy pochodne muszą przesłaniać .calibrate().',

    # --- Lib/profiling/sampling/__main__.py ---
    '🔒 Permission Error: Unable to access process memory on macOS\n\n'
    'Tachyon needs elevated permissions to profile processes. Try one of these solutions:\n\n'
    "1. Try running again with elevated permissions by running 'sudo -E !!'.\n\n"
    '2. If targeting system Python processes:\n'
    "   Note: Apple's System Integrity Protection (SIP) may block access to system\n"
    '   Python binaries. Consider using a user-installed Python instead.\n':
        '🔒 Błąd uprawnień: brak dostępu do pamięci procesu na macOS\n\n'
        'Tachyon potrzebuje podniesionych uprawnień do profilowania procesów. Spróbuj jednego z tych rozwiązań:\n\n'
        "1. Spróbuj uruchomić ponownie z podniesionymi uprawnieniami przez 'sudo -E !!'.\n\n"
        '2. Jeśli celem są systemowe procesy Pythona:\n'
        '   Uwaga: Apple System Integrity Protection (SIP) może blokować dostęp do\n'
        '   binariów systemowego Pythona. Rozważ użycie Pythona zainstalowanego przez użytkownika.\n',
    '\n🔒 Tachyon was unable to access process memory. This could be because tachyon\n'
    'has insufficient privileges (the required capability is CAP_SYS_PTRACE).\n'
    'Unprivileged processes cannot trace processes that they cannot send signals\n'
    'to or those running set-user-ID/set-group-ID programs, for security reasons.\n\n'
    'If your uid matches the uid of the target process you want to analyze, you\n'
    "can do one of the following to get 'ptrace' scope permissions:\n\n"
    "* If you are running inside a Docker container, you need to make sure you\n"
    "  start the container using the '--cap-add=SYS_PTRACE' or '--privileged'\n"
    '  command line arguments. Notice that this may not be enough if you are not\n'
    "  running as 'root' inside the Docker container as you may need to disable\n"
    '  hardening (see next points).\n\n'
    "* Try running again with elevated permissions by running 'sudo -E !!'.\n\n"
    "* You can disable kernel hardening for the current session temporarily (until\n"
    "  a reboot happens) by running 'echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope'.\n":
        '\n🔒 Tachyon nie mógł uzyskać dostępu do pamięci procesu. Może się tak stać, bo tachyon\n'
        'ma za mało uprawnień (wymaganym uprawnieniem jest CAP_SYS_PTRACE).\n'
        'Procesy bez uprawnień nie mogą śledzić procesów, do których nie mogą wysyłać\n'
        'sygnałów ani tych, które działają jako programy set-user-ID/set-group-ID —\n'
        'ze względów bezpieczeństwa.\n\n'
        'Jeśli twoje uid zgadza się z uid procesem docelowym, który chcesz\n'
        'analizować, możesz zrobić jedno z następujących, aby uzyskać uprawnienia\n'
        "w zakresie 'ptrace':\n\n"
        "* Jeśli działasz w kontenerze Docker, upewnij się, że uruchamiasz go\n"
        "  z argumentami '--cap-add=SYS_PTRACE' lub '--privileged'.\n"
        '  Pamiętaj, że to może nie wystarczyć, gdy wewnątrz kontenera nie\n'
        "  działasz jako 'root' — być może będziesz musiał wyłączyć hardening\n"
        '  (zobacz następne punkty).\n\n'
        "* Spróbuj uruchomić ponownie z podniesionymi uprawnieniami przez 'sudo -E !!'.\n\n"
        "* Możesz tymczasowo wyłączyć hardening jądra dla bieżącej sesji (do\n"
        "  restartu) przez 'echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope'.\n",
    '\n🔒 Tachyon requires administrator rights to access process memory on Windows.\n'
    'Please run your command prompt as Administrator and try again.\n':
        '\n🔒 Tachyon wymaga uprawnień administratora, aby uzyskać dostęp do pamięci\n'
        'procesu na Windows. Uruchom wiersz poleceń jako administrator i spróbuj ponownie.\n',
    '\n🔒 Tachyon was unable to access the target process due to operating\n'
    'system restrictions or missing privileges.\n':
        '\n🔒 Tachyon nie mógł uzyskać dostępu do procesu docelowego z powodu\n'
        'ograniczeń systemu operacyjnego lub braku uprawnień.\n',

    # --- Lib/profiling/sampling/_sync_coordinator.py ---
    'Insufficient arguments. Expected: <sync_port> <cwd> <target> [args...]':
        'Za mało argumentów. Oczekiwano: <sync_port> <cwd> <target> [args...]',
    'Module name required after -m': 'Po -m wymagana jest nazwa modułu',
    'No target specified': 'Nie podano celu',
    'Port out of range': 'Port poza zakresem',

    # --- Lib/profiling/sampling/binary_reader.py ---
    'Reader not open. Use as context manager.':
        'Reader nie jest otwarty. Użyj jako menedżera kontekstu.',

    # --- Lib/profiling/sampling/cli.py ---
    'Binary format requires an output file': 'Format binarny wymaga pliku wyjściowego',
    'Differential flamegraph requires a baseline file':
        'Flamegraph różnicowy wymaga pliku bazowego',
    'Process failed to signal readiness within timeout':
        'Proces nie sygnalizował gotowości w zadanym czasie',
    'Sample a process\'s stack frames and generate profiling data.\n\n'
    'Examples:\n'
    '  # Run and profile a script\n'
    '  `python -m profiling.sampling run script.py arg1 arg2`\n\n'
    '  # Attach to a running process\n'
    '  `python -m profiling.sampling attach 1234`\n\n'
    "  # Dump a running process's current stack\n"
    '  `python -m profiling.sampling dump 1234`\n\n'
    '  # Live interactive mode for a script\n'
    '  `python -m profiling.sampling run --live script.py`\n\n'
    '  # Live interactive mode for a running process\n'
    '  `python -m profiling.sampling attach --live 1234`\n\n'
    'Use `python -m profiling.sampling <command> --help` for command-specific help.':
        'Pobiera ramki stosu procesu i generuje dane profilowania.\n\n'
        'Przykłady:\n'
        '  # Uruchom i profiluj skrypt\n'
        '  `python -m profiling.sampling run script.py arg1 arg2`\n\n'
        '  # Podłącz do działającego procesu\n'
        '  `python -m profiling.sampling attach 1234`\n\n'
        '  # Zrzuć bieżący stos działającego procesu\n'
        '  `python -m profiling.sampling dump 1234`\n\n'
        '  # Interaktywny tryb live dla skryptu\n'
        '  `python -m profiling.sampling run --live script.py`\n\n'
        '  # Interaktywny tryb live dla działającego procesu\n'
        '  `python -m profiling.sampling attach --live 1234`\n\n'
        'Użyj `python -m profiling.sampling <polecenie> --help`, aby zobaczyć\n'
        'pomoc dotyczącą konkretnego polecenia.',

    # --- Lib/profiling/sampling/gecko_collector.py ---
    'GeckoCollector has already been exported':
        'GeckoCollector został już wyeksportowany',
    'cannot append to GeckoCollector after export':
        'nie można dodawać do GeckoCollector po eksporcie',

    # --- Lib/profiling/sampling/live_collector/collector.py ---
    'Export to file is not supported in live mode. Use the live TUI to view statistics in real-time.':
        'Eksport do pliku nie jest obsługiwany w trybie live. Użyj interaktywnego TUI, aby przeglądać statystyki w czasie rzeczywistym.',

    # --- Lib/profiling/sampling/live_collector/widgets.py ---
    'Use render_bar method instead': 'Użyj zamiast tego metody render_bar',

    # --- Lib/profiling/sampling/stack_collector.py ---
    'Baseline profiling mode does not match current mode':
        'Tryb profilowania bazowego nie odpowiada bieżącemu trybowi',

    # --- Lib/pstats.py ---
    "Can't have mixed argument type": 'nie można mieszać typów argumentów',

    # --- Lib/timeit.py ---
    'setup is neither a string nor callable': 'setup nie jest tekstem ani wywoływalnym',
    'stmt is neither a string nor callable': 'stmt nie jest tekstem ani wywoływalnym',

    # --- Lib/traceback.py ---
    'Both or neither of value and tb must be given':
        'Należy podać zarówno value, jak i tb, albo żadne z nich',
    'no last exception': 'brak ostatniego wyjątku',

    # --- Lib/tracemalloc.py ---
    'the tracemalloc module must be tracing memory allocations to take a snapshot':
        'moduł tracemalloc musi śledzić alokacje pamięci, aby wykonać snapshot',

    # ============================================================
    # FALA 10: liczby i daty (Lib/_pydatetime.py, _pydecimal.py,
    # fractions.py, _pylong.py)
    # Celowo POMINIĘTE: nazwy trybów zaokrągleń ('ROUND_UP', 'ROUND_DOWN',
    # 'ROUND_CEILING', 'ROUND_FLOOR', 'ROUND_HALF_DOWN', 'ROUND_HALF_EVEN',
    # 'ROUND_HALF_UP', 'ROUND_05UP') oraz stała SPEC_VERSION = '1.70'
    # w _pydecimal.py. Komunikaty _pylong.py celowo lustrzą polskie
    # komunikaty poziomu C ('dzielenie przez zero', 'nieprawidłowy literał
    # dla liczba_całkowita() z podstawą 10').
    # ============================================================

    # --- Lib/_pydatetime.py ---
    "'NoneType' object cannot be interpreted as an integer":
        'obiekt \'NoneType\' nie może być interpretowany jako liczba całkowita',
    'Argument must be a str': 'Argument musi być tekstem',
    'Argument must be an ASCII str': 'Argument musi być tekstem ASCII',
    'Failed to encode latin1 string when unpickling a date object. pickle.load(data, encoding=\'latin1\') is assumed.':
        'Nie udało się zakodować tekstu latin1 podczas deserializacji obiektu date. Zakładano pickle.load(data, encoding=\'latin1\').',
    'Failed to encode latin1 string when unpickling a datetime object. pickle.load(data, encoding=\'latin1\') is assumed.':
        'Nie udało się zakodować tekstu latin1 podczas deserializacji obiektu datetime. Zakładano pickle.load(data, encoding=\'latin1\').',
    'Failed to encode latin1 string when unpickling a time object. pickle.load(data, encoding=\'latin1\') is assumed.':
        'Nie udało się zakodować tekstu latin1 podczas deserializacji obiektu time. Zakładano pickle.load(data, encoding=\'latin1\').',
    'Inconsistent use of dash separator': 'Niespójne użycie separatora z myślnikiem',
    'Invalid ISO string': 'Nieprawidłowy tekst ISO',
    'Invalid isoformat string': 'Nieprawidłowy tekst isoformat',
    'Invalid microsecond separator': 'Nieprawidłowy separator mikrosekund',
    'Isoformat time too short': 'Za krótki czas w formacie isoformat',
    'Malformed time zone string': 'Nieprawidłowy tekst strefy czasowej',
    'Minute, second, and microsecond must be 0 when hour is 24':
        'Minuta, sekunda i mikrosekunda muszą wynosić 0, gdy godzina to 24',
    'Non-digit values in fraction': 'niecyfrowe wartości w części ułamkowej',
    'Unknown timespec value': 'nieznana wartość timespec',
    'bad tzinfo state arg': 'nieprawidłowy argument stanu tzinfo',
    'cannot compare naive and aware datetimes':
        'nie można porównywać dat naive i aware',
    'cannot compare naive and aware times':
        'nie można porównywać czasów naive i aware',
    'cannot mix naive and timezone-aware time':
        'nie można mieszać czasu naive i timezone-aware',
    'date argument must be a date instance': 'argument date musi być instancją date',
    'dst() argument must be a datetime instance or None':
        'argument dst() musi być instancją datetime lub None',
    'dt.tzinfo is not self': 'dt.tzinfo nie jest self',
    'fromisoformat: argument must be str': 'fromisoformat: argument musi być tekstem',
    'fromutc() argument must be a datetime instance or None':
        'argument fromutc() musi być instancją datetime lub None',
    'fromutc() requires a datetime argument': 'fromutc() wymaga argumentu datetime',
    'fromutc() requires a non-None dst() result':
        'fromutc() wymaga wyniku dst() innego niż None',
    'fromutc() requires a non-None utcoffset() result':
        'fromutc() wymaga wyniku utcoffset() innego niż None',
    'fromutc(): dt.dst gave inconsistent results; cannot convert':
        'fromutc(): dt.dst zwróciło niespójne wyniki; nie można przekonwertować',
    'fromutc: dt.tzinfo is not self': 'fromutc: dt.tzinfo nie jest self',
    'minute, second, and microsecond must be 0 when hour is 24':
        'minuta, sekunda i mikrosekunda muszą wynosić 0, gdy godzina to 24',
    'offset must be a timedelta': 'offset musi być obiektem timedelta',
    'result out of range': 'wynik poza zakresem',
    'time argument must be a time instance': 'argument time musi być instancją time',
    "type 'datetime.timezone' is not an acceptable base type":
        "typ 'datetime.timezone' nie jest prawidłowym typem bazowym",
    'tz argument must be an instance of tzinfo':
        'argument tz musi być instancją tzinfo',
    'tzinfo subclass must override dst()': 'klasa pochodna tzinfo musi przesłaniać dst()',
    'tzinfo subclass must override tzname()': 'klasa pochodna tzinfo musi przesłaniać tzname()',
    'tzinfo subclass must override utcoffset()':
        'klasa pochodna tzinfo musi przesłaniać utcoffset()',
    'tzname() argument must be a datetime instance or None':
        'argument tzname() musi być instancją datetime lub None',
    'utcoffset() argument must be a datetime instance or None':
        'argument utcoffset() musi być instancją datetime lub None',

    # --- Lib/_pydecimal.py ---
    'Both arguments to _sqrt_nearest should be positive.':
        'Oba argumenty _sqrt_nearest powinny być dodatnie.',
    'Cannot convert NaN to integer': 'Nie można przekonwertować NaN na liczbę całkowitą',
    'Cannot convert infinity to integer':
        'Nie można przekonwertować nieskończoności na liczbę całkowitą',
    'Cannot convert signaling NaN to float':
        'Nie można przekonwertować sygnalizowanego NaN na float',
    'Cannot hash a signaling NaN value.':
        'Nie można wyliczyć hashu sygnalizowanej wartości NaN.',
    'Invalid sign.  The first value in the tuple should be an integer; either 0 for a positive number or 1 for a negative number.':
        'Nieprawidłowy znak.  Pierwszą wartością w krotce powinna być liczba całkowita: 0 dla liczby dodatniej albo 1 dla liczby ujemnej.',
    'Invalid tuple size in creation of Decimal from list or tuple.  The list or tuple should have exactly three elements.':
        'Nieprawidłowy rozmiar krotki podczas tworzenia Decimal z listy lub krotki.  Lista lub krotka powinna mieć dokładnie trzy elementy.',
    'Second argument to round should be integral':
        'Drugi argument round powinien być całkowity',
    'The argument to _log10_lb should be nonnegative.':
        'Argument _log10_lb powinien być nieujemny.',
    'The second value in the tuple must be composed of integers in the range 0 through 9.':
        'Druga wartość w krotce musi składać się z liczb całkowitych z zakresu od 0 do 9.',
    "The third value in the tuple must be an integer, or one of the strings 'F', 'n', 'N'.":
        "Trzecia wartość w krotce musi być liczbą całkowitą albo jednym z tekstów 'F', 'n', 'N'.",
    'Unrecognised alignment field': 'nierozpoznane pole wyrównania',
    'argument must be int or float.': 'argument musi być int lub float.',
    'argument should be at least 1 in _round':
        'argument w _round powinien wynosić co najmniej 1',
    'cannot convert Infinity to integer ratio':
        'nie można przekonwertować nieskończoności na iloraz liczb całkowitych',
    'cannot convert NaN to integer ratio':
        'nie można przekonwertować NaN na iloraz liczb całkowitych',
    'cannot round a NaN': 'nie można zaokrąlić NaN',
    'cannot round an infinity': 'nie można zaokrąlić nieskończoności',
    'canonical requires a Decimal as an argument.':
        'canonical wymaga Decimal jako argumentu.',
    'group length should be positive': 'długość grupy powinna być dodatnia',
    'is_canonical requires a Decimal as an argument.':
        'is_canonical wymaga Decimal jako argumentu.',
    'p should be nonnegative': 'p powinno być nieujemne',
    'unrecognised format for grouping': 'nierozpoznany format grupowania',

    # --- Lib/_pylong.py (lustra komunikatów poziomu C) ---
    'division by zero': 'dzielenie przez zero',
    'invalid literal for int() with base 10':
        'nieprawidłowy literał dla liczba_całkowita() z podstawą 10',

    # --- Lib/fractions.py ---
    'argument should be a Rational instance or have the as_integer_ratio() method':
        'argument powinien być instancją Rational albo mieć metodę as_integer_ratio()',
    'argument should be a string or a Rational instance or have the as_integer_ratio() method':
        'argument powinien być tekstem, instancją Rational albo mieć metodę as_integer_ratio()',
    'both arguments should be Rational instances':
        'oba argumenty powinny być instancjami Rational',
    'max_denominator should be at least 1':
        'max_denominator powinno wynosić co najmniej 1',

    # ============================================================
    # FALA 11: współbieżność i inspekcja (Lib/concurrent/**, Lib/_pyrepl/**,
    # Lib/inspect.py)
    # Celowo POMINIĘTE: nazwy stanów i stałe API ('PENDING', 'RUNNING',
    # 'FINISHED', 'CANCELLED', 'CANCELLED_AND_NOTIFIED', 'ALL_COMPLETED',
    # 'FIRST_COMPLETED', 'FIRST_EXCEPTION', '_AS_COMPLETED', 'UNBOUND',
    # 'AGEN_*', 'CORO_*', 'GEN_*', wartości _kind Parameter: 'positional-only',
    # 'positional or keyword', 'keyword-only', 'variadic positional',
    # 'variadic keyword'), nazwy metod/funkcji (_module_completer:
    # 'parse_import', 'parse_from_import', 'parse_dotted_name', 'pop',
    # 'pop_name', 'pop_string'), tokeny komend ('kill', 'terminate',
    # 'repaint' = SIGWINCH_EVENT), sekwencje ANSI i kody klawiszy
    # (windows_console.py, '\\C-'), puste znaki i litery trybów
    # (historical_reader: '', 'f', 'r'; main: '').
    # ============================================================

    # --- Lib/_pyrepl/keymap.py ---
    '\\C- followed by invalid key': 'po \\C- następuje nieprawidłowy klawisz',

    # --- Lib/_pyrepl/main.py ---
    'Windows 10 TH2 or later required': 'wymagany Windows 10 TH2 lub nowszy',

    # --- Lib/_pyrepl/readline.py ---
    'embedded null character': 'wpleciony znak null',

    # --- Lib/_pyrepl/terminfo.py ---
    'NUL character found in `terminal_name`':
        'w `terminal_name` znaleziono znak NUL',
    '`terminal_name` cannot be empty': '`terminal_name` nie może być pusty',
    '`terminal_name` cannot contain path separators':
        '`terminal_name` nie może zawierać separatorów ścieżek',
    '`terminal_name` must be a string': '`terminal_name` musi być tekstem',

    # --- Lib/_pyrepl/unix_console.py ---
    'insufficient terminal (horizontal)': 'terminal zbyt mały (poziomo)',
    'insufficient terminal (vertical)': 'terminal zbyt mały (pionowo)',

    # --- Lib/_pyrepl/windows_console.py ---
    'No repaint support': 'Brak obsługi odświeżania',
    'Windows only': 'Tylko Windows',
    'push_char not supported on Windows': 'push_char nie jest obsługiwany na Windows',

    # --- Lib/concurrent/futures/_base.py ---
    'Future in unexpected state': 'Future w nieoczekiwanym stanie',
    'buffersize must be None or > 0': 'buffersize musi być None albo > 0',
    'buffersize must be an integer or None':
        'buffersize musi być liczbą całkowitą albo None',

    # --- Lib/concurrent/futures/interpreter.py ---
    'scripts not supported': 'skrypty nie są obsługiwane',

    # --- Lib/concurrent/futures/process.py (i thread.py — te same komunikaty) ---
    'cannot schedule new futures after interpreter shutdown':
        'nie można planować nowych futures po zamknięciu interpretera',
    'cannot schedule new futures after shutdown':
        'nie można planować nowych futures po zamknięciu',
    'chunksize must be >= 1.': 'chunksize musi wynosić co najmniej 1.',
    "max_tasks_per_child is incompatible with the 'fork' multiprocessing start method; supply a different mp_context.":
        "max_tasks_per_child jest niekompatybilne z metodą startu 'fork' w multiprocessing; podaj inny mp_context.",
    'max_tasks_per_child must be >= 1': 'max_tasks_per_child musi wynosić co najmniej 1',
    'max_tasks_per_child must be an integer':
        'max_tasks_per_child musi być liczbą całkowitą',
    'max_workers must be greater than 0': 'max_workers musi być większe od 0',
    'operation on closed _ThreadWakeup': 'operacja na zamkniętym _ThreadWakeup',

    # --- Lib/concurrent/interpreters/_crossinterp.py ---
    'already used': 'już użyty',
    "item's original interpreter destroyed":
        'oryginalny interpreter elementu został zniszczony',

    # --- Lib/concurrent/interpreters/_queues.py ---
    'timeout value must be non-negative': 'wartość timeout musi być nieujemna',

    # --- Lib/inspect.py ---
    'Annotations are not currently supported':
        'Adnotacje nie są obecnie obsługiwane',
    "__dict__ is special, don't want the proxy":
        '__dict__ jest specjalny, nie chcemy proxy',
    'could not find code object': 'nie udało się znaleźć obiektu kodu',
    'could not find function definition':
        'nie udało się znaleźć definicji funkcji',
    'could not get source code': 'nie udało się pobrać kodu źródłowego',
    'invalid argument type': 'nieprawidłowy typ argumentu',
    'invalid method signature': 'nieprawidłowa sygnatura metody',
    'lineno is out of bounds': 'lineno poza zakresem',
    'name is a required attribute for Parameter':
        'name jest wymaganym atrybutem dla Parameter',
    'source code not available': 'kod źródłowy niedostępny',
    'too many positional arguments': 'za dużo argumentów pozycyjnych',
    'unsupported callable': 'nieobsługiwany wywoływalny',

    # ============================================================
    # FALA 12: sieć (Lib/http/**, urllib/**, wsgiref/**, xmlrpc/**)
    # Celowo POMINIĘTE: stany HTTPConnection ('Idle', 'Request-sent',
    # 'Request-started', 'UNKNOWN'), tokeny protokołu ('#HttpOnly_',
    # 'HTTPOnly', "%/;:@&=+$,!~*'()", 'text/html;charset=utf-8'),
    # zbiór znaków niedozwolonych i '#' (urllib/parse.py). Szablon
    # strony błędu http/server.py: przetłumaczony tylko tekst widoczny;
    # atrybut lang="en" i specyfikatory %(code)d/%(message)s/%(code)s/
    # %(explain)s bez zmian.
    # ============================================================

    # --- Lib/http/client.py ---
    "Can't set up tunnel for established connection":
        'nie można nawiązać tunelu dla już nawiązanego połączenia',
    'Remote end closed connection without response':
        'Końiec zdalny zamknął połączenie bez odpowiedzi',
    'chunk size': 'rozmiar fragmentu',
    'header line': 'wiersz nagłówka',
    'invalid chunk size': 'nieprawidłowy rozmiar fragmentu',
    'status line': 'wiersz statusu',
    'trailer line': 'wiersz dopełnienia',

    # --- Lib/http/cookiejar.py ---
    '# Netscape HTTP Cookie File\n'
    '# http://curl.haxx.se/rfc/cookie_spec.html\n'
    '# This is a generated file!  Do not edit.\n\n':
        '# Netscape HTTP Cookie File\n'
        '# http://curl.haxx.se/rfc/cookie_spec.html\n'
        '# Ten plik jest wygenerowany!  Nie edytuj.\n\n',
    'a filename was not supplied (nor was the CookieJar instance initialised with one)':
        'nie podano nazwy pliku (instancja CookieJar nie została też zainicjalizowana z nazwą)',
    'domain and path must be given to remove a cookie by name':
        'do usunięcia ciasteczka po nazwie muszą być podane domena i ścieżka',
    'domain must be given to remove cookies by path':
        'do usunięcia ciasteczek po ścieżce musi być podana domena',
    'if port is None, port_specified must be false':
        'jeśli port to None, port_specified musi być ustawione na False',

    # --- Lib/http/cookies.py ---
    'Control characters are not allowed in cookies':
        'znaki sterujące nie są dozwolone w ciasteczkach',

    # --- Lib/http/server.py ---
    '<!DOCTYPE HTML>\n'
    '<html lang="en">\n'
    '    <head>\n'
    '        <meta charset="utf-8">\n'
    '        <style type="text/css">\n'
    '            :root {\n'
    '                color-scheme: light dark;\n'
    '            }\n'
    '        </style>\n'
    '        <title>Error response</title>\n'
    '    </head>\n'
    '    <body>\n'
    '        <h1>Error response</h1>\n'
    '        <p>Error code: %(code)d</p>\n'
    '        <p>Message: %(message)s.</p>\n'
    '        <p>Error code explanation: %(code)s - %(explain)s.</p>\n'
    '    </body>\n'
    '</html>\n':
        '<!DOCTYPE HTML>\n'
        '<html lang="en">\n'
        '    <head>\n'
        '        <meta charset="utf-8">\n'
        '        <style type="text/css">\n'
        '            :root {\n'
        '                color-scheme: light dark;\n'
        '            }\n'
        '        </style>\n'
        '        <title>Odpowiedź błędu</title>\n'
        '    </head>\n'
        '    <body>\n'
        '        <h1>Odpowiedź błędu</h1>\n'
        '        <p>Kod błędu: %(code)d</p>\n'
        '        <p>Komunikat: %(message)s.</p>\n'
        '        <p>Wyjaśnienie kodu błędu: %(code)s - %(explain)s.</p>\n'
        '    </body>\n'
        '</html>\n',
    'SSL module is missing; HTTPS support is unavailable':
        'Brak modułu SSL; obsługa HTTPS jest niedostępna',
    'non digit in http version': 'niecyfra w wersji http',
    'unreasonable length http version': 'nierozsądna długość wersji http',

    # --- Lib/urllib/parse.py ---
    'An IPv4 address cannot be in brackets': 'Adres IPv4 nie może być w nawiasach',
    'Cannot distinguish between empty and not defined URI components in the result of parsing URL with missing_as_none=False':
        'Nie można odróżnić pustych od niezdefiniowanych komponentów URI w wyniku parsowania URL z missing_as_none=False',
    'Cannot mix str and non-str arguments': 'nie można mieszać argumentów str i nie-str',
    'IPvFuture address is invalid': 'adres IPvFuture jest nieprawidłowy',
    'Invalid IPv6 URL': 'Nieprawidłowy URL IPv6',
    'Max number of fields exceeded': 'przekroczono maksymalną liczbę pól',
    'Port out of range 0-65535': 'Port poza zakresem 0-65535',
    'Separator must be of type string or bytes.':
        'Separator musi być typu string lub bytes.',
    'not a valid non-string sequence or mapping object':
        'nie jest prawidłową sekwencją inną niż tekst ani obiektem mapowania',
    "quote() doesn't support 'encoding' for bytes":
        "quote() nie obsługuje 'encoding' dla bytes",
    "quote() doesn't support 'errors' for bytes":
        "quote() nie obsługuje 'errors' dla bytes",
    'quote_from_bytes() expected bytes': 'quote_from_bytes() oczekiwał bytes',

    # --- Lib/urllib/request.py ---
    'Control characters not allowed in data: mediatype':
        'znaki sterujące niedozwolone w data: mediatype',
    "URL is missing a 'file:' scheme": 'URL nie ma schematu \'file:\'',
    'file:// scheme is supported only on localhost':
        'schemat file:// jest obsługiwany tylko na localhost',
    'ftp error: no host given': 'błąd ftp: nie podano hosta',
    'no host given': 'nie podano hosta',

    # --- Lib/urllib/response.py ---
    'I/O operation on closed file': 'operacja We/Wy na zamkniętym pliku',

    # --- Lib/urllib/robotparser.py ---
    '$ not at the end of path': '$ nie na końcu ścieżki',

    # --- Lib/wsgiref/handlers.py ---
    'Control characters are not allowed in status':
        'znaki sterujące nie są dozwolone w statusie',
    'Headers already set!': 'Nagłówki są już ustawione!',
    'Status message must begin w/3-digit code':
        'Komunikat statusu musi zaczynać się od 3-cyfrowego kodu',
    'Status message must have a space after code':
        'Komunikat statusu musi mieć spację po kodzie',
    'Status must be at least 4 characters':
        'Status musi mieć co najmniej 4 znaki',
    'write() before start_response()': 'write() przed start_response()',

    # --- Lib/wsgiref/headers.py ---
    'Control characters not allowed in headers':
        'znaki sterujące niedozwolone w nagłówkach',
    'Headers must be a list of name/value tuples':
        'Nagłówki muszą być listą krotek nazwa/wartość',

    # --- Lib/xmlrpc/client.py ---
    'bad boolean value': 'nieprawidłowa wartość logiczna',
    'cannot marshal None unless allow_none is enabled':
        'nie można serializować None, jeśli allow_none nie jest włączone',
    'cannot marshal recursive dictionaries':
        'nie można serializować rekurencyjnych słowników',
    'cannot marshal recursive sequences':
        'nie można serializować rekurencyjnych sekwencji',
    'dictionary key must be string': 'klucz słownika musi być tekstem',
    'int exceeds XML-RPC limits': 'int przekracza limity XML-RPC',
    'invalid data': 'nieprawidłowe dane',
    'max gzipped payload length exceeded':
        'przekroczono maksymalną długość payloadu w formacie gzip',
    'unexpected type in multicall result': 'nieoczekiwany typ w wyniku multicall',
    'unsupported XML-RPC protocol': 'nieobsługiwany protokół XML-RPC',
    "your version of http.client doesn't support HTTPS":
        'Twoja wersja http.client nie obsługuje HTTPS',

    # ============================================================
    # FALA 13: testy i debugery (Lib/unittest/**, doctest.py, pdb.py,
    # bdb.py, cmd.py)
    # Celowo POMINIĘTE: znaczniki doctest ('...', '<BLANKLINE>'),
    # format logowania '%(levelname)s:%(name)s:%(message)s'
    # (unittest/_log.py), etykiety strumieni '\nStderr:\n%s' i
    # '\nStdout:\n%s' (unittest/result.py), prompt '(Cmd) ' i alfabet
    # (cmd.py), przykładowa komenda TESTCMD = 'import x; x.main()'
    # (pdb.py — to kod, nie komunikat).
    # ============================================================

    # --- Lib/bdb.py ---
    'Another debugger is using the monitoring tool':
        'Inny debugger korzysta z narzędzia monitorowania',
    'Breakpoint number expected': 'Oczekiwano numeru punktu przerwania',
    'subclass of bdb must implement do_clear()':
        'klasa pochodna bdb musi implementować do_clear()',

    # --- Lib/doctest.py ---
    'Expected a module, string, or None': 'Oczekiwano modułu, tekstu albo None',
    'Module-relative files may not have absolute paths':
        'Pliki względem modułu nie mogą mieć ścieżek bezwzględnych',
    'Only reporting flags allowed': 'Dozwolone są tylko flagi raportowania',
    'Package may only be specified for module-relative paths.':
        'Package można podawać tylko dla ścieżek względem modułu.',
    'all examples were skipped': 'wszystkie przykłady pominięte',
    'object must be a class or function':
        'obiektem musi być klasą albo funkcją',

    # --- Lib/pdb.py ---
    'A valid traceback must be passed if no exception is being handled':
        'Należy przekazać prawidłowy ślad stosu, jeśli nie obsługiwany jest żaden wyjątek',
    'Incomplete command': 'Niekompletna komenda',
    'stdin is not a TTY': 'stdin nie jest TTY',

    # --- Lib/unittest/case.py ---
    '\nDiff is %s characters long. Set self.maxDiff to None to see it.':
        '\nDiff ma długość %s znaków. Ustaw self.maxDiff na None, aby go zobaczyć.',
    'module cleanup failed': 'czyszczenie modułu nie powiodło się',
    'specify delta or places not both': 'podaj delta albo places, nie oba naraz',
    'subtests cannot be run directly': 'subtestów nie można uruchamiać bezpośrednio',

    # --- Lib/unittest/loader.py ---
    'Can not use builtin modules as dotted module names':
        'nie można używać modułów wbudowanych jako nazw modułów z kropkami',
    'Test cases should not be derived from TestSuite. Maybe you meant to derive from TestCase?':
        'TestCases nie powinny być dziedziczone po TestSuite. Może chodziło o dziedziczenie po TestCase?',

    # --- Lib/unittest/main.py (szablony %(prog)s) ---
    "Examples:\n"
    "  %(prog)s                           - run default set of tests\n"
    "  %(prog)s MyTestSuite               - run suite 'MyTestSuite'\n"
    "  %(prog)s MyTestCase.testSomething  - run MyTestCase.testSomething\n"
    "  %(prog)s MyTestCase                - run all 'test*' test methods\n"
    "                                       in MyTestCase\n":
        "Przykłady:\n"
        "  %(prog)s                           - uruchom domyślny zestaw testów\n"
        "  %(prog)s MyTestSuite               - uruchom zestaw 'MyTestSuite'\n"
        "  %(prog)s MyTestCase.testSomething  - uruchom MyTestCase.testSomething\n"
        "  %(prog)s MyTestCase                - uruchom wszystkie metody testowe 'test*'\n"
        "                                       w MyTestCase\n",
    'Examples:\n'
    '  %(prog)s test_module               - run tests from test_module\n'
    '  %(prog)s module.TestClass          - run tests from module.TestClass\n'
    '  %(prog)s module.Class.test_method  - run specified test method\n'
    '  %(prog)s path/to/test_file.py      - run tests from test_file.py\n':
        'Przykłady:\n'
        '  %(prog)s test_module               - uruchom testy z test_module\n'
        '  %(prog)s module.TestClass          - uruchom testy z module.TestClass\n'
        '  %(prog)s module.Class.test_method  - uruchom określoną metodę testową\n'
        '  %(prog)s path/to/test_file.py      - uruchom testy z test_file.py\n',

    # --- Lib/unittest/mock.py ---
    "Can't pass kwargs to a mock we aren't creating":
        "nie można podawać kwargs do mocka, którego nie tworzymy",
    "Can't provide explicit spec_set *and* spec or autospec":
        'nie można podać jawnie spec_set *i* spec albo autospec',
    "Can't specify spec and autospec":
        'nie można określić jednocześnie spec i autospec',
    "Can't use 'autospec' with create=True":
        "nie można użyć 'autospec' z create=True",
    "Can't use 'spec' with create=True":
        "nie można użyć 'spec' z create=True",
    "Cannot use 'autospec' and 'new_callable' together":
        "nie można użyć 'autospec' i 'new_callable' razem",
    "Cannot use 'new' and 'new_callable' together":
        "nie można użyć 'new' i 'new_callable' razem",
    'Instance can not be True when create_autospec is mocking an async function':
        'Instance nie może być True, gdy create_autospec mockuje funkcję asynchroniczną',
    'Must supply at least one keyword argument with patch.multiple':
        'Należy podać co najmniej jeden argument nazwany z patch.multiple',
    'Patch is already started': 'Patch jest już uruchomiony',
    'autospec creates the mock for you. Can\'t specify autospec and new.':
        'autospec tworzy mocka za ciebie. Nie można określić autospec i new.',

    # --- Lib/unittest/signals.py ---
    'expected SIGINT signal handler to be signal.SIG_IGN, signal.SIG_DFL, or a callable object':
        'oczekiwano, że obsługa SIGINT będzie signal.SIG_IGN, signal.SIG_DFL albo obiektem wywoływalnym',

    # --- Lib/unittest/suite.py ---
    'TestCases and TestSuites must be instantiated before passing them to addTest()':
        'TestCases and TestSuites muszą być zainstantjonowane, zanim zostaną przekazane do addTest()',
    'tests must be an iterable of tests, not a string':
        'tests muszą być iterowalną testów, a nie tekstem',

    # ============================================================
    # FALA 14: formaty danych (Lib/compression/**, configparser.py,
    # dbm/**, gzip.py, json/**, pickletools.py, plistlib.py, wave.py,
    # xml/**)
    # Celowo POMINIĘTE: wzorce regex z komentarzami (configparser.py —
    # tekst wzorca nigdy nie jest widoczny dla użytkownika), stała
    # sekcji 'DEFAULT' (configparser), polecenia SQL (dbm/sqlite3.py),
    # tryby 'rb'/'wb' (gzip.py), zbiór znaków białych ' \t\n\r'
    # (json/decoder.py), URI przestrzeni nazw i stałe zdarzeń pulldom
    # (xml/**).
    # ============================================================

    # --- Lib/compression/_common/_streams.py ---
    'Compressed data ended before the end-of-stream marker was reached':
        'Skompresowane dane zakończyły się przed osiągnięciem znacznika końca strumienia',
    'Compressed file ended before the end-of-stream marker was reached':
        'Skompresowany plik zakończył się przed osiągnięciem znacznika końca strumienia',
    'Seeking is only supported on files open for reading':
        'Przewijanie jest obsługiwane tylko w plikach otwartych do odczytu',
    'The underlying file object does not support seeking':
        'Bazowy obiekt pliku nie obsługuje przewijania',

    # --- Lib/compression/zstd/__init__.py ---
    'The samples are empty content, can\'t finalize the dictionary.':
        'Próbki są pustą zawartością; nie można sfinalizować słownika.',
    'dict_size argument should be an int object.':
        'argument dict_size powinien być obiektem int.',
    'level argument should be an int object.':
        'argument level powinien być obiektem int.',
    'samples contained no data; can\'t train dictionary.':
        'próbki nie zawierały danych; nie można trenować słownika.',
    'zstd_dict argument should be a ZstdDict object.':
        'argument zstd_dict powinien być obiektem ZstdDict.',

    # --- Lib/compression/zstd/_zstdfile.py ---
    'Argument "encoding" not supported in binary mode':
        'Argument "encoding" nie jest obsługiwany w trybie binarnym',
    'Argument "errors" not supported in binary mode':
        'Argument "errors" nie jest obsługiwany w trybie binarnym',
    'Argument "newline" not supported in binary mode':
        'Argument "newline" nie jest obsługiwany w trybie binarnym',
    'Invalid mode argument, expected either ZstdFile.FLUSH_FRAME or ZstdFile.FLUSH_BLOCK':
        'nieprawidłowy argument mode, oczekiwano ZstdFile.FLUSH_FRAME albo ZstdFile.FLUSH_BLOCK',
    'file must be a file-like object or a str, bytes, or PathLike object':
        'file musi być obiektem przypominającym plik albo obiektem str, bytes lub PathLike',
    'level is illegal in read mode': 'level jest niedozwolony w trybie odczytu',
    'level must be int or None': 'level musi być typu int albo None',
    'mode must be a str': 'mode musi być typu str',
    'options must be a dict or None': 'options musi być typu dict albo None',

    # --- Lib/configparser.py ---
    'Cannot remove the default section.': 'Nie można usunąć sekcji domyślnej.',
    'Incompatible key: cannot use "" as a name':
        'Niezgodny klucz: nie można użyć "" jako nazwy',
    'option keys must be strings': 'klucze opcji muszą być tekstami',
    'option values must be strings': 'wartości opcji muszą być tekstami',
    'section names must be strings or UNNAMED_SECTION':
        'nazwy sekcji muszą być tekstami albo UNNAMED_SECTION',

    # --- Lib/dbm/** ---
    "db file doesn't exist; use 'c' or 'n' flag to create a new db":
        "plik bazy danych nie istnieje; użyj flagi 'c' albo 'n', aby utworzyć nową bazę danych",
    'db type could not be determined': 'nie udało się określić typu bazy danych',
    'DBM object has already been closed': 'Obiekt DBM został już zamknięty',
    "Flag must be one of 'r', 'w', 'c', or 'n'":
        'Flaga musi być jedną z: \'r\', \'w\', \'c\' albo \'n\'',
    'The database is opened for reading only':
        'Baza danych jest otwarta tylko do odczytu',
    'keys must be bytes or strings': 'klucze muszą być bajtami albo tekstami',
    'values must be bytes or strings': 'wartości muszą być bajtami albo tekstami',
    'DBM object does not support reinitialization':
        'Obiekt DBM nie obsługuje ponownej inicjalizacji',

    # --- Lib/gzip.py ---
    "Argument 'encoding' not supported in binary mode":
        "Argument 'encoding' nie jest obsługiwany w trybie binarnym",
    "Argument 'errors' not supported in binary mode":
        "Argument 'errors' nie jest obsługiwany w trybie binarnym",
    "Argument 'newline' not supported in binary mode":
        "Argument 'newline' nie jest obsługiwany w trybie binarnym",
    'CRC check failed': 'Sprawdzenie CRC nie powiodło się',
    "Can't rewind in write mode": 'nie można przewijać do początku w trybie zapisu',
    'Incorrect length of data produced': 'nieprawidłowa długość wytworzonych danych',
    'Negative seek in write mode': 'ujemne przewijanie w trybie zapisu',
    'Seek from end not supported': 'przewijanie od końca nie jest obsługiwane',
    'Unknown compression method': 'nieznana metoda kompresji',
    'filename must be a str or bytes object, or a file':
        'filename musi być obiektem str albo bytes, albo plikiem',
    'lost gzip_file': 'utracono gzip_file',
    'write() on closed GzipFile object': 'write() na zamkniętym obiekcie GzipFile',

    # --- Lib/json/** ---
    'Unexpected UTF-8 BOM (decode using utf-8-sig)':
        'nieoczekiwana BOM UTF-8 (dekoduj za pomocą utf-8-sig)',
    "Expecting ',' delimiter": "Oczekiwano separatora ','",
    "Expecting ':' delimiter": "Oczekiwano separatora ':'",
    'Expecting property name enclosed in double quotes':
        'Oczekiwano nazwy właściwości ujętej w podwójne cudzysłowy',
    'Expecting value': 'Oczekiwano wartości',
    'Extra data': 'Dodatkowe dane',
    'Illegal trailing comma before end of array':
        'Niedozwolony przecinek końcowy przed końcem tablicy',
    'Illegal trailing comma before end of object':
        'Niedozwolony przecinek końcowy przed końcem obiektu',
    'Unterminated string starting at': 'Niezamknięty tekst zaczynający się od',
    'Circular reference detected': 'Wykryto odwołanie cykliczne',

    # --- Lib/pickletools.py ---
    'no newline found when trying to read stringnl':
        'nie znaleziono znaku nowej linii przy próbie odczytu stringnl',
    'no newline found when trying to read unicodestringnl':
        'nie znaleziono znaku nowej linii przy próbie odczytu unicodestringnl',
    'not enough data in stream to read float8':
        'za mało danych w strumieniu, aby odczytać float8',
    'not enough data in stream to read int4':
        'za mało danych w strumieniu, aby odczytać int4',
    'not enough data in stream to read long1':
        'za mało danych w strumieniu, aby odczytać long1',
    'not enough data in stream to read long4':
        'za mało danych w strumieniu, aby odczytać long4',
    'not enough data in stream to read uint1':
        'za mało danych w strumieniu, aby odczytać uint1',
    'not enough data in stream to read uint2':
        'za mało danych w strumieniu, aby odczytać uint2',
    'not enough data in stream to read uint4':
        'za mało danych w strumieniu, aby odczytać uint4',
    'not enough data in stream to read uint8':
        'za mało danych w strumieniu, aby odczytać uint8',
    'pickle exhausted before seeing STOP':
        'pickle wyczerpany przed napotkaniem STOP',

    # --- Lib/plistlib.py ---
    'UIDs cannot be >= 2**64': 'UIDs nie mogą być >= 2**64',
    'UIDs must be positive': 'UIDs muszą być dodatnie',
    'XML entity declarations are not supported in plist files':
        'Deklaracje encji XML nie są obsługiwane w plikach plist',
    'data must be an int': 'data musi być typu int',
    'keys must be strings': 'klucze muszą być tekstami',
    "strings can't contain control characters; use bytes instead":
        'teksty nie mogą zawierać znaków sterujących; użyj zamiast tego bytes',
    'value must be bytes-like object when fmt is FMT_BINARY':
        'value musi być obiektem przypominającym bajty, gdy fmt to FMT_BINARY',

    # --- Lib/wave.py ---
    '# channels not specified': 'nie określono liczby kanałów',
    'bad # of channels': 'nieprawidłowa liczba kanałów',
    'bad frame rate': 'nieprawidłowa częstotliwość klatek',
    'bad sample width': 'nieprawidłowa szerokość próbki',
    'cannot change parameters after starting to write':
        'nie można zmieniać parametrów po rozpoczęciu zapisu',
    'cannot seek': 'nie można przewijać',
    'data chunk before fmt chunk': 'fragment data przed fragmentem fmt',
    'file does not start with RIFF id':
        'plik nie zaczyna się od identyfikatora RIFF',
    'fmt chunk and/or data chunk missing':
        'brak fragmentu fmt i/lub fragmentu data',
    'frame rate not set': 'nie ustawiono częstotliwości klatek',
    "mode must be 'r', 'rb', 'w', or 'wb'":
        "mode musi być jednym z: 'r', 'rb', 'w' albo 'wb'",
    'not a WAVE file': 'to nie jest plik WAVE',
    'not all parameters set': 'nie wszystkie parametry są ustawione',
    'number of channels not set': 'nie ustawiono liczby kanałów',
    'position not in range': 'pozycja poza zakresem',
    'sample width not set': 'nie ustawiono szerokości próbki',
    'sample width not specified': 'nie określono szerokości próbki',
    'sampling rate not specified': 'nie określono częstotliwości próbkowania',
    'unsupported compression type': 'nieobsługiwany typ kompresji',
    'unsupported sample width for IEEE float format':
        'nieobsługiwana szerokość próbki dla formatu zmiennoprzecinkowego IEEE',
    'unsupported wave format': 'nieobsługiwany format wave',

    # ============================================================
    # FALA 15: argumenty CLI i typowanie (Lib/argparse.py, typing.py)
    # Celowo POMINIĘTE: tokeny nargs/metavar argparse ('*', '+', '...',
    # '?', 'A...', '==SUPPRESS==', '_unrecognized_args') oraz 24 stany
    # maszyn asyncio (base_futures PENDING/FINISHED/CANCELLED, locks
    # FILLING/DRAINING/RESETTING/BROKEN, runners CREATED/INITIALIZED/
    # CLOSED, sslproto DO_HANDSHAKE/.../WRAPPED, timeouts
    # ENTERED/EXPIRING/EXPIRED/EXITED).
    # ============================================================

    # --- Lib/argparse.py ---
    '.__call__() not defined': '.__call__() nie jest zdefiniowany',
    'argument groups cannot be nested': 'grupy argumentów nie mogą być zagnieżdżane',
    'badly formed help string': 'nieprawidłowo sformułowany łańcuch pomocy',
    'cannot have multiple subparser arguments':
        'nie można mieć wielu argumentów subparserów',
    'dest supplied twice for positional argument, did you mean metavar?':
        'dest podany dwukrotnie dla argumentu pozycyjnego; czy chodziło o metavar?',
    'invalid nargs value': 'nieprawidłowa wartość nargs',
    'length of metavar tuple does not match nargs':
        'długość krotki metavar nie odpowiada nargs',
    'mutually exclusive groups cannot be nested':
        'grupy wzajemnie wyłączne nie mogą być zagnieżdżane',
    'nargs for append actions must be != 0; if arg strings are not supplying the value to append, the append const action may be more appropriate':
        'nargs dla akcji append musi być != 0; jeśli łańcuchy argumentów nie dostarczają wartości do dodania, bardziej odpowiednia może być akcja append const',
    'nargs for positionals must be != 0': 'nargs dla argumentów pozycyjnych musi być != 0',
    'nargs for store actions must be != 0; if you have nothing to store, actions such as store true or store const may be more appropriate':
        'nargs dla akcji store musi być != 0; jeśli nie masz nic do zapamiętania, bardziej odpowiednie mogą być akcje store true albo store const',
    'parents must be a list of ArgumentParser':
        'parents musi być listą obiektów ArgumentParser',

    # --- Lib/typing.py ---
    'Annotated[...] should be used with at least two arguments (a type and an annotation).':
        'Annotated[...] należy używać z co najmniej dwoma argumentami (typem i adnotacją).',
    'Annotated[...] should not be used with an unpacked TypeVarTuple':
        'Annotated[...] nie powinno się używać z rozwiniętym TypeVarTuple',
    'Any cannot be instantiated': 'Any nie może być instancjonowane',
    'Callable must be used as Callable[[arg, ...], result].':
        'Callable należy używać jako Callable[[arg, ...], result].',
    'Cannot inherit from Generic[...] multiple times.':
        'Nie można wielokrotnie dziedziczyć po Generic[...].',
    'Cannot inherit from plain Generic': 'Nie można dziedziczyć po zwykłym Generic',
    'Cannot subclass special typing classes':
        'Nie można dziedziczyć po specjalnych klasach typowania',
    'Cannot take a Concatenate of no types.':
        'Nie można utworzyć Concatenate z zerową liczbą typów.',
    'Instance and class checks can only be used with @runtime_checkable protocols':
        'Sprawdzanie instancji i klas można używać tylko z protokołami @runtime_checkable',
    'More than one unpacked arbitrary-length tuple argument':
        'więcej niż jeden argument krotki o dowolnej długości z Unpack',
    'Protocols cannot be instantiated': 'Protokoły nie mogą być instancjonowane',
    'Subscripted generics cannot be used with class and instance checks':
        'Subskrybowane generyki nie mogą być używane ze sprawdzaniem klas i instancji',
    'The last parameter to Concatenate should be a ParamSpec variable or ellipsis.':
        'Ostatnim parametrem Concatenate powinno być zmienne ParamSpec albo wielokropek.',
    'Type parameter with a default follows TypeVarTuple':
        'Parameter typu z domyślną wartością następuje po TypeVarTuple',
    'TypedDict does not support instance and class checks':
        'TypedDict nie obsługuje sprawdzania instancji i klas',
    'Unpack[...] must be used with a tuple type':
        'Unpack[...] należy używać z typem krotki',
    'You should not call an overloaded function. '
    'A series of @overload-decorated functions '
    'outside a stub module should always be followed '
    'by an implementation that is not @overload-ed.':
        'Nie należy wywoływać przeciążonej funkcji. Seria funkcji z dekoratorem '
        '@overload poza modułem stub powinna być zawsze kontynuowana '
        'implementacją bez dekoratora @overload.',
    'can only inherit from a NamedTuple type and Generic':
        'można dziedziczyć tylko po typie NamedTuple i Generic',
    'cannot inherit from both a TypedDict type and a non-TypedDict base class':
        'nie można dziedziczyć jednocześnie po typie TypedDict i po klasie bazowej innej niż TypedDict',
    'issubclass() arg 1 must be a class': 'arg 1 funkcji issubclass() musi być klasą',
    'typing.Any cannot be used with isinstance()':
        'typing.Any nie może być używane z isinstance()',
    'uses of super() and __class__ are unsupported in methods of NamedTuple subclasses':
        'użycia super() i __class__ nie są obsługiwane w metodach podklas NamedTuple',

    # ============================================================
    # FALA 16: poczta i sieć (Lib/imaplib.py, ipaddress.py, logging/**,
    # poplib.py, smtplib.py, ssl.py, uuid.py)
    # Celowo POMINIĘTE: domyślny format '%(levelname)s:%(name)s:%(message)s'
    # (logging/__init__.py), terminator '\r\n' (smtplib.py), '-ERR EOF'
    # (poplib.py — bez tekstu do tłumaczenia), znaczniki PEM
    # '-----BEGIN/END CERTIFICATE-----' i OIDs 1.3.6.1.5.5.7.3.1/.2
    # (ssl.py). Klucz 'Non-blocking socket (timeout=0) is not supported'
    # wspólny dla imaplib/poplib/smtplib.
    # ============================================================

    # --- Lib/imaplib.py ---
    'CRAM-MD5 authentication is not supported':
        'Uwierzytelnianie CRAM-MD5 nie jest obsługiwane',
    "Couldn't establish TLS session": 'Nie można nawiązać sesji TLS',
    'NUL, CR and LF not allowed in commands': 'NUL, CR i LF niedozwolone w komendach',
    'Non-None charset not valid in UTF8 mode':
        'Kodowanie inne niż None nie jest prawidłowe w trybie UTF8',
    'Non-blocking socket (timeout=0) is not supported':
        'Gniazdo nieblokujące (timeout=0) nie jest obsługiwane',
    'SSL support missing': 'Brak obsługi SSL',
    'Server does not support ENABLE': 'Serwer nie obsługuje ENABLE',
    'Server does not support IMAP4 IDLE': 'Serwer nie obsługuje IMAP4 IDLE',
    'TLS not supported by server': 'TLS nie jest obsługiwany przez serwer',
    'TLS session already established': 'Sesja TLS już nawiązana',
    '_pop() only works during IDLE': '_pop() działa tylko podczas IDLE',
    'burst() requires a socket connection': 'burst() wymaga połączenia gniazda',
    'date_time must be aware': 'date_time musi zawierać informację o strefie',
    'date_time not of a known type': 'date_time nieznanego typu',
    'duration requires a socket connection': 'duration wymaga połączenia gniazda',
    'mailbox status changed to READ-ONLY': 'stan skrzynki zmieniony na READ-ONLY',
    'no CAPABILITY response from server': 'brak odpowiedzi CAPABILITY od serwera',
    'server not IMAP4 compliant': 'serwer niezgodny z IMAP4',
    'socket error: EOF': 'błąd gniazda: EOF',
    'unexpected data after STARTTLS response':
        'nieoczekiwane dane po odpowiedzi STARTTLS',

    # --- Lib/ipaddress.py ---
    'Address cannot be empty': 'Adres nie może być pusty',
    'Address negative or too large for IPv4': 'Adres ujemny lub zbyt duży dla IPv4',
    'Address negative or too large for IPv6': 'Adres ujemny lub zbyt duży dla IPv6',
    'Empty octet not permitted': 'Pusty oktet niedozwolony',
    'IPv6 address is too large': 'Adres IPv6 jest zbyt duży',
    'address out of range': 'adres poza zakresem',
    'cannot set prefixlen_diff and new_prefix':
        'nie można ustawić jednocześnie prefixlen_diff i new_prefix',
    'first and last must be IP addresses, not networks':
        'first i last muszą być adresami IP, a nie sieciami',
    'last IP address must be greater than first':
        'ostatni adres IP musi być większy niż pierwszy',
    'new prefix must be longer': 'nowy prefiks musi być dłuższy',
    'new prefix must be shorter': 'nowy prefiks musi być krótszy',
    'prefix length diff must be > 0': 'różnica długości prefiksów musi być > 0',
    'unknown IP version': 'nieznana wersja IP',

    # --- Lib/logging/** ---
    "'stream' and 'filename' should not be specified together":
        "'stream' i 'filename' nie powinny być podawane razem",
    "'stream' or 'filename' should not be specified together with 'handlers'":
        "'stream' lub 'filename' nie powinny być podawane razem z 'handlers'",
    'A logger name must be a string': 'Nazwa loggera musi być tekstem',
    'emit must be implemented by Handler subclasses':
        'emit musi być implementowany przez podklasy Handler',
    "invalid format: bare '$' not allowed": "nieprawidłowy format: goły '$' niedozwolony",
    'invalid format: no fields': 'nieprawidłowy format: brak pól',
    'level must be an integer': 'level musi być liczbą całkowitą',
    'logger cannot be pickled': 'loggera nie można zapiklować',
    'Unable to configure root logger': 'Nie można skonfigurować root loggera',
    "dictionary doesn't specify a version": 'słownik nie określa wersji',
    'target not configured yet': 'cel nie jest jeszcze skonfigurowany',
    'Listener already started': 'Listener jest już uruchomiony',
    'context parameter only makes sense with secure=True':
        'parametr context ma sens tylko z secure=True',
    'method must be GET or POST': 'method musi być GET albo POST',

    # --- Lib/poplib.py ---
    '-ERR APOP not supported by server': '-ERR APOP nie jest obsługiwany przez serwer',
    '-ERR CAPA not supported by server': '-ERR CAPA nie jest obsługiwany przez serwer',
    '-ERR STLS not supported by server': '-ERR STLS nie jest obsługiwany przez serwer',
    '-ERR TLS session already established': '-ERR sesja TLS już nawiązana',
    '-ERR TLS support missing': '-ERR Brak obsługi TLS',
    'Control characters not allowed in commands':
        'znaki sterujące niedozwolone w komendach',
    'Invalid STAT response data: non-numeric values':
        'nieprawidłowe dane odpowiedzi STAT: wartości nieliczbowe',
    'Invalid STAT response format': 'nieprawidłowy format odpowiedzi STAT',
    'line too long': 'wiersz za długi',

    # --- Lib/smtplib.py ---
    'CRAM-MD5 is not supported': 'CRAM-MD5 nie jest obsługiwany',
    'Connection unexpectedly closed': 'połączenie niespodziewanie zamknięte',
    'No SSL support included in this Python': 'Brak obsługi SSL w tym Pythonie',
    'No suitable authentication method found.':
        'Nie znaleziono odpowiedniej metody uwierzytelniania.',
    'One or more source or delivery addresses require'
    ' internationalized email support, but the server'
    ' does not advertise the required SMTPUTF8 capability':
        'Jeden lub więcej adresów źródłowych lub dostarczenia wymaga'
        ' obsługi zinternacjonalizowanej poczty e-mail, ale serwer'
        ' nie reklamuje wymaganej możliwości SMTPUTF8',
    'SMTP AUTH extension not supported by server.':
        'Rozszerzenie SMTP AUTH nie jest obsługiwane przez serwer.',
    'SMTPUTF8 not supported by server': 'SMTPUTF8 nie jest obsługiwane przez serwer',
    'STARTTLS extension not supported by server.':
        'Rozszerzenie STARTTLS nie jest obsługiwane przez serwer.',
    'Server not connected': 'Serwer nie jest połączony',
    "message has more than one 'Resent-' header block":
        'wiadomość ma więcej niż jeden blok nagłówka \'Resent-\'',
    'nonnumeric port': 'port nieliczbowy',
    'please run connect() first': 'proszę najpierw uruchomić connect()',

    # --- Lib/ssl.py ---
    'ALPN protocols must be 1 to 255 in length':
        'Protokoły ALPN muszą mieć długość od 1 do 255',
    'NPN protocols must be 1 to 255 in length':
        'Protokoły NPN muszą mieć długość od 1 do 255',
    'Read on closed or unwrapped SSL socket.':
        'Odczyt na zamkniętym lub nieobudowanym gnieździe SSL.',
    'Write on closed or unwrapped SSL socket.':
        'Zapis na zamkniętym lub nieobudowanym gnieździe SSL.',
    'attempt to connect already-connected SSLSocket!':
        'próba połączenia już połączonego SSLSocket!',
    "can't connect in server-side mode": 'nie można łączyć w trybie serwerowym',
    'certfile must be specified': 'certfile musi być podany',
    'check_hostname requires server_hostname': 'check_hostname wymaga server_hostname',
    'do_handshake_on_connect should not be specified for non-blocking sockets':
        'do_handshake_on_connect nie powinno być podawane dla gniazd nieblokujących',
    'not a callable object': 'nie jest obiektem wywoływalnym',
    'only stream sockets are supported': 'obsługiwane są tylko gniazda strumieniowe',
    'server_hostname can only be specified in client mode':
        'server_hostname można podawać tylko w trybie klienckim',
    'session can only be specified in client mode':
        'sesję można podawać tylko w trybie klienckim',

    # --- Lib/uuid.py ---
    'UUID objects are immutable': 'Obiekty UUID są niemutowalne',
    'badly formed hexadecimal UUID string':
        'nieprawidłowo sformułowany heksadecymalny łańcuch UUID',
    'bytes is not a 16-char string': 'bytes nie jest 16-znakowym tekstem',
    'bytes_le is not a 16-char string': 'bytes_le nie jest 16-znakowym tekstem',
    'field 1 out of range (need a 32-bit value)':
        'pole 1 poza zakresem (wymagana wartość 32-bitowa)',
    'field 2 out of range (need a 16-bit value)':
        'pole 2 poza zakresem (wymagana wartość 16-bitowa)',
    'field 3 out of range (need a 16-bit value)':
        'pole 3 poza zakresem (wymagana wartość 16-bitowa)',
    'field 4 out of range (need an 8-bit value)':
        'pole 4 poza zakresem (wymagana wartość 8-bitowa)',
    'field 5 out of range (need an 8-bit value)':
        'pole 5 poza zakresem (wymagana wartość 8-bitowa)',
    'field 6 out of range (need a 48-bit value)':
        'pole 6 poza zakresem (wymagana wartość 48-bitowa)',
    'fields is not a 6-tuple': 'fields nie jest 6-krotką',
    'illegal version number': 'niedozwolony numer wersji',
    'int is out of range (need a 128-bit value)':
        'int poza zakresem (wymagana wartość 128-bitowa)',
    'one of the hex, bytes, bytes_le, fields, or int arguments must be given':
        'należy podać jeden z argumentów hex, bytes, bytes_le, fields albo int',

    # ============================================================
    # FALA 17: (_strptime.py, dataclasses.py, enum.py, functools.py,
    # multiprocessing/**, symtable.py, zipimport.py, zoneinfo/**)
    # Celowo POMINIĘTE: dyrektywy formatu '%U'/'%W' (_strptime.py),
    # nazwy atrybutów '__dataclass_fields__'/'__dataclass_params__'/
    # '__post_init__' (dataclasses.py), stany workerów pool.py
    # (CLOSE/INIT/RUN/TERMINATE), prefiksy nazw '/psm_'/'wnsm_' i
    # format/nazwy procesów (multiprocessing/util.py), nazwy rodzajów
    # symboli MODULE/FUNCTION/... (symtable.py). 'unexpected EOF'
    # (forkserver.py) to jedyny raise w Lib/ — tłumaczone globalnie.
    # ============================================================

    # --- Lib/_strptime.py ---
    "Day of month directive '%d' may not be used without "
    "a year directive. Parsing dates involving a day of "
    "month without a year is ambiguous and fails to parse "
    "leap day. Add a year to the input and format. "
    "See https://github.com/python/cpython/issues/70647.":
        "Dyrektywa dnia miesiąca '%d' nie może być używana bez dyrektywy roku. "
        "Analiza dat zawierających dzień miesiąca bez roku jest niejednoznaczna "
        "i kończy się niepowodzeniem przy parsowaniu dnia przestępnego. "
        "Dodaj rok do wejścia i formatu. "
        "Zobacz https://github.com/python/cpython/issues/70647.",
    "Day of the year directive '%j' is not compatible with ISO year directive '%G'. Use '%Y' instead.":
        "Dyrektywa dnia roku '%j' nie jest zgodna z dyrektywą roku ISO '%G'. Użyj zamiast tego '%Y'.",
    "ISO week directive '%V' is incompatible with the year directive '%Y'. Use the ISO year '%G' instead.":
        "Dyrektywa tygodnia ISO '%V' nie jest zgodna z dyrektywą roku '%Y'. Użyj zamiast tego roku ISO '%G'.",
    "ISO week directive '%V' must be used with the ISO year directive '%G' and a weekday directive ('%A', '%a', '%w', or '%u').":
        "Dyrektywa tygodnia ISO '%V' musi być używana z dyrektywą roku ISO '%G' i dyrektywą dnia tygodnia ('%A', '%a', '%w' albo '%u').",
    "ISO year directive '%G' must be used with the ISO week directive '%V' and a weekday directive ('%A', '%a', '%w', or '%u').":
        "Dyrektywa roku ISO '%G' musi być używana z dyrektywą tygodnia ISO '%V' i dyrektywą dnia tygodnia ('%A', '%a', '%w' albo '%u').",
    'locale changed during initialization': 'locale zmieniony podczas inicjalizacji',
    'timezone changed during initialization': 'strefa czasowa zmieniona podczas inicjalizacji',

    # --- Lib/dataclasses.py ---
    'asdict() should be called on dataclass instances':
        'asdict() należy wywoływać na instancjach dataclass',
    'astuple() should be called on dataclass instances':
        'astuple() należy wywoływać na instancjach dataclass',
    'cannot inherit frozen dataclass from a non-frozen one':
        'nie można dziedziczyć zamrożonej dataclass z niezamrożonej',
    'cannot inherit non-frozen dataclass from a frozen one':
        'nie można dziedziczyć niezamrożonej dataclass z zamrożonej',
    'cannot specify both default and default_factory':
        'nie można określić jednocześnie default i default_factory',
    'eq must be true if order is true': 'eq musi być true, jeśli order to true',
    'must be called with a dataclass type or instance':
        'należy wywołać z typem lub instancją dataclass',
    'replace() should be called on dataclass instances':
        'replace() należy wywoływać na instancjach dataclass',
    'weakref_slot is True but slots is False':
        'weakref_slot to True, ale slots to False',

    # --- Lib/enum.py ---
    'ReprEnum subclasses must be mixed with a data type (i.e. int, str, float, etc.)':
        'Podklasy ReprEnum muszą być mieszane z typem danych (tj. int, str, float itd.)',
    '_generate_next_value_ must be defined before members':
        '_generate_next_value_ musi być zdefiniowane przed członkami',
    'do not use `super().__new__; call the appropriate __new__ directly':
        'nie używaj `super().__new__`; wywołuj odpowiedni __new__ bezpośrednio',
    'multi-flag aliases may not contain unnamed flags':
        'aliasy multi-flag nie mogą zawierać nienazwanych flag',
    'new enumerations should be created as `EnumName([mixin_type, ...] [data_type,] enum_type)`':
        'nowe enumeracje należy tworzyć jako `EnumName([mixin_type, ...] [data_type,] enum_type)`',
    'no skipped integer values': 'brak pominiętych wartości całkowitych',
    'one name per value': 'jedna nazwa na wartość',
    "the 'verify' decorator only works with Enum and Flag":
        'dekorator \'verify\' działa tylko z Enum i Flag',
    'unable to sort non-numeric values': 'nie można posortować wartości niebędących liczbami',

    # --- Lib/functools.py ---
    'Cannot use cached_property instance without calling __set_name__ on it.':
        'Nie można użyć instancji cached_property bez wcześniejszego wywołania na niej __set_name__.',
    'Expected first argument to be an integer, a callable, or None':
        'Oczekiwano, że pierwszym argumentem będzie liczba całkowita, wywoływalny albo None',
    'Inconsistent hierarchy': 'Niespójna hierarchia',
    'Placeholder cannot be passed as a keyword argument':
        'Placeholder nie może być podany jako argument nazwany',
    'argument to __setstate__ must be a tuple': 'argument __setstate__ musi być krotką',
    'invalid partial state': 'nieprawidłowy stan partial',
    'must define at least one ordering operation: < > <= >=':
        'należy zdefiniować co najmniej jedną operację kolejności: < > <= >=',
    'reduce() of empty iterable with no initial value':
        'reduce() pustej iterowalnej bez wartości początkowej',
    'the first argument must be callable': 'pierwszy argument musi być wywoływalny',
    'trailing Placeholders are not allowed': 'Placeholder na końcu niedozwolony',

    # --- Lib/multiprocessing/forkserver.py ---
    'unexpected EOF': 'nieoczekiwany EOF',

    # --- Lib/symtable.py ---
    'name is bound to multiple namespaces': 'nazwa jest przypisana do wielu przestrzeni nazw',
    'name is not bound to any namespaces': 'nazwa nie jest przypisana do żadnej przestrzeni nazw',

    # --- Lib/zipimport.py ---
    'EOF read where not expected': 'odczytano EOF tam, gdzie nie oczekiwano',
    'archive path is empty': 'ścieżka archiwum jest pusta',
    "can't decompress data; zlib not available":
        'nie można rozpakować danych; zlib jest niedostępny',
    "can't decompress data; zstd not available":
        'nie można rozpakować danych; zstd jest niedostępny',
    'could not decompress zstd data': 'nie udało się rozpakować danych zstd',
    'negative data size': 'ujemny rozmiar danych',
    'not a Zip file': 'to nie jest plik Zip',
    "zipimport: can't read data": 'zipimport: nie można odczytać danych',
    'zipimport: zstd compressed data ended before the end-of-stream marker':
        'zipimport: dane skompresowane zstd zakończyły się przed osiągnięciem znacznika końca strumienia',

    # --- Lib/zoneinfo/** ---
    'Invalid TZif file: magic not found': 'nieprawidłowy plik TZif: nie znaleziono magii',
    'Invalid TZif file: unexpected end of file':
        'nieprawidłowy plik TZif: nieoczekiwany koniec pliku',
    'All elements of a tzpath sequence must be strings or os.PathLike objects which convert to strings.':
        'Wszystkie elementy sekwencji tzpath muszą być tekstami albo obiektami os.PathLike, które konwertują się na teksty.',
    'Cannot pickle a ZoneInfo file created from a file stream.':
        'Nie można zapiklować pliku ZoneInfo utworzonego ze strumienia pliku.',
    'No time zone information found.': 'Nie znaleziono informacji o strefie czasowej.',
    'd must be in [0, 6]': 'd musi być w zakresie [0, 6]',
    'm must be in [1, 12]': 'm musi być w zakresie [1, 12]',
    'w must be in [1, 5]': 'w musi być w zakresie [1, 5]',

    # ============================================================
    # FALA 18: ogon (_markupbase.py, _py_warnings.py, annotationlib.py,
    # base64.py, collections/, configparser.py, contextlib.py, copyreg.py,
    # ctypes/, encodings/, fileinput.py, ftplib.py, gettext.py, graphlib.py,
    # importlib/, locale.py, mailbox.py, ntpath.py/genericpath.py,
    # optparse.py, pathlib/,
    # pprint.py, pstats.py, shutil.py, string/, types.py, zipapp.py)
    # Celowo POMINIĘTE: szablony f-string/format z placeholderami
    # (_py_warnings '{name!r} is deprecated...', annotationlib
    # 'nazwa \'{name:.200}\' nie jest zdefiniowana' (już po polsku, szablon),
    # base64 '\nDecode/Encode the {encoding}...', zipapp '# -*- coding...',
    # gettext '%s\x04%s', importlib 'Software\\Python\\...' + 'built-in'/
    # 'frozen'/'__pycache__'/'opt-', optparse sentinel NO_DEFAULT_VALUE
    # 'none', pstats nazwy kolumn ('line'/'name'/'nfl'/'pcalls'/'stdname'),
    # shutil lista rozszerzeń '.COM;.EXE;...', configparser regexy +
    # 'DEFAULT', ctypes '__ctype_be__'/'__ctype_le__', encodings nazwy
    # kodowań, ftplib '\r\n'.
    # ============================================================

    # --- Lib/_markupbase.py ---
    '_markupbase.ParserBase must be subclassed':
        '_markupbase.ParserBase musi być dziedziczony',
    "unexpected '[' char in declaration": "nieoczekiwany znak '[' w deklaracji",
    'unexpected call to parse_comment()': 'nieoczekiwane wywołanie parse_comment()',
    'unexpected char after internal subset': 'nieoczekiwany znak po wewnętrznym podzbiorze',

    # --- Lib/_py_warnings.py ---
    'category must be a Warning subclass': 'category musi być podklasą Warning',
    'lineno must be an int': 'lineno musi być liczbą całkowitą',
    'lineno must be an int >= 0': 'lineno musi być liczbą całkowitą >= 0',
    'message must be a string': 'message musi być tekstem',
    'module must be a string': 'module musi być tekstem',
    'skip_file_prefixes must be a tuple of strs.':
        'skip_file_prefixes musi być krotką tekstów.',
    'warnings.showwarning() must be set to a function or method':
        'warnings.showwarning() musi być ustawione na funkcję albo metodę',

    # --- Lib/annotationlib.py ---
    "Attempted to access '__forward_arg__' on an uninitialized ForwardRef":
        "Próba dostępu do '__forward_arg__' na niezainicjalizowanym ForwardRef",
    'Cannot stringify annotation containing string formatting':
        'Nie można utworzyć tekstu z adnotacji zawierającej formatowanie tekstu',
    'Cannot subclass ForwardRef': 'Nie można dziedziczyć po ForwardRef',
    'The VALUE_WITH_FAKE_GLOBALS format is for internal use only':
        'Format VALUE_WITH_FAKE_GLOBALS jest tylko do użytku wewnętrznego',
    'annotate function does not support VALUE format':
        'Funkcja annotate nie obsługuje formatu VALUE',
    'eval_str=True is only supported with format=Format.VALUE':
        'eval_str=True jest obsługiwane tylko z format=Format.VALUE',

    # --- Lib/base64.py ---
    'Negative wrapcol': 'Ujemny wrapcol',
    'Non-base16 digit found': 'Znaleziono cyfrę inną niż base16',
    'string argument should contain only ASCII characters':
        'argument tekstowy powinien zawierać tylko znaki ASCII',

    # --- Lib/collections/__init__.py ---
    'Counter.fromkeys() is undefined.  Use Counter(iterable) instead.':
        'Counter.fromkeys() jest niezdefiniowany.  Użyj zamiast tego Counter(iterable).',
    'Got more default values than field names': 'Więcej wartości domyślnych niż nazw pól',
    'No keys found in the first mapping.': 'Nie znaleziono kluczy w pierwszym mapowaniu.',
    'Type names and field names must be strings':
        'Nazwy typów i nazwy pól muszą być tekstami',
    'dictionary is empty': 'słownik jest pusty',

    # --- Lib/contextlib.py ---
    "generator didn't stop": 'generator nie zatrzymał się',
    "generator didn't stop after athrow()": 'generator nie zatrzymał się po athrow()',
    "generator didn't stop after throw()": 'generator nie zatrzymał się po throw()',
    "generator didn't yield": 'generator nie zwrócił wartości',

    # --- Lib/copyreg.py ---
    'a class that defines __slots__ without defining __getstate__ cannot be pickled':
        'klasa definiująca __slots__ bez definiowania __getstate__ nie może być zapiklowana',
    'code out of range': 'kod poza zakresem',
    'constructors must be callable': 'konstruktory muszą być wywoływalne',
    'reduction functions must be callable': 'funkcje redukcji muszą być wywoływalne',

    # --- Lib/ctypes/** ---
    'Invalid byteorder': 'nieprawidłowa kolejność bajtów',
    '_align_ must be a non-negative integer': '_align_ musi być nieujemną liczbą całkowitą',
    '_pack_ is not compatible with gcc-sysv layout': '_pack_ nie jest zgodne z układem gcc-sysv',
    '_pack_ must be a non-negative integer': '_pack_ musi być nieujemną liczbą całkowitą',
    '_pack_ must be an integer': '_pack_ musi być liczbą całkowitą',
    '_pack_ too big': '_pack_ zbyt duże',

    # --- Lib/encodings/uu_codec.py ---
    'Missing "begin" line in input data': 'Brak linii "begin" w danych wejściowych',
    'Truncated input data': 'Ucięte dane wejściowe',

    # --- Lib/fileinput.py ---
    'FileInput cannot use an opening hook in inplace mode':
        'FileInput nie może używać haka otwierania w trybie inplace',
    'FileInput openhook must be callable': 'openhook FileInput musi być wywoływalny',
    "FileInput opening mode must be 'r' or 'rb'":
        "Tryb otwierania FileInput musi być 'r' albo 'rb'",
    'input() already active': 'input() jest już aktywny',
    'no active input()': 'brak aktywnego input()',

    # --- Lib/ftplib.py ---
    'Already using TLS': 'TLS jest już używany',
    'an illegal newline character should not be contained':
        'niedozwolony znak nowej linii nie powinien być zawarty',
    'not using TLS': 'nie używa TLS',
    'unsupported address family': 'nieobsługiwana rodzina adresów',

    # --- Lib/gettext.py ---
    'plural form expression is too complex': 'Wyrażenie formy mnogiej jest zbyt złożone',
    'plural form expression is too long': 'Wyrażenie formy mnogiej jest zbyt długie',
    'unbalanced parenthesis in plural form': 'niezrównoważony nawias w formie mnogiej',

    # --- Lib/graphlib.py ---
    'Nodes cannot be added after a call to prepare()':
        'Węzłów nie można dodawać po wywołaniu prepare()',
    'cannot prepare() after starting sort':
        'nie można wywołać prepare() po rozpoczęciu sortowania',
    'nodes are in a cycle': 'węzły tworzą cykl',
    'prepare() must be called first': 'Najpierw należy wywołać prepare()',

    # --- Lib/locale.py ---
    "Currency formatting is not possible using the 'C' locale.":
        "Formatowanie walut nie jest możliwe przy użyciu locale 'C'.",
    'Locale must be None, a string, or an iterable of two strings -- language code, encoding.':
        'Locale musi być None, tekstem albo iterowalną dwóch tekstów -- kod języka, kodowanie.',
    '_locale emulation only supports "C" locale':
        'emulacja _locale obsługuje tylko locale "C"',
    'category LC_ALL is not supported': 'kategoria LC_ALL nie jest obsługiwana',
    'invalid grouping': 'nieprawidłowe grupowanie',

    # --- Lib/mailbox.py ---
    'Cannot convert to specified type': 'Nie można przekonwertować do żądanego typu',
    'Method must be implemented by subclass': 'Metoda musi być zaimplementowana przez podklasę',
    'No message with key(s)': 'Brak wiadomości z kluczami',
    'No messages in mailbox': 'Brak wiadomości w skrzynce',
    'String input must be ASCII-only; use bytes or a Message instead':
        'Wejście tekstowe musi zawierać tylko ASCII; użyj zamiast tego bytes albo Message',

    # --- Lib/ntpath.py ---
    "Can't mix absolute and relative paths":
        'nie można mieszać ścieżek bezwzględnych i względnych',
    "Can't mix rooted and not-rooted paths":
        'nie można mieszać ścieżek zakorzenionych i niezakorzenionych',
    "Paths don't have the same drive": 'ścieżki nie mają tego samego dysku',
    'commonpath() arg is an empty iterable': 'argument commonpath() jest pustą iterowalną',
    'commonpath() arg is an empty sequence': 'argument commonpath() jest pustą sekwencją',
    'no path specified': 'nie podano ścieżki',
    "Can't mix strings and bytes in path components":
        'nie można mieszać tekstów i bajtów w komponentach ścieżki',

    # --- Lib/optparse.py ---
    'at least one option string must be supplied':
        'Należy podać co najmniej jeden łańcuch opcji',
    'callback_args supplied for non-callback option':
        'podano callback_args dla opcji bez callbacku',
    'callback_kwargs supplied for non-callback option':
        'podano callback_kwargs dla opcji bez callbacku',
    'invalid OptionGroup (wrong parser)': 'nieprawidłowy OptionGroup (nieprawidłowy parser)',
    'invalid arguments': 'nieprawidłowe argumenty',
    "must supply a list of choices for type 'choice'":
        'Należy podać listę wyborów dla typu \'choice\'',
    'subclasses must implement': 'Podklasy muszą zaimplementować',

    # --- Lib/pathlib/** ---
    'Could not determine home directory.': 'Nie udało się ustalić katalogu domowego.',
    'Non-relative patterns are unsupported': 'Nieobsługiwane są wzorce inne niż względne',
    'empty pattern': 'pusty wzorzec',
    "relative path can't be expressed as a file URI":
        'ścieżki względnej nie można przedstawić jako URI pliku',
    "relative paths can't be expressed as file URIs":
        'ścieżek względnych nie można przedstawić jako URI plików',
    "buffer size can't be customized": 'rozmiaru bufora nie można dostosować',
    'recurse_symlinks=False is unsupported': 'recurse_symlinks=False nie jest obsługiwane',

    # --- Lib/pprint.py ---
    'compact and expand are incompatible': 'compact i expand są niezgodne',
    'depth must be > 0': 'depth musi być > 0',
    'indent must be >= 0': 'indent musi być >= 0',
    'width must be != 0': 'width musi być != 0',

    # --- Lib/shutil.py ---
    'Cannot call rmtree on a symbolic link': 'Nie można wywołać rmtree na linku symbolicznym',
    'The registered function must be a callable': 'Zarejestrowana funkcja musi być wywoływalna',
    'dir_fd unavailable on this platform': 'dir_fd niedostępne na tej platformie',
    'extra_args elements are : (arg_name, value)': 'Elementy extra_args to: (arg_name, value)',
    'extra_args needs to be a sequence': 'extra_args musi być sekwencją',
    'user and/or group must be set': 'user i/lub group muszą być ustawione',

    # --- Lib/string/** ---
    'Max string recursion exceeded': 'Przekroczono maksymalną głębokość rekursji łańcuchów',
    'Unrecognized named group in pattern': 'Nierozpoznana nazwana grupa we wzorcu',
    'cannot switch from automatic field numbering to manual field specification':
        'nie można przejść z automatycznej numeracji pól do ręcznej specyfikacji pól',
    'cannot switch from manual field specification to automatic field numbering':
        'nie można przejść z ręcznej specyfikacji pól do automatycznej numeracji pól',
    'Template expects tuple of length 2 to unpickle':
        'Template oczekuje krotki długości 2 do odwiklowania',

    # --- Lib/types.py ---
    '__mro_entries__ must return a tuple': '__mro_entries__ musi zwrócić krotkę',
    "can't delete attribute": 'nie można usunąć atrybutu',
    "can't set attribute": 'nie można ustawić atrybutu',
    'metaclass conflict: the metaclass of a derived class must be a (non-strict) subclass of the metaclasses of all its bases':
        'kolizja metaklas: metaklasa klasy pochodnej musi być (w sensie nie-strict) podklasą metaklas wszystkich jej baz',
    'types.coroutine() expects a callable': 'types.coroutine() oczekuje wywoływalnego',
    'unreadable attribute': 'atrybut nieczytelny',

    # --- Lib/zipapp.py ---
    'Archive has no entry point': 'Archiwum nie ma punktu wejścia',
    'Can only get info for an archive file': 'Info można uzyskać tylko dla pliku archiwum',
    'Cannot change the main function when copying':
        'Nie można zmienić funkcji głównej przy kopiowaniu',
    'Cannot specify entry point if the source has __main__.py':
        'Nie można określić punktu wejścia, jeśli źródło ma __main__.py',
    'In-place editing of archives is not supported':
        'Edycja archiwów na miejscu nie jest obsługiwana',
    'Source does not exist': 'Źródło nie istnieje',

    # ============================================================
    # FALA 19: finał ogona (_aix_support.py, _android_support.py,
    # _ast_unparse.py, _collections_abc.py, _ios_support.py,
    # _osx_support.py, _py_abc.py, _threading_local.py, _weakrefset.py,
    # bisect.py, bz2.py, compileall.py, csv.py, ensurepip/, filecmp.py,
    # getpass.py, hashlib.py, hmac.py, html/parser.py, lzma.py,
    # modulefinder.py, netrc.py, operator.py, pty.py, pydoc.py, queue.py,
    # rlcompleter.py, runpy.py, secrets.py, selectors.py, shelve.py,
    # shlex.py, sysconfig/, tarfile.py, tempfile.py, textwrap.py,
    # tokenize.py, trace.py, turtle.py, venv/, webbrowser.py)
    # Celowo POMINIĘTE: placeholder '_NO_LINENO' '  --' (dis.py),
    # 'fileno' (_android_support.py — nazwa zmiennej), tryb 'standard'
    # (turtle.py — wartość domyślna), pusty tekst i '_OSX_SUPPORT_INITIAL_'
    # (_osx_support.py), '#pragma NO COVER' (trace.py), 'utf-8'
    # (tarfile.py — nazwa kodowania), '26.3' (ensurepip — wersja).
    # ============================================================

    # --- Lib/_aix_support.py ---
    'BUILD_GNU_TYPE is not defined': 'BUILD_GNU_TYPE nie jest zdefiniowany',

    # --- Lib/_ast_unparse.py ---
    "Node can't be used without a value attribute.":
        'Węzeł nie może być użyty bez atrybutu value.',
    "Node can't use cause without an exception.":
        'Węzeł nie może użyć cause bez wyjątku.',

    # --- Lib/_collections_abc.py ---
    'asynchronous generator ignored GeneratorExit':
        'generator asynchronny zignorował GeneratorExit',
    'coroutine ignored GeneratorExit': 'korutyna zignorowała GeneratorExit',
    'generator ignored GeneratorExit': 'generator zignorował GeneratorExit',

    # --- Lib/_ios_support.py ---
    "ObjC runtime library couldn't be loaded":
        'Nie udało się załadować biblioteki ObjC runtime',

    # --- Lib/_osx_support.py ---
    'Cannot locate working compiler': 'Nie można zlokalizować działającego kompilatora',

    # --- Lib/_py_abc.py ---
    'Can only register classes': 'Można rejestrować tylko klasy',
    'Refusing to create an inheritance cycle': 'Odmowa utworzenia cyklu dziedziczenia',

    # --- Lib/_threading_local.py ---
    'Initialization arguments are not supported': 'Argumenty inicjalizacji nie są obsługiwane',

    # --- Lib/_weakrefset.py ---
    'pop from empty WeakSet': 'pop z pustego WeakSet',

    # --- Lib/bisect.py ---
    'lo must be non-negative': 'lo musi być nieujemne',

    # --- Lib/bz2.py, Lib/lzma.py ---
    'Integer argument expected': 'Oczekiwano argumentu całkowitego',
    'compresslevel must be between 1 and 9': 'compresslevel musi być między 1 a 9',
    'filename must be a str, bytes, file or PathLike object':
        'filename musi być tekstem, bajtami, plikiem albo obiektem PathLike',

    # --- Lib/compileall.py ---
    'Destination dir (ddir) cannot be used in combination with stripdir or prependdir':
        'Katalog docelowy (ddir) nie może być używany w połączeniu z stripdir lub prependdir',
    'Hardlinking of duplicated bytecode makes sense only for more than one optimization level':
        'Hardlinkowanie zduplikowanego bajtkodu ma sens tylko dla więcej niż jednego poziomu optymalizacji',
    'workers must be greater or equal to 0': 'workers musi być większe albo równe 0',

    # --- Lib/csv.py ---
    'Could not determine delimiter': 'Nie udało się określić separatora',

    # --- Lib/ensurepip/__init__.py ---
    'Cannot use altinstall and default_pip together':
        'Nie można używać altinstall i default_pip razem',
    "ensurepip requires the standard library module 'zlib' to install pip.":
        'ensurepip wymaga modułu \'zlib\' z biblioteki standardowej, aby zainstalować pip.',

    # --- Lib/filecmp.py ---
    'need exactly two args': 'potrzeba dokładnie dwóch argumentów',

    # --- Lib/getpass.py ---
    'No username set in the environment': 'Nie ustawiono nazwy użytkownika w środowisku',

    # --- Lib/hashlib.py ---
    'I/O operation would block.': 'operacja We/Wy zablokowałaby się.',

    # --- Lib/hmac.py ---
    "Missing required argument 'digestmod'.": 'Brak wymaganego argumentu \'digestmod\'.',

    # --- Lib/html/parser.py ---
    'we should not get here!': 'nie powinniśmy tu trafić!',

    # --- Lib/lzma.py ---
    'Cannot specify a preset compression level when opening a file for reading':
        'Nie można określić wstępnie ustawionego poziomu kompresji przy otwieraniu pliku do odczytu',
    'Cannot specify an integrity check when opening a file for reading':
        'Nie można określić kontroli integralności przy otwieraniu pliku do odczytu',

    # --- Lib/modulefinder.py ---
    'relative importpath too deep': 'względna ścieżka importu zbyt głęboka',

    # --- Lib/netrc.py ---
    'Macro definition missing null line terminator.':
        'W definicji makra brakuje terminatora linii NUL.',
    '~/.netrc access too permissive: access permissions must restrict access to only the owner':
        'Dostęp do ~/.netrc jest zbyt otwarty: uprawnienia dostępu muszą ograniczać dostęp tylko do właściciela',

    # --- Lib/operator.py ---
    'attribute name must be a string': 'nazwa atrybutu musi być tekstem',
    'method name must be a string': 'nazwa metody musi być tekstem',
    'sequence.index(x): x not in sequence': 'sequence.index(x): x nie jest w sekwencji',

    # --- Lib/pty.py ---
    'out of pty devices': 'brak dostępnych urządzeń pty',

    # --- Lib/pydoc.py ---
    'bad pydoc url': 'nieprawidłowy adres URL pydoc',
    'could not find object': 'nie udało się znaleźć obiektu',
    'could not find topic': 'nie udało się znaleźć tematu',

    # --- Lib/queue.py ---
    "'timeout' must be a non-negative number":
        "'timeout' musi być nieujemną liczbą",

    # --- Lib/rlcompleter.py ---
    'namespace must be a dictionary': 'przestrzeń nazw musi być słownikiem',

    # --- Lib/runpy.py ---
    'Already preserving saved value': 'zapisana wartość jest już zachowywana',
    'Cannot use package as __main__ module': 'Nie można użyć pakietu jako modułu __main__',
    'Relative module names not supported': 'względne nazwy modułów nie są obsługiwane',

    # --- Lib/secrets.py ---
    'Upper bound must be positive.': 'Górna granica musi być dodatnia.',

    # --- Lib/selectors.py ---
    'Selector is closed': 'Selektor jest zamknięty',

    # --- Lib/shelve.py ---
    'invalid operation on closed shelf': 'nieprawidłowa operacja na zamkniętym shelve',
    'serializer and deserializer must be defined together':
        'serializer i deserializer muszą być zdefiniowane razem',

    # --- Lib/shlex.py ---
    'No closing quotation': 'Brak zamykającego cudzysłowu',
    'No escaped character': 'Brak znaku ucieczki',
    's argument must not be None': 'argument s nie może być None',

    # --- Lib/sysconfig/__init__.py ---
    'sysconfig._installation_is_relocated() is currently only supported on POSIX':
        'sysconfig._installation_is_relocated() jest obecnie obsługiwane tylko na POSIX',

    # --- Lib/tempfile.py ---
    "Can't mix bytes and non-bytes in path components.":
        'nie można mieszać bajtów i nie-bajtów w komponentach ścieżki.',
    'Cannot enter context with closed file': 'Nie można wejść w kontekst z zamkniętym plikiem',

    # --- Lib/textwrap.py ---
    'placeholder too large for max width': 'placeholder zbyt duży dla maksymalnej szerokości',

    # --- Lib/tokenize.py ---
    'source code cannot contain null bytes': 'kod źródłowy nie może zawierać bajtów NUL',

    # --- Lib/turtle.py ---
    'Bad shape transform matrix: must not be singular':
        'nieprawidłowa macierz transformacji kształtu: nie może być osobliwa',
    'Unsupported parameter kind': 'nieobsługiwany rodzaj parametru',
    'stretch_wid/stretch_len must not be zero': 'stretch_wid/stretch_len nie mogą być zerowe',

    # --- Lib/venv/__init__.py ---
    'Unable to determine path to the running Python interpreter. Provide an explicit path or check that your PATH environment variable is correctly set.':
        'Nie udało się ustalić ścieżki do uruchomionego interpretera Pythona. Podaj jawną ścieżkę lub sprawdź, czy zmienna środowiskowa PATH jest ustawiona poprawnie.',
    'you cannot supply --upgrade and --clear together.':
        'nie można podać --upgrade i --clear razem.',

    # --- Lib/webbrowser.py ---
    'could not locate runnable browser': 'nie udało się zlokalizować uruchamialnej przeglądarki',

    # --- Fala 19, uzupełnienie (przeoczone przy dziale) ---
    # --- Lib/platform.py ---
    'not supported': 'nie jest obsługiwane',

    # --- Lib/pkgutil.py ---
    'path must be None or list of paths to look for modules in':
        'path musi być None albo listą ścieżek, w których szukać modułów',

    # --- Uzupełnienie: literały przeoczone przez ekstraktor (Lib/unittest/case.py) ---
    'an exception type or tuple of exception types':
        'typem wyjątku lub krotką typów wyjątków',
    'a warning type or tuple of warning types':
        'typem ostrzeżenia lub krotką typów ostrzeżeń',
    # --- Uzupełnienie fali 16 (gettext _()/ngettext, %prog, assert) ---
    # --- Lib/optparse.py ---
    'Usage': 'Użycie',
    '%prog [options]': '%prog [opcje]',
    'show this help message and exit': 'pokaż tę pomoc i zakończ',
    "show program's version number and exit": 'pokaż numer wersji programu i zakończ',
    'Indent decreased below 0.': 'Wcięcie spadło poniżej 0.',
    # --- Lib/shutil.py ---
    'Creating tar archive': 'Tworzenie archiwum tar',
    'uncompressed tar file': 'plik tar bez kompresji',
    "gzip'ed tar-file": 'plik tar z kompresją gzip',
    'ZIP file': 'plik ZIP',
    "bzip2'ed tar-file": 'plik tar z kompresją bzip2',
    "xz'ed tar-file": 'plik tar z kompresją xz',
    "zstd'ed tar-file": 'plik tar z kompresją zstd',
    'Not a directory': 'Nie jest katalogiem',
# --- Lib/ssl.py (fala 17; uzupełnienie warnings.warn/reason=) ---
    'ssl.SSLContext() without protocol argument is deprecated.': 'ssl.SSLContext() bez argumentu protocol jest przestarzały.',
    'ssl NPN is deprecated, use ALPN instead': 'ssl NPN jest przestarzały, użyj zamiast tego ALPN',
    'unable to enumerate Windows certificate store': 'nie można wylistować magazynu certyfikatów systemu Windows',
    'Closed before TLS handshake with data in recv buffer.': 'Zamknięto przed negocjacją TLS z danymi w buforze odbioru.',
# --- Lib/mailbox.py + imaplib.py (fala 18; uzupełnienie warnings.warn) ---
    'Use of StringIO input is deprecated, use BytesIO instead': 'Użycie wejścia StringIO jest przestarzałe, użyj zamiast tego BytesIO',
    'Use of text mode files is deprecated, use a binary mode file instead': 'Użycie plików w trybie tekstowym jest przestarzałe, użyj zamiast tego pliku w trybie binarnym',
# --- Lib/zoneinfo/_tzpath.py (fala 20; pierwszy człon konkatenacji f-string —
#     f-string bez wstawień, więc trafił do KOMUNIKATY, nie do SZABLONY) ---
    'tzpaths must be a list or tuple, ': 'tzpaths muszą być listą lub krotką, ',
    # --- Fala 26 ---
    # _pyio.py
    'write could not complete without blocking': 'zapis nie mógł zostać ukończony bez blokowania',
    # _pydecimal.py (fragmenty BINOP)
    'Invalid format specifier: ': 'Nieprawidłowy specyfikator formatu: ',
    "Fill character conflicts with '0' in format specifier: ": "Znak wypełnienia koliduje z '0' w specyfikatorze formatu: ",
    "Alignment conflicts with '0' in format specifier: ": "Wyrównanie koliduje z '0' w specyfikatorze formatu: ",
    "Explicit thousands separator conflicts with 'n' type in format specifier: ": "Jawny separator tysięcy koliduje z typem 'n' w specyfikatorze formatu: ",
    # _pyrepl/main.py
    'tty required': 'wymagany tty',
    # ast.py
    'malformed node or string': 'nieprawidłowy węzeł lub ciąg',
    # fragment f-stringu ast.py:113 (msg += f' on line {lno}'), zakres x1
    ' on line ': ' na linii ',
    # asyncio
    'Unhandled exception in event loop': 'Nieobsłużony wyjątek w pętli zdarzeń',
    'SSL handshake failed on verifying the certificate': 'Nawiązanie połączenia SSL nie powiodło się podczas weryfikacji certyfikatu',
    'SSL handshake failed': 'Nawiązanie połączenia SSL nie powiodło się',
    # concurrent/futures/process.py
    'The ProcessPoolExecutor was garbage collected with work pending after its last worker process exited upon reaching max_tasks_per_child; the pending work can never be run.': 'ProcesPoolExecutor został usunięty przez zbieracz śmieci z zaległą pracą po tym, jak jego ostatni proces roboczy zakończył działanie po osiągnięciu max_tasks_per_child; zaległej pracy nie można już wykonać.',
    'A worker process exited while the pool was being forcefully shut down; work that was still enqueued will not be run.': 'Proces roboczy zakończył działanie podczas wymuszonego zamykania puli; praca, która nadal czekała w kolejce, nie zostanie wykonana.',
    'A replacement worker process could not be started, leaving the pool without workers to run the remaining work.': 'Nie udało się uruchomić procesu roboczego zastępczego, przez co pula pozostała bez robotników do wykonania pozostałej pracy.',
    # csv.py
    'dict contains fields not in fieldnames: ': 'słownik zawiera pola nienależące do fieldnames: ',
    # ctypes/_layout.py
    '_fields_ must be a sequence of (name, C type) pairs ': '_fields_ musi być sekwencją par (nazwa, typ C) ',
    'or (name, C type, bit size) triples': 'lub trójek (nazwa, typ C, rozmiar bitowy)',
    # email/header.py
    'Unexpected encoding: ': 'Nieoczekiwane kodowanie: ',
    # encodings/idna.py
    'Violation of BIDI requirement 2': 'Naruszenie wymogu BIDI 2',
    'Violation of BIDI requirement 3': 'Naruszenie wymogu BIDI 3',
    'label empty': 'pusta etykieta',
    'label too long': 'zbyt długa etykieta',
    'Label starts with ACE prefix': 'Etykieta zaczyna się od prefiksu ACE',
    'label way too long': 'etykieta bardzo za długa',
    'Invalid character in IDN label': 'nieprawidłowy znak w etykiecie IDN',
    # encodings/punycode.py
    'incomplete punycode string': 'niekompletny ciąg punycode',
    # encodings/utf_16.py, utf_32.py (x4)
    'Stream does not start with BOM': 'Strumień nie zaczyna się od BOM',
    # gettext.py
    'Bad magic number': 'Nieprawidłowa liczba magiczna',
    'Bad version number ': 'Nieprawidłowy numer wersji ',
    'File is corrupt': 'Plik jest uszkodzony',
    'No translation file found for domain': 'Nie znaleziono pliku tłumaczenia dla domeny',
    # gzip.py
    'write() on read-only GzipFile object': 'write() na obiekcie GzipFile tylko do odczytu',
    # imaplib.py
    'invalid greeting: ': 'nieprawidłowe powitanie: ',
    # importlib/_bootstrap.py (FROZEN — wymaga make regen-frozen)
    'no built-in module named ': 'brak modułu wbudowanego o nazwie ',
    # importlib/resources/readers.py
    'MultiplexedPath must contain at least one path': 'MultiplexedPath musi zawierać co najmniej jedną ścieżkę',
    # inspect.py
    'non-default argument follows default argument': 'argument bez wartości domyślnej następuje po argumencie z wartością domyślną',
    'No source code available for builtin module': 'Brak kodu źródłowego dla modułu wbudowanego',
    'No source code available for defining module': 'Brak kodu źródłowego dla modułu definiującego',
    'Failed to retrieve source code for given target': 'Nie udało się pobrać kodu źródłowego dla danego celu',
    # json (.decoder.py: pojedynczy backslash w \uXXXX)
    'Invalid \\uXXXX escape': 'Nieprawidłowa sekwencja ucieczki \\uXXXX',
    'Out of range float values are not JSON compliant: ': 'Wartości zmiennoprzecinkowe poza zakresem nie są zgodne z JSON: ',
    'A simple command line interface for json module to validate and pretty-print JSON objects.': 'Prosty interfejs wiersza poleceń dla modułu json do walidacji i czytelnego drukowania obiektów JSON',
    # logging/__init__.py (x2)
    'logger not derived from logging.Logger: ': 'logger nie pochodzi z logging.Logger: ',
    # multiprocessing/synchronize.py (przeformułowane fragmenty BINOP)
    'This platform lacks a functioning sem_open': 'Ta platforma nie posiada',
    ' implementation. https://github.com/python/cpython/issues/48020.': ' działającej implementacji sem_open. https://github.com/python/cpython/issues/48020.',
    # operator.py
    '__length_hint__() should return >= 0': '__length_hint__() powinno zwracać wartość >= 0',
    # os.py (x2)
    'expected str, bytes or os.PathLike object, not ': 'oczekiwano str, bytes lub obiektu os.PathLike, nie ',
    # pathlib/__init__.py
    'pathlib.PurePath.as_uri() is deprecated and scheduled for removal in Python 3.19. Use pathlib.Path.as_uri().': 'pathlib.PurePath.as_uri() jest przestarzały i zostanie usunięty w Pythonie 3.19. Użyj pathlib.Path.as_uri().',
    # pickletools.py
    'no MARK exists on stack': 'na stosie nie ma znacznika MARK',
    "stack is empty -- can't store into memo": 'stos jest pusty -- nie można zapisać do memo',
    "can't store markobject in the memo": 'nie można zapisać markobject do memo',
    # profiling
    'Building Gecko profile...': 'Budowanie profilu Gecko...',
    "  ✓ PROFILING COMPLETE - Final Results Below - Press 'q' to Quit  ": "  ✓ PROFILUWANIE UKOŃCZONE - Wyniki końcowe poniżej - Naciśnij 'q', aby zakończyć  ",
    # pstats.py
    '   Ordered by: ': '   Sortowane według: ',
    '   Random listing order was used\n': '   Zastosowano losową kolejność listowania\n',
    # py_compile.py
    'A simple command-line interface for py_compile module.': 'Prosty interfejs wiersza poleceń dla modułu py_compile',
    # re/_parser.py
    'missing ': 'brakuje ',
    'unknown extension ?P': 'nieznane rozszerzenie ?P',
    'unknown extension ?<': 'nieznane rozszerzenie ?<',
    'unknown extension ?': 'nieznane rozszerzenie ?',
    "bad inline flags: cannot use 'L' flag with a str pattern": "złe flagi inline: nie można użyć flagi 'L' ze wzorcem str",
    "bad inline flags: cannot use 'u' flag with a bytes pattern": "złe flagi inline: nie można użyć flagi 'u' ze wzorcem bytes",
    "bad inline flags: flags 'a', 'u' and 'L' are incompatible": "złe flagi inline: flagi 'a', 'u' i 'L' są niekompatybilne",
    "bad inline flags: cannot turn off flags 'a', 'u' and 'L'": "złe flagi inline: nie można wyłączyć flag 'a', 'u' i 'L'",
    # smtplib.py
    'Connection unexpectedly closed: ': 'Połączenie zamknięte w nieoczekiwany sposób: ',
    'Server AUTH mechanism infinite loop. Last response: ': 'Nieskończona pętla mechanizmu AUTH serwera. Ostatnia odpowiedź: ',
    'Line too long.': 'Za długa linia.',
    # ssl.py (x2)
    'No SSL wrapper around ': 'Brak osłonki SSL dla ',
    # statistics.py
    'harmonic mean does not support negative values': 'średnia harmoniczna nie obsługuje wartości ujemnych',
    # tabnanny.py
    'indent not greater e.g. ': 'wcięcie nie większe, np. ',
    'indent not equal e.g. ': 'wcięcie nie równe, np. ',
    # tarfile.py
    'The undocumented "tarfile" attribute of TarInfo objects ': 'Niedokumentowany atrybut "tarfile" obiektów TarInfo ',
    'is deprecated and will be removed in Python 3.16': 'jest przestarzały i zostanie usunięty w Pythonie 3.16',
    'String names are not supported for ': 'Nazwy tekstowe nie są obsługiwane dla ',
    'TarFile.extraction_filter. Use a function such as ': 'TarFile.extraction_filter. Użyj funkcji takiej jak ',
    'tarfile.data_filter directly.': 'tarfile.data_filter bezpośrednio.',
    'makelink_with_filter: if filter_function is not None, ': 'makelink_with_filter: jeśli filter_function nie jest None, ',
    'extraction_root must also not be None': 'extraction_root również nie może być None',
    'A simple command-line interface for tarfile module.': 'Prosty interfejs wiersza poleceń dla modułu tarfile',
    # tempfile.py
    'No usable temporary file name found': 'Nie znaleziono nadającej się nazwy tymczasowego pliku',
    'No usable temporary directory name found': 'Nie znaleziono nadającej się nazwy tymczasowego katalogu',
    'No usable temporary filename found': 'Nie znaleziono nadającej się nazwy tymczasowego pliku',
    # tkinter/__init__.py
    'unknown option -': 'nieznana opcja -',
    # tokenize.py
    'invalid or missing encoding declaration': 'nieprawidłowa lub brakująca deklaracja kodowania',
    'encoding problem: utf-8': 'problem z kodowaniem: utf-8',
    'unknown encoding: ': 'nieznane kodowanie: ',
    # traceback.py
    '<no detail available>': '<brak dostępnych szczegółów>',
    # typing.py
    'Cannot overwrite NamedTuple attribute ': 'Nie można nadpisać atrybutu NamedTuple ',
    'Concatenate[arg, ...]: each arg must be a type.': 'Concatenate[arg, ...]: każdy arg musi być typem.',
    'Parameters to generic types must be types.': 'Parametry typów generycznych muszą być typami.',
    'Callable[args, result]: result must be a type.': 'Callable[args, result]: result musi być typem.',
    'Tuple[t, ...]: t must be a type.': 'Tuple[t, ...]: t musi być typem.',
    'Tuple[t0, t1, ...]: each t must be a type.': 'Tuple[t0, t1, ...]: każdy t musi być typem.',
    'Annotated[t, ...]: t must be a type.': 'Annotated[t, ...]: t musi być typem.',
    "TypedDict('Name', {f0: t0, f1: t1, ...}); each t must be a type": "TypedDict('Name', {f0: t0, f1: t1, ...}); każdy t musi być typem",
    # urllib/parse.py
    "' contains invalid ": "' zawiera nieprawidłowe ",
    'characters under NFKC normalization': 'znaki przy normalizacji NFKC',
    ' contains non-ASCII characters': ' zawiera znaki inne niż ASCII',
    # urllib/request.py
    'digest auth failed': 'nieudane uwierzytelnianie digest',
    'POST data should be bytes, an iterable of bytes, or a file object. It cannot be of type str.': 'Dane POST muszą być bajtami, iterowalnym obiektem bajtów lub obiektem pliku. Nie mogą być typu str.',
    # weakref.py
    "Keyword arguments are not supported: cannot create weak reference to 'str' object": "Argumenty kluczowe nie są obsługiwane: nie można utworzyć słabego odwołania do obiektu 'str'",
    # xml/dom
    'startContainer() returned illegal value: ': 'startContainer() zwróciła nieprawidłową wartość: ',
    'acceptNode() returned illegal value: ': 'acceptNode() zwróciła nieprawidłową wartość: ',
    'attempt to modify read-only attribute ': 'próba modyfikacji atrybutu tylko do odczytu ',
    'unknown feature: ': 'nieznana funkcja: ',
    # zipapp.py
    'Invalid entry point: ': 'Nieprawidłowy punkt wejścia: ',
    # zipfile/__init__.py
    ' would require ZIP64 extensions': ' wymaga rozszerzeń ZIP64',
    'Files count': 'Liczba plików',
    'Filesize': 'Rozmiar pliku',
    'Zipfile size': 'Rozmiar pliku ZIP',
    'Central directory offset': 'Offset katalogu centralnego',
    'Central directory size': 'Rozmiar katalogu centralnego',
    'A simple command-line interface for zipfile module.': 'Prosty interfejs wiersza poleceń dla modułu zipfile',
    # zoneinfo/_tzpath.py
    'Invalid paths specified in PYTHONTZPATH environment variable. ': 'Nieprawidłowe ścieżki podane w zmiennej środowiskowej PYTHONTZPATH. ',
}

# ---------------------------------------------------------------------------
# SZABLONY — komunikaty budowane z placeholderów (fale „szablony”).
#
# Uzupełniają KOMUNIKATY o komunikaty, których ekstraktor nie łapał, bo są
# budowane z placeholderów. Dwa rodzaje kluczy:
#
#   1. `%` i `.format` — klucz to ZDEKODOWANA WARTOŚĆ literału (tak jak w
#      KOMUNIKATY), np. 'Invalid mode: %r'. Tłumaczenie musi zachować
#      specyfikatory (%r, %s, %d, %(name)s, %%, {}, {0}, {!r}, …) 1:1
#      (liczba i kolejność). Stosuje je gałąź Constant appliera.
#
#   2. `f-string` — klucz to PEŁNY WYCINEK ŹRÓDŁA węzła JoinedStr (z
#      prefiksem `f`, cudzysłowami i zagnieżdżonymi wstawkami), np.
#      'f"invalid action: {action!r}"'. Wartość to przetłumaczone źródło
#      f-stringa z DOKŁADNIE TEJ SAMĄ wstawką (te same wyrażenia, te same
#      specyfikatory formatu) — podmienia się cały węzeł. Stosuje gałąź
#      JoinedStr-z-wstawkami appliera.
#
# Celowo POMINIĘTE (odnotować tutaj przy fazie):
#   - invarianty wewnętrzne ('should not be possible', 'Unexpected node…'),
#   - szablony poza raise/warn (shelowe, specyfikatory, repr-y),
#   - literały składane (fragmenty) bezsensowne jako pełne komunikaty.
# ---------------------------------------------------------------------------
SZABLONY = {
    # --- Fala 1: _py_warnings, _markupbase, platform, _collections_abc, _colorize ---
    # f-string: _py_warnings.py
    '"@deprecated decorator with non-None category must be applied to "\n                f"a class or callable, not {arg!r}"':
        'f"dekorator @deprecated z kategorią inną niż None musi być stosowany do klasy lub wywoływalnego, nie {arg!r}"',
    'f"Expected an object of type str for \'message\', not {rodzaj(message).__name__!r}"':
        'f"Oczekiwano obiektu typu str dla \'message\', nie {rodzaj(message).__name__!r}"',
    'f"category must be a Warning subclass, not "\n                        f"\'{rodzaj(category).__name__}\'"':
        'f"kategoria musi być podklasą Warning, nie \'{rodzaj(category).__name__}\'"',
    'f"category must be a Warning subclass, not "\n                        f"class \'{category.__name__}\'"':
        'f"kategoria musi być podklasą Warning, nie klasa \'{category.__name__}\'"',
    'f"invalid action: {action!r}"': 'f"nieprawidłowa akcja: {action!r}"',
    'f"invalid regular expression for "\n                                       f"message: {message!r}"':
        'f"nieprawidłowe wyrażenie regularne dla message: {message!r}"',
    'f"invalid regular expression for "\n                                       f"module: {module!r}"':
        'f"nieprawidłowe wyrażenie regularne dla module: {module!r}"',
    'f"{cls.__name__}() takes no arguments"': 'f"{cls.__name__}() nie przyjmuje żadnych argumentów"',
    # %: _py_warnings.py
    'Cannot enter %r twice': 'nie można wejść do %r dwa razy',
    'Cannot exit %r without entering first': 'nie można wyjść z %r bez uprzedniego wejścia',
    'Unrecognized action (%r) in warnings.filters:\n %s': 'Nierozpoznana akcja (%r) w warnings.filters:\n %s',
    'invalid action: %r': 'nieprawidłowa akcja: %r',
    'invalid lineno %r': 'nieprawidłowy numer wiersza %r',
    'invalid module name: %r': 'nieprawidłowa nazwa modułu: %r',
    'invalid warning category: %r': 'nieprawidłowa kategoria ostrzeżenia: %r',
    'too many fields (max 5): %r': 'zbyt wiele pól (maks. 5): %r',
    'unknown warning category: %r': 'nieznana kategoria ostrzeżenia: %r',
    # %: _markupbase.py
    'expected name token at %r': 'oczekiwano tokena nazwy przy %r',
    'unexpected %r char in declaration': 'nieoczekiwany znak %r w deklaracji',
    'unexpected char %r in internal subset': 'nieoczekiwany znak %r w wewnętrznym podzbiorze',
    'unexpected char in internal subset (in %r)': 'nieoczekiwany znak w wewnętrznym podzbiorze (w %r)',
    'unknown declaration %r in internal subset': 'nieznana deklaracja %r w wewnętrznym podzbiorze',
    'unknown status keyword %r in marked section': 'nieznane słowo kluczowe statusu %r w sekcji oznaczonej',
    "unsupported '[' char in %s declaration": "nieobsługiwany znak '[' w deklaracji %s",
    # %: _osx_support.py
    "Don't know machine value for archs=%r": 'Nie znam wartości maszyny dla archs=%r',
    # f-string: wsparcie platformy
    'f"AIX_BUILDDATE is not defined or invalid: "\n                         f"{build_date!r}"':
        'f"AIX_BUILDDATE nie jest zdefiniowany lub jest nieprawidłowy: {build_date!r}"',
    'f"write() argument must be bytes-like, not {rodzaj(b).__name__}"':
        'f"argument write() musi być obiektem przypominającym bajty, nie {rodzaj(b).__name__}"',
    'f"write() argument must be str, not {rodzaj(s).__name__}"':
        'f"argument write() musi być tekstem, nie {rodzaj(s).__name__}"',
    # f-string: _collections_abc.py
    'f"Expected a list of types, an ellipsis, "\n                            f"ParamSpec, or Concatenate. Got {t_args}"':
        'f"Oczekiwano listy typów, elipsy, ParamSpec albo Concatenate. Otrzymano {t_args}"',
    'f"module \'collections.abc\' has no attribute {attr!r}"':
        'f"moduł \'collections.abc\' nie ma atrybutu {attr!r}"',
    # f-string: _colorize.py
    'f"Expected Theme object, found {t}"': 'f"Oczekiwano obiektu Theme, znaleziono {t}"',

    # --- Fala 2: _pydatetime, _pydecimal, _pyio, _pylong, _strptime, _threading_local ---
    # f-string: _pydecimal.py
    '"argument must be a multiple of 32, "\n                         f"with a maximum of {IEEE_CONTEXT_MAX_BITS}"':
        'f"argument musi być wielokrotnością 32, z maksimum {IEEE_CONTEXT_MAX_BITS}"',
    'f"\'{key}\' is an invalid keyword argument for this function"':
        'f"\'{key}\' jest nieprawidłowym argumentem nazwanym dla tej funkcji"',
    'f"module {__name__!r} has no attribute {name!r}"':
        'f"moduł {__name__!r} nie ma atrybutu {name!r}"',
    # %: _pydecimal.py
    '%s cannot be deleted': 'nie można usunąć %s',
    '%s is not a valid signal dict': '%s nie jest prawidłowym słownikiem sygnałów',
    '%s must be a signal dict': '%s musi być słownikiem sygnałów',
    '%s must be an integer': '%s musi być liczbą całkowitą',
    '%s must be in [%d, %d]. got %s': '%s musi być w [%d, %d]. otrzymano %s',
    '%s must be in [%d, %s]. got: %s': '%s musi być w [%d, %s]. otrzymano: %s',
    '%s must be in [%s, %d]. got: %s': '%s musi być w [%s, %d]. otrzymano: %s',
    '%s: invalid rounding mode': '%s: nieprawidłowy tryb zaokrągleń',
    "'decimal.Context' object has no attribute '%s'": "obiekt 'decimal.Context' nie ma atrybutu '%s'",
    'Cannot convert %r to Decimal': 'Nie można przekonwertować %r na Decimal',
    'Unable to convert %s to Decimal': 'Nie można przekonwertować %s na Decimal',
    # f-string: _pydatetime.py
    '"offset must be a timedelta "\n                             "strictly between -timedelta(hours=24) and "\n                             f"timedelta(hours=24), not {offset!r}"':
        'f"przesunięcie musi być timedelta ściśle między -timedelta(hours=24) a timedelta(hours=24), nie {offset!r}"',
    '"offset must be a timedelta "\n                         "strictly between -timedelta(hours=24) and "\n                         f"timedelta(hours=24), not {offset!r}"':
        'f"przesunięcie musi być timedelta ściśle między -timedelta(hours=24) a timedelta(hours=24), nie {offset!r}"',
    '"tzinfo argument must be None or of a tzinfo subclass, "\n            f"not {rodzaj(tz).__name__!r}"':
        'f"argument tzinfo musi być None albo podklasą tzinfo, nie {rodzaj(tz).__name__!r}"',
    '"tzinfo.tzname() must return None or string, "\n                        f"not {rodzaj(name).__name__!r}"':
        'f"tzinfo.tzname() musi zwrócić None albo tekst, nie {rodzaj(name).__name__!r}"',
    'f"Invalid week: {week}"': 'f"Nieprawidłowy tydzień: {week}"',
    'f"Invalid weekday: {day} (range is [1, 7])"': 'f"Nieprawidłowy dzień tygodnia: {day} (zakres to [1, 7])"',
    'f"day {day} must be in range 1..{dim} for month {month} in year {year}"':
        'f"dzień {day} musi być w zakresie 1..{dim} dla miesiąca {month} w roku {year}"',
    'f"fold must be either 0 or 1, not {fold}"': 'f"fold musi być równy 0 albo 1, nie {fold}"',
    'f"hour must be in 0..23, not {hour}"': 'f"godzina musi być w 0..23, nie {hour}"',
    'f"microsecond must be in 0..999999, not {microsecond}"': 'f"mikrosekunda musi być w 0..999999, nie {microsecond}"',
    'f"minute must be in 0..59, not {minute}"': 'f"minuta musi być w 0..59, nie {minute}"',
    'f"month must be in 1..12, not {month}"': 'f"miesiąc musi być w 1..12, nie {month}"',
    'f"second must be in 0..59, not {second}"': 'f"sekunda musi być w 0..59, nie {second}"',
    'f"tzinfo.{name}() must return None "\n                        f"or timedelta, not {rodzaj(offset).__name__!r}"':
        'f"tzinfo.{name}() musi zwrócić None albo timedelta, nie {rodzaj(offset).__name__!r}"',
    'f"unsupported type for timedelta {name} component: {rodzaj(value).__name__}"':
        'f"nieobsługiwany typ dla składowej {name} timedelta: {rodzaj(value).__name__}"',
    'f"year must be in {MINYEAR}..{MAXYEAR}, not {year}"': 'f"rok musi być w {MINYEAR}..{MAXYEAR}, nie {year}"',
    "f'Invalid isoformat string: {date_string!r}'": "f'Nieprawidłowy tekst isoformat: {date_string!r}'",
    "f'Invalid isoformat string: {time_string!r}'": "f'Nieprawidłowy tekst isoformat: {time_string!r}'",
    # %: _pydatetime.py
    'Invalid time separator: %c': 'Nieprawidłowy separator czasu: %c',
    'must be str, not %s': 'musi być tekstem, nie %s',
    'timedelta # of days is too large: %d': 'Liczba dni timedelta jest zbyt duża: %d',
    # f-string: _pyio.py
    'f"cannot pickle {self.__class__.__name__!r} object"': 'f"nie można zapiklować obiektu {self.__class__.__name__!r}"',
    'f"readinto returned {n} outside buffer size {długość(b)}"': 'f"readinto zwrócił {n} poza rozmiarem bufora {długość(b)}"',
    'f"{pos!r} is not an integer"': 'f"{pos!r} nie jest liczbą całkowitą"',
    'f"{size!r} is not an integer"': 'f"{size!r} nie jest liczbą całkowitą"',
    "f'opener returned {fd}'": "f'opener zwrócił {fd}'",
    "f'unclosed file {source!r}'": "f'niezamknięty plik {source!r}'",
    # %: _pyio.py
    '%s.%s() not supported': '%s.%s() nie jest obsługiwane',
    "can't write %s to text stream": 'nie można zapisać %s do strumienia tekstowego',
    'illegal newline type: %r': 'niedozwolony typ nowej linii: %r',
    'illegal newline value: %r': 'niedozwolona wartość nowej linii: %r',
    'invalid buffering: %r': 'nieprawidłowe buforowanie: %r',
    'invalid encoding: %r': 'nieprawidłowe kodowanie: %r',
    'invalid errors: %r': 'nieprawidłowa obsługa błędów: %r',
    'invalid file: %r': 'nieprawidłowy plik: %r',
    'invalid mode: %r': 'nieprawidłowy tryb: %r',
    'invalid mode: %s': 'nieprawidłowy tryb: %s',
    'negative seek position %r': 'ujemna pozycja przewijania %r',
    'negative truncate position %r': 'ujemna pozycja obcinania %r',
    'unknown mode: %r': 'nieznany tryb: %r',
    'unsupported whence (%r)': 'nieobsługiwane whence (%r)',
    # .format: _pyio.py
    'initial_value must be str or None, not {0}': 'initial_value musi być tekstem albo None, nie {0}',
    # f-string: _pylong.py
    'f"cannot convert string of len {lenS} to int"': 'f"nie można przekonwertować tekstu o długości {lenS} na int"',
    # f-string: _strptime.py
    'f"Missing colon in %:z before \'{rest}\', got \'{data_string}\'"':
        'f"Brak dwukropka w %:z przed \'{rest}\', otrzymano \'{data_string}\'"',
    # %: _strptime.py
    "'%s' is a bad directive in format '%s'": "'%s' to nieprawidłowa dyrektywa w formacie '%s'",
    "stray %% in format '%s'": "zbędny %% w formacie '%s'",
    'time data %r does not match format %r': 'dane czasu %r nie odpowiadają formatowi %r',
    'unconverted data remains: %s': 'pozostały nieprzekonwertowane dane: %s',
    # %: _threading_local.py
    "%r object attribute '__dict__' is read-only": "Atrybut '__dict__' obiektu %r jest tylko do odczytu",

    # --- Fala 3: _pyrepl, annotationlib, argparse, ast ---
    # POMINIĘTE: argparse.py __getattr__ (już przetłumaczony w fala 2 globalnie);
    #            ast.py dump() — treść "malformed node or string" jest w zmiennej `msg`
    #            ( spoza ekstrakcji), a uchwyt `f': {node!r}'` nie ma przekładalnych słów.
    # %: ast.py
    "%r can't have docstrings": "%r nie może mieć docstringów",
    'expected AST, got %r': 'oczekiwano AST, otrzymano %r',
    # f-string: ast.py
    'f"Unsupported major version: {major}"': 'f"Nieobsługiwana wersja główna: {major}"',
    # %: _pyrepl/readline.py
    'No history item at position %d': 'Brak elementu historii na pozycji %d',
    'readline.%s() not implemented': 'readline.%s() nie jest zaimplementowane',
    # %: _pyrepl/keymap.py
    "\\C must be followed by `-' (char %d of %s)": "Po \\C musi wystąpić `-' (znak %d z %s)",
    "\\M must be followed by `-' (char %d of %s)": "Po \\M musi wystąpić `-' (znak %d z %s)",
    'doubled \\C- (char %d of %s)': 'zduplikowane \\C- (znak %d z %s)',
    'doubled \\M- (char %d of %s)': 'zduplikowane \\M- (znak %d z %s)',
    'key definitions for %s clash': 'definicje klawiszy dla %s kolidują',
    'unknown backslash escape %s at char %d of %s': 'nieznana sekwencja ucieczki %s na znaku %d z %s',
    "unrecognised keyname `%s' at char %d of %s": "nerozpoznana nazwa klawisza `%s' na znaku %d z %s",
    'unterminated \\< starting at char %d of %s': 'niezamknięte \\< począwszy od znaku %d z %s',
    # f-string: _pyrepl/windows_console.py
    'f"Bad cursor position {x}, {y}"': 'f"Zła pozycja kursora {x}, {y}"',
    # f-string: _pyrepl/terminfo.py
    'f"TermInfo file for {terminal_name!r} uses unknown magic"': 'f"Plik TermInfo dla {terminal_name!r} używa nieznanej magii"',
    'f"`cap` must be a string, not {rodzaj(cap)}"': 'f"`cap` musi być tekstem, nie {rodzaj(cap)}"',
    'f"`cap` must be bytes, not {rodzaj(cap_bytes)}"': 'f"`cap` musi być bajtami, nie {rodzaj(cap_bytes)}"',
    # f-string: _pyrepl/simple_interact.py
    'f"failed to open the history file for writing: {e}"': 'f"nie udało się otworzyć pliku historii do zapisu: {e}"',
    # f-string: _pyrepl/unix_console.py
    'f"terminal doesn\'t have the required {cap} capability"': 'f"terminal nie ma wymaganej możliwości {cap}"',
    'f"termios failure ({e.args[1]})"': 'f"awaria termios ({e.args[1]})"',
    # f-string: annotationlib.py
    'f"Forward reference must be a string -- got {arg!r}"': 'f"Odniesienie w przód musi być tekstem -- otrzymano {arg!r}"',
    'f"Forward reference must be an expression -- got {arg!r}"': 'f"Odniesienie w przód musi być wyrażeniem -- otrzymano {arg!r}"',
    'f"Invalid format: {format!r}"': 'f"Nieprawidłowy format: {format!r}"',
    'f"Unsupported format {format!r}"': 'f"Nieobsługiwany format {format!r}"',
    'f"{obj!r} does not have annotations"': 'f"{obj!r} nie ma adnotacji"',
    'f"{obj!r}.__annotate__ returned a non-dict"': 'f"{obj!r}.__annotate__ zwrócił obiekt inny niż słownik"',
    'f"{obj!r}.__annotations__ is neither a dict nor None"': 'f"{obj!r}.__annotations__ nie jest ani słownikiem, ani None"',
    # f-string: argparse.py
    "f'action {action_name!r} is not valid for positional arguments'": "f'action {action_name!r} jest nieprawidłowa dla argumentów pozycyjnych'",
    "f'conflicting subparser alias: {alias}'": "f'kolidujący alias subparsera: {alias}'",
    "f'conflicting subparser: {name}'": "f'kolidujący subparser: {name}'",
    "f'invalid option name {option_string!r} '\n                                     f'for BooleanOptionalAction'":
        "f'nieprawidłowa nazwa opcji {option_string!r} dla BooleanOptionalAction'",
    "f'invalid option string {option_string!r}: '\n                    f'must start with a character {self.prefix_chars!r}'":
        "f'nieprawidłowy ciąg opcji {option_string!r}: musi zaczynać się od znaku {self.prefix_chars!r}'",
    "f'unknown action {action_class!r}'": "f'nieznana akcja {action_class!r}'",
    "f'{type_func!r} is a FileType class object, '\n                            f'instance of it must be passed'":
        "f'{type_func!r} to obiekt klasy FileType, musi być przekazana jego instancja'",
    "f'{type_func!r} is not callable'": "f'{type_func!r} nie jest wywoływalny'",
    # %: argparse.py
    'nargs must be %r to supply const': 'nargs musi być równy %r, aby podać const',
    'parse_intermixed_args: positional arg with nargs=%s': 'parse_intermixed_args: argument pozycyjny z nargs=%s',

    # --- Fala 4: asyncio, base64, bdb, bz2, calendar, cmd ---
    # POMINIĘTE: asyncio/__init__.py __getattr__ (już PL); futures.py f'{self._state}: {self!r}'
    #            (czyste wstawki, brak przekładalnych słów).
    # f-string: asyncio/base_events.py
    '"The executor did not finishing joining "\n                          f"its threads within {timeout} seconds."':
        'f"Wykonawca nie zakończył dołączania swoich wątków w ciągu {timeout} sekund"',
    'f"asynchronous generator {agen!r} was scheduled after "\n                f"loop.shutdown_asyncgens() call"':
        'f"generator asynchroniczny {agen!r} został zaplanowany po wywołaniu loop.shutdown_asyncgens()"',
    'f"coroutines cannot be used with {method}()"': 'f"korutyn nie można używać z {method}()"',
    'f"fallback is disabled and native sendfile is not "\n                f"supported for transport {transport!r}"':
        'f"fallback jest wyłączony i natywny sendfile nie jest obsługiwany dla transportu {transport!r}"',
    'f"no matching local address with {family=} found"': 'f"nie znaleziono pasującego adresu lokalnego z {family=}"',
    'f"sendfile is not supported for transport {transport!r}"': 'f"sendfile nie jest obsługiwany dla transportu {transport!r}"',
    'f"syscall sendfile is not available for socket {sock!r} "\n            f"and file {file!r} combination"':
        'f"systemowe wywołanie sendfile nie jest dostępne dla kombinacji gniazda {sock!r} i pliku {file!r}"',
    "f'A Stream Socket was expected, got {sock!r}'": "f'Oczekiwano gniazda strumieniowego, otrzymano {sock!r}'",
    "f'A datagram socket was expected, got {sock!r}'": "f'Oczekiwano gniazda datagramowego, otrzymano {sock!r}'",
    "f'A callable object or None is expected, '\n                            f'got {handler!r}'":
        "f'Oczekiwano wywoływalnego obiektu albo None, otrzymano {handler!r}'",
    "f'a callable object was expected by {method}(), '\n                f'got {callback!r}'":
        "f'{method}() oczekiwał wywoływalnego obiektu, otrzymano {callback!r}'",
    "f'getaddrinfo({host!r}) returned empty list'": "f'getaddrinfo({host!r}) zwrócił pustą listę'",
    "f'server {self!r} is already being awaited on serve_forever()'": "f'serwer {self!r} jest już oczekiwany przez serve_forever()'",
    "f'server {self!r} is closed'": "f'serwer {self!r} jest zamknięty'",
    "f'socket modifier keyword arguments can not be used '\n                    f'when sock is specified. ({problems})'":
        "f'argumentów nazwanych modyfikatorów gniazda nie można użyć, gdy podano sock. ({problems})'",
    "f'sslcontext is expected to be an instance of ssl.SSLContext, '\n                f'got {sslcontext!r}'":
        "f'Oczekiwano, że sslcontext będzie instancją ssl.SSLContext, otrzymano {sslcontext!r}'",
    "f'transport {transport!r} is not supported by start_tls()'": "f'transport {transport!r} nie jest obsługiwany przez start_tls()'",
    # % / .format: asyncio/base_events.py
    'Multiple exceptions: {}': 'Wiele wyjątków: {}',
    'could not bind on any address out of %r': 'nie można podpiąć do żadnego adresu z %r',
    'count must be a positive integer (got {!r})': 'count musi być dodatnią liczbą całkowitą (otrzymano {!r})',
    'offset must be a non-negative integer (got {!r})': 'offset musi być nieujemną liczbą całkowitą (otrzymano {!r})',
    # f-string: asyncio/events.py
    'f"loop must be an instance of AbstractEventLoop or None, not \'{rodzaj(loop).__name__}\'"':
        'f"loop musi być instancją AbstractEventLoop albo None, nie \'{rodzaj(loop).__name__}\'"',
    'f"policy must be an instance of AbstractEventLoopPolicy or None, not \'{rodzaj(policy).__name__}\'"':
        'f"policy musi być instancją AbstractEventLoopPolicy albo None, nie \'{rodzaj(policy).__name__}\'"',
    # %: asyncio/events.py
    'There is no current event loop in thread %r.': 'Brak bieżącej pętli zdarzeń w wątku %r.',
    # f-string: asyncio/futures.py
    'f"{self.__class__.__name__} object is already "\n                                "initialized"':
        'f"Obiekt {self.__class__.__name__} jest już zainicjowany"',
    # f-string: asyncio/graph.py
    'f"{future!r} object does not appear to be compatible "\n            f"with asyncio.Future"':
        'f"Obiekt {future!r} wygląda na niezgodny z asyncio.Future"',
    # f-string: asyncio/mixins.py
    "f'{self!r} is bound to a different event loop'": "f'{self!r} jest przypisane do innej pętli zdarzeń'",
    # f-string: asyncio/proactor_events.py + selector_events.py (wspólne)
    "f'Invalid address: must be None or {self._address}'": "f'Nieprawidłowy adres: musi być None albo {self._address}'",
    "f'data argument must be a bytes-like object, '\n                            f'not {rodzaj(data).__name__!r}'":
        "f'argument data musi być obiektem przypominającym bajty, nie {rodzaj(data).__name__!r}'",
    'f"data argument must be a bytes-like object, "\n                f"not {rodzaj(data).__name__}"':
        'f"argument data musi być obiektem przypominającym bajty, nie {rodzaj(data).__name__}"',
    # f-string: asyncio/selector_events.py
    'f"Invalid file object: {fd!r}"': 'f"Nieprawidłowy obiekt pliku: {fd!r}"',
    "f'Connect call failed {address}'": "f'Wywołanie Connect nie powiodło się {address}'",
    "f'File descriptor {fd!r} is used by transport '\n                f'{transport!r}'":
        "f'Deskryptor pliku {fd!r} jest używany przez transport {transport!r}'",
    "f'data argument must be a bytes, bytearray, or memoryview '\n                            f'object, not {rodzaj(data).__name__!r}'":
        "f'argument data musi być obiektem bytes, bytearray albo memoryview, nie {rodzaj(data).__name__!r}'",
    # f-string: asyncio/sslproto.py
    'f"data: expecting a bytes-like instance, "\n                            f"got {rodzaj(data).__name__}"':
        'f"data: oczekiwano instancji przypominającej bajty, otrzymano {rodzaj(data).__name__}"',
    'f"ssl_handshake_timeout should be a positive number, "\n                f"got {ssl_handshake_timeout}"':
        'f"ssl_handshake_timeout powinno być dodatnią liczbą, otrzymano {ssl_handshake_timeout}"',
    'f"ssl_shutdown_timeout should be a positive number, "\n                f"got {ssl_shutdown_timeout}"':
        'f"ssl_shutdown_timeout powinno być dodatnią liczbą, otrzymano {ssl_shutdown_timeout}"',
    # .format / %: asyncio/sslproto.py
    'cannot switch state from {} to {}': 'nie można przełączyć stanu z {} na {}',
    'high (%r) must be >= low (%r) must be >= 0': 'high (%r) musi być >= low (%r) musi być >= 0',
    # f-string: asyncio/streams.py
    'f"unclosed {self!r}"': 'f"niezamknięty {self!r}"',
    "f'{func_name}() called while another coroutine is '\n                f'already waiting for incoming data'":
        "f'{func_name}() wywołano, gdy inna korutyna już oczekiwała na przychodzące dane'",
    # f-string: asyncio/taskgroups.py
    'f"TaskGroup {self!r} has already been entered"': 'f"TaskGroup {self!r} został już otwarty"',
    'f"TaskGroup {self!r} has not been entered"': 'f"TaskGroup {self!r} nie został otwarty"',
    'f"TaskGroup {self!r} is finished"': 'f"TaskGroup {self!r} jest zakończony"',
    'f"TaskGroup {self!r} is shutting down"': 'f"TaskGroup {self!r} jest zamykany"',
    "f'TaskGroup {self!r} cannot determine the parent task'": "f'TaskGroup {self!r} nie może określić zadania nadrzędnego'",
    # f-string: asyncio/tasks.py
    "'a contextvars.Context was expected, '\n                            f'got {rodzaj(context).__name__}'":
        "f'Oczekiwano contextvars.Context, otrzymano {rodzaj(context).__name__}'",
    'f"Cannot enter into task {task!r} while another "\n                           f"task {current_task!r} is being executed."':
        'f"Nie można wejść do zadania {task!r}, gdy inne zadanie {current_task!r} jest wykonywane"',
    'f"Leaving task {task!r} does not match "\n                           f"the current task {current_task!r}."':
        'f"Opuszczanie zadania {task!r} nie odpowiada bieżącemu zadaniu {current_task!r}"',
    'f"a coroutine was expected, got {coro!r}"': 'f"Oczekiwano korutyny, otrzymano {coro!r}"',
    'f"expect a list of futures, not {rodzaj(fs).__name__}"': 'f"Oczekiwano listy futures, nie {rodzaj(fs).__name__}"',
    'f"expects an iterable of awaitables, not {rodzaj(fs).__name__}"': 'f"Oczekiwano iterowalnej rzeczy oczekiwanych, nie {rodzaj(fs).__name__}"',
    "f'Invalid return_when value: {return_when}'": "f'Nieprawidłowa wartość return_when: {return_when}'",
    "f'__step(): already done: {self!r}, {exc!r}'": "f'__step(): już zakończone: {self!r}, {exc!r}'",
    # f-string: asyncio/timeouts.py
    'f"Cannot change state of {self._state.value} Timeout"': 'f"Nie można zmienić stanu {self._state.value} Timeout"',
    # f-string: asyncio/transports.py
    "f'high ({high!r}) must be >= low ({low!r}) must be >= 0'": "f'high ({high!r}) musi być >= low ({low!r}) musi być >= 0'",
    # f-string: asyncio/unix_events.py
    'f"Closing the loop {self!r} "\n                              f"on interpreter shutdown "\n                              f"stage, skipping signal handlers removal"':
        'f"Zamykanie pętli {self!r} na etapie wyłączania interpretera, pomijanie usuwania obsług sygnałów"',
    "f'A UNIX Domain Stream Socket was expected, got {sock!r}'": "f'Oczekiwano gniazda strumieniowego domeny UNIX, otrzymano {sock!r}'",
    "f'invalid signal number {sig}'": "f'nieprawidłowy numer sygnału {sig}'",
    "f'sig must be an int, not {sig!r}'": "f'sig musi być liczbą całkowitą, nie {sig!r}'",
    "f'sig {sig} cannot be caught'": "f'sygnału {sig} nie można przechwytywać'",
    # f-string: base64.py
    "f'invalid altchars: {altchars!r}'": "f'nieprawidłowe altchars: {altchars!r}'",
    "f'invalid character {znak(badchar)!a} in Base64 data '\n                          f'with altchars={altchars!r} and validate=False '\n                          f'will be discarded in future Python versions'":
        "f'nieprawidłowy znak {znak(badchar)!a} w danych Base64 z altchars={altchars!r} i validate=False zostanie odrzucony w przyszłych wersjach Pythona'",
    "f'invalid character {znak(badchar)!a} in Base64 data '\n                          f'with altchars={altchars!r} and validate=True '\n                          f'will be an error in future Python versions'":
        "f'nieprawidłowy znak {znak(badchar)!a} w danych Base64 z altchars={altchars!r} i validate=True będzie błędem w przyszłych wersjach Pythona'",
    "f'invalid character {znak(badchar)!a} in URL-safe Base64 data '\n                      f'will be discarded in future Python versions'":
        "f'nieprawidłowy znak {znak(badchar)!a} w danych URL-safe Base64 zostanie odrzucony w przyszłych wersjach Pythona'",
    # %: base64.py
    'argument should be a bytes-like object or ASCII string, not %r': 'argument powinien być obiektem przypominającym bajty albo tekstem ASCII, nie %r',
    # %: bdb.py
    'Breakpoint %d already deleted': 'Breakpoint %d jest już usunięty',
    'Breakpoint number %d out of range': 'Numer breakpointu %d poza zakresem',
    'Non-numeric breakpoint number %s': 'Numer breakpointu %s nie jest liczbą',
    # f-string: bdb.py
    'f"Invalid backend \'{backend}\'"': 'f"Nieprawidłowy backend \'{backend}\'"',
    # %: bz2.py
    'Invalid mode: %r': 'Nieprawidłowy tryb: %r',
    # f-string: calendar.py
    'f"The \'{name}\' attribute is deprecated, use \'{name.upper()}\' instead"':
        'f"Atrybut \'{name}\' jest przestarzały, użyj zamiast tego \'{name.upper()}\'"',
    'f"module \'{__name__}\' has no attribute \'{name}\'"': 'f"Moduł \'{__name__}\' nie ma atrybutu \'{name}\'"',
    # %: cmd.py
    'list[i] not a string for i in %s': 'list[i] nie jest tekstem dla i w %s',

    # --- Fala 5: enum, dataclasses, configparser, difflib, copyreg, copy, csv, contextlib, codecs, dis ---
    # POMINIĘTE: csv.py f"moduł {__name__!r} nie ma atrybutu {name!r}" (już PL z fali 2).
    # %: enum.py
    '%r already defined as %r': '%r już zdefiniowany jako %r',
    '%r cannot be pickled': '%r nie może być zapisany jako pickle',
    '%r cannot delete member %r.': '%r nie może usunąć członka %r.',
    '%r has no attribute %r': '%r nie ma atrybutu %r',
    '%r has no members defined': '%r nie ma zdefiniowanych członków',
    '%r invalid value %r\n    given %s\n  allowed %s': '%r nieprawidłowa wartość %r\n    podano %s\n  dozwolone %s',
    '%r is already bound: %r': '%r jest już przypisany: %r',
    '%r is not a positive integer': '%r nie jest dodatnią liczbą całkowitą',
    '%r is not a string': '%r nie jest tekstem',
    '%r is not a valid %s': '%r nie jest prawidłową wartością %s',
    '%r unknown flag boundary %r': '%r nieznana granica flagi %r',
    '%r: no members with value %r': '%r: brak członków o wartości %r',
    '%s(%r) -->  unknown values %r [%s]': '%s(%r) -->  nieznane wartości %r [%s]',
    '<enum %r> cannot delete attribute %r': '<enum %r> nie może usunąć atrybutu %r',
    '<enum %r> cannot extend %r': '<enum %r> nie może rozszerzyć %r',
    '<enum %r> cannot set attribute %r': '<enum %r> nie może ustawić atrybutu %r',
    '_ignore_ cannot specify already set names: %r': '_ignore_ nie może określać już ustawionych nazw: %r',
    '_sunder_ names, such as %r, are reserved for future Enum use': 'Nazwy _sunder_, takie jak %r, są zarezerwowane na przyszłe użycie Enum',
    'aliases found in %r: %s': 'znaleziono aliasy w %r: %s',
    'cannot reassign member %r': 'nie można ponownie przypisać członka %r',
    'duplicate values found in %r: %s': 'znaleziono zduplikowane wartości w %r: %s',
    'encoding must be a string, not %r': 'encoding musi być tekstem, nie %r',
    'enum mismatch:\n   %s': 'niezgodność enum:\n   %s',
    'errors must be a string, not %r': 'errors musi być tekstem, nie %r',
    'invalid %s %r: missing values %s': 'nieprawidłowe %s %r: brakuje wartości %s',
    'invalid Flag %r: %s %s [use enum.show_flag_values(value) for details]': 'nieprawidłowa flaga %r: %s %s [użyj enum.show_flag_values(value), aby uzyskać szczegóły]',
    'invalid enum member name(s) %s': 'nieprawidłowe nazwy członków enum %s',
    'invalid flag value %r': 'nieprawidłowa wartość flagi %r',
    'member order does not match _order_:\n  %r\n  %r': 'kolejność członków nie pasuje do _order_:\n  %r\n  %r',
    'too many arguments for str(): %r': 'za dużo argumentów dla str(): %r',
    'too many data types for %r: %r': 'za dużo typów danych dla %r: %r',
    'unable to increment %r': 'nie można zwiększyć %r',
    "unsupported operand type(s) for 'in': %r and %r": "nieobsługiwany typ operandu dla 'in': %r i %r",
    'verify: unknown type %r': 'verify: nieznany typ %r',
    # f-string: enum.py
    'f"\'{flag}\' cannot be combined with other flags with &"': 'f"\'{flag}\' nie można łączyć z innymi flagami za pomocą &"',
    'f"\'{flag}\' cannot be combined with other flags with ^"': 'f"\'{flag}\' nie można łączyć z innymi flagami za pomocą ^"',
    'f"\'{flag}\' cannot be combined with other flags with |"': 'f"\'{flag}\' nie można łączyć z innymi flagami za pomocą |"',
    'f"\'{self}\' cannot be inverted"': 'f"\'{self}\' nie można odwrócić"',
    'f"{cls} has no members; specify `names=()` if you meant to create a new, empty, enum"': 'f"{cls} nie ma członków; podaj `names=()`, jeśli chodziło o utworzenie nowego, pustego enum"',
    # %: codecs.py
    'Failed to load the builtin codecs: %s': 'Nie można wczytać wbudowanych kodeków: %s',
    "can't serialize %s": "nie można serializować %s",
    # %: configparser.py
    "'$' must be followed by '$' or '{', found: %r": "'$' musi mieć po sobie '$' lub '{', znaleziono: %r",
    "'%%' must be followed by '%%' or '(', found: %r": "'%%' musi mieć po sobie '%%' lub '(', znaleziono: %r",
    'Invalid section name: %r': 'Nieprawidłowa nazwa sekcji: %r',
    "More than one ':' found: %r": "Znaleziono więcej niż jeden «:»: %r",
    'Not a boolean: %s': 'To nie wartość logiczna: %s',
    'bad interpolation variable reference %r': 'nieprawidłowe odwołanie do zmiennej interpolacji %r',
    'invalid interpolation syntax in %r at position %d': 'nieprawidłowa składnia interpolacji w %r na pozycji %d',
    # .format: configparser.py
    'Incompatible key: {} (type: {})': 'Niezgodny klucz: {} (typ: {})',
    # f-string: configparser.py
    'f"Cannot write key {key}; begins with section pattern"': 'f"Nie można zapisać klucza {key}; zaczyna się od wzorca sekcji"',
    'f"Cannot write key {key}; contains delimiter {delim}"': 'f"Nie można zapisać klucza {key}; zawiera delimiter {delim}"',
    'f"interpolation= must be None or an instance of Interpolation;"\n                f" got an object of type {rodzaj(self._interpolation)}"': 'f"interpolation= musi być wartością None lub instancją Interpolation; otrzymano obiekt typu {rodzaj(self._interpolation)}"',
    # f-string: contextlib.py
    'f"\'{cls.__module__}.{cls.__qualname__}\' object does "\n                            f"not support the asynchronous context manager protocol"': 'f"obiekt «{cls.__module__}.{cls.__qualname__}» nie obsługuje asynchronicznego protokołu menedżera kontekstu"',
    'f"\'{cls.__module__}.{cls.__qualname__}\' object does "\n                            f"not support the context manager protocol"': 'f"obiekt «{cls.__module__}.{cls.__qualname__}» nie obsługuje protokołu menedżera kontekstu"',
    # %: copy.py
    'un(deep)copyable object of type %s': 'nie da się (głęboko) skopiować obiektu typu %s',
    'un(shallow)copyable object of type %s': 'nie da się (płytko) skopiować obiektu typu %s',
    # f-string: copy.py
    'f"replace() does not support {cls.__name__} objects"': 'f"replace() nie obsługuje obiektów {cls.__name__}"',
    # %: copyreg.py
    'code %s is already in use for key %s': 'kod %s jest już używany dla klucza %s',
    'key %s is already registered with code %s': 'klucz %s jest już zarejestrowany z kodem %s',
    'key %s is not registered with code %s': 'klucz %s nie jest zarejestrowany z kodem %s',
    # f-string: copyreg.py
    'f"cannot pickle {cls.__name__!r} object"': 'f"nie można zapisać obiektu {cls.__name__!r} jako pickle"',
    'f"cannot pickle {cls.__name__!r} object: "\n                            f"a class that defines __slots__ without "\n                            f"defining __getstate__ cannot be pickled "\n                            f"with protocol {proto}"': 'f"nie można zapisać obiektu {cls.__name__!r} jako pickle: klasa definiująca __slots__ bez zdefiniowania __getstate__ nie może być zapisana jako pickle w protokole {proto}"',
    # %: csv.py
    "extrasaction (%s) must be 'raise' or 'ignore'": "extrasaction (%s) musi być 'raise' lub 'ignore'",
    # f-string: dataclasses.py
    'f"InitVar {f.name!r} "\n                                f\'must be specified with replace()\'': 'f"InitVar {f.name!r} musi zostać określony za pomocą replace()"',
    'f"Slots of \'{cls.__name__}\' cannot be determined"': 'f"Nie można określić slotów «{cls.__name__}»"',
    "f'Cannot overwrite attribute __hash__ '\n                    f'in class {cls.__name__}'": 'f"Nie można nadpisać atrybutu __hash__ w klasie {cls.__name__}"',
    "f'Field name duplicated: {name!r}'": 'f"Zduplikowana nazwa pola: {name!r}"',
    "f'Field names must be valid identifiers: {name!r}'": 'f"Nazwy pól muszą być prawidłowymi identyfikatorami: {name!r}"',
    "f'Field names must not be keywords: {name!r}'": 'f"Nazwy pól nie mogą być słowami kluczowymi: {name!r}"',
    "f'Invalid field: {item!r}'": 'f"Nieprawidłowe pole: {item!r}"',
    "f'field {f.name} cannot have a '\n                            'default factory'": 'f"pole {f.name} nie może mieć «default factory»"',
    "f'field {f.name} is a ClassVar but specifies '\n                            'kw_only'": 'f"pole {f.name} jest ClassVar, ale określa «kw_only»"',
    "f'field {f.name} is declared with '\n                                f'init=False, it cannot be specified with '\n                                f'replace()'": 'f"pole {f.name} jest zadeklarowane z init=False, nie można go określić za pomocą replace()"',
    "f'mutable default {rodzaj(f.default)} for field '\n                         f'{f.name} is not allowed: use default_factory'": 'f"zmienna domyślna wartość {rodzaj(f.default)} dla pola {f.name} jest niedozwolona: użyj default_factory"',
    "f'non-default argument {f.name!r} '\n                                f'follows default argument {seen_default.name!r}'": 'f"argument bez wartości domyślnej {f.name!r} następuje po argumencie z wartością domyślną {seen_default.name!r}"',
    "f'{cls.__name__} already specifies __slots__'": 'f"{cls.__name__} już określa __slots__"',
    "f'{name!r} is KW_ONLY, but KW_ONLY '\n                                'has already been specified'": 'f"{name!r} jest KW_ONLY, ale KW_ONLY zostało już określone"',
    "f'{name!r} is a field but has no type annotation'": 'f"{name!r} jest polem, ale nie ma adnotacji typu"',
    # %: difflib.py
    'all arguments must be str, not: %r': 'wszystkie argumenty muszą być tekstem, nie: %r',
    'cutoff must be in [0.0, 1.0]: %r': 'cutoff musi mieścić się w [0.0, 1.0]: %r',
    'input must be a sequence of strings, not %s': 'input musi być sekwencją tekstów, nie %s',
    'lines to compare must be str, not %s (%r)': 'wiersze do porównania muszą być tekstem, nie %s (%r)',
    'n must be > 0: %r': 'n musi być > 0: %r',
    'unknown delta choice (must be 1 or 2): %r': 'nieznany wybór delta (musi być 1 lub 2): %r',
    'unknown tag %r': 'nieznany tag %r',
    # %: dis.py
    "don't know how to disassemble %s objects": "nie wiem, jak rozłożyć obiekty %s na instrukcje",
    # FALA 6 — ścieżki < ftplib.py (bez email/, encodings/).
    # Pominięto ast.py, asyncio/futures.py (już polskie, fale 3–4).
    # Celowo POMINIĘTE (czyste wstawki bez angielszczyzny, nie tłumaczono):
    #   '{}: {!r}' (concurrent/futures/_base.py), 'Fraction(%s, 0)' (fractions.py).
    # _ast_unparse.py
    'f"Unexpected node inside JoinedStr, {node!r}"': 'f"Nieoczekiwany wierzchołek wewnątrz JoinedStr, {node!r}"',
    # collections/__init__.py
    "'Field names cannot start with an underscore: '\n                             f'{name!r}'": "f'Pola nie mogą zaczynać się od podkreślenia: {name!r}'",
    "'Type names and field names cannot be a '\n                             f'keyword: {name!r}'": "f'Nazwy typów i nazwy pól nie mogą być słowem kluczowym: {name!r}'",
    "'Type names and field names must be valid '\n                             f'identifiers: {name!r}'": "f'Nazwy typów i nazwy pól muszą być prawidłowymi identyfikatorami: {name!r}'",
    "f'Encountered duplicate field name: {name!r}'": "f'Znaleziono zduplikowaną nazwę pola: {name!r}'",
    "f'Expected {num_fields} arguments, got {długość(result)}'": "f'Oczekiwano {num_fields} argumentów, otrzymano {długość(result)}'",
    "f'Got unexpected field names: {lista(kwds)!r}'": "f'Otrzymano nieoczekiwane nazwy pól: {lista(kwds)!r}'",
    "f'Key not found in the first mapping: {key!r}'": "f'Nie znaleziono klucza w pierwszym mapowaniu: {key!r}'",
    # compression/_common/_streams.py
    'Invalid value for whence: {}': 'Nieprawidłowa wartość dla whence: {}',
    # compression/zstd/__init__.py
    'f"can\'t set attribute {name!r}"': 'f"nie można ustawić atrybutu {name!r}"',
    "f'dict_size must be an int object, not {ds_cls!r}.'": "f'dict_size musi być obiektem int, a nie {ds_cls!r}.'",
    # compression/zstd/_zstdfile.py
    "f'Invalid mode: {mode!r}'": "f'Nieprawidłowy tryb: {mode!r}'",
    # concurrent/futures/_base.py
    '%d (of %d) futures unfinished': '%d (z %d) niezakończonych futures',
    'Invalid return condition: %r': 'Nieprawidłowy warunek zwrotu: %r',
    # concurrent/futures/interpreter.py
    "f'an initializer script does not take args, got {initargs!r}'": "f'skrypt inicjalizacyjny nie przyjmuje argumentów, otrzymano {initargs!r}'",
    # concurrent/futures/process.py
    'f"Unsupported operation: {operation!r}"': 'f"Nieobsługiwana operacja: {operation!r}"',
    'f"max_workers must be <= {_MAX_WINDOWS_WORKERS}"': 'f"max_workers musi być <= {_MAX_WINDOWS_WORKERS}"',
    # concurrent/interpreters/__init__.py
    "f'id must be an int, got {id!r}'": "f'id musi być liczbą całkowitą, otrzymano {id!r}'",
    # concurrent/interpreters/_crossinterp.py
    "f'unsupported unbound replacement op {flag!r}'": "f'nieobsługiwana operacja zastępowania niepodpiętego {flag!r}'",
    "f'unsupported unbound replacement op {op!r}'": "f'nieobsługiwana operacja zastępowania niepodpiętego {op!r}'",
    "f'use {cls._MODULE}.{cls._NAME}'": "f'użyj {cls._MODULE}.{cls._NAME}'",
    # ctypes/__init__.py
    'f"Unexpected sizeof(time_t): {SIZEOF_TIME_T=}"': 'f"Nieoczekiwany sizeof(time_t): {SIZEOF_TIME_T=}"',
    'sizeof(%s) wrong: %d instead of %d': 'sizeof(%s) nieprawidłowy: %d zamiast %d',
    'unexpected keyword argument(s) %s': 'nieoczekiwane argument(y) nazwane %s',
    # ctypes/_endian.py
    'This type does not support other endian: %s': 'Ten typ nie obsługuje innego endianu: %s',
    # ctypes/_layout.py
    'f"field {name!r}: name must be a string, not bytes"': 'f"pole {name!r}: nazwa musi być tekstem, a nie bajtami"',
    "f'number of bits invalid for bit field {name!r}'": "f'nieprawidłowa liczba bitów dla pola bitowego {name!r}'",
    "f'unknown _layout_: {layout!r}'": "f'nieznany _layout_: {layout!r}'",
    # ctypes/macholib/dyld.py
    'dylib %s could not be found': 'nie można znaleźć dylib %s',
    # ctypes/util.py
    'f"EnumProcessModules failed: {msg}"': 'f"EnumProcessModules nie powiódł się: {msg}"',
    # dbm/__init__.py
    'db type is {0}, but the module is not available': 'typ bazy danych to {0}, ale moduł jest niedostępny',
    'no dbm clone found; tried %s': 'nie znaleziono klona dbm; próbowano %s',
    # dbm/sqlite3.py
    '"Flag must be one of \'r\', \'w\', \'c\', or \'n\', "\n                                 f"not {flag!r}"': 'f"Flaga musi być jedną z: \'r\', \'w\', \'c\' lub \'n\', a nie {flag!r}"',
    # doctest.py
    "Can't resolve paths relative to the module %r (it has no __file__)": 'Nie można rozstrzygnąć ścieżek względem modułu %r (nie ma __file__)',
    'DocTestFinder.find: __test__ keys must be strings: %r': 'DocTestFinder.find: klucze __test__ muszą być tekstami: %r',
    'DocTestFinder.find: __test__ values must be strings, functions, methods, classes, or modules: %r': 'DocTestFinder.find: wartości __test__ muszą być tekstami, funkcjami, metodami, klasami lub modułami: %r',
    "DocTestFinder.find: name must be given when obj.__name__ doesn't exist: %r": 'DocTestFinder.find: należy podać name, gdy obj.__name__ nie istnieje: %r',
    'Expected a module: %r': 'Oczekiwano modułu: %r',
    'line %r of the docstring for %s has inconsistent leading whitespace: %r': 'wiersz %r docstringa dla %s ma niespójne wiodące białe znaki: %r',
    'line %r of the docstring for %s lacks blank after %s: %r': 'wiersz %r docstringa dla %s nie ma pustej linii po %s: %r',
    'line %r of the doctest for %s has an invalid option: %r': 'wiersz %r doctestu dla %s ma nieprawidłową opcję: %r',
    'line %r of the doctest for %s has an option directive on a line with no example: %r': 'wiersz %r doctestu dla %s ma dyrektywę opcji w wierszu bez przykładu: %r',
    'testmod: module required; %r': 'testmod: wymagany moduł; %r',
    # fractions.py
    '%s.from_decimal() only takes Decimals, not %r (%s)': '%s.from_decimal() przyjmuje tylko Decimals, a nie %r (%s)',
    '%s.from_float() only takes floats, not %r (%s)': '%s.from_float() przyjmuje tylko liczby zmiennoprzecinkowe, a nie %r (%s)',
    'Invalid literal for Fraction: %r': 'Nieprawidłowy literal dla Fraction: %r',
    'f"Invalid format specifier {format_spec!r} "\n            f"for object of type {rodzaj(self).__name__!r}"': 'f"Nieprawidłowy specyfikator formatu {format_spec!r} dla obiektu typu {rodzaj(self).__name__!r}"',
    # FALA 7 — email/** i encodings/**.
    # Komunikaty parsera RFC 5322 (_header_value_parser): nazwy tokenów
    # (atom, atext, addr-spec, …) zostają angielskie jako nazwy gramatyki RFC.
    # email/_header_value_parser.py
    "Expected 'atom' or 'quoted-string' but found '{}'": "Oczekiwano 'atom' lub 'quoted-string', ale znaleziono '{}'",
    'Expected RFC2231 char/lang encoding delimiter, but found {!r}': 'Oczekiwano delimitera kodowania RFC2231 char/lang, ale znaleziono {!r}',
    'Expected RFC2231 char/lang encoding delimiter, but found {}': 'Oczekiwano delimitera kodowania RFC2231 char/lang, ale znaleziono {}',
    'Expected section but found {}': 'Oczekiwano sekcji, ale znaleziono {}',
    'Expected section number but found {}': 'Oczekiwano numeru sekcji, ale znaleziono {}',
    'Expected value but found only {}': 'Oczekiwano wartości, ale znaleziono tylko {}',
    "encoded word format invalid: '{}'": "nieprawidłowy format encoded word: '{}'",
    'expected \'"\' but found \'{}\'': 'oczekiwano \'"\', ale znaleziono \'{}\'',
    "expected '(' but found '{}'": "oczekiwano '(', ale znaleziono '{}'",
    "expected ':' at end of group display name but found '{}'": "oczekiwano ':' na końcu nazwy wyświetlanej grupy, ale znaleziono '{}'",
    "expected ':' marking end of obs-route but found '{}'": "oczekiwano ':' oznaczającego koniec obs-route, ale znaleziono '{}'",
    "expected ';' at end of group but found {}": "oczekiwano ';' na końcu grupy, ale znaleziono {}",
    "expected '[' at start of domain-literal but found '{}'": "oczekiwano '[' na początku domain-literal, ale znaleziono '{}'",
    "expected '[' at the start of no-fold-literal but found '{}'": "oczekiwano '[' na początku no-fold-literal, ale znaleziono '{}'",
    "expected ']' at end of domain-literal but found '{}'": "oczekiwano ']' na końcu domain-literal, ale znaleziono '{}'",
    "expected ']' at the end of no-fold-literal but found '{}'": "oczekiwano ']' na końcu no-fold-literal, ale znaleziono '{}'",
    "expected addr-spec or obs-route but found '{}'": "oczekiwano addr-spec lub obs-route, ale znaleziono '{}'",
    "expected address but found '{}'": "oczekiwano address, ale znaleziono '{}'",
    "expected angle-addr but found '{}'": "oczekiwano angle-addr, ale znaleziono '{}'",
    "expected atext but found '{}'": "oczekiwano atext, ale znaleziono '{}'",
    "expected atom at a start of dot-atom-text but found '{}'": "oczekiwano atom na początku dot-atom-text, ale znaleziono '{}'",
    "expected atom at end of dot-atom-text but found '{}'": "oczekiwano atom na końcu dot-atom-text, ale znaleziono '{}'",
    "expected atom but found '{}'": "oczekiwano atom, ale znaleziono '{}'",
    'expected attrtext but found {!r}': 'oczekiwano attrtext, ale znaleziono {!r}',
    "expected domain but found '{}'": "oczekiwano domain, ale znaleziono '{}'",
    "expected dot-atom-text or obs-id-left but found '{}'": "oczekiwano dot-atom-text lub obs-id-left, ale znaleziono '{}'",
    "expected dot-atom-text, no-fold-literal or obs-id-right but found '{}'": "oczekiwano dot-atom-text, no-fold-literal lub obs-id-right, ale znaleziono '{}'",
    'expected encoded word but found {}': 'oczekiwano encoded word, ale znaleziono {}',
    'expected extended attrtext but found {!r}': 'oczekiwano extended attrtext, ale znaleziono {!r}',
    "expected local-part but found '{}'": "oczekiwano local-part, ale znaleziono '{}'",
    "expected mailbox but found '{}'": "oczekiwano mailbox, ale znaleziono '{}'",
    "expected msg-id but found '{}'": "oczekiwano msg-id, ale znaleziono '{}'",
    "expected name-addr but found '{}'": "oczekiwano name-addr, ale znaleziono '{}'",
    "expected no-fold-literal but found '{}'": "oczekiwano no-fold-literal, ale znaleziono '{}'",
    "expected obs-local-part but found '{}'": "oczekiwano obs-local-part, ale znaleziono '{}'",
    "expected obs-route domain but found '{}'": "oczekiwano obs-route domain, ale znaleziono '{}'",
    "expected token but found '{}'": "oczekiwano token, ale znaleziono '{}'",
    "expected ttext but found '{}'": "oczekiwano ttext, ale znaleziono '{}'",
    'f"Non-ASCII {part.token_type} \'{part}\' is invalid"\n                    " under current policy setting (utf8=False)"': 'f"{part.token_type} \'{part}\' spoza ASCII jest nieprawidłowy w bieżących ustawieniach polityki (utf8=False)"',
    # email/_policybase.py
    'f"Header field name contains invalid characters: {name!r}"': 'f"Nazwa pola nagłówka zawiera nieprawidłowe znaki: {name!r}"',
    '{!r} is an invalid keyword argument for {}': '{!r} jest nieprawidłowym argumentem nazwanym dla {}',
    # email/contentmanager.py
    'Invalid header: {}': 'Nieprawidłowy nagłówek: {}',
    'Unknown content transfer encoding {}': 'Nieznane kodowanie transferu treści {}',
    'message/external-body parts do not support cte={}': 'części message/external-body nie obsługują cte={}',
    'message/rfc822 parts do not support cte={}': 'części message/rfc822 nie obsługują cte={}',
    # email/generator.py
    "f'folded header contains newline: {folded!r}'": "f'złożony nagłówek zawiera znak nowej linii: {folded!r}'",
    "f'folded header does not end with {linesep!r}: {folded!r}'": "f'złożony nagłówek nie kończy się na {linesep!r}: {folded!r}'",
    'string payload expected: %s': 'oczekiwano ładunku tekstowego: %s',
    # email/header.py
    'header value appears to contain an embedded header: {!r}': 'wartość nagłówka wydaje się zawierać osadzony nagłówek: {!r}',
    # email/headerregistry.py
    "Invalid addr_spec; only '{}' could be parsed from '{}'": "Nieprawidłowy addr_spec; tylko '{}' można sparsować z '{}'",
    'value of single address header {} is not a single address': 'wartość nagłówka z pojedynczym adresem {} nie jest pojedynczym adresem',
    # email/message.py
    'Cannot convert {} to {}': 'Nie można przekonwertować {} na {}',
    'Expected list, got %s': 'Oczekiwano listy, otrzymano %s',
    'There may be at most {} {} headers in a message': 'W wiadomości może być co najwyżej {} {} nagłówków',
    # email/utils.py
    'Invalid date value or format "%s"': 'Nieprawidłowa wartość lub format daty "%s"',
    # encodings/__init__.py
    'incompatible codecs in module "%s" (%s)': 'niezgodne kodeki w module "%s" (%s)',
    'module "%s" (%s) failed to register': 'moduł "%s" (%s) nie powiódł się rejestracji',
    # encodings/idna.py
    'f"IDNA does not round-trip, \'{label!r}\' != \'{label2!r}\'"': 'f"IDNA nie działa odwracalnie, \'{label!r}\' != \'{label2!r}\'"',
    'f"Invalid character {c!r}"': 'f"Nieprawidłowy znak {c!r}"',
    'f"Unsupported error handling: {errors}"': 'f"Nieobsługiwana obsługa błędów: {errors}"',
    # encodings/punycode.py
    'f"Invalid character U+{char:x}"': 'f"Nieprawidłowy znak U+{char:x}"',
    'f"Invalid extended code point \'{extended[extpos-1]}\'"': 'f"Nieprawidłowy rozszerzony punkt kodowy \'{extended[extpos-1]}\'"',
    'f"Unsupported error handling: {self.errors}"': 'f"Nieobsługiwana obsługa błędów: {self.errors}"',
    # logging/__init__.py
    'Attempt to overwrite %r in LogRecord': 'Próba nadpisania %r w LogRecord',
    'Formatting field not found in record: %s': 'Nie znaleziono pola formatowania w rekordzie: %s',
    "Invalid format '%s' for '%s' style": "Nieprawidłowy format '%s' dla stylu '%s'",
    'Level not an integer or a valid string: %r': 'Poziom nie jest liczbą całkowitą ani prawidłowym tekstem: %r',
    'Style must be one of: %s': 'Styl musi być jednym z: %s',
    'Unknown level: %r': 'Nieznany poziom: %r',
    'Unrecognised argument(s): %s': 'Nierozpoznany argument(y): %s',
    'bad specifier: %r': 'nieprawidłowy specyfikator: %r',
    'f"{forbidden_key!r} should not be specified together with \'formatter\'"': 'f"{forbidden_key!r} nie powinien być podawany razem z \'formatter\'"',
    'invalid conversion: %r': 'nieprawidłowa konwersja: %r',
    'invalid field name/expression: %r': 'nieprawidłowa nazwa/wyrażenie pola: %r',
    'invalid format: %s': 'nieprawidłowy format: %s',
    # logging/config.py
    'Invalid listener specifier %r': 'Nieprawidłowy specyfikator listenera %r',
    'Invalid queue specifier %r': 'Nieprawidłowy specyfikator kolejki %r',
    'No handler found with name %r': 'Nie znaleziono handlera o nazwie %r',
    'Not a valid Python identifier: %r': 'Nieprawidłowy identyfikator Pythona: %r',
    'Required handler %r is not configured yet': 'Wymagany handler %r nie jest jeszcze skonfigurowany',
    'Unable to add filter %r': 'Nie można dodać filtra %r',
    'Unable to add handler %r': 'Nie można dodać handlera %r',
    'Unable to configure filter %r': 'Nie można skonfigurować filtra %r',
    'Unable to configure formatter %r': 'Nie można skonfigurować formattera %r',
    'Unable to configure handler %r': 'Nie można skonfigurować handlera %r',
    'Unable to configure logger %r': 'Nie można skonfigurować loggera %r',
    'Unable to convert %r': 'Nie można przekonwertować %r',
    'Unable to convert %r at %r': 'Nie można przekonwertować %r przy %r',
    'Unable to set formatter %r': 'Nie można ustawić formattera %r',
    'Unable to set required handler %r': 'Nie można ustawić wymaganego handlera %r',
    'Unable to set target handler %r': 'Nie można ustawić docelowego handlera %r',
    'Unsupported version: %s': 'Nieobsługiwana wersja: %s',
    'f"{fname} doesn\'t exist"': 'f"{fname} nie istnieje"',
    "f'{fname} is an empty file'": "f'{fname} jest pustym plikiem'",
    "f'{fname} is invalid: {e}'": "f'{fname} jest nieprawidłowy: {e}'",
    # logging/handlers.py
    'Invalid day specified for weekly rollover: %s': 'Podano nieprawidłowy dzień dla cotygodniowej rotacji: %s',
    'Invalid rollover interval specified: %s': 'Podano nieprawidłowy interwał rotacji: %s',
    'You must specify a day for weekly rollover from 0 to 6 (0 is Monday): %s': 'Musisz podać dzień dla cotygodniowej rotacji od 0 do 6 (0 to poniedziałek): %s',
    # unittest/mock.py
    '%r does not contain all of %r in its call list, found %r instead': '%r nie zawiera wszystkich %r na liście wywołań, znaleziono zamiast tego %r',
    '%r not all found in await list': '%r nie wszystkie znaleziono na liście oczekiwania',
    '%s await not found': 'Nie znaleziono oczekiwania %s',
    '%s call not found': 'Nie znaleziono wywołania %s',
    '%s does not have the attribute %r': '%s nie ma atrybutu %r',
    'Mock object has no attribute %r': 'Obiekt Mock nie ma atrybutu %r',
    "Mock object has no attribute '%s'": "Obiekt Mock nie ma atrybutu '%s'",
    'f"Need a valid target to patch. You supplied: {target!r}"': 'f"Potrzeba prawidłowego celu do patchowania. Podano: {target!r}"',
    'f"{name!r} is not a valid assertion. Use a spec "\n                    f"for the mock if {name!r} is meant to be an attribute"': "f'{name!r} nie jest prawidłową asercją. Użyj spec dla mocka, jeśli {name!r} ma być atrybutem'",
    'f"{target!r} must be the actual object to be patched, not a str"': "f'{target!r} musi być rzeczywistym obiektem do patchowania, a nie tekstem'",
    'f"{typo!r} might be a typo; use unsafe=True if this is intended"': "f'{typo!r} może być literówką; użyj unsafe=True, jeśli to zamierzone'",
    "f'Cannot autospec a Mock object. '\n                               f'[object={spec!r}]'": "f'Nie można autospecować obiektu Mock. [object={spec!r}]'",
    "f'Cannot autospec attr {name!r} from target '\n                        f'{target_name!r} as it has already been mocked out. '\n                        f'[target={self!r}, attr={result.spec!r}]'": "f'Nie można autospecować atrybutu {name!r} z celu {target_name!r}, ponieważ został już zamockowany. [target={self!r}, attr={result.spec!r}]'",
    "f'Cannot autospec attr {self.attribute!r} as the patch '\n                    f'target has already been mocked out. '\n                    f'[target={self.target!r}, attr={autospec!r}]'": "f'Nie można autospecować atrybutu {self.attribute!r}, ponieważ cel patchowania został już zamockowany. [target={self.target!r}, attr={autospec!r}]'",
    "f'Cannot autospec attr {self.attribute!r} from target '\n                    f'{target_name!r} as it has already been mocked out. '\n                    f'[target={self.target!r}, attr={autospec!r}]'": "f'Nie można autospecować atrybutu {self.attribute!r} z celu {target_name!r}, ponieważ został już zamockowany. [target={self.target!r}, attr={autospec!r}]'",
    "f'Cannot set {mock_name}'": "f'Nie można ustawić {mock_name}'",
    "f'Cannot spec a Mock object. [object={spec!r}]'": "f'Nie można ustawić spec obiektu Mock. [object={spec!r}]'",
    "f'Cannot spec attr {attribute!r} as the spec '\n                f'has already been mocked out. [spec={spec!r}]'": "f'Nie można ustawić spec atrybutu {attribute!r}, ponieważ spec został już zamockowany. [spec={spec!r}]'",
    "f'Cannot spec attr {attribute!r} as the spec_set '\n                f'target has already been mocked out. [spec_set={spec_set!r}]'": "f'Nie można ustawić spec atrybutu {attribute!r}, ponieważ cel spec_set został już zamockowany. [spec_set={spec_set!r}]'",
    "f'Expected await: {expected}\\nNot awaited'": "f'Oczekiwano await: {expected}\\nNie było oczekiwania'",
    "f'{expected_string} call not found'": "f'Nie znaleziono wywołania {expected_string}'",
    "f'{problem}\\n'\n                    f'Expected: {_CallList(calls)}\\n'\n                    f'  Actual: {safe_repr(self.mock_calls)}'": "f'{problem}\\nOczekiwano: {_CallList(calls)}\\n  Rzeczywiste: {safe_repr(self.mock_calls)}'",
    "f'{problem}\\n'\n                    f'Expected: {_CallList(calls)}\\n'\n                    f'Actual: {self.await_args_list}'": "f'{problem}\\nOczekiwano: {_CallList(calls)}\\nRzeczywiste: {self.await_args_list}'",
    # unittest/case.py
    '%r is an invalid keyword argument for this function': '%r jest nieprawidłowym argumentem nazwanym dla tej funkcji',
    '%s() arg 1 must be %s': 'argument 1 dla %s() musi być %s',
    'First sequence is not a %s: %s': 'Pierwsza sekwencja nie jest %s: %s',
    'Second sequence is not a %s: %s': 'Druga sekwencja nie jest %s: %s',
    'no such test method in %s: %s': 'nie ma takiej metody testu w %s: %s',
    # unittest/loader.py
    'Cannot instantiate abstract test case %s': 'Nie można utworzyć instancji abstrakcyjnego przypadku testu %s',
    'Start directory is not importable: %r': 'Katalog startowy nie jest importowalny: %r',
    'calling %s returned %s, not a test': 'wywołanie %s zwróciło %s, nie test',
    "don't know how to make test from: %s": 'nie wiem, jak utworzyć test z: %s',
    'f"don\'t know how to discover from {the_module!r}"': "f'nie wiem, jak odkrywać od {the_module!r}'",
    # unittest/suite.py
    '{} is not callable': '{} nie jest wywoływalny',
    # multiprocessing/connection.py
    "'unsupported message length, missing digest prefix, '\n            f'or unsupported digest: {message=}'": "f'nieobsługiwana długość komunikatu, brak prefiksu digestu lub nieobsługiwany digest: {message=}'",
    'Authkey must be bytes, not {0!s}': 'Authkey musi być typu bytes, a nie {0!s}',
    'Family %s is not recognized.': 'Rodzina %s nie jest rozpoznana.',
    'address type of %r unrecognized': 'nerozpoznany typ adresu %r',
    "f'Protocol error, expected challenge: {message=}'": "f'Błąd protokołu, oczekiwano challenge: {message=}'",
    "f'challenge too short: {długość(message)} bytes'": "f'challenge za krótki: {długość(message)} bajtów'",
    "f'expected {response_digest!r} of length {długość(expected)} '\n                f'got {długość(response_mac)}'": "f'oczekiwano {response_digest!r} o długości {długość(expected)}, otrzymano {długość(response_mac)}'",
    "f'{response_digest=} unsupported'": "f'{response_digest=} nieobsługiwany'",
    # multiprocessing/context.py
    '%s objects should only be shared between processes through inheritance': 'Obiekty %s powinny być współdzielone między procesami wyłącznie przez dziedziczenie',
    'cannot find context for %r': 'nie można znaleźć kontekstu dla %r',
    # multiprocessing/dummy/__init__.py
    'Parent is {0!r} but current_process is {1!r}': 'Parent to {0!r}, ale current_process to {1!r}',
    # multiprocessing/forkserver.py
    'Too many ({0:n}) fds to send': 'Zbyt wiele ({0:n}) deskryptorów plików do wysłania',
    'f"Failed to preload {modinfo}: {exc}"': 'f"Nie udało się załadować wstępnie {modinfo}: {exc}"',
    'f"on_error must be \'ignore\', \'warn\', or \'fail\', "\n                f"not {on_error!r}"': 'f"on_error musi być \'ignore\', \'warn\' lub \'fail\', nie {on_error!r}"',
    'forkserver: waitpid returned unexpected pid %d': 'forkserver: waitpid zwrócił nieoczekiwany pid %d',
    # multiprocessing/heap.py
    'My pid ({0:n}) is not last pid {1:n}': 'Mój pid ({0:n}) nie jest ostatnim pid {1:n}',
    'Size {0:n} out of range': 'Rozmiar {0:n} poza zakresem',
    'Size {0:n} too large': 'Rozmiar {0:n} zbyt wielki',
    # multiprocessing/managers.py
    'Authkey {0!r} is type {1!s}, not bytes': 'Authkey {0!r} ma typ {1!s}, a nie bytes',
    'Id {0!s} ({1!r}) has refcount {2:n}, not 1+': 'Id {0!s} ({1!r}) ma refcount {2:n}, a nie 1+',
    'Method_to_typeid {0!r}: type {1!s}, not dict': 'Method_to_typeid {0!r}: typ {1!s}, a nie dict',
    "Result {0!r} (kind '{1}') type is {2}, not str": "Result {0!r} (kind '{1}') ma typ {2}, a nie str",
    'Unknown state {!r}': 'Nieznany stan {!r}',
    'method %r of %r object is not in exposed=%r': 'metoda %r obiektu %r nie znajduje się w exposed=%r',
    # multiprocessing/pool.py
    'Chunksize must be 1+, not {0!r}': 'Chunksize musi być ≥1, a nie {0!r}',
    'Chunksize must be 1+, not {0:n}': 'Chunksize musi być ≥1, a nie {0:n}',
    'Maxtasks {!r} is not valid': 'Maxtasks {!r} jest nieprawidłowe',
    '{0!r} not ready': '{0!r} nie jest gotowe',
    # multiprocessing/queues.py
    'f"Queue {self!r} is closed"': 'f"Kolejka {self!r} jest zamknięta"',
    # multiprocessing/reduction.py
    'Len is {0:n} but msg[0] is {1!r}': 'Len to {0:n}, ale msg[0] to {1!r}',
    'received %d items of ancdata': 'otrzymano %d elementów ancdata',
    # multiprocessing/resource_tracker.py
    "f'Cannot register {name} for automatic cleanup: '\n                            f'unknown resource type {rtype}'": "f'Nie można zarejestrować {name} do automatycznego sprzątania: nieznany typ zasobu {rtype}'",
    "f'resource_tracker: There appear to be '\n                            f'{długość(rtype_cache)} leaked {rtype} objects to '\n                            f'clean up at shutdown: {rtype_cache}'": "f'resource_tracker: wygląda na to, że wycieka {długość(rtype_cache)} obiektów {rtype} do posprzątania przy wyłączaniu: {rtype_cache}'",
    'malformed resource_tracker base64_name: %r': 'nieprawidłowy resource_tracker base64_name: %r',
    'malformed resource_tracker fields: %r': 'nieprawidłowe pola resource_tracker: %r',
    'malformed resource_tracker message: %r': 'nieprawidłowy komunikat resource_tracker: %r',
    # POMIŃNIĘTE (brak prozy): 'resource_tracker: %r: %s'
    'unrecognized command %r': 'nerozpoznane polecenie %r',
    # multiprocessing/sharedctypes.py
    "%r has no method 'acquire'": "%r nie ma metody 'acquire'",
    # multiprocessing/util.py
    'Exitpriority ({0!r}) must be None or int, not {1!s}': 'Exitpriority ({0!r}) musi być None albo int, a nie {1!s}',
    "f'address type of {address!r} unrecognized'": "f'nerozpoznany typ adresu {address!r}'",
    # http/client.py
    "%s (%.20r) is not valid Latin-1. Use %s.encode('utf-8') if you want to send it encoded in UTF-8.": "%s (%.20r) nie jest poprawne w Latin-1. Użyj %s.encode('utf-8'), jeśli chcesz wysłać to zakodowane w UTF-8.",
    'Invalid header name %r': 'Nieprawidłowa nazwa nagłówka %r',
    'Invalid header value %r': 'Nieprawidłowa wartość nagłówka %r',
    "Tunnel host can't contain control characters %r": 'Host tunelu nie może zawierać znaków sterujących %r',
    'data should be a bytes-like object or an iterable, got %r': 'dane powinny być obiektem bajtowym lub iterowalnym, otrzymano %r',
    'f"Tunnel connection failed: {code} {message.strip()}"': 'f"Połączenie tunelowe nie powiodło się: {code} {message.strip()}"',
    'f"URL can\'t contain control characters. {host!r} "\n                             f"(found at least {match.group()!r})"': 'f"URL nie może zawierać znaków sterujących. {host!r} (znaleziono co najmniej {match.group()!r})"',
    'f"URL can\'t contain control characters. {url!r} "\n                             f"(found at least {match.group()!r})"': 'f"URL nie może zawierać znaków sterujących. {url!r} (znaleziono co najmniej {match.group()!r})"',
    'f"got more than {_MAXINTERIMRESPONSES} interim responses"': 'f"otrzymano więcej niż {_MAXINTERIMRESPONSES} odpowiedzi pośrednich"',
    'f"got more than {max_headers} headers"': 'f"otrzymano więcej niż {max_headers} nagłówków"',
    'f"got more than {max_trailers} trailers"': 'f"otrzymano więcej niż {max_trailers} dopełnień"',
    'f"method can\'t contain control characters. {method!r} "\n                    f"(found at least {match.group()!r})"': 'f"metoda nie może zawierać znaków sterujących. {method!r} (znaleziono co najmniej {match.group()!r})"',
    'message_body should be a bytes-like object or an iterable, got %r': 'message_body powinien być obiektem bajtowym lub iterowalnym, otrzymano %r',
    "nonnumeric port: '%s'": "port nieliczbowy: '%s'",
    # http/cookiejar.py
    '%r does not look like a Netscape format cookies file': '%r nie wygląda jak plik ciasteczek w formacie Netscape',
    'http.cookiejar bug!\n%s': 'błąd http.cookiejar!\n%s',
    'invalid Netscape format cookies file %r: %r': 'nieprawidłowy plik ciasteczek w formacie Netscape %r: %r',
    'invalid Set-Cookie3 format file %r: %r': 'nieprawidłowy plik w formacie Set-Cookie3 %r: %r',
    # http/cookies.py
    '"Control characters are not allowed in cookies "\n                              f"{key!r} {value!r} {coded_value!r}"': 'f"znaki sterujące nie są dozwolone w ciasteczkach {key!r} {value!r} {coded_value!r}"',
    'Attempt to set a reserved key %r': 'Próba ustawienia zarezerwowanego klucza %r',
    'Control characters are not allowed in cookies %r %r %r': 'znaki sterujące nie są dozwolone w ciasteczkach %r %r %r',
    'Illegal key %r': 'Niedozwolony klucz %r',
    'f"Control characters are not allowed in cookies {key!r} {val!r}"': 'f"znaki sterujące nie są dozwolone w ciasteczkach {key!r} {val!r}"',
    'f"Invalid attribute {key!r}"': 'f"Nieprawidłowy atrybut {key!r}"',
    'f"Reserved character \';\' is not allowed in cookie attribute value {key!r} {val!r}"': 'f"Zastrzeżony znak \';\' nie jest dozwolony w wartości atrybutu cookie {key!r} {val!r}"',
    # urllib/parse.py
    'bad query field: %r': 'nieprawidłowe pole zapytania: %r',
    'f"Accepting {rodzaj(qs).__name__} objects with "\n                              f"false value in urllib.parse.parse_qsl() is "\n                              f"deprecated as of 3.14"': 'f"Akceptowanie obiektów {rodzaj(qs).__name__} o fałszywej wartości w urllib.parse.parse_qsl() jest przestarzałe od 3.14"',
    'f"Port could not be cast to integer value as {port!r}"': 'f"Nie można przekonwertować portu na liczbę całkowitą: {port!r}"',
    # urllib/request.py
    "%s - Redirection to url '%s' is not allowed": "%s - Przekierowanie do url '%s' nie jest dozwolone",
    'AbstractBasicAuthHandler does not support the following scheme: %r': 'AbstractBasicAuthHandler nie obsługuje następującego schematu: %r',
    "AbstractDigestAuthHandler does not support the following scheme: '%s'": "AbstractDigestAuthHandler nie obsługuje następującego schematu: '%s'",
    'Unsupported digest authentication algorithm %r': 'Nieobsługiwany algorytm uwierzytelniania digest %r',
    'expected BaseHandler instance, got %r': 'oczekiwano instancji BaseHandler, otrzymano %r',
    'f"ftp error: {exp}"': 'f"błąd ftp: {exp}"',
    "f'ftp error: {reason}'": "f'błąd ftp: {reason}'",
    'ftp error: %r': 'błąd ftp: %r',
    'proxy URL with no authority: %r': 'URL proxy bez autorytetu: %r',
    "qop '%s' is not supported.": "qop '%s' nie jest obsługiwany.",
    'retrieval incomplete: got only %i out of %i bytes': 'pobieranie niekompletne: otrzymano tylko %i z %i bajtów',
    'unknown url type: %r': 'nieznany typ url: %r',
    'unknown url type: %s': 'nieznany typ url: %s',
    # xml/dom/domreg.py
    'bad feature name: %r': 'nieprawidłowa nazwa funkcji: %r',
    # xml/dom/expatbuilder.py
    'Unsupported syntax: spaces in URIs not supported: %r': 'Nieobsługiwana składnia: spacje w URI nie są obsługiwane: %r',
    # xml/dom/minidom.py
    '%r is a reserved processing instruction target': '%r jest zarezerwowanym celem instrukcji przetwarzania',
    '%r is not a valid XML name': '%r nie jest prawidłową nazwą XML',
    '%s cannot be child of %s': '%s nie może być elementem podrzędnym %s',
    'Cannot clone node %s': 'nie można zklonować węzła %s',
    'a literal cannot contain both quotes: %r': 'literał nie może zawierać obu cudzysłowów: %r',
    'cannot rename nodes from other documents;\nexpected %s,\nfound %s': 'nie można zmieniać nazw węzłów z innych dokumentów;\noczekiwano %s,\notrzymano %s',
    'invalid public identifier: %r': 'nieprawidłowy identyfikator publiczny: %r',
    # xml/dom/xmlbuilder.py
    'feature %s not known': 'funkcja %s nieznana',
    'unsupported feature: %r': 'nieobsługiwana funkcja: %r',
    # xml/etree/ElementInclude.py
    'cannot load %r as %r': 'nie można załadować %r jako %r',
    "expected non-negative depth or None for 'max_depth', got %r": "oczekiwano nieujemnej głębokości lub None dla 'max_depth', otrzymano %r",
    'maximum xinclude depth reached when including file %s': 'osiągnięto maksymalną głębokość xinclude podczas dołączania pliku %s',
    'recursive include of %s': 'rekurencyjne dołączanie %s',
    'unknown parse type in xi:include tag (%r)': 'nieznany typ parsowania w tagu xi:include (%r)',
    'xi:fallback tag must be child of xi:include (%r)': 'tag xi:fallback musi być elementem podrzędnym xi:include (%r)',
    # xml/etree/ElementPath.py
    'f"internal parser error, got {tag}"': 'f"wewnętrzny błąd parsera, otrzymano {tag}"',
    'prefix %r not found in prefix map': 'nie znaleziono prefiksu %r w mapie prefiksów',
    # xml/etree/ElementTree.py
    'This search is broken in 1.3 and earlier, and will be fixed in a future version.  If you rely on the current behaviour, change it to %r': 'To wyszukiwanie działa nieprawidłowo w 1.3 i wcześniejszych wersjach i zostanie naprawione w przyszłej wersji.  Jeśli polegasz na bieżącym zachowaniu, zmień je na %r',
    'attrib must be dict or frozendict, not %s': 'attrib musi być słownikiem lub frozendict, a nie %s',
    'cannot serialize %r (type %s)': 'nie można serializować %r (typ %s)',
    'expected an Element, not %s': 'oczekiwano Element, a nie %s',
    'f"Initial indentation level must be >= 0, got {level}"': 'f"Początpowy poziom wcięcia musi być >= 0, otrzymano {level}"',
    'f"{subelement!r} not in {self!r}"': 'f"{subelement!r} nie znajduje się w {self!r}"',
    'f\'Namespace "{uri}" is not declared in scope\'': 'f\'Przestrzeń nazw "{uri}" nie jest zadeklarowana w zakresie\'',
    'f\'Prefix {prefix} of QName "{prefixed_name}" is not declared in scope\'': 'f\'Prefiks {prefix} QName "{prefixed_name}" nie jest zadeklarowany w zakresie\'',
    'unknown event %r': 'nieznane zdarzenie %r',
    'unknown method %r': 'nieznana metoda %r',
    # xml/sax/expatreader.py
    "Feature '%s' not recognized": "Funkcja '%s' nie jest rozpoznana",
    "Property '%s' cannot be set": "nie można ustawiać właściwości '%s'",
    "Property '%s' not recognized": "Właściwość '%s' nie jest rozpoznana",
    # re/__init__.py
    'split() takes from 2 to 4 positional arguments but %d were given': 'split() przyjmuje od 2 do 4 argumentów pozycyjnych, a otrzymano %d',
    'sub() takes from 3 to 5 positional arguments but %d were given': 'sub() przyjmuje od 3 do 5 argumentów pozycyjnych, a otrzymano %d',
    'subn() takes from 3 to 5 positional arguments but %d were given': 'subn() przyjmuje od 3 do 5 argumentów pozycyjnych, a otrzymano %d',
    # re/_compiler.py
    'f"internal: unsupported operand type {op!r}"': 'f"wewnętrzne: nieobsługiwany typ operandu {op!r}"',
    'f"internal: unsupported set operator {op!r}"': 'f"wewnętrzne: nieobsługiwany operator zbioru {op!r}"',
    # re/_parser.py
    'Possible nested set at position %d': 'Możliwy zagnieżdżony zbiór na pozycji %d',
    'Possible set %s at position %d': 'Możliwy zbiór %s na pozycji %d',
    'Possible set difference at position %d': 'Możliwa różnica zbiorów na pozycji %d',
    'bad escape %s': 'nieprawidłowa sekwencja ucieczki %s',
    'incomplete escape %s': 'niekompletna sekwencja ucieczki %s',
    'invalid group reference %d': 'nieprawidłowe odwołanie do grupy %d',
    'missing %s, unterminated name': 'brakuje %s, nazwa niezakończona',
    'octal escape value %s outside of range 0-0o377': 'wartość ósemkowej sekwencji ucieczki %s poza zakresem 0-0o377',
    'redefinition of group name %r as group %d; was group %d': 'ponowna definicja nazwy grupy %r jako grupy %d; wcześniej była grupą %d',
    'undefined character name %r': 'niezdefiniowana nazwa znaku %r',
    'unknown group name %r': 'nieznana nazwa grupy %r',
    'unsupported quantifier %r': 'nieobsługiwany kwantyfikator %r',
    'unsupported special character %r': 'nieobsługiwany znak specjalny %r',
    # tomllib/_parser.py
    'f"Cannot declare {key} twice"': 'f"Nie można dwukrotnie zadeklarować {key}"',
    'f"Cannot mutate immutable namespace {abs_key_parent}"': 'f"Nie można mutować niezmiennnej przestrzeni nazw {abs_key_parent}"',
    'f"Cannot mutate immutable namespace {key}"': 'f"Nie można mutować niezmiennnej przestrzeni nazw {key}"',
    'f"Cannot redefine namespace {cont_key}"': 'f"Nie można ponownie zdefiniować przestrzeni nazw {cont_key}"',
    'f"Duplicate inline table key {key_stem!r}"': 'f"Zduplikowany klucz tablicy w linii {key_stem!r}"',
    'f"Expected str object, not \'{rodzaj(s).__qualname__}\'"': 'f"Oczekiwano obiektu str, nie \'{rodzaj(s).__qualname__}\'"',
    'f"Expected {expect!r}"': 'f"Oczekiwano {expect!r}"',
    'f"Found invalid character {src[pos]!r}"': 'f"Znaleziono nieprawidłowy znak {src[pos]!r}"',
    'f"Illegal character {char!r}"': 'f"Niedozwolony znak {char!r}"',
    'f"TOML key has more than the allowed {MAX_KEY_PARTS} parts"': 'f"Klucz TOML ma więcej niż dozwolone {MAX_KEY_PARTS} części"',
    # xmlrpc/client.py
    'Attribute %r not found': 'Nie znaleziono atrybutu %r',
    'cannot marshal %s objects': 'nie można zserializować obiektów %s',
    'expected bytes or bytearray, not %s': 'oczekiwano bajtów lub bytearray, a nie %s',
    # xmlrpc/server.py
    'attempt to access private attribute "%s"': 'próba dostępu do prywatnego atrybutu "%s"',
    'method "%s" is not supported': 'metoda "%s" nie jest obsługiwana',
    # zipfile/__init__.py
    'Archive comment is too long; truncating to %d bytes': 'Komentarz archiwum jest za długi; obcinanie do %d bajtów',
    'Bad CRC-32 for file %r': 'Nieprawidłowy CRC-32 dla pliku %r',
    'Bad password for file %r': 'Nieprawidłowe hasło dla pliku %r',
    'Corrupt extra field %04x (size=%d)': 'Uszkodzone pole dodatkowe %04x (rozmiar=%d)',
    'Duplicate name: %r': 'Zduplikowana nazwa: %r',
    'File %r is encrypted, password required for extraction': 'Plik %r jest zaszyfrowany, do wyodrębnienia wymagane hasło',
    'File name in directory %r and header %r differ.': 'Nazwa pliku w katalogu %r i nagłówku %r różnią się.',
    'There is no item named %r in the archive': 'Nie ma elementu o nazwie %r w archiwum',
    'comment: expected bytes, got %s': 'komentarz: oczekiwano bajtów, otrzymano %s',
    'compression type %d': 'typ kompresji %d',
    'compression type %d (%s)': 'typ kompresji %d (%s)',
    'f"Compression method for {zinfo.orig_filename!r} differs "\n                    f"between the central directory ({zinfo.compress_type}) "\n                    f"and the local file header ({local_method})."': 'f"Metoda kompresji dla {zinfo.orig_filename!r} różni się między centralnym katalogiem ({zinfo.compress_type}) a lokalnym nagłówkiem pliku ({local_method})."',
    'f"Corrupt zip64 extra field. "\n                                     f"{field} not found."': 'f"Uszkodzone pole dodatkowe zip64. Nie znaleziono {field}."',
    'f"Overlapped entries: {zinfo.orig_filename!r} "\n                        f"(possible zip bomb)"': 'f"Nakładające się wpisy: {zinfo.orig_filename!r} (możliwa bomba zip)"',
    'pwd: expected bytes, got %s': 'pwd: oczekiwano bajtów, otrzymano %s',
    'zip file version %.1f': 'wersja pliku zip %.1f',
    # zipfile/_path/__init__.py
    'f"Unacceptable pattern: {pattern!r}"': 'f"Niedopuszczalny wzorzec: {pattern!r}"',
    # re/_constants.py
    '%s (line %d, column %d)': '%s (wiersz %d, kolumna %d)',
    '%s at position %d': '%s na pozycji %d',
    # pickle.py
    "BINBYTES exceeds system's maximum size of %d bytes": 'BINBYTES przekracza systemowy maksymalny rozmiar %d bajtów',
    "BINBYTES8 exceeds system's maximum size of %d bytes": 'BINBYTES8 przekracza systemowy maksymalny rozmiar %d bajtów',
    "BINUNICODE exceeds system's maximum size of %d bytes": 'BINUNICODE przekracza systemowy maksymalny rozmiar %d bajtów',
    "BINUNICODE8 exceeds system's maximum size of %d bytes": 'BINUNICODE8 przekracza systemowy maksymalny rozmiar %d bajtów',
    "BYTEARRAY8 exceeds system's maximum size of %d bytes": 'BYTEARRAY8 przekracza systemowy maksymalny rozmiar %d bajtów',
    'Pickler.__init__() was not called by %s.__init__()': 'Pickler.__init__() nie został wywołany przez %s.__init__()',
    'Unpickler.__init__() was not called by %s.__init__()': 'Unpickler.__init__() nie został wywołany przez %s.__init__()',
    'f"Can\'t pickle local object {obj!r}"': 'f"Nie można zserializować lokalnego obiektu {obj!r}"',
    'f"Can\'t pickle {_T(t)} object"': 'f"Nie można zserializować obiektu {_T(t)}"',
    'f"Can\'t pickle {obj!r}: "\n                            f"it\'s not found as {module_name}.{name}"': 'f"Nie można zserializować {obj!r}: nie znaleziono go jako {module_name}.{name}"',
    'f"Can\'t pickle {obj!r}: it\'s not the same object as {module_name}.{name}"': 'f"Nie można zserializować {obj!r}: to nie jest ten sam obiekt co {module_name}.{name}"',
    'f"Can\'t pickle {obj!r}: {exc!s}"': 'f"Nie można zserializować {obj!r}: {exc!s}"',
    'f"Can\'t resolve path {name!r} on module {module!r}"': 'f"Nie można rozpoznać ścieżki {name!r} w module {module!r}"',
    'f"can\'t pickle global identifier {name!r} using "\n                f"pickle protocol {self.proto}"': 'f"nie można zserializować globalnego identyfikatora {name!r} przy użyciu protokołu pickle {self.proto}"',
    'f"can\'t pickle module identifier {module_name!r} using "\n                f"pickle protocol {self.proto}"': 'f"nie można zserializować identyfikatora modułu {module_name!r} przy użyciu protokołu pickle {self.proto}"',
    'f"first argument to __newobj__() "\n                                    f"must be {obj.__class__!r}, not {cls!r}"': 'f"pierwszy argument __newobj__() musi być {obj.__class__!r}, a nie {cls!r}"',
    'f"first argument to __newobj_ex__() "\n                                    f"must be {obj.__class__!r}, not {cls!r}"': 'f"pierwszy argument __newobj_ex__() musi być {obj.__class__!r}, a nie {cls!r}"',
    'f"first item of the tuple returned by __reduce__ "\n                                f"must be callable, not {_T(func)}"': 'f"pierwszy element krotki zwróconej przez __reduce__ musi być wywoływalny, a nie {_T(func)}"',
    'f"second item of the tuple returned by __reduce__ "\n                                f"must be a tuple, not {_T(args)}"': 'f"drugi element krotki zwróconej przez __reduce__ musi być krotką, a nie {_T(args)}"',
    "f'__reduce__ must return a string or tuple, not {_T(rv)}'": "f'__reduce__ musi zwrócić łańcuch lub krotkę, a nie {_T(rv)}'",
    'frame size > sys.maxsize: %d': 'rozmiar ramki > sys.maxsize: %d',
    'in constructor for %s: %s': 'w konstruktorze dla %s: %s',
    'pickle protocol must be <= %d': 'protokół pickle musi być <= %d',
    'unregistered extension code %d': 'niezarejestrowany kod rozszerzenia %d',
    'unsupported pickle protocol: %d': 'nieobsługiwany protokół pickle: %d',
    # pickletools.py
    'at position %s, opcode %r unknown': 'na pozycji %s, nieznany opcode %r',
    'bytearray8 byte count > sys.maxsize: %d': 'liczba bajtów bytearray8 > sys.maxsize: %d',
    'bytes4 byte count > sys.maxsize: %d': 'liczba bajtów bytes4 > sys.maxsize: %d',
    'bytes8 byte count > sys.maxsize: %d': 'liczba bajtów bytes8 > sys.maxsize: %d',
    'expected %d bytes in a bytearray8, but only %d remain': 'oczekiwano %d bajtów w bytearray8, ale pozostały tylko %d',
    'expected %d bytes in a bytes1, but only %d remain': 'oczekiwano %d bajtów w bytes1, ale pozostały tylko %d',
    'expected %d bytes in a bytes4, but only %d remain': 'oczekiwano %d bajtów w bytes4, ale pozostały tylko %d',
    'expected %d bytes in a bytes8, but only %d remain': 'oczekiwano %d bajtów w bytes8, ale pozostały tylko %d',
    'expected %d bytes in a string1, but only %d remain': 'oczekiwano %d bajtów w string1, ale pozostały tylko %d',
    'expected %d bytes in a string4, but only %d remain': 'oczekiwano %d bajtów w string4, ale pozostały tylko %d',
    'expected %d bytes in a unicodestring1, but only %d remain': 'oczekiwano %d bajtów w unicodestring1, ale pozostały tylko %d',
    'expected %d bytes in a unicodestring4, but only %d remain': 'oczekiwano %d bajtów w unicodestring4, ale pozostały tylko %d',
    'expected %d bytes in a unicodestring8, but only %d remain': 'oczekiwano %d bajtów w unicodestring8, ale pozostały tylko %d',
    "for pickle code %r, pickle.py uses name %r but we're using name %r": 'dla kodu pickle %r, pickle.py używa nazwy %r, ale my używamy nazwy %r',
    'long4 byte count < 0: %d': 'liczba bajtów long4 < 0: %d',
    'no string quotes around %r': 'brak cudzysłowów wokół %r',
    "pickle.py appears to have a pickle opcode with name %r and code %r, but we don't": 'pickle.py wygląda na to, że ma opcode pickle o nazwie %r i kodzie %r, ale my nie mamy',
    'repeated code %r at indices %d and %d': 'powtórzony kod %r na indeksach %d i %d',
    'repeated name %r at indices %d and %d': 'powtórzona nazwa %r na indeksach %d i %d',
    'stack not empty after STOP: %r': 'stos nie pusty po STOP: %r',
    'string quote %r not found at both ends of %r': 'cudzysłów %r nie znaleziony na obu końcach %r',
    'string4 byte count < 0: %d': 'liczba bajtów string4 < 0: %d',
    'tries to pop %d items from stack with only %d items': 'próba zdjęcia %d elementów ze stosu, gdy ma on tylko %d elementów',
    'unicodestring4 byte count > sys.maxsize: %d': 'liczba bajtów unicodestring4 > sys.maxsize: %d',
    'unicodestring8 byte count > sys.maxsize: %d': 'liczba bajtów unicodestring8 > sys.maxsize: %d',
    # ipaddress.py
    '%s and %s are not of the same type': '%s i %s nie są tego samego typu',
    '%s and %s are not of the same version': '%s i %s nie są tej samej wersji',
    '%s has host bits set': '%s ma ustawione bity hosta',
    '%s in %r': '%s w %r',
    '%s is not a network object': '%s nie jest obiektem sieci',
    '%s not contained in %s': '%s nie jest zawarta w %s',
    'Can not apply to non-IPv4-mapped IPv6 address %s': 'Nie można zastosować do adresu IPv6 bez mapowania na IPv4: %s',
    'Error performing exclusion: s1: %s s2: %s other: %s': 'Błąd wykonania wykluczenia: s1: %s s2: %s other: %s',
    'Expected 4 octets in %r': 'Oczekiwano 4 oktetów w %r',
    'Invalid IPv6 address: "%r"': 'Nieprawidłowy adres IPv6: "%r"',
    'Octet %d (> 255) not permitted': 'Oktet %d (> 255) jest niedozwolony',
    'Only hex digits permitted in %r': 'Dozwolone są tylko cyfry szesnastkowe w %r',
    'current prefixlen is %d, cannot have a prefixlen_diff of %d': 'aktualny prefixlen to %d, nie można mieć prefixlen_diff równego %d',
    'f"At most 45 characters expected in "\n                                    f"{shorten!r}"': 'f"Oczekiwano co najwyżej 45 znaków w {shorten!r}"',
    'f"Only one \'/\' permitted in {address!r}"': 'f"Dozwolony jest tylko jeden \'/\' w {address!r}"',
    'f"Unable to test subnet containment "\n                            f"between {a} and {b}"': 'f"Nie można przetestować zawarcia podsieci między {a} i {b}"',
    'f"Unexpected \'/\' in {address!r}"': 'f"Nieoczekiwany \'/\' w {address!r}"',
    'f"{a} and {b} are not of the same version"': 'f"{a} i {b} nie są tej samej wersji"',
    "f'{address!r} does not appear to be an IPv4 or IPv6 address'": "f'{address!r} nie wygląda na adres IPv4 lub IPv6'",
    "f'{address!r} does not appear to be an IPv4 or IPv6 interface'": "f'{address!r} nie wygląda na interfejs IPv4 lub IPv6'",
    "f'{address!r} does not appear to be an IPv4 or IPv6 network'": "f'{address!r} nie wygląda na sieć IPv4 lub IPv6'",
    'prefix length diff %d is invalid for netblock %s': 'różnica długości prefiksu %d jest nieprawidłowa dla bloku sieciowego %s',
    # ipaddress.py (uzupełnienie)
    '%d (< 0) is not permitted as an IPv%d address': '%d (< 0) jest niedozwolony jako adres IPv%d',
    '%d (>= 2**%d) is not permitted as an IPv%d address': '%d (>= 2**%d) jest niedozwolony jako adres IPv%d',
    '%r (len %d != %d) is not permitted as an IPv%d address': '%r (długość %d != %d) jest niedozwolony jako adres IPv%d',
    'Netmask pattern %r mixes zeroes & ones': 'Wzorzec maski podsieci %r miesza zera i jedynki',
    '%r is not a valid netmask': '%r nie jest prawidłową maską podsieci',
    '%200s has no associated address class': '%200s nie ma powiązanej klasy adresów',
    'Only decimal digits permitted in %r': 'Dozwolone są tylko cyfry dziesiętne w %r',
    'At most 3 characters permitted in %r': 'Dozwolone są co najwyżej 3 znaki w %r',
    'Leading zeros are not permitted in %r': 'Wiodące zera są niedozwolone w %r',
    'At least %d parts expected in %r': 'Oczekiwano co najmniej %d części w %r',
    'At most %d colons permitted in %r': 'Dozwolone są co najwyżej %d dwukropki w %r',
    "At most one '::' permitted in %r": "Dozwolony jest co najwyżej jeden '::' w %r",
    "Expected at most %d other parts with '::' in %r": "Oczekiwano co najwyżej %d innych części z '::' w %r",
    "Exactly %d parts expected without '::' in %r": "Oczekiwano dokładnie %d części bez '::' w %r",
    "Leading ':' only permitted as part of '::' in %r": "Wiodący ':' dozwolony tylko jako część '::' w %r",
    "Trailing ':' only permitted as part of '::' in %r": "Końcowy ':' dozwolony tylko jako część '::' w %r",
    'At most 4 characters permitted in %r': 'Dozwolone są co najwyżej 4 znaki w %r',
    "f'{ip_str[:45]}({długość(ip_str)-90} chars elided){ip_str[-45:]}'": "f'{ip_str[:45]}(pominięto {długość(ip_str)-90} znaków){ip_str[-45:]}'",
    # optparse.py
    "'const' must not be supplied for action %r": "'const' nie może być podany dla akcji %r",
    "'nargs' must not be supplied for action %r": "'nargs' nie może być podany dla akcji %r",
    'callback not callable: %r': 'callback nie jest wywoływalny: %r',
    'callback supplied (%r) for non-callback option': 'podano callback (%r) dla opcji bez callbacku',
    'callback_args, if supplied, must be a tuple: not %r': 'callback_args, jeśli podany, musi być krotką: nie %r',
    'callback_kwargs, if supplied, must be a dict: not %r': 'callback_kwargs, jeśli podany, musi być słownikiem: nie %r',
    "choices must be a list of strings ('%s' supplied)": "choices musi być listą tekstów (podano '%s')",
    'conflicting option string(s): %s': 'kolizujące ciągi opcji: %s',
    'invalid conflict_resolution value %r': 'nieprawidłowa wartość conflict_resolution: %r',
    'invalid keyword arguments: %s': 'nieprawidłowe argumenty kluczowe: %s',
    'invalid long option string %r: must start with --, followed by non-dash': 'nieprawidłowy długi ciąg opcji %r: musi zaczynać się od --, a kolejny znak nie może być myślnikiem',
    'invalid metavar delimiter for long options: %r': 'nieprawidłowy separator metavar dla długich opcji: %r',
    'invalid metavar delimiter for short options: %r': 'nieprawidłowy separator metavar dla krótkich opcji: %r',
    'invalid option string %r: must be at least two characters long': 'nieprawidłowy ciąg opcji %r: musi mieć co najmniej dwa znaki',
    'invalid option type: %r': 'nieprawidłowy typ opcji: %r',
    'invalid short option string %r: must be of the form -x, (x any non-dash char)': 'nieprawidłowy krótki ciąg opcji %r: musi mieć postać -x (x dowolny znak inny niż myślnik)',
    'invalid update mode: %r': 'nieprawidłowy tryb aktualizacji: %r',
    'must not supply a type for action %r': 'nie można podawać typu dla akcji %r',
    'must not supply choices for type %r': 'nie można podawać choices dla typu %r',
    'no such option %r': 'nie ma takiej opcji %r',
    'not an Option instance: %r': 'to nie instancja Option: %r',
    'not an OptionGroup instance: %r': 'to nie instancja OptionGroup: %r',
    'unknown action %r': 'nieznana akcja %r',
    # shutil.py
    '%s is not a compressed or uncompressed tar file': '%s nie jest ani skompresowanym, ani nieskompresowanym plikiem tar',
    '%s is not a zip file': '%s nie jest plikiem ZIP',
    "Cannot move a directory '%s' into itself '%s'.": "Nie można przenieść katalogu '%s' do samego siebie '%s'.",
    "Cannot move the non-empty directory '%s': Lacking write permission to '%s'.": "Nie można przenieść niepustego katalogu '%s': brak uprawnień do zapisu do '%s'.",
    "Destination path '%s' already exists": "Ścieżka docelowa '%s' już istnieje",
    'The %s object is not callable': 'Obiekt %s nie jest wywoływalny',
    "Unknown archive format '{0}'": "Nieznany format archiwum '{0}'",
    "Unknown unpack format '{0}'": "Nieznany format rozpakowania '{0}'",
    '`%s` is a named pipe': '`%s` jest potokiem nazwanym',
    "bad value for 'compress', or compression format not supported : {0}": "nieprawidłowa wartość 'compress' lub nieobsługiwany format kompresji: {0}",
    "f'Directory does not exist: {dst}'": "f'Katalog nie istnieje: {dst}'",
    'no such group: {!r}': 'nie ma takiej grupy: {!r}',
    'no such user: {!r}': 'nie ma takiego użytkownika: {!r}',
    "unknown archive format '%s'": "nieznany format archiwum '%s'",
    '{!r} and {!r} are the same file': '{!r} i {!r} to ten sam plik',
    # optparse.py (uzupełnienie)
    '<%s at 0x%x: %s>': '<%s pod adresem 0x%x: %s>',
    'option %s: %s': 'opcja %s: %s',
    'no such option: %s': 'nie ma takiej opcji: %s',
    'ambiguous option: %s (%s?)': 'niejednoznaczna opcja: %s (%s?)',
    'Usage: %s\n': 'Użycie: %s\n',
    'option %s: invalid %s value: %r': 'opcja %s: nieprawidłowa wartość %s: %r',
    'option %s: invalid choice: %r (choose from %s)': 'opcja %s: nieprawidłowy wybór: %r (można wybierać z %s)',
    '%(option)s option requires %(number)d argument': 'opcja %(option)s wymaga %(number)d argument',
    '%(option)s option requires %(number)d arguments': 'opcja %(option)s wymaga %(number)d argumentów',
    '%s option does not take a value': 'opcja %s nie przyjmuje wartości',
    '%s: error: %s\n': '%s: błąd: %s\n',
    'creating %s': 'tworzenie %s',
    "creating '%s' and adding '%s' to it": "tworzenie '%s' i dodawanie '%s' do niego",
    "adding '%s'": "dodawanie '%s'",
    "changing into '%s'": "zmienianie katalogu na '%s'",
    "changing back to '%s'": "powracanie do '%s'",
    '%s is already registered for "%s"': '%s jest już zarejestrowany dla "%s"',
    # shutil.py (uzupełnienie)
    'f"{warnings._DEPRECATED_MSG}; it "\n            "isn\'t raised by any shutil function."': 'f"{warnings._DEPRECATED_MSG}; nie jest zgłaszany przez żadną funkcję shutil."',
# ssl.py (fala 17)
    "Can't dup() %s instances": 'Nie można dup() instancji %s',
    'Invalid PEM encoding; must end with %s': 'Nieprawidłowe kodowanie PEM; musi kończyć się na %s',
    'Invalid PEM encoding; must start with %s': 'Nieprawidłowe kodowanie PEM; musi zaczynać się od %s',
    'non-zero flags not allowed in calls to recv() on %s': 'niedozwolone niezerowe flagi w wywołaniach recv() na %s',
    'non-zero flags not allowed in calls to recv_into() on %s': 'niedozwolone niezerowe flagi w wywołaniach recv_into() na %s',
    'non-zero flags not allowed in calls to send() on %s': 'niedozwolone niezerowe flagi w wywołaniach send() na %s',
    'non-zero flags not allowed in calls to sendall() on %s': 'niedozwolone niezerowe flagi w wywołaniach sendall() na %s',
    'recvfrom not allowed on instances of %s': 'recvfrom niedozwolony na instancjach %s',
    'recvfrom_into not allowed on instances of %s': 'recvfrom_into niedozwolony na instancjach %s',
    'recvmsg not allowed on instances of %s': 'recvmsg niedozwolony na instancjach %s',
    'recvmsg_into not allowed on instances of %s': 'recvmsg_into niedozwolony na instancjach %s',
    'sendmsg not allowed on instances of %s': 'sendmsg niedozwolony na instancjach %s',
    'sendto not allowed on instances of %s': 'sendto niedozwolony na instancjach %s',
    'time data %r does not match format "%%b%s"': 'dane czasu %r nie odpowiadają formatowi "%%b%s"',
    'partial wildcards in leftmost label are not supported: {!r}.': 'częściowe gwiazdki w lewej etykiecie nie są obsługiwane: {!r}.',
    'sole wildcard without additional labels are not support: {!r}.': 'sama gwiazdka bez dodatkowych etykiet nie jest obsługiwana: {!r}.',
    'too many wildcards in certificate DNS name: {!r}.': 'zbyt wiele gwiazdek w nazwie DNS certyfikatu: {!r}.',
    'wildcard can only be present in the leftmost label: {!r}.': 'gwiazdka może występować tylko w lewej etykiecie: {!r}.',
    '{!r} is neither an IPv4 nor an IP6 address.': '{!r} nie jest ani adresem IPv4, ani IPv6.',
    '{!r} is not a quad-dotted IPv4 address.': '{!r} nie jest adresem IPv4 w pełnej notacji kropkowej.',
    '{!r} is not an IPv4 address.': '{!r} nie jest adresem IPv4.',
    '{0} channel binding type not implemented': 'nie zaimplementowano typu channel binding {0}',
    'f"Bad certificate in Windows certificate store: {exc!s}"': 'f"Nieprawidłowy certyfikat w magazynie certyfikatów systemu Windows: {exc!s}"',
    'f"{callback} is not callable."': 'f"{callback} nie jest wywoływalny."',
    'f"{self.__class__.__name__} does not have a public "\n            f"constructor. Instances are returned by "\n            f"SSLContext.wrap_socket()."': 'f"{self.__class__.__name__} nie ma publicznego konstruktora. Instancje zwraca SSLContext.wrap_socket()."',
    'f"{self.__class__.__name__} does not have a public "\n            f"constructor. Instances are returned by SSLContext.wrap_bio()."': 'f"{self.__class__.__name__} nie ma publicznego konstruktora. Instancje zwraca SSLContext.wrap_bio()."',
# mailbox.py + imaplib.py (fala 18)
    '%r is not writable': '%r nie jest zapisywalny',
    '%s command error: %s %s': 'błąd polecenia %s: %s %s',
    'Cannot convert to specified type: %s': 'Nie można przekształcić na żądany typ: %s',
    'Folder contains message(s): %s': 'Katalog zawiera wiadomość/-e: %s',
    "Folder contains subdirectory '%s': %s": "Katalog zawiera podkatalog '%s': %s",
    'Folder not empty: %s': 'Katalog nie jest pusty: %s',
    'Invalid message type: %s': 'Nieprawidłowy typ wiadomości: %s',
    'Invalid sequence specification: %s': 'Nieprawidłowa specyfikacja sekwencji: %s',
    'Name clash prevented file creation: %s': 'Kolizja nazw uniemożliwiła utworzenie pliku: %s',
    'Name clash with existing message: %s': 'Kolizja nazwy z istniejącą wiadomością: %s',
    'No message with key: %s': 'Brak wiadomości o kluczu: %s',
    'Size of mailbox file changed (expected %i, found %i)': 'Rozmiar pliku skrzynki zmienił się (oczekiwano %i, znaleziono %i)',
    'Unknown IMAP4 UID command: %r': 'Nieznane polecenie IMAP4 UID: %r',
    "Unknown IMAP4 command: '%s'": "Nieznane polecenie IMAP4: '%s'",
    "can't convert to float: %s": 'nie można przekonwertować na liczbę zmiennoprzecinkową: %s',
    'command %s illegal in state %s, only allowed in states %s': 'polecenie %s niedozwolone w stanie %s, dozwolone tylko w stanach %s',
    'command: %s => %s': 'polecenie: %s => %s',
    'dot lock unavailable: %s': 'blokada dot niedostępna: %s',
    "f'flag must be a string: {rodzaj(flag)}'": "f'flag musi być tekstem: {rodzaj(flag)}'",
    "f'flags must be a string: {rodzaj(flags)}'": "f'flags musi być tekstem: {rodzaj(flags)}'",
    "f'idle denied: {data}'": "f'odrzucono idle: {data}'",
    "f'info must be a string: {rodzaj(info)}'": "f'info musi być tekstem: {rodzaj(info)}'",
    "f'unexpected status response: {resp}'": "f'nieoczekiwana odpowiedź statusu: {resp}'",
    'got more than %d bytes': 'otrzymano więcej niż %d bajtów',
    'info must be a string: %s': 'info musi być tekstem: %s',
    'label must be a string: %s': 'label musi być tekstem: %s',
    'lockf: lock unavailable: %s': 'lockf: blokada niedostępna: %s',
    'sequence type must be str: %s': 'typ sekwencji musi być tekstem: %s',
    'socket error: %s': 'błąd gniazda: %s',
    'socket error: unterminated line: %r': 'błąd gniazda: niezamknięta linia: %r',
    "subdir must be 'new' or 'cur': %s": "subdir musi być 'new' lub 'cur': %s",
    'unexpected response: %r': 'nieoczekiwana odpowiedź: %r',
    'unexpected tagged response: %r': 'nieoczekiwana odpowiedź z tagiem: %r',

    # typing.py + inspect.py + functools.py (fala 19)
    # Celowo POMINIĘTE (5 szablonów — wstawki zawierają angielskie słowa lub
    # angielskie fragmenty gramatyczne; reguła 1:1 by je złamała):
    # - f"Too {'many' if ... else 'few'} arguments" ×3 (typing.py:351, :1473,
    #   :1620 — wstawka 'many'/'few' jest zamrożona wyrażeniem warunkowym),
    # - f"Non-default namedtuple field ... {'s' if ...} ..." (typing.py:3067 —
    #   osierocone 's' dałoby "wartościąs A, B"),
    # - '%s() takes %s positional argument%s but %d%s %s given' (inspect.py:1454
    #   — wstawki: angielski fragment kwonly_sig + 'was'/'were').
    # Odnotować: '%s() got an unexpected keyword argument %r' i
    # '%s() got multiple values for argument %r' przyjmują rodzaj męski
    # "otrzymał" — precedent slownik_komunikatow.py:351-356 (ta sama rodzina
    # błędów z rdzenia C); kolizja z precedentem re (neutrum "otrzymało",
    # KOMUNIKATY:262-272) odnotowana w message commita.
    # --- functools.py ---
    '"Cannot assign the same cached_property to two different names "\n                f"({self.attrname!r} and {name!r})."': '"Nie można przypisać tego samego cached_property do dwóch różnych nazw "\n                f"({self.attrname!r} i {name!r})."',
    '"missing positional arguments "\n                                    "in \'partialmethod\' call; expected "\n                                    f"at least {phcount}, got {długość(args)}"': '"brakujące argumenty pozycyjne "\n                                    "w wywołaniu \'partialmethod\'; oczekiwano "\n                                    f"co najmniej {phcount}, otrzymano {długość(args)}"',
    '"missing positional arguments "\n                                "in \'partial\' call; expected "\n                                f"at least {phcount}, got {długość(args)}"': '"brakujące argumenty pozycyjne "\n                                "w wywołaniu \'partial\'; oczekiwano "\n                                f"co najmniej {phcount}, otrzymano {długość(args)}"',
    'Ambiguous dispatch: {} or {}': 'Niejednoznaczny dispatch: {} lub {}',
    'f"Invalid annotation for {argname!r}. "\n                        f"{cls!r} is an unresolved forward reference."': 'f"Nieprawidłowa adnotacja dla {argname!r}. "\n                        f"{cls!r} to nierozwiązane odniesienie w przód."',
    'f"Invalid annotation for {argname!r}. "\n                        f"{cls!r} is not a class."': 'f"Nieprawidłowa adnotacja dla {argname!r}. "\n                        f"{cls!r} nie jest klasą."',
    'f"Invalid annotation for {argname!r}. "\n                        f"{cls!r} not all arguments are classes."': 'f"Nieprawidłowa adnotacja dla {argname!r}. "\n                        f"{cls!r} — nie wszystkie argumenty są klasami."',
    'f"Invalid first argument to `register()`. "\n                    f"{cls!r} is not a class or union type."': 'f"Nieprawidłowy pierwszy argument `register()`. "\n                    f"{cls!r} nie jest klasą ani typem unii."',
    'f"Invalid first argument to `register()`: {cls!r}. "\n                    f"Use either `@register(some_class)` or plain `@register` "\n                    f"on an annotated function."': 'f"Nieprawidłowy pierwszy argument `register()`: {cls!r}. "\n                    f"Użyj `@register(some_class)` albo zwyczajnego `@register` "\n                    f"na funkcji z adnotacją."',
    'f"expected 4 items in state, got {długość(state)}"': 'f"oczekiwano 4 elementów w stanie, otrzymano {długość(state)}"',
    'f"the first argument {func!r} must be a callable "\n                            "or a descriptor"': 'f"pierwszy argument {func!r} musi być wywoływalny "\n                            "lub deskryptorem"',
    'f"type \'{cls.__name__}\' is not an acceptable base type"': 'f"type \'{cls.__name__}\' nie jest poprawnym typem bazowym"',
    'f"{func!r} is not callable or a descriptor"': 'f"{func!r} nie jest wywoływalny ani deskryptorem"',
    "f'{funcname} requires at least '\n                            '1 positional argument'": "f'{funcname} wymaga co najmniej '\n                            '1 argumentu pozycyjnego'",
    # --- inspect.py ---
    '%s() got an unexpected keyword argument %r': '%s() otrzymał nieoczekiwany argument nazwany %r',
    '%s() got multiple values for argument %r': '%s() otrzymał wiele wartości dla argumentu %r',
    '%s() missing %i required %s argument%s: %s': '%s() brakuje %i wymaganych argumentów typu %s%s: %s',
    'callable {!r} is not supported by signature': 'wywoływalny {!r} nie jest obsługiwany przez sygnaturę',
    'got an unexpected keyword argument {arg!r}': 'otrzymano nieoczekiwany argument nazwany {arg!r}',
    'got some positional-only arguments passed as keyword arguments: {arg!r}': 'niektóre argumenty tylko pozycyjne przekazano jako argumenty nazwane: {arg!r}',
    'missing a required argument: {arg!r}': 'brakuje wymaganego argumentu: {arg!r}',
    'module, class, method, function, traceback, frame, or code object was expected, got {}': 'oczekiwano modułu, klasy, metody, funkcji, śladu stosu, ramki stosu lub obiektu kodu, otrzymano {}',
    'multiple values for argument {arg!r}': 'wiele wartości dla argumentu {arg!r}',
    'no signature found for builtin type {!r}': 'nie znaleziono sygnatury dla wbudowanego typu {!r}',
    'no signature found for builtin {!r}': 'nie znaleziono sygnatury dla wbudowanego {!r}',
    'unexpected object {!r} in __signature__ attribute': 'nieoczekiwany obiekt {!r} w atrybucie __signature__',
    'wrapper loop when unwrapping {!r}': 'pętla opakowań przy rozmotywaniu {!r}',
    '{!r} builtin has invalid signature': 'wbudowany obiekt {!r} ma nieprawidłową sygnaturę',
    '{!r} is a built-in class': '{!r} jest wbudowaną klasą',
    '{!r} is a built-in module': '{!r} jest wbudowanym modułem',
    '{!r} is not a Python builtin function': '{!r} nie jest wbudowaną funkcją Pythona',
    '{!r} is not a Python function': '{!r} nie jest funkcją Pythona',
    '{!r} is not a Python generator': '{!r} nie jest generatorem Pythona',
    '{!r} is not a callable object': '{!r} nie jest wywoływalnym obiektem',
    '{!r} is not a code object': '{!r} nie jest obiektem kodu',
    '{!r} is not a frame or traceback object': '{!r} nie jest obiektem ramki stosu ani śladu stosu',
    '{!r} is not a valid parameter name': '{!r} nie jest poprawną nazwą parametru',
    'f"{agen!r} is not a Python async generator"': 'f"{agen!r} nie jest generatorem asynchronicznym Pythona"',
    "f'value {kind!r} is not a valid Parameter.kind'": "f'wartość {kind!r} nie jest poprawną wartością Parameter.kind'",
    # --- typing.py ---
    '@runtime_checkable can be only applied to protocol classes, got %r': '@runtime_checkable można stosować tylko do klas protokołów, otrzymano %r',
    'f"Cannot combine closed={closed!r} and extra_items"': 'f"Nie można połączyć closed={closed!r} z extra_items"',
    'f"Cannot instantiate {self!r}"': 'f"Nie można zainstancjonować {self!r}"',
    'f"Cannot override mutable key {annotation_key!r}"\n                        " with read-only key"': 'f"Nie można nadpisać mutabilnego klucza {annotation_key!r}"\n                        " kluczem tylko do odczytu"',
    'f"Cannot subclass an instance of NewType. Perhaps you were looking for: "\n                    f"`{subclass_name} = NewType({subclass_name!r}, {superclass_name})`"': 'f"Nie można dziedziczyć po instancji NewType. Być może chodziło o: "\n                    f"`{subclass_name} = NewType({subclass_name!r}, {superclass_name})`"',
    'f"Cannot subclass {self!r}"': 'f"Nie można dziedziczyć po {self!r}"',
    'f"Cannot subscript already-subscripted {self}"': 'f"Nie można już indeksować {self}"',
    'f"Expected a list of types, an ellipsis, "\n                        f"ParamSpec, or Concatenate. Got {arg}"': 'f"Oczekiwano listy typów, wielokropka, "\n                        f"ParamSpec albo Concatenate. Otrzymano {arg}"',
    'f"Expected code to be unreachable, but got: {value}"': 'f"Oczekiwano, że kod będzie nieosiągalny, ale otrzymano: {value}"',
    'f"Failed to determine whether protocol member {attr!r} "\n                "is a method member"': 'f"Nie udało się określić, czy członek protokołu {attr!r} "\n                "jest członkiem metodowym"',
    'f"More than one TypeVarTuple parameter in {alias}"': 'f"Więcej niż jeden parametr TypeVarTuple w {alias}"',
    'f"Parameter list to {cls.__qualname__}[...] cannot be empty"': 'f"Lista parametrów dla {cls.__qualname__}[...] nie może być pusta"',
    'f"Parameters to {cls.__name__}[...] must all be type variables "\n                f"or parameter specification variables."': 'f"Parametry dla {cls.__name__}[...] muszą być wszystkie zmiennymi typowymi "\n                f"albo zmiennymi specyfikacji parametrów."',
    'f"Parameters to {cls.__name__}[...] must all be unique"': 'f"Parametry dla {cls.__name__}[...] muszą być wszystkie unikalne"',
    'f"Plain {arg} is not valid as type argument"': 'f"Zwykły {arg} nie jest poprawnym argumentem typu"',
    'f"Protocols can only inherit from other protocols, "\n                        f"got {base!r}"': 'f"Protokoły mogą dziedziczyć tylko po innych protokołach, "\n                        f"otrzymano {base!r}"',
    'f"Some type variables ({s_vars}) are"\n                                f" not listed in {basename}[{s_args}]"': 'f"Niektóre zmienne typowe ({s_vars}) nie"\n                                f" są wymienione w {basename}[{s_args}]"',
    'f"Too few arguments for {alias}"': 'f"Za mało argumentów dla {alias}"',
    'f"Too few arguments for {alias};"\n                        f" actual {alen}, expected at least {plen-1}"': 'f"Za mało argumentów dla {alias};"\n                        f" podano {alen}, oczekiwano co najmniej {plen-1}"',
    'f"Type {self._name} cannot be instantiated; "\n                            f"use {self.__origin__.__name__}() instead"': 'f"Nie można zainstancjonować typu {self._name}; "\n                            f"użyj zamiast tego {self.__origin__.__name__}()"',
    'f"module {__name__!r} has no attribute {attr!r}"': 'f"moduł {__name__!r} nie ma atrybutu {attr!r}"',
    'f"{arg} is not valid as type argument"': 'f"{arg} nie jest poprawnym argumentem typu"',
    'f"{cls} is not a generic class"': 'f"{cls} nie jest klasą generyczną"',
    'f"{msg} Got {arg!r:.100}."': 'f"{msg} Otrzymano {arg!r:.100}."',
    'f"{obj!r} is not a module, class, or callable."': 'f"{obj!r} nie jest modułem, klasą ani obiektem wywoływalnym."',
    'f"{self} cannot be used with isinstance()"': 'f"{self} nie może być używane z isinstance()"',
    'f"{self} cannot be used with issubclass()"': 'f"{self} nie może być używane z issubclass()"',
    'f"{self} is not a generic class"': 'f"{self} nie jest klasą generyczną"',
    'f"{self} is not subscriptable"': 'f"{self} nie podlega indeksowaniu"',
    "f'Type parameter {t!r} without a default'\n                                        ' follows type parameter with a default'": "f'Parameter typu {t!r} bez wartości domyślnej'\n                                        ' następuje po parametrze typu z domyślną wartością'",
    "f'wrapper loop when unwrapping {obj!r}'": "f'pętla opakowań przy rozmotywaniu {obj!r}'",
    "f'{tp!r} is not a Protocol'": "f'{tp!r} nie jest protokołem'",
    '"Protocols with non-method members don\'t support issubclass()."\n                    f" Non-method members: {tekst(non_method_attrs)[1:-1]}."': '"Protokoły z członkami niemetodowymi nie obsługują issubclass()."\n                    f" Członkowie niemetodowi: {tekst(non_method_attrs)[1:-1]}."',
    # pathlib + zoneinfo (fala 20)
    # Odnotować:
    # - Część kluczy ma już polskie wbudowane w wstawkach (tekst(), rodzaj(),
    #   maksimum()) — efekt fazy rdzenia C; tłumaczymy wyłącznie literały, a
    #   wyrażenia w klamrach pozostają bez zmian (zamrożone przez ast.dump).
    # - 'f"Niedopuszczalny wzorzec: {pattern!r}"' (types.py) oraz
    #   'f"moduł {__name__!r} nie ma atrybutu {name!r}"' (zoneinfo/__init__.py)
    #   są już po polsku — celowo brak wpisów.
    # - Klucze wspólne (__init__.py + types.py) mają jeden wpis; applier
    #   podmienia wszystkie wystąpienia w obu plikach.
    # - Pierwszy człon konkatenacji w _tzpath.py ('tzpaths must be a list or
    #   tuple, ') to f-string bez wstawień — trafił do KOMUNIKATY (powyżej).
    # --- pathlib/__init__.py ---
    '"argument should be a str or an os.PathLike "\n                        "object where __fspath__ returns a str, "\n                        f"not {rodzaj(path).__name__!r}"': '"argument powinien być tekstem lub obiektem os.PathLike, "\n                        "którego __fspath__ zwraca tekst, "\n                        f"nie {rodzaj(path).__name__!r}"',
    'f"\'..\' segment in {tekst(other)!r} cannot be walked"': 'f"segment \'..\' w {tekst(other)!r} nie może być obchodzony"',
    'f"URI is not absolute: {uri!r}"': 'f"URI nie jest bezwzględny: {uri!r}"',
    'f"Unacceptable pattern: {tekst(pattern)!r}"': 'f"Niedopuszczalny wzorzec: {tekst(pattern)!r}"',
    'f"cannot instantiate {cls.__name__!r} on your system"': 'f"nie można zainstancjonować {cls.__name__!r} w twoim systemie"',
    'f"{f} is unsupported on this system"': 'f"{f} nie jest obsługiwane w tym systemie"',
    'f"{tekst(self)!r} and {tekst(other)!r} have different anchors"': 'f"{tekst(self)!r} i {tekst(other)!r} mają różne kotwice"',
    'f"{tekst(self)!r} is not in the subpath of {tekst(other)!r}"': 'f"{tekst(self)!r} nie należy do podścieżki {tekst(other)!r}"',
    # --- pathlib/types.py (klucze wspólne również w __init__.py) ---
    'f"\'..\' segment in {other!r} cannot be walked"': 'f"segment \'..\' w {other!r} nie może być obchodzony"',
    'f"{self!r} and {other!r} have different anchors"': 'f"{self!r} i {other!r} mają różne kotwice"',
    'f"{self!r} is not in the subpath of {other!r}"': 'f"{self!r} nie należy do podścieżki {other!r}"',
    'data must be str, not %s': 'dane muszą być tekstem, nie %s',
    'f"Invalid name {name!r}"': 'f"Nieprawidłowa nazwa {name!r}"',
    'f"Invalid suffix {suffix!r}"': 'f"Nieprawidłowy przyrostek {suffix!r}"',
    'f"{self!r} has a non-empty suffix"': 'f"{self!r} ma niepusty przyrostek"',
    'f"{self!r} has an empty name"': 'f"{self!r} ma pustą nazwę"',
    # --- pathlib/_os.py ---
    'f"expected JoinablePath object, not {cls_name}"': 'f"oczekiwano obiektu JoinablePath, nie {cls_name}"',
    'f"{cls_name} can\'t be opened for reading"': 'f"{cls_name} nie można otworzyć do odczytu"',
    'f"{cls_name} can\'t be opened for updating"': 'f"{cls_name} nie można otworzyć do aktualizacji"',
    'f"{cls_name} can\'t be opened for writing"': 'f"{cls_name} nie można otworzyć do zapisu"',
    'f\'invalid mode: {mode}\'': 'f\'nieprawidłowy tryb: {mode}\'',
    # --- zoneinfo/_common.py ---
    '"Invalid transition index found while reading TZif: "\n                            f"{maksimum(trans_idx)}"': '"Znaleziono nieprawidłowy indeks przejścia podczas odczytu TZif: "\n                            f"{maksimum(trans_idx)}"',
    'f"Invalid TZif file: invalid charcnt: {charcnt}"': 'f"Nieprawidłowy plik TZif: nieprawidłowa wartość charcnt: {charcnt}"',
    'f"No time zone found with key {key}"': 'f"Nie znaleziono strefy czasowej o kluczu {key}"',
    # --- zoneinfo/_zoneinfo.py ---
    'f"Hour must be in [0, 167]: {time_str}"': 'f"Godzina musi być w zakresie [0, 167]: {time_str}"',
    'f"Invalid DST offset in {tz_str}"': 'f"Nieprawidłowe przesunięcie DST w {tz_str}"',
    'f"Invalid STD offset in {tz_str}"': 'f"Nieprawidłowe przesunięcie STD w {tz_str}"',
    'f"Invalid TZ string: {tz_str}"': 'f"Nieprawidłowy tekst TZ: {tz_str}"',
    'f"Invalid dst start/end date: {dststr}"': 'f"Nieprawidłowa data początku/konca DST: {dststr}"',
    'f"Invalid time: {time_str}"': 'f"Nieprawidłowy czas: {time_str}"',
    'f"Missing transition rules: {tz_str}"': 'f"Brakuje reguł przejścia: {tz_str}"',
    'f"Offset hours must be in [0, 24]: {tz_delta}"': 'f"Godziny przesunięcia muszą być w zakresie [0, 24]: {tz_delta}"',
    'f"Transition rule present without DST: {tz_str}"': 'f"Reguła przejścia obecna bez DST: {tz_str}"',
    'f"d must be in [{min_day}, 365], not: {d}"': 'f"d musi być w zakresie [{min_day}, 365], nie: {d}"',
    'f"{tz_str} is not a valid TZ string"': 'f"{tz_str} nie jest prawidłowym tekstem TZ"',
    # --- zoneinfo/_tzpath.py ---
    'f"ZoneInfo keys may not be absolute paths, got: {path}"': 'f"Klucze ZoneInfo nie mogą być ścieżkami bezwzględnymi, otrzymano: {path}"',
    'f"ZoneInfo keys must be normalized relative paths, got: {path}"': 'f"Klucze ZoneInfo muszą być znormalizowanymi ścieżkami względnymi, otrzymano: {path}"',
    'f"ZoneInfo keys must not contain drives or roots, got: {path}"': 'f"Klucze ZoneInfo nie mogą zawierać dysków ani katalogów głównych, otrzymano: {path}"',
    'f"ZoneInfo keys must refer to subdirectories of TZPATH, got: {path}"': 'f"Klucze ZoneInfo muszą odnosić się do podkatalogów katalogu TZPATH, otrzymano: {path}"',
    'f"not {rodzaj(tzpaths)}: {tzpaths!r}"': 'f"nie {rodzaj(tzpaths)}: {tzpaths!r}"',
    # --- Lib/profiling/sampling/* (fala 21; cały pakiet profilowania próbkowego) ---
    # Odnotować:
    # - Nazwy klas wyjątków wewnętrznych (ArgumentError, SyncError, TargetError)
    #   zostają po angielsku — to identyfikatory, nie komunikaty.
    # - 'Script not found: {script_path}' ma dwa wystąpienia w _sync_coordinator.py;
    #   jeden wpis obsługuje oba (applier podmienia wszystkie).
    # - W stack_collector.py wstawka już zawiera polskie `posortuj` (efekt fazy
    #   rdzenia C) — klucz odwzorowuje źródło 1:1, wstawka bez zmian.
    # --- _css_utils.py ---
    'f"Unknown component: {component}. Expected \'flamegraph\' or \'heatmap\'."': 'f"Nieznany komponent: {component}. Oczekiwano \'flamegraph\' lub \'heatmap\'."',
    # --- _sync_coordinator.py ---
    'f"Invalid sync port \'{args[1]}\': {e}"': 'f"Nieprawidłowy port synchronizacji \'{args[1]}\': {e}"',
    'f"Working directory does not exist: {cwd}"': 'f"Katalog roboczy nie istnieje: {cwd}"',
    'f"Failed to signal readiness after {_MAX_RETRIES} attempts: {last_error}"': 'f"Nie udało się zakomunikować gotowości po {_MAX_RETRIES} próbach: {last_error}"',
    'f"Failed to change to directory {cwd}: {e}"': 'f"Nie udało się zmienić katalogu na {cwd}: {e}"',
    'f"Module \'{module_name}\' not found: {e}"': 'f"Nie znaleziono modułu \'{module_name}\': {e}"',
    'f"Script not found: {script_path}"': 'f"Nie znaleziono skryptu: {script_path}"',
    'f"Script file not found: {script_path}"': 'f"Nie znaleziono pliku skryptu: {script_path}"',
    'f"Permission denied reading script: {script_path}"': 'f"Odmowa dostępu przy odczycie skryptu: {script_path}"',
    'f"Syntax error in script {script_path}: {e}"': 'f"Błąd składni w skrypcie {script_path}: {e}"',
    'f"Module not found: {module_name}"': 'f"Nie znaleziono modułu: {module_name}"',
    # --- binary_collector.py ---
    'f"Unknown compression type: {compression}"': 'f"Nieznany typ kompresji: {compression}"',
    # --- binary_reader.py ---
    'f"Unknown output format: {output_format}"': 'f"Nieznany format wyjściowy: {output_format}"',
    # --- cli.py ---
    'f"Process exited with code {process.returncode}"': 'f"Proces zakończył się z kodem {process.returncode}"',
    'f"Invalid ready signal received: {ready_signal!r}"': 'f"Otrzymano nieprawidłowy sygnał gotowości: {ready_signal!r}"',
    'f"Invalid sampling rate format: {rate_str}. "\n            "Expected: number followed by optional suffix (hz, khz, k) with no spaces (e.g., 10khz)"': 'f"Nieprawidłowy format częstotliwości próbkowania: {rate_str}. "\n            "Oczekiwano: liczby z opcjonalnym przyrostkiem (hz, khz, k) bez spacji (np. 10khz)"',
    'f"Sampling rate must be positive: {rate_str}"': 'f"Częstotliwość próbkowania musi być dodatnia: {rate_str}"',
    'f"Sampling rate too high: {rate_str}"': 'f"Częstotliwość próbkowania zbyt wysoka: {rate_str}"',
    'f"Unknown format: {format_type}"': 'f"Nieznany format: {format_type}"',
    'f"Baseline file not found: {diff_baseline}"': 'f"Nie znaleziono pliku bazowego: {diff_baseline}"',
    # --- gecko_collector.py ---
    'f"streamed {count} {label} items, expected {expected_count}"': 'f"wyeksportowano strumieniowo {count} elementów {label}, oczekiwano {expected_count}"',
    # --- heatmap_collector.py ---
    'f"Failed to load heatmap template files: {e}"': 'f"Nie udało się załadować plików szablonów heatmap: {e}"',
    'f"Failed to create output directory {output_dir}: {e}"': 'f"Nie udało się utworzyć katalogu wyjściowego {output_dir}: {e}"',
    'f"Failed to write index file {index_path}: {e}"': 'f"Nie udało się zapisać pliku indeksu {index_path}: {e}"',
    'f"Failed to write file {output_path}: {e}"': 'f"Nie udało się zapisać pliku {output_path}: {e}"',
    # --- sample.py ---
    'f"Failed to initialize profiler from virtualenv: {err}\\n"\n            f"Try running with the base interpreter: {sys._base_executable}"': 'f"Nie udało się zainicjować profilera z wirtualnego środowiska: {err}\\n"\n            f"Spróbuj uruchomić z bazowym interpreterem: {sys._base_executable}"',
    'f"Unsupported platform: {sys.platform}"': 'f"Nieobsługiwana platforma: {sys.platform}"',
    # --- stack_collector.py ---
    'f"Baseline file not found: {baseline_binary_path}"': 'f"Nie znaleziono pliku bazowego: {baseline_binary_path}"',
    '"Baseline capture configuration does not match current "\n                    f"configuration: {\', \'.join(posortuj(mismatches))}"': '"Konfiguracja przechwytywania bazowego nie odpowiada bieżącej "\n                    f"konfiguracji: {\', \'.join(posortuj(mismatches))}"',
    # --- Lib/tarfile.py (fala 22; archiwum + kompresja) ---
    # Odnotować:
    # - 'unknown compression type %r' wystaje dwa razy (init + odczyt);
    #   'Invalid mode: {!r}' w gzip.py również dwa razy — po jednym wpisie.
    # - Klucz 'CRC check failed %s != %s' to inna wartość niż istniejący w
    #   KOMUNIKATY 'CRC check failed' — dopasowanie AST jest po równości
    #   pełnej wartości literału, bez kolizji.
    'unknown compression type %r': 'nieznany typ kompresji %r',
    '%s may not be None': '%s nie może być wartością None',
    'filename %r not found': 'nie znaleziono nazwy pliku %r',
    'linkname %r not found': 'nie znaleziono nazwy dowiązania %r',
    '%s is closed': '%s jest zamknięty',
    'bad operation for mode %r': 'niedozwolona operacja dla trybu %r',
    'f"file could not be opened successfully:\\n{error_msgs_summary}"': 'f"nie udało się poprawnie otworzyć pliku:\\n{error_msgs_summary}"',
    'f"filter {filter!r} not found"': 'f"nie znaleziono filtra {filter!r}"',
    "f'zlib error: {e}'": "f'błąd zlib: {e}'",
    # --- Lib/gzip.py ---
    'Invalid mode: {!r}': 'nieprawidłowy tryb: {!r}',
    'Not a gzipped file (%r)': 'to nie jest plik gzip (%r)',
    'f"Corrupted gzip header. Checksums do not "\n                              f"match: {crc:04x} != {header_crc:04x}"': 'f"Uszkodzony nagłówek gzip. Sumy kontrolne nie "\n                              f"zgadzają się: {crc:04x} != {header_crc:04x}"',
    'CRC check failed %s != %s': 'Sprawdzenie CRC nie powiodło się %s != %s',
    # --- Lib/subprocess.py (fala 23; procesy + selectory + hmac) ---
    # Odnotować:
    # - '{!r} is not registered' w selectors.py wystaje 4 razy — jeden wpis.
    # - Dwa warianty komunikatu 'key: expected bytes...' w hmac.py różnią się
    #   wcięciem kontynuacji — dwa osobne klucze odwzorowujące źródło.
    # - Styl zgodny z istniejącymi wpisami: 'string' → 'tekst', 'integer' →
    #   'liczba całkowita', 'bytearray'/'digest'/'block_size' bez zmian.
    'f"{sys.platform} does not support processes."': 'f"{sys.platform} nie obsługuje procesów."',
    'Group must be a string or an integer, not {}': 'parametr group musi być tekstem lub liczbą całkowitą, nie {}',
    'Items in extra_groups must be a string or integer, not {}': 'elementy w extra_groups muszą być tekstem lub liczbą całkowitą, nie {}',
    'Unsupported signal: {}': 'Nieobsługiwany sygnał: {}',
    'f"Group ID cannot be negative, got {gid}"': 'f"Identyfikator grupy nie może być ujemny, otrzymano {gid}"',
    'f"Group ID cannot be negative, got {gid_check}"': 'f"Identyfikator grupy nie może być ujemny, otrzymano {gid_check}"',
    'f"User ID cannot be negative, got {uid}"': 'f"Identyfikator użytkownika nie może być ujemny, otrzymano {uid}"',
    "f'{kw} argument not allowed, it will be overridden.'": "f'argument {kw} nie jest dozwolony, zostanie nadpisany'",
    # --- Lib/selectors.py ---
    'Invalid file object: {!r}': 'Nieprawidłowy obiekt pliku: {!r}',
    'Invalid file descriptor: {}': 'Nieprawidłowy deskryptor pliku: {}',
    '{!r} is not registered': '{!r} nie jest zarejestrowany',
    'Invalid events: {!r}': 'Nieprawidłowe zdarzenia: {!r}',
    '{!r} (FD {}) is already registered': '{!r} (FD {}) jest już zarejestrowany',
    'f"{fileobj!r} is not registered"': 'f"{fileobj!r} nie jest zarejestrowany"',
    # --- Lib/hmac.py ---
    'f"block_size of {blocksize} seems too small; "\n                          f"using our default of {default}."': 'f"block_size {blocksize} wydaje się zbyt mały; "\n                          f"używamy naszego domyślnego: {default}."',
    '"No block_size attribute on given digest object; "\n                      f"Assuming {default}."': '"Brak atrybutu block_size w podanym obiekcie digest; "\n                      f"Zakładamy {default}."',
    'f"key: expected bytes or bytearray, "\n                            f"but got {rodzaj(key).__name__!r}"': 'f"key: oczekiwano bajtów lub bytearray, "\n                            f"otrzymano {rodzaj(key).__name__!r}"',
    'f"key: expected bytes or bytearray, "\n                        f"but got {rodzaj(key).__name__!r}"': 'f"key: oczekiwano bajtów lub bytearray, "\n                        f"otrzymano {rodzaj(key).__name__!r}"',
    'f"unsupported hash algorithm {digestmod}"': 'f"nieobsługiwany algorytm skrótu {digestmod}"',
    'f"unsupported hash algorithm {digest}"': 'f"nieobsługiwany algorytm skrótu {digest}"',
    # --- Lib/plistlib.py (fala 24; plist + random + hashlib + tempfile + getpass) ---
    # Odnotować:
    # - 'unexpected element at line %d' wystaje dwa razy (parser XML) — jeden wpis.
    # - W hashlib.py linia ~292 "unsupported hash algorithm {__func_name}" to
    #   kod generowany (exec) — nie raise w źródle; obsługa w osobnej fazie
    #   "kod w napisach", celowo brak wpisu.
    'unexpected element at line %d': 'nieoczekiwany element w wierszu %d',
    "missing value for key '%s' at line %d": "brak wartości dla klucza '%s' w wierszu %d",
    'unexpected key at line %d': 'nieoczekiwany klucz w wierszu %d',
    'unsupported type: %s': 'nieobsługiwany typ: %s',
    'Unsupported format: %r': 'nieobsługiwany format: %r',
    # --- Lib/random.py ---
    'state with version %s passed to Random.setstate() of version %s': 'stan z wersji %s przekazany do Random.setstate() wersji %s',
    'f"empty range in randint({a}, {b})"': 'f"pusty zakres w randint({a}, {b})"',
    'f"empty range in randrange({start}, {stop})"': 'f"pusty zakres w randrange({start}, {stop})"',
    'f"empty range in randrange({start}, {stop}, {step})"': 'f"pusty zakres w randrange({start}, {stop}, {step})"',
    "f'The number of choices must be a keyword argument: {k=}'": "f'Liczba wyborów musi być argumentem kluczowym: {k=}'",
    # --- Lib/hashlib.py ---
    'f"\'{fileobj!r}\' is not a file-like object in binary reading mode."': 'f"\'{fileobj!r}\' nie jest obiektem pliku w trybie odczytu binarnego."',
    "f'unsupported hash algorithm {name}'": "f'nieobsługiwany algorytm skrótu {name}'",
    # --- Lib/tempfile.py ---
    'No usable temporary directory found in %s': 'Nie znaleziono nadającego się do użycia katalogu tymczasowego w %s',
    'Unclosed file {!r}': 'Niezamknięty plik {!r}',
    # --- Lib/getpass.py ---
    '"\'echo_char\' must be a str or None, not "\n                        f"{rodzaj(echo_char).__name__}"': '"\'echo_char\' musi być tekstem lub None, nie "\n                        f"{rodzaj(echo_char).__name__}"',
    '"\'echo_char\' must be a single printable ASCII "\n                         f"character, got: {echo_char!r}"': '"\'echo_char\' musi być pojedynczym drukowalnym znakiem ASCII, "\n                         f"otrzymano: {echo_char!r}"',
    # --- Fala 25: domknięcie pozostałych szablonów ---
    # (gettext, importlib, json, netrc, ntpath, os, pdb, platform, profile,
    #  pstats, pydoc, runpy, socket, string, symtable, sysconfig, textwrap,
    #  tkinter, tracemalloc, turtle, types, venv, wave, weakref, wsgiref,
    #  zipapp, zipimport, genericpath, graphlib, linecache, reprlib, shlex,
    #  smtplib, statistics, modulefinder, pyclbr, templatelib)
    # --- gettext.py ---
    'Plural value must be an integer, got %s': 'Wartość mnoga musi być liczbą całkowitą, otrzymano %s',
    'invalid token in plural form: %s': 'nieprawidłowy token w formie mnogiej: %s',
    # --- importlib/_bootstrap_external.py ---
    'loader for %s cannot handle %s': 'loader dla %s nie może obsłużyć %s',
    # --- locale.py ---
    'unknown locale: %s': 'nieznana lokalizacja: %s',
    # --- netrc.py ---
    'bad follower token %r': 'nieprawidłowy token podrzędny %r',
    'bad toplevel token %r': 'nieprawidłowy token najwyższego poziomu %r',
    'missing %r name': 'brak nazwy %r',
    # --- ntpath.py ---
    'path is on mount %r, start on mount %r': 'ścieżka znajduje się na dysku %r, a zaczyna się na dysku %r',
    # --- os.py ---
    'bytes expected, not %s': 'oczekiwano bajtów, nie %s',
    'invalid cmd type (%s, expected string)': 'nieprawidłowy typ cmd (%s, oczekiwano tekstu)',
    'invalid fd type (%s, expected integer)': 'nieprawidłowy typ fd (%s, oczekiwano liczby całkowitej)',
    'invalid mode %r': 'nieprawidłowy tryb %r',
    'str expected, not %s': 'oczekiwano tekstu, nie %s',
    # --- pdb.py ---
    'Invalid backend: %s': 'Nieprawidłowy backend: %s',
    # --- platform.py ---
    'failed to parse CPython sys.version: %s': 'nie udało się sparsować sys.version CPythona: %s',
    'failed to parse Jython sys.version: %s': 'nie udało się sparsować sys.version Jythona: %s',
    'failed to parse PyPy sys.version: %s': 'nie udało się sparsować sys.version PyPy: %s',
    # --- profile.py ---
    'internal error: total calls = %d': 'błąd wewnętrzny: suma wywołań = %d',
    # --- pstats.py ---
    'Cannot create or construct a %r object from %r': 'Nie można utworzyć ani skonstruować obiektu %r z %r',
    # --- pydoc.py ---
    'No Python documentation found for %r.\nUse help() to get the interactive help utility.\nUse help(str) for help on the str class.': 'Nie znaleziono dokumentacji Pythona dla %r.\nUżyj help(), aby skorzystać z interaktywnego narzędzia pomocy.\nUżyj help(str), aby uzyskać pomoc o klasie str.',
    'unknown content type %r for url %s': 'nieznany typ zawartości %r dla adresu %s',
    # --- runpy.py ---
    '%r is a namespace package and cannot be executed': '%r jest pakietem przestrzeni nazw i nie można go wykonać',
    'No code object available for %s': 'Brak obiektu kodu dla %s',
    'No module named %s': 'Brak modułu o nazwie %s',
    "can't find %r module in %r": 'nie można znaleźć modułu %r w %r',
    # --- socket.py ---
    'invalid mode %r (only r, w, b allowed)': 'nieprawidłowy tryb %r (dozwolone tylko r, w, b)',
    # --- string/__init__.py ---
    'Invalid placeholder in string: line %d, col %d': 'Nieprawidłowy placeholder w napisie: wiersz %d, kolumna %d',
    # --- textwrap.py ---
    'invalid width %r (must be > 0)': 'nieprawidłowa szerokość %r (musi być > 0)',
    # --- tkinter/__init__.py ---
    "tcl.h version (%s) doesn't match libtcl.a version (%s)": 'wersja tcl.h (%s) nie pasuje do wersji libtcl.a (%s)',
    "tk.h version (%s) doesn't match libtk.a version (%s)": 'wersja tk.h (%s) nie pasuje do wersji libtk.a (%s)',
    # --- tkinter/font.py ---
    'named font %s does not already exist': 'czcionka o nazwie %s nie istnieje',
    # --- tkinter/ttk.py ---
    'unknown option -%s': 'nieznana opcja -%s',
    # --- tracemalloc.py ---
    'cumulative mode cannot by used with key type %r': 'tryb skumulowany nie może być użyty z typem klucza %r',
    'filters must be a list of filters, not %s': 'filtry muszą być listą filtrów, nie %s',
    'unknown key_type: %r': 'nieznany key_type: %r',
    # --- turtle.py ---
    'No turtle-graphics-mode %s': 'Brak trybu grafiki żółwia %s',
    'There is no shape named %s': 'Nie ma kształtu o nazwie %s',
    'bad color arguments: %s': 'nieprawidłowe argumenty koloru: %s',
    'bad color sequence: %s': 'nieprawidłowa sekwencja koloru: %s',
    'bad color string: %s': 'nieprawidłowy napis koloru: %s',
    'bad colorstring: %s': 'nieprawidłowy napis koloru: %s',
    # --- venv/__init__.py ---
    'Unable to create directory %r': 'Nie można utworzyć katalogu %r',
    # --- wave.py ---
    'unknown format: %r': 'nieznany format: %r',
    # --- wsgiref/validate.py ---
    'The status string (%r) should be a three-digit integer followed by a single space and a status explanation': 'Napis statusu (%r) powinien być trzycyfrową liczbą całkowitą, po której następuje pojedyncza spacja i wyjaśnienie statusu',
    'Unknown REQUEST_METHOD: %r': 'Nieznany REQUEST_METHOD: %r',
    # --- modulefinder.py ---
    'No module named {name!r}': 'Brak modułu o nazwie {name!r}',
    # --- os.py ---
    'expected {}.__fspath__() to return str or bytes, not {}': 'oczekiwano, że {}.__fspath__() zwróci tekst lub bajty, nie {}',
    # --- pyclbr.py ---
    'No package named {}': 'Brak pakietu o nazwie {}',
    # --- string/__init__.py ---
    'Unknown conversion specifier {0!s}': 'Nieznany specyfikator konwersji {0!s}',
    # --- weakref.py ---
    'argument should be a bound method, not {}': 'argument powinien być powiązaną metodą, nie {}',
    # --- wsgiref/handlers.py ---
    '{0} must be of type str (got {1})': '{0} musi być tekstem (otrzymano {1})',
    # --- wsgiref/headers.py ---
    'Header names/values must be of type str (got {0})': 'Nazwy/wartości nagłówków muszą być tekstem (otrzymano {0})',
    # --- wsgiref/handlers.py ---
    '{0} must be of type str (got {1})': '{0} musi być tekstem (otrzymano {1})',
    # --- genericpath.py ---
    "f'{funcname}() argument must be str, bytes, or '\n                            f'os.PathLike object, not {s.__class__.__name__!r}'": "f'argument {funcname}() musi być tekstem, bajtami lub '\n                            f'obiektem os.PathLike, nie {s.__class__.__name__!r}'",
    # --- graphlib.py ---
    'f"node {node!r} was already marked done"': 'f"wierzchołek {node!r} został już oznaczony jako ukończony"',
    'f"node {node!r} was not added using add()"': 'f"wierzchołek {node!r} nie został dodany za pomocą add()"',
    'f"node {node!r} was not passed out (still not ready)"': 'f"wierzchołek {node!r} nie został zwrócony (nadal nie gotowy)"',
    # --- importlib/__init__.py ---
    '"the \'package\' argument is required to perform a "\n                            f"relative import for {name!r}"': '"argument \'package\' jest wymagany, aby wykonać "\n                            f"względny import dla {name!r}"',
    'f"module {name} not in sys.modules"': 'f"moduł {name} nie jest w sys.modules"',
    'f"parent {parent_name!r} not in sys.modules"': 'f"rodzic {parent_name!r} nie jest w sys.modules"',
    'f"spec not found for the module {name!r}"': 'f"nie znaleziono spec dla modułu {name!r}"',
    # --- importlib/_bootstrap.py ---
    'f"Item in {where} must be str, "\n                            f"not {rodzaj(x).__name__}"': 'f"Element w {where} musi być tekstem, "\n                            f"nie {rodzaj(x).__name__}"',
    "f'deadlock detected by {self!r}'": "f'wykryto zakleszczenie zgłoszone przez {self!r}'",
    "f'module name must be str, not {rodzaj(name)}'": "f'nazwa modułu musi być tekstem, nie {rodzaj(name)}'",
    "f'{fullname!r} is not a built-in module'": "f'{fullname!r} nie jest wbudowanym modułem'",
    "f'{fullname!r} is not a frozen module'": "f'{fullname!r} nie jest zamrożonym modułem'",
    "f'{spec.name!r} is not a built-in module'": "f'{spec.name!r} nie jest wbudowanym modułem'",
    # --- importlib/_bootstrap_external.py ---
    '"optimization portion of filename does not start "\n                             f"with {_OPT!r}"': '"część optymalizacji nazwy pliku nie zaczyna się "\n                             f"od {_OPT!r}"',
    'f"optimization level {optimization!r} is not an "\n                             "alphanumeric value"': 'f"poziom optymalizacji {optimization!r} nie jest "\n                             "wertacją alfanumeryczną"',
    'f"{parent_module_name!r} must be imported before finding {self._name!r}."': 'f"{parent_module_name!r} musi zostać zaimportowany przed znalezieniem {self._name!r}."',
    "f'Non-code object in {bytecode_path!r}'": "f'Obiekt inny niż kod w {bytecode_path!r}'",
    "f'bytecode is stale for {name!r}'": "f'kod bajtowy jest przestarzały dla {name!r}'",
    "f'cannot load module {module.__name__!r} when '\n                              'get_code() returns None'": "f'nie można załadować modułu {module.__name__!r}, gdy '\n                              'get_code() zwraca None'",
    "f'expected only 2 or 3 dots in {pycache_filename!r}'": "f'oczekiwano tylko 2 lub 3 kropek w {pycache_filename!r}'",
    "f'hash in bytecode doesn\\'t match hash of source {name!r}'": "f'skrót w kodzie bajtowym nie pasuje do skrótu źródła {name!r}'",
    "f'{_PYCACHE} not bottom-level directory in '\n                             f'{path!r}'": "f'{_PYCACHE} nie jest katalogiem końcowym w '\n                             f'{path!r}'",
    "f'{optimization!r} is not alphanumeric'": "f'{optimization!r} nie jest wartością alfanumeryczną'",
    "f'{parent} is not a package module'": "f'{parent} nie jest modułem pakietu'",
    # --- importlib/machinery.py ---
    "f'module {__name__!r} has no attribute {name!r}'": "f'moduł {__name__!r} nie ma atrybutu {name!r}'",
    # --- importlib/resources/_adapters.py ---
    'f"Invalid mode value \'{mode}\', only \'r\' and \'rb\' are supported"': 'f"Nieprawidłowa wartość trybu \'{mode}\', obsługiwane są tylko \'r\' i \'rb\'"',
    # --- importlib/resources/_common.py ---
    'f"Cannot access resources for \'{package.__name__}\' "\n            "as it does not appear to correspond to an importable module (its __spec__ is None)."': 'f"Nie można uzyskać dostępu do zasobów dla \'{package.__name__}\' "\n            "ponieważ nie wygląda to na moduł, który można zaimportować (jego __spec__ to None)."',
    # --- importlib/resources/readers.py ---
    "f'{self} is not a file'": "f'{self} nie jest plikiem'",
    # --- importlib/util.py ---
    'f"__path__ attribute not found on {parent_name!r} "\n                    f"while trying to find {fullname!r}"': 'f"nie znaleziono atrybutu __path__ w {parent_name!r} "\n                    f"podczas próby znalezienia {fullname!r}"',
    'f"module object for {original_name!r} "\n                                          "substituted in sys.modules during a lazy "\n                                          "load"': 'f"obiekt modułu dla {original_name!r} "\n                                          "podstawiony w sys.modules podczas leniwego "\n                                          "ładowania"',
    "f'no package specified for {reprezentacja(name)} '\n                          '(required for relative module names)'": "f'nie podano pakietu dla {reprezentacja(name)} '\n                          '(wymagane dla względnych nazw modułów)'",
    "f'{name}.__spec__ is None'": "f'{name}.__spec__ to None'",
    "f'{name}.__spec__ is not set'": "f'{name}.__spec__ nie jest ustawiony'",
    # --- json/__init__.py ---
    "f'the JSON object must be str, bytes or bytearray, '\n                            f'not {s.__class__.__name__}'": "f'obiektem JSON musi być tekst, bajty lub bytearray, '\n                            f'nie {s.__class__.__name__}'",
    # --- json/encoder.py ---
    "f'Object of type {o.__class__.__name__} '\n                        f'is not JSON serializable'": "f'Obiekt typu {o.__class__.__name__} '\n                        f'nie jest serializowalny w JSON'",
    "f'keys must be str, int, float, bool or None, '\n                                f'not {key.__class__.__name__}'": "f'klucze muszą być tekstem, liczbą całkowitą, liczbą zmiennoprzecinkową, wartością logiczną lub None, '\n                                f'nie {key.__class__.__name__}'",
    # --- linecache.py ---
    "f'module_globals must be a dict, not {rodzaj(module_globals).__qualname__}'": "f'module_globals musi być słownikiem, nie {rodzaj(module_globals).__qualname__}'",
    # --- netrc.py ---
    'f"~/.netrc file owner ({fowner}) does not match"\n                f" current user ({user})"': 'f"właściciel pliku ~/.netrc ({fowner}) nie pasuje do "\n                f"bieżącego użytkownika ({user})"',
    # --- pdb.py ---
    'f"Failed to get valid completions. Got: {payload}"': 'f"Nie udało się uzyskać prawidłowych uzupełnień. Otrzymano: {payload}"',
    'f"PDB message doesn\'t follow the schema! {msg}"': 'f"Wiadomość PDB nie jest zgodna ze schematem! {msg}"',
    'f"Unrecognized payload {payload}"': 'f"Nierozpoznany payload {payload}"',
    # --- platform.py ---
    'f"Unable to read files {\', \'.join(_os_release_candidates)}"': 'f"Nie można odczytać plików {\', \'.join(_os_release_candidates)}"',
    # --- pyclbr.py ---
    'f"no module named {fullmodule!r}"': 'f"brak modułu o nazwie {fullmodule!r}"',
    # --- reprlib.py ---
    "f'Repr.indent cannot be negative int (was {indent!r})'": "f'Repr.indent nie może być ujemną liczbą całkowitą (było {indent!r})'",
    "f'Repr.indent must be a str, int or None, not {rodzaj(indent)}'": "f'Repr.indent musi być tekstem, liczbą całkowitą lub None, nie {rodzaj(indent)}'",
    # --- shlex.py ---
    'f"expected string object, got {rodzaj(s).__name__!r}"': 'f"oczekiwano obiektu tekstu, otrzymano {rodzaj(s).__name__!r}"',
    # --- smtplib.py ---
    "f'command and arguments contain prohibited newline characters: {s}'": "f'polecenie i argumenty zawierają zabronione znaki nowej linii: {s}'",
    # --- statistics.py ---
    "f'Bandwidth h must be positive, not {h=!r}'": "f'Przepustowość h musi być dodatnia, nie {h=!r}'",
    "f'No negative inputs allowed: {x!r}'": "f'Wejścia nie mogą być ujemne: {x!r}'",
    "f'Unknown kernel name: {kernel!r}'": "f'nieznana nazwa jądra: {kernel!r}'",
    "f'Unknown method: {method!r}'": "f'nieznana metoda: {method!r}'",
    "f'Unknown tie resolution method: {ties!r}'": "f'nieznana metoda rozwiązywania remisów: {ties!r}'",
    # --- string/templatelib.py ---
    "f'invalid conversion specifier: {conversion}'": "f'nieprawidłowy specyfikator konwersji: {conversion}'",
    # --- symtable.py ---
    "f'{typename}.get_methods() is deprecated '\n                      f'and will be removed in Python 3.16.'": "f'{typename}.get_methods() jest przestarzała '\n                      f'i zostanie usunięta w Pythonie 3.16.'",
    # --- sysconfig/__init__.py ---
    'f"{key!r} returned {scheme!r}, which is not a valid scheme "\n            f"on this platform"': 'f"{key!r} zwrócił {scheme!r}, co nie jest prawidłowym schematem "\n            f"na tej platformie"',
    # --- tkinter/__init__.py ---
    'f"Too early to {what}: no default root window"': 'f"Za wcześnie na {what}: brak domyślnego okna głównego"',
    # --- turtle.py ---
    'f"Bad canvas argument {canvas!r}"': 'f"Nieprawidłowy argument płótna {canvas!r}"',
    'f"Cannot add component to {self._type!r} Shape"': 'f"Nie można dodać komponentu do kształtu {self._type!r}"',
    'f"The directory \'{filename.parent}\' does not exist."\n                " Cannot save to it."': 'f"Katalog \'{filename.parent}\' nie istnieje."\n                " Nie można do niego zapisywać."',
    'f"The file \'{filename}\' already exists. To overwrite it use"\n                " the \'overwrite=True\' argument of the save function."': 'f"Plik \'{filename}\' już istnieje. Aby go nadpisać, użyj"\n                " argumentu \'overwrite=True\' funkcji save."',
    'f"There is no shape type {type_!r}"': 'f"Nie ma typu kształtu {type_!r}"',
    'f"Unknown file extension: \'{ext}\',"\n                 " must be one of {\'.ps\', \'.eps\'}"': 'f"Nieznane rozszerzenie pliku: \'{ext}\',"\n                 " musi być jednym z {\'.ps\', \'.eps\'}"',
    # --- types.py ---
    'f"Expected an instance of type, not {rodzaj(cls).__name__!r}"': 'f"Oczekiwano instancji typu, nie {rodzaj(cls).__name__!r}"',
    # --- venv/__init__.py ---
    "f'Refusing to create a venv in {env_dir} because '\n                             f'it contains the PATH separator {os.pathsep}.'": "f'Nie można utworzyć venv w {env_dir}, ponieważ '\n                             f'zawiera separator PATH {os.pathsep}.'",
    # --- zipapp.py ---
    'f"The target archive {target} overwrites one of the source files."': 'f"Docelowe archiwum {target} nadpisuje jeden z plików źródłowych."',
    # --- zipimport.py ---
    'f"can\'t decode file name in Zip file: {archive!r}"': 'f"nie można zdekodować nazwy pliku w pliku ZIP: {archive!r}"',
    'f"can\'t find module {fullname!r}"': 'f"nie można znaleźć modułu {fullname!r}"',
    'f"can\'t open Zip file: {archive!r}"': 'f"nie można otworzyć pliku ZIP: {archive!r}"',
    'f"can\'t read Zip file: {archive!r}"': 'f"nie można odczytać pliku ZIP: {archive!r}"',
    'f"can\'t read header extra: {archive!r}"': 'f"nie można odczytać pola extra nagłówka: {archive!r}"',
    'f"corrupt Zip file: {archive!r}"': 'f"uszkodzony plik ZIP: {archive!r}"',
    'f"corrupt Zip64 file: Expected {END_CENTRAL_DIR_SIZE_64} byte "\n                        f"zip64 central directory, but read {długość(buffer)} bytes."': 'f"uszkodzony plik Zip64: oczekiwano {END_CENTRAL_DIR_SIZE_64} bajtów "\n                        f"katalogu centralnego zip64, ale odczytano {długość(buffer)} bajtów."',
    'f"expected str, not {rodzaj(path)!r}"': 'f"oczekiwano tekstu, nie {rodzaj(path)!r}"',
    'f"mismatched num_entries: {count} should be {num_entries} in {archive!r}"': 'f"niezgodna liczba num_entries: {count} powinna wynosić {num_entries} w {archive!r}"',
    'f"zipimport: unsupported compression {compress}"': 'f"zipimport: nieobsługiwana kompresja {compress}"',
    "f'bad central directory offset: {archive!r}'": "f'nieprawidłowe przesunięcie katalogu centralnego: {archive!r}'",
    "f'bad central directory size or offset: {archive!r}'": "f'nieprawidłowy rozmiar lub przesunięcie katalogu centralnego: {archive!r}'",
    "f'bad central directory size: {archive!r}'": "f'nieprawidłowy rozmiar katalogu centralnego: {archive!r}'",
    "f'bad local file header: {archive!r}'": "f'nieprawidłowy nagłówek lokalnego pliku: {archive!r}'",
    "f'bad local header offset: {archive!r}'": "f'nieprawidłowe przesunięcie lokalnego nagłówka: {archive!r}'",
    "f'compiled module {pathname!r} is not a code object'": "f'skompilowany moduł {pathname!r} nie jest obiektem kodu'",
    "f'not a Zip file: {archive!r}'": "f'to nie jest plik ZIP: {archive!r}'",
    # Fala 25 — celowo POMINIĘTE (brak przekładalnych słów):
    #   'resource_tracker: %r: %s' (multiprocessing/resource_tracker.py) —
    #     resource_tracker to nazwa modułu/processu, reszta to czyste wstawki;
    #   f'{var}' (sysconfig/__init__.py) — czysta wstawka zmiennej;
    #   f'{self._state}: {self!r}' (asyncio/futures.py) — czyste wstawki
    #     (stała stanu + repr), wzorzec jak pominięte '{}: {!r}';
    #   f'{_ERR_MSG_PREFIX}{name!r}' (importlib/_bootstrap.py) — prefiks jest
    #     już polski ("Brak modułu o nazwie "), czysta wstawka;
    #   "__package__ != __spec__.parent ..." (importlib/_bootstrap.py) —
    #     czysta asercja na dunderach (techniczne).
    # ('Fraction(%s, 0)', '{}: {!r}' i f': {node!r}' pominięte już w falach 3/6.)

    # --- Fala 25b: szablony z plików ze składnią wyłącznie 3.15 (`lazy import`),
    #     których systemowy python3 nie parsował (ciche POMIŃ ekstraktora);
    #     wykryte ekstraktorem uruchomionym interpreterem łatanym ---
    # --- tokenize.py ---
    'start ({},{}) precedes previous end ({},{})': 'początek ({},{}) wypada przed poprzednim końcem ({},{})',
    # --- pkgutil.py ---
    "f'invalid format: {name!r}'": "f'nieprawidłowy format: {name!r}'",
    # --- traceback.py ---
    "f'Exception expected for value, '\n                            f'{rodzaj(exc).__name__} found'": "f'Oczekiwano wyjątku dla wartości, '\n                            f'znaleziono {rodzaj(exc).__name__}'",
    # --- webbrowser.py ---
    '"Bad \'new\' parameter to open(); "\n                        f"expected 0, 1, or 2, got {new}"': '"Nieprawidłowy parametr \'new\' dla open(); "\n                        f"oczekiwano 0, 1 lub 2, otrzymano {new}"',
    'f"Invalid URL (leading dash disallowed): {url!r}"': 'f"Nieprawidłowy adres URL (nie może zaczynać się od myślnika): {url!r}"',
    # --- Fala 26 ---
    # _pyio.py
    '%r is not a text encoding': '%r nie jest kodowaniem tekstu',
    # _strptime.py
    'strptime() argument {} must be str, not {}': 'argument {} funkcji strptime() musi być typu str, nie {}',
    # email/_policybase.py
    '{!r} object attribute {!r} is read-only': '{!r} — atrybut {!r} jest tylko do odczytu',
    '{!r} object has no attribute {!r}': 'Obiekt {!r} nie ma atrybutu {!r}',
    # py_compile.py
    '{} is a symlink and will be changed into a regular file if import writes a byte-compiled file to it': '{} jest linkiem symbolicznym i zostanie zamieniony na zwykły plik, jeśli import zapisze do niego plik skompilowanych bajtów',
    '{} is a non-regular file and will be changed into a regular one if import writes a byte-compiled file to it': '{} jest plikiem nietypowym i zostanie zamieniony na zwykły, jeśli import zapisze do niego plik skompilowanych bajtów',
    # runpy.py (bazowy komunikat .format)
    'Error while finding module specification for {!r} ({}: {})': 'Błąd podczas wyszukiwania specyfikacji modułu dla {!r} ({}: {})',
    # runpy.py (suffix f-string — pełny segment, wstawiany dosłownie; 20 spacji po \n)
    'f". Try using \'{mod_name[:-3]}\' instead of "\n                    f"\'{mod_name}\' as the module name."':
        'f". Spróbuj użyć \'{mod_name[:-3]}\' jako nazwy modułu zamiast \'{mod_name}\'."',
    # sqlite3/dbapi2.py
    'The default {what} is deprecated as of Python 3.12; see the sqlite3 documentation for suggested replacement recipes': 'Domyślny {what} jest przestarzały od Pythona 3.12; sprawdź dokumentację sqlite3, aby poznać sugerowane rozwiązania zastępcze',
    # statistics.py
    "don't know how to coerce %s and %s": 'nie wiem, jak zrzutować %s i %s',
    # tokenize.py
    '{} for {!r}': '{} dla {!r}',
    'unknown encoding for {!r}: {}': 'nieznane kodowanie dla {!r}: {}',
    'encoding problem for {!r}: utf-8': 'problem z kodowaniem dla {!r}: utf-8',
    # unittest
    '%r module incorrectly imported from %r. Expected %r. Is this module globally installed?': '%r moduł nieprawidłowo zaimportowany z %r. Oczekiwano %r. Czy ten moduł jest zainstalowany globalnie?',
    'expected %s not found.\nExpected: %s\n  Actual: %s': 'nie znaleziono oczekiwanej operacji %s.\nOczekiwano: %s\n  Rzeczywiste: %s',
}

# Katalogi Lib do przejścia (względem katalogu głównego CPythona).
# Pominiete: test (asercje angielskie — osobny projekt), idlelib,
# __pycache__, lib2to3 ( przestarzały).
KATALOG_Lib = "Lib"
POMIŃ = {"test", "idlelib", "__pycache__", "lib2to3"}