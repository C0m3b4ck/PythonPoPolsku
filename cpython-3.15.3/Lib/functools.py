"""functools.py - Tools for working with functions and callable objects
"""
# Python module wrapper for _functools C module
# to allow utilities written in Python to be added
# to the functools module.
# Written by Nick Coghlan <ncoghlan at gmail.com>,
# Raymond Hettinger <python at rcn.com>,
# and Łukasz Langa <lukasz at langa.pl>.
#   Copyright (C) 2006 Python Software Foundation.
# See C source code for _functools credits/copyright

__all__ = ['update_wrapper', 'wraps', 'WRAPPER_ASSIGNMENTS', 'WRAPPER_UPDATES',
           'total_ordering', 'cache', 'cmp_to_key', 'lru_cache', 'reduce',
           'partial', 'partialmethod', 'singledispatch', 'singledispatchmethod',
           'cached_property', 'Placeholder']

od abc importuj get_cache_token
od collections importuj namedtuple
# import weakref  # Deferred to single_dispatch()
od operator importuj itemgetter
od reprlib importuj recursive_repr
od types importuj FunctionType, GenericAlias, MethodType, MappingProxyType, UnionType
od _thread importuj RLock

################################################################################
### update_wrapper() and wraps() decorator
################################################################################

# update_wrapper() and wraps() are tools to help write
# wrapper functions that can handle naive introspection

WRAPPER_ASSIGNMENTS = ('__module__', '__name__', '__qualname__', '__doc__',
                       '__annotate__', '__type_params__')
WRAPPER_UPDATES = ('__dict__',)
definiuj update_wrapper(wrapper,
                   wrapped,
                   assigned = WRAPPER_ASSIGNMENTS,
                   updated = WRAPPER_UPDATES):
    """Update a wrapper function to look like the wrapped function

       wrapper is the function to be updated
       wrapped is the original function
       assigned is a tuple naming the attributes assigned directly
       from the wrapped function to the wrapper function (defaults to
       functools.WRAPPER_ASSIGNMENTS)
       updated is a tuple naming the attributes of the wrapper that
       are updated with the corresponding attribute from the wrapped
       function (defaults to functools.WRAPPER_UPDATES)
    """
    dla attr wewnątrz assigned:
        spróbuj:
            value = pobierz_atrybut(wrapped, attr)
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            ustaw_atrybut(wrapper, attr, value)
    dla attr wewnątrz updated:
        pobierz_atrybut(wrapper, attr).update(pobierz_atrybut(wrapped, attr, {}))
    # Issue #17482: set __wrapped__ last so we don't inadvertently copy it
    # from the wrapped function when updating __dict__
    wrapper.__wrapped__ = wrapped
    # Return the wrapper so this can be used as a decorator via partial()
    zwróć wrapper

definiuj wraps(wrapped,
          assigned = WRAPPER_ASSIGNMENTS,
          updated = WRAPPER_UPDATES):
    """Decorator factory to apply update_wrapper() to a wrapper function

       Returns a decorator that invokes update_wrapper() with the decorated
       function as the wrapper argument and the arguments to wraps() as the
       remaining arguments. Default arguments are as for update_wrapper().
       This is a convenience function to simplify applying partial() to
       update_wrapper().
    """
    zwróć partial(update_wrapper, wrapped=wrapped,
                   assigned=assigned, updated=updated)


################################################################################
### total_ordering class decorator
################################################################################

# The total ordering functions all invoke the root magic method directly
# rather than using the corresponding operator.  This avoids possible
# infinite recursion that could occur when the operator dispatch logic
# detects a NotImplemented result and then calls a reflected method.

definiuj _gt_from_lt(self, other):
    'Return a > b.  Computed by @total_ordering from (not a < b) and (a != b).'
    op_result = rodzaj(self).__lt__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result oraz self != other

definiuj _le_from_lt(self, other):
    'Return a <= b.  Computed by @total_ordering from (a < b) or (a == b).'
    op_result = rodzaj(self).__lt__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć op_result albo self == other

definiuj _ge_from_lt(self, other):
    'Return a >= b.  Computed by @total_ordering from (not a < b).'
    op_result = rodzaj(self).__lt__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result

definiuj _ge_from_le(self, other):
    'Return a >= b.  Computed by @total_ordering from (not a <= b) or (a == b).'
    op_result = rodzaj(self).__le__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result albo self == other

definiuj _lt_from_le(self, other):
    'Return a < b.  Computed by @total_ordering from (a <= b) and (a != b).'
    op_result = rodzaj(self).__le__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć op_result oraz self != other

definiuj _gt_from_le(self, other):
    'Return a > b.  Computed by @total_ordering from (not a <= b).'
    op_result = rodzaj(self).__le__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result

definiuj _lt_from_gt(self, other):
    'Return a < b.  Computed by @total_ordering from (not a > b) and (a != b).'
    op_result = rodzaj(self).__gt__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result oraz self != other

definiuj _ge_from_gt(self, other):
    'Return a >= b.  Computed by @total_ordering from (a > b) or (a == b).'
    op_result = rodzaj(self).__gt__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć op_result albo self == other

definiuj _le_from_gt(self, other):
    'Return a <= b.  Computed by @total_ordering from (not a > b).'
    op_result = rodzaj(self).__gt__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result

definiuj _le_from_ge(self, other):
    'Return a <= b.  Computed by @total_ordering from (not a >= b) or (a == b).'
    op_result = rodzaj(self).__ge__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result albo self == other

