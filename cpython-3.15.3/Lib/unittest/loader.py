"""Loading unittests."""

importuj inspect
importuj os
importuj re
importuj sys
importuj traceback
importuj types
importuj functools

od fnmatch importuj fnmatch, fnmatchcase

od . importuj case, suite, util

__unittest = Prawda

# what about .pyc (etc)
# we would need to avoid loading the same tests multiple times
# from '.py', *and* '.pyc'
VALID_MODULE_NAME = re.compile(r'[_a-z]\w*\.py$', re.IGNORECASE)


klasa _FailedTest(case.TestCase):
    _testMethodName = Nic

    definiuj __init__(self, method_name, exception):
        self._exception = exception
        nadklasa(_FailedTest, self).__init__(method_name)

    definiuj __getattr__(self, name):
        jeśli name != self._testMethodName:
            zwróć nadklasa(_FailedTest, self).__getattr__(name)
        definiuj testFailure():
            podnieś self._exception
        zwróć testFailure


definiuj _make_failed_import_test(name, suiteClass):
    message = 'Failed to import test module: %s\n%s' % (
        name, traceback.format_exc())
    zwróć _make_failed_test(name, BłądImportu(message), suiteClass, message)

definiuj _make_failed_load_tests(name, exception, suiteClass):
    message = 'Failed to call load_tests:\n%s' % (traceback.format_exc(),)
    zwróć _make_failed_test(
        name, exception, suiteClass, message)

definiuj _make_failed_test(methodname, exception, suiteClass, message):
    test = _FailedTest(methodname, exception)
    zwróć suiteClass((test,)), message

definiuj _make_skipped_test(methodname, exception, suiteClass):
    @case.skip(tekst(exception))
    definiuj testSkipped(self):
        pomiń
    attrs = {methodname: testSkipped}
    TestClass = rodzaj("ModuleSkipped", (case.TestCase,), attrs)
    zwróć suiteClass((TestClass(methodname),))

definiuj _splitext(path):
    zwróć os.path.splitext(path)[0]


