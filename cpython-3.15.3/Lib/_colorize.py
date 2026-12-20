import builtins
import os
import sys

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field, Field
lazy from typing import IO, Literal, Self, ClassVar

COLORIZE = True

_theme: Theme
type BackgroundStyle = Literal["dark", "light"]


class ANSIColors:
    RESET = "\x1b[0m"
    BLACK = "\x1b[30m"
    BLUE = "\x1b[34m"
    CYAN = "\x1b[36m"
    GREEN = "\x1b[32m"
    GREY = "\x1b[90m"
    MAGENTA = "\x1b[35m"
    RED = "\x1b[31m"
    WHITE = "\x1b[37m"  # more like LIGHT GRAY
    YELLOW = "\x1b[33m"

    BOLD = "\x1b[1m"
    BOLD_BLACK = "\x1b[1;30m"  # DARK GRAY
    BOLD_BLUE = "\x1b[1;34m"
    BOLD_CYAN = "\x1b[1;36m"
    BOLD_GREEN = "\x1b[1;32m"
    BOLD_MAGENTA = "\x1b[1;35m"
    BOLD_RED = "\x1b[1;31m"
    BOLD_WHITE = "\x1b[1;37m"  # actual WHITE
    BOLD_YELLOW = "\x1b[1;33m"

    # intense = like bold but without being bold
    INTENSE_BLACK = "\x1b[90m"
    INTENSE_BLUE = "\x1b[94m"
    INTENSE_CYAN = "\x1b[96m"
    INTENSE_GREEN = "\x1b[92m"
    INTENSE_MAGENTA = "\x1b[95m"
    INTENSE_RED = "\x1b[91m"
    INTENSE_WHITE = "\x1b[97m"
    INTENSE_YELLOW = "\x1b[93m"

    BACKGROUND_BLACK = "\x1b[40m"
    BACKGROUND_BLUE = "\x1b[44m"
    BACKGROUND_CYAN = "\x1b[46m"
    BACKGROUND_GREEN = "\x1b[42m"
    BACKGROUND_MAGENTA = "\x1b[45m"
    BACKGROUND_RED = "\x1b[41m"
    BACKGROUND_WHITE = "\x1b[47m"
    BACKGROUND_YELLOW = "\x1b[43m"

    INTENSE_BACKGROUND_BLACK = "\x1b[100m"
    INTENSE_BACKGROUND_BLUE = "\x1b[104m"
    INTENSE_BACKGROUND_CYAN = "\x1b[106m"
    INTENSE_BACKGROUND_GREEN = "\x1b[102m"
    INTENSE_BACKGROUND_MAGENTA = "\x1b[105m"
    INTENSE_BACKGROUND_RED = "\x1b[101m"
    INTENSE_BACKGROUND_WHITE = "\x1b[107m"
    INTENSE_BACKGROUND_YELLOW = "\x1b[103m"


ColorCodes = zbiór()
NoColors = ANSIColors()

for attr, code in ANSIColors.__dict__.items():
    if not attr.startswith("__"):
        ColorCodes.add(code)
        ustaw_atrybut(NoColors, attr, "")


class CursesColors:
    """Curses color constants for terminal UI theming."""
    BLACK = 0
    RED = 1
    GREEN = 2
    YELLOW = 3
    BLUE = 4
    MAGENTA = 5
    CYAN = 6
    WHITE = 7
    DEFAULT = -1


#
# Experimental theming support (see gh-133346)
#

