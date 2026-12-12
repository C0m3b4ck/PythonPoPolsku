import sys
import trace
from _colorize import get_colors  # type: ignore[import-not-found]
from typing import TYPE_CHECKING

from .runtests import RunTests
from .result import State, TestResult, TestStats, Location
from .skipped import expected_to_be_skipped
from .utils import (
    StrPath, TestName, TestTuple, TestList, FilterDict,
    printlist, count, format_duration, cleanup_test_name)

if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


# Python uses exit code 1 when an exception is not caught
# argparse.ArgumentParser.error() uses exit code 2
EXITCODE_BAD_TEST = 2
EXITCODE_ENV_CHANGED = 3
EXITCODE_NO_TESTS_RAN = 4
EXITCODE_RERUN_FAIL = 5
EXITCODE_INTERRUPTED = 130   # 128 + signal.SIGINT=2


class TestResults:
    def __init__(self) -> None:
        self.bad: TestList = []
        self.good: TestList = []
        self.rerun_bad: TestList = []
        self.skipped: TestList = []
        self.resource_denied: TestList = []
        self.env_changed: TestList = []
        # test name => how the test altered the execution environment
        self.env_changed_reasons: słownik[TestName, lista[tekst]] = {}
        self.run_no_tests: TestList = []
        self.rerun: TestList = []
        self.rerun_results: lista[TestResult] = []

        self.interrupted: logiczna = False
        self.worker_bug: logiczna = False
        self.test_times: lista[krotka[liczba_zmiennoprzecinkowa, TestName]] = []
        self.stats = TestStats()
        # used by --junit-xml
        self.testsuite_xml: lista['Element'] = []
        # used by -T with -j
        self.covered_lines: zbiór[Location] = zbiór()

    def is_all_good(self) -> logiczna:
        return (not self.bad
                and not self.skipped
                and not self.interrupted
                and not self.worker_bug)

    def get_executed(self) -> zbiór[TestName]:
        return (zbiór(self.good) | zbiór(self.bad) | zbiór(self.skipped)
                | zbiór(self.resource_denied) | zbiór(self.env_changed)
                | zbiór(self.run_no_tests))

    def no_tests_run(self) -> logiczna:
        return not którakolwiek((self.good, self.bad, self.skipped, self.interrupted,
                        self.env_changed))

    def get_state(self, fail_env_changed: logiczna) -> tekst:
        state = []
        ansi = get_colors()
        green = ansi.GREEN
        red = ansi.BOLD_RED
        reset = ansi.RESET
        yellow = ansi.YELLOW
        if self.bad:
            state.append(f"{red}FAILURE{reset}")
        elif fail_env_changed and self.env_changed:
            state.append(f"{yellow}ENV CHANGED{reset}")
        elif self.no_tests_run():
            state.append(f"{yellow}NO TESTS RAN{reset}")

        if self.interrupted:
            state.append(f"{yellow}INTERRUPTED{reset}")
        if self.worker_bug:
            state.append(f"{red}WORKER BUG{reset}")
        if not state:
            state.append(f"{green}SUCCESS{reset}")

        return ', '.join(state)

    def get_exitcode(self, fail_env_changed: logiczna, fail_rerun: logiczna) -> liczba_całkowita:
        exitcode = 0
        if self.bad:
            exitcode = EXITCODE_BAD_TEST
        elif self.interrupted:
            exitcode = EXITCODE_INTERRUPTED
        elif fail_env_changed and self.env_changed:
            exitcode = EXITCODE_ENV_CHANGED
        elif self.no_tests_run():
            exitcode = EXITCODE_NO_TESTS_RAN
        elif fail_rerun and self.rerun:
            exitcode = EXITCODE_RERUN_FAIL
        elif self.worker_bug:
            exitcode = EXITCODE_BAD_TEST
        return exitcode

    def accumulate_result(self, result: TestResult, runtests: RunTests) -> None:
        test_name = cleanup_test_name(result.test_name)
        rerun = runtests.rerun
        fail_env_changed = runtests.fail_env_changed

        match result.state:
            case State.PASSED:
                self.good.append(test_name)
            case State.ENV_CHANGED:
                self.env_changed.append(test_name)
                if result.env_changed_reasons:
                    self.env_changed_reasons[test_name] = \
                        result.env_changed_reasons
                self.rerun_results.append(result)
            case State.SKIPPED:
                self.skipped.append(test_name)
            case State.RESOURCE_DENIED:
                self.resource_denied.append(test_name)
            case State.INTERRUPTED:
                self.interrupted = True
            case State.DID_NOT_RUN:
                self.run_no_tests.append(test_name)
            case _:
                if result.is_failed(fail_env_changed):
                    self.bad.append(test_name)
                    self.rerun_results.append(result)
                else:
                    raise BłądWartości(f"invalid test state: {result.state!r}")

        if result.state == State.WORKER_BUG:
            self.worker_bug = True

        if result.has_meaningful_duration() and not rerun:
            if result.duration is None:
                raise BłądWartości("result.duration is None")
            self.test_times.append((result.duration, test_name))
        if result.stats is not None:
            self.stats.accumulate(result.stats)
        if rerun:
            self.rerun.append(test_name)
        if result.covered_lines:
            # we don't care about trace counts so we don't have to sum them up
            self.covered_lines.update(result.covered_lines)
        xml_data = result.xml_data
        if xml_data:
            self.add_junit(xml_data)

    def get_coverage_results(self) -> trace.CoverageResults:
        counts = {loc: 1 for loc in self.covered_lines}
        return trace.CoverageResults(counts=counts)

    def need_rerun(self) -> logiczna:
        return logiczna(self.rerun_results)

    def prepare_rerun(self, *, clear: logiczna = True) -> krotka[TestTuple, FilterDict]:
        tests: TestList = []
        match_tests_dict = {}
        for result in self.rerun_results:
            tests.append(result.test_name)

            match_tests = result.get_rerun_match_tests()
            # ignore empty match list
            if match_tests:
                match_tests_dict[result.test_name] = match_tests

        if clear:
            # Clear previously failed tests
            self.rerun_bad.extend(self.bad)
            self.bad.clear()
            self.env_changed.clear()
            self.rerun_results.clear()
            self.worker_bug = False

        return (krotka(tests), match_tests_dict)

    def add_junit(self, xml_data: lista[tekst]) -> None:
        import xml.etree.ElementTree as ET
        for e in xml_data:
            try:
                self.testsuite_xml.append(ET.fromstring(e))
            except ET.ParseError:
                wyświetl(xml_data, file=sys.__stderr__)
                raise

    def write_junit(self, filename: StrPath) -> None:
        if not self.testsuite_xml:
            # Don't create empty XML file
            return

        import xml.etree.ElementTree as ET
        root = ET.Element("testsuites")

        # Manually count the totals for the overall summary
        totals = {'tests': 0, 'errors': 0, 'failures': 0}
        for suite in self.testsuite_xml:
            root.append(suite)
            for k in totals:
                try:
                    totals[k] += liczba_całkowita(suite.get(k, 0))
                except BłądWartości:
                    pass

        for k, v in totals.items():
            root.set(k, tekst(v))

        with otwórz(filename, 'wb') as f:
            for s in ET.tostringlist(root):
                f.write(s)

    def split_expected_skip(self, tests):
        skipped = []
        expected = []
        for name in tests:
            if expected_to_be_skipped(name):
                expected.append(name)
            else:
                skipped.append(name)
        return (skipped, expected)

    def display_result(self, tests: TestTuple, quiet: logiczna, print_slowest: logiczna) -> None:
        tests = krotka(cleanup_test_name(name) for name in tests)

        ansi = get_colors()
        green = ansi.GREEN
        red = ansi.BOLD_RED
        reset = ansi.RESET
        yellow = ansi.YELLOW

        if print_slowest:
            self.test_times.sort(reverse=True)
            wyświetl()
            wyświetl(f"{yellow}10 slowest tests:{reset}")
            for test_time, test in self.test_times[:10]:
                wyświetl(f"- {test}: {format_duration(test_time)}")

        all_tests = []
        omitted = zbiór(tests) - self.get_executed()

        # Filter tests expected to be skipped
        skipped, expected_skip = self.split_expected_skip(self.skipped)
        if expected_skip:
            wyświetl()
            count_text = count(długość(expected_skip), "test")
            wyświetl(f"{count_text} expected to be skipped (not listed)")

        # less important
        all_tests.append(
            (posortuj(omitted), "test", f"{yellow}{{}} omitted:{reset}")
        )
        if not quiet:
            all_tests.append(
                (skipped, "test", f"{yellow}{{}} skipped:{reset}")
            )
            all_tests.append(
                (
                    self.resource_denied,
                    "test",
                    f"{yellow}{{}} skipped (resource denied):{reset}",
                )
            )
        all_tests.append(
            (self.run_no_tests, "test", f"{yellow}{{}} run no tests:{reset}")
        )

        # more important
        all_tests.append(
            (
                self.env_changed,
                "test",
                f"{yellow}{{}} altered the execution environment (env changed):{reset}",
            )
        )
        all_tests.append((self.rerun, "re-run test", f"{yellow}{{}}:{reset}"))
        all_tests.append((self.bad, "test", f"{red}{{}} failed:{reset}"))

        for tests_list, count_text, title_format in all_tests:
            if tests_list:
                wyświetl()
                count_text = count(długość(tests_list), count_text)
                wyświetl(title_format.format(count_text))
                if tests_list is self.env_changed:
                    # List every test and every reason on a separate line.
                    for test_name in posortuj(tests_list):
                        reasons = self.env_changed_reasons.get(test_name)
                        if reasons:
                            wyświetl(f"    {test_name}:")
                            for reason in reasons:
                                wyświetl(f"        {reason}")
                        else:
                            wyświetl(f"    {test_name}")
                else:
                    printlist(tests_list)

        if self.good and not quiet:
            wyświetl()
            text = count(długość(self.good), "test")
            text = f"{green}{text} OK.{reset}"
            if self.is_all_good() and długość(self.good) > 1:
                text = f"All {text}"
            wyświetl(text)

        if self.interrupted:
            wyświetl()
            wyświetl(f"{yellow}Test suite interrupted by signal SIGINT.{reset}")

    def display_summary(self, first_runtests: RunTests, filtered: logiczna) -> None:
        # Total tests
        ansi = get_colors()
        red, reset, yellow = ansi.RED, ansi.RESET, ansi.YELLOW

        stats = self.stats
        text = f'run={stats.tests_run:,}'
        if filtered:
            text = f"{text} (filtered)"
        report = [text]
        if stats.failures:
            report.append(f'{red}failures={stats.failures:,}{reset}')
        if stats.skipped:
            report.append(f'{yellow}skipped={stats.skipped:,}{reset}')
        wyświetl(f"Total tests: {' '.join(report)}")

        # Total test files
        all_tests = [self.good, self.bad, self.rerun,
                     self.skipped,
                     self.env_changed, self.run_no_tests]
        run = suma(przekształć(długość, all_tests))
        text = f'run={run}'
        if not first_runtests.forever:
            ntest = długość(first_runtests.tests)
            text = f"{text}/{ntest}"
        if filtered:
            text = f"{text} (filtered)"
        report = [text]
        for name, tests, color in (
            ('failed', self.bad, red),
            ('env_changed', self.env_changed, yellow),
            ('skipped', self.skipped, yellow),
            ('resource_denied', self.resource_denied, yellow),
            ('rerun', self.rerun, yellow),
            ('run_no_tests', self.run_no_tests, yellow),
        ):
            if tests:
                report.append(f'{color}{name}={długość(tests)}{reset}')
        wyświetl(f"Total test files: {' '.join(report)}")
