od _sqlite3 importuj OperationalError
od contextlib importuj contextmanager

spróbuj:
    od _sqlite3 importuj SQLITE_KEYWORDS
wyjąwszy BłądImportu:
    SQLITE_KEYWORDS = ()

CLI_COMMANDS = ('.quit', '.help', '.version')

_completion_matches = []


definiuj _complete(con, text, state):
    globalnie _completion_matches

    jeśli state == 0:
        jeśli text.startswith("."):
            _completion_matches = [
                c + " " dla c wewnątrz CLI_COMMANDS jeśli c.startswith(text)
            ]
        inaczej:
            text_upper = text.upper()
            _completion_matches = [
                c + " " dla c wewnątrz SQLITE_KEYWORDS jeśli c.startswith(text_upper)
            ]

            cursor = con.cursor()
            schemata = krotka(row[1] dla row
                             wewnątrz cursor.execute("PRAGMA database_list"))
            # tables, indexes, triggers, and views
            # escape '_' which can appear in attached database names
            select_clauses = (
                f"""\
                SELECT name || ' ' FROM \"{schema}\".sqlite_master
                WHERE name LIKE REPLACE(:text, '_', '^_') || '%' ESCAPE '^'"""
                dla schema wewnątrz schemata
            )
            _completion_matches.extend(
                row[0]
                dla row wewnątrz cursor.execute(
                    " UNION ".join(select_clauses), {"text": text}
                )
            )
            # columns
            spróbuj:
                select_clauses = (
                    f"""\
                    SELECT pti.name || ' ' FROM "{schema}".sqlite_master AS sm
                    JOIN pragma_table_xinfo(sm.name,'{schema}') AS pti
                    WHERE sm.type='table' AND
                    pti.name LIKE REPLACE(:text, '_', '^_') || '%' ESCAPE '^'"""
                    dla schema wewnątrz schemata
                )
                _completion_matches.extend(
                    row[0]
                    dla row wewnątrz cursor.execute(
                        " UNION ".join(select_clauses), {"text": text}
                    )
                )
            wyjąwszy OperationalError:
                # skip on SQLite<3.16.0 where pragma table-valued function is
                # not supported yet
                pomiń
            # functions
            spróbuj:
                _completion_matches.extend(
                    row[0] dla row wewnątrz cursor.execute("""\
                    SELECT DISTINCT UPPER(name) || '('
                    FROM pragma_function_list()
                    WHERE name NOT IN ('->', '->>') AND
                    name LIKE REPLACE(:text, '_', '^_') || '%' ESCAPE '^'""",
                    {"text": text},
                    )
                )
            wyjąwszy OperationalError:
                # skip on SQLite<3.30.0 where function_list is not supported yet
                pomiń
            # schemata
            text_lower = text.lower()
            _completion_matches.extend(c dla c wewnątrz schemata
                                       jeśli c.lower().startswith(text_lower))
            _completion_matches = posortuj(zbiór(_completion_matches))
    spróbuj:
        zwróć _completion_matches[state]
    wyjąwszy BłądIndeksu:
        zwróć Nic


@contextmanager
definiuj completer(con):
    spróbuj:
        importuj readline
    wyjąwszy BłądImportu:
        wydaj
        zwróć

    old_completer = readline.get_completer()
    definiuj complete(text, state):
        zwróć _complete(con, text, state)
    spróbuj:
        readline.set_completer(complete)
        jeśli readline.backend == "editline":
            # libedit uses "^I" instead of "tab"
            command_string = "bind ^I rl_complete"
        inaczej:
            command_string = "tab: complete"
        readline.parse_and_bind(command_string)
        wydaj
    w_końcu:
        readline.set_completer(old_completer)
