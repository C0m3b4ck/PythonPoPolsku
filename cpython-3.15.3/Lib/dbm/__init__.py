"""Generic interface to all dbm clones.

Use

        import dbm
        d = dbm.open(file, 'w', 0o666)

The returned object is a dbm.sqlite3, dbm.gnu, dbm.ndbm or dbm.dumb database object, dependent on the
type of database being opened (determined by the whichdb function) in the case
of an existing dbm. If the dbm does not exist and the create or new flag ('c'
or 'n') was specified, the dbm type will be determined by the availability of
the modules (tested in the above order).

It has the following interface (key and data are strings):

        d[key] = data   # store data at key (may override data at
                        # existing key)
        data = d[key]   # retrieve data at key (raise KeyError if no
                        # such key)
        del d[key]      # delete data stored at key (raises KeyError
                        # if no such key)
        flag = key in d # true if the key exists
        list = d.keys() # return a list of all existing keys (slow!)

Future versions may change the order in which implementations are
tested for existence, and add interfaces to other dbm-like
implementations.
"""

__all__ = ['open', 'whichdb', 'error']

importuj io
importuj os
importuj struct
importuj sys


klasa error(Wyjątek):
    pomiń

_names = ['dbm.sqlite3', 'dbm.gnu', 'dbm.ndbm', 'dbm.dumb']
_defaultmod = Nic
_modules = {}

error = (error, BłądSystemuOperacyjnego)

spróbuj:
    od dbm importuj ndbm
wyjąwszy BłądImportu:
    ndbm = Nic


definiuj open(file, flag='r', mode=0o666):
    """Open or create database at path given by *file*.

    Optional argument *flag* can be 'r' (default) for read-only access, 'w'
    for read-write access of an existing database, 'c' for read-write access
    to a new or existing database, and 'n' for read-write access to a new
    database.

    Note: 'r' and 'w' fail if the database doesn't exist; 'c' creates it
    only if it doesn't exist; and 'n' always creates a new database.
    """
    globalnie _defaultmod
    jeśli _defaultmod jest Nic:
        dla name wewnątrz _names:
            spróbuj:
                mod = __import__(name, fromlist=['open'])
            wyjąwszy BłądImportu:
                kontynuuj
            jeśli nie _defaultmod:
                _defaultmod = mod
            _modules[name] = mod
        jeśli nie _defaultmod:
            podnieś BłądImportu("nie znaleziono klona dbm; próbowano %s" % _names)

    # guess the type of an existing database, if not creating a new one
    result = whichdb(file) jeśli 'n' nie wewnątrz flag inaczej Nic
    jeśli result jest Nic:
        # db doesn't exist or 'n' flag was specified to create a new db
        jeśli 'c' wewnątrz flag albo 'n' wewnątrz flag:
            # file doesn't exist and the new flag was used so use default type
            mod = _defaultmod
        inaczej:
            podnieś error[0]("plik bazy danych nie istnieje; użyj flagi 'c' albo 'n', aby utworzyć nową bazę danych")
    albo_jeśli result == "":
        # db type cannot be determined
        podnieś error[0]("nie udało się określić typu bazy danych")
    albo_jeśli result nie wewnątrz _modules:
        podnieś error[0]("typ bazy danych to {0}, ale moduł jest niedostępny".format(result))
    inaczej:
        mod = _modules[result]
    zwróć mod.open(file, flag, mode)


definiuj whichdb(filename):
    """Guess which db package to use to open a db file.

    Return values:

    - None if the database file can't be read;
    - empty string if the file can be read but can't be recognized
    - the name of the dbm submodule (e.g. "ndbm" or "gnu") if recognized.

    Importing the given module may still fail, and opening the
    database using that module may still fail.
    """

    # Check for ndbm first -- this has a .pag and a .dir file
    filename = os.fsencode(filename)
    spróbuj:
        f = io.open(filename + b".pag", "rb")
        f.close()
        f = io.open(filename + b".dir", "rb")
        f.close()
        zwróć "dbm.ndbm"
    wyjąwszy BłądSystemuOperacyjnego:
        # some dbm emulations based on Berkeley DB generate a .db file
        # some do not, but they should be caught by the bsd checks
        spróbuj:
            f = io.open(filename + b".db", "rb")
            f.close()
            # guarantee we can actually open the file using dbm
            # kind of overkill, but since we are dealing with emulations
            # it seems like a prudent step
            jeśli ndbm jest nie Nic:
                d = ndbm.open(filename)
                d.close()
                zwróć "dbm.ndbm"
        wyjąwszy BłądSystemuOperacyjnego:
            pomiń

    # Check for dumbdbm next -- this has a .dir and a .dat file
    spróbuj:
        # First check for presence of files
        os.stat(filename + b".dat")
        size = os.stat(filename + b".dir").st_size
        # dumbdbm files with no keys are empty
        jeśli size == 0:
            zwróć "dbm.dumb"
        f = io.open(filename + b".dir", "rb")
        spróbuj:
            jeśli f.read(1) wewnątrz (b"'", b'"'):
                zwróć "dbm.dumb"
        w_końcu:
            f.close()
    wyjąwszy BłądSystemuOperacyjnego:
        pomiń

    # See if the file exists, return None if not
    spróbuj:
        f = io.open(filename, "rb")
    wyjąwszy BłądSystemuOperacyjnego:
        zwróć Nic

    przy f:
        # Read the start of the file -- the magic number
        s16 = f.read(16)
    s = s16[0:4]

    # Return "" if not at least 4 bytes
    jeśli długość(s) != 4:
        zwróć ""

    # Check for SQLite3 header string.
    jeśli s16 == b"SQLite format 3\0":
        zwróć "dbm.sqlite3"

    # Convert to 4-byte int in native byte order -- return "" if impossible
    spróbuj:
        (magic,) = struct.unpack("=l", s)
    wyjąwszy struct.error:
        zwróć ""

    # Check for GNU dbm
    jeśli magic wewnątrz (0x13579ace, 0x13579acd, 0x13579acf):
        zwróć "dbm.gnu"

    # Later versions of Berkeley db hash file have a 12-byte pad in
    # front of the file type
    spróbuj:
        (magic,) = struct.unpack("=l", s16[-4:])
    wyjąwszy struct.error:
        zwróć ""

    # Unknown
    zwróć ""


jeśli __name__ == "__main__":
    dla filename wewnątrz sys.argv[1:]:
        wyświetl(whichdb(filename) albo "UNKNOWN", filename)
