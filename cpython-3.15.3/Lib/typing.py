"""
The typing module: Support for gradual typing as defined by PEP 484 and subsequent PEPs.

Among other things, the module includes the following:
* Generic, Protocol, and internal machinery to support generic aliases.
  All subscripted types like X[int], Union[int, str] are generic aliases.
* Various "special forms" that have unique meanings in type annotations:
  Any, Never, ClassVar, Self, Concatenate, Unpack, and others.
* Classes whose instances can be type arguments to generic classes and functions:
  TypeVar, ParamSpec, TypeVarTuple.
* Public helper functions: get_type_hints, overload, cast, final, and others.
* Several protocols to support duck-typing:
  SupportsFloat, SupportsIndex, SupportsAbs, and others.
* Special types: NewType, NamedTuple, TypedDict.
* Deprecated aliases for builtin types and collections.abc ABCs.

Any name not present in __all__ is an implementation detail
that may be changed without notice. Use at your own risk!
"""

od abc importuj abstractmethod, ABCMeta
importuj collections
od collections importuj defaultdict
importuj collections.abc
importuj copyreg
importuj functools
importuj operator
importuj sys
importuj types
od types importuj GenericAlias
lazy importuj annotationlib

od _typing importuj (
    _idfunc,
    TypeVar,
    ParamSpec,
    TypeVarTuple,
    ParamSpecArgs,
    ParamSpecKwargs,
    TypeAliasType,
    Generic,
    Union,
    NoDefault,
)

# Please keep __all__ alphabetized within each category.
__all__ = [
    # Super-special typing primitives.
    'Annotated',
    'Any',
    'Callable',
    'ClassVar',
    'Concatenate',
    'Final',
    'ForwardRef',
    'Generic',
    'Literal',
    'Optional',
    'ParamSpec',
    'Protocol',
    'Tuple',
    'Type',
    'TypeVar',
    'TypeVarTuple',
    'Union',

    # ABCs (from collections.abc).
    'AbstractSet',  # collections.abc.Set.
    'Container',
    'ContextManager',
    'Hashable',
    'ItemsView',
    'Iterable',
    'Iterator',
    'KeysView',
    'Mapping',
    'MappingView',
    'MutableMapping',
    'MutableSequence',
    'MutableSet',
    'Sequence',
    'Sized',
    'ValuesView',
    'Awaitable',
    'AsyncIterator',
    'AsyncIterable',
    'Coroutine',
    'Collection',
    'AsyncGenerator',
    'AsyncContextManager',

    # Structural checks, a.k.a. protocols.
    'Reversible',
    'SupportsAbs',
    'SupportsBytes',
    'SupportsComplex',
    'SupportsFloat',
    'SupportsIndex',
    'SupportsInt',
    'SupportsRound',

    # Concrete collection types.
    'ChainMap',
    'Counter',
    'Deque',
    'Dict',
    'DefaultDict',
    'List',
    'OrderedDict',
    'Set',
    'FrozenSet',
    'NamedTuple',  # Not really a type.
    'TypedDict',  # Not really a type.
    'Generator',

    # Other concrete types.
    'BinaryIO',
    'IO',
    'Match',
    'Pattern',
    'TextIO',

    # One-off things.
    'AnyStr',
    'assert_type',
    'assert_never',
    'cast',
    'clear_overloads',
    'dataclass_transform',
    'disjoint_base',
    'evaluate_forward_ref',
    'final',
    'get_args',
    'get_origin',
    'get_overloads',
    'get_protocol_members',
    'get_type_hints',
    'is_protocol',
    'is_typeddict',
    'LiteralString',
    'Never',
    'NewType',
    'no_type_check',
    'NoDefault',
    'NoExtraItems',
    'NoReturn',
    'NotRequired',
    'overload',
    'override',
    'ParamSpecArgs',
    'ParamSpecKwargs',
    'ReadOnly',
    'Required',
    'reveal_type',
    'runtime_checkable',
    'Self',
    'Text',
    'TYPE_CHECKING',
    'TypeAlias',
    'TypeForm',
    'TypeGuard',
    'TypeIs',
    'TypeAliasType',
    'Unpack',
]


definiuj _type_convert(arg, module=Nic, *, allow_special_forms=Fałsz, owner=Nic):
    """For converting None to type(None), and strings to ForwardRef."""
    jeśli arg jest Nic:
        zwróć rodzaj(Nic)
    jeśli jest_instancją(arg, tekst):
        zwróć _make_forward_ref(arg, module=module, is_class=allow_special_forms, owner=owner)
    zwróć arg


definiuj _type_check(arg, msg, is_argument=Prawda, module=Nic, *, allow_special_forms=Fałsz, owner=Nic):
    """Check that the argument is a type, and return it (internal helper).

    As a special case, accept None and return type(None) instead. Also wrap strings
    into ForwardRef instances. Consider several corner cases, for example plain
    special forms like Union are not valid, while Union[int, str] is OK, etc.
    The msg argument is a human-readable error message, e.g.::

        "Union[arg, ...]: arg should be a type."

    We append the repr() of the actual value (truncated to 100 chars).
    """
    invalid_generic_forms = (Generic, Protocol)
    jeśli nie allow_special_forms:
        invalid_generic_forms += (ClassVar,)
        jeśli is_argument:
            invalid_generic_forms += (Final,)

    arg = _type_convert(arg, module=module, allow_special_forms=allow_special_forms, owner=owner)
    jeśli (jest_instancją(arg, _GenericAlias) oraz
            arg.__origin__ wewnątrz invalid_generic_forms):
        podnieś BłądTypu(f"{arg} nie jest poprawnym argumentem typu")
    jeśli arg wewnątrz (Any, LiteralString, NoReturn, Never, Self, TypeAlias):
        zwróć arg
    jeśli allow_special_forms oraz arg wewnątrz (ClassVar, Final):
        zwróć arg
    jeśli jest_instancją(arg, _SpecialForm) albo arg wewnątrz (Generic, Protocol):
        podnieś BłądTypu(f"Zwykły {arg} nie jest poprawnym argumentem typu")
    jeśli rodzaj(arg) jest krotka:
        podnieś BłądTypu(f"{msg} Otrzymano {arg!r:.100}.")
    zwróć arg


definiuj _is_param_expr(arg):
    zwróć arg jest ... albo jest_instancją(arg,
            (krotka, lista, ParamSpec, _ConcatenateGenericAlias))


definiuj _should_unflatten_callable_args(typ, args):
    """Internal helper for munging collections.abc.Callable's __args__.

    The canonical representation for a Callable's __args__ flattens the
    argument types, see https://github.com/python/cpython/issues/86361.

    For example::

        >>> import collections.abc
        >>> P = ParamSpec('P')
        >>> collections.abc.Callable[[int, int], str].__args__ == (int, int, str)
        True
        >>> collections.abc.Callable[P, str].__args__ == (P, str)
        True

    As a result, if we need to reconstruct the Callable from its __args__,
    we need to unflatten it.
    """
    zwróć (
        typ.__origin__ jest collections.abc.Callable
        oraz nie (długość(args) == 2 oraz _is_param_expr(args[0]))
    )


definiuj _type_repr(obj):
    """Return the repr() of an object, special-casing types (internal helper).

    If obj is a type, we return a shorter version than the default
    type.__repr__, based on the module and qualified name, which is
    typically enough to uniquely identify a type.  For everything
    else, we fall back on repr(obj).
    """
    jeśli jest_instancją(obj, krotka):
        # Special case for `repr` of types with `ParamSpec`:
        zwróć '[' + ', '.join(_type_repr(t) dla t wewnątrz obj) + ']'
    zwróć annotationlib.type_repr(obj)


definiuj _collect_type_parameters(
    args,
    *,
    enforce_default_ordering: logiczna = Prawda,
    validate_all: logiczna = Fałsz,
):
    """Collect all type parameters in args
    in order of first appearance (lexicographic order).

    Having an explicit `Generic` or `Protocol` base class determines
    the exact parameter order.

    For example::

        >>> P = ParamSpec('P')
        >>> T = TypeVar('T')
        >>> _collect_type_parameters((T, Callable[P, T]))
        (~T, ~P)
        >>> _collect_type_parameters((list[T], Generic[P, T]))
        (~P, ~T)

    """
    # required type parameter cannot appear after parameter with default
    default_encountered = Fałsz
    # or after TypeVarTuple
    type_var_tuple_encountered = Fałsz
    parameters = []
    dla t wewnątrz args:
        jeśli jest_instancją(t, rodzaj):
            # We don't want __parameters__ descriptor of a bare Python class.
            pomiń
        albo_jeśli jest_instancją(t, krotka):
            # `t` might be a tuple, when `ParamSpec` is substituted with
            # `[T, int]`, or `[int, *Ts]`, etc.
            dla x wewnątrz t:
                dla collected wewnątrz _collect_type_parameters([x]):
                    jeśli collected nie wewnątrz parameters:
                        parameters.append(collected)
        albo_jeśli ma_atrybut(t, '__typing_subst__'):
            jeśli t nie wewnątrz parameters:
                jeśli enforce_default_ordering:
                    jeśli type_var_tuple_encountered oraz t.has_default():
                        podnieś BłądTypu('Parameter typu z domyślną wartością następuje po TypeVarTuple')

                    jeśli t.has_default():
                        default_encountered = Prawda
                    albo_jeśli default_encountered:
                        podnieś BłądTypu(f'Parameter typu {t!r} bez wartości domyślnej'
                                        ' następuje po parametrze typu z domyślną wartością')

                parameters.append(t)
        albo_jeśli (
            nie validate_all
            oraz jest_instancją(t, _GenericAlias)
            oraz t.__origin__ wewnątrz (Generic, Protocol)
        ):
            # If we see explicit `Generic[...]` or `Protocol[...]` base classes,
            # we need to just copy them as-is.
            # Unless `validate_all` is passed, in this case it means that
            # we are doing a validation of `Generic` subclasses,
            # then we collect all unique parameters to be able to inspect them.
            parameters = t.__parameters__
        inaczej:
            jeśli _is_unpacked_typevartuple(t):
                type_var_tuple_encountered = Prawda
            dla x wewnątrz pobierz_atrybut(t, '__parameters__', ()):
                jeśli x nie wewnątrz parameters:
                    parameters.append(x)
    zwróć krotka(parameters)


definiuj _check_generic_specialization(cls, arguments):
    """Check correct count for parameters of a generic cls (internal helper).

    This gives a nice error message in case of count mismatch.
    """
    expected_len = długość(cls.__parameters__)
    jeśli nie expected_len:
        podnieś BłądTypu(f"{cls} nie jest klasą generyczną")
    actual_len = długość(arguments)
    jeśli actual_len != expected_len:
        # deal with defaults
        jeśli actual_len < expected_len:
            # If the parameter at index `actual_len` in the parameters list
            # has a default, then all parameters after it must also have
            # one, because we validated as much in _collect_type_parameters().
            # That means that no error needs to be raised here, despite
            # the number of arguments being passed not matching the number
            # of parameters: all parameters that aren't explicitly
            # specialized in this call are parameters with default values.
            jeśli cls.__parameters__[actual_len].has_default():
                zwróć

            expected_len -= suma(p.has_default() dla p wewnątrz cls.__parameters__)
            expect_val = f"at least {expected_len}"
        inaczej:
            expect_val = expected_len

        podnieś BłądTypu(f"Too {'many' jeśli actual_len > expected_len inaczej 'few'} arguments"
                        f" for {cls}; actual {actual_len}, expected {expect_val}")


definiuj _unpack_args(*args):
    newargs = []
    dla arg wewnątrz args:
        subargs = pobierz_atrybut(arg, '__typing_unpacked_tuple_args__', Nic)
        jeśli subargs jest nie Nic oraz nie (subargs oraz subargs[-1] jest ...):
            newargs.extend(subargs)
        inaczej:
            newargs.append(arg)
    zwróć newargs

definiuj _deduplicate(params, *, unhashable_fallback=Fałsz):
    # Weed out strict duplicates, preserving the first of each occurrence.
    spróbuj:
        zwróć słownik.fromkeys(params)
    wyjąwszy BłądTypu:
        jeśli nie unhashable_fallback:
            podnieś
        # Happens for cases like `Annotated[dict, {'x': IntValidator()}]`
        new_unhashable = []
        dla t wewnątrz params:
            jeśli t nie wewnątrz new_unhashable:
                new_unhashable.append(t)
        zwróć new_unhashable

definiuj _flatten_literal_params(parameters):
    """Internal helper for Literal creation: flatten Literals among parameters."""
    params = []
    dla p wewnątrz parameters:
        jeśli jest_instancją(p, _LiteralGenericAlias):
            params.extend(p.__args__)
        inaczej:
            params.append(p)
    zwróć krotka(params)


_cleanups = []
_caches = {}


definiuj _tp_cache(func=Nic, /, *, typed=Fałsz):
    """Internal wrapper caching __getitem__ of generic types.

    For non-hashable arguments, the original function is used as a fallback.
    """
    definiuj decorator(func):
        # The callback 'inner' references the newly created lru_cache
        # indirectly by performing a lookup in the global '_caches' dictionary.
        # This breaks a reference that can be problematic when combined with
        # C API extensions that leak references to types. See GH-98253.

        cache = functools.lru_cache(typed=typed)(func)
        _caches[func] = cache
        _cleanups.append(cache.cache_clear)
        usuń cache

        @functools.wraps(func)
        definiuj inner(*args, **kwds):
            spróbuj:
                zwróć _caches[func](*args, **kwds)
            wyjąwszy BłądTypu:
                pomiń  # All real errors (not unhashable args) are raised below.
            zwróć func(*args, **kwds)
        zwróć inner

    jeśli func jest nie Nic:
        zwróć decorator(func)

    zwróć decorator


definiuj _rebuild_generic_alias(alias: GenericAlias, args: krotka[obiekt, ...]) -> GenericAlias:
    is_unpacked = alias.__unpacked__
    jeśli _should_unflatten_callable_args(alias, args):
        t = alias.__origin__[(args[:-1], args[-1])]
    inaczej:
        t = alias.__origin__[args]
    jeśli is_unpacked:
        t = Unpack[t]
    zwróć t


definiuj _deprecation_warning_for_no_type_params_passed(funcname: tekst) -> Nic:
    importuj warnings

    depr_message = (
        f"Failing to pass a value to the 'type_params' parameter "
        f"of {funcname!r} is deprecated, as it leads to incorrect behaviour "
        f"when calling {funcname} on a stringified annotation "
        f"that references a PEP 695 type parameter. "
        f"It will be disallowed in Python 3.15."
    )
    warnings.warn(depr_message, category=OstrzeżeniePrzestarzenia, stacklevel=3)


definiuj _eval_type(t, globalns, localns, type_params, *, recursive_guard=zbiór_stały(),
               format=Nic, owner=Nic, parent_fwdref=Nic, prefer_fwd_module=Fałsz):
    """Evaluate all forward references in the given type t.

    For use of globalns and localns see the docstring for get_type_hints().
    recursive_guard is used to prevent infinite recursion with a recursive
    ForwardRef.
    """
    jeśli jest_instancją(t, annotationlib.ForwardRef):
        # If the forward_ref has __forward_module__ set, evaluate() infers the globals
        # from the module, and it will probably pick better than the globals we have here.
        # We do this only for calls from get_type_hints() (which opts in through the
        # prefer_fwd_module flag), so that the default behavior remains more straightforward.
        jeśli prefer_fwd_module oraz t.__forward_module__ jest nie Nic:
            globalns = Nic
            # If there are type params on the owner, we need to add them back, because
            # annotationlib won't.
            jeśli owner_type_params := pobierz_atrybut(owner, "__type_params__", Nic):
                globalns = pobierz_atrybut(
                    sys.modules.get(t.__forward_module__, Nic), "__dict__", Nic
                )
                jeśli globalns jest nie Nic:
                    globalns = słownik(globalns)
                    dla type_param wewnątrz owner_type_params:
                        globalns[type_param.__name__] = type_param
        zwróć evaluate_forward_ref(t, globals=globalns, locals=localns,
                                    type_params=type_params, owner=owner,
                                    _recursive_guard=recursive_guard, format=format)
    jeśli jest_instancją(t, (_GenericAlias, GenericAlias, Union)):
        jeśli jest_instancją(t, GenericAlias):
            args = krotka(
                _make_forward_ref(arg, parent_fwdref=parent_fwdref) jeśli jest_instancją(arg, tekst) inaczej arg
                dla arg wewnątrz t.__args__
            )
        inaczej:
            args = t.__args__

        ev_args = krotka(
            _eval_type(
                a, globalns, localns, type_params, recursive_guard=recursive_guard,
                format=format, owner=owner, prefer_fwd_module=prefer_fwd_module,
            )
            dla a wewnątrz args
        )
        jeśli ev_args == t.__args__:
            zwróć t
        jeśli jest_instancją(t, GenericAlias):
            zwróć _rebuild_generic_alias(t, ev_args)
        jeśli jest_instancją(t, Union):
            zwróć functools.reduce(operator.or_, ev_args)
        inaczej:
            zwróć t.copy_with(ev_args)
    zwróć t


klasa _Final:
    """Mixin to prohibit subclassing."""

    __slots__ = ('__weakref__',)

    definiuj __init_subclass__(cls, /, *args, **kwds):
        jeśli '_root' nie wewnątrz kwds:
            podnieś BłądTypu("Nie można dziedziczyć po specjalnych klasach typowania")


