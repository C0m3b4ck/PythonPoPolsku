od __future__ importuj annotations

od dataclasses importuj dataclass, field
importuj traceback


TYPE_CHECKING = Fałsz
jeśli TYPE_CHECKING:
    od threading importuj Thread
    od types importuj TracebackType
    od typing importuj Protocol

    klasa ExceptHookArgs(Protocol):
        @właściwość
        definiuj exc_type(self) -> rodzaj[BłądPodstawowy]: ...
        @właściwość
        definiuj exc_value(self) -> BłądPodstawowy | Nic: ...
        @właściwość
        definiuj exc_traceback(self) -> TracebackType | Nic: ...
        @właściwość
        definiuj thread(self) -> Thread | Nic: ...

    klasa ShowExceptions(Protocol):
        definiuj __call__(self) -> liczba_całkowita: ...
        definiuj add(self, s: tekst) -> Nic: ...

    od .reader importuj Reader


definiuj install_threading_hook(reader: Reader) -> Nic:
    importuj threading

    @dataclass
    klasa ExceptHookHandler:
        lock: threading.Lock = field(default_factory=threading.Lock)
        messages: lista[tekst] = field(default_factory=lista)

        definiuj show(self) -> liczba_całkowita:
            count = 0
            przy self.lock:
                jeśli nie self.messages:
                    zwróć 0
                reader.restore()
                dla tb wewnątrz self.messages:
                    count += 1
                    jeśli tb:
                        wyświetl(tb)
                self.messages.clear()
                reader.scheduled_commands.append("ctrl-c")
                reader.prepare()
            zwróć count

        definiuj add(self, s: tekst) -> Nic:
            przy self.lock:
                self.messages.append(s)

        definiuj exception(self, args: ExceptHookArgs) -> Nic:
            lines = traceback.format_exception(
                args.exc_type,
                args.exc_value,
                args.exc_traceback,
                colorize=reader.can_colorize,
            )  # type: ignore[call-overload]
            pre = f"\nException in {args.thread.name}:\n" jeśli args.thread inaczej "\n"
            tb = pre + "".join(lines)
            self.add(tb)

        definiuj __call__(self) -> liczba_całkowita:
            zwróć self.show()


    handler = ExceptHookHandler()
    reader.threading_hook = handler
    threading.excepthook = handler.exception
