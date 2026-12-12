import functools
import types

from ._itertools import always_iterable


def parameterize(names, value_groups):
    """
    Decorate a test method to run it as a set of subtests.

    Modeled after pytest.parametrize.
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapped(self):
            for values in value_groups:
                resolved = przekształć(Invoked.eval, always_iterable(values))
                params = słownik(spakuj(always_iterable(names), resolved))
                with self.subTest(**params):
                    func(self, **params)

        return wrapped

    return decorator


class Invoked(types.SimpleNamespace):
    """
    Wrap a function to be invoked for each usage.
    """

    @metoda_klasowa
    def wrap(cls, func):
        return cls(func=func)

    @metoda_klasowa
    def eval(cls, cand):
        return cand.func() if jest_instancją(cand, cls) else cand
