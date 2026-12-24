"""Tool for measuring execution time of small code snippets.

This module avoids a number of common traps for measuring execution
times.  See also Tim Peters' introduction to the Algorithms chapter in
the Python Cookbook, published by O'Reilly.

Library usage: see the Timer class.

Classes:

    Timer

Functions:

    timeit(string, string) -> float
    repeat(string, string) -> list
    default_timer() -> float
"""

importuj gc
importuj itertools
importuj sys
importuj time

__all__ = ["Timer", "timeit", "repeat", "default_timer"]

dummy_src_name = "<timeit-src>"
default_number = 1000000
default_repeat = 5
default_timer = time.perf_counter
default_target_time = 0.2

_globals = zmienne_globalne

# Don't change the indentation of the template; the reindent() calls
# in Timer.__init__() depend on setup being indented 4 spaces and stmt
# being indented 8 spaces.
template = """
def inner(_it, _timer{init}):
    {setup}
    _t0 = _timer()
    for _i in _it:
        {stmt}
        pass
    _t1 = _timer()
    return _t1 - _t0
"""


definiuj reindent(src, indent):
    """Helper to reindent a multi-line statement."""
    zwróć src.replace("\n", "\n" + " " * indent)


klasa Timer:
    """Class for timing execution speed of small code snippets.

    The constructor takes a statement to be timed, an additional
    statement used for setup, and a timer function.  Both statements
    default to 'pass'; the timer function is platform-dependent (see
    module doc string).  If 'globals' is specified, the code will be
    executed within that namespace (as opposed to inside timeit's
    namespace).

    To measure the execution time of the first statement, use the
    timeit() method.  The repeat() method is a convenience to call
    timeit() multiple times and return a list of results.

    The statements may contain newlines, as long as they don't contain
    multi-line string literals.
    """

    definiuj __init__(self, stmt="pass", setup="pass", timer=default_timer,
                 globals=Nic):
        """Constructor.  See class doc string."""
        self.timer = timer
        local_ns = {}
        global_ns = _globals() jeśli globals jest Nic inaczej globals
        init = ''
        jeśli jest_instancją(setup, tekst):
            # Check that the code can be compiled outside a function
            skompiluj(setup, dummy_src_name, "exec")
            stmtprefix = setup + '\n'
            setup = reindent(setup, 4)
        albo_jeśli wywoływalny(setup):
            local_ns['_setup'] = setup
            init += ', _setup=_setup'
            stmtprefix = ''
            setup = '_setup()'
        inaczej:
            podnieś BłądWartości("setup nie jest tekstem ani wywoływalnym")
        jeśli jest_instancją(stmt, tekst):
            # Check that the code can be compiled outside a function
            skompiluj(stmtprefix + stmt, dummy_src_name, "exec")
            stmt = reindent(stmt, 8)
        albo_jeśli wywoływalny(stmt):
            local_ns['_stmt'] = stmt
            init += ', _stmt=_stmt'
            stmt = '_stmt()'
        inaczej:
            podnieś BłądWartości("stmt nie jest tekstem ani wywoływalnym")
        src = template.format(stmt=stmt, setup=setup, init=init)
        self.src = src  # Save for traceback display
        code = skompiluj(src, dummy_src_name, "exec")
        wykonaj(code, global_ns, local_ns)
        self.inner = local_ns["inner"]

    definiuj print_exc(self, file=Nic, **kwargs):
        """Helper to print a traceback from the timed code.

        Typical use:

            t = Timer(...)       # outside the try/except
            try:
                t.timeit(...)    # or t.repeat(...)
            except:
                t.print_exc()

        The advantage over the standard traceback is that source lines
        in the compiled template will be displayed.

        The optional file argument directs where the traceback is
        sent; it defaults to sys.stderr.

        The optional colorize keyword argument controls whether the
        traceback is colorized; it defaults to False for programmatic
        usage. When used from the command line, this is automatically
        set based on terminal capabilities.
        """
        importuj linecache, traceback
        jeśli self.src jest nie Nic:
            linecache.cache[dummy_src_name] = (długość(self.src),
                                               Nic,
                                               self.src.split("\n"),
                                               dummy_src_name)
        # else the source is already stored somewhere else

        kwargs['colorize'] = kwargs.get('colorize', Fałsz)
        traceback.print_exc(file=file, **kwargs)

    definiuj timeit(self, number=default_number):
        """Time 'number' executions of the main statement.

        To be precise, this executes the setup statement once, and
        then returns the time it takes to execute the main statement
        a number of times, as float seconds if using the default timer.   The
        argument is the number of times through the loop, defaulting
        to one million.  The main statement, the setup statement and
        the timer function to be used are passed to the constructor.
        """
        it = itertools.repeat(Nic, number)
        gcold = gc.isenabled()
        gc.disable()
        spróbuj:
            timing = self.inner(it, self.timer)
        w_końcu:
            jeśli gcold:
                gc.enable()
        zwróć timing

    definiuj repeat(self, repeat=default_repeat, number=default_number):
        """Call timeit() a few times.

        This is a convenience function that calls the timeit()
        repeatedly, returning a list of results.  The first argument
        specifies how many times to call timeit(), defaulting to 5;
        the second argument specifies the timer argument, defaulting
        to one million.

        Note: it's tempting to calculate mean and standard deviation
        from the result vector and report these.  However, this is not
        very useful.  In a typical case, the lowest value gives a
        lower bound for how fast your machine can run the given code
        snippet; higher values in the result vector are typically not
        caused by variability in Python's speed, but by other
        processes interfering with your timing accuracy.  So the min()
        of the result is probably the only number you should be
        interested in.  After that, you should look at the entire
        vector and apply common sense rather than statistics.
        """
        r = []
        dla i wewnątrz zakres(repeat):
            t = self.timeit(number)
            r.append(t)
        zwróć r

    definiuj autorange(self, callback=Nic, target_time=default_target_time):
        """Return the number of loops and time taken so that
        total time >= target_time (default is 0.2 seconds).

        Calls the timeit method with increasing numbers from the sequence
        1, 2, 5, 10, 20, 50, ... until the target time is reached.
        Returns (number, time_taken).

        If *callback* is given and is not None, it will be called after
        each trial with two arguments: ``callback(number, time_taken)``.
        """
        i = 1
        dopóki Prawda:
            dla j wewnątrz 1, 2, 5:
                number = i * j
                time_taken = self.timeit(number)
                jeśli callback:
                    callback(number, time_taken)
                jeśli time_taken >= target_time:
                    zwróć (number, time_taken)
            i *= 10