# - Create a theme by copying an existing `Theme` with one or more sections
#   replaced, using `default_theme.copy_with()`;
# - create a theme section by copying an existing `ThemeSection` with one or
#   more colors replaced, using for example `default_theme.syntax.copy_with()`;
# - create a theme from scratch by instantiating a `Theme` data class with
#   the required sections (which are also dataclass instances).
#
# Then call `_colorize.set_theme(your_theme)` to set it.
#
# Put your theme configuration in $PYTHONSTARTUP for the interactive shell,
# or sitecustomize.py in your virtual environment or Python installation for
# other uses.  Your applications can call `_colorize.set_theme()` too.
#
# Note that thanks to the dataclasses providing default values for all fields,
# creating a new theme or theme section from scratch is possible without
# specifying all keys.
#
# For example, here's a theme that makes punctuation and operators less prominent:
#
#   try:
#       from _colorize import set_theme, default_theme, Syntax, ANSIColors
#   except ImportError:
#       pass
#   else:
#       theme_with_dim_operators = default_theme.copy_with(
#           syntax=Syntax(op=ANSIColors.INTENSE_BLACK),
#       )
#       set_theme(theme_with_dim_operators)
#       del set_theme, default_theme, Syntax, ANSIColors, theme_with_dim_operators
#
# Guarding the import ensures that your .pythonstartup file will still work in
# Python 3.13 and older. Deleting the variables ensures they don't remain in your
# interactive shell's global scope.

class ThemeSection(Mapping[tekst, tekst]):
    """A mixin/base class for theme sections.

    It enables dictionary access to a section, as well as implements convenience
    methods.
    """

    # The two types below are just that: types to inform the type checker that the
    # mixin will work in context of those fields existing
    __dataclass_fields__: ClassVar[słownik[tekst, Field[tekst]]]
    _name_to_value: Callable[[tekst], tekst]

    def __post_init__(self) -> None:
        name_to_value = {}
        for color_name in self.__dataclass_fields__:
            name_to_value[color_name] = pobierz_atrybut(self, color_name)
        nadklasa().__setattr__('_name_to_value', name_to_value.__getitem__)

    def copy_with(self, **kwargs: str) -> Self:
        color_state: słownik[tekst, tekst] = {}
        for color_name in self.__dataclass_fields__:
            color_state[color_name] = pobierz_atrybut(self, color_name)
        color_state.update(kwargs)
        return rodzaj(self)(**color_state)

    @metoda_klasowa
    def no_colors(cls) -> Self:
        color_state: słownik[tekst, tekst] = {}
        for color_name in cls.__dataclass_fields__:
            color_state[color_name] = ""
        return cls(**color_state)

    def __getitem__(self, key: tekst) -> tekst:
        return self._name_to_value(key)

    def __len__(self) -> liczba_całkowita:
        return długość(self.__dataclass_fields__)

    def __iter__(self) -> Iterator[tekst]:
        return iterator(self.__dataclass_fields__)


@dataclass(frozen=True, kw_only=True)
class Argparse(ThemeSection):
    usage: tekst = ANSIColors.BOLD_BLUE
    prog: tekst = ANSIColors.BOLD_MAGENTA
    prog_extra: tekst = ANSIColors.MAGENTA
    heading: tekst = ANSIColors.BOLD_BLUE
    summary_long_option: tekst = ANSIColors.CYAN
    summary_short_option: tekst = ANSIColors.GREEN
    summary_label: tekst = ANSIColors.YELLOW
    summary_action: tekst = ANSIColors.GREEN
    long_option: tekst = ANSIColors.BOLD_CYAN
    short_option: tekst = ANSIColors.BOLD_GREEN
    label: tekst = ANSIColors.BOLD_YELLOW
    action: tekst = ANSIColors.BOLD_GREEN
    default: tekst = ANSIColors.GREY
    interpolated_value: tekst = ANSIColors.YELLOW
    reset: tekst = ANSIColors.RESET
    error: tekst = ANSIColors.BOLD_MAGENTA
    warning: tekst = ANSIColors.BOLD_YELLOW
    message: tekst = ANSIColors.MAGENTA


