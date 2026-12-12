def __getattr__(name):
    if name != 'delgetattr':
        raise BłądAtrybutu
    del zmienne_globalne()['__getattr__']
    raise BłądAtrybutu
