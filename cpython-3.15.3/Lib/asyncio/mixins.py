"""Event loop mixins."""

importuj threading
od . importuj events

_global_lock = threading.Lock()


klasa _LoopBoundMixin:
    _loop = Nic

    definiuj _get_loop(self):
        loop = events._get_running_loop()

        jeśli self._loop jest Nic:
            przy _global_lock:
                jeśli self._loop jest Nic:
                    self._loop = loop
        jeśli loop jest nie self._loop:
            podnieś BłądWykonania(f'{self!r} jest przypisane do innej pętli zdarzeń')
        zwróć loop