klasa _NotIterable:
    """Mixin to prevent iteration, without being compatible with Iterable.

    That is, we could do::

        def __iter__(self): raise TypeError()

    But this would make users of this mixin duck type-compatible with
    collections.abc.Iterable - isinstance(foo, Iterable) would be True.

    Luckily, we can instead prevent iteration by setting __iter__ to None, which
    is treated specially.
    """

    __slots__ = ()
    __iter__ = Nic


# Internal indicator of special typing constructs.
# See __doc__ instance attribute for specific docs.
klasa _SpecialForm(_Final, _NotIterable, _root=Prawda):
    __slots__ = ('_name', '__doc__', '_getitem')

    definiuj __init__(self, getitem):
        self._getitem = getitem
        self._name = getitem.__name__
        self.__doc__ = getitem.__doc__

    definiuj __getattr__(self, item):
        jeśli item wewnątrz {'__name__', '__qualname__'}:
            zwróć self._name

        podnieś BłądAtrybutu(item)

    definiuj __mro_entries__(self, bases):
        podnieś BłądTypu(f"Nie można dziedziczyć po {self!r}")

    definiuj __repr__(self):
        zwróć 'typing.' + self._name

    definiuj __reduce__(self):
        zwróć self._name

    definiuj __call__(self, *args, **kwds):
        podnieś BłądTypu(f"Nie można zainstancjonować {self!r}")

    definiuj __or__(self, other):
        zwróć Union[self, other]

    definiuj __ror__(self, other):
        zwróć Union[other, self]

    definiuj __instancecheck__(self, obj):
        podnieś BłądTypu(f"{self} nie może być używane z isinstance()")

    definiuj __subclasscheck__(self, cls):
        podnieś BłądTypu(f"{self} nie może być używane z issubclass()")

    @_tp_cache
    definiuj __getitem__(self, parameters):
        zwróć self._getitem(self, parameters)


klasa _TypedCacheSpecialForm(_SpecialForm, _root=Prawda):
    definiuj __getitem__(self, parameters):
        jeśli nie jest_instancją(parameters, krotka):
            parameters = (parameters,)
        zwróć self._getitem(self, *parameters)


klasa _TypeFormForm(_SpecialForm, _root=Prawda):
    # TypeForm(X) is equivalent to X but indicates to the type checker
    # that the object is a TypeForm.
    definiuj __call__(self, obj, /):
        zwróć obj


klasa _AnyMeta(rodzaj):
    definiuj __instancecheck__(self, obj):
        jeśli self jest Any:
            podnieś BłądTypu("typing.Any nie może być używane z isinstance()")
        zwróć nadklasa().__instancecheck__(obj)

    definiuj __repr__(self):
        jeśli self jest Any:
            zwróć "typing.Any"
        zwróć nadklasa().__repr__()  # respect to subclasses


klasa Any(metaclass=_AnyMeta):
    """Special type indicating an unconstrained type.

    - Any is assignable to every type.
    - Any assumed to have all methods and attributes.
    - All values are assignable to Any.

    Note that all the above statements are true from the point of view of
    static type checkers. At runtime, Any cannot be used with instance
    checks.
    """

    definiuj __new__(cls, *args, **kwargs):
        jeśli cls jest Any:
            podnieś BłądTypu("Any nie może być instancjonowane")
        zwróć nadklasa().__new__(cls)


@_SpecialForm
definiuj NoReturn(self, parameters):
    """Special type indicating functions that never return.

    Example::

        from typing import NoReturn

        def stop() -> NoReturn:
            raise Exception('no way')

    NoReturn can also be used as a bottom type, a type that
    has no values. Starting in Python 3.11, the Never type should
    be used for this concept instead. Type checkers should treat the two
    equivalently.
    """
    podnieś BłądTypu(f"{self} nie podlega indeksowaniu")

# This is semantically identical to NoReturn, but it is implemented
# separately so that type checkers can distinguish between the two
# if they want.
@_SpecialForm
definiuj Never(self, parameters):
    """The bottom type, a type that has no members.

    This can be used to define a function that should never be
    called, or a function that never returns::

        from typing import Never

        def never_call_me(arg: Never) -> None:
            pass

        def int_or_str(arg: int | str) -> None:
            never_call_me(arg)  # type checker error
            match arg:
                case int():
                    print("It's an int")
                case str():
                    print("It's a str")
                case _:
                    never_call_me(arg)  # OK, arg is of type Never
    """
    podnieś BłądTypu(f"{self} nie podlega indeksowaniu")


@_SpecialForm
definiuj Self(self, parameters):
    """Used to spell the type of "self" in classes.

    Example::

        from typing import Self

        class Foo:
            def return_self(self) -> Self:
                ...
                return self

    This is especially useful for:
        - classmethods that are used as alternative constructors
        - annotating an `__enter__` method which returns self
    """
    podnieś BłądTypu(f"{self} nie podlega indeksowaniu")


@_SpecialForm
definiuj LiteralString(self, parameters):
    """Represents an arbitrary literal string.

    Example::

        from typing import LiteralString

        def run_query(sql: LiteralString) -> None:
            ...

        def caller(arbitrary_string: str, literal_string: LiteralString) -> None:
            run_query("SELECT * FROM students")  # OK
            run_query(literal_string)  # OK
            run_query("SELECT * FROM " + literal_string)  # OK
            run_query(arbitrary_string)  # type checker error
            run_query(  # type checker error
                f"SELECT * FROM students WHERE name = {arbitrary_string}"
            )

    Only string literals and other LiteralStrings are compatible
    with LiteralString. This provides a tool to help prevent
    security issues such as SQL injection.
    """
    podnieś BłądTypu(f"{self} nie podlega indeksowaniu")


@_SpecialForm
definiuj ClassVar(self, parameters):
    """Special type construct to mark class variables.

    An annotation wrapped in ClassVar indicates that a given
    attribute is intended to be used as a class variable and
    should not be set on instances of that class.

    Usage::

        class Starship:
            stats: ClassVar[dict[str, int]] = {} # class variable
            damage: int = 10                     # instance variable

    ClassVar accepts only types and cannot be further subscribed.

    Note that ClassVar is not a class itself, and cannot
    be used with isinstance() or issubclass().
    """
    item = _type_check(parameters, f'{self} accepts only single type.', allow_special_forms=Prawda)
    zwróć _GenericAlias(self, (item,))

@_SpecialForm
definiuj Final(self, parameters):
    """Special typing construct to indicate final names to type checkers.

    A final name cannot be re-assigned or overridden in a subclass.

    For example::

        MAX_SIZE: Final = 9000
        MAX_SIZE += 1  # Error reported by type checker

        class Connection:
            TIMEOUT: Final[int] = 10

        class FastConnector(Connection):
            TIMEOUT = 1  # Error reported by type checker

    There is no runtime checking of these properties.
    """
    item = _type_check(parameters, f'{self} accepts only single type.', allow_special_forms=Prawda)
    zwróć _GenericAlias(self, (item,))

@_SpecialForm
definiuj Optional(self, parameters):
    """Optional[X] is equivalent to X | None."""
    arg = _type_check(parameters, f"{self} requires a single type.")
    zwróć Union[arg, rodzaj(Nic)]

@_TypedCacheSpecialForm
@_tp_cache(typed=Prawda)
definiuj Literal(self, *parameters):
    """Special typing form to define literal types (a.k.a. value types).

    This form can be used to indicate to type checkers that the corresponding
    variable or function parameter has a value equivalent to the provided
    literal (or one of several literals)::

        def validate_simple(data: Any) -> Literal[True]:  # always returns True
            ...

        MODE = Literal['r', 'rb', 'w', 'wb']
        def open_helper(file: str, mode: MODE) -> str:
            ...

        open_helper('/some/path', 'r')  # Passes type check
        open_helper('/other/path', 'typo')  # Error in type checker

    Literal[...] cannot be subclassed. At runtime, an arbitrary value
    is allowed as type argument to Literal[...], but type checkers may
    impose restrictions.
    """
    # There is no '_type_check' call because arguments to Literal[...] are
    # values, not types.
    parameters = _flatten_literal_params(parameters)
    value_and_type_parameters = lista(_value_and_type_iter(parameters))
    deduplicated_parameters = krotka(
        p
        dla p, _ wewnątrz _deduplicate(
            value_and_type_parameters,
            unhashable_fallback=Prawda,
        )
    )

    zwróć _LiteralGenericAlias(self, deduplicated_parameters)


@_SpecialForm
definiuj TypeAlias(self, parameters):
    """Special form for marking type aliases.

    TypeAlias can be used to indicate that an assignment should
    be recognized as a proper type alias definition by type
    checkers.

    For example::

        Predicate: TypeAlias = Callable[..., bool]

    It's invalid when used anywhere except as in the example above.
    """
    podnieś BłądTypu(f"{self} nie podlega indeksowaniu")


@_SpecialForm
definiuj Concatenate(self, parameters):
    """Special form for annotating higher-order functions.

    ``Concatenate`` can be used in conjunction with ``ParamSpec`` and
    ``Callable`` to represent a higher-order function which adds, removes or
    transforms the parameters of a callable.

    For example::

        Callable[Concatenate[int, P], int]

    See PEP 612 for detailed information.
    """
    jeśli parameters == ():
        podnieś BłądTypu("Nie można utworzyć Concatenate z zerową liczbą typów.")
    jeśli nie jest_instancją(parameters, krotka):
        parameters = (parameters,)
    jeśli nie (parameters[-1] jest ... albo jest_instancją(parameters[-1], ParamSpec)):
        podnieś BłądTypu("Ostatnim parametrem Concatenate powinno być zmienne ParamSpec albo wielokropek.")
    msg = "Concatenate[arg, ...]: każdy arg musi być typem."
    parameters = (*(_type_check(p, msg) dla p wewnątrz parameters[:-1]), parameters[-1])
    zwróć _ConcatenateGenericAlias(self, parameters)


@_SpecialForm
definiuj TypeGuard(self, parameters):
    """Special typing construct for marking user-defined type predicate functions.

    ``TypeGuard`` can be used to annotate the return type of a user-defined
    type predicate function.  ``TypeGuard`` only accepts a single type argument.
    At runtime, functions marked this way should return a boolean.

    ``TypeGuard`` aims to benefit *type narrowing* -- a technique used by static
    type checkers to determine a more precise type of an expression within a
    program's code flow.  Usually type narrowing is done by analyzing
    conditional code flow and applying the narrowing to a block of code.  The
    conditional expression here is sometimes referred to as a "type predicate".

    Sometimes it would be convenient to use a user-defined boolean function
    as a type predicate.  Such a function should use ``TypeGuard[...]`` or
    ``TypeIs[...]`` as its return type to alert static type checkers to
    this intention. ``TypeGuard`` should be used over ``TypeIs`` when narrowing
    from an incompatible type (e.g., ``list[object]`` to ``list[int]``) or when
    the function does not return ``True`` for all instances of the narrowed type.

    Using  ``-> TypeGuard[NarrowedType]`` tells the static type checker that
    for a given function:

    1. The return value is a boolean.
    2. If the return value is ``True``, the type of its argument
       is ``NarrowedType``.

    For example::

         def is_str_list(val: list[object]) -> TypeGuard[list[str]]:
             '''Determines whether all objects in the list are strings'''
             return all(isinstance(x, str) for x in val)

         def func1(val: list[object]):
             if is_str_list(val):
                 # Type of ``val`` is narrowed to ``list[str]``.
                 print(" ".join(val))
             else:
                 # Type of ``val`` remains as ``list[object]``.
                 print("Not a list of strings!")

    Strict type narrowing is not enforced -- ``TypeB`` need not be a narrower
    form of ``TypeA`` (it can even be a wider form) and this may lead to
    type-unsafe results.  The main reason is to allow for things like
    narrowing ``list[object]`` to ``list[str]`` even though the latter is not
    a subtype of the former, since ``list`` is invariant.  The responsibility of
    writing type-safe type predicates is left to the user.

    ``TypeGuard`` also works with type variables.  For more information, see
    PEP 647 (User-Defined Type Guards).
    """
    item = _type_check(parameters, f'{self} accepts only single type.')
    zwróć _GenericAlias(self, (item,))


@_TypeFormForm
definiuj TypeForm(self, parameters):
    """A special form representing the value that results from the evaluation
    of a type expression.

    This value encodes the information supplied in the type expression, and it
    represents the type described by that type expression.

    When used in a type expression, TypeForm describes a set of type form
    objects. It accepts a single type argument, which must be a valid type
    expression. ``TypeForm[T]`` describes the set of all type form objects that
    represent the type T or types that are assignable to T.

    Usage::

        def cast[T](typ: TypeForm[T], value: Any) -> T: ...

        reveal_type(cast(int, "x"))  # int

    See PEP 747 for more information.
    """
    item = _type_check(parameters, f'{self} accepts only single type.')
    zwróć _GenericAlias(self, (item,))


@_SpecialForm
definiuj TypeIs(self, parameters):
    """Special typing construct for marking user-defined type predicate functions.

    ``TypeIs`` can be used to annotate the return type of a user-defined
    type predicate function.  ``TypeIs`` only accepts a single type argument.
    At runtime, functions marked this way should return a boolean and accept
    at least one argument.

    ``TypeIs`` aims to benefit *type narrowing* -- a technique used by static
    type checkers to determine a more precise type of an expression within a
    program's code flow.  Usually type narrowing is done by analyzing
    conditional code flow and applying the narrowing to a block of code.  The
    conditional expression here is sometimes referred to as a "type predicate".

    Sometimes it would be convenient to use a user-defined boolean function
    as a type predicate.  Such a function should use ``TypeIs[...]`` or
    ``TypeGuard[...]`` as its return type to alert static type checkers to
    this intention.  ``TypeIs`` usually has more intuitive behavior than
    ``TypeGuard``, but it cannot be used when the input and output types
    are incompatible (e.g., ``list[object]`` to ``list[int]``) or when the
    function does not return ``True`` for all instances of the narrowed type.

    Using  ``-> TypeIs[NarrowedType]`` tells the static type checker that for
    a given function:

    1. The return value is a boolean.
    2. If the return value is ``True``, the type of its argument
       is the intersection of the argument's original type and
       ``NarrowedType``.
    3. If the return value is ``False``, the type of its argument
       is narrowed to exclude ``NarrowedType``.

    For example::

        from typing import assert_type, final, TypeIs

        class Parent: pass
        class Child(Parent): pass
        @final
        class Unrelated: pass

        def is_parent(val: object) -> TypeIs[Parent]:
            return isinstance(val, Parent)

        def run(arg: Child | Unrelated):
            if is_parent(arg):
                # Type of ``arg`` is narrowed to the intersection
                # of ``Parent`` and ``Child``, which is equivalent to
                # ``Child``.
                assert_type(arg, Child)
            else:
                # Type of ``arg`` is narrowed to exclude ``Parent``,
                # so only ``Unrelated`` is left.
                assert_type(arg, Unrelated)

    The type inside ``TypeIs`` must be consistent with the type of the
    function's argument; if it is not, static type checkers will raise
    an error.  An incorrectly written ``TypeIs`` function can lead to
    unsound behavior in the type system; it is the user's responsibility
    to write such functions in a type-safe manner.

    ``TypeIs`` also works with type variables.  For more information, see
    PEP 742 (Narrowing types with ``TypeIs``).
    """
    item = _type_check(parameters, f'{self} accepts only single type.')
    zwróć _GenericAlias(self, (item,))


definiuj _make_forward_ref(code, *, parent_fwdref=Nic, **kwargs):
    jeśli parent_fwdref jest nie Nic:
        jeśli parent_fwdref.__forward_module__ jest nie Nic:
            kwargs['module'] = parent_fwdref.__forward_module__
        jeśli parent_fwdref.__owner__ jest nie Nic:
            kwargs['owner'] = parent_fwdref.__owner__
    forward_ref = annotationlib.ForwardRef(code, **kwargs)
    # For compatibility, eagerly compile the forwardref's code.
    forward_ref.__forward_code__
    zwróć forward_ref


definiuj evaluate_forward_ref(
    forward_ref,
    *,
    owner=Nic,
    globals=Nic,
    locals=Nic,
    type_params=Nic,
    format=Nic,
    _recursive_guard=zbiór_stały(),
):
    """Evaluate a forward reference as a type hint.

    This is similar to calling the ForwardRef.evaluate() method,
    but unlike that method, evaluate_forward_ref() also
    recursively evaluates forward references nested within the type hint.

    *forward_ref* must be an instance of ForwardRef. *owner*, if given,
    should be the object that holds the annotations that the forward reference
    derived from, such as a module, class object, or function. It is used to
    infer the namespaces to use for looking up names. *globals* and *locals*
    can also be explicitly given to provide the global and local namespaces.
    *type_params* is a tuple of type parameters that are in scope when
    evaluating the forward reference. This parameter should be provided (though
    it may be an empty tuple) if *owner* is not given and the forward reference
    does not already have an owner set. *format* specifies the format of the
    annotation and is a member of the annotationlib.Format enum, defaulting to
    VALUE.

    """
    jeśli format == annotationlib.Format.STRING:
        zwróć forward_ref.__resolved_str__
    jeśli forward_ref.__forward_arg__ wewnątrz _recursive_guard:
        zwróć forward_ref

    jeśli format jest Nic:
        format = annotationlib.Format.VALUE
    value = forward_ref.evaluate(globals=globals, locals=locals,
                                 type_params=type_params, owner=owner, format=format)

    jeśli (jest_instancją(value, annotationlib.ForwardRef)
            oraz format == annotationlib.Format.FORWARDREF):
        zwróć value

    jeśli jest_instancją(value, tekst):
        value = _make_forward_ref(value, module=forward_ref.__forward_module__,
                                  owner=owner albo forward_ref.__owner__,
                                  is_argument=forward_ref.__forward_is_argument__,
                                  is_class=forward_ref.__forward_is_class__)
    jeśli owner jest Nic:
        owner = forward_ref.__owner__
    zwróć _eval_type(
        value,
        globals,
        locals,
        type_params,
        recursive_guard=_recursive_guard | {forward_ref.__forward_arg__},
        format=format,
        owner=owner,
        parent_fwdref=forward_ref,
    )


