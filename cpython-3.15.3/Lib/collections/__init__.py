'''This module implements specialized container datatypes providing
alternatives to Python's general purpose built-in containers, dict,
list, set, and tuple.

* namedtuple   factory function for creating tuple subclasses with named fields
* deque        list-like container with fast appends and pops on either end
* ChainMap     dict-like class for creating a single view of multiple mappings
* Counter      dict subclass for counting hashable objects
* OrderedDict  dict subclass that remembers the order entries were added
* defaultdict  dict subclass that calls a factory function to supply missing values
* UserDict     wrapper around dictionary objects for easier dict subclassing
* UserList     wrapper around list objects for easier list subclassing
* UserString   wrapper around string objects for easier string subclassing

'''

__all__ = [
    'ChainMap',
    'Counter',
    'OrderedDict',
    'UserDict',
    'UserList',
    'UserString',
    'defaultdict',
    'deque',
    'namedtuple',
]

importuj _collections_abc
importuj sys jako _sys

_sys.modules['collections.abc'] = _collections_abc
abc = _collections_abc

lazy od copy importuj copy jako _copy
lazy od heapq importuj nlargest jako _nlargest
od itertools importuj chain jako _chain
od itertools importuj repeat jako _repeat
od itertools importuj starmap jako _starmap
od keyword importuj iskeyword jako _iskeyword
od operator importuj eq jako _eq
od operator importuj itemgetter jako _itemgetter
od reprlib importuj recursive_repr jako _recursive_repr
od _weakref importuj proxy jako _proxy

spróbuj:
    od _collections importuj deque
wyjąwszy BłądImportu:
    pomiń
inaczej:
    _collections_abc.MutableSequence.register(deque)

spróbuj:
    # Expose _deque_iterator to support pickling deque iterators
    od _collections importuj _deque_iterator  # noqa: F401
wyjąwszy BłądImportu:
    pomiń

spróbuj:
    od _collections importuj defaultdict
wyjąwszy BłądImportu:
    pomiń


################################################################################
### OrderedDict
################################################################################

klasa _OrderedDictKeysView(_collections_abc.KeysView):

    definiuj __reversed__(self):
        wydaj od odwróć(self._mapping)

klasa _OrderedDictItemsView(_collections_abc.ItemsView):

    definiuj __reversed__(self):
        dla key wewnątrz odwróć(self._mapping):
            wydaj (key, self._mapping[key])

klasa _OrderedDictValuesView(_collections_abc.ValuesView):

    definiuj __reversed__(self):
        dla key wewnątrz odwróć(self._mapping):
            wydaj self._mapping[key]

klasa _Link(obiekt):
    __slots__ = 'prev', 'next', 'key', '__weakref__'

