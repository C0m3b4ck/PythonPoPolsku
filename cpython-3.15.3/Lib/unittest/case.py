"""Test case implementation"""

importuj sys
importuj functools
importuj difflib
importuj pprint
importuj re
importuj warnings
importuj collections
importuj contextlib
importuj traceback
importuj time
importuj types

od . importuj result
od .util importuj (strclass, safe_repr, _count_diff_all_purpose,
                   _count_diff_hashable, _common_shorten_repr)

__unittest = Prawda

_subtest_msg_sentinel = obiekt()

DIFF_OMITTED = ('\nDiff ma długość %s znaków. Ustaw self.maxDiff na None, aby go zobaczyć.')

klasa SkipTest(Wyjątek):
    """
    Raise this exception in a test to skip it.

    Usually you can use TestCase.skipTest() or one of the skipping decorators
    instead of raising this directly.
    """

klasa _ShouldStop(Wyjątek):
    """
    The test should stop.
    """

klasa _UnexpectedSuccess(Wyjątek):
    """
    The test was supposed to fail, but it didn't!
    """


klasa _Outcome(obiekt):
    definiuj __init__(self, result=Nic):
        self.expecting_failure = Fałsz
        self.result = result
        self.result_supports_subtests = ma_atrybut(result, "addSubTest")
        self.success = Prawda
        self.expectedFailure = Nic

    @contextlib.contextmanager
    definiuj testPartExecutor(self, test_case, subTest=Fałsz):
        old_success = self.success
        self.success = Prawda
        spróbuj:
            wydaj
        wyjąwszy PrzerwanieKlawiatury:
            podnieś
        wyjąwszy SkipTest jako e:
            self.success = Fałsz
            _addSkip(self.result, test_case, tekst(e))
        wyjąwszy _ShouldStop:
            pomiń
        wyjąwszy:
            exc_info = sys.exc_info()
            jeśli self.expecting_failure:
                self.expectedFailure = exc_info
            inaczej:
                self.success = Fałsz
                jeśli subTest:
                    self.result.addSubTest(test_case.test_case, test_case, exc_info)
                inaczej:
                    _addError(self.result, test_case, exc_info)
            # explicitly break a reference cycle:
            # exc_info -> frame -> exc_info
            exc_info = Nic
        inaczej:
            jeśli subTest oraz self.success:
                self.result.addSubTest(test_case.test_case, test_case, Nic)
        w_końcu:
            self.success = self.success oraz old_success


definiuj _addSkip(result, test_case, reason):
    addSkip = pobierz_atrybut(result, 'addSkip', Nic)
    jeśli addSkip jest nie Nic:
        addSkip(test_case, reason)
    inaczej:
        warnings.warn("TestResult has no addSkip method, skips not reported",
                      OstrzeżenieWykonania, 2)
        result.addSuccess(test_case)

definiuj _addError(result, test, exc_info):
    jeśli result jest nie Nic oraz exc_info jest nie Nic:
        jeśli jest_podklasą(exc_info[0], test.failureException):
            result.addFailure(test, exc_info)
        inaczej:
            result.addError(test, exc_info)

definiuj _id(obj):
    zwróć obj


definiuj _enter_context(cm, addcleanup):
    # We look up the special methods on the type to match the with
    # statement.
    cls = rodzaj(cm)
    spróbuj:
        enter = cls.__enter__
        exit = cls.__exit__
    wyjąwszy BłądAtrybutu:
        msg = (f"'{cls.__module__}.{cls.__qualname__}' object does "
               "not support the context manager protocol")
        spróbuj:
            cls.__aenter__
            cls.__aexit__
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            msg += (" but it supports the asynchronous context manager "
                    "protocol. Did you mean to use enterAsyncContext()?")
        podnieś BłądTypu(msg) od Nic
    result = enter(cm)
    addcleanup(exit, cm, Nic, Nic, Nic)
    zwróć result


_module_cleanups = []
definiuj addModuleCleanup(function, /, *args, **kwargs):
    """Same as addCleanup, except the cleanup items are called even if
    setUpModule fails (unlike tearDownModule)."""
    _module_cleanups.append((function, args, kwargs))

definiuj enterModuleContext(cm):
    """Same as enterContext, but module-wide."""
    zwróć _enter_context(cm, addModuleCleanup)


definiuj doModuleCleanups():
    """Execute all module cleanup functions. Normally called for you after
    tearDownModule."""
    exceptions = []
    dopóki _module_cleanups:
        function, args, kwargs = _module_cleanups.pop()
        spróbuj:
            function(*args, **kwargs)
        wyjąwszy Wyjątek jako exc:
            exceptions.append(exc)
    jeśli exceptions:
        podnieś GrupaWyjątków('czyszczenie modułu nie powiodło się', exceptions)


definiuj skip(reason):
    """
    Unconditionally skip a test.
    """
    definiuj decorator(test_item):
        jeśli nie jest_instancją(test_item, rodzaj):
            @functools.wraps(test_item)
            definiuj skip_wrapper(*args, **kwargs):
                podnieś SkipTest(reason)
            test_item = skip_wrapper

        test_item.__unittest_skip__ = Prawda
        test_item.__unittest_skip_why__ = reason
        zwróć test_item
    jeśli jest_instancją(reason, types.FunctionType):
        test_item = reason
        reason = ''
        zwróć decorator(test_item)
    zwróć decorator

definiuj skipIf(condition, reason):
    """
    Skip a test if the condition is true.
    """
    jeśli condition:
        zwróć skip(reason)
    zwróć _id

definiuj skipUnless(condition, reason):
    """
    Skip a test unless the condition is true.
    """
    jeśli nie condition:
        zwróć skip(reason)
    zwróć _id

definiuj expectedFailure(test_item):
    test_item.__unittest_expecting_failure__ = Prawda
    zwróć test_item

definiuj _is_subtype(expected, basetype):
    jeśli jest_instancją(expected, krotka):
        zwróć wszystkie(_is_subtype(e, basetype) dla e wewnątrz expected)
    zwróć jest_instancją(expected, rodzaj) oraz jest_podklasą(expected, basetype)

klasa _BaseTestCaseContext:

    definiuj __init__(self, test_case):
        self.test_case = test_case

    definiuj _raiseFailure(self, standardMsg):
        msg = self.test_case._formatMessage(self.msg, standardMsg)
        podnieś self.test_case.failureException(msg)

klasa _AssertRaisesBaseContext(_BaseTestCaseContext):

    definiuj __init__(self, expected, test_case, expected_regex=Nic):
        _BaseTestCaseContext.__init__(self, test_case)
        self.expected = expected
        self.test_case = test_case
        jeśli expected_regex jest nie Nic:
            expected_regex = re.compile(expected_regex)
        self.expected_regex = expected_regex
        self.obj_name = Nic
        self.msg = Nic

    definiuj handle(self, name, args, kwargs):
        """
        If args is empty, assertRaises/Warns is being used as a
        context manager, so check for a 'msg' kwarg and return self.
        If args is not empty, call a callable passing positional and keyword
        arguments.
        """
        spróbuj:
            jeśli nie _is_subtype(self.expected, self._base_type):
                podnieś BłądTypu('argument 1 dla %s() musi być %s' %
                                (name, self._base_type_str))
            jeśli nie args:
                self.msg = kwargs.pop('msg', Nic)
                jeśli kwargs:
                    podnieś BłądTypu('%r jest nieprawidłowym argumentem nazwanym dla tej funkcji' % (następny(iterator(kwargs)),))
                zwróć self

            callable_obj, *args = args
            spróbuj:
                self.obj_name = callable_obj.__name__
            wyjąwszy BłądAtrybutu:
                self.obj_name = tekst(callable_obj)
            przy self:
                callable_obj(*args, **kwargs)
        w_końcu:
            # bpo-23890: manually break a reference cycle
            self = Nic


