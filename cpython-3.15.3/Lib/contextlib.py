"""Utilities for with-statement contexts.  See PEP 343."""

importuj abc
importuj os
importuj sys
importuj _collections_abc
od collections importuj deque
od functools importuj wraps
lazy od inspect importuj (
    isasyncgenfunction jako _isasyncgenfunction,
    iscoroutinefunction jako _iscoroutinefunction,
    isgeneratorfunction jako _isgeneratorfunction,
)
od types importuj GenericAlias

__all__ = ["asynccontextmanager", "contextmanager", "closing", "nullcontext",
           "AbstractContextManager", "AbstractAsyncContextManager",
           "AsyncExitStack", "ContextDecorator", "ExitStack",
           "redirect_stdout", "redirect_stderr", "suppress", "aclosing",
           "chdir"]


klasa AbstractContextManager(abc.ABC):

    """An abstract base class for context managers."""

    __class_getitem__ = metoda_klasowa(GenericAlias)

    __slots__ = ()

    definiuj __enter__(self):
        """Return `self` upon entering the runtime context."""
        zwróć self

    @abc.abstractmethod
    definiuj __exit__(self, exc_type, exc_value, traceback):
        """Raise any exception triggered within the runtime context."""
        zwróć Nic

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest AbstractContextManager:
            zwróć _collections_abc._check_methods(C, "__enter__", "__exit__")
        zwróć Niezaimplementowane


klasa AbstractAsyncContextManager(abc.ABC):

    """An abstract base class for asynchronous context managers."""

    __class_getitem__ = metoda_klasowa(GenericAlias)

    __slots__ = ()

    asynchronicznie definiuj __aenter__(self):
        """Return `self` upon entering the runtime context."""
        zwróć self

    @abc.abstractmethod
    asynchronicznie definiuj __aexit__(self, exc_type, exc_value, traceback):
        """Raise any exception triggered within the runtime context."""
        zwróć Nic

    @metoda_klasowa
    definiuj __subclasshook__(cls, C):
        jeśli cls jest AbstractAsyncContextManager:
            zwróć _collections_abc._check_methods(C, "__aenter__",
                                                   "__aexit__")
        zwróć Niezaimplementowane


klasa ContextDecorator(obiekt):
    "A base class or mixin that enables context managers to work as decorators."

    definiuj _recreate_cm(self):
        """Return a recreated instance of self.

        Allows an otherwise one-shot context manager like
        _GeneratorContextManager to support use as
        a decorator via implicit recreation.

        This is a private interface just for _GeneratorContextManager.
        See issue #11647 for details.
        """
        zwróć self

    definiuj __call__(self, func):
        wrapper = wraps(func)
        jeśli _isasyncgenfunction(func):

            asynchronicznie definiuj asyncgen_inner(*args, **kwds):
                przy self._recreate_cm():
                    asynchronicznie przy aclosing(func(*args, **kwds)) jako gen:
                        asynchronicznie dla value wewnątrz gen:
                            wydaj value

            zwróć wrapper(asyncgen_inner)
        albo_jeśli _iscoroutinefunction(func):

            asynchronicznie definiuj async_inner(*args, **kwds):
                przy self._recreate_cm():
                    zwróć czekaj func(*args, **kwds)

            zwróć wrapper(async_inner)
        albo_jeśli _isgeneratorfunction(func):

            definiuj gen_inner(*args, **kwds):
                przy self._recreate_cm(), closing(func(*args, **kwds)) jako gen:
                    zwróć (wydaj od gen)

            zwróć wrapper(gen_inner)
        inaczej:

            definiuj inner(*args, **kwds):
                przy self._recreate_cm():
                    zwróć func(*args, **kwds)

            zwróć wrapper(inner)


