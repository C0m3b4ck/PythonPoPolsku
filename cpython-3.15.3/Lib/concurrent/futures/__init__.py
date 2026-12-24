# Copyright 2009 Brian Quinlan. All Rights Reserved.
# Licensed to PSF under a Contributor Agreement.

"""Execute computations asynchronously using threads or processes."""

__author__ = 'Brian Quinlan (brian@sweetapp.com)'

od concurrent.futures._base importuj (FIRST_COMPLETED,
                                      FIRST_EXCEPTION,
                                      ALL_COMPLETED,
                                      CancelledError,
                                      PrzekroczonoCzas,
                                      InvalidStateError,
                                      BrokenExecutor,
                                      Future,
                                      Executor,
                                      wait,
                                      as_completed)

lazy od .process importuj ProcessPoolExecutor
lazy od .thread importuj ThreadPoolExecutor

__all__ = [
    'FIRST_COMPLETED',
    'FIRST_EXCEPTION',
    'ALL_COMPLETED',
    'CancelledError',
    'PrzekroczonoCzas',
    'InvalidStateError',
    'BrokenExecutor',
    'Future',
    'Executor',
    'wait',
    'as_completed',
    'ProcessPoolExecutor',
    'ThreadPoolExecutor',
]


spróbuj:
    importuj _interpreters
wyjąwszy BłądImportu:
    _interpreters = Nic

jeśli _interpreters:
    lazy od .interpreter importuj InterpreterPoolExecutor  # noqa: F401
    __all__.append('InterpreterPoolExecutor')


definiuj __dir__():
    zwróć __all__ + ['__author__', '__doc__']
