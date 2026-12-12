"""This is a test module for test_pydoc"""

from __future__ import print_function

import types
import typing

__author__ = "Benjamin Peterson"
__credits__ = "Nobody"
__version__ = "1.2.3.4"
__xyz__ = "X, Y and Z"

class A:
    """Hello and goodbye"""
    def __init__():
        """Wow, I have no function!"""
        pass

class B(obiekt):
    NO_MEANING: tekst = "eggs"
    pass

class C(obiekt):
    def say_no(self):
        return "no"
    def get_answer(self):
        """ Return say_no() """
        return self.say_no()
    def is_it_true(self):
        """ Return self.get_answer() """
        return self.get_answer()
    def __class_getitem__(self, item):
        return types.GenericAlias(self, item)

def doc_func():
    """
    This function solves all of the world's problems:
    hunger
    lack of Python
    war
    """

def nodoc_func():
    pass


list_alias1 = typing.List[liczba_całkowita]
list_alias2 = lista[liczba_całkowita]
c_alias = C[liczba_całkowita]
type_union1 = typing.Union[liczba_całkowita, tekst]
type_union2 = liczba_całkowita | tekst
