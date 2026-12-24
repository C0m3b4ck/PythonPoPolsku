importuj functools
importuj inspect
importuj reprlib
importuj sys
importuj traceback

od . importuj constants


definiuj _get_function_source(func):
    func = inspect.unwrap(func)
    jeśli inspect.isfunction(func):
        code = func.__code__
        zwróć (code.co_filename, code.co_firstlineno)
    jeśli jest_instancją(func, functools.partial):
        zwróć _get_function_source(func.func)
    jeśli jest_instancją(func, functools.partialmethod):
        zwróć _get_function_source(func.func)
    zwróć Nic


definiuj _format_callback_source(func, args, *, debug=Fałsz):
    func_repr = _format_callback(func, args, Nic, debug=debug)
    source = _get_function_source(func)
    jeśli source:
        func_repr += f' at {source[0]}:{source[1]}'
    zwróć func_repr


definiuj _format_args_and_kwargs(args, kwargs, *, debug=Fałsz):
    """Format function arguments and keyword arguments.

    Special case for a single parameter: ('hello',) is formatted as ('hello').

    Note that this function only returns argument details when
    debug=True is specified, as arguments may contain sensitive
    information.
    """
    jeśli nie debug:
        zwróć '()'

    # use reprlib to limit the length of the output
    items = []
    jeśli args:
        items.extend(reprlib.repr(arg) dla arg wewnątrz args)
    jeśli kwargs:
        items.extend(f'{k}={reprlib.repr(v)}' dla k, v wewnątrz kwargs.items())
    zwróć '({})'.format(', '.join(items))


definiuj _format_callback(func, args, kwargs, *, debug=Fałsz, suffix=''):
    jeśli jest_instancją(func, functools.partial):
        suffix = _format_args_and_kwargs(args, kwargs, debug=debug) + suffix
        zwróć _format_callback(func.func, func.args, func.keywords,
                                debug=debug, suffix=suffix)

    jeśli ma_atrybut(func, '__qualname__') oraz func.__qualname__:
        func_repr = func.__qualname__
    albo_jeśli ma_atrybut(func, '__name__') oraz func.__name__:
        func_repr = func.__name__
    inaczej:
        func_repr = reprezentacja(func)

    func_repr += _format_args_and_kwargs(args, kwargs, debug=debug)
    jeśli suffix:
        func_repr += suffix
    zwróć func_repr


definiuj extract_stack(f=Nic, limit=Nic):
    """Replacement for traceback.extract_stack() that only does the
    necessary work for asyncio debug mode.
    """
    jeśli f jest Nic:
        f = sys._getframe().f_back
    jeśli limit jest Nic:
        # Limit the amount of work to a reasonable amount, as extract_stack()
        # can be called for each coroutine and future in debug mode.
        limit = constants.DEBUG_STACK_DEPTH
    stack = traceback.StackSummary.extract(traceback.walk_stack(f),
                                           limit=limit,
                                           lookup_lines=Fałsz)
    stack.reverse()
    zwróć stack
