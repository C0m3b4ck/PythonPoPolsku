klasa Delegator:

    definiuj __init__(self, delegate=Nic):
        self.delegate = delegate
        self.__cache = zbiór()
        # Cache is used to only remove added attributes
        # when changing the delegate.

    definiuj __getattr__(self, name):
        attr = pobierz_atrybut(self.delegate, name) # May raise AttributeError
        ustaw_atrybut(self, name, attr)
        self.__cache.add(name)
        zwróć attr

    definiuj resetcache(self):
        "Removes added attributes while leaving original attributes."
        # Function is really about resetting delegator dict
        # to original state.  Cache is just a means
        dla key wewnątrz self.__cache:
            spróbuj:
                usuń_atrybut(self, key)
            wyjąwszy BłądAtrybutu:
                pomiń
        self.__cache.clear()

    definiuj setdelegate(self, delegate):
        "Reset attributes and change delegate."
        self.resetcache()
        self.delegate = delegate


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_delegator', verbosity=2)