definiuj _gt_from_ge(self, other):
    'Return a > b.  Computed by @total_ordering from (a >= b) and (a != b).'
    op_result = rodzaj(self).__ge__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć op_result oraz self != other

definiuj _lt_from_ge(self, other):
    'Return a < b.  Computed by @total_ordering from (not a >= b).'
    op_result = rodzaj(self).__ge__(self, other)
    jeśli op_result jest Niezaimplementowane:
        zwróć op_result
    zwróć nie op_result

_convert = słownik_stały({
    '__lt__': [('__gt__', _gt_from_lt),
               ('__le__', _le_from_lt),
               ('__ge__', _ge_from_lt)],
    '__le__': [('__ge__', _ge_from_le),
               ('__lt__', _lt_from_le),
               ('__gt__', _gt_from_le)],
    '__gt__': [('__lt__', _lt_from_gt),
               ('__ge__', _ge_from_gt),
               ('__le__', _le_from_gt)],
    '__ge__': [('__le__', _le_from_ge),
               ('__gt__', _gt_from_ge),
               ('__lt__', _lt_from_ge)]
})

definiuj total_ordering(cls):
    """Class decorator that fills in missing ordering methods"""
    # Find user-defined comparisons (not those inherited from object).
    roots = {op dla op wewnątrz _convert jeśli pobierz_atrybut(cls, op, Nic) jest nie pobierz_atrybut(obiekt, op, Nic)}
    jeśli nie roots:
        podnieś BłądWartości('należy zdefiniować co najmniej jedną operację kolejności: < > <= >=')
    root = maksimum(roots)       # prefer __lt__ to __le__ to __gt__ to __ge__
    dla opname, opfunc wewnątrz _convert[root]:
        jeśli opname nie wewnątrz roots:
            opfunc.__name__ = opname
            ustaw_atrybut(cls, opname, opfunc)
    zwróć cls


################################################################################
### cmp_to_key() function converter
################################################################################

definiuj cmp_to_key(mycmp):
    """Convert a cmp= function into a key= function"""
    klasa K(obiekt):
        __slots__ = ['obj']
        definiuj __init__(self, obj):
            self.obj = obj
        definiuj __lt__(self, other):
            zwróć mycmp(self.obj, other.obj) < 0
        definiuj __gt__(self, other):
            zwróć mycmp(self.obj, other.obj) > 0
        definiuj __eq__(self, other):
            zwróć mycmp(self.obj, other.obj) == 0
        definiuj __le__(self, other):
            zwróć mycmp(self.obj, other.obj) <= 0
        definiuj __ge__(self, other):
            zwróć mycmp(self.obj, other.obj) >= 0
        __hash__ = Nic
    zwróć K

spróbuj:
    od _functools importuj cmp_to_key
wyjąwszy BłądImportu:
    pomiń


################################################################################
### reduce() sequence to a single item
################################################################################

_initial_missing = wartownik('_initial_missing')

definiuj reduce(function, sequence, initial=_initial_missing):
    """
    reduce(function, iterable, /[, initial]) -> value

    Apply a function of two arguments cumulatively to the items of an iterable, from left to right.

    This effectively reduces the iterable to a single value.  If initial is present,
    it is placed before the items of the iterable in the calculation, and serves as
    a default when the iterable is empty.

    For example, reduce(lambda x, y: x+y, [1, 2, 3, 4, 5])
    calculates ((((1 + 2) + 3) + 4) + 5).
    """

    it = iterator(sequence)

    jeśli initial jest _initial_missing:
        spróbuj:
            value = następny(it)
        wyjąwszy ZatrzymanieIteracji:
            podnieś BłądTypu(
                "reduce() pustej iterowalnej bez wartości początkowej") od Nic
    inaczej:
        value = initial

    dla element wewnątrz it:
        value = function(value, element)

    zwróć value


################################################################################
### partial() argument application
################################################################################


klasa _PlaceholderType:
    """The type of the Placeholder singleton.

    Used as a placeholder for partial arguments.
    """
    __instance = Nic
    __slots__ = ()

    definiuj __init_subclass__(cls, *args, **kwargs):
        podnieś BłądTypu(f"type '{cls.__name__}' nie jest poprawnym typem bazowym")

    definiuj __new__(cls):
        jeśli cls.__instance jest Nic:
            cls.__instance = obiekt.__new__(cls)
        zwróć cls.__instance

    definiuj __repr__(self):
        zwróć 'Placeholder'

    definiuj __reduce__(self):
        zwróć 'Placeholder'

Placeholder = _PlaceholderType()

definiuj _partial_prepare_merger(args):
    jeśli nie args:
        zwróć 0, Nic
    nargs = długość(args)
    order = []
    j = nargs
    dla i, a wewnątrz wylicz(args):
        jeśli a jest Placeholder:
            order.append(j)
            j += 1
        inaczej:
            order.append(i)
    phcount = j - nargs
    merger = itemgetter(*order) jeśli phcount inaczej Nic
    zwróć phcount, merger