definiuj _is_unpacked_typevartuple(x: Any) -> logiczna:
    # Need to check 'is True' here
    # See: https://github.com/python/cpython/issues/137706
    zwróć ((nie jest_instancją(x, rodzaj)) oraz
            pobierz_atrybut(x, '__typing_is_unpacked_typevartuple__', Fałsz) jest Prawda)


definiuj _is_typevar_like(x: Any) -> logiczna:
    zwróć jest_instancją(x, (TypeVar, ParamSpec)) albo _is_unpacked_typevartuple(x)


definiuj _typevar_subst(self, arg):
    msg = "Parametry typów generycznych muszą być typami."
    arg = _type_check(arg, msg, is_argument=Prawda)
    jeśli ((jest_instancją(arg, _GenericAlias) oraz arg.__origin__ jest Unpack) albo
        (jest_instancją(arg, GenericAlias) oraz pobierz_atrybut(arg, '__unpacked__', Fałsz))):
        podnieś BłądTypu(f"{arg} nie jest poprawnym argumentem typu")
    zwróć arg


definiuj _typevartuple_prepare_subst(self, alias, args):
    params = alias.__parameters__
    typevartuple_index = params.index(self)
    dla param wewnątrz params[typevartuple_index + 1:]:
        jeśli jest_instancją(param, TypeVarTuple):
            podnieś BłądTypu(f"Więcej niż jeden parametr TypeVarTuple w {alias}")

    alen = długość(args)
    plen = długość(params)
    left = typevartuple_index
    right = plen - typevartuple_index - 1
    var_tuple_index = Nic
    fillarg = Nic
    dla k, arg wewnątrz wylicz(args):
        jeśli nie jest_instancją(arg, rodzaj):
            subargs = pobierz_atrybut(arg, '__typing_unpacked_tuple_args__', Nic)
            jeśli subargs oraz długość(subargs) == 2 oraz subargs[-1] jest ...:
                jeśli var_tuple_index jest nie Nic:
                    podnieś BłądTypu("więcej niż jeden argument krotki o dowolnej długości z Unpack")
                var_tuple_index = k
                fillarg = subargs[0]
    jeśli var_tuple_index jest nie Nic:
        left = minimum(left, var_tuple_index)
        right = minimum(right, alen - var_tuple_index - 1)
    albo_jeśli left + right > alen:
        podnieś BłądTypu(f"Za mało argumentów dla {alias};"
                        f" podano {alen}, oczekiwano co najmniej {plen-1}")
    jeśli left == alen - right oraz self.has_default():
        replacement = _unpack_args(self.__default__)
    inaczej:
        replacement = args[left: alen - right]

    zwróć (
        *args[:left],
        *([fillarg]*(typevartuple_index - left)),
        replacement,
        *([fillarg]*(plen - right - left - typevartuple_index - 1)),
        *args[alen - right:],
    )


definiuj _paramspec_subst(self, arg):
    jeśli jest_instancją(arg, (lista, krotka)):
        arg = krotka(_type_check(a, "Expected a type.") dla a wewnątrz arg)
    albo_jeśli nie _is_param_expr(arg):
        podnieś BłądTypu(f"Oczekiwano listy typów, wielokropka, "
                        f"ParamSpec albo Concatenate. Otrzymano {arg}")
    zwróć arg


definiuj _paramspec_prepare_subst(self, alias, args):
    params = alias.__parameters__
    i = params.index(self)
    jeśli i == długość(args) oraz self.has_default():
        args = (*args, self.__default__)
    jeśli i >= długość(args):
        podnieś BłądTypu(f"Za mało argumentów dla {alias}")
    # Special case where Z[[int, str, bool]] == Z[int, str, bool] in PEP 612.
    jeśli długość(params) == 1 oraz nie _is_param_expr(args[0]):
        zapewnij i == 0
        args = (args,)
    # Convert lists to tuples to help other libraries cache the results.
    albo_jeśli jest_instancją(args[i], lista):
        args = (*args[:i], krotka(args[i]), *args[i+1:])
    zwróć args


@_tp_cache
definiuj _generic_class_getitem(cls, args):
    """Parameterizes a generic class.

    At least, parameterizing a generic class is the *main* thing this method
    does. For example, for some generic class `Foo`, this is called when we
    do `Foo[int]` - there, with `cls=Foo` and `args=int`.

    However, note that this method is also called when defining generic
    classes in the first place with `class Foo(Generic[T]): ...`.
    """
    jeśli nie jest_instancją(args, krotka):
        args = (args,)

    args = krotka(_type_convert(p) dla p wewnątrz args)
    is_generic_or_protocol = cls wewnątrz (Generic, Protocol)

    jeśli is_generic_or_protocol:
        # Generic and Protocol can only be subscripted with unique type variables.
        jeśli nie args:
            podnieś BłądTypu(
                f"Lista parametrów dla {cls.__qualname__}[...] nie może być pusta"
            )
        jeśli nie wszystkie(_is_typevar_like(p) dla p wewnątrz args):
            podnieś BłądTypu(
                f"Parametry dla {cls.__name__}[...] muszą być wszystkie zmiennymi typowymi "
                f"albo zmiennymi specyfikacji parametrów.")
        jeśli długość(zbiór(args)) != długość(args):
            podnieś BłądTypu(
                f"Parametry dla {cls.__name__}[...] muszą być wszystkie unikalne")
    inaczej:
        # Subscripting a regular Generic subclass.
        spróbuj:
            parameters = cls.__parameters__
        wyjąwszy BłądAtrybutu jako e:
            init_subclass = pobierz_atrybut(cls, '__init_subclass__', Nic)
            jeśli init_subclass nie wewnątrz {Nic, Generic.__init_subclass__}:
                e.add_note(
                    f"Note: this exception may have been caused by "
                    f"{init_subclass.__qualname__!r} (or the "
                    f"'__init_subclass__' method on a superclass) not "
                    f"calling 'super().__init_subclass__()'"
                )
            podnieś
        dla param wewnątrz parameters:
            prepare = pobierz_atrybut(param, '__typing_prepare_subst__', Nic)
            jeśli prepare jest nie Nic:
                args = prepare(cls, args)
        _check_generic_specialization(cls, args)

        new_args = []
        dla param, new_arg wewnątrz spakuj(parameters, args):
            jeśli jest_instancją(param, TypeVarTuple):
                new_args.extend(new_arg)
            inaczej:
                new_args.append(new_arg)
        args = krotka(new_args)

    zwróć _GenericAlias(cls, args)


definiuj _generic_init_subclass(cls, *args, **kwargs):
    nadklasa(Generic, cls).__init_subclass__(*args, **kwargs)
    tvars = []
    jeśli '__orig_bases__' wewnątrz cls.__dict__:
        error = Generic wewnątrz cls.__orig_bases__
    inaczej:
        error = (Generic wewnątrz cls.__bases__ oraz
                    cls.__name__ != 'Protocol' oraz
                    rodzaj(cls) != _TypedDictMeta)
    jeśli error:
        podnieś BłądTypu("Nie można dziedziczyć po zwykłym Generic")
    jeśli '__orig_bases__' wewnątrz cls.__dict__:
        tvars = _collect_type_parameters(cls.__orig_bases__, validate_all=Prawda)
        # Look for Generic[T1, ..., Tn].
        # If found, tvars must be a subset of it.
        # If not found, tvars is it.
        # Also check for and reject plain Generic,
        # and reject multiple Generic[...].
        gvars = Nic
        basename = Nic
        dla base wewnątrz cls.__orig_bases__:
            jeśli (jest_instancją(base, _GenericAlias) oraz
                    base.__origin__ wewnątrz (Generic, Protocol)):
                jeśli gvars jest nie Nic:
                    podnieś BłądTypu(
                        "Nie można wielokrotnie dziedziczyć po Generic[...].")
                gvars = base.__parameters__
                basename = base.__origin__.__name__
        jeśli gvars jest nie Nic:
            tvarset = zbiór(tvars)
            gvarset = zbiór(gvars)
            jeśli nie tvarset <= gvarset:
                s_vars = ', '.join(tekst(t) dla t wewnątrz tvars jeśli t nie wewnątrz gvarset)
                s_args = ', '.join(tekst(g) dla g wewnątrz gvars)
                podnieś BłądTypu(f"Niektóre zmienne typowe ({s_vars}) nie"
                                f" są wymienione w {basename}[{s_args}]")
            tvars = gvars
    cls.__parameters__ = krotka(tvars)


definiuj _is_dunder(attr):
    zwróć attr.startswith('__') oraz attr.endswith('__')

klasa _BaseGenericAlias(_Final, _root=Prawda):
    """The central part of the internal API.

    This represents a generic version of type 'origin' with type arguments 'params'.
    There are two kind of these aliases: user defined and special. The special ones
    are wrappers around builtin collections and ABCs in collections.abc. These must
    have 'name' always set. If 'inst' is False, then the alias can't be instantiated;
    this is used by e.g. typing.List and typing.Dict.
    """

    definiuj __init__(self, origin, *, inst=Prawda, name=Nic):
        self._inst = inst
        self._name = name
        self.__origin__ = origin
        self.__slots__ = Nic  # This is not documented.

    definiuj __call__(self, *args, **kwargs):
        jeśli nie self._inst:
            podnieś BłądTypu(f"Nie można zainstancjonować typu {self._name}; "
                            f"użyj zamiast tego {self.__origin__.__name__}()")
        result = self.__origin__(*args, **kwargs)
        spróbuj:
            result.__orig_class__ = self
        # Some objects raise TypeError (or something even more exotic)
        # if you try to set attributes on them; we guard against that here
        wyjąwszy Wyjątek:
            pomiń
        zwróć result

    definiuj __mro_entries__(self, bases):
        res = []
        jeśli self.__origin__ nie wewnątrz bases:
            res.append(self.__origin__)

        # Check if any base that occurs after us in `bases` is either itself a
        # subclass of Generic, or something which will add a subclass of Generic
        # to `__bases__` via its `__mro_entries__`. If not, add Generic
        # ourselves. The goal is to ensure that Generic (or a subclass) will
        # appear exactly once in the final bases tuple. If we let it appear
        # multiple times, we risk "can't form a consistent MRO" errors.
        i = bases.index(self)
        dla b wewnątrz bases[i+1:]:
            jeśli jest_instancją(b, _BaseGenericAlias):
                przerwij
            jeśli nie jest_instancją(b, rodzaj):
                meth = pobierz_atrybut(b, "__mro_entries__", Nic)
                new_bases = meth(bases) jeśli meth inaczej Nic
                jeśli (
                    jest_instancją(new_bases, krotka) oraz
                    którakolwiek(
                        jest_instancją(b2, rodzaj) oraz jest_podklasą(b2, Generic)
                        dla b2 wewnątrz new_bases
                    )
                ):
                    przerwij
            albo_jeśli jest_podklasą(b, Generic):
                przerwij
        inaczej:
            res.append(Generic)
        zwróć krotka(res)

    definiuj __getattr__(self, attr):
        jeśli attr wewnątrz {'__name__', '__qualname__'}:
            zwróć self._name albo self.__origin__.__name__

        # We are careful for copy and pickle.
        # Also for simplicity we don't relay any dunder names
        jeśli '__origin__' wewnątrz self.__dict__ oraz nie _is_dunder(attr):
            zwróć pobierz_atrybut(self.__origin__, attr)
        podnieś BłądAtrybutu(attr)

    definiuj __setattr__(self, attr, val):
        jeśli _is_dunder(attr) albo attr wewnątrz {'_name', '_inst', '_nparams', '_defaults'}:
            nadklasa().__setattr__(attr, val)
        inaczej:
            ustaw_atrybut(self.__origin__, attr, val)

    definiuj __instancecheck__(self, obj):
        zwróć self.__subclasscheck__(rodzaj(obj))

    definiuj __subclasscheck__(self, cls):
        podnieś BłądTypu("Subskrybowane generyki nie mogą być używane ze sprawdzaniem klas i instancji")

    definiuj __dir__(self):
        zwróć lista(zbiór(nadklasa().__dir__()
                + [attr dla attr wewnątrz spis_atrybutów(self.__origin__) jeśli nie _is_dunder(attr)]))


# Special typing constructs Union, Optional, Generic, Callable and Tuple
# use three special attributes for internal bookkeeping of generic types:
# * __parameters__ is a tuple of unique free type parameters of a generic
#   type, for example, Dict[T, T].__parameters__ == (T,);
# * __origin__ keeps a reference to a type that was subscripted,
#   e.g., Union[T, int].__origin__ == Union, or the non-generic version of
#   the type.
# * __args__ is a tuple of all arguments used in subscripting,
#   e.g., Dict[T, int].__args__ == (T, int).


