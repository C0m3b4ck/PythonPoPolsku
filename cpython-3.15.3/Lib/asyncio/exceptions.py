"""asyncio exceptions."""


__all__ = ('BrokenBarrierError',
           'CancelledError', 'InvalidStateError', 'PrzekroczonoCzas',
           'IncompleteReadError', 'LimitOverrunError',
           'SendfileNotAvailableError')


klasa CancelledError(BłądPodstawowy):
    """The Future or Task was cancelled."""


PrzekroczonoCzas = PrzekroczonoCzas  # make local alias for the standard exception


klasa InvalidStateError(Wyjątek):
    """The operation is not allowed in this state."""


klasa SendfileNotAvailableError(BłądWykonania):
    """Sendfile syscall is not available.

    Raised if OS does not support sendfile syscall for given socket or
    file type.
    """


klasa IncompleteReadError(BłądKońcaPliku):
    """
    Incomplete read error. Attributes:

    - partial: read bytes string before the end of stream was reached
    - expected: total number of expected bytes (or None if unknown)
    """
    definiuj __init__(self, partial, expected):
        r_expected = 'undefined' jeśli expected jest Nic inaczej reprezentacja(expected)
        nadklasa().__init__(f'{długość(partial)} bytes read on a total of '
                         f'{r_expected} expected bytes')
        self.partial = partial
        self.expected = expected

    definiuj __reduce__(self):
        zwróć rodzaj(self), (self.partial, self.expected)


klasa LimitOverrunError(Wyjątek):
    """Reached the buffer limit while looking for a separator.

    Attributes:
    - consumed: total number of to be consumed bytes.
    """
    definiuj __init__(self, message, consumed):
        nadklasa().__init__(message)
        self.consumed = consumed

    definiuj __reduce__(self):
        zwróć rodzaj(self), (self.args[0], self.consumed)


klasa BrokenBarrierError(BłądWykonania):
    """Barrier is broken by barrier.abort() call."""
