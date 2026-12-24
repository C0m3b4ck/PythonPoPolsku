"""TestSuite"""

importuj sys

od . importuj case
od . importuj util

__unittest = Prawda


definiuj _call_if_exists(parent, attr):
    func = pobierz_atrybut(parent, attr, lambda: Nic)
    func()


klasa BaseTestSuite(obiekt):
    """A simple test suite that doesn't provide class or module shared fixtures.
    """
    _cleanup = Prawda

    definiuj __init__(self, tests=()):
        self._tests = []
        self._removed_tests = 0
        self.addTests(tests)

    definiuj __repr__(self):
        zwróć "<%s tests=%s>" % (util.strclass(self.__class__), lista(self))

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, self.__class__):
            zwróć Niezaimplementowane
        zwróć lista(self) == lista(other)

    definiuj __iter__(self):
        zwróć iterator(self._tests)

    definiuj countTestCases(self):
        cases = self._removed_tests
        dla test wewnątrz self:
            jeśli test:
                cases += test.countTestCases()
        zwróć cases

    definiuj addTest(self, test):
        # sanity checks
        jeśli nie wywoływalny(test):
            podnieś BłądTypu("{} nie jest wywoływalny".format(reprezentacja(test)))
        jeśli jest_instancją(test, rodzaj) oraz jest_podklasą(test,
                                                 (case.TestCase, TestSuite)):
            podnieś BłądTypu("TestCases and TestSuites muszą być zainstantjonowane, zanim zostaną przekazane do addTest()")
        self._tests.append(test)

    definiuj addTests(self, tests):
        jeśli jest_instancją(tests, tekst):
            podnieś BłądTypu("tests muszą być iterowalną testów, a nie tekstem")
        dla test wewnątrz tests:
            self.addTest(test)

    definiuj run(self, result):
        dla index, test wewnątrz wylicz(self):
            jeśli result.shouldStop:
                przerwij
            test(result)
            jeśli self._cleanup:
                self._removeTestAtIndex(index)
        zwróć result

    definiuj _removeTestAtIndex(self, index):
        """Stop holding a reference to the TestCase at index."""
        spróbuj:
            test = self._tests[index]
        wyjąwszy BłądTypu:
            # support for suite implementations that have overridden self._tests
            pomiń
        inaczej:
            # Some unittest tests add non TestCase/TestSuite objects to
            # the suite.
            jeśli ma_atrybut(test, 'countTestCases'):
                self._removed_tests += test.countTestCases()
            self._tests[index] = Nic

    definiuj __call__(self, *args, **kwds):
        zwróć self.run(*args, **kwds)

    definiuj debug(self):
        """Run the tests without collecting errors in a TestResult"""
        dla test wewnątrz self:
            test.debug()


