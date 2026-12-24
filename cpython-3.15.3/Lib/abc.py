# Copyright 2007 Google, Inc. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Abstract Base Classes (ABCs) according to PEP 3119."""


definiuj abstractmethod(funcobj):
    """A decorator indicating abstract methods.

    Requires that the metaclass is ABCMeta or derived from it.  A
    class that has a metaclass derived from ABCMeta cannot be
    instantiated unless all of its abstract methods are overridden.
    The abstract methods can be called using any of the normal
    'super' call mechanisms.  abstractmethod() may be used to declare
    abstract methods for properties and descriptors.

    Usage:

        class C(metaclass=ABCMeta):
            @abstractmethod
            def my_abstract_method(self, arg1, arg2, argN):
                ...
    """
    funcobj.__isabstractmethod__ = Prawda
    zwróć funcobj


klasa abstractclassmethod(metoda_klasowa):
    """A decorator indicating abstract classmethods.

    Deprecated, use 'classmethod' with 'abstractmethod' instead:

        class C(ABC):
            @classmethod
            @abstractmethod
            def my_abstract_classmethod(cls, ...):
                ...

    """

    __isabstractmethod__ = Prawda

    definiuj __init__(self, callable):
        callable.__isabstractmethod__ = Prawda
        nadklasa().__init__(callable)


klasa abstractstaticmethod(metoda_statyczna):
    """A decorator indicating abstract staticmethods.

    Deprecated, use 'staticmethod' with 'abstractmethod' instead:

        class C(ABC):
            @staticmethod
            @abstractmethod
            def my_abstract_staticmethod(...):
                ...

    """

    __isabstractmethod__ = Prawda

    definiuj __init__(self, callable):
        callable.__isabstractmethod__ = Prawda
        nadklasa().__init__(callable)


klasa abstractproperty(właściwość):
    """A decorator indicating abstract properties.

    Deprecated, use 'property' with 'abstractmethod' instead:

        class C(ABC):
            @property
            @abstractmethod
            def my_abstract_property(self):
                ...

    """

    __isabstractmethod__ = Prawda


spróbuj:
    od _abc importuj (get_cache_token, _abc_init, _abc_register,
                      _abc_instancecheck, _abc_subclasscheck, _get_dump,
                      _reset_registry, _reset_caches)
wyjąwszy BłądImportu:
    od _py_abc importuj ABCMeta, get_cache_token
    ABCMeta.__module__ = 'abc'
inaczej:
    klasa ABCMeta(rodzaj):
        """Metaclass for defining Abstract Base Classes (ABCs).

        Use this metaclass to create an ABC.  An ABC can be subclassed
        directly, and then acts as a mix-in class.  You can also register
        unrelated concrete classes (even built-in classes) and unrelated
        ABCs as 'virtual subclasses' -- these and their descendants will
        be considered subclasses of the registering ABC by the built-in
        issubclass() function, but the registering ABC won't show up in
        their MRO (Method Resolution Order) nor will method
        implementations defined by the registering ABC be callable (not
        even via super()).
        """
        definiuj __new__(mcls, name, bases, namespace, /, **kwargs):
            cls = nadklasa().__new__(mcls, name, bases, namespace, **kwargs)
            _abc_init(cls)
            zwróć cls

        definiuj register(cls, subclass):
            """Register a virtual subclass of an ABC.

            Returns the subclass, to allow usage as a class decorator.
            """
            zwróć _abc_register(cls, subclass)

        definiuj __instancecheck__(cls, instance):
            """Override for isinstance(instance, cls)."""
            zwróć _abc_instancecheck(cls, instance)

        definiuj __subclasscheck__(cls, subclass):
            """Override for issubclass(subclass, cls)."""
            zwróć _abc_subclasscheck(cls, subclass)

        definiuj _dump_registry(cls, file=Nic):
            """Debug helper to print the ABC registry."""
            wyświetl(f"Class: {cls.__module__}.{cls.__qualname__}", file=file)
            wyświetl(f"Inv. counter: {get_cache_token()}", file=file)
            (_abc_registry, _abc_cache, _abc_negative_cache,
             _abc_negative_cache_version) = _get_dump(cls)
            wyświetl(f"_abc_registry: {_abc_registry!r}", file=file)
            wyświetl(f"_abc_cache: {_abc_cache!r}", file=file)
            wyświetl(f"_abc_negative_cache: {_abc_negative_cache!r}", file=file)
            wyświetl(f"_abc_negative_cache_version: {_abc_negative_cache_version!r}",
                  file=file)

        definiuj _abc_registry_clear(cls):
            """Clear the registry (for debugging or testing)."""
            _reset_registry(cls)

        definiuj _abc_caches_clear(cls):
            """Clear the caches (for debugging or testing)."""
            _reset_caches(cls)


definiuj update_abstractmethods(cls):
    """Recalculate the set of abstract methods of an abstract class.

    If a class has had one of its abstract methods implemented after the
    class was created, the method will not be considered implemented until
    this function is called. Alternatively, if a new abstract method has been
    added to the class, it will only be considered an abstract method of the
    class after this function is called.

    This function should be called before any use is made of the class,
    usually in class decorators that add methods to the subject class.

    Returns cls, to allow usage as a class decorator.

    If cls is not an instance of ABCMeta, does nothing.
    """
    jeśli nie ma_atrybut(cls, '__abstractmethods__'):
        # We check for __abstractmethods__ here because cls might by a C
        # implementation or a python implementation (especially during
        # testing), and we want to handle both cases.
        zwróć cls

    abstracts = zbiór()
    # Check the existing abstract methods of the parents, keep only the ones
    # that are not implemented.
    dla scls wewnątrz cls.__bases__:
        dla name wewnątrz pobierz_atrybut(scls, '__abstractmethods__', ()):
            value = pobierz_atrybut(cls, name, Nic)
            jeśli pobierz_atrybut(value, "__isabstractmethod__", Fałsz):
                abstracts.add(name)
    # Also add any other newly added abstract methods.
    dla name, value wewnątrz cls.__dict__.items():
        jeśli pobierz_atrybut(value, "__isabstractmethod__", Fałsz):
            abstracts.add(name)
    cls.__abstractmethods__ = zbiór_stały(abstracts)
    zwróć cls


klasa ABC(metaclass=ABCMeta):
    """Helper class that provides a standard way to create an ABC using
    inheritance.
    """
    __slots__ = ()
