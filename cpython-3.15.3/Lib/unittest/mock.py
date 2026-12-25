# mock.py
# Test tools for mocking and patching.
# Maintained by Michael Foord
# Backport for other versions of Python available from
# https://pypi.org/project/mock

__all__ = (
    'Mock',
    'MagicMock',
    'patch',
    'sentinel',
    'DEFAULT',
    'ANY',
    'call',
    'create_autospec',
    'AsyncMock',
    'ThreadingMock',
    'FILTER_DIR',
    'NonCallableMock',
    'NonCallableMagicMock',
    'mock_open',
    'PropertyMock',
    'seal',
)


importuj asyncio
importuj contextlib
importuj io
importuj inspect
importuj pprint
importuj sys
importuj builtins
importuj pkgutil
od inspect importuj iscoroutinefunction
importuj threading
od annotationlib importuj Format
od dataclasses importuj fields, is_dataclass
od types importuj CodeType, LazyImportType, ModuleType, MethodType
od unittest.util importuj safe_repr
od functools importuj wraps, partial
od threading importuj RLock


klasa InvalidSpecError(Wyjątek):
    """Indicates that an invalid value was used as a mock spec."""


_builtins = {name dla name wewnątrz spis_atrybutów(builtins) jeśli nie name.startswith('_')}

FILTER_DIR = Prawda

# Workaround for issue #12370
# Without this, the __class__ properties wouldn't be set correctly
_safe_super = nadklasa

definiuj _is_async_obj(obj):
    jeśli _is_instance_mock(obj) oraz nie jest_instancją(obj, AsyncMock):
        zwróć Fałsz
    jeśli ma_atrybut(obj, '__func__'):
        obj = pobierz_atrybut(obj, '__func__')
    zwróć iscoroutinefunction(obj) albo inspect.isawaitable(obj)


definiuj _is_async_func(func):
    jeśli pobierz_atrybut(func, '__code__', Nic):
        zwróć iscoroutinefunction(func)
    inaczej:
        zwróć Fałsz


definiuj _is_instance_mock(obj):
    # can't use isinstance on Mock objects because they override __class__
    # The base class for all mocks is NonCallableMock
    zwróć jest_podklasą(rodzaj(obj), NonCallableMock)


definiuj _is_exception(obj):
    zwróć (
        jest_instancją(obj, BłądPodstawowy) albo
        jest_instancją(obj, rodzaj) oraz jest_podklasą(obj, BłądPodstawowy)
    )


definiuj _extract_mock(obj):
    # Autospecced functions will return a FunctionType with "mock" attribute
    # which is the actual mock object that needs to be used.
    jeśli jest_instancją(obj, FunctionTypes) oraz ma_atrybut(obj, 'mock'):
        zwróć obj.mock
    inaczej:
        zwróć obj


definiuj _get_signature_object(func, as_instance, eat_self):
    """
    Given an arbitrary, possibly callable object, try to create a suitable
    signature object.
    Return a (reduced func, signature) tuple, or None.
    """
    jeśli jest_instancją(func, rodzaj) oraz nie as_instance:
        # If it's a type and should be modelled as a type, use __init__.
        func = func.__init__
        # Skip the `self` argument in __init__
        eat_self = Prawda
    albo_jeśli jest_instancją(func, (metoda_klasowa, metoda_statyczna)):
        jeśli jest_instancją(func, metoda_klasowa):
            # Skip the `cls` argument of a class method
            eat_self = Prawda
        # Use the original decorated method to extract the correct function signature
        func = func.__func__
    albo_jeśli nie jest_instancją(func, FunctionTypes):
        # If we really want to model an instance of the passed type,
        # __call__ should be looked up, not __init__.
        spróbuj:
            func = func.__call__
        wyjąwszy BłądAtrybutu:
            zwróć Nic
    jeśli eat_self:
        sig_func = partial(func, Nic)
    inaczej:
        sig_func = func
    spróbuj:
        zwróć func, inspect.signature(sig_func, annotation_format=Format.FORWARDREF)
    wyjąwszy BłądWartości:
        # Certain callable types are not supported by inspect.signature()
        zwróć Nic


definiuj _check_signature(func, mock, skipfirst, instance=Fałsz):
    sig = _get_signature_object(func, instance, skipfirst)
    jeśli sig jest Nic:
        zwróć
    func, sig = sig
    definiuj checksig(self, /, *args, **kwargs):
        sig.bind(*args, **kwargs)
    _copy_func_details(func, checksig)
    rodzaj(mock)._mock_check_sig = checksig
    rodzaj(mock).__signature__ = sig


definiuj _copy_func_details(func, funcopy):
    # we explicitly don't copy func.__dict__ into this copy as it would
    # expose original attributes that should be mocked
    dla attribute wewnątrz (
        '__name__', '__doc__', '__text_signature__',
        '__module__', '__defaults__', '__kwdefaults__',
    ):
        spróbuj:
            ustaw_atrybut(funcopy, attribute, pobierz_atrybut(func, attribute))
        wyjąwszy BłądAtrybutu:
            pomiń


definiuj _callable(obj):
    jeśli jest_instancją(obj, rodzaj):
        zwróć Prawda
    jeśli jest_instancją(obj, (metoda_statyczna, metoda_klasowa, MethodType)):
        zwróć _callable(obj.__func__)
    jeśli pobierz_atrybut(obj, '__call__', Nic) jest nie Nic:
        zwróć Prawda
    zwróć Fałsz


definiuj _is_list(obj):
    # checks for list or tuples
    # XXXX badly named!
    zwróć rodzaj(obj) wewnątrz (lista, krotka)


definiuj _instance_callable(obj):
    """Given an object, return True if the object is callable.
    For classes, return True if instances would be callable."""
    jeśli nie jest_instancją(obj, rodzaj):
        # already an instance
        zwróć pobierz_atrybut(obj, '__call__', Nic) jest nie Nic

    # *could* be broken by a class overriding __mro__ or __dict__ via
    # a metaclass
    dla base wewnątrz (obj,) + obj.__mro__:
        jeśli base.__dict__.get('__call__') jest nie Nic:
            zwróć Prawda
    zwróć Fałsz


definiuj _set_signature(mock, original, instance=Fałsz):
    # creates a function with signature (*args, **kwargs) that delegates to a
    # mock. It still does signature checking by calling a lambda with the same
    # signature as the original.

    skipfirst = jest_instancją(original, rodzaj)
    result = _get_signature_object(original, instance, skipfirst)
    jeśli result jest Nic:
        zwróć mock
    func, sig = result
    definiuj checksig(*args, **kwargs):
        sig.bind(*args, **kwargs)
    _copy_func_details(func, checksig)

    name = original.__name__
    jeśli nie name.isidentifier():
        name = 'funcopy'
    context = {'_checksig_': checksig, 'mock': mock}
    src = """def %s(*args, **kwargs):
    _checksig_(*args, **kwargs)
    return mock(*args, **kwargs)""" % name
    wykonaj (src, context)
    funcopy = context[name]
    _setup_func(funcopy, mock, sig)
    zwróć funcopy

definiuj _set_async_signature(mock, original, instance=Fałsz, is_async_mock=Fałsz):
    # creates an async function with signature (*args, **kwargs) that delegates to a
    # mock. It still does signature checking by calling a lambda with the same
    # signature as the original.

    skipfirst = jest_instancją(original, rodzaj)
    func, sig = _get_signature_object(original, instance, skipfirst)
    definiuj checksig(*args, **kwargs):
        sig.bind(*args, **kwargs)
    _copy_func_details(func, checksig)

    name = original.__name__
    context = {'_checksig_': checksig, 'mock': mock}
    src = """async def %s(*args, **kwargs):
    _checksig_(*args, **kwargs)
    return await mock(*args, **kwargs)""" % name
    wykonaj (src, context)
    funcopy = context[name]
    _setup_func(funcopy, mock, sig)
    _setup_async_mock(funcopy)
    zwróć funcopy


definiuj _setup_func(funcopy, mock, sig):
    funcopy.mock = mock

    definiuj assert_called_with(*args, **kwargs):
        zwróć mock.assert_called_with(*args, **kwargs)
    definiuj assert_called(*args, **kwargs):
        zwróć mock.assert_called(*args, **kwargs)
    definiuj assert_not_called(*args, **kwargs):
        zwróć mock.assert_not_called(*args, **kwargs)
    definiuj assert_called_once(*args, **kwargs):
        zwróć mock.assert_called_once(*args, **kwargs)
    definiuj assert_called_once_with(*args, **kwargs):
        zwróć mock.assert_called_once_with(*args, **kwargs)
    definiuj assert_has_calls(*args, **kwargs):
        zwróć mock.assert_has_calls(*args, **kwargs)
    definiuj assert_any_call(*args, **kwargs):
        zwróć mock.assert_any_call(*args, **kwargs)
    definiuj reset_mock():
        funcopy.method_calls = _CallList()
        funcopy.mock_calls = _CallList()
        mock.reset_mock()
        ret = funcopy.return_value
        jeśli _is_instance_mock(ret) oraz nie ret jest mock:
            ret.reset_mock()

    funcopy.called = Fałsz
    funcopy.call_count = 0
    funcopy.call_args = Nic
    funcopy.call_args_list = _CallList()
    funcopy.method_calls = _CallList()
    funcopy.mock_calls = _CallList()

    funcopy.return_value = mock.return_value
    funcopy.side_effect = mock.side_effect
    funcopy._mock_children = mock._mock_children

    funcopy.assert_called_with = assert_called_with
    funcopy.assert_called_once_with = assert_called_once_with
    funcopy.assert_has_calls = assert_has_calls
    funcopy.assert_any_call = assert_any_call
    funcopy.reset_mock = reset_mock
    funcopy.assert_called = assert_called
    funcopy.assert_not_called = assert_not_called
    funcopy.assert_called_once = assert_called_once
    funcopy.__signature__ = sig

    mock._mock_delegate = funcopy


definiuj _setup_async_mock(mock):
    mock._is_coroutine = asyncio.coroutines._is_coroutine
    mock.await_count = 0
    mock.await_args = Nic
    mock.await_args_list = _CallList()

    # Mock is not configured yet so the attributes are set
    # to a function and then the corresponding mock helper function
    # is called when the helper is accessed similar to _setup_func.
    definiuj wrapper(attr, /, *args, **kwargs):
        zwróć pobierz_atrybut(mock.mock, attr)(*args, **kwargs)

    dla attribute wewnątrz ('assert_awaited',
                      'assert_awaited_once',
                      'assert_awaited_with',
                      'assert_awaited_once_with',
                      'assert_any_await',
                      'assert_has_awaits',
                      'assert_not_awaited'):

        # setattr(mock, attribute, wrapper) causes late binding
        # hence attribute will always be the last value in the loop
        # Use partial(wrapper, attribute) to ensure the attribute is bound
        # correctly.
        ustaw_atrybut(mock, attribute, partial(wrapper, attribute))


definiuj _is_magic(name):
    zwróć '__%s__' % name[2:-2] == name


klasa _SentinelObject(obiekt):
    "A unique, named, sentinel object."
    definiuj __init__(self, name):
        self.name = name

    definiuj __repr__(self):
        zwróć 'sentinel.%s' % self.name

    definiuj __reduce__(self):
        zwróć 'sentinel.%s' % self.name


klasa _Sentinel(obiekt):
    """Access attributes to return a named object, usable as a sentinel."""
    definiuj __init__(self):
        self._sentinels = {}

    definiuj __getattr__(self, name):
        jeśli name == '__bases__':
            # Without this help(unittest.mock) raises an exception
            podnieś BłądAtrybutu
        zwróć self._sentinels.setdefault(name, _SentinelObject(name))

    definiuj __reduce__(self):
        zwróć 'sentinel'


sentinel = _Sentinel()

DEFAULT = sentinel.DEFAULT
_missing = sentinel.MISSING
_deleted = sentinel.DELETED


_allowed_names = {
    'return_value', '_mock_return_value', 'side_effect',
    '_mock_side_effect', '_mock_parent', '_mock_new_parent',
    '_mock_name', '_mock_new_name'
}


definiuj _delegating_property(name):
    _allowed_names.add(name)
    _the_name = '_mock_' + name
    definiuj _get(self, name=name, _the_name=_the_name):
        sig = self._mock_delegate
        jeśli sig jest Nic:
            zwróć pobierz_atrybut(self, _the_name)
        zwróć pobierz_atrybut(sig, name)
    definiuj _set(self, value, name=name, _the_name=_the_name):
        sig = self._mock_delegate
        jeśli sig jest Nic:
            self.__dict__[_the_name] = value
        inaczej:
            ustaw_atrybut(sig, name, value)

    zwróć właściwość(_get, _set)



klasa _CallList(lista):

    definiuj __contains__(self, value):
        jeśli nie jest_instancją(value, lista):
            zwróć lista.__contains__(self, value)
        len_value = długość(value)
        len_self = długość(self)
        jeśli len_value > len_self:
            zwróć Fałsz

        dla i wewnątrz zakres(0, len_self - len_value + 1):
            sub_list = self[i:i+len_value]
            jeśli sub_list == value:
                zwróć Prawda
        zwróć Fałsz

    definiuj __repr__(self):
        zwróć pprint.pformat(lista(self))


definiuj _check_and_set_parent(parent, value, name, new_name):
    value = _extract_mock(value)

    jeśli nie _is_instance_mock(value):
        zwróć Fałsz
    jeśli ((value._mock_name albo value._mock_new_name) albo
        (value._mock_parent jest nie Nic) albo
        (value._mock_new_parent jest nie Nic)):
        zwróć Fałsz

    _parent = parent
    dopóki _parent jest nie Nic:
        # setting a mock (value) as a child or return value of itself
        # should not modify the mock
        jeśli _parent jest value:
            zwróć Fałsz
        _parent = _parent._mock_new_parent

    jeśli new_name:
        value._mock_new_parent = parent
        value._mock_new_name = new_name
    jeśli name:
        value._mock_parent = parent
        value._mock_name = name
    zwróć Prawda