klasa AsyncContextDecorator(obiekt):
    "A base class or mixin that enables async context managers to work as decorators."

    definiuj _recreate_cm(self):
        """Return a recreated instance of self.
        """
        zwróć self

    definiuj __call__(self, func):
        wrapper = wraps(func)
        jeśli _isasyncgenfunction(func):

            asynchronicznie definiuj asyncgen_inner(*args, **kwds):
                asynchronicznie przy (
                    self._recreate_cm(),
                    aclosing(func(*args, **kwds)) jako gen
                ):
                    asynchronicznie dla value wewnątrz gen:
                        wydaj value

            zwróć wrapper(asyncgen_inner)
        albo_jeśli _iscoroutinefunction(func):

            asynchronicznie definiuj async_inner(*args, **kwds):
                asynchronicznie przy self._recreate_cm():
                    zwróć czekaj func(*args, **kwds)

            zwróć wrapper(async_inner)
        albo_jeśli _isgeneratorfunction(func):

            asynchronicznie definiuj gen_inner(*args, **kwds):
                asynchronicznie przy self._recreate_cm():
                    przy closing(func(*args, **kwds)) jako gen:
                        dla value wewnątrz gen:
                            wydaj value

            zwróć wrapper(gen_inner)
        inaczej:

            asynchronicznie definiuj inner(*args, **kwds):
                asynchronicznie przy self._recreate_cm():
                    zwróć func(*args, **kwds)

            zwróć wrapper(inner)


klasa _GeneratorContextManagerBase:
    """Shared functionality for @contextmanager and @asynccontextmanager."""

    definiuj __init__(self, func, args, kwds):
        self.gen = func(*args, **kwds)
        self.func, self.args, self.kwds = func, args, kwds
        # Issue 19330: ensure context manager instances have good docstrings
        doc = pobierz_atrybut(func, "__doc__", Nic)
        jeśli doc jest Nic:
            doc = rodzaj(self).__doc__
        self.__doc__ = doc
        # Unfortunately, this still doesn't provide good help output when
        # inspecting the created context manager instances, since pydoc
        # currently bypasses the instance docstring and shows the docstring
        # for the class instead.
        # See http://bugs.python.org/issue19404 for more details.

    definiuj _recreate_cm(self):
        # _GCMB instances are one-shot context managers, so the
        # CM must be recreated each time a decorated function is
        # called
        zwróć self.__class__(self.func, self.args, self.kwds)


klasa _GeneratorContextManager(
    _GeneratorContextManagerBase,
    AbstractContextManager,
    ContextDecorator,
):
    """Helper for @contextmanager decorator."""

    definiuj __enter__(self):
        # do not keep args and kwds alive unnecessarily
        # they are only needed for recreation, which is not possible anymore
        usuń self.args, self.kwds, self.func
        spróbuj:
            zwróć następny(self.gen)
        wyjąwszy ZatrzymanieIteracji:
            podnieś BłądWykonania("generator nie zwrócił wartości") od Nic

    definiuj __exit__(self, typ, value, traceback):
        jeśli typ jest Nic:
            spróbuj:
                następny(self.gen)
            wyjąwszy ZatrzymanieIteracji:
                zwróć Fałsz
            inaczej:
                spróbuj:
                    podnieś BłądWykonania("generator nie zatrzymał się")
                w_końcu:
                    self.gen.close()
        inaczej:
            jeśli value jest Nic:
                # Need to force instantiation so we can reliably
                # tell if we get the same exception back
                value = typ()
            spróbuj:
                self.gen.throw(value)
            wyjąwszy ZatrzymanieIteracji jako exc:
                # Suppress StopIteration *unless* it's the same exception that
                # was passed to throw().  This prevents a StopIteration
                # raised inside the "with" statement from being suppressed.
                zwróć exc jest nie value
            wyjąwszy BłądWykonania jako exc:
                # Don't re-raise the passed in exception. (issue27122)
                jeśli exc jest value:
                    exc.__traceback__ = traceback
                    zwróć Fałsz
                # Avoid suppressing if a StopIteration exception
                # was passed to throw() and later wrapped into a RuntimeError
                # (see PEP 479 for sync generators; async generators also
                # have this behavior). But do this only if the exception wrapped
                # by the RuntimeError is actually Stop(Async)Iteration (see
                # issue29692).
                jeśli (
                    jest_instancją(value, ZatrzymanieIteracji)
                    oraz exc.__cause__ jest value
                ):
                    value.__traceback__ = traceback
                    zwróć Fałsz
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                # only re-raise if it's *not* the exception that was
                # passed to throw(), because __exit__() must not raise
                # an exception unless __exit__() itself failed.  But throw()
                # has to raise the exception to signal propagation, so this
                # fixes the impedance mismatch between the throw() protocol
                # and the __exit__() protocol.
                jeśli exc jest nie value:
                    podnieś
                exc.__traceback__ = traceback
                zwróć Fałsz
            spróbuj:
                podnieś BłądWykonania("generator nie zatrzymał się po throw()")
            w_końcu:
                self.gen.close()