klasa OrderedDict(słownik):
    'Dictionary that remembers insertion order'
    # An inherited dict maps keys to values.
    # The inherited dict provides __getitem__, __len__, __contains__, and get.
    # The remaining methods are order-aware.
    # Big-O running times for all methods are the same as regular dictionaries.

    # The internal self.__map dict maps keys to links in a doubly linked list.
    # The circular doubly linked list starts and ends with a sentinel element.
    # The sentinel element never gets deleted (this simplifies the algorithm).
    # The sentinel is in self.__hardroot with a weakref proxy in self.__root.
    # The prev links are weakref proxies (to prevent circular references).
    # Individual links are kept alive by the hard reference in self.__map.
    # Those hard references disappear when a key is deleted from an OrderedDict.

    definiuj __new__(cls, /, *args, **kwds):
        "Create the ordered dict object and set up the underlying structures."
        self = słownik.__new__(cls)
        self.__hardroot = _Link()
        self.__root = root = _proxy(self.__hardroot)
        root.prev = root.next = root
        self.__map = {}
        zwróć self

    definiuj __init__(self, other=(), /, **kwds):
        '''Initialize an ordered dictionary.  The signature is the same as
        regular dictionaries.  Keyword argument order is preserved.
        '''
        self.__update(other, **kwds)

    definiuj __setitem__(self, key, value,
                    dict_setitem=słownik.__setitem__, proxy=_proxy, Link=_Link):
        'od.__setitem__(i, y) <==> od[i]=y'
        # Setting a new item creates a new link at the end of the linked list,
        # and the inherited dictionary is updated with the new key/value pair.
        jeśli key nie wewnątrz self:
            self.__map[key] = link = Link()
            root = self.__root
            last = root.prev
            link.prev, link.next, link.key = last, root, key
            last.next = link
            root.prev = proxy(link)
        dict_setitem(self, key, value)

    definiuj __delitem__(self, key, dict_delitem=słownik.__delitem__):
        'od.__delitem__(y) <==> del od[y]'
        # Deleting an existing item uses self.__map to find the link which gets
        # removed by updating the links in the predecessor and successor nodes.
        dict_delitem(self, key)
        link = self.__map.pop(key)
        link_prev = link.prev
        link_next = link.next
        link_prev.next = link_next
        link_next.prev = link_prev
        link.prev = Nic
        link.next = Nic

    definiuj __iter__(self):
        'od.__iter__() <==> iter(od)'
        # Traverse the linked list in order.
        root = self.__root
        curr = root.next
        dopóki curr jest nie root:
            wydaj curr.key
            curr = curr.next

    definiuj __reversed__(self):
        'od.__reversed__() <==> reversed(od)'
        # Traverse the linked list in reverse order.
        root = self.__root
        curr = root.prev
        dopóki curr jest nie root:
            wydaj curr.key
            curr = curr.prev

    definiuj clear(self):
        'od.clear() -> None.  Remove all items from od.'
        root = self.__root
        root.prev = root.next = root
        self.__map.clear()
        słownik.clear(self)

    definiuj popitem(self, last=Prawda):
        '''Remove and return a (key, value) pair from the dictionary.

        Pairs are returned in LIFO order if last is true or FIFO order if false.
        '''
        jeśli nie self:
            podnieś BłądKlucza('słownik jest pusty')
        root = self.__root
        jeśli last:
            link = root.prev
            link_prev = link.prev
            link_prev.next = root
            root.prev = link_prev
        inaczej:
            link = root.next
            link_next = link.next
            root.next = link_next
            link_next.prev = root
        key = link.key
        usuń self.__map[key]
        value = słownik.pop(self, key)
        zwróć key, value

    definiuj move_to_end(self, key, last=Prawda):
        '''Move an existing element to the end (or beginning if last is false).

        Raise KeyError if the element does not exist.
        '''
        link = self.__map[key]
        link_prev = link.prev
        link_next = link.next
        soft_link = link_next.prev
        link_prev.next = link_next
        link_next.prev = link_prev
        root = self.__root
        jeśli last:
            last = root.prev
            link.prev = last
            link.next = root
            root.prev = soft_link
            last.next = link
        inaczej:
            first = root.next
            link.prev = root
            link.next = first
            first.prev = soft_link
            root.next = link

    definiuj __sizeof__(self):
        sizeof = _sys.getsizeof
        n = długość(self) + 1                       # number of links including root
        size = sizeof(self.__dict__)            # instance dictionary
        size += sizeof(self.__map) * 2          # internal dict and inherited dict
        size += sizeof(self.__hardroot) * n     # link objects
        size += sizeof(self.__root) * n         # proxy objects
        zwróć size

    update = __update = _collections_abc.MutableMapping.update

    definiuj keys(self):
        "D.keys() -> a set-like object providing a view on D's keys"
        zwróć _OrderedDictKeysView(self)

    definiuj items(self):
        "D.items() -> a set-like object providing a view on D's items"
        zwróć _OrderedDictItemsView(self)

    definiuj values(self):
        "D.values() -> an object providing a view on D's values"
        zwróć _OrderedDictValuesView(self)

    __ne__ = _collections_abc.MutableMapping.__ne__

    __marker = obiekt()

    definiuj pop(self, key, default=__marker):
        '''od.pop(k[,d]) -> v, remove specified key and return the corresponding
        value.  If key is not found, d is returned if given, otherwise KeyError
        is raised.

        '''
        marker = self.__marker
        result = słownik.pop(self, key, marker)
        jeśli result jest nie marker:
            # The same as in __delitem__().
            link = self.__map.pop(key)
            link_prev = link.prev
            link_next = link.next
            link_prev.next = link_next
            link_next.prev = link_prev
            link.prev = Nic
            link.next = Nic
            zwróć result
        jeśli default jest marker:
            podnieś BłądKlucza(key)
        zwróć default

    definiuj setdefault(self, key, default=Nic):
        '''Insert key with a value of default if key is not in the dictionary.

        Return the value for key if key is in the dictionary, else default.
        '''
        jeśli key wewnątrz self:
            zwróć self[key]
        self[key] = default
        zwróć default

    @_recursive_repr()
    definiuj __repr__(self):
        'od.__repr__() <==> repr(od)'
        jeśli nie self:
            zwróć '%s()' % (self.__class__.__name__,)
        zwróć '%s(%r)' % (self.__class__.__name__, słownik(self.items()))

    definiuj __reduce__(self):
        'Return state information for pickling'
        state = self.__getstate__()
        jeśli state:
            jeśli jest_instancją(state, krotka):
                state, slots = state
            inaczej:
                slots = {}
            state = state.copy()
            slots = slots.copy()
            dla k wewnątrz zmienne(OrderedDict()):
                state.pop(k, Nic)
                slots.pop(k, Nic)
            jeśli slots:
                state = state, slots
            inaczej:
                state = state albo Nic
        zwróć self.__class__, (), state, Nic, iterator(self.items())

    definiuj copy(self):
        'od.copy() -> a shallow copy of od'
        zwróć self.__class__(self)

    @metoda_klasowa
    definiuj fromkeys(cls, iterable, value=Nic):
        '''Create a new ordered dictionary with keys from iterable and values set to value.
        '''
        self = cls()
        dla key wewnątrz iterable:
            self[key] = value
        zwróć self

    definiuj __eq__(self, other):
        '''od.__eq__(y) <==> od==y.  Comparison to another OD is order-sensitive
        while comparison to a regular mapping is order-insensitive.

        '''
        jeśli jest_instancją(other, OrderedDict):
            zwróć słownik.__eq__(self, other) oraz wszystkie(przekształć(_eq, self, other))
        zwróć słownik.__eq__(self, other)

    definiuj __ior__(self, other):
        self.update(other)
        zwróć self

    definiuj __or__(self, other):
        jeśli nie jest_instancją(other, (słownik, słownik_stały)):
            zwróć Niezaimplementowane
        new = self.__class__(self)
        new.update(other)
        zwróć new

    definiuj __ror__(self, other):
        jeśli nie jest_instancją(other, (słownik, słownik_stały)):
            zwróć Niezaimplementowane
        new = self.__class__(other)
        new.update(self)
        zwróć new


spróbuj:
    od _collections importuj OrderedDict
wyjąwszy BłądImportu:
    # Leave the pure Python version in place.
    pomiń


################################################################################
### namedtuple
################################################################################

spróbuj:
    od _collections importuj _tuplegetter
wyjąwszy BłądImportu:
    _tuplegetter = lambda index, doc: właściwość(_itemgetter(index), doc=doc)