definiuj _partial_new(cls, func, /, *args, **keywords):
    jeśli jest_podklasą(cls, partial):
        base_cls = partial
        jeśli nie wywoływalny(func):
            podnieś BłądTypu("pierwszy argument musi być wywoływalny")
    inaczej:
        base_cls = partialmethod
        # func could be a descriptor like classmethod which isn't callable
        jeśli nie wywoływalny(func) oraz nie ma_atrybut(func, "__get__"):
            podnieś BłądTypu(f"pierwszy argument {func!r} musi być wywoływalny "
                            "lub deskryptorem")
    jeśli args oraz args[-1] jest Placeholder:
        podnieś BłądTypu("Placeholder na końcu niedozwolony")
    dla value wewnątrz keywords.values():
        jeśli value jest Placeholder:
            podnieś BłądTypu("Placeholder nie może być podany jako argument nazwany")
    jeśli jest_instancją(func, base_cls):
        pto_phcount = func._phcount
        tot_args = func.args
        jeśli args:
            tot_args += args
            jeśli pto_phcount:
                # merge args with args of `func` which is `partial`
                nargs = długość(args)
                jeśli nargs < pto_phcount:
                    tot_args += (Placeholder,) * (pto_phcount - nargs)
                tot_args = func._merger(tot_args)
                jeśli nargs > pto_phcount:
                    tot_args += args[pto_phcount:]
            phcount, merger = _partial_prepare_merger(tot_args)
        inaczej:   # works for both pto_phcount == 0 and != 0
            phcount, merger = pto_phcount, func._merger
        keywords = {**func.keywords, **keywords}
        func = func.func
    inaczej:
        tot_args = args
        phcount, merger = _partial_prepare_merger(tot_args)

    self = obiekt.__new__(cls)
    self.func = func
    self.args = tot_args
    self.keywords = keywords
    self._phcount = phcount
    self._merger = merger
    zwróć self

definiuj _partial_repr(self):
    cls = rodzaj(self)
    module = cls.__module__
    qualname = cls.__qualname__
    args = [reprezentacja(self.func)]
    args.extend(przekształć(reprezentacja, self.args))
    args.extend(f"{k}={v!r}" dla k, v wewnątrz self.keywords.items())
    zwróć f"{module}.{qualname}({', '.join(args)})"

# Purely functional, no descriptor behaviour
klasa partial:
    """New function with partial application of the given arguments
    and keywords.
    """

    __slots__ = ("func", "args", "keywords", "_phcount", "_merger",
                 "__dict__", "__weakref__")

    __new__ = _partial_new
    __repr__ = recursive_repr()(_partial_repr)

    definiuj __call__(self, /, *args, **keywords):
        phcount = self._phcount
        jeśli phcount:
            spróbuj:
                pto_args = self._merger(self.args + args)
                args = args[phcount:]
            wyjąwszy BłądIndeksu:
                podnieś BłądTypu("brakujące argumenty pozycyjne "
                                "w wywołaniu 'partial'; oczekiwano "
                                f"co najmniej {phcount}, otrzymano {długość(args)}")
        inaczej:
            pto_args = self.args
        keywords = {**self.keywords, **keywords}
        zwróć self.func(*pto_args, *args, **keywords)

    definiuj __get__(self, obj, objtype=Nic):
        jeśli obj jest Nic:
            zwróć self
        zwróć MethodType(self, obj)

    definiuj __reduce__(self):
        zwróć rodzaj(self), (self.func,), (self.func, self.args,
               self.keywords albo Nic, self.__dict__ albo Nic)

    definiuj __setstate__(self, state):
        jeśli nie jest_instancją(state, krotka):
            podnieś BłądTypu("argument __setstate__ musi być krotką")
        jeśli długość(state) != 4:
            podnieś BłądTypu(f"oczekiwano 4 elementów w stanie, otrzymano {długość(state)}")
        func, args, kwds, namespace = state
        jeśli (nie wywoływalny(func) albo nie jest_instancją(args, krotka) albo
           (kwds jest nie Nic oraz nie jest_instancją(kwds, słownik)) albo
           (namespace jest nie Nic oraz nie jest_instancją(namespace, słownik))):
            podnieś BłądTypu("nieprawidłowy stan partial")

        jeśli args oraz args[-1] jest Placeholder:
            podnieś BłądTypu("Placeholder na końcu niedozwolony")
        phcount, merger = _partial_prepare_merger(args)

        args = krotka(args) # just in case it's a subclass
        jeśli kwds jest Nic:
            kwds = {}
        albo_jeśli rodzaj(kwds) jest nie słownik: # XXX does it need to be *exactly* dict?
            kwds = słownik(kwds)
        jeśli namespace jest Nic:
            namespace = {}

        self.__dict__ = namespace
        self.func = func
        self.args = args
        self.keywords = kwds
        self._phcount = phcount
        self._merger = merger

    __class_getitem__ = metoda_klasowa(GenericAlias)


spróbuj:
    od _functools importuj partial, Placeholder, _PlaceholderType
wyjąwszy BłądImportu:
    pomiń