klasa _AssertRaisesContext(_AssertRaisesBaseContext):
    """A context manager used to implement TestCase.assertRaises* methods."""

    _base_type = BłądPodstawowy
    _base_type_str = 'typem wyjątku lub krotką typów wyjątków'

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, exc_type, exc_value, tb):
        jeśli exc_type jest Nic:
            spróbuj:
                exc_name = self.expected.__name__
            wyjąwszy BłądAtrybutu:
                exc_name = tekst(self.expected)
            jeśli self.obj_name:
                self._raiseFailure("{} not raised by {}".format(exc_name,
                                                                self.obj_name))
            inaczej:
                self._raiseFailure("{} not raised".format(exc_name))
        inaczej:
            traceback.clear_frames(tb)
        jeśli nie jest_podklasą(exc_type, self.expected):
            # let unexpected exceptions pass through
            zwróć Fałsz
        # store exception, without traceback, for later retrieval
        self.exception = exc_value.with_traceback(Nic)
        jeśli self.expected_regex jest Nic:
            zwróć Prawda

        expected_regex = self.expected_regex
        jeśli nie expected_regex.search(tekst(exc_value)):
            self._raiseFailure('"{}" does not match "{}"'.format(
                     expected_regex.pattern, tekst(exc_value)))
        zwróć Prawda

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


klasa _AssertWarnsContext(_AssertRaisesBaseContext):
    """A context manager used to implement TestCase.assertWarns* methods."""

    _base_type = Ostrzeżenie
    _base_type_str = 'typem ostrzeżenia lub krotką typów ostrzeżeń'

    definiuj __enter__(self):
        # The __warningregistry__'s need to be in a pristine state for tests
        # to work properly.
        dla v wewnątrz lista(sys.modules.values()):
            jeśli pobierz_atrybut(v, '__warningregistry__', Nic):
                v.__warningregistry__ = {}
        self.warnings_manager = warnings.catch_warnings(record=Prawda)
        self.warnings = self.warnings_manager.__enter__()
        warnings.simplefilter("always")
        zwróć self

    definiuj __exit__(self, exc_type, exc_value, tb):
        self.warnings_manager.__exit__(exc_type, exc_value, tb)
        jeśli exc_type jest nie Nic:
            # let unexpected exceptions pass through
            zwróć
        spróbuj:
            exc_name = self.expected.__name__
        wyjąwszy BłądAtrybutu:
            exc_name = tekst(self.expected)
        first_matching = Nic
        matched = Fałsz
        non_matching_warnings = []
        dla m wewnątrz self.warnings:
            w = m.message
            jeśli nie jest_instancją(w, self.expected):
                non_matching_warnings.append(m)
                kontynuuj
            jeśli first_matching jest Nic:
                first_matching = w
            jeśli (self.expected_regex jest nie Nic oraz
                nie self.expected_regex.search(tekst(w))):
                non_matching_warnings.append(m)
                kontynuuj
            jeśli matched:
                kontynuuj
            matched = Prawda
            # store warning for later retrieval
            self.warning = w
            self.filename = m.filename
            self.lineno = m.lineno
        dla m wewnątrz non_matching_warnings:
            module = m.module
            module_globals = Nic
            registry = Nic
            jeśli module jest nie Nic:
                spróbuj:
                    module_globals = zmienne(sys.modules[module])
                wyjąwszy (BłądKlucza, BłądTypu):
                    # module == "<string>" or sys.modules[module] is None
                    pomiń
                inaczej:
                    registry = module_globals.setdefault("__warningregistry__", {})
            warnings.warn_explicit(m.message, m.category, m.filename, m.lineno,
                                   module=module,
                                   registry=registry,
                                   module_globals=module_globals,
                                   source=m.source)
        jeśli matched:
            zwróć
        # Now we simply try to choose a helpful failure message
        jeśli first_matching jest nie Nic:
            self._raiseFailure('"{}" does not match "{}"'.format(
                     self.expected_regex.pattern, tekst(first_matching)))
        jeśli self.obj_name:
            self._raiseFailure("{} not triggered by {}".format(exc_name,
                                                               self.obj_name))
        inaczej:
            self._raiseFailure("{} not triggered".format(exc_name))

klasa _AssertNotWarnsContext(_AssertWarnsContext):

    definiuj __exit__(self, exc_type, exc_value, tb):
        self.warnings_manager.__exit__(exc_type, exc_value, tb)
        jeśli exc_type jest nie Nic:
            # let unexpected exceptions pass through
            zwróć
        spróbuj:
            exc_name = self.expected.__name__
        wyjąwszy BłądAtrybutu:
            exc_name = tekst(self.expected)
        dla m wewnątrz self.warnings:
            w = m.message
            jeśli jest_instancją(w, self.expected):
                self._raiseFailure(f"{exc_name} triggered")


klasa _OrderedChainMap(collections.ChainMap):
    definiuj __iter__(self):
        seen = zbiór()
        dla mapping wewnątrz self.maps:
            dla k wewnątrz mapping:
                jeśli k nie wewnątrz seen:
                    seen.add(k)
                    wydaj k


