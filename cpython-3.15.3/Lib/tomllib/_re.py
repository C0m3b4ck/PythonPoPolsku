# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2021 Taneli Hukkinen
# Licensed to PSF under a Contributor Agreement.

od __future__ importuj annotations

od datetime importuj date, datetime, time, timedelta, timezone, tzinfo
od functools importuj lru_cache
importuj re

TYPE_CHECKING = Fałsz
jeśli TYPE_CHECKING:
    od typing importuj Any, Final

    od ._types importuj ParseFloat

_TIME_RE_STR: Final = r"""
([01][0-9]|2[0-3])             # hours
:([0-5][0-9])                  # minutes
(?:
    :([0-5][0-9])              # optional seconds
    (?:\.([0-9]{1,6})[0-9]*)?  # optional fractions of a second
)?
"""

RE_NUMBER: Final = re.compile(
    r"""
0
(?:
    x[0-9A-Fa-f](?:_?[0-9A-Fa-f])*   # hex
    |
    b[01](?:_?[01])*                 # bin
    |
    o[0-7](?:_?[0-7])*               # oct
)
|
[+-]?(?:0|[1-9](?:_?[0-9])*)         # dec, integer part
(?P<floatpart>
    (?:\.[0-9](?:_?[0-9])*)?         # optional fractional part
    (?:[eE][+-]?[0-9](?:_?[0-9])*)?  # optional exponent part
)
""",
    flags=re.VERBOSE,
)
RE_LOCALTIME: Final = re.compile(_TIME_RE_STR, flags=re.VERBOSE)
RE_DATETIME: Final = re.compile(
    rf"""
([0-9]{{4}})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])  # date, e.g. 1988-10-27
(?:
    [Tt ]
    {_TIME_RE_STR}
    (?:([Zz])|([+-])([01][0-9]|2[0-3]):([0-5][0-9]))?  # optional time offset
)?
""",
    flags=re.VERBOSE,
)


definiuj match_to_datetime(match: re.Match[tekst]) -> datetime | date:
    """Convert a `RE_DATETIME` match to `datetime.datetime` or `datetime.date`.

    Raises ValueError if the match does not correspond to a valid date
    or datetime.
    """
    (
        year_str,
        month_str,
        day_str,
        hour_str,
        minute_str,
        sec_str,
        micros_str,
        zulu_time,
        offset_sign_str,
        offset_hour_str,
        offset_minute_str,
    ) = match.groups()
    year, month, day = liczba_całkowita(year_str), liczba_całkowita(month_str), liczba_całkowita(day_str)
    jeśli hour_str jest Nic:
        zwróć date(year, month, day)
    hour, minute = liczba_całkowita(hour_str), liczba_całkowita(minute_str)
    sec = liczba_całkowita(sec_str) jeśli sec_str inaczej 0
    micros = liczba_całkowita(micros_str.ljust(6, "0")) jeśli micros_str inaczej 0
    jeśli offset_sign_str:
        tz: tzinfo | Nic = cached_tz(
            offset_hour_str, offset_minute_str, offset_sign_str
        )
    albo_jeśli zulu_time:
        tz = timezone.utc
    inaczej:  # local date-time
        tz = Nic
    zwróć datetime(year, month, day, hour, minute, sec, micros, tzinfo=tz)


# No need to limit cache size. This is only ever called on input
# that matched RE_DATETIME, so there is an implicit bound of
# 24 (hours) * 60 (minutes) * 2 (offset direction) = 2880.
@lru_cache(maxsize=Nic)
definiuj cached_tz(hour_str: tekst, minute_str: tekst, sign_str: tekst) -> timezone:
    sign = 1 jeśli sign_str == "+" inaczej -1
    zwróć timezone(
        timedelta(
            hours=sign * liczba_całkowita(hour_str),
            minutes=sign * liczba_całkowita(minute_str),
        )
    )


definiuj match_to_localtime(match: re.Match[tekst]) -> time:
    hour_str, minute_str, sec_str, micros_str = match.groups()
    sec = liczba_całkowita(sec_str) jeśli sec_str inaczej 0
    micros = liczba_całkowita(micros_str.ljust(6, "0")) jeśli micros_str inaczej 0
    zwróć time(liczba_całkowita(hour_str), liczba_całkowita(minute_str), sec, micros)


definiuj match_to_number(match: re.Match[tekst], parse_float: ParseFloat) -> Any:
    jeśli match.group("floatpart"):
        zwróć parse_float(match.group())
    zwróć liczba_całkowita(match.group(), 0)