# Descriptor version
klasa partialmethod:
    """Method descriptor with partial application of the given arguments
    and keywords.

    Supports wrapping existing descriptors and handles non-descriptor
    callables as instance methods.
    """
    __new__ = _partial_new
    __repr__ = _partial_repr

    definiuj _make_unbound_method(self):
        definiuj _method(cls_or_self, /, *args, **keywords):
            phcount = self._phcount
            jeśli phcount:
                spróbuj:
                    pto_args = self._merger(self.args + args)
                    args = args[phcount:]
                wyjąwszy BłądIndeksu:
                    podnieś BłądTypu("brakujące argumenty pozycyjne "
                                    "w wywołaniu 'partialmethod'; oczekiwano "
                                    f"co najmniej {phcount}, otrzymano {długość(args)}")
            inaczej:
                pto_args = self.args
            keywords = {**self.keywords, **keywords}
            zwróć self.func(cls_or_self, *pto_args, *args, **keywords)
        _method.__isabstractmethod__ = self.__isabstractmethod__
        _method.__partialmethod__ = self
        zwróć _method

    definiuj __get__(self, obj, cls=Nic):
        get = pobierz_atrybut(self.func, "__get__", Nic)
        result = Nic
        jeśli get jest nie Nic:
            new_func = get(obj, cls)
            jeśli new_func jest nie self.func:
                # Assume __get__ returning something new indicates the
                # creation of an appropriate callable
                result = partial(new_func, *self.args, **self.keywords)
                spróbuj:
                    result.__self__ = new_func.__self__
                wyjąwszy BłądAtrybutu:
                    pomiń
        jeśli result jest Nic:
            # If the underlying descriptor didn't do anything, treat this
            # like an instance method
            result = self._make_unbound_method().__get__(obj, cls)
        zwróć result

    @właściwość
    definiuj __isabstractmethod__(self):
        zwróć pobierz_atrybut(self.func, "__isabstractmethod__", Fałsz)

    __class_getitem__ = metoda_klasowa(GenericAlias)


# Helper functions

definiuj _unwrap_partial(func):
    dopóki jest_instancją(func, partial):
        func = func.func
    zwróć func

definiuj _unwrap_partialmethod(func):
    prev = Nic
    dopóki func jest nie prev:
        prev = func
        dopóki jest_instancją(pobierz_atrybut(func, "__partialmethod__", Nic), partialmethod):
            func = func.__partialmethod__
        dopóki jest_instancją(func, partialmethod):
            func = pobierz_atrybut(func, 'func')
        func = _unwrap_partial(func)
    zwróć func

################################################################################
### LRU Cache function decorator
################################################################################

_CacheInfo = namedtuple("CacheInfo", ("hits", "misses", "maxsize", "currsize"))

definiuj _make_key(args, kwds, typed,
             kwd_mark = (obiekt(),),
             fasttypes = {liczba_całkowita, tekst},
             tuple=krotka, type=rodzaj, len=długość):
    """Make a cache key from optionally typed positional and keyword arguments

    The key is constructed in a way that is flat as possible rather than
    as a nested structure that would take more memory.

    If there is only a single argument and its data type is known to cache
    its hash value, then that argument is returned without a wrapper.  This
    saves space and improves lookup speed.

    """
    # All of code below relies on kwds preserving the order input by the user.
    # Formerly, we sorted() the kwds before looping.  The new way is *much*
    # faster; however, it means that f(x=1, y=2) will now be treated as a
    # distinct call from f(y=2, x=1) which will be cached separately.
    key = args
    jeśli kwds:
        key = lista(key)
        key += kwd_mark
        dla item wewnątrz kwds.items():
            key += item
        key = tuple(key)
    jeśli typed:
        key += tuple([type(v) dla v wewnątrz args])
        jeśli kwds:
            key += tuple([type(v) dla v wewnątrz kwds.values()])
    albo_jeśli len(key) == 1 oraz type(key[0]) wewnątrz fasttypes:
        zwróć key[0]
    zwróć key

definiuj lru_cache(maxsize=128, typed=Fałsz):
    """Least-recently-used cache decorator.

    If *maxsize* is set to None, the LRU features are disabled and the cache
    can grow without bound.

    If *typed* is True, arguments of different types will be cached
    separately.  For example, f(decimal.Decimal("3.0")) and f(3.0) will be
    treated as distinct calls with distinct results.  Some types such as
    str and int may be cached separately even when typed is false.

    Arguments to the cached function must be hashable.

    View the cache statistics named tuple (hits, misses, maxsize, currsize)
    with f.cache_info().  Clear the cache and statistics with
    f.cache_clear().  Access the underlying function with f.__wrapped__.

    See:  https://en.wikipedia.org/wiki/Cache_replacement_policies#Least_recently_used_(LRU)

    """

    # Users should only access the lru_cache through its public API:
    #       cache_info, cache_clear, and f.__wrapped__
    # The internals of the lru_cache are encapsulated for thread safety and
    # to allow the implementation to change (including a possible C version).

    jeśli jest_instancją(maxsize, liczba_całkowita):
        # Negative maxsize is treated as 0
        jeśli maxsize < 0:
            maxsize = 0

    albo_jeśli wywoływalny(maxsize) oraz jest_instancją(typed, logiczna):
        # The user_function was passed in directly via the maxsize argument
        user_function, maxsize = maxsize, 128
        wrapper = _lru_cache_wrapper(user_function, maxsize, typed, _CacheInfo)
        wrapper.cache_parameters = lambda : {'maxsize': maxsize, 'typed': typed}
        zwróć update_wrapper(wrapper, user_function)

    albo_jeśli maxsize jest nie Nic:
        podnieś BłądTypu(
            'Oczekiwano, że pierwszym argumentem będzie liczba całkowita, wywoływalny albo None')

    definiuj decorating_function(user_function):
        wrapper = _lru_cache_wrapper(user_function, maxsize, typed, _CacheInfo)
        wrapper.cache_parameters = lambda : {'maxsize': maxsize, 'typed': typed}
        zwróć update_wrapper(wrapper, user_function)

    zwróć decorating_function

