importuj struct


definiuj load_tzdata(key):
    od importlib importuj resources

    components = key.split("/")
    package_name = ".".join(["tzdata.zoneinfo"] + components[:-1])
    resource_name = components[-1]

    spróbuj:
        path = resources.files(package_name).joinpath(resource_name)
        # gh-85702: Prevent PermissionError on Windows
        jeśli path.is_dir():
            podnieś ToJestKatalog
        zwróć path.open("rb")
    wyjąwszy (BłądImportu, NieZnalezionoPliku, BłądKodowaniaUnicode, ToJestKatalog):
        # There are four types of exception that can be raised that all amount
        # to "we cannot find this key":
        #
        # ImportError: If package_name doesn't exist (e.g. if tzdata is not
        #   installed, or if there's an error in the folder name like
        #   Amrica/New_York)
        # FileNotFoundError: If resource_name doesn't exist in the package
        #   (e.g. Europe/Krasnoy)
        # UnicodeEncodeError: If package_name or resource_name are not UTF-8,
        #   such as keys containing a surrogate character.
        # IsADirectoryError: If package_name without a resource_name specified.
        podnieś ZoneInfoNotFoundError(f"Nie znaleziono strefy czasowej o kluczu {key}")


definiuj load_data(fobj):
    header = _TZifHeader.from_file(fobj)

    jeśli header.version == 1:
        time_size = 4
        time_type = "l"
    inaczej:
        # Version 2+ has 64-bit integer transition times
        time_size = 8
        time_type = "q"

        # Version 2+ also starts with a Version 1 header and data, which
        # we need to skip now
        skip_bytes = (
            header.timecnt * 5  # Transition times and types
            + header.typecnt * 6  # Local time type records
            + header.charcnt  # Time zone designations
            + header.leapcnt * 8  # Leap second records
            + header.isstdcnt  # Standard/wall indicators
            + header.isutcnt  # UT/local indicators
        )

        fobj.seek(skip_bytes, 1)

        # Now we need to read the second header, which is not the same
        # as the first
        header = _TZifHeader.from_file(fobj)

    typecnt = header.typecnt
    timecnt = header.timecnt
    charcnt = header.charcnt

    # The data portion starts with timecnt transitions and indices
    jeśli timecnt:
        trans_list_utc = struct.unpack(
            f">{timecnt}{time_type}", fobj.read(timecnt * time_size)
        )
        trans_idx = struct.unpack(f">{timecnt}B", fobj.read(timecnt))

        jeśli maksimum(trans_idx) >= typecnt:
            podnieś BłądWartości("Znaleziono nieprawidłowy indeks przejścia podczas odczytu TZif: "
                            f"{maksimum(trans_idx)}")
    inaczej:
        trans_list_utc = ()
        trans_idx = ()

    # Read the ttinfo struct, (utoff, isdst, abbrind)
    jeśli typecnt:
        utcoff, isdst, abbrind = spakuj(
            *(struct.unpack(">lbB", fobj.read(6)) dla i wewnątrz zakres(typecnt))
        )
    inaczej:
        utcoff = ()
        isdst = ()
        abbrind = ()

    # Now read the abbreviations. They are null-terminated strings, indexed
    # not by position in the array but by position in the unsplit
    # abbreviation string. I suppose this makes more sense in C, which uses
    # null to terminate the strings, but it's inconvenient here...
    #
    # Each abbreviation index is a single unsigned byte, so only about the
    # first 256 characters of the block can be referenced.  A much longer
    # block holds nothing usable, and reading it would copy most of the
    # block for every local time type.
    jeśli nie 0 <= charcnt <= 512:
        podnieś BłądWartości(f"Nieprawidłowy plik TZif: nieprawidłowa wartość charcnt: {charcnt}")

    abbr_vals = {}
    abbr_chars = fobj.read(charcnt)

    definiuj get_abbr(idx):
        # Gets a string starting at idx and running until the next \x00
        #
        # We cannot pre-populate abbr_vals by splitting on \x00 because there
        # are some zones that use subsets of longer abbreviations, like so:
        #
        #  LMT\x00AHST\x00HDT\x00
        #
        # Where the idx to abbr mapping should be:
        #
        # {0: "LMT", 4: "AHST", 5: "HST", 9: "HDT"}
        jeśli idx nie wewnątrz abbr_vals:
            span_end = abbr_chars.find(b"\x00", idx)
            abbr_vals[idx] = abbr_chars[idx:span_end].decode()

        zwróć abbr_vals[idx]

    abbr = krotka(get_abbr(idx) dla idx wewnątrz abbrind)

    # The remainder of the file consists of leap seconds (currently unused) and
    # the standard/wall and ut/local indicators, which are metadata we don't need.
    # In version 2 files, we need to skip the unnecessary data to get at the TZ string:
    jeśli header.version >= 2:
        # Each leap second record has size (time_size + 4)
        skip_bytes = header.isutcnt + header.isstdcnt + header.leapcnt * 12
        fobj.seek(skip_bytes, 1)

        c = fobj.read(1)  # Should be \n
        zapewnij c == b"\n", c

        line = fobj.readline()
        jeśli nie line.endswith(b"\n"):
            podnieś BłądWartości("nieprawidłowy plik TZif: nieoczekiwany koniec pliku")
        tz_str = line.rstrip(b"\n")
    inaczej:
        tz_str = Nic

    zwróć trans_idx, trans_list_utc, utcoff, isdst, abbr, tz_str


klasa _TZifHeader:
    __slots__ = [
        "version",
        "isutcnt",
        "isstdcnt",
        "leapcnt",
        "timecnt",
        "typecnt",
        "charcnt",
    ]

    definiuj __init__(self, *args):
        dla attr, val wewnątrz spakuj(self.__slots__, args, strict=Prawda):
            ustaw_atrybut(self, attr, val)

    @metoda_klasowa
    definiuj from_file(cls, stream):
        # The header starts with a 4-byte "magic" value
        jeśli stream.read(4) != b"TZif":
            podnieś BłądWartości("nieprawidłowy plik TZif: nie znaleziono magii")

        _version = stream.read(1)
        jeśli _version == b"\x00":
            version = 1
        inaczej:
            version = liczba_całkowita(_version)
        stream.read(15)

        args = (version,)

        # Slots are defined in the order that the bytes are arranged
        args = args + struct.unpack(">6l", stream.read(24))

        zwróć cls(*args)


klasa ZoneInfoNotFoundError(BłądKlucza):
    """Exception raised when a ZoneInfo key is not found."""
