"""Słownik tłumaczeń komunikatów błędów i pomocy (faza 6 + 8).

Klucze to pełne literały (po odszyfrowaniu sekwencji C), wartości to
tłumaczenia zgodne ze słownictwem z `TRANSLATION.md` (§7, §7.1, §8).
Używany przez `tlumacz_komunikaty.py`.

Zasady (INSTRUCTION.md, faza 6):
- specyfikatory formatu (%s, %d, %zd, %U, %S, %R, %%.200s, ...) muszą
  zostać zachowane 1:1 (liczba i kolejność) — sprawdza `tlumacz_komunikaty.py`,
- słowa kluczowe w komunikatach nazywamy po polsku ('jeśli', 'dla', 'zwróć', ...),
- literały składane (fragmenty) są celowo pomijane — tłumaczymy tylko całości.
"""

# ---------------------------------------------------------------------------
# Faza 6A — komunikaty składni w Grammar/python.gram (123 pozycje)
# ---------------------------------------------------------------------------
GRAMATYKA = {
    "'%s' is an illegal expression for augmented assignment":
        "'%s' jest niedozwolonym wyrażeniem dla przypisania złożonego",
    "'elif' block follows an 'else' block":
        "blok 'albo_jeśli' występuje po bloku 'inaczej'",
    "'in' expected after for-loop variables":
        "oczekiwano 'wewnątrz' po zmiennych pętli 'dla'",
    "'not' after an operator must be parenthesized":
        "'nie' po operatorze musi być ujęte w nawiasy",
    "* may appear only once":
        "* może pojawić się tylko raz",
    "/ may appear only once":
        "/ może pojawić się tylko raz",
    "/ must be ahead of *":
        "/ musi występować przed *",
    "Cannot have two type comments on def":
        "nie można mieć dwóch komentarzy typu przy 'definiuj'",
    "Did you mean to use 'from ... import ...' instead?":
        "czy chodziło o użycie 'od ... importuj ...'?",
    "Expected one or more names after 'import'":
        "oczekiwano jednej lub więcej nazw po 'importuj'",
    "Function parameters cannot be parenthesized":
        "parametry funkcji nie mogą być ujęte w nawiasy",
    "Generator expression must be parenthesized":
        "wyrażenie generatora musi być ujęte w nawiasy",
    "Invalid star expression":
        "nieprawidłowe wyrażenie z gwiazdką",
    "Lambda expression parameters cannot be parenthesized":
        "parametry wyrażenia lambda nie mogą być ujęte w nawiasy",
    "Missing parentheses in call to '%U'. Did you mean %U(...)?" :
        "brakuje nawiasów w wywołaniu '%U'. Czy chodziło o %U(...)?",
    "Type parameter list cannot be empty":
        "lista parametrów typu nie może być pusta",
    "assignment to yield expression not possible":
        "nie można przypisać do wyrażenia 'wydaj'",
    "at least one parameter must precede /":
        "co najmniej jeden parametr musi występować przed /",
    "bare * has associated type comment":
        "goła * ma powiązany komentarz typu",
    "cannot assign to %s":
        "nie można przypisać do %s",
    "cannot assign to %s here. Maybe you meant '==' instead of '='?":
        "nie można przypisać do %s tutaj. Może chodziło o '==' zamiast '='?",
    "cannot assign to iterable argument unpacking":
        "nie można przypisać do rozpakowania argumentu iterowalnego",
    "cannot assign to keyword argument unpacking":
        "nie można przypisać do rozpakowania argumentów nazwanych",
    "cannot have both 'except' and 'except*' on the same 'try'":
        "nie można mieć jednocześnie 'wyjąwszy' i 'wyjąwszy*' w tym samym 'spróbuj'",
    "cannot mix t-string literals with string or bytes literals":
        "nie można mieszać literałów t-string z literałami tekstu lub bajtów",
    "cannot unpack only part of a conditional expression":
        "nie można rozpakować tylko części wyrażenia warunkowego",
    "cannot use %s as import target":
        "nie można użyć %s jako celu importu",
    "cannot use %s as pattern target":
        "nie można użyć %s jako celu wzorca",
    "cannot use '_' as a target":
        "nie można użyć '_' jako celu",
    "cannot use a starred expression in a dictionary key":
        "nie można użyć wyrażenia z gwiazdką w kluczu słownika",
    "cannot use a starred expression in a dictionary value":
        "nie można użyć wyrażenia z gwiazdką w wartości słownika",
    "cannot use assignment expressions with %s":
        "nie można użyć wyrażeń z przypisaniem z %s",
    "cannot use bound with ParamSpec":
        "nie można użyć bound z ParamSpec",
    "cannot use bound with TypeVarTuple":
        "nie można użyć bound z TypeVarTuple",
    "cannot use constraints with ParamSpec":
        "nie można użyć ograniczeń z ParamSpec",
    "cannot use constraints with TypeVarTuple":
        "nie można użyć ograniczeń z TypeVarTuple",
    "cannot use dict unpacking here":
        "tutaj nie można użyć rozpakowania słownika",
    "cannot use dict unpacking in a dictionary key":
        "nie można użyć rozpakowania słownika w kluczu słownika",
    "cannot use dict unpacking in a dictionary value":
        "nie można użyć rozpakowania słownika w wartości słownika",
    "cannot use dict unpacking in generator expression":
        "nie można użyć rozpakowania słownika w wyrażeniu generatora",
    "cannot use dict unpacking in list comprehension":
        "nie można użyć rozpakowania słownika w wyrażeniu składowym listy",
    "cannot use dict unpacking on only part of a conditional expression":
        "nie można użyć rozpakowania słownika tylko na części wyrażenia warunkowego",
    "cannot use double starred expression here":
        "tutaj nie można użyć wyrażenia z podwójną gwiazdką",
    "cannot use except statement with %s":
        "nie można użyć instrukcji 'wyjąwszy' z %s",
    "cannot use except* statement with %s":
        "nie można użyć instrukcji 'wyjąwszy*' z %s",
    "cannot use named expression without parentheses here":
        "tutaj nie można użyć wyrażenia nazwanego bez nawiasów",
    "cannot use starred expression here":
        "tutaj nie można użyć wyrażenia z gwiazdką",
    "case statement must be inside match statement":
        "instrukcja 'przypadek' musi znajdować się wewnątrz instrukcji 'dopasuj'",
    "did you forget an expression after 'from'?":
        "czy zapomniano wyrażenia po 'od'?",
    "did you forget an expression between 'raise' and 'from'?":
        "czy zapomniano wyrażenia między 'podnieś' a 'od'?",
    "did you forget parentheses around the comprehension target?":
        "czy zapomniano nawiasów wokół celu wyrażenia składowego?",
    "double star pattern must be the last (right-most) subpattern in the mapping pattern":
        "wzorzec z podwójną gwiazdką musi być ostatnim (najbardziej prawym) podwzorcem we wzorcu mapowania",
    "expected ':'":
        "oczekiwano ':'",
    "expected 'else' after 'if' expression":
        "oczekiwano 'inaczej' po wyrażeniu 'jeśli'",
    "expected 'except' or 'finally' block":
        "oczekiwano bloku 'wyjąwszy' lub 'w_końcu'",
    "expected an indented block":
        "oczekiwano wciętego bloku",
    "expected an indented block after 'case' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'przypadek' w linii %d",
    "expected an indented block after 'elif' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'albo_jeśli' w linii %d",
    "expected an indented block after 'else' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'inaczej' w linii %d",
    "expected an indented block after 'except' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'wyjąwszy' w linii %d",
    "expected an indented block after 'except*' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'wyjąwszy*' w linii %d",
    "expected an indented block after 'finally' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'w_końcu' w linii %d",
    "expected an indented block after 'for' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'dla' w linii %d",
    "expected an indented block after 'if' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'jeśli' w linii %d",
    "expected an indented block after 'match' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'dopasuj' w linii %d",
    "expected an indented block after 'try' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'spróbuj' w linii %d",
    "expected an indented block after 'while' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'dopóki' w linii %d",
    "expected an indented block after 'with' statement on line %d":
        "oczekiwano wciętego bloku po instrukcji 'przy' w linii %d",
    "expected an indented block after class definition on line %d":
        "oczekiwano wciętego bloku po definicji klasy w linii %d",
    "expected an indented block after function definition on line %d":
        "oczekiwano wciętego bloku po definicji funkcji w linii %d",
    "expected argument value expression":
        "oczekiwano wyrażenia wartości argumentu",
    "expected comma between / and *":
        "oczekiwano przecinka między / a *",
    "expected default value expression":
        "oczekiwano wyrażenia wartości domyślnej",
    "expected expression after 'else', but statement is given":
        "oczekiwano wyrażenia po 'inaczej', ale podano instrukcję",
    "expected expression before 'if', but statement is given":
        "oczekiwano wyrażenia przed 'jeśli', ale podano instrukcję",
    "expected one or more exception types":
        "oczekiwano jednego lub więcej typów wyjątków",
    'expression cannot contain assignment, perhaps you meant \\"==\\"?':
        'wyrażenie nie może zawierać przypisania, może chodziło o \\"==\\"?',
    "expression expected after dictionary key and ':'":
        "oczekiwano wyrażenia po kluczu słownika i ':'",
    "f-string: expecting '!', or ':', or '}'":
        "f-string: oczekiwano '!', ':' lub '}'",
    "f-string: expecting ':' or '}'":
        "f-string: oczekiwano ':' lub '}'",
    "f-string: expecting '=', or '!', or ':', or '}'":
        "f-string: oczekiwano '=', '!', ':' lub '}'",
    "f-string: expecting '}'":
        "f-string: oczekiwano '}'",
    "f-string: expecting '}', or format specs":
        "f-string: oczekiwano '}' lub specyfikacji formatu",
    "f-string: expecting a valid expression after '{'":
        "f-string: oczekiwano prawidłowego wyrażenia po '{'",
    "f-string: invalid conversion character":
        "f-string: nieprawidłowy znak konwersji",
    "f-string: lambda expressions are not allowed without parentheses":
        "f-string: wyrażenia lambda niedozwolone bez nawiasów",
    "f-string: missing conversion character":
        "f-string: brakuje znaku konwersji",
    "f-string: valid expression required before '!'":
        "f-string: wymagane prawidłowe wyrażenie przed '!'",
    "f-string: valid expression required before ':'":
        "f-string: wymagane prawidłowe wyrażenie przed ':'",
    "f-string: valid expression required before '='":
        "f-string: wymagane prawidłowe wyrażenie przed '='",
    "f-string: valid expression required before '}'":
        "f-string: wymagane prawidłowe wyrażenie przed '}'",
    "illegal target for annotation":
        "niedozwolony cel dla adnotacji",
    "invalid double starred expression. Did you forget to wrap the conditional expression in parentheses?":
        "nieprawidłowe wyrażenie z podwójną gwiazdką. Czy zapomniano ująć wyrażenia warunkowego w nawiasy?",
    "invalid starred expression. Did you forget to wrap the conditional expression in parentheses?":
        "nieprawidłowe wyrażenie z gwiazdką. Czy zapomniano ująć wyrażenia warunkowego w nawiasy?",
    "invalid syntax.  Maybe you meant '!=' instead of '<>'?":
        "nieprawidłowa składnia. Może chodziło o '!=' zamiast '<>'?",
    "invalid syntax. Is this intended to be part of the string?":
        "nieprawidłowa składnia. Czy miało to być część tekstu?",
    "invalid syntax. Maybe you meant '==' or ':=' instead of '='?":
        "nieprawidłowa składnia. Może chodziło o '==' lub ':=' zamiast '='?",
    "iterable argument unpacking follows keyword argument unpacking":
        "rozpakowanie argumentu iterowalnego występuje po rozpakowaniu argumentów nazwanych",
    "multiple exception types must be parenthesized when using 'as'":
        "wiele typów wyjątków musi być ujętych w nawiasy przy użyciu 'jako'",
    "named parameters must follow bare *":
        "parametry nazwane muszą występować po gołej *",
    "only single target (not %s) can be annotated":
        "tylko pojedynczy cel (nie %s) może mieć adnotację",
    "only single target (not tuple) can be annotated":
        "tylko pojedynczy cel (nie krotka) może mieć adnotację",
    "parameter without a default follows parameter with a default":
        "parametr bez wartości domyślnej występuje po parametrze z wartością domyślną",
    "parameters cannot follow var-keyword parameter":
        "parametry nie mogą występować po parametrze var-keyword",
    "positional patterns follow keyword patterns":
        "wzorce pozycyjne występują po wzorcach nazwanych",
    "t-string: expecting '!', or ':', or '}'":
        "t-string: oczekiwano '!', ':' lub '}'",
    "t-string: expecting ':' or '}'":
        "t-string: oczekiwano ':' lub '}'",
    "t-string: expecting '=', or '!', or ':', or '}'":
        "t-string: oczekiwano '=', '!', ':' lub '}'",
    "t-string: expecting '}'":
        "t-string: oczekiwano '}'",
    "t-string: expecting '}', or format specs":
        "t-string: oczekiwano '}' lub specyfikacji formatu",
    "t-string: expecting a valid expression after '{'":
        "t-string: oczekiwano prawidłowego wyrażenia po '{'",
    "t-string: invalid conversion character":
        "t-string: nieprawidłowy znak konwersji",
    "t-string: lambda expressions are not allowed without parentheses":
        "t-string: wyrażenia lambda niedozwolone bez nawiasów",
    "t-string: missing conversion character":
        "t-string: brakuje znaku konwersji",
    "t-string: valid expression required before '!'":
        "t-string: wymagane prawidłowe wyrażenie przed '!'",
    "t-string: valid expression required before ':'":
        "t-string: wymagane prawidłowe wyrażenie przed ':'",
    "t-string: valid expression required before '='":
        "t-string: wymagane prawidłowe wyrażenie przed '='",
    "t-string: valid expression required before '}'":
        "t-string: wymagane prawidłowe wyrażenie przed '}'",
    "the last 'with' item has a trailing comma":
        "ostatni element 'przy' ma przecinek na końcu",
    "trailing comma not allowed without surrounding parentheses":
        "przecinek na końcu niedozwolony bez otaczających nawiasów",
    "use 'lazy from ... ' instead of 'from ... lazy import'":
        "użyj 'leniwy od ... importuj ...' zamiast 'od ... leniwy importuj'",
    "var-keyword parameter cannot have default value":
        "parametr var-keyword nie może mieć wartości domyślnej",
    "var-positional parameter cannot have default value":
        "parametr var-positional nie może mieć wartości domyślnej",
}