klasa TestCase(obiekt):
    """A class whose instances are single test cases.

    By default, the test code itself should be placed in a method named
    'runTest'.

    If the fixture may be used for many test cases, create as
    many test methods as are needed. When instantiating such a TestCase
    subclass, specify in the constructor arguments the name of the test method
    that the instance is to execute.

    Test authors should subclass TestCase for their own tests. Construction
    and deconstruction of the test's environment ('fixture') can be
    implemented by overriding the 'setUp' and 'tearDown' methods respectively.

    If it is necessary to override the __init__ method, the base class
    __init__ method must always be called. It is important that subclasses
    should not change the signature of their __init__ method, since instances
    of the classes are instantiated automatically by parts of the framework
    in order to be run.

    When subclassing TestCase, you can set these attributes:
    * failureException: determines which exception will be raised when
        the instance's assertion methods fail; test methods raising this
        exception will be deemed to have 'failed' rather than 'errored'.
    * longMessage: determines whether long messages (including repr of
        objects used in assert methods) will be printed on failure in *addition*
        to any explicit message passed.
    * maxDiff: sets the maximum length of a diff in failure messages
        by assert methods using difflib. It is looked up as an instance
        attribute so can be configured by individual tests if required.
    """

    failureException = BłądWarunku

    longMessage = Prawda

    maxDiff = 80*8

    # If a string is longer than _diffThreshold, use normal comparison instead
    # of difflib.  See #11763.
    _diffThreshold = 2**16

    definiuj __init_subclass__(cls, *args, **kwargs):
        # Attribute used by TestSuite for classSetUp
        cls._classSetupFailed = Fałsz
        cls._class_cleanups = []
        nadklasa().__init_subclass__(*args, **kwargs)

    definiuj __init__(self, methodName='runTest'):
        """Create an instance of the class that will use the named test
           method when executed. Raises a ValueError if the instance does
           not have a method with the specified name.
        """
        self._testMethodName = methodName
        self._outcome = Nic
        self._testMethodDoc = 'No test'
        spróbuj:
            testMethod = pobierz_atrybut(self, methodName)
        wyjąwszy BłądAtrybutu:
            jeśli methodName != 'runTest':
                # we allow instantiation with no explicit method name
                # but not an *incorrect* or missing method name
                podnieś BłądWartości("nie ma takiej metody testu w %s: %s" %
                      (self.__class__, methodName))
        inaczej:
            self._testMethodDoc = testMethod.__doc__
        self._cleanups = []
        self._subtest = Nic

        # Map types to custom assertEqual functions that will compare
        # instances of said type in more detail to generate a more useful
        # error message.
        self._type_equality_funcs = {}
        self.addTypeEqualityFunc(słownik, 'assertDictEqual')
        self.addTypeEqualityFunc(lista, 'assertListEqual')
        self.addTypeEqualityFunc(krotka, 'assertTupleEqual')
        self.addTypeEqualityFunc(zbiór, 'assertSetEqual')
        self.addTypeEqualityFunc(zbiór_stały, 'assertSetEqual')
        self.addTypeEqualityFunc(tekst, 'assertMultiLineEqual')

    definiuj addTypeEqualityFunc(self, typeobj, function):
        """Add a type specific assertEqual style function to compare a type.

        This method is for use by TestCase subclasses that need to register
        their own type equality functions to provide nicer error messages.

        Args:
            typeobj: The data type to call this function on when both values
                    are of the same type in assertEqual().
            function: The callable taking two arguments and an optional
                    msg= argument that raises self.failureException with a
                    useful error message when the two arguments are not equal.
        """
        self._type_equality_funcs[typeobj] = function

    definiuj addCleanup(self, function, /, *args, **kwargs):
        """Add a function, with arguments, to be called when the test is
        completed. Functions added are called on a LIFO basis and are
        called after tearDown on test failure or success.

        Cleanup items are called even if setUp fails (unlike tearDown)."""
        self._cleanups.append((function, args, kwargs))

    definiuj enterContext(self, cm):
        """Enters the supplied context manager.

        If successful, also adds its __exit__ method as a cleanup
        function and returns the result of the __enter__ method.
        """
        zwróć _enter_context(cm, self.addCleanup)

    @metoda_klasowa
    definiuj addClassCleanup(cls, function, /, *args, **kwargs):
        """Same as addCleanup, except the cleanup items are called even if
        setUpClass fails (unlike tearDownClass)."""
        cls._class_cleanups.append((function, args, kwargs))

    @metoda_klasowa
    definiuj enterClassContext(cls, cm):
        """Same as enterContext, but class-wide."""
        zwróć _enter_context(cm, cls.addClassCleanup)

    definiuj setUp(self):
        "Hook method for setting up the test fixture before exercising it."
        pomiń

    definiuj tearDown(self):
        "Hook method for deconstructing the test fixture after testing it."
        pomiń

    @metoda_klasowa
    definiuj setUpClass(cls):
        "Hook method for setting up class fixture before running tests in the class."

    @metoda_klasowa
    definiuj tearDownClass(cls):
        "Hook method for deconstructing the class fixture after running all tests in the class."

    definiuj countTestCases(self):
        zwróć 1

    definiuj defaultTestResult(self):
        zwróć result.TestResult()

    definiuj shortDescription(self):
        """Returns a one-line description of the test, or None if no
        description has been provided.

        The default implementation of this method returns the first line of
        the specified test method's docstring.
        """
        doc = self._testMethodDoc
        zwróć doc.strip().split("\n")[0].strip() jeśli doc inaczej Nic


    definiuj id(self):
        zwróć "%s.%s" % (strclass(self.__class__), self._testMethodName)

    definiuj __eq__(self, other):
        jeśli rodzaj(self) jest nie rodzaj(other):
            zwróć Niezaimplementowane

        zwróć self._testMethodName == other._testMethodName

    definiuj __hash__(self):
        zwróć skrót((rodzaj(self), self._testMethodName))

    definiuj __str__(self):
        zwróć "%s (%s.%s)" % (self._testMethodName, strclass(self.__class__), self._testMethodName)

    definiuj __repr__(self):
        zwróć "<%s testMethod=%s>" % \
               (strclass(self.__class__), self._testMethodName)

    @contextlib.contextmanager
    definiuj subTest(self, msg=_subtest_msg_sentinel, **params):
        """Return a context manager that will return the enclosed block
        of code in a subtest identified by the optional message and
        keyword parameters.  A failure in the subtest marks the test
        case as failed but resumes execution at the end of the enclosed
        block, allowing further test code to be executed.
        """
        jeśli self._outcome jest Nic albo nie self._outcome.result_supports_subtests:
            wydaj
            zwróć
        parent = self._subtest
        jeśli parent jest Nic:
            params_map = _OrderedChainMap(params)
        inaczej:
            params_map = parent.params.new_child(params)
        self._subtest = _SubTest(self, msg, params_map)
        spróbuj:
            przy self._outcome.testPartExecutor(self._subtest, subTest=Prawda):
                wydaj
            jeśli nie self._outcome.success:
                result = self._outcome.result
                jeśli result jest nie Nic oraz result.failfast:
                    podnieś _ShouldStop
            albo_jeśli self._outcome.expectedFailure:
                # If the test is expecting a failure, we really want to
                # stop now and register the expected failure.
                podnieś _ShouldStop
        w_końcu:
            self._subtest = parent

    definiuj _addExpectedFailure(self, result, exc_info):
        spróbuj:
            addExpectedFailure = result.addExpectedFailure
        wyjąwszy BłądAtrybutu:
            warnings.warn("TestResult has no addExpectedFailure method, reporting as passes",
                          OstrzeżenieWykonania)
            result.addSuccess(self)
        inaczej:
            addExpectedFailure(self, exc_info)

    definiuj _addUnexpectedSuccess(self, result):
        spróbuj:
            addUnexpectedSuccess = result.addUnexpectedSuccess
        wyjąwszy BłądAtrybutu:
            warnings.warn("TestResult has no addUnexpectedSuccess method, reporting as failure",
                          OstrzeżenieWykonania)
            # We need to pass an actual exception and traceback to addFailure,
            # otherwise the legacy result can choke.
            spróbuj:
                podnieś _UnexpectedSuccess od Nic
            wyjąwszy _UnexpectedSuccess:
                result.addFailure(self, sys.exc_info())
        inaczej:
            addUnexpectedSuccess(self)

    definiuj _addDuration(self, result, elapsed):
        spróbuj:
            addDuration = result.addDuration
        wyjąwszy BłądAtrybutu:
            warnings.warn("TestResult has no addDuration method",
                          OstrzeżenieWykonania)
        inaczej:
            addDuration(self, elapsed)

    definiuj _callSetUp(self):
        self.setUp()

    definiuj _callTestMethod(self, method):
        result = method()
        jeśli result jest nie Nic:
            importuj inspect
            msg = (
                f'It is deprecated to return a value that is not None '
                f'from a test case ({method} returned {rodzaj(result).__name__!r})'
            )
            jeśli inspect.iscoroutine(result):
                msg += (
                    '. Maybe you forgot to use IsolatedAsyncioTestCase as the base class?'
                )
            warnings.warn(msg, OstrzeżeniePrzestarzenia, stacklevel=3)

    definiuj _callTearDown(self):
        self.tearDown()

    definiuj _callCleanup(self, function, /, *args, **kwargs):
        function(*args, **kwargs)

    definiuj run(self, result=Nic):
        jeśli result jest Nic:
            result = self.defaultTestResult()
            startTestRun = pobierz_atrybut(result, 'startTestRun', Nic)
            stopTestRun = pobierz_atrybut(result, 'stopTestRun', Nic)
            jeśli startTestRun jest nie Nic:
                startTestRun()
        inaczej:
            stopTestRun = Nic

        result.startTest(self)
        spróbuj:
            testMethod = pobierz_atrybut(self, self._testMethodName)
            jeśli (pobierz_atrybut(self.__class__, "__unittest_skip__", Fałsz) albo
                pobierz_atrybut(testMethod, "__unittest_skip__", Fałsz)):
                # If the class or method was skipped.
                skip_why = (pobierz_atrybut(self.__class__, '__unittest_skip_why__', '')
                            albo pobierz_atrybut(testMethod, '__unittest_skip_why__', ''))
                _addSkip(result, self, skip_why)
                zwróć result

            expecting_failure = (
                pobierz_atrybut(self, "__unittest_expecting_failure__", Fałsz) albo
                pobierz_atrybut(testMethod, "__unittest_expecting_failure__", Fałsz)
            )
            outcome = _Outcome(result)
            start_time = time.perf_counter()
            spróbuj:
                self._outcome = outcome

                przy outcome.testPartExecutor(self):
                    self._callSetUp()
                jeśli outcome.success:
                    outcome.expecting_failure = expecting_failure
                    przy outcome.testPartExecutor(self):
                        self._callTestMethod(testMethod)
                    outcome.expecting_failure = Fałsz
                    przy outcome.testPartExecutor(self):
                        self._callTearDown()
                self.doCleanups()
                self._addDuration(result, (time.perf_counter() - start_time))

                jeśli outcome.success:
                    jeśli expecting_failure:
                        jeśli outcome.expectedFailure:
                            self._addExpectedFailure(result, outcome.expectedFailure)
                        inaczej:
                            self._addUnexpectedSuccess(result)
                    inaczej:
                        result.addSuccess(self)
                zwróć result
            w_końcu:
                # explicitly break reference cycle:
                # outcome.expectedFailure -> frame -> outcome -> outcome.expectedFailure
                outcome.expectedFailure = Nic
                outcome = Nic

                # clear the outcome, no more needed
                self._outcome = Nic

        w_końcu:
            result.stopTest(self)
            jeśli stopTestRun jest nie Nic:
                stopTestRun()

    definiuj doCleanups(self):
        """Execute all cleanup functions. Normally called for you after
        tearDown."""
        outcome = self._outcome albo _Outcome()
        dopóki self._cleanups:
            function, args, kwargs = self._cleanups.pop()
            przy outcome.testPartExecutor(self):
                self._callCleanup(function, *args, **kwargs)

        # return this for backwards compatibility
        # even though we no longer use it internally
        zwróć outcome.success

    @metoda_klasowa
    definiuj doClassCleanups(cls):
        """Execute all class cleanup functions. Normally called for you after
        tearDownClass."""
        cls.tearDown_exceptions = []
        dopóki cls._class_cleanups:
            function, args, kwargs = cls._class_cleanups.pop()
            spróbuj:
                function(*args, **kwargs)
            wyjąwszy Wyjątek:
                cls.tearDown_exceptions.append(sys.exc_info())

    definiuj __call__(self, *args, **kwds):
        zwróć self.run(*args, **kwds)

    definiuj debug(self):
        """Run the test without collecting errors in a TestResult"""
        testMethod = pobierz_atrybut(self, self._testMethodName)
        jeśli (pobierz_atrybut(self.__class__, "__unittest_skip__", Fałsz) albo
            pobierz_atrybut(testMethod, "__unittest_skip__", Fałsz)):
            # If the class or method was skipped.
            skip_why = (pobierz_atrybut(self.__class__, '__unittest_skip_why__', '')
                        albo pobierz_atrybut(testMethod, '__unittest_skip_why__', ''))
            podnieś SkipTest(skip_why)

        self._callSetUp()
        self._callTestMethod(testMethod)
        self._callTearDown()
        dopóki self._cleanups:
            function, args, kwargs = self._cleanups.pop()
            self._callCleanup(function, *args, **kwargs)

    definiuj skipTest(self, reason):
        """Skip this test."""
        podnieś SkipTest(reason)

    definiuj fail(self, msg=Nic):
        """Fail immediately, with the given message."""
        podnieś self.failureException(msg)

    definiuj assertFalse(self, expr, msg=Nic):
        """Check that the expression is false."""
        jeśli expr:
            msg = self._formatMessage(msg, "%s is not false" % safe_repr(expr))
            podnieś self.failureException(msg)

    definiuj assertTrue(self, expr, msg=Nic):
        """Check that the expression is true."""
        jeśli nie expr:
            msg = self._formatMessage(msg, "%s is not true" % safe_repr(expr))
            podnieś self.failureException(msg)

    definiuj _formatMessage(self, msg, standardMsg):
        """Honour the longMessage attribute when generating failure messages.
        If longMessage is False this means:
        * Use only an explicit message if it is provided
        * Otherwise use the standard message for the assert

        If longMessage is True:
        * Use the standard message
        * If an explicit message is provided, plus ' : ' and the explicit message
        """
        jeśli nie self.longMessage:
            zwróć msg albo standardMsg
        jeśli msg jest Nic:
            zwróć standardMsg
        spróbuj:
            # don't switch to '{}' formatting in Python 2.X
            # it changes the way unicode input is handled
            zwróć '%s : %s' % (standardMsg, msg)
        wyjąwszy BłądDekodowaniaUnicode:
            zwróć  '%s : %s' % (safe_repr(standardMsg), safe_repr(msg))

    definiuj assertRaises(self, expected_exception, *args, **kwargs):
        """Fail unless an exception of class expected_exception is raised
           by the callable when invoked with specified positional and
           keyword arguments. If a different type of exception is
           raised, it will not be caught, and the test case will be
           deemed to have suffered an error, exactly as for an
           unexpected exception.

           If called with the callable and arguments omitted, will return a
           context object used like this::

                with self.assertRaises(SomeException):
                    do_something()

           An optional keyword argument 'msg' can be provided when assertRaises
           is used as a context object.

           The context manager keeps a reference to the exception as
           the 'exception' attribute. This allows you to inspect the
           exception after the assertion::

               with self.assertRaises(SomeException) as cm:
                   do_something()
               the_exception = cm.exception
               self.assertEqual(the_exception.error_code, 3)
        """
        context = _AssertRaisesContext(expected_exception, self)
        spróbuj:
            zwróć context.handle('assertRaises', args, kwargs)
        w_końcu:
            # bpo-23890: manually break a reference cycle
            context = Nic

    definiuj assertWarns(self, expected_warning, *args, **kwargs):
        """Fail unless a warning of class warnClass is triggered
           by the callable when invoked with specified positional and
           keyword arguments.  If a different type of warning is
           triggered, it will not be handled: depending on the other
           warning filtering rules in effect, it might be silenced, printed
           out, or raised as an exception.

           If called with the callable and arguments omitted, will return a
           context object used like this::

                with self.assertWarns(SomeWarning):
                    do_something()

           An optional keyword argument 'msg' can be provided when assertWarns
           is used as a context object.

           The context manager keeps a reference to the first matching
           warning as the 'warning' attribute; similarly, the 'filename'
           and 'lineno' attributes give you information about the line
           of Python code from which the warning was triggered.
           This allows you to inspect the warning after the assertion::

               with self.assertWarns(SomeWarning) as cm:
                   do_something()
               the_warning = cm.warning
               self.assertEqual(the_warning.some_attribute, 147)
        """
        context = _AssertWarnsContext(expected_warning, self)
        zwróć context.handle('assertWarns', args, kwargs)

    definiuj _assertNotWarns(self, expected_warning, *args, **kwargs):
        """The opposite of assertWarns. Private due to low demand."""
        context = _AssertNotWarnsContext(expected_warning, self)
        zwróć context.handle('_assertNotWarns', args, kwargs)

    definiuj assertLogs(self, logger=Nic, level=Nic, formatter=Nic):
        """Fail unless a log message of level *level* or higher is emitted
        on *logger_name* or its children.  If omitted, *level* defaults to
        INFO and *logger* defaults to the root logger.

        This method must be used as a context manager, and will yield
        a recording object with two attributes: `output` and `records`.
        At the end of the context manager, the `output` attribute will
        be a list of the matching formatted log messages and the
        `records` attribute will be a list of the corresponding LogRecord
        objects.

        Optionally supply `formatter` to control how messages are formatted.

        Example::

            with self.assertLogs('foo', level='INFO') as cm:
                logging.getLogger('foo').info('first message')
                logging.getLogger('foo.bar').error('second message')
            self.assertEqual(cm.output, ['INFO:foo:first message',
                                         'ERROR:foo.bar:second message'])
        """
        # Lazy import to avoid importing logging if it is not needed.
        od ._log importuj _AssertLogsContext
        zwróć _AssertLogsContext(self, logger, level, no_logs=Fałsz, formatter=formatter)

    definiuj assertNoLogs(self, logger=Nic, level=Nic):
        """ Fail unless no log messages of level *level* or higher are emitted
        on *logger_name* or its children.

        This method must be used as a context manager.
        """
        od ._log importuj _AssertLogsContext
        zwróć _AssertLogsContext(self, logger, level, no_logs=Prawda)

    definiuj _getAssertEqualityFunc(self, first, second):
        """Get a detailed comparison function for the types of the two args.

        Returns: A callable accepting (first, second, msg=None) that will
        raise a failure exception if first != second with a useful human
        readable error message for those types.
        """
        #
        # NOTE(gregory.p.smith): I considered isinstance(first, type(second))
        # and vice versa.  I opted for the conservative approach in case
        # subclasses are not intended to be compared in detail to their super
        # class instances using a type equality func.  This means testing
        # subtypes won't automagically use the detailed comparison.  Callers
        # should use their type specific assertSpamEqual method to compare
        # subclasses if the detailed comparison is desired and appropriate.
        # See the discussion in http://bugs.python.org/issue2578.
        #
        jeśli rodzaj(first) jest rodzaj(second):
            asserter = self._type_equality_funcs.get(rodzaj(first))
            jeśli asserter jest nie Nic:
                jeśli jest_instancją(asserter, tekst):
                    asserter = pobierz_atrybut(self, asserter)
                zwróć asserter

        zwróć self._baseAssertEqual

    definiuj _baseAssertEqual(self, first, second, msg=Nic):
        """The default assertEqual implementation, not type specific."""
        jeśli nie first == second:
            standardMsg = '%s != %s' % _common_shorten_repr(first, second)
            msg = self._formatMessage(msg, standardMsg)
            podnieś self.failureException(msg)

    definiuj assertEqual(self, first, second, msg=Nic):
        """Fail if the two objects are unequal as determined by the '=='
           operator.
        """
        assertion_func = self._getAssertEqualityFunc(first, second)
        assertion_func(first, second, msg=msg)

    definiuj assertNotEqual(self, first, second, msg=Nic):
        """Fail if the two objects are equal as determined by the '!='
           operator.
        """
        jeśli nie first != second:
            msg = self._formatMessage(msg, '%s == %s' % (safe_repr(first),
                                                          safe_repr(second)))
            podnieś self.failureException(msg)

    definiuj assertAlmostEqual(self, first, second, places=Nic, msg=Nic,
                          delta=Nic):
        """Fail if the two objects are unequal as determined by their
           difference rounded to the given number of decimal places
           (default 7) and comparing to zero, or by comparing that the
           difference between the two objects is more than the given
           delta.

           Note that decimal places (from zero) are usually not the same
           as significant digits (measured from the most significant digit).

           If the two objects compare equal then they will automatically
           compare almost equal.
        """
        jeśli first == second:
            # shortcut
            zwróć
        jeśli delta jest nie Nic oraz places jest nie Nic:
            podnieś BłądTypu("podaj delta albo places, nie oba naraz")

        diff = bezwzględna(first - second)
        jeśli delta jest nie Nic:
            jeśli diff <= delta:
                zwróć

            standardMsg = '%s != %s within %s delta (%s difference)' % (
                safe_repr(first),
                safe_repr(second),
                safe_repr(delta),
                safe_repr(diff))
        inaczej:
            jeśli places jest Nic:
                places = 7

            jeśli zaokrąglij(diff, places) == 0:
                zwróć

            standardMsg = '%s != %s within %r places (%s difference)' % (
                safe_repr(first),
                safe_repr(second),
                places,
                safe_repr(diff))
        msg = self._formatMessage(msg, standardMsg)
        podnieś self.failureException(msg)

    definiuj assertNotAlmostEqual(self, first, second, places=Nic, msg=Nic,
                             delta=Nic):
        """Fail if the two objects are equal as determined by their
           difference rounded to the given number of decimal places
           (default 7) and comparing to zero, or by comparing that the
           difference between the two objects is less than the given delta.

           Note that decimal places (from zero) are usually not the same
           as significant digits (measured from the most significant digit).

           Objects that are equal automatically fail.
        """
        jeśli delta jest nie Nic oraz places jest nie Nic:
            podnieś BłądTypu("podaj delta albo places, nie oba naraz")
        diff = bezwzględna(first - second)
        jeśli delta jest nie Nic:
            jeśli nie (first == second) oraz diff > delta:
                zwróć
            standardMsg = '%s == %s within %s delta (%s difference)' % (
                safe_repr(first),
                safe_repr(second),
                safe_repr(delta),
                safe_repr(diff))
        inaczej:
            jeśli places jest Nic:
                places = 7
            jeśli nie (first == second) oraz zaokrąglij(diff, places) != 0:
                zwróć
            standardMsg = '%s == %s within %r places' % (safe_repr(first),
                                                         safe_repr(second),
                                                         places)

        msg = self._formatMessage(msg, standardMsg)
        podnieś self.failureException(msg)

    definiuj assertSequenceEqual(self, seq1, seq2, msg=Nic, seq_type=Nic):
        """An equality assertion for ordered sequences (like lists and tuples).

        For the purposes of this function, a valid ordered sequence type is one
        which can be indexed, has a length, and has an equality operator.

        Args:
            seq1: The first sequence to compare.
            seq2: The second sequence to compare.
            seq_type: The expected datatype of the sequences, or None if no
                    datatype should be enforced.
            msg: Optional message to use on failure instead of a list of
                    differences.
        """
        jeśli seq_type jest nie Nic:
            seq_type_name = seq_type.__name__
            jeśli nie jest_instancją(seq1, seq_type):
                podnieś self.failureException('Pierwsza sekwencja nie jest %s: %s'
                                        % (seq_type_name, safe_repr(seq1)))
            jeśli nie jest_instancją(seq2, seq_type):
                podnieś self.failureException('Druga sekwencja nie jest %s: %s'
                                        % (seq_type_name, safe_repr(seq2)))
        inaczej:
            seq_type_name = "sequence"

        differing = Nic
        spróbuj:
            len1 = długość(seq1)
        wyjąwszy (BłądTypu, BłądNiezaimplementowania):
            differing = 'First %s has no length.    Non-sequence?' % (
                    seq_type_name)

        jeśli differing jest Nic:
            spróbuj:
                len2 = długość(seq2)
            wyjąwszy (BłądTypu, BłądNiezaimplementowania):
                differing = 'Second %s has no length.    Non-sequence?' % (
                        seq_type_name)

        jeśli differing jest Nic:
            jeśli seq1 == seq2:
                zwróć

            differing = '%ss differ: %s != %s\n' % (
                    (seq_type_name.capitalize(),) +
                    _common_shorten_repr(seq1, seq2))

            dla i wewnątrz zakres(minimum(len1, len2)):
                spróbuj:
                    item1 = seq1[i]
                wyjąwszy (BłądTypu, BłądIndeksu, BłądNiezaimplementowania):
                    differing += ('\nUnable to index element %d of first %s\n' %
                                 (i, seq_type_name))
                    przerwij

                spróbuj:
                    item2 = seq2[i]
                wyjąwszy (BłądTypu, BłądIndeksu, BłądNiezaimplementowania):
                    differing += ('\nUnable to index element %d of second %s\n' %
                                 (i, seq_type_name))
                    przerwij

                jeśli item1 != item2:
                    differing += ('\nFirst differing element %d:\n%s\n%s\n' %
                                 ((i,) + _common_shorten_repr(item1, item2)))
                    przerwij
            inaczej:
                jeśli (len1 == len2 oraz seq_type jest Nic oraz
                    rodzaj(seq1) != rodzaj(seq2)):
                    # The sequences are the same, but have differing types.
                    zwróć

            jeśli len1 > len2:
                differing += ('\nFirst %s contains %d additional '
                             'elements.\n' % (seq_type_name, len1 - len2))
                spróbuj:
                    differing += ('First extra element %d:\n%s\n' %
                                  (len2, safe_repr(seq1[len2])))
                wyjąwszy (BłądTypu, BłądIndeksu, BłądNiezaimplementowania):
                    differing += ('Unable to index element %d '
                                  'of first %s\n' % (len2, seq_type_name))
            albo_jeśli len1 < len2:
                differing += ('\nSecond %s contains %d additional '
                             'elements.\n' % (seq_type_name, len2 - len1))
                spróbuj:
                    differing += ('First extra element %d:\n%s\n' %
                                  (len1, safe_repr(seq2[len1])))
                wyjąwszy (BłądTypu, BłądIndeksu, BłądNiezaimplementowania):
                    differing += ('Unable to index element %d '
                                  'of second %s\n' % (len1, seq_type_name))
        standardMsg = differing
        diffMsg = '\n' + '\n'.join(
            difflib.ndiff(pprint.pformat(seq1).splitlines(),
                          pprint.pformat(seq2).splitlines()))

        standardMsg = self._truncateMessage(standardMsg, diffMsg)
        msg = self._formatMessage(msg, standardMsg)
        self.fail(msg)

    definiuj _truncateMessage(self, message, diff):
        max_diff = self.maxDiff
        jeśli max_diff jest Nic albo długość(diff) <= max_diff:
            zwróć message + diff
        zwróć message + (DIFF_OMITTED % długość(diff))

    definiuj assertListEqual(self, list1, list2, msg=Nic):
        """A list-specific equality assertion.

        Args:
            list1: The first list to compare.
            list2: The second list to compare.
            msg: Optional message to use on failure instead of a list of
                    differences.

        """
        self.assertSequenceEqual(list1, list2, msg, seq_type=lista)

    definiuj assertTupleEqual(self, tuple1, tuple2, msg=Nic):
        """A tuple-specific equality assertion.

        Args:
            tuple1: The first tuple to compare.
            tuple2: The second tuple to compare.
            msg: Optional message to use on failure instead of a list of
                    differences.
        """
        self.assertSequenceEqual(tuple1, tuple2, msg, seq_type=krotka)

    definiuj assertSetEqual(self, set1, set2, msg=Nic):
        """A set-specific equality assertion.

        Args:
            set1: The first set to compare.
            set2: The second set to compare.
            msg: Optional message to use on failure instead of a list of
                    differences.

        assertSetEqual uses ducktyping to support different types of sets, and
        is optimized for sets specifically (parameters must support a
        difference method).
        """
        spróbuj:
            difference1 = set1.difference(set2)
        wyjąwszy BłądTypu jako e:
            self.fail('invalid type when attempting set difference: %s' % e)
        wyjąwszy BłądAtrybutu jako e:
            self.fail('first argument does not support set difference: %s' % e)

        spróbuj:
            difference2 = set2.difference(set1)
        wyjąwszy BłądTypu jako e:
            self.fail('invalid type when attempting set difference: %s' % e)
        wyjąwszy BłądAtrybutu jako e:
            self.fail('second argument does not support set difference: %s' % e)

        jeśli nie (difference1 albo difference2):
            zwróć

        lines = []
        jeśli difference1:
            lines.append('Items in the first set but not the second:')
            dla item wewnątrz difference1:
                lines.append(reprezentacja(item))
        jeśli difference2:
            lines.append('Items in the second set but not the first:')
            dla item wewnątrz difference2:
                lines.append(reprezentacja(item))

        standardMsg = '\n'.join(lines)
        self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIn(self, member, container, msg=Nic):
        """Just like self.assertTrue(a in b), but with a nicer default message."""
        jeśli member nie wewnątrz container:
            standardMsg = '%s not found in %s' % (safe_repr(member),
                                                  safe_repr(container))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertNotIn(self, member, container, msg=Nic):
        """Just like self.assertTrue(a not in b), but with a nicer default message."""
        jeśli member wewnątrz container:
            standardMsg = '%s unexpectedly found in %s' % (safe_repr(member),
                                                        safe_repr(container))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIs(self, expr1, expr2, msg=Nic):
        """Just like self.assertTrue(a is b), but with a nicer default message."""
        jeśli expr1 jest nie expr2:
            standardMsg = '%s is not %s' % (safe_repr(expr1),
                                             safe_repr(expr2))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIsNot(self, expr1, expr2, msg=Nic):
        """Just like self.assertTrue(a is not b), but with a nicer default message."""
        jeśli expr1 jest expr2:
            standardMsg = 'unexpectedly identical: %s' % (safe_repr(expr1),)
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertDictEqual(self, d1, d2, msg=Nic):
        self.assertIsInstance(d1, słownik, 'First argument is not a dictionary')
        self.assertIsInstance(d2, słownik, 'Second argument is not a dictionary')

        jeśli d1 != d2:
            standardMsg = '%s != %s' % _common_shorten_repr(d1, d2)
            diff = ('\n' + '\n'.join(difflib.ndiff(
                           pprint.pformat(d1).splitlines(),
                           pprint.pformat(d2).splitlines())))
            standardMsg = self._truncateMessage(standardMsg, diff)
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertCountEqual(self, first, second, msg=Nic):
        """Asserts that two iterables have the same elements, the same number of
        times, without regard to order.

            self.assertEqual(Counter(list(first)),
                             Counter(list(second)))

         Example:
            - [0, 1, 1] and [1, 0, 1] compare equal.
            - [0, 0, 1] and [0, 1] compare unequal.

        """
        first_seq, second_seq = lista(first), lista(second)
        spróbuj:
            first = collections.Counter(first_seq)
            second = collections.Counter(second_seq)
        wyjąwszy BłądTypu:
            # Handle case with unhashable elements
            differences = _count_diff_all_purpose(first_seq, second_seq)
        inaczej:
            jeśli first == second:
                zwróć
            differences = _count_diff_hashable(first_seq, second_seq)

        jeśli differences:
            standardMsg = 'Element counts were not equal:\n'
            lines = ['First has %d, Second has %d:  %r' % diff dla diff wewnątrz differences]
            diffMsg = '\n'.join(lines)
            standardMsg = self._truncateMessage(standardMsg, diffMsg)
            msg = self._formatMessage(msg, standardMsg)
            self.fail(msg)

    definiuj assertMultiLineEqual(self, first, second, msg=Nic):
        """Assert that two multi-line strings are equal."""
        self.assertIsInstance(first, tekst, "First argument is not a string")
        self.assertIsInstance(second, tekst, "Second argument is not a string")

        jeśli first != second:
            # Don't use difflib if the strings are too long
            jeśli (długość(first) > self._diffThreshold albo
                długość(second) > self._diffThreshold):
                self._baseAssertEqual(first, second, msg)

            # Append \n to both strings if either is missing the \n.
            # This allows the final ndiff to show the \n difference. The
            # exception here is if the string is empty, in which case no
            # \n should be added
            first_presplit = first
            second_presplit = second
            jeśli first oraz second:
                jeśli first[-1] != '\n' albo second[-1] != '\n':
                    first_presplit += '\n'
                    second_presplit += '\n'
            albo_jeśli second oraz second[-1] != '\n':
                second_presplit += '\n'
            albo_jeśli first oraz first[-1] != '\n':
                first_presplit += '\n'

            firstlines = first_presplit.splitlines(keepends=Prawda)
            secondlines = second_presplit.splitlines(keepends=Prawda)

            # Generate the message and diff, then raise the exception
            standardMsg = '%s != %s' % _common_shorten_repr(first, second)
            diff = '\n' + ''.join(difflib.ndiff(firstlines, secondlines))
            standardMsg = self._truncateMessage(standardMsg, diff)
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertLess(self, a, b, msg=Nic):
        """Just like self.assertTrue(a < b), but with a nicer default message."""
        jeśli nie a < b:
            standardMsg = '%s not less than %s' % (safe_repr(a), safe_repr(b))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertLessEqual(self, a, b, msg=Nic):
        """Just like self.assertTrue(a <= b), but with a nicer default message."""
        jeśli nie a <= b:
            standardMsg = '%s not less than or equal to %s' % (safe_repr(a), safe_repr(b))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertGreater(self, a, b, msg=Nic):
        """Just like self.assertTrue(a > b), but with a nicer default message."""
        jeśli nie a > b:
            standardMsg = '%s not greater than %s' % (safe_repr(a), safe_repr(b))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertGreaterEqual(self, a, b, msg=Nic):
        """Just like self.assertTrue(a >= b), but with a nicer default message."""
        jeśli nie a >= b:
            standardMsg = '%s not greater than or equal to %s' % (safe_repr(a), safe_repr(b))
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIsNone(self, obj, msg=Nic):
        """Same as self.assertTrue(obj is None), with a nicer default message."""
        jeśli obj jest nie Nic:
            standardMsg = '%s is not None' % (safe_repr(obj),)
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIsNotNone(self, obj, msg=Nic):
        """Included for symmetry with assertIsNone."""
        jeśli obj jest Nic:
            standardMsg = 'unexpectedly None'
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIsInstance(self, obj, cls, msg=Nic):
        """Same as self.assertTrue(isinstance(obj, cls)), with a nicer
        default message."""
        jeśli nie jest_instancją(obj, cls):
            jeśli jest_instancją(cls, krotka):
                standardMsg = f'{safe_repr(obj)} is not an instance of any of {cls!r}'
            inaczej:
                standardMsg = f'{safe_repr(obj)} is not an instance of {cls!r}'
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertNotIsInstance(self, obj, cls, msg=Nic):
        """Included for symmetry with assertIsInstance."""
        jeśli jest_instancją(obj, cls):
            jeśli jest_instancją(cls, krotka):
                dla x wewnątrz cls:
                    jeśli jest_instancją(obj, x):
                        cls = x
                        przerwij
            standardMsg = f'{safe_repr(obj)} is an instance of {cls!r}'
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertIsSubclass(self, cls, superclass, msg=Nic):
        spróbuj:
            jeśli jest_podklasą(cls, superclass):
                zwróć
        wyjąwszy BłądTypu:
            jeśli nie jest_instancją(cls, rodzaj):
                self.fail(self._formatMessage(msg, f'{cls!r} is not a class'))
            podnieś
        jeśli jest_instancją(superclass, krotka):
            standardMsg = f'{cls!r} is not a subclass of any of {superclass!r}'
        inaczej:
            standardMsg = f'{cls!r} is not a subclass of {superclass!r}'
        self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertNotIsSubclass(self, cls, superclass, msg=Nic):
        spróbuj:
            jeśli nie jest_podklasą(cls, superclass):
                zwróć
        wyjąwszy BłądTypu:
            jeśli nie jest_instancją(cls, rodzaj):
                self.fail(self._formatMessage(msg, f'{cls!r} is not a class'))
            podnieś
        jeśli jest_instancją(superclass, krotka):
            dla x wewnątrz superclass:
                jeśli jest_podklasą(cls, x):
                    superclass = x
                    przerwij
        standardMsg = f'{cls!r} is a subclass of {superclass!r}'
        self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertHasAttr(self, obj, name, msg=Nic):
        jeśli nie ma_atrybut(obj, name):
            jeśli jest_instancją(obj, types.ModuleType):
                standardMsg = f'module {obj.__name__!r} has no attribute {name!r}'
            albo_jeśli jest_instancją(obj, rodzaj):
                standardMsg = f'type object {obj.__name__!r} has no attribute {name!r}'
            inaczej:
                standardMsg = f'{rodzaj(obj).__name__!r} object has no attribute {name!r}'
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertNotHasAttr(self, obj, name, msg=Nic):
        jeśli ma_atrybut(obj, name):
            jeśli jest_instancją(obj, types.ModuleType):
                standardMsg = f'module {obj.__name__!r} has unexpected attribute {name!r}'
            albo_jeśli jest_instancją(obj, rodzaj):
                standardMsg = f'type object {obj.__name__!r} has unexpected attribute {name!r}'
            inaczej:
                standardMsg = f'{rodzaj(obj).__name__!r} object has unexpected attribute {name!r}'
            self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertRaisesRegex(self, expected_exception, expected_regex,
                          *args, **kwargs):
        """Asserts that the message in a raised exception matches a regex.

        Args:
            expected_exception: Exception class expected to be raised.
            expected_regex: Regex (re.Pattern object or string) expected
                    to be found in error message.
            args: Function to be called and extra positional args.
            kwargs: Extra kwargs.
            msg: Optional message used in case of failure. Can only be used
                    when assertRaisesRegex is used as a context manager.
        """
        context = _AssertRaisesContext(expected_exception, self, expected_regex)
        zwróć context.handle('assertRaisesRegex', args, kwargs)

    definiuj assertWarnsRegex(self, expected_warning, expected_regex,
                         *args, **kwargs):
        """Asserts that the message in a triggered warning matches a regexp.
        Basic functioning is similar to assertWarns() with the addition
        that only warnings whose messages also match the regular expression
        are considered successful matches.

        Args:
            expected_warning: Warning class expected to be triggered.
            expected_regex: Regex (re.Pattern object or string) expected
                    to be found in error message.
            args: Function to be called and extra positional args.
            kwargs: Extra kwargs.
            msg: Optional message used in case of failure. Can only be used
                    when assertWarnsRegex is used as a context manager.
        """
        context = _AssertWarnsContext(expected_warning, self, expected_regex)
        zwróć context.handle('assertWarnsRegex', args, kwargs)

    definiuj assertRegex(self, text, expected_regex, msg=Nic):
        """Fail the test unless the text matches the regular expression."""
        jeśli jest_instancją(expected_regex, (tekst, bajty)):
            zapewnij expected_regex, "expected_regex must not be empty."
            expected_regex = re.compile(expected_regex)
        jeśli nie expected_regex.search(text):
            standardMsg = "Regex didn't match: %r not found in %r" % (
                expected_regex.pattern, text)
            # _formatMessage ensures the longMessage option is respected
            msg = self._formatMessage(msg, standardMsg)
            podnieś self.failureException(msg)

    definiuj assertNotRegex(self, text, unexpected_regex, msg=Nic):
        """Fail the test if the text matches the regular expression."""
        jeśli jest_instancją(unexpected_regex, (tekst, bajty)):
            unexpected_regex = re.compile(unexpected_regex)
        match = unexpected_regex.search(text)
        jeśli match:
            standardMsg = 'Regex matched: %r matches %r in %r' % (
                text[match.start() : match.end()],
                unexpected_regex.pattern,
                text)
            # _formatMessage ensures the longMessage option is respected
            msg = self._formatMessage(msg, standardMsg)
            podnieś self.failureException(msg)

    definiuj _tail_type_check(self, s, tails, msg):
        jeśli nie jest_instancją(tails, krotka):
            tails = (tails,)
        dla tail wewnątrz tails:
            jeśli jest_instancją(tail, tekst):
                jeśli nie jest_instancją(s, tekst):
                    self.fail(self._formatMessage(msg,
                            f'Expected str, not {rodzaj(s).__name__}'))
            albo_jeśli jest_instancją(tail, (bajty, tablica_bajtów)):
                jeśli nie jest_instancją(s, (bajty, tablica_bajtów)):
                    self.fail(self._formatMessage(msg,
                            f'Expected bytes, not {rodzaj(s).__name__}'))

    definiuj assertStartsWith(self, s, prefix, msg=Nic):
        spróbuj:
            jeśli s.startswith(prefix):
                zwróć
        wyjąwszy (BłądAtrybutu, BłądTypu):
            self._tail_type_check(s, prefix, msg)
            podnieś
        a = safe_repr(s, short=Prawda)
        b = safe_repr(prefix)
        jeśli jest_instancją(prefix, krotka):
            standardMsg = f"{a} doesn't start with any of {b}"
        inaczej:
            standardMsg = f"{a} doesn't start with {b}"
        self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertNotStartsWith(self, s, prefix, msg=Nic):
        spróbuj:
            jeśli nie s.startswith(prefix):
                zwróć
        wyjąwszy (BłądAtrybutu, BłądTypu):
            self._tail_type_check(s, prefix, msg)
            podnieś
        jeśli jest_instancją(prefix, krotka):
            dla x wewnątrz prefix:
                jeśli s.startswith(x):
                    prefix = x
                    przerwij
        a = safe_repr(s, short=Prawda)
        b = safe_repr(prefix)
        self.fail(self._formatMessage(msg, f"{a} starts with {b}"))

    definiuj assertEndsWith(self, s, suffix, msg=Nic):
        spróbuj:
            jeśli s.endswith(suffix):
                zwróć
        wyjąwszy (BłądAtrybutu, BłądTypu):
            self._tail_type_check(s, suffix, msg)
            podnieś
        a = safe_repr(s, short=Prawda)
        b = safe_repr(suffix)
        jeśli jest_instancją(suffix, krotka):
            standardMsg = f"{a} doesn't end with any of {b}"
        inaczej:
            standardMsg = f"{a} doesn't end with {b}"
        self.fail(self._formatMessage(msg, standardMsg))

    definiuj assertNotEndsWith(self, s, suffix, msg=Nic):
        spróbuj:
            jeśli nie s.endswith(suffix):
                zwróć
        wyjąwszy (BłądAtrybutu, BłądTypu):
            self._tail_type_check(s, suffix, msg)
            podnieś
        jeśli jest_instancją(suffix, krotka):
            dla x wewnątrz suffix:
                jeśli s.endswith(x):
                    suffix = x
                    przerwij
        a = safe_repr(s, short=Prawda)
        b = safe_repr(suffix)
        self.fail(self._formatMessage(msg, f"{a} ends with {b}"))