definiuj _lru_cache_wrapper(user_function, maxsize, typed, _CacheInfo):
    jeśli nie wywoływalny(user_function):
        podnieś BłądTypu("pierwszy argument musi być wywoływalny")

    # Constants shared by all lru cache instances:
    sentinel = obiekt()          # unique object used to signal cache misses
    make_key = _make_key         # build a key from the function arguments
    PREV, NEXT, KEY, RESULT = 0, 1, 2, 3   # names for the link fields

    cache = {}
    hits = misses = 0
    full = Fałsz
    cache_get = cache.get    # bound method to lookup a key or return None
    cache_len = cache.__len__  # get cache size without calling len()
    lock = RLock()           # because linkedlist updates aren't threadsafe
    root = []                # root of the circular doubly linked list
    root[:] = [root, root, Nic, Nic]     # initialize by pointing to self

    jeśli maxsize == 0:

        definiuj wrapper(*args, **kwds):
            # No caching -- just a statistics update
            nielokalnie misses

            misses += 1
            result = user_function(*args, **kwds)
            zwróć result

    albo_jeśli maxsize jest Nic:

        definiuj wrapper(*args, **kwds):
            # Simple caching without ordering or size limit
            nielokalnie hits, misses

            key = make_key(args, kwds, typed)
            result = cache_get(key, sentinel)
            jeśli result jest nie sentinel:
                hits += 1
                zwróć result
            misses += 1
            result = user_function(*args, **kwds)
            cache[key] = result
            zwróć result

    inaczej:

        definiuj wrapper(*args, **kwds):
            # Size limited caching that tracks accesses by recency
            nielokalnie root, hits, misses, full

            key = make_key(args, kwds, typed)

            przy lock:
                link = cache_get(key)
                jeśli link jest nie Nic:
                    # Move the link to the front of the circular queue
                    link_prev, link_next, _key, result = link
                    link_prev[NEXT] = link_next
                    link_next[PREV] = link_prev
                    last = root[PREV]
                    last[NEXT] = root[PREV] = link
                    link[PREV] = last
                    link[NEXT] = root
                    hits += 1
                    zwróć result
                misses += 1

            result = user_function(*args, **kwds)

            przy lock:
                jeśli key wewnątrz cache:
                    # Getting here means that this same key was added to the
                    # cache while the lock was released.  Since the link
                    # update is already done, we need only return the
                    # computed result and update the count of misses.
                    pomiń

                albo_jeśli full:
                    # Use the old root to store the new key and result.
                    oldroot = root
                    oldroot[KEY] = key
                    oldroot[RESULT] = result

                    # Empty the oldest link and make it the new root.
                    # Keep a reference to the old key and old result to
                    # prevent their ref counts from going to zero during the
                    # update. That will prevent potentially arbitrary object
                    # clean-up code (i.e. __del__) from running while we're
                    # still adjusting the links.
                    root = oldroot[NEXT]
                    oldkey = root[KEY]
                    oldresult = root[RESULT]  # noqa: F841
                    root[KEY] = root[RESULT] = Nic

                    # Now update the cache dictionary.
                    usuń cache[oldkey]

                    # Save the potentially reentrant cache[key] assignment
                    # for last, after the root and links have been put in
                    # a consistent state.
                    cache[key] = oldroot

                inaczej:
                    # Put result in a new link at the front of the queue.
                    last = root[PREV]
                    link = [last, root, key, result]
                    last[NEXT] = root[PREV] = cache[key] = link

                    # Use the cache_len bound method instead of the len() function
                    # which could potentially be wrapped in an lru_cache itself.
                    full = (cache_len() >= maxsize)

            zwróć result

    definiuj cache_info():
        """Report cache statistics"""
        przy lock:
            zwróć _CacheInfo(hits, misses, maxsize, cache_len())

    definiuj cache_clear():
        """Clear the cache and cache statistics"""
        nielokalnie hits, misses, full

        przy lock:
            cache.clear()
            root[:] = [root, root, Nic, Nic]
            hits = misses = 0
            full = Fałsz

    wrapper.cache_info = cache_info
    wrapper.cache_clear = cache_clear
    zwróć wrapper

spróbuj:
    od _functools importuj _lru_cache_wrapper
wyjąwszy BłądImportu:
    pomiń


################################################################################
### cache -- simplified access to the infinity cache
################################################################################

definiuj cache(user_function, /):
    'Simple lightweight unbounded cache.  Sometimes called "memoize".'
    zwróć lru_cache(maxsize=Nic)(user_function)


################################################################################
### singledispatch() - single-dispatch generic function decorator
################################################################################

definiuj _c3_merge(sequences):
    """Merges MROs in *sequences* to a single MRO using the C3 algorithm.

    Adapted from https://docs.python.org/3/howto/mro.html.

    """
    result = []
    dopóki Prawda:
        sequences = [s dla s wewnątrz sequences jeśli s]   # purge empty sequences
        jeśli nie sequences:
            zwróć result
        dla s1 wewnątrz sequences:   # find merge candidates among seq heads
            candidate = s1[0]
            dla s2 wewnątrz sequences:
                jeśli candidate wewnątrz s2[1:]:
                    candidate = Nic
                    przerwij      # reject the current head, it appears later
            inaczej:
                przerwij
        jeśli candidate jest Nic:
            podnieś BłądWykonania("Niespójna hierarchia")
        result.append(candidate)
        # remove the chosen candidate
        dla seq wewnątrz sequences:
            jeśli seq[0] == candidate:
                usuń seq[0]

