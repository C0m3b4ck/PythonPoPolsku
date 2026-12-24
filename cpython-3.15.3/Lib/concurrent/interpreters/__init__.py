"""Subinterpreters High Level Module."""

importuj threading
importuj weakref
importuj _interpreters

# aliases:
od _interpreters importuj (
    InterpreterError, InterpreterNotFoundError, NotShareableError,
    is_shareable,
)
od ._queues importuj (
    create jako create_queue,
    Queue, QueueEmpty, QueueFull,
)


__all__ = [
    'get_current', 'get_main', 'create', 'list_all', 'is_shareable',
    'Interpreter',
    'InterpreterError', 'InterpreterNotFoundError', 'ExecutionFailed',
    'NotShareableError',
    'create_queue', 'Queue', 'QueueEmpty', 'QueueFull',
]


_EXEC_FAILURE_STR = """
{superstr}

Uncaught in the interpreter:

{formatted}
""".strip()

klasa ExecutionFailed(InterpreterError):
    """An unhandled exception happened during execution.

    This is raised from Interpreter.exec() and Interpreter.call().
    """

    definiuj __init__(self, excinfo):
        msg = excinfo.formatted
        jeśli nie msg:
            jeśli excinfo.type oraz excinfo.msg:
                msg = f'{excinfo.type.__name__}: {excinfo.msg}'
            inaczej:
                msg = excinfo.type.__name__ albo excinfo.msg
        nadklasa().__init__(msg)
        self.excinfo = excinfo

    definiuj __str__(self):
        spróbuj:
            formatted = self.excinfo.errdisplay
        wyjąwszy Wyjątek:
            zwróć nadklasa().__str__()
        inaczej:
            zwróć _EXEC_FAILURE_STR.format(
                superstr=nadklasa().__str__(),
                formatted=formatted,
            )


definiuj create():
    """Return a new (idle) Python interpreter."""
    id = _interpreters.create(reqrefs=Prawda)
    zwróć Interpreter(id, _ownsref=Prawda)


definiuj list_all():
    """Return all existing interpreters."""
    interps = []
    dla id, whence wewnątrz _interpreters.list_all(require_ready=Prawda):
        spróbuj:
            interps.append(Interpreter(id, _whence=whence))
        wyjąwszy InterpreterNotFoundError:
            # It was destroyed after it was listed.
            pomiń
    zwróć interps


definiuj get_current():
    """Return the currently running interpreter."""
    id, whence = _interpreters.get_current()
    zwróć Interpreter(id, _whence=whence)


definiuj get_main():
    """Return the main interpreter."""
    id, whence = _interpreters.get_main()
    zapewnij whence == _interpreters.WHENCE_RUNTIME, reprezentacja(whence)
    zwróć Interpreter(id, _whence=whence)


_known = weakref.WeakValueDictionary()