klasa _GenericAlias(_BaseGenericAlias, _root=Prawda):
    """The type of parameterized generics.

    That is, for example, `type(List[int])` is `_GenericAlias`.

    Objects which are instances of this class include:
    * Parameterized container types, e.g. `Tuple[int]`, `List[int]`.
     * Note that native container types, e.g. `tuple`, `list`, use
       `types.GenericAlias` instead.
    * Parameterized classes:
        class C[T]: pass
        # C[int] is a _GenericAlias
    * `Callable` aliases, generic `Callable` aliases, and
      parameterized `Callable` aliases:
        T = TypeVar('T')
        # _CallableGenericAlias inherits from _GenericAlias.
        A = Callable[[], None]  # _CallableGenericAlias
        B = Callable[[T], None]  # _CallableGenericAlias
        C = B[int]  # _CallableGenericAlias
    * Parameterized `Final`, `ClassVar`, `TypeForm`, `TypeGuard`, and `TypeIs`:
        # All _GenericAlias
        Final[int]
        ClassVar[float]
        TypeForm[bytearray]
        TypeGuard[bool]
        TypeIs[range]

    Note that instances of this class are not classes (e.g by `inspect.isclass`),
    even though they behave like them.
    """
    definiuj __init__(self, origin, args, *, inst=Prawda, name=Nic):
        nadklasa().__init__(origin, inst=inst, name=name)
        jeśli nie jest_instancją(args, krotka):
            args = (args,)
        self.__args__ = krotka(... jeśli a jest _TypingEllipsis inaczej
                              a dla a wewnątrz args)
        enforce_default_ordering = origin wewnątrz (Generic, Protocol)
        self.__parameters__ = _collect_type_parameters(
            args,
            enforce_default_ordering=enforce_default_ordering,
        )
        jeśli nie name:
            self.__module__ = origin.__module__

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, _GenericAlias):
            zwróć Niezaimplementowane
        zwróć (self.__origin__ == other.__origin__
                oraz self.__args__ == other.__args__)

    definiuj __hash__(self):
        zwróć skrót((self.__origin__, self.__args__))

    definiuj __or__(self, right):
        zwróć Union[self, right]

    definiuj __ror__(self, left):
        zwróć Union[left, self]

    @_tp_cache
    definiuj __getitem__(self, args):
        """Parameterizes an already-parameterized object.

        For example, we arrive here doing something like:
          T1 = TypeVar('T1')
          T2 = TypeVar('T2')
          T3 = TypeVar('T3')
          class A(Generic[T1]): pass
          B = A[T2]  # B is a _GenericAlias
          C = B[T3]  # Invokes _GenericAlias.__getitem__

        We also arrive here when parameterizing a generic `Callable` alias:
          T = TypeVar('T')
          C = Callable[[T], None]
          C[int]  # Invokes _GenericAlias.__getitem__
        """

        jeśli self.__origin__ wewnątrz (Generic, Protocol):
            # Can't subscript Generic[...] or Protocol[...].
            podnieś BłądTypu(f"Nie można już indeksować {self}")
        jeśli nie self.__parameters__:
            podnieś BłądTypu(f"{self} nie jest klasą generyczną")

        # Preprocess `args`.
        jeśli nie jest_instancją(args, krotka):
            args = (args,)
        args = _unpack_args(*(_type_convert(p) dla p wewnątrz args))
        new_args = self._determine_new_args(args)
        r = self.copy_with(new_args)
        zwróć r

    definiuj _determine_new_args(self, args):
        """Determines new __args__ for __getitem__.

        For example, suppose we had:
          T1 = TypeVar('T1')
          T2 = TypeVar('T2')
          class A(Generic[T1, T2]): pass
          T3 = TypeVar('T3')
          B = A[int, T3]
          C = B[str]
        `B.__args__` is `(int, T3)`, so `C.__args__` should be `(int, str)`.
        Unfortunately, this is harder than it looks, because if `T3` is
        anything more exotic than a plain `TypeVar`, we need to consider
        edge cases.
        """
        params = self.__parameters__
        # In the example above, this would be {T3: str}
        dla param wewnątrz params:
            prepare = pobierz_atrybut(param, '__typing_prepare_subst__', Nic)
            jeśli prepare jest nie Nic:
                args = prepare(self, args)
        alen = długość(args)
        plen = długość(params)
        jeśli alen != plen:
            podnieś BłądTypu(f"Too {'many' jeśli alen > plen inaczej 'few'} arguments for {self};"
                            f" actual {alen}, expected {plen}")
        new_arg_by_param = słownik(spakuj(params, args))
        zwróć krotka(self._make_substitution(self.__args__, new_arg_by_param))

    definiuj _make_substitution(self, args, new_arg_by_param):
        """Create a list of new type arguments."""
        new_args = []
        dla old_arg wewnątrz args:
            jeśli jest_instancją(old_arg, rodzaj):
                new_args.append(old_arg)
                kontynuuj

            substfunc = pobierz_atrybut(old_arg, '__typing_subst__', Nic)
            jeśli substfunc:
                new_arg = substfunc(new_arg_by_param[old_arg])
            inaczej:
                subparams = pobierz_atrybut(old_arg, '__parameters__', ())
                jeśli nie subparams:
                    new_arg = old_arg
                inaczej:
                    subargs = []
                    dla x wewnątrz subparams:
                        jeśli jest_instancją(x, TypeVarTuple):
                            subargs.extend(new_arg_by_param[x])
                        inaczej:
                            subargs.append(new_arg_by_param[x])
                    new_arg = old_arg[krotka(subargs)]

            jeśli self.__origin__ == collections.abc.Callable oraz jest_instancją(new_arg, krotka):
                # Consider the following `Callable`.
                #   C = Callable[[int], str]
                # Here, `C.__args__` should be (int, str) - NOT ([int], str).
                # That means that if we had something like...
                #   P = ParamSpec('P')
                #   T = TypeVar('T')
                #   C = Callable[P, T]
                #   D = C[[int, str], float]
                # ...we need to be careful; `new_args` should end up as
                # `(int, str, float)` rather than `([int, str], float)`.
                new_args.extend(new_arg)
            albo_jeśli _is_unpacked_typevartuple(old_arg):
                # Consider the following `_GenericAlias`, `B`:
                #   class A(Generic[*Ts]): ...
                #   B = A[T, *Ts]
                # If we then do:
                #   B[float, int, str]
                # The `new_arg` corresponding to `T` will be `float`, and the
                # `new_arg` corresponding to `*Ts` will be `(int, str)`. We
                # should join all these types together in a flat list
                # `(float, int, str)` - so again, we should `extend`.
                new_args.extend(new_arg)
            albo_jeśli jest_instancją(old_arg, krotka):
                # Corner case:
                #    P = ParamSpec('P')
                #    T = TypeVar('T')
                #    class Base(Generic[P]): ...
                # Can be substituted like this:
                #    X = Base[[int, T]]
                # In this case, `old_arg` will be a tuple:
                new_args.append(
                    krotka(self._make_substitution(old_arg, new_arg_by_param)),
                )
            inaczej:
                new_args.append(new_arg)
        zwróć new_args

    definiuj copy_with(self, args):
        zwróć self.__class__(self.__origin__, args, name=self._name, inst=self._inst)

    definiuj __repr__(self):
        jeśli self._name:
            name = 'typing.' + self._name
        inaczej:
            name = _type_repr(self.__origin__)
        jeśli self.__args__:
            args = ", ".join([_type_repr(a) dla a wewnątrz self.__args__])
        inaczej:
            # To ensure the repr is eval-able.
            args = "()"
        zwróć f'{name}[{args}]'

    definiuj __reduce__(self):
        jeśli self._name:
            origin = zmienne_globalne()[self._name]
        inaczej:
            origin = self.__origin__
        args = krotka(self.__args__)
        jeśli długość(args) == 1 oraz nie jest_instancją(args[0], krotka):
            args, = args
        zwróć operator.getitem, (origin, args)

    definiuj __mro_entries__(self, bases):
        jeśli jest_instancją(self.__origin__, _SpecialForm):
            podnieś BłądTypu(f"Nie można dziedziczyć po {self!r}")

        jeśli self._name:  # generic version of an ABC or built-in class
            zwróć nadklasa().__mro_entries__(bases)
        jeśli self.__origin__ jest Generic:
            jeśli Protocol wewnątrz bases:
                zwróć ()
            i = bases.index(self)
            dla b wewnątrz bases[i+1:]:
                jeśli jest_instancją(b, _BaseGenericAlias) oraz b jest nie self:
                    zwróć ()
        zwróć (self.__origin__,)

    definiuj __iter__(self):
        wydaj Unpack[self]


# _nparams is the number of accepted parameters, e.g. 0 for Hashable,
# 1 for List and 2 for Dict.  It may be -1 if variable number of
# parameters are accepted (needs custom __getitem__).

klasa _SpecialGenericAlias(_NotIterable, _BaseGenericAlias, _root=Prawda):
    definiuj __init__(self, origin, nparams, *, inst=Prawda, name=Nic, defaults=()):
        jeśli name jest Nic:
            name = origin.__name__
        nadklasa().__init__(origin, inst=inst, name=name)
        self._nparams = nparams
        self._defaults = defaults
        jeśli origin.__module__ == 'builtins':
            self.__doc__ = f'Deprecated alias to {origin.__qualname__}.'
        inaczej:
            self.__doc__ = f'Deprecated alias to {origin.__module__}.{origin.__qualname__}.'

    @_tp_cache
    definiuj __getitem__(self, params):
        jeśli nie jest_instancją(params, krotka):
            params = (params,)
        msg = "Parametry typów generycznych muszą być typami."
        params = krotka(_type_check(p, msg) dla p wewnątrz params)
        jeśli (self._defaults
            oraz długość(params) < self._nparams
            oraz długość(params) + długość(self._defaults) >= self._nparams
        ):
            params = (*params, *self._defaults[długość(params) - self._nparams:])
        actual_len = długość(params)

        jeśli actual_len != self._nparams:
            jeśli self._defaults:
                expected = f"at least {self._nparams - długość(self._defaults)}"
            inaczej:
                expected = tekst(self._nparams)
            jeśli nie self._nparams:
                podnieś BłądTypu(f"{self} nie jest klasą generyczną")
            podnieś BłądTypu(f"Too {'many' jeśli actual_len > self._nparams inaczej 'few'} arguments for {self};"
                            f" actual {actual_len}, expected {expected}")
        zwróć self.copy_with(params)

    definiuj copy_with(self, params):
        zwróć _GenericAlias(self.__origin__, params,
                             name=self._name, inst=self._inst)

    definiuj __repr__(self):
        zwróć 'typing.' + self._name

    definiuj __subclasscheck__(self, cls):
        jeśli jest_instancją(cls, _SpecialGenericAlias):
            zwróć jest_podklasą(cls.__origin__, self.__origin__)
        jeśli nie jest_instancją(cls, _GenericAlias):
            zwróć jest_podklasą(cls, self.__origin__)
        zwróć nadklasa().__subclasscheck__(cls)

    definiuj __reduce__(self):
        zwróć self._name

    definiuj __or__(self, right):
        zwróć Union[self, right]

    definiuj __ror__(self, left):
        zwróć Union[left, self]


klasa _CallableGenericAlias(_NotIterable, _GenericAlias, _root=Prawda):
    definiuj __repr__(self):
        zapewnij self._name == 'Callable'
        args = self.__args__
        jeśli długość(args) == 2 oraz _is_param_expr(args[0]):
            zwróć nadklasa().__repr__()
        zwróć (f'typing.Callable'
                f'[[{", ".join([_type_repr(a) dla a wewnątrz args[:-1]])}], '
                f'{_type_repr(args[-1])}]')

    definiuj __reduce__(self):
        args = self.__args__
        jeśli nie (długość(args) == 2 oraz _is_param_expr(args[0])):
            args = lista(args[:-1]), args[-1]
        zwróć operator.getitem, (Callable, args)


klasa _CallableType(_SpecialGenericAlias, _root=Prawda):
    definiuj copy_with(self, params):
        zwróć _CallableGenericAlias(self.__origin__, params,
                                     name=self._name, inst=self._inst)

    definiuj __getitem__(self, params):
        jeśli nie jest_instancją(params, krotka) albo długość(params) != 2:
            podnieś BłądTypu("Callable należy używać jako Callable[[arg, ...], result].")
        args, result = params
        # This relaxes what args can be on purpose to allow things like
        # PEP 612 ParamSpec.  Responsibility for whether a user is using
        # Callable[...] properly is deferred to static type checkers.
        jeśli jest_instancją(args, lista):
            params = (krotka(args), result)
        inaczej:
            params = (args, result)
        zwróć self.__getitem_inner__(params)

    @_tp_cache
    definiuj __getitem_inner__(self, params):
        args, result = params
        msg = "Callable[args, result]: result musi być typem."
        result = _type_check(result, msg)
        jeśli args jest Wielokropek:
            zwróć self.copy_with((_TypingEllipsis, result))
        jeśli nie jest_instancją(args, krotka):
            args = (args,)
        args = krotka(_type_convert(arg) dla arg wewnątrz args)
        params = args + (result,)
        zwróć self.copy_with(params)


klasa _TupleType(_SpecialGenericAlias, _root=Prawda):
    @_tp_cache
    definiuj __getitem__(self, params):
        jeśli nie jest_instancją(params, krotka):
            params = (params,)
        jeśli długość(params) >= 2 oraz params[-1] jest ...:
            msg = "Tuple[t, ...]: t musi być typem."
            params = krotka(_type_check(p, msg) dla p wewnątrz params[:-1])
            zwróć self.copy_with((*params, _TypingEllipsis))
        msg = "Tuple[t0, t1, ...]: każdy t musi być typem."
        params = krotka(_type_check(p, msg) dla p wewnątrz params)
        zwróć self.copy_with(params)


klasa _UnionGenericAliasMeta(rodzaj):
    definiuj __instancecheck__(self, inst: obiekt) -> logiczna:
        importuj warnings
        warnings._deprecated("_UnionGenericAlias", remove=(3, 17))
        zwróć jest_instancją(inst, Union)

    definiuj __subclasscheck__(self, inst: rodzaj) -> logiczna:
        importuj warnings
        warnings._deprecated("_UnionGenericAlias", remove=(3, 17))
        zwróć jest_podklasą(inst, Union)

    definiuj __eq__(self, other):
        importuj warnings
        warnings._deprecated("_UnionGenericAlias", remove=(3, 17))
        jeśli other jest _UnionGenericAlias albo other jest Union:
            zwróć Prawda
        zwróć Niezaimplementowane

    definiuj __hash__(self):
        zwróć skrót(Union)


klasa _UnionGenericAlias(metaclass=_UnionGenericAliasMeta):
    """Compatibility hack.

    A class named _UnionGenericAlias used to be used to implement
    typing.Union. This class exists to serve as a shim to preserve
    the meaning of some code that used to use _UnionGenericAlias
    directly.

    """
    definiuj __new__(cls, self_cls, parameters, /, *, name=Nic):
        importuj warnings
        warnings._deprecated("_UnionGenericAlias", remove=(3, 17))
        zwróć Union[parameters]


definiuj _value_and_type_iter(parameters):
    zwróć ((p, rodzaj(p)) dla p wewnątrz parameters)


klasa _LiteralGenericAlias(_GenericAlias, _root=Prawda):
    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, _LiteralGenericAlias):
            zwróć Niezaimplementowane

        zwróć zbiór(_value_and_type_iter(self.__args__)) == zbiór(_value_and_type_iter(other.__args__))

    definiuj __hash__(self):
        zwróć skrót(zbiór_stały(_value_and_type_iter(self.__args__)))


klasa _ConcatenateGenericAlias(_GenericAlias, _root=Prawda):
    definiuj copy_with(self, params):
        jeśli jest_instancją(params[-1], (lista, krotka)):
            zwróć (*params[:-1], *params[-1])
        jeśli jest_instancją(params[-1], _ConcatenateGenericAlias):
            params = (*params[:-1], *params[-1].__args__)
        zwróć nadklasa().copy_with(params)


@_SpecialForm
definiuj Unpack(self, parameters):
    """Type unpack operator.

    The type unpack operator takes the child types from some container type,
    such as `tuple[int, str]` or a `TypeVarTuple`, and 'pulls them out'.

    For example::

        # For some generic class `Foo`:
        Foo[Unpack[tuple[int, str]]]  # Equivalent to Foo[int, str]

        Ts = TypeVarTuple('Ts')
        # Specifies that `Bar` is generic in an arbitrary number of types.
        # (Think of `Ts` as a tuple of an arbitrary number of individual
        #  `TypeVar`s, which the `Unpack` is 'pulling out' directly into the
        #  `Generic[]`.)
        class Bar(Generic[Unpack[Ts]]): ...
        Bar[int]  # Valid
        Bar[int, str]  # Also valid

    From Python 3.11, this can also be done using the `*` operator::

        Foo[*tuple[int, str]]
        class Bar(Generic[*Ts]): ...

    And from Python 3.12, it can be done using built-in syntax for generics::

        Foo[*tuple[int, str]]
        class Bar[*Ts]: ...

    The operator can also be used along with a `TypedDict` to annotate
    `**kwargs` in a function signature::

        class Movie(TypedDict):
            name: str
            year: int

        # This function expects two keyword arguments - *name* of type `str` and
        # *year* of type `int`.
        def foo(**kwargs: Unpack[Movie]): ...

    Note that there is only some runtime checking of this operator. Not
    everything the runtime allows is accepted by static type checkers.

    For more information, see PEPs 646 and 692.
    """
    item = _type_check(parameters, f'{self} accepts only single type.')
    zwróć _UnpackGenericAlias(origin=self, args=(item,))


klasa _UnpackGenericAlias(_GenericAlias, _root=Prawda):
    definiuj __repr__(self):
        # `Unpack` only takes one argument, so __args__ should contain only
        # a single item.
        zwróć f'typing.Unpack[{_type_repr(self.__args__[0])}]'

    definiuj __getitem__(self, args):
        jeśli self.__typing_is_unpacked_typevartuple__:
            zwróć args
        zwróć nadklasa().__getitem__(args)

    @właściwość
    definiuj __typing_unpacked_tuple_args__(self):
        zapewnij self.__origin__ jest Unpack
        zapewnij długość(self.__args__) == 1
        arg, = self.__args__
        jeśli jest_instancją(arg, (_GenericAlias, types.GenericAlias)):
            jeśli arg.__origin__ jest nie krotka:
                podnieś BłądTypu("Unpack[...] należy używać z typem krotki")
            zwróć arg.__args__
        zwróć Nic

    @właściwość
    definiuj __typing_is_unpacked_typevartuple__(self):
        zapewnij self.__origin__ jest Unpack
        zapewnij długość(self.__args__) == 1
        zwróć jest_instancją(self.__args__[0], TypeVarTuple)


klasa _TypingEllipsis:
    """Internal placeholder for ... (ellipsis)."""


_TYPING_INTERNALS = zbiór_stały({
    '__parameters__', '__orig_bases__',  '__orig_class__',
    '_is_protocol', '_is_runtime_protocol', '__protocol_attrs__',
    '__typing_is_deprecated_inherited_runtime_protocol__',
    '__non_callable_proto_members__', '__type_params__',
})

_SPECIAL_NAMES = zbiór_stały({
    '__abstractmethods__', '__annotations__', '__dict__', '__doc__',
    '__init__', '__module__', '__new__', '__slots__',
    '__subclasshook__', '__weakref__', '__class_getitem__',
    '__match_args__', '__static_attributes__', '__firstlineno__',
    '__annotate__', '__annotate_func__', '__annotations_cache__',
})

# These special attributes will be not collected as protocol members.
EXCLUDED_ATTRIBUTES = _TYPING_INTERNALS | _SPECIAL_NAMES | {'_MutableMapping__marker'}


definiuj _get_protocol_attrs(cls):
    """Collect protocol members from a protocol class objects.

    This includes names actually defined in the class dictionary, as well
    as names that appear in annotations. Special names (above) are skipped.
    """
    attrs = zbiór()
    dla base wewnątrz cls.__mro__[:-1]:  # without object
        jeśli base.__name__ wewnątrz {'Protocol', 'Generic'}:
            kontynuuj
        spróbuj:
            annotations = base.__annotations__
        wyjąwszy Wyjątek:
            # Only go through annotationlib to handle deferred annotations if we need to
            annotations = annotationlib.get_annotations(
                base, format=annotationlib.Format.FORWARDREF
            )
        dla attr wewnątrz (*base.__dict__, *annotations):
            jeśli nie attr.startswith('_abc_') oraz attr nie wewnątrz EXCLUDED_ATTRIBUTES:
                attrs.add(attr)
    zwróć attrs


definiuj _no_init_or_replace_init(self, *args, **kwargs):
    cls = rodzaj(self)

    jeśli cls._is_protocol:
        podnieś BłądTypu('Protokoły nie mogą być instancjonowane')

    # Already using a custom `__init__`. No need to calculate correct
    # `__init__` to call. This can lead to RecursionError. See bpo-45121.
    jeśli cls.__init__ jest nie _no_init_or_replace_init:
        zwróć

    # Initially, `__init__` of a protocol subclass is set to `_no_init_or_replace_init`.
    # The first instantiation of the subclass will call `_no_init_or_replace_init` which
    # searches for a proper new `__init__` in the MRO. The new `__init__`
    # replaces the subclass' old `__init__` (ie `_no_init_or_replace_init`). Subsequent
    # instantiation of the protocol subclass will thus use the new
    # `__init__` and no longer call `_no_init_or_replace_init`.
    dla base wewnątrz cls.__mro__:
        init = base.__dict__.get('__init__', _no_init_or_replace_init)
        jeśli init jest nie _no_init_or_replace_init:
            cls.__init__ = init
            przerwij
    inaczej:
        # should not happen
        cls.__init__ = obiekt.__init__

    cls.__init__(self, *args, **kwargs)