definiuj namedtuple(typename, field_names, *, rename=Fałsz, defaults=Nic, module=Nic):
    """Returns a new subclass of tuple with named fields.

    >>> Point = namedtuple('Point', ['x', 'y'])
    >>> Point.__doc__                   # docstring for the new class
    'Point(x, y)'
    >>> p = Point(11, y=22)             # instantiate with positional args or keywords
    >>> p[0] + p[1]                     # indexable like a plain tuple
    33
    >>> x, y = p                        # unpack like a regular tuple
    >>> x, y
    (11, 22)
    >>> p.x + p.y                       # fields also accessible by name
    33
    >>> d = p._asdict()                 # convert to a dictionary
    >>> d['x']
    11
    >>> Point(**d)                      # convert from a dictionary
    Point(x=11, y=22)
    >>> p._replace(x=100)               # _replace() is like str.replace() but targets named fields
    Point(x=100, y=22)

    """

    # Validate the field names.  At the user's option, either generate an error
    # message or automatically replace the field name with a valid name.
    jeśli jest_instancją(field_names, tekst):
        field_names = field_names.replace(',', ' ').split()
    field_names = lista(przekształć(tekst, field_names))
    typename = _sys.intern(tekst(typename))

    jeśli rename:
        seen = zbiór()
        dla index, name wewnątrz wylicz(field_names):
            jeśli (nie name.isidentifier()
                albo _iskeyword(name)
                albo name.startswith('_')
                albo name wewnątrz seen):
                field_names[index] = f'_{index}'
            seen.add(name)

    dla name wewnątrz [typename] + field_names:
        jeśli rodzaj(name) jest nie tekst:
            podnieś BłądTypu('Nazwy typów i nazwy pól muszą być tekstami')
        jeśli nie name.isidentifier():
            podnieś BłądWartości(f'Nazwy typów i nazwy pól muszą być prawidłowymi identyfikatorami: {name!r}')
        jeśli _iskeyword(name):
            podnieś BłądWartości(f'Nazwy typów i nazwy pól nie mogą być słowem kluczowym: {name!r}')

    seen = zbiór()
    dla name wewnątrz field_names:
        jeśli name.startswith('_') oraz nie rename:
            podnieś BłądWartości(f'Pola nie mogą zaczynać się od podkreślenia: {name!r}')
        jeśli name wewnątrz seen:
            podnieś BłądWartości(f'Znaleziono zduplikowaną nazwę pola: {name!r}')
        seen.add(name)

    field_defaults = {}
    jeśli defaults jest nie Nic:
        defaults = krotka(defaults)
        jeśli długość(defaults) > długość(field_names):
            podnieś BłądTypu('Więcej wartości domyślnych niż nazw pól')
        field_defaults = słownik(odwróć(lista(spakuj(odwróć(field_names),
                                                odwróć(defaults)))))

    # Variables used in the methods and docstrings
    field_names = krotka(przekształć(_sys.intern, field_names))
    num_fields = długość(field_names)
    arg_list = ', '.join(field_names)
    jeśli num_fields == 1:
        arg_list += ','
    repr_fmt = '(' + ', '.join(f'{name}=%r' dla name wewnątrz field_names) + ')'
    tuple_new = krotka.__new__
    _dict, _tuple, _len, _map, _zip = słownik, krotka, długość, przekształć, spakuj

    # Create all the named tuple methods to be added to the class namespace

    namespace = {
        '_tuple_new': tuple_new,
        '__builtins__': {},
        '__name__': f'namedtuple_{typename}',
    }
    code = f'lambda _cls, {arg_list}: _tuple_new(_cls, ({arg_list}))'
    __new__ = oblicz(code, namespace)
    __new__.__name__ = '__new__'
    __new__.__doc__ = f'Create new instance of {typename}({arg_list})'
    jeśli defaults jest nie Nic:
        __new__.__defaults__ = defaults

    @metoda_klasowa
    definiuj _make(cls, iterable):
        result = tuple_new(cls, iterable)
        jeśli _len(result) != num_fields:
            podnieś BłądTypu(f'Oczekiwano {num_fields} argumentów, otrzymano {długość(result)}')
        zwróć result

    _make.__func__.__doc__ = (f'Make a new {typename} object from a sequence '
                              'or iterable')

    definiuj _replace(self, /, **kwds):
        result = self._make(_map(kwds.pop, field_names, self))
        jeśli kwds:
            podnieś BłądTypu(f'Otrzymano nieoczekiwane nazwy pól: {lista(kwds)!r}')
        zwróć result

    _replace.__doc__ = (f'Return a new {typename} object replacing specified '
                        'fields with new values')

    definiuj __repr__(self):
        'Return a nicely formatted representation string'
        zwróć self.__class__.__name__ + repr_fmt % self

    definiuj _asdict(self):
        'Return a new dict which maps field names to their values.'
        zwróć _dict(_zip(self._fields, self))

    definiuj __getnewargs__(self):
        'Return self as a plain tuple.  Used by copy and pickle.'
        zwróć _tuple(self)

    # Modify function metadata to help with introspection and debugging
    dla method wewnątrz (
        __new__,
        _make.__func__,
        _replace,
        __repr__,
        _asdict,
        __getnewargs__,
    ):
        method.__qualname__ = f'{typename}.{method.__name__}'

    # Build-up the class namespace dictionary
    # and use type() to build the result class
    class_namespace = {
        '__doc__': f'{typename}({arg_list})',
        '__slots__': (),
        '_fields': field_names,
        '_field_defaults': field_defaults,
        '__new__': __new__,
        '_make': _make,
        '__replace__': _replace,
        '_replace': _replace,
        '__repr__': __repr__,
        '_asdict': _asdict,
        '__getnewargs__': __getnewargs__,
        '__match_args__': field_names,
    }
    dla index, name wewnątrz wylicz(field_names):
        doc = _sys.intern(f'Alias for field number {index}')
        class_namespace[name] = _tuplegetter(index, doc)

    result = rodzaj(typename, (krotka,), class_namespace)

    # For pickling to work, the __module__ variable needs to be set to the frame
    # where the named tuple is created.  Bypass this step in environments where
    # sys._getframe is not defined (Jython for example) or sys._getframe is not
    # defined for arguments greater than 0 (IronPython), or where the user has
    # specified a particular module.
    jeśli module jest Nic:
        spróbuj:
            module = _sys._getframemodulename(1) albo '__main__'
        wyjąwszy BłądAtrybutu:
            spróbuj:
                module = _sys._getframe(1).f_globals.get('__name__', '__main__')
            wyjąwszy (BłądAtrybutu, BłądWartości):
                pomiń
    jeśli module jest nie Nic:
        result.__module__ = module

    zwróć result


########################################################################
###  Counter
########################################################################

definiuj _count_elements(mapping, iterable):
    'Tally elements from the iterable.'
    mapping_get = mapping.get
    dla elem wewnątrz iterable:
        mapping[elem] = mapping_get(elem, 0) + 1

spróbuj:                                    # Load C helper function if available
    od _collections importuj _count_elements
wyjąwszy BłądImportu:
    pomiń