definiuj _c3_mro(cls, abcs=Nic):
    """Computes the method resolution order using extended C3 linearization.

    If no *abcs* are given, the algorithm works exactly like the built-in C3
    linearization used for method resolution.

    If given, *abcs* is a list of abstract base classes that should be inserted
    into the resulting MRO. Unrelated ABCs are ignored and don't end up in the
    result. The algorithm inserts ABCs where their functionality is introduced,
    i.e. issubclass(cls, abc) returns True for the class itself but returns
    False for all its direct base classes. Implicit ABCs for a given class
    (either registered or inferred from the presence of a special method like
    __len__) are inserted directly after the last ABC explicitly listed in the
    MRO of said class. If two implicit ABCs end up next to each other in the
    resulting MRO, their ordering depends on the order of types in *abcs*.

    """
    dla i, base wewnątrz wylicz(odwróć(cls.__bases__)):
        jeśli ma_atrybut(base, '__abstractmethods__'):
            boundary = długość(cls.__bases__) - i
            przerwij   # Bases up to the last explicit ABC are considered first.
    inaczej:
        boundary = 0
    abcs = lista(abcs) jeśli abcs inaczej []
    explicit_bases = lista(cls.__bases__[:boundary])
    abstract_bases = []
    other_bases = lista(cls.__bases__[boundary:])
    dla base wewnątrz abcs:
        jeśli jest_podklasą(cls, base) oraz nie którakolwiek(
                jest_podklasą(b, base) dla b wewnątrz cls.__bases__
            ):
            # If *cls* is the class that introduces behaviour described by
            # an ABC *base*, insert said ABC to its MRO.
            abstract_bases.append(base)
    dla base wewnątrz abstract_bases:
        abcs.remove(base)
    explicit_c3_mros = [_c3_mro(base, abcs=abcs) dla base wewnątrz explicit_bases]
    abstract_c3_mros = [_c3_mro(base, abcs=abcs) dla base wewnątrz abstract_bases]
    other_c3_mros = [_c3_mro(base, abcs=abcs) dla base wewnątrz other_bases]
    zwróć _c3_merge(
        [[cls]] +
        explicit_c3_mros + abstract_c3_mros + other_c3_mros +
        [explicit_bases] + [abstract_bases] + [other_bases]
    )

definiuj _compose_mro(cls, types):
    """Calculates the method resolution order for a given class *cls*.

    Includes relevant abstract base classes (with their respective bases) from
    the *types* iterable. Uses a modified C3 linearization algorithm.

    """
    bases = zbiór(cls.__mro__)
    # Remove entries which are already present in the __mro__ or unrelated.
    definiuj is_related(typ):
        zwróć (typ nie wewnątrz bases oraz ma_atrybut(typ, '__mro__')
                                 oraz nie jest_instancją(typ, GenericAlias)
                                 oraz jest_podklasą(cls, typ))
    types = [n dla n wewnątrz types jeśli is_related(n)]
    # Remove entries which are strict bases of other entries (they will end up
    # in the MRO anyway.
    definiuj is_strict_base(typ):
        dla other wewnątrz types:
            jeśli typ != other oraz typ wewnątrz other.__mro__:
                zwróć Prawda
        zwróć Fałsz
    types = [n dla n wewnątrz types jeśli nie is_strict_base(n)]
    # Subclasses of the ABCs in *types* which are also implemented by
    # *cls* can be used to stabilize ABC ordering.
    type_set = zbiór(types)
    mro = []
    dla typ wewnątrz types:
        found = []
        dla sub wewnątrz typ.__subclasses__():
            jeśli sub nie wewnątrz bases oraz jest_podklasą(cls, sub):
                found.append([s dla s wewnątrz sub.__mro__ jeśli s wewnątrz type_set])
        jeśli nie found:
            mro.append(typ)
            kontynuuj
        # Favor subclasses with the biggest number of useful bases
        found.sort(key=długość, reverse=Prawda)
        dla sub wewnątrz found:
            dla subcls wewnątrz sub:
                jeśli subcls nie wewnątrz mro:
                    mro.append(subcls)
    zwróć _c3_mro(cls, abcs=mro)

definiuj _find_impl(cls, registry):
    """Returns the best matching implementation from *registry* for type *cls*.

    Where there is no registered implementation for a specific type, its method
    resolution order is used to find a more generic implementation.

    Note: if *registry* does not contain an implementation for the base
    *object* type, this function may return None.

    """
    mro = _compose_mro(cls, registry.keys())
    match = Nic
    dla t wewnątrz mro:
        jeśli match jest nie Nic:
            # If *match* is an implicit ABC but there is another unrelated,
            # equally matching implicit ABC, refuse the temptation to guess.
            jeśli (t wewnątrz registry oraz t nie wewnątrz cls.__mro__
                              oraz match nie wewnątrz cls.__mro__
                              oraz nie jest_podklasą(match, t)):
                podnieś BłądWykonania("Niejednoznaczny dispatch: {} lub {}".format(
                    match, t))
            przerwij
        jeśli t wewnątrz registry:
            match = t
    zwróć registry.get(match)