# ---------------------------------------------------------------------------
# Faza 6B — komunikaty runtime w jądrze C
# ---------------------------------------------------------------------------
C_KOMUNIKATY = {
    # --- Parser / składnia (pegen, lexer) ---
    "invalid syntax": "nieprawidłowa składnia",
    "unexpected indent": "nieoczekiwane wcięcie",
    "unindent does not match any outer indentation level":
        "wcięcie nie odpowiada żadnemu zewnętrznemu poziomowi wcięcia",
    "unexpected EOF while parsing":
        "nieoczekiwany koniec pliku podczas analizowania",
    "unexpected EOF in multi-line statement":
        "nieoczekiwany koniec pliku w wieloliniowej instrukcji",
    "'%c' was never closed":
        "'%c' nigdy nie został zamknięty",
    "Parser stack overflowed - Python source too complex to parse":
        "przepełnienie stosu parsera - kod źródłowy Pythona zbyt złożony, aby go sparsować",
    "Parser column offset overflow - source line is too big":
        "przepełnienie offsetu kolumny parsera - linia źródłowa jest za duża",
    "error at start before reading any input":
        "błąd na starcie przed odczytaniem jakiegokolwiek wejścia",
    "unmatched '%c'":
        "niedopasowany '%c'",
    "invalid token":
        "nieprawidłowy token",
    "inconsistent use of tabs and spaces in indentation":
        "niekonsekwentne używanie tabulatorów i spacji w wcięciu",
    "too many levels of indentation":
        "za dużo poziomów wcięcia",
    "unexpected character after line continuation character":
        "nieoczekiwany znak po znaku kontynuacji wiersza",
    "unknown parsing error":
        "nieznany błąd analizowania",
    "unexpected unindent":
        "nieoczekiwane odwcięcie",
    "unicode error":
        "błąd Unicode",
    "value error":
        "błąd wartości",
    "%c-string: newlines are not allowed in format specifiers for single quoted %c-strings":
        "%c-string: nowe linie niedozwolone w specyfikacjach formatu dla %c-stringów pojedynczego cytatu",
    "%c-string: unmatched '%c'":
        "%c-string: niedopasowany '%c'",
    "%c-string: expecting '}'":
        "%c-string: oczekiwano '}'",
    "%c-string: single '}' is not allowed":
        "%c-string: pojedynczy '}' niedozwolony",
    "%c-string: expressions nested too deeply":
        "%c-string: wyrażenia zbyt głęboko zagnieżdżone",
    "invalid %s literal":
        "nieprawidłowy literał %s",
    "invalid character '%c' (U+%04X)":
        "nieprawidłowy znak '%c' (U+%04X)",
    "invalid non-printable character U+%04X":
        "nieprawidłowy niedrukowalny znak U+%04X",
    "invalid decimal literal":
        "nieprawidłowy literał dziesiętny",
    "invalid binary literal":
        "nieprawidłowy literał binarny",
    "invalid octal literal":
        "nieprawidłowy literał ósemkowy",
    "invalid hexadecimal literal":
        "nieprawidłowy literał szesnastkowy",
    "invalid digit '%c' in binary literal":
        "nieprawidłowa cyfra '%c' w literale binarnym",
    "invalid digit '%c' in octal literal":
        "nieprawidłowa cyfra '%c' w literale ósemkowym",
    "too many nested parentheses":
        "za dużo zagnieżdżonych nawiasów",
    "too many nested f-strings or t-strings":
        "za dużo zagnieżdżonych f-stringów lub t-stringów",
    "unterminated string literal (detected at line %d)":
        "niezamknięty literał tekstu (wykryto w linii %d)",
    "unterminated triple-quoted string literal":
        "niezamknięty potrojony literał tekstu",
    "unterminated triple-quoted %c-string literal":
        "niezamknięty potrojony literał %c-string",
    "source code cannot contain null bytes":
        "kod źródłowy nie może zawierać bajtów null",
    "source code string cannot contain null bytes":
        "tekst kodu źródłowego nie może zawierać bajtów null",
    "EOF in multi-line statement":
        "koniec pliku w wieloliniowej instrukcji",

    # --- Wywołania funkcji (ceval, getargs) ---
    "%U() got an unexpected keyword argument '%S'":
        "%U() otrzymał nieoczekiwany argument nazwany '%S'",
    "%U() got an unexpected keyword argument '%S'. Did you mean '%S'?":
        "%U() otrzymał nieoczekiwany argument nazwany '%S'. Czy chodziło o '%S'?",
    "%U() got multiple values for argument '%S'":
        "%U() otrzymał wiele wartości dla argumentu '%S'",
    "%U() keywords must be strings":
        "argumenty nazwane funkcji %U muszą być tekstami",
    "%U() missing %zd required %s argument%s: %U":
        "%U() brakuje %zd wymaganych argumentów %s: %U",
    "%U() takes %U positional argument%s but %zd%U %s given":
        "%U() przyjmuje %U argumentów pozycyjnych, ale podano %zd%U",
    "%V got multiple values for keyword argument '%S'":
        "%V otrzymał wiele wartości dla argumentu nazwanego '%S'",
    " Did you mean '%S'?":
        " Czy chodziło o '%S'?",
    "keyword argument repeated: %U":
        "argument nazwany powtórzony: %U",
    "%s() iterable argument is empty":
        "iteracyjny argument funkcji %s() jest pusty",
    "maximum recursion depth exceeded":
        "przekroczono maksymalną głębokość rekurencji",
    "Stack overflow (used %d kB)%s":
        "przepełnienie stosu (użyto %d kB)%s",
    "stack_size must be at least %zu bytes":
        "stack_size musi wynosić co najmniej %zu bajtów",
    "depth must be >= 0":
        "depth musi być >= 0",
    "coroutine is being awaited already":
        "ta korutyna jest już oczekiwana",
    "__import__ not found":
        "nie znaleziono __import__",
    "__lazy_import__ not found":
        "nie znaleziono __lazy_import__",
    "no locals found":
        "nie znaleziono zmiennych lokalnych",
    "frame does not exist":
        "ramka nie istnieje",
    "Value after * must be an iterable, not %.200s":
        "wartość po * musi być iterowalna, nie %.200s",
    "Value after ** must be a mapping, not %T":
        "wartość po ** musi być mapowaniem, nie %T",
    "slice indices must be integers or ":
        "indeksy wycinka muszą być liczbami całkowitymi lub ",
    "mapping pattern checks duplicate key (%R)":
        "wzorzec mapowania sprawdza zduplikowany klucz (%R)",

    # --- Rozpakowywanie ---
    "cannot unpack non-iterable %.200s object":
        "nie można rozpakować obiektu %.200s, który nie jest iterowalny",
    "not enough values to unpack (expected %d)":
        "za mało wartości do rozpakowania (oczekiwano %d)",
    "not enough values to unpack (expected at least %d, got %zd)":
        "za mało wartości do rozpakowania (oczekiwano co najmniej %d, otrzymano %zd)",
    "too many values to unpack (expected %d)":
        "za dużo wartości do rozpakowania (oczekiwano %d)",
    "too many values to unpack (expected %d, got %zd)":
        "za dużo wartości do rozpakowania (oczekiwano %d, otrzymano %zd)",
    "multiple starred expressions in assignment":
        "wiele wyrażeń z gwiazdką w przypisaniu",
    "multiple starred expressions in sequence pattern":
        "wiele wyrażeń z gwiazdką we wzorcu sekwencji",
    "starred assignment target must be in a list or tuple":
        "cel przypisania z gwiazdką musi być w liście lub krotce",

    # --- Typy i atrybuty ---
    "'%.100s' object has no attribute '%U'":
        "obiekt '%.100s' nie ma atrybutu '%U'",
    "'%.100s' object attribute '%U' is read-only":
        "obiekt '%.100s' ma atrybut '%U' tylko do odczytu",
    "'%.200s' object is not iterable":
        "obiekt '%.200s' nie jest iterowalny",
    "'%.200s' object is not an iterator":
        "obiekt '%.200s' nie jest iteratorem",
    "'%.200s' object is not an async iterator":
        "obiekt '%.200s' nie jest asynchronicznym iteratorem",
    "'%s' not supported between instances of '%.100s' and '%.100s'":
        "'%s' nie jest obsługiwane między '%.100s' a '%.100s'",
    "unhashable type: '%.200s'":
        "typ niepodlegający haszowaniu: '%.200s'",
    "attribute name must be string, not '%.200s'":
        "nazwa atrybutu musi być tekstem, nie '%.200s'",
    "cannot delete __dict__":
        "nie można usunąć __dict__",
    "object does not provide __dir__":
        "obiekt nie udostępnia __dir__",
    "NoneType takes no arguments":
        "NoneType nie przyjmuje argumentów",
    "NotImplementedType takes no arguments":
        "NotImplementedType nie przyjmuje argumentów",
    "NotImplemented should not be used in a boolean context":
        "NotImplemented nie powinna być używana w kontekście logicznym",
    "%T.__str__() must return a str, not %T":
        "%T.__str__() musi zwrócić tekst, nie %T",
    "%T.__repr__() must return a str, not %T":
        "%T.__repr__() musi zwrócić tekst, nie %T",
    "%T.__bytes__() must return a bytes, not %T":
        "%T.__bytes__() musi zwrócić bajty, nie %T",
    "%T.__float__() must return a float, not %T":
        "%T.__float__() musi zwrócić liczbę zmiennoprzecinkową, nie %T",
    "%T.__complex__() must return a complex, not %T":
        "%T.__complex__() musi zwrócić liczbę zespoloną, nie %T",
    "__mro_entries__ must return a tuple":
        "__mro_entries__ musi zwrócić krotkę",
    "vars() argument must have __dict__ attribute":
        "argument vars() musi mieć atrybut __dict__",

    # --- Zmienne (symtable, codegen, ceval_macros) ---
    "name '%.200s' is not defined":
        "nazwa '%.200s' nie jest zdefiniowana",
    "cannot access local variable '%s' where it is not associated with a value":
        "nie można uzyskać dostępu do zmiennej lokalnej '%s', ponieważ nie jest ona powiązana z żadną wartością",
    "cannot access free variable '%s' where it is not associated with a value":
        "nie można uzyskać dostępu do zmiennej swobodnej '%s', ponieważ nie jest ona powiązana z żadną wartością",
    " in enclosing scope":
        " w otaczającym zakresie",
    "local variable '%R' is not defined":
        "lokalna zmienna '%R' nie jest zdefiniowana",
    "'return' outside function":
        "'zwróć' poza funkcją",
    "'yield' outside function":
        "'wydaj' poza funkcją",
    "'yield from' outside function":
        "'wydaj z' poza funkcją",
    "'yield from' inside async function":
        "'wydaj z' wewnątrz funkcji asynchronicznej",
    "'return' with value in async generator":
        "'zwróć' z wartością w asynchronicznym generatorze",
    "'break' outside loop":
        "'przerwij' poza pętlą",
    "'continue' not properly in loop":
        "'kontynuuj' nie jest poprawnie umieszczony w pętli",
    "'await' outside function":
        "'czekaj' poza funkcją",
    "'await' outside async function":
        "'czekaj' poza funkcją asynchroniczną",
    "'yield' inside list comprehension":
        "'wydaj' wewnątrz wyrażenia składowego listy",
    "'break', 'continue' and 'return' cannot appear in an except* block":
        "'przerwij', 'kontynuuj' i 'zwróć' nie mogą występować w bloku 'wyjąwszy*'",
    "default 'except:' must be last":
        "goły 'wyjąwszy:' musi być ostatni",
    "cannot assign to __debug__":
        "nie można przypisać do __debug__",
    "cannot delete __debug__":
        "nie można usunąć __debug__",
    "name '%U' is nonlocal and global":
        "nazwa '%U' jest jednocześnie 'nielokalnie' i 'globalnie'",
    "name '%U' is parameter and global":
        "nazwa '%U' jest parametrem oraz zadeklarowana 'globalnie'",
    "name '%U' is parameter and nonlocal":
        "nazwa '%U' jest parametrem oraz zadeklarowana 'nielokalnie'",
    "name '%U' is assigned to before global declaration":
        "nazwa '%U' jest przypisana przed deklaracją 'globalnie'",
    "name '%U' is assigned to before nonlocal declaration":
        "nazwa '%U' jest przypisana przed deklaracją 'nielokalnie'",
    "name '%U' is used prior to global declaration":
        "nazwa '%U' jest użyta przed deklaracją 'globalnie'",
    "name '%U' is used prior to nonlocal declaration":
        "nazwa '%U' jest użyta przed deklaracją 'nielokalnie'",
    "no binding for nonlocal '%U' found":
        "nie znaleziono powiązania dla 'nielokalnie %U'",
    "nonlocal declaration not allowed at module level":
        "deklaracja 'nielokalnie' niedozwolona na poziomie modułu",
    "nonlocal binding not allowed for type parameter '%U'":
        "powiązanie 'nielokalnie' niedozwolone dla parametru typu '%U'",
    "private identifier too large to be mangled":
        "prywatny identyfikator za duży, aby podlegać maskowaniu",
    "from __future__ imports must occur at the beginning of the file":
        "importy z __future__ muszą występować na początku pliku",
    "lazy %s not allowed inside classes":
        "leniwe %s niedozwolone wewnątrz klas",
    "lazy %s not allowed inside functions":
        "leniwe %s niedozwolone wewnątrz funkcji",
    "lazy %s not allowed inside try/except blocks":
        "leniwe %s niedozwolone wewnątrz bloków spróbuj/wyjąwszy",
    "lazy from ... import * is not allowed":
        "leniwe od ... importuj * niedozwolone",
    "cannot lazy import *":
        "nie można leniwie importować *",
    "lazy imports only allowed in module scope":
        "leniwe importy dozwolone tylko w zakresie modułu",
    "multiple assignments to name %R in pattern":
        "wiele przypisań do nazwy %R we wzorcu",
    "cannot use starred expression here":
        "tutaj nie można użyć wyrażenia z gwiazdką",
    "alternative patterns bind different names":
        "alternatywne wzorce wiążą różne nazwy",
    "invalid symbol":
        "nieprawidłowy symbol",
    "unknown symbol table entry":
        "nieznany wpis tablicy symboli",
    "no symtable":
        "brak tablicy symboli",
    "BUG: internal directive bookkeeping broken":
        "BŁĄD: wewnętrzna evidencja dyrektyw uszkodzona",
    "unrecognized conversion character %d":
        "nierozpoznany znak konwersji %d",
    "assignment expression within a comprehension cannot be used in a class body":
        "wyrażenie z przypisaniem wewnątrz wyrażenia składowego nie może być użyte w ciele klasy",
    "assignment expression within a comprehension cannot be used in a TypeVar bound":
        "wyrażenie z przypisaniem wewnątrz wyrażenia składowego nie może być użyte w ograniczeniu TypeVar",
    "assignment expression within a comprehension cannot be used in a type alias":
        "wyrażenie z przypisaniem wewnątrz wyrażenia składowego nie może być użyte w aliasie typu",
    "assignment expression within a comprehension cannot be used within the definition of a generic":
        "wyrażenie z przypisaniem wewnątrz wyrażenia składowego nie może być użyte w definicji typu generycznego",
    "assignment expression cannot rebind comprehension iteration variable '%U'":
        "wyrażenie z przypisaniem nie może ponownie wiązać zmiennej iteracji wyrażenia składowego '%U'",
    "comprehension inner loop cannot rebind assignment expression target '%U'":
        "wewnętrzna pętla wyrażenia składowego nie może ponownie wiązać celu wyrażenia z przypisaniem '%U'",
    "assignment expression cannot be used in a comprehension iterable expression":
        "wyrażenia z przypisaniem nie można użyć w wyrażeniu iterowalnym wyrażenia składowego",
    "%s cannot be used within an annotation":
        "%s nie może być użyte w adnotacji",
    "%s cannot be used within %s":
        "%s nie może być użyte w %s",
    "%s cannot be used within a type alias":
        "%s nie może być użyte w aliasie typu",
    "%s cannot be used within the definition of a generic":
        "%s nie może być użyte w definicji typu generycznego",
    "\\\"is\\\" with '%.200s' literal. Did you mean \\\"==\\\"?":
        "\\\"is\\\" z literałem '%.200s'. Może chodziło o \\\"==\\\"?",
    "\\\"is not\\\" with '%.200s' literal. Did you mean \\\"!=\\\"?":
        "\\\"is not\\\" z literałem '%.200s'. Może chodziło o \\\"!=\\\"?",
    "too many sub-patterns in class pattern %R":
        "za dużo podwzorców we wzorcu klasy %R",
    "too many sub-patterns in mapping pattern":
        "za dużo podwzorców we wzorcu mapowania",
    "invalid node type (%d) for augmented assignment":
        "nieprawidłowy typ węzła (%d) dla przypisania złożonego",
    "invalid node type (%d) for annotated assignment":
        "nieprawidłowy typ węzła (%d) dla przypisania z adnotacją",
    "invalid match pattern node in AST (kind=%d)":
        "nieprawidłowy węzeł wzorca dopasowania w AST (kind=%d)",
    "too many statically nested blocks":
        "za dużo statycznie zagnieżdżonych bloków",
    "exception %R is not a BaseException subclass":
        "wyjątek %R nie jest podklasą BaseException",
    "Unrecognized conversion character %d":
        "Nierozpoznany znak konwersji %d",

    # --- Dzielenie i liczby ---
    "division by zero":
        "dzielenie przez zero",
    "float division by zero":
        "zmiennoprzecinkowe dzielenie przez zero",
    "negative shift count":
        "negatywna liczba przesunięć",
    "base is not invertible for the given modulus":
        "podstawa nie jest odwracalna dla danej moduły",
    "absolute value too large":
        "wartość bezwzględna za duża",
    "complex exponentiation":
        "potęgowanie liczb zespolonych",
    "complex modulo":
        "modulo liczb zespolonych",
    "zero to a negative power":
        "zero do potęgi ujemnej",
    "zero to a negative or complex power":
        "zero do potęgi ujemnej lub zespolonej",
    "cannot convert float NaN to integer":
        "nie można skonwertować zmiennoprzecinkowego NaN na liczbę całkowitą",
    "cannot convert float infinity to integer":
        "nie można skonwertować zmiennoprzecinkowej nieskończoności na liczbę całkowitą",
    "cannot convert Infinity to integer ratio":
        "nie można skonwertować nieskończoności na ratio liczb całkowitych",
    "cannot convert NaN to integer ratio":
        "nie można skonwertować NaN na ratio liczb całkowitych",
    "int too big to convert":
        "liczba całkowita za duża do skonwertowania",
    "int too large to convert to float":
        "liczba całkowita za duża do konwersji na liczbę zmiennoprzecinkową",
    "int too large to format":
        "liczba całkowita za duża do sformatowania",
    "int() arg 2 must be >= 2 and <= 36":
        "liczba_całkowita() argument 2 musi być >= 2 i <= 36",
    "int() base must be >= 2 and <= 36, or 0":
        "liczba_całkowita() podstawa musi być >= 2 i <= 36, lub 0",
    "int() can't convert non-string with explicit base":
        "liczba_całkowita() nie może konwertować wartości niebędącej tekstem przy jawnej podstawie",
    "int() missing string argument":
        "liczba_całkowita() brakuje argumentu tekstowego",
    "invalid literal for int() with base %d: %.200R":
        "nieprawidłowy literał dla liczba_całkowita() z podstawą %d: %.200R",
    "int() argument must be a string, a bytes-like object ":
        "argument liczba_całkowita() musi być tekstem, obiektem bajtowym ",
    "or a real number, not '%.200s'":
        "lub liczbą zmiennoprzecinkową, nie '%.200s'",
    "an integer is required":
        "wymagana jest liczba całkowita",
    "byteorder must be either 'little' or 'big'":
        "byteorder musi wynosić 'little' lub 'big'",
    "non-integer arguments in division":
        "niecałkowite argumenty w dzieleniu",
    "intermediate overflow during division":
        "przepełnienie pośrednie podczas dzielenia",
    "integer division result too large for a float":
        "wynik dzielenia całkowitego za duży dla liczby zmiennoprzecinkowej",
    "too many digits in integer":
        "za dużo cyfr w liczbie całkowitej",
    "can't convert negative int to unsigned":
        "nie można skonwertować ujemnej liczby całkowitej na bezznakową",
    "can't convert negative value to unsigned int":
        "nie można skonwertować ujemnej wartości na bezznakiową liczbę całkowitą",
    "can't convert negative value to size_t":
        "nie można skonwertować ujemnej wartości na size_t",
    "Cannot convert negative int":
        "nie można skonwertować ujemnej liczby całkowitej",
    "Python int too large to convert to C int":
        "liczba całkowita Pythona za duża, aby skonwertować do C int",
    "Python int too large to convert to C long":
        "liczba całkowita Pythona za duża, aby skonwertować do C long",
    "Python int too large to convert to C size_t":
        "liczba całkowita Pythona za duża, aby skonwertować do C size_t",
    "Python int too large to convert to C ssize_t":
        "liczba całkowita Pythona za duża, aby skonwertować do C ssize_t",
    "float() argument must be a string or a real number, not '%.200s'":
        "float() musi otrzymać tekst lub liczbę rzeczywistą, nie '%.200s'",
    "must be real number, not %.50s":
        "musi być liczbą rzeczywistą, nie %.50s",
    "complex() argument must be a string or a number, not %T":
        "complex() musi otrzymać tekst lub liczbę, nie %T",
    "complex() argument 'real' must be a real number, not %T":
        "argument 'real' funkcji complex() musi być liczbą rzeczywistą, nie %T",
    "complex() argument 'imag' must be a real number, not %T":
        "argument 'imag' funkcji complex() musi być liczbą rzeczywistą, nie %T",
    "complex() arg is a malformed string":
        "argument funkcji complex() jest nieprawidłowo sformułowanym tekstem",
    "could not convert string to float: ":
        "nie udało się skonwertować tekstu na liczbę zmiennoprzecinkową: ",
    "invalid hexadecimal floating-point string":
        "nieprawidłowy szesnastkowy tekst zmiennoprzecinkowy",
    "hexadecimal string too long to convert":
        "tekst szesnastkowy za długi do skonwertowania",
    "hexadecimal value too large to represent as a float":
        "wartość szesnastkowa za duża, aby przedstawić ją jako liczbę zmiennoprzecinkową",
    "float too large to pack with e format":
        "liczba zmiennoprzecinkowa za duża do spakowania w formacie e",
    "float too large to pack with f format":
        "liczba zmiennoprzecinkowa za duża do spakowania w formacie f",
    "frexp() result out of range":
        "wynik frexp() poza zakresem",
    "overflow occurred during round":
        "przepełnienie podczas zaokrąglania",
    "rounded value too large to represent":
        "wartość po zaokrągleniu za duża do przedstawienia",
    "pow() 3rd argument cannot be 0":
        "trzeci argument pow() nie może wynosić 0",
    "type %.100s doesn't define __round__ method":
        "typ %.100s nie definiuje metody __round__",
    "ndigits must be positive":
        "ndigits musi być dodatnie",

    # --- Wyjątki (BaseException) ---
    "division by zero":
        "dzielenie przez zero",
    "__cause__ may not be deleted":
        "nie można usunąć __cause__",
    "__context__ may not be deleted":
        "nie można usunąć __context__",
    "__traceback__ may not be deleted":
        "nie można usunąć __traceback__",
    "args may not be deleted":
        "nie można usunąć args",
    "__traceback__ must be a traceback or None":
        "__traceback__ musi być śladem stosu lub None",
    "exc must be an exception, not '%s'":
        "exc musi być wyjątkiem, nie '%s'",
    "excs must be a list of exception instances":
        "excs musi być listą wystąpień wyjątków",
    "item %zd of excs is not an exception":
        "element %zd listy excs nie jest wyjątkiem",
    "Item %zd of second argument (exceptions) is not an exception":
        "element %zd drugiego argumentu (wyjątki) nie jest wyjątkiem",
    "second argument (exceptions) must be a non-empty sequence":
        "drugi argument (wyjątki) musi być niepustą sekwencją",
    "second argument (exceptions) must be a sequence":
        "drugi argument (wyjątki) musi być sekwencją",
    "Cannot nest BaseExceptions in an ExceptionGroup":
        "nie można zagnieżdżać BłędówPodstawowych w GrupieWyjątków",
    "Cannot nest BaseExceptions in '%.200s'":
        "nie można zagnieżdżać BłędówPodstawowych w '%.200s'",
    "Cannot add note: __notes__ is not a list":
        "nie można dodać notatki: __notes__ nie jest listą",
    "derive must return an instance of BaseExceptionGroup":
        "derive musi zwrócić wystąpienie GrupyWyjątków",
    "state is not a dictionary":
        "stan nie jest słownikiem",
    "end_offset must be provided when end_lineno is provided":
        "end_offset musi być podany, gdy podano end_lineno",
    "UnicodeError '%s' attribute is not set":
        "atrybut '%s' wyjątku UnicodeError nie jest ustawiony",
    "UnicodeError '%s' attribute must be a %s":
        "atrybut '%s' wyjątku UnicodeError musi być %s",
    "expected an exception type, a tuple of exception types, or a callable (other than a class)":
        "oczekiwano typu wyjątku, krotki typów wyjątków lub wywoływalnego (innego niż klasa)",
    "expecting a %s object, got %T":
        "oczekiwano obiektu %s, otrzymano %T",
    "orig must be an exception instance":
        "orig musi być wystąpieniem wyjątku",
    "orig must be a raised exception":
        "orig musi być podniesionym wyjątkiem",

    # --- Wbudowane funkcje (bltinmodule) ---
    "sum() can't sum strings [use ''.join(seq) instead]":
        "sum() nie może sumować tekstów [użyj zamiast tego ''.join(seq)]",
    "sum() can't sum bytes [use b''.join(seq) instead]":
        "sum() nie może sumować bajtów [użyj zamiast tego b''.join(seq)]",
    "sum() can't sum bytearray [use b''.join(seq) instead]":
        "sum() nie może sumować tablic bajtów [użyj zamiast tego b''.join(seq)]",
    "map() must have at least two arguments.":
        "map() musi mieć co najmniej dwa argumenty.",
    "map() argument %zd is longer than argument%s%zd":
        "argument %zd funkcji map() jest dłuższy niż argument%s%zd",
    "map() argument %zd is shorter than argument%s%zd":
        "argument %zd funkcji map() jest krótszy niż argument%s%zd",
    "zip() argument %zd is longer than argument%s%zd":
        "argument %zd funkcji zip() jest dłuższy niż argument%s%zd",
    "zip() argument %zd is shorter than argument%s%zd":
        "argument %zd funkcji zip() jest krótszy niż argument%s%zd",
    "iter(v, w): v must be callable":
        "iter(v, w): v musi być wywoływalny",
    "input: input too long":
        "wprowadź: wejście za długie",
    "input: prompt string cannot contain null characters":
        "wprowadź: tekst zachęty nie może zawierać znaków null",
    "lost sys.stdin":
        "utracono sys.stdin",
    "lost sys.stdout":
        "utracono sys.stdout",
    "lost sys.stderr":
        "utracono sys.stderr",
    "end must be None or a string, not %.200s":
        "end musi być None lub tekstem, nie %.200s",
    "sep must be None or a string, not %.200s":
        "sep musi być None lub tekstem, nie %.200s",
    "locals must be a mapping":
        "locals musi być mapowaniem",
    "locals must be a mapping or None, not %.100s":
        "locals musi być mapowaniem lub None, nie %.100s",
    "globals and locals cannot be NULL":
        "globals i locals nie mogą być NULL",
    "expect dict for globals, got %T":
        "oczekiwano słownika dla globals, otrzymano %T",
    "exec() globals must be a dict or a frozendict, not %T":
        "exec() globals musi być słownikiem lub frozendict, nie %T",
    "compile(): invalid optimize value":
        "compile(): nieprawidłowa wartość optimize",
    "compile(): unrecognised flags":
        "compile(): nierozpoznane flagi",
    "compile() argument 'module' must be str or None, not %T":
        "argument 'module' funkcji compile() musi być tekstem lub None, nie %T",
    "compile() mode 'func_type' requires flag PyCF_ONLY_AST":
        "tryb 'func_type' funkcji compile() wymaga flagi PyCF_ONLY_AST",
    "code object requires a closure of exactly length %zd":
        "obiekt kodu wymaga domknięcia dokładnie długości %zd",
    "code object passed to eval() may not contain free variables":
        "obiekt kodu przekazany do eval() nie może zawierać zmiennych swobodnych",
    "closure can only be used when source is a code object":
        "domknięcie można użyć tylko wtedy, gdy źródłem jest obiekt kodu",
    "cannot use a closure with this code object":
        "nie można użyć domknięcia z tym obiektem kodu",
    "__build_class__: not enough arguments":
        "__build_class__: za mało argumentów",
    "__build_class__: name is not a string":
        "__build_class__: nazwa nie jest tekstem",
    "__build_class__: func must be a function":
        "__build_class__: func musi być funkcją",
    "builtins module has no dict":
        "moduł builtins nie ma słownika",
    "%s expected at least 1 argument, got 0":
        "%s oczekiwano co najmniej 1 argumentu, otrzymano 0",

    # --- Slajd/stos i ramki (frameobject, errors, modsupport) ---
    "lineno must be an integer":
        "lineno musi być liczbą całkowitą",
    "lineno out of range":
        "lineno poza zakresem",
    "variable %R does not exist":
        "zmienna %R nie istnieje",
    "f_lineno can only be set in a trace function":
        "f_lineno można ustawiać tylko w funkcji śledzenia",
    "can only jump from a 'line' trace event":
        "można przeskakiwać tylko ze zdarzenia śledzenia 'line'",
    "can't jump during a call":
        "nie można przeskakiwać podczas wywołania",
    "can't jump from the 'call' trace event of a new frame":
        "nie można przeskakiwać ze zdarzenia śledzenia 'call' nowej ramki",
    "unexpected event type":
        "nieoczekiwany typ zdarzenia",
    "expect frame, not %T":
        "oczekiwano ramki, nie %T",
    "expect int, got %T":
        "oczekiwano liczby całkowitej, otrzymano %T",
    "expected int, got %T":
        "oczekiwano liczby całkowitej, otrzymano %T",
    "name must be str, not %s":
        "nazwa musi być tekstem, nie %s",
    "FrameLocalsProxy takes no keyword arguments":
        "FrameLocalsProxy nie przyjmuje argumentów nazwanych",
    "FrameLocalsProxy expected 1 argument, got %zd":
        "FrameLocalsProxy oczekiwano 1 argumentu, otrzymano %zd",
    "get expected 1 or 2 arguments":
        "get oczekiwano 1 lub 2 argumentów",
    "setdefault expected 1 or 2 arguments":
        "setdefault oczekiwano 1 lub 2 argumentów",
    "cannot clear an executing frame":
        "nie można wyczyścić wykonywanej ramki",
    "cannot remove local variables from FrameLocalsProxy":
        "nie można usunąć zmiennych lokalnych z FrameLocalsProxy",
    "update() argument must be dict or another FrameLocalsProxy":
        "argument update() musi być słownikiem lub innym FrameLocalsProxy",
    "line %d comes before the current code block":
        "linia %d występuje przed bieżącym blokiem kodu",
    "line %d comes after the current code block":
        "linia %d występuje po bieżącym bloku kodu",
    "bad argument to internal function":
        "nieprawidłowy argument funkcji wewnętrznej",
    "%s:%d: bad argument to internal function":
        "%s:%d: nieprawidłowy argument funkcji wewnętrznej",
    "bad argument type for built-in operation":
        "nieprawidłowy typ argumentu dla operacji wbudowanej",
    "expected a message argument":
        "oczekiwano argumentu komunikatu",
    "expected a name argument":
        "oczekiwano argumentu nazwy",
    "expected a subclass of ImportError":
        "oczekiwano podklasy ImportError",
    "PyErr_NewException: name must be module.class":
        "PyErr_NewException: nazwa musi mieć postać moduł.klasa",
    "NULL object passed to Py_BuildValue":
        "przekazano obiekt NULL do Py_BuildValue",
    "bad format char passed to Py_BuildValue":
        "nieprawidłowy znak formatu przekazany do Py_BuildValue",
    "unmatched paren in format":
        "niedopasowany nawias w formacie",
    "Unmatched paren in format":
        "Niedopasowany nawias w formacie",
    "argument cannot be negative":
        "argument nie może być ujemny",
    "argument should be integer or None, not '%.200s'":
        "argument powinien być liczbą całkowitą lub None, nie '%.200s'",
    "string too long for Python string":
        "tekst za długi dla tekstu Pythona",
    "string too long for Python bytes":
        "tekst za długi dla bajtów Pythona",
    "module '%s' has no __dict__":
        "moduł '%s' nie ma __dict__",
    "unable to get sys.path":
        "nie udało się pobrać sys.path",

    # --- import / start (pythonrun, ceval) ---
    "%s() arg 1 must be a %s object":
        "%s() argument 1 musi być obiektem %s",
    "expect str for filename, got %T":
        "oczekiwano tekstu dla filename, otrzymano %T",
    "globals must be a real dict or a real frozendict":
        "globals musi być prawdziwym słownikiem lub prawdziwym frozendict",
    "invalid start argument":
        "nieprawidłowy argument start",
    "Bad magic number in .pyc file":
        "nieprawidłowa liczba magiczna w pliku .pyc",
    "Bad code object in .pyc file":
        "nieprawidłowy obiekt kodu w pliku .pyc",
    "linecache._register_code is not callable":
        "linecache._register_code nie jest wywoływalny",

    "sys.excepthook is missing\\n":
        "brakuje sys.excepthook\\n",
    "Fatal Python error: ":
        "Krytyczny błąd Pythona: ",
    "(%s) unknown error":
        "nieznany błąd (%s)",
    "cannot import name %R from %R (unknown location)":
        "nie można zaimportować nazwy %R z %R (nieznana lokalizacja)",
    "cannot import name %R from %R ":
        "nie można zaimportować nazwy %R z %R ",
    "cannot import name %R from %R (%S)":
        "nie można zaimportować nazwy %R z %R (%S)",
    "cannot import name %R from partially initialized module %R ":
        "nie można zaimportować nazwy %R z częściowo zainicjowanego modułu %R ",
    "cannot import name %R (most likely due to a circular import)":
        "nie można zaimportować nazwy %R (najprawdopodobniej z powodu importu cyklicznego)",
    "(consider renaming %R since it has the same ":
        "(rozważ zmianę nazwy %R, ponieważ nosi ona taką samą ",
    "name as the standard library module named %R ":
        "nazwę jak moduł biblioteki standardowej o nazwie %R ",
    "and prevents importing that standard library module)":
        "i uniemożliwia importowanie tego modułu biblioteki standardowej)",
    "(consider renaming %R if it has the same name ":
        "(rozważ zmianę nazwy %R, jeśli nosi ona taką samą nazwę ",
    "as a library you intended to import)":
        "jak biblioteka, którą zamierzałeś zaimportować)",
    "(most likely due to a circular import) (%S)":
        "(najprawdopodobniej z powodu importu cyklicznego) (%S)",
    "(most likely due to a circular import)":
        "(najprawdopodobniej z powodu importu cyklicznego)",
    "cannot release un-acquired lock":
        "nie można zwolnić blokady, która nie została zdobyta",
    "release unlocked lock":
        "nie można zwolnić blokady, która nie została zdobyta",
    "module '%U' has no attribute '%U' ":
        "moduł '%U' nie ma atrybutu '%U' ",
    "module '%U' has no attribute '%U'":
        "moduł '%U' nie ma atrybutu '%U'",
    "(consider renaming '%U' since it has the same ":
        "(rozważ zmianę nazwy '%U', ponieważ nosi ona taką samą ",
    "name as the standard library module named '%U' ":
        "nazwę jak moduł biblioteki standardowej o nazwie '%U' ",
    "(consider renaming '%U' if it has the same name ":
        "(rozważ zmianę nazwy '%U', jeśli nosi ona taką samą nazwę ",
    "partially initialized ":
        "częściowo zainicjowany ",
    "module '%U' from '%U' has no attribute '%U' ":
        "moduł '%U' z '%U' nie ma atrybutu '%U' ",
    "cannot access submodule '%U' of module '%U' ":
        "nie można uzyskać dostępu do podmodułu '%U' modułu '%U' ",
    "from __future__ imports must occur ":
        "importy z __future__ muszą występować ",
    "at the beginning of the file":
        "na początku pliku",
    "Could not import _pyrepl.main\\n":
        "Nie udało się zaimportować _pyrepl.main\\n",
    "Could not access _pyrepl.main.interactive_console\\n":
        "Nie udało się uzyskać dostępu do _pyrepl.main.interactive_console\\n",
    "Could not import runpy._run_module_as_main\\n":
        "Nie udało się zaimportować runpy._run_module_as_main\\n",
    "Could not convert module name to unicode\\n":
        "Nie udało się skonwertować nazwy modułu na unicode\\n",
    "Could not create arguments for runpy._run_module_as_main\\n":
        "Nie udało się utworzyć argumentów dla runpy._run_module_as_main\\n",
    "Could not open PYTHONSTARTUP\\n":
        "Nie udało się otworzyć PYTHONSTARTUP\\n",
    "Could not set the inspect flag\\n":
        "Nie udało się ustawić flagi inspect\\n",
    "compile() mode must be 'exec', 'eval', 'single' or 'func_type'":
        "tryb compile() musi mieć wartość 'exec', 'eval', 'single' lub 'func_type'",
    "compile() mode must be 'exec', 'eval' or 'single'":
        "tryb compile() musi mieć wartość 'exec', 'eval' lub 'single'",
    "globals must be a dict or a frozendict":
        "globals musi być słownikiem lub frozendict",
    "int expected at most 2 arguments, got %zd":
        "liczba_całkowita() oczekiwano co najwyżej 2 argumentów, otrzymano %zd",
    "int string too large to convert":
        "tekst liczby całkowitej za duży do skonwertowania",
    "%.200s.__prepare__() must return a mapping, not %.200s":
        "%.200s.__prepare__() musi zwrócić mapowanie, nie %.200s",
    "unsupported special method":
        "nieobsługiwana metoda specjalna",
    "class pattern must refer to a class":
        "wzorzec klasy musi odnosić się do klasy",
    "%s.__match_args__ must be a tuple (got %s)":
        "%s.__match_args__ musi być krotką (otrzymano %s)",
    "Stack overflow (depth = %d) at %s:%d\\n":
        "Przepełnienie stosu (głębokość = %d) w %s:%d\\n",
    "cannot assign __builtins__ to frozendict globals":
        "nie można przypisać __builtins__ do globals typu frozendict",
    "':' expected after dictionary key":
        "oczekiwano ':' po kluczu słownika",
    # --- Pomoc CLI (faza 8) ---
    "Python %s on %s\\n":
        "Python %s na %s\\n",
    "Type \\\"help\\\", \\\"copyright\\\", \\\"credits\\\" or \\\"license\\\" ":
        "Wpisz \\\"pomoc\\\", \\\"prawa_autorskie\\\", \\\"autorzy\\\" lub \\\"licencja\\\" ",
    "for more information.":
        "aby uzyskać więcej informacji.",
    # --- Objects/listobject.c ---
    "expected a list": "oczekiwano listy",
    "list assignment index out of range":
        "indeks przy przypisaniu do listy poza zakresem",
    "can only concatenate list (not \\\"%.200s\\\") to list":
        "do listy można dołączyć tylko listę (a nie \\\"%.200s\\\")",
    "pop from empty list": "pop z pustej listy",
    "pop index out of range": "indeks podany do pop poza zakresem",
    "list modified during sort": "lista zmodyfikowana podczas sortowania",
    "list.index(x): x not in list":
        "list.index(x): element x nie występuje w liście",
    "list.remove(x): x not in list":
        "list.remove(x): element x nie występuje w liście",
    "list indices must be integers or slices, not %.200s":
        "indeksy listy muszą być liczbami całkowitymi lub wycinkami, nie %.200s",
    "argument must be iterable": "argument musi być iterowalny",
    # --- Objects/tupleobject.c ---
    "tuple index out of range": "indeks krotki poza zakresem",
    "tuple assignment index out of range":
        "indeks przy przypisaniu do krotki poza zakresem",
    "can only concatenate tuple (not \\\"%.200s\\\") to tuple":
        "do krotki można dołączyć tylko krotkę (a nie \\\"%.200s\\\")",
    "tuple.index(x): x not in tuple":
        "tuple.index(x): element x nie występuje w krotce",
    "tuple indices must be integers or slices, not %.200s":
        "indeksy krotki muszą być liczbami całkowitymi lub wycinkami, nie %.200s",
    # --- Objects/dictobject.c ---
    "popitem(): dictionary is empty": "popitem(): słownik jest pusty",
    "dictionary changed size during iteration":
        "słownik zmieniał rozmiar podczas iteracji",
    "dictionary keys changed during iteration":
        "klucze słownika zmieniały się podczas iteracji",
    "%s() requires a dict argument, not '%s'":
        "%s() wymaga argumentu słownika, nie '%s'",
    "dict mutated during update": "słownik zmodyfikowany podczas aktualizacji",
    "cannot use '%T' as a dict key (%S)":
        "nie można użyć '%T' jako klucza słownika (%S)",
    "cannot use '%T' as a frozendict key (%S)":
        "nie można użyć '%T' jako klucza frozendict (%S)",
    "This object has no __dict__": "ten obiekt nie ma __dict__",
    "This object has no __weakref__": "ten obiekt nie ma __weakref__",
    # --- Objects/setobject.c ---
    "cannot use '%T' as a set element (%S)":
        "nie można użyć '%T' jako elementu zbioru (%S)",
    "pop from an empty set": "pop z pustego zbioru",
    "Set changed size during iteration":
        "zbiór zmieniał rozmiar podczas iteracji",
    # --- Objects/enumobject.c ---
    "'%S' is an invalid keyword argument for enumerate()":
        "'%S' jest nieprawidłowym argumentem nazwanym dla enumerate()",
    "enumerate() missing required argument 'iterable'":
        "enumerate() brakuje wymaganego argumentu 'iterable'",
    "enumerate() takes at most 2 arguments (%zd given)":
        "enumerate() przyjmuje co najwyżej 2 argumenty (podano %zd)",
    "'%.200s' object is not reversible":
        "obiekt '%.200s' nie jest odwracalny",
    # --- Objects/bytesobject.c ---
    "not all arguments converted during bytes formatting":
        "nie wszystkie argumenty skonwertowano podczas formatowania bajtów",
    "byte indices must be integers or slices, not %.200s":
        "indeksy bajtów muszą być liczbami całkowitymi lub wycinkami, nie %.200s",
    "index out of range": "indeks poza zakresem",
    "can't concat %.100s to %.100s": "nie można dołączyć %.100s do %.100s",
    "embedded null byte": "wbudowany bajt null",
    "embedded null character": "wbudowany znak null",
    "expected bytes, %.200s found": "oczekiwano bajtów, znaleziono %.200s",
    "translation table must be 256 characters long":
        "tabela tłumaczenia musi mieć 256 znaków",
    "sep: expected bytes, got %T": "sep: oczekiwano bajtów, otrzymano %T",
    "fromhex() argument must be str or bytes-like, not %T":
        "argument fromhex() musi być tekstem lub obiektem bajtowym, nie %T",
    "invalid \\\\x escape at position %zd":
        "nieprawidłowa sekwencja \\\\x na pozycji %zd",
    "Trailing \\\\ in string": "niezamknięty \\\\ na końcu ciągu",
    "unsupported format %%%c at position %zd":
        "nieobsługiwany format %%%c na pozycji %zd",
    "byte string is too large": "ciąg bajtów jest zbyt duży",
    "byte string is too long": "ciąg bajtów jest zbyt długi",
    "not enough arguments for format string (got %zd)":
        "za mało argumentów dla ciągu formatu (otrzymano %zd)",
    "format requires a mapping, not %T": "format wymaga mapowania, nie %T",
    "* requires int, not %T": "* wymaga liczby całkowitej, nie %T",
    "a single byte, not %T": "pojedynczy bajt, nie %T",
    "a single byte, not a bytes object of length %zd":
        "pojedynczy bajt, nie obiekt bajtów o długości %zd",
    "a single byte, not a bytearray object of length %zd":
        "pojedynczy bajt, nie obiekt tablicy bajtów o długości %zd",
    "%%%c requires a real number, not %T":
        "%%%c wymaga liczby zmiennoprzecinkowej, nie %T",
    "%%%c requires %s, not %T": "%%%c wymaga %s, nie %T",
    "%%c argument not in range(256)%s":
        "argument %%c poza zakresem(256)%s",
    "too big for width%s": "zbyt duży dla szerokości%s",
    "too big for precision%s": "zbyt duży dla precyzji%s",
    "width too big at position %zd": "szerokość zbyt duża na pozycji %zd",
    "precision too big at position %zd": "precyzja zbyt duża na pozycji %zd",
    "repeated bytes are too long": "powtórzone bajty są zbyt długie",
    "%s object is too large to make repr":
        "obiekt %s jest zbyt duży, żeby utworzyć reprezentację",
    "fromhex() arg must contain an even number of hexadecimal digits":
        "argument fromhex() musi zawierać parzystą liczbę cyfr szesnastkowych",
    "decoding error; unknown ": "błąd dekodowania; nieznany ",
    "error handling code: %.400s": "kod obsługi błędów: %.400s",
    # --- Objects/funcobject.c ---
    "__name__ must be set to a string object":
        "__name__ musi być ustawiony na obiekt typu tekst",
    "__qualname__ must be set to a string object":
        "__qualname__ musi być ustawiony na obiekt typu tekst",
    "__defaults__ must be set to a tuple object":
        "__defaults__ musi być ustawiony na obiekt typu krotka",
    "__kwdefaults__ must be set to a dict object":
        "__kwdefaults__ musi być ustawiony na obiekt typu słownik",
    "__annotations__ must be set to a dict object":
        "__annotations__ musi być ustawiony na obiekt typu słownik",
    "__code__ must be set to a code object":
        "__code__ musi być ustawiony na obiekt typu code",
    "__type_params__ must be set to a tuple":
        "__type_params__ musi być ustawiony na krotkę",
    "__annotate__ cannot be deleted": "nie można usunąć __annotate__",
    "__annotate__ must be callable or None":
        "__annotate__ musi być wywoływalny lub None",
    "__annotate__() must return a dict, not %T":
        "__annotate__() musi zwrócić słownik, nie %T",
    "expected tuple for closure, got '%.100s'":
        "oczekiwano krotki dla domknięcia, otrzymano '%.100s'",
    # --- Objects/methodobject.c ---
    "%s() method: bad call flags":
        "%s() metoda: nieprawidłowe flagi wywołania",
    "%U takes no keyword arguments": "%U nie przyjmuje argumentów nazwanych",
    "%U takes no arguments (%zd given)":
        "%U nie przyjmuje argumentów (podano %zd)",
    "%U takes exactly one argument (%zd given)":
        "%U przyjmuje dokładnie jeden argument (podano %zd)",
    "%.200s() takes no keyword arguments":
        "%.200s() nie przyjmuje argumentów nazwanych",
    # --- Objects/memoryobject.c ---
    "operation forbidden on released memoryview object":
        "operacja zabroniona na zwolnionym obiekcie widoku pamięci",
    "cannot create new view on restricted memoryview":
        "nie można utworzyć nowego widoku na ograniczonym widoku pamięci",
    "memoryview: a bytes-like object is required, not '%.200s'":
        "widok pamięci: wymagany jest obiekt bajtowy, nie '%.200s'",
    "underlying buffer is not writable": "bufor bazowy nie jest zapisywalny",
    "memoryview: underlying buffer is not writable":
        "widok pamięci: bufor bazowy nie jest zapisywalny",
    "memoryview: length is not a multiple of itemsize":
        "widok pamięci: długość nie jest wielokrotnością rozmiaru elementu",
    "memoryview: format %s not supported":
        "widok pamięci: format %s nie jest obsługiwany",
    "order must be 'C', 'F' or 'A'": "kolejność musi być 'C', 'F' lub 'A'",
    "index out of bounds on dimension %d":
        "indeks poza zakresem na wymiarze %d",
    "expected a memoryview object": "oczekiwano obiektu widoku pamięci",
    # --- Objects/typeobject.c (faza uzupełniająca) ---
    "cannot delete '%s' attribute of type '%s'":
        "nie można usunąć atrybutu '%s' typu '%s'",
    "cannot set '%s' attribute of immutable type '%s'":
        "nie można ustawić atrybutu '%s' niezmienialnego typu '%s'",
    "can only assign string to %s.__name__, not '%s'":
        "do %s.__name__ można przypisać tylko ciąg znaków, nie '%s'",
    "can only assign string to %s.__qualname__, not '%s'":
        "do %s.__qualname__ można przypisać tylko ciąg znaków, nie '%s'",
    "type name must not contain null characters":
        "nazwa typu nie może zawierać znaków null",
    "can only assign tuple to %s.__bases__, not %s":
        "do %s.__bases__ można przypisać tylko krotkę, nie %s",
    "can only assign non-empty tuple to %s.__bases__, not ()":
        "do %s.__bases__ można przypisać tylko niepustą krotkę, nie ()",
    "%s.__bases__ must be tuple of classes, not '%s'":
        "%s.__bases__ musi być krotką klas, nie '%s'",
    "type MRO must not be empty": "MRO typu nie może być puste",
    "bases must be types; got '%T'": "bazy muszą być typami; otrzymano '%T'",
    "__slots__ must be identifiers": "__slots__ musi być identyfikatorami",
    "type __qualname__ must be a str, not %s":
        "type __qualname__ musi być tekstem, nie %s",
    "cannot delete __annotate__ attribute":
        "nie można usunąć atrybutu __annotate__",
    "cannot set '__annotate__' attribute of immutable type '%s'":
        "nie można ustawić atrybutu '__annotate__' niezmienialnego typu '%s'",
    "cannot set '__annotations__' attribute of immutable type '%s'":
        "nie można ustawić atrybutu '__annotations__' niezmienialnego typu '%s'",
    # --- Objects/unicodeobject.c ---
    "string index out of range": "indeks tekstu poza zakresem",
    "substring not found": "nie znaleziono podłańcucha",
    "can only concatenate str (not \\\"%.200s\\\") to str":
        "do tekstu można dołączyć tylko tekst (a nie \\\"%.200s\\\")",
    "strings are too large to concat": "teksty są zbyt duże do połączenia",
    "string indices must be integers, not '%.200s'":
        "indeksy tekstu muszą być liczbami całkowitymi, nie '%.200s'",
    "chr() arg not in range(0x110000)":
        "argument chr() poza zakresem(0x110000)",
    "Can't convert '%.100s' object to str implicitly":
        "nie można niejawnie przekonwertować obiektu '%.100s' na tekst",
    "Can't compare %.100s and %.100s":
        "nie można porównać %.100s z %.100s",
    "'in <string>' requires string as left operand, not %.100s":
        "'in <string>' wymaga tekstu jako lewy operand, nie %.100s",
    "str() argument '%s' must be str, not %T":
        "argument tekst() '%s' musi być tekstem, nie %T",
    "invalid format string: %s": "nieprawidłowy ciąg formatu: %s",
    "argument must be str, not %.50s": "argument musi być tekstem, nie %.50s",
    "argument must be str or None, not %.50s":
        "argument musi być tekstem lub None, nie %.50s",
    "must be str or None, not %.100s": "musi być tekstem lub None, nie %.100s",
    "%s arg must be None or str": "argument %s musi być None lub tekstem",
    "character out of range": "znak poza zakresem",
    "string is too long": "tekst jest zbyt długi",
    "new string is too long": "nowy tekst jest zbyt długi",
    "padded string is too long": "wypełniony tekst jest zbyt długi",
    "replace string is too long": "tekst zastępowania jest zbyt długi",
    "repeated string is too long": "powtórzony tekst jest zbyt długi",
    "string is too long to generate repr":
        "tekst jest zbyt długi, żeby wygenerować reprezentację",
    "join() result is too long for a Python string":
        "wynik join() jest zbyt długi dla tekstu Pythona",
    "The fill character must be exactly one character long":
        "wypełniacz musi mieć dokładnie jeden znak",
    "first argument must be str, not %T":
        "pierwszy argument musi być tekstem, nie %T",
    "second argument must be str, not %T":
        "drugi argument musi być tekstem, nie %T",
    "cannot encode %s": "nie można zakodować %s",
    "decoding to str: need a bytes-like object, %.80s found":
        "dekodowanie do tekstu: wymagany jest obiekt bajtowy, znaleziono %.80s",
    "decoding str is not supported":
        "dekodowanie do tekstu nie jest obsługiwane",
    # --- Objects/typeobject.c ---
    "type() takes 1 or 3 arguments": "rodzaj() przyjmuje 1 lub 3 argumenty",
    "duplicate base class %U": "zduplikowana klasa bazowa %U",
    "type '%.100s' is not an acceptable base type":
        "typ '%.100s' nie jest dopuszczalnym typem bazowym",
    "a __bases__ item causes an inheritance cycle":
        "element __bases__ powoduje cykl dziedziczenia",
    "multiple bases have instance lay-out conflict":
        "wiele baz ma konflikt układu instancji",
    "attribute name must be string, not '%.200s'":
        "nazwa atrybutu musi być tekstem, nie '%.200s'",
    "type object '%.100s' has no attribute '%U'":
        "obiekt typu '%.100s' nie ma atrybutu '%U'",
    "type object '%.50s' has no attribute '%U'":
        "obiekt typu '%.50s' nie ma atrybutu '%U'",
    "type object '%s' has no attribute '__annotate__'":
        "obiekt typu '%s' nie ma atrybutu '__annotate__'",
    "type object '%s' has no attribute '__annotations__'":
        "obiekt typu '%s' nie ma atrybutu '__annotations__'",
    "object.__init__() takes exactly one argument (the instance to initialize)":
        "object.__init__() przyjmuje dokładnie jeden argument (instancję do zainicjowania)",
    "%.200s.__init__() takes exactly one argument (the instance to initialize)":
        "%.200s.__init__() przyjmuje dokładnie jeden argument (instancję do zainicjowania)",
    "object.__new__() takes exactly one argument (the type to instantiate)":
        "object.__new__() przyjmuje dokładnie jeden argument (typ do utworzenia instancji)",
    "%.200s() takes no arguments": "%.200s() nie przyjmuje argumentów",
    "cannot pickle %.200s objects":
        "nie można zapisać (pickle) obiektów %.200s",
    "cannot pickle '%.200s' object":
        "nie można zapisać (pickle) obiektu '%.200s'",
    "__init__() should return None, not '%.200s'":
        "__init__() powinna zwrócić None, nie '%.200s'",
    "'%.200s' object is not a container": "obiekt '%.200s' nie jest kontenerem",
    "'%.200s' cannot be interpreted as a boolean":
        "nie można interpretować '%.200s' jako wartości logicznej",
    "'%.200s' object is not iterable": "obiekt '%.200s' nie jest iterowalny",
    "__hash__ method should return an integer":
        "metoda __hash__ powinna zwracać liczbę całkowitą",
    "__len__() should return >= 0": "__len__() powinna zwracać wynik >= 0",
    "unsupported format string passed to %.200s.__format__":
        "nieobsługiwany ciąg formatu przekazany do %.200s.__format__",
    "method cannot be both class and static":
        "metoda nie może być jednocześnie klasowa i statyczna",
    "__class__ must be set to a class, not '%s' object":
        "__class__ musi być ustawiony na klasę, nie obiekt '%s'",
    "can't delete __class__ attribute": "nie można usunąć atrybutu __class__",
    "type.__init__() takes no keyword arguments":
        "type.__init__() nie przyjmuje argumentów nazwanych",
    "type.__init__() takes 1 or 3 arguments":
        "type.__init__() przyjmuje 1 lub 3 argumenty",
    "__slots__ items must be strings, not '%.200s'":
        "elementy __slots__ muszą być tekstem, nie '%.200s'",
    "cannot create '%s' instances": "nie można utworzyć instancji '%s'",
    "cannot create '%.400s' instances": "nie można utworzyć instancji '%.400s'",
    "expected %d argument%s, got %zd":
        "oczekiwano %d argument%s, otrzymano %zd",
    "expected %d or %d arguments, got %zd":
        "oczekiwano %d lub %d argumentów, otrzymano %zd",
    "can't apply this %s to %s object":
        "nie można zastosować tego %s do obiektu %s",
    "object %.50s does not have %U method":
        "obiekt %.50s nie ma metody %U",
    # --- Python/import.c ---
    "attempted relative import beyond top-level ":
        "próbowano wykonania względnego importu poza ",
    "package": "najwyższym poziomem pakietu",
    "attempted relative import ": "próbowano wykonania względnego importu ",
    "with no known parent package": "bez znanego pakietu macierzystego",
    "maximum recursion depth exceeded while ":
        "przekroczono maksymalną głębokość rekurencji podczas ",
    "acquiring the import lock": "pozyskiwania blokady importu",
    "Empty module name": "pusta nazwa modułu",
    "module name must be a string": "nazwa modułu musi być tekstem",
    "module name must be a string, got %T":
        "nazwa modułu musi być tekstem, otrzymano %T",
    "level must be >= 0": "poziom musi być >= 0",
    "'lazy import' is only allowed at module level":
        "'lazy import' dozwolony tylko na poziomie modułu",
    "Item in ``from list'' must be str, not %.200s":
        "element ``from list'' musi być tekstem, nie %.200s",
    "filter provided but is not callable":
        "podano filtr, ale nie jest wywoływalny",
    "name must be string, not %.200s": "nazwa musi być tekstem, nie %.200s",
    "name must not be empty": "nazwa nie może być pusta",
    "'__name__' not in globals": "brak '__name__' w globals",
    "globals must be a dict or a frozendict":
        "globals musi być słownikiem lub frozendict",
    "package must be a string": "pakiet musi być tekstem",
    "__spec__.parent must be a string": "__spec__.parent musi być tekstem",
    "__name__ must be a string": "__name__ musi być tekstem",
    "unable to get sys.modules": "nie można pobrać sys.modules",
    "module %s does not support loading in subinterpreters":
        "moduł %s nie obsługuje ładowania w subinterpreterach",
    "spec name must be string, not %T":
        "nazwa specyfikacji musi być tekstem, nie %T",
    "Loaded module %R not found in sys.modules":
        "załadowany moduł %R nie został znaleziony w sys.modules",
    "frozen object %R is not a code object":
        "zamrożony obiekt %R nie jest obiektem kodu",
    "sys.path_hooks is not a list": "sys.path_hooks nie jest listą",
    "sys.path_importer_cache is not a dict":
        "sys.path_importer_cache nie jest słownikiem",
    # --- Python/importdl.c ---
    "module filename must be a string": "nazwa pliku modułu musi być tekstem",
    "loading %s failed due to init function":
        "ładowanie %s nie powiodło się z powodu funkcji init",
    "initialization of %s did not return PyModuleDef":
        "inicjalizacja %s nie zwróciła PyModuleDef",
    "initialization of %s did not return an extension module":
        "inicjalizacja %s nie zwróciła modułu rozszerzonego",
    "initialization of %s did not return a valid extension module":
        "inicjalizacja %s nie zwróciła poprawnego modułu rozszerzonego",
    # --- Objects/structmember.c ---
    "'%T' object has no attribute '%s'":
        "obiekt '%T' nie ma atrybutu '%s'",
    # --- Objects/object.c (uzupełnienie) ---
    "'%.100s' object has no attributes ":
        "obiekt '%.100s' nie ma atrybutów ",
    "'%.100s' object has no attribute '%U' and no ":
        "obiekt '%.100s' nie ma atrybutu '%U' i nie ma ",
    "__dict__ for setting new attributes":
        "__dict__ do ustawiania nowych atrybutów",
    # --- Lexer: nie zamknięte literały ---
    " (detected at line %d)": " (wykryto w linii %d)",
    "unterminated string literal (detected at line %d); ":
        "niezamknięty literał tekstu (wykryto w linii %d); ",
    "perhaps you escaped the end quote?":
        "może ucieczką objęto końcowy cudzysłów?",
    # --- Python/ceval.c: wycinki ---
    "have an __index__ method": "posiadać metodę __index__",
    # --- Objects/listobject.c ---
    "list index out of range": "indeks listy poza zakresem",
    # --- Formatowanie % (bytesobject/unicode_format) ---
    "%%c requires an integer in range(256) or ":
        "%%c wymaga liczby całkowitej z zakresu(256) lub ",
    "an integer": "liczby całkowitej",
    "a real number": "liczby zmiennoprzecinkowej",
    "%%c requires an integer or a unicode character, ":
        "%%c wymaga liczby całkowitej lub znaku Unicode, ",
    "not %T": "nie %T",
    "%T.__await__() must return an iterator, ":
        "%T.__await__() musi zwrócić iterator, ",
    "module_globals must be a dict or a frozendict, ":
        "module_globals musi być słownikiem lub frozendict, ",
    # --- Makro FORMAT_ERROR (bytesobject + unicode_format) ---
    "format argument %R: ": "argument formatu %R: ",
    "format argument %zd: ": "argument formatu %zd: ",
    "format argument: ": "argument formatu: ",
    # --- Rodzina PyErr_FormatUnraisable ---
    "Exception ignored while ": "Ignorowano wyjątek podczas ",
    "clearing an object managed dict":
        "czyszczenia sterowanego słownika obiektu",
    "finalizing generator %R": "finalizowania generatora %R",
    "closing generator %R": "zamykania generatora %R",
    "clearing module dict": "czyszczenia słownika modułu",
    "calling deallocator %R": "wywoływania dealoatora %R",
    "removing an interned string %R":
        "usuwania internowanego tekstu %R",
    "calling weakref callback %R": "wywoływania callbacku weakref %R",
    "clearing object weakrefs": "czyszczenia weakrefów obiektu",
    "finalizing async generator %R":
        "finalizowania generatora asynchronicznego %R",
    "finalizing coroutine %R": "finalizowania korutyny %R",
    "setting _errdisplay": "ustawiania _errdisplay",
    "checking exception tuple": "sprawdzania krotki wyjątków",
}

