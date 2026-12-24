"""The asyncio package, tracking PEP 3156."""

# flake8: noqa

importuj sys

# This relies on each of the submodules having an __all__ variable.
od .base_events importuj *
od .coroutines importuj *
od .events importuj *
od .exceptions importuj *
od .futures importuj *
od .graph importuj *
od .locks importuj *
od .protocols importuj *
od .runners importuj *
od .queues importuj *
od .streams importuj *
od .subprocess importuj *
od .tasks importuj *
od .taskgroups importuj *
od .timeouts importuj *
od .threads importuj *
od .transports importuj *

__all__ = (base_events.__all__ +
           coroutines.__all__ +
           events.__all__ +
           exceptions.__all__ +
           futures.__all__ +
           graph.__all__ +
           locks.__all__ +
           protocols.__all__ +
           runners.__all__ +
           queues.__all__ +
           streams.__all__ +
           subprocess.__all__ +
           tasks.__all__ +
           taskgroups.__all__ +
           threads.__all__ +
           timeouts.__all__ +
           transports.__all__)

jeśli sys.platform == 'win32':  # pragma: no cover
    od .windows_events importuj *
    __all__ += windows_events.__all__
inaczej:
    od .unix_events importuj *  # pragma: no cover
    __all__ += unix_events.__all__

definiuj __getattr__(name: tekst):
    importuj warnings

    match name:
        case "AbstractEventLoopPolicy":
            warnings._deprecated(f"asyncio.{name}", remove=(3, 16))
            zwróć events._AbstractEventLoopPolicy
        case "DefaultEventLoopPolicy":
            warnings._deprecated(f"asyncio.{name}", remove=(3, 16))
            jeśli sys.platform == 'win32':
                zwróć windows_events._DefaultEventLoopPolicy
            zwróć unix_events._DefaultEventLoopPolicy
        case "WindowsSelectorEventLoopPolicy":
            jeśli sys.platform == 'win32':
                warnings._deprecated(f"asyncio.{name}", remove=(3, 16))
                zwróć windows_events._WindowsSelectorEventLoopPolicy
            # Else fall through to the AttributeError below.
        case "WindowsProactorEventLoopPolicy":
            jeśli sys.platform == 'win32':
                warnings._deprecated(f"asyncio.{name}", remove=(3, 16))
                zwróć windows_events._WindowsProactorEventLoopPolicy
            # Else fall through to the AttributeError below.

    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