klasa _AsyncGeneratorContextManager(
    _GeneratorContextManagerBase,
    AbstractAsyncContextManager,
    AsyncContextDecorator,
):
    """Helper for @asynccontextmanager decorator."""

    asynchronicznie definiuj __aenter__(self):
        # do not keep args and kwds alive unnecessarily
        # they are only needed for recreation, which is not possible anymore
        usuń self.args, self.kwds, self.func
        spróbuj:
            zwróć czekaj następny_asynchroniczny(self.gen)
        wyjąwszy ZatrzymanieAsynchronicznejIteracji:
            podnieś BłądWykonania("generator nie zwrócił wartości") od Nic

    asynchronicznie definiuj __aexit__(self, typ, value, traceback):
        jeśli typ jest Nic:
            spróbuj:
                czekaj następny_asynchroniczny(self.gen)
            wyjąwszy ZatrzymanieAsynchronicznejIteracji:
                zwróć Fałsz
            inaczej:
                spróbuj:
                    podnieś BłądWykonania("generator nie zatrzymał się")
                w_końcu:
                    czekaj self.gen.aclose()
        inaczej:
            jeśli value jest Nic:
                # Need to force instantiation so we can reliably
                # tell if we get the same exception back
                value = typ()
            spróbuj:
                czekaj self.gen.athrow(value)
            wyjąwszy ZatrzymanieAsynchronicznejIteracji jako exc:
                # Suppress StopIteration *unless* it's the same exception that
                # was passed to throw().  This prevents a StopIteration
                # raised inside the "with" statement from being suppressed.
                zwróć exc jest nie value
            wyjąwszy BłądWykonania jako exc:
                # Don't re-raise the passed in exception. (issue27122)
                jeśli exc jest value:
                    exc.__traceback__ = traceback
                    zwróć Fałsz
                # Avoid suppressing if a Stop(Async)Iteration exception
                # was passed to athrow() and later wrapped into a RuntimeError
                # (see PEP 479 for sync generators; async generators also
                # have this behavior). But do this only if the exception wrapped
                # by the RuntimeError is actually Stop(Async)Iteration (see
                # issue29692).
                jeśli (
                    jest_instancją(value, (ZatrzymanieIteracji, ZatrzymanieAsynchronicznejIteracji))
                    oraz exc.__cause__ jest value
                ):
                    value.__traceback__ = traceback
                    zwróć Fałsz
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                # only re-raise if it's *not* the exception that was
                # passed to throw(), because __exit__() must not raise
                # an exception unless __exit__() itself failed.  But throw()
                # has to raise the exception to signal propagation, so this
                # fixes the impedance mismatch between the throw() protocol
                # and the __exit__() protocol.
                jeśli exc jest nie value:
                    podnieś
                exc.__traceback__ = traceback
                zwróć Fałsz
            spróbuj:
                podnieś BłądWykonania("generator nie zatrzymał się po athrow()")
            w_końcu:
                czekaj self.gen.aclose()


