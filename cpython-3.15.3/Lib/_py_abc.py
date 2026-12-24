od _weakrefset importuj WeakSet


definiuj get_cache_token():
    """Returns the current ABC cache token.

    The token is an opaque object (supporting equality testing) identifying the
    current version of the ABC cache for virtual subclasses. The token changes
    with every call to ``register()`` on any ABC.
    """
    zwróć ABCMeta._abc_invalidation_counter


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

    # A global counter that is incremented each time a class is
    # registered as a virtual subclass of anything.  It forces the
    # negative cache to be cleared before its next use.
    # Note: this counter is private. Use `abc.get_cache_token()` for
    #       external code.
    _abc_invalidation_counter = 0

    definiuj __new__(mcls, name, bases, namespace, /, **kwargs):
        cls = nadklasa().__new__(mcls, name, bases, namespace, **kwargs)
        # Compute set of abstract method names
        abstracts = {name
                     dla name, value wewnątrz namespace.items()
                     jeśli pobierz_atrybut(value, "__isabstractmethod__", Fałsz)}
        dla base wewnątrz bases:
            dla name wewnątrz pobierz_atrybut(base, "__abstractmethods__", zbiór()):
                value = pobierz_atrybut(cls, name, Nic)
                jeśli pobierz_atrybut(value, "__isabstractmethod__", Fałsz):
                    abstracts.add(name)
        cls.__abstractmethods__ = zbiór_stały(abstracts)
        # Set up inheritance registry
        cls._abc_registry = WeakSet()
        cls._abc_cache = WeakSet()
        cls._abc_negative_cache = WeakSet()
        cls._abc_negative_cache_version = ABCMeta._abc_invalidation_counter
        zwróć cls

    definiuj register(cls, subclass):
        """Register a virtual subclass of an ABC.

        Returns the subclass, to allow usage as a class decorator.
        """
        jeśli nie jest_instancją(subclass, rodzaj):
            podnieś BłądTypu("Można rejestrować tylko klasy")
        jeśli jest_podklasą(subclass, cls):
            zwróć subclass  # Already a subclass
        # Subtle: test for cycles *after* testing for "already a subclass";
        # this means we allow X.register(X) and interpret it as a no-op.
        jeśli jest_podklasą(cls, subclass):
            # This would create a cycle, which is bad for the algorithm below
            podnieś BłądWykonania("Odmowa utworzenia cyklu dziedziczenia")
        cls._abc_registry.add(subclass)
        ABCMeta._abc_invalidation_counter += 1  # Invalidate negative cache
        zwróć subclass

    definiuj _dump_registry(cls, file=Nic):
        """Debug helper to print the ABC registry."""
        wyświetl(f"Class: {cls.__module__}.{cls.__qualname__}", file=file)
        wyświetl(f"Inv. counter: {get_cache_token()}", file=file)
        dla name wewnątrz cls.__dict__:
            jeśli name.startswith("_abc_"):
                value = pobierz_atrybut(cls, name)
                jeśli jest_instancją(value, WeakSet):
                    value = zbiór(value)
                wyświetl(f"{name}: {value!r}", file=file)

    definiuj _abc_registry_clear(cls):
        """Clear the registry (for debugging or testing)."""
        cls._abc_registry.clear()

    definiuj _abc_caches_clear(cls):
        """Clear the caches (for debugging or testing)."""
        cls._abc_cache.clear()
        cls._abc_negative_cache.clear()

    definiuj __instancecheck__(cls, instance):
        """Override for isinstance(instance, cls)."""
        # Inline the cache checking
        spróbuj:
            subclass = instance.__class__
        wyjąwszy BłądAtrybutu:
            # Fall back to the type when the instance has no __class__,
            # matching the behaviour of the built-in isinstance() (gh-153772).
            subclass = rodzaj(instance)
        jeśli subclass wewnątrz cls._abc_cache:
            zwróć Prawda
        subtype = rodzaj(instance)
        jeśli subtype jest subclass:
            jeśli (cls._abc_negative_cache_version ==
                ABCMeta._abc_invalidation_counter oraz
                subclass wewnątrz cls._abc_negative_cache):
                zwróć Fałsz
            # Fall back to the subclass check.
            zwróć cls.__subclasscheck__(subclass)
        zwróć którakolwiek(cls.__subclasscheck__(c) dla c wewnątrz (subclass, subtype))

    definiuj __subclasscheck__(cls, subclass):
        """Override for issubclass(subclass, cls)."""
        jeśli nie jest_instancją(subclass, rodzaj):
            podnieś BłądTypu('arg 1 funkcji issubclass() musi być klasą')
        # Check cache
        jeśli subclass wewnątrz cls._abc_cache:
            zwróć Prawda
        # Check negative cache; may have to invalidate
        jeśli cls._abc_negative_cache_version < ABCMeta._abc_invalidation_counter:
            # Invalidate the negative cache
            cls._abc_negative_cache = WeakSet()
            cls._abc_negative_cache_version = ABCMeta._abc_invalidation_counter
        albo_jeśli subclass wewnątrz cls._abc_negative_cache:
            zwróć Fałsz
        # Check the subclass hook
        ok = cls.__subclasshook__(subclass)
        jeśli ok jest nie Niezaimplementowane:
            zapewnij jest_instancją(ok, logiczna)
            jeśli ok:
                cls._abc_cache.add(subclass)
            inaczej:
                cls._abc_negative_cache.add(subclass)
            zwróć ok
        # Check if it's a direct subclass
        jeśli cls wewnątrz pobierz_atrybut(subclass, '__mro__', ()):
            cls._abc_cache.add(subclass)
            zwróć Prawda
        # Check if it's a subclass of a registered class (recursive)
        dla rcls wewnątrz cls._abc_registry:
            jeśli jest_podklasą(subclass, rcls):
                cls._abc_cache.add(subclass)
                zwróć Prawda
        # Check if it's a subclass of a subclass (recursive)
        dla scls wewnątrz cls.__subclasses__():
            jeśli jest_podklasą(subclass, scls):
                cls._abc_cache.add(subclass)
                zwróć Prawda
        # No dice; update negative cache
        cls._abc_negative_cache.add(subclass)
        zwróć Fałsz
