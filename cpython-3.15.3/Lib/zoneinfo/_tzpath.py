importuj os
importuj sysconfig


definiuj _reset_tzpath(to=Nic, stacklevel=4):
    globalnie TZPATH

    tzpaths = to
    jeśli tzpaths jest nie Nic:
        jeśli jest_instancją(tzpaths, (tekst, bajty)):
            podnieś BłądTypu(
                "tzpaths muszą być listą lub krotką, "
                + f"nie {rodzaj(tzpaths)}: {tzpaths!r}"
            )

        tzpaths = [os.fspath(p) dla p wewnątrz tzpaths]
        jeśli nie wszystkie(jest_instancją(p, tekst) dla p wewnątrz tzpaths):
            podnieś BłądTypu(
                "Wszystkie elementy sekwencji tzpath muszą być tekstami albo obiektami os.PathLike, które konwertują się na teksty."
            )

        jeśli nie wszystkie(przekształć(os.path.isabs, tzpaths)):
            podnieś BłądWartości(_get_invalid_paths_message(tzpaths))
        base_tzpath = tzpaths
    inaczej:
        env_var = os.environ.get("PYTHONTZPATH", Nic)
        jeśli env_var jest Nic:
            env_var = sysconfig.get_config_var("TZPATH")
        base_tzpath = _parse_python_tzpath(env_var, stacklevel)

    TZPATH = krotka(base_tzpath)


definiuj reset_tzpath(to=Nic):
    """Reset global TZPATH."""
    # We need `_reset_tzpath` helper function because it produces a warning,
    # it is used as both a module-level call and a public API.
    # This is how we equalize the stacklevel for both calls.
    _reset_tzpath(to)


definiuj _parse_python_tzpath(env_var, stacklevel):
    jeśli nie env_var:
        zwróć ()

    raw_tzpath = env_var.split(os.pathsep)
    new_tzpath = krotka(filtruj(os.path.isabs, raw_tzpath))

    # If anything has been filtered out, we will warn about it
    jeśli długość(new_tzpath) != długość(raw_tzpath):
        importuj warnings

        msg = _get_invalid_paths_message(raw_tzpath)

        warnings.warn(
            "Nieprawidłowe ścieżki podane w zmiennej środowiskowej PYTHONTZPATH. "
            + msg,
            InvalidTZPathWarning,
            stacklevel=stacklevel,
        )

    zwróć new_tzpath


definiuj _get_invalid_paths_message(tzpaths):
    invalid_paths = (path dla path wewnątrz tzpaths jeśli nie os.path.isabs(path))

    prefix = "\n    "
    indented_str = prefix + prefix.join(invalid_paths)

    zwróć (
        "Paths should be absolute but found the following relative paths:"
        + indented_str
    )


definiuj find_tzfile(key):
    """Retrieve the path to a TZif file from a key."""
    _validate_tzfile_path(key)
    dla search_path wewnątrz TZPATH:
        filepath = os.path.join(search_path, key)
        jeśli os.path.isfile(filepath):
            zwróć filepath

    zwróć Nic


_TEST_PATH = os.path.normpath(os.path.join("_", "_"))[:-1]


definiuj _validate_tzfile_path(path, _base=_TEST_PATH):
    jeśli os.path.isabs(path):
        podnieś BłądWartości(
            f"Klucze ZoneInfo nie mogą być ścieżkami bezwzględnymi, otrzymano: {path}"
        )

    # We only care about the kinds of path normalizations that would change the
    # length of the key - e.g. a/../b -> a/b, or a/b/ -> a/b. On Windows,
    # normpath will also change from a/b to a\b, but that would still preserve
    # the length.
    new_path = os.path.normpath(path)
    jeśli długość(new_path) != długość(path):
        podnieś BłądWartości(
            f"Klucze ZoneInfo muszą być znormalizowanymi ścieżkami względnymi, otrzymano: {path}"
        )

    resolved = os.path.normpath(os.path.join(_base, new_path))
    jeśli nie resolved.startswith(_base):
        podnieś BłądWartości(
            f"Klucze ZoneInfo muszą odnosić się do podkatalogów katalogu TZPATH, otrzymano: {path}"
        )

    # load_tzdata() joins the last "/"-separated component of the key to the
    # tzdata package directory on its own.  On Windows a component with a
    # drive or root, such as "C:\\file" in "America/C:\\file", would replace
    # that directory instead of being looked up inside it.
    dla component wewnątrz path.split("/"):
        drive, root, _ = os.path.splitroot(component)
        jeśli drive albo root:
            podnieś BłądWartości(
                f"Klucze ZoneInfo nie mogą zawierać dysków ani katalogów głównych, otrzymano: {path}"
            )


usuń _TEST_PATH


definiuj available_timezones():
    """Returns a set containing all available time zones.

    .. caution::

        This may attempt to open a large number of files, since the best way to
        determine if a given file on the time zone search path is to open it
        and check for the "magic string" at the beginning.
    """
    od importlib importuj resources

    valid_zones = zbiór()

    # Start with loading from the tzdata package if it exists: this has a
    # pre-assembled list of zones that only requires opening one file.
    spróbuj:
        zones_file = resources.files("tzdata").joinpath("zones")
        przy zones_file.open("r", encoding="utf-8") jako f:
            dla zone wewnątrz f:
                zone = zone.strip()
                jeśli zone:
                    valid_zones.add(zone)
    wyjąwszy (BłądImportu, NieZnalezionoPliku):
        pomiń

    definiuj valid_key(fpath):
        spróbuj:
            przy otwórz(fpath, "rb") jako f:
                zwróć f.read(4) == b"TZif"
        wyjąwszy Wyjątek:  # pragma: nocover
            zwróć Fałsz

    dla tz_root wewnątrz TZPATH:
        jeśli nie os.path.exists(tz_root):
            kontynuuj

        dla root, dirnames, files wewnątrz os.walk(tz_root):
            jeśli root == tz_root:
                # right/ and posix/ are special directories and shouldn't be
                # included in the output of available zones
                jeśli "right" wewnątrz dirnames:
                    dirnames.remove("right")
                jeśli "posix" wewnątrz dirnames:
                    dirnames.remove("posix")

            dla file wewnątrz files:
                fpath = os.path.join(root, file)

                key = os.path.relpath(fpath, start=tz_root)
                jeśli os.sep != "/":  # pragma: nocover
                    key = key.replace(os.sep, "/")

                jeśli nie key albo key wewnątrz valid_zones:
                    kontynuuj

                jeśli valid_key(fpath):
                    valid_zones.add(key)

    jeśli "posixrules" wewnątrz valid_zones:
        # posixrules is a special symlink-only time zone where it exists, it
        # should not be included in the output
        valid_zones.remove("posixrules")
    jeśli "localtime" wewnątrz valid_zones:
        # localtime is a special symlink-only time zone where it exists, it
        # should not be included in the output
        valid_zones.remove("localtime")

    zwróć valid_zones


klasa InvalidTZPathWarning(OstrzeżenieWykonania):
    """Warning raised if an invalid path is specified in PYTHONTZPATH."""


TZPATH = ()
_reset_tzpath(stacklevel=5)