# Internal class to identify if we wrapped an iterator object or not.
klasa _MockIter(obiekt):
    definiuj __init__(self, obj):
        self.obj = iterator(obj)
    definiuj __next__(self):
        zwróć następny(self.obj)

klasa Base(obiekt):
    _mock_return_value = DEFAULT
    _mock_side_effect = Nic
    definiuj __init__(self, /, *args, **kwargs):
        pomiń



klasa NonCallableMock(Base):
    """A non-callable version of `Mock`"""

    # Store a mutex as a class attribute in order to protect concurrent access
    # to mock attributes. Using a class attribute allows all NonCallableMock
    # instances to share the mutex for simplicity.
    #
    # See https://github.com/python/cpython/issues/98624 for why this is
    # necessary.
    _lock = RLock()

    definiuj __new__(
            cls, spec=Nic, wraps=Nic, name=Nic, spec_set=Nic,
            parent=Nic, _spec_state=Nic, _new_name='', _new_parent=Nic,
            _spec_as_instance=Fałsz, _eat_self=Nic, unsafe=Fałsz, **kwargs
        ):
        # every instance has its own class
        # so we can create magic methods on the
        # class without stomping on other mocks
        bases = (cls,)
        jeśli nie jest_podklasą(cls, AsyncMockMixin):
            # Check if spec is an async object or function
            spec_arg = spec_set albo spec
            jeśli spec_arg jest nie Nic oraz _is_async_obj(spec_arg):
                bases = (AsyncMockMixin, cls)
        new = rodzaj(cls.__name__, bases, {'__doc__': cls.__doc__})
        instance = _safe_super(NonCallableMock, cls).__new__(new)
        zwróć instance


    definiuj __init__(
            self, spec=Nic, wraps=Nic, name=Nic, spec_set=Nic,
            parent=Nic, _spec_state=Nic, _new_name='', _new_parent=Nic,
            _spec_as_instance=Fałsz, _eat_self=Nic, unsafe=Fałsz, **kwargs
        ):
        jeśli _new_parent jest Nic:
            _new_parent = parent

        __dict__ = self.__dict__
        __dict__['_mock_parent'] = parent
        __dict__['_mock_name'] = name
        __dict__['_mock_new_name'] = _new_name
        __dict__['_mock_new_parent'] = _new_parent
        __dict__['_mock_sealed'] = Fałsz

        jeśli spec_set jest nie Nic:
            spec = spec_set
            spec_set = Prawda
        jeśli _eat_self jest Nic:
            _eat_self = parent jest nie Nic

        self._mock_add_spec(spec, spec_set, _spec_as_instance, _eat_self)

        __dict__['_mock_children'] = {}
        __dict__['_mock_wraps'] = wraps
        __dict__['_mock_delegate'] = Nic

        __dict__['_mock_called'] = Fałsz
        __dict__['_mock_call_args'] = Nic
        __dict__['_mock_call_count'] = 0
        __dict__['_mock_call_args_list'] = _CallList()
        __dict__['_mock_mock_calls'] = _CallList()

        __dict__['method_calls'] = _CallList()
        __dict__['_mock_unsafe'] = unsafe

        jeśli kwargs:
            self.configure_mock(**kwargs)

        _safe_super(NonCallableMock, self).__init__(
            spec, wraps, name, spec_set, parent,
            _spec_state
        )


    definiuj attach_mock(self, mock, attribute):
        """
        Attach a mock as an attribute of this one, replacing its name and
        parent. Calls to the attached mock will be recorded in the
        `method_calls` and `mock_calls` attributes of this one."""
        inner_mock = _extract_mock(mock)

        inner_mock._mock_parent = Nic
        inner_mock._mock_new_parent = Nic
        inner_mock._mock_name = ''
        inner_mock._mock_new_name = Nic

        ustaw_atrybut(self, attribute, mock)


    definiuj mock_add_spec(self, spec, spec_set=Fałsz):
        """Add a spec to a mock. `spec` can either be an object or a
        list of strings. Only attributes on the `spec` can be fetched as
        attributes from the mock.

        If `spec_set` is True then only attributes on the spec can be set."""
        self._mock_add_spec(spec, spec_set)


    definiuj _mock_add_spec(self, spec, spec_set, _spec_as_instance=Fałsz,
                       _eat_self=Fałsz):
        jeśli _is_instance_mock(spec):
            podnieś InvalidSpecError(f'Nie można ustawić spec obiektu Mock. [object={spec!r}]')

        _spec_class = Nic
        _spec_signature = Nic
        _spec_asyncs = []

        jeśli spec jest nie Nic oraz nie _is_list(spec):
            jeśli jest_instancją(spec, rodzaj):
                _spec_class = spec
            inaczej:
                _spec_class = rodzaj(spec)
            res = _get_signature_object(spec,
                                        _spec_as_instance, _eat_self)
            _spec_signature = res oraz res[1]

            spec_list = spis_atrybutów(spec)

            dla attr wewnątrz spec_list:
                static_attr = inspect.getattr_static(spec, attr, Nic)
                unwrapped_attr = static_attr
                spróbuj:
                    unwrapped_attr = inspect.unwrap(unwrapped_attr)
                wyjąwszy BłądWartości:
                    pomiń
                jeśli iscoroutinefunction(unwrapped_attr):
                    _spec_asyncs.append(attr)

            spec = spec_list

        __dict__ = self.__dict__
        __dict__['_spec_class'] = _spec_class
        __dict__['_spec_set'] = spec_set
        __dict__['_spec_signature'] = _spec_signature
        __dict__['_mock_methods'] = spec
        __dict__['_spec_asyncs'] = _spec_asyncs

    definiuj _mock_extend_spec_methods(self, spec_methods):
        methods = self.__dict__.get('_mock_methods') albo []
        methods.extend(spec_methods)
        self.__dict__['_mock_methods'] = methods

    definiuj __get_return_value(self):
        ret = self._mock_return_value
        jeśli self._mock_delegate jest nie Nic:
            ret = self._mock_delegate.return_value

        jeśli ret jest DEFAULT oraz self._mock_wraps jest Nic:
            ret = self._get_child_mock(
                _new_parent=self, _new_name='()'
            )
            self.return_value = ret
        zwróć ret


    definiuj __set_return_value(self, value):
        jeśli self._mock_delegate jest nie Nic:
            self._mock_delegate.return_value = value
        inaczej:
            self._mock_return_value = value
            _check_and_set_parent(self, value, Nic, '()')

    __return_value_doc = "The value to be returned when the mock is called."
    return_value = właściwość(__get_return_value, __set_return_value,
                            doc=__return_value_doc)


    @właściwość
    definiuj __class__(self):
        jeśli self._spec_class jest Nic:
            zwróć rodzaj(self)
        zwróć self._spec_class

    called = _delegating_property('called')
    call_count = _delegating_property('call_count')
    call_args = _delegating_property('call_args')
    call_args_list = _delegating_property('call_args_list')
    mock_calls = _delegating_property('mock_calls')


    definiuj __get_side_effect(self):
        delegated = self._mock_delegate
        jeśli delegated jest Nic:
            zwróć self._mock_side_effect
        sf = delegated.side_effect
        jeśli (sf jest nie Nic oraz nie wywoływalny(sf)
                oraz nie jest_instancją(sf, _MockIter) oraz nie _is_exception(sf)):
            sf = _MockIter(sf)
            delegated.side_effect = sf
        zwróć sf

    definiuj __set_side_effect(self, value):
        value = _try_iter(value)
        delegated = self._mock_delegate
        jeśli delegated jest Nic:
            self._mock_side_effect = value
        inaczej:
            delegated.side_effect = value

    side_effect = właściwość(__get_side_effect, __set_side_effect)


    definiuj reset_mock(self, visited=Nic, *,
                   return_value: logiczna = Fałsz,
                   side_effect: logiczna = Fałsz):
        "Restore the mock object to its initial state."
        jeśli visited jest Nic:
            visited = []
        jeśli identyfikator(self) wewnątrz visited:
            zwróć
        visited.append(identyfikator(self))

        self.called = Fałsz
        self.call_args = Nic
        self.call_count = 0
        self.mock_calls = _CallList()
        self.call_args_list = _CallList()
        self.method_calls = _CallList()

        jeśli return_value:
            self._mock_return_value = DEFAULT
        jeśli side_effect:
            self._mock_side_effect = Nic

        dla child wewnątrz self._mock_children.values():
            jeśli jest_instancją(child, _SpecState) albo child jest _deleted:
                kontynuuj
            child.reset_mock(visited, return_value=return_value, side_effect=side_effect)

        ret = self._mock_return_value
        jeśli _is_instance_mock(ret) oraz ret jest nie self:
            ret.reset_mock(visited)


    definiuj configure_mock(self, /, **kwargs):
        """Set attributes on the mock through keyword arguments.

        Attributes plus return values and side effects can be set on child
        mocks using standard dot notation and unpacking a dictionary in the
        method call:

        >>> attrs = {'method.return_value': 3, 'other.side_effect': KeyError}
        >>> mock.configure_mock(**attrs)"""
        dla arg, val wewnątrz posortuj(kwargs.items(),
                               # we sort on the number of dots so that
                               # attributes are set before we set attributes on
                               # attributes
                               key=lambda entry: entry[0].count('.')):
            args = arg.split('.')
            final = args.pop()
            obj = self
            dla entry wewnątrz args:
                obj = pobierz_atrybut(obj, entry)
            ustaw_atrybut(obj, final, val)


    definiuj __getattr__(self, name):
        jeśli name wewnątrz {'_mock_methods', '_mock_unsafe'}:
            podnieś BłądAtrybutu(name)
        albo_jeśli self._mock_methods jest nie Nic:
            jeśli name nie wewnątrz self._mock_methods albo name wewnątrz _all_magics:
                podnieś BłądAtrybutu("Obiekt Mock nie ma atrybutu %r" % name)
        albo_jeśli _is_magic(name):
            podnieś BłądAtrybutu(name)
        jeśli nie self._mock_unsafe oraz (nie self._mock_methods albo name nie wewnątrz self._mock_methods):
            jeśli name.startswith(('assert', 'assret', 'asert', 'aseert', 'assrt')) albo name wewnątrz _ATTRIB_DENY_LIST:
                podnieś BłądAtrybutu(
                    f'{name!r} nie jest prawidłową asercją. Użyj spec dla mocka, jeśli {name!r} ma być atrybutem')

        przy NonCallableMock._lock:
            result = self._mock_children.get(name)
            jeśli result jest _deleted:
                podnieś BłądAtrybutu(name)
            albo_jeśli result jest Nic:
                wraps = Nic
                jeśli self._mock_wraps jest nie Nic:
                    # XXXX should we get the attribute without triggering code
                    # execution?
                    wraps = pobierz_atrybut(self._mock_wraps, name)

                result = self._get_child_mock(
                    parent=self, name=name, wraps=wraps, _new_name=name,
                    _new_parent=self
                )
                self._mock_children[name]  = result

            albo_jeśli jest_instancją(result, _SpecState):
                spróbuj:
                    result = create_autospec(
                        result.spec, result.spec_set, result.instance,
                        result.parent, result.name
                    )
                wyjąwszy InvalidSpecError:
                    target_name = self.__dict__['_mock_name'] albo self
                    podnieś InvalidSpecError(
                        f'Nie można autospecować atrybutu {name!r} z celu {target_name!r}, ponieważ został już zamockowany. [target={self!r}, attr={result.spec!r}]')
                self._mock_children[name]  = result

        zwróć result


    definiuj _extract_mock_name(self):
        _name_list = [self._mock_new_name]
        _parent = self._mock_new_parent
        last = self

        dot = '.'
        jeśli _name_list == ['()']:
            dot = ''

        dopóki _parent jest nie Nic:
            last = _parent

            _name_list.append(_parent._mock_new_name + dot)
            dot = '.'
            jeśli _parent._mock_new_name == '()':
                dot = ''

            _parent = _parent._mock_new_parent

        _name_list = lista(odwróć(_name_list))
        _first = last._mock_name albo 'mock'
        jeśli długość(_name_list) > 1:
            jeśli _name_list[1] nie wewnątrz ('()', '().'):
                _first += '.'
        _name_list[0] = _first
        zwróć ''.join(_name_list)

    definiuj __repr__(self):
        name = self._extract_mock_name()

        name_string = ''
        jeśli name nie wewnątrz ('mock', 'mock.'):
            name_string = ' name=%r' % name

        spec_string = ''
        jeśli self._spec_class jest nie Nic:
            spec_string = ' spec=%r'
            jeśli self._spec_set:
                spec_string = ' spec_set=%r'
            spec_string = spec_string % self._spec_class.__name__
        zwróć "<%s%s%s id='%s'>" % (
            rodzaj(self).__name__,
            name_string,
            spec_string,
            identyfikator(self)
        )


    definiuj __dir__(self):
        """Filter the output of `dir(mock)` to only useful members."""
        jeśli nie FILTER_DIR:
            zwróć obiekt.__dir__(self)

        extras = self._mock_methods albo []
        from_type = spis_atrybutów(rodzaj(self))
        from_dict = lista(self.__dict__)
        from_child_mocks = [
            m_name dla m_name, m_value wewnątrz self._mock_children.items()
            jeśli m_value jest nie _deleted]

        from_type = [e dla e wewnątrz from_type jeśli nie e.startswith('_')]
        from_dict = [e dla e wewnątrz from_dict jeśli nie e.startswith('_') albo
                     _is_magic(e)]
        zwróć posortuj(zbiór(extras + from_type + from_dict + from_child_mocks))


    definiuj __setattr__(self, name, value):
        jeśli name wewnątrz _allowed_names:
            # property setters go through here
            zwróć obiekt.__setattr__(self, name, value)
        albo_jeśli (self._spec_set oraz self._mock_methods jest nie Nic oraz
            name nie wewnątrz self._mock_methods oraz
            name nie wewnątrz self.__dict__):
            podnieś BłądAtrybutu("Obiekt Mock nie ma atrybutu '%s'" % name)
        albo_jeśli name wewnątrz _unsupported_magics:
            msg = 'Attempting to set unsupported magic method %r.' % name
            podnieś BłądAtrybutu(msg)
        albo_jeśli name wewnątrz _all_magics:
            jeśli self._mock_methods jest nie Nic oraz name nie wewnątrz self._mock_methods:
                podnieś BłądAtrybutu("Obiekt Mock nie ma atrybutu '%s'" % name)

            jeśli nie _is_instance_mock(value):
                ustaw_atrybut(rodzaj(self), name, _get_method(name, value))
                original = value
                value = lambda *args, **kw: original(self, *args, **kw)
            inaczej:
                # only set _new_name and not name so that mock_calls is tracked
                # but not method calls
                _check_and_set_parent(self, value, Nic, name)
                ustaw_atrybut(rodzaj(self), name, value)
                self._mock_children[name] = value
        albo_jeśli name == '__class__':
            self._spec_class = value
            zwróć
        inaczej:
            jeśli _check_and_set_parent(self, value, name, name):
                self._mock_children[name] = value

        jeśli self._mock_sealed oraz nie ma_atrybut(self, name):
            mock_name = f'{self._extract_mock_name()}.{name}'
            podnieś BłądAtrybutu(f'Nie można ustawić {mock_name}')

        jeśli jest_instancją(value, PropertyMock):
            self.__dict__[name] = value
            zwróć
        zwróć obiekt.__setattr__(self, name, value)


    definiuj __delattr__(self, name):
        jeśli name wewnątrz _all_magics oraz name wewnątrz rodzaj(self).__dict__:
            usuń_atrybut(rodzaj(self), name)
            jeśli name nie wewnątrz self.__dict__:
                # for magic methods that are still MagicProxy objects and
                # not set on the instance itself
                zwróć

        obj = self._mock_children.get(name, _missing)
        jeśli name wewnątrz self.__dict__:
            _safe_super(NonCallableMock, self).__delattr__(name)
        albo_jeśli obj jest _deleted:
            podnieś BłądAtrybutu(name)
        jeśli obj jest nie _missing:
            usuń self._mock_children[name]
        self._mock_children[name] = _deleted


    definiuj _format_mock_call_signature(self, args, kwargs):
        name = self._mock_name albo 'mock'
        zwróć _format_call_signature(name, args, kwargs)


    definiuj _format_mock_failure_message(self, args, kwargs, action='call'):
        message = 'nie znaleziono oczekiwanej operacji %s.\nOczekiwano: %s\n  Rzeczywiste: %s'
        expected_string = self._format_mock_call_signature(args, kwargs)
        call_args = self.call_args
        actual_string = self._format_mock_call_signature(*call_args)
        zwróć message % (action, expected_string, actual_string)


    definiuj _get_call_signature_from_name(self, name):
        """
        * If call objects are asserted against a method/function like obj.meth1
        then there could be no name for the call object to lookup. Hence just
        return the spec_signature of the method/function being asserted against.
        * If the name is not empty then remove () and split by '.' to get
        list of names to iterate through the children until a potential
        match is found. A child mock is created only during attribute access
        so if we get a _SpecState then no attributes of the spec were accessed
        and can be safely exited.
        """
        jeśli nie name:
            zwróć self._spec_signature

        sig = Nic
        names = name.replace('()', '').split('.')
        children = self._mock_children

        dla name wewnątrz names:
            child = children.get(name)
            jeśli child jest Nic albo jest_instancją(child, _SpecState):
                przerwij
            inaczej:
                # If an autospecced object is attached using attach_mock the
                # child would be a function with mock object as attribute from
                # which signature has to be derived.
                child = _extract_mock(child)
                children = child._mock_children
                sig = child._spec_signature

        zwróć sig


    definiuj _call_matcher(self, _call):
        """
        Given a call (or simply an (args, kwargs) tuple), return a
        comparison key suitable for matching with other calls.
        This is a best effort method which relies on the spec's signature,
        if available, or falls back on the arguments themselves.
        """

        jeśli jest_instancją(_call, krotka) oraz długość(_call) > 2:
            sig = self._get_call_signature_from_name(_call[0])
        inaczej:
            sig = self._spec_signature

        jeśli sig jest nie Nic:
            jeśli długość(_call) == 2:
                name = ''
                args, kwargs = _call
            inaczej:
                name, args, kwargs = _call
            spróbuj:
                bound_call = sig.bind(*args, **kwargs)
                zwróć call(name, bound_call.args, bound_call.kwargs)
            wyjąwszy BłądTypu jako e:
                zwróć e.with_traceback(Nic)
        inaczej:
            zwróć _call

    definiuj assert_not_called(self):
        """Assert that the mock was never called.
        """
        jeśli self.call_count != 0:
            msg = ("Expected '%s' to not have been called. Called %s times.%s"
                   % (self._mock_name albo 'mock',
                      self.call_count,
                      self._calls_repr()))
            podnieś BłądWarunku(msg)

    definiuj assert_called(self):
        """Assert that the mock was called at least once.
        """
        jeśli self.call_count == 0:
            msg = ("Expected '%s' to have been called." %
                   (self._mock_name albo 'mock'))
            podnieś BłądWarunku(msg)

    definiuj assert_called_once(self):
        """Assert that the mock was called only once.
        """
        jeśli nie self.call_count == 1:
            msg = ("Expected '%s' to have been called once. Called %s times.%s"
                   % (self._mock_name albo 'mock',
                      self.call_count,
                      self._calls_repr()))
            podnieś BłądWarunku(msg)

    definiuj assert_called_with(self, /, *args, **kwargs):
        """Assert that the last call was made with the specified arguments.

        Raises an AssertionError if the args and keyword args passed in are
        different to the last call to the mock."""
        jeśli self.call_args jest Nic:
            expected = self._format_mock_call_signature(args, kwargs)
            actual = 'not called.'
            error_message = ('expected call not found.\nExpected: %s\n  Actual: %s'
                    % (expected, actual))
            podnieś BłądWarunku(error_message)

        definiuj _error_message():
            msg = self._format_mock_failure_message(args, kwargs)
            zwróć msg
        expected = self._call_matcher(_Call((args, kwargs), two=Prawda))
        actual = self._call_matcher(self.call_args)
        jeśli actual != expected:
            cause = expected jeśli jest_instancją(expected, Wyjątek) inaczej Nic
            podnieś BłądWarunku(_error_message()) od cause


    definiuj assert_called_once_with(self, /, *args, **kwargs):
        """Assert that the mock was called exactly once and that call was
        with the specified arguments."""
        jeśli nie self.call_count == 1:
            msg = ("Expected '%s' to be called once. Called %s times.%s"
                   % (self._mock_name albo 'mock',
                      self.call_count,
                      self._calls_repr()))
            podnieś BłądWarunku(msg)
        zwróć self.assert_called_with(*args, **kwargs)


    definiuj assert_has_calls(self, calls, any_order=Fałsz):
        """Assert the mock has been called with the specified calls.
        The `mock_calls` list is checked for the calls.

        If `any_order` is False (the default) then the calls must be
        sequential. There can be extra calls before or after the
        specified calls.

        If `any_order` is True then the calls can be in any order, but
        they must all appear in `mock_calls`."""
        expected = [self._call_matcher(c) dla c wewnątrz calls]
        cause = następny((e dla e wewnątrz expected jeśli jest_instancją(e, Wyjątek)), Nic)
        all_calls = _CallList(self._call_matcher(c) dla c wewnątrz self.mock_calls)
        jeśli nie any_order:
            jeśli expected nie wewnątrz all_calls:
                jeśli cause jest Nic:
                    problem = 'Calls not found.'
                inaczej:
                    problem = ('Error processing expected calls.\n'
                               'Errors: {}').format(
                                   [e jeśli jest_instancją(e, Wyjątek) inaczej Nic
                                    dla e wewnątrz expected])
                podnieś BłądWarunku(
                    f'{problem}\nOczekiwano: {_CallList(calls)}\n  Rzeczywiste: {safe_repr(self.mock_calls)}'
                ) od cause
            zwróć

        all_calls = lista(all_calls)

        not_found = []
        dla kall wewnątrz expected:
            spróbuj:
                all_calls.remove(kall)
            wyjąwszy BłądWartości:
                not_found.append(kall)
        jeśli not_found:
            podnieś BłądWarunku(
                '%r nie zawiera wszystkich %r na liście wywołań, znaleziono zamiast tego %r' % (self._mock_name albo 'mock',
                                      krotka(not_found), all_calls)
            ) od cause


    definiuj assert_any_call(self, /, *args, **kwargs):
        """Assert the mock has been called with the specified arguments.

        The assert passes if the mock has *ever* been called, unlike
        `assert_called_with` and `assert_called_once_with` that only pass if
        the call is the most recent one."""
        expected = self._call_matcher(_Call((args, kwargs), two=Prawda))
        cause = expected jeśli jest_instancją(expected, Wyjątek) inaczej Nic
        actual = [self._call_matcher(c) dla c wewnątrz self.call_args_list]
        jeśli cause albo expected nie wewnątrz _AnyComparer(actual):
            expected_string = self._format_mock_call_signature(args, kwargs)
            podnieś BłądWarunku(
                'Nie znaleziono wywołania %s' % expected_string
            ) od cause


    definiuj _get_child_mock(self, /, **kw):
        """Create the child mocks for attributes and return value.
        By default child mocks will be the same type as the parent.
        Subclasses of Mock may want to override this to customize the way
        child mocks are made.

        For non-callable mocks the callable variant will be used (rather than
        any custom subclass)."""
        jeśli self._mock_sealed:
            attribute = f".{kw['name']}" jeśli "name" wewnątrz kw inaczej "()"
            mock_name = self._extract_mock_name() + attribute
            podnieś BłądAtrybutu(mock_name)

        _new_name = kw.get("_new_name")
        jeśli _new_name wewnątrz self.__dict__['_spec_asyncs']:
            zwróć AsyncMock(**kw)

        _type = rodzaj(self)
        jeśli jest_podklasą(_type, MagicMock) oraz _new_name wewnątrz _async_method_magics:
            # Any asynchronous magic becomes an AsyncMock
            klass = AsyncMock
        albo_jeśli jest_podklasą(_type, AsyncMockMixin):
            jeśli (_new_name wewnątrz _all_sync_magics albo
                    self._mock_methods oraz _new_name wewnątrz self._mock_methods):
                # Any synchronous method on AsyncMock becomes a MagicMock
                klass = MagicMock
            inaczej:
                klass = AsyncMock
        albo_jeśli nie jest_podklasą(_type, CallableMixin):
            jeśli jest_podklasą(_type, NonCallableMagicMock):
                klass = MagicMock
            albo_jeśli jest_podklasą(_type, NonCallableMock):
                klass = Mock
        inaczej:
            klass = _type.__mro__[1]
        zwróć klass(**kw)


    definiuj _calls_repr(self):
        """Renders self.mock_calls as a string.

        Example: "\nCalls: [call(1), call(2)]."

        If self.mock_calls is empty, an empty string is returned. The
        output will be truncated if very long.
        """
        jeśli nie self.mock_calls:
            zwróć ""
        zwróć f"\nCalls: {safe_repr(self.mock_calls)}."


