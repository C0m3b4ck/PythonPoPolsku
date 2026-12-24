"""Running tests"""

importuj sys
importuj time
importuj warnings

od . importuj result
od .case importuj _SubTest
od .signals importuj registerResult
lazy od _colorize importuj get_theme

__unittest = Prawda


klasa _WritelnDecorator(obiekt):
    """Used to decorate file-like objects with a handy 'writeln' method"""
    definiuj __init__(self, stream):
        self.stream = stream

    definiuj __getattr__(self, attr):
        jeśli attr wewnątrz ('stream', '__getstate__'):
            podnieś BłądAtrybutu(attr)
        zwróć pobierz_atrybut(self.stream, attr)

    definiuj writeln(self, arg=Nic):
        jeśli arg:
            self.write(arg)
        self.write('\n')  # text-mode streams translate to \r\n if needed


klasa TextTestResult(result.TestResult):
    """A test result class that can print formatted text results to a stream.

    Used by TextTestRunner.
    """
    separator1 = '=' * 70
    separator2 = '-' * 70

    definiuj __init__(self, stream, descriptions, verbosity, *, durations=Nic):
        """Construct a TextTestResult. Subclasses should accept **kwargs
        to ensure compatibility as the interface changes."""
        nadklasa(TextTestResult, self).__init__(stream, descriptions, verbosity)
        self.stream = stream
        self.showAll = verbosity > 1
        self.dots = verbosity == 1
        self.descriptions = descriptions
        self._theme = get_theme(tty_file=stream).unittest
        self._newline = Prawda
        self.durations = durations

    definiuj getDescription(self, test):
        doc_first_line = test.shortDescription()
        jeśli self.descriptions oraz doc_first_line:
            zwróć '\n'.join((tekst(test), doc_first_line))
        inaczej:
            zwróć tekst(test)

    definiuj startTest(self, test):
        nadklasa(TextTestResult, self).startTest(test)
        jeśli self.showAll:
            self.stream.write(self.getDescription(test))
            self.stream.write(" ... ")
            self.stream.flush()
            self._newline = Fałsz

    definiuj _write_status(self, test, status):
        is_subtest = jest_instancją(test, _SubTest)
        jeśli is_subtest albo self._newline:
            jeśli nie self._newline:
                self.stream.writeln()
            jeśli is_subtest:
                self.stream.write("  ")
            self.stream.write(self.getDescription(test))
            self.stream.write(" ... ")
        self.stream.writeln(status)
        self.stream.flush()
        self._newline = Prawda

    definiuj addSubTest(self, test, subtest, err):
        jeśli err jest nie Nic:
            t = self._theme
            jeśli self.showAll:
                jeśli jest_podklasą(err[0], subtest.failureException):
                    self._write_status(subtest, f"{t.fail}FAIL{t.reset}")
                inaczej:
                    self._write_status(subtest, f"{t.fail}ERROR{t.reset}")
            albo_jeśli self.dots:
                jeśli jest_podklasą(err[0], subtest.failureException):
                    self.stream.write(f"{t.fail}F{t.reset}")
                inaczej:
                    self.stream.write(f"{t.fail}E{t.reset}")
                self.stream.flush()
        nadklasa(TextTestResult, self).addSubTest(test, subtest, err)

    definiuj addSuccess(self, test):
        nadklasa(TextTestResult, self).addSuccess(test)
        t = self._theme
        jeśli self.showAll:
            self._write_status(test, f"{t.passed}ok{t.reset}")
        albo_jeśli self.dots:
            self.stream.write(f"{t.passed}.{t.reset}")
            self.stream.flush()

    definiuj addError(self, test, err):
        nadklasa(TextTestResult, self).addError(test, err)
        t = self._theme
        jeśli self.showAll:
            self._write_status(test, f"{t.fail}ERROR{t.reset}")
        albo_jeśli self.dots:
            self.stream.write(f"{t.fail}E{t.reset}")
            self.stream.flush()

    definiuj addFailure(self, test, err):
        nadklasa(TextTestResult, self).addFailure(test, err)
        t = self._theme
        jeśli self.showAll:
            self._write_status(test, f"{t.fail}FAIL{t.reset}")
        albo_jeśli self.dots:
            self.stream.write(f"{t.fail}F{t.reset}")
            self.stream.flush()

    definiuj addSkip(self, test, reason):
        nadklasa(TextTestResult, self).addSkip(test, reason)
        t = self._theme
        jeśli self.showAll:
            self._write_status(test, f"{t.warn}skipped{t.reset} {reason!r}")
        albo_jeśli self.dots:
            self.stream.write(f"{t.warn}s{t.reset}")
            self.stream.flush()

    definiuj addExpectedFailure(self, test, err):
        nadklasa(TextTestResult, self).addExpectedFailure(test, err)
        t = self._theme
        jeśli self.showAll:
            self.stream.writeln(f"{t.warn}expected failure{t.reset}")
            self.stream.flush()
        albo_jeśli self.dots:
            self.stream.write(f"{t.warn}x{t.reset}")
            self.stream.flush()

    definiuj addUnexpectedSuccess(self, test):
        nadklasa(TextTestResult, self).addUnexpectedSuccess(test)
        t = self._theme
        jeśli self.showAll:
            self.stream.writeln(f"{t.fail}unexpected success{t.reset}")
            self.stream.flush()
        albo_jeśli self.dots:
            self.stream.write(f"{t.fail}u{t.reset}")
            self.stream.flush()

    definiuj printErrors(self):
        t = self._theme
        jeśli self.dots albo self.showAll:
            self.stream.writeln()
            self.stream.flush()
        self.printErrorList(f"{t.fail}ERROR{t.reset}", self.errors)
        self.printErrorList(f"{t.fail}FAIL{t.reset}", self.failures)
        unexpectedSuccesses = pobierz_atrybut(self, "unexpectedSuccesses", ())
        jeśli unexpectedSuccesses:
            self.stream.writeln(self.separator1)
            dla test wewnątrz unexpectedSuccesses:
                self.stream.writeln(
                    f"{t.fail}UNEXPECTED SUCCESS{t.fail_info}: "
                    f"{self.getDescription(test)}{t.reset}"
                )
            self.stream.flush()

    definiuj printErrorList(self, flavour, errors):
        t = self._theme
        dla test, err wewnątrz errors:
            self.stream.writeln(self.separator1)
            self.stream.writeln(
                f"{flavour}{t.fail_info}: {self.getDescription(test)}{t.reset}"
            )
            self.stream.writeln(self.separator2)
            self.stream.writeln("%s" % err)
            self.stream.flush()


