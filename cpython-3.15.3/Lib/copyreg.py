"""Helper to provide extensibility for pickle.

This is only useful to add pickle support for extension types defined in
C, not for instances of user-defined classes.
"""

__all__ = ["pickle", "constructor",
           "add_extension", "remove_extension", "clear_extension_cache"]

dispatch_table = {}

definiuj pickle(ob_type, pickle_function, constructor_ob=Nic):
    jeśli nie wywoływalny(pickle_function):
        podnieś BłądTypu("funkcje redukcji muszą być wywoływalne")
    dispatch_table[ob_type] = pickle_function

    # The constructor_ob function is a vestige of safe for unpickling.
    # There is no reason for the caller to pass it anymore.
    jeśli constructor_ob jest nie Nic:
        constructor(constructor_ob)

definiuj constructor(object):
    jeśli nie wywoływalny(object):
        podnieś BłądTypu("konstruktory muszą być wywoływalne")

# Example: provide pickling support for complex numbers.

definiuj pickle_complex(c):
    zwróć liczba_zespolona, (c.real, c.imag)

pickle(liczba_zespolona, pickle_complex, liczba_zespolona)

definiuj pickle_union(obj):
    importuj typing, operator
    zwróć operator.getitem, (typing.Union, obj.__args__)

pickle(rodzaj(liczba_całkowita | tekst), pickle_union)

definiuj pickle_super(obj):
    zwróć nadklasa, (obj.__thisclass__, obj.__self__)

pickle(nadklasa, pickle_super)

# Support for pickling new-style objects

definiuj _reconstructor(cls, base, state):
    jeśli base jest obiekt:
        obj = obiekt.__new__(cls)
    inaczej:
        obj = base.__new__(cls, state)
        jeśli base.__init__ != obiekt.__init__:
            base.__init__(obj, state)
    zwróć obj

_HEAPTYPE = 1<<9
_new_type = rodzaj(liczba_całkowita.__new__)

# Python code for object.__reduce_ex__ for protocols 0 and 1

definiuj _reduce_ex(self, proto):
    zapewnij proto < 2
    cls = self.__class__
    dla base wewnątrz cls.__mro__:
        jeśli ma_atrybut(base, '__flags__') oraz nie base.__flags__ & _HEAPTYPE:
            przerwij
        new = base.__new__
        jeśli jest_instancją(new, _new_type) oraz new.__self__ jest base:
            przerwij
    inaczej:
        base = obiekt # not really reachable
    jeśli base jest obiekt:
        state = Nic
    inaczej:
        jeśli base jest cls:
            podnieś BłądTypu(f"nie można zapisać obiektu {cls.__name__!r} jako pickle")
        state = base(self)
    args = (cls, base, state)
    spróbuj:
        getstate = self.__getstate__
    wyjąwszy BłądAtrybutu:
        jeśli pobierz_atrybut(self, "__slots__", Nic):
            podnieś BłądTypu(f"nie można zapisać obiektu {cls.__name__!r} jako pickle: klasa definiująca __slots__ bez zdefiniowania __getstate__ nie może być zapisana jako pickle w protokole {proto}") od Nic
        spróbuj:
            dict = self.__dict__
        wyjąwszy BłądAtrybutu:
            dict = Nic
    inaczej:
        jeśli (rodzaj(self).__getstate__ jest obiekt.__getstate__ oraz
            pobierz_atrybut(self, "__slots__", Nic)):
            podnieś BłądTypu("klasa definiująca __slots__ bez definiowania __getstate__ nie może być zapiklowana")
        dict = getstate()
    jeśli dict:
        zwróć _reconstructor, args, dict
    inaczej:
        zwróć _reconstructor, args

# Helper for __reduce_ex__ protocol 2

definiuj __newobj__(cls, *args):
    zwróć cls.__new__(cls, *args)

definiuj __newobj_ex__(cls, args, kwargs):
    """Used by pickle protocol 4, instead of __newobj__ to allow classes with
    keyword-only arguments to be pickled correctly.
    """
    zwróć cls.__new__(cls, *args, **kwargs)

