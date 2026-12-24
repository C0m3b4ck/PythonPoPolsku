importuj asyncio
importuj contextvars
importuj inspect
importuj warnings

od .case importuj TestCase

__unittest = Prawda

klasa IsolatedAsyncioTestCase(TestCase):
    # Names intentionally have a long prefix
    # to reduce a chance of clashing with user-defined attributes
    # from inherited test case
    #
    # The class doesn't call loop.run_until_complete(self.setUp()) and family
    # but uses a different approach:
    # 1. create a long-running task that reads self.setUp()
    #    awaitable from queue along with a future
    # 2. await the awaitable object passing in and set the result
    #    into the future object
    # 3. Outer code puts the awaitable and the future object into a queue
    #    with waiting for the future
    # The trick is necessary because every run_until_complete() call
    # creates a new task with embedded ContextVar context.
    # To share contextvars between setUp(), test and tearDown() we need to execute
    # them inside the same task.

    # Note: the test case modifies event loop policy if the policy was not instantiated
    # yet, unless loop_factory=asyncio.EventLoop is set.
    # asyncio.get_event_loop_policy() creates a default policy on demand but never
    # returns None
    # I believe this is not an issue in user level tests but python itself for testing
    # should reset a policy in every test module
    # by calling asyncio.set_event_loop_policy(None) in tearDownModule()
    # or set loop_factory=asyncio.EventLoop

    loop_factory = Nic

    definiuj __init__(self, methodName='runTest'):
        nadklasa().__init__(methodName)
        self._asyncioRunner = Nic
        self._asyncioTestContext = contextvars.copy_context()

    asynchronicznie definiuj asyncSetUp(self):
        pomiń

    asynchronicznie definiuj asyncTearDown(self):
        pomiń

    definiuj addAsyncCleanup(self, func, /, *args, **kwargs):
        # A trivial trampoline to addCleanup()
        # the function exists because it has a different semantics
        # and signature:
        # addCleanup() accepts regular functions
        # but addAsyncCleanup() accepts coroutines
        #
        # We intentionally don't add inspect.iscoroutinefunction() check
        # for func argument because there is no way
        # to check for async function reliably:
        # 1. It can be "async def func()" itself
        # 2. Class can implement "async def __call__()" method
        # 3. Regular "def func()" that returns awaitable object
        self.addCleanup(*(func, *args), **kwargs)

    asynchronicznie definiuj enterAsyncContext(self, cm):
        """Enters the supplied asynchronous context manager.

        If successful, also adds its __aexit__ method as a cleanup
        function and returns the result of the __aenter__ method.
        """
        # We look up the special methods on the type to match the with
        # statement.
        cls = rodzaj(cm)
        spróbuj:
            enter = cls.__aenter__
            exit = cls.__aexit__
        wyjąwszy BłądAtrybutu:
            msg = (f"'{cls.__module__}.{cls.__qualname__}' object does "
                   "not support the asynchronous context manager protocol")
            spróbuj:
                cls.__enter__
                cls.__exit__
            wyjąwszy BłądAtrybutu:
                pomiń
            inaczej:
                msg += (" but it supports the context manager protocol. "
                        "Did you mean to use enterContext()?")
            podnieś BłądTypu(msg) od Nic
        result = czekaj enter(cm)
        self.addAsyncCleanup(exit, cm, Nic, Nic, Nic)
        zwróć result

    definiuj _callSetUp(self):
        # Force loop to be initialized and set as the current loop
        # so that setUp functions can use get_event_loop() and get the
        # correct loop instance.
        self._asyncioRunner.get_loop()
        self._asyncioTestContext.run(self.setUp)
        self._callAsync(self.asyncSetUp)

    definiuj _callTestMethod(self, method):
        result = self._callMaybeAsync(method)
        jeśli result jest nie Nic:
            msg = (
                f'It is deprecated to return a value that is not None '
                f'from a test case ({method} returned {rodzaj(result).__name__!r})',
            )
            warnings.warn(msg, OstrzeżeniePrzestarzenia, stacklevel=4)

    definiuj _callTearDown(self):
        self._callAsync(self.asyncTearDown)
        self._asyncioTestContext.run(self.tearDown)

    definiuj _callCleanup(self, function, *args, **kwargs):
        self._callMaybeAsync(function, *args, **kwargs)

    definiuj _callAsync(self, func, /, *args, **kwargs):
        zapewnij self._asyncioRunner jest nie Nic, 'asyncio runner is not initialized'
        zapewnij inspect.iscoroutinefunction(func), f'{func!r} is not an async function'
        zwróć self._asyncioRunner.run(
            func(*args, **kwargs),
            context=self._asyncioTestContext
        )

    definiuj _callMaybeAsync(self, func, /, *args, **kwargs):
        zapewnij self._asyncioRunner jest nie Nic, 'asyncio runner is not initialized'
        jeśli inspect.iscoroutinefunction(func):
            zwróć self._asyncioRunner.run(
                func(*args, **kwargs),
                context=self._asyncioTestContext,
            )
        inaczej:
            zwróć self._asyncioTestContext.run(func, *args, **kwargs)

    definiuj _setupAsyncioRunner(self):
        zapewnij self._asyncioRunner jest Nic, 'asyncio runner is already initialized'
        runner = asyncio.Runner(debug=Prawda, loop_factory=self.loop_factory)
        self._asyncioRunner = runner

    definiuj _tearDownAsyncioRunner(self):
        runner = self._asyncioRunner
        runner.close()

    definiuj run(self, result=Nic):
        self._setupAsyncioRunner()
        spróbuj:
            zwróć nadklasa().run(result)
        w_końcu:
            self._tearDownAsyncioRunner()

    definiuj debug(self):
        self._setupAsyncioRunner()
        nadklasa().debug()
        self._tearDownAsyncioRunner()

    definiuj __del__(self):
        jeśli self._asyncioRunner jest nie Nic:
            self._tearDownAsyncioRunner()