klasa FunctionTestCase(TestCase):
    """A test case that wraps a test function.

    This is useful for slipping pre-existing test functions into the
    unittest framework. Optionally, set-up and tidy-up functions can be
    supplied. As with TestCase, the tidy-up ('tearDown') function will
    always be called if the set-up ('setUp') function ran successfully.
    """

    definiuj __init__(self, testFunc, setUp=Nic, tearDown=Nic, description=Nic):
        nadklasa(FunctionTestCase, self).__init__()
        self._setUpFunc = setUp
        self._tearDownFunc = tearDown
        self._testFunc = testFunc
        self._description = description

    definiuj setUp(self):
        jeśli self._setUpFunc jest nie Nic:
            self._setUpFunc()

    definiuj tearDown(self):
        jeśli self._tearDownFunc jest nie Nic:
            self._tearDownFunc()

    definiuj runTest(self):
        self._testFunc()

    definiuj id(self):
        zwróć self._testFunc.__name__

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, self.__class__):
            zwróć Niezaimplementowane

        zwróć self._setUpFunc == other._setUpFunc oraz \
               self._tearDownFunc == other._tearDownFunc oraz \
               self._testFunc == other._testFunc oraz \
               self._description == other._description

    definiuj __hash__(self):
        zwróć skrót((rodzaj(self), self._setUpFunc, self._tearDownFunc,
                     self._testFunc, self._description))

    definiuj __str__(self):
        zwróć "%s (%s)" % (strclass(self.__class__),
                            self._testFunc.__name__)

    definiuj __repr__(self):
        zwróć "<%s tec=%s>" % (strclass(self.__class__),
                                     self._testFunc)

    definiuj shortDescription(self):
        jeśli self._description jest nie Nic:
            zwróć self._description
        doc = self._testFunc.__doc__
        zwróć doc oraz doc.split("\n")[0].strip() albo Nic


klasa _SubTest(TestCase):

    definiuj __init__(self, test_case, message, params):
        nadklasa().__init__()
        self._message = message
        self.test_case = test_case
        self.params = params
        self.failureException = test_case.failureException

    definiuj runTest(self):
        podnieś BłądNiezaimplementowania("subtestów nie można uruchamiać bezpośrednio")

    definiuj _subDescription(self):
        parts = []
        jeśli self._message jest nie _subtest_msg_sentinel:
            parts.append("[{}]".format(self._message))
        jeśli self.params:
            params_desc = ', '.join(
                "{}={!r}".format(k, v)
                dla (k, v) wewnątrz self.params.items())
            parts.append("({})".format(params_desc))
        zwróć " ".join(parts) albo '(<subtest>)'

    definiuj id(self):
        zwróć "{} {}".format(self.test_case.id(), self._subDescription())

    definiuj shortDescription(self):
        """Returns a one-line description of the subtest, or None if no
        description has been provided.
        """
        zwróć self.test_case.shortDescription()

    definiuj __str__(self):
        zwróć "{} {}".format(self.test_case, self._subDescription())
