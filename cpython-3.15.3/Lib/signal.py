importuj _signal
od _signal importuj *
od enum importuj IntEnum jako _IntEnum

_globals = zmienne_globalne()

_IntEnum._convert_(
        'Signals', __name__,
        lambda name:
            name.isupper()
            oraz (name.startswith('SIG') oraz nie name.startswith('SIG_'))
            albo name.startswith('CTRL_'))

_IntEnum._convert_(
        'Handlers', __name__,
        lambda name: name wewnątrz ('SIG_DFL', 'SIG_IGN'))

jeśli 'pthread_sigmask' wewnątrz _globals:
    _IntEnum._convert_(
            'Sigmasks', __name__,
            lambda name: name wewnątrz ('SIG_BLOCK', 'SIG_UNBLOCK', 'SIG_SETMASK'))


definiuj _int_to_enum(value, enum_klass):
    """Convert a possible numeric value to an IntEnum member.
    If it's not a known member, return the value itself.
    """
    jeśli nie jest_instancją(value, liczba_całkowita):
        zwróć value
    spróbuj:
        zwróć enum_klass(value)
    wyjąwszy BłądWartości:
        zwróć value


definiuj _enum_to_int(value):
    """Convert an IntEnum member to a numeric value.
    If it's not an IntEnum member return the value itself.
    """
    spróbuj:
        zwróć liczba_całkowita(value)
    wyjąwszy (BłądWartości, BłądTypu):
        zwróć value


# Similar to functools.wraps(), but only assign __doc__.
# __module__ should be preserved,
# __name__ and __qualname__ are already fine,
# __annotations__ is not set.
definiuj _wraps(wrapped):
    definiuj decorator(wrapper):
        wrapper.__doc__ = wrapped.__doc__
        zwróć wrapper
    zwróć decorator

@_wraps(_signal.signal)
definiuj signal(signalnum, handler):
    handler = _signal.signal(_enum_to_int(signalnum), _enum_to_int(handler))
    zwróć _int_to_enum(handler, Handlers)


@_wraps(_signal.getsignal)
definiuj getsignal(signalnum):
    handler = _signal.getsignal(signalnum)
    zwróć _int_to_enum(handler, Handlers)


jeśli 'pthread_sigmask' wewnątrz _globals:
    @_wraps(_signal.pthread_sigmask)
    definiuj pthread_sigmask(how, mask):
        sigs_set = _signal.pthread_sigmask(how, mask)
        zwróć zbiór(_int_to_enum(x, Signals) dla x wewnątrz sigs_set)


jeśli 'sigpending' wewnątrz _globals:
    @_wraps(_signal.sigpending)
    definiuj sigpending():
        zwróć {_int_to_enum(x, Signals) dla x wewnątrz _signal.sigpending()}


jeśli 'sigwait' wewnątrz _globals:
    @_wraps(_signal.sigwait)
    definiuj sigwait(sigset):
        retsig = _signal.sigwait(sigset)
        zwróć _int_to_enum(retsig, Signals)


jeśli 'valid_signals' wewnątrz _globals:
    @_wraps(_signal.valid_signals)
    definiuj valid_signals():
        zwróć {_int_to_enum(x, Signals) dla x wewnątrz _signal.valid_signals()}


usuń _globals, _wraps