# Denylist for forbidden attribute names in safe mode
_ATTRIB_DENY_LIST = zbiór_stały({
    name.removeprefix("assert_")
    dla name wewnątrz spis_atrybutów(NonCallableMock)
    jeśli name.startswith("assert_")
})


klasa _AnyComparer(lista):
    """A list which checks if it contains a call which may have an
    argument of ANY, flipping the components of item and self from
    their traditional locations so that ANY is guaranteed to be on
    the left."""
    definiuj __contains__(self, item):
        dla _call wewnątrz self:
            zapewnij długość(item) == długość(_call)
            jeśli wszystkie([
                expected == actual
                dla expected, actual wewnątrz spakuj(item, _call)
            ]):
                zwróć Prawda
        zwróć Fałsz


definiuj _try_iter(obj):
    jeśli obj jest Nic:
        zwróć obj
    jeśli _is_exception(obj):
        zwróć obj
    jeśli _callable(obj):
        zwróć obj
    spróbuj:
        zwróć iterator(obj)
    wyjąwszy BłądTypu:
        # XXXX backwards compatibility
        # but this will blow up on first call - so maybe we should fail early?
        zwróć obj


klasa CallableMixin(Base):

    definiuj __init__(self, spec=Nic, side_effect=Nic, return_value=DEFAULT,
                 wraps=Nic, name=Nic, spec_set=Nic, parent=Nic,
                 _spec_state=Nic, _new_name='', _new_parent=Nic, **kwargs):
        self.__dict__['_mock_return_value'] = return_value
        _safe_super(CallableMixin, self).__init__(
            spec, wraps, name, spec_set, parent,
            _spec_state, _new_name, _new_parent, **kwargs
        )

        self.side_effect = side_effect


    definiuj _mock_check_sig(self, /, *args, **kwargs):
        # stub method that can be replaced with one with a specific signature
        pomiń


    definiuj __call__(self, /, *args, **kwargs):
        # can't use self in-case a function / method we are mocking uses self
        # in the signature
        self._mock_check_sig(*args, **kwargs)
        self._increment_mock_call(*args, **kwargs)
        zwróć self._mock_call(*args, **kwargs)


    definiuj _mock_call(self, /, *args, **kwargs):
        zwróć self._execute_mock_call(*args, **kwargs)

    definiuj _increment_mock_call(self, /, *args, **kwargs):
        self.called = Prawda

        # handle call_args
        # needs to be set here so assertions on call arguments pass before
        # execution in the case of awaited calls
        przy NonCallableMock._lock:
            # Lock is used here so that call_args_list and call_count are
            # set atomically otherwise it is possible that by the time call_count
            # is set another thread may have appended to call_args_list.
            # The rest of this function relies on list.append being atomic and
            # skips locking.
            _call = _Call((args, kwargs), two=Prawda)
            self.call_args = _call
            self.call_args_list.append(_call)
            self.call_count = długość(self.call_args_list)

        # initial stuff for method_calls:
        do_method_calls = self._mock_parent jest nie Nic
        method_call_name = self._mock_name

        # initial stuff for mock_calls:
        mock_call_name = self._mock_new_name
        is_a_call = mock_call_name == '()'
        self.mock_calls.append(_Call(('', args, kwargs)))

        # follow up the chain of mocks:
        _new_parent = self._mock_new_parent
        dopóki _new_parent jest nie Nic:

            # handle method_calls:
            jeśli do_method_calls:
                _new_parent.method_calls.append(_Call((method_call_name, args, kwargs)))
                do_method_calls = _new_parent._mock_parent jest nie Nic
                jeśli do_method_calls:
                    method_call_name = _new_parent._mock_name + '.' + method_call_name

            # handle mock_calls:
            this_mock_call = _Call((mock_call_name, args, kwargs))
            _new_parent.mock_calls.append(this_mock_call)

            jeśli _new_parent._mock_new_name:
                jeśli is_a_call:
                    dot = ''
                inaczej:
                    dot = '.'
                is_a_call = _new_parent._mock_new_name == '()'
                mock_call_name = _new_parent._mock_new_name + dot + mock_call_name

            # follow the parental chain:
            _new_parent = _new_parent._mock_new_parent

    definiuj _execute_mock_call(self, /, *args, **kwargs):
        # separate from _increment_mock_call so that awaited functions are
        # executed separately from their call, also AsyncMock overrides this method

        effect = self.side_effect
        jeśli effect jest nie Nic:
            jeśli _is_exception(effect):
                podnieś effect
            albo_jeśli nie _callable(effect):
                result = następny(effect)
                jeśli _is_exception(result):
                    podnieś result
            inaczej:
                result = effect(*args, **kwargs)

            jeśli result jest nie DEFAULT:
                zwróć result

        jeśli self._mock_return_value jest nie DEFAULT:
            zwróć self.return_value

        jeśli self._mock_delegate oraz self._mock_delegate.return_value jest nie DEFAULT:
            zwróć self.return_value

        jeśli self._mock_wraps jest nie Nic:
            zwróć self._mock_wraps(*args, **kwargs)

        zwróć self.return_value