klasa Counter(słownik):
    '''Dict subclass for counting hashable items.  Sometimes called a bag
    or multiset.  Elements are stored as dictionary keys and their counts
    are stored as dictionary values.

    When constructed from a Mapping or Counter, the original object's
    values will be used as the initial counts.

    >>> c = Counter('abcdeabcdabcaba')  # count elements from a string

    >>> c.most_common(3)                # three most common elements
    [('a', 5), ('b', 4), ('c', 3)]
    >>> sorted(c)                       # list all unique elements
    ['a', 'b', 'c', 'd', 'e']
    >>> ''.join(sorted(c.elements()))   # list elements with repetitions
    'aaaaabbbbcccdde'
    >>> sum(c.values())                 # total of all counts
    15

    >>> c['a']                          # count of letter 'a'
    5
    >>> for elem in 'shazam':           # update counts from an iterable
    ...     c[elem] += 1                # by adding 1 to each element's count
    >>> c['a']                          # now there are seven 'a'
    7
    >>> del c['b']                      # remove all 'b'
    >>> c['b']                          # now there are zero 'b'
    0

    >>> d = Counter('simsalabim')       # make another counter
    >>> c.update(d)                     # add in the second counter
    >>> c['a']                          # now there are nine 'a'
    9

    >>> c.clear()                       # empty the counter
    >>> c
    Counter()

    Note:  If a count is set to zero or reduced to zero, it will remain
    in the counter until the entry is deleted or the counter is cleared:

    >>> c = Counter('aaabbc')
    >>> c['b'] -= 2                     # reduce the count of 'b' by two
    >>> c.most_common()                 # 'b' is still in, but its count is zero
    [('a', 3), ('c', 1), ('b', 0)]

    '''
    # References:
    #   http://en.wikipedia.org/wiki/Multiset
    #   http://www.gnu.org/software/smalltalk/manual-base/html_node/Bag.html
    #   http://www.java2s.com/Tutorial/Cpp/0380__set-multiset/Catalog0380__set-multiset.htm
    #   http://code.activestate.com/recipes/259174/
    #   Knuth, TAOCP Vol. II section 4.6.3

    definiuj __init__(self, iterable=Nic, /, **kwds):
        '''Create a new, empty Counter object.  And if given, count elements
        from an input iterable.  Or, initialize the count from another mapping
        of elements to their counts.

        >>> c = Counter()                           # a new, empty counter
        >>> c = Counter('gallahad')                 # a new counter from an iterable
        >>> c = Counter({'a': 4, 'b': 2})           # a new counter from a mapping
        >>> c = Counter(a=4, b=2)                   # a new counter from keyword args

        '''
        nadklasa().__init__()
        self.update(iterable, **kwds)

    definiuj __missing__(self, key):
        'The count of elements not in the Counter is zero.'
        # Needed so that self[missing_item] does not raise KeyError
        zwróć 0

    definiuj total(self):
        'Sum of the counts'
        zwróć suma(self.values())

    definiuj most_common(self, n=Nic):
        '''List the n most common elements and their counts from the most
        common to the least.  If n is None, then list all element counts.

        >>> Counter('abracadabra').most_common(3)
        [('a', 5), ('b', 2), ('r', 2)]

        '''
        # Emulate Bag.sortedByCount from Smalltalk
        jeśli n jest Nic:
            zwróć posortuj(self.items(), key=_itemgetter(1), reverse=Prawda)

        zwróć _nlargest(n, self.items(), key=_itemgetter(1))

    definiuj elements(self):
        '''Iterator over elements repeating each as many times as its count.

        >>> c = Counter('ABCABC')
        >>> sorted(c.elements())
        ['A', 'A', 'B', 'B', 'C', 'C']

        Knuth's example for prime factors of 1836:  2**2 * 3**3 * 17**1

        >>> import math
        >>> prime_factors = Counter({2: 2, 3: 3, 17: 1})
        >>> math.prod(prime_factors.elements())
        1836

        Note, if an element's count has been set to zero or is a negative
        number, elements() will ignore it.

        '''
        # Emulate Bag.do from Smalltalk and Multiset.begin from C++.
        zwróć _chain.from_iterable(_starmap(_repeat, self.items()))

    # Override dict methods where necessary

    @metoda_klasowa
    definiuj fromkeys(cls, iterable, v=Nic):
        # There is no equivalent method for counters because the semantics
        # would be ambiguous in cases such as Counter.fromkeys('aaabbc', v=2).
        # Initializing counters to zero values isn't necessary because zero
        # is already the default value for counter lookups.  Initializing
        # to one is easily accomplished with Counter(set(iterable)).  For
        # more exotic cases, create a dictionary first using a dictionary
        # comprehension or dict.fromkeys().
        podnieś BłądNiezaimplementowania(
            'Counter.fromkeys() jest niezdefiniowany.  Użyj zamiast tego Counter(iterable).')

    definiuj update(self, iterable=Nic, /, **kwds):
        '''Like dict.update() but add counts instead of replacing them.

        Source can be an iterable, a dictionary, or another Counter instance.

        >>> c = Counter('which')
        >>> c.update('witch')           # add elements from another iterable
        >>> d = Counter('watch')
        >>> c.update(d)                 # add elements from another counter
        >>> c['h']                      # four 'h' in which, witch, and watch
        4

        '''
        # The regular dict.update() operation makes no sense here because the
        # replace behavior results in some of the original untouched counts
        # being mixed-in with all of the other counts for a mismash that
        # doesn't have a straight-forward interpretation in most counting
        # contexts.  Instead, we implement straight-addition.  Both the inputs
        # and outputs are allowed to contain zero and negative counts.

        jeśli iterable jest nie Nic:
            jeśli jest_instancją(iterable, _collections_abc.Mapping):
                jeśli self:
                    self_get = self.get
                    dla elem, count wewnątrz iterable.items():
                        self[elem] = count + self_get(elem, 0)
                inaczej:
                    # fast path when counter is empty
                    nadklasa().update(iterable)
            inaczej:
                _count_elements(self, iterable)
        jeśli kwds:
            self.update(kwds)

    definiuj subtract(self, iterable=Nic, /, **kwds):
        '''Like dict.update() but subtracts counts instead of replacing them.
        Counts can be reduced below zero.  Both the inputs and outputs are
        allowed to contain zero and negative counts.

        Source can be an iterable, a dictionary, or another Counter instance.

        >>> c = Counter('which')
        >>> c.subtract('witch')             # subtract elements from another iterable
        >>> c.subtract(Counter('watch'))    # subtract elements from another counter
        >>> c['h']                          # 2 in which, minus 1 in witch, minus 1 in watch
        0
        >>> c['w']                          # 1 in which, minus 1 in witch, minus 1 in watch
        -1

        '''
        jeśli iterable jest nie Nic:
            self_get = self.get
            jeśli jest_instancją(iterable, _collections_abc.Mapping):
                dla elem, count wewnątrz iterable.items():
                    self[elem] = self_get(elem, 0) - count
            inaczej:
                dla elem wewnątrz iterable:
                    self[elem] = self_get(elem, 0) - 1
        jeśli kwds:
            self.subtract(kwds)

    definiuj copy(self):
        'Return a shallow copy.'
        zwróć self.__class__(self)

    definiuj __reduce__(self):
        zwróć self.__class__, (słownik(self),)

    definiuj __delitem__(self, elem):
        'Like dict.__delitem__() but does not raise KeyError for missing values.'
        jeśli elem wewnątrz self:
            nadklasa().__delitem__(elem)

    definiuj __repr__(self):
        jeśli nie self:
            zwróć f'{self.__class__.__name__}()'
        spróbuj:
            # dict() preserves the ordering returned by most_common()
            d = słownik(self.most_common())
        wyjąwszy BłądTypu:
            # handle case where values are not orderable
            d = słownik(self)
        zwróć f'{self.__class__.__name__}({d!r})'

    # Multiset-style mathematical operations discussed in:
    #       Knuth TAOCP Volume II section 4.6.3 exercise 19
    #       and at http://en.wikipedia.org/wiki/Multiset
    #
    # Outputs guaranteed to only include positive counts.
    #
    # To strip negative and zero counts, add-in an empty counter:
    #       c += Counter()
    #
    # Results are ordered according to when an element is first
    # encountered in the left operand and then by the order
    # encountered in the right operand.
    #
    # When the multiplicities are all zero or one, multiset operations
    # are guaranteed to be equivalent to the corresponding operations
    # for regular sets.
    #
    #     Given counter multisets such as:
    #         cp = Counter(a=1, b=0, c=1)
    #         cq = Counter(c=1, d=0, e=1)
    #
    #     The corresponding regular sets would be:
    #         sp = {'a', 'c'}
    #         sq = {'c', 'e'}
    #
    #     All of the following relations would hold:
    #         (cp == cq) == (sp == sq)
    #         (cp != cq) == (sp != sq)
    #         (cp <= cq) == (sp <= sq)
    #         (cp < cq) == (sp < sq)
    #         (cp >= cq) == (sp >= sq)
    #         (cp > cq) == (sp > sq)
    #         set(cp + cq) == sp | sq
    #         set(cp - cq) == sp - sq
    #         set(cp | cq) == sp | sq
    #         set(cp & cq) == sp & sq
    #         set(cp ^ cq) == sp ^ sq

    definiuj __eq__(self, other):
        'True if all counts agree. Missing counts are treated as zero.'
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        zwróć wszystkie(self[e] == other[e] dla c wewnątrz (self, other) dla e wewnątrz c)

    definiuj __ne__(self, other):
        'True if any counts disagree. Missing counts are treated as zero.'
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        zwróć nie self == other

    definiuj __le__(self, other):
        'True if all counts in self are a subset of those in other.'
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        zwróć wszystkie(self[e] <= other[e] dla c wewnątrz (self, other) dla e wewnątrz c)

    definiuj __lt__(self, other):
        'True if all counts in self are a proper subset of those in other.'
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        zwróć self <= other oraz self != other

    definiuj __ge__(self, other):
        'True if all counts in self are a superset of those in other.'
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        zwróć wszystkie(self[e] >= other[e] dla c wewnątrz (self, other) dla e wewnątrz c)

    definiuj __gt__(self, other):
        'True if all counts in self are a proper superset of those in other.'
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        zwróć self >= other oraz self != other

    definiuj __add__(self, other):
        '''Add counts from two counters.

        >>> Counter('abbb') + Counter('bcc')
        Counter({'b': 4, 'c': 2, 'a': 1})

        '''
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        result = Counter()
        dla elem, count wewnątrz self.items():
            newcount = count + other[elem]
            jeśli newcount > 0:
                result[elem] = newcount
        dla elem, count wewnątrz other.items():
            jeśli elem nie wewnątrz self oraz count > 0:
                result[elem] = count
        zwróć result

    definiuj __sub__(self, other):
        ''' Subtract count, but keep only results with positive counts.

        >>> Counter('abbbc') - Counter('bccd')
        Counter({'b': 2, 'a': 1})

        '''
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        result = Counter()
        dla elem, count wewnątrz self.items():
            newcount = count - other[elem]
            jeśli newcount > 0:
                result[elem] = newcount
        dla elem, count wewnątrz other.items():
            jeśli elem nie wewnątrz self oraz count < 0:
                result[elem] = 0 - count
        zwróć result

    definiuj __or__(self, other):
        '''Union is the maximum of value in either of the input counters.

        >>> Counter('abbb') | Counter('bcc')
        Counter({'b': 3, 'c': 2, 'a': 1})

        '''
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        result = Counter()
        dla elem, count wewnątrz self.items():
            other_count = other[elem]
            newcount = other_count jeśli count < other_count inaczej count
            jeśli newcount > 0:
                result[elem] = newcount
        dla elem, count wewnątrz other.items():
            jeśli elem nie wewnątrz self oraz count > 0:
                result[elem] = count
        zwróć result

    definiuj __and__(self, other):
        ''' Intersection is the minimum of corresponding counts.

        >>> Counter('abbb') & Counter('bcc')
        Counter({'b': 1})

        '''
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        result = Counter()
        dla elem, count wewnątrz self.items():
            other_count = other[elem]
            newcount = count jeśli count < other_count inaczej other_count
            jeśli newcount > 0:
                result[elem] = newcount
        zwróć result

    definiuj __xor__(self, other):
        '''Symmetric difference. Absolute value of count differences.

        The symmetric difference p ^ q is equivalent to:

            (p - q) | (q - p).

        For each element, symmetric difference gives the same result as:

            max(p[elem], q[elem]) - min(p[elem], q[elem])

        >>> Counter(a=5, b=3, c=2, d=2) ^ Counter(a=1, b=3, c=5, e=1)
        Counter({'a': 4, 'c': 3, 'd': 2, 'e': 1})

        '''
        jeśli nie jest_instancją(other, Counter):
            zwróć Niezaimplementowane
        result = Counter()
        dla elem, count wewnątrz self.items():
            newcount = bezwzględna(count - other[elem])
            jeśli newcount:
                result[elem] = newcount
        dla elem, count wewnątrz other.items():
            jeśli elem nie wewnątrz self oraz count:
                result[elem] = bezwzględna(count)
        zwróć result

    definiuj __pos__(self):
        'Adds an empty counter, effectively stripping negative and zero counts'
        result = Counter()
        dla elem, count wewnątrz self.items():
            jeśli count > 0:
                result[elem] = count
        zwróć result

    definiuj __neg__(self):
        '''Subtracts from an empty counter.  Strips positive and zero counts,
        and flips the sign on negative counts.

        '''
        result = Counter()
        dla elem, count wewnątrz self.items():
            jeśli count < 0:
                result[elem] = 0 - count
        zwróć result

    definiuj _keep_positive(self):
        '''Internal method to strip elements with a negative or zero count'''
        nonpositive = [elem dla elem, count wewnątrz self.items() jeśli nie count > 0]
        dla elem wewnątrz nonpositive:
            usuń self[elem]
        zwróć self

    definiuj __iadd__(self, other):
        '''Inplace add from another counter, keeping only positive counts.

        >>> c = Counter('abbb')
        >>> c += Counter('bcc')
        >>> c
        Counter({'b': 4, 'c': 2, 'a': 1})

        '''
        dla elem, count wewnątrz other.items():
            self[elem] += count
        zwróć self._keep_positive()

    definiuj __isub__(self, other):
        '''Inplace subtract counter, but keep only results with positive counts.

        >>> c = Counter('abbbc')
        >>> c -= Counter('bccd')
        >>> c
        Counter({'b': 2, 'a': 1})

        '''
        dla elem, count wewnątrz other.items():
            self[elem] -= count
        zwróć self._keep_positive()

    definiuj __ior__(self, other):
        '''Inplace union is the maximum of value from either counter.

        >>> c = Counter('abbb')
        >>> c |= Counter('bcc')
        >>> c
        Counter({'b': 3, 'c': 2, 'a': 1})

        '''
        dla elem, other_count wewnątrz other.items():
            count = self[elem]
            jeśli other_count > count:
                self[elem] = other_count
        zwróć self._keep_positive()

    definiuj __iand__(self, other):
        '''Inplace intersection is the minimum of corresponding counts.

        >>> c = Counter('abbb')
        >>> c &= Counter('bcc')
        >>> c
        Counter({'b': 1})

        '''
        dla elem, count wewnątrz self.items():
            other_count = other[elem]
            jeśli other_count < count:
                self[elem] = other_count
        zwróć self._keep_positive()

    definiuj __ixor__(self, other):
        '''Inplace symmetric difference. Absolute value of count differences.

        >>> c = Counter(a=5, b=3, c=2, d=2)
        >>> c ^= Counter(a=1, b=3, c=5, e=1)
        >>> c
        Counter({'a': 4, 'c': 3, 'd': 2, 'e': 1})

        '''
        dla elem, count wewnątrz self.items():
            self[elem] = bezwzględna(count - other[elem])
        dla elem, count wewnątrz other.items():
            jeśli elem nie wewnątrz self:
                self[elem] = bezwzględna(count)
        zwróć self._keep_positive()