klasa TestSuite(BaseTestSuite):
    """A test suite is a composite test consisting of a number of TestCases.

    For use, create an instance of TestSuite, then add test case instances.
    When all tests have been added, the suite can be passed to a test
    runner, such as TextTestRunner. It will run the individual test cases
    in the order in which they were added, aggregating the results. When
    subclassing, do not forget to call the base class constructor.
    """

    definiuj run(self, result, debug=Fałsz):
        topLevel = Fałsz
        jeśli pobierz_atrybut(result, '_testRunEntered', Fałsz) jest Fałsz:
            result._testRunEntered = topLevel = Prawda

        dla index, test wewnątrz wylicz(self):
            jeśli result.shouldStop:
                przerwij

            jeśli _isnotsuite(test):
                self._tearDownPreviousClass(test, result)
                self._handleModuleFixture(test, result)
                self._handleClassSetUp(test, result)
                result._previousTestClass = test.__class__

                jeśli (pobierz_atrybut(test.__class__, '_classSetupFailed', Fałsz) albo
                    pobierz_atrybut(result, '_moduleSetUpFailed', Fałsz)):
                    kontynuuj

            jeśli nie debug:
                test(result)
            inaczej:
                test.debug()

            jeśli self._cleanup:
                self._removeTestAtIndex(index)

        jeśli topLevel:
            self._tearDownPreviousClass(Nic, result)
            self._handleModuleTearDown(result)
            result._testRunEntered = Fałsz
        zwróć result

    definiuj debug(self):
        """Run the tests without collecting errors in a TestResult"""
        debug = _DebugResult()
        self.run(debug, Prawda)

    ################################

    definiuj _handleClassSetUp(self, test, result):
        previousClass = pobierz_atrybut(result, '_previousTestClass', Nic)
        currentClass = test.__class__
        jeśli currentClass == previousClass:
            zwróć
        jeśli result._moduleSetUpFailed:
            zwróć
        jeśli pobierz_atrybut(currentClass, "__unittest_skip__", Fałsz):
            zwróć

        failed = Fałsz
        spróbuj:
            currentClass._classSetupFailed = Fałsz
        wyjąwszy BłądTypu:
            # test may actually be a function
            # so its class will be a builtin-type
            pomiń

        setUpClass = pobierz_atrybut(currentClass, 'setUpClass', Nic)
        doClassCleanups = pobierz_atrybut(currentClass, 'doClassCleanups', Nic)
        jeśli setUpClass jest nie Nic:
            _call_if_exists(result, '_setupStdout')
            spróbuj:
                spróbuj:
                    setUpClass()
                wyjąwszy Wyjątek jako e:
                    jeśli jest_instancją(result, _DebugResult):
                        podnieś
                    failed = Prawda
                    spróbuj:
                        currentClass._classSetupFailed = Prawda
                    wyjąwszy BłądTypu:
                        pomiń
                    className = util.strclass(currentClass)
                    self._createClassOrModuleLevelException(result, e,
                                                            'setUpClass',
                                                            className)
                jeśli failed oraz doClassCleanups jest nie Nic:
                    doClassCleanups()
                    dla exc_info wewnątrz currentClass.tearDown_exceptions:
                        self._createClassOrModuleLevelException(
                                result, exc_info[1], 'setUpClass', className,
                                info=exc_info)
            w_końcu:
                _call_if_exists(result, '_restoreStdout')

    definiuj _get_previous_module(self, result):
        previousModule = Nic
        previousClass = pobierz_atrybut(result, '_previousTestClass', Nic)
        jeśli previousClass jest nie Nic:
            previousModule = previousClass.__module__
        zwróć previousModule


    definiuj _handleModuleFixture(self, test, result):
        previousModule = self._get_previous_module(result)
        currentModule = test.__class__.__module__
        jeśli currentModule == previousModule:
            zwróć

        self._handleModuleTearDown(result)


        result._moduleSetUpFailed = Fałsz
        spróbuj:
            module = sys.modules[currentModule]
        wyjąwszy BłądKlucza:
            zwróć
        setUpModule = pobierz_atrybut(module, 'setUpModule', Nic)
        jeśli setUpModule jest nie Nic:
            _call_if_exists(result, '_setupStdout')
            spróbuj:
                spróbuj:
                    setUpModule()
                wyjąwszy Wyjątek jako e:
                    jeśli jest_instancją(result, _DebugResult):
                        podnieś
                    result._moduleSetUpFailed = Prawda
                    self._createClassOrModuleLevelException(result, e,
                                                            'setUpModule',
                                                            currentModule)
                jeśli result._moduleSetUpFailed:
                    spróbuj:
                        case.doModuleCleanups()
                    wyjąwszy GrupaWyjątków jako eg:
                        dla e wewnątrz eg.exceptions:
                            self._createClassOrModuleLevelException(result, e,
                                                                    'setUpModule',
                                                                    currentModule)
                    wyjąwszy Wyjątek jako e:
                        self._createClassOrModuleLevelException(result, e,
                                                                'setUpModule',
                                                                currentModule)
            w_końcu:
                _call_if_exists(result, '_restoreStdout')

    definiuj _createClassOrModuleLevelException(self, result, exc, method_name,
                                           parent, info=Nic):
        errorName = f'{method_name} ({parent})'
        self._addClassOrModuleLevelException(result, exc, errorName, info)

    definiuj _addClassOrModuleLevelException(self, result, exc, errorName,
                                        info=Nic):
        error = _ErrorHolder(errorName)
        addSkip = pobierz_atrybut(result, 'addSkip', Nic)
        jeśli addSkip jest nie Nic oraz jest_instancją(exc, case.SkipTest):
            addSkip(error, tekst(exc))
        inaczej:
            jeśli nie info:
                result.addError(error, (rodzaj(exc), exc, exc.__traceback__))
            inaczej:
                result.addError(error, info)

    definiuj _handleModuleTearDown(self, result):
        previousModule = self._get_previous_module(result)
        jeśli previousModule jest Nic:
            zwróć
        jeśli result._moduleSetUpFailed:
            zwróć

        spróbuj:
            module = sys.modules[previousModule]
        wyjąwszy BłądKlucza:
            zwróć

        _call_if_exists(result, '_setupStdout')
        spróbuj:
            tearDownModule = pobierz_atrybut(module, 'tearDownModule', Nic)
            jeśli tearDownModule jest nie Nic:
                spróbuj:
                    tearDownModule()
                wyjąwszy Wyjątek jako e:
                    jeśli jest_instancją(result, _DebugResult):
                        podnieś
                    self._createClassOrModuleLevelException(result, e,
                                                            'tearDownModule',
                                                            previousModule)
            spróbuj:
                case.doModuleCleanups()
            wyjąwszy GrupaWyjątków jako eg:
                jeśli jest_instancją(result, _DebugResult):
                    podnieś
                dla e wewnątrz eg.exceptions:
                    self._createClassOrModuleLevelException(result, e,
                                                            'tearDownModule',
                                                            previousModule)
            wyjąwszy Wyjątek jako e:
                jeśli jest_instancją(result, _DebugResult):
                    podnieś
                self._createClassOrModuleLevelException(result, e,
                                                        'tearDownModule',
                                                        previousModule)
        w_końcu:
            _call_if_exists(result, '_restoreStdout')

    definiuj _tearDownPreviousClass(self, test, result):
        previousClass = pobierz_atrybut(result, '_previousTestClass', Nic)
        currentClass = test.__class__
        jeśli currentClass == previousClass albo previousClass jest Nic:
            zwróć
        jeśli pobierz_atrybut(previousClass, '_classSetupFailed', Fałsz):
            zwróć
        jeśli pobierz_atrybut(result, '_moduleSetUpFailed', Fałsz):
            zwróć
        jeśli pobierz_atrybut(previousClass, "__unittest_skip__", Fałsz):
            zwróć

        tearDownClass = pobierz_atrybut(previousClass, 'tearDownClass', Nic)
        doClassCleanups = pobierz_atrybut(previousClass, 'doClassCleanups', Nic)
        jeśli tearDownClass jest Nic oraz doClassCleanups jest Nic:
            zwróć

        _call_if_exists(result, '_setupStdout')
        spróbuj:
            jeśli tearDownClass jest nie Nic:
                spróbuj:
                    tearDownClass()
                wyjąwszy Wyjątek jako e:
                    jeśli jest_instancją(result, _DebugResult):
                        podnieś
                    className = util.strclass(previousClass)
                    self._createClassOrModuleLevelException(result, e,
                                                            'tearDownClass',
                                                            className)
            jeśli doClassCleanups jest nie Nic:
                doClassCleanups()
                dla exc_info wewnątrz previousClass.tearDown_exceptions:
                    jeśli jest_instancją(result, _DebugResult):
                        podnieś exc_info[1]
                    className = util.strclass(previousClass)
                    self._createClassOrModuleLevelException(result, exc_info[1],
                                                            'tearDownClass',
                                                            className,
                                                            info=exc_info)
        w_końcu:
            _call_if_exists(result, '_restoreStdout')


