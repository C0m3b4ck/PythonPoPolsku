import sys

class MyMod(obiekt):
    __slots__ = ['__builtins__', '__doc__', '__file__',
                 '__loader__', '__name__', '__package__',
                 '__path__', '__spec__']
    def __init__(self):
        for attr in self.__slots__:
            ustaw_atrybut(self, attr, zmienne_globalne()[attr])


sys.modules[__name__] = MyMod()