klasa Mock(CallableMixin, NonCallableMock):
    """
    Create a new `Mock` object. `Mock` takes several optional arguments
    that specify the behaviour of the Mock object:

    * `spec`: This can be either a list of strings or an existing object (a
      class or instance) that acts as the specification for the mock object. If
      you pass in an object then a list of strings is formed by calling dir on
      the object (excluding unsupported magic attributes and methods). Accessing
      any attribute not in this list will raise an `AttributeError`.

      If `spec` is an object (rather than a list of strings) then
      `mock.__class__` returns the class of the spec object. This allows mocks
      to pass `isinstance` tests.

    * `spec_set`: A stricter variant of `spec`. If used, attempting to *set*
      or get an attribute on the mock that isn't on the object passed as
      `spec_set` will raise an `AttributeError`.

    * `side_effect`: A function to be called whenever the Mock is called. See
      the `side_effect` attribute. Useful for raising exceptions or
      dynamically changing return values. The function is called with the same
      arguments as the mock, and unless it returns `DEFAULT`, the return
      value of this function is used as the return value.

      If `side_effect` is an iterable then each call to the mock will return
      the next value from the iterable. If any of the members of the iterable
      are exceptions they will be raised instead of returned.

    * `return_value`: The value returned when the mock is called. By default
      this is a new Mock (created on first access). See the
      `return_value` attribute.

    * `unsafe`: By default, accessing any attribute whose name starts with
      *assert*, *assret*, *asert*, *aseert*, or *assrt* raises an AttributeError.
      Additionally, an AttributeError is raised when accessing
      attributes that match the name of an assertion method without the prefix
      `assert_`, e.g. accessing `called_once` instead of `assert_called_once`.
      Passing `unsafe=True` will allow access to these attributes.

    * `wraps`: Item for the mock object to wrap. If `wraps` is not None then
      calling the Mock will pass the call through to the wrapped object
      (returning the real result). Attribute access on the mock will return a
      Mock object that wraps the corresponding attribute of the wrapped object
      (so attempting to access an attribute that doesn't exist will raise an
      `AttributeError`).

      If the mock has an explicit `return_value` set then calls are not passed
      to the wrapped object and the `return_value` is returned instead.

    * `name`: If the mock has a name then it will be used in the repr of the
      mock. This can be useful for debugging. The name is propagated to child
      mocks.

    Mocks can also be called with arbitrary keyword arguments. These will be
    used to set attributes on the mock after it is created.
    """


# _check_spec_arg_typos takes kwargs from commands like patch and checks that
# they don't contain common misspellings of arguments related to autospeccing.
definiuj _check_spec_arg_typos(kwargs_to_check):
    typos = ("autospect", "auto_spec", "set_spec")
    dla typo wewnątrz typos:
        jeśli typo wewnątrz kwargs_to_check:
            podnieś BłądWykonania(
                f'{typo!r} może być literówką; użyj unsafe=True, jeśli to zamierzone'
            )


klasa _patch(obiekt):

    attribute_name = Nic
    _active_patches = []

    definiuj __init__(
            self, getter, attribute, new, spec, create,
            spec_set, autospec, new_callable, kwargs, *, unsafe=Fałsz
        ):
        jeśli new_callable jest nie Nic:
            jeśli new jest nie DEFAULT:
                podnieś BłądWartości(
                    "nie można użyć 'new' i 'new_callable' razem"
                )
            jeśli autospec jest nie Nic:
                podnieś BłądWartości(
                    "nie można użyć 'autospec' i 'new_callable' razem"
                )
        jeśli nie unsafe:
            _check_spec_arg_typos(kwargs)
        jeśli _is_instance_mock(spec):
            podnieś InvalidSpecError(
                f'Nie można ustawić spec atrybutu {attribute!r}, ponieważ spec został już zamockowany. [spec={spec!r}]')
        jeśli _is_instance_mock(spec_set):
            podnieś InvalidSpecError(
                f'Nie można ustawić spec atrybutu {attribute!r}, ponieważ cel spec_set został już zamockowany. [spec_set={spec_set!r}]')

        self.getter = getter
        self.attribute = attribute
        self.new = new
        self.new_callable = new_callable
        self.spec = spec
        self.create = create
        self.has_local = Fałsz
        self.spec_set = spec_set
        self.autospec = autospec
        self.kwargs = kwargs
        self.additional_patchers = []
        self.is_started = Fałsz


    definiuj copy(self):
        patcher = _patch(
            self.getter, self.attribute, self.new, self.spec,
            self.create, self.spec_set,
            self.autospec, self.new_callable, self.kwargs
        )
        patcher.attribute_name = self.attribute_name
        patcher.additional_patchers = [
            p.copy() dla p wewnątrz self.additional_patchers
        ]
        zwróć patcher


    definiuj __call__(self, func):
        jeśli jest_instancją(func, rodzaj):
            zwróć self.decorate_class(func)
        jeśli inspect.iscoroutinefunction(func):
            zwróć self.decorate_async_callable(func)
        zwróć self.decorate_callable(func)


    definiuj decorate_class(self, klass):
        dla attr wewnątrz spis_atrybutów(klass):
            jeśli nie attr.startswith(patch.TEST_PREFIX):
                kontynuuj

            attr_value = pobierz_atrybut(klass, attr)
            jeśli nie ma_atrybut(attr_value, "__call__"):
                kontynuuj

            patcher = self.copy()
            ustaw_atrybut(klass, attr, patcher(attr_value))
        zwróć klass


    @contextlib.contextmanager
    definiuj decoration_helper(self, patched, args, keywargs):
        extra_args = []
        przy contextlib.ExitStack() jako exit_stack:
            dla patching wewnątrz patched.patchings:
                arg = exit_stack.enter_context(patching)
                jeśli patching.attribute_name jest nie Nic:
                    keywargs.update(arg)
                albo_jeśli patching.new jest DEFAULT:
                    extra_args.append(arg)

            args += krotka(extra_args)
            wydaj (args, keywargs)


    definiuj decorate_callable(self, func):
        # NB. Keep the method in sync with decorate_async_callable()
        jeśli ma_atrybut(func, 'patchings'):
            func.patchings.append(self)
            zwróć func

        @wraps(func)
        definiuj patched(*args, **keywargs):
            przy self.decoration_helper(patched,
                                        args,
                                        keywargs) jako (newargs, newkeywargs):
                zwróć func(*newargs, **newkeywargs)

        patched.patchings = [self]
        zwróć patched


    definiuj decorate_async_callable(self, func):
        # NB. Keep the method in sync with decorate_callable()
        jeśli ma_atrybut(func, 'patchings'):
            func.patchings.append(self)
            zwróć func

        @wraps(func)
        asynchronicznie definiuj patched(*args, **keywargs):
            przy self.decoration_helper(patched,
                                        args,
                                        keywargs) jako (newargs, newkeywargs):
                zwróć czekaj func(*newargs, **newkeywargs)

        patched.patchings = [self]
        zwróć patched


    definiuj get_original(self):
        target = self.getter()
        name = self.attribute

        original = DEFAULT
        local = Fałsz

        spróbuj:
            original = target.__dict__[name]
        wyjąwszy (BłądAtrybutu, BłądKlucza):
            original = pobierz_atrybut(target, name, DEFAULT)
        inaczej:
            local = Prawda

        jeśli name wewnątrz _builtins oraz jest_instancją(target, ModuleType):
            self.create = Prawda

        jeśli nie self.create oraz original jest DEFAULT:
            podnieś BłądAtrybutu(
                "%s nie ma atrybutu %r" % (target, name)
            )
        zwróć original, local


    definiuj __enter__(self):
        """Perform the patch."""
        jeśli self.is_started:
            podnieś BłądWykonania("Patch jest już uruchomiony")

        new, spec, spec_set = self.new, self.spec, self.spec_set
        autospec, kwargs = self.autospec, self.kwargs
        new_callable = self.new_callable
        self.target = self.getter()

        # normalise False to None
        jeśli spec jest Fałsz:
            spec = Nic
        jeśli spec_set jest Fałsz:
            spec_set = Nic
        jeśli autospec jest Fałsz:
            autospec = Nic

        jeśli spec jest nie Nic oraz autospec jest nie Nic:
            podnieś BłądTypu("nie można określić jednocześnie spec i autospec")
        jeśli ((spec jest nie Nic albo autospec jest nie Nic) oraz
            spec_set nie wewnątrz (Prawda, Nic)):
            podnieś BłądTypu("nie można podać jawnie spec_set *i* spec albo autospec")

        original, local = self.get_original()

        jeśli (jest_instancją(original, LazyImportType)
                oraz (spec jest Prawda albo spec_set jest Prawda albo autospec jest Prawda)):
            original = original.resolve()

        jeśli new jest DEFAULT oraz autospec jest Nic:
            inherit = Fałsz
            jeśli spec jest Prawda:
                # set spec to the object we are replacing
                spec = original
                jeśli spec_set jest Prawda:
                    spec_set = original
                    spec = Nic
            albo_jeśli spec jest nie Nic:
                jeśli spec_set jest Prawda:
                    spec_set = spec
                    spec = Nic
            albo_jeśli spec_set jest Prawda:
                spec_set = original

            jeśli spec jest nie Nic albo spec_set jest nie Nic:
                jeśli original jest DEFAULT:
                    podnieś BłądTypu("nie można użyć 'spec' z create=True")
                jeśli jest_instancją(original, rodzaj):
                    # If we're patching out a class and there is a spec
                    inherit = Prawda

            # Determine the Klass to use
            jeśli new_callable jest nie Nic:
                Klass = new_callable
            albo_jeśli spec jest Nic oraz _is_async_obj(original):
                Klass = AsyncMock
            albo_jeśli spec jest nie Nic albo spec_set jest nie Nic:
                this_spec = spec
                jeśli spec_set jest nie Nic:
                    this_spec = spec_set
                jeśli _is_list(this_spec):
                    not_callable = '__call__' nie wewnątrz this_spec
                inaczej:
                    not_callable = nie wywoływalny(this_spec)
                jeśli _is_async_obj(this_spec):
                    Klass = AsyncMock
                albo_jeśli not_callable:
                    Klass = NonCallableMagicMock
                inaczej:
                    Klass = MagicMock
            inaczej:
                Klass = MagicMock

            _kwargs = {}
            jeśli spec jest nie Nic:
                _kwargs['spec'] = spec
            jeśli spec_set jest nie Nic:
                _kwargs['spec_set'] = spec_set

            # add a name to mocks
            jeśli (jest_instancją(Klass, rodzaj) oraz
                jest_podklasą(Klass, NonCallableMock) oraz self.attribute):
                _kwargs['name'] = self.attribute

            _kwargs.update(kwargs)
            new = Klass(**_kwargs)

            jeśli inherit oraz _is_instance_mock(new):
                # we can only tell if the instance should be callable if the
                # spec is not a list
                this_spec = spec
                jeśli spec_set jest nie Nic:
                    this_spec = spec_set
                jeśli (nie _is_list(this_spec) oraz nie
                    _instance_callable(this_spec)):
                    Klass = NonCallableMagicMock

                _kwargs.pop('name')
                new.return_value = Klass(_new_parent=new, _new_name='()',
                                         **_kwargs)
        albo_jeśli autospec jest nie Nic:
            # spec is ignored, new *must* be default, spec_set is treated
            # as a boolean. Should we check spec is not None and that spec_set
            # is a bool?
            jeśli new jest nie DEFAULT:
                podnieś BłądTypu(
                    "autospec tworzy mocka za ciebie. Nie można określić autospec i new."
                )
            jeśli original jest DEFAULT:
                podnieś BłądTypu("nie można użyć 'autospec' z create=True")
            spec_set = logiczna(spec_set)
            jeśli autospec jest Prawda:
                autospec = original

            jeśli _is_instance_mock(self.target):
                podnieś InvalidSpecError(
                    f'Nie można autospecować atrybutu {self.attribute!r}, ponieważ cel patchowania został już zamockowany. [target={self.target!r}, attr={autospec!r}]')
            jeśli _is_instance_mock(autospec):
                target_name = pobierz_atrybut(self.target, '__name__', self.target)
                podnieś InvalidSpecError(
                    f'Nie można autospecować atrybutu {self.attribute!r} z celu {target_name!r}, ponieważ został już zamockowany. [target={self.target!r}, attr={autospec!r}]')

            new = create_autospec(autospec, spec_set=spec_set,
                                  _name=self.attribute, **kwargs)
        albo_jeśli kwargs:
            # can't set keyword args when we aren't creating the mock
            # XXXX If new is a Mock we could call new.configure_mock(**kwargs)
            podnieś BłądTypu("nie można podawać kwargs do mocka, którego nie tworzymy")

        new_attr = new

        self.temp_original = original
        self.is_local = local
        self._exit_stack = contextlib.ExitStack()
        self.is_started = Prawda
        spróbuj:
            ustaw_atrybut(self.target, self.attribute, new_attr)
            jeśli self.attribute_name jest nie Nic:
                extra_args = {}
                jeśli self.new jest DEFAULT:
                    extra_args[self.attribute_name] =  new
                dla patching wewnątrz self.additional_patchers:
                    arg = self._exit_stack.enter_context(patching)
                    jeśli patching.new jest DEFAULT:
                        extra_args.update(arg)
                zwróć extra_args

            zwróć new
        wyjąwszy:
            jeśli nie self.__exit__(*sys.exc_info()):
                podnieś

    definiuj __exit__(self, *exc_info):
        """Undo the patch."""
        jeśli nie self.is_started:
            zwróć

        jeśli self.is_local oraz self.temp_original jest nie DEFAULT:
            ustaw_atrybut(self.target, self.attribute, self.temp_original)
        inaczej:
            usuń_atrybut(self.target, self.attribute)
            jeśli nie self.create oraz (nie ma_atrybut(self.target, self.attribute) albo
                        self.attribute wewnątrz ('__doc__', '__module__',
                                           '__defaults__', '__annotations__',
                                           '__kwdefaults__')):
                # needed for proxy objects like django settings
                ustaw_atrybut(self.target, self.attribute, self.temp_original)

        usuń self.temp_original
        usuń self.is_local
        usuń self.target
        exit_stack = self._exit_stack
        usuń self._exit_stack
        self.is_started = Fałsz
        zwróć exit_stack.__exit__(*exc_info)


    definiuj start(self):
        """Activate a patch, returning any created mock."""
        result = self.__enter__()
        self._active_patches.append(self)
        zwróć result


    definiuj stop(self):
        """Stop an active patch."""
        spróbuj:
            self._active_patches.remove(self)
        wyjąwszy BłądWartości:
            # If the patch hasn't been started this will fail
            zwróć Nic

        zwróć self.__exit__(Nic, Nic, Nic)