klasa TestLoader(obiekt):
    """
    This class is responsible for loading tests according to various criteria
    and returning them wrapped in a TestSuite
    """
    testMethodPrefix = 'test'
    sortTestMethodsUsing = metoda_statyczna(util.three_way_cmp)
    testNamePatterns = Nic
    suiteClass = suite.TestSuite
    _top_level_dir = Nic

    definiuj __init__(self):
        nadklasa(TestLoader, self).__init__()
        self.errors = []
        # Tracks packages which we have called into via load_tests, to
        # avoid infinite re-entrancy.
        self._loading_packages = zbiór()

    definiuj loadTestsFromTestCase(self, testCaseClass):
        """Return a suite of all test cases contained in testCaseClass"""
        jeśli jest_podklasą(testCaseClass, suite.TestSuite):
            podnieś BłądTypu("TestCases nie powinny być dziedziczone po TestSuite. Może chodziło o dziedziczenie po TestCase?")
        jeśli (testCaseClass wewnątrz (case.TestCase, case.FunctionTestCase) albo
            inspect.isabstract(testCaseClass)):
            # We don't load any tests from base types that should not be loaded,
            # and abstract base classes that can't be instantiated
            testCaseNames = []
        inaczej:
            testCaseNames = self.getTestCaseNames(testCaseClass)
            jeśli nie testCaseNames oraz ma_atrybut(testCaseClass, 'runTest'):
                testCaseNames = ['runTest']
        loaded_suite = self.suiteClass(przekształć(testCaseClass, testCaseNames))
        zwróć loaded_suite

    definiuj loadTestsFromModule(self, module, *, pattern=Nic):
        """Return a suite of all test cases contained in the given module"""
        tests = []
        dla name wewnątrz spis_atrybutów(module):
            obj = pobierz_atrybut(module, name)
            jeśli (
                jest_instancją(obj, rodzaj)
                oraz jest_podklasą(obj, case.TestCase)
                oraz obj nie wewnątrz (case.TestCase, case.FunctionTestCase)
                oraz nie inspect.isabstract(obj)
            ):
                tests.append(self.loadTestsFromTestCase(obj))

        load_tests = pobierz_atrybut(module, 'load_tests', Nic)
        tests = self.suiteClass(tests)
        jeśli load_tests jest nie Nic:
            spróbuj:
                zwróć load_tests(self, tests, pattern)
            wyjąwszy Wyjątek jako e:
                error_case, error_message = _make_failed_load_tests(
                    module.__name__, e, self.suiteClass)
                self.errors.append(error_message)
                zwróć error_case
        zwróć tests

    definiuj loadTestsFromName(self, name, module=Nic):
        """Return a suite of all test cases given a string specifier.

        The name may resolve either to a module, a test case class, a
        test method within a test case class, or a callable object which
        returns a TestCase or TestSuite instance.

        The method optionally resolves the names relative to a given module.
        """
        parts = name.split('.')
        error_case, error_message = Nic, Nic
        jeśli module jest Nic:
            parts_copy = parts[:]
            dopóki parts_copy:
                spróbuj:
                    module_name = '.'.join(parts_copy)
                    module = __import__(module_name)
                    przerwij
                wyjąwszy BłądImportu:
                    next_attribute = parts_copy.pop()
                    # Last error so we can give it to the user if needed.
                    error_case, error_message = _make_failed_import_test(
                        next_attribute, self.suiteClass)
                    jeśli nie parts_copy:
                        # Even the top level import failed: report that error.
                        self.errors.append(error_message)
                        zwróć error_case
            parts = parts[1:]
        obj = module
        dla part wewnątrz parts:
            spróbuj:
                parent, obj = obj, pobierz_atrybut(obj, part)
            wyjąwszy BłądAtrybutu jako e:
                # We can't traverse some part of the name.
                jeśli (pobierz_atrybut(obj, '__path__', Nic) jest nie Nic
                    oraz error_case jest nie Nic):
                    # This is a package (no __path__ per importlib docs), and we
                    # encountered an error importing something. We cannot tell
                    # the difference between package.WrongNameTestClass and
                    # package.wrong_module_name so we just report the
                    # ImportError - it is more informative.
                    self.errors.append(error_message)
                    zwróć error_case
                inaczej:
                    # Otherwise, we signal that an AttributeError has occurred.
                    error_case, error_message = _make_failed_test(
                        part, e, self.suiteClass,
                        'Failed to access attribute:\n%s' % (
                            traceback.format_exc(),))
                    self.errors.append(error_message)
                    zwróć error_case

        jeśli jest_instancją(obj, types.ModuleType):
            zwróć self.loadTestsFromModule(obj)
        albo_jeśli (
            jest_instancją(obj, rodzaj)
            oraz jest_podklasą(obj, case.TestCase)
            oraz obj nie wewnątrz (case.TestCase, case.FunctionTestCase)
        ):
            zwróć self.loadTestsFromTestCase(obj)
        albo_jeśli (jest_instancją(obj, types.FunctionType) oraz
              jest_instancją(parent, rodzaj) oraz
              jest_podklasą(parent, case.TestCase)):
            jeśli inspect.isabstract(parent):
                podnieś BłądTypu(
                    "Nie można utworzyć instancji abstrakcyjnego przypadku testu %s" % parent.__name__)
            name = parts[-1]
            inst = parent(name)
            # static methods follow a different path
            jeśli nie jest_instancją(pobierz_atrybut(inst, name), types.FunctionType):
                zwróć self.suiteClass([inst])
        albo_jeśli jest_instancją(obj, suite.TestSuite):
            zwróć obj
        jeśli wywoływalny(obj):
            test = obj()
            jeśli jest_instancją(test, suite.TestSuite):
                zwróć test
            albo_jeśli jest_instancją(test, case.TestCase):
                zwróć self.suiteClass([test])
            inaczej:
                podnieś BłądTypu("wywołanie %s zwróciło %s, nie test" %
                                (obj, test))
        inaczej:
            podnieś BłądTypu("nie wiem, jak utworzyć test z: %s" % obj)

    definiuj loadTestsFromNames(self, names, module=Nic):
        """Return a suite of all test cases found using the given sequence
        of string specifiers. See 'loadTestsFromName()'.
        """
        suites = [self.loadTestsFromName(name, module) dla name wewnątrz names]
        zwróć self.suiteClass(suites)

    definiuj getTestCaseNames(self, testCaseClass):
        """Return a sorted sequence of method names found within testCaseClass
        """
        definiuj shouldIncludeMethod(attrname):
            jeśli nie attrname.startswith(self.testMethodPrefix):
                zwróć Fałsz
            testFunc = pobierz_atrybut(testCaseClass, attrname)
            jeśli nie wywoływalny(testFunc):
                zwróć Fałsz
            fullName = f'%s.%s.%s' % (
                testCaseClass.__module__, testCaseClass.__qualname__, attrname
            )
            zwróć self.testNamePatterns jest Nic albo \
                którakolwiek(fnmatchcase(fullName, pattern) dla pattern wewnątrz self.testNamePatterns)
        testFnNames = lista(filtruj(shouldIncludeMethod, spis_atrybutów(testCaseClass)))
        jeśli self.sortTestMethodsUsing:
            testFnNames.sort(key=functools.cmp_to_key(self.sortTestMethodsUsing))
        zwróć testFnNames

    definiuj discover(self, start_dir, pattern='test*.py', top_level_dir=Nic):
        """Find and return all test modules from the specified start
        directory, recursing into subdirectories to find them and return all
        tests found within them. Only test files that match the pattern will
        be loaded. (Using shell style pattern matching.)

        All test modules must be importable from the top level of the project.
        If the start directory is not the top level directory then the top
        level directory must be specified separately.

        If a test package name (directory with '__init__.py') matches the
        pattern then the package will be checked for a 'load_tests' function. If
        this exists then it will be called with (loader, tests, pattern) unless
        the package has already had load_tests called from the same discovery
        invocation, in which case the package module object is not scanned for
        tests - this ensures that when a package uses discover to further
        discover child tests that infinite recursion does not happen.

        If load_tests exists then discovery does *not* recurse into the package,
        load_tests is responsible for loading all tests in the package.

        The pattern is deliberately not stored as a loader attribute so that
        packages can continue discovery themselves. top_level_dir is stored so
        load_tests does not need to pass this argument in to loader.discover().

        Paths are sorted before being imported to ensure reproducible execution
        order even on filesystems with non-alphabetical ordering like ext3/4.
        """
        original_top_level_dir = self._top_level_dir
        set_implicit_top = Fałsz
        jeśli top_level_dir jest Nic oraz self._top_level_dir jest nie Nic:
            # make top_level_dir optional if called from load_tests in a package
            top_level_dir = self._top_level_dir
        albo_jeśli top_level_dir jest Nic:
            set_implicit_top = Prawda
            top_level_dir = start_dir

        top_level_dir = os.path.abspath(top_level_dir)

        jeśli nie top_level_dir wewnątrz sys.path:
            # all test modules must be importable from the top level directory
            # should we *unconditionally* put the start directory in first
            # in sys.path to minimise likelihood of conflicts between installed
            # modules and development versions?
            sys.path.insert(0, top_level_dir)
        self._top_level_dir = top_level_dir

        is_not_importable = Fałsz
        is_namespace = Fałsz
        tests = []
        jeśli os.path.isdir(os.path.abspath(start_dir)):
            start_dir = os.path.abspath(start_dir)
            jeśli start_dir != top_level_dir:
                is_not_importable = nie os.path.isfile(os.path.join(start_dir, '__init__.py'))
        inaczej:
            # support for discovery from dotted module names
            spróbuj:
                __import__(start_dir)
            wyjąwszy BłądImportu:
                is_not_importable = Prawda
            inaczej:
                the_module = sys.modules[start_dir]
                jeśli nie ma_atrybut(the_module, "__file__") albo the_module.__file__ jest Nic:
                    # look for namespace packages
                    spróbuj:
                        spec = the_module.__spec__
                    wyjąwszy BłądAtrybutu:
                        spec = Nic

                    jeśli spec oraz spec.submodule_search_locations jest nie Nic:
                        is_namespace = Prawda

                        dla path wewnątrz the_module.__path__:
                            jeśli (nie set_implicit_top oraz
                                nie path.startswith(top_level_dir)):
                                kontynuuj
                            self._top_level_dir = \
                                (path.split(the_module.__name__
                                        .replace(".", os.path.sep))[0])
                            tests.extend(self._find_tests(path, pattern, namespace=Prawda))
                    albo_jeśli the_module.__name__ wewnątrz sys.builtin_module_names:
                        # builtin module
                        podnieś BłądTypu('nie można używać modułów wbudowanych jako nazw modułów z kropkami') od Nic
                    inaczej:
                        podnieś BłądTypu(
                            f'nie wiem, jak odkrywać od {the_module!r}'
                            ) od Nic

                inaczej:
                    top_part = start_dir.split('.')[0]
                    start_dir = os.path.abspath(os.path.dirname((the_module.__file__)))

                jeśli set_implicit_top:
                    jeśli nie is_namespace:
                        jeśli sys.modules[top_part].__file__ jest Nic:
                            self._top_level_dir = os.path.dirname(the_module.__file__)
                            jeśli self._top_level_dir nie wewnątrz sys.path:
                                sys.path.insert(0, self._top_level_dir)
                        inaczej:
                            self._top_level_dir = \
                                self._get_directory_containing_module(top_part)
                    sys.path.remove(top_level_dir)

        jeśli is_not_importable:
            podnieś BłądImportu('Katalog startowy nie jest importowalny: %r' % start_dir)

        jeśli nie is_namespace:
            tests = lista(self._find_tests(start_dir, pattern))

        self._top_level_dir = original_top_level_dir
        zwróć self.suiteClass(tests)

    definiuj _get_directory_containing_module(self, module_name):
        module = sys.modules[module_name]
        full_path = os.path.abspath(module.__file__)

        jeśli os.path.basename(full_path).lower().startswith('__init__.py'):
            zwróć os.path.dirname(os.path.dirname(full_path))
        inaczej:
            # here we have been given a module rather than a package - so
            # all we can do is search the *same* directory the module is in
            # should an exception be raised instead
            zwróć os.path.dirname(full_path)

    definiuj _get_name_from_path(self, path):
        jeśli path == self._top_level_dir:
            zwróć '.'
        path = _splitext(os.path.normpath(path))

        _relpath = os.path.relpath(path, self._top_level_dir)
        zapewnij nie os.path.isabs(_relpath), "Path must be within the project"
        zapewnij nie _relpath.startswith('..'), "Path must be within the project"

        name = _relpath.replace(os.path.sep, '.')
        zwróć name

    definiuj _get_module_from_name(self, name):
        __import__(name)
        zwróć sys.modules[name]

    definiuj _match_path(self, path, full_path, pattern):
        # override this method to use alternative matching strategy
        zwróć fnmatch(path, pattern)

    definiuj _find_tests(self, start_dir, pattern, namespace=Fałsz):
        """Used by discovery. Yields test suites it loads."""
        # Handle the __init__ in this package
        name = self._get_name_from_path(start_dir)
        # name is '.' when start_dir == top_level_dir (and top_level_dir is by
        # definition not a package).
        jeśli name != '.' oraz name nie wewnątrz self._loading_packages:
            # name is in self._loading_packages while we have called into
            # loadTestsFromModule with name.
            tests, should_recurse = self._find_test_path(
                start_dir, pattern, namespace)
            jeśli tests jest nie Nic:
                wydaj tests
            jeśli nie should_recurse:
                # Either an error occurred, or load_tests was used by the
                # package.
                zwróć
        # Handle the contents.
        paths = posortuj(os.listdir(start_dir))
        dla path wewnątrz paths:
            full_path = os.path.join(start_dir, path)
            tests, should_recurse = self._find_test_path(
                full_path, pattern, Fałsz)
            jeśli tests jest nie Nic:
                wydaj tests
            jeśli should_recurse:
                # we found a package that didn't use load_tests.
                name = self._get_name_from_path(full_path)
                self._loading_packages.add(name)
                spróbuj:
                    wydaj od self._find_tests(full_path, pattern, Fałsz)
                w_końcu:
                    self._loading_packages.discard(name)

    definiuj _find_test_path(self, full_path, pattern, namespace=Fałsz):
        """Used by discovery.

        Loads tests from a single file, or a directories' __init__.py when
        passed the directory.

        Returns a tuple (None_or_tests_from_file, should_recurse).
        """
        basename = os.path.basename(full_path)
        jeśli os.path.isfile(full_path):
            jeśli nie VALID_MODULE_NAME.match(basename):
                # valid Python identifiers only
                zwróć Nic, Fałsz
            jeśli nie self._match_path(basename, full_path, pattern):
                zwróć Nic, Fałsz
            # if the test file matches, load it
            name = self._get_name_from_path(full_path)
            spróbuj:
                module = self._get_module_from_name(name)
            wyjąwszy case.SkipTest jako e:
                zwróć _make_skipped_test(name, e, self.suiteClass), Fałsz
            wyjąwszy:
                error_case, error_message = \
                    _make_failed_import_test(name, self.suiteClass)
                self.errors.append(error_message)
                zwróć error_case, Fałsz
            inaczej:
                mod_file = os.path.abspath(
                    pobierz_atrybut(module, '__file__', full_path))
                realpath = _splitext(
                    os.path.realpath(mod_file))
                fullpath_noext = _splitext(
                    os.path.realpath(full_path))
                jeśli realpath.lower() != fullpath_noext.lower():
                    module_dir = os.path.dirname(realpath)
                    mod_name = _splitext(
                        os.path.basename(full_path))
                    expected_dir = os.path.dirname(full_path)
                    msg = ("%r module incorrectly imported from %r. Expected "
                           "%r. Is this module globally installed?")
                    podnieś BłądImportu(
                        msg % (mod_name, module_dir, expected_dir))
                zwróć self.loadTestsFromModule(module, pattern=pattern), Fałsz
        albo_jeśli os.path.isdir(full_path):
            jeśli (nie namespace oraz
                nie os.path.isfile(os.path.join(full_path, '__init__.py'))):
                zwróć Nic, Fałsz

            load_tests = Nic
            tests = Nic
            name = self._get_name_from_path(full_path)
            spróbuj:
                package = self._get_module_from_name(name)
            wyjąwszy case.SkipTest jako e:
                zwróć _make_skipped_test(name, e, self.suiteClass), Fałsz
            wyjąwszy:
                error_case, error_message = \
                    _make_failed_import_test(name, self.suiteClass)
                self.errors.append(error_message)
                zwróć error_case, Fałsz
            inaczej:
                load_tests = pobierz_atrybut(package, 'load_tests', Nic)
                # Mark this package as being in load_tests (possibly ;))
                self._loading_packages.add(name)
                spróbuj:
                    tests = self.loadTestsFromModule(package, pattern=pattern)
                    jeśli load_tests jest nie Nic:
                        # loadTestsFromModule(package) has loaded tests for us.
                        zwróć tests, Fałsz
                    zwróć tests, Prawda
                w_końcu:
                    self._loading_packages.discard(name)
        inaczej:
            zwróć Nic, Fałsz


defaultTestLoader = TestLoader()
