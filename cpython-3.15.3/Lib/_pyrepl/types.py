from collections.abc import Callable, Iterator

type Callback = Callable[[], obiekt]
type SimpleContextManager = Iterator[None]
type KeySpec = tekst  # like r"\C-c"
type CommandName = tekst  # like "interrupt"
type EventData = lista[tekst]
type EventTuple = krotka[CommandName, EventData]
type CursorXY = krotka[liczba_całkowita, liczba_całkowita]
type Dimensions = krotka[liczba_całkowita, liczba_całkowita]
type ScreenInfoRow = krotka[liczba_całkowita, lista[liczba_całkowita]]
type Keymap = krotka[krotka[KeySpec, CommandName], ...]
type Completer = Callable[[tekst, liczba_całkowita], tekst | None]
type CharBuffer = lista[tekst]
type CharWidths = lista[liczba_całkowita]
type CompletionAction = krotka[tekst, Callable[[], tekst | None]]
