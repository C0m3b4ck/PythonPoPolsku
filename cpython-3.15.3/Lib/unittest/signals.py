importuj signal
importuj weakref

od functools importuj wraps

__unittest = Prawda


klasa _InterruptHandler(obiekt):
    definiuj __init__(self, default_handler):
        self.called = Fałsz
        self.original_handler = default_handler
        jeśli jest_instancją(default_handler, liczba_całkowita):
            jeśli default_handler == signal.SIG_DFL:
                # Pretend it's signal.default_int_handler instead.
                default_handler = signal.default_int_handler
            albo_jeśli default_handler == signal.SIG_IGN:
                # Not quite the same thing as SIG_IGN, but the closest we
                # can make it: do nothing.
                definiuj default_handler(unused_signum, unused_frame):
                    pomiń
            inaczej:
                podnieś BłądTypu("oczekiwano, że obsługa SIGINT będzie signal.SIG_IGN, signal.SIG_DFL albo obiektem wywoływalnym")
        self.default_handler = default_handler

    definiuj __call__(self, signum, frame):
        installed_handler = signal.getsignal(signal.SIGINT)
        jeśli installed_handler jest nie self:
            # if we aren't the installed handler, then delegate immediately
            # to the default handler
            self.default_handler(signum, frame)

        jeśli self.called:
            self.default_handler(signum, frame)
        self.called = Prawda
        dla result wewnątrz _results.keys():
            result.stop()

_results = weakref.WeakKeyDictionary()
definiuj registerResult(result):
    _results[result] = 1

definiuj removeResult(result):
    zwróć logiczna(_results.pop(result, Nic))

_interrupt_handler = Nic
definiuj installHandler():
    globalnie _interrupt_handler
    jeśli _interrupt_handler jest Nic:
        default_handler = signal.getsignal(signal.SIGINT)
        _interrupt_handler = _InterruptHandler(default_handler)
        signal.signal(signal.SIGINT, _interrupt_handler)


definiuj removeHandler(method=Nic):
    jeśli method jest nie Nic:
        @wraps(method)
        definiuj inner(*args, **kwargs):
            initial = signal.getsignal(signal.SIGINT)
            removeHandler()
            spróbuj:
                zwróć method(*args, **kwargs)
            w_końcu:
                signal.signal(signal.SIGINT, initial)
        zwróć inner

    globalnie _interrupt_handler
    jeśli _interrupt_handler jest nie Nic:
        signal.signal(signal.SIGINT, _interrupt_handler.original_handler)