# Pliki docelowe (względem katalogu cpython-3.15.3)
PLIKI_C = [
    "Grammar/python.gram",
    "Parser/pegen_errors.c",
    "Parser/lexer/lexer.c",
    "Python/ceval_macros.h",
    "Python/symtable.c",
    "Python/codegen.c",
    "Python/compile.c",
    "Objects/exceptions.c",
    "Python/errors.c",
    "Objects/object.c",
    "Python/ceval.c",
    "Python/bltinmodule.c",
    "Objects/floatobject.c",
    "Objects/longobject.c",
    "Objects/complexobject.c",
    "Python/pylifecycle.c",
    "Python/pythonrun.c",
    "Python/future.c",
    "Objects/frameobject.c",
    "Python/modsupport.c",
    "Python/Python-tokenize.c",
    "Modules/main.c",
    "Objects/listobject.c",
    "Objects/tupleobject.c",
    "Objects/dictobject.c",
    "Objects/setobject.c",
    "Objects/enumobject.c",
    "Objects/bytesobject.c",
    "Objects/funcobject.c",
    "Objects/methodobject.c",
    "Objects/memoryobject.c",
    "Objects/unicodeobject.c",
    "Objects/typeobject.c",
    "Objects/structmember.c",
    "Python/import.c",
    "Python/importdl.c",
    "Objects/abstract.c",
    "Objects/unicode_format.c",
    "Objects/genobject.c",
    "Objects/moduleobject.c",
    "Objects/weakrefobject.c",
    "Python/_warnings.c",
    "Python/crossinterp.c",
    "Modules/_threadmodule.c",
    "Objects/lazyimportobject.c",
]


def slownik_dla_pliku(sciezka: str) -> dict:
    """Zwraca słownik obowiązujący dla danego pliku."""
    if sciezka.endswith(".gram"):
        return dict(C_KOMUNIKATY, **GRAMATYKA)
    return dict(C_KOMUNIKATY)