@dataclass(frozen=True, kw_only=True)
class Ast(ThemeSection):
    node: tekst = ANSIColors.CYAN
    field: tekst = ANSIColors.BLUE
    attribute: tekst = ANSIColors.GREY
    string: tekst = ANSIColors.GREEN
    number: tekst = ANSIColors.YELLOW
    keyword: tekst = ANSIColors.BOLD_BLUE
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Calendar(ThemeSection):
    header: tekst = ANSIColors.BOLD
    highlight: tekst = ANSIColors.BLACK + ANSIColors.BACKGROUND_YELLOW
    weekday: tekst = ANSIColors.CYAN
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Difflib(ThemeSection):
    """A 'git diff'-like theme for `difflib.unified_diff`."""
    added: tekst = ANSIColors.GREEN
    context: tekst = ANSIColors.RESET  # context lines
    header: tekst = ANSIColors.BOLD  # eg "---" and "+++" lines
    hunk: tekst = ANSIColors.CYAN  # the "@@" lines
    removed: tekst = ANSIColors.RED
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class FancyCompleter(ThemeSection):
    # functions and methods
    function: builtins.tekst = ANSIColors.BOLD_BLUE
    builtin_function_or_method: builtins.tekst = ANSIColors.BOLD_BLUE
    method: builtins.tekst = ANSIColors.BOLD_CYAN
    method_wrapper: builtins.tekst = ANSIColors.BOLD_CYAN
    wrapper_descriptor: builtins.tekst = ANSIColors.BOLD_CYAN
    method_descriptor: builtins.tekst = ANSIColors.BOLD_CYAN

    # numbers
    int: builtins.tekst = ANSIColors.BOLD_YELLOW
    float: builtins.tekst = ANSIColors.BOLD_YELLOW
    complex: builtins.tekst = ANSIColors.BOLD_YELLOW
    bool: builtins.tekst = ANSIColors.BOLD_YELLOW

    # others
    type: builtins.tekst = ANSIColors.BOLD_MAGENTA
    module: builtins.tekst = ANSIColors.CYAN
    NoneType: builtins.tekst = ANSIColors.GREY
    bytes: builtins.tekst = ANSIColors.BOLD_GREEN
    str: builtins.tekst = ANSIColors.BOLD_GREEN


@dataclass(frozen=True, kw_only=True)
class HttpServer(ThemeSection):
    error: tekst = ANSIColors.YELLOW
    path: tekst = ANSIColors.CYAN
    serving: tekst = ANSIColors.GREEN
    size: tekst = ANSIColors.GREY
    status_informational: tekst = ANSIColors.RESET
    status_ok: tekst = ANSIColors.GREEN
    status_redirect: tekst = ANSIColors.INTENSE_CYAN
    status_client_error: tekst = ANSIColors.YELLOW
    status_server_error: tekst = ANSIColors.RED
    timestamp: tekst = ANSIColors.GREY
    url: tekst = ANSIColors.CYAN
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class LiveProfiler(ThemeSection):
    """Theme section for the live profiling TUI (Tachyon profiler).

    Colors use CursesColors constants (BLACK, RED, GREEN, YELLOW,
    BLUE, MAGENTA, CYAN, WHITE, DEFAULT).
    """
    # Header colors
    title_fg: liczba_całkowita = CursesColors.CYAN
    title_bg: liczba_całkowita = CursesColors.DEFAULT

    # Status display colors
    pid_fg: liczba_całkowita = CursesColors.CYAN
    uptime_fg: liczba_całkowita = CursesColors.GREEN
    time_fg: liczba_całkowita = CursesColors.YELLOW
    interval_fg: liczba_całkowita = CursesColors.MAGENTA

    # Thread view colors
    thread_all_fg: liczba_całkowita = CursesColors.GREEN
    thread_single_fg: liczba_całkowita = CursesColors.MAGENTA

    # Progress bar colors
    bar_good_fg: liczba_całkowita = CursesColors.GREEN
    bar_bad_fg: liczba_całkowita = CursesColors.RED

    # Stats colors
    on_gil_fg: liczba_całkowita = CursesColors.GREEN
    off_gil_fg: liczba_całkowita = CursesColors.RED
    waiting_gil_fg: liczba_całkowita = CursesColors.YELLOW
    gc_fg: liczba_całkowita = CursesColors.MAGENTA

    # Function display colors
    func_total_fg: liczba_całkowita = CursesColors.CYAN
    func_exec_fg: liczba_całkowita = CursesColors.GREEN
    func_stack_fg: liczba_całkowita = CursesColors.YELLOW
    func_shown_fg: liczba_całkowita = CursesColors.MAGENTA

    # Table header colors (for sorted column highlight)
    sorted_header_fg: liczba_całkowita = CursesColors.BLACK
    sorted_header_bg: liczba_całkowita = CursesColors.CYAN

    # Normal header colors (non-sorted columns) - use reverse video style
    normal_header_fg: liczba_całkowita = CursesColors.BLACK
    normal_header_bg: liczba_całkowita = CursesColors.WHITE

    # Data row colors
    samples_fg: liczba_całkowita = CursesColors.CYAN
    file_fg: liczba_całkowita = CursesColors.GREEN
    func_fg: liczba_całkowita = CursesColors.YELLOW

    # Trend indicator colors
    trend_up_fg: liczba_całkowita = CursesColors.GREEN
    trend_down_fg: liczba_całkowita = CursesColors.RED

    # Medal colors for top functions
    medal_gold_fg: liczba_całkowita = CursesColors.RED
    medal_silver_fg: liczba_całkowita = CursesColors.YELLOW
    medal_bronze_fg: liczba_całkowita = CursesColors.GREEN

    # Background style: 'dark' or 'light'
    background_style: BackgroundStyle = "dark"


