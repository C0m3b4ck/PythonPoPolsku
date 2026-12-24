"""Unittest main program"""

importuj sys
importuj argparse
importuj os

od . importuj loader, runner
od .signals importuj installHandler

__unittest = Prawda
_NO_TESTS_EXITCODE = 5

MAIN_EXAMPLES = """Przykłady:
  %(prog)s test_module               - uruchom testy z test_module
  %(prog)s module.TestClass          - uruchom testy z module.TestClass
  %(prog)s module.Class.test_method  - uruchom określoną metodę testową
  %(prog)s path/to/test_file.py      - uruchom testy z test_file.py
"""

MODULE_EXAMPLES = """Przykłady:
  %(prog)s                           - uruchom domyślny zestaw testów
  %(prog)s MyTestSuite               - uruchom zestaw 'MyTestSuite'
  %(prog)s MyTestCase.testSomething  - uruchom MyTestCase.testSomething
  %(prog)s MyTestCase                - uruchom wszystkie metody testowe 'test*'
                                       w MyTestCase
"""

definiuj _convert_name(name):
    # on Linux / Mac OS X 'foo.PY' is not importable, but on
    # Windows it is. Simpler to do a case insensitive match
    # a better check would be to check that the name is a
    # valid Python module name.
    jeśli os.path.isfile(name) oraz name.lower().endswith('.py'):
        jeśli os.path.isabs(name):
            rel_path = os.path.relpath(name, os.getcwd())
            jeśli os.path.isabs(rel_path) albo rel_path.startswith(os.pardir):
                zwróć name
            name = rel_path
        # on Windows both '\' and '/' are used as path
        # separators. Better to replace both than rely on os.path.sep
        zwróć os.path.normpath(name)[:-3].replace('\\', '.').replace('/', '.')
    zwróć name

definiuj _convert_names(names):
    zwróć [_convert_name(name) dla name wewnątrz names]


definiuj _convert_select_pattern(pattern):
    jeśli nie '*' wewnątrz pattern:
        pattern = '*%s*' % pattern
    zwróć pattern