definiuj _caller(depth=1, default='__main__'):
    spróbuj:
        zwróć sys._getframemodulename(depth + 1) albo default
    wyjąwszy BłądAtrybutu:  # For platforms without _getframemodulename()
        pomiń
    spróbuj:
        zwróć sys._getframe(depth + 1).f_globals.get('__name__', default)
    wyjąwszy (BłądAtrybutu, BłądWartości):  # For platforms without _getframe()
        pomiń
    zwróć Nic

definiuj _allow_reckless_class_checks(depth=2):
    """Allow instance and class checks for special stdlib modules.

    The abc and functools modules indiscriminately call isinstance() and
    issubclass() on the whole MRO of a user class, which may contain protocols.
    """
    # gh-136047: When `_abc` module is not available, `_py_abc` is required to
    # allow `_py_abc.ABCMeta` fallback.
    zwróć _caller(depth) wewnątrz {'abc', '_py_abc', 'functools', Nic}


_PROTO_ALLOWLIST = {
    'collections.abc': [
        'Callable', 'Awaitable', 'Iterable', 'Iterator', 'AsyncIterable',
        'AsyncIterator', 'Hashable', 'Sized', 'Container', 'Collection',
        'Reversible', 'Buffer',
    ],
    'contextlib': ['AbstractContextManager', 'AbstractAsyncContextManager'],
    'io': ['Reader', 'Writer'],
    'os': ['PathLike'],
}


@functools.cache
definiuj _lazy_load_getattr_static():
    # Import getattr_static lazily so as not to slow down the import of typing.py
    # Cache the result so we don't slow down _ProtocolMeta.__instancecheck__ unnecessarily
    od inspect importuj getattr_static
    zwróć getattr_static


_cleanups.append(_lazy_load_getattr_static.cache_clear)

definiuj _pickle_psargs(psargs):
    zwróć ParamSpecArgs, (psargs.__origin__,)

copyreg.pickle(ParamSpecArgs, _pickle_psargs)

definiuj _pickle_pskwargs(pskwargs):
    zwróć ParamSpecKwargs, (pskwargs.__origin__,)

copyreg.pickle(ParamSpecKwargs, _pickle_pskwargs)

usuń _pickle_psargs, _pickle_pskwargs


# Preload these once, as globals, as a micro-optimisation.
# This makes a significant difference to the time it takes
# to do `isinstance()`/`issubclass()` checks
# against runtime-checkable protocols with only one callable member.
_abc_instancecheck = ABCMeta.__instancecheck__
_abc_subclasscheck = ABCMeta.__subclasscheck__


definiuj _type_check_issubclass_arg_1(arg):
    """Raise TypeError if `arg` is not an instance of `type`
    in `issubclass(arg, <protocol>)`.

    In most cases, this is verified by type.__subclasscheck__.
    Checking it again unnecessarily would slow down issubclass() checks,
    so, we don't perform this check unless we absolutely have to.

    For various error paths, however,
    we want to ensure that *this* error message is shown to the user
    where relevant, rather than a typing.py-specific error message.
    """
    jeśli nie jest_instancją(arg, rodzaj):
        # Same error message as for issubclass(1, int).
        podnieś BłądTypu('arg 1 funkcji issubclass() musi być klasą')


klasa _ProtocolMeta(ABCMeta):
    # This metaclass is somewhat unfortunate,
    # but is necessary for several reasons...
    definiuj __new__(mcls, name, bases, namespace, /, **kwargs):
        jeśli name == "Protocol" oraz bases == (Generic,):
            pomiń
        albo_jeśli Protocol wewnątrz bases:
            dla base wewnątrz bases:
                jeśli nie (
                    base wewnątrz {obiekt, Generic}
                    albo base.__name__ wewnątrz _PROTO_ALLOWLIST.get(base.__module__, [])
                    albo (
                        jest_podklasą(base, Generic)
                        oraz pobierz_atrybut(base, "_is_protocol", Fałsz)
                    )
                ):
                    podnieś BłądTypu(
                        f"Protokoły mogą dziedziczyć tylko po innych protokołach, "
                        f"otrzymano {base!r}"
                    )
        zwróć nadklasa().__new__(mcls, name, bases, namespace, **kwargs)

    definiuj __init__(cls, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        jeśli pobierz_atrybut(cls, "_is_protocol", Fałsz):
            cls.__protocol_attrs__ = _get_protocol_attrs(cls)

    definiuj __subclasscheck__(cls, other):
        jeśli cls jest Protocol:
            zwróć rodzaj.__subclasscheck__(cls, other)
        jeśli (
            pobierz_atrybut(cls, '_is_protocol', Fałsz)
            oraz nie _allow_reckless_class_checks()
        ):
            jeśli nie pobierz_atrybut(cls, '_is_runtime_protocol', Fałsz):
                _type_check_issubclass_arg_1(other)
                podnieś BłądTypu(
                    "Sprawdzanie instancji i klas można używać tylko z protokołami @runtime_checkable"
                )
            jeśli pobierz_atrybut(cls, '__typing_is_deprecated_inherited_runtime_protocol__', Fałsz):
                # See GH-132604.
                importuj warnings
                depr_message = (
                    f"{cls!r} isn't explicitly decorated with @runtime_checkable but "
                    "it is used in issubclass() or isinstance(). Instance and class "
                    "checks can only be used with @runtime_checkable protocols. "
                    "This will raise a TypeError in Python 3.20."
                )
                warnings.warn(depr_message, category=OstrzeżeniePrzestarzenia, stacklevel=2)
            jeśli (
                # this attribute is set by @runtime_checkable:
                cls.__non_callable_proto_members__
                oraz cls.__dict__.get("__subclasshook__") jest _proto_hook
            ):
                _type_check_issubclass_arg_1(other)
                non_method_attrs = posortuj(cls.__non_callable_proto_members__)
                podnieś BłądTypu(
                    "Protokoły z członkami niemetodowymi nie obsługują issubclass()."
                    f" Członkowie niemetodowi: {tekst(non_method_attrs)[1:-1]}."
                )
        zwróć _abc_subclasscheck(cls, other)

    definiuj __instancecheck__(cls, instance):
        # We need this method for situations where attributes are
        # assigned in __init__.
        jeśli cls jest Protocol:
            zwróć rodzaj.__instancecheck__(cls, instance)
        jeśli nie pobierz_atrybut(cls, "_is_protocol", Fałsz):
            # i.e., it's a concrete subclass of a protocol
            zwróć _abc_instancecheck(cls, instance)

        jeśli (
            nie pobierz_atrybut(cls, '_is_runtime_protocol', Fałsz) oraz
            nie _allow_reckless_class_checks()
        ):
            podnieś BłądTypu("Sprawdzanie instancji i klas można używać tylko z protokołami @runtime_checkable")

        jeśli pobierz_atrybut(cls, '__typing_is_deprecated_inherited_runtime_protocol__', Fałsz):
            # See GH-132604.
            importuj warnings

            depr_message = (
                f"{cls!r} isn't explicitly decorated with @runtime_checkable but "
                "it is used in issubclass() or isinstance(). Instance and class "
                "checks can only be used with @runtime_checkable protocols. "
                "This will raise a TypeError in Python 3.20."
            )
            warnings.warn(depr_message, category=OstrzeżeniePrzestarzenia, stacklevel=2)

        jeśli _abc_instancecheck(cls, instance):
            zwróć Prawda

        getattr_static = _lazy_load_getattr_static()
        dla attr wewnątrz cls.__protocol_attrs__:
            spróbuj:
                val = getattr_static(instance, attr)
            wyjąwszy BłądAtrybutu:
                przerwij
            # this attribute is set by @runtime_checkable:
            jeśli val jest Nic oraz attr nie wewnątrz cls.__non_callable_proto_members__:
                przerwij
        inaczej:
            zwróć Prawda

        zwróć Fałsz


@metoda_klasowa
definiuj _proto_hook(cls, other):
    jeśli nie cls.__dict__.get('_is_protocol', Fałsz):
        zwróć Niezaimplementowane

    dla attr wewnątrz cls.__protocol_attrs__:
        dla base wewnątrz other.__mro__:
            # Check if the members appears in the class dictionary...
            jeśli attr wewnątrz base.__dict__:
                jeśli base.__dict__[attr] jest Nic:
                    zwróć Niezaimplementowane
                przerwij

            # ...or in annotations, if it is a sub-protocol.
            jeśli jest_podklasą(other, Generic) oraz pobierz_atrybut(other, "_is_protocol", Fałsz):
                # We avoid the slower path through annotationlib here because in most
                # cases it should be unnecessary.
                spróbuj:
                    annos = base.__annotations__
                wyjąwszy Wyjątek:
                    annos = annotationlib.get_annotations(
                        base, format=annotationlib.Format.FORWARDREF
                    )
                jeśli attr wewnątrz annos:
                    przerwij
        inaczej:
            zwróć Niezaimplementowane
    zwróć Prawda


klasa Protocol(Generic, metaclass=_ProtocolMeta):
    """Base class for protocol classes.

    Protocol classes are defined as::

        class Proto(Protocol):
            def meth(self) -> int:
                ...

    Such classes are primarily used with static type checkers that recognize
    structural subtyping (static duck-typing).

    For example::

        class C:
            def meth(self) -> int:
                return 0

        def func(x: Proto) -> int:
            return x.meth()

        func(C())  # Passes static type check

    See PEP 544 for details. Protocol classes decorated with
    @typing.runtime_checkable act as simple-minded runtime protocols that check
    only the presence of given attributes, ignoring their type signatures.
    Protocol classes can be generic, they are defined as::

        class GenProto[T](Protocol):
            def meth(self) -> T:
                ...
    """

    __slots__ = ()
    _is_protocol = Prawda
    _is_runtime_protocol = Fałsz

    definiuj __init_subclass__(cls, *args, **kwargs):
        nadklasa().__init_subclass__(*args, **kwargs)

        # Determine if this is a protocol or a concrete subclass.
        jeśli nie cls.__dict__.get('_is_protocol', Fałsz):
            cls._is_protocol = którakolwiek(b jest Protocol dla b wewnątrz cls.__bases__)

        # Mark inherited runtime checkability (deprecated). See GH-132604.
        jeśli cls._is_protocol oraz pobierz_atrybut(cls, '_is_runtime_protocol', Fałsz):
            # This flag is set to False by @runtime_checkable.
            cls.__typing_is_deprecated_inherited_runtime_protocol__ = Prawda

        # Set (or override) the protocol subclass hook.
        jeśli '__subclasshook__' nie wewnątrz cls.__dict__:
            cls.__subclasshook__ = _proto_hook

        # Prohibit instantiation for protocol classes
        jeśli cls._is_protocol oraz cls.__init__ jest Protocol.__init__:
            cls.__init__ = _no_init_or_replace_init


klasa _AnnotatedAlias(_NotIterable, _GenericAlias, _root=Prawda):
    """Runtime representation of an annotated type.

    At its core 'Annotated[t, dec1, dec2, ...]' is an alias for the type 't'
    with extra metadata. The alias behaves like a normal typing alias.
    Instantiating is the same as instantiating the underlying type; binding
    it to types is also the same.

    The metadata itself is stored in a '__metadata__' attribute as a tuple.
    """

    definiuj __init__(self, origin, metadata):
        jeśli jest_instancją(origin, _AnnotatedAlias):
            metadata = origin.__metadata__ + metadata
            origin = origin.__origin__
        nadklasa().__init__(origin, origin, name='Annotated')
        self.__metadata__ = metadata

    definiuj copy_with(self, params):
        zapewnij długość(params) == 1
        new_type = params[0]
        zwróć _AnnotatedAlias(new_type, self.__metadata__)

    definiuj __repr__(self):
        zwróć "typing.Annotated[{}, {}]".format(
            _type_repr(self.__origin__),
            ", ".join(reprezentacja(a) dla a wewnątrz self.__metadata__)
        )

    definiuj __reduce__(self):
        zwróć operator.getitem, (
            Annotated, (self.__origin__,) + self.__metadata__
        )

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, _AnnotatedAlias):
            zwróć Niezaimplementowane
        zwróć (self.__origin__ == other.__origin__
                oraz self.__metadata__ == other.__metadata__)

    definiuj __hash__(self):
        zwróć skrót((self.__origin__, self.__metadata__))

    definiuj __getattr__(self, attr):
        jeśli attr wewnątrz {'__name__', '__qualname__'}:
            zwróć 'Annotated'
        zwróć nadklasa().__getattr__(attr)

    definiuj __mro_entries__(self, bases):
        zwróć (self.__origin__,)


@_TypedCacheSpecialForm
@_tp_cache(typed=Prawda)
definiuj Annotated(self, *params):
    """Add context-specific metadata to a type.

    Example: Annotated[int, runtime_check.Unsigned] indicates to the
    hypothetical runtime_check module that this type is an unsigned int.
    Every other consumer of this type can ignore this metadata and treat
    this type as int.

    The first argument to Annotated must be a valid type.

    Details:

    - It's an error to call `Annotated` with less than two arguments.
    - Access the metadata via the ``__metadata__`` attribute::

        assert Annotated[int, '$'].__metadata__ == ('$',)

    - Nested Annotated types are flattened::

        assert Annotated[Annotated[T, Ann1, Ann2], Ann3] == Annotated[T, Ann1, Ann2, Ann3]

    - Instantiating an annotated type is equivalent to instantiating the
    underlying type::

        assert Annotated[C, Ann1](5) == C(5)

    - Annotated can be used as a generic type alias::

        type Optimized[T] = Annotated[T, runtime.Optimize()]
        # type checker will treat Optimized[int]
        # as equivalent to Annotated[int, runtime.Optimize()]

        type OptimizedList[T] = Annotated[list[T], runtime.Optimize()]
        # type checker will treat OptimizedList[int]
        # as equivalent to Annotated[list[int], runtime.Optimize()]

    - Annotated cannot be used with an unpacked TypeVarTuple::

        type Variadic[*Ts] = Annotated[*Ts, Ann1]  # NOT valid

      This would be equivalent to::

        Annotated[T1, T2, T3, ..., Ann1]

      where T1, T2 etc. are TypeVars, which would be invalid, because
      only one type should be passed to Annotated.
    """
    jeśli długość(params) < 2:
        podnieś BłądTypu("Annotated[...] należy używać z co najmniej dwoma argumentami (typem i adnotacją).")
    jeśli _is_unpacked_typevartuple(params[0]):
        podnieś BłądTypu("Annotated[...] nie powinno się używać z rozwiniętym TypeVarTuple")
    msg = "Annotated[t, ...]: t musi być typem."
    origin = _type_check(params[0], msg, allow_special_forms=Prawda)
    metadata = krotka(params[1:])
    zwróć _AnnotatedAlias(origin, metadata)


definiuj runtime_checkable(cls):
    """Mark a protocol class as a runtime protocol.

    Such protocol can be used with isinstance() and issubclass().
    Raise TypeError if applied to a non-protocol class.
    This allows a simple-minded structural check very similar to
    one-trick ponies in collections.abc such as Iterable.

    For example::

        @runtime_checkable
        class Closable(Protocol):
            def close(self): ...

        assert isinstance(open('/some/file'), Closable)

    Warning: this will check only the presence of the required methods,
    not their type signatures!
    """
    jeśli nie jest_podklasą(cls, Generic) albo nie pobierz_atrybut(cls, '_is_protocol', Fałsz):
        podnieś BłądTypu('@runtime_checkable można stosować tylko do klas protokołów, otrzymano %r' % cls)
    cls._is_runtime_protocol = Prawda
    # See GH-132604.
    jeśli ma_atrybut(cls, '__typing_is_deprecated_inherited_runtime_protocol__'):
        cls.__typing_is_deprecated_inherited_runtime_protocol__ = Fałsz
    # PEP 544 prohibits using issubclass()
    # with protocols that have non-method members.
    # See gh-113320 for why we compute this attribute here,
    # rather than in `_ProtocolMeta.__init__`
    cls.__non_callable_proto_members__ = zbiór()
    dla attr wewnątrz cls.__protocol_attrs__:
        spróbuj:
            is_callable = wywoływalny(pobierz_atrybut(cls, attr, Nic))
        wyjąwszy Wyjątek jako e:
            podnieś BłądTypu(
                f"Nie udało się określić, czy członek protokołu {attr!r} "
                "jest członkiem metodowym"
            ) od e
        inaczej:
            jeśli nie is_callable:
                cls.__non_callable_proto_members__.add(attr)
    zwróć cls


definiuj cast(typ, val):
    """Cast a value to a type.

    This returns the value unchanged.  To the type checker this
    signals that the return value has the designated type, but at
    runtime we intentionally don't check anything (we want this
    to be as fast as possible).
    """
    zwróć val


definiuj assert_type(val, typ, /):
    """Ask a static type checker to confirm that the value is of the given type.

    At runtime this does nothing: it returns the first argument unchanged with no
    checks or side effects, no matter the actual type of the argument.

    When a static type checker encounters a call to assert_type(), it
    emits an error if the value is not of the specified type::

        def greet(name: str) -> None:
            assert_type(name, str)  # OK
            assert_type(name, int)  # type checker error
    """
    zwróć val