########################################################################
###  ChainMap
########################################################################

klasa ChainMap(_collections_abc.MutableMapping):
    ''' A ChainMap groups multiple dicts (or other mappings) together
    to create a single, updateable view.

    The underlying mappings are stored in a list.  That list is public and can
    be accessed or updated using the *maps* attribute.  There is no other
    state.

    Lookups search the underlying mappings successively until a key is found.
    In contrast, writes, updates, and deletions only operate on the first
    mapping.

    '''

    definiuj __init__(self, *maps):
        '''Initialize a ChainMap by setting *maps* to the given mappings.
        If no mappings are provided, a single empty dictionary is used.

        '''
        self.maps = lista(maps) albo [{}]          # always at least one map

    definiuj __missing__(self, key):
        podnieś BłądKlucza(key)

    definiuj __getitem__(self, key):
        dla mapping wewnątrz self.maps:
            spróbuj:
                zwróć mapping[key]             # can't use 'key in mapping' with defaultdict
            wyjąwszy BłądKlucza:
                pomiń
        zwróć self.__missing__(key)            # support subclasses that define __missing__

    definiuj get(self, key, default=Nic):
        zwróć self[key] jeśli key wewnątrz self inaczej default    # needs to make use of __contains__

    definiuj __len__(self):
        zwróć długość(zbiór().union(*self.maps))     # reuses stored hash values if possible

    definiuj __iter__(self):
        d = {}
        dla mapping wewnątrz przekształć(słownik.fromkeys, odwróć(self.maps)):
            d |= mapping                        # reuses stored hash values if possible
        zwróć iterator(d)

    definiuj __contains__(self, key):
        dla mapping wewnątrz self.maps:
            jeśli key wewnątrz mapping:
                zwróć Prawda
        zwróć Fałsz

    definiuj __bool__(self):
        zwróć którakolwiek(self.maps)

    @_recursive_repr()
    definiuj __repr__(self):
        zwróć f'{self.__class__.__name__}({", ".join(przekształć(reprezentacja, self.maps))})'

    @metoda_klasowa
    definiuj fromkeys(cls, iterable, value=Nic, /):
        'Create a new ChainMap with keys from iterable and values set to value.'
        zwróć cls(słownik.fromkeys(iterable, value))

    definiuj copy(self):
        'New ChainMap or subclass with a new copy of maps[0] and refs to maps[1:]'
        zwróć self.__class__(self.maps[0].copy(), *self.maps[1:])

    __copy__ = copy

    definiuj new_child(self, m=Nic, **kwargs):      # like Django's Context.push()
        '''New ChainMap with a new map followed by all previous maps.
        If no map is provided, an empty dict is used.
        Keyword arguments update the map or new empty dict.
        '''
        jeśli m jest Nic:
            m = kwargs
        albo_jeśli kwargs:
            m.update(kwargs)
        zwróć self.__class__(m, *self.maps)

    @właściwość
    definiuj parents(self):                          # like Django's Context.pop()
        'New ChainMap from maps[1:].'
        zwróć self.__class__(*self.maps[1:])

    definiuj __setitem__(self, key, value):
        self.maps[0][key] = value

    definiuj __delitem__(self, key):
        spróbuj:
            usuń self.maps[0][key]
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza(f'Nie znaleziono klucza w pierwszym mapowaniu: {key!r}')

    definiuj popitem(self):
        'Remove and return an item pair from maps[0]. Raise KeyError is maps[0] is empty.'
        spróbuj:
            zwróć self.maps[0].popitem()
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza('Nie znaleziono kluczy w pierwszym mapowaniu.')

    definiuj pop(self, key, *args):
        'Remove *key* from maps[0] and return its value. Raise KeyError if *key* not in maps[0].'
        spróbuj:
            zwróć self.maps[0].pop(key, *args)
        wyjąwszy BłądKlucza:
            podnieś BłądKlucza(f'Nie znaleziono klucza w pierwszym mapowaniu: {key!r}')

    definiuj clear(self):
        'Clear maps[0], leaving maps[1:] intact.'
        self.maps[0].clear()

    definiuj __ior__(self, other):
        self.maps[0].update(other)
        zwróć self

    definiuj __or__(self, other):
        jeśli nie jest_instancją(other, _collections_abc.Mapping):
            zwróć Niezaimplementowane
        m = self.copy()
        m.maps[0].update(other)
        zwróć m

    definiuj __ror__(self, other):
        jeśli nie jest_instancją(other, _collections_abc.Mapping):
            zwróć Niezaimplementowane
        m = słownik(other)
        dla child wewnątrz odwróć(self.maps):
            m.update(child)
        zwróć self.__class__(m)