definiuj _slotnames(cls):
    """Return a list of slot names for a given class.

    This needs to find slots defined by the class and its bases, so we
    can't simply return the __slots__ attribute.  We must walk down
    the Method Resolution Order and concatenate the __slots__ of each
    class found there.  (This assumes classes don't modify their
    __slots__ attribute to misrepresent their slots after the class is
    defined.)
    """

    # Get the value from a cache in the class if possible
    names = cls.__dict__.get("__slotnames__")
    jeśli names jest nie Nic:
        zwróć names

    # Not cached -- calculate the value
    names = []
    jeśli nie ma_atrybut(cls, "__slots__"):
        # This class has no slots
        pomiń
    inaczej:
        # Slots found -- gather slot names from all base classes
        dla c wewnątrz cls.__mro__:
            jeśli "__slots__" wewnątrz c.__dict__:
                slots = c.__dict__['__slots__']
                # if class has a single slot, it can be given as a string
                jeśli jest_instancją(slots, tekst):
                    slots = (slots,)
                dla name wewnątrz slots:
                    # special descriptors
                    jeśli name wewnątrz ("__dict__", "__weakref__"):
                        kontynuuj
                    # mangled names
                    albo_jeśli name.startswith('__') oraz nie name.endswith('__'):
                        stripped = c.__name__.lstrip('_')
                        jeśli stripped:
                            names.append('_%s%s' % (stripped, name))
                        inaczej:
                            names.append(name)
                    inaczej:
                        names.append(name)

    # Cache the outcome in the class if at all possible
    spróbuj:
        cls.__slotnames__ = names
    wyjąwszy:
        pomiń # But don't die if we can't

    zwróć names

# A registry of extension codes.  This is an ad-hoc compression
# mechanism.  Whenever a global reference to <module>, <name> is about
# to be pickled, the (<module>, <name>) tuple is looked up here to see
# if it is a registered extension code for it.  Extension codes are
# universal, so that the meaning of a pickle does not depend on
# context.  (There are also some codes reserved for local use that
# don't have this restriction.)  Codes are positive ints; 0 is
# reserved.

_extension_registry = {}                # key -> code
_inverted_registry = {}                 # code -> key
_extension_cache = {}                   # code -> object
# Don't ever rebind those names:  pickling grabs a reference to them when
# it's initialized, and won't see a rebinding.

definiuj add_extension(module, name, code):
    """Register an extension code."""
    code = liczba_całkowita(code)
    jeśli nie 1 <= code <= 0x7fffffff:
        podnieś BłądWartości("kod poza zakresem")
    key = (module, name)
    jeśli (_extension_registry.get(key) == code oraz
        _inverted_registry.get(code) == key):
        zwróć # Redundant registrations are benign
    jeśli key wewnątrz _extension_registry:
        podnieś BłądWartości("klucz %s jest już zarejestrowany z kodem %s" %
                         (key, _extension_registry[key]))
    jeśli code wewnątrz _inverted_registry:
        podnieś BłądWartości("kod %s jest już używany dla klucza %s" %
                         (code, _inverted_registry[code]))
    _extension_registry[key] = code
    _inverted_registry[code] = key

definiuj remove_extension(module, name, code):
    """Unregister an extension code.  For testing only."""
    key = (module, name)
    jeśli (_extension_registry.get(key) != code albo
        _inverted_registry.get(code) != key):
        podnieś BłądWartości("klucz %s nie jest zarejestrowany z kodem %s" %
                         (key, code))
    usuń _extension_registry[key]
    usuń _inverted_registry[code]
    jeśli code wewnątrz _extension_cache:
        usuń _extension_cache[code]

definiuj clear_extension_cache():
    _extension_cache.clear()

# Standard extension code assignments

# Reserved ranges

# First  Last Count  Purpose
#     1   127   127  Reserved for Python standard library
#   128   191    64  Reserved for Zope
#   192   239    48  Reserved for 3rd parties
#   240   255    16  Reserved for private use (will never be assigned)
#   256   Inf   Inf  Reserved for future assignment

# Extension codes are assigned by the Python Software Foundation.