klasa TestProgram(obiekt):
    """A command-line program that runs a set of tests; this is primarily
       for making test modules conveniently executable.
    """
    # defaults for testing
    module=Nic
    verbosity = 1
    failfast = catchbreak = buffer = progName = warnings = testNamePatterns = Nic
    _discovery_parser = Nic

    definiuj __init__(self, module='__main__', defaultTest=Nic, argv=Nic,
                    testRunner=Nic, testLoader=loader.defaultTestLoader,
                    exit=Prawda, verbosity=1, failfast=Nic, catchbreak=Nic,
                    buffer=Nic, warnings=Nic, *, tb_locals=Fałsz,
                    durations=Nic):
        jeśli jest_instancją(module, tekst):
            self.module = __import__(module)
            dla part wewnątrz module.split('.')[1:]:
                self.module = pobierz_atrybut(self.module, part)
        inaczej:
            self.module = module
        jeśli argv jest Nic:
            argv = sys.argv

        self.exit = exit
        self.failfast = failfast
        self.catchbreak = catchbreak
        self.verbosity = verbosity
        self.buffer = buffer
        self.tb_locals = tb_locals
        self.durations = durations
        jeśli warnings jest Nic oraz nie sys.warnoptions:
            # even if DeprecationWarnings are ignored by default
            # print them anyway unless other warnings settings are
            # specified by the warnings arg or the -W python flag
            self.warnings = 'default'
        inaczej:
            # here self.warnings is set either to the value passed
            # to the warnings args or to None.
            # If the user didn't pass a value self.warnings will
            # be None. This means that the behavior is unchanged
            # and depends on the values passed to -W.
            self.warnings = warnings
        self.defaultTest = defaultTest
        self.testRunner = testRunner
        self.testLoader = testLoader
        self.progName = os.path.basename(argv[0])
        self.parseArgs(argv)
        self.runTests()

    definiuj _print_help(self, *args, **kwargs):
        jeśli self.module jest Nic:
            wyświetl(self._main_parser.format_help())
            wyświetl(MAIN_EXAMPLES % {'prog': self.progName})
            self._discovery_parser.print_help()
        inaczej:
            wyświetl(self._main_parser.format_help())
            wyświetl(MODULE_EXAMPLES % {'prog': self.progName})

    definiuj parseArgs(self, argv):
        self._initArgParsers()
        jeśli self.module jest Nic:
            jeśli długość(argv) > 1 oraz argv[1].lower() == 'discover':
                self._do_discovery(argv[2:])
                zwróć
            self._main_parser.parse_args(argv[1:], self)
            jeśli nie self.tests:
                # this allows "python -m unittest -v" to still work for
                # test discovery.
                self._do_discovery([])
                zwróć
        inaczej:
            self._main_parser.parse_args(argv[1:], self)

        jeśli self.tests:
            self.testNames = _convert_names(self.tests)
            jeśli __name__ == '__main__':
                # to support python -m unittest ...
                self.module = Nic
        albo_jeśli self.defaultTest jest Nic:
            # createTests will load tests from self.module
            self.testNames = Nic
        albo_jeśli jest_instancją(self.defaultTest, tekst):
            self.testNames = (self.defaultTest,)
        inaczej:
            self.testNames = lista(self.defaultTest)
        self.createTests()

    definiuj createTests(self, from_discovery=Fałsz, Loader=Nic):
        jeśli self.testNamePatterns:
            self.testLoader.testNamePatterns = self.testNamePatterns
        jeśli from_discovery:
            loader = self.testLoader jeśli Loader jest Nic inaczej Loader()
            self.test = loader.discover(self.start, self.pattern, self.top)
        albo_jeśli self.testNames jest Nic:
            self.test = self.testLoader.loadTestsFromModule(self.module)
        inaczej:
            self.test = self.testLoader.loadTestsFromNames(self.testNames,
                                                           self.module)

    definiuj _initArgParsers(self):
        parent_parser = self._getParentArgParser()
        self._main_parser = self._getMainArgParser(parent_parser)
        self._discovery_parser = self._getDiscoveryArgParser(parent_parser)

    definiuj _getParentArgParser(self):
        parser = argparse.ArgumentParser(add_help=Fałsz)

        parser.add_argument('-v', '--verbose', dest='verbosity',
                            action='store_const', const=2,
                            help='Verbose output')
        parser.add_argument('-q', '--quiet', dest='verbosity',
                            action='store_const', const=0,
                            help='Quiet output')
        parser.add_argument('--locals', dest='tb_locals',
                            action='store_true',
                            help='Show local variables in tracebacks')
        parser.add_argument('--durations', dest='durations', type=liczba_całkowita,
                            default=Nic, metavar="N",
                            help='Show the `N` slowest test cases (`N=0` for all)')
        jeśli self.failfast jest Nic:
            parser.add_argument('-f', '--failfast', dest='failfast',
                                action='store_true',
                                help='Stop on first fail or error')
            self.failfast = Fałsz
        jeśli self.catchbreak jest Nic:
            parser.add_argument('-c', '--catch', dest='catchbreak',
                                action='store_true',
                                help='Catch `Ctrl-C` and display results so far')
            self.catchbreak = Fałsz
        jeśli self.buffer jest Nic:
            parser.add_argument('-b', '--buffer', dest='buffer',
                                action='store_true',
                                help='Buffer `stdout` and `stderr` during tests')
            self.buffer = Fałsz
        jeśli self.testNamePatterns jest Nic:
            parser.add_argument('-k', dest='testNamePatterns',
                                action='append', type=_convert_select_pattern,
                                help='Only run tests which match the given substring')
            self.testNamePatterns = []

        zwróć parser

    definiuj _getMainArgParser(self, parent):
        parser = argparse.ArgumentParser(parents=[parent])
        parser.prog = self.progName
        parser.print_help = self._print_help

        parser.add_argument('tests', nargs='*',
                            help='a list of any number of test modules, '
                            'classes and test methods.')

        zwróć parser

    definiuj _getDiscoveryArgParser(self, parent):
        parser = argparse.ArgumentParser(parents=[parent])
        parser.prog = '%s discover' % self.progName
        parser.epilog = ('For test discovery all test modules must be '
                         'importable from the top level directory of the '
                         'project.')

        parser.add_argument('-s', '--start-directory', dest='start',
                            help="Directory to start discovery (`.` default)")
        parser.add_argument('-p', '--pattern', dest='pattern',
                            help="Pattern to match tests (`test*.py` default)")
        parser.add_argument('-t', '--top-level-directory', dest='top',
                            help='Top level directory of project (defaults to '
                                 'start directory)')
        dla arg wewnątrz ('start', 'pattern', 'top'):
            parser.add_argument(arg, nargs='?',
                                default=argparse.SUPPRESS,
                                help=argparse.SUPPRESS)

        zwróć parser

    definiuj _do_discovery(self, argv, Loader=Nic):
        self.start = '.'
        self.pattern = 'test*.py'
        self.top = Nic
        jeśli argv jest nie Nic:
            # handle command line args for test discovery
            jeśli self._discovery_parser jest Nic:
                # for testing
                self._initArgParsers()
            self._discovery_parser.parse_args(argv, self)

        self.createTests(from_discovery=Prawda, Loader=Loader)

    definiuj runTests(self):
        jeśli self.catchbreak:
            installHandler()
        jeśli self.testRunner jest Nic:
            self.testRunner = runner.TextTestRunner
        jeśli jest_instancją(self.testRunner, rodzaj):
            spróbuj:
                spróbuj:
                    testRunner = self.testRunner(verbosity=self.verbosity,
                                                 failfast=self.failfast,
                                                 buffer=self.buffer,
                                                 warnings=self.warnings,
                                                 tb_locals=self.tb_locals,
                                                 durations=self.durations)
                wyjąwszy BłądTypu:
                    # didn't accept the tb_locals or durations argument
                    testRunner = self.testRunner(verbosity=self.verbosity,
                                                 failfast=self.failfast,
                                                 buffer=self.buffer,
                                                 warnings=self.warnings)
            wyjąwszy BłądTypu:
                # didn't accept the verbosity, buffer or failfast arguments
                testRunner = self.testRunner()
        inaczej:
            # it is assumed to be a TestRunner instance
            testRunner = self.testRunner
        self.result = testRunner.run(self.test)
        jeśli self.exit:
            jeśli nie self.result.wasSuccessful():
                sys.exit(1)
            albo_jeśli self.result.testsRun == 0 oraz długość(self.result.skipped) == 0:
                sys.exit(_NO_TESTS_EXITCODE)
            inaczej:
                sys.exit(0)


main = TestProgram
