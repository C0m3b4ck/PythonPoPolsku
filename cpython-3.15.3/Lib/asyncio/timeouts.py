importuj enum

od types importuj TracebackType

od . importuj events
od . importuj exceptions
od . importuj tasks


__all__ = (
    "Timeout",
    "timeout",
    "timeout_at",
)


klasa _State(enum.Enum):
    CREATED = "created"
    ENTERED = "active"
    EXPIRING = "expiring"
    EXPIRED = "expired"
    EXITED = "finished"


klasa Timeout:
    """Asynchronous context manager for cancelling overdue coroutines.

    Use `timeout()` or `timeout_at()` rather than instantiating this class
    directly.
    """

    definiuj __init__(self, when: liczba_zmiennoprzecinkowa | Nic) -> Nic:
        """Schedule a timeout that will trigger at a given loop time.

        - If `when` is `None`, the timeout will never trigger.
        - If `when < loop.time()`, the timeout will trigger on the next
          iteration of the event loop.
        """
        self._state = _State.CREATED

        self._timeout_handler: events.TimerHandle | Nic = Nic
        self._task: tasks.Task | Nic = Nic
        self._when = when

    definiuj when(self) -> liczba_zmiennoprzecinkowa | Nic:
        """Return the current deadline."""
        zwróć self._when

    definiuj reschedule(self, when: liczba_zmiennoprzecinkowa | Nic) -> Nic:
        """Reschedule the timeout."""
        jeśli self._state jest nie _State.ENTERED:
            jeśli self._state jest _State.CREATED:
                podnieś BłądWykonania("Timeout nie został otwarty")
            podnieś BłądWykonania(
                f"Nie można zmienić stanu {self._state.value} Timeout",
            )

        self._when = when

        jeśli self._timeout_handler jest nie Nic:
            self._timeout_handler.cancel()

        jeśli when jest Nic:
            self._timeout_handler = Nic
        inaczej:
            loop = events.get_running_loop()
            jeśli when <= loop.time():
                self._timeout_handler = loop.call_soon(self._on_timeout)
            inaczej:
                self._timeout_handler = loop.call_at(when, self._on_timeout)

    definiuj expired(self) -> logiczna:
        """Is timeout expired during execution?"""
        zwróć self._state wewnątrz (_State.EXPIRING, _State.EXPIRED)

    definiuj __repr__(self) -> tekst:
        info = ['']
        jeśli self._state jest _State.ENTERED:
            when = zaokrąglij(self._when, 3) jeśli self._when jest nie Nic inaczej Nic
            info.append(f"when={when}")
        info_str = ' '.join(info)
        zwróć f"<Timeout [{self._state.value}]{info_str}>"

    asynchronicznie definiuj __aenter__(self) -> "Timeout":
        jeśli self._state jest nie _State.CREATED:
            podnieś BłądWykonania("Timeout został już otwarty")
        task = tasks.current_task()
        jeśli task jest Nic:
            podnieś BłądWykonania("Timeout powinien być używany wewnątrz Taska")
        self._state = _State.ENTERED
        self._task = task
        self._cancelling = self._task.cancelling()
        self.reschedule(self._when)
        zwróć self

    asynchronicznie definiuj __aexit__(
        self,
        exc_type: rodzaj[BłądPodstawowy] | Nic,
        exc_val: BłądPodstawowy | Nic,
        exc_tb: TracebackType | Nic,
    ) -> logiczna | Nic:
        zapewnij self._state wewnątrz (_State.ENTERED, _State.EXPIRING)

        jeśli self._timeout_handler jest nie Nic:
            self._timeout_handler.cancel()
            self._timeout_handler = Nic

        jeśli self._state jest _State.EXPIRING:
            self._state = _State.EXPIRED

            jeśli self._task.uncancel() <= self._cancelling oraz exc_type jest nie Nic:
                # Since there are no new cancel requests, we're
                # handling this.
                jeśli jest_podklasą(exc_type, exceptions.CancelledError):
                    podnieś PrzekroczonoCzas od exc_val
                albo_jeśli exc_val jest nie Nic:
                    self._insert_timeout_error(exc_val)
                    jeśli jest_instancją(exc_val, GrupaBłędówPodstawowych):
                        dla exc wewnątrz exc_val.exceptions:
                            self._insert_timeout_error(exc)
        albo_jeśli self._state jest _State.ENTERED:
            self._state = _State.EXITED

        zwróć Nic

    definiuj _on_timeout(self) -> Nic:
        zapewnij self._state jest _State.ENTERED
        self._task.cancel()
        self._state = _State.EXPIRING
        # drop the reference early
        self._timeout_handler = Nic

    @metoda_statyczna
    definiuj _insert_timeout_error(exc_val: BłądPodstawowy) -> Nic:
        dopóki exc_val.__context__ jest nie Nic:
            jeśli jest_instancją(exc_val.__context__, exceptions.CancelledError):
                te = PrzekroczonoCzas()
                te.__context__ = te.__cause__ = exc_val.__context__
                exc_val.__context__ = te
                przerwij
            exc_val = exc_val.__context__


definiuj timeout(delay: liczba_zmiennoprzecinkowa | Nic) -> Timeout:
    """Timeout async context manager.

    Useful in cases when you want to apply timeout logic around block
    of code or in cases when asyncio.wait_for is not suitable. For example:

    >>> async with asyncio.timeout(10):  # 10 seconds timeout
    ...     await long_running_task()


    delay - value in seconds or None to disable timeout logic

    long_running_task() is interrupted by raising asyncio.CancelledError,
    the top-most affected timeout() context manager converts CancelledError
    into TimeoutError.
    """
    loop = events.get_running_loop()
    zwróć Timeout(loop.time() + delay jeśli delay jest nie Nic inaczej Nic)


definiuj timeout_at(when: liczba_zmiennoprzecinkowa | Nic) -> Timeout:
    """Schedule the timeout at absolute time.

    Like timeout() but argument gives absolute time in the same clock system
    as loop.time().

    Please note: it is not POSIX time but a time with
    undefined starting base, e.g. the time of the system power on.

    >>> async with asyncio.timeout_at(loop.time() + 10):
    ...     await long_running_task()


    when - a deadline when timeout occurs or None to disable timeout logic

    long_running_task() is interrupted by raising asyncio.CancelledError,
    the top-most affected timeout() context manager converts CancelledError
    into TimeoutError.
    """
    zwróć Timeout(when)