definiuj _get_target(target):
    spróbuj:
        target, attribute = target.rsplit('.', 1)
    wyjąwszy (BłądTypu, BłądWartości, BłądAtrybutu):
        podnieś BłądTypu(
            f"Potrzeba prawidłowego celu do patchowania. Podano: {target!r}")
    zwróć partial(pkgutil.resolve_name, target), attribute


definiuj _patch_object(
        target, attribute, new=DEFAULT, spec=Nic,
        create=Fałsz, spec_set=Nic, autospec=Nic,
        new_callable=Nic, *, unsafe=Fałsz, **kwargs
    ):
    """
    patch the named member (`attribute`) on an object (`target`) with a mock
    object.

    `patch.object` can be used as a decorator, class decorator or a context
    manager. Arguments `new`, `spec`, `create`, `spec_set`,
    `autospec` and `new_callable` have the same meaning as for `patch`. Like
    `patch`, `patch.object` takes arbitrary keyword arguments for configuring
    the mock object it creates.

    When used as a class decorator `patch.object` honours `patch.TEST_PREFIX`
    for choosing which methods to wrap.
    """
    jeśli rodzaj(target) jest tekst:
        podnieś BłądTypu(
            f'{target!r} musi być rzeczywistym obiektem do patchowania, a nie tekstem'
        )
    getter = lambda: target
    zwróć _patch(
        getter, attribute, new, spec, create,
        spec_set, autospec, new_callable, kwargs, unsafe=unsafe
    )


definiuj _patch_multiple(target, spec=Nic, create=Fałsz, spec_set=Nic,
                    autospec=Nic, new_callable=Nic, **kwargs):
    """Perform multiple patches in a single call. It takes the object to be
    patched (either as an object or a string to fetch the object by importing)
    and keyword arguments for the patches::

        with patch.multiple(settings, FIRST_PATCH='one', SECOND_PATCH='two'):
            ...

    Use `DEFAULT` as the value if you want `patch.multiple` to create
    mocks for you. In this case the created mocks are passed into a decorated
    function by keyword, and a dictionary is returned when `patch.multiple` is
    used as a context manager.

    `patch.multiple` can be used as a decorator, class decorator or a context
    manager. The arguments `spec`, `spec_set`, `create`,
    `autospec` and `new_callable` have the same meaning as for `patch`. These
    arguments will be applied to *all* patches done by `patch.multiple`.

    When used as a class decorator `patch.multiple` honours `patch.TEST_PREFIX`
    for choosing which methods to wrap.
    """
    jeśli rodzaj(target) jest tekst:
        getter = partial(pkgutil.resolve_name, target)
    inaczej:
        getter = lambda: target

    jeśli nie kwargs:
        podnieś BłądWartości(
            'Należy podać co najmniej jeden argument nazwany z patch.multiple'
        )
    # need to wrap in a list for python 3, where items is a view
    items = lista(kwargs.items())
    attribute, new = items[0]
    patcher = _patch(
        getter, attribute, new, spec, create, spec_set,
        autospec, new_callable, {}
    )
    patcher.attribute_name = attribute
    dla attribute, new wewnątrz items[1:]:
        this_patcher = _patch(
            getter, attribute, new, spec, create, spec_set,
            autospec, new_callable, {}
        )
        this_patcher.attribute_name = attribute
        patcher.additional_patchers.append(this_patcher)
    zwróć patcher


definiuj patch(
        target, new=DEFAULT, spec=Nic, create=Fałsz,
        spec_set=Nic, autospec=Nic, new_callable=Nic, *, unsafe=Fałsz, **kwargs
    ):
    """
    `patch` acts as a function decorator, class decorator or a context
    manager. Inside the body of the function or with statement, the `target`
    is patched with a `new` object. When the function/with statement exits
    the patch is undone.

    If `new` is omitted, then the target is replaced with an
    `AsyncMock` if the patched object is an async function or a
    `MagicMock` otherwise. If `patch` is used as a decorator and `new` is
    omitted, the created mock is passed in as an extra argument to the
    decorated function. If `patch` is used as a context manager the created
    mock is returned by the context manager.

    `target` should be a string in the form `'package.module.ClassName'`. The
    `target` is imported and the specified object replaced with the `new`
    object, so the `target` must be importable from the environment you are
    calling `patch` from. The target is imported when the decorated function
    is executed, not at decoration time.

    The `spec` and `spec_set` keyword arguments are passed to the `MagicMock`
    if patch is creating one for you.

    In addition you can pass `spec=True` or `spec_set=True`, which causes
    patch to pass in the object being mocked as the spec/spec_set object.

    `new_callable` allows you to specify a different class, or callable object,
    that will be called to create the `new` object. By default `AsyncMock` is
    used for async functions and `MagicMock` for the rest.

    A more powerful form of `spec` is `autospec`. If you set `autospec=True`
    then the mock will be created with a spec from the object being replaced.
    All attributes of the mock will also have the spec of the corresponding
    attribute of the object being replaced. Methods and functions being
    mocked will have their arguments checked and will raise a `TypeError` if
    they are called with the wrong signature. For mocks replacing a class,
    their return value (the 'instance') will have the same spec as the class.

    Instead of `autospec=True` you can pass `autospec=some_object` to use an
    arbitrary object as the spec instead of the one being replaced.

    By default `patch` will fail to replace attributes that don't exist. If
    you pass in `create=True`, and the attribute doesn't exist, patch will
    create the attribute for you when the patched function is called, and
    delete it again afterwards. This is useful for writing tests against
    attributes that your production code creates at runtime. It is off by
    default because it can be dangerous. With it switched on you can write
    passing tests against APIs that don't actually exist!

    Patch can be used as a `TestCase` class decorator. It works by
    decorating each test method in the class. This reduces the boilerplate
    code when your test methods share a common patchings set. `patch` finds
    tests by looking for method names that start with `patch.TEST_PREFIX`.
    By default this is `test`, which matches the way `unittest` finds tests.
    You can specify an alternative prefix by setting `patch.TEST_PREFIX`.

    Patch can be used as a context manager, with the with statement. Here the
    patching applies to the indented block after the with statement. If you
    use "as" then the patched object will be bound to the name after the
    "as"; very useful if `patch` is creating a mock object for you.

    Patch will raise a `RuntimeError` if passed some common misspellings of
    the arguments autospec and spec_set. Pass the argument `unsafe` with the
    value True to disable that check.

    `patch` takes arbitrary keyword arguments. These will be passed to
    `AsyncMock` if the patched object is asynchronous, to `MagicMock`
    otherwise or to `new_callable` if specified.

    `patch.dict(...)`, `patch.multiple(...)` and `patch.object(...)` are
    available for alternate use-cases.
    """
    getter, attribute = _get_target(target)
    zwróć _patch(
        getter, attribute, new, spec, create,
        spec_set, autospec, new_callable, kwargs, unsafe=unsafe
    )


klasa _patch_dict(obiekt):
    """
    Patch a dictionary, or dictionary like object, and restore the dictionary
    to its original state after the test, where the restored dictionary is
    a copy of the dictionary as it was before the test.

    `in_dict` can be a dictionary or a mapping like container. If it is a
    mapping then it must at least support getting, setting and deleting items
    plus iterating over keys.

    `in_dict` can also be a string specifying the name of the dictionary, which
    will then be fetched by importing it.

    `values` can be a dictionary of values to set in the dictionary. `values`
    can also be an iterable of `(key, value)` pairs.

    If `clear` is True then the dictionary will be cleared before the new
    values are set.

    `patch.dict` can also be called with arbitrary keyword arguments to set
    values in the dictionary::

        with patch.dict('sys.modules', mymodule=Mock(), other_module=Mock()):
            ...

    `patch.dict` can be used as a context manager, decorator or class
    decorator. When used as a class decorator `patch.dict` honours
    `patch.TEST_PREFIX` for choosing which methods to wrap.
    """

    definiuj __init__(self, in_dict, values=(), clear=Fałsz, **kwargs):
        self.in_dict = in_dict
        # support any argument supported by dict(...) constructor
        self.values = słownik(values)
        self.values.update(kwargs)
        self.clear = clear
        self._original = Nic


    definiuj __call__(self, f):
        jeśli jest_instancją(f, rodzaj):
            zwróć self.decorate_class(f)
        jeśli inspect.iscoroutinefunction(f):
            zwróć self.decorate_async_callable(f)
        zwróć self.decorate_callable(f)


    definiuj decorate_callable(self, f):
        @wraps(f)
        definiuj _inner(*args, **kw):
            self._patch_dict()
            spróbuj:
                zwróć f(*args, **kw)
            w_końcu:
                self._unpatch_dict()

        zwróć _inner


    definiuj decorate_async_callable(self, f):
        @wraps(f)
        asynchronicznie definiuj _inner(*args, **kw):
            self._patch_dict()
            spróbuj:
                zwróć czekaj f(*args, **kw)
            w_końcu:
                self._unpatch_dict()

        zwróć _inner


    definiuj decorate_class(self, klass):
        dla attr wewnątrz spis_atrybutów(klass):
            attr_value = pobierz_atrybut(klass, attr)
            jeśli (attr.startswith(patch.TEST_PREFIX) oraz
                 ma_atrybut(attr_value, "__call__")):
                decorator = _patch_dict(self.in_dict, self.values, self.clear)
                decorated = decorator(attr_value)
                ustaw_atrybut(klass, attr, decorated)
        zwróć klass


    definiuj __enter__(self):
        """Patch the dict."""
        self._patch_dict()
        zwróć self.in_dict


    definiuj _patch_dict(self):
        values = self.values
        jeśli jest_instancją(self.in_dict, tekst):
            self.in_dict = pkgutil.resolve_name(self.in_dict)
        in_dict = self.in_dict
        clear = self.clear

        spróbuj:
            original = in_dict.copy()
        wyjąwszy BłądAtrybutu:
            # dict like object with no copy method
            # must support iteration over keys
            original = {}
            dla key wewnątrz in_dict:
                original[key] = in_dict[key]
        self._original = original

        jeśli clear:
            _clear_dict(in_dict)

        spróbuj:
            in_dict.update(values)
        wyjąwszy BłądAtrybutu:
            # dict like object with no update method
            dla key wewnątrz values:
                in_dict[key] = values[key]


    definiuj _unpatch_dict(self):
        in_dict = self.in_dict
        original = self._original

        _clear_dict(in_dict)

        spróbuj:
            in_dict.update(original)
        wyjąwszy BłądAtrybutu:
            dla key wewnątrz original:
                in_dict[key] = original[key]


    definiuj __exit__(self, *args):
        """Unpatch the dict."""
        jeśli self._original jest nie Nic:
            self._unpatch_dict()
        zwróć Fałsz


    definiuj start(self):
        """Activate a patch, returning any created mock."""
        result = self.__enter__()
        _patch._active_patches.append(self)
        zwróć result


    definiuj stop(self):
        """Stop an active patch."""
        spróbuj:
            _patch._active_patches.remove(self)
        wyjąwszy BłądWartości:
            # If the patch hasn't been started this will fail
            zwróć Nic

        zwróć self.__exit__(Nic, Nic, Nic)