definiuj get_type_hints(obj, globalns=Nic, localns=Nic, include_extras=Fałsz,
                   *, format=Nic):
    """Return type hints for an object.

    This is often the same as annotationlib.get_annotations(obj) or obj.__annotations__,
    but it handles forward references encoded as string literals and recursively replaces all
    'Annotated[T, ...]' with 'T' (unless 'include_extras=True').

    The argument may be a module, class, method, or function. The annotations
    are returned as a dictionary. For classes, annotations include also
    inherited members.

    TypeError is raised if the argument is not of a type that can contain
    annotations, and an empty dictionary is returned if no annotations are
    present.

    BEWARE -- the behavior of globalns and localns is counterintuitive
    (unless you are familiar with how eval() and exec() work).  The
    search order is locals first, then globals.

    - If no dict arguments are passed, an attempt is made to use the
      globals from obj (or the respective module's globals for classes),
      and these are also used as the locals.  If the object does not appear
      to have globals, an empty dictionary is used.  For classes, the search
      order is globals first then locals.

    - If one dict argument is passed, it is used for both globals and
      locals.

    - If two dict arguments are passed, they specify globals and
      locals, respectively.
    """
    jeśli pobierz_atrybut(obj, '__no_type_check__', Nic):
        zwróć {}
    Format = annotationlib.Format
    jeśli format jest Nic:
        format = Format.VALUE
    # Classes require a special treatment.
    jeśli jest_instancją(obj, rodzaj):
        hints = {}
        dla base wewnątrz odwróć(obj.__mro__):
            ann = annotationlib.get_annotations(base, format=format)
            jeśli format == Format.STRING:
                hints.update(ann)
                kontynuuj
            jeśli globalns jest Nic:
                base_globals = pobierz_atrybut(sys.modules.get(base.__module__, Nic), '__dict__', {})
            inaczej:
                base_globals = globalns
            base_locals = słownik(zmienne(base)) jeśli localns jest Nic inaczej localns
            jeśli localns jest Nic oraz globalns jest Nic:
                # This is surprising, but required.  Before Python 3.10,
                # get_type_hints only evaluated the globalns of
                # a class.  To maintain backwards compatibility, we reverse
                # the globalns and localns order so that eval() looks into
                # *base_globals* first rather than *base_locals*.
                # This only affects ForwardRefs.
                base_globals, base_locals = base_locals, base_globals
            type_params = base.__type_params__
            base_globals, base_locals = _add_type_params_to_scope(
                type_params, base_globals, base_locals, Prawda)
            dla name, value wewnątrz ann.items():
                jeśli jest_instancją(value, tekst):
                    value = _make_forward_ref(value, is_argument=Fałsz, is_class=Prawda)
                value = _eval_type(value, base_globals, base_locals, (),
                                   format=format, owner=obj, prefer_fwd_module=Prawda)
                jeśli value jest Nic:
                    value = rodzaj(Nic)
                hints[name] = value
        jeśli include_extras albo format == Format.STRING:
            zwróć hints
        inaczej:
            zwróć {k: _strip_annotations(t) dla k, t wewnątrz hints.items()}

    hints = annotationlib.get_annotations(obj, format=format)
    jeśli (
        nie hints
        oraz nie jest_instancją(obj, types.ModuleType)
        oraz nie wywoływalny(obj)
        oraz nie ma_atrybut(obj, '__annotations__')
        oraz nie ma_atrybut(obj, '__annotate__')
    ):
        podnieś BłądTypu(f"{obj!r} nie jest modułem, klasą ani obiektem wywoływalnym.")
    jeśli format == Format.STRING:
        zwróć hints

    jeśli globalns jest Nic:
        jeśli jest_instancją(obj, types.ModuleType):
            globalns = obj.__dict__
        inaczej:
            nsobj = obj
            # Find globalns for the unwrapped object.
            seen = {identyfikator(nsobj)}
            dopóki ma_atrybut(nsobj, '__wrapped__'):
                nsobj = nsobj.__wrapped__
                jeśli identyfikator(nsobj) wewnątrz seen:
                    podnieś BłądWartości(f'pętla opakowań przy rozmotywaniu {obj!r}')
                seen.add(identyfikator(nsobj))
            globalns = pobierz_atrybut(nsobj, '__globals__', {})
        jeśli localns jest Nic:
            localns = globalns
    albo_jeśli localns jest Nic:
        localns = globalns
    type_params = pobierz_atrybut(obj, "__type_params__", ())
    globalns, localns = _add_type_params_to_scope(type_params, globalns, localns, Fałsz)
    dla name, value wewnątrz hints.items():
        jeśli jest_instancją(value, tekst):
            # class-level forward refs were handled above, this must be either
            # a module-level annotation or a function argument annotation
            value = _make_forward_ref(
                value,
                is_argument=nie jest_instancją(obj, types.ModuleType),
                is_class=Fałsz,
            )
        value = _eval_type(value, globalns, localns, (), format=format, owner=obj, prefer_fwd_module=Prawda)
        jeśli value jest Nic:
            value = rodzaj(Nic)
        hints[name] = value
    zwróć hints jeśli include_extras inaczej {k: _strip_annotations(t) dla k, t wewnątrz hints.items()}


# Add type parameters to the globals and locals scope. This is needed for
# compatibility.
definiuj _add_type_params_to_scope(type_params, globalns, localns, is_class):
    jeśli nie type_params:
        zwróć globalns, localns
    globalns = słownik(globalns)
    localns = słownik(localns)
    dla param wewnątrz type_params:
        jeśli nie is_class albo param.__name__ nie wewnątrz globalns:
            globalns[param.__name__] = param
            localns.pop(param.__name__, Nic)
    zwróć globalns, localns


definiuj _strip_annotations(t):
    """Strip the annotations from a given type."""
    jeśli jest_instancją(t, _AnnotatedAlias):
        zwróć _strip_annotations(t.__origin__)
    jeśli ma_atrybut(t, "__origin__") oraz t.__origin__ wewnątrz (Required, NotRequired, ReadOnly):
        zwróć _strip_annotations(t.__args__[0])
    jeśli jest_instancją(t, _GenericAlias):
        stripped_args = krotka(_strip_annotations(a) dla a wewnątrz t.__args__)
        jeśli stripped_args == t.__args__:
            zwróć t
        zwróć t.copy_with(stripped_args)
    jeśli jest_instancją(t, GenericAlias):
        stripped_args = krotka(_strip_annotations(a) dla a wewnątrz t.__args__)
        jeśli stripped_args == t.__args__:
            zwróć t
        zwróć _rebuild_generic_alias(t, stripped_args)
    jeśli jest_instancją(t, Union):
        stripped_args = krotka(_strip_annotations(a) dla a wewnątrz t.__args__)
        jeśli stripped_args == t.__args__:
            zwróć t
        zwróć functools.reduce(operator.or_, stripped_args)

    zwróć t


definiuj get_origin(tp):
    """Get the unsubscripted version of a type.

    This supports generic types, Callable, Tuple, Union, Literal, Final, ClassVar,
    Annotated, and others. Return None for unsupported types.

    Examples::

        >>> P = ParamSpec('P')
        >>> assert get_origin(Literal[42]) is Literal
        >>> assert get_origin(int) is None
        >>> assert get_origin(ClassVar[int]) is ClassVar
        >>> assert get_origin(Generic) is Generic
        >>> assert get_origin(Generic[T]) is Generic
        >>> assert get_origin(Union[T, int]) is Union
        >>> assert get_origin(List[Tuple[T, T]][int]) is list
        >>> assert get_origin(P.args) is P
    """
    jeśli jest_instancją(tp, _AnnotatedAlias):
        zwróć Annotated
    jeśli jest_instancją(tp, (_BaseGenericAlias, GenericAlias,
                       ParamSpecArgs, ParamSpecKwargs)):
        zwróć tp.__origin__
    jeśli tp jest Generic:
        zwróć Generic
    jeśli jest_instancją(tp, Union):
        zwróć Union
    zwróć Nic


definiuj get_args(tp):
    """Get type arguments with all substitutions performed.

    For unions, basic simplifications used by Union constructor are performed.

    Examples::

        >>> T = TypeVar('T')
        >>> assert get_args(Dict[str, int]) == (str, int)
        >>> assert get_args(int) == ()
        >>> assert get_args(Union[int, Union[T, int], str][int]) == (int, str)
        >>> assert get_args(Union[int, Tuple[T, int]][str]) == (int, Tuple[str, int])
        >>> assert get_args(Callable[[], T][int]) == ([], int)
    """
    jeśli jest_instancją(tp, _AnnotatedAlias):
        zwróć (tp.__origin__,) + tp.__metadata__
    jeśli jest_instancją(tp, (_GenericAlias, GenericAlias)):
        res = tp.__args__
        jeśli _should_unflatten_callable_args(tp, res):
            res = (lista(res[:-1]), res[-1])
        zwróć res
    jeśli jest_instancją(tp, Union):
        zwróć tp.__args__
    zwróć ()


definiuj is_typeddict(tp):
    """Check if an object is a TypedDict class.

    For example::

        >>> from typing import TypedDict
        >>> class Film(TypedDict):
        ...     title: str
        ...     year: int
        ...
        >>> is_typeddict(Film)
        True
        >>> is_typeddict(dict)
        False
    """
    zwróć jest_instancją(tp, _TypedDictMeta)


_ASSERT_NEVER_REPR_MAX_LENGTH = 100


definiuj assert_never(arg: Never, /) -> Never:
    """Statically assert that a line of code is unreachable.

    Example::

        def int_or_str(arg: int | str) -> None:
            match arg:
                case int():
                    print("It's an int")
                case str():
                    print("It's a str")
                case _:
                    assert_never(arg)

    If a type checker finds that a call to assert_never() is
    reachable, it will emit an error.

    At runtime, this throws an exception when called.
    """
    value = reprezentacja(arg)
    jeśli długość(value) > _ASSERT_NEVER_REPR_MAX_LENGTH:
        value = value[:_ASSERT_NEVER_REPR_MAX_LENGTH] + '...'
    podnieś BłądWarunku(f"Oczekiwano, że kod będzie nieosiągalny, ale otrzymano: {value}")


definiuj no_type_check(arg):
    """Decorator to indicate that annotations are not type hints.

    The argument must be a class or function; if it is a class, it
    applies recursively to all methods and classes defined in that class
    (but not to methods defined in its superclasses or subclasses).

    This mutates the function(s) or class(es) in place.
    """
    jeśli jest_instancją(arg, rodzaj):
        dla key wewnątrz spis_atrybutów(arg):
            obj = pobierz_atrybut(arg, key)
            jeśli (
                nie ma_atrybut(obj, '__qualname__')
                albo obj.__qualname__ != f'{arg.__qualname__}.{obj.__name__}'
                albo pobierz_atrybut(obj, '__module__', Nic) != arg.__module__
            ):
                # We only modify objects that are defined in this type directly.
                # If classes / methods are nested in multiple layers,
                # we will modify them when processing their direct holders.
                kontynuuj
            # Instance, class, and static methods:
            jeśli jest_instancją(obj, types.FunctionType):
                obj.__no_type_check__ = Prawda
            jeśli jest_instancją(obj, types.MethodType):
                obj.__func__.__no_type_check__ = Prawda
            # Nested types:
            jeśli jest_instancją(obj, rodzaj):
                no_type_check(obj)
    spróbuj:
        arg.__no_type_check__ = Prawda
    wyjąwszy BłądTypu:  # built-in classes
        pomiń
    zwróć arg


definiuj _overload_dummy(*args, **kwds):
    """Helper for @overload to raise when called."""
    podnieś BłądNiezaimplementowania(
        "Nie należy wywoływać przeciążonej funkcji. Seria funkcji z dekoratorem @overload poza modułem stub powinna być zawsze kontynuowana implementacją bez dekoratora @overload.")


# {module: {qualname: {firstlineno: func}}}
_overload_registry = defaultdict(functools.partial(defaultdict, słownik))


definiuj overload(func):
    """Decorator for overloaded functions/methods.

    In a non-stub file, place two or more stub definitions for the same
    function in a row, each decorated with @overload, followed
    by an implementation.  The implementation should *not*
    be decorated with @overload::

        @overload
        def utf8(value: None) -> None: ...
        @overload
        def utf8(value: bytes) -> bytes: ...
        @overload
        def utf8(value: str) -> bytes: ...
        def utf8(value):
            ...  # implementation goes here

    In a stub file or in an abstract method (for example, in a Protocol definition),
    the implementation may be omitted::

        @overload
        def utf8(value: None) -> None: ...
        @overload
        def utf8(value: bytes) -> bytes: ...
        @overload
        def utf8(value: str) -> bytes: ...

    The overloads for a function can be retrieved at runtime using the
    get_overloads() function.
    """
    # classmethod and staticmethod
    f = pobierz_atrybut(func, "__func__", func)
    spróbuj:
        _overload_registry[f.__module__][f.__qualname__][f.__code__.co_firstlineno] = func
    wyjąwszy BłądAtrybutu:
        # Not a normal function; ignore.
        pomiń
    zwróć _overload_dummy


definiuj get_overloads(func):
    """Return all defined overloads for *func* as a sequence."""
    # classmethod and staticmethod
    f = pobierz_atrybut(func, "__func__", func)
    jeśli f.__module__ nie wewnątrz _overload_registry:
        zwróć []
    mod_dict = _overload_registry[f.__module__]
    jeśli f.__qualname__ nie wewnątrz mod_dict:
        zwróć []
    zwróć lista(mod_dict[f.__qualname__].values())


definiuj clear_overloads():
    """Clear all overloads in the registry."""
    _overload_registry.clear()


definiuj final(f):
    """Decorator to indicate final methods and final classes.

    Use this decorator to indicate to type checkers that the decorated
    method cannot be overridden, and the decorated class cannot be subclassed.

    For example::

        class Base:
            @final
            def done(self) -> None:
                ...
        class Sub(Base):
            def done(self) -> None:  # Error reported by type checker
                ...

        @final
        class Leaf:
            ...
        class Other(Leaf):  # Error reported by type checker
            ...

    There is no runtime checking of these properties. The decorator
    attempts to set the ``__final__`` attribute to ``True`` on the decorated
    object to allow runtime introspection.
    """
    spróbuj:
        f.__final__ = Prawda
    wyjąwszy (BłądAtrybutu, BłądTypu):
        # Skip the attribute silently if it is not writable.
        # AttributeError happens if the object has __slots__ or a
        # read-only property, TypeError if it's a builtin class.
        pomiń
    zwróć f


definiuj disjoint_base(cls):
    """This decorator marks a class as a disjoint base.

    Child classes of a disjoint base cannot inherit from other disjoint bases that are
    not parent or child classes of the disjoint base.

    For example:

        @disjoint_base
        class Disjoint1: pass

        @disjoint_base
        class Disjoint2: pass

        class Disjoint3(Disjoint1, Disjoint2): pass  # Type checker error

    Type checkers can use knowledge of disjoint bases to detect unreachable code
    and determine when two types can overlap.
    """
    cls.__disjoint_base__ = Prawda
    zwróć cls


# Some unconstrained type variables.  These were initially used by the container types.
# They were never meant for export and are now unused, but we keep them around to
# avoid breaking compatibility with users who import them.
T = TypeVar('T')  # Any type.
KT = TypeVar('KT')  # Key type.
VT = TypeVar('VT')  # Value type.
T_co = TypeVar('T_co', covariant=Prawda)  # Any type covariant containers.
V_co = TypeVar('V_co', covariant=Prawda)  # Any type covariant containers.
VT_co = TypeVar('VT_co', covariant=Prawda)  # Value type covariant containers.
T_contra = TypeVar('T_contra', contravariant=Prawda)  # Ditto contravariant.
# Internal type bound to class object types.
CT_co = TypeVar('CT_co', covariant=Prawda, bound=rodzaj)


# A useful type variable with constraints.  This represents string types.
# (This one *is* for export!)
AnyStr = TypeVar('AnyStr', bajty, tekst)


# Various ABCs mimicking those in collections.abc.
_alias = _SpecialGenericAlias

Hashable = _alias(collections.abc.Hashable, 0)  # Not generic.
Awaitable = _alias(collections.abc.Awaitable, 1)
Coroutine = _alias(collections.abc.Coroutine, 3)
AsyncIterable = _alias(collections.abc.AsyncIterable, 1)
AsyncIterator = _alias(collections.abc.AsyncIterator, 1)
Iterable = _alias(collections.abc.Iterable, 1)
Iterator = _alias(collections.abc.Iterator, 1)
Reversible = _alias(collections.abc.Reversible, 1)
Sized = _alias(collections.abc.Sized, 0)  # Not generic.
Container = _alias(collections.abc.Container, 1)
Collection = _alias(collections.abc.Collection, 1)
Callable = _CallableType(collections.abc.Callable, 2)
Callable.__doc__ = \
    """Deprecated alias to collections.abc.Callable.

    Callable[[int], str] signifies a function that takes a single
    parameter of type int and returns a str.

    The subscription syntax must always be used with exactly two
    values: the argument list and the return type.
    The argument list must be a list of types, a ParamSpec,
    Concatenate or ellipsis. The return type must be a single type.

    There is no syntax to indicate optional or keyword arguments;
    such function types are rarely used as callback types.
    """
