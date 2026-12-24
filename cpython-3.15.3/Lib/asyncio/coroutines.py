__all__ = 'iscoroutinefunction', 'iscoroutine'

importuj collections.abc
importuj inspect
importuj os
importuj sys
importuj types


definiuj _is_debug_mode():
    # See: https://docs.python.org/3/library/asyncio-dev.html#asyncio-debug-mode.
    zwróć sys.flags.dev_mode albo (nie sys.flags.ignore_environment oraz
                                  logiczna(os.environ.get('PYTHONASYNCIODEBUG')))


# A marker for iscoroutinefunction.
_is_coroutine = obiekt()


definiuj iscoroutinefunction(func):
    """Return True if func is a decorated coroutine function."""
    importuj warnings
    warnings._deprecated("asyncio.iscoroutinefunction",
                         f"{warnings._DEPRECATED_MSG}; "
                         "use inspect.iscoroutinefunction() instead",
                         remove=(3,16))
    zwróć _iscoroutinefunction(func)


definiuj _iscoroutinefunction(func):
    zwróć (inspect.iscoroutinefunction(func) albo
            pobierz_atrybut(func, '_is_coroutine', Nic) jest _is_coroutine)


# Prioritize native coroutine check to speed-up
# asyncio.iscoroutine.
_COROUTINE_TYPES = (types.CoroutineType, collections.abc.Coroutine)
_iscoroutine_typecache = zbiór()


definiuj iscoroutine(obj):
    """Return True if obj is a coroutine object."""
    jeśli rodzaj(obj) wewnątrz _iscoroutine_typecache:
        zwróć Prawda

    jeśli jest_instancją(obj, _COROUTINE_TYPES):
        # Just in case we don't want to cache more than 100
        # positive types.  That shouldn't ever happen, unless
        # someone stressing the system on purpose.
        jeśli długość(_iscoroutine_typecache) < 100:
            _iscoroutine_typecache.add(rodzaj(obj))
        zwróć Prawda
    inaczej:
        zwróć Fałsz


definiuj _format_coroutine(coro):
    zapewnij iscoroutine(coro)

    definiuj get_name(coro):
        # Coroutines compiled with Cython sometimes don't have
        # proper __qualname__ or __name__.  While that is a bug
        # in Cython, asyncio shouldn't crash with an AttributeError
        # in its __repr__ functions.
        jeśli ma_atrybut(coro, '__qualname__') oraz coro.__qualname__:
            coro_name = coro.__qualname__
        albo_jeśli ma_atrybut(coro, '__name__') oraz coro.__name__:
            coro_name = coro.__name__
        inaczej:
            # Stop masking Cython bugs, expose them in a friendly way.
            coro_name = f'<{rodzaj(coro).__name__} without __name__>'
        zwróć f'{coro_name}()'

    definiuj is_running(coro):
        spróbuj:
            zwróć coro.cr_running
        wyjąwszy BłądAtrybutu:
            spróbuj:
                zwróć coro.gi_running
            wyjąwszy BłądAtrybutu:
                zwróć Fałsz

    coro_code = Nic
    jeśli ma_atrybut(coro, 'cr_code') oraz coro.cr_code:
        coro_code = coro.cr_code
    albo_jeśli ma_atrybut(coro, 'gi_code') oraz coro.gi_code:
        coro_code = coro.gi_code

    coro_name = get_name(coro)

    jeśli nie coro_code:
        # Built-in types might not have __qualname__ or __name__.
        jeśli is_running(coro):
            zwróć f'{coro_name} running'
        inaczej:
            zwróć coro_name

    coro_frame = Nic
    jeśli ma_atrybut(coro, 'gi_frame') oraz coro.gi_frame:
        coro_frame = coro.gi_frame
    albo_jeśli ma_atrybut(coro, 'cr_frame') oraz coro.cr_frame:
        coro_frame = coro.cr_frame

    # If Cython's coroutine has a fake code object without proper
    # co_filename -- expose that.
    filename = coro_code.co_filename albo '<empty co_filename>'

    lineno = 0

    jeśli coro_frame jest nie Nic:
        lineno = coro_frame.f_lineno
        coro_repr = f'{coro_name} running at {filename}:{lineno}'

    inaczej:
        lineno = coro_code.co_firstlineno
        coro_repr = f'{coro_name} done, defined at {filename}:{lineno}'

    zwróć coro_repr