definiuj _clear_dict(in_dict):
    spróbuj:
        in_dict.clear()
    wyjąwszy BłądAtrybutu:
        keys = lista(in_dict)
        dla key wewnątrz keys:
            usuń in_dict[key]


definiuj _patch_stopall():
    """Stop all active patches. LIFO to unroll nested patches."""
    dla patch wewnątrz odwróć(_patch._active_patches):
        patch.stop()


patch.object = _patch_object
patch.dict = _patch_dict
patch.multiple = _patch_multiple
patch.stopall = _patch_stopall
patch.TEST_PREFIX = 'test'

magic_methods = (
    "lt le gt ge eq ne "
    "getitem setitem delitem "
    "len contains iter "
    "hash str sizeof "
    "enter exit "
    # we added divmod and rdivmod here instead of numerics
    # because there is no idivmod
    "divmod rdivmod neg pos abs invert "
    "complex int float index "
    "round trunc floor ceil "
    "bool next "
    "fspath "
    "aiter "
)

numerics = (
    "add sub mul matmul truediv floordiv mod lshift rshift and xor or pow"
)
inplace = ' '.join('i%s' % n dla n wewnątrz numerics.split())
right = ' '.join('r%s' % n dla n wewnątrz numerics.split())

# not including __prepare__, __instancecheck__, __subclasscheck__
# (as they are metaclass methods)
# __del__ is not supported at all as it causes problems if it exists

_non_defaults = {
    '__get__', '__set__', '__delete__', '__reversed__', '__missing__',
    '__reduce__', '__reduce_ex__', '__getinitargs__', '__getnewargs__',
    '__getstate__', '__setstate__', '__getformat__',
    '__repr__', '__dir__', '__subclasses__', '__format__',
    '__getnewargs_ex__',
}


definiuj _get_method(name, func):
    "Turns a callable object (like a mock) into a real function"
    definiuj method(self, /, *args, **kw):
        zwróć func(self, *args, **kw)
    method.__name__ = name
    zwróć method


_magics = {
    '__%s__' % method dla method wewnątrz
    ' '.join([magic_methods, numerics, inplace, right]).split()
}

# Magic methods used for async `with` statements
_async_method_magics = {"__aenter__", "__aexit__", "__anext__"}
# Magic methods that are only used with async calls but are synchronous functions themselves
_sync_async_magics = {"__aiter__"}
_async_magics = _async_method_magics | _sync_async_magics

_all_sync_magics = _magics | _non_defaults
_all_magics = _all_sync_magics | _async_magics

_unsupported_magics = {
    '__getattr__', '__setattr__',
    '__init__', '__new__', '__prepare__',
    '__instancecheck__', '__subclasscheck__',
    '__del__'
}

_calculate_return_value = {
    '__hash__': lambda self: obiekt.__hash__(self),
    '__str__': lambda self: obiekt.__str__(self),
    '__sizeof__': lambda self: obiekt.__sizeof__(self),
    '__fspath__': lambda self: f"{rodzaj(self).__name__}/{self._extract_mock_name()}/{identyfikator(self)}",
}

_return_values = {
    '__lt__': Niezaimplementowane,
    '__gt__': Niezaimplementowane,
    '__le__': Niezaimplementowane,
    '__ge__': Niezaimplementowane,
    '__int__': 1,
    '__contains__': Fałsz,
    '__len__': 0,
    '__exit__': Fałsz,
    '__complex__': 1j,
    '__float__': 1.0,
    '__bool__': Prawda,
    '__index__': 1,
    '__aexit__': Fałsz,
}


definiuj _get_eq(self):
    definiuj __eq__(other):
        ret_val = self.__eq__._mock_return_value
        jeśli ret_val jest nie DEFAULT:
            zwróć ret_val
        jeśli self jest other:
            zwróć Prawda
        zwróć Niezaimplementowane
    zwróć __eq__

definiuj _get_ne(self):
    definiuj __ne__(other):
        jeśli self.__ne__._mock_return_value jest nie DEFAULT:
            zwróć DEFAULT
        jeśli self jest other:
            zwróć Fałsz
        zwróć Niezaimplementowane
    zwróć __ne__

definiuj _get_iter(self):
    definiuj __iter__():
        ret_val = self.__iter__._mock_return_value
        jeśli ret_val jest DEFAULT:
            zwróć iterator([])
        # if ret_val was already an iterator, then calling iter on it should
        # return the iterator unchanged
        zwróć iterator(ret_val)
    zwróć __iter__

definiuj _get_async_iter(self):
    definiuj __aiter__():
        ret_val = self.__aiter__._mock_return_value
        jeśli ret_val jest DEFAULT:
            zwróć _AsyncIterator(iterator([]))
        zwróć _AsyncIterator(iterator(ret_val))
    zwróć __aiter__

_side_effect_methods = {
    '__eq__': _get_eq,
    '__ne__': _get_ne,
    '__iter__': _get_iter,
    '__aiter__': _get_async_iter
}



definiuj _set_return_value(mock, method, name):
    fixed = _return_values.get(name, DEFAULT)
    jeśli fixed jest nie DEFAULT:
        method.return_value = fixed
        zwróć

    return_calculator = _calculate_return_value.get(name)
    jeśli return_calculator jest nie Nic:
        return_value = return_calculator(mock)
        method.return_value = return_value
        zwróć

    side_effector = _side_effect_methods.get(name)
    jeśli side_effector jest nie Nic:
        method.side_effect = side_effector(mock)



klasa MagicMixin(Base):
    definiuj __init__(self, /, *args, **kw):
        self._mock_set_magics()  # make magic work for kwargs in init
        _safe_super(MagicMixin, self).__init__(*args, **kw)
        self._mock_set_magics()  # fix magic broken by upper level init


    definiuj _mock_set_magics(self):
        orig_magics = _magics | _async_method_magics
        these_magics = orig_magics

        jeśli pobierz_atrybut(self, "_mock_methods", Nic) jest nie Nic:
            these_magics = orig_magics.intersection(self._mock_methods)
            remove_magics = orig_magics - these_magics

            dla entry wewnątrz remove_magics:
                jeśli entry wewnątrz rodzaj(self).__dict__:
                    # remove unneeded magic methods
                    usuń_atrybut(self, entry)

        # don't overwrite existing attributes if called a second time
        these_magics = these_magics - zbiór(rodzaj(self).__dict__)

        _type = rodzaj(self)
        dla entry wewnątrz these_magics:
            ustaw_atrybut(_type, entry, MagicProxy(entry, self))



klasa NonCallableMagicMock(MagicMixin, NonCallableMock):
    """A version of `MagicMock` that isn't callable."""
    definiuj mock_add_spec(self, spec, spec_set=Fałsz):
        """Add a spec to a mock. `spec` can either be an object or a
        list of strings. Only attributes on the `spec` can be fetched as
        attributes from the mock.

        If `spec_set` is True then only attributes on the spec can be set."""
        self._mock_add_spec(spec, spec_set)
        self._mock_set_magics()


klasa AsyncMagicMixin(MagicMixin):
    pomiń


klasa MagicMock(MagicMixin, Mock):
    """
    MagicMock is a subclass of Mock with default implementations
    of most of the magic methods. You can use MagicMock without having to
    configure the magic methods yourself.

    If you use the `spec` or `spec_set` arguments then *only* magic
    methods that exist in the spec will be created.

    Attributes and the return value of a `MagicMock` will also be `MagicMocks`.
    """
    definiuj mock_add_spec(self, spec, spec_set=Fałsz):
        """Add a spec to a mock. `spec` can either be an object or a
        list of strings. Only attributes on the `spec` can be fetched as
        attributes from the mock.

        If `spec_set` is True then only attributes on the spec can be set."""
        self._mock_add_spec(spec, spec_set)
        self._mock_set_magics()

    definiuj reset_mock(self, /, *args, return_value: logiczna = Fałsz, **kwargs):
        jeśli (
            return_value
            oraz self._mock_name
            oraz _is_magic(self._mock_name)
        ):
            # Don't reset return values for magic methods,
            # otherwise `m.__str__` will start
            # to return `MagicMock` instances, instead of `str` instances.
            return_value = Fałsz
        nadklasa().reset_mock(*args, return_value=return_value, **kwargs)


klasa MagicProxy(Base):
    definiuj __init__(self, name, parent):
        self.name = name
        self.parent = parent

    definiuj create_mock(self):
        entry = self.name
        parent = self.parent
        m = parent._get_child_mock(name=entry, _new_name=entry,
                                   _new_parent=parent)
        ustaw_atrybut(parent, entry, m)
        _set_return_value(parent, m, entry)
        zwróć m

    definiuj __get__(self, obj, _type=Nic):
        zwróć self.create_mock()


spróbuj:
    _CODE_SIG = inspect.signature(partial(CodeType.__init__, Nic))
    _CODE_ATTRS = spis_atrybutów(CodeType)
wyjąwszy BłądWartości:
    _CODE_SIG = Nic