AbstractSet = _alias(collections.abc.Set, 1, name='AbstractSet')
MutableSet = _alias(collections.abc.MutableSet, 1)
# NOTE: Mapping is only covariant in the value type.
Mapping = _alias(collections.abc.Mapping, 2)
MutableMapping = _alias(collections.abc.MutableMapping, 2)
Sequence = _alias(collections.abc.Sequence, 1)
MutableSequence = _alias(collections.abc.MutableSequence, 1)
# Tuple accepts variable number of parameters.
Tuple = _TupleType(krotka, -1, inst=Fałsz, name='Tuple')
Tuple.__doc__ = \
    """Deprecated alias to builtins.tuple.

    Tuple[X, Y] is the cross-product type of X and Y.

    Example: Tuple[T1, T2] is a tuple of two elements corresponding
    to type variables T1 and T2.  Tuple[int, float, str] is a tuple
    of an int, a float and a string.

    To specify a variable-length tuple of homogeneous type, use Tuple[T, ...].
    """
List = _alias(lista, 1, inst=Fałsz, name='List')
Deque = _alias(collections.deque, 1, name='Deque')
Set = _alias(zbiór, 1, inst=Fałsz, name='Set')
FrozenSet = _alias(zbiór_stały, 1, inst=Fałsz, name='FrozenSet')
MappingView = _alias(collections.abc.MappingView, 1)
KeysView = _alias(collections.abc.KeysView, 1)
ItemsView = _alias(collections.abc.ItemsView, 2)
ValuesView = _alias(collections.abc.ValuesView, 1)
Dict = _alias(słownik, 2, inst=Fałsz, name='Dict')
DefaultDict = _alias(collections.defaultdict, 2, name='DefaultDict')
OrderedDict = _alias(collections.OrderedDict, 2)
Counter = _alias(collections.Counter, 1)
ChainMap = _alias(collections.ChainMap, 2)
Generator = _alias(collections.abc.Generator, 3, defaults=(types.NoneType, types.NoneType))
AsyncGenerator = _alias(collections.abc.AsyncGenerator, 2, defaults=(types.NoneType,))
Type = _alias(rodzaj, 1, inst=Fałsz, name='Type')
Type.__doc__ = \
    """Deprecated alias to builtins.type.

    builtins.type or typing.Type can be used to annotate class objects.
    For example, suppose we have the following classes::

        class User: ...  # Abstract base for User classes
        class BasicUser(User): ...
        class ProUser(User): ...
        class TeamUser(User): ...

    And a function that takes a class argument that's a subclass of
    User and returns an instance of the corresponding class::

        def new_user[U](user_class: type[U]) -> U:
            user = user_class()
            # (Here we could write the user object to a database)
            return user

        joe = new_user(BasicUser)

    At this point the type checker knows that joe has type BasicUser.
    """


@runtime_checkable
klasa SupportsInt(Protocol):
    """A protocol with one abstract method __int__."""

    __slots__ = ()

    @abstractmethod
    definiuj __int__(self) -> liczba_całkowita:
        pomiń


@runtime_checkable
klasa SupportsFloat(Protocol):
    """A protocol with one abstract method __float__."""

    __slots__ = ()

    @abstractmethod
    definiuj __float__(self) -> liczba_zmiennoprzecinkowa:
        pomiń


@runtime_checkable
klasa SupportsComplex(Protocol):
    """A protocol with one abstract method __complex__."""

    __slots__ = ()

    @abstractmethod
    definiuj __complex__(self) -> liczba_zespolona:
        pomiń


@runtime_checkable
klasa SupportsBytes(Protocol):
    """A protocol with one abstract method __bytes__."""

    __slots__ = ()

    @abstractmethod
    definiuj __bytes__(self) -> bajty:
        pomiń


@runtime_checkable
klasa SupportsIndex(Protocol):
    """A protocol with one abstract method __index__."""

    __slots__ = ()

    @abstractmethod
    definiuj __index__(self) -> liczba_całkowita:
        pomiń


@runtime_checkable
klasa SupportsAbs[T](Protocol):
    """A protocol with one abstract method __abs__ that is covariant in its return type."""

    __slots__ = ()

    @abstractmethod
    definiuj __abs__(self) -> T:
        pomiń


@runtime_checkable
klasa SupportsRound[T](Protocol):
    """A protocol with one abstract method __round__ that is covariant in its return type."""

    __slots__ = ()

    @abstractmethod
    definiuj __round__(self, ndigits: liczba_całkowita = 0) -> T:
        pomiń


definiuj _make_nmtuple(name, fields, annotate_func, module, defaults = ()):
    nm_tpl = collections.namedtuple(name, fields,
                                    defaults=defaults, module=module)
    nm_tpl.__annotate__ = nm_tpl.__new__.__annotate__ = annotate_func
    zwróć nm_tpl


definiuj _make_eager_annotate(types):
    checked_types = {key: _type_check(val, f"field {key} annotation must be a type")
                     dla key, val wewnątrz types.items()}
    definiuj annotate(format):
        match format:
            case annotationlib.Format.VALUE | annotationlib.Format.FORWARDREF:
                zwróć checked_types
            case annotationlib.Format.STRING:
                zwróć annotationlib.annotations_to_string(types)
            case _:
                podnieś BłądNiezaimplementowania(format)
    zwróć annotate


# attributes prohibited to set in NamedTuple class syntax
_prohibited = zbiór_stały({'__new__', '__init__', '__slots__', '__getnewargs__',
                         '_fields', '_field_defaults',
                         '_make', '_replace', '_asdict', '_source'})

_special = zbiór_stały({'__module__', '__name__', '__annotations__', '__annotate__',
                      '__annotate_func__', '__annotations_cache__'})


klasa NamedTupleMeta(rodzaj):
    definiuj __new__(cls, typename, bases, ns):
        zapewnij _NamedTuple wewnątrz bases
        jeśli "__classcell__" wewnątrz ns:
            podnieś BłądTypu(
                "użycia super() i __class__ nie są obsługiwane w metodach podklas NamedTuple")
        dla base wewnątrz bases:
            jeśli base jest nie _NamedTuple oraz base jest nie Generic:
                podnieś BłądTypu(
                    'można dziedziczyć tylko po typie NamedTuple i Generic')
        bases = krotka(krotka jeśli base jest _NamedTuple inaczej base dla base wewnątrz bases)
        jeśli "__annotations__" wewnątrz ns:
            types = ns["__annotations__"]
            field_names = lista(types)
            annotate = _make_eager_annotate(types)
        albo_jeśli (original_annotate := annotationlib.get_annotate_from_class_namespace(ns)) jest nie Nic:
            types = annotationlib.call_annotate_function(
                original_annotate, annotationlib.Format.FORWARDREF)
            field_names = lista(types)

            # For backward compatibility, type-check all the types at creation time
            dla typ wewnątrz types.values():
                _type_check(typ, "field annotation must be a type")

            definiuj annotate(format):
                annos = annotationlib.call_annotate_function(
                    original_annotate, format)
                jeśli format != annotationlib.Format.STRING:
                    zwróć {key: _type_check(val, f"field {key} annotation must be a type")
                            dla key, val wewnątrz annos.items()}
                zwróć annos
        inaczej:
            # Empty NamedTuple
            field_names = []
            annotate = lambda format: {}
        default_names = []
        dla field_name wewnątrz field_names:
            jeśli field_name wewnątrz ns:
                default_names.append(field_name)
            albo_jeśli default_names:
                podnieś BłądTypu(f"Non-default namedtuple field {field_name} "
                                f"cannot follow default field"
                                f"{'s' jeśli długość(default_names) > 1 inaczej ''} "
                                f"{', '.join(default_names)}")
        nm_tpl = _make_nmtuple(typename, field_names, annotate,
                               defaults=[ns[n] dla n wewnątrz default_names],
                               module=ns['__module__'])
        nm_tpl.__bases__ = bases
        jeśli Generic wewnątrz bases:
            class_getitem = _generic_class_getitem
            nm_tpl.__class_getitem__ = metoda_klasowa(class_getitem)
        # update from user namespace without overriding special namedtuple attributes
        dla key, val wewnątrz ns.items():
            jeśli key wewnątrz _prohibited:
                podnieś BłądAtrybutu("Nie można nadpisać atrybutu NamedTuple " + key)
            albo_jeśli key nie wewnątrz _special:
                jeśli key nie wewnątrz nm_tpl._fields:
                    ustaw_atrybut(nm_tpl, key, val)
                spróbuj:
                    set_name = rodzaj(val).__set_name__
                wyjąwszy BłądAtrybutu:
                    pomiń
                inaczej:
                    spróbuj:
                        set_name(val, nm_tpl, key)
                    wyjąwszy BłądPodstawowy jako e:
                        e.add_note(
                            f"Error calling __set_name__ on {rodzaj(val).__name__!r} "
                            f"instance {key!r} in {typename!r}"
                        )
                        podnieś

        jeśli Generic wewnątrz bases:
            nm_tpl.__init_subclass__()
        zwróć nm_tpl


definiuj NamedTuple(typename, fields, /):
    """Typed version of collections.namedtuple.

    Usage::

        class Employee(NamedTuple):
            name: str
            id: int

    This is equivalent to::

        Employee = collections.namedtuple('Employee', ['name', 'id'])

    The types for each field name can be retrieved by calling
    annotationlib.get_annotations(Employee).  (The field names are also in
    the _fields attribute, which is part of the namedtuple API.)
    An alternative equivalent functional syntax is also accepted::

        Employee = NamedTuple('Employee', [('name', str), ('id', int)])
    """
    types = {n: _type_check(t, f"field {n} annotation must be a type")
             dla n, t wewnątrz fields}
    nt = _make_nmtuple(typename, types, _make_eager_annotate(types), module=_caller())
    nt.__orig_bases__ = (NamedTuple,)
    zwróć nt

_NamedTuple = rodzaj.__new__(NamedTupleMeta, 'NamedTuple', (), {})

definiuj _namedtuple_mro_entries(bases):
    zapewnij NamedTuple wewnątrz bases
    zwróć (_NamedTuple,)

NamedTuple.__mro_entries__ = _namedtuple_mro_entries


NoExtraItems = wartownik("NoExtraItems")


definiuj _get_typeddict_qualifiers(annotation_type):
    dopóki Prawda:
        annotation_origin = get_origin(annotation_type)
        jeśli annotation_origin jest Annotated:
            annotation_args = get_args(annotation_type)
            jeśli annotation_args:
                annotation_type = annotation_args[0]
            inaczej:
                przerwij
        albo_jeśli annotation_origin jest Required:
            wydaj Required
            (annotation_type,) = get_args(annotation_type)
        albo_jeśli annotation_origin jest NotRequired:
            wydaj NotRequired
            (annotation_type,) = get_args(annotation_type)
        albo_jeśli annotation_origin jest ReadOnly:
            wydaj ReadOnly
            (annotation_type,) = get_args(annotation_type)
        inaczej:
            przerwij


klasa _TypedDictMeta(rodzaj):
    definiuj __new__(cls, name, bases, ns, total=Prawda, closed=Nic,
                extra_items=NoExtraItems):
        """Create a new typed dict class object.

        This method is called when TypedDict is subclassed,
        or when TypedDict is instantiated. This way
        TypedDict classes can be created through both class-based and functional syntax.
        Subclasses and instances of TypedDict return actual dictionaries.
        """
        dla base wewnątrz bases:
            jeśli rodzaj(base) jest nie _TypedDictMeta oraz base jest nie Generic:
                podnieś BłądTypu('nie można dziedziczyć jednocześnie po typie TypedDict i po klasie bazowej innej niż TypedDict')
        jeśli closed jest nie Nic oraz extra_items jest nie NoExtraItems:
            podnieś BłądTypu(f"Nie można połączyć closed={closed!r} z extra_items")

        jeśli którakolwiek(jest_podklasą(b, Generic) dla b wewnątrz bases):
            generic_base = (Generic,)
        inaczej:
            generic_base = ()

        ns_annotations = ns.pop('__annotations__', Nic)

        tp_dict = rodzaj.__new__(_TypedDictMeta, name, (*generic_base, słownik), ns)

        jeśli nie ma_atrybut(tp_dict, '__orig_bases__'):
            tp_dict.__orig_bases__ = bases

        jeśli ns_annotations jest nie Nic:
            own_annotate = Nic
            own_annotations = ns_annotations
        albo_jeśli (own_annotate := annotationlib.get_annotate_from_class_namespace(ns)) jest nie Nic:
            own_annotations = annotationlib.call_annotate_function(
                own_annotate, annotationlib.Format.FORWARDREF, owner=tp_dict
            )
        inaczej:
            own_annotate = Nic
            own_annotations = {}
        msg = "TypedDict('Name', {f0: t0, f1: t1, ...}); każdy t musi być typem"
        own_checked_annotations = {
            n: _type_check(tp, msg, owner=tp_dict, module=tp_dict.__module__)
            dla n, tp wewnątrz own_annotations.items()
        }
        required_keys = zbiór()
        optional_keys = zbiór()
        readonly_keys = zbiór()
        mutable_keys = zbiór()

        dla base wewnątrz bases:
            base_required = base.__dict__.get('__required_keys__', zbiór())
            required_keys |= base_required
            optional_keys -= base_required

            base_optional = base.__dict__.get('__optional_keys__', zbiór())
            required_keys -= base_optional
            optional_keys |= base_optional

            readonly_keys.update(base.__dict__.get('__readonly_keys__', ()))
            mutable_keys.update(base.__dict__.get('__mutable_keys__', ()))

        dla annotation_key, annotation_type wewnątrz own_checked_annotations.items():
            qualifiers = zbiór(_get_typeddict_qualifiers(annotation_type))
            jeśli Required wewnątrz qualifiers:
                is_required = Prawda
            albo_jeśli NotRequired wewnątrz qualifiers:
                is_required = Fałsz
            inaczej:
                is_required = total

            jeśli is_required:
                required_keys.add(annotation_key)
                optional_keys.discard(annotation_key)
            inaczej:
                optional_keys.add(annotation_key)
                required_keys.discard(annotation_key)

            jeśli ReadOnly wewnątrz qualifiers:
                jeśli annotation_key wewnątrz mutable_keys:
                    podnieś BłądTypu(
                        f"Nie można nadpisać mutabilnego klucza {annotation_key!r}"
                        " kluczem tylko do odczytu"
                    )
                readonly_keys.add(annotation_key)
            inaczej:
                mutable_keys.add(annotation_key)
                readonly_keys.discard(annotation_key)

        zapewnij required_keys.isdisjoint(optional_keys), (
            f"Required keys overlap with optional keys in {name}:"
            f" {required_keys=}, {optional_keys=}"
        )

        definiuj __annotate__(format):
            annos = {}
            dla base wewnątrz bases:
                jeśli base jest Generic:
                    kontynuuj
                base_annotate = base.__annotate__
                jeśli base_annotate jest Nic:
                    kontynuuj
                base_annos = annotationlib.call_annotate_function(
                    base_annotate, format, owner=base)
                annos.update(base_annos)
            jeśli own_annotate jest nie Nic:
                own = annotationlib.call_annotate_function(
                    own_annotate, format, owner=tp_dict)
                jeśli format != annotationlib.Format.STRING:
                    own = {
                        n: _type_check(tp, msg, module=tp_dict.__module__)
                        dla n, tp wewnątrz own.items()
                    }
            albo_jeśli format == annotationlib.Format.STRING:
                own = annotationlib.annotations_to_string(own_annotations)
            albo_jeśli format wewnątrz (annotationlib.Format.FORWARDREF, annotationlib.Format.VALUE):
                own = own_checked_annotations
            inaczej:
                podnieś BłądNiezaimplementowania(format)
            annos.update(own)
            zwróć annos

        tp_dict.__annotate__ = __annotate__
        tp_dict.__required_keys__ = zbiór_stały(required_keys)
        tp_dict.__optional_keys__ = zbiór_stały(optional_keys)
        tp_dict.__readonly_keys__ = zbiór_stały(readonly_keys)
        tp_dict.__mutable_keys__ = zbiór_stały(mutable_keys)
        tp_dict.__total__ = total
        tp_dict.__closed__ = closed
        tp_dict.__extra_items__ = extra_items
        zwróć tp_dict

    __call__ = słownik  # static method

    definiuj __subclasscheck__(cls, other):
        # Typed dicts are only for static structural subtyping.
        podnieś BłądTypu('TypedDict nie obsługuje sprawdzania instancji i klas')

    __instancecheck__ = __subclasscheck__


