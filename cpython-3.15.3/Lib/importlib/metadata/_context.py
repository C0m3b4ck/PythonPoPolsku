od __future__ importuj annotations

importuj functools
importuj operator


# from jaraco.context 6.1
klasa ExceptionTrap:
    """
    A context manager that will catch certain exceptions and provide an
    indication they occurred.

    >>> with ExceptionTrap() as trap:
    ...     raise Exception()
    >>> bool(trap)
    True

    >>> with ExceptionTrap() as trap:
    ...     pass
    >>> bool(trap)
    False

    >>> with ExceptionTrap(ValueError) as trap:
    ...     raise ValueError("1 + 1 is not 3")
    >>> bool(trap)
    True
    >>> trap.value
    ValueError('1 + 1 is not 3')
    >>> trap.tb
    <traceback object at ...>

    >>> with ExceptionTrap(ValueError) as trap:
    ...     raise Exception()
    Traceback (most recent call last):
    ...
    Exception

    >>> bool(trap)
    False
    """

    exc_info = Nic, Nic, Nic

    definiuj __init__(self, exceptions=(Wyjątek,)):
        self.exceptions = exceptions

    definiuj __enter__(self):
        zwróć self

    @właściwość
    definiuj type(self):
        zwróć self.exc_info[0]

    @właściwość
    definiuj value(self):
        zwróć self.exc_info[1]

    @właściwość
    definiuj tb(self):
        zwróć self.exc_info[2]

    definiuj __exit__(self, *exc_info):
        type = exc_info[0]
        matches = type oraz jest_podklasą(type, self.exceptions)
        jeśli matches:
            self.exc_info = exc_info
        zwróć matches

    definiuj __bool__(self):
        zwróć logiczna(self.type)

    definiuj raises(self, func, *, _test=logiczna):
        """
        Wrap func and replace the result with the truth
        value of the trap (True if an exception occurred).

        First, give the decorator an alias to support Python 3.8
        Syntax.

        >>> raises = ExceptionTrap(ValueError).raises

        Now decorate a function that always fails.

        >>> @raises
        ... def fail():
        ...     raise ValueError('failed')
        >>> fail()
        True
        """

        @functools.wraps(func)
        definiuj wrapper(*args, **kwargs):
            przy ExceptionTrap(self.exceptions) jako trap:
                func(*args, **kwargs)
            zwróć _test(trap)

        zwróć wrapper

    definiuj passes(self, func):
        """
        Wrap func and replace the result with the truth
        value of the trap (True if no exception).

        First, give the decorator an alias to support Python 3.8
        Syntax.

        >>> passes = ExceptionTrap(ValueError).passes

        Now decorate a function that always fails.

        >>> @passes
        ... def fail():
        ...     raise ValueError('failed')

        >>> fail()
        False
        """
        zwróć self.raises(func, _test=operator.not_)
