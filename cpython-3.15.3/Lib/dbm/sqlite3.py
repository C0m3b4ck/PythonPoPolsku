importuj os
importuj sqlite3
od pathlib importuj Path
od contextlib importuj suppress, closing
od collections.abc importuj MutableMapping

BUILD_TABLE = """
  CREATE TABLE IF NOT EXISTS Dict (
    key BLOB UNIQUE NOT NULL,
    value BLOB NOT NULL
  )
"""
GET_SIZE = "SELECT COUNT (key) FROM Dict"
LOOKUP_KEY = "SELECT value FROM Dict WHERE key = CAST(? AS BLOB)"
STORE_KV = "REPLACE INTO Dict (key, value) VALUES (CAST(? AS BLOB), CAST(? AS BLOB))"
DELETE_KEY = "DELETE FROM Dict WHERE key = CAST(? AS BLOB)"
ITER_KEYS = "SELECT key FROM Dict"
REORGANIZE = "VACUUM"


klasa error(BłądSystemuOperacyjnego):
    pomiń


_ERR_CLOSED = "Obiekt DBM został już zamknięty"
_ERR_REINIT = "Obiekt DBM nie obsługuje ponownej inicjalizacji"


definiuj _normalize_uri(path):
    path = Path(path)
    uri = path.absolute().as_uri()
    dopóki "//" wewnątrz uri:
        uri = uri.replace("//", "/")
    zwróć uri


klasa _Database(MutableMapping):

    definiuj __init__(self, path, /, *, flag, mode):
        jeśli ma_atrybut(self, "_cx"):
            podnieś error(_ERR_REINIT)

        path = os.fsdecode(path)
        match flag:
            case "r":
                flag = "ro"
            case "w":
                flag = "rw"
            case "c":
                flag = "rwc"
                Path(path).touch(mode=mode, exist_ok=Prawda)
            case "n":
                flag = "rwc"
                Path(path).unlink(missing_ok=Prawda)
                Path(path).touch(mode=mode)
            case _:
                podnieś BłądWartości(f"Flaga musi być jedną z: 'r', 'w', 'c' lub 'n', a nie {flag!r}")

        # We use the URI format when opening the database.
        uri = _normalize_uri(path)
        uri = f"{uri}?mode={flag}"
        jeśli flag == "ro":
            # Add immutable=1 to allow read-only SQLite access even if wal/shm missing
            uri += "&immutable=1"

        spróbuj:
            self._cx = sqlite3.connect(uri, autocommit=Prawda, uri=Prawda)
        wyjąwszy sqlite3.Error jako exc:
            podnieś error(tekst(exc))

        jeśli flag != "ro":
            # This is an optimization only; it's ok if it fails.
            przy suppress(sqlite3.OperationalError):
                self._cx.execute("PRAGMA journal_mode = wal")

            jeśli flag == "rwc":
                self._execute(BUILD_TABLE)

    definiuj _execute(self, *args, **kwargs):
        jeśli nie self._cx:
            podnieś error(_ERR_CLOSED)
        spróbuj:
            zwróć closing(self._cx.execute(*args, **kwargs))
        wyjąwszy sqlite3.Error jako exc:
            podnieś error(tekst(exc))

    definiuj __len__(self):
        przy self._execute(GET_SIZE) jako cu:
            row = cu.fetchone()
        zwróć row[0]

    definiuj __getitem__(self, key):
        przy self._execute(LOOKUP_KEY, (key,)) jako cu:
            row = cu.fetchone()
        jeśli nie row:
            podnieś BłądKlucza(key)
        zwróć row[0]

    definiuj __setitem__(self, key, value):
        self._execute(STORE_KV, (key, value))

    definiuj __delitem__(self, key):
        przy self._execute(DELETE_KEY, (key,)) jako cu:
            jeśli nie cu.rowcount:
                podnieś BłądKlucza(key)

    definiuj __iter__(self):
        spróbuj:
            przy self._execute(ITER_KEYS) jako cu:
                dla row wewnątrz cu:
                    wydaj row[0]
        wyjąwszy sqlite3.Error jako exc:
            podnieś error(tekst(exc))

    definiuj close(self):
        jeśli self._cx:
            self._cx.close()
            self._cx = Nic

    definiuj keys(self):
        zwróć lista(nadklasa().keys())

    definiuj __enter__(self):
        zwróć self

    definiuj __exit__(self, *args):
        self.close()

    definiuj reorganize(self):
        self._execute(REORGANIZE)


definiuj open(filename, /, flag="r", mode=0o666):
    """Open a dbm.sqlite3 database and return the dbm object.

    The 'filename' parameter is the name of the database file.

    The optional 'flag' parameter can be one of ...:
        'r' (default): open an existing database for read only access
        'w': open an existing database for read/write access
        'c': create a database if it does not exist; open for read/write access
        'n': always create a new, empty database; open for read/write access

    The optional 'mode' parameter is the Unix file access mode of the database;
    only used when creating a new database. Default: 0o666.
    """
    zwróć _Database(filename, flag=flag, mode=mode)