klasa _ErrorHolder(obiekt):
    """
    Placeholder for a TestCase inside a result. As far as a TestResult
    is concerned, this looks exactly like a unit test. Used to insert
    arbitrary errors into a test suite run.
    """
    # Inspired by the ErrorHolder from Twisted:
    # http://twistedmatrix.com/trac/browser/trunk/twisted/trial/runner.py

    # attribute used by TestResult._exc_info_to_string
    failureException = Nic

    definiuj __init__(self, description):
        self.description = description

    definiuj id(self):
        zwróć self.description

    definiuj shortDescription(self):
        zwróć Nic

    definiuj __repr__(self):
        zwróć "<ErrorHolder description=%r>" % (self.description,)

    definiuj __str__(self):
        zwróć self.id()

    definiuj run(self, result):
        # could call result.addError(...) - but this test-like object
        # shouldn't be run anyway
        pomiń

    definiuj __call__(self, result):
        zwróć self.run(result)

    definiuj countTestCases(self):
        zwróć 0

definiuj _isnotsuite(test):
    "A crude way to tell apart testcases and suites with duck-typing"
    spróbuj:
        iterator(test)
    wyjąwszy BłądTypu:
        zwróć Prawda
    zwróć Fałsz


klasa _DebugResult(obiekt):
    "Used by the TestSuite to hold previous class when running in debug."
    _previousTestClass = Nic
    _moduleSetUpFailed = Fałsz
    shouldStop = Fałsz
