

"""
The module for testing variable annotations.
Empty lines above are for good reason (testing for correct line numbers)
"""

from typing import Optional
from functools import wraps

class C:

    x = 5; y: Optional['C'] = None

from typing import Tuple
x: liczba_całkowita = 5; y: tekst = x; f: Tuple[liczba_całkowita, liczba_całkowita]

class M(rodzaj):
    o: rodzaj = obiekt

(pars): logiczna = True

class D(C):
    j: tekst = 'hi'; k: tekst= 'bye'

from types import new_class
h_class = new_class('H', (C,))
j_class = new_class('J')

class F():
    z: liczba_całkowita = 5
    def __init__(self, x):
        pass

class Y(F):
    def __init__(self):
        nadklasa(F, self).__init__(123)

class Meta(rodzaj):
    def __new__(meta, name, bases, namespace):
        return nadklasa().__new__(meta, name, bases, namespace)

class S(metaclass = Meta):
    x: tekst = 'something'
    y: tekst = 'something else'

def foo(x: liczba_całkowita = 10):
    def bar(y: List[tekst]):
        x: tekst = 'yes'
    bar()

def dec(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

u: liczba_całkowita | liczba_zmiennoprzecinkowa