definiuj contextmanager(func):
    """@contextmanager decorator.

    Typical usage:

        @contextmanager
        def some_generator(<arguments>):
            <setup>
            try:
                yield <value>
            finally:
                <cleanup>

    This makes this:

        with some_generator(<arguments>) as <variable>:
            <body>

    equivalent to this:

        <setup>
        try:
            <variable> = <value>
            <body>
        finally:
            <cleanup>
    """
    @wraps(func)
    definiuj helper(*args, **kwds):
        zwróć _GeneratorContextManager(func, args, kwds)
    zwróć helper


definiuj asynccontextmanager(func):
    """@asynccontextmanager decorator.

    Typical usage:

        @asynccontextmanager
        async def some_async_generator(<arguments>):
            <setup>
            try:
                yield <value>
            finally:
                <cleanup>

    This makes this:

        async with some_async_generator(<arguments>) as <variable>:
            <body>

    equivalent to this:

        <setup>
        try:
            <variable> = <value>
            <body>
        finally:
            <cleanup>
    """
    @wraps(func)
    definiuj helper(*args, **kwds):
        zwróć _AsyncGeneratorContextManager(func, args, kwds)
    zwróć helper


klasa closing(AbstractContextManager):
    """Context to automatically close something at the end of a block.

    Code like this:

        with closing(<module>.open(<arguments>)) as f:
            <block>

    is equivalent to this:

        f = <module>.open(<arguments>)
        try:
            <block>
        finally:
            f.close()

    """
    definiuj __init__(self, thing):
        self.thing = thing
    definiuj __enter__(self):
        zwróć self.thing
    definiuj __exit__(self, *exc_info):
        self.thing.close()


klasa aclosing(AbstractAsyncContextManager):
    """Async context manager for safely finalizing an asynchronously cleaned-up
    resource such as an async generator, calling its ``aclose()`` method.

    Code like this:

        async with aclosing(<module>.fetch(<arguments>)) as agen:
            <block>

    is equivalent to this:

        agen = <module>.fetch(<arguments>)
        try:
            <block>
        finally:
            await agen.aclose()

    """
    definiuj __init__(self, thing):
        self.thing = thing
    asynchronicznie definiuj __aenter__(self):
        zwróć self.thing
    asynchronicznie definiuj __aexit__(self, *exc_info):
        czekaj self.thing.aclose()


klasa _RedirectStream(AbstractContextManager):

    _stream = Nic

    definiuj __init__(self, new_target):
        self._new_target = new_target
        # We use a list of old targets to make this CM re-entrant
        self._old_targets = []

    definiuj __enter__(self):
        self._old_targets.append(pobierz_atrybut(sys, self._stream))
        ustaw_atrybut(sys, self._stream, self._new_target)
        zwróć self._new_target

    definiuj __exit__(self, exctype, excinst, exctb):
        ustaw_atrybut(sys, self._stream, self._old_targets.pop())


klasa redirect_stdout(_RedirectStream):
    """Context manager for temporarily redirecting stdout to another file.

        # How to send help() to stderr
        with redirect_stdout(sys.stderr):
            help(dir)

        # How to write help() to a file
        with open('help.txt', 'w') as f:
            with redirect_stdout(f):
                help(pow)
    """

    _stream = "stdout"


klasa redirect_stderr(_RedirectStream):
    """Context manager for temporarily redirecting stderr to another file."""

    _stream = "stderr"


klasa suppress(AbstractContextManager):
    """Context manager to suppress specified exceptions

    After the exception is suppressed, execution proceeds with the next
    statement following the with statement.

         with suppress(FileNotFoundError):
             os.remove(somefile)
         # Execution still resumes here if the file was already removed
    """

    definiuj __init__(self, *exceptions):
        self._exceptions = exceptions

    definiuj __enter__(self):
        pomiń

    definiuj __exit__(self, exctype, excinst, exctb):
        # Unlike isinstance and issubclass, CPython exception handling
        # currently only looks at the concrete type hierarchy (ignoring
        # the instance and subclass checking hooks). While Guido considers
        # that a bug rather than a feature, it's a fairly hard one to fix
        # due to various internal implementation details. suppress provides
        # the simpler issubclass based semantics, rather than trying to
        # exactly reproduce the limitations of the CPython interpreter.
        #
        # See http://bugs.python.org/issue12029 for more details
        jeśli exctype jest Nic:
            zwróć
        jeśli jest_podklasą(exctype, self._exceptions):
            zwróć Prawda
        jeśli jest_podklasą(exctype, GrupaBłędówPodstawowych):
            match, rest = excinst.split(self._exceptions)
            jeśli rest jest Nic:
                zwróć Prawda
            podnieś rest
        zwróć Fałsz


