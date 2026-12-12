from __future__ import annotations

a:liczba_całkowita=3
b:tekst="foo"

class MyClass:
    a:liczba_całkowita=4
    b:tekst="bar"
    def __init__(self, a, b):
        self.a = a
        self.b = b
    def __eq__(self, other):
        return jest_instancją(other, MyClass) and self.a == other.a and self.b == other.b

def function(a:liczba_całkowita, b:tekst) -> MyClass:
    return MyClass(a, b)


def function2(a:liczba_całkowita, b:"str", c:MyClass) -> MyClass:
    pass


def function3(a:"int", b:"str", c:"MyClass"):
    pass


class UnannotatedClass:
    pass

def unannotated_function(a, b, c): pass

class MyClassWithLocalAnnotations:
    mytype = liczba_całkowita
    x: mytype