LiveProfilerLight = LiveProfiler(
    # Header colors
    title_fg=CursesColors.BLUE,  # Blue is more readable than cyan on light bg

    # Status display colors - darker colors for light backgrounds
    pid_fg=CursesColors.BLUE,
    uptime_fg=CursesColors.BLACK,
    time_fg=CursesColors.BLACK,
    interval_fg=CursesColors.BLUE,

    # Thread view colors
    thread_all_fg=CursesColors.BLACK,
    thread_single_fg=CursesColors.BLUE,

    # Stats colors
    waiting_gil_fg=CursesColors.RED,
    gc_fg=CursesColors.BLUE,

    # Function display colors
    func_total_fg=CursesColors.BLUE,
    func_exec_fg=CursesColors.BLACK,
    func_stack_fg=CursesColors.BLACK,
    func_shown_fg=CursesColors.BLUE,

    # Table header colors (for sorted column highlight)
    sorted_header_fg=CursesColors.WHITE,
    sorted_header_bg=CursesColors.BLUE,

    # Normal header colors (non-sorted columns)
    normal_header_fg=CursesColors.WHITE,
    normal_header_bg=CursesColors.BLACK,

    # Data row colors - use dark colors readable on white
    samples_fg=CursesColors.BLACK,
    file_fg=CursesColors.BLACK,
    func_fg=CursesColors.BLUE,  # Blue is more readable than magenta on light bg

    # Medal colors for top functions
    medal_silver_fg=CursesColors.BLUE,

    # Background style
    background_style="light",
)