definiuj _lookup_special(obj, name, default):
    # Follow the standard lookup behaviour for special methods.
    od inspect importuj getattr_static, _descriptor_get
    cls = rodzaj(obj)
    spróbuj:
        descr = getattr_static(cls, name)
    wyjąwszy BłądAtrybutu:
        zwróć default
    zwróć _descriptor_get(descr, obj)


_sentinel = ['SENTINEL']


klasa _BaseExitStack:
    """A base class for ExitStack and AsyncExitStack."""

    @metoda_statyczna
    definiuj _create_cb_wrapper(callback, /, *args, **kwds):
        definiuj _exit_wrapper(exc_type, exc, tb):
            callback(*args, **kwds)
        zwróć _exit_wrapper

    definiuj __init__(self):
        self._exit_callbacks = deque()

    definiuj pop_all(self):
        """Preserve the context stack by transferring it to a new instance."""
        new_stack = rodzaj(self)()
        new_stack._exit_callbacks = self._exit_callbacks
        self._exit_callbacks = deque()
        zwróć new_stack

    definiuj push(self, exit):
        """Registers a callback with the standard __exit__ method signature.

        Can suppress exceptions the same way __exit__ method can.
        Also accepts any object with an __exit__ method (registering a call
        to the method instead of the object itself).
        """
        exit_method = _lookup_special(exit, '__exit__', exit)
        self._push_exit_callback(exit_method)
        zwróć exit  # Allow use as a decorator.

    definiuj enter_context(self, cm):
        """Enters the supplied context manager.

        If successful, also pushes its __exit__ method as a callback and
        returns the result of the __enter__ method.
        """
        _enter = _lookup_special(cm, '__enter__', _sentinel)
        jeśli _enter jest _sentinel:
            cls = rodzaj(cm)
            podnieś BłądTypu(f"obiekt «{cls.__module__}.{cls.__qualname__}» nie obsługuje protokołu menedżera kontekstu")
        _exit = _lookup_special(cm, '__exit__', _sentinel)
        jeśli _exit jest _sentinel:
            cls = rodzaj(cm)
            podnieś BłądTypu(f"obiekt «{cls.__module__}.{cls.__qualname__}» nie obsługuje protokołu menedżera kontekstu")
        result = _enter()
        self._push_exit_callback(_exit)
        zwróć result

    definiuj callback(self, callback, /, *args, **kwds):
        """Registers an arbitrary callback and arguments.

        Cannot suppress exceptions.
        """
        _exit_wrapper = self._create_cb_wrapper(callback, *args, **kwds)

        # We changed the signature, so using @wraps is not appropriate, but
        # setting __wrapped__ may still help with introspection.
        _exit_wrapper.__wrapped__ = callback
        self._push_exit_callback(_exit_wrapper)
        zwróć callback  # Allow use as a decorator

    definiuj _push_exit_callback(self, callback, is_sync=Prawda):
        self._exit_callbacks.append((is_sync, callback))


