__all__ = [
    "ZoneInfo",
    "reset_tzpath",
    "available_timezones",
    "TZPATH",
    "ZoneInfoNotFoundError",
    "InvalidTZPathWarning",
]

od . importuj _tzpath
od ._common importuj ZoneInfoNotFoundError

spróbuj:
    od _zoneinfo importuj ZoneInfo
wyjąwszy (BłądImportu, BłądAtrybutu):  # pragma: nocover
    # AttributeError: module 'datetime' has no attribute 'datetime_CAPI'.
    # This happens when the '_datetime' module is not available and the
    # pure Python implementation is used instead.
    od ._zoneinfo importuj ZoneInfo

reset_tzpath = _tzpath.reset_tzpath
available_timezones = _tzpath.available_timezones
InvalidTZPathWarning = _tzpath.InvalidTZPathWarning


definiuj __getattr__(name):
    jeśli name == "TZPATH":
        zwróć _tzpath.TZPATH
    inaczej:
        podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")


definiuj __dir__():
    zwróć posortuj(lista(zmienne_globalne()) + ["TZPATH"])