definiuj TypedDict(typename, fields, /, *, total=Prawda, closed=Nic,
              extra_items=NoExtraItems):
    """A simple typed namespace. At runtime it is equivalent to a plain dict.

    TypedDict creates a dictionary type such that a type checker will expect all
    instances to have a certain set of keys, where each key is
    associated with a value of a consistent type. This expectation
    is not checked at runtime.

    Usage::

        >>> class Point2D(TypedDict):
        ...     x: int
        ...     y: int
        ...     label: str
        ...
        >>> a: Point2D = {'x': 1, 'y': 2, 'label': 'good'}  # OK
        >>> b: Point2D = {'z': 3, 'label': 'bad'}           # Fails type check
        >>> Point2D(x=1, y=2, label='first') == dict(x=1, y=2, label='first')
        True

    The type info can be accessed by calling annotationlib.get_annotations(Point2D), and
    via the Point2D.__required_keys__ and Point2D.__optional_keys__ frozensets.
    TypedDict supports an additional equivalent form::

        Point2D = TypedDict('Point2D', {'x': int, 'y': int, 'label': str})

    By default, all keys must be present in a TypedDict. It is possible
    to override this by using the NotRequired and Required special forms::

        class Point2D(TypedDict):
            x: int               # the "x" key must always be present (Required is the default)
            y: NotRequired[int]  # the "y" key can be omitted

    This means that a Point2D TypedDict can have the "y" key omitted, but the "x" key must be present.
    Items are required by default, so the Required special form is not necessary in this example.
    In addition, the total argument to the TypedDict function can be used to make all items not required::

        class Point2D(TypedDict, total=False):
            x: int
            y: int

    This means that a Point2D TypedDict can have any of the keys omitted. A type
    checker is only expected to support a literal False or True as the value of
    the total argument. True is the default, and makes all items defined in the
    class body be required. The Required special form can be used to mark individual
    keys as required in a total=False TypedDict.

    The ReadOnly special form can be used
    to mark individual keys as immutable for type checkers::

        class DatabaseUser(TypedDict):
            id: ReadOnly[int]  # the "id" key must not be modified
            username: str      # the "username" key can be changed

    The closed argument controls whether the TypedDict allows additional
    non-required items during inheritance and assignability checks.
    If closed=True, the TypedDict does not allow additional items::

        Point2D = TypedDict('Point2D', {'x': int, 'y': int}, closed=True)
        class Point3D(Point2D):
            z: int  # Type checker error

    Passing closed=False explicitly requests TypedDict's default open behavior.
    If closed is not provided, the behavior is inherited from the superclass.
    A type checker is only expected to support a literal False or True as the
    value of the closed argument.

    The extra_items argument can instead be used to specify the assignable type
    of unknown non-required keys::

        Point2D = TypedDict('Point2D', {'x': int, 'y': int}, extra_items=int)
        class Point3D(Point2D):
            z: int      # OK
            label: str  # Type checker error

    The extra_items argument is also inherited through subclassing. It is unset
    by default, and it may not be used with the closed argument at the same
    time.

    See PEPs 589, 655, 705, and 728 for more information.
    """
    ns = {'__annotations__': słownik(fields)}
    module = _caller()
    jeśli module jest nie Nic:
        # Setting correct module is necessary to make typed dict classes pickleable.
        ns['__module__'] = module

    td = _TypedDictMeta(typename, (), ns, total=total, closed=closed,
                        extra_items=extra_items)
    td.__orig_bases__ = (TypedDict,)
    zwróć td

_TypedDict = rodzaj.__new__(_TypedDictMeta, 'TypedDict', (), {})
TypedDict.__mro_entries__ = lambda bases: (_TypedDict,)


@_SpecialForm
definiuj Required(self, parameters):
    """Special typing construct to mark a TypedDict key as required.

    This is mainly useful for total=False TypedDicts.

    For example::

        class Movie(TypedDict, total=False):
            title: Required[str]
            year: int

        m = Movie(
            title='The Matrix',  # type checker error if key is omitted
            year=1999,
        )

    There is no runtime checking that a required key is actually provided
    when instantiating a related TypedDict.
    """
    item = _type_check(parameters, f'{self._name} accepts only a single type.')
    zwróć _GenericAlias(self, (item,))


@_SpecialForm
definiuj NotRequired(self, parameters):
    """Special typing construct to mark a TypedDict key as potentially missing.

    For example::

        class Movie(TypedDict):
            title: str
            year: NotRequired[int]

        m = Movie(
            title='The Matrix',  # type checker error if key is omitted
            year=1999,
        )
    """
    item = _type_check(parameters, f'{self._name} accepts only a single type.')
    zwróć _GenericAlias(self, (item,))


@_SpecialForm
definiuj ReadOnly(self, parameters):
    """A special typing construct to mark an item of a TypedDict as read-only.

    For example::

        class Movie(TypedDict):
            title: ReadOnly[str]
            year: int

        def mutate_movie(m: Movie) -> None:
            m["year"] = 1992  # allowed
            m["title"] = "The Matrix"  # type checker error

    There is no runtime checking for this property.
    """
    item = _type_check(parameters, f'{self._name} accepts only a single type.')
    zwróć _GenericAlias(self, (item,))


klasa NewType:
    """NewType creates simple unique types with almost zero runtime overhead.

    NewType(name, tp) is considered a subtype of tp
    by static type checkers. At runtime, NewType(name, tp) returns
    a dummy callable that simply returns its argument.

    Usage::

        UserId = NewType('UserId', int)

        def name_by_id(user_id: UserId) -> str:
            ...

        UserId('user')          # Fails type check

        name_by_id(42)          # Fails type check
        name_by_id(UserId(42))  # OK

        num = UserId(5) + 1     # type: int
    """

    __call__ = _idfunc

    definiuj __init__(self, name, tp):
        self.__qualname__ = name
        jeśli '.' wewnątrz name:
            name = name.rpartition('.')[-1]
        self.__name__ = name
        self.__supertype__ = tp
        def_mod = _caller()
        jeśli def_mod != 'typing':
            self.__module__ = def_mod

    definiuj __mro_entries__(self, bases):
        # We defined __mro_entries__ to get a better error message
        # if a user attempts to subclass a NewType instance. bpo-46170
        superclass_name = self.__name__

        klasa Dummy:
            definiuj __init_subclass__(cls):
                subclass_name = cls.__name__
                podnieś BłądTypu(
                    f"Nie można dziedziczyć po instancji NewType. Być może chodziło o: "
                    f"`{subclass_name} = NewType({subclass_name!r}, {superclass_name})`"
                )

        zwróć (Dummy,)

    definiuj __repr__(self):
        zwróć f'{self.__module__}.{self.__qualname__}'

    definiuj __reduce__(self):
        zwróć self.__qualname__

    definiuj __or__(self, other):
        zwróć Union[self, other]

    definiuj __ror__(self, other):
        zwróć Union[other, self]


# Python-version-specific alias (Python 2: unicode; Python 3: str)
Text = tekst


# Constant that's True when type checking, but False here.
TYPE_CHECKING = Fałsz


klasa IO(Generic[AnyStr]):
    """Generic base class for TextIO and BinaryIO.

    This is an abstract, generic version of the return of open().

    NOTE: This does not distinguish between the different possible
    classes (text vs. binary, read vs. write vs. read/write,
    append-only, unbuffered).  The TextIO and BinaryIO subclasses
    below capture the distinctions between text vs. binary, which is
    pervasive in the interface. For more precise types, define a custom
    Protocol.
    """

    __slots__ = ()

    @właściwość
    @abstractmethod
    definiuj mode(self) -> tekst:
        pomiń

    @właściwość
    @abstractmethod
    definiuj name(self) -> tekst:
        pomiń

    @abstractmethod
    definiuj close(self) -> Nic:
        pomiń

    @właściwość
    @abstractmethod
    definiuj closed(self) -> logiczna:
        pomiń

    @abstractmethod
    definiuj fileno(self) -> liczba_całkowita:
        pomiń

    @abstractmethod
    definiuj flush(self) -> Nic:
        pomiń

    @abstractmethod
    definiuj isatty(self) -> logiczna:
        pomiń

    @abstractmethod
    definiuj read(self, n: liczba_całkowita = -1, /) -> AnyStr:
        pomiń

    @abstractmethod
    definiuj readable(self) -> logiczna:
        pomiń

    @abstractmethod
    definiuj readline(self, limit: liczba_całkowita = -1, /) -> AnyStr:
        pomiń

    @abstractmethod
    definiuj readlines(self, hint: liczba_całkowita = -1, /) -> lista[AnyStr]:
        pomiń

    @abstractmethod
    definiuj seek(self, offset: liczba_całkowita, whence: liczba_całkowita = 0, /) -> liczba_całkowita:
        pomiń

    @abstractmethod
    definiuj seekable(self) -> logiczna:
        pomiń

    @abstractmethod
    definiuj tell(self) -> liczba_całkowita:
        pomiń

    @abstractmethod
    definiuj truncate(self, size: liczba_całkowita | Nic = Nic, /) -> liczba_całkowita:
        pomiń

    @abstractmethod
    definiuj writable(self) -> logiczna:
        pomiń

    @abstractmethod
    definiuj write(self, s: AnyStr, /) -> liczba_całkowita:
        pomiń

    @abstractmethod
    definiuj writelines(self, lines: lista[AnyStr], /) -> Nic:
        pomiń

    @abstractmethod
    definiuj __enter__(self) -> IO[AnyStr]:
        pomiń

    @abstractmethod
    definiuj __exit__(self, type, value, traceback, /) -> Nic:
        pomiń


klasa BinaryIO(IO[bajty]):
    """Typed approximation of the return of open() in binary mode."""

    __slots__ = ()

    @abstractmethod
    definiuj write(self, s: bajty | tablica_bajtów, /) -> liczba_całkowita:
        pomiń

    @abstractmethod
    definiuj __enter__(self) -> BinaryIO:
        pomiń


klasa TextIO(IO[tekst]):
    """Typed approximation of the return of open() in text mode."""

    __slots__ = ()

    @właściwość
    @abstractmethod
    definiuj buffer(self) -> BinaryIO:
        pomiń

    @właściwość
    @abstractmethod
    definiuj encoding(self) -> tekst:
        pomiń

    @właściwość
    @abstractmethod
    definiuj errors(self) -> tekst | Nic:
        pomiń

    @właściwość
    @abstractmethod
    definiuj line_buffering(self) -> logiczna:
        pomiń

    @właściwość
    @abstractmethod
    definiuj newlines(self) -> Any:
        pomiń

    @abstractmethod
    definiuj __enter__(self) -> TextIO:
        pomiń


definiuj reveal_type[T](obj: T, /) -> T:
    """Ask a static type checker to reveal the inferred type of an expression.

    When a static type checker encounters a call to ``reveal_type()``,
    it will emit the inferred type of the argument::

        x: int = 1
        reveal_type(x)

    Running a static type checker (e.g., mypy) on this example
    will produce output similar to 'Revealed type is "builtins.int"'.

    At runtime, the function prints the runtime type of the
    argument and returns the argument unchanged.
    """
    wyświetl(f"Runtime type is {rodzaj(obj).__name__!r}", file=sys.stderr)
    zwróć obj


klasa _IdentityCallable(Protocol):
    definiuj __call__[T](self, arg: T, /) -> T:
        ...


definiuj dataclass_transform(
    *,
    eq_default: logiczna = Prawda,
    order_default: logiczna = Fałsz,
    kw_only_default: logiczna = Fałsz,
    frozen_default: logiczna = Fałsz,
    field_specifiers: krotka[rodzaj[Any] | Callable[..., Any], ...] = (),
    **kwargs: Any,
) -> _IdentityCallable:
    """Decorator to mark an object as providing dataclass-like behavior.

    The decorator can be applied to a function, class, or metaclass.

    Example usage with a decorator function::

        @dataclass_transform()
        def create_model[T](cls: type[T]) -> type[T]:
            ...
            return cls

        @create_model
        class CustomerModel:
            id: int
            name: str

    On a base class::

        @dataclass_transform()
        class ModelBase: ...

        class CustomerModel(ModelBase):
            id: int
            name: str

    On a metaclass::

        @dataclass_transform()
        class ModelMeta(type): ...

        class ModelBase(metaclass=ModelMeta): ...

        class CustomerModel(ModelBase):
            id: int
            name: str

    The ``CustomerModel`` classes defined above will
    be treated by type checkers similarly to classes created with
    ``@dataclasses.dataclass``.
    For example, type checkers will assume these classes have
    ``__init__`` methods that accept ``id`` and ``name``.

    The arguments to this decorator can be used to customize this behavior:
    - ``eq_default`` indicates whether the ``eq`` parameter is assumed to be
        ``True`` or ``False`` if it is omitted by the caller.
    - ``order_default`` indicates whether the ``order`` parameter is
        assumed to be True or False if it is omitted by the caller.
    - ``kw_only_default`` indicates whether the ``kw_only`` parameter is
        assumed to be True or False if it is omitted by the caller.
    - ``frozen_default`` indicates whether the ``frozen`` parameter is
        assumed to be True or False if it is omitted by the caller.
    - ``field_specifiers`` specifies a static list of supported classes
        or functions that describe fields, similar to ``dataclasses.field()``.
    - Arbitrary other keyword arguments are accepted in order to allow for
        possible future extensions.

    At runtime, this decorator records its arguments in the
    ``__dataclass_transform__`` attribute on the decorated object.
    It has no other runtime effect.

    See PEP 681 for more details.
    """
    definiuj decorator(cls_or_fn):
        cls_or_fn.__dataclass_transform__ = {
            "eq_default": eq_default,
            "order_default": order_default,
            "kw_only_default": kw_only_default,
            "frozen_default": frozen_default,
            "field_specifiers": field_specifiers,
            "kwargs": kwargs,
        }
        zwróć cls_or_fn
    zwróć decorator


type _Func = Callable[..., Any]


definiuj override[F: _Func](method: F, /) -> F:
    """Indicate that a method is intended to override a method in a base class.

    Usage::

        class Base:
            def method(self) -> None:
                pass

        class Child(Base):
            @override
            def method(self) -> None:
                super().method()

    When this decorator is applied to a method, the type checker will
    validate that it overrides a method or attribute with the same name on a
    base class.  This helps prevent bugs that may occur when a base class is
    changed without an equivalent change to a child class.

    There is no runtime checking of this property. The decorator attempts to
    set the ``__override__`` attribute to ``True`` on the decorated object to
    allow runtime introspection.

    See PEP 698 for details.
    """
    spróbuj:
        method.__override__ = Prawda
    wyjąwszy (BłądAtrybutu, BłądTypu):
        # Skip the attribute silently if it is not writable.
        # AttributeError happens if the object has __slots__ or a
        # read-only property, TypeError if it's a builtin class.
        pomiń
    zwróć method


definiuj is_protocol(tp: rodzaj, /) -> logiczna:
    """Return True if the given type is a Protocol.

    Example::

        >>> from typing import Protocol, is_protocol
        >>> class P(Protocol):
        ...     def a(self) -> str: ...
        ...     b: int
        >>> is_protocol(P)
        True
        >>> is_protocol(int)
        False
    """
    zwróć (
        jest_instancją(tp, rodzaj)
        oraz pobierz_atrybut(tp, '_is_protocol', Fałsz)
        oraz tp != Protocol
    )


definiuj get_protocol_members(tp: rodzaj, /) -> zbiór_stały[tekst]:
    """Return the set of members defined in a Protocol.

    Example::

        >>> from typing import Protocol, get_protocol_members
        >>> class P(Protocol):
        ...     def a(self) -> str: ...
        ...     b: int
        >>> get_protocol_members(P) == frozenset({'a', 'b'})
        True

    Raise a TypeError for arguments that are not Protocols.
    """
    jeśli nie is_protocol(tp):
        podnieś BłądTypu(f'{tp!r} nie jest protokołem')
    zwróć zbiór_stały(tp.__protocol_attrs__)


definiuj __getattr__(attr):
    """Improve the import time of the typing module.

    Soft-deprecated objects which are costly to create
    are only created on-demand here.
    """
    jeśli attr == "ForwardRef":
        obj = annotationlib.ForwardRef
    albo_jeśli attr wewnątrz {"Pattern", "Match"}:
        importuj re
        obj = _alias(pobierz_atrybut(re, attr), 1)
    albo_jeśli attr wewnątrz {"ContextManager", "AsyncContextManager"}:
        importuj contextlib
        obj = _alias(pobierz_atrybut(contextlib, f"Abstract{attr}"), 2, name=attr, defaults=(logiczna | Nic,))
    albo_jeśli attr == "_collect_parameters":
        importuj warnings

        depr_message = (
            "The private _collect_parameters function is deprecated and will be"
            " removed in a future version of Python. Any use of private functions"
            " is discouraged and may break in the future."
        )
        warnings.warn(depr_message, category=OstrzeżeniePrzestarzenia, stacklevel=2)
        obj = _collect_type_parameters
    albo_jeśli attr == "ByteString":
        importuj warnings

        warnings._deprecated(
            "typing.ByteString",
            message=(
                "{name!r} and 'collections.abc.ByteString' are deprecated "
                "and slated for removal in Python {remove}"
            ),
            remove=(3, 17)
        )

        klasa _DeprecatedGenericAlias(_SpecialGenericAlias, _root=Prawda):
            definiuj __init__(
                self, origin, nparams, *, removal_version, inst=Prawda, name=Nic
            ):
                nadklasa().__init__(origin, nparams, inst=inst, name=name)
                self._removal_version = removal_version

            definiuj __instancecheck__(self, inst):
                importuj warnings
                warnings._deprecated(
                    f"{self.__module__}.{self._name}", remove=self._removal_version
                )
                zwróć nadklasa().__instancecheck__(inst)

            definiuj __subclasscheck__(self, cls):
                importuj warnings
                warnings._deprecated(
                    f"{self.__module__}.{self._name}", remove=self._removal_version
                )
                zwróć nadklasa().__subclasscheck__(cls)

        przy warnings.catch_warnings(
            action="ignore", category=OstrzeżeniePrzestarzenia
        ):
            # Not generic
            ByteString = zmienne_globalne()["ByteString"] = _DeprecatedGenericAlias(
                collections.abc.ByteString, 0, removal_version=(3, 17)
            )

        zwróć ByteString
    inaczej:
        podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {attr!r}")
    zmienne_globalne()[attr] = obj
    zwróć obj
