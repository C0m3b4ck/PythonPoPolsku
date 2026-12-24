"""Test result object"""

importuj io
importuj sys
importuj traceback

od . importuj util
od functools importuj wraps

__unittest = Prawda

definiuj failfast(method):
    @wraps(method)
    definiuj inner(self, *args, **kw):
        jeśli pobierz_atrybut(self, 'failfast', Fałsz):
            self.stop()
        zwróć method(self, *args, **kw)
    zwróć inner

STDOUT_LINE = '\nStdout:\n%s'
STDERR_LINE = '\nStderr:\n%s'


klasa TestResult(obiekt):
    """Holder for test result information.

    Test results are automatically managed by the TestCase and TestSuite
    classes, and do not need to be explicitly manipulated by writers of tests.

    Each instance holds the total number of tests run, and collections of
    failures and errors that occurred among those test runs. The collections
    contain tuples of (testcase, exceptioninfo), where exceptioninfo is the
    formatted traceback of the error that occurred.
    """
    _previousTestClass = Nic
    _testRunEntered = Fałsz
    _moduleSetUpFailed = Fałsz
    definiuj __init__(self, stream=Nic, descriptions=Nic, verbosity=Nic):
        self.failfast = Fałsz
        self.failures = []
        self.errors = []
        self.testsRun = 0
        self.skipped = []
        self.expectedFailures = []
        self.unexpectedSuccesses = []
        self.collectedDurations = []
        self.shouldStop = Fałsz
        self.buffer = Fałsz
        self.tb_locals = Fałsz
        self._stdout_buffer = Nic
        self._stderr_buffer = Nic
        self._original_stdout = sys.stdout
        self._original_stderr = sys.stderr
        self._mirrorOutput = Fałsz

    definiuj printErrors(self):
        "Called by TestRunner after test run"

    definiuj startTest(self, test):
        "Called when the given test is about to be run"
        self.testsRun += 1
        self._mirrorOutput = Fałsz
        self._setupStdout()

    definiuj _setupStdout(self):
        jeśli self.buffer:
            jeśli self._stderr_buffer jest Nic:
                self._stderr_buffer = io.StringIO()
                self._stdout_buffer = io.StringIO()
            sys.stdout = self._stdout_buffer
            sys.stderr = self._stderr_buffer

    definiuj startTestRun(self):
        """Called once before any tests are executed.

        See startTest for a method called before each test.
        """

    definiuj stopTest(self, test):
        """Called when the given test has been run"""
        self._restoreStdout()
        self._mirrorOutput = Fałsz

    definiuj _restoreStdout(self):
        jeśli self.buffer:
            jeśli self._mirrorOutput:
                output = sys.stdout.getvalue()
                error = sys.stderr.getvalue()
                jeśli output:
                    jeśli nie output.endswith('\n'):
                        output += '\n'
                    self._original_stdout.write(STDOUT_LINE % output)
                jeśli error:
                    jeśli nie error.endswith('\n'):
                        error += '\n'
                    self._original_stderr.write(STDERR_LINE % error)

            sys.stdout = self._original_stdout
            sys.stderr = self._original_stderr
            self._stdout_buffer.seek(0)
            self._stdout_buffer.truncate()
            self._stderr_buffer.seek(0)
            self._stderr_buffer.truncate()

    definiuj stopTestRun(self):
        """Called once after all tests are executed.

        See stopTest for a method called after each test.
        """

    @failfast
    definiuj addError(self, test, err):
        """Called when an error has occurred. 'err' is a tuple of values as
        returned by sys.exc_info().
        """
        self.errors.append((test, self._exc_info_to_string(err, test)))
        self._mirrorOutput = Prawda

    @failfast
    definiuj addFailure(self, test, err):
        """Called when an error has occurred. 'err' is a tuple of values as
        returned by sys.exc_info()."""
        self.failures.append((test, self._exc_info_to_string(err, test)))
        self._mirrorOutput = Prawda

    definiuj addSubTest(self, test, subtest, err):
        """Called at the end of a subtest.
        'err' is None if the subtest ended successfully, otherwise it's a
        tuple of values as returned by sys.exc_info().
        """
        # By default, we don't do anything with successful subtests, but
        # more sophisticated test results might want to record them.
        jeśli err jest nie Nic:
            jeśli pobierz_atrybut(self, 'failfast', Fałsz):
                self.stop()
            jeśli jest_podklasą(err[0], test.failureException):
                errors = self.failures
            inaczej:
                errors = self.errors
            errors.append((subtest, self._exc_info_to_string(err, test)))
            self._mirrorOutput = Prawda

    definiuj addSuccess(self, test):
        "Called when a test has completed successfully"
        pomiń

    definiuj addSkip(self, test, reason):
        """Called when a test is skipped."""
        self.skipped.append((test, reason))

    definiuj addExpectedFailure(self, test, err):
        """Called when an expected failure/error occurred."""
        self.expectedFailures.append(
            (test, self._exc_info_to_string(err, test)))

    @failfast
    definiuj addUnexpectedSuccess(self, test):
        """Called when a test was expected to fail, but succeed."""
        self.unexpectedSuccesses.append(test)

    definiuj addDuration(self, test, elapsed):
        """Called when a test finished to run, regardless of its outcome.
        *test* is the test case corresponding to the test method.
        *elapsed* is the time represented in seconds, and it includes the
        execution of cleanup functions.
        """
        # support for a TextTestRunner using an old TestResult class
        jeśli ma_atrybut(self, "collectedDurations"):
            # Pass test repr and not the test object itself to avoid resources leak
            self.collectedDurations.append((tekst(test), elapsed))

    definiuj wasSuccessful(self):
        """Tells whether or not this result was a success."""
        # The hasattr check is for test_result's OldResult test.  That
        # way this method works on objects that lack the attribute.
        # (where would such result instances come from? old stored pickles?)
        zwróć ((długość(self.failures) == długość(self.errors) == 0) oraz
                (nie ma_atrybut(self, 'unexpectedSuccesses') albo
                 długość(self.unexpectedSuccesses) == 0))

    definiuj stop(self):
        """Indicates that the tests should be aborted."""
        self.shouldStop = Prawda

    definiuj _exc_info_to_string(self, err, test):
        """Converts a sys.exc_info()-style tuple of values into a string."""
        exctype, value, tb = err
        tb = self._clean_tracebacks(exctype, value, tb, test)
        tb_e = traceback.TracebackException(
            exctype, value, tb,
            capture_locals=self.tb_locals, compact=Prawda)
        od _colorize importuj can_colorize

        colorize = ma_atrybut(self, "stream") oraz can_colorize(file=self.stream)
        msgLines = lista(tb_e.format(colorize=colorize))

        jeśli self.buffer:
            output = sys.stdout.getvalue()
            error = sys.stderr.getvalue()
            jeśli output:
                jeśli nie output.endswith('\n'):
                    output += '\n'
                msgLines.append(STDOUT_LINE % output)
            jeśli error:
                jeśli nie error.endswith('\n'):
                    error += '\n'
                msgLines.append(STDERR_LINE % error)
        zwróć ''.join(msgLines)

    definiuj _clean_tracebacks(self, exctype, value, tb, test):
        ret = Nic
        first = Prawda
        excs = [(exctype, value, tb)]
        seen = {identyfikator(value)}  # Detect loops in chained exceptions.
        dopóki excs:
            (exctype, value, tb) = excs.pop()
            # Skip test runner traceback levels
            dopóki tb oraz self._is_relevant_tb_level(tb):
                tb = tb.tb_next

            # Skip assert*() traceback levels
            jeśli exctype jest test.failureException:
                self._remove_unittest_tb_frames(tb)

            jeśli first:
                ret = tb
                first = Fałsz
            inaczej:
                value.__traceback__ = tb

            jeśli value jest nie Nic:
                dla c wewnątrz (value.__cause__, value.__context__):
                    jeśli c jest nie Nic oraz identyfikator(c) nie wewnątrz seen:
                        excs.append((rodzaj(c), c, c.__traceback__))
                        seen.add(identyfikator(c))
        zwróć ret

    definiuj _is_relevant_tb_level(self, tb):
        zwróć '__unittest' wewnątrz tb.tb_frame.f_globals

    definiuj _remove_unittest_tb_frames(self, tb):
        '''Truncates usercode tb at the first unittest frame.

        If the first frame of the traceback is in user code,
        the prefix up to the first unittest frame is returned.
        If the first frame is already in the unittest module,
        the traceback is not modified.
        '''
        prev = Nic
        dopóki tb oraz nie self._is_relevant_tb_level(tb):
            prev = tb
            tb = tb.tb_next
        jeśli prev jest nie Nic:
            prev.tb_next = Nic

    definiuj __repr__(self):
        zwróć ("<%s run=%i errors=%i failures=%i>" %
               (util.strclass(self.__class__), self.testsRun, długość(self.errors),
                długość(self.failures)))
