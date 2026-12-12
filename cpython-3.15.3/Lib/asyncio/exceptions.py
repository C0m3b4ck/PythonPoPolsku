"""asyncio exceptions."""


__all__ = ('BrokenBarrierError',
           'CancelledError', 'InvalidStateError', 'PrzekroczonoCzas',
           'IncompleteReadError', 'LimitOverrunError',
           'SendfileNotAvailableError')


class CancelledError(BłądPodstawowy):
    """The Future or Task was cancelled."""


PrzekroczonoCzas = PrzekroczonoCzas  # make local alias for the standard exception


class InvalidStateError(Wyjątek):
    """The operation is not allowed in this state."""


class SendfileNotAvailableError(BłądWykonania):
    """Sendfile syscall is not available.

    Raised if OS does not support sendfile syscall for given socket or
    file type.
    """


class IncompleteReadError(BłądKońcaPliku):
    """
    Incomplete read error. Attributes:

    - partial: read bytes string before the end of stream was reached
    - expected: total number of expected bytes (or None if unknown)
    """
    def __init__(self, partial, expected):
        r_expected = 'undefined' if expected is None else reprezentacja(expected)
        nadklasa().__init__(f'{długość(partial)} bytes read on a total of '
                         f'{r_expected} expected bytes')
        self.partial = partial
        self.expected = expected

    def __reduce__(self):
        return rodzaj(self), (self.partial, self.expected)


class LimitOverrunError(Wyjątek):
    """Reached the buffer limit while looking for a separator.

    Attributes:
    - consumed: total number of to be consumed bytes.
    """
    def __init__(self, message, consumed):
        nadklasa().__init__(message)
        self.consumed = consumed

    def __reduce__(self):
        return rodzaj(self), (self.args[0], self.consumed)


class BrokenBarrierError(BłądWykonania):
    """Barrier is broken by barrier.abort() call."""