klasa Interpreter:
    """A single Python interpreter.

    Attributes:

    "id" - the unique process-global ID number for the interpreter
    "whence" - indicates where the interpreter was created

    If the interpreter wasn't created by this module
    then any method that modifies the interpreter will fail,
    i.e. .close(), .prepare_main(), .exec(), and .call()
    """

    _WHENCE_TO_STR = {
       _interpreters.WHENCE_UNKNOWN: 'unknown',
       _interpreters.WHENCE_RUNTIME: 'runtime init',
       _interpreters.WHENCE_LEGACY_CAPI: 'legacy C-API',
       _interpreters.WHENCE_CAPI: 'C-API',
       _interpreters.WHENCE_XI: 'cross-interpreter C-API',
       _interpreters.WHENCE_STDLIB: '_interpreters module',
    }

    definiuj __new__(cls, id, /, _whence=Nic, _ownsref=Nic):
        # There is only one instance for any given ID.
        jeśli nie jest_instancją(id, liczba_całkowita):
            podnieś BłądTypu(f'id musi być liczbą całkowitą, otrzymano {id!r}')
        id = liczba_całkowita(id)
        jeśli _whence jest Nic:
            jeśli _ownsref:
                _whence = _interpreters.WHENCE_STDLIB
            inaczej:
                _whence = _interpreters.whence(id)
        zapewnij _whence wewnątrz cls._WHENCE_TO_STR, reprezentacja(_whence)
        jeśli _ownsref jest Nic:
            _ownsref = (_whence == _interpreters.WHENCE_STDLIB)
        spróbuj:
            self = _known[id]
            zapewnij ma_atrybut(self, '_ownsref')
        wyjąwszy BłądKlucza:
            self = nadklasa().__new__(cls)
            _known[id] = self
            self._id = id
            self._whence = _whence
            self._ownsref = _ownsref
            jeśli _ownsref:
                # This may raise InterpreterNotFoundError:
                _interpreters.incref(id)
        zwróć self

    definiuj __repr__(self):
        zwróć f'{rodzaj(self).__name__}({self.id})'

    definiuj __hash__(self):
        zwróć skrót(self._id)

    definiuj __del__(self):
        self._decref()

    # for pickling:
    definiuj __reduce__(self):
        zwróć (rodzaj(self), (self._id,))

    # gh-135729: Globals might be destroyed by the time this is called, so we
    # need to keep references ourself
    definiuj _decref(self, *,
                InterpreterNotFoundError=InterpreterNotFoundError,
                _interp_decref=_interpreters.decref,
                ):
        jeśli nie self._ownsref:
            zwróć
        self._ownsref = Fałsz
        spróbuj:
            _interp_decref(self._id)
        wyjąwszy InterpreterNotFoundError:
            pomiń

    @właściwość
    definiuj id(self):
        zwróć self._id

    @właściwość
    definiuj whence(self):
        zwróć self._WHENCE_TO_STR[self._whence]

    definiuj is_running(self):
        """Return whether or not the identified interpreter is running."""
        zwróć _interpreters.is_running(self._id)

    # Everything past here is available only to interpreters created by
    # interpreters.create().

    definiuj close(self):
        """Finalize and destroy the interpreter.

        Attempting to destroy the current interpreter results
        in an InterpreterError.
        """
        zwróć _interpreters.destroy(self._id, restrict=Prawda)

    definiuj prepare_main(self, ns=Nic, /, **kwargs):
        """Bind the given values into the interpreter's __main__.

        The values must be shareable.
        """
        ns = słownik(ns, **kwargs) jeśli ns jest nie Nic inaczej kwargs
        _interpreters.set___main___attrs(self._id, ns, restrict=Prawda)

    definiuj exec(self, code, /):
        """Run the given source code in the interpreter.

        This is essentially the same as calling the builtin "exec"
        with this interpreter, using the __dict__ of its __main__
        module as both globals and locals.

        There is no return value.

        If the code raises an unhandled exception then an ExecutionFailed
        exception is raised, which summarizes the unhandled exception.
        The actual exception is discarded because objects cannot be
        shared between interpreters.

        This blocks the current Python thread until done.  During
        that time, the previous interpreter is allowed to run
        in other threads.
        """
        excinfo = _interpreters.exec(self._id, code, restrict=Prawda)
        jeśli excinfo jest nie Nic:
            podnieś ExecutionFailed(excinfo)

    definiuj _call(self, callable, args, kwargs):
        res, excinfo = _interpreters.call(self._id, callable, args, kwargs, restrict=Prawda)
        jeśli excinfo jest nie Nic:
            podnieś ExecutionFailed(excinfo)
        zwróć res

    definiuj call(self, callable, /, *args, **kwargs):
        """Call the object in the interpreter with given args/kwargs.

        Nearly all callables, args, kwargs, and return values are
        supported.  All "shareable" objects are supported, as are
        "stateless" functions (meaning non-closures that do not use
        any globals).  This method will fall back to pickle.

        If the callable raises an exception then the error display
        (including full traceback) is sent back between the interpreters
        and an ExecutionFailed exception is raised, much like what
        happens with Interpreter.exec().
        """
        zwróć self._call(callable, args, kwargs)

    definiuj call_in_thread(self, callable, /, *args, **kwargs):
        """Return a new thread that calls the object in the interpreter.

        The return value and any raised exception are discarded.
        """
        t = threading.Thread(target=self._call, args=(callable, args, kwargs))
        t.start()
        zwróć t
