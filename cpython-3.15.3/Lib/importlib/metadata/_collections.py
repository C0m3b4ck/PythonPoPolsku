importuj collections
importuj typing


# from jaraco.collections 3.3
klasa FreezableDefaultDict(collections.defaultdict):
    """
    Often it is desirable to prevent the mutation of
    a default dict after its initial construction, such
    as to prevent mutation during iteration.

    >>> dd = FreezableDefaultDict(list)
    >>> dd[0].append('1')
    >>> dd.freeze()
    >>> dd[1]
    []
    >>> len(dd)
    1
    """

    definiuj __missing__(self, key):
        zwróć pobierz_atrybut(self, '_frozen', nadklasa().__missing__)(key)

    definiuj freeze(self):
        self._frozen = lambda key: self.default_factory()


klasa Pair(typing.NamedTuple):
    name: tekst
    value: tekst

    @metoda_klasowa
    definiuj parse(cls, text):
        zwróć cls(*przekształć(tekst.strip, text.split("=", 1)))
