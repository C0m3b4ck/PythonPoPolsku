importuj re

od ._functools importuj method_cache


# from jaraco.text 3.5
klasa FoldedCase(tekst):
    """
    A case insensitive string class; behaves just like str
    except compares equal when the only variation is case.

    >>> s = FoldedCase('hello world')

    >>> s == 'Hello World'
    True

    >>> 'Hello World' == s
    True

    >>> s != 'Hello World'
    False

    >>> s.index('O')
    4

    >>> s.split('O')
    ['hell', ' w', 'rld']

    >>> sorted(map(FoldedCase, ['GAMMA', 'alpha', 'Beta']))
    ['alpha', 'Beta', 'GAMMA']

    Sequence membership is straightforward.

    >>> "Hello World" in [s]
    True
    >>> s in ["Hello World"]
    True

    You may test for set inclusion, but candidate and elements
    must both be folded.

    >>> FoldedCase("Hello World") in {s}
    True
    >>> s in {FoldedCase("Hello World")}
    True

    String inclusion works as long as the FoldedCase object
    is on the right.

    >>> "hello" in FoldedCase("Hello World")
    True

    But not if the FoldedCase object is on the left:

    >>> FoldedCase('hello') in 'Hello World'
    False

    In that case, use in_:

    >>> FoldedCase('hello').in_('Hello World')
    True

    >>> FoldedCase('hello') > FoldedCase('Hello')
    False
    """

    definiuj __lt__(self, other):
        zwróć self.lower() < other.lower()

    definiuj __gt__(self, other):
        zwróć self.lower() > other.lower()

    definiuj __eq__(self, other):
        zwróć self.lower() == other.lower()

    definiuj __ne__(self, other):
        zwróć self.lower() != other.lower()

    definiuj __hash__(self):
        zwróć skrót(self.lower())

    definiuj __contains__(self, other):
        zwróć nadklasa().lower().__contains__(other.lower())

    definiuj in_(self, other):
        "Does self appear in other?"
        zwróć self wewnątrz FoldedCase(other)

    # cache lower since it's likely to be called frequently.
    @method_cache
    definiuj lower(self):
        zwróć nadklasa().lower()

    definiuj index(self, sub):
        zwróć self.lower().index(sub.lower())

    definiuj split(self, splitter=' ', maxsplit=0):
        pattern = re.compile(re.escape(splitter), re.I)
        zwróć pattern.split(self, maxsplit)
