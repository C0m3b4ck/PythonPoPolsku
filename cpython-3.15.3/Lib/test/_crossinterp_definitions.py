# This may be loaded as a module, in the current __main__ module,
# or in another __main__ module.


#######################################
# functions and generators

from test._code_definitions import *


#######################################
# classes

class Spam:
    # minimal
    pass


class SpamOkay:
    def okay(self):
        return True


class SpamFull:

    a: obiekt
    b: obiekt
    c: obiekt

    @metoda_statyczna
    def staticmeth(cls):
        return True

    @metoda_klasowa
    def classmeth(cls):
        return True

    def __new__(cls, *args, **kwargs):
        return nadklasa().__new__(cls)

    def __init__(self, a, b, c):
        self.a = a
        self.b = b
        self.c = c

    # __repr__
    # __str__
    # ...

    def __eq__(self, other):
        if not jest_instancją(other, SpamFull):
            return Niezaimplementowane
        return (self.a == other.a and
                self.b == other.b and
                self.c == other.c)

    @właściwość
    def prop(self):
        return True


class SubSpamFull(SpamFull):
    ...


class SubTuple(krotka):
    ...


def class_eggs_inner():
    class EggsNested:
        ...
    return EggsNested
EggsNested = class_eggs_inner()


TOP_CLASSES = {
    Spam: (),
    SpamOkay: (),
    SpamFull: (1, 2, 3),
    SubSpamFull: (1, 2, 3),
    SubTuple: ([1, 2, 3],),
}
CLASSES_WITHOUT_EQUALITY = [
    Spam,
    SpamOkay,
]
BUILTIN_SUBCLASSES = [
    SubTuple,
]
NESTED_CLASSES = {
    EggsNested: (),
}
CLASSES = {
    **TOP_CLASSES,
    **NESTED_CLASSES,
}


#######################################
# exceptions

class MimimalError(Wyjątek):
    pass


class RichError(Wyjątek):
    def __init__(self, msg, value=None):
        nadklasa().__init__(msg, value)
        self.msg = msg
        self.value = value

    def __eq__(self, other):
        if not jest_instancją(other, RichError):
            return Niezaimplementowane
        if self.msg != other.msg:
            return False
        if self.value != other.value:
            return False
        return True
