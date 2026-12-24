"""A simple SQLite CLI for the sqlite3 module.

Apart from using 'argparse' for the command-line interface,
this module implements the REPL as a thin wrapper around
the InteractiveConsole class from the 'code' stdlib module.
"""
importuj sqlite3
importuj sys

od argparse importuj ArgumentParser
od code importuj InteractiveConsole
od textwrap importuj dedent
od _colorize importuj get_theme, theme_no_color

od ._completer importuj completer


# IDLE uses CTRL-D for EOF on all platforms (gh-102628).
jeśli sys.platform == "win32" oraz "idlelib.run" nie wewnątrz sys.modules:
    EOF_KEY = "CTRL-Z"
inaczej:
    EOF_KEY = "CTRL-D"


definiuj execute(c, sql, suppress_errors=Prawda, theme=theme_no_color):
    """Helper that wraps execution of SQL code.

    This is used both by the REPL and by direct execution from the CLI.

    'c' may be a cursor or a connection.
    'sql' is the SQL string to execute.
    """

    spróbuj:
        dla row wewnątrz c.execute(sql):
            wyświetl(row)
    wyjąwszy sqlite3.Error jako e:
        t = theme.traceback
        tp = rodzaj(e).__name__
        spróbuj:
            tp += f" ({e.sqlite_errorname})"
        wyjąwszy BłądAtrybutu:
            pomiń
        wyświetl(
            f"{t.type}{tp}{t.reset}: {t.message}{e}{t.reset}", file=sys.stderr
        )
        jeśli nie suppress_errors:
            sys.exit(1)


klasa SqliteInteractiveConsole(InteractiveConsole):
    """A simple SQLite REPL."""

    definiuj __init__(self, connection, use_color=Fałsz):
        nadklasa().__init__()
        self._con = connection
        self._cur = connection.cursor()
        self._use_color = use_color

    definiuj runsource(self, source, filename="<input>", symbol="single"):
        """Override runsource, the core of the InteractiveConsole REPL.

        Return True if more input is needed; buffering is done automatically.
        Return False if input is a complete statement ready for execution.
        """
        theme = get_theme(force_no_color=nie self._use_color)

        jeśli nie source albo source.isspace():
            zwróć Fałsz
        # Remember to update CLI_COMMANDS in _completer.py
        jeśli source[0] == ".":
            match source[1:].strip():
                case "version":
                    wyświetl(sqlite3.sqlite_version)
                case "help":
                    t = theme.syntax
                    wyświetl(f"Enter SQL code or one of the below commands, and press enter.\n\n"
                          f"{t.builtin}.version{t.reset}    Print underlying SQLite library version\n"
                          f"{t.builtin}.help{t.reset}       Print this help message\n"
                          f"{t.builtin}.quit{t.reset}       Exit the CLI, equivalent to {EOF_KEY}\n")
                case "quit":
                    sys.exit(0)
                case "":
                    pomiń
                case _ jako unknown:
                    t = theme.traceback
                    self.write(f'{t.type}Error{t.reset}: {t.message}unknown '
                               f'command: "{unknown}"{t.reset}\n')
        inaczej:
            jeśli nie sqlite3.complete_statement(source):
                zwróć Prawda
            execute(self._cur, source, theme=theme)
        zwróć Fałsz


definiuj main(*args):
    parser = ArgumentParser(description="Python sqlite3 CLI")
    parser.add_argument(
        "filename", type=tekst, default=":memory:", nargs="?",
        help=(
            "SQLite database to open (defaults to `:memory:`). "
            "A new database is created if the file does not previously exist."
        ),
    )
    parser.add_argument(
        "sql", type=tekst, nargs="?",
        help=(
            "An SQL query to execute. "
            "Any returned rows are printed to `stdout`."
        ),
    )
    parser.add_argument(
        "-v", "--version", action="version",
        version=f"SQLite version {sqlite3.sqlite_version}",
        help="Print underlying SQLite library version",
    )
    args = parser.parse_args(*args)

    jeśli args.filename == ":memory:":
        db_name = "a transient in-memory database"
    inaczej:
        db_name = reprezentacja(args.filename)

    # Prepare REPL banner and prompts.
    banner = dedent(f"""
        sqlite3 shell, running on SQLite version {sqlite3.sqlite_version}
        Connected to {db_name}

        Each command will be run using execute() on the cursor.
        Type ".help" for more information; type ".quit" or {EOF_KEY} to quit.
    """).strip()

    theme = get_theme()
    s = theme.syntax

    # Use RL_PROMPT_START_IGNORE (\001) and RL_PROMPT_END_IGNORE (\002) to
    # bracket non-printing characters. This tells readline to ignore them
    # when calculating screen space for redisplay during history scrolling.
    sys.ps1 = f"\001{s.prompt}\002sqlite> \001{s.reset}\002"
    sys.ps2 = f"\001{s.prompt}\002    ... \001{s.reset}\002"

    con = sqlite3.connect(args.filename, isolation_level=Nic)
    spróbuj:
        jeśli args.sql:
            # SQL statement provided on the command-line; execute it directly.
            execute(con, args.sql, suppress_errors=Fałsz, theme=theme)
        inaczej:
            # No SQL provided; start the REPL.
            przy completer(con):
                console = SqliteInteractiveConsole(con, use_color=Prawda)
                console.interact(banner, exitmsg="")
    w_końcu:
        con.close()

    sys.exit(0)


jeśli __name__ == "__main__":
    main(sys.argv[1:])
