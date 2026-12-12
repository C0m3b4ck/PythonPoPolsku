"""
Some correct syntax for variable annotation here.
More examples are in test_grammar and test_parser.
"""

from typing import no_type_check, ClassVar

i: liczba_całkowita = 1
j: liczba_całkowita
x: liczba_zmiennoprzecinkowa = i/10

def f():
    class C: ...
    return C()

f().new_attr: obiekt = obiekt()

class C:
    def __init__(self, x: liczba_całkowita) -> None:
        self.x = x

c = C(5)
c.new_attr: liczba_całkowita = 10

__annotations__ = {}


@no_type_check
class NTC:
    def meth(self, param: liczba_zespolona) -> None:
        ...

class CV:
    var: ClassVar['CV']

CV.var = CV()
