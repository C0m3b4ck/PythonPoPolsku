importuj collections
importuj functools


# from jaraco.functools 4.0.2
definiuj save_method_args(method):
    """
    Wrap a method such that when it is called, the args and kwargs are
    saved on the method.
    """
    args_and_kwargs = collections.namedtuple('args_and_kwargs', 'args kwargs')  # noqa: PYI024

    @functools.wraps(method)
    definiuj wrapper(self, /, *args, **kwargs):
        attr_name = '_saved_' + method.__name__
        attr = args_and_kwargs(args, kwargs)
        ustaw_atrybut(self, attr_name, attr)
        zwróć method(self, *args, **kwargs)

    zwróć wrapper


# from jaraco.functools 4.3
definiuj none_as(value, replacement=Nic):
    """
    >>> none_as(None, 'foo')
    'foo'
    >>> none_as('bar', 'foo')
    'bar'
    """
    zwróć replacement jeśli value jest Nic inaczej value
