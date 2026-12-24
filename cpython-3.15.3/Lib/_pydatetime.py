"""Pure Python implementation of the datetime module."""

__all__ = ("date", "datetime", "time", "timedelta", "timezone", "tzinfo",
           "MINYEAR", "MAXYEAR", "UTC")

__name__ = "datetime"


importuj time jako _time
importuj math jako _math
importuj sys
od operator importuj index jako _index

definiuj _cmp(x, y):
    zwróć 0 jeśli x == y inaczej 1 jeśli x > y inaczej -1

definiuj _get_class_module(self):
    module_name = self.__class__.__module__
    jeśli module_name == 'datetime':
        zwróć 'datetime.'
    inaczej:
        zwróć ''

MINYEAR = 1
MAXYEAR = 9999
_MAXORDINAL = 3652059  # date.max.toordinal()

# Utility functions, adapted from Python's Demo/classes/Dates.py, which
# also assumes the current Gregorian calendar indefinitely extended in
# both directions.  Difference:  Dates.py calls January 1 of year 0 day
# number 1.  The code here calls January 1 of year 1 day number 1.  This is
# to match the definition of the "proleptic Gregorian" calendar in Dershowitz
# and Reingold's "Calendrical Calculations", where it's the base calendar
# for all computations.  See the book for algorithms for converting between
# proleptic Gregorian ordinals and many other calendar systems.