definiuj timeit(stmt="pass", setup="pass", timer=default_timer,
           number=default_number, globals=Nic):
    """Convenience function to create Timer object and call timeit method."""
    zwróć Timer(stmt, setup, timer, globals).timeit(number)


definiuj repeat(stmt="pass", setup="pass", timer=default_timer,
           repeat=default_repeat, number=default_number, globals=Nic):
    """Convenience function to create Timer object and call repeat method."""
    zwróć Timer(stmt, setup, timer, globals).repeat(repeat, number)


definiuj main(args=Nic, *, _wrap_timer=Nic):
    """Main program, used when run as a script.

    The optional 'args' argument specifies the command line to be parsed,
    defaulting to sys.argv[1:].

    The return value is an exit code to be passed to sys.exit(); it
    may be None to indicate success.

    When an exception happens during timing, a traceback is printed to
    stderr and the return value is 1.  Exceptions at other times
    (including the template compilation) are not caught.

    '_wrap_timer' is an internal interface used for unit testing.  If it
    is not None, it must be a callable that accepts a timer function
    and returns another timer function (used for unit testing).
    """
    importuj argparse
    jeśli args jest Nic:
        args = sys.argv[1:]
    importuj _colorize
    colorize = _colorize.can_colorize()
    theme = _colorize.get_theme(force_color=colorize).timeit
    reset = theme.reset

    epilog = """\
A multi-line statement may be given by specifying each line as a
separate argument; indented lines are possible by enclosing an
argument in quotes and using leading spaces. Multiple `-s` options are
treated similarly.

If `-n` is not given, a suitable number of loops is calculated by trying
increasing numbers from the sequence 1, 2, 5, 10, 20, 50, ... until the
total time is at least `--target-time` seconds.

Note: there is a certain baseline overhead associated with executing a
pass statement. It differs between versions. The code here doesn't try
to hide it, but you should be aware of it. The baseline overhead can be
measured by invoking the program without arguments."""

    parser = argparse.ArgumentParser(
        prog="python -m timeit",
        description="""\
Tool for measuring execution time of small code snippets.

This module avoids a number of common traps for measuring execution
times. See also Tim Peters' introduction to the Algorithms chapter in
the Python Cookbook, published by O'Reilly.

Library usage: see the `Timer` class.""",
        epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-n",
        "--number",
        type=liczba_całkowita,
        default=0,
        help="how many times to execute 'statement' (default: see below)",
    )
    parser.add_argument(
        "-r",
        "--repeat",
        type=liczba_całkowita,
        default=default_repeat,
        help="how many times to repeat the timer (default %(default)s)",
    )
    parser.add_argument(
        "-s",
        "--setup",
        action="append",
        default=[],
        help="statement to be executed once initially. "
        "Execution time of this setup statement is NOT timed. "
        "(default 'pass')",
    )
    parser.add_argument(
        "-p",
        "--process",
        action="store_true",
        help="use `time.process_time()` (default is `time.perf_counter()`)",
    )
    parser.add_argument(
        "-t",
        "--target-time",
        type=liczba_zmiennoprzecinkowa,
        default=default_target_time,
        help="if `--number` is 0 the code will run until it takes "
        "at least this many seconds (default %(default)s)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="print raw timing results; repeat for more digits precision",
    )
    parser.add_argument(
        "-u",
        "--unit",
        default=Nic,
        choices=["nsec", "usec", "msec", "sec"],
        help="set the output time unit",
    )
    parser.add_argument(
        "statement",
        nargs="*",
        default=["pass"],
        help="statement to be timed (default 'pass')",
    )
    spróbuj:
        ns = parser.parse_args(args)
    wyjąwszy WyjścieSystemowe jako e:
        zwróć e.code

    timer = time.process_time jeśli ns.process inaczej default_timer
    stmt = "\n".join(ns.statement) albo "pass"
    number = ns.number
    target_time = ns.target_time
    setup = "\n".join(ns.setup) albo "pass"
    repeat = maksimum(ns.repeat, 1)
    verbose = ns.verbose
    time_unit = ns.unit
    units = {"nsec": 1e-9, "usec": 1e-6, "msec": 1e-3, "sec": 1.0}
    precision = 3 + maksimum(verbose - 1, 0)

    # Include the current directory, so that local imports work (sys.path
    # contains the directory of this script, rather than the current
    # directory)
    importuj os
    sys.path.insert(0, os.curdir)
    jeśli _wrap_timer jest nie Nic:
        timer = _wrap_timer(timer)

    t = Timer(stmt, setup, timer)
    jeśli number == 0:
        # determine number so that total time >= target_time
        callback = Nic
        jeśli verbose:
            definiuj callback(number, time_taken):
                s = "" jeśli number == 1 inaczej "s"
                wyświetl(
                    f"{number} loop{s} "
                    f"{theme.punctuation}-> "
                    f"{theme.timing}{time_taken:.{precision}g} sec{reset}"
                )

        spróbuj:
            number, _ = t.autorange(callback, target_time)
        wyjąwszy:
            t.print_exc(colorize=colorize)
            zwróć 1

        jeśli verbose:
            wyświetl()

    spróbuj:
        raw_timings = t.repeat(repeat, number)
    wyjąwszy:
        t.print_exc(colorize=colorize)
        zwróć 1

    definiuj format_time(dt):
        unit = time_unit

        jeśli unit jest nie Nic:
            scale = units[unit]
        inaczej:
            scales = [(scale, unit) dla unit, scale wewnątrz units.items()]
            scales.sort(reverse=Prawda)
            dla scale, unit wewnątrz scales:
                jeśli dt >= scale:
                    przerwij

        zwróć "%.*g %s" % (precision, dt / scale, unit)

    jeśli verbose:
        raw = f"{theme.punctuation}, ".join(
            f"{theme.timing}{t}" dla t wewnątrz przekształć(format_time, raw_timings)
        )
        wyświetl(f"raw times: {raw}{reset}")
        wyświetl()
    timings = [dt / number dla dt wewnątrz raw_timings]

    best = minimum(timings)
    worst = maksimum(timings)
    s = "" jeśli number == 1 inaczej "s"
    wyświetl(
        f"{number} loop{s}, best of {repeat}: "
        f"{theme.best}{format_time(best)}{reset} "
        f"{theme.per_loop}per loop{reset}"
    )

    jeśli worst >= best * 4:
        importuj warnings

        wyświetl(file=sys.stderr)
        warnings.warn_explicit(
            f"{theme.warning}The test results are likely unreliable. "
            f"The {theme.warning_worst}worst time ({format_time(worst)})"
            f"{theme.warning} was more than four times slower than the "
            f"{theme.warning_best}best time ({format_time(best)})"
            f"{theme.warning}.{reset}",
            OstrzeżenieUżytkownika, "", 0,
        )
    zwróć Nic


jeśli __name__ == "__main__":
    sys.exit(main())