# Inspired by discussions on http://bugs.python.org/issue13585
klasa ExitStack(_BaseExitStack, AbstractContextManager):
    """Context manager for dynamic management of a stack of exit callbacks.

    For example:
        with ExitStack() as stack:
            files = [stack.enter_context(open(fname)) for fname in filenames]
            # All opened files will automatically be closed at the end of
            # the with statement, even if attempts to open files later
            # in the list raise an exception.
    """

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *exc_details):
        exc = exc_details[1]
        received_exc = exc jest nie Nic

        # We manipulate the exception state so it behaves as though
        # we were actually nesting multiple with statements
        frame_exc = sys.exception()
        definiuj _fix_exception_context(new_exc, old_exc):
            # Context may not be correct, so find the end of the chain
            dopóki 1:
                exc_context = new_exc.__context__
                jeśli exc_context jest Nic albo exc_context jest old_exc:
                    # Context is already set correctly (see issue 20317)
                    zwróć
                jeśli exc_context jest frame_exc:
                    przerwij
                new_exc = exc_context
            # Change the end of the chain to point to the exception
            # we expect it to reference
            new_exc.__context__ = old_exc

        # Callbacks are invoked in LIFO order to match the behaviour of
        # nested context managers
        suppressed_exc = Fałsz
        pending_raise = Fałsz
        dopóki self._exit_callbacks:
            is_sync, cb = self._exit_callbacks.pop()
            zapewnij is_sync
            spróbuj:
                jeśli exc jest Nic:
                    exc_details = Nic, Nic, Nic
                inaczej:
                    exc_details = rodzaj(exc), exc, exc.__traceback__
                jeśli cb(*exc_details):
                    suppressed_exc = Prawda
                    pending_raise = Fałsz
                    exc = Nic
            wyjąwszy BłądPodstawowy jako new_exc:
                # simulate the stack of exceptions by setting the context
                _fix_exception_context(new_exc, exc)
                pending_raise = Prawda
                exc = new_exc

        jeśli pending_raise:
            spróbuj:
                # bare "raise exc" replaces our carefully
                # set-up context
                fixed_ctx = exc.__context__
                podnieś exc
            wyjąwszy BłądPodstawowy:
                exc.__context__ = fixed_ctx
                podnieś
        zwróć received_exc oraz suppressed_exc

    definiuj close(self):
        """Immediately unwind the context stack."""
        self.__exit__(Nic, Nic, Nic)