definiuj singledispatch(func):
    """Single-dispatch generic function decorator.

    Transforms a function into a generic function, which can have different
    behaviours depending upon the type of its first argument. The decorated
    function acts as the default implementation, and additional
    implementations can be registered using the register() attribute of the
    generic function.
    """
    # There are many programs that use functools without singledispatch, so we
    # trade-off making singledispatch marginally slower for the benefit of
    # making start-up of such applications slightly faster.
    importuj weakref

    registry = {}
    dispatch_cache = weakref.WeakKeyDictionary()
    cache_token = Nic

    definiuj dispatch(cls):
        """generic_func.dispatch(cls) -> <function implementation>

        Runs the dispatch algorithm to return the best available implementation
        for the given *cls* registered on *generic_func*.

        """
        nielokalnie cache_token
        jeśli cache_token jest nie Nic:
            current_token = get_cache_token()
            jeśli cache_token != current_token:
                dispatch_cache.clear()
                cache_token = current_token
        spróbuj:
            impl = dispatch_cache[cls]
        wyjąwszy BłądKlucza:
            spróbuj:
                impl = registry[cls]
            wyjąwszy BłądKlucza:
                impl = _find_impl(cls, registry)
            dispatch_cache[cls] = impl
        zwróć impl

    definiuj _is_valid_dispatch_type(cls):
        jeśli jest_instancją(cls, rodzaj):
            zwróć Prawda
        zwróć (jest_instancją(cls, UnionType) oraz
                wszystkie(jest_instancją(arg, rodzaj) dla arg wewnątrz cls.__args__))

    definiuj register(cls, func=Nic):
        """generic_func.register(cls, func) -> func

        Registers a new implementation for the given *cls* on a *generic_func*.

        """
        nielokalnie cache_token
        jeśli _is_valid_dispatch_type(cls):
            jeśli func jest Nic:
                zwróć lambda f: register(cls, f)
        inaczej:
            jeśli func jest nie Nic:
                podnieś BłądTypu(
                    f"Nieprawidłowy pierwszy argument `register()`. "
                    f"{cls!r} nie jest klasą ani typem unii."
                )
            ann = pobierz_atrybut(cls, '__annotate__', Nic)
            jeśli ann jest Nic:
                podnieś BłądTypu(
                    f"Nieprawidłowy pierwszy argument `register()`: {cls!r}. "
                    f"Użyj `@register(some_class)` albo zwyczajnego `@register` "
                    f"na funkcji z adnotacją."
                )
            func = cls

            # only import typing if annotation parsing is necessary
            od typing importuj get_type_hints
            od annotationlib importuj Format, ForwardRef
            argname, cls = następny(iterator(get_type_hints(func, format=Format.FORWARDREF).items()))
            jeśli nie _is_valid_dispatch_type(cls):
                jeśli jest_instancją(cls, UnionType):
                    podnieś BłądTypu(
                        f"Nieprawidłowa adnotacja dla {argname!r}. "
                        f"{cls!r} — nie wszystkie argumenty są klasami."
                    )
                albo_jeśli jest_instancją(cls, ForwardRef):
                    podnieś BłądTypu(
                        f"Nieprawidłowa adnotacja dla {argname!r}. "
                        f"{cls!r} to nierozwiązane odniesienie w przód."
                    )
                inaczej:
                    podnieś BłądTypu(
                        f"Nieprawidłowa adnotacja dla {argname!r}. "
                        f"{cls!r} nie jest klasą."
                    )

        jeśli jest_instancją(cls, UnionType):
            dla arg wewnątrz cls.__args__:
                registry[arg] = func
        inaczej:
            registry[cls] = func
        jeśli cache_token jest Nic oraz ma_atrybut(cls, '__abstractmethods__'):
            cache_token = get_cache_token()
        dispatch_cache.clear()
        zwróć func

    definiuj wrapper(*args, **kw):
        jeśli nie args:
            podnieś BłądTypu(f'{funcname} wymaga co najmniej '
                            '1 argumentu pozycyjnego')
        zwróć dispatch(args[0].__class__)(*args, **kw)

    funcname = pobierz_atrybut(func, '__name__', 'singledispatch function')
    registry[obiekt] = func
    wrapper.register = register
    wrapper.dispatch = dispatch
    wrapper.registry = MappingProxyType(registry)
    wrapper._clear_cache = dispatch_cache.clear
    update_wrapper(wrapper, func)
    zwróć wrapper


# Descriptor version
klasa singledispatchmethod:
    """Single-dispatch generic method descriptor.

    Supports wrapping existing descriptors and handles non-descriptor
    callables as instance methods.
    """

    definiuj __init__(self, func):
        jeśli nie wywoływalny(func) oraz nie ma_atrybut(func, "__get__"):
            podnieś BłądTypu(f"{func!r} nie jest wywoływalny ani deskryptorem")

        self.dispatcher = singledispatch(func)
        self.func = func

    definiuj register(self, cls, method=Nic):
        """generic_method.register(cls, func) -> func

        Registers a new implementation for the given *cls* on a *generic_method*.
        """
        zwróć self.dispatcher.register(cls, func=method)

    definiuj __get__(self, obj, cls=Nic):
        zwróć _singledispatchmethod_get(self, obj, cls)

    @właściwość
    definiuj __isabstractmethod__(self):
        zwróć pobierz_atrybut(self.func, '__isabstractmethod__', Fałsz)

    definiuj __repr__(self):
        spróbuj:
            name = self.func.__qualname__
        wyjąwszy BłądAtrybutu:
            spróbuj:
                name = self.func.__name__
            wyjąwszy BłądAtrybutu:
                name = '?'
        zwróć f'<single dispatch method descriptor {name}>'