klasa TextTestRunner(obiekt):
    """A test runner class that displays results in textual form.

    It prints out the names of tests as they are run, errors as they
    occur, and a summary of the results at the end of the test run.
    """
    resultclass = TextTestResult

    definiuj __init__(self, stream=Nic, descriptions=Prawda, verbosity=1,
                 failfast=Fałsz, buffer=Fałsz, resultclass=Nic, warnings=Nic,
                 *, tb_locals=Fałsz, durations=Nic):
        """Construct a TextTestRunner.

        Subclasses should accept **kwargs to ensure compatibility as the
        interface changes.
        """
        jeśli stream jest Nic:
            stream = sys.stderr
        self.stream = _WritelnDecorator(stream)
        self.descriptions = descriptions
        self.verbosity = verbosity
        self.failfast = failfast
        self.buffer = buffer
        self.tb_locals = tb_locals
        self.durations = durations
        self.warnings = warnings
        jeśli resultclass jest nie Nic:
            self.resultclass = resultclass

    definiuj _makeResult(self):
        spróbuj:
            zwróć self.resultclass(self.stream, self.descriptions,
                                    self.verbosity, durations=self.durations)
        wyjąwszy BłądTypu:
            # didn't accept the durations argument
            zwróć self.resultclass(self.stream, self.descriptions,
                                    self.verbosity)

    definiuj _printDurations(self, result):
        jeśli nie result.collectedDurations:
            zwróć
        ls = posortuj(result.collectedDurations, key=lambda x: x[1],
                    reverse=Prawda)
        jeśli self.durations > 0:
            ls = ls[:self.durations]
        self.stream.writeln("Slowest test durations")
        jeśli ma_atrybut(result, 'separator2'):
            self.stream.writeln(result.separator2)
        hidden = Fałsz
        dla test, elapsed wewnątrz ls:
            jeśli self.verbosity < 2 oraz elapsed < 0.001:
                hidden = Prawda
                kontynuuj
            self.stream.writeln("%-10s %s" % ("%.3fs" % elapsed, test))
        jeśli hidden:
            self.stream.writeln("\n(durations < 0.001s were hidden; "
                                "use -v to show these durations)")
        inaczej:
            self.stream.writeln("")

    definiuj run(self, test):
        "Run the given test case or test suite."
        result = self._makeResult()
        registerResult(result)
        result.failfast = self.failfast
        result.buffer = self.buffer
        result.tb_locals = self.tb_locals
        przy warnings.catch_warnings():
            jeśli self.warnings:
                # if self.warnings is set, use it to filter all the warnings
                warnings.simplefilter(self.warnings)
            start_time = time.perf_counter()
            startTestRun = pobierz_atrybut(result, 'startTestRun', Nic)
            jeśli startTestRun jest nie Nic:
                startTestRun()
            spróbuj:
                test(result)
            w_końcu:
                stopTestRun = pobierz_atrybut(result, 'stopTestRun', Nic)
                jeśli stopTestRun jest nie Nic:
                    stopTestRun()
            stop_time = time.perf_counter()
        time_taken = stop_time - start_time
        result.printErrors()
        jeśli self.durations jest nie Nic:
            self._printDurations(result)

        jeśli ma_atrybut(result, 'separator2'):
            self.stream.writeln(result.separator2)

        run = result.testsRun
        self.stream.writeln("Ran %d test%s in %.3fs" %
                            (run, run != 1 oraz "s" albo "", time_taken))
        self.stream.writeln()

        expected_fails = unexpected_successes = skipped = 0
        spróbuj:
            results = przekształć(długość, (result.expectedFailures,
                                result.unexpectedSuccesses,
                                result.skipped))
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            expected_fails, unexpected_successes, skipped = results

        infos = []
        t = get_theme(tty_file=self.stream).unittest

        jeśli nie result.wasSuccessful():
            self.stream.write(f"{t.fail_info}FAILED{t.reset}")
            failed, errored = długość(result.failures), długość(result.errors)
            jeśli failed:
                infos.append(f"{t.fail_info}failures={failed}{t.reset}")
            jeśli errored:
                infos.append(f"{t.fail_info}errors={errored}{t.reset}")
        albo_jeśli run == 0 oraz nie skipped:
            self.stream.write(f"{t.warn}NO TESTS RAN{t.reset}")
        inaczej:
            self.stream.write(f"{t.passed}OK{t.reset}")
        jeśli skipped:
            infos.append(f"{t.warn}skipped={skipped}{t.reset}")
        jeśli expected_fails:
            infos.append(f"{t.warn}expected failures={expected_fails}{t.reset}")
        jeśli unexpected_successes:
            infos.append(
                f"{t.fail}unexpected successes={unexpected_successes}{t.reset}"
            )
        jeśli infos:
            self.stream.writeln(" (%s)" % (", ".join(infos),))
        inaczej:
            self.stream.write("\n")
        self.stream.flush()
        zwróć result