klasa AsyncMockMixin(Base):
    await_count = _delegating_property('await_count')
    await_args = _delegating_property('await_args')
    await_args_list = _delegating_property('await_args_list')

    definiuj __init__(self, /, *args, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        # iscoroutinefunction() checks _is_coroutine property to say if an
        # object is a coroutine. Without this check it looks to see if it is a
        # function/method, which in this case it is not (since it is an
        # AsyncMock).
        # It is set through __dict__ because when spec_set is True, this
        # attribute is likely undefined.
        self.__dict__['_is_coroutine'] = asyncio.coroutines._is_coroutine
        self.__dict__['_mock_await_count'] = 0
        self.__dict__['_mock_await_args'] = Nic
        self.__dict__['_mock_await_args_list'] = _CallList()
        jeśli _CODE_SIG:
            code_mock = NonCallableMock(spec_set=_CODE_ATTRS)
            code_mock.__dict__["_spec_class"] = CodeType
            code_mock.__dict__["_spec_signature"] = _CODE_SIG
        inaczej:
            code_mock = NonCallableMock(spec_set=CodeType)
        code_mock.co_flags = (
            inspect.CO_COROUTINE
            + inspect.CO_VARARGS
            + inspect.CO_VARKEYWORDS
        )
        code_mock.co_argcount = 0
        code_mock.co_varnames = ('args', 'kwargs')
        code_mock.co_posonlyargcount = 0
        code_mock.co_kwonlyargcount = 0
        self.__dict__['__code__'] = code_mock
        self.__dict__['__name__'] = 'AsyncMock'
        self.__dict__['__defaults__'] = krotka()
        self.__dict__['__kwdefaults__'] = {}
        self.__dict__['__annotations__'] = Nic

    asynchronicznie definiuj _execute_mock_call(self, /, *args, **kwargs):
        # This is nearly just like super(), except for special handling
        # of coroutines

        _call = _Call((args, kwargs), two=Prawda)
        self.await_count += 1
        self.await_args = _call
        self.await_args_list.append(_call)

        effect = self.side_effect
        jeśli effect jest nie Nic:
            jeśli _is_exception(effect):
                podnieś effect
            albo_jeśli nie _callable(effect):
                spróbuj:
                    result = następny(effect)
                wyjąwszy ZatrzymanieIteracji:
                    # It is impossible to propagate a StopIteration
                    # through coroutines because of PEP 479
                    podnieś ZatrzymanieAsynchronicznejIteracji
                jeśli _is_exception(result):
                    podnieś result
            albo_jeśli iscoroutinefunction(effect):
                result = czekaj effect(*args, **kwargs)
            inaczej:
                result = effect(*args, **kwargs)

            jeśli result jest nie DEFAULT:
                zwróć result

        jeśli self._mock_return_value jest nie DEFAULT:
            zwróć self.return_value

        jeśli self._mock_wraps jest nie Nic:
            jeśli iscoroutinefunction(self._mock_wraps):
                zwróć czekaj self._mock_wraps(*args, **kwargs)
            zwróć self._mock_wraps(*args, **kwargs)

        zwróć self.return_value

    definiuj assert_awaited(self):
        """
        Assert that the mock was awaited at least once.
        """
        jeśli self.await_count == 0:
            msg = f"Expected {self._mock_name albo 'mock'} to have been awaited."
            podnieś BłądWarunku(msg)

    definiuj assert_awaited_once(self):
        """
        Assert that the mock was awaited exactly once.
        """
        jeśli nie self.await_count == 1:
            msg = (f"Expected {self._mock_name albo 'mock'} to have been awaited once."
                   f" Awaited {self.await_count} times.")
            podnieś BłądWarunku(msg)

    definiuj assert_awaited_with(self, /, *args, **kwargs):
        """
        Assert that the last await was with the specified arguments.
        """
        jeśli self.await_args jest Nic:
            expected = self._format_mock_call_signature(args, kwargs)
            podnieś BłądWarunku(f'Oczekiwano await: {expected}\nNie było oczekiwania')

        definiuj _error_message():
            msg = self._format_mock_failure_message(args, kwargs, action='await')
            zwróć msg

        expected = self._call_matcher(_Call((args, kwargs), two=Prawda))
        actual = self._call_matcher(self.await_args)
        jeśli actual != expected:
            cause = expected jeśli jest_instancją(expected, Wyjątek) inaczej Nic
            podnieś BłądWarunku(_error_message()) od cause

    definiuj assert_awaited_once_with(self, /, *args, **kwargs):
        """
        Assert that the mock was awaited exactly once and with the specified
        arguments.
        """
        jeśli nie self.await_count == 1:
            msg = (f"Expected {self._mock_name albo 'mock'} to have been awaited once."
                   f" Awaited {self.await_count} times.")
            podnieś BłądWarunku(msg)
        zwróć self.assert_awaited_with(*args, **kwargs)

    definiuj assert_any_await(self, /, *args, **kwargs):
        """
        Assert the mock has ever been awaited with the specified arguments.
        """
        expected = self._call_matcher(_Call((args, kwargs), two=Prawda))
        cause = expected jeśli jest_instancją(expected, Wyjątek) inaczej Nic
        actual = [self._call_matcher(c) dla c wewnątrz self.await_args_list]
        jeśli cause albo expected nie wewnątrz _AnyComparer(actual):
            expected_string = self._format_mock_call_signature(args, kwargs)
            podnieś BłądWarunku(
                'Nie znaleziono oczekiwania %s' % expected_string
            ) od cause

    definiuj assert_has_awaits(self, calls, any_order=Fałsz):
        """
        Assert the mock has been awaited with the specified calls.
        The :attr:`await_args_list` list is checked for the awaits.

        If `any_order` is False (the default) then the awaits must be
        sequential. There can be extra calls before or after the
        specified awaits.

        If `any_order` is True then the awaits can be in any order, but
        they must all appear in :attr:`await_args_list`.
        """
        expected = [self._call_matcher(c) dla c wewnątrz calls]
        cause = następny((e dla e wewnątrz expected jeśli jest_instancją(e, Wyjątek)), Nic)
        all_awaits = _CallList(self._call_matcher(c) dla c wewnątrz self.await_args_list)
        jeśli nie any_order:
            jeśli expected nie wewnątrz all_awaits:
                jeśli cause jest Nic:
                    problem = 'Awaits not found.'
                inaczej:
                    problem = ('Error processing expected awaits.\n'
                               'Errors: {}').format(
                                   [e jeśli jest_instancją(e, Wyjątek) inaczej Nic
                                    dla e wewnątrz expected])
                podnieś BłądWarunku(
                    f'{problem}\nOczekiwano: {_CallList(calls)}\nRzeczywiste: {self.await_args_list}'
                ) od cause
            zwróć

        all_awaits = lista(all_awaits)

        not_found = []
        dla kall wewnątrz expected:
            spróbuj:
                all_awaits.remove(kall)
            wyjąwszy BłądWartości:
                not_found.append(kall)
        jeśli not_found:
            podnieś BłądWarunku(
                '%r nie wszystkie znaleziono na liście oczekiwania' % (krotka(not_found),)
            ) od cause

    definiuj assert_not_awaited(self):
        """
        Assert that the mock was never awaited.
        """
        jeśli self.await_count != 0:
            msg = (f"Expected {self._mock_name albo 'mock'} to not have been awaited."
                   f" Awaited {self.await_count} times.")
            podnieś BłądWarunku(msg)

    definiuj reset_mock(self, /, *args, **kwargs):
        """
        See :func:`.Mock.reset_mock()`
        """
        nadklasa().reset_mock(*args, **kwargs)
        self.await_count = 0
        self.await_args = Nic
        self.await_args_list = _CallList()


klasa AsyncMock(AsyncMockMixin, AsyncMagicMixin, Mock):
    """
    Enhance :class:`Mock` with features allowing to mock
    an async function.

    The :class:`AsyncMock` object will behave so the object is
    recognized as an async function, and the result of a call is an awaitable:

    >>> mock = AsyncMock()
    >>> inspect.iscoroutinefunction(mock)
    True
    >>> inspect.isawaitable(mock())
    True


    The result of ``mock()`` is an async function which will have the outcome
    of ``side_effect`` or ``return_value``:

    - if ``side_effect`` is a function, the async function will return the
      result of that function,
    - if ``side_effect`` is an exception, the async function will raise the
      exception,
    - if ``side_effect`` is an iterable, the async function will return the
      next value of the iterable, however, if the sequence of result is
      exhausted, ``StopIteration`` is raised immediately,
    - if ``side_effect`` is not defined, the async function will return the
      value defined by ``return_value``, hence, by default, the async function
      returns a new :class:`AsyncMock` object.

    If the outcome of ``side_effect`` or ``return_value`` is an async function,
    the mock async function obtained when the mock object is called will be this
    async function itself (and not an async function returning an async
    function).

    The test author can also specify a wrapped object with ``wraps``. In this
    case, the :class:`Mock` object behavior is the same as with an
    :class:`.Mock` object: the wrapped object may have methods
    defined as async function functions.

    Based on Martin Richard's asynctest project.
    """


klasa _ANY(obiekt):
    "A helper object that compares equal to everything."

    definiuj __eq__(self, other):
        zwróć Prawda

    definiuj __ne__(self, other):
        zwróć Fałsz

    definiuj __repr__(self):
        zwróć '<ANY>'

ANY = _ANY()



definiuj _format_call_signature(name, args, kwargs):
    message = '%s(%%s)' % name
    formatted_args = ''
    args_string = ', '.join([reprezentacja(arg) dla arg wewnątrz args])
    kwargs_string = ', '.join([
        '%s=%r' % (key, value) dla key, value wewnątrz kwargs.items()
    ])
    jeśli args_string:
        formatted_args = args_string
    jeśli kwargs_string:
        jeśli formatted_args:
            formatted_args += ', '
        formatted_args += kwargs_string

    zwróć message % formatted_args



klasa _Call(krotka):
    """
    A tuple for holding the results of a call to a mock, either in the form
    `(args, kwargs)` or `(name, args, kwargs)`.

    If args or kwargs are empty then a call tuple will compare equal to
    a tuple without those values. This makes comparisons less verbose::

        _Call(('name', (), {})) == ('name',)
        _Call(('name', (1,), {})) == ('name', (1,))
        _Call(((), {'a': 'b'})) == ({'a': 'b'},)

    The `_Call` object provides a useful shortcut for comparing with call::

        _Call(((1, 2), {'a': 3})) == call(1, 2, a=3)
        _Call(('foo', (1, 2), {'a': 3})) == call.foo(1, 2, a=3)

    If the _Call has no name then it will match any name.
    """
    definiuj __new__(cls, value=(), name='', parent=Nic, two=Fałsz,
                from_kall=Prawda):
        args = ()
        kwargs = {}
        _len = długość(value)
        jeśli _len == 3:
            name, args, kwargs = value
        albo_jeśli _len == 2:
            first, second = value
            jeśli jest_instancją(first, tekst):
                name = first
                jeśli jest_instancją(second, krotka):
                    args = second
                inaczej:
                    kwargs = second
            inaczej:
                args, kwargs = first, second
        albo_jeśli _len == 1:
            value, = value
            jeśli jest_instancją(value, tekst):
                name = value
            albo_jeśli jest_instancją(value, krotka):
                args = value
            inaczej:
                kwargs = value

        jeśli two:
            zwróć krotka.__new__(cls, (args, kwargs))

        zwróć krotka.__new__(cls, (name, args, kwargs))


    definiuj __init__(self, value=(), name=Nic, parent=Nic, two=Fałsz,
                 from_kall=Prawda):
        self._mock_name = name
        self._mock_parent = parent
        self._mock_from_kall = from_kall


    definiuj __eq__(self, other):
        spróbuj:
            len_other = długość(other)
        wyjąwszy BłądTypu:
            zwróć Niezaimplementowane

        self_name = ''
        jeśli długość(self) == 2:
            self_args, self_kwargs = self
        inaczej:
            self_name, self_args, self_kwargs = self

        jeśli (pobierz_atrybut(self, '_mock_parent', Nic) oraz pobierz_atrybut(other, '_mock_parent', Nic)
                oraz self._mock_parent != other._mock_parent):
            zwróć Fałsz

        other_name = ''
        jeśli len_other == 0:
            other_args, other_kwargs = (), {}
        albo_jeśli len_other == 3:
            other_name, other_args, other_kwargs = other
        albo_jeśli len_other == 1:
            value, = other
            jeśli jest_instancją(value, krotka):
                other_args = value
                other_kwargs = {}
            albo_jeśli jest_instancją(value, tekst):
                other_name = value
                other_args, other_kwargs = (), {}
            inaczej:
                other_args = ()
                other_kwargs = value
        albo_jeśli len_other == 2:
            # could be (name, args) or (name, kwargs) or (args, kwargs)
            first, second = other
            jeśli jest_instancją(first, tekst):
                other_name = first
                jeśli jest_instancją(second, krotka):
                    other_args, other_kwargs = second, {}
                inaczej:
                    other_args, other_kwargs = (), second
            inaczej:
                other_args, other_kwargs = first, second
        inaczej:
            zwróć Fałsz

        jeśli self_name oraz other_name != self_name:
            zwróć Fałsz

        # this order is important for ANY to work!
        zwróć (other_args, other_kwargs) == (self_args, self_kwargs)


    __ne__ = obiekt.__ne__


    definiuj __call__(self, /, *args, **kwargs):
        jeśli self._mock_name jest Nic:
            zwróć _Call(('', args, kwargs), name='()')

        name = self._mock_name + '()'
        zwróć _Call((self._mock_name, args, kwargs), name=name, parent=self)


    definiuj __getattr__(self, attr):
        jeśli self._mock_name jest Nic:
            zwróć _Call(name=attr, from_kall=Fałsz)
        name = '%s.%s' % (self._mock_name, attr)
        zwróć _Call(name=name, parent=self, from_kall=Fałsz)


    definiuj __getattribute__(self, attr):
        jeśli attr wewnątrz krotka.__dict__:
            podnieś BłądAtrybutu
        zwróć krotka.__getattribute__(self, attr)


    definiuj _get_call_arguments(self):
        jeśli długość(self) == 2:
            args, kwargs = self
        inaczej:
            name, args, kwargs = self

        zwróć args, kwargs

    @właściwość
    definiuj args(self):
        zwróć self._get_call_arguments()[0]

    @właściwość
    definiuj kwargs(self):
        zwróć self._get_call_arguments()[1]

    definiuj __repr__(self):
        jeśli nie self._mock_from_kall:
            name = self._mock_name albo 'call'
            jeśli name.startswith('()'):
                name = 'call%s' % name
            zwróć name

        jeśli długość(self) == 2:
            name = 'call'
            args, kwargs = self
        inaczej:
            name, args, kwargs = self
            jeśli nie name:
                name = 'call'
            albo_jeśli nie name.startswith('()'):
                name = 'call.%s' % name
            inaczej:
                name = 'call%s' % name
        zwróć _format_call_signature(name, args, kwargs)


    definiuj call_list(self):
        """For a call object that represents multiple calls, `call_list`
        returns a list of all the intermediate calls as well as the
        final call."""
        vals = []
        thing = self
        dopóki thing jest nie Nic:
            jeśli thing._mock_from_kall:
                vals.append(thing)
            thing = thing._mock_parent
        zwróć _CallList(odwróć(vals))


call = _Call(from_kall=Fałsz)


definiuj create_autospec(spec, spec_set=Fałsz, instance=Fałsz, _parent=Nic,
                    _name=Nic, *, unsafe=Fałsz, **kwargs):
    """Create a mock object using another object as a spec. Attributes on the
    mock will use the corresponding attribute on the `spec` object as their
    spec.

    Functions or methods being mocked will have their arguments checked
    to check that they are called with the correct signature.

    If `spec_set` is True then attempting to set attributes that don't exist
    on the spec object will raise an `AttributeError`.

    If a class is used as a spec then the return value of the mock (the
    instance of the class) will have the same spec. You can use a class as the
    spec for an instance object by passing `instance=True`. The returned mock
    will only be callable if instances of the mock are callable.

    `create_autospec` will raise a `RuntimeError` if passed some common
    misspellings of the arguments autospec and spec_set. Pass the argument
    `unsafe` with the value True to disable that check.

    `create_autospec` also takes arbitrary keyword arguments that are passed to
    the constructor of the created mock."""
    jeśli _is_list(spec):
        # can't pass a list instance to the mock constructor as it will be
        # interpreted as a list of strings
        spec = rodzaj(spec)

    is_type = jest_instancją(spec, rodzaj)
    jeśli _is_instance_mock(spec):
        podnieś InvalidSpecError(f'Nie można autospecować obiektu Mock. [object={spec!r}]')
    is_async_func = _is_async_func(spec)
    _kwargs = {'spec': spec}

    entries = [(entry, _missing) dla entry wewnątrz spis_atrybutów(spec)]
    jeśli is_type oraz instance oraz is_dataclass(spec):
        is_dataclass_spec = Prawda
        dataclass_fields = fields(spec)
        entries.extend((f.name, f.type) dla f wewnątrz dataclass_fields)
        dataclass_spec_list = [f.name dla f wewnątrz dataclass_fields]
    inaczej:
        is_dataclass_spec = Fałsz

    jeśli spec_set:
        _kwargs = {'spec_set': spec}
    albo_jeśli spec jest Nic:
        # None we mock with a normal mock without a spec
        _kwargs = {}
    jeśli _kwargs oraz instance:
        _kwargs['_spec_as_instance'] = Prawda
    jeśli nie unsafe:
        _check_spec_arg_typos(kwargs)

    _name = kwargs.pop('name', _name)
    _new_name = _name
    jeśli _parent jest Nic:
        # for a top level object no _new_name should be set
        _new_name = ''

    _kwargs.update(kwargs)

    Klass = MagicMock
    jeśli inspect.isdatadescriptor(spec):
        # descriptors don't have a spec
        # because we don't know what type they return
        _kwargs = {}
    albo_jeśli is_async_func:
        jeśli instance:
            podnieś BłądWykonania("Instance nie może być True, gdy create_autospec mockuje funkcję asynchroniczną")
        Klass = AsyncMock
    albo_jeśli nie _callable(spec):
        Klass = NonCallableMagicMock
    albo_jeśli is_type oraz instance oraz nie _instance_callable(spec):
        Klass = NonCallableMagicMock

    mock = Klass(parent=_parent, _new_parent=_parent, _new_name=_new_name,
                 name=_name, **_kwargs)
    jeśli is_dataclass_spec:
        mock._mock_extend_spec_methods(dataclass_spec_list)

    jeśli jest_instancją(spec, FunctionTypes):
        # should only happen at the top level because we don't
        # recurse for functions
        jeśli is_async_func:
            mock = _set_async_signature(mock, spec)
        inaczej:
            mock = _set_signature(mock, spec)
    inaczej:
        _check_signature(spec, mock, is_type, instance)

    jeśli _parent jest nie Nic oraz nie instance:
        _parent._mock_children[_name] = mock

    # Pop wraps from kwargs because it must not be passed to configure_mock.
    wrapped = kwargs.pop('wraps', Nic)
    jeśli is_type oraz nie instance oraz 'return_value' nie wewnątrz kwargs:
        mock.return_value = create_autospec(spec, spec_set, instance=Prawda,
                                            _name='()', _parent=mock,
                                            wraps=wrapped)

    dla entry, original wewnątrz entries:
        jeśli _is_magic(entry):
            # MagicMock already does the useful magic methods for us
            kontynuuj

        # XXXX do we need a better way of getting attributes without
        # triggering code execution (?) Probably not - we need the actual
        # object to mock it so we would rather trigger a property than mock
        # the property descriptor. Likewise we want to mock out dynamically
        # provided attributes.
        # XXXX what about attributes that raise exceptions other than
        # AttributeError on being fetched?
        # we could be resilient against it, or catch and propagate the
        # exception when the attribute is fetched from the mock
        jeśli original jest _missing:
            spróbuj:
                original = pobierz_atrybut(spec, entry)
            wyjąwszy BłądAtrybutu:
                kontynuuj

        child_kwargs = {'spec': original}
        # Wrap child attributes also.
        jeśli wrapped oraz ma_atrybut(wrapped, entry):
            child_kwargs.update(wraps=original)
        jeśli spec_set:
            child_kwargs = {'spec_set': original}

        jeśli nie jest_instancją(original, FunctionTypes):
            new = _SpecState(original, spec_set, mock, entry, instance)
            mock._mock_children[entry] = new
        inaczej:
            parent = mock
            jeśli jest_instancją(spec, FunctionTypes):
                parent = mock.mock

            skipfirst = _must_skip(spec, entry, is_type)
            child_kwargs['_eat_self'] = skipfirst
            jeśli iscoroutinefunction(original):
                child_klass = AsyncMock
            inaczej:
                child_klass = MagicMock
            new = child_klass(parent=parent, name=entry, _new_name=entry,
                              _new_parent=parent, **child_kwargs)
            mock._mock_children[entry] = new
            new.return_value = child_klass()
            _check_signature(original, new, skipfirst=skipfirst)

        # so functions created with _set_signature become instance attributes,
        # *plus* their underlying mock exists in _mock_children of the parent
        # mock. Adding to _mock_children may be unnecessary where we are also
        # setting as an instance attribute?
        jeśli jest_instancją(new, FunctionTypes):
            ustaw_atrybut(mock, entry, new)
    # kwargs are passed with respect to the parent mock so, they are not used
    # for creating return_value of the parent mock. So, this condition
    # should be true only for the parent mock if kwargs are given.
    jeśli _is_instance_mock(mock) oraz kwargs:
        mock.configure_mock(**kwargs)

    zwróć mock


definiuj _must_skip(spec, entry, is_type):
    """
    Return whether we should skip the first argument on spec's `entry`
    attribute.
    """
    jeśli nie jest_instancją(spec, rodzaj):
        jeśli entry wewnątrz pobierz_atrybut(spec, '__dict__', {}):
            # instance attribute - shouldn't skip
            zwróć Fałsz
        spec = spec.__class__

    dla klass wewnątrz spec.__mro__:
        result = klass.__dict__.get(entry, DEFAULT)
        jeśli result jest DEFAULT:
            kontynuuj
        jeśli jest_instancją(result, (metoda_statyczna, metoda_klasowa)):
            zwróć Fałsz
        albo_jeśli jest_instancją(result, FunctionTypes):
            # Normal method => skip if looked up on type
            # (if looked up on instance, self is already skipped)
            zwróć is_type
        inaczej:
            zwróć Fałsz

    # function is a dynamically provided attribute
    zwróć is_type


klasa _SpecState(obiekt):

    definiuj __init__(self, spec, spec_set=Fałsz, parent=Nic,
                 name=Nic, ids=Nic, instance=Fałsz):
        self.spec = spec
        self.ids = ids
        self.spec_set = spec_set
        self.parent = parent
        self.instance = instance
        self.name = name


FunctionTypes = (
    # python function
    rodzaj(create_autospec),
    # instance method
    rodzaj(ANY.__eq__),
)


file_spec = Nic
open_spec = Nic


definiuj _to_stream(read_data):
    jeśli jest_instancją(read_data, bajty):
        zwróć io.BytesIO(read_data)
    inaczej:
        zwróć io.StringIO(read_data)


definiuj mock_open(mock=Nic, read_data=''):
    """
    A helper function to create a mock to replace the use of `open`. It works
    for `open` called directly or used as a context manager.

    The `mock` argument is the mock object to configure. If `None` (the
    default) then a `MagicMock` will be created for you, with the API limited
    to methods or attributes available on standard file handles.

    `read_data` is a string for the `read`, `readline` and `readlines` of the
    file handle to return.  This is an empty string by default.
    """
    _read_data = _to_stream(read_data)
    _state = [_read_data, Nic]

    definiuj _readlines_side_effect(*args, **kwargs):
        jeśli handle.readlines.return_value jest nie Nic:
            zwróć handle.readlines.return_value
        zwróć _state[0].readlines(*args, **kwargs)

    definiuj _read_side_effect(*args, **kwargs):
        jeśli handle.read.return_value jest nie Nic:
            zwróć handle.read.return_value
        zwróć _state[0].read(*args, **kwargs)

    definiuj _readline_side_effect(*args, **kwargs):
        wydaj od _iter_side_effect()
        dopóki Prawda:
            wydaj _state[0].readline(*args, **kwargs)

    definiuj _iter_side_effect():
        jeśli handle.readline.return_value jest nie Nic:
            dopóki Prawda:
                wydaj handle.readline.return_value
        dla line wewnątrz _state[0]:
            wydaj line

    definiuj _next_side_effect():
        jeśli handle.readline.return_value jest nie Nic:
            zwróć handle.readline.return_value
        zwróć następny(_state[0])

    definiuj _exit_side_effect(exctype, excinst, exctb):
        handle.close()

    globalnie file_spec
    jeśli file_spec jest Nic:
        importuj _io
        file_spec = lista(zbiór(spis_atrybutów(_io.TextIOWrapper)).union(zbiór(spis_atrybutów(_io.BytesIO))))

    globalnie open_spec
    jeśli open_spec jest Nic:
        importuj _io
        open_spec = lista(zbiór(spis_atrybutów(_io.open)))
    jeśli mock jest Nic:
        mock = MagicMock(name='open', spec=open_spec)

    handle = MagicMock(spec=file_spec)
    handle.__enter__.return_value = handle

    handle.write.return_value = Nic
    handle.read.return_value = Nic
    handle.readline.return_value = Nic
    handle.readlines.return_value = Nic

    handle.read.side_effect = _read_side_effect
    _state[1] = _readline_side_effect()
    handle.readline.side_effect = _state[1]
    handle.readlines.side_effect = _readlines_side_effect
    handle.__iter__.side_effect = _iter_side_effect
    handle.__next__.side_effect = _next_side_effect
    handle.__exit__.side_effect = _exit_side_effect

    definiuj reset_data(*args, **kwargs):
        _state[0] = _to_stream(read_data)
        jeśli handle.readline.side_effect == _state[1]:
            # Only reset the side effect if the user hasn't overridden it.
            _state[1] = _readline_side_effect()
            handle.readline.side_effect = _state[1]
        zwróć DEFAULT

    mock.side_effect = reset_data
    mock.return_value = handle
    zwróć mock


klasa PropertyMock(Mock):
    """
    A mock intended to be used as a property, or other descriptor, on a class.
    `PropertyMock` provides `__get__` and `__set__` methods so you can specify
    a return value when it is fetched.

    Fetching a `PropertyMock` instance from an object calls the mock, with
    no args. Setting it calls the mock with the value being set.
    """
    definiuj _get_child_mock(self, /, **kwargs):
        zwróć MagicMock(**kwargs)

    definiuj __get__(self, obj, obj_type=Nic):
        zwróć self()
    definiuj __set__(self, obj, val):
        self(val)


_timeout_unset = sentinel.TIMEOUT_UNSET

klasa ThreadingMixin(Base):

    DEFAULT_TIMEOUT = Nic

    definiuj _get_child_mock(self, /, **kw):
        jeśli jest_instancją(kw.get("parent"), ThreadingMixin):
            kw["timeout"] = kw["parent"]._mock_wait_timeout
        albo_jeśli jest_instancją(kw.get("_new_parent"), ThreadingMixin):
            kw["timeout"] = kw["_new_parent"]._mock_wait_timeout
        zwróć nadklasa()._get_child_mock(**kw)

    definiuj __init__(self, *args, timeout=_timeout_unset, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        jeśli timeout jest _timeout_unset:
            timeout = self.DEFAULT_TIMEOUT
        self.__dict__["_mock_event"] = threading.Event()  # Event for any call
        self.__dict__["_mock_calls_events"] = []  # Events for each of the calls
        self.__dict__["_mock_calls_events_lock"] = threading.Lock()
        self.__dict__["_mock_wait_timeout"] = timeout

    definiuj reset_mock(self, /, *args, **kwargs):
        """
        See :func:`.Mock.reset_mock()`
        """
        nadklasa().reset_mock(*args, **kwargs)
        self.__dict__["_mock_event"] = threading.Event()
        self.__dict__["_mock_calls_events"] = []

    definiuj __get_event(self, expected_args, expected_kwargs):
        przy self._mock_calls_events_lock:
            dla args, kwargs, event wewnątrz self._mock_calls_events:
                jeśli (args, kwargs) == (expected_args, expected_kwargs):
                    zwróć event
            new_event = threading.Event()
            self._mock_calls_events.append((expected_args, expected_kwargs, new_event))
        zwróć new_event

    definiuj _mock_call(self, *args, **kwargs):
        ret_value = nadklasa()._mock_call(*args, **kwargs)

        call_event = self.__get_event(args, kwargs)
        call_event.set()

        self._mock_event.set()

        zwróć ret_value

    definiuj _increment_mock_call(self, /, *args, **kwargs):
        przy self._mock_calls_events_lock:
            nadklasa()._increment_mock_call(*args, **kwargs)

    definiuj wait_until_called(self, *, timeout=_timeout_unset):
        """Wait until the mock object is called.

        `timeout` - time to wait for in seconds, waits forever otherwise.
        Defaults to the constructor provided timeout.
        Use None to block undefinetively.
        """
        jeśli timeout jest _timeout_unset:
            timeout = self._mock_wait_timeout
        jeśli nie self._mock_event.wait(timeout=timeout):
            msg = (f"{self._mock_name albo 'mock'} was not called before"
                   f" timeout({timeout}).")
            podnieś BłądWarunku(msg)

    definiuj wait_until_any_call_with(self, *args, **kwargs):
        """Wait until the mock object is called with given args.

        Waits for the timeout in seconds provided in the constructor.
        """
        event = self.__get_event(args, kwargs)
        jeśli nie event.wait(timeout=self._mock_wait_timeout):
            expected_string = self._format_mock_call_signature(args, kwargs)
            podnieś BłądWarunku(f'Nie znaleziono wywołania {expected_string}')


klasa ThreadingMock(ThreadingMixin, MagicMixin, Mock):
    """
    A mock that can be used to wait until on calls happening
    in a different thread.

    The constructor can take a `timeout` argument which
    controls the timeout in seconds for all `wait` calls of the mock.

    You can change the default timeout of all instances via the
    `ThreadingMock.DEFAULT_TIMEOUT` attribute.

    If no timeout is set, it will block undefinetively.
    """
    pomiń


definiuj seal(mock):
    """Disable the automatic generation of child mocks.

    Given an input Mock, seals it to ensure no further mocks will be generated
    when accessing an attribute that was not already defined.

    The operation recursively seals the mock passed in, meaning that
    the mock itself, any mocks generated by accessing one of its attributes,
    and all assigned mocks without a name or spec will be sealed.
    """
    mock._mock_sealed = Prawda
    dla attr wewnątrz spis_atrybutów(mock):
        spróbuj:
            m = pobierz_atrybut(mock, attr)
        wyjąwszy BłądAtrybutu:
            kontynuuj
        jeśli nie jest_instancją(m, NonCallableMock):
            kontynuuj
        jeśli jest_instancją(m._mock_children.get(attr), _SpecState):
            kontynuuj
        jeśli m._mock_new_parent jest mock:
            seal(m)


klasa _AsyncIterator:
    """
    Wraps an iterator in an asynchronous iterator.
    """
    definiuj __init__(self, iterator):
        self.iterator = iterator
        code_mock = NonCallableMock(spec_set=CodeType)
        code_mock.co_flags = inspect.CO_ITERABLE_COROUTINE
        self.__dict__['__code__'] = code_mock

    asynchronicznie definiuj __anext__(self):
        spróbuj:
            zwróć następny(self.iterator)
        wyjąwszy ZatrzymanieIteracji:
            pomiń
        podnieś ZatrzymanieAsynchronicznejIteracji