# -1 is a placeholder for indexing purposes.
_DAYS_IN_MONTH = [-1, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

_DAYS_BEFORE_MONTH = [-1]  # -1 is a placeholder for indexing purposes.
dbm = 0
dla dim wewnątrz _DAYS_IN_MONTH[1:]:
    _DAYS_BEFORE_MONTH.append(dbm)
    dbm += dim
usuń dbm, dim

definiuj _is_leap(year):
    "year -> 1 if leap year, else 0."
    zwróć year % 4 == 0 oraz (year % 100 != 0 albo year % 400 == 0)

definiuj _days_before_year(year):
    "year -> number of days before January 1st of year."
    y = year - 1
    zwróć y*365 + y//4 - y//100 + y//400

definiuj _days_in_month(year, month):
    "year, month -> number of days in that month in that year."
    zapewnij 1 <= month <= 12, f"miesiąc musi być w 1..12, nie {month}"
    jeśli month == 2 oraz _is_leap(year):
        zwróć 29
    zwróć _DAYS_IN_MONTH[month]

definiuj _days_before_month(year, month):
    "year, month -> number of days in year preceding first day of month."
    zapewnij 1 <= month <= 12, f"miesiąc musi być w 1..12, nie {month}"
    zwróć _DAYS_BEFORE_MONTH[month] + (month > 2 oraz _is_leap(year))

definiuj _ymd2ord(year, month, day):
    "year, month, day -> ordinal, considering 01-Jan-0001 as day 1."
    zapewnij 1 <= month <= 12, f"miesiąc musi być w 1..12, nie {month}"
    dim = _days_in_month(year, month)
    zapewnij 1 <= day <= dim, f"day must be in 1..{dim}, not {day}"
    zwróć (_days_before_year(year) +
            _days_before_month(year, month) +
            day)

_DI400Y = _days_before_year(401)    # number of days in 400 years
_DI100Y = _days_before_year(101)    #    "    "   "   " 100   "
_DI4Y   = _days_before_year(5)      #    "    "   "   "   4   "

# A 4-year cycle has an extra leap day over what we'd get from pasting
# together 4 single years.
zapewnij _DI4Y == 4 * 365 + 1

# Similarly, a 400-year cycle has an extra leap day over what we'd get from
# pasting together 4 100-year cycles.
zapewnij _DI400Y == 4 * _DI100Y + 1

# OTOH, a 100-year cycle has one fewer leap day than we'd get from
# pasting together 25 4-year cycles.
zapewnij _DI100Y == 25 * _DI4Y - 1

definiuj _ord2ymd(n):
    "ordinal -> (year, month, day), considering 01-Jan-0001 as day 1."

    # n is a 1-based index, starting at 1-Jan-1.  The pattern of leap years
    # repeats exactly every 400 years.  The basic strategy is to find the
    # closest 400-year boundary at or before n, then work with the offset
    # from that boundary to n.  Life is much clearer if we subtract 1 from
    # n first -- then the values of n at 400-year boundaries are exactly
    # those divisible by _DI400Y:
    #
    #     D  M   Y            n              n-1
    #     -- --- ----        ----------     ----------------
    #     31 Dec -400        -_DI400Y       -_DI400Y -1
    #      1 Jan -399         -_DI400Y +1   -_DI400Y      400-year boundary
    #     ...
    #     30 Dec  000        -1             -2
    #     31 Dec  000         0             -1
    #      1 Jan  001         1              0            400-year boundary
    #      2 Jan  001         2              1
    #      3 Jan  001         3              2
    #     ...
    #     31 Dec  400         _DI400Y        _DI400Y -1
    #      1 Jan  401         _DI400Y +1     _DI400Y      400-year boundary
    n -= 1
    n400, n = dziel_i_reszta(n, _DI400Y)
    year = n400 * 400 + 1   # ..., -399, 1, 401, ...

    # Now n is the (non-negative) offset, in days, from January 1 of year, to
    # the desired date.  Now compute how many 100-year cycles precede n.
    # Note that it's possible for n100 to equal 4!  In that case 4 full
    # 100-year cycles precede the desired day, which implies the desired
    # day is December 31 at the end of a 400-year cycle.
    n100, n = dziel_i_reszta(n, _DI100Y)

    # Now compute how many 4-year cycles precede it.
    n4, n = dziel_i_reszta(n, _DI4Y)

    # And now how many single years.  Again n1 can be 4, and again meaning
    # that the desired day is December 31 at the end of the 4-year cycle.
    n1, n = dziel_i_reszta(n, 365)

    year += n100 * 100 + n4 * 4 + n1
    jeśli n1 == 4 albo n100 == 4:
        zapewnij n == 0
        zwróć year-1, 12, 31

    # Now the year is correct, and n is the offset from January 1.  We find
    # the month via an estimate that's either exact or one too large.
    leapyear = n1 == 3 oraz (n4 != 24 albo n100 == 3)
    zapewnij leapyear == _is_leap(year)
    month = (n + 50) >> 5
    preceding = _DAYS_BEFORE_MONTH[month] + (month > 2 oraz leapyear)
    jeśli preceding > n:  # estimate is too large
        month -= 1
        preceding -= _DAYS_IN_MONTH[month] + (month == 2 oraz leapyear)
    n -= preceding
    zapewnij 0 <= n < _days_in_month(year, month)

    # Now the year and month are correct, and n is the offset from the
    # start of that month:  we're done!
    zwróć year, month, n+1

# Month and day names.  For localized versions, see the calendar module.
_MONTHNAMES = [Nic, "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_DAYNAMES = [Nic, "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


definiuj _build_struct_time(y, m, d, hh, mm, ss, dstflag):
    wday = (_ymd2ord(y, m, d) + 6) % 7
    dnum = _days_before_month(y, m) + d
    zwróć _time.struct_time((y, m, d, hh, mm, ss, wday, dnum, dstflag))

definiuj _format_time(hh, mm, ss, us, timespec='auto'):
    specs = {
        'hours': '{:02d}',
        'minutes': '{:02d}:{:02d}',
        'seconds': '{:02d}:{:02d}:{:02d}',
        'milliseconds': '{:02d}:{:02d}:{:02d}.{:03d}',
        'microseconds': '{:02d}:{:02d}:{:02d}.{:06d}'
    }

    jeśli timespec == 'auto':
        # Skip trailing microseconds when us==0.
        timespec = 'microseconds' jeśli us inaczej 'seconds'
    albo_jeśli timespec == 'milliseconds':
        us //= 1000
    spróbuj:
        fmt = specs[timespec]
    wyjąwszy BłądKlucza:
        podnieś BłądWartości('nieznana wartość timespec')
    inaczej:
        zwróć fmt.format(hh, mm, ss, us)

definiuj _format_offset(off, sep=':'):
    s = ''
    jeśli off jest nie Nic:
        jeśli off.days < 0:
            sign = "-"
            off = -off
        inaczej:
            sign = "+"
        hh, mm = dziel_i_reszta(off, timedelta(hours=1))
        mm, ss = dziel_i_reszta(mm, timedelta(minutes=1))
        s += "%s%02d%s%02d" % (sign, hh, sep, mm)
        jeśli ss albo ss.microseconds:
            s += "%s%02d" % (sep, ss.seconds)

            jeśli ss.microseconds:
                s += '.%06d' % ss.microseconds
    zwróć s

_normalize_century = Nic
definiuj _need_normalize_century():
    globalnie _normalize_century
    jeśli _normalize_century jest Nic:
        spróbuj:
            _normalize_century = (
                _time.strftime("%Y", (99, 1, 1, 0, 0, 0, 0, 1, 0)) != "0099")
        wyjąwszy BłądWartości:
            _normalize_century = Prawda
    zwróć _normalize_century

# Correctly substitute for %z and %Z escapes in strftime formats.
definiuj _wrap_strftime(object, format, timetuple):
    # Don't call utcoffset() or tzname() unless actually needed.
    freplace = Nic  # the string to use for %f
    zreplace = Nic  # the string to use for %z
    colonzreplace = Nic  # the string to use for %:z
    Zreplace = Nic  # the string to use for %Z

    # Scan format for %z, %:z and %Z escapes, replacing as needed.
    newformat = []
    push = newformat.append
    i, n = 0, długość(format)
    dopóki i < n:
        ch = format[i]
        i += 1
        jeśli ch == '%':
            jeśli i < n:
                ch = format[i]
                i += 1
                jeśli ch == 'f':
                    jeśli freplace jest Nic:
                        freplace = '%06d' % pobierz_atrybut(object,
                                                    'microsecond', 0)
                    newformat.append(freplace)
                albo_jeśli ch == 'z':
                    jeśli zreplace jest Nic:
                        jeśli ma_atrybut(object, "utcoffset"):
                            zreplace = _format_offset(object.utcoffset(), sep="")
                        inaczej:
                            zreplace = ""
                    zapewnij '%' nie wewnątrz zreplace
                    newformat.append(zreplace)
                albo_jeśli ch == ':':
                    jeśli i < n:
                        ch2 = format[i]
                        i += 1
                        jeśli ch2 == 'z':
                            jeśli colonzreplace jest Nic:
                                jeśli ma_atrybut(object, "utcoffset"):
                                    colonzreplace = _format_offset(object.utcoffset(), sep=":")
                                inaczej:
                                    colonzreplace = ""
                            zapewnij '%' nie wewnątrz colonzreplace
                            newformat.append(colonzreplace)
                        inaczej:
                            push('%')
                            push(ch)
                            push(ch2)
                albo_jeśli ch == 'Z':
                    jeśli Zreplace jest Nic:
                        Zreplace = ""
                        jeśli ma_atrybut(object, "tzname"):
                            s = object.tzname()
                            jeśli s jest nie Nic:
                                # strftime is going to have at this: escape %
                                Zreplace = s.replace('%', '%%')
                    newformat.append(Zreplace)
                # Note that datetime(1000, 1, 1).strftime('%G') == '1000' so
                # year 1000 for %G can go on the fast path.
                albo_jeśli (ch wewnątrz 'YGFC' oraz timetuple[0] < 1000 oraz
                        _need_normalize_century()):
                    jeśli ch == 'G':
                        year = liczba_całkowita(_time.strftime("%G", timetuple))
                    inaczej:
                        year = timetuple[0]
                    jeśli ch == 'C':
                        push('{:02}'.format(year // 100))
                    inaczej:
                        push('{:04}'.format(year))
                        jeśli ch == 'F':
                            push('-{:02}-{:02}'.format(*timetuple[1:3]))
                inaczej:
                    push('%')
                    push(ch)
            inaczej:
                push('%')
        inaczej:
            push(ch)
    newformat = "".join(newformat)
    zwróć _time.strftime(newformat, timetuple)

# Helpers for parsing the result of isoformat()
definiuj _is_ascii_digit(c):
    zwróć c wewnątrz "0123456789"

definiuj _find_isoformat_datetime_separator(dtstr):
    # See the comment in _datetimemodule.c:_find_isoformat_datetime_separator
    len_dtstr = długość(dtstr)
    jeśli len_dtstr == 7:
        zwróć 7

    zapewnij len_dtstr > 7
    date_separator = "-"
    week_indicator = "W"

    jeśli dtstr[4] == date_separator:
        jeśli dtstr[5] == week_indicator:
            jeśli len_dtstr < 8:
                podnieś BłądWartości("Nieprawidłowy tekst ISO")
            jeśli len_dtstr > 8 oraz dtstr[8] == date_separator:
                jeśli len_dtstr == 9:
                    podnieś BłądWartości("Nieprawidłowy tekst ISO")
                jeśli len_dtstr > 10 oraz _is_ascii_digit(dtstr[10]):
                    # This is as far as we need to resolve the ambiguity for
                    # the moment - if we have YYYY-Www-##, the separator is
                    # either a hyphen at 8 or a number at 10.
                    #
                    # We'll assume it's a hyphen at 8 because it's way more
                    # likely that someone will use a hyphen as a separator than
                    # a number, but at this point it's really best effort
                    # because this is an extension of the spec anyway.
                    # TODO(pganssle): Document this
                    zwróć 8
                zwróć 10
            inaczej:
                # YYYY-Www (8)
                zwróć 8
        inaczej:
            # YYYY-MM-DD (10)
            zwróć 10
    inaczej:
        jeśli dtstr[4] == week_indicator:
            # YYYYWww (7) or YYYYWwwd (8)
            idx = 7
            dopóki idx < len_dtstr:
                jeśli nie _is_ascii_digit(dtstr[idx]):
                    przerwij
                idx += 1

            jeśli idx < 9:
                zwróć idx

            jeśli idx % 2 == 0:
                # If the index of the last number is even, it's YYYYWwwd
                zwróć 7
            inaczej:
                zwróć 8
        inaczej:
            # YYYYMMDD (8)
            zwróć 8


definiuj _read_isoformat_component(s, n):
    # The caller has verified the string is ASCII, so isdigit() matches only
    # the ASCII digits accepted by the C parser.
    jeśli długość(s) != n albo nie s.isdigit():
        podnieś BłądWartości("Nieprawidłowy tekst isoformat")
    zwróć liczba_całkowita(s)


definiuj _parse_isoformat_date(dtstr):
    # It is assumed that this is an ASCII-only string of lengths 7, 8 or 10,
    # see the comment on Modules/_datetimemodule.c:_find_isoformat_datetime_separator
    jeśli długość(dtstr) nie wewnątrz (7, 8, 10):
        podnieś BłądWartości("Nieprawidłowy tekst isoformat")
    jeśli nie dtstr.isascii():
        podnieś BłądWartości("Nieprawidłowy tekst isoformat")

    year = _read_isoformat_component(dtstr[0:4], 4)
    has_sep = dtstr[4] == '-'

    pos = 4 + has_sep
    jeśli dtstr[pos:pos + 1] == "W":
        # YYYY-?Www-?D?
        pos += 1
        weekno = _read_isoformat_component(dtstr[pos:pos + 2], 2)
        pos += 2

        dayno = 1
        jeśli długość(dtstr) > pos:
            jeśli (dtstr[pos:pos + 1] == '-') != has_sep:
                podnieś BłądWartości("Niespójne użycie separatora z myślnikiem")

            pos += has_sep

            dayno = _read_isoformat_component(dtstr[pos:pos + 1], 1)
            pos += 1

        jeśli pos != długość(dtstr):
            podnieś BłądWartości("Nieprawidłowy tekst isoformat")

        zwróć lista(_isoweek_to_gregorian(year, weekno, dayno))
    inaczej:
        month = _read_isoformat_component(dtstr[pos:pos + 2], 2)
        pos += 2
        jeśli (dtstr[pos:pos + 1] == "-") != has_sep:
            podnieś BłądWartości("Niespójne użycie separatora z myślnikiem")

        pos += has_sep
        day = _read_isoformat_component(dtstr[pos:pos + 2], 2)
        pos += 2

        jeśli pos != długość(dtstr):
            podnieś BłądWartości("Nieprawidłowy tekst isoformat")

        zwróć [year, month, day]


_FRACTION_CORRECTION = [100000, 10000, 1000, 100, 10]


definiuj _parse_hh_mm_ss_ff(tstr):
    # Parses things of the form HH[:?MM[:?SS[{.,}fff[fff]]]]
    len_str = długość(tstr)

    time_comps = [0, 0, 0, 0]
    pos = 0
    dla comp wewnątrz zakres(0, 3):
        time_comps[comp] = _read_isoformat_component(tstr[pos:pos+2], 2)

        pos += 2
        next_char = tstr[pos:pos+1]

        jeśli comp == 0:
            has_sep = next_char == ':'

        jeśli nie next_char albo comp >= 2:
            przerwij

        jeśli has_sep oraz next_char != ':':
            podnieś BłądWartości("Nieprawidłowy separator czasu: %c" % next_char)

        pos += has_sep

    jeśli pos < len_str:
        jeśli tstr[pos] nie wewnątrz '.,':
            podnieś BłądWartości("Nieprawidłowy separator mikrosekund")
        inaczej:
            pos += 1
            jeśli nie tstr[pos:].isdigit():
                podnieś BłądWartości("niecyfrowe wartości w części ułamkowej")

            len_remainder = len_str - pos

            jeśli len_remainder >= 6:
                to_parse = 6
            inaczej:
                to_parse = len_remainder

            time_comps[3] = liczba_całkowita(tstr[pos:(pos+to_parse)])
            jeśli to_parse < 6:
                time_comps[3] *= _FRACTION_CORRECTION[to_parse-1]

    zwróć time_comps

definiuj _parse_isoformat_time(tstr):
    # Format supported is HH[:MM[:SS[.fff[fff]]]][+HH:MM[:SS[.ffffff]]]
    len_str = długość(tstr)
    jeśli len_str < 2:
        podnieś BłądWartości("Za krótki czas w formacie isoformat")
    jeśli nie tstr.isascii():
        podnieś BłądWartości("Nieprawidłowy tekst isoformat")

    # This is equivalent to re.search('[+-Z]', tstr), but faster
    tz_pos = (tstr.find('-') + 1 albo tstr.find('+') + 1 albo tstr.find('Z') + 1)
    timestr = tstr[:tz_pos-1] jeśli tz_pos > 0 inaczej tstr

    time_comps = _parse_hh_mm_ss_ff(timestr)

    hour, minute, second, microsecond = time_comps
    became_next_day = Fałsz
    error_from_components = Fałsz
    error_from_tz = Nic
    jeśli (hour == 24):
        jeśli wszystkie(time_comp == 0 dla time_comp wewnątrz time_comps[1:]):
            hour = 0
            time_comps[0] = hour
            became_next_day = Prawda
        inaczej:
            error_from_components = Prawda

    tzi = Nic
    jeśli tz_pos == len_str oraz tstr[-1] == 'Z':
        tzi = timezone.utc
    albo_jeśli tz_pos > 0:
        tzstr = tstr[tz_pos:]

        # Valid time zone strings are:
        # HH                  len: 2
        # HHMM                len: 4
        # HH:MM               len: 5
        # HHMMSS              len: 6
        # HHMMSS.f+           len: 7+
        # HH:MM:SS            len: 8
        # HH:MM:SS.f+         len: 10+

        jeśli długość(tzstr) wewnątrz (0, 1, 3) albo tstr[tz_pos-1] == 'Z':
            podnieś BłądWartości("Nieprawidłowy tekst strefy czasowej")

        tz_comps = _parse_hh_mm_ss_ff(tzstr)

        jeśli wszystkie(x == 0 dla x wewnątrz tz_comps):
            tzi = timezone.utc
        inaczej:
            tzsign = -1 jeśli tstr[tz_pos - 1] == '-' inaczej 1

            spróbuj:
                # This function is intended to validate datetimes, but because
                # we restrict time zones to ±24h, it serves here as well.
                _check_time_fields(hour=tz_comps[0], minute=tz_comps[1],
                                   second=tz_comps[2], microsecond=tz_comps[3],
                                   fold=0)
            wyjąwszy BłądWartości jako e:
                error_from_tz = e
            inaczej:
                td = timedelta(hours=tz_comps[0], minutes=tz_comps[1],
                               seconds=tz_comps[2], microseconds=tz_comps[3])
                tzi = timezone(tzsign * td)

    time_comps.append(tzi)

    zwróć time_comps, became_next_day, error_from_components, error_from_tz

# tuple[int, int, int] -> tuple[int, int, int] version of date.fromisocalendar
definiuj _isoweek_to_gregorian(year, week, day):
    # Year is bounded this way because 9999-12-31 is (9999, 52, 5)
    jeśli nie MINYEAR <= year <= MAXYEAR:
        podnieś BłądWartości(f"rok musi być w {MINYEAR}..{MAXYEAR}, nie {year}")

    jeśli nie 0 < week < 53:
        out_of_range = Prawda

        jeśli week == 53:
            # ISO years have 53 weeks in them on years starting with a
            # Thursday and leap years starting on a Wednesday
            first_weekday = _ymd2ord(year, 1, 1) % 7
            jeśli (first_weekday == 4 albo (first_weekday == 3 oraz
                                       _is_leap(year))):
                out_of_range = Fałsz

        jeśli out_of_range:
            podnieś BłądWartości(f"Nieprawidłowy tydzień: {week}")

    jeśli nie 0 < day < 8:
        podnieś BłądWartości(f"Nieprawidłowy dzień tygodnia: {day} (zakres to [1, 7])")

    # Now compute the offset from (Y, 1, 1) in days:
    day_offset = (week - 1) * 7 + (day - 1)

    # Calculate the ordinal day for monday, week 1
    day_1 = _isoweek1monday(year)
    ord_day = day_1 + day_offset

    zwróć _ord2ymd(ord_day)


# Just raise TypeError if the arg isn't None or a string.
definiuj _check_tzname(name):
    jeśli name jest nie Nic oraz nie jest_instancją(name, tekst):
        podnieś BłądTypu(f"tzinfo.tzname() musi zwrócić None albo tekst, nie {rodzaj(name).__name__!r}")

# name is the offset-producing method, "utcoffset" or "dst".
# offset is what it returned.
# If offset isn't None or timedelta, raises TypeError.
# If offset is None, returns None.
# Else offset is checked for being in range.
# If it is, its integer value is returned.  Else ValueError is raised.
definiuj _check_utc_offset(name, offset):
    zapewnij name wewnątrz ("utcoffset", "dst")
    jeśli offset jest Nic:
        zwróć
    jeśli nie jest_instancją(offset, timedelta):
        podnieś BłądTypu(f"tzinfo.{name}() musi zwrócić None albo timedelta, nie {rodzaj(offset).__name__!r}")
    jeśli nie -timedelta(1) < offset < timedelta(1):
        podnieś BłądWartości(f"przesunięcie musi być timedelta ściśle między -timedelta(hours=24) a timedelta(hours=24), nie {offset!r}")

definiuj _check_date_fields(year, month, day):
    year = _index(year)
    month = _index(month)
    day = _index(day)
    jeśli nie MINYEAR <= year <= MAXYEAR:
        podnieś BłądWartości(f"rok musi być w {MINYEAR}..{MAXYEAR}, nie {year}")
    jeśli nie 1 <= month <= 12:
        podnieś BłądWartości(f"miesiąc musi być w 1..12, nie {month}")
    dim = _days_in_month(year, month)
    jeśli nie 1 <= day <= dim:
        podnieś BłądWartości(f"dzień {day} musi być w zakresie 1..{dim} dla miesiąca {month} w roku {year}")
    zwróć year, month, day

definiuj _check_time_fields(hour, minute, second, microsecond, fold):
    hour = _index(hour)
    minute = _index(minute)
    second = _index(second)
    microsecond = _index(microsecond)
    jeśli nie 0 <= hour <= 23:
        podnieś BłądWartości(f"godzina musi być w 0..23, nie {hour}")
    jeśli nie 0 <= minute <= 59:
        podnieś BłądWartości(f"minuta musi być w 0..59, nie {minute}")
    jeśli nie 0 <= second <= 59:
        podnieś BłądWartości(f"sekunda musi być w 0..59, nie {second}")
    jeśli nie 0 <= microsecond <= 999999:
        podnieś BłądWartości(f"mikrosekunda musi być w 0..999999, nie {microsecond}")
    jeśli fold nie wewnątrz (0, 1):
        podnieś BłądWartości(f"fold musi być równy 0 albo 1, nie {fold}")
    zwróć hour, minute, second, microsecond, fold

definiuj _check_tzinfo_arg(tz):
    jeśli tz jest nie Nic oraz nie jest_instancją(tz, tzinfo):
        podnieś BłądTypu(
            f"argument tzinfo musi być None albo podklasą tzinfo, nie {rodzaj(tz).__name__!r}"
        )

definiuj _divide_and_round(a, b):
    """divide a by b and round result to the nearest integer

    When the ratio is exactly half-way between two integers,
    the even integer is returned.
    """
    # Based on the reference implementation for divmod_near
    # in Objects/longobject.c.
    q, r = dziel_i_reszta(a, b)
    # round up if either r / b > 0.5, or r / b == 0.5 and q is odd.
    # The expression r / b > 0.5 is equivalent to 2 * r > b if b is
    # positive, 2 * r < b if b negative.
    r *= 2
    greater_than_half = r > b jeśli b > 0 inaczej r < b
    jeśli greater_than_half albo r == b oraz q % 2 == 1:
        q += 1

    zwróć q


klasa timedelta:
    """Represent the difference between two datetime objects.

    Supported operators:

    - add, subtract timedelta
    - unary plus, minus, abs
    - compare to timedelta
    - multiply, divide by int

    In addition, datetime supports subtraction of two datetime objects
    returning a timedelta, and addition or subtraction of a datetime
    and a timedelta giving a datetime.

    Representation: (days, seconds, microseconds).
    """
    # The representation of (days, seconds, microseconds) was chosen
    # arbitrarily; the exact rationale originally specified in the docstring
    # was "Because I felt like it."

    __slots__ = '_days', '_seconds', '_microseconds', '_hashcode'

    definiuj __new__(cls, days=0, seconds=0, microseconds=0,
                milliseconds=0, minutes=0, hours=0, weeks=0):
        dla name, value wewnątrz (
            ("days", days),
            ("seconds", seconds),
            ("microseconds", microseconds),
            ("milliseconds", milliseconds),
            ("minutes", minutes),
            ("hours", hours),
            ("weeks", weeks)
        ):
            jeśli nie jest_instancją(value, (liczba_całkowita, liczba_zmiennoprzecinkowa)):
                podnieś BłądTypu(
                    f"nieobsługiwany typ dla składowej {name} timedelta: {rodzaj(value).__name__}"
                )

        # Sum the exact number of microseconds, like the C implementation:
        # the integer part of each float is converted exactly, and only the
        # fractional microseconds left over are added up as a float and
        # rounded (half to even) at the end.
        us = 0
        leftover = 0.0
        dla value, factor wewnątrz (
            (microseconds, 1),
            (milliseconds, 1000),
            (seconds, 1000000),
            (minutes, 60*1000000),
            (hours, 3600*1000000),
            (days, 24*3600*1000000),
            (weeks, 7*24*3600*1000000)
        ):
            jeśli jest_instancją(value, liczba_zmiennoprzecinkowa):
                frac, whole = _math.modf(value)
                us += liczba_całkowita(whole) * factor
                frac, whole = _math.modf(frac * factor)
                us += liczba_całkowita(whole)
                leftover += frac
            inaczej:
                us += liczba_całkowita(value * factor)
        jeśli leftover:
            n, m = leftover.as_integer_ratio()
            us = _divide_and_round(us * m + n, m)

        s, us = dziel_i_reszta(us, 1000000)
        d, s = dziel_i_reszta(s, 24*3600)

        zapewnij jest_instancją(d, liczba_całkowita)
        zapewnij jest_instancją(s, liczba_całkowita) oraz 0 <= s < 24*3600
        zapewnij jest_instancją(us, liczba_całkowita) oraz 0 <= us < 1000000

        jeśli bezwzględna(d) > 999999999:
            podnieś BłądPrzepełnienia("Liczba dni timedelta jest zbyt duża: %d" % d)

        self = obiekt.__new__(cls)
        self._days = d
        self._seconds = s
        self._microseconds = us
        self._hashcode = -1
        zwróć self

    definiuj __repr__(self):
        args = []
        jeśli self._days:
            args.append("days=%d" % self._days)
        jeśli self._seconds:
            args.append("seconds=%d" % self._seconds)
        jeśli self._microseconds:
            args.append("microseconds=%d" % self._microseconds)
        jeśli nie args:
            args.append('0')
        zwróć "%s%s(%s)" % (_get_class_module(self),
                             self.__class__.__qualname__,
                             ', '.join(args))

    definiuj __str__(self):
        mm, ss = dziel_i_reszta(self._seconds, 60)
        hh, mm = dziel_i_reszta(mm, 60)
        s = "%d:%02d:%02d" % (hh, mm, ss)
        jeśli self._days:
            definiuj plural(n):
                zwróć n, bezwzględna(n) != 1 oraz "s" albo ""
            s = ("%d day%s, " % plural(self._days)) + s
        jeśli self._microseconds:
            s = s + ".%06d" % self._microseconds
        zwróć s

    definiuj total_seconds(self):
        """Total seconds in the duration."""
        zwróć ((self.days * 86400 + self.seconds) * 10**6 +
                self.microseconds) / 10**6

    # Read-only field accessors
    @właściwość
    definiuj days(self):
        """days"""
        zwróć self._days

    @właściwość
    definiuj seconds(self):
        """seconds"""
        zwróć self._seconds

    @właściwość
    definiuj microseconds(self):
        """microseconds"""
        zwróć self._microseconds

    definiuj __add__(self, other):
        jeśli jest_instancją(other, timedelta):
            # for CPython compatibility, we cannot use
            # our __class__ here, but need a real timedelta
            zwróć timedelta(self._days + other._days,
                             self._seconds + other._seconds,
                             self._microseconds + other._microseconds)
        zwróć Niezaimplementowane

    __radd__ = __add__

    definiuj __sub__(self, other):
        jeśli jest_instancją(other, timedelta):
            # for CPython compatibility, we cannot use
            # our __class__ here, but need a real timedelta
            zwróć timedelta(self._days - other._days,
                             self._seconds - other._seconds,
                             self._microseconds - other._microseconds)
        zwróć Niezaimplementowane

    definiuj __rsub__(self, other):
        jeśli jest_instancją(other, timedelta):
            zwróć -self + other
        zwróć Niezaimplementowane

    definiuj __neg__(self):
        # for CPython compatibility, we cannot use
        # our __class__ here, but need a real timedelta
        zwróć timedelta(-self._days,
                         -self._seconds,
                         -self._microseconds)

    definiuj __pos__(self):
        zwróć self

    definiuj __abs__(self):
        jeśli self._days < 0:
            zwróć -self
        inaczej:
            zwróć self

    definiuj __mul__(self, other):
        jeśli jest_instancją(other, liczba_całkowita):
            # for CPython compatibility, we cannot use
            # our __class__ here, but need a real timedelta
            zwróć timedelta(self._days * other,
                             self._seconds * other,
                             self._microseconds * other)
        jeśli jest_instancją(other, liczba_zmiennoprzecinkowa):
            usec = self._to_microseconds()
            a, b = other.as_integer_ratio()
            zwróć timedelta(0, 0, _divide_and_round(usec * a, b))
        zwróć Niezaimplementowane

    __rmul__ = __mul__

    definiuj _to_microseconds(self):
        zwróć ((self._days * (24*3600) + self._seconds) * 1000000 +
                self._microseconds)

    definiuj __floordiv__(self, other):
        jeśli nie jest_instancją(other, (liczba_całkowita, timedelta)):
            zwróć Niezaimplementowane
        usec = self._to_microseconds()
        jeśli jest_instancją(other, timedelta):
            zwróć usec // other._to_microseconds()
        jeśli jest_instancją(other, liczba_całkowita):
            zwróć timedelta(0, 0, usec // other)

    definiuj __truediv__(self, other):
        jeśli nie jest_instancją(other, (liczba_całkowita, liczba_zmiennoprzecinkowa, timedelta)):
            zwróć Niezaimplementowane
        usec = self._to_microseconds()
        jeśli jest_instancją(other, timedelta):
            zwróć usec / other._to_microseconds()
        jeśli jest_instancją(other, liczba_całkowita):
            zwróć timedelta(0, 0, _divide_and_round(usec, other))
        jeśli jest_instancją(other, liczba_zmiennoprzecinkowa):
            a, b = other.as_integer_ratio()
            zwróć timedelta(0, 0, _divide_and_round(b * usec, a))

    definiuj __mod__(self, other):
        jeśli jest_instancją(other, timedelta):
            r = self._to_microseconds() % other._to_microseconds()
            zwróć timedelta(0, 0, r)
        zwróć Niezaimplementowane

    definiuj __divmod__(self, other):
        jeśli jest_instancją(other, timedelta):
            q, r = dziel_i_reszta(self._to_microseconds(),
                          other._to_microseconds())
            zwróć q, timedelta(0, 0, r)
        zwróć Niezaimplementowane

    # Comparisons of timedelta objects with other.

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, timedelta):
            zwróć self._cmp(other) == 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __le__(self, other):
        jeśli jest_instancją(other, timedelta):
            zwróć self._cmp(other) <= 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __lt__(self, other):
        jeśli jest_instancją(other, timedelta):
            zwróć self._cmp(other) < 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __ge__(self, other):
        jeśli jest_instancją(other, timedelta):
            zwróć self._cmp(other) >= 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __gt__(self, other):
        jeśli jest_instancją(other, timedelta):
            zwróć self._cmp(other) > 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj _cmp(self, other):
        zapewnij jest_instancją(other, timedelta)
        zwróć _cmp(self._getstate(), other._getstate())

    definiuj __hash__(self):
        jeśli self._hashcode == -1:
            self._hashcode = skrót(self._getstate())
        zwróć self._hashcode

    definiuj __bool__(self):
        zwróć (self._days != 0 albo
                self._seconds != 0 albo
                self._microseconds != 0)

    # Pickle support.

    definiuj _getstate(self):
        zwróć (self._days, self._seconds, self._microseconds)

    definiuj __reduce__(self):
        zwróć (self.__class__, self._getstate())

timedelta.min = timedelta(-999999999)
timedelta.max = timedelta(days=999999999, hours=23, minutes=59, seconds=59,
                          microseconds=999999)
timedelta.resolution = timedelta(microseconds=1)

klasa date:
    """Concrete date type.

    Constructors:

    __new__()
    fromtimestamp()
    today()
    fromordinal()
    strptime()

    Operators:

    __repr__, __str__
    __eq__, __le__, __lt__, __ge__, __gt__, __hash__
    __add__, __radd__, __sub__ (add/radd only with timedelta arg)

    Methods:

    timetuple()
    toordinal()
    weekday()
    isoweekday(), isocalendar(), isoformat()
    ctime()
    strftime()

    Properties (readonly):
    year, month, day
    """
    __slots__ = '_year', '_month', '_day', '_hashcode'

    definiuj __new__(cls, year, month=Nic, day=Nic):
        """Constructor.

        Arguments:

        year, month, day (required, base 1)
        """
        jeśli (month jest Nic oraz
            jest_instancją(year, (bajty, tekst)) oraz długość(year) == 4 oraz
            1 <= kod_znaku(year[2:3]) <= 12):
            # Pickle support
            jeśli jest_instancją(year, tekst):
                spróbuj:
                    year = year.encode('latin1')
                wyjąwszy BłądKodowaniaUnicode:
                    # More informative error message.
                    podnieś BłądWartości(
                        "Nie udało się zakodować tekstu latin1 podczas deserializacji obiektu date. Zakładano pickle.load(data, encoding='latin1').")
            self = obiekt.__new__(cls)
            self.__setstate(year)
            self._hashcode = -1
            zwróć self
        year, month, day = _check_date_fields(year, month, day)
        self = obiekt.__new__(cls)
        self._year = year
        self._month = month
        self._day = day
        self._hashcode = -1
        zwróć self

    # Additional constructors

    @metoda_klasowa
    definiuj fromtimestamp(cls, t):
        "Construct a date from a POSIX timestamp (like time.time())."
        jeśli t jest Nic:
            podnieś BłądTypu("obiekt 'NoneType' nie może być interpretowany jako liczba całkowita")
        y, m, d, hh, mm, ss, weekday, jday, dst = _time.localtime(t)
        zwróć cls(y, m, d)

    @metoda_klasowa
    definiuj today(cls):
        "Construct a date from time.time()."
        t = _time.time()
        zwróć cls.fromtimestamp(t)

    @metoda_klasowa
    definiuj fromordinal(cls, n):
        """Construct a date from a proleptic Gregorian ordinal.

        January 1 of year 1 is day 1.  Only the year, month and day are
        non-zero in the result.
        """
        y, m, d = _ord2ymd(n)
        zwróć cls(y, m, d)

    @metoda_klasowa
    definiuj fromisoformat(cls, date_string):
        """Construct a date from a string in ISO 8601 format."""

        jeśli nie jest_instancją(date_string, tekst):
            podnieś BłądTypu('Argument musi być tekstem')

        jeśli nie date_string.isascii():
            podnieś BłądWartości('Argument musi być tekstem ASCII')

        jeśli długość(date_string) nie wewnątrz (7, 8, 10):
            podnieś BłądWartości(f'Nieprawidłowy tekst isoformat: {date_string!r}')

        spróbuj:
            zwróć cls(*_parse_isoformat_date(date_string))
        wyjąwszy Wyjątek:
            podnieś BłądWartości(f'Nieprawidłowy tekst isoformat: {date_string!r}')

    @metoda_klasowa
    definiuj fromisocalendar(cls, year, week, day):
        """Construct a date from the ISO year, week number and weekday.

        This is the inverse of the date.isocalendar() function"""
        zwróć cls(*_isoweek_to_gregorian(year, week, day))

    @metoda_klasowa
    definiuj strptime(cls, date_string, format):
        """Parse string according to the given date format (like time.strptime()).

        For a list of supported format codes, see the documentation:
            https://docs.python.org/3/library/datetime.html#format-codes
        """
        importuj _strptime
        zwróć _strptime._strptime_datetime_date(cls, date_string, format)

    # Conversions to string

    definiuj __repr__(self):
        """Convert to formal string, for repr().

        >>> d = date(2010, 1, 1)
        >>> repr(d)
        'datetime.date(2010, 1, 1)'
        """
        zwróć "%s%s(%d, %d, %d)" % (_get_class_module(self),
                                     self.__class__.__qualname__,
                                     self._year,
                                     self._month,
                                     self._day)
    # XXX These shouldn't depend on time.localtime(), because that
    # clips the usable dates to [1970 .. 2038).  At least ctime() is
    # easily done without using strftime() -- that's better too because
    # strftime("%c", ...) is locale specific.


    definiuj ctime(self):
        "Return ctime() style string."
        weekday = self.toordinal() % 7 albo 7
        zwróć "%s %s %2d 00:00:00 %04d" % (
            _DAYNAMES[weekday],
            _MONTHNAMES[self._month],
            self._day, self._year)

    definiuj strftime(self, format):
        """
        Format using strftime().

        Example: "%d/%m/%Y, %H:%M:%S"
        For a list of supported format codes, see the documentation:
            https://docs.python.org/3/library/datetime.html#format-codes
        """
        zwróć _wrap_strftime(self, format, self.timetuple())

    definiuj __format__(self, fmt):
        jeśli nie jest_instancją(fmt, tekst):
            podnieś BłądTypu("musi być tekstem, nie %s" % rodzaj(fmt).__name__)
        jeśli długość(fmt) != 0:
            zwróć self.strftime(fmt)
        zwróć tekst(self)

    definiuj isoformat(self):
        """Return the date formatted according to ISO.

        This is 'YYYY-MM-DD'.

        References:
        - https://www.w3.org/TR/NOTE-datetime
        - https://www.cl.cam.ac.uk/~mgk25/iso-time.html
        """
        zwróć "%04d-%02d-%02d" % (self._year, self._month, self._day)

    __str__ = isoformat

    # Read-only field accessors
    @właściwość
    definiuj year(self):
        """year (1-9999)"""
        zwróć self._year

    @właściwość
    definiuj month(self):
        """month (1-12)"""
        zwróć self._month

    @właściwość
    definiuj day(self):
        """day (1-31)"""
        zwróć self._day

    # Standard conversions, __eq__, __le__, __lt__, __ge__, __gt__,
    # __hash__ (and helpers)

    definiuj timetuple(self):
        "Return local time tuple compatible with time.localtime()."
        zwróć _build_struct_time(self._year, self._month, self._day,
                                  0, 0, 0, -1)

    definiuj toordinal(self):
        """Return proleptic Gregorian ordinal for the year, month and day.

        January 1 of year 1 is day 1.  Only the year, month and day values
        contribute to the result.
        """
        zwróć _ymd2ord(self._year, self._month, self._day)

    definiuj replace(self, year=Nic, month=Nic, day=Nic):
        """Return a new date with new values for the specified fields."""
        jeśli year jest Nic:
            year = self._year
        jeśli month jest Nic:
            month = self._month
        jeśli day jest Nic:
            day = self._day
        zwróć rodzaj(self)(year, month, day)

    __replace__ = replace

    # Comparisons of date objects with other.

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, date) oraz nie jest_instancją(other, datetime):
            zwróć self._cmp(other) == 0
        zwróć Niezaimplementowane

    definiuj __le__(self, other):
        jeśli jest_instancją(other, date) oraz nie jest_instancją(other, datetime):
            zwróć self._cmp(other) <= 0
        zwróć Niezaimplementowane

    definiuj __lt__(self, other):
        jeśli jest_instancją(other, date) oraz nie jest_instancją(other, datetime):
            zwróć self._cmp(other) < 0
        zwróć Niezaimplementowane

    definiuj __ge__(self, other):
        jeśli jest_instancją(other, date) oraz nie jest_instancją(other, datetime):
            zwróć self._cmp(other) >= 0
        zwróć Niezaimplementowane

    definiuj __gt__(self, other):
        jeśli jest_instancją(other, date) oraz nie jest_instancją(other, datetime):
            zwróć self._cmp(other) > 0
        zwróć Niezaimplementowane

    definiuj _cmp(self, other):
        zapewnij jest_instancją(other, date)
        zapewnij nie jest_instancją(other, datetime)
        y, m, d = self._year, self._month, self._day
        y2, m2, d2 = other._year, other._month, other._day
        zwróć _cmp((y, m, d), (y2, m2, d2))

    definiuj __hash__(self):
        "Hash."
        jeśli self._hashcode == -1:
            self._hashcode = skrót(self._getstate())
        zwróć self._hashcode

    # Computations

    definiuj __add__(self, other):
        "Add a date to a timedelta."
        jeśli jest_instancją(other, timedelta):
            o = self.toordinal() + other.days
            jeśli 0 < o <= _MAXORDINAL:
                zwróć rodzaj(self).fromordinal(o)
            podnieś BłądPrzepełnienia("wynik poza zakresem")
        zwróć Niezaimplementowane

    __radd__ = __add__

    definiuj __sub__(self, other):
        """Subtract two dates, or a date and a timedelta."""
        jeśli jest_instancją(other, timedelta):
            zwróć self + timedelta(-other.days)
        jeśli jest_instancją(other, date):
            days1 = self.toordinal()
            days2 = other.toordinal()
            zwróć timedelta(days1 - days2)
        zwróć Niezaimplementowane

    definiuj weekday(self):
        "Return day of the week, where Monday == 0 ... Sunday == 6."
        zwróć (self.toordinal() + 6) % 7

    # Day-of-the-week and week-of-the-year, according to ISO

    definiuj isoweekday(self):
        "Return day of the week, where Monday == 1 ... Sunday == 7."
        # 1-Jan-0001 is a Monday
        zwróć self.toordinal() % 7 albo 7

    definiuj isocalendar(self):
        """Return a named tuple containing ISO year, week number, and weekday.

        The first ISO week of the year is the (Mon-Sun) week
        containing the year's first Thursday; everything else derives
        from that.

        The first week is 1; Monday is 1 ... Sunday is 7.

        ISO calendar algorithm taken from
        https://www.phys.uu.nl/~vgent/calendar/isocalendar.htm
        (used with permission)
        """
        year = self._year
        week1monday = _isoweek1monday(year)
        today = _ymd2ord(self._year, self._month, self._day)
        # Internally, week and day have origin 0
        week, day = dziel_i_reszta(today - week1monday, 7)
        jeśli week < 0:
            year -= 1
            week1monday = _isoweek1monday(year)
            week, day = dziel_i_reszta(today - week1monday, 7)
        albo_jeśli week >= 52:
            jeśli today >= _isoweek1monday(year+1):
                year += 1
                week = 0
        zwróć _IsoCalendarDate(year, week+1, day+1)

    # Pickle support.

    definiuj _getstate(self):
        yhi, ylo = dziel_i_reszta(self._year, 256)
        zwróć bajty([yhi, ylo, self._month, self._day]),

    definiuj __setstate(self, string):
        yhi, ylo, self._month, self._day = string
        self._year = yhi * 256 + ylo

    definiuj __reduce__(self):
        zwróć (self.__class__, self._getstate())

_date_class = date  # so functions w/ args named "date" can get at the class

date.min = date(1, 1, 1)
date.max = date(9999, 12, 31)
date.resolution = timedelta(days=1)


klasa tzinfo:
    """Abstract base class for time zone info objects.

    Subclasses must override the tzname(), utcoffset() and dst() methods.
    """
    __slots__ = ()

    definiuj tzname(self, dt):
        "datetime -> string name of time zone."
        podnieś BłądNiezaimplementowania("klasa pochodna tzinfo musi przesłaniać tzname()")

    definiuj utcoffset(self, dt):
        "datetime -> timedelta, positive for east of UTC, negative for west of UTC"
        podnieś BłądNiezaimplementowania("klasa pochodna tzinfo musi przesłaniać utcoffset()")

    definiuj dst(self, dt):
        """datetime -> DST offset as timedelta, positive for east of UTC.

        Return 0 if DST not in effect.  utcoffset() must include the DST
        offset.
        """
        podnieś BłądNiezaimplementowania("klasa pochodna tzinfo musi przesłaniać dst()")

    definiuj fromutc(self, dt):
        "datetime in UTC -> datetime in local time."

        jeśli nie jest_instancją(dt, datetime):
            podnieś BłądTypu("fromutc() wymaga argumentu datetime")
        jeśli dt.tzinfo jest nie self:
            podnieś BłądWartości("dt.tzinfo nie jest self")

        dtoff = dt.utcoffset()
        jeśli dtoff jest Nic:
            podnieś BłądWartości("fromutc() wymaga wyniku utcoffset() innego niż None")

        # See the long comment block at the end of this file for an
        # explanation of this algorithm.
        dtdst = dt.dst()
        jeśli dtdst jest Nic:
            podnieś BłądWartości("fromutc() wymaga wyniku dst() innego niż None")
        delta = dtoff - dtdst
        jeśli delta:
            dt += delta
            dtdst = dt.dst()
            jeśli dtdst jest Nic:
                podnieś BłądWartości("fromutc(): dt.dst zwróciło niespójne wyniki; nie można przekonwertować")
        zwróć dt + dtdst

    # Pickle support.

    definiuj __reduce__(self):
        getinitargs = pobierz_atrybut(self, "__getinitargs__", Nic)
        jeśli getinitargs:
            args = getinitargs()
        inaczej:
            args = ()
        zwróć (self.__class__, args, self.__getstate__())


klasa IsoCalendarDate(krotka):

    definiuj __new__(cls, year, week, weekday, /):
        zwróć nadklasa().__new__(cls, (year, week, weekday))

    @właściwość
    definiuj year(self):
        zwróć self[0]

    @właściwość
    definiuj week(self):
        zwróć self[1]

    @właściwość
    definiuj weekday(self):
        zwróć self[2]

    definiuj __reduce__(self):
        # This code is intended to pickle the object without making the
        # class public. See https://bugs.python.org/msg352381
        zwróć (krotka, (krotka(self),))

    definiuj __repr__(self):
        zwróć (f'{self.__class__.__name__}'
                f'(year={self[0]}, week={self[1]}, weekday={self[2]})')


_IsoCalendarDate = IsoCalendarDate
usuń IsoCalendarDate
_tzinfo_class = tzinfo

klasa time:
    """Time with time zone.

    Constructors:

    __new__()
    strptime()

    Operators:

    __repr__, __str__
    __eq__, __le__, __lt__, __ge__, __gt__, __hash__

    Methods:

    strftime()
    isoformat()
    utcoffset()
    tzname()
    dst()

    Properties (readonly):
    hour, minute, second, microsecond, tzinfo, fold
    """
    __slots__ = '_hour', '_minute', '_second', '_microsecond', '_tzinfo', '_hashcode', '_fold'

    definiuj __new__(cls, hour=0, minute=0, second=0, microsecond=0, tzinfo=Nic, *, fold=0):
        """Constructor.

        Arguments:

        hour, minute (required)
        second, microsecond (default to zero)
        tzinfo (default to None)
        fold (keyword only, default to zero)
        """
        jeśli (jest_instancją(hour, (bajty, tekst)) oraz długość(hour) == 6 oraz
            kod_znaku(hour[0:1])&0x7F < 24):
            # Pickle support
            jeśli jest_instancją(hour, tekst):
                spróbuj:
                    hour = hour.encode('latin1')
                wyjąwszy BłądKodowaniaUnicode:
                    # More informative error message.
                    podnieś BłądWartości(
                        "Nie udało się zakodować tekstu latin1 podczas deserializacji obiektu time. Zakładano pickle.load(data, encoding='latin1').")
            self = obiekt.__new__(cls)
            self.__setstate(hour, minute albo Nic)
            self._hashcode = -1
            zwróć self
        hour, minute, second, microsecond, fold = _check_time_fields(
            hour, minute, second, microsecond, fold)
        _check_tzinfo_arg(tzinfo)
        self = obiekt.__new__(cls)
        self._hour = hour
        self._minute = minute
        self._second = second
        self._microsecond = microsecond
        self._tzinfo = tzinfo
        self._hashcode = -1
        self._fold = fold
        zwróć self

    @metoda_klasowa

    definiuj strptime(cls, date_string, format):
        """Parse string according to the given time format (like time.strptime()).

        For a list of supported format codes, see the documentation:
            https://docs.python.org/3/library/datetime.html#format-codes
        """
        importuj _strptime
        zwróć _strptime._strptime_datetime_time(cls, date_string, format)

    # Read-only field accessors
    @właściwość
    definiuj hour(self):
        """hour (0-23)"""
        zwróć self._hour

    @właściwość
    definiuj minute(self):
        """minute (0-59)"""
        zwróć self._minute

    @właściwość
    definiuj second(self):
        """second (0-59)"""
        zwróć self._second

    @właściwość
    definiuj microsecond(self):
        """microsecond (0-999999)"""
        zwróć self._microsecond

    @właściwość
    definiuj tzinfo(self):
        """timezone info object"""
        zwróć self._tzinfo

    @właściwość
    definiuj fold(self):
        zwróć self._fold

    # Standard conversions, __hash__ (and helpers)

    # Comparisons of time objects with other.

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, time):
            zwróć self._cmp(other, allow_mixed=Prawda) == 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __le__(self, other):
        jeśli jest_instancją(other, time):
            zwróć self._cmp(other) <= 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __lt__(self, other):
        jeśli jest_instancją(other, time):
            zwróć self._cmp(other) < 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __ge__(self, other):
        jeśli jest_instancją(other, time):
            zwróć self._cmp(other) >= 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __gt__(self, other):
        jeśli jest_instancją(other, time):
            zwróć self._cmp(other) > 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj _cmp(self, other, allow_mixed=Fałsz):
        zapewnij jest_instancją(other, time)
        mytz = self._tzinfo
        ottz = other._tzinfo
        myoff = otoff = Nic

        jeśli mytz jest ottz:
            base_compare = Prawda
        inaczej:
            myoff = self.utcoffset()
            otoff = other.utcoffset()
            base_compare = myoff == otoff

        jeśli base_compare:
            zwróć _cmp((self._hour, self._minute, self._second,
                         self._microsecond),
                        (other._hour, other._minute, other._second,
                         other._microsecond))
        jeśli myoff jest Nic albo otoff jest Nic:
            jeśli allow_mixed:
                zwróć 2 # arbitrary non-zero value
            inaczej:
                podnieś BłądTypu("nie można porównywać czasów naive i aware")
        myhhmm = self._hour * 60 + self._minute - myoff//timedelta(minutes=1)
        othhmm = other._hour * 60 + other._minute - otoff//timedelta(minutes=1)
        zwróć _cmp((myhhmm, self._second, self._microsecond),
                    (othhmm, other._second, other._microsecond))

    definiuj __hash__(self):
        """Hash."""
        jeśli self._hashcode == -1:
            jeśli self.fold:
                t = self.replace(fold=0)
            inaczej:
                t = self
            tzoff = t.utcoffset()
            jeśli nie tzoff:  # zero or None
                self._hashcode = skrót(t._getstate()[0])
            inaczej:
                h, m = dziel_i_reszta(timedelta(hours=self.hour, minutes=self.minute) - tzoff,
                              timedelta(hours=1))
                zapewnij nie m % timedelta(minutes=1), "whole minute"
                m //= timedelta(minutes=1)
                jeśli 0 <= h < 24:
                    self._hashcode = skrót(time(h, m, self.second, self.microsecond))
                inaczej:
                    self._hashcode = skrót((h, m, self.second, self.microsecond))
        zwróć self._hashcode

    # Conversion to string

    definiuj _tzstr(self):
        """Return formatted timezone offset (+xx:xx) or an empty string."""
        off = self.utcoffset()
        zwróć _format_offset(off)

    definiuj __repr__(self):
        """Convert to formal string, for repr()."""
        jeśli self._microsecond != 0:
            s = ", %d, %d" % (self._second, self._microsecond)
        albo_jeśli self._second != 0:
            s = ", %d" % self._second
        inaczej:
            s = ""
        s = "%s%s(%d, %d%s)" % (_get_class_module(self),
                                self.__class__.__qualname__,
                                self._hour, self._minute, s)
        jeśli self._tzinfo jest nie Nic:
            zapewnij s[-1:] == ")"
            s = s[:-1] + ", tzinfo=%r" % self._tzinfo + ")"
        jeśli self._fold:
            zapewnij s[-1:] == ")"
            s = s[:-1] + ", fold=1)"
        zwróć s

    definiuj isoformat(self, timespec='auto'):
        """Return the time formatted according to ISO.

        The full format is 'HH:MM:SS.mmmmmm+zz:zz'. By default, the fractional
        part is omitted if self.microsecond == 0.

        The optional argument timespec specifies the number of additional
        terms of the time to include. Valid options are 'auto', 'hours',
        'minutes', 'seconds', 'milliseconds' and 'microseconds'.
        """
        s = _format_time(self._hour, self._minute, self._second,
                          self._microsecond, timespec)
        tz = self._tzstr()
        jeśli tz:
            s += tz
        zwróć s

    __str__ = isoformat

    @metoda_klasowa
    definiuj fromisoformat(cls, time_string):
        """Construct a time from a string in one of the ISO 8601 formats."""
        jeśli nie jest_instancją(time_string, tekst):
            podnieś BłądTypu('fromisoformat: argument musi być tekstem')

        # The spec actually requires that time-only ISO 8601 strings start with
        # T, but the extended format allows this to be omitted as long as there
        # is no ambiguity with date strings.
        time_string = time_string.removeprefix('T')

        spróbuj:
            time_components, _, error_from_components, error_from_tz = (
                _parse_isoformat_time(time_string)
            )
        wyjąwszy BłądWartości:
            podnieś BłądWartości(
                f'Nieprawidłowy tekst isoformat: {time_string!r}') od Nic
        inaczej:
            jeśli error_from_tz:
                podnieś error_from_tz
            jeśli error_from_components:
                podnieś BłądWartości(
                    "Minuta, sekunda i mikrosekunda muszą wynosić 0, gdy godzina to 24"
                )

            zwróć cls(*time_components)

    definiuj strftime(self, format):
        """Format using strftime().  The date part of the timestamp passed
        to underlying strftime should not be used.

        For a list of supported format codes, see the documentation:
            https://docs.python.org/3/library/datetime.html#format-codes
        """
        # The year must be >= 1000 else Python's strftime implementation
        # can raise a bogus exception.
        timetuple = (1900, 1, 1,
                     self._hour, self._minute, self._second,
                     0, 1, -1)
        zwróć _wrap_strftime(self, format, timetuple)

    definiuj __format__(self, fmt):
        jeśli nie jest_instancją(fmt, tekst):
            podnieś BłądTypu("musi być tekstem, nie %s" % rodzaj(fmt).__name__)
        jeśli długość(fmt) != 0:
            zwróć self.strftime(fmt)
        zwróć tekst(self)

    # Timezone functions

    definiuj utcoffset(self):
        """Return the timezone offset as timedelta, positive east of UTC
         (negative west of UTC)."""
        jeśli self._tzinfo jest Nic:
            zwróć Nic
        offset = self._tzinfo.utcoffset(Nic)
        _check_utc_offset("utcoffset", offset)
        zwróć offset

    definiuj tzname(self):
        """Return the timezone name.

        Note that the name is 100% informational -- there's no requirement that
        it mean anything in particular. For example, "GMT", "UTC", "-500",
        "-5:00", "EDT", "US/Eastern", "America/New York" are all valid replies.
        """
        jeśli self._tzinfo jest Nic:
            zwróć Nic
        name = self._tzinfo.tzname(Nic)
        _check_tzname(name)
        zwróć name

    definiuj dst(self):
        """Return 0 if DST is not in effect, or the DST offset (as timedelta
        positive eastward) if DST is in effect.

        This is purely informational; the DST offset has already been added to
        the UTC offset returned by utcoffset() if applicable, so there's no
        need to consult dst() unless you're interested in displaying the DST
        info.
        """
        jeśli self._tzinfo jest Nic:
            zwróć Nic
        offset = self._tzinfo.dst(Nic)
        _check_utc_offset("dst", offset)
        zwróć offset

    definiuj replace(self, hour=Nic, minute=Nic, second=Nic, microsecond=Nic,
                tzinfo=Prawda, *, fold=Nic):
        """Return a new time with new values for the specified fields."""
        jeśli hour jest Nic:
            hour = self.hour
        jeśli minute jest Nic:
            minute = self.minute
        jeśli second jest Nic:
            second = self.second
        jeśli microsecond jest Nic:
            microsecond = self.microsecond
        jeśli tzinfo jest Prawda:
            tzinfo = self.tzinfo
        jeśli fold jest Nic:
            fold = self._fold
        zwróć rodzaj(self)(hour, minute, second, microsecond, tzinfo, fold=fold)

    __replace__ = replace

    # Pickle support.

    definiuj _getstate(self, protocol=3):
        us2, us3 = dziel_i_reszta(self._microsecond, 256)
        us1, us2 = dziel_i_reszta(us2, 256)
        h = self._hour
        jeśli self._fold oraz protocol > 3:
            h += 128
        basestate = bajty([h, self._minute, self._second,
                           us1, us2, us3])
        jeśli self._tzinfo jest Nic:
            zwróć (basestate,)
        inaczej:
            zwróć (basestate, self._tzinfo)

    definiuj __setstate(self, string, tzinfo):
        jeśli tzinfo jest nie Nic oraz nie jest_instancją(tzinfo, _tzinfo_class):
            podnieś BłądTypu("nieprawidłowy argument stanu tzinfo")
        h, self._minute, self._second, us1, us2, us3 = string
        jeśli h > 127:
            self._fold = 1
            self._hour = h - 128
        inaczej:
            self._fold = 0
            self._hour = h
        self._microsecond = (((us1 << 8) | us2) << 8) | us3
        self._tzinfo = tzinfo

    definiuj __reduce_ex__(self, protocol):
        zwróć (self.__class__, self._getstate(protocol))

    definiuj __reduce__(self):
        zwróć self.__reduce_ex__(2)

_time_class = time  # so functions w/ args named "time" can get at the class

time.min = time(0, 0, 0)
time.max = time(23, 59, 59, 999999)
time.resolution = timedelta(microseconds=1)


klasa datetime(date):
    """A combination of a date and a time.

    The year, month and day arguments are required. tzinfo may be None, or an
    instance of a tzinfo subclass. The remaining arguments may be ints.
    """
    __slots__ = time.__slots__

    definiuj __new__(cls, year, month=Nic, day=Nic, hour=0, minute=0, second=0,
                microsecond=0, tzinfo=Nic, *, fold=0):
        jeśli (jest_instancją(year, (bajty, tekst)) oraz długość(year) == 10 oraz
            1 <= kod_znaku(year[2:3])&0x7F <= 12):
            # Pickle support
            jeśli jest_instancją(year, tekst):
                spróbuj:
                    year = bajty(year, 'latin1')
                wyjąwszy BłądKodowaniaUnicode:
                    # More informative error message.
                    podnieś BłądWartości(
                        "Nie udało się zakodować tekstu latin1 podczas deserializacji obiektu datetime. Zakładano pickle.load(data, encoding='latin1').")
            self = obiekt.__new__(cls)
            self.__setstate(year, month)
            self._hashcode = -1
            zwróć self
        year, month, day = _check_date_fields(year, month, day)
        hour, minute, second, microsecond, fold = _check_time_fields(
            hour, minute, second, microsecond, fold)
        _check_tzinfo_arg(tzinfo)
        self = obiekt.__new__(cls)
        self._year = year
        self._month = month
        self._day = day
        self._hour = hour
        self._minute = minute
        self._second = second
        self._microsecond = microsecond
        self._tzinfo = tzinfo
        self._hashcode = -1
        self._fold = fold
        zwróć self

    # Read-only field accessors
    @właściwość
    definiuj hour(self):
        """hour (0-23)"""
        zwróć self._hour

    @właściwość
    definiuj minute(self):
        """minute (0-59)"""
        zwróć self._minute

    @właściwość
    definiuj second(self):
        """second (0-59)"""
        zwróć self._second

    @właściwość
    definiuj microsecond(self):
        """microsecond (0-999999)"""
        zwróć self._microsecond

    @właściwość
    definiuj tzinfo(self):
        """timezone info object"""
        zwróć self._tzinfo

    @właściwość
    definiuj fold(self):
        zwróć self._fold

    @metoda_klasowa
    definiuj _fromtimestamp(cls, t, utc, tz):
        """Construct a datetime from a POSIX timestamp (like time.time()).

        A timezone info object may be passed in as well.
        """
        frac, t = _math.modf(t)
        us = zaokrąglij(frac * 1e6)
        jeśli us >= 1000000:
            t += 1
            us -= 1000000
        albo_jeśli us < 0:
            t -= 1
            us += 1000000

        converter = _time.gmtime jeśli utc inaczej _time.localtime
        y, m, d, hh, mm, ss, weekday, jday, dst = converter(t)
        ss = minimum(ss, 59)    # clamp out leap seconds if the platform has them
        result = cls(y, m, d, hh, mm, ss, us, tz)
        jeśli tz jest Nic oraz nie utc:
            # As of version 2015f max fold in IANA database is
            # 23 hours at 1969-09-30 13:00:00 in Kwajalein.
            # Let's probe 24 hours in the past to detect a transition:
            max_fold_seconds = 24 * 3600

            # On Windows localtime_s throws an OSError for negative values,
            # thus we can't perform fold detection for values of time less
            # than the max time fold. See comments in _datetimemodule's
            # version of this method for more details.
            jeśli t < max_fold_seconds oraz sys.platform.startswith("win"):
                zwróć result

            y, m, d, hh, mm, ss = converter(t - max_fold_seconds)[:6]
            probe1 = cls(y, m, d, hh, mm, ss, us, tz)
            trans = result - probe1 - timedelta(0, max_fold_seconds)
            jeśli trans.days < 0:
                y, m, d, hh, mm, ss = converter(t + trans // timedelta(0, 1))[:6]
                probe2 = cls(y, m, d, hh, mm, ss, us, tz)
                jeśli probe2 == result:
                    result._fold = 1
        albo_jeśli tz jest nie Nic:
            result = tz.fromutc(result)
        zwróć result

    @metoda_klasowa
    definiuj fromtimestamp(cls, timestamp, tz=Nic):
        """Construct a datetime from a POSIX timestamp (like time.time()).

        A timezone info object may be passed in as well.
        """
        _check_tzinfo_arg(tz)

        zwróć cls._fromtimestamp(timestamp, tz jest nie Nic, tz)

    @metoda_klasowa
    definiuj utcfromtimestamp(cls, t):
        """Construct a naive UTC datetime from a POSIX timestamp."""
        importuj warnings
        warnings.warn("datetime.datetime.utcfromtimestamp() is deprecated and scheduled "
                      "for removal in a future version. Use timezone-aware "
                      "objects to represent datetimes in UTC: "
                      "datetime.datetime.fromtimestamp(t, datetime.UTC).",
                      OstrzeżeniePrzestarzenia,
                      stacklevel=2)
        zwróć cls._fromtimestamp(t, Prawda, Nic)

    @metoda_klasowa
    definiuj now(cls, tz=Nic):
        "Construct a datetime from time.time() and optional time zone info."
        t = _time.time()
        zwróć cls.fromtimestamp(t, tz)

    @metoda_klasowa
    definiuj utcnow(cls):
        "Construct a UTC datetime from time.time()."
        importuj warnings
        warnings.warn("datetime.datetime.utcnow() is deprecated and scheduled for "
                      "removal in a future version. Use timezone-aware "
                      "objects to represent datetimes in UTC: "
                      "datetime.datetime.now(datetime.UTC).",
                      OstrzeżeniePrzestarzenia,
                      stacklevel=2)
        t = _time.time()
        zwróć cls._fromtimestamp(t, Prawda, Nic)

    @metoda_klasowa
    definiuj combine(cls, date, time, tzinfo=Prawda):
        "Construct a datetime from a given date and a given time."
        jeśli nie jest_instancją(date, _date_class):
            podnieś BłądTypu("argument date musi być instancją date")
        jeśli nie jest_instancją(time, _time_class):
            podnieś BłądTypu("argument time musi być instancją time")
        jeśli tzinfo jest Prawda:
            tzinfo = time.tzinfo
        zwróć cls(date.year, date.month, date.day,
                   time.hour, time.minute, time.second, time.microsecond,
                   tzinfo, fold=time.fold)

    @metoda_klasowa
    definiuj fromisoformat(cls, date_string):
        """Construct a datetime from a string in one of the ISO 8601 formats."""
        jeśli nie jest_instancją(date_string, tekst):
            podnieś BłądTypu('fromisoformat: argument musi być tekstem')

        jeśli długość(date_string) < 7:
            podnieś BłądWartości(f'Nieprawidłowy tekst isoformat: {date_string!r}')

        # Split this at the separator
        spróbuj:
            separator_location = _find_isoformat_datetime_separator(date_string)
            dstr = date_string[0:separator_location]
            tstr = date_string[(separator_location+1):]

            date_components = _parse_isoformat_date(dstr)
        wyjąwszy BłądWartości:
            podnieś BłądWartości(
                f'Nieprawidłowy tekst isoformat: {date_string!r}') od Nic

        jeśli separator_location < długość(date_string):
            spróbuj:
                (time_components,
                 became_next_day,
                 error_from_components,
                 error_from_tz) = _parse_isoformat_time(tstr)
            wyjąwszy BłądWartości:
                podnieś BłądWartości(
                    f'Nieprawidłowy tekst isoformat: {date_string!r}') od Nic
            inaczej:
                jeśli error_from_tz:
                    podnieś error_from_tz
                jeśli error_from_components:
                    podnieś BłądWartości("minuta, sekunda i mikrosekunda muszą wynosić 0, gdy godzina to 24")

                jeśli became_next_day:
                    year, month, day = date_components
                    # Only wrap day/month when it was previously valid
                    jeśli 1 <= month <= 12 oraz 1 <= day <= (days_in_month := _days_in_month(year, month)):
                        # Calculate midnight of the next day
                        day += 1
                        jeśli day > days_in_month:
                            day = 1
                            month += 1
                            jeśli month > 12:
                                month = 1
                                year += 1
                        date_components = [year, month, day]
        inaczej:
            time_components = [0, 0, 0, 0, Nic]

        zwróć cls(*(date_components + time_components))

    definiuj timetuple(self):
        "Return local time tuple compatible with time.localtime()."
        dst = self.dst()
        jeśli dst jest Nic:
            dst = -1
        albo_jeśli dst:
            dst = 1
        inaczej:
            dst = 0
        zwróć _build_struct_time(self.year, self.month, self.day,
                                  self.hour, self.minute, self.second,
                                  dst)

    definiuj _mktime(self):
        """Return integer POSIX timestamp."""
        epoch = datetime(1970, 1, 1)
        max_fold_seconds = 24 * 3600
        t = (self - epoch) // timedelta(0, 1)
        definiuj local(u):
            y, m, d, hh, mm, ss = _time.localtime(u)[:6]
            zwróć (datetime(y, m, d, hh, mm, ss) - epoch) // timedelta(0, 1)

        # Our goal is to solve t = local(u) for u.
        a = local(t) - t
        u1 = t - a
        t1 = local(u1)
        jeśli t1 == t:
            # We found one solution, but it may not be the one we need.
            # Look for an earlier solution (if `fold` is 0), or a
            # later one (if `fold` is 1).
            u2 = u1 + (-max_fold_seconds, max_fold_seconds)[self.fold]
            b = local(u2) - u2
            jeśli a == b:
                zwróć u1
        inaczej:
            b = t1 - u1
            zapewnij a != b
        u2 = t - b
        t2 = local(u2)
        jeśli t2 == t:
            zwróć u2
        jeśli t1 == t:
            zwróć u1
        # We have found both offsets a and b, but neither t - a nor t - b is
        # a solution.  This means t is in the gap.
        zwróć (maksimum, minimum)[self.fold](u1, u2)


    definiuj timestamp(self):
        "Return POSIX timestamp as float"
        jeśli self._tzinfo jest Nic:
            s = self._mktime()
            zwróć s + self.microsecond / 1e6
        inaczej:
            zwróć (self - _EPOCH).total_seconds()

    definiuj utctimetuple(self):
        "Return UTC time tuple compatible with time.gmtime()."
        offset = self.utcoffset()
        jeśli offset:
            self -= offset
        y, m, d = self.year, self.month, self.day
        hh, mm, ss = self.hour, self.minute, self.second
        zwróć _build_struct_time(y, m, d, hh, mm, ss, 0)

    definiuj date(self):
        "Return the date part."
        zwróć date(self._year, self._month, self._day)

    definiuj time(self):
        "Return the time part, with tzinfo None."
        zwróć time(self.hour, self.minute, self.second, self.microsecond, fold=self.fold)

    definiuj timetz(self):
        "Return the time part, with same tzinfo."
        zwróć time(self.hour, self.minute, self.second, self.microsecond,
                    self._tzinfo, fold=self.fold)

    definiuj replace(self, year=Nic, month=Nic, day=Nic, hour=Nic,
                minute=Nic, second=Nic, microsecond=Nic, tzinfo=Prawda,
                *, fold=Nic):
        """Return a new datetime with new values for the specified fields."""
        jeśli year jest Nic:
            year = self.year
        jeśli month jest Nic:
            month = self.month
        jeśli day jest Nic:
            day = self.day
        jeśli hour jest Nic:
            hour = self.hour
        jeśli minute jest Nic:
            minute = self.minute
        jeśli second jest Nic:
            second = self.second
        jeśli microsecond jest Nic:
            microsecond = self.microsecond
        jeśli tzinfo jest Prawda:
            tzinfo = self.tzinfo
        jeśli fold jest Nic:
            fold = self.fold
        zwróć rodzaj(self)(year, month, day, hour, minute, second,
                          microsecond, tzinfo, fold=fold)

    __replace__ = replace

    definiuj _local_timezone(self):
        jeśli self.tzinfo jest Nic:
            ts = self._mktime()
            # Detect gap
            ts2 = self.replace(fold=1-self.fold)._mktime()
            jeśli ts2 != ts: # This happens in a gap or a fold
                jeśli (ts2 > ts) == self.fold:
                    ts = ts2
        inaczej:
            ts = (self - _EPOCH) // timedelta(seconds=1)
        localtm = _time.localtime(ts)
        # Extract TZ data
        gmtoff = localtm.tm_gmtoff
        zone = localtm.tm_zone
        zwróć timezone(timedelta(seconds=gmtoff), zone)

    definiuj astimezone(self, tz=Nic):
        jeśli tz jest Nic:
            tz = self._local_timezone()
        albo_jeśli nie jest_instancją(tz, tzinfo):
            podnieś BłądTypu("argument tz musi być instancją tzinfo")

        mytz = self.tzinfo
        jeśli mytz jest Nic:
            mytz = self._local_timezone()
            myoffset = mytz.utcoffset(self)
        inaczej:
            myoffset = mytz.utcoffset(self)
            jeśli myoffset jest Nic:
                mytz = self.replace(tzinfo=Nic)._local_timezone()
                myoffset = mytz.utcoffset(self)

        jeśli tz jest mytz:
            zwróć self

        # Convert self to UTC, and attach the new time zone object.
        utc = (self - myoffset).replace(tzinfo=tz)

        # Convert from UTC to tz's local time.
        zwróć tz.fromutc(utc)

    # Ways to produce a string.

    definiuj ctime(self):
        "Return ctime() style string."
        weekday = self.toordinal() % 7 albo 7
        zwróć "%s %s %2d %02d:%02d:%02d %04d" % (
            _DAYNAMES[weekday],
            _MONTHNAMES[self._month],
            self._day,
            self._hour, self._minute, self._second,
            self._year)

    definiuj isoformat(self, sep='T', timespec='auto'):
        """Return the time formatted according to ISO.

        The full format looks like 'YYYY-MM-DD HH:MM:SS.mmmmmm'.
        By default, the fractional part is omitted if self.microsecond == 0.

        If self.tzinfo is not None, the UTC offset is also attached, giving
        a full format of 'YYYY-MM-DD HH:MM:SS.mmmmmm+HH:MM'.

        Optional argument sep specifies the separator between date and
        time, default 'T'.

        The optional argument timespec specifies the number of additional
        terms of the time to include. Valid options are 'auto', 'hours',
        'minutes', 'seconds', 'milliseconds' and 'microseconds'.
        """
        s = ("%04d-%02d-%02d%c" % (self._year, self._month, self._day, sep) +
             _format_time(self._hour, self._minute, self._second,
                          self._microsecond, timespec))

        off = self.utcoffset()
        tz = _format_offset(off)
        jeśli tz:
            s += tz

        zwróć s

    definiuj __repr__(self):
        """Convert to formal string, for repr()."""
        L = [self._year, self._month, self._day,  # These are never zero
             self._hour, self._minute, self._second, self._microsecond]
        jeśli L[-1] == 0:
            usuń L[-1]
        jeśli L[-1] == 0:
            usuń L[-1]
        s = "%s%s(%s)" % (_get_class_module(self),
                          self.__class__.__qualname__,
                          ", ".join(przekształć(tekst, L)))
        jeśli self._tzinfo jest nie Nic:
            zapewnij s[-1:] == ")"
            s = s[:-1] + ", tzinfo=%r" % self._tzinfo + ")"
        jeśli self._fold:
            zapewnij s[-1:] == ")"
            s = s[:-1] + ", fold=1)"
        zwróć s

    definiuj __str__(self):
        "Convert to string, for str()."
        zwróć self.isoformat(sep=' ')

    @metoda_klasowa
    definiuj strptime(cls, date_string, format):
        """Parse string according to the given time format (like time.strptime()).

        For a list of supported format codes, see the documentation:
            https://docs.python.org/3/library/datetime.html#format-codes
        """
        importuj _strptime
        zwróć _strptime._strptime_datetime_datetime(cls, date_string, format)

    definiuj utcoffset(self):
        """Return the timezone offset as timedelta positive east of UTC (negative west of
        UTC)."""
        jeśli self._tzinfo jest Nic:
            zwróć Nic
        offset = self._tzinfo.utcoffset(self)
        _check_utc_offset("utcoffset", offset)
        zwróć offset

    definiuj tzname(self):
        """Return the timezone name.

        Note that the name is 100% informational -- there's no requirement that
        it mean anything in particular. For example, "GMT", "UTC", "-500",
        "-5:00", "EDT", "US/Eastern", "America/New York" are all valid replies.
        """
        jeśli self._tzinfo jest Nic:
            zwróć Nic
        name = self._tzinfo.tzname(self)
        _check_tzname(name)
        zwróć name

    definiuj dst(self):
        """Return 0 if DST is not in effect, or the DST offset (as timedelta
        positive eastward) if DST is in effect.

        This is purely informational; the DST offset has already been added to
        the UTC offset returned by utcoffset() if applicable, so there's no
        need to consult dst() unless you're interested in displaying the DST
        info.
        """
        jeśli self._tzinfo jest Nic:
            zwróć Nic
        offset = self._tzinfo.dst(self)
        _check_utc_offset("dst", offset)
        zwróć offset

    # Comparisons of datetime objects with other.

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, datetime):
            zwróć self._cmp(other, allow_mixed=Prawda) == 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __le__(self, other):
        jeśli jest_instancją(other, datetime):
            zwróć self._cmp(other) <= 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __lt__(self, other):
        jeśli jest_instancją(other, datetime):
            zwróć self._cmp(other) < 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __ge__(self, other):
        jeśli jest_instancją(other, datetime):
            zwróć self._cmp(other) >= 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj __gt__(self, other):
        jeśli jest_instancją(other, datetime):
            zwróć self._cmp(other) > 0
        inaczej:
            zwróć Niezaimplementowane

    definiuj _cmp(self, other, allow_mixed=Fałsz):
        zapewnij jest_instancją(other, datetime)
        mytz = self._tzinfo
        ottz = other._tzinfo
        myoff = otoff = Nic

        jeśli mytz jest ottz:
            base_compare = Prawda
        inaczej:
            myoff = self.utcoffset()
            otoff = other.utcoffset()
            # Assume that allow_mixed means that we are called from __eq__
            jeśli allow_mixed:
                jeśli myoff != self.replace(fold=nie self.fold).utcoffset():
                    zwróć 2
                jeśli otoff != other.replace(fold=nie other.fold).utcoffset():
                    zwróć 2
            base_compare = myoff == otoff

        jeśli base_compare:
            zwróć _cmp((self._year, self._month, self._day,
                         self._hour, self._minute, self._second,
                         self._microsecond),
                        (other._year, other._month, other._day,
                         other._hour, other._minute, other._second,
                         other._microsecond))
        jeśli myoff jest Nic albo otoff jest Nic:
            jeśli allow_mixed:
                zwróć 2 # arbitrary non-zero value
            inaczej:
                podnieś BłądTypu("nie można porównywać dat naive i aware")
        # XXX What follows could be done more efficiently...
        diff = self - other     # this will take offsets into account
        jeśli diff.days < 0:
            zwróć -1
        zwróć diff oraz 1 albo 0

    definiuj __add__(self, other):
        "Add a datetime and a timedelta."
        jeśli nie jest_instancją(other, timedelta):
            zwróć Niezaimplementowane
        delta = timedelta(self.toordinal(),
                          hours=self._hour,
                          minutes=self._minute,
                          seconds=self._second,
                          microseconds=self._microsecond)
        delta += other
        hour, rem = dziel_i_reszta(delta.seconds, 3600)
        minute, second = dziel_i_reszta(rem, 60)
        jeśli 0 < delta.days <= _MAXORDINAL:
            zwróć rodzaj(self).combine(date.fromordinal(delta.days),
                                      time(hour, minute, second,
                                           delta.microseconds,
                                           tzinfo=self._tzinfo))
        podnieś BłądPrzepełnienia("wynik poza zakresem")

    __radd__ = __add__

    definiuj __sub__(self, other):
        "Subtract two datetimes, or a datetime and a timedelta."
        jeśli nie jest_instancją(other, datetime):
            jeśli jest_instancją(other, timedelta):
                zwróć self + -other
            zwróć Niezaimplementowane

        days1 = self.toordinal()
        days2 = other.toordinal()
        secs1 = self._second + self._minute * 60 + self._hour * 3600
        secs2 = other._second + other._minute * 60 + other._hour * 3600
        base = timedelta(days1 - days2,
                         secs1 - secs2,
                         self._microsecond - other._microsecond)
        jeśli self._tzinfo jest other._tzinfo:
            zwróć base
        myoff = self.utcoffset()
        otoff = other.utcoffset()
        jeśli myoff == otoff:
            zwróć base
        jeśli myoff jest Nic albo otoff jest Nic:
            podnieś BłądTypu("nie można mieszać czasu naive i timezone-aware")
        zwróć base + otoff - myoff

    definiuj __hash__(self):
        jeśli self._hashcode == -1:
            jeśli self.fold:
                t = self.replace(fold=0)
            inaczej:
                t = self
            tzoff = t.utcoffset()
            jeśli tzoff jest Nic:
                self._hashcode = skrót(t._getstate()[0])
            inaczej:
                days = _ymd2ord(self.year, self.month, self.day)
                seconds = self.hour * 3600 + self.minute * 60 + self.second
                self._hashcode = skrót(timedelta(days, seconds, self.microsecond) - tzoff)
        zwróć self._hashcode

    # Pickle support.

    definiuj _getstate(self, protocol=3):
        yhi, ylo = dziel_i_reszta(self._year, 256)
        us2, us3 = dziel_i_reszta(self._microsecond, 256)
        us1, us2 = dziel_i_reszta(us2, 256)
        m = self._month
        jeśli self._fold oraz protocol > 3:
            m += 128
        basestate = bajty([yhi, ylo, m, self._day,
                           self._hour, self._minute, self._second,
                           us1, us2, us3])
        jeśli self._tzinfo jest Nic:
            zwróć (basestate,)
        inaczej:
            zwróć (basestate, self._tzinfo)

    definiuj __setstate(self, string, tzinfo):
        jeśli tzinfo jest nie Nic oraz nie jest_instancją(tzinfo, _tzinfo_class):
            podnieś BłądTypu("nieprawidłowy argument stanu tzinfo")
        (yhi, ylo, m, self._day, self._hour,
         self._minute, self._second, us1, us2, us3) = string
        jeśli m > 127:
            self._fold = 1
            self._month = m - 128
        inaczej:
            self._fold = 0
            self._month = m
        self._year = yhi * 256 + ylo
        self._microsecond = (((us1 << 8) | us2) << 8) | us3
        self._tzinfo = tzinfo

    definiuj __reduce_ex__(self, protocol):
        zwróć (self.__class__, self._getstate(protocol))

    definiuj __reduce__(self):
        zwróć self.__reduce_ex__(2)


datetime.min = datetime(1, 1, 1)
datetime.max = datetime(9999, 12, 31, 23, 59, 59, 999999)
datetime.resolution = timedelta(microseconds=1)


definiuj _isoweek1monday(year):
    # Helper to calculate the day number of the Monday starting week 1
    THURSDAY = 3
    firstday = _ymd2ord(year, 1, 1)
    firstweekday = (firstday + 6) % 7  # See weekday() above
    week1monday = firstday - firstweekday
    jeśli firstweekday > THURSDAY:
        week1monday += 7
    zwróć week1monday


klasa timezone(tzinfo):
    """Fixed offset from UTC implementation of tzinfo."""

    __slots__ = '_offset', '_name'

    # Sentinel value to disallow None
    _Omitted = obiekt()
    definiuj __new__(cls, offset, name=_Omitted):
        jeśli nie jest_instancją(offset, timedelta):
            podnieś BłądTypu("offset musi być obiektem timedelta")
        jeśli name jest cls._Omitted:
            jeśli nie offset:
                zwróć cls.utc
            name = Nic
        albo_jeśli nie jest_instancją(name, tekst):
            podnieś BłądTypu("name musi być tekstem")
        jeśli nie cls._minoffset <= offset <= cls._maxoffset:
            podnieś BłądWartości(f"przesunięcie musi być timedelta ściśle między -timedelta(hours=24) a timedelta(hours=24), nie {offset!r}")
        zwróć cls._create(offset, name)

    definiuj __init_subclass__(cls):
        podnieś BłądTypu("typ 'datetime.timezone' nie jest prawidłowym typem bazowym")

    @metoda_klasowa
    definiuj _create(cls, offset, name=Nic):
        self = tzinfo.__new__(cls)
        self._offset = offset
        self._name = name
        zwróć self

    definiuj __getinitargs__(self):
        """pickle support"""
        jeśli self._name jest Nic:
            zwróć (self._offset,)
        zwróć (self._offset, self._name)

    definiuj __eq__(self, other):
        jeśli jest_instancją(other, timezone):
            zwróć self._offset == other._offset
        zwróć Niezaimplementowane

    definiuj __hash__(self):
        zwróć skrót(self._offset)

    definiuj __repr__(self):
        """Convert to formal string, for repr().

        >>> tz = timezone.utc
        >>> repr(tz)
        'datetime.timezone.utc'
        >>> tz = timezone(timedelta(hours=-5), 'EST')
        >>> repr(tz)
        "datetime.timezone(datetime.timedelta(-1, 68400), 'EST')"
        """
        jeśli self jest self.utc:
            zwróć 'datetime.timezone.utc'
        jeśli self._name jest Nic:
            zwróć "%s%s(%r)" % (_get_class_module(self),
                                 self.__class__.__qualname__,
                                 self._offset)
        zwróć "%s%s(%r, %r)" % (_get_class_module(self),
                                 self.__class__.__qualname__,
                                 self._offset, self._name)

    definiuj __str__(self):
        zwróć self.tzname(Nic)

    definiuj utcoffset(self, dt):
        jeśli jest_instancją(dt, datetime) albo dt jest Nic:
            zwróć self._offset
        podnieś BłądTypu("argument utcoffset() musi być instancją datetime lub None")

    definiuj tzname(self, dt):
        jeśli jest_instancją(dt, datetime) albo dt jest Nic:
            jeśli self._name jest Nic:
                zwróć self._name_from_offset(self._offset)
            zwróć self._name
        podnieś BłądTypu("argument tzname() musi być instancją datetime lub None")

    definiuj dst(self, dt):
        jeśli jest_instancją(dt, datetime) albo dt jest Nic:
            zwróć Nic
        podnieś BłądTypu("argument dst() musi być instancją datetime lub None")

    definiuj fromutc(self, dt):
        jeśli jest_instancją(dt, datetime):
            jeśli dt.tzinfo jest nie self:
                podnieś BłądWartości("fromutc: dt.tzinfo nie jest self")
            zwróć dt + self._offset
        podnieś BłądTypu("argument fromutc() musi być instancją datetime lub None")

    _maxoffset = timedelta(hours=24, microseconds=-1)
    _minoffset = -_maxoffset

    @metoda_statyczna
    definiuj _name_from_offset(delta):
        jeśli nie delta:
            zwróć 'UTC'
        jeśli delta < timedelta(0):
            sign = '-'
            delta = -delta
        inaczej:
            sign = '+'
        hours, rest = dziel_i_reszta(delta, timedelta(hours=1))
        minutes, rest = dziel_i_reszta(rest, timedelta(minutes=1))
        seconds = rest.seconds
        microseconds = rest.microseconds
        jeśli microseconds:
            zwróć (f'UTC{sign}{hours:02d}:{minutes:02d}:{seconds:02d}'
                    f'.{microseconds:06d}')
        jeśli seconds:
            zwróć f'UTC{sign}{hours:02d}:{minutes:02d}:{seconds:02d}'
        zwróć f'UTC{sign}{hours:02d}:{minutes:02d}'

UTC = timezone.utc = timezone._create(timedelta(0))

# bpo-37642: These attributes are rounded to the nearest minute for backwards
# compatibility, even though the constructor will accept a wider range of
# values. This may change in the future.
timezone.min = timezone._create(-timedelta(hours=23, minutes=59))
timezone.max = timezone._create(timedelta(hours=23, minutes=59))
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# Some time zone algebra.  For a datetime x, let
#     x.n = x stripped of its timezone -- its naive time.
#     x.o = x.utcoffset(), and assuming that doesn't raise an exception or
#           return None
#     x.d = x.dst(), and assuming that doesn't raise an exception or
#           return None
#     x.s = x's standard offset, x.o - x.d
#
# Now some derived rules, where k is a duration (timedelta).
#
# 1. x.o = x.s + x.d
#    This follows from the definition of x.s.
#
# 2. If x and y have the same tzinfo member, x.s = y.s.
#    This is actually a requirement, an assumption we need to make about
#    sane tzinfo classes.
#
# 3. The naive UTC time corresponding to x is x.n - x.o.
#    This is again a requirement for a sane tzinfo class.
#
# 4. (x+k).s = x.s
#    This follows from #2, and that datetime.timetz+timedelta preserves tzinfo.
#
# 5. (x+k).n = x.n + k
#    Again follows from how arithmetic is defined.
#
# Now we can explain tz.fromutc(x).  Let's assume it's an interesting case
# (meaning that the various tzinfo methods exist, and don't blow up or return
# None when called).
#
# The function wants to return a datetime y with timezone tz, equivalent to x.
# x is already in UTC.
#
# By #3, we want
#
#     y.n - y.o = x.n                             [1]
#
# The algorithm starts by attaching tz to x.n, and calling that y.  So
# x.n = y.n at the start.  Then it wants to add a duration k to y, so that [1]
# becomes true; in effect, we want to solve [2] for k:
#
#    (y+k).n - (y+k).o = x.n                      [2]
#
# By #1, this is the same as
#
#    (y+k).n - ((y+k).s + (y+k).d) = x.n          [3]
#
# By #5, (y+k).n = y.n + k, which equals x.n + k because x.n=y.n at the start.
# Substituting that into [3],
#
#    x.n + k - (y+k).s - (y+k).d = x.n; the x.n terms cancel, leaving
#    k - (y+k).s - (y+k).d = 0; rearranging,
#    k = (y+k).s - (y+k).d; by #4, (y+k).s == y.s, so
#    k = y.s - (y+k).d
#
# On the RHS, (y+k).d can't be computed directly, but y.s can be, and we
# approximate k by ignoring the (y+k).d term at first.  Note that k can't be
# very large, since all offset-returning methods return a duration of magnitude
# less than 24 hours.  For that reason, if y is firmly in std time, (y+k).d must
# be 0, so ignoring it has no consequence then.
#
# In any case, the new value is
#
#     z = y + y.s                                 [4]
#
# It's helpful to step back at look at [4] from a higher level:  it's simply
# mapping from UTC to tz's standard time.
#
# At this point, if
#
#     z.n - z.o = x.n                             [5]
#
# we have an equivalent time, and are almost done.  The insecurity here is
# at the start of daylight time.  Picture US Eastern for concreteness.  The wall
# time jumps from 1:59 to 3:00, and wall hours of the form 2:MM don't make good
# sense then.  The docs ask that an Eastern tzinfo class consider such a time to
# be EDT (because it's "after 2"), which is a redundant spelling of 1:MM EST
# on the day DST starts.  We want to return the 1:MM EST spelling because that's
# the only spelling that makes sense on the local wall clock.
#
# In fact, if [5] holds at this point, we do have the standard-time spelling,
# but that takes a bit of proof.  We first prove a stronger result.  What's the
# difference between the LHS and RHS of [5]?  Let
#
#     diff = x.n - (z.n - z.o)                    [6]
#
# Now
#     z.n =                       by [4]
#     (y + y.s).n =               by #5
#     y.n + y.s =                 since y.n = x.n
#     x.n + y.s =                 since z and y are have the same tzinfo member,
#                                     y.s = z.s by #2
#     x.n + z.s
#
# Plugging that back into [6] gives
#
#     diff =
#     x.n - ((x.n + z.s) - z.o) =     expanding
#     x.n - x.n - z.s + z.o =         cancelling
#     - z.s + z.o =                   by #2
#     z.d
#
# So diff = z.d.
#
# If [5] is true now, diff = 0, so z.d = 0 too, and we have the standard-time
# spelling we wanted in the endcase described above.  We're done.  Contrarily,
# if z.d = 0, then we have a UTC equivalent, and are also done.
#
# If [5] is not true now, diff = z.d != 0, and z.d is the offset we need to
# add to z (in effect, z is in tz's standard time, and we need to shift the
# local clock into tz's daylight time).
#
# Let
#
#     z' = z + z.d = z + diff                     [7]
#
# and we can again ask whether
#
#     z'.n - z'.o = x.n                           [8]
#
# If so, we're done.  If not, the tzinfo class is insane, according to the
# assumptions we've made.  This also requires a bit of proof.  As before, let's
# compute the difference between the LHS and RHS of [8] (and skipping some of
# the justifications for the kinds of substitutions we've done several times
# already):
#
#     diff' = x.n - (z'.n - z'.o) =           replacing z'.n via [7]
#             x.n  - (z.n + diff - z'.o) =    replacing diff via [6]
#             x.n - (z.n + x.n - (z.n - z.o) - z'.o) =
#             x.n - z.n - x.n + z.n - z.o + z'.o =    cancel x.n
#             - z.n + z.n - z.o + z'.o =              cancel z.n
#             - z.o + z'.o =                      #1 twice
#             -z.s - z.d + z'.s + z'.d =          z and z' have same tzinfo
#             z'.d - z.d
#
# So z' is UTC-equivalent to x iff z'.d = z.d at this point.  If they are equal,
# we've found the UTC-equivalent so are done.  In fact, we stop with [7] and
# return z', not bothering to compute z'.d.
#
# How could z.d and z'd differ?  z' = z + z.d [7], so merely moving z' by
# a dst() offset, and starting *from* a time already in DST (we know z.d != 0),
# would have to change the result dst() returns:  we start in DST, and moving
# a little further into it takes us out of DST.
#
# There isn't a sane case where this can happen.  The closest it gets is at
# the end of DST, where there's an hour in UTC with no spelling in a hybrid
# tzinfo class.  In US Eastern, that's 5:MM UTC = 0:MM EST = 1:MM EDT.  During
# that hour, on an Eastern clock 1:MM is taken as being in standard time (6:MM
# UTC) because the docs insist on that, but 0:MM is taken as being in daylight
# time (4:MM UTC).  There is no local time mapping to 5:MM UTC.  The local
# clock jumps from 1:59 back to 1:00 again, and repeats the 1:MM hour in
# standard time.  Since that's what the local clock *does*, we want to map both
# UTC hours 5:MM and 6:MM to 1:MM Eastern.  The result is ambiguous
# in local time, but so it goes -- it's the way the local clock works.
#
# When x = 5:MM UTC is the input to this algorithm, x.o=0, y.o=-5 and y.d=0,
# so z=0:MM.  z.d=60 (minutes) then, so [5] doesn't hold and we keep going.
# z' = z + z.d = 1:MM then, and z'.d=0, and z'.d - z.d = -60 != 0 so [8]
# (correctly) concludes that z' is not UTC-equivalent to x.
#
# Because we know z.d said z was in daylight time (else [5] would have held and
# we would have stopped then), and we know z.d != z'.d (else [8] would have held
# and we have stopped then), and there are only 2 possible values dst() can
# return in Eastern, it follows that z'.d must be 0 (which it is in the example,
# but the reasoning doesn't depend on the example -- it depends on there being
# two possible dst() outcomes, one zero and the other non-zero).  Therefore
# z' must be in standard time, and is the spelling we want in this case.
#
# Note again that z' is not UTC-equivalent as far as the hybrid tzinfo class is
# concerned (because it takes z' as being in standard time rather than the
# daylight time we intend here), but returning it gives the real-life "local
# clock repeats an hour" behavior when mapping the "unspellable" UTC hour into
# tz.
#
# When the input is 6:MM, z=1:MM and z.d=0, and we stop at once, again with
# the 1:MM standard time spelling we want.
#
# So how can this break?  One of the assumptions must be violated.  Two
# possibilities:
#
# 1) [2] effectively says that y.s is invariant across all y belong to a given
#    time zone.  This isn't true if, for political reasons or continental drift,
#    a region decides to change its base offset from UTC.
#
# 2) There may be versions of "double daylight" time where the tail end of
#    the analysis gives up a step too early.  I haven't thought about that
#    enough to say.
#
# In any case, it's clear that the default fromutc() is strong enough to handle
# "almost all" time zones:  so long as the standard offset is invariant, it
# doesn't matter if daylight time transition points change from year to year, or
# if daylight time is skipped in some years; it doesn't matter how large or
# small dst() may get within its bounds; and it doesn't even matter if some
# perverse time zone returns a negative dst()).  So a breaking case must be
# pretty bizarre, and a tzinfo subclass can override fromutc() if it is.