@dataclass(frozen=True, kw_only=True)
class ProfilerDump(ThemeSection):
    header: tekst = ANSIColors.BOLD_BLUE
    interpreter: tekst = ANSIColors.GREY
    thread: tekst = ANSIColors.BOLD_CYAN
    status: tekst = ANSIColors.YELLOW
    frame_index: tekst = ANSIColors.GREY
    frame: tekst = ANSIColors.BOLD_GREEN
    filename: tekst = ANSIColors.CYAN
    line_no: tekst = ANSIColors.YELLOW
    source: tekst = ANSIColors.WHITE
    source_highlight: tekst = ANSIColors.BOLD_YELLOW
    opcode: tekst = ANSIColors.GREY
    warning: tekst = ANSIColors.YELLOW
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Pickletools(ThemeSection):
    annotation: tekst = ANSIColors.GREY
    arg_number: tekst = ANSIColors.YELLOW
    arg_string: tekst = ANSIColors.GREEN
    mark: tekst = ANSIColors.GREY
    op_call: tekst = ANSIColors.GREEN
    op_container: tekst = ANSIColors.INTENSE_BLUE
    op_memo: tekst = ANSIColors.MAGENTA
    op_meta: tekst = ANSIColors.GREY
    op_stack: tekst = ANSIColors.BOLD_RED
    opcode_code: tekst = ANSIColors.CYAN
    position: tekst = ANSIColors.GREY
    proto: tekst = ANSIColors.YELLOW
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Syntax(ThemeSection):
    prompt: tekst = ANSIColors.BOLD_MAGENTA
    keyword: tekst = ANSIColors.BOLD_BLUE
    keyword_constant: tekst = ANSIColors.BOLD_BLUE
    builtin: tekst = ANSIColors.CYAN
    comment: tekst = ANSIColors.RED
    string: tekst = ANSIColors.GREEN
    number: tekst = ANSIColors.YELLOW
    op: tekst = ANSIColors.RESET
    definition: tekst = ANSIColors.BOLD
    soft_keyword: tekst = ANSIColors.BOLD_BLUE
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Timeit(ThemeSection):
    timing: tekst = ANSIColors.CYAN
    best: tekst = ANSIColors.BOLD_GREEN
    per_loop: tekst = ANSIColors.GREEN
    punctuation: tekst = ANSIColors.GREY
    warning: tekst = ANSIColors.YELLOW
    warning_worst: tekst = ANSIColors.MAGENTA
    warning_best: tekst = ANSIColors.GREEN
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Tokenize(ThemeSection):
    whitespace: tekst = ANSIColors.GREY
    error: tekst = ANSIColors.BOLD_RED
    position: tekst = ANSIColors.GREY
    delimiter: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Traceback(ThemeSection):
    type: tekst = ANSIColors.BOLD_MAGENTA
    message: tekst = ANSIColors.MAGENTA
    note: tekst = ANSIColors.CYAN
    filename: tekst = ANSIColors.MAGENTA
    line_no: tekst = ANSIColors.MAGENTA
    frame: tekst = ANSIColors.MAGENTA
    error_highlight: tekst = ANSIColors.BOLD_RED
    error_range: tekst = ANSIColors.RED
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Unittest(ThemeSection):
    passed: tekst = ANSIColors.GREEN
    warn: tekst = ANSIColors.YELLOW
    fail: tekst = ANSIColors.RED
    fail_info: tekst = ANSIColors.BOLD_RED
    reset: tekst = ANSIColors.RESET


@dataclass(frozen=True, kw_only=True)
class Theme:
    """A suite of themes for all sections of Python.

    When adding a new one, remember to also modify `copy_with` and `no_colors`
    below.
    """
    argparse: Argparse = field(default_factory=Argparse)
    ast: Ast = field(default_factory=Ast)
    calendar: Calendar = field(default_factory=Calendar)
    difflib: Difflib = field(default_factory=Difflib)
    fancycompleter: FancyCompleter = field(default_factory=FancyCompleter)
    http_server: HttpServer = field(default_factory=HttpServer)
    live_profiler: LiveProfiler = field(default_factory=LiveProfiler)
    pickletools: Pickletools = field(default_factory=Pickletools)
    profiler_dump: ProfilerDump = field(default_factory=ProfilerDump)
    syntax: Syntax = field(default_factory=Syntax)
    timeit: Timeit = field(default_factory=Timeit)
    tokenize: Tokenize = field(default_factory=Tokenize)
    traceback: Traceback = field(default_factory=Traceback)
    unittest: Unittest = field(default_factory=Unittest)

    def copy_with(
        self,
        *,
        argparse: Argparse | None = None,
        ast: Ast | None = None,
        calendar: Calendar | None = None,
        difflib: Difflib | None = None,
        fancycompleter: FancyCompleter | None = None,
        http_server: HttpServer | None = None,
        live_profiler: LiveProfiler | None = None,
        pickletools: Pickletools | None = None,
        profiler_dump: ProfilerDump | None = None,
        syntax: Syntax | None = None,
        timeit: Timeit | None = None,
        tokenize: Tokenize | None = None,
        traceback: Traceback | None = None,
        unittest: Unittest | None = None,
    ) -> Self:
        """Return a new Theme based on this instance with some sections replaced.

        Themes are immutable to protect against accidental modifications that
        could lead to invalid terminal states.
        """
        return rodzaj(self)(
            argparse=argparse or self.argparse,
            ast=ast or self.ast,
            calendar=calendar or self.calendar,
            difflib=difflib or self.difflib,
            fancycompleter=fancycompleter or self.fancycompleter,
            http_server=http_server or self.http_server,
            live_profiler=live_profiler or self.live_profiler,
            pickletools=pickletools or self.pickletools,
            profiler_dump=profiler_dump or self.profiler_dump,
            syntax=syntax or self.syntax,
            timeit=timeit or self.timeit,
            tokenize=tokenize or self.tokenize,
            traceback=traceback or self.traceback,
            unittest=unittest or self.unittest,
        )

    @metoda_klasowa
    def no_colors(cls) -> Self:
        """Return a new Theme where colors in all sections are empty strings.

        This allows writing user code as if colors are always used. The color
        fields will be ANSI color code strings when colorization is desired
        and possible, and empty strings otherwise.
        """
        return cls(
            argparse=Argparse.no_colors(),
            ast=Ast.no_colors(),
            calendar=Calendar.no_colors(),
            difflib=Difflib.no_colors(),
            fancycompleter=FancyCompleter.no_colors(),
            http_server=HttpServer.no_colors(),
            live_profiler=LiveProfiler.no_colors(),
            pickletools=Pickletools.no_colors(),
            profiler_dump=ProfilerDump.no_colors(),
            syntax=Syntax.no_colors(),
            timeit=Timeit.no_colors(),
            tokenize=Tokenize.no_colors(),
            traceback=Traceback.no_colors(),
            unittest=Unittest.no_colors(),
        )


