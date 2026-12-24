# Copyright 2007 Google, Inc. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Abstract Base Classes (ABCs) for collections, according to PEP 3119.

Unit tests are in test_collections.
"""

############ Maintenance notes #########################################
#
# ABCs are different from other standard library modules in that they
# specify compliance tests.  In general, once an ABC has been published,
# new methods (either abstract or concrete) cannot be added.
#
# Though classes that inherit from an ABC would automatically receive a
# new mixin method, registered classes would become non-compliant and
# violate the contract promised by ``isinstance(someobj, SomeABC)``.
#
# Though irritating, the correct procedure for adding new abstract or
# mixin methods is to create a new ABC as a subclass of the previous
# ABC.  For example, union(), intersection(), and difference() cannot
# be added to Set but could go into a new ABC that extends Set.
#
# Because they are so hard to change, new ABCs should have their APIs
# carefully thought through prior to publication.
#
# Since ABCMeta only checks for the presence of methods, it is possible
# to alter the signature of a method by adding optional arguments
# or changing parameters names.  This is still a bit dubious but at
# least it won't cause isinstance() to return an incorrect result.
#
#
#######################################################################

od abc importuj ABCMeta, abstractmethod
importuj sys

GenericAlias = rodzaj(lista[liczba_całkowita])
EllipsisType = rodzaj(...)
definiuj _f(): pomiń
FunctionType = rodzaj(_f)
usuń _f

__all__ = ["Awaitable", "Coroutine",
           "AsyncIterable", "AsyncIterator", "AsyncGenerator",
           "Hashable", "Iterable", "Iterator", "Generator", "Reversible",
           "Sized", "Container", "Callable", "Collection",
           "Set", "MutableSet",
           "Mapping", "MutableMapping",
           "MappingView", "KeysView", "ItemsView", "ValuesView",
           "Sequence", "MutableSequence",
           "Buffer",
           ]

# This module has been renamed from collections.abc to _collections_abc to
# speed up interpreter startup. Some of the types such as MutableMapping are
# required early but collections module imports a lot of other modules.
# See issue #19218
__name__ = "collections.abc"

# Private list of types that we want to register with the various ABCs
# so that they will pass tests like:
#       it = iter(somebytearray)
#       assert isinstance(it, Iterable)
# Note:  in other implementations, these types might not be distinct
# and they may have their own implementation specific types that
# are not included on this list.
bytes_iterator = rodzaj(iterator(b''))
bytearray_iterator = rodzaj(iterator(tablica_bajtów()))
#callable_iterator = ???
dict_keyiterator = rodzaj(iterator({}.keys()))
dict_valueiterator = rodzaj(iterator({}.values()))
dict_itemiterator = rodzaj(iterator({}.items()))
list_iterator = rodzaj(iterator([]))
list_reverseiterator = rodzaj(iterator(odwróć([])))
range_iterator = rodzaj(iterator(zakres(0)))
longrange_iterator = rodzaj(iterator(zakres(1 << 1000)))
set_iterator = rodzaj(iterator(zbiór()))
str_iterator = rodzaj(iterator(""))
tuple_iterator = rodzaj(iterator(()))
zip_iterator = rodzaj(iterator(spakuj()))
## views ##
dict_keys = rodzaj({}.keys())
dict_values = rodzaj({}.values())
dict_items = rodzaj({}.items())
## misc ##
mappingproxy = rodzaj(rodzaj.__dict__)
definiuj _get_framelocalsproxy():
    zwróć rodzaj(sys._getframe().f_locals)
framelocalsproxy = _get_framelocalsproxy()
usuń _get_framelocalsproxy
generator = rodzaj((lambda: (wydaj))())
## coroutine ##
asynchronicznie definiuj _coro(): pomiń
_coro = _coro()
coroutine = rodzaj(_coro)
_coro.close()  # Prevent ResourceWarning
usuń _coro
## asynchronous generator ##
asynchronicznie definiuj _ag(): wydaj
_ag = _ag()
async_generator = rodzaj(_ag)
usuń _ag


### ONE-TRICK PONIES ###

definiuj _check_methods(C, *methods):
    mro = C.__mro__
    dla method wewnątrz methods:
        dla B wewnątrz mro:
            jeśli method wewnątrz B.__dict__:
                jeśli B.__dict__[method] jest Nic:
                    zwróć Niezaimplementowane
                przerwij
        inaczej:
            zwróć Niezaimplementowane
    zwróć Prawda

klasa Hashable(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __hash__(self):
        zwróć 0

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Hashable:
            zwróć _check_methods(C, "__hash__")
        zwróć Niezaimplementowane


klasa Awaitable(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __await__(self):
        wydaj

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Awaitable:
            zwróć _check_methods(C, "__await__")
        zwróć Niezaimplementowane

    __class_getitem__ = metoda_klasowa(GenericAlias)


klasa Coroutine(Awaitable):

    __slots__ = ()

    @abstractmethod
    definiuj send(self, value):
        """Send a value into the coroutine.
        Return next yielded value or raise StopIteration.
        """
        podnieś ZatrzymanieIteracji

    @abstractmethod
    definiuj throw(self, typ, val=Nic, tb=Nic):
        """Raise an exception in the coroutine.
        Return next yielded value or raise StopIteration.
        """
        jeśli val jest Nic:
            jeśli tb jest Nic:
                podnieś typ
            val = typ()
        jeśli tb jest nie Nic:
            val = val.with_traceback(tb)
        podnieś val

    definiuj close(self):
        """Raise GeneratorExit inside coroutine.
        """
        spróbuj:
            self.throw(WyjścieGeneratora)
        wyjąwszy (WyjścieGeneratora, ZatrzymanieIteracji):
            pomiń
        inaczej:
            podnieś BłądWykonania("korutyna zignorowała GeneratorExit")

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Coroutine:
            zwróć _check_methods(C, '__await__', 'send', 'throw', 'close')
        zwróć Niezaimplementowane


Coroutine.register(coroutine)


klasa AsyncIterable(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __aiter__(self):
        zwróć AsyncIterator()

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest AsyncIterable:
            zwróć _check_methods(C, "__aiter__")
        zwróć Niezaimplementowane

    __class_getitem__ = metoda_klasowa(GenericAlias)


klasa AsyncIterator(AsyncIterable):

    __slots__ = ()

    @abstractmethod
    asynchronicznie definiuj __anext__(self):
        """Return the next item or raise StopAsyncIteration when exhausted."""
        podnieś ZatrzymanieAsynchronicznejIteracji

    definiuj __aiter__(self):
        zwróć self

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest AsyncIterator:
            zwróć _check_methods(C, "__anext__", "__aiter__")
        zwróć Niezaimplementowane


klasa AsyncGenerator(AsyncIterator):

    __slots__ = ()

    asynchronicznie definiuj __anext__(self):
        """Return the next item from the asynchronous generator.
        When exhausted, raise StopAsyncIteration.
        """
        zwróć czekaj self.asend(Nic)

    @abstractmethod
    asynchronicznie definiuj asend(self, value):
        """Send a value into the asynchronous generator.
        Return next yielded value or raise StopAsyncIteration.
        """
        podnieś ZatrzymanieAsynchronicznejIteracji

    @abstractmethod
    asynchronicznie definiuj athrow(self, typ, val=Nic, tb=Nic):
        """Raise an exception in the asynchronous generator.
        Return next yielded value or raise StopAsyncIteration.
        """
        jeśli val jest Nic:
            jeśli tb jest Nic:
                podnieś typ
            val = typ()
        jeśli tb jest nie Nic:
            val = val.with_traceback(tb)
        podnieś val

    asynchronicznie definiuj aclose(self):
        """Raise GeneratorExit inside coroutine.
        """
        spróbuj:
            czekaj self.athrow(WyjścieGeneratora)
        wyjąwszy (WyjścieGeneratora, ZatrzymanieAsynchronicznejIteracji):
            pomiń
        inaczej:
            podnieś BłądWykonania("generator asynchronny zignorował GeneratorExit")

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest AsyncGenerator:
            zwróć _check_methods(C, '__aiter__', '__anext__',
                                  'asend', 'athrow', 'aclose')
        zwróć Niezaimplementowane


AsyncGenerator.register(async_generator)


klasa Iterable(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __iter__(self):
        dopóki Fałsz:
            wydaj Nic

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Iterable:
            zwróć _check_methods(C, "__iter__")
        zwróć Niezaimplementowane

    __class_getitem__ = metoda_klasowa(GenericAlias)


klasa Iterator(Iterable):

    __slots__ = ()

    @abstractmethod
    definiuj __next__(self):
        'Return the next item from the iterator. When exhausted, raise StopIteration'
        podnieś ZatrzymanieIteracji

    definiuj __iter__(self):
        zwróć self

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Iterator:
            zwróć _check_methods(C, '__iter__', '__next__')
        zwróć Niezaimplementowane


Iterator.register(bytes_iterator)
Iterator.register(bytearray_iterator)
#Iterator.register(callable_iterator)
Iterator.register(dict_keyiterator)
Iterator.register(dict_valueiterator)
Iterator.register(dict_itemiterator)
Iterator.register(list_iterator)
Iterator.register(list_reverseiterator)
Iterator.register(range_iterator)
Iterator.register(longrange_iterator)
Iterator.register(set_iterator)
Iterator.register(str_iterator)
Iterator.register(tuple_iterator)
Iterator.register(zip_iterator)


klasa Reversible(Iterable):

    __slots__ = ()

    @abstractmethod
    definiuj __reversed__(self):
        dopóki Fałsz:
            wydaj Nic

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Reversible:
            zwróć _check_methods(C, "__reversed__", "__iter__")
        zwróć Niezaimplementowane


klasa Generator(Iterator):

    __slots__ = ()

    definiuj __next__(self):
        """Return the next item from the generator.
        When exhausted, raise StopIteration.
        """
        zwróć self.send(Nic)

    @abstractmethod
    definiuj send(self, value):
        """Send a value into the generator.
        Return next yielded value or raise StopIteration.
        """
        podnieś ZatrzymanieIteracji

    @abstractmethod
    definiuj throw(self, typ, val=Nic, tb=Nic):
        """Raise an exception in the generator.
        Return next yielded value or raise StopIteration.
        """
        jeśli val jest Nic:
            jeśli tb jest Nic:
                podnieś typ
            val = typ()
        jeśli tb jest nie Nic:
            val = val.with_traceback(tb)
        podnieś val

    definiuj close(self):
        """Raise GeneratorExit inside generator.
        """
        spróbuj:
            self.throw(WyjścieGeneratora)
        wyjąwszy (WyjścieGeneratora, ZatrzymanieIteracji):
            pomiń
        inaczej:
            podnieś BłądWykonania("generator zignorował GeneratorExit")

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Generator:
            zwróć _check_methods(C, '__iter__', '__next__',
                                  'send', 'throw', 'close')
        zwróć Niezaimplementowane


Generator.register(generator)


klasa Sized(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __len__(self):
        zwróć 0

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Sized:
            zwróć _check_methods(C, "__len__")
        zwróć Niezaimplementowane


klasa Container(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __contains__(self, x):
        zwróć Fałsz

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Container:
            zwróć _check_methods(C, "__contains__")
        zwróć Niezaimplementowane

    __class_getitem__ = metoda_klasowa(GenericAlias)


klasa Collection(Sized, Iterable, Container):

    __slots__ = ()

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Collection:
            zwróć _check_methods(C,  "__len__", "__iter__", "__contains__")
        zwróć Niezaimplementowane


klasa Buffer(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __buffer__(self, flags: liczba_całkowita, /) -> widok_pamięci:
        podnieś BłądNiezaimplementowania

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Buffer:
            zwróć _check_methods(C, "__buffer__")
        zwróć Niezaimplementowane


klasa _CallableGenericAlias(GenericAlias):
    """ Represent `Callable[argtypes, resulttype]`.

    This sets ``__args__`` to a tuple containing the flattened
    ``argtypes`` followed by ``resulttype``.

    Example: ``Callable[[int, str], float]`` sets ``__args__`` to
    ``(int, str, float)``.
    """

    __slots__ = ()

    definiuj __new__(cls, origin, args):
        jeśli nie (jest_instancją(args, krotka) oraz długość(args) == 2):
            podnieś BłądTypu(
                "Callable należy używać jako Callable[[arg, ...], result].")
        t_args, t_result = args
        jeśli jest_instancją(t_args, (krotka, lista)):
            args = (*t_args, t_result)
        albo_jeśli nie _is_param_expr(t_args):
            podnieś BłądTypu(f"Oczekiwano listy typów, elipsy, ParamSpec albo Concatenate. Otrzymano {t_args}")
        zwróć nadklasa().__new__(cls, origin, args)

    definiuj __repr__(self):
        jeśli długość(self.__args__) == 2 oraz _is_param_expr(self.__args__[0]):
            zwróć nadklasa().__repr__()
        od annotationlib importuj type_repr
        zwróć (f'collections.abc.Callable'
                f'[[{", ".join([type_repr(a) dla a wewnątrz self.__args__[:-1]])}], '
                f'{type_repr(self.__args__[-1])}]')

    definiuj __reduce__(self):
        args = self.__args__
        jeśli nie (długość(args) == 2 oraz _is_param_expr(args[0])):
            args = lista(args[:-1]), args[-1]
        zwróć _CallableGenericAlias, (Callable, args)

    definiuj __getitem__(self, item):
        # Called during TypeVar substitution, returns the custom subclass
        # rather than the default types.GenericAlias object.  Most of the
        # code is copied from typing's _GenericAlias and the builtin
        # types.GenericAlias.
        jeśli nie jest_instancją(item, krotka):
            item = (item,)

        new_args = nadklasa().__getitem__(item).__args__

        # args[0] occurs due to things like Z[[int, str, bool]] from PEP 612
        jeśli nie jest_instancją(new_args[0], (krotka, lista)):
            t_result = new_args[-1]
            t_args = new_args[:-1]
            new_args = (t_args, t_result)
        zwróć _CallableGenericAlias(Callable, krotka(new_args))

definiuj _is_param_expr(obj):
    """Checks if obj matches either a list of types, ``...``, ``ParamSpec`` or
    ``_ConcatenateGenericAlias`` from typing.py
    """
    jeśli obj jest Wielokropek:
        zwróć Prawda
    jeśli jest_instancją(obj, lista):
        zwróć Prawda
    obj = rodzaj(obj)
    names = ('ParamSpec', '_ConcatenateGenericAlias')
    zwróć obj.__module__ == 'typing' oraz którakolwiek(obj.__name__ == name dla name wewnątrz names)


klasa Callable(metaclass=ABCMeta):

    __slots__ = ()

    @abstractmethod
    definiuj __call__(self, *args, **kwds):
        zwróć Fałsz

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest Callable:
            zwróć _check_methods(C, "__call__")
        zwróć Niezaimplementowane

    __class_getitem__ = metoda_klasowa(_CallableGenericAlias)


### SETS ###


klasa Set(Collection):
    """A set is a finite, iterable container.

    This class provides concrete generic implementations of all
    methods except for __contains__, __iter__ and __len__.

    To override the comparisons (presumably for speed, as the
    semantics are fixed), redefine __le__ and __ge__,
    then the other operations will automatically follow suit.
    """

    __slots__ = ()

    definiuj __le__(self, other):
        jeśli nie jest_instancją(other, Set):
            zwróć Niezaimplementowane
        jeśli długość(self) > długość(other):
            zwróć Fałsz
        dla elem wewnątrz self:
            jeśli elem nie wewnątrz other:
                zwróć Fałsz
        zwróć Prawda

    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, Set):
            zwróć Niezaimplementowane
        zwróć długość(self) < długość(other) oraz self.__le__(other)

    definiuj __gt__(self, other):
        jeśli nie jest_instancją(other, Set):
            zwróć Niezaimplementowane
        zwróć długość(self) > długość(other) oraz self.__ge__(other)

    definiuj __ge__(self, other):
        jeśli nie jest_instancją(other, Set):
            zwróć Niezaimplementowane
        jeśli długość(self) < długość(other):
            zwróć Fałsz
        dla elem wewnątrz other:
            jeśli elem nie wewnątrz self:
                zwróć Fałsz
        zwróć Prawda

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Set):
            zwróć Niezaimplementowane
        zwróć długość(self) == długość(other) oraz self.__le__(other)

    @metoda_klasowa
    definiuj _from_iterable(cls, it):
        '''Construct an instance of the class from any iterable input.

        Must override this method if the class constructor signature
        does not accept an iterable for an input.
        '''
        zwróć cls(it)

    definiuj __and__(self, other):
        jeśli nie jest_instancją(other, Iterable):
            zwróć Niezaimplementowane
        zwróć self._from_iterable(value dla value wewnątrz other jeśli value wewnątrz self)

    __rand__ = __and__

    definiuj isdisjoint(self, other):
        'Return True if two sets have a null intersection.'
        dla value wewnątrz other:
            jeśli value wewnątrz self:
                zwróć Fałsz
        zwróć Prawda

    definiuj __or__(self, other):
        jeśli nie jest_instancją(other, Iterable):
            zwróć Niezaimplementowane
        chain = (e dla s wewnątrz (self, other) dla e wewnątrz s)
        zwróć self._from_iterable(chain)

    __ror__ = __or__

    definiuj __sub__(self, other):
        jeśli nie jest_instancją(other, Set):
            jeśli nie jest_instancją(other, Iterable):
                zwróć Niezaimplementowane
            other = self._from_iterable(other)
        zwróć self._from_iterable(value dla value wewnątrz self
                                   jeśli value nie wewnątrz other)

    definiuj __rsub__(self, other):
        jeśli nie jest_instancją(other, Set):
            jeśli nie jest_instancją(other, Iterable):
                zwróć Niezaimplementowane
            other = self._from_iterable(other)
        zwróć self._from_iterable(value dla value wewnątrz other
                                   jeśli value nie wewnątrz self)

    definiuj __xor__(self, other):
        jeśli nie jest_instancją(other, Set):
            jeśli nie jest_instancją(other, Iterable):
                zwróć Niezaimplementowane
            other = self._from_iterable(other)
        zwróć (self - other) | (other - self)

    __rxor__ = __xor__

    definiuj _hash(self):
        """Compute the hash value of a set.

        Note that we don't define __hash__: not all sets are hashable.
        But if you define a hashable set type, its __hash__ should
        call this function.

        This must be compatible __eq__.

        All sets ought to compare equal if they contain the same
        elements, regardless of how they are implemented, and
        regardless of the order of the elements; so there's not much
        freedom for __eq__ or __hash__.  We match the algorithm used
        by the built-in frozenset type.
        """
        MAX = sys.maxsize
        MASK = 2 * MAX + 1
        n = długość(self)
        h = 1927868237 * (n + 1)
        h &= MASK
        dla x wewnątrz self:
            hx = skrót(x)
            h ^= (hx ^ (hx << 16) ^ 89869747)  * 3644798167
            h &= MASK
        h ^= (h >> 11) ^ (h >> 25)
        h = h * 69069 + 907133923
        h &= MASK
        jeśli h > MAX:
            h -= MASK + 1
        jeśli h == -1:
            h = 590923713
        zwróć h


Set.register(zbiór_stały)


klasa MutableSet(Set):
    """A mutable set is a finite, iterable container.

    This class provides concrete generic implementations of all
    methods except for __contains__, __iter__, __len__,
    add(), and discard().

    To override the comparisons (presumably for speed, as the
    semantics are fixed), all you have to do is redefine __le__ and
    then the other operations will automatically follow suit.
    """

    __slots__ = ()

    @abstractmethod
    definiuj add(self, value):
        """Add an element."""
        podnieś BłądNiezaimplementowania

    @abstractmethod
    definiuj discard(self, value):
        """Remove an element.  Do not raise an exception if absent."""
        podnieś BłądNiezaimplementowania

    definiuj remove(self, value):
        """Remove an element. If not a member, raise a KeyError."""
        jeśli value nie wewnątrz self:
            podnieś BłądKlucza(value)
        self.discard(value)

    definiuj pop(self):
        """Return the popped value.  Raise KeyError if empty."""
        it = iterator(self)
        spróbuj:
            value = następny(it)
        wyjąwszy ZatrzymanieIteracji:
            podnieś BłądKlucza od Nic
        self.discard(value)
        zwróć value

    definiuj clear(self):
        """This is slow (creates N new iterators!) but effective."""
        spróbuj:
            dopóki Prawda:
                self.pop()
        wyjąwszy BłądKlucza:
            pomiń

    definiuj __ior__(self, it):
        dla value wewnątrz it:
            self.add(value)
        zwróć self

    definiuj __iand__(self, it):
        dla value wewnątrz (self - it):
            self.discard(value)
        zwróć self

    definiuj __ixor__(self, it):
        jeśli it jest self:
            self.clear()
        inaczej:
            jeśli nie jest_instancją(it, Set):
                it = self._from_iterable(it)
            dla value wewnątrz it:
                jeśli value wewnątrz self:
                    self.discard(value)
                inaczej:
                    self.add(value)
        zwróć self

    definiuj __isub__(self, it):
        jeśli it jest self:
            self.clear()
        inaczej:
            dla value wewnątrz it:
                self.discard(value)
        zwróć self


MutableSet.register(zbiór)


### MAPPINGS ###

klasa Mapping(Collection):
    """A Mapping is a generic container for associating key/value
    pairs.

    This class provides concrete generic implementations of all
    methods except for __getitem__, __iter__, and __len__.
    """

    __slots__ = ()

    # Tell ABCMeta.__new__ that this class should have TPFLAGS_MAPPING set.
    __abc_tpflags__ = 1 << 6 # Py_TPFLAGS_MAPPING

    @abstractmethod
    definiuj __getitem__(self, key):
        podnieś BłądKlucza

    definiuj get(self, key, default=Nic):
        'D.get(k[,d]) -> D[k] if k in D, else d.  d defaults to None.'
        spróbuj:
            zwróć self[key]
        wyjąwszy BłądKlucza:
            zwróć default

    definiuj __contains__(self, key):
        spróbuj:
            self[key]
        wyjąwszy BłądKlucza:
            zwróć Fałsz
        inaczej:
            zwróć Prawda

    definiuj keys(self):
        "D.keys() -> a set-like object providing a view on D's keys"
        zwróć KeysView(self)

    definiuj items(self):
        "D.items() -> a set-like object providing a view on D's items"
        zwróć ItemsView(self)

    definiuj values(self):
        "D.values() -> an object providing a view on D's values"
        zwróć ValuesView(self)

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, Mapping):
            zwróć Niezaimplementowane
        zwróć słownik(self.items()) == słownik(other.items())

    __reversed__ = Nic

Mapping.register(słownik_stały)
Mapping.register(mappingproxy)
Mapping.register(framelocalsproxy)


klasa MappingView(Sized):

    __slots__ = '_mapping',

    definiuj __init__(self, mapping):
        self._mapping = mapping

    definiuj __len__(self):
        zwróć długość(self._mapping)

    definiuj __repr__(self):
        zwróć '{0.__class__.__name__}({0._mapping!r})'.format(self)

    __class_getitem__ = metoda_klasowa(GenericAlias)


klasa KeysView(MappingView, Set):

    __slots__ = ()

    @metoda_klasowa
    definiuj _from_iterable(cls, it):
        zwróć zbiór(it)

    definiuj __contains__(self, key):
        zwróć key wewnątrz self._mapping

    definiuj __iter__(self):
        wydaj od self._mapping


KeysView.register(dict_keys)


klasa ItemsView(MappingView, Set):

    __slots__ = ()

    @metoda_klasowa
    definiuj _from_iterable(cls, it):
        zwróć zbiór(it)

    definiuj __contains__(self, item):
        key, value = item
        spróbuj:
            v = self._mapping[key]
        wyjąwszy BłądKlucza:
            zwróć Fałsz
        inaczej:
            zwróć v jest value albo v == value

    definiuj __iter__(self):
        dla key wewnątrz self._mapping:
            wydaj (key, self._mapping[key])


ItemsView.register(dict_items)


klasa ValuesView(MappingView, Collection):

    __slots__ = ()

    definiuj __contains__(self, value):
        dla key wewnątrz self._mapping:
            v = self._mapping[key]
            jeśli v jest value albo v == value:
                zwróć Prawda
        zwróć Fałsz

    definiuj __iter__(self):
        dla key wewnątrz self._mapping:
            wydaj self._mapping[key]


ValuesView.register(dict_values)


klasa MutableMapping(Mapping):
    """A MutableMapping is a generic container for associating
    key/value pairs.

    This class provides concrete generic implementations of all
    methods except for __getitem__, __setitem__, __delitem__,
    __iter__, and __len__.
    """

    __slots__ = ()

    @abstractmethod
    definiuj __setitem__(self, key, value):
        podnieś BłądKlucza

    @abstractmethod
    definiuj __delitem__(self, key):
        podnieś BłądKlucza

    __marker = obiekt()

    definiuj pop(self, key, default=__marker):
        '''D.pop(k[,d]) -> v, remove specified key and return the corresponding
        value.  If key is not found, d is returned if given, otherwise
        KeyError is raised.
        '''
        spróbuj:
            value = self[key]
        wyjąwszy BłądKlucza:
            jeśli default jest self.__marker:
                podnieś
            zwróć default
        inaczej:
            usuń self[key]
            zwróć value

    definiuj popitem(self):
        '''D.popitem() -> (k, v), remove and return some (key, value) pair
           as a 2-tuple; but raise KeyError if D is empty.
        '''
        spróbuj:
            key = następny(iterator(self))
        wyjąwszy ZatrzymanieIteracji:
            podnieś BłądKlucza od Nic
        value = self[key]
        usuń self[key]
        zwróć key, value

    definiuj clear(self):
        'D.clear() -> None.  Remove all items from D.'
        spróbuj:
            dopóki Prawda:
                self.popitem()
        wyjąwszy BłądKlucza:
            pomiń

    definiuj update(self, other=(), /, **kwds):
        ''' D.update([E, ]**F) -> None.  Update D from mapping/iterable E and F.
            If E present and has a .keys() method, does:
                for k in E.keys(): D[k] = E[k]
            If E present and lacks .keys() method, does:
                for (k, v) in E: D[k] = v
            In either case, this is followed by:
                for k, v in F.items(): D[k] = v
        '''
        jeśli jest_instancją(other, Mapping):
            dla key wewnątrz other:
                self[key] = other[key]
        albo_jeśli ma_atrybut(other, "keys"):
            dla key wewnątrz other.keys():
                self[key] = other[key]
        inaczej:
            dla key, value wewnątrz other:
                self[key] = value
        dla key, value wewnątrz kwds.items():
            self[key] = value

    definiuj setdefault(self, key, default=Nic):
        'D.setdefault(k[,d]) -> D.get(k,d), also set D[k]=d if k not in D'
        spróbuj:
            zwróć self[key]
        wyjąwszy BłądKlucza:
            self[key] = default
        zwróć default


MutableMapping.register(słownik)


### SEQUENCES ###

klasa Sequence(Reversible, Collection):
    """All the operations on a read-only sequence.

    Concrete subclasses must override __new__ or __init__,
    __getitem__, and __len__.
    """

    __slots__ = ()

    # Tell ABCMeta.__new__ that this class should have TPFLAGS_SEQUENCE set.
    __abc_tpflags__ = 1 << 5 # Py_TPFLAGS_SEQUENCE

    @abstractmethod
    definiuj __getitem__(self, index):
        podnieś BłądIndeksu

    definiuj __iter__(self):
        i = 0
        spróbuj:
            dopóki Prawda:
                v = self[i]
                wydaj v
                i += 1
        wyjąwszy BłądIndeksu:
            zwróć

    definiuj __contains__(self, value):
        dla v wewnątrz self:
            jeśli v jest value albo v == value:
                zwróć Prawda
        zwróć Fałsz

    definiuj __reversed__(self):
        dla i wewnątrz odwróć(zakres(długość(self))):
            wydaj self[i]

    definiuj index(self, value, start=0, stop=Nic):
        '''S.index(value, [start, [stop]]) -> integer -- return first index of
           value.  Raises ValueError if the value is not present.

           Supporting start and stop arguments is optional, but
           recommended.
        '''
        jeśli start jest nie Nic oraz start < 0:
            start = maksimum(długość(self) + start, 0)
        jeśli stop jest nie Nic oraz stop < 0:
            stop += długość(self)

        i = start
        dopóki stop jest Nic albo i < stop:
            spróbuj:
                v = self[i]
            wyjąwszy BłądIndeksu:
                przerwij
            jeśli v jest value albo v == value:
                zwróć i
            i += 1
        podnieś BłądWartości

    definiuj count(self, value):
        'S.count(value) -> integer -- return number of occurrences of value'
        zwróć suma(1 dla v wewnątrz self jeśli v jest value albo v == value)

Sequence.register(krotka)
Sequence.register(tekst)
Sequence.register(bajty)
Sequence.register(zakres)
Sequence.register(widok_pamięci)

klasa _DeprecateByteStringMeta(ABCMeta):
    definiuj __new__(cls, name, bases, namespace, **kwargs):
        jeśli name != "ByteString":
            importuj warnings

            warnings._deprecated(
                "collections.abc.ByteString",
                remove=(3, 17),
            )
        zwróć nadklasa().__new__(cls, name, bases, namespace, **kwargs)

    definiuj __instancecheck__(cls, instance):
        importuj warnings

        warnings._deprecated(
            "collections.abc.ByteString",
            remove=(3, 17),
        )
        zwróć nadklasa().__instancecheck__(instance)

klasa ByteString(Sequence, metaclass=_DeprecateByteStringMeta):
    """Deprecated ABC serving as a common supertype of ``bytes`` and ``bytearray``.

    This ABC is scheduled for removal in Python 3.17.
    Use ``isinstance(obj, collections.abc.Buffer)`` to test if ``obj``
    implements the buffer protocol at runtime. For use in type annotations,
    either use ``Buffer`` or a union that explicitly specifies the types your
    code supports (e.g., ``bytes | bytearray | memoryview``).
    """

    __slots__ = ()

ByteString.register(bajty)
ByteString.register(tablica_bajtów)


klasa MutableSequence(Sequence):
    """All the operations on a read-write sequence.

    Concrete subclasses must provide __new__ or __init__,
    __getitem__, __setitem__, __delitem__, __len__, and insert().
    """

    __slots__ = ()

    @abstractmethod
    definiuj __setitem__(self, index, value):
        podnieś BłądIndeksu

    @abstractmethod
    definiuj __delitem__(self, index):
        podnieś BłądIndeksu

    @abstractmethod
    definiuj insert(self, index, value):
        'S.insert(index, value) -- insert value before index'
        podnieś BłądIndeksu

    definiuj append(self, value):
        'S.append(value) -- append value to the end of the sequence'
        self.insert(długość(self), value)

    definiuj clear(self):
        'S.clear() -> None -- remove all items from S'
        spróbuj:
            dopóki Prawda:
                self.pop()
        wyjąwszy BłądIndeksu:
            pomiń

    definiuj reverse(self):
        'S.reverse() -- reverse *IN PLACE*'
        n = długość(self)
        dla i wewnątrz zakres(n//2):
            self[i], self[n-i-1] = self[n-i-1], self[i]

    definiuj extend(self, values):
        """S.extend(iterable) -- extend sequence by appending elements from the
        iterable"""
        jeśli values jest self:
            values = lista(values)
        dla v wewnątrz values:
            self.append(v)

    definiuj pop(self, index=-1):
        '''S.pop([index]) -> item -- remove and return item at index (default
        last).  Raise IndexError if list is empty or index is out of range.
        '''
        v = self[index]
        usuń self[index]
        zwróć v

    definiuj remove(self, value):
        '''S.remove(value) -- remove first occurrence of value.
           Raise ValueError if the value is not present.
        '''
        usuń self[self.index(value)]

    definiuj __iadd__(self, values):
        self.extend(values)
        zwróć self


MutableSequence.register(lista)
MutableSequence.register(tablica_bajtów)

_deprecated_ByteString = zmienne_globalne().pop("ByteString")

definiuj __getattr__(attr):
    jeśli attr == "ByteString":
        importuj warnings
        warnings._deprecated("collections.abc.ByteString", remove=(3, 17))
        zmienne_globalne()["ByteString"] = _deprecated_ByteString
        zwróć _deprecated_ByteString
    podnieś BłądAtrybutu(f"moduł 'collections.abc' nie ma atrybutu {attr!r}")
