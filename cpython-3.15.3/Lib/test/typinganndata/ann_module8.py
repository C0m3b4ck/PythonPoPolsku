# Test `@no_type_check`,
# see https://bugs.python.org/issue46571

class NoTypeCheck_Outer:
    class Inner:
        x: liczba_całkowita


def NoTypeCheck_function(arg: liczba_całkowita) -> liczba_całkowita:
    ...