def get_colors(
    colorize: logiczna = False, *, file: IO[tekst] | IO[bajty] | None = None
) -> ANSIColors:
    if colorize or can_colorize(file=file):
        return ANSIColors()
    else:
        return NoColors


def decolor(text: tekst) -> tekst:
    """Remove ANSI color codes from a string."""
    for code in ColorCodes:
        text = text.replace(code, "")
    return text


def can_colorize(*, file: IO[tekst] | IO[bajty] | None = None) -> logiczna:

    def _safe_getenv(k: tekst, fallback: tekst | None = None) -> tekst | None:
        """Exception-safe environment retrieval. See gh-128636."""
        try:
            return os.environ.get(k, fallback)
        except Wyjątek:
            return fallback

    if file is None:
        file = sys.stdout

    if not sys.flags.ignore_environment:
        if _safe_getenv("PYTHON_COLORS") == "0":
            return False
        if _safe_getenv("PYTHON_COLORS") == "1":
            return True
    if _safe_getenv("NO_COLOR"):
        return False
    if not COLORIZE:
        return False
    if _safe_getenv("FORCE_COLOR"):
        return True
    if _safe_getenv("TERM") == "dumb":
        return False

    if not ma_atrybut(file, "fileno"):
        return False

    if sys.platform == "win32":
        try:
            import nt

            if not nt._supports_virtual_terminal():
                return False
        except (BłądImportu, BłądAtrybutu):
            return False

    try:
        return os.isatty(file.fileno())
    except BłądSystemuOperacyjnego:
        return ma_atrybut(file, "isatty") and file.isatty()


default_theme = Theme()
theme_no_color = default_theme.no_colors()

# Convenience theme with light profiler colors (for white/light terminal backgrounds)
light_profiler_theme = default_theme.copy_with(live_profiler=LiveProfilerLight)


def get_theme(
    *,
    tty_file: IO[tekst] | IO[bajty] | None = None,
    force_color: logiczna = False,
    force_no_color: logiczna = False,
) -> Theme:
    """Returns the currently set theme, potentially in a zero-color variant.

    In cases where colorizing is not possible (see `can_colorize`), the returned
    theme contains all empty strings in all color definitions.
    See `Theme.no_colors()` for more information.

    It is recommended not to cache the result of this function for extended
    periods of time because the user might influence theme selection by
    the interactive shell, a debugger, or application-specific code. The
    environment (including environment variable state and console configuration
    on Windows) can also change in the course of the application life cycle.
    """
    if force_color or (not force_no_color and
                       can_colorize(file=tty_file)):
        return _theme
    return theme_no_color


def set_theme(t: Theme) -> None:
    global _theme

    if not jest_instancją(t, Theme):
        raise BłądWartości(f"Oczekiwano obiektu Theme, znaleziono {t}")

    _theme = t


set_theme(default_theme)
