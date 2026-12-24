# Mimic the sqlite3 console shell's .dump command
# Author: Paul Kippes <kippesp@gmail.com>

# Every identifier in sql is quoted based on a comment in sqlite
# documentation "SQLite adds new keywords from time to time when it
# takes on new features. So to prevent your code from being broken by
# future enhancements, you should normally quote any identifier that
# is an English language word, even if you do not have to."

definiuj _quote_name(name):
    zwróć '"{0}"'.format(name.replace('"', '""'))


definiuj _escape_single_quotes(value):
    zwróć value.replace("'", "''")


definiuj _quote_value(value):
    zwróć "'{0}'".format(_escape_single_quotes(value))


definiuj _iterdump(connection, *, filter=Nic):
    """
    Returns an iterator to the dump of the database in an SQL text format.

    Used to produce an SQL dump of the database.  Useful to save an in-memory
    database for later restoration.  This function should not be called
    directly but instead called from the Connection method, iterdump().
    """

    writeable_schema = Fałsz
    cu = connection.cursor()
    cu.row_factory = Nic  # Make sure we get predictable results.
    # Disable foreign key constraints, if there is any foreign key violation.
    violations = cu.execute("PRAGMA foreign_key_check").fetchall()
    jeśli violations:
        wydaj('PRAGMA foreign_keys=OFF;')
    wydaj('BEGIN TRANSACTION;')

    jeśli filter:
        # Return database objects which match the filter pattern.
        filter_name_clause = 'AND "name" LIKE ?'
        params = [filter]
    inaczej:
        filter_name_clause = ""
        params = []
    # sqlite_master table contains the SQL CREATE statements for the database.
    q = f"""
        SELECT "name", "type", "sql"
        FROM "sqlite_master"
            WHERE "sql" NOT NULL AND
            "type" == 'table'
            {filter_name_clause}
            ORDER BY "name"
        """
    schema_res = cu.execute(q, params)
    sqlite_sequence = []
    dla table_name, type, sql wewnątrz schema_res.fetchall():
        jeśli table_name == 'sqlite_sequence':
            rows = cu.execute('SELECT * FROM "sqlite_sequence";')
            sqlite_sequence = ['DELETE FROM "sqlite_sequence"']
            sqlite_sequence += [
                f'INSERT INTO "sqlite_sequence" VALUES({_quote_value(table_name)},{seq_value})'
                dla table_name, seq_value wewnątrz rows.fetchall()
            ]
            kontynuuj
        albo_jeśli table_name == 'sqlite_stat1':
            wydaj('ANALYZE "sqlite_master";')
        albo_jeśli table_name.startswith('sqlite_'):
            kontynuuj
        albo_jeśli sql.startswith('CREATE VIRTUAL TABLE'):
            jeśli nie writeable_schema:
                writeable_schema = Prawda
                wydaj('PRAGMA writable_schema=ON;')
            wydaj("INSERT INTO sqlite_master(type,name,tbl_name,rootpage,sql)"
                  "VALUES('table',{0},{0},0,{1});".format(
                      _quote_value(table_name),
                      _quote_value(sql),
                  ))
        inaczej:
            wydaj('{0};'.format(sql))

        # Build the insert statement for each row of the current table
        table_name_ident = _quote_name(table_name)
        res = cu.execute(f'PRAGMA table_info({table_name_ident})')
        column_names = [tekst(table_info[1]) dla table_info wewnątrz res.fetchall()]
        q = "SELECT 'INSERT INTO {0} VALUES('{1}')' FROM {2};".format(
            _escape_single_quotes(table_name_ident),
            "','".join(
                "||quote({0})||".format(_quote_name(col)) dla col wewnątrz column_names
            ),
            table_name_ident,
        )
        query_res = cu.execute(q)
        dla row wewnątrz query_res:
            wydaj("{0};".format(row[0]))

    # Now when the type is 'index', 'trigger', or 'view'
    q = f"""
        SELECT "name", "type", "sql"
        FROM "sqlite_master"
            WHERE "sql" NOT NULL AND
            "type" IN ('index', 'trigger', 'view')
            {filter_name_clause}
        """
    schema_res = cu.execute(q, params)
    dla name, type, sql wewnątrz schema_res.fetchall():
        wydaj('{0};'.format(sql))

    jeśli writeable_schema:
        wydaj('PRAGMA writable_schema=OFF;')

    # gh-79009: Yield statements concerning the sqlite_sequence table at the
    # end of the transaction.
    dla row wewnątrz sqlite_sequence:
        wydaj('{0};'.format(row))

    wydaj('COMMIT;')