# Inspired by discussions on https://bugs.python.org/issue29302
klasa AsyncExitStack(_BaseExitStack, AbstractAsyncContextManager):
    """Async context manager for dynamic management of a stack of exit
    callbacks.

    For example:
        async with AsyncExitStack() as stack:
            connections = [await stack.enter_async_context(get_connection())
                for i in range(5)]
            # All opened connections will automatically be released at the
            # end of the async with statement, even if attempts to open a
            # connection later in the list raise an exception.
    """

    @metoda_statyczna
    definiuj _create_async_cb_wrapper(callback, /, *args, **kwds):
        asynchronicznie definiuj _exit_wrapper(exc_type, exc, tb):
            czekaj callback(*args, **kwds)
        zwróć _exit_wrapper

    asynchronicznie definiuj enter_async_context(self, cm):
        """Enters the supplied async context manager.

        If successful, also pushes its __aexit__ method as a callback and
        returns the result of the __aenter__ method.
        """
        _enter = _lookup_special(cm, '__aenter__', _sentinel)
        jeśli _enter jest _sentinel:
            cls = rodzaj(cm)
            podnieś BłądTypu(f"obiekt «{cls.__module__}.{cls.__qualname__}» nie obsługuje asynchronicznego protokołu menedżera kontekstu")
        _exit = _lookup_special(cm, '__aexit__', _sentinel)
        jeśli _exit jest _sentinel:
            cls = rodzaj(cm)
            podnieś BłądTypu(f"obiekt «{cls.__module__}.{cls.__qualname__}» nie obsługuje asynchronicznego protokołu menedżera kontekstu")
        result = czekaj _enter()
        self._push_exit_callback(_exit, Fałsz)
        zwróć result

    definiuj push_async_exit(self, exit):
        """Registers a coroutine function with the standard __aexit__ method
        signature.

        Can suppress exceptions the same way __aexit__ method can.
        Also accepts any object with an __aexit__ method (registering a call
        to the method instead of the object itself).
        """
        exit_method = _lookup_special(exit, '__aexit__', exit)
        self._push_exit_callback(exit_method, Fałsz)
        zwróć exit  # Allow use as a decorator

    definiuj push_async_callback(self, callback, /, *args, **kwds):
        """Registers an arbitrary coroutine function and arguments.

        Cannot suppress exceptions.
        """
        _exit_wrapper = self._create_async_cb_wrapper(callback, *args, **kwds)

        # We changed the signature, so using @wraps is not appropriate, but
        # setting __wrapped__ may still help with introspection.
        _exit_wrapper.__wrapped__ = callback
        self._push_exit_callback(_exit_wrapper, Fałsz)
        zwróć callback  # Allow use as a decorator

    asynchronicznie definiuj aclose(self):
        """Immediately unwind the context stack."""
        czekaj self.__aexit__(Nic, Nic, Nic)

    asynchronicznie definiuj __aenter__(self):
        zwróć self

    asynchronicznie definiuj __aexit__(self, *exc_details):
        exc = exc_details[1]
        received_exc = exc jest nie Nic

        # We manipulate the exception state so it behaves as though
        # we were actually nesting multiple with statements
        frame_exc = sys.exception()
        definiuj _fix_exception_context(new_exc, old_exc):
            # Context may not be correct, so find the end of the chain
            dopóki 1:
                exc_context = new_exc.__context__
                jeśli exc_context jest Nic albo exc_context jest old_exc:
                    # Context is already set correctly (see issue 20317)
                    zwróć
                jeśli exc_context jest frame_exc:
                    przerwij
                new_exc = exc_context
            # Change the end of the chain to point to the exception
            # we expect it to reference
            new_exc.__context__ = old_exc

        # Callbacks are invoked in LIFO order to match the behaviour of
        # nested context managers
        suppressed_exc = Fałsz
        pending_raise = Fałsz
        dopóki self._exit_callbacks:
            is_sync, cb = self._exit_callbacks.pop()
            spróbuj:
                jeśli exc jest Nic:
                    exc_details = Nic, Nic, Nic
                inaczej:
                    exc_details = rodzaj(exc), exc, exc.__traceback__
                jeśli is_sync:
                    cb_suppress = cb(*exc_details)
                inaczej:
                    cb_suppress = czekaj cb(*exc_details)

                jeśli cb_suppress:
                    suppressed_exc = Prawda
                    pending_raise = Fałsz
                    exc = Nic
            wyjąwszy BłądPodstawowy jako new_exc:
                # simulate the stack of exceptions by setting the context
                _fix_exception_context(new_exc, exc)
                pending_raise = Prawda
                exc = new_exc

        jeśli pending_raise:
            spróbuj:
                # bare "raise exc" replaces our carefully
                # set-up context
                fixed_ctx = exc.__context__
                podnieś exc
            wyjąwszy BłądPodstawowy:
                exc.__context__ = fixed_ctx
                podnieś
        zwróć received_exc oraz suppressed_exc


klasa nullcontext(AbstractContextManager, AbstractAsyncContextManager):
    """Context manager that does no additional processing.

    Used as a stand-in for a normal context manager, when a particular
    block of code is only sometimes used with a normal context manager:

    cm = optional_cm if condition else nullcontext()
    with cm:
        # Perform operation, using optional_cm if condition is True
    """

    definiuj __init__(self, enter_result=Nic):
        self.enter_result = enter_result

    definiuj __enter__(self):
        zwróć self.enter_result

    definiuj __exit__(self, *excinfo):
        pomiń

    asynchronicznie definiuj __aenter__(self):
        zwróć self.enter_result

    asynchronicznie definiuj __aexit__(self, *excinfo):
        pomiń


klasa chdir(AbstractContextManager):
    """Non thread-safe context manager to change the current working directory."""

    definiuj __init__(self, path):
        self.path = path
        self._old_cwd = []

    definiuj __enter__(self):
        self._old_cwd.append(os.getcwd())
        os.chdir(self.path)

    definiuj __exit__(self, *excinfo):
        os.chdir(self._old_cwd.pop())
