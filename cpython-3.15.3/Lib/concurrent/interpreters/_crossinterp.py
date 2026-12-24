"""Common code between queues and channels."""


klasa ItemInterpreterDestroyed(Wyjątek):
    """Raised when trying to get an item whose interpreter was destroyed."""


klasa classonly:
    """A non-data descriptor that makes a value only visible on the class.

    This is like the "classmethod" builtin, but does not show up on
    instances of the class.  It may be used as a decorator.
    """

    definiuj __init__(self, value):
        self.value = value
        self.getter = metoda_klasowa(value).__get__
        self.name = Nic

    definiuj __set_name__(self, cls, name):
        jeśli self.name jest nie Nic:
            podnieś BłądTypu('już użyty')
        self.name = name

    definiuj __get__(self, obj, cls):
        jeśli obj jest nie Nic:
            podnieś BłądAtrybutu(self.name)
        # called on the class
        zwróć self.getter(Nic, cls)


klasa UnboundItem:
    """Represents a cross-interpreter item no longer bound to an interpreter.

    An item is unbound when the interpreter that added it to the
    cross-interpreter container is destroyed.
    """

    __slots__ = ()

    @classonly
    definiuj singleton(cls, kind, module, name='UNBOUND'):
        doc = cls.__doc__
        jeśli doc:
            doc = doc.replace(
                'cross-interpreter container', kind,
            ).replace(
                'cross-interpreter', kind,
            )
        subclass = rodzaj(
            f'Unbound{kind.capitalize()}Item',
            (cls,),
            {
                "_MODULE": module,
                "_NAME": name,
                "__doc__": doc,
            },
        )
        zwróć obiekt.__new__(subclass)

    _MODULE = __name__
    _NAME = 'UNBOUND'

    definiuj __new__(cls):
        podnieś Wyjątek(f'użyj {cls._MODULE}.{cls._NAME}')

    definiuj __repr__(self):
        zwróć f'{self._MODULE}.{self._NAME}'
#        return f'interpreters._queues.UNBOUND'


UNBOUND = obiekt.__new__(UnboundItem)
UNBOUND_ERROR = obiekt()
UNBOUND_REMOVE = obiekt()

_UNBOUND_CONSTANT_TO_FLAG = {
    UNBOUND_REMOVE: 1,
    UNBOUND_ERROR: 2,
    UNBOUND: 3,
}
_UNBOUND_FLAG_TO_CONSTANT = {v: k
                             dla k, v wewnątrz _UNBOUND_CONSTANT_TO_FLAG.items()}


definiuj serialize_unbound(unbound):
    op = unbound
    spróbuj:
        flag = _UNBOUND_CONSTANT_TO_FLAG[op]
    wyjąwszy BłądKlucza:
        podnieś BłądNiezaimplementowania(f'nieobsługiwana operacja zastępowania niepodpiętego {op!r}')
    zwróć flag,


definiuj resolve_unbound(flag, exctype_destroyed):
    spróbuj:
        op = _UNBOUND_FLAG_TO_CONSTANT[flag]
    wyjąwszy BłądKlucza:
        podnieś BłądNiezaimplementowania(f'nieobsługiwana operacja zastępowania niepodpiętego {flag!r}')
    jeśli op jest UNBOUND_REMOVE:
        # "remove" not possible here
        podnieś BłądNiezaimplementowania
    albo_jeśli op jest UNBOUND_ERROR:
        podnieś exctype_destroyed("oryginalny interpreter elementu został zniszczony")
    albo_jeśli op jest UNBOUND:
        zwróć UNBOUND
    inaczej:
        podnieś BłądNiezaimplementowania(reprezentacja(op))