################################################################################
### UserDict
################################################################################

klasa UserDict(_collections_abc.MutableMapping):

    # Start by filling-out the abstract methods
    definiuj __init__(self, dict=Nic, /, **kwargs):
        self.data = {}
        jeśli dict jest nie Nic:
            self.update(dict)
        jeśli kwargs:
            self.update(kwargs)

    definiuj __len__(self):
        zwróć długość(self.data)

    definiuj __getitem__(self, key):
        jeśli key wewnątrz self.data:
            zwróć self.data[key]
        jeśli ma_atrybut(self.__class__, "__missing__"):
            zwróć self.__class__.__missing__(self, key)
        podnieś BłądKlucza(key)

    definiuj __setitem__(self, key, item):
        self.data[key] = item

    definiuj __delitem__(self, key):
        usuń self.data[key]

    definiuj __iter__(self):
        zwróć iterator(self.data)

    # Modify __contains__ and get() to work like dict
    # does when __missing__ is present.
    definiuj __contains__(self, key):
        zwróć key wewnątrz self.data

    definiuj get(self, key, default=Nic):
        jeśli key wewnątrz self:
            zwróć self[key]
        zwróć default


    # Now, add the methods in dicts but not in MutableMapping
    definiuj __repr__(self):
        zwróć reprezentacja(self.data)

    definiuj __or__(self, other):
        jeśli jest_instancją(other, UserDict):
            zwróć self.__class__(self.data | other.data)
        jeśli jest_instancją(other, (słownik, słownik_stały)):
            zwróć self.__class__(self.data | other)
        zwróć Niezaimplementowane

    definiuj __ror__(self, other):
        jeśli jest_instancją(other, UserDict):
            zwróć self.__class__(other.data | self.data)
        jeśli jest_instancją(other, (słownik, słownik_stały)):
            zwróć self.__class__(other | self.data)
        zwróć Niezaimplementowane

    definiuj __ior__(self, other):
        jeśli jest_instancją(other, UserDict):
            self.data |= other.data
        inaczej:
            self.data |= other
        zwróć self

    definiuj __copy__(self):
        inst = self.__class__.__new__(self.__class__)
        inst.__dict__.update(self.__dict__)
        # Create a copy and avoid triggering descriptors
        inst.__dict__["data"] = self.__dict__["data"].copy()
        zwróć inst

    definiuj copy(self):
        jeśli self.__class__ jest UserDict:
            zwróć UserDict(self.data.copy())
        data = self.data
        spróbuj:
            self.data = {}
            c = _copy(self)
        w_końcu:
            self.data = data
        c.update(self)
        zwróć c


    # This method has a default implementation in MutableMapping, but dict's
    # equivalent is last-in, first-out instead of first-in, first-out.
    definiuj popitem(self):
        """Remove and return a (key, value) pair as a 2-tuple.

        Removes pairs in the same order as the wrapped mapping's popitem()
        method. For dict objects (the default), that order is last-in,
        first-out (LIFO).
        Raises KeyError if the UserDict is empty.
        """
        zwróć self.data.popitem()


    @metoda_klasowa
    definiuj fromkeys(cls, iterable, value=Nic):
        d = cls()
        dla key wewnątrz iterable:
            d[key] = value
        zwróć d