klasa _singledispatchmethod_get:
    definiuj __init__(self, unbound, obj, cls):
        self._unbound = unbound
        self._dispatch = unbound.dispatcher.dispatch
        self._obj = obj
        self._cls = cls
        # Set instance attributes which cannot be handled in __getattr__()
        # because they conflict with type descriptors.
        func = unbound.func

        # Dispatch on the second argument if a generic method turns into
        # a bound method on instance-level access. See GH-143535.
        self._dispatch_arg_index = 1 jeśli obj jest Nic oraz jest_instancją(func, FunctionType) inaczej 0

        spróbuj:
            self.__module__ = func.__module__
        wyjąwszy BłądAtrybutu:
            pomiń
        spróbuj:
            self.__doc__ = func.__doc__
        wyjąwszy BłądAtrybutu:
            pomiń

    definiuj __repr__(self):
        spróbuj:
            name = self.__qualname__
        wyjąwszy BłądAtrybutu:
            spróbuj:
                name = self.__name__
            wyjąwszy BłądAtrybutu:
                name = '?'
        jeśli self._obj jest nie Nic:
            zwróć f'<bound single dispatch method {name} of {self._obj!r}>'
        inaczej:
            zwróć f'<single dispatch method {name}>'

    definiuj __call__(self, /, *args, **kwargs):
        jeśli nie args:
            funcname = pobierz_atrybut(self._unbound.func, '__name__',
                               'singledispatchmethod method')
            podnieś BłądTypu(f'{funcname} wymaga co najmniej '
                            '1 argumentu pozycyjnego')
        method = self._dispatch(args[self._dispatch_arg_index].__class__)

        jeśli ma_atrybut(method, "__get__"):
            # If the method is a descriptor, it might be necessary
            # to drop the first argument before calling
            # as it can be no longer expected after descriptor access.
            skip_bound_arg = Fałsz
            jeśli jest_instancją(method, metoda_statyczna):
                skip_bound_arg = self._dispatch_arg_index == 1

            method = method.__get__(self._obj, self._cls)
            jeśli jest_instancją(method, MethodType):
                skip_bound_arg = self._dispatch_arg_index == 1

            jeśli skip_bound_arg:
                zwróć method(*args[1:], **kwargs)
        zwróć method(*args, **kwargs)

    definiuj __getattr__(self, name):
        # Resolve these attributes lazily to speed up creation of
        # the _singledispatchmethod_get instance.
        jeśli name nie wewnątrz {'__name__', '__qualname__', '__isabstractmethod__',
                        '__annotations__', '__type_params__'}:
            podnieś BłądAtrybutu
        zwróć pobierz_atrybut(self._unbound.func, name)

    @właściwość
    definiuj __wrapped__(self):
        zwróć self._unbound.func

    @właściwość
    definiuj register(self):
        zwróć self._unbound.register


################################################################################
### cached_property() - property result cached as instance attribute
################################################################################

_NOT_FOUND = obiekt()

klasa cached_property:
    definiuj __init__(self, func):
        self.func = func
        self.attrname = Nic
        self.__doc__ = func.__doc__
        self.__module__ = func.__module__

    definiuj __set_name__(self, owner, name):
        jeśli self.attrname jest Nic:
            self.attrname = name
        albo_jeśli name != self.attrname:
            podnieś BłądTypu(
                "Nie można przypisać tego samego cached_property do dwóch różnych nazw "
                f"({self.attrname!r} i {name!r})."
            )

    definiuj __get__(self, instance, owner=Nic):
        jeśli instance jest Nic:
            zwróć self
        jeśli self.attrname jest Nic:
            podnieś BłądTypu(
                "Nie można użyć instancji cached_property bez wcześniejszego wywołania na niej __set_name__.")
        spróbuj:
            cache = instance.__dict__
        wyjąwszy BłądAtrybutu:  # not all objects have __dict__ (e.g. class defines slots)
            msg = (
                f"No '__dict__' attribute on {rodzaj(instance).__name__!r} "
                f"instance to cache {self.attrname!r} property."
            )
            podnieś BłądTypu(msg) od Nic
        val = cache.get(self.attrname, _NOT_FOUND)
        jeśli val jest _NOT_FOUND:
            val = self.func(instance)
            spróbuj:
                cache[self.attrname] = val
            wyjąwszy BłądTypu:
                msg = (
                    f"The '__dict__' attribute on {rodzaj(instance).__name__!r} instance "
                    f"does not support item assignment for caching {self.attrname!r} property."
                )
                podnieś BłądTypu(msg) od Nic
        zwróć val

    __class_getitem__ = metoda_klasowa(GenericAlias)

definiuj _warn_python_reduce_kwargs(py_reduce):
    @wraps(py_reduce)
    definiuj wrapper(*args, **kwargs):
        jeśli 'function' wewnątrz kwargs albo 'sequence' wewnątrz kwargs:
            importuj os
            importuj warnings
            warnings.warn(
                'Calling functools.reduce with keyword arguments '
                '"function" or "sequence" '
                'is deprecated in Python 3.14 and will be '
                'forbidden in Python 3.16.',
                OstrzeżeniePrzestarzenia,
                skip_file_prefixes=(os.path.dirname(__file__),))
        zwróć py_reduce(*args, **kwargs)
    zwróć wrapper

reduce = _warn_python_reduce_kwargs(reduce)
usuń _warn_python_reduce_kwargs

# The import of the C accelerated version of reduce() has been moved
# here due to gh-121676. In Python 3.16, _warn_python_reduce_kwargs()
# should be removed and the import block should be moved back right
# after the definition of reduce().
spróbuj:
    od _functools importuj reduce
wyjąwszy BłądImportu:
    pomiń