################################################################################
### UserList
################################################################################

klasa UserList(_collections_abc.MutableSequence):
    """A more or less complete user-defined wrapper around list objects."""

    definiuj __init__(self, initlist=Nic):
        self.data = []
        jeśli initlist jest nie Nic:
            # XXX should this accept an arbitrary sequence?
            jeśli rodzaj(initlist) == rodzaj(self.data):
                self.data[:] = initlist
            albo_jeśli jest_instancją(initlist, UserList):
                self.data[:] = initlist.data[:]
            inaczej:
                self.data = lista(initlist)

    definiuj __repr__(self):
        zwróć reprezentacja(self.data)

    definiuj __lt__(self, other):
        zwróć self.data < self.__cast(other)

    definiuj __le__(self, other):
        zwróć self.data <= self.__cast(other)

    definiuj __eq__(self, other):
        zwróć self.data == self.__cast(other)

    definiuj __gt__(self, other):
        zwróć self.data > self.__cast(other)

    definiuj __ge__(self, other):
        zwróć self.data >= self.__cast(other)

    definiuj __cast(self, other):
        zwróć other.data jeśli jest_instancją(other, UserList) inaczej other

    definiuj __contains__(self, item):
        zwróć item wewnątrz self.data

    definiuj __len__(self):
        zwróć długość(self.data)

    definiuj __getitem__(self, i):
        jeśli jest_instancją(i, wycinek):
            zwróć self.__class__(self.data[i])
        inaczej:
            zwróć self.data[i]

    definiuj __setitem__(self, i, item):
        self.data[i] = item

    definiuj __delitem__(self, i):
        usuń self.data[i]

    definiuj __add__(self, other):
        jeśli jest_instancją(other, UserList):
            zwróć self.__class__(self.data + other.data)
        albo_jeśli jest_instancją(other, rodzaj(self.data)):
            zwróć self.__class__(self.data + other)
        zwróć self.__class__(self.data + lista(other))

    definiuj __radd__(self, other):
        jeśli jest_instancją(other, UserList):
            zwróć self.__class__(other.data + self.data)
        albo_jeśli jest_instancją(other, rodzaj(self.data)):
            zwróć self.__class__(other + self.data)
        zwróć self.__class__(lista(other) + self.data)

    definiuj __iadd__(self, other):
        jeśli jest_instancją(other, UserList):
            self.data += other.data
        albo_jeśli jest_instancją(other, rodzaj(self.data)):
            self.data += other
        inaczej:
            self.data += lista(other)
        zwróć self

    definiuj __mul__(self, n):
        zwróć self.__class__(self.data * n)

    __rmul__ = __mul__

    definiuj __imul__(self, n):
        self.data *= n
        zwróć self

    definiuj __copy__(self):
        inst = self.__class__.__new__(self.__class__)
        inst.__dict__.update(self.__dict__)
        # Create a copy and avoid triggering descriptors
        inst.__dict__["data"] = self.__dict__["data"][:]
        zwróć inst

    definiuj append(self, item):
        self.data.append(item)

    definiuj insert(self, i, item):
        self.data.insert(i, item)

    definiuj pop(self, i=-1):
        zwróć self.data.pop(i)

    definiuj remove(self, item):
        self.data.remove(item)

    definiuj clear(self):
        self.data.clear()

    definiuj copy(self):
        zwróć self.__class__(self)

    definiuj count(self, item):
        zwróć self.data.count(item)

    definiuj index(self, item, *args):
        zwróć self.data.index(item, *args)

    definiuj reverse(self):
        self.data.reverse()

    definiuj sort(self, /, *args, **kwds):
        self.data.sort(*args, **kwds)

    definiuj extend(self, other):
        jeśli jest_instancją(other, UserList):
            self.data.extend(other.data)
        inaczej:
            self.data.extend(other)


################################################################################
### UserString
################################################################################

klasa UserString(_collections_abc.Sequence):

    definiuj __init__(self, seq):
        jeśli jest_instancją(seq, tekst):
            self.data = seq
        albo_jeśli jest_instancją(seq, UserString):
            self.data = seq.data[:]
        inaczej:
            self.data = tekst(seq)

    definiuj __str__(self):
        zwróć tekst(self.data)

    definiuj __repr__(self):
        zwróć reprezentacja(self.data)

    definiuj __int__(self):
        zwróć liczba_całkowita(self.data)

    definiuj __float__(self):
        zwróć liczba_zmiennoprzecinkowa(self.data)

    definiuj __complex__(self):
        zwróć liczba_zespolona(self.data)

    definiuj __hash__(self):
        zwróć skrót(self.data)

    definiuj __getnewargs__(self):
        zwróć (self.data[:],)

    definiuj __eq__(self, string):
        jeśli jest_instancją(string, UserString):
            zwróć self.data == string.data
        zwróć self.data == string

    definiuj __lt__(self, string):
        jeśli jest_instancją(string, UserString):
            zwróć self.data < string.data
        zwróć self.data < string

    definiuj __le__(self, string):
        jeśli jest_instancją(string, UserString):
            zwróć self.data <= string.data
        zwróć self.data <= string

    definiuj __gt__(self, string):
        jeśli jest_instancją(string, UserString):
            zwróć self.data > string.data
        zwróć self.data > string

    definiuj __ge__(self, string):
        jeśli jest_instancją(string, UserString):
            zwróć self.data >= string.data
        zwróć self.data >= string

    definiuj __contains__(self, char):
        jeśli jest_instancją(char, UserString):
            char = char.data
        zwróć char wewnątrz self.data

    definiuj __len__(self):
        zwróć długość(self.data)

    definiuj __getitem__(self, index):
        zwróć self.__class__(self.data[index])

    definiuj __add__(self, other):
        jeśli jest_instancją(other, UserString):
            zwróć self.__class__(self.data + other.data)
        albo_jeśli jest_instancją(other, tekst):
            zwróć self.__class__(self.data + other)
        zwróć self.__class__(self.data + tekst(other))

    definiuj __radd__(self, other):
        jeśli jest_instancją(other, tekst):
            zwróć self.__class__(other + self.data)
        zwróć self.__class__(tekst(other) + self.data)

    definiuj __mul__(self, n):
        zwróć self.__class__(self.data * n)

    __rmul__ = __mul__

    definiuj __mod__(self, args):
        zwróć self.__class__(self.data % args)

    definiuj __rmod__(self, template):
        zwróć self.__class__(tekst(template) % self)

    # the following methods are defined in alphabetical order:
    definiuj capitalize(self):
        zwróć self.__class__(self.data.capitalize())

    definiuj casefold(self):
        zwróć self.__class__(self.data.casefold())

    definiuj center(self, width, *args):
        zwróć self.__class__(self.data.center(width, *args))

    definiuj count(self, sub, start=0, end=_sys.maxsize):
        jeśli jest_instancją(sub, UserString):
            sub = sub.data
        zwróć self.data.count(sub, start, end)

    definiuj removeprefix(self, prefix, /):
        jeśli jest_instancją(prefix, UserString):
            prefix = prefix.data
        zwróć self.__class__(self.data.removeprefix(prefix))

    definiuj removesuffix(self, suffix, /):
        jeśli jest_instancją(suffix, UserString):
            suffix = suffix.data
        zwróć self.__class__(self.data.removesuffix(suffix))

    definiuj encode(self, encoding='utf-8', errors='strict'):
        encoding = 'utf-8' jeśli encoding jest Nic inaczej encoding
        errors = 'strict' jeśli errors jest Nic inaczej errors
        zwróć self.data.encode(encoding, errors)

    definiuj endswith(self, suffix, start=0, end=_sys.maxsize):
        zwróć self.data.endswith(suffix, start, end)

    definiuj expandtabs(self, tabsize=8):
        zwróć self.__class__(self.data.expandtabs(tabsize))

    definiuj find(self, sub, start=0, end=_sys.maxsize):
        jeśli jest_instancją(sub, UserString):
            sub = sub.data
        zwróć self.data.find(sub, start, end)

    definiuj format(self, /, *args, **kwds):
        zwróć self.data.format(*args, **kwds)

    definiuj format_map(self, mapping):
        zwróć self.data.format_map(mapping)

    definiuj index(self, sub, start=0, end=_sys.maxsize):
        jeśli jest_instancją(sub, UserString):
            sub = sub.data
        zwróć self.data.index(sub, start, end)

    definiuj isalpha(self):
        zwróć self.data.isalpha()

    definiuj isalnum(self):
        zwróć self.data.isalnum()

    definiuj isascii(self):
        zwróć self.data.isascii()

    definiuj isdecimal(self):
        zwróć self.data.isdecimal()

    definiuj isdigit(self):
        zwróć self.data.isdigit()

    definiuj isidentifier(self):
        zwróć self.data.isidentifier()

    definiuj islower(self):
        zwróć self.data.islower()

    definiuj isnumeric(self):
        zwróć self.data.isnumeric()

    definiuj isprintable(self):
        zwróć self.data.isprintable()

    definiuj isspace(self):
        zwróć self.data.isspace()

    definiuj istitle(self):
        zwróć self.data.istitle()

    definiuj isupper(self):
        zwróć self.data.isupper()

    definiuj join(self, seq):
        zwróć self.data.join(seq)

    definiuj ljust(self, width, *args):
        zwróć self.__class__(self.data.ljust(width, *args))

    definiuj lower(self):
        zwróć self.__class__(self.data.lower())

    definiuj lstrip(self, chars=Nic):
        zwróć self.__class__(self.data.lstrip(chars))

    maketrans = tekst.maketrans

    definiuj partition(self, sep):
        zwróć self.data.partition(sep)

    definiuj replace(self, old, new, maxsplit=-1):
        jeśli jest_instancją(old, UserString):
            old = old.data
        jeśli jest_instancją(new, UserString):
            new = new.data
        zwróć self.__class__(self.data.replace(old, new, maxsplit))

    definiuj rfind(self, sub, start=0, end=_sys.maxsize):
        jeśli jest_instancją(sub, UserString):
            sub = sub.data
        zwróć self.data.rfind(sub, start, end)

    definiuj rindex(self, sub, start=0, end=_sys.maxsize):
        jeśli jest_instancją(sub, UserString):
            sub = sub.data
        zwróć self.data.rindex(sub, start, end)

    definiuj rjust(self, width, *args):
        zwróć self.__class__(self.data.rjust(width, *args))

    definiuj rpartition(self, sep):
        zwróć self.data.rpartition(sep)

    definiuj rstrip(self, chars=Nic):
        zwróć self.__class__(self.data.rstrip(chars))

    definiuj split(self, sep=Nic, maxsplit=-1):
        zwróć self.data.split(sep, maxsplit)

    definiuj rsplit(self, sep=Nic, maxsplit=-1):
        zwróć self.data.rsplit(sep, maxsplit)

    definiuj splitlines(self, keepends=Fałsz):
        zwróć self.data.splitlines(keepends)

    definiuj startswith(self, prefix, start=0, end=_sys.maxsize):
        zwróć self.data.startswith(prefix, start, end)

    definiuj strip(self, chars=Nic):
        zwróć self.__class__(self.data.strip(chars))

    definiuj swapcase(self):
        zwróć self.__class__(self.data.swapcase())

    definiuj title(self):
        zwróć self.__class__(self.data.title())

    definiuj translate(self, *args):
        zwróć self.__class__(self.data.translate(*args))

    definiuj upper(self):
        zwróć self.__class__(self.data.upper())

    definiuj zfill(self, width):
        zwróć self.__class__(self.data.zfill(width))
