"""Get useful information from live Python objects.

This module encapsulates the interface provided by the internal special
attributes (co_*, tb_*, etc.) in a friendlier fashion.
It also provides some help for examining source code and class layout.

Here are some of the useful functions provided by this module:

    ismodule(), isclass(), ismethod(), ispackage(), isfunction(),
        isgeneratorfunction(), isgenerator(), istraceback(), isframe(),
        iscode(), isbuiltin(), isroutine() - check object types
    getmembers() - get members of an object that satisfy a given condition

    getfile(), getsourcefile(), getsource() - find an object's source code
    getdoc(), getcomments() - get documentation on an object
    getmodule() - determine the module that an object came from
    getclasstree() - arrange classes so as to represent their hierarchy

    getargvalues(), getcallargs() - get info about function arguments
    getfullargspec() - same, with support for Python 3 features
    formatargvalues() - format an argument spec
    getouterframes(), getinnerframes() - get info about frames
    currentframe() - get the current stack frame
    stack(), trace() - get info about frames on the stack or in a traceback

    signature() - get a Signature object for the callable
"""

# This module is in the public domain.  No warranties.

__author__ = ('Ka-Ping Yee <ping@lfw.org>',
              'Yury Selivanov <yselivanov@sprymix.com>')

__all__ = [
    "AGEN_CLOSED",
    "AGEN_CREATED",
    "AGEN_RUNNING",
    "AGEN_SUSPENDED",
    "ArgInfo",
    "Arguments",
    "Attribute",
    "BlockFinder",
    "BoundArguments",
    "BufferFlags",
    "CORO_CLOSED",
    "CORO_CREATED",
    "CORO_RUNNING",
    "CORO_SUSPENDED",
    "CO_ASYNC_GENERATOR",
    "CO_COROUTINE",
    "CO_GENERATOR",
    "CO_ITERABLE_COROUTINE",
    "CO_NESTED",
    "CO_NEWLOCALS",
    "CO_NOFREE",
    "CO_OPTIMIZED",
    "CO_VARARGS",
    "CO_VARKEYWORDS",
    "CO_HAS_DOCSTRING",
    "CO_METHOD",
    "ClassFoundException",
    "ClosureVars",
    "EndOfBlock",
    "FrameInfo",
    "FullArgSpec",
    "GEN_CLOSED",
    "GEN_CREATED",
    "GEN_RUNNING",
    "GEN_SUSPENDED",
    "Parameter",
    "Signature",
    "TPFLAGS_IS_ABSTRACT",
    "Traceback",
    "classify_class_attrs",
    "cleandoc",
    "currentframe",
    "findsource",
    "formatannotation",
    "formatannotationrelativeto",
    "formatargvalues",
    "get_annotations",
    "getabsfile",
    "getargs",
    "getargvalues",
    "getasyncgenlocals",
    "getasyncgenstate",
    "getattr_static",
    "getblock",
    "getcallargs",
    "getclasstree",
    "getclosurevars",
    "getcomments",
    "getcoroutinelocals",
    "getcoroutinestate",
    "getdoc",
    "getfile",
    "getframeinfo",
    "getfullargspec",
    "getgeneratorlocals",
    "getgeneratorstate",
    "getinnerframes",
    "getlineno",
    "getmembers",
    "getmembers_static",
    "getmodule",
    "getmodulename",
    "getmro",
    "getouterframes",
    "getsource",
    "getsourcefile",
    "getsourcelines",
    "indentsize",
    "isabstract",
    "isasyncgen",
    "isasyncgenfunction",
    "isawaitable",
    "isbuiltin",
    "isclass",
    "iscode",
    "iscoroutine",
    "iscoroutinefunction",
    "isdatadescriptor",
    "isframe",
    "isfunction",
    "isgenerator",
    "isgeneratorfunction",
    "isgetsetdescriptor",
    "ismemberdescriptor",
    "ismethod",
    "ismethoddescriptor",
    "ismethodwrapper",
    "ismodule",
    "ispackage",
    "isroutine",
    "istraceback",
    "markcoroutinefunction",
    "signature",
    "stack",
    "trace",
    "unwrap",
    "walktree",
]


importuj abc
od annotationlib importuj Format, ForwardRef
od annotationlib importuj get_annotations  # re-exported
importuj ast
importuj dis
importuj collections.abc
importuj enum
importuj importlib.machinery
importuj itertools
importuj linecache
importuj os
lazy importuj re
importuj sys
lazy importuj tokenize
importuj token
importuj types
importuj functools
importuj builtins
od keyword importuj iskeyword
od operator importuj attrgetter
od collections importuj namedtuple, OrderedDict
od _weakref importuj ref jako make_weakref

# Create constants for the compiler flags in Include/cpython/code.h
# We try to get them from dis to avoid duplication
mod_dict = zmienne_globalne()
dla k, v wewnątrz dis.COMPILER_FLAG_NAMES.items():
    mod_dict["CO_" + v] = k
usuń k, v, mod_dict

# See Include/object.h
TPFLAGS_IS_ABSTRACT = 1 << 20


# ----------------------------------------------------------- type-checking
definiuj ismodule(object):
    """Return true if the object is a module."""
    zwróć jest_instancją(object, types.ModuleType)

definiuj isclass(object):
    """Return true if the object is a class."""
    zwróć jest_instancją(object, rodzaj)

definiuj ismethod(object):
    """Return true if the object is an instance method."""
    zwróć jest_instancją(object, types.MethodType)

definiuj ispackage(object):
    """Return true if the object is a package."""
    zwróć ismodule(object) oraz ma_atrybut(object, "__path__")

definiuj ismethoddescriptor(object):
    """Return true if the object is a method descriptor.

    But not if ismethod(), isclass() or isfunction() is true.

    An object passing this test (for example, int.__add__) has a __get__
    attribute, but not a __set__ attribute or a __delete__ attribute.
    Beyond that, the set of attributes varies; __name__ is usually
    sensible, and __doc__ often is.

    Methods implemented via descriptors that also pass one of the other
    tests (ismethod(), isclass(), isfunction()) make this function return
    false, simply because those other tests promise more -- you can, for
    example, count on having the __func__ attribute when an object passes
    ismethod()."""
    jeśli isclass(object) albo ismethod(object) albo isfunction(object):
        # mutual exclusion
        zwróć Fałsz
    tp = rodzaj(object)
    zwróć (ma_atrybut(tp, "__get__")
            oraz nie ma_atrybut(tp, "__set__")
            oraz nie ma_atrybut(tp, "__delete__"))

definiuj isdatadescriptor(object):
    """Return true if the object is a data descriptor.

    But not if ismethod(), isclass() or isfunction() is true.

    Data descriptors have a __set__ or a __delete__ attribute.  Examples are
    properties, getsets, and members.  For the latter two (defined only in C
    extension modules) more specific tests are available as well:
    isgetsetdescriptor() and ismemberdescriptor(), respectively.

    Typically, data descriptors will also have __name__ and __doc__ attributes
    (properties, getsets, and members have both of these attributes), but this
    is not guaranteed."""
    jeśli isclass(object) albo ismethod(object) albo isfunction(object):
        # mutual exclusion
        zwróć Fałsz
    tp = rodzaj(object)
    zwróć ma_atrybut(tp, "__set__") albo ma_atrybut(tp, "__delete__")

jeśli ma_atrybut(types, 'MemberDescriptorType'):
    # CPython and equivalent
    definiuj ismemberdescriptor(object):
        """Return true if the object is a member descriptor.

        Member descriptors are specialized descriptors defined in extension
        modules."""
        zwróć jest_instancją(object, types.MemberDescriptorType)
inaczej:
    # Other implementations
    definiuj ismemberdescriptor(object):
        """Return true if the object is a member descriptor.

        Member descriptors are specialized descriptors defined in extension
        modules."""
        zwróć Fałsz

jeśli ma_atrybut(types, 'GetSetDescriptorType'):
    # CPython and equivalent
    definiuj isgetsetdescriptor(object):
        """Return true if the object is a getset descriptor.

        getset descriptors are specialized descriptors defined in extension
        modules."""
        zwróć jest_instancją(object, types.GetSetDescriptorType)
inaczej:
    # Other implementations
    definiuj isgetsetdescriptor(object):
        """Return true if the object is a getset descriptor.

        getset descriptors are specialized descriptors defined in extension
        modules."""
        zwróć Fałsz

definiuj isfunction(object):
    """Return true if the object is a user-defined function.

    Function objects provide these attributes:
        __doc__         documentation string
        __name__        name with which this function was defined
        __qualname__    qualified name of this function
        __module__      name of the module the function was defined in or None
        __code__        code object containing compiled function bytecode
        __defaults__    tuple of any default values for arguments
        __globals__     global namespace in which this function was defined
        __annotations__ dict of parameter annotations
        __kwdefaults__  dict of keyword only parameters with defaults
        __dict__        namespace which is supporting arbitrary function attributes
        __closure__     a tuple of cells or None
        __type_params__ tuple of type parameters"""
    zwróć jest_instancją(object, types.FunctionType)

definiuj _has_code_flag(f, flag):
    """Return true if ``f`` is a function (or a method or functools.partial
    wrapper wrapping a function or a functools.partialmethod wrapping a
    function) whose code object has the given ``flag``
    set in its flags."""
    f = functools._unwrap_partialmethod(f)
    dopóki ismethod(f):
        f = f.__func__
    f = functools._unwrap_partial(f)
    jeśli nie (isfunction(f) albo _signature_is_functionlike(f)):
        zwróć Fałsz
    # If it's a pure Python function, or an object that is duck type
    # of a Python function (Cython and Mock functions, for instance), then:
    zwróć logiczna(f.__code__.co_flags & flag)

definiuj isgeneratorfunction(obj):
    """Return true if the object is a user-defined generator function.

    Generator function objects provide the same attributes as functions.
    See help(isfunction) for a list of attributes."""
    zwróć _has_code_flag(obj, CO_GENERATOR)

# A marker for markcoroutinefunction and iscoroutinefunction.
_is_coroutine_mark = obiekt()

definiuj _has_coroutine_mark(f):
    dopóki ismethod(f):
        f = f.__func__
    f = functools._unwrap_partial(f)
    zwróć pobierz_atrybut(f, "_is_coroutine_marker", Nic) jest _is_coroutine_mark

definiuj markcoroutinefunction(func):
    """
    Decorator to ensure callable is recognised as a coroutine function.
    """
    jeśli ma_atrybut(func, '__func__'):
        func = func.__func__
    func._is_coroutine_marker = _is_coroutine_mark
    zwróć func

definiuj iscoroutinefunction(obj):
    """Return true if the object is a coroutine function.

    Coroutine functions are normally defined with "async def" syntax, but may
    be marked via markcoroutinefunction.
    """
    zwróć _has_code_flag(obj, CO_COROUTINE) albo _has_coroutine_mark(obj)

definiuj isasyncgenfunction(obj):
    """Return true if the object is an asynchronous generator function.

    Asynchronous generator functions are defined with "async def"
    syntax and have "yield" expressions in their body.
    """
    zwróć _has_code_flag(obj, CO_ASYNC_GENERATOR)

definiuj isasyncgen(object):
    """Return true if the object is an asynchronous generator."""
    zwróć jest_instancją(object, types.AsyncGeneratorType)

definiuj isgenerator(object):
    """Return true if the object is a generator.

    Generator objects provide these attributes:
        gi_code         code object
        gi_frame        frame object or possibly None once the generator has
                        been exhausted
        gi_running      set to 1 when generator is executing, 0 otherwise
        gi_suspended    set to 1 when the generator is suspended at a yield point, 0 otherwise
        gi_yieldfrom    object being iterated by yield from or None

        __iter__()      defined to support iteration over container
        close()         raises a new GeneratorExit exception inside the
                        generator to terminate the iteration
        send()          resumes the generator and "sends" a value that becomes
                        the result of the current yield-expression
        throw()         used to raise an exception inside the generator"""
    zwróć jest_instancją(object, types.GeneratorType)

definiuj iscoroutine(object):
    """Return true if the object is a coroutine."""
    zwróć jest_instancją(object, types.CoroutineType)

definiuj isawaitable(object):
    """Return true if object can be passed to an ``await`` expression."""
    zwróć (jest_instancją(object, types.CoroutineType) albo
            jest_instancją(object, types.GeneratorType) oraz
                logiczna(object.gi_code.co_flags & CO_ITERABLE_COROUTINE) albo
            jest_instancją(object, collections.abc.Awaitable))

definiuj istraceback(object):
    """Return true if the object is a traceback.

    Traceback objects provide these attributes:
        tb_frame        frame object at this level
        tb_lasti        index of last attempted instruction in bytecode
        tb_lineno       current line number in Python source code
        tb_next         next inner traceback object (called by this level)"""
    zwróć jest_instancją(object, types.TracebackType)

definiuj isframe(object):
    """Return true if the object is a frame object.

    Frame objects provide these attributes:
        f_back          next outer frame object (this frame's caller)
        f_builtins      built-in namespace seen by this frame
        f_code          code object being executed in this frame
        f_globals       global namespace seen by this frame
        f_lasti         index of last attempted instruction in bytecode
        f_lineno        current line number in Python source code
        f_locals        local namespace seen by this frame
        f_trace         tracing function for this frame, or None
        f_trace_lines   is a tracing event triggered for each source line?
        f_trace_opcodes are per-opcode events being requested?

        clear()          used to clear all references to local variables"""
    zwróć jest_instancją(object, types.FrameType)

definiuj iscode(object):
    """Return true if the object is a code object.

    Code objects provide these attributes:
        co_argcount         number of arguments (not including *, ** args
                            or keyword only arguments)
        co_code             string of raw compiled bytecode
        co_cellvars         tuple of names of cell variables
        co_consts           tuple of constants used in the bytecode
        co_filename         name of file in which this code object was created
        co_firstlineno      number of first line in Python source code
        co_flags            bitmap: 1=optimized | 2=newlocals | 4=*arg | 8=**arg
                            | 16=nested | 32=generator | 64=nofree | 128=coroutine
                            | 256=iterable_coroutine | 512=async_generator
                            | 0x4000000=has_docstring
        co_freevars         tuple of names of free variables
        co_posonlyargcount  number of positional only arguments
        co_kwonlyargcount   number of keyword only arguments (not including ** arg)
        co_name             name with which this code object was defined
        co_names            tuple of names other than arguments and function locals
        co_nlocals          number of local variables
        co_stacksize        virtual machine stack space required
        co_varnames         tuple of names of arguments and local variables
        co_qualname         fully qualified function name

        co_lines()          returns an iterator that yields successive bytecode ranges
        co_positions()      returns an iterator of source code positions for each bytecode instruction
        replace()           returns a copy of the code object with a new values"""
    zwróć jest_instancją(object, types.CodeType)

definiuj isbuiltin(object):
    """Return true if the object is a built-in function or method.

    Built-in functions and methods provide these attributes:
        __doc__         documentation string
        __name__        original name of this function or method
        __self__        instance to which a method is bound, or module object
                        a function was defined in, or None"""
    zwróć jest_instancją(object, types.BuiltinFunctionType)

definiuj ismethodwrapper(object):
    """Return true if the object is a method wrapper."""
    zwróć jest_instancją(object, types.MethodWrapperType)

definiuj isroutine(object):
    """Return true if the object is any kind of function or method."""
    zwróć (isbuiltin(object)
            albo isfunction(object)
            albo ismethod(object)
            albo ismethoddescriptor(object)
            albo ismethodwrapper(object)
            albo jest_instancją(object, functools._singledispatchmethod_get))

definiuj isabstract(object):
    """Return true if the object is an abstract base class (ABC)."""
    jeśli nie jest_instancją(object, rodzaj):
        zwróć Fałsz
    jeśli object.__flags__ & TPFLAGS_IS_ABSTRACT:
        zwróć Prawda
    jeśli nie jest_podklasą(rodzaj(object), abc.ABCMeta):
        zwróć Fałsz
    jeśli ma_atrybut(object, '__abstractmethods__'):
        # It looks like ABCMeta.__new__ has finished running;
        # TPFLAGS_IS_ABSTRACT should have been accurate.
        zwróć Fałsz
    # It looks like ABCMeta.__new__ has not finished running yet; we're
    # probably in __init_subclass__. We'll look for abstractmethods manually.
    dla name, value wewnątrz object.__dict__.items():
        jeśli pobierz_atrybut(value, "__isabstractmethod__", Fałsz):
            zwróć Prawda
    dla base wewnątrz object.__bases__:
        dla name wewnątrz pobierz_atrybut(base, "__abstractmethods__", ()):
            value = pobierz_atrybut(object, name, Nic)
            jeśli pobierz_atrybut(value, "__isabstractmethod__", Fałsz):
                zwróć Prawda
    zwróć Fałsz

definiuj _getmembers(object, predicate, getter):
    results = []
    processed = zbiór()
    names = spis_atrybutów(object)
    jeśli isclass(object):
        mro = getmro(object)
        # add any DynamicClassAttributes to the list of names if object is a class;
        # this may result in duplicate entries if, for example, a virtual
        # attribute with the same name as a DynamicClassAttribute exists
        spróbuj:
            dla base wewnątrz object.__bases__:
                dla k, v wewnątrz base.__dict__.items():
                    jeśli jest_instancją(v, types.DynamicClassAttribute):
                        names.append(k)
        wyjąwszy BłądAtrybutu:
            pomiń
    inaczej:
        mro = ()
    dla key wewnątrz names:
        # First try to get the value via getattr.  Some descriptors don't
        # like calling their __get__ (see bug #1785), so fall back to
        # looking in the __dict__.
        spróbuj:
            value = getter(object, key)
            # handle the duplicate key
            jeśli key wewnątrz processed:
                podnieś BłądAtrybutu
        wyjąwszy BłądAtrybutu:
            dla base wewnątrz mro:
                jeśli key wewnątrz base.__dict__:
                    value = base.__dict__[key]
                    przerwij
            inaczej:
                # could be a (currently) missing slot member, or a buggy
                # __dir__; discard and move on
                kontynuuj
        jeśli nie predicate albo predicate(value):
            results.append((key, value))
        processed.add(key)
    results.sort(key=lambda pair: pair[0])
    zwróć results

definiuj getmembers(object, predicate=Nic):
    """Return all members of an object as (name, value) pairs sorted by name.
    Optionally, only return members that satisfy a given predicate."""
    zwróć _getmembers(object, predicate, pobierz_atrybut)

definiuj getmembers_static(object, predicate=Nic):
    """Return all members of an object as (name, value) pairs sorted by name
    without triggering dynamic lookup via the descriptor protocol,
    __getattr__ or __getattribute__. Optionally, only return members that
    satisfy a given predicate.

    Note: this function may not be able to retrieve all members
       that getmembers can fetch (like dynamically created attributes)
       and may find members that getmembers can't (like descriptors
       that raise AttributeError). It can also return descriptor objects
       instead of instance members in some cases.
    """
    zwróć _getmembers(object, predicate, getattr_static)

Attribute = namedtuple('Attribute', 'name kind defining_class object')

definiuj classify_class_attrs(cls):
    """Return list of attribute-descriptor tuples.

    For each name in dir(cls), the return list contains a 4-tuple
    with these elements:

        0. The name (a string).

        1. The kind of attribute this is, one of these strings:
               'class method'    created via classmethod()
               'static method'   created via staticmethod()
               'property'        created via property()
               'method'          any other flavor of method or descriptor
               'data'            not a method

        2. The class which defined this attribute (a class).

        3. The object as obtained by calling getattr; if this fails, or if the
           resulting object does not live anywhere in the class' mro (including
           metaclasses) then the object is looked up in the defining class's
           dict (found by walking the mro).

    If one of the items in dir(cls) is stored in the metaclass it will now
    be discovered and not have None be listed as the class in which it was
    defined.  Any items whose home class cannot be discovered are skipped.
    """

    mro = getmro(cls)
    metamro = getmro(rodzaj(cls)) # for attributes stored in the metaclass
    metamro = krotka(cls dla cls wewnątrz metamro jeśli cls nie wewnątrz (rodzaj, obiekt))
    class_bases = (cls,) + mro
    all_bases = class_bases + metamro
    names = spis_atrybutów(cls)
    # :dd any DynamicClassAttributes to the list of names;
    # this may result in duplicate entries if, for example, a virtual
    # attribute with the same name as a DynamicClassAttribute exists.
    dla base wewnątrz mro:
        dla k, v wewnątrz base.__dict__.items():
            jeśli jest_instancją(v, types.DynamicClassAttribute) oraz v.fget jest nie Nic:
                names.append(k)
    result = []
    processed = zbiór()

    dla name wewnątrz names:
        # Get the object associated with the name, and where it was defined.
        # Normal objects will be looked up with both getattr and directly in
        # its class' dict (in case getattr fails [bug #1785], and also to look
        # for a docstring).
        # For DynamicClassAttributes on the second pass we only look in the
        # class's dict.
        #
        # Getting an obj from the __dict__ sometimes reveals more than
        # using getattr.  Static and class methods are dramatic examples.
        homecls = Nic
        get_obj = Nic
        dict_obj = Nic
        jeśli name nie wewnątrz processed:
            spróbuj:
                jeśli name == '__dict__':
                    podnieś Wyjątek("__dict__ jest specjalny, nie chcemy proxy")
                get_obj = pobierz_atrybut(cls, name)
            wyjąwszy Wyjątek:
                pomiń
            inaczej:
                homecls = pobierz_atrybut(get_obj, "__objclass__", homecls)
                jeśli homecls nie wewnątrz class_bases:
                    # if the resulting object does not live somewhere in the
                    # mro, drop it and search the mro manually
                    homecls = Nic
                    last_cls = Nic
                    # first look in the classes
                    dla srch_cls wewnątrz class_bases:
                        srch_obj = pobierz_atrybut(srch_cls, name, Nic)
                        jeśli srch_obj jest get_obj:
                            last_cls = srch_cls
                    # then check the metaclasses
                    dla srch_cls wewnątrz metamro:
                        spróbuj:
                            srch_obj = srch_cls.__getattr__(cls, name)
                        wyjąwszy BłądAtrybutu:
                            kontynuuj
                        jeśli srch_obj jest get_obj:
                            last_cls = srch_cls
                    jeśli last_cls jest nie Nic:
                        homecls = last_cls
        dla base wewnątrz all_bases:
            jeśli name wewnątrz base.__dict__:
                dict_obj = base.__dict__[name]
                jeśli homecls nie wewnątrz metamro:
                    homecls = base
                przerwij
        jeśli homecls jest Nic:
            # unable to locate the attribute anywhere, most likely due to
            # buggy custom __dir__; discard and move on
            kontynuuj
        obj = get_obj jeśli get_obj jest nie Nic inaczej dict_obj
        # Classify the object or its descriptor.
        jeśli jest_instancją(dict_obj, (metoda_statyczna, types.BuiltinMethodType)):
            kind = "static method"
            obj = dict_obj
        albo_jeśli jest_instancją(dict_obj, (metoda_klasowa, types.ClassMethodDescriptorType)):
            kind = "class method"
            obj = dict_obj
        albo_jeśli jest_instancją(dict_obj, właściwość):
            kind = "property"
            obj = dict_obj
        albo_jeśli isroutine(obj):
            kind = "method"
        inaczej:
            kind = "data"
        result.append(Attribute(name, kind, homecls, obj))
        processed.add(name)
    zwróć result

# ----------------------------------------------------------- class helpers

definiuj getmro(cls):
    "Return tuple of base classes (including cls) in method resolution order."
    zwróć cls.__mro__

# -------------------------------------------------------- function helpers

definiuj unwrap(func, *, stop=Nic):
    """Get the object wrapped by *func*.

   Follows the chain of :attr:`__wrapped__` attributes returning the last
   object in the chain.

   *stop* is an optional callback accepting an object in the wrapper chain
   as its sole argument that allows the unwrapping to be terminated early if
   the callback returns a true value. If the callback never returns a true
   value, the last object in the chain is returned as usual. For example,
   :func:`signature` uses this to stop unwrapping if any object in the
   chain has a ``__signature__`` attribute defined.

   :exc:`ValueError` is raised if a cycle is encountered.

    """
    f = func  # remember the original func for error reporting
    # Memoise by id to tolerate non-hashable objects, but store objects to
    # ensure they aren't destroyed, which would allow their IDs to be reused.
    memo = {identyfikator(f): f}
    recursion_limit = sys.getrecursionlimit()
    dopóki nie jest_instancją(func, rodzaj) oraz ma_atrybut(func, '__wrapped__'):
        jeśli stop jest nie Nic oraz stop(func):
            przerwij
        func = func.__wrapped__
        id_func = identyfikator(func)
        jeśli (id_func wewnątrz memo) albo (długość(memo) >= recursion_limit):
            podnieś BłądWartości('pętla opakowań przy rozmotywaniu {!r}'.format(f))
        memo[id_func] = func
    zwróć func

# -------------------------------------------------- source code extraction
definiuj indentsize(line):
    """Return the indent size, in spaces, at the start of a line of text."""
    expline = line.expandtabs()
    zwróć długość(expline) - długość(expline.lstrip())

definiuj _findclass(func):
    cls = sys.modules.get(func.__module__)
    jeśli cls jest Nic:
        zwróć Nic
    dla name wewnątrz func.__qualname__.split('.')[:-1]:
        cls = pobierz_atrybut(cls, name)
    jeśli nie isclass(cls):
        zwróć Nic
    zwróć cls

definiuj _finddoc(obj, *, search_in_class=Prawda):
    jeśli search_in_class oraz isclass(obj):
        dla base wewnątrz obj.__mro__:
            jeśli base jest nie obiekt:
                spróbuj:
                    doc = base.__doc__
                wyjąwszy BłądAtrybutu:
                    kontynuuj
                jeśli doc jest nie Nic:
                    zwróć doc
        zwróć Nic

    jeśli ismethod(obj):
        name = obj.__func__.__name__
        self = obj.__self__
        jeśli (isclass(self) oraz
            pobierz_atrybut(pobierz_atrybut(self, name, Nic), '__func__') jest obj.__func__):
            # classmethod
            cls = self
        inaczej:
            cls = self.__class__
    albo_jeśli isfunction(obj):
        name = obj.__name__
        cls = _findclass(obj)
        jeśli cls jest Nic albo pobierz_atrybut(cls, name) jest nie obj:
            zwróć Nic
    albo_jeśli isbuiltin(obj):
        name = obj.__name__
        self = obj.__self__
        jeśli (isclass(self) oraz
            self.__qualname__ + '.' + name == obj.__qualname__):
            # classmethod
            cls = self
        inaczej:
            cls = self.__class__
    # Should be tested before isdatadescriptor().
    albo_jeśli jest_instancją(obj, właściwość):
        name = obj.__name__
        cls = _findclass(obj.fget)
        jeśli cls jest Nic albo pobierz_atrybut(cls, name) jest nie obj:
            zwróć Nic
    # Should be tested before ismethoddescriptor()
    albo_jeśli jest_instancją(obj, functools.cached_property):
        name = obj.attrname
        cls = _findclass(obj.func)
        jeśli cls jest Nic albo pobierz_atrybut(cls, name) jest nie obj:
            zwróć Nic
    albo_jeśli ismethoddescriptor(obj) albo isdatadescriptor(obj):
        name = obj.__name__
        cls = obj.__objclass__
        jeśli pobierz_atrybut(cls, name) jest nie obj:
            zwróć Nic
        jeśli ismemberdescriptor(obj):
            slots = pobierz_atrybut(cls, '__slots__', Nic)
            jeśli jest_instancją(slots, słownik) oraz name wewnątrz slots:
                zwróć slots[name]
    inaczej:
        zwróć Nic
    dla base wewnątrz cls.__mro__:
        spróbuj:
            doc = pobierz_atrybut(base, name).__doc__
        wyjąwszy BłądAtrybutu:
            kontynuuj
        jeśli doc jest nie Nic:
            zwróć doc
    zwróć Nic

definiuj _getowndoc(obj):
    """Get the documentation string for an object if it is not
    inherited from its class."""
    spróbuj:
        doc = obiekt.__getattribute__(obj, '__doc__')
        jeśli doc jest Nic:
            zwróć Nic
        jeśli obj jest nie rodzaj:
            typedoc = rodzaj(obj).__doc__
            jeśli jest_instancją(typedoc, tekst) oraz typedoc == doc:
                zwróć Nic
        zwróć doc
    wyjąwszy BłądAtrybutu:
        zwróć Nic

definiuj getdoc(object, *, fallback_to_class_doc=Prawda, inherit_class_doc=Prawda):
    """Get the documentation string for an object.

    All tabs are expanded to spaces.  To clean up docstrings that are
    indented to line up with blocks of code, any whitespace than can be
    uniformly removed from the second line onwards is removed."""
    jeśli fallback_to_class_doc:
        spróbuj:
            doc = object.__doc__
        wyjąwszy BłądAtrybutu:
            zwróć Nic
    inaczej:
        doc = _getowndoc(object)
    jeśli doc jest Nic:
        spróbuj:
            doc = _finddoc(object, search_in_class=inherit_class_doc)
        wyjąwszy (BłądAtrybutu, BłądTypu):
            zwróć Nic
    jeśli nie jest_instancją(doc, tekst):
        zwróć Nic
    zwróć cleandoc(doc)

definiuj cleandoc(doc):
    """Clean up indentation from docstrings.

    Any whitespace that can be uniformly removed from the second line
    onwards is removed."""
    lines = doc.expandtabs().split('\n')

    # Find minimum indentation of any non-blank lines after first line.
    margin = sys.maxsize
    dla line wewnątrz lines[1:]:
        content = długość(line.lstrip(' '))
        jeśli content:
            indent = długość(line) - content
            margin = minimum(margin, indent)
    # Remove indentation.
    jeśli lines:
        lines[0] = lines[0].lstrip(' ')
    jeśli margin < sys.maxsize:
        dla i wewnątrz zakres(1, długość(lines)):
            lines[i] = lines[i][margin:]
    # Remove any trailing or leading blank lines.
    dopóki lines oraz nie lines[-1]:
        lines.pop()
    dopóki lines oraz nie lines[0]:
        lines.pop(0)
    zwróć '\n'.join(lines)


definiuj getfile(object):
    """Work out which source or compiled file an object was defined in."""
    jeśli ismodule(object):
        jeśli pobierz_atrybut(object, '__file__', Nic):
            zwróć object.__file__
        podnieś BłądTypu('{!r} jest wbudowanym modułem'.format(object))
    jeśli isclass(object):
        jeśli ma_atrybut(object, '__module__'):
            module = sys.modules.get(object.__module__)
            jeśli pobierz_atrybut(module, '__file__', Nic):
                zwróć module.__file__
            jeśli object.__module__ == '__main__':
                podnieś BłądSystemuOperacyjnego('kod źródłowy niedostępny')
        podnieś BłądTypu('{!r} jest wbudowaną klasą'.format(object))
    jeśli ismethod(object):
        object = object.__func__
    jeśli isfunction(object):
        object = object.__code__
    jeśli istraceback(object):
        object = object.tb_frame
    jeśli isframe(object):
        object = object.f_code
    jeśli iscode(object):
        zwróć object.co_filename
    podnieś BłądTypu('oczekiwano modułu, klasy, metody, funkcji, śladu stosu, ramki stosu lub obiektu kodu, otrzymano {}'.format(
                    rodzaj(object).__name__))

definiuj getmodulename(path):
    """Return the module name for a given file, or None."""
    fname = os.path.basename(path)
    # Check for paths that look like an actual module file
    suffixes = [(-długość(suffix), suffix)
                    dla suffix wewnątrz importlib.machinery.all_suffixes()]
    suffixes.sort() # try longest suffixes first, in case they overlap
    dla neglen, suffix wewnątrz suffixes:
        jeśli fname.endswith(suffix):
            zwróć fname[:neglen]
    zwróć Nic

definiuj getsourcefile(object):
    """Return the filename that can be used to locate an object's source.
    Return None if no way can be identified to get the source.
    """
    filename = getfile(object)
    all_bytecode_suffixes = importlib.machinery.BYTECODE_SUFFIXES[:]
    jeśli którakolwiek(filename.endswith(s) dla s wewnątrz all_bytecode_suffixes):
        filename = (os.path.splitext(filename)[0] +
                    importlib.machinery.SOURCE_SUFFIXES[0])
    albo_jeśli którakolwiek(filename.endswith(s) dla s wewnątrz
                 importlib.machinery.EXTENSION_SUFFIXES):
        zwróć Nic
    albo_jeśli filename.endswith(".fwork"):
        # Apple mobile framework markers are another type of non-source file
        zwróć Nic

    # return a filename found in the linecache even if it doesn't exist on disk
    jeśli filename wewnątrz linecache.cache:
        zwróć filename
    jeśli os.path.exists(filename):
        zwróć filename
    # only return a non-existent filename if the module has a PEP 302 loader
    module = getmodule(object, filename)
    jeśli pobierz_atrybut(module, '__loader__', Nic) jest nie Nic:
        zwróć filename
    albo_jeśli pobierz_atrybut(pobierz_atrybut(module, "__spec__", Nic), "loader", Nic) jest nie Nic:
        zwróć filename

definiuj getabsfile(object, _filename=Nic):
    """Return an absolute path to the source or compiled file for an object.

    The idea is for each object to have a unique origin, so this routine
    normalizes the result as much as possible."""
    jeśli _filename jest Nic:
        _filename = getsourcefile(object) albo getfile(object)
    zwróć os.path.normcase(os.path.abspath(_filename))

modulesbyfile = {}
_filesbymodname = {}

definiuj getmodule(object, _filename=Nic):
    """Return the module an object was defined in, or None if not found."""
    jeśli ismodule(object):
        zwróć object
    jeśli ma_atrybut(object, '__module__'):
        zwróć sys.modules.get(object.__module__)

    # Try the filename to modulename cache
    jeśli _filename jest nie Nic oraz _filename wewnątrz modulesbyfile:
        zwróć sys.modules.get(modulesbyfile[_filename])
    # Try the cache again with the absolute file name
    spróbuj:
        file = getabsfile(object, _filename)
    wyjąwszy (BłądTypu, NieZnalezionoPliku):
        zwróć Nic
    jeśli file wewnątrz modulesbyfile:
        zwróć sys.modules.get(modulesbyfile[file])
    # Update the filename to module name cache and check yet again
    # Copy sys.modules in order to cope with changes while iterating
    dla modname, module wewnątrz sys.modules.copy().items():
        jeśli ismodule(module) oraz ma_atrybut(module, '__file__'):
            f = module.__file__
            jeśli f == _filesbymodname.get(modname, Nic):
                # Have already mapped this module, so skip it
                kontynuuj
            _filesbymodname[modname] = f
            f = getabsfile(module)
            # Always map to the name the module knows itself by
            modulesbyfile[f] = modulesbyfile[
                os.path.realpath(f)] = module.__name__
    jeśli file wewnątrz modulesbyfile:
        zwróć sys.modules.get(modulesbyfile[file])
    # Check the main module
    main = sys.modules['__main__']
    jeśli nie ma_atrybut(object, '__name__'):
        zwróć Nic
    jeśli ma_atrybut(main, object.__name__):
        mainobject = pobierz_atrybut(main, object.__name__)
        jeśli mainobject jest object:
            zwróć main
    # Check builtins
    builtin = sys.modules['builtins']
    jeśli ma_atrybut(builtin, object.__name__):
        builtinobject = pobierz_atrybut(builtin, object.__name__)
        jeśli builtinobject jest object:
            zwróć builtin


klasa ClassFoundException(Wyjątek):
    pomiń


definiuj findsource(object):
    """Return the entire source file and starting line number for an object.

    The argument may be a module, class, method, function, traceback, frame,
    or code object.  The source code is returned as a list of all the lines
    in the file and the line number indexes a line in that list.  An OSError
    is raised if the source code cannot be retrieved."""

    file = getsourcefile(object)
    jeśli file:
        # Invalidate cache if needed.
        linecache.checkcache(file)
    inaczej:
        file = getfile(object)
        # Allow filenames in form of "<something>" to pass through.
        # `doctest` monkeypatches `linecache` module to enable
        # inspection, so let `linecache.getlines` to be called.
        jeśli (nie (file.startswith('<') oraz file.endswith('>'))) albo file.endswith('.fwork'):
            podnieś BłądSystemuOperacyjnego('kod źródłowy niedostępny')

    module = getmodule(object, file)
    jeśli module:
        lines = linecache.getlines(file, module.__dict__)
        jeśli nie lines oraz file.startswith('<') oraz ma_atrybut(object, "__code__"):
            lines = linecache._getlines_from_code(object.__code__)
    inaczej:
        lines = linecache.getlines(file)
    jeśli nie lines:
        podnieś BłądSystemuOperacyjnego('nie udało się pobrać kodu źródłowego')

    jeśli ismodule(object):
        zwróć lines, 0

    jeśli isclass(object):
        spróbuj:
            lnum = zmienne(object)['__firstlineno__'] - 1
        wyjąwszy (BłądTypu, BłądKlucza):
            podnieś BłądSystemuOperacyjnego('kod źródłowy niedostępny')
        jeśli lnum >= długość(lines):
            podnieś BłądSystemuOperacyjnego('lineno poza zakresem')
        zwróć lines, lnum

    jeśli ismethod(object):
        object = object.__func__
    jeśli isfunction(object):
        object = object.__code__
    jeśli istraceback(object):
        object = object.tb_frame
    jeśli isframe(object):
        object = object.f_code
    jeśli iscode(object):
        jeśli nie ma_atrybut(object, 'co_firstlineno'):
            podnieś BłądSystemuOperacyjnego('nie udało się znaleźć definicji funkcji')
        lnum = object.co_firstlineno - 1
        jeśli lnum >= długość(lines):
            podnieś BłądSystemuOperacyjnego('lineno poza zakresem')
        zwróć lines, lnum
    podnieś BłądSystemuOperacyjnego('nie udało się znaleźć obiektu kodu')

definiuj getcomments(object):
    """Get lines of comments immediately preceding an object's source code.

    Returns None when source can't be found.
    """
    spróbuj:
        lines, lnum = findsource(object)
    wyjąwszy (BłądSystemuOperacyjnego, BłądTypu):
        zwróć Nic

    jeśli ismodule(object):
        # Look for a comment block at the top of the file.
        start = 0
        jeśli lines oraz lines[0][:2] == '#!': start = 1
        dopóki start < długość(lines) oraz lines[start].strip() wewnątrz ('', '#'):
            start = start + 1
        jeśli start < długość(lines) oraz lines[start][:1] == '#':
            comments = []
            end = start
            dopóki end < długość(lines) oraz lines[end][:1] == '#':
                comments.append(lines[end].expandtabs())
                end = end + 1
            zwróć ''.join(comments)

    # Look for a preceding block of comments at the same indentation.
    albo_jeśli lnum > 0:
        indent = indentsize(lines[lnum])
        end = lnum - 1
        jeśli end >= 0 oraz lines[end].lstrip()[:1] == '#' oraz \
            indentsize(lines[end]) == indent:
            comments = [lines[end].expandtabs().lstrip()]
            jeśli end > 0:
                end = end - 1
                comment = lines[end].expandtabs().lstrip()
                dopóki comment[:1] == '#' oraz indentsize(lines[end]) == indent:
                    comments[:0] = [comment]
                    end = end - 1
                    jeśli end < 0: przerwij
                    comment = lines[end].expandtabs().lstrip()
            dopóki comments oraz comments[0].strip() == '#':
                comments[:1] = []
            dopóki comments oraz comments[-1].strip() == '#':
                comments[-1:] = []
            zwróć ''.join(comments)

klasa EndOfBlock(Wyjątek): pomiń

klasa BlockFinder:
    """Provide a tokeneater() method to detect the end of a code block."""
    definiuj __init__(self):
        self.indent = 0
        self.singleline = Fałsz
        self.started = Fałsz
        self.passline = Fałsz
        self.indecorator = Fałsz
        self.last = 1
        self.body_col0 = Nic

    definiuj tokeneater(self, type, token, srowcol, erowcol, line):
        jeśli nie self.started oraz nie self.indecorator:
            jeśli type wewnątrz (tokenize.INDENT, tokenize.COMMENT, tokenize.NL):
                pomiń
            albo_jeśli token == "async":
                pomiń
            # skip any decorators
            albo_jeśli token == "@":
                self.indecorator = Prawda
            inaczej:
                # For "def" and "class" scan to the end of the block.
                # For "lambda" and generator expression scan to
                # the end of the logical line.
                self.singleline = token nie wewnątrz ("def", "class")
                self.started = Prawda
            self.passline = Prawda    # skip to the end of the line
        albo_jeśli type == tokenize.NEWLINE:
            self.passline = Fałsz   # stop skipping when a NEWLINE is seen
            self.last = srowcol[0]
            jeśli self.singleline:
                podnieś EndOfBlock
            # hitting a NEWLINE when in a decorator without args
            # ends the decorator
            jeśli self.indecorator:
                self.indecorator = Fałsz
        albo_jeśli self.passline:
            pomiń
        albo_jeśli type == tokenize.INDENT:
            jeśli self.body_col0 jest Nic oraz self.started:
                self.body_col0 = erowcol[1]
            self.indent = self.indent + 1
            self.passline = Prawda
        albo_jeśli type == tokenize.DEDENT:
            self.indent = self.indent - 1
            # the end of matching indent/dedent pairs end a block
            # (note that this only works for "def"/"class" blocks,
            #  not e.g. for "if: else:" or "try: finally:" blocks)
            jeśli self.indent <= 0:
                podnieś EndOfBlock
        albo_jeśli type == tokenize.COMMENT:
            jeśli self.body_col0 jest nie Nic oraz srowcol[1] >= self.body_col0:
                # Include comments if indented at least as much as the block
                self.last = srowcol[0]
        albo_jeśli self.indent == 0 oraz type nie wewnątrz (tokenize.COMMENT, tokenize.NL):
            # any other token on the same indentation level end the previous
            # block as well, except the pseudo-tokens COMMENT and NL.
            podnieś EndOfBlock

definiuj getblock(lines):
    """Extract the block of code at the top of the given list of lines."""
    blockfinder = BlockFinder()
    spróbuj:
        tokens = tokenize.generate_tokens(iterator(lines).__next__)
        dla _token wewnątrz tokens:
            blockfinder.tokeneater(*_token)
    wyjąwszy (EndOfBlock, BłądWcięcia):
        pomiń
    wyjąwszy BłądSkładni jako e:
        jeśli "unmatched" nie wewnątrz e.msg:
            podnieś e od Nic
        _, *_token_info = _token
        spróbuj:
            blockfinder.tokeneater(tokenize.NEWLINE, *_token_info)
        wyjąwszy (EndOfBlock, BłądWcięcia):
            pomiń
    zwróć lines[:blockfinder.last]

definiuj getsourcelines(object):
    """Return a list of source lines and starting line number for an object.

    The argument may be a module, class, method, function, traceback, frame,
    or code object.  The source code is returned as a list of the lines
    corresponding to the object and the line number indicates where in the
    original source file the first line of code was found.  An OSError is
    raised if the source code cannot be retrieved."""
    object = unwrap(object)
    lines, lnum = findsource(object)

    jeśli istraceback(object):
        object = object.tb_frame

    # for module or frame that corresponds to module, return all source lines
    jeśli (ismodule(object) albo
        (isframe(object) oraz object.f_code.co_name == "<module>")):
        zwróć lines, 0
    inaczej:
        zwróć getblock(lines[lnum:]), lnum + 1

definiuj getsource(object):
    """Return the text of the source code for an object.

    The argument may be a module, class, method, function, traceback, frame,
    or code object.  The source code is returned as a single string.  An
    OSError is raised if the source code cannot be retrieved."""
    lines, lnum = getsourcelines(object)
    zwróć ''.join(lines)

# --------------------------------------------------- class tree extraction
definiuj walktree(classes, children, parent):
    """Recursive helper function for getclasstree()."""
    results = []
    classes.sort(key=attrgetter('__module__', '__name__'))
    dla c wewnątrz classes:
        results.append((c, c.__bases__))
        jeśli c wewnątrz children:
            results.append(walktree(children[c], children, c))
    zwróć results

definiuj getclasstree(classes, unique=Fałsz):
    """Arrange the given list of classes into a hierarchy of nested lists.

    Where a nested list appears, it contains classes derived from the class
    whose entry immediately precedes the list.  Each entry is a 2-tuple
    containing a class and a tuple of its base classes.  If the 'unique'
    argument is true, exactly one entry appears in the returned structure
    for each class in the given list.  Otherwise, classes using multiple
    inheritance and their descendants will appear multiple times."""
    children = {}
    roots = []
    dla c wewnątrz classes:
        jeśli c.__bases__:
            dla parent wewnątrz c.__bases__:
                jeśli parent nie wewnątrz children:
                    children[parent] = []
                jeśli c nie wewnątrz children[parent]:
                    children[parent].append(c)
                jeśli unique oraz parent wewnątrz classes: przerwij
        albo_jeśli c nie wewnątrz roots:
            roots.append(c)
    dla parent wewnątrz children:
        jeśli parent nie wewnątrz classes:
            roots.append(parent)
    zwróć walktree(roots, children, Nic)

# ------------------------------------------------ argument list extraction
Arguments = namedtuple('Arguments', 'args, varargs, varkw')

definiuj getargs(co):
    """Get information about the arguments accepted by a code object.

    Three things are returned: (args, varargs, varkw), where
    'args' is the list of argument names. Keyword-only arguments are
    appended. 'varargs' and 'varkw' are the names of the * and **
    arguments or None."""
    jeśli nie iscode(co):
        podnieś BłądTypu('{!r} nie jest obiektem kodu'.format(co))

    names = co.co_varnames
    nargs = co.co_argcount
    nkwargs = co.co_kwonlyargcount
    args = lista(names[:nargs])
    kwonlyargs = lista(names[nargs:nargs+nkwargs])

    nargs += nkwargs
    varargs = Nic
    jeśli co.co_flags & CO_VARARGS:
        varargs = co.co_varnames[nargs]
        nargs = nargs + 1
    varkw = Nic
    jeśli co.co_flags & CO_VARKEYWORDS:
        varkw = co.co_varnames[nargs]
    zwróć Arguments(args + kwonlyargs, varargs, varkw)


FullArgSpec = namedtuple('FullArgSpec',
    'args, varargs, varkw, defaults, kwonlyargs, kwonlydefaults, annotations')

definiuj getfullargspec(func, *, annotation_format=Format.VALUE):
    """Get the names and default values of a callable object's parameters.

    A FullArgSpec namedtuple is returned, which has the following attributes:
    'args' is a list of the parameter names.
    'varargs' and 'varkw' are the names of the * and ** parameters or None.
    'defaults' is an n-tuple of the default values of the last n parameters.
    'kwonlyargs' is a list of keyword-only parameter names.
    'kwonlydefaults' is a dictionary mapping names from kwonlyargs to defaults.
    'annotations' is a dictionary mapping parameter names to annotations.

    The *annotation_format* parameter controls the format of the annotations.
    See the annotationlib documentation for details.

    Notable differences from inspect.signature():
      - the "self" parameter is always reported, even for bound methods
      - wrapper chains defined by __wrapped__ *not* unwrapped automatically
    """
    spróbuj:
        # Re: `skip_bound_arg=False`
        #
        # There is a notable difference in behaviour between getfullargspec
        # and Signature: the former always returns 'self' parameter for bound
        # methods, whereas the Signature always shows the actual calling
        # signature of the passed object.
        #
        # To simulate this behaviour, we "unbind" bound methods, to trick
        # inspect.signature to always return their first parameter ("self",
        # usually)

        # Re: `follow_wrapper_chains=False`
        #
        # getfullargspec() historically ignored __wrapped__ attributes,
        # so we ensure that remains the case in 3.3+

        sig = _signature_from_callable(func,
                                       follow_wrapper_chains=Fałsz,
                                       skip_bound_arg=Fałsz,
                                       sigcls=Signature,
                                       eval_str=Fałsz,
                                       annotation_format=annotation_format)
    wyjąwszy Wyjątek jako ex:
        # Most of the times 'signature' will raise ValueError.
        # But, it can also raise AttributeError, and, maybe something
        # else. So to be fully backwards compatible, we catch all
        # possible exceptions here, and reraise a TypeError.
        podnieś BłądTypu('nieobsługiwany wywoływalny') od ex

    args = []
    varargs = Nic
    varkw = Nic
    posonlyargs = []
    kwonlyargs = []
    annotations = {}
    defaults = ()
    kwdefaults = {}

    jeśli sig.return_annotation jest nie sig.empty:
        annotations['return'] = sig.return_annotation

    dla param wewnątrz sig.parameters.values():
        kind = param.kind
        name = param.name

        jeśli kind jest _POSITIONAL_ONLY:
            posonlyargs.append(name)
            jeśli param.default jest nie param.empty:
                defaults += (param.default,)
        albo_jeśli kind jest _POSITIONAL_OR_KEYWORD:
            args.append(name)
            jeśli param.default jest nie param.empty:
                defaults += (param.default,)
        albo_jeśli kind jest _VAR_POSITIONAL:
            varargs = name
        albo_jeśli kind jest _KEYWORD_ONLY:
            kwonlyargs.append(name)
            jeśli param.default jest nie param.empty:
                kwdefaults[name] = param.default
        albo_jeśli kind jest _VAR_KEYWORD:
            varkw = name

        jeśli param.annotation jest nie param.empty:
            annotations[name] = param.annotation

    jeśli nie kwdefaults:
        # compatibility with 'func.__kwdefaults__'
        kwdefaults = Nic

    jeśli nie defaults:
        # compatibility with 'func.__defaults__'
        defaults = Nic

    zwróć FullArgSpec(posonlyargs + args, varargs, varkw, defaults,
                       kwonlyargs, kwdefaults, annotations)


ArgInfo = namedtuple('ArgInfo', 'args varargs keywords locals')

definiuj getargvalues(frame):
    """Get information about arguments passed into a particular frame.

    A tuple of four things is returned: (args, varargs, varkw, locals).
    'args' is a list of the argument names.
    'varargs' and 'varkw' are the names of the * and ** arguments or None.
    'locals' is the locals dictionary of the given frame."""
    args, varargs, varkw = getargs(frame.f_code)
    zwróć ArgInfo(args, varargs, varkw, frame.f_locals)

definiuj formatannotation(annotation, base_module=Nic, *, quote_annotation_strings=Prawda):
    jeśli nie quote_annotation_strings oraz jest_instancją(annotation, tekst):
        zwróć annotation
    jeśli pobierz_atrybut(annotation, '__module__', Nic) == 'typing':
        definiuj repl(match):
            text = match.group()
            zwróć text.removeprefix('typing.')
        zwróć re.sub(r'[\w\.]+', repl, reprezentacja(annotation))
    jeśli jest_instancją(annotation, types.GenericAlias):
        zwróć tekst(annotation)
    jeśli jest_instancją(annotation, rodzaj):
        jeśli annotation.__module__ wewnątrz ('builtins', base_module):
            zwróć annotation.__qualname__
        zwróć annotation.__module__+'.'+annotation.__qualname__
    jeśli jest_instancją(annotation, ForwardRef):
        zwróć annotation.__forward_arg__
    zwróć reprezentacja(annotation)

definiuj formatannotationrelativeto(object):
    module = pobierz_atrybut(object, '__module__', Nic)
    definiuj _formatannotation(annotation):
        zwróć formatannotation(annotation, module)
    zwróć _formatannotation


definiuj formatargvalues(args, varargs, varkw, locals,
                    formatarg=tekst,
                    formatvarargs=lambda name: '*' + name,
                    formatvarkw=lambda name: '**' + name,
                    formatvalue=lambda value: '=' + reprezentacja(value)):
    """Format an argument spec from the 4 values returned by getargvalues.

    The first four arguments are (args, varargs, varkw, locals).  The
    next four arguments are the corresponding optional formatting functions
    that are called to turn names and values into strings.  The ninth
    argument is an optional function to format the sequence of arguments."""
    definiuj convert(name, locals=locals,
                formatarg=formatarg, formatvalue=formatvalue):
        zwróć formatarg(name) + formatvalue(locals[name])
    specs = []
    dla i wewnątrz zakres(długość(args)):
        specs.append(convert(args[i]))
    jeśli varargs:
        specs.append(formatvarargs(varargs) + formatvalue(locals[varargs]))
    jeśli varkw:
        specs.append(formatvarkw(varkw) + formatvalue(locals[varkw]))
    zwróć '(' + ', '.join(specs) + ')'

definiuj _missing_arguments(f_name, argnames, pos, values):
    names = [reprezentacja(name) dla name wewnątrz argnames jeśli name nie wewnątrz values]
    missing = długość(names)
    jeśli missing == 1:
        s = names[0]
    albo_jeśli missing == 2:
        s = "{} and {}".format(*names)
    inaczej:
        tail = ", {} and {}".format(*names[-2:])
        usuń names[-2:]
        s = ", ".join(names) + tail
    podnieś BłądTypu("%s() brakuje %i wymaganych argumentów typu %s%s: %s" %
                    (f_name, missing,
                      "positional" jeśli pos inaczej "keyword-only",
                      "" jeśli missing == 1 inaczej "s", s))

definiuj _too_many(f_name, args, kwonly, varargs, defcount, given, values):
    atleast = długość(args) - defcount
    kwonly_given = długość([arg dla arg wewnątrz kwonly jeśli arg wewnątrz values])
    jeśli varargs:
        plural = atleast != 1
        sig = "at least %d" % (atleast,)
    albo_jeśli defcount:
        plural = Prawda
        sig = "from %d to %d" % (atleast, długość(args))
    inaczej:
        plural = długość(args) != 1
        sig = tekst(długość(args))
    kwonly_sig = ""
    jeśli kwonly_given:
        msg = " positional argument%s (and %d keyword-only argument%s)"
        kwonly_sig = (msg % ("s" jeśli given != 1 inaczej "", kwonly_given,
                             "s" jeśli kwonly_given != 1 inaczej ""))
    podnieś BłądTypu("%s() takes %s positional argument%s but %d%s %s given" %
            (f_name, sig, "s" jeśli plural inaczej "", given, kwonly_sig,
             "was" jeśli given == 1 oraz nie kwonly_given inaczej "were"))

definiuj getcallargs(func, /, *positional, **named):
    """Get the mapping of arguments to values.

    A dict is returned, with keys the function argument names (including the
    names of the * and ** arguments, if any), and values the respective bound
    values from 'positional' and 'named'."""
    spec = getfullargspec(func)
    args, varargs, varkw, defaults, kwonlyargs, kwonlydefaults, ann = spec
    f_name = func.__name__
    arg2value = {}


    jeśli ismethod(func) oraz func.__self__ jest nie Nic:
        # implicit 'self' (or 'cls' for classmethods) argument
        positional = (func.__self__,) + positional
    num_pos = długość(positional)
    num_args = długość(args)
    num_defaults = długość(defaults) jeśli defaults inaczej 0

    n = minimum(num_pos, num_args)
    dla i wewnątrz zakres(n):
        arg2value[args[i]] = positional[i]
    jeśli varargs:
        arg2value[varargs] = krotka(positional[n:])
    possible_kwargs = zbiór(args + kwonlyargs)
    jeśli varkw:
        arg2value[varkw] = {}
    dla kw, value wewnątrz named.items():
        jeśli kw nie wewnątrz possible_kwargs:
            jeśli nie varkw:
                podnieś BłądTypu("%s() otrzymał nieoczekiwany argument nazwany %r" %
                                (f_name, kw))
            arg2value[varkw][kw] = value
            kontynuuj
        jeśli kw wewnątrz arg2value:
            podnieś BłądTypu("%s() otrzymał wiele wartości dla argumentu %r" %
                            (f_name, kw))
        arg2value[kw] = value
    jeśli num_pos > num_args oraz nie varargs:
        _too_many(f_name, args, kwonlyargs, varargs, num_defaults,
                   num_pos, arg2value)
    jeśli num_pos < num_args:
        req = args[:num_args - num_defaults]
        dla arg wewnątrz req:
            jeśli arg nie wewnątrz arg2value:
                _missing_arguments(f_name, req, Prawda, arg2value)
        dla i, arg wewnątrz wylicz(args[num_args - num_defaults:]):
            jeśli arg nie wewnątrz arg2value:
                arg2value[arg] = defaults[i]
    missing = 0
    dla kwarg wewnątrz kwonlyargs:
        jeśli kwarg nie wewnątrz arg2value:
            jeśli kwonlydefaults oraz kwarg wewnątrz kwonlydefaults:
                arg2value[kwarg] = kwonlydefaults[kwarg]
            inaczej:
                missing += 1
    jeśli missing:
        _missing_arguments(f_name, kwonlyargs, Fałsz, arg2value)
    zwróć arg2value

ClosureVars = namedtuple('ClosureVars', 'nonlocals globals builtins unbound')

definiuj getclosurevars(func):
    """
    Get the mapping of free variables to their current values.

    Returns a named tuple of dicts mapping the current nonlocal, global
    and builtin references as seen by the body of the function. A final
    set of unbound names that could not be resolved is also provided.
    """

    jeśli ismethod(func):
        func = func.__func__

    jeśli nie isfunction(func):
        podnieś BłądTypu("{!r} nie jest funkcją Pythona".format(func))

    code = func.__code__
    # Nonlocal references are named in co_freevars and resolved
    # by looking them up in __closure__ by positional index
    jeśli func.__closure__ jest Nic:
        nonlocal_vars = {}
    inaczej:
        nonlocal_vars = {
            var : cell.cell_contents
            dla var, cell wewnątrz spakuj(code.co_freevars, func.__closure__)
       }

    # Global and builtin references are named in co_names and resolved
    # by looking them up in __globals__ or __builtins__
    global_ns = func.__globals__
    builtin_ns = global_ns.get("__builtins__", builtins.__dict__)
    jeśli ismodule(builtin_ns):
        builtin_ns = builtin_ns.__dict__
    global_vars = {}
    builtin_vars = {}
    unbound_names = zbiór()
    global_names = zbiór()
    dla instruction wewnątrz dis.get_instructions(code):
        opname = instruction.opname
        name = instruction.argval
        jeśli opname == "LOAD_ATTR":
            unbound_names.add(name)
        albo_jeśli opname == "LOAD_GLOBAL":
            global_names.add(name)
    dla name wewnątrz global_names:
        spróbuj:
            global_vars[name] = global_ns[name]
        wyjąwszy BłądKlucza:
            spróbuj:
                builtin_vars[name] = builtin_ns[name]
            wyjąwszy BłądKlucza:
                unbound_names.add(name)

    zwróć ClosureVars(nonlocal_vars, global_vars,
                       builtin_vars, unbound_names)

# -------------------------------------------------- stack frame extraction

_Traceback = namedtuple('_Traceback', 'filename lineno function code_context index')

klasa Traceback(_Traceback):
    definiuj __new__(cls, filename, lineno, function, code_context, index, *, positions=Nic):
        instance = nadklasa().__new__(cls, filename, lineno, function, code_context, index)
        instance.positions = positions
        zwróć instance

    definiuj __repr__(self):
        zwróć ('Traceback(filename={!r}, lineno={!r}, function={!r}, '
               'code_context={!r}, index={!r}, positions={!r})'.format(
                self.filename, self.lineno, self.function, self.code_context,
                self.index, self.positions))

definiuj _get_code_position_from_tb(tb):
    code, instruction_index = tb.tb_frame.f_code, tb.tb_lasti
    zwróć _get_code_position(code, instruction_index)

definiuj _get_code_position(code, instruction_index):
    jeśli instruction_index < 0:
        zwróć (Nic, Nic, Nic, Nic)
    positions_gen = code.co_positions()
    # The nth entry in code.co_positions() corresponds to instruction (2*n)th since Python 3.10+
    zwróć następny(itertools.islice(positions_gen, instruction_index // 2, Nic))

definiuj getframeinfo(frame, context=1):
    """Get information about a frame or traceback object.

    A tuple of five things is returned: the filename, the line number of
    the current line, the function name, a list of lines of context from
    the source code, and the index of the current line within that list.
    The optional second argument specifies the number of lines of context
    to return, which are centered around the current line."""
    jeśli istraceback(frame):
        positions = _get_code_position_from_tb(frame)
        lineno = frame.tb_lineno
        frame = frame.tb_frame
    inaczej:
        lineno = frame.f_lineno
        positions = _get_code_position(frame.f_code, frame.f_lasti)

    jeśli positions[0] jest Nic:
        frame, *positions = (frame, lineno, *positions[1:])
    inaczej:
        frame, *positions = (frame, *positions)

    lineno = positions[0]

    jeśli nie isframe(frame):
        podnieś BłądTypu('{!r} nie jest obiektem ramki stosu ani śladu stosu'.format(frame))

    filename = getsourcefile(frame) albo getfile(frame)
    jeśli context > 0:
        start = lineno - 1 - context//2
        spróbuj:
            lines, lnum = findsource(frame)
        wyjąwszy BłądSystemuOperacyjnego:
            lines = index = Nic
        inaczej:
            start = maksimum(0, minimum(start, długość(lines) - context))
            lines = lines[start:start+context]
            index = lineno - 1 - start
    inaczej:
        lines = index = Nic

    zwróć Traceback(filename, lineno, frame.f_code.co_name, lines,
                     index, positions=dis.Positions(*positions))

definiuj getlineno(frame):
    """Get the line number from a frame object, allowing for optimization."""
    zwróć frame.f_lineno

_FrameInfo = namedtuple('_FrameInfo', ('frame',) + Traceback._fields)
klasa FrameInfo(_FrameInfo):
    definiuj __new__(cls, frame, filename, lineno, function, code_context, index, *, positions=Nic):
        instance = nadklasa().__new__(cls, frame, filename, lineno, function, code_context, index)
        instance.positions = positions
        zwróć instance

    definiuj __repr__(self):
        zwróć ('FrameInfo(frame={!r}, filename={!r}, lineno={!r}, function={!r}, '
               'code_context={!r}, index={!r}, positions={!r})'.format(
                self.frame, self.filename, self.lineno, self.function,
                self.code_context, self.index, self.positions))

definiuj getouterframes(frame, context=1):
    """Get a list of records for a frame and all higher (calling) frames.

    Each record contains a frame object, filename, line number, function
    name, a list of lines of context, and index within the context."""
    framelist = []
    dopóki frame:
        traceback_info = getframeinfo(frame, context)
        frameinfo = (frame,) + traceback_info
        framelist.append(FrameInfo(*frameinfo, positions=traceback_info.positions))
        frame = frame.f_back
    zwróć framelist

definiuj getinnerframes(tb, context=1):
    """Get a list of records for a traceback's frame and all lower frames.

    Each record contains a frame object, filename, line number, function
    name, a list of lines of context, and index within the context."""
    framelist = []
    dopóki tb:
        traceback_info = getframeinfo(tb, context)
        frameinfo = (tb.tb_frame,) + traceback_info
        framelist.append(FrameInfo(*frameinfo, positions=traceback_info.positions))
        tb = tb.tb_next
    zwróć framelist

definiuj currentframe():
    """Return the frame of the caller or None if this is not possible."""
    zwróć sys._getframe(1) jeśli ma_atrybut(sys, "_getframe") inaczej Nic

definiuj stack(context=1):
    """Return a list of records for the stack above the caller's frame."""
    zwróć getouterframes(sys._getframe(1), context)

definiuj trace(context=1):
    """Return a list of records for the stack below the current exception."""
    exc = sys.exception()
    tb = Nic jeśli exc jest Nic inaczej exc.__traceback__
    zwróć getinnerframes(tb, context)


# ------------------------------------------------ static version of getattr

_sentinel = obiekt()
_static_getmro = rodzaj.__dict__['__mro__'].__get__
_get_dunder_dict_of_class = rodzaj.__dict__["__dict__"].__get__


definiuj _check_instance(obj, attr):
    instance_dict = {}
    spróbuj:
        instance_dict = obiekt.__getattribute__(obj, "__dict__")
    wyjąwszy BłądAtrybutu:
        pomiń
    zwróć słownik.get(instance_dict, attr, _sentinel)


definiuj _check_class(klass, attr):
    dla entry wewnątrz _static_getmro(klass):
        jeśli _shadowed_dict(rodzaj(entry)) jest _sentinel oraz attr wewnątrz entry.__dict__:
            zwróć entry.__dict__[attr]
    zwróć _sentinel


@functools.lru_cache()
definiuj _shadowed_dict_from_weakref_mro_tuple(*weakref_mro):
    dla weakref_entry wewnątrz weakref_mro:
        # Normally we'd have to check whether the result of weakref_entry()
        # is None here, in case the object the weakref is pointing to has died.
        # In this specific case, however, we know that the only caller of this
        # function is `_shadowed_dict()`, and that therefore this weakref is
        # guaranteed to point to an object that is still alive.
        entry = weakref_entry()
        dunder_dict = _get_dunder_dict_of_class(entry)
        jeśli '__dict__' wewnątrz dunder_dict:
            class_dict = dunder_dict['__dict__']
            jeśli nie (rodzaj(class_dict) jest types.GetSetDescriptorType oraz
                    class_dict.__name__ == "__dict__" oraz
                    (class_dict.__objclass__ jest obiekt albo
                     class_dict.__objclass__ jest entry)):
                zwróć class_dict
    zwróć _sentinel


definiuj _shadowed_dict(klass):
    # gh-118013: the inner function here is decorated with lru_cache for
    # performance reasons, *but* make sure not to pass strong references
    # to the items in the mro. Doing so can lead to unexpected memory
    # consumption in cases where classes are dynamically created and
    # destroyed, and the dynamically created classes happen to be the only
    # objects that hold strong references to other objects that take up a
    # significant amount of memory.
    zwróć _shadowed_dict_from_weakref_mro_tuple(
        *[make_weakref(entry) dla entry wewnątrz _static_getmro(klass)]
    )


definiuj getattr_static(obj, attr, default=_sentinel):
    """Retrieve attributes without triggering dynamic lookup via the
       descriptor protocol,  __getattr__ or __getattribute__.

       Note: this function may not be able to retrieve all attributes
       that getattr can fetch (like dynamically created attributes)
       and may find attributes that getattr can't (like descriptors
       that raise AttributeError). It can also return descriptor objects
       instead of instance members in some cases. See the
       documentation for details.
    """
    instance_result = _sentinel

    objtype = rodzaj(obj)
    jeśli rodzaj nie wewnątrz _static_getmro(objtype):
        klass = objtype
        dict_attr = _shadowed_dict(klass)
        jeśli (dict_attr jest _sentinel albo
            rodzaj(dict_attr) jest types.MemberDescriptorType):
            instance_result = _check_instance(obj, attr)
    inaczej:
        klass = obj

    klass_result = _check_class(klass, attr)

    jeśli instance_result jest nie _sentinel oraz klass_result jest nie _sentinel:
        jeśli _check_class(rodzaj(klass_result), "__get__") jest nie _sentinel oraz (
            _check_class(rodzaj(klass_result), "__set__") jest nie _sentinel
            albo _check_class(rodzaj(klass_result), "__delete__") jest nie _sentinel
        ):
            zwróć klass_result

    jeśli instance_result jest nie _sentinel:
        zwróć instance_result
    jeśli klass_result jest nie _sentinel:
        zwróć klass_result

    jeśli obj jest klass:
        # for types we check the metaclass too
        dla entry wewnątrz _static_getmro(rodzaj(klass)):
            jeśli (
                _shadowed_dict(rodzaj(entry)) jest _sentinel
                oraz attr wewnątrz entry.__dict__
            ):
                zwróć entry.__dict__[attr]
    jeśli default jest nie _sentinel:
        zwróć default
    podnieś BłądAtrybutu(attr)


# ------------------------------------------------ generator introspection

GEN_CREATED = 'GEN_CREATED'
GEN_RUNNING = 'GEN_RUNNING'
GEN_SUSPENDED = 'GEN_SUSPENDED'
GEN_CLOSED = 'GEN_CLOSED'

definiuj getgeneratorstate(generator):
    """Get current state of a generator-iterator.

    Possible states are:
      GEN_CREATED: Waiting to start execution.
      GEN_RUNNING: Currently being executed by the interpreter.
      GEN_SUSPENDED: Currently suspended at a yield expression.
      GEN_CLOSED: Execution has completed.
    """
    zwróć generator.gi_state


definiuj getgeneratorlocals(generator):
    """
    Get the mapping of generator local variables to their current values.

    A dict is returned, with the keys the local variable names and values the
    bound values."""

    jeśli nie isgenerator(generator):
        podnieś BłądTypu("{!r} nie jest generatorem Pythona".format(generator))

    frame = pobierz_atrybut(generator, "gi_frame", Nic)
    jeśli frame jest nie Nic:
        zwróć generator.gi_frame.f_locals
    inaczej:
        zwróć {}


# ------------------------------------------------ coroutine introspection

CORO_CREATED = 'CORO_CREATED'
CORO_RUNNING = 'CORO_RUNNING'
CORO_SUSPENDED = 'CORO_SUSPENDED'
CORO_CLOSED = 'CORO_CLOSED'

definiuj getcoroutinestate(coroutine):
    """Get current state of a coroutine object.

    Possible states are:
      CORO_CREATED: Waiting to start execution.
      CORO_RUNNING: Currently being executed by the interpreter.
      CORO_SUSPENDED: Currently suspended at an await expression.
      CORO_CLOSED: Execution has completed.
    """
    zwróć coroutine.cr_state


definiuj getcoroutinelocals(coroutine):
    """
    Get the mapping of coroutine local variables to their current values.

    A dict is returned, with the keys the local variable names and values the
    bound values."""
    frame = pobierz_atrybut(coroutine, "cr_frame", Nic)
    jeśli frame jest nie Nic:
        zwróć frame.f_locals
    inaczej:
        zwróć {}


# ----------------------------------- asynchronous generator introspection

AGEN_CREATED = 'AGEN_CREATED'
AGEN_RUNNING = 'AGEN_RUNNING'
AGEN_SUSPENDED = 'AGEN_SUSPENDED'
AGEN_CLOSED = 'AGEN_CLOSED'


definiuj getasyncgenstate(agen):
    """Get current state of an asynchronous generator object.

    Possible states are:
      AGEN_CREATED: Waiting to start execution.
      AGEN_RUNNING: Currently being executed by the interpreter.
      AGEN_SUSPENDED: Currently suspended at a yield expression.
      AGEN_CLOSED: Execution has completed.
    """
    zwróć agen.ag_state


definiuj getasyncgenlocals(agen):
    """
    Get the mapping of asynchronous generator local variables to their current
    values.

    A dict is returned, with the keys the local variable names and values the
    bound values."""

    jeśli nie isasyncgen(agen):
        podnieś BłądTypu(f"{agen!r} nie jest generatorem asynchronicznym Pythona")

    frame = pobierz_atrybut(agen, "ag_frame", Nic)
    jeśli frame jest nie Nic:
        zwróć agen.ag_frame.f_locals
    inaczej:
        zwróć {}


###############################################################################
### Function Signature Object (PEP 362)
###############################################################################


_NonUserDefinedCallables = (types.WrapperDescriptorType,
                            types.MethodWrapperType,
                            types.ClassMethodDescriptorType,
                            types.BuiltinFunctionType)


definiuj _signature_get_user_defined_method(cls, method_name, *, follow_wrapper_chains=Prawda):
    """Private helper. Checks if ``cls`` has an attribute
    named ``method_name`` and returns it only if it is a
    pure python function.
    """
    jeśli method_name == '__new__':
        meth = pobierz_atrybut(cls, method_name, Nic)
    inaczej:
        meth = getattr_static(cls, method_name, Nic)
    jeśli meth jest Nic:
        zwróć Nic

    # NOTE: The meth may wraps a non-user-defined callable.
    # In this case, we treat the meth as non-user-defined callable too.
    # (e.g. cls.__new__ generated by @warnings.deprecated)
    unwrapped_meth = Nic
    jeśli follow_wrapper_chains:
        unwrapped_meth = unwrap(meth, stop=(lambda m: ma_atrybut(m, "__signature__")
                                  albo _signature_is_builtin(m)))

    jeśli (jest_instancją(meth, _NonUserDefinedCallables)
          albo jest_instancją(unwrapped_meth, _NonUserDefinedCallables)):
        # Once '__signature__' will be added to 'C'-level
        # callables, this check won't be necessary
        zwróć Nic
    jeśli method_name != '__new__':
        meth = _descriptor_get(meth, cls)
    zwróć meth


definiuj _signature_get_partial(wrapped_sig, partial, extra_args=()):
    """Private helper to calculate how 'wrapped_sig' signature will
    look like after applying a 'functools.partial' object (or alike)
    on it.
    """

    old_params = wrapped_sig.parameters
    new_params = OrderedDict(old_params.items())

    partial_args = partial.args albo ()
    partial_keywords = partial.keywords albo {}

    jeśli extra_args:
        partial_args = extra_args + partial_args

    spróbuj:
        ba = wrapped_sig.bind_partial(*partial_args, **partial_keywords)
    wyjąwszy BłądTypu jako ex:
        msg = 'partial object {!r} has incorrect arguments'.format(partial)
        podnieś BłądWartości(msg) od ex


    transform_to_kwonly = Fałsz
    dla param_name, param wewnątrz old_params.items():
        spróbuj:
            arg_value = ba.arguments[param_name]
        wyjąwszy BłądKlucza:
            pomiń
        inaczej:
            jeśli param.kind jest _POSITIONAL_ONLY:
                # If positional-only parameter is bound by partial,
                # it effectively disappears from the signature
                # However, if it is a Placeholder it is not removed
                # And also looses default value
                jeśli arg_value jest functools.Placeholder:
                    new_params[param_name] = param.replace(default=_empty)
                inaczej:
                    new_params.pop(param_name)
                kontynuuj

            jeśli param.kind jest _POSITIONAL_OR_KEYWORD:
                jeśli param_name wewnątrz partial_keywords:
                    # This means that this parameter, and all parameters
                    # after it should be keyword-only (and var-positional
                    # should be removed). Here's why. Consider the following
                    # function:
                    #     foo(a, b, *args, c):
                    #         pass
                    #
                    # "partial(foo, a='spam')" will have the following
                    # signature: "(*, a='spam', b, c)". Because attempting
                    # to call that partial with "(10, 20)" arguments will
                    # raise a TypeError, saying that "a" argument received
                    # multiple values.
                    transform_to_kwonly = Prawda
                    # Set the new default value
                    new_params[param_name] = param.replace(default=arg_value)
                inaczej:
                    # was passed as a positional argument
                    # Do not pop if it is a Placeholder
                    #   also change kind to positional only
                    #   and remove default
                    jeśli arg_value jest functools.Placeholder:
                        new_param = param.replace(
                            kind=_POSITIONAL_ONLY,
                            default=_empty
                        )
                        new_params[param_name] = new_param
                    inaczej:
                        new_params.pop(param_name)
                    kontynuuj

            jeśli param.kind jest _KEYWORD_ONLY:
                # Set the new default value
                new_params[param_name] = param.replace(default=arg_value)

        jeśli transform_to_kwonly:
            zapewnij param.kind jest nie _POSITIONAL_ONLY

            jeśli param.kind jest _POSITIONAL_OR_KEYWORD:
                new_param = new_params[param_name].replace(kind=_KEYWORD_ONLY)
                new_params[param_name] = new_param
                new_params.move_to_end(param_name)
            albo_jeśli param.kind wewnątrz (_KEYWORD_ONLY, _VAR_KEYWORD):
                new_params.move_to_end(param_name)
            albo_jeśli param.kind jest _VAR_POSITIONAL:
                new_params.pop(param.name)

    zwróć wrapped_sig.replace(parameters=new_params.values())


definiuj _signature_bound_method(sig):
    """Private helper to transform signatures for unbound
    functions to bound methods.
    """

    params = krotka(sig.parameters.values())

    jeśli nie params albo params[0].kind wewnątrz (_VAR_KEYWORD, _KEYWORD_ONLY):
        podnieś BłądWartości('nieprawidłowa sygnatura metody')

    kind = params[0].kind
    jeśli kind wewnątrz (_POSITIONAL_OR_KEYWORD, _POSITIONAL_ONLY):
        # Drop first parameter:
        # '(p1, p2[, ...])' -> '(p2[, ...])'
        params = params[1:]
    inaczej:
        jeśli kind jest nie _VAR_POSITIONAL:
            # Unless we add a new parameter type we never
            # get here
            podnieś BłądWartości('nieprawidłowy typ argumentu')
        # It's a var-positional parameter.
        # Do nothing. '(*args[, ...])' -> '(*args[, ...])'

    zwróć sig.replace(parameters=params)


definiuj _signature_is_builtin(obj):
    """Private helper to test if `obj` is a callable that might
    support Argument Clinic's __text_signature__ protocol.
    """
    zwróć (isbuiltin(obj) albo
            ismethoddescriptor(obj) albo
            jest_instancją(obj, _NonUserDefinedCallables) albo
            # Can't test 'isinstance(type)' here, as it would
            # also be True for regular python classes.
            # Can't use the `in` operator here, as it would
            # invoke the custom __eq__ method.
            obj jest rodzaj albo obj jest obiekt)


definiuj _signature_is_functionlike(obj):
    """Private helper to test if `obj` is a duck type of FunctionType.
    A good example of such objects are functions compiled with
    Cython, which have all attributes that a pure Python function
    would have, but have their code statically compiled.
    """

    jeśli nie wywoływalny(obj) albo isclass(obj):
        # All function-like objects are obviously callables,
        # and not classes.
        zwróć Fałsz

    name = pobierz_atrybut(obj, '__name__', Nic)
    code = pobierz_atrybut(obj, '__code__', Nic)
    defaults = pobierz_atrybut(obj, '__defaults__', _void) # Important to use _void ...
    kwdefaults = pobierz_atrybut(obj, '__kwdefaults__', _void) # ... and not None here

    zwróć (jest_instancją(code, types.CodeType) oraz
            jest_instancją(name, tekst) oraz
            (defaults jest Nic albo jest_instancją(defaults, krotka)) oraz
            (kwdefaults jest Nic albo jest_instancją(kwdefaults, słownik)))


definiuj _signature_strip_non_python_syntax(signature):
    """
    Private helper function. Takes a signature in Argument Clinic's
    extended signature format.

    Returns a tuple of two things:
      * that signature re-rendered in standard Python syntax, and
      * the index of the "self" parameter (generally 0), or None if
        the function does not have a "self" parameter.
    """

    jeśli nie signature:
        zwróć signature, Nic

    self_parameter = Nic

    lines = [l.encode('ascii') dla l wewnątrz signature.split('\n') jeśli l]
    generator = iterator(lines).__next__
    token_stream = tokenize.tokenize(generator)

    text = []
    add = text.append

    current_parameter = 0
    OP = token.OP

    # token stream always starts with ENCODING token, skip it
    t = następny(token_stream)
    zapewnij t.type == tokenize.ENCODING

    dla t wewnątrz token_stream:
        type, string = t.type, t.string

        jeśli type == OP:
            jeśli string == ',':
                current_parameter += 1

        jeśli (type == OP) oraz (string == '$'):
            zapewnij self_parameter jest Nic
            self_parameter = current_parameter
            kontynuuj

        add(string)
        jeśli (string == ','):
            add(' ')
    clean_signature = ''.join(text).strip().replace("\n", "")
    zwróć clean_signature, self_parameter


definiuj _signature_fromstr(cls, obj, s, skip_bound_arg=Prawda):
    """Private helper to parse content of '__text_signature__'
    and return a Signature based on it.
    """
    Parameter = cls._parameter_cls

    clean_signature, self_parameter = _signature_strip_non_python_syntax(s)

    program = "def foo" + clean_signature + ": pass"

    spróbuj:
        module = ast.parse(program)
    wyjąwszy BłądSkładni:
        module = Nic

    jeśli nie jest_instancją(module, ast.Module):
        podnieś BłądWartości("wbudowany obiekt {!r} ma nieprawidłową sygnaturę".format(obj))

    f = module.body[0]

    parameters = []
    empty = Parameter.empty

    module = Nic
    module_dict = {}

    module_name = pobierz_atrybut(obj, '__module__', Nic)
    jeśli nie module_name:
        objclass = pobierz_atrybut(obj, '__objclass__', Nic)
        module_name = pobierz_atrybut(objclass, '__module__', Nic)

    jeśli module_name:
        module = sys.modules.get(module_name, Nic)
        jeśli module:
            module_dict = module.__dict__
    sys_module_dict = sys.modules.copy()

    definiuj parse_name(node):
        zapewnij jest_instancją(node, ast.arg)
        jeśli node.annotation jest nie Nic:
            podnieś BłądWartości("Adnotacje nie są obecnie obsługiwane")
        zwróć node.arg

    definiuj wrap_value(s):
        spróbuj:
            value = oblicz(s, module_dict)
        wyjąwszy BłądNazwy:
            spróbuj:
                value = oblicz(s, sys_module_dict)
            wyjąwszy BłądNazwy:
                podnieś BłądWartości

        jeśli jest_instancją(value, (tekst, liczba_całkowita, liczba_zmiennoprzecinkowa, bajty, logiczna, rodzaj(Nic),
                              wartownik)):
            zwróć ast.Constant(value)
        podnieś BłądWartości

    klasa RewriteSymbolics(ast.NodeTransformer):
        definiuj visit_Attribute(self, node):
            a = []
            n = node
            dopóki jest_instancją(n, ast.Attribute):
                a.append(n.attr)
                n = n.value
            jeśli nie jest_instancją(n, ast.Name):
                podnieś BłądWartości
            a.append(n.id)
            value = ".".join(odwróć(a))
            zwróć wrap_value(value)

        definiuj visit_Name(self, node):
            jeśli nie jest_instancją(node.ctx, ast.Load):
                podnieś BłądWartości()
            zwróć wrap_value(node.id)

        definiuj visit_BinOp(self, node):
            # Support constant folding of a couple simple binary operations
            # commonly used to define default values in text signatures
            left = self.visit(node.left)
            right = self.visit(node.right)
            jeśli nie jest_instancją(left, ast.Constant) albo nie jest_instancją(right, ast.Constant):
                podnieś BłądWartości
            jeśli jest_instancją(node.op, ast.Add):
                zwróć ast.Constant(left.value + right.value)
            albo_jeśli jest_instancją(node.op, ast.Sub):
                zwróć ast.Constant(left.value - right.value)
            albo_jeśli jest_instancją(node.op, ast.BitOr):
                zwróć ast.Constant(left.value | right.value)
            podnieś BłądWartości

    definiuj p(name_node, default_node, default=empty):
        name = parse_name(name_node)
        jeśli default_node oraz default_node jest nie _empty:
            spróbuj:
                default_node = RewriteSymbolics().visit(default_node)
                default = ast.literal_eval(default_node)
            wyjąwszy BłądWartości:
                podnieś BłądWartości("wbudowany obiekt {!r} ma nieprawidłową sygnaturę".format(obj)) od Nic
        parameters.append(Parameter(name, kind, default=default, annotation=empty))

    # non-keyword-only parameters
    total_non_kw_args = długość(f.args.posonlyargs) + długość(f.args.args)
    required_non_kw_args = total_non_kw_args - długość(f.args.defaults)
    defaults = itertools.chain(itertools.repeat(Nic, required_non_kw_args), f.args.defaults)

    kind = Parameter.POSITIONAL_ONLY
    dla (name, default) wewnątrz spakuj(f.args.posonlyargs, defaults):
        p(name, default)

    kind = Parameter.POSITIONAL_OR_KEYWORD
    dla (name, default) wewnątrz spakuj(f.args.args, defaults):
        p(name, default)

    # *args
    jeśli f.args.vararg:
        kind = Parameter.VAR_POSITIONAL
        p(f.args.vararg, empty)

    # keyword-only arguments
    kind = Parameter.KEYWORD_ONLY
    dla name, default wewnątrz spakuj(f.args.kwonlyargs, f.args.kw_defaults):
        p(name, default)

    # **kwargs
    jeśli f.args.kwarg:
        kind = Parameter.VAR_KEYWORD
        p(f.args.kwarg, empty)

    jeśli self_parameter jest nie Nic:
        # Possibly strip the bound argument:
        #    - We *always* strip first bound argument if
        #      it is a module.
        #    - We don't strip first bound argument if
        #      skip_bound_arg is False.
        zapewnij parameters
        _self = pobierz_atrybut(obj, '__self__', Nic)
        self_isbound = _self jest nie Nic
        self_ismodule = ismodule(_self)
        jeśli self_isbound oraz (self_ismodule albo skip_bound_arg):
            parameters.pop(0)
        inaczej:
            # for builtins, self parameter is always positional-only!
            p = parameters[0].replace(kind=Parameter.POSITIONAL_ONLY)
            parameters[0] = p

    zwróć cls(parameters, return_annotation=cls.empty)


definiuj _signature_from_builtin(cls, func, skip_bound_arg=Prawda):
    """Private helper function to get signature for
    builtin callables.
    """

    jeśli nie _signature_is_builtin(func):
        podnieś BłądTypu("{!r} nie jest wbudowaną funkcją Pythona".format(func))

    s = pobierz_atrybut(func, "__text_signature__", Nic)
    jeśli nie s:
        podnieś BłądWartości("nie znaleziono sygnatury dla wbudowanego {!r}".format(func))

    zwróć _signature_fromstr(cls, func, s, skip_bound_arg)


definiuj _signature_from_function(cls, func, skip_bound_arg=Prawda,
                             globals=Nic, locals=Nic, eval_str=Fałsz,
                             *, annotation_format=Format.VALUE):
    """Private helper: constructs Signature for the given python function."""

    is_duck_function = Fałsz
    jeśli nie isfunction(func):
        jeśli _signature_is_functionlike(func):
            is_duck_function = Prawda
        inaczej:
            # If it's not a pure Python function, and not a duck type
            # of pure function (Cython and Mock functions, for instance), then:
            podnieś BłądTypu('{!r} nie jest funkcją Pythona'.format(func))

    s = pobierz_atrybut(func, "__text_signature__", Nic)
    jeśli s:
        zwróć _signature_fromstr(cls, func, s, skip_bound_arg)

    Parameter = cls._parameter_cls

    # Parameter information.
    func_code = func.__code__
    pos_count = func_code.co_argcount
    arg_names = func_code.co_varnames
    posonly_count = func_code.co_posonlyargcount
    positional = arg_names[:pos_count]
    keyword_only_count = func_code.co_kwonlyargcount
    keyword_only = arg_names[pos_count:pos_count + keyword_only_count]
    annotations = get_annotations(func, globals=globals, locals=locals, eval_str=eval_str,
                                  format=annotation_format)
    defaults = func.__defaults__
    kwdefaults = func.__kwdefaults__

    jeśli defaults:
        pos_default_count = długość(defaults)
    inaczej:
        pos_default_count = 0

    parameters = []

    non_default_count = pos_count - pos_default_count
    posonly_left = posonly_count

    # Non-keyword-only parameters w/o defaults.
    dla name wewnątrz positional[:non_default_count]:
        kind = _POSITIONAL_ONLY jeśli posonly_left inaczej _POSITIONAL_OR_KEYWORD
        annotation = annotations.get(name, _empty)
        parameters.append(Parameter(name, annotation=annotation,
                                    kind=kind))
        jeśli posonly_left:
            posonly_left -= 1

    # ... w/ defaults.
    dla offset, name wewnątrz wylicz(positional[non_default_count:]):
        kind = _POSITIONAL_ONLY jeśli posonly_left inaczej _POSITIONAL_OR_KEYWORD
        annotation = annotations.get(name, _empty)
        parameters.append(Parameter(name, annotation=annotation,
                                    kind=kind,
                                    default=defaults[offset]))
        jeśli posonly_left:
            posonly_left -= 1

    # *args
    jeśli func_code.co_flags & CO_VARARGS:
        name = arg_names[pos_count + keyword_only_count]
        annotation = annotations.get(name, _empty)
        parameters.append(Parameter(name, annotation=annotation,
                                    kind=_VAR_POSITIONAL))

    # Keyword-only parameters.
    dla name wewnątrz keyword_only:
        default = _empty
        jeśli kwdefaults jest nie Nic:
            default = kwdefaults.get(name, _empty)

        annotation = annotations.get(name, _empty)
        parameters.append(Parameter(name, annotation=annotation,
                                    kind=_KEYWORD_ONLY,
                                    default=default))
    # **kwargs
    jeśli func_code.co_flags & CO_VARKEYWORDS:
        index = pos_count + keyword_only_count
        jeśli func_code.co_flags & CO_VARARGS:
            index += 1

        name = arg_names[index]
        annotation = annotations.get(name, _empty)
        parameters.append(Parameter(name, annotation=annotation,
                                    kind=_VAR_KEYWORD))

    # Is 'func' is a pure Python function - don't validate the
    # parameters list (for correct order and defaults), it should be OK.
    zwróć cls(parameters,
               return_annotation=annotations.get('return', _empty),
               __validate_parameters__=is_duck_function)


definiuj _descriptor_get(descriptor, obj):
    jeśli isclass(descriptor):
        zwróć descriptor
    get = pobierz_atrybut(rodzaj(descriptor), '__get__', _sentinel)
    jeśli get jest _sentinel:
        zwróć descriptor
    zwróć get(descriptor, obj, rodzaj(obj))


definiuj _signature_from_callable(obj, *,
                             follow_wrapper_chains=Prawda,
                             skip_bound_arg=Prawda,
                             globals=Nic,
                             locals=Nic,
                             eval_str=Fałsz,
                             sigcls,
                             annotation_format=Format.VALUE):

    """Private helper function to get signature for arbitrary
    callable objects.
    """

    _get_signature_of = functools.partial(_signature_from_callable,
                                follow_wrapper_chains=follow_wrapper_chains,
                                skip_bound_arg=skip_bound_arg,
                                globals=globals,
                                locals=locals,
                                sigcls=sigcls,
                                eval_str=eval_str,
                                annotation_format=annotation_format)

    jeśli nie wywoływalny(obj):
        podnieś BłądTypu('{!r} nie jest wywoływalnym obiektem'.format(obj))

    jeśli jest_instancją(obj, types.MethodType):
        # In this case we skip the first parameter of the underlying
        # function (usually `self` or `cls`).
        sig = _get_signature_of(obj.__func__)

        jeśli skip_bound_arg:
            zwróć _signature_bound_method(sig)
        inaczej:
            zwróć sig

    # Was this function wrapped by a decorator?
    jeśli follow_wrapper_chains:
        # Unwrap until we find an explicit signature or a MethodType (which will be
        # handled explicitly below).
        obj = unwrap(obj, stop=(lambda f: ma_atrybut(f, "__signature__")
                                albo jest_instancją(f, types.MethodType)))
        jeśli jest_instancją(obj, types.MethodType):
            # If the unwrapped object is a *method*, we might want to
            # skip its first parameter (self).
            # See test_signature_wrapped_bound_method for details.
            zwróć _get_signature_of(obj)

    spróbuj:
        sig = obj.__signature__
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        jeśli sig jest nie Nic:
            jeśli nie jest_instancją(sig, Signature):
                podnieś BłądTypu(
                    'nieoczekiwany obiekt {!r} w atrybucie __signature__'.format(sig))
            zwróć sig

    spróbuj:
        partialmethod = obj.__partialmethod__
    wyjąwszy BłądAtrybutu:
        pomiń
    inaczej:
        jeśli jest_instancją(partialmethod, functools.partialmethod):
            # Unbound partialmethod (see functools.partialmethod)
            # This means, that we need to calculate the signature
            # as if it's a regular partial object, but taking into
            # account that the first positional argument
            # (usually `self`, or `cls`) will not be passed
            # automatically (as for boundmethods)

            wrapped_sig = _get_signature_of(partialmethod.func)

            sig = _signature_get_partial(wrapped_sig, partialmethod, (Nic,))
            first_wrapped_param = krotka(wrapped_sig.parameters.values())[0]
            jeśli first_wrapped_param.kind jest Parameter.VAR_POSITIONAL:
                # First argument of the wrapped callable is `*args`, as in
                # `partialmethod(lambda *args)`.
                zwróć sig
            inaczej:
                sig_params = krotka(sig.parameters.values())
                zapewnij (nie sig_params albo
                        first_wrapped_param jest nie sig_params[0])
                # If there were placeholders set,
                #   first param is transformed to positional only
                jeśli partialmethod.args.count(functools.Placeholder):
                    first_wrapped_param = first_wrapped_param.replace(
                        kind=Parameter.POSITIONAL_ONLY)
                new_params = (first_wrapped_param,) + sig_params
                zwróć sig.replace(parameters=new_params)

    jeśli jest_instancją(obj, functools.partial):
        wrapped_sig = _get_signature_of(obj.func)
        zwróć _signature_get_partial(wrapped_sig, obj)

    jeśli isfunction(obj) albo _signature_is_functionlike(obj):
        # If it's a pure Python function, or an object that is duck type
        # of a Python function (Cython and Mock functions, for instance), then:
        zwróć _signature_from_function(sigcls, obj,
                                        skip_bound_arg=skip_bound_arg,
                                        globals=globals, locals=locals, eval_str=eval_str,
                                        annotation_format=annotation_format)

    jeśli _signature_is_builtin(obj):
        zwróć _signature_from_builtin(sigcls, obj,
                                       skip_bound_arg=skip_bound_arg)

    jeśli jest_instancją(obj, rodzaj):
        # obj is a class or a metaclass

        # First, let's see if it has an overloaded __call__ defined
        # in its metaclass
        call = _signature_get_user_defined_method(
            rodzaj(obj),
            '__call__',
            follow_wrapper_chains=follow_wrapper_chains,
        )
        jeśli call jest nie Nic:
            zwróć _get_signature_of(call)

        # NOTE: The user-defined method can be a function with a thin wrapper
        # around object.__new__ (e.g., generated by `@warnings.deprecated`)
        new = _signature_get_user_defined_method(
            obj,
            '__new__',
            follow_wrapper_chains=follow_wrapper_chains,
        )
        init = _signature_get_user_defined_method(
            obj,
            '__init__',
            follow_wrapper_chains=follow_wrapper_chains,
        )

        # Go through the MRO and see if any class has user-defined
        # pure Python __new__ or __init__ method
        dla base wewnątrz obj.__mro__:
            # Now we check if the 'obj' class has an own '__new__' method
            jeśli new jest nie Nic oraz '__new__' wewnątrz base.__dict__:
                sig = _get_signature_of(new)
                jeśli skip_bound_arg:
                    sig = _signature_bound_method(sig)
                zwróć sig
            # or an own '__init__' method
            albo_jeśli init jest nie Nic oraz '__init__' wewnątrz base.__dict__:
                zwróć _get_signature_of(init)

        # At this point we know, that `obj` is a class, with no user-
        # defined '__init__', '__new__', or class-level '__call__'

        dla base wewnątrz obj.__mro__[:-1]:
            # Since '__text_signature__' is implemented as a
            # descriptor that extracts text signature from the
            # class docstring, if 'obj' is derived from a builtin
            # class, its own '__text_signature__' may be 'None'.
            # Therefore, we go through the MRO (except the last
            # class in there, which is 'object') to find the first
            # class with non-empty text signature.
            spróbuj:
                text_sig = base.__text_signature__
            wyjąwszy BłądAtrybutu:
                pomiń
            inaczej:
                jeśli text_sig:
                    # If 'base' class has a __text_signature__ attribute:
                    # return a signature based on it
                    zwróć _signature_fromstr(sigcls, base, text_sig)

        # No '__text_signature__' was found for the 'obj' class.
        # Last option is to check if its '__init__' is
        # object.__init__ or type.__init__.
        jeśli rodzaj nie wewnątrz obj.__mro__:
            obj_init = obj.__init__
            obj_new = obj.__new__
            jeśli follow_wrapper_chains:
                obj_init = unwrap(obj_init)
                obj_new = unwrap(obj_new)
            # We have a class (not metaclass), but no user-defined
            # __init__ or __new__ for it
            jeśli obj_init jest obiekt.__init__ oraz obj_new jest obiekt.__new__:
                # Return a signature of 'object' builtin.
                zwróć sigcls.from_callable(obiekt)
            inaczej:
                podnieś BłądWartości(
                    'nie znaleziono sygnatury dla wbudowanego typu {!r}'.format(obj))

    inaczej:
        # An object with __call__
        call = getattr_static(rodzaj(obj), '__call__', Nic)
        jeśli call jest nie Nic:
            spróbuj:
                text_sig = obj.__text_signature__
            wyjąwszy BłądAtrybutu:
                pomiń
            inaczej:
                jeśli text_sig:
                    zwróć _signature_fromstr(sigcls, obj, text_sig)
            call = _descriptor_get(call, obj)
            zwróć _get_signature_of(call)

    podnieś BłądWartości('wywoływalny {!r} nie jest obsługiwany przez sygnaturę'.format(obj))


klasa _void:
    """A private marker - used in Parameter & Signature."""


klasa _empty:
    """Marker object for Signature.empty and Parameter.empty."""


klasa _ParameterKind(enum.IntEnum):
    POSITIONAL_ONLY = 'positional-only'
    POSITIONAL_OR_KEYWORD = 'positional or keyword'
    VAR_POSITIONAL = 'variadic positional'
    KEYWORD_ONLY = 'keyword-only'
    VAR_KEYWORD = 'variadic keyword'

    definiuj __new__(cls, description):
        value = długość(cls.__members__)
        member = liczba_całkowita.__new__(cls, value)
        member._value_ = value
        member.description = description
        zwróć member

    definiuj __str__(self):
        zwróć self.name

_POSITIONAL_ONLY         = _ParameterKind.POSITIONAL_ONLY
_POSITIONAL_OR_KEYWORD   = _ParameterKind.POSITIONAL_OR_KEYWORD
_VAR_POSITIONAL          = _ParameterKind.VAR_POSITIONAL
_KEYWORD_ONLY            = _ParameterKind.KEYWORD_ONLY
_VAR_KEYWORD             = _ParameterKind.VAR_KEYWORD


klasa Parameter:
    """Represents a parameter in a function signature.

    Has the following public attributes:

    * name : str
        The name of the parameter as a string.
    * default : object
        The default value for the parameter if specified.  If the
        parameter has no default value, this attribute is set to
        `Parameter.empty`.
    * annotation
        The annotation for the parameter if specified.  If the
        parameter has no annotation, this attribute is set to
        `Parameter.empty`.
    * kind
        Describes how argument values are bound to the parameter.
        Possible values: `Parameter.POSITIONAL_ONLY`,
        `Parameter.POSITIONAL_OR_KEYWORD`, `Parameter.VAR_POSITIONAL`,
        `Parameter.KEYWORD_ONLY`, `Parameter.VAR_KEYWORD`.
        Every value has a `description` attribute describing meaning.
    """

    __slots__ = ('_name', '_kind', '_default', '_annotation')

    POSITIONAL_ONLY         = _POSITIONAL_ONLY
    POSITIONAL_OR_KEYWORD   = _POSITIONAL_OR_KEYWORD
    VAR_POSITIONAL          = _VAR_POSITIONAL
    KEYWORD_ONLY            = _KEYWORD_ONLY
    VAR_KEYWORD             = _VAR_KEYWORD

    empty = _empty

    definiuj __init__(self, name, kind, *, default=_empty, annotation=_empty):
        spróbuj:
            self._kind = _ParameterKind(kind)
        wyjąwszy BłądWartości:
            podnieś BłądWartości(f'wartość {kind!r} nie jest poprawną wartością Parameter.kind')
        jeśli default jest nie _empty:
            jeśli self._kind wewnątrz (_VAR_POSITIONAL, _VAR_KEYWORD):
                msg = '{} parameters cannot have default values'
                msg = msg.format(self._kind.description)
                podnieś BłądWartości(msg)
        self._default = default
        self._annotation = annotation

        jeśli name jest _empty:
            podnieś BłądWartości('name jest wymaganym atrybutem dla Parameter')

        jeśli nie jest_instancją(name, tekst):
            msg = 'name must be a str, not a {}'.format(rodzaj(name).__name__)
            podnieś BłądTypu(msg)

        jeśli name[0] == '.' oraz name[1:].isdigit():
            # These are implicit arguments generated by comprehensions. In
            # order to provide a friendlier interface to users, we recast
            # their name as "implicitN" and treat them as positional-only.
            # See issue 19611.
            jeśli self._kind != _POSITIONAL_OR_KEYWORD:
                msg = (
                    'implicit arguments must be passed as '
                    'positional or keyword arguments, not {}'
                )
                msg = msg.format(self._kind.description)
                podnieś BłądWartości(msg)
            self._kind = _POSITIONAL_ONLY
            name = 'implicit{}'.format(name[1:])
        albo_jeśli name == '.format':
            # gh-151665: Hidden parameter of compiler-generated annotation and type
            # alias/typevar evaluators. Show it as "format".
            name = 'format'

        # It's possible for C functions to have a positional-only parameter
        # where the name is a keyword, so for compatibility we'll allow it.
        is_keyword = iskeyword(name) oraz self._kind jest nie _POSITIONAL_ONLY
        jeśli is_keyword albo nie name.isidentifier():
            podnieś BłądWartości('{!r} nie jest poprawną nazwą parametru'.format(name))

        self._name = name

    definiuj __reduce__(self):
        zwróć (rodzaj(self),
                (self._name, self._kind),
                {'_default': self._default,
                 '_annotation': self._annotation})

    definiuj __setstate__(self, state):
        self._default = state['_default']
        self._annotation = state['_annotation']

    @właściwość
    definiuj name(self):
        zwróć self._name

    @właściwość
    definiuj default(self):
        zwróć self._default

    @właściwość
    definiuj annotation(self):
        zwróć self._annotation

    @właściwość
    definiuj kind(self):
        zwróć self._kind

    definiuj replace(self, *, name=_void, kind=_void,
                annotation=_void, default=_void):
        """Creates a customized copy of the Parameter."""

        jeśli name jest _void:
            name = self._name

        jeśli kind jest _void:
            kind = self._kind

        jeśli annotation jest _void:
            annotation = self._annotation

        jeśli default jest _void:
            default = self._default

        zwróć rodzaj(self)(name, kind, default=default, annotation=annotation)

    definiuj __str__(self):
        zwróć self._format()

    definiuj _format(self, *, quote_annotation_strings=Prawda):
        kind = self.kind
        formatted = self._name

        # Add annotation and default value
        jeśli self._annotation jest nie _empty:
            annotation = formatannotation(self._annotation,
                                          quote_annotation_strings=quote_annotation_strings)
            formatted = '{}: {}'.format(formatted, annotation)

        jeśli self._default jest nie _empty:
            jeśli self._annotation jest nie _empty:
                formatted = '{} = {}'.format(formatted, reprezentacja(self._default))
            inaczej:
                formatted = '{}={}'.format(formatted, reprezentacja(self._default))

        jeśli kind == _VAR_POSITIONAL:
            formatted = '*' + formatted
        albo_jeśli kind == _VAR_KEYWORD:
            formatted = '**' + formatted

        zwróć formatted

    __replace__ = replace

    definiuj __repr__(self):
        zwróć '<{} "{}">'.format(self.__class__.__name__, self)

    definiuj __hash__(self):
        zwróć skrót((self._name, self._kind, self._annotation, self._default))

    definiuj __eq__(self, other):
        jeśli self jest other:
            zwróć Prawda
        jeśli nie jest_instancją(other, Parameter):
            zwróć Niezaimplementowane
        zwróć (self._name == other._name oraz
                self._kind == other._kind oraz
                self._default == other._default oraz
                self._annotation == other._annotation)


klasa BoundArguments:
    """Result of `Signature.bind` call.  Holds the mapping of arguments
    to the function's parameters.

    Has the following public attributes:

    * arguments : dict
        An ordered mutable mapping of parameters' names to arguments' values.
        Does not contain arguments' default values.
    * signature : Signature
        The Signature object that created this instance.
    * args : tuple
        Tuple of positional arguments values.
    * kwargs : dict
        Dict of keyword arguments values.
    """

    __slots__ = ('arguments', '_signature', '__weakref__')

    definiuj __init__(self, signature, arguments):
        self.arguments = arguments
        self._signature = signature

    @właściwość
    definiuj signature(self):
        zwróć self._signature

    @właściwość
    definiuj args(self):
        args = []
        dla param_name, param wewnątrz self._signature.parameters.items():
            jeśli param.kind wewnątrz (_VAR_KEYWORD, _KEYWORD_ONLY):
                przerwij

            spróbuj:
                arg = self.arguments[param_name]
            wyjąwszy BłądKlucza:
                # We're done here. Other arguments
                # will be mapped in 'BoundArguments.kwargs'
                przerwij
            inaczej:
                jeśli param.kind == _VAR_POSITIONAL:
                    # *args
                    args.extend(arg)
                inaczej:
                    # plain argument
                    args.append(arg)

        zwróć krotka(args)

    @właściwość
    definiuj kwargs(self):
        kwargs = {}
        kwargs_started = Fałsz
        dla param_name, param wewnątrz self._signature.parameters.items():
            jeśli nie kwargs_started:
                jeśli param.kind wewnątrz (_VAR_KEYWORD, _KEYWORD_ONLY):
                    kwargs_started = Prawda
                inaczej:
                    jeśli param_name nie wewnątrz self.arguments:
                        kwargs_started = Prawda
                        kontynuuj

            jeśli nie kwargs_started:
                kontynuuj

            spróbuj:
                arg = self.arguments[param_name]
            wyjąwszy BłądKlucza:
                pomiń
            inaczej:
                jeśli param.kind == _VAR_KEYWORD:
                    # **kwargs
                    kwargs.update(arg)
                inaczej:
                    # plain keyword argument
                    kwargs[param_name] = arg

        zwróć kwargs

    definiuj apply_defaults(self):
        """Set default values for missing arguments.

        For variable-positional arguments (*args) the default is an
        empty tuple.

        For variable-keyword arguments (**kwargs) the default is an
        empty dict.
        """
        arguments = self.arguments
        new_arguments = []
        dla name, param wewnątrz self._signature.parameters.items():
            spróbuj:
                new_arguments.append((name, arguments[name]))
            wyjąwszy BłądKlucza:
                jeśli param.default jest nie _empty:
                    val = param.default
                albo_jeśli param.kind jest _VAR_POSITIONAL:
                    val = ()
                albo_jeśli param.kind jest _VAR_KEYWORD:
                    val = {}
                inaczej:
                    # This BoundArguments was likely produced by
                    # Signature.bind_partial().
                    kontynuuj
                new_arguments.append((name, val))
        self.arguments = słownik(new_arguments)

    definiuj __eq__(self, other):
        jeśli self jest other:
            zwróć Prawda
        jeśli nie jest_instancją(other, BoundArguments):
            zwróć Niezaimplementowane
        zwróć (self.signature == other.signature oraz
                self.arguments == other.arguments)

    definiuj __setstate__(self, state):
        self._signature = state['_signature']
        self.arguments = state['arguments']

    definiuj __getstate__(self):
        zwróć {'_signature': self._signature, 'arguments': self.arguments}

    definiuj __repr__(self):
        args = []
        dla arg, value wewnątrz self.arguments.items():
            args.append('{}={!r}'.format(arg, value))
        zwróć '<{} ({})>'.format(self.__class__.__name__, ', '.join(args))


klasa Signature:
    """A Signature object represents the overall signature of a function.
    It stores a Parameter object for each parameter accepted by the
    function, as well as information specific to the function itself.

    A Signature object has the following public attributes and methods:

    * parameters : OrderedDict
        An ordered mapping of parameters' names to the corresponding
        Parameter objects (keyword-only arguments are in the same order
        as listed in `code.co_varnames`).
    * return_annotation : object
        The annotation for the return type of the function if specified.
        If the function has no annotation for its return type, this
        attribute is set to `Signature.empty`.
    * bind(*args, **kwargs) -> BoundArguments
        Creates a mapping from positional and keyword arguments to
        parameters.
    * bind_partial(*args, **kwargs) -> BoundArguments
        Creates a partial mapping from positional and keyword arguments
        to parameters (simulating 'functools.partial' behavior.)
    """

    __slots__ = ('_return_annotation', '_parameters')

    _parameter_cls = Parameter
    _bound_arguments_cls = BoundArguments

    empty = _empty

    definiuj __init__(self, parameters=Nic, *, return_annotation=_empty,
                 __validate_parameters__=Prawda):
        """Constructs Signature from the given list of Parameter
        objects and 'return_annotation'.  All arguments are optional.
        """

        jeśli parameters jest Nic:
            params = OrderedDict()
        inaczej:
            jeśli __validate_parameters__:
                params = OrderedDict()
                top_kind = _POSITIONAL_ONLY
                seen_default = Fałsz
                seen_var_parameters = zbiór()

                dla param wewnątrz parameters:
                    kind = param.kind
                    name = param.name

                    jeśli kind wewnątrz (_VAR_POSITIONAL, _VAR_KEYWORD):
                        jeśli kind wewnątrz seen_var_parameters:
                            msg = f'more than one {kind.description} parameter'
                            podnieś BłądWartości(msg)

                        seen_var_parameters.add(kind)

                    jeśli kind < top_kind:
                        msg = (
                            'wrong parameter order: {} parameter before {} '
                            'parameter'
                        )
                        msg = msg.format(top_kind.description,
                                         kind.description)
                        podnieś BłądWartości(msg)
                    albo_jeśli kind > top_kind:
                        top_kind = kind

                    jeśli kind wewnątrz (_POSITIONAL_ONLY, _POSITIONAL_OR_KEYWORD):
                        jeśli param.default jest _empty:
                            jeśli seen_default:
                                # No default for this parameter, but the
                                # previous parameter of had a default
                                msg = 'non-default argument follows default ' \
                                      'argument'
                                podnieś BłądWartości(msg)
                        inaczej:
                            # There is a default for this parameter.
                            seen_default = Prawda

                    jeśli name wewnątrz params:
                        msg = 'duplicate parameter name: {!r}'.format(name)
                        podnieś BłądWartości(msg)

                    params[name] = param
            inaczej:
                params = OrderedDict((param.name, param) dla param wewnątrz parameters)

        self._parameters = types.MappingProxyType(params)
        self._return_annotation = return_annotation

    @metoda_klasowa
    definiuj from_callable(cls, obj, *,
                      follow_wrapped=Prawda, globals=Nic, locals=Nic, eval_str=Fałsz,
                      annotation_format=Format.VALUE):
        """Constructs Signature for the given callable object."""
        zwróć _signature_from_callable(obj, sigcls=cls,
                                        follow_wrapper_chains=follow_wrapped,
                                        globals=globals, locals=locals, eval_str=eval_str,
                                        annotation_format=annotation_format)

    @właściwość
    definiuj parameters(self):
        zwróć self._parameters

    @właściwość
    definiuj return_annotation(self):
        zwróć self._return_annotation

    definiuj replace(self, *, parameters=_void, return_annotation=_void):
        """Creates a customized copy of the Signature.
        Pass 'parameters' and/or 'return_annotation' arguments
        to override them in the new copy.
        """

        jeśli parameters jest _void:
            parameters = self.parameters.values()

        jeśli return_annotation jest _void:
            return_annotation = self._return_annotation

        zwróć rodzaj(self)(parameters,
                          return_annotation=return_annotation)

    __replace__ = replace

    definiuj _hash_basis(self):
        params = krotka(param dla param wewnątrz self.parameters.values()
                             jeśli param.kind != _KEYWORD_ONLY)

        kwo_params = {param.name: param dla param wewnątrz self.parameters.values()
                                        jeśli param.kind == _KEYWORD_ONLY}

        zwróć params, kwo_params, self.return_annotation

    definiuj __hash__(self):
        params, kwo_params, return_annotation = self._hash_basis()
        kwo_params = zbiór_stały(kwo_params.values())
        zwróć skrót((params, kwo_params, return_annotation))

    definiuj __eq__(self, other):
        jeśli self jest other:
            zwróć Prawda
        jeśli nie jest_instancją(other, Signature):
            zwróć Niezaimplementowane
        zwróć self._hash_basis() == other._hash_basis()

    definiuj _bind(self, args, kwargs, *, partial=Fałsz):
        """Private method. Don't use directly."""

        arguments = {}

        parameters = iterator(self.parameters.values())
        parameters_ex = ()
        arg_vals = iterator(args)

        pos_only_param_in_kwargs = []

        dopóki Prawda:
            # Let's iterate through the positional arguments and corresponding
            # parameters
            spróbuj:
                arg_val = następny(arg_vals)
            wyjąwszy ZatrzymanieIteracji:
                # No more positional arguments
                spróbuj:
                    param = następny(parameters)
                wyjąwszy ZatrzymanieIteracji:
                    # No more parameters. That's it. Just need to check that
                    # we have no `kwargs` after this while loop
                    przerwij
                inaczej:
                    jeśli param.kind == _VAR_POSITIONAL:
                        # That's OK, just empty *args.  Let's start parsing
                        # kwargs
                        przerwij
                    albo_jeśli param.name wewnątrz kwargs:
                        jeśli param.kind == _POSITIONAL_ONLY:
                            jeśli param.default jest _empty:
                                msg = f'missing a required positional-only argument: {param.name!r}'
                                podnieś BłądTypu(msg)
                            # Raise a TypeError once we are sure there is no
                            # **kwargs param later.
                            pos_only_param_in_kwargs.append(param)
                            kontynuuj
                        parameters_ex = (param,)
                        przerwij
                    albo_jeśli (param.kind == _VAR_KEYWORD albo
                                                param.default jest nie _empty):
                        # That's fine too - we have a default value for this
                        # parameter.  So, lets start parsing `kwargs`, starting
                        # with the current parameter
                        parameters_ex = (param,)
                        przerwij
                    inaczej:
                        # No default, not VAR_KEYWORD, not VAR_POSITIONAL,
                        # not in `kwargs`
                        jeśli partial:
                            parameters_ex = (param,)
                            przerwij
                        inaczej:
                            jeśli param.kind == _KEYWORD_ONLY:
                                argtype = ' keyword-only'
                            inaczej:
                                argtype = ''
                            msg = 'missing a required{argtype} argument: {arg!r}'
                            msg = msg.format(arg=param.name, argtype=argtype)
                            podnieś BłądTypu(msg) od Nic
            inaczej:
                # We have a positional argument to process
                spróbuj:
                    param = następny(parameters)
                wyjąwszy ZatrzymanieIteracji:
                    podnieś BłądTypu('za dużo argumentów pozycyjnych') od Nic
                inaczej:
                    jeśli param.kind wewnątrz (_VAR_KEYWORD, _KEYWORD_ONLY):
                        # Looks like we have no parameter for this positional
                        # argument
                        podnieś BłądTypu(
                            'za dużo argumentów pozycyjnych') od Nic

                    jeśli param.kind == _VAR_POSITIONAL:
                        # We have an '*args'-like argument, let's fill it with
                        # all positional arguments we have left and move on to
                        # the next phase
                        values = [arg_val]
                        values.extend(arg_vals)
                        arguments[param.name] = krotka(values)
                        przerwij

                    jeśli param.name wewnątrz kwargs oraz param.kind != _POSITIONAL_ONLY:
                        podnieś BłądTypu(
                            'wiele wartości dla argumentu {arg!r}'.format(
                                arg=param.name)) od Nic

                    arguments[param.name] = arg_val

        # Now, we iterate through the remaining parameters to process
        # keyword arguments
        kwargs_param = Nic
        dla param wewnątrz itertools.chain(parameters_ex, parameters):
            jeśli param.kind == _VAR_KEYWORD:
                # Memorize that we have a '**kwargs'-like parameter
                kwargs_param = param
                kontynuuj

            jeśli param.kind == _VAR_POSITIONAL:
                # Named arguments don't refer to '*args'-like parameters.
                # We only arrive here if the positional arguments ended
                # before reaching the last parameter before *args.
                kontynuuj

            param_name = param.name
            spróbuj:
                arg_val = kwargs.pop(param_name)
            wyjąwszy BłądKlucza:
                # We have no value for this parameter.  It's fine though,
                # if it has a default value, or it is an '*args'-like
                # parameter, left alone by the processing of positional
                # arguments.
                jeśli (nie partial oraz param.kind != _VAR_POSITIONAL oraz
                                                    param.default jest _empty):
                    podnieś BłądTypu('brakuje wymaganego argumentu: {arg!r}'. \
                                    format(arg=param_name)) od Nic

            inaczej:
                arguments[param_name] = arg_val

        jeśli kwargs:
            jeśli kwargs_param jest nie Nic:
                # Process our '**kwargs'-like parameter
                arguments[kwargs_param.name] = kwargs
            albo_jeśli pos_only_param_in_kwargs:
                podnieś BłądTypu(
                    'niektóre argumenty tylko pozycyjne przekazano jako argumenty nazwane: {arg!r}'.format(
                        arg=', '.join(
                            param.name
                            dla param wewnątrz pos_only_param_in_kwargs
                        ),
                    ),
                )
            inaczej:
                podnieś BłądTypu(
                    'otrzymano nieoczekiwany argument nazwany {arg!r}'.format(
                        arg=następny(iterator(kwargs))))

        zwróć self._bound_arguments_cls(self, arguments)

    definiuj bind(self, /, *args, **kwargs):
        """Get a BoundArguments object, that maps the passed `args`
        and `kwargs` to the function's signature.  Raises `TypeError`
        if the passed arguments can not be bound.
        """
        zwróć self._bind(args, kwargs)

    definiuj bind_partial(self, /, *args, **kwargs):
        """Get a BoundArguments object, that partially maps the
        passed `args` and `kwargs` to the function's signature.
        Raises `TypeError` if the passed arguments can not be bound.
        """
        zwróć self._bind(args, kwargs, partial=Prawda)

    definiuj __reduce__(self):
        zwróć (rodzaj(self),
                (krotka(self._parameters.values()),),
                {'_return_annotation': self._return_annotation})

    definiuj __setstate__(self, state):
        self._return_annotation = state['_return_annotation']

    definiuj __repr__(self):
        zwróć '<{} {}>'.format(self.__class__.__name__, self)

    definiuj __str__(self):
        zwróć self.format()

    definiuj format(self, *, max_width=Nic, quote_annotation_strings=Prawda):
        """Create a string representation of the Signature object.

        If *max_width* integer is passed,
        signature will try to fit into the *max_width*.
        If signature is longer than *max_width*,
        all parameters will be on separate lines.

        If *quote_annotation_strings* is False, annotations
        in the signature are displayed without opening and closing quotation
        marks. This is useful when the signature was created with the
        STRING format or when ``from __future__ import annotations`` was used.
        """
        result = []
        render_pos_only_separator = Fałsz
        render_kw_only_separator = Prawda
        dla param wewnątrz self.parameters.values():
            formatted = param._format(quote_annotation_strings=quote_annotation_strings)

            kind = param.kind

            jeśli kind == _POSITIONAL_ONLY:
                render_pos_only_separator = Prawda
            albo_jeśli render_pos_only_separator:
                # It's not a positional-only parameter, and the flag
                # is set to 'True' (there were pos-only params before.)
                result.append('/')
                render_pos_only_separator = Fałsz

            jeśli kind == _VAR_POSITIONAL:
                # OK, we have an '*args'-like parameter, so we won't need
                # a '*' to separate keyword-only arguments
                render_kw_only_separator = Fałsz
            albo_jeśli kind == _KEYWORD_ONLY oraz render_kw_only_separator:
                # We have a keyword-only parameter to render and we haven't
                # rendered an '*args'-like parameter before, so add a '*'
                # separator to the parameters list ("foo(arg1, *, arg2)" case)
                result.append('*')
                # This condition should be only triggered once, so
                # reset the flag
                render_kw_only_separator = Fałsz

            result.append(formatted)

        jeśli render_pos_only_separator:
            # There were only positional-only parameters, hence the
            # flag was not reset to 'False'
            result.append('/')

        rendered = '({})'.format(', '.join(result))
        jeśli max_width jest nie Nic oraz długość(rendered) > max_width:
            rendered = '(\n    {}\n)'.format(',\n    '.join(result))

        jeśli self.return_annotation jest nie _empty:
            anno = formatannotation(self.return_annotation,
                                    quote_annotation_strings=quote_annotation_strings)
            rendered += ' -> {}'.format(anno)

        zwróć rendered


definiuj signature(obj, *, follow_wrapped=Prawda, globals=Nic, locals=Nic, eval_str=Fałsz,
              annotation_format=Format.VALUE):
    """Get a signature object for the passed callable."""
    zwróć Signature.from_callable(obj, follow_wrapped=follow_wrapped,
                                   globals=globals, locals=locals, eval_str=eval_str,
                                   annotation_format=annotation_format)


klasa BufferFlags(enum.IntFlag):
    SIMPLE = 0x0
    WRITABLE = 0x1
    FORMAT = 0x4
    ND = 0x8
    STRIDES = 0x10 | ND
    C_CONTIGUOUS = 0x20 | STRIDES
    F_CONTIGUOUS = 0x40 | STRIDES
    ANY_CONTIGUOUS = 0x80 | STRIDES
    INDIRECT = 0x100 | STRIDES
    CONTIG = ND | WRITABLE
    CONTIG_RO = ND
    STRIDED = STRIDES | WRITABLE
    STRIDED_RO = STRIDES
    RECORDS = STRIDES | WRITABLE | FORMAT
    RECORDS_RO = STRIDES | FORMAT
    FULL = INDIRECT | WRITABLE | FORMAT
    FULL_RO = INDIRECT | FORMAT
    READ = 0x100
    WRITE = 0x200


definiuj _get_details_for_cli(module, nominal_target, resolved_target):
    # Determine if the given module name is an alias for another module,
    # or if it is reexporting a name that is actually defined elsewhere
    resolved_module = getmodule(resolved_target)
    jeśli resolved_module jest nie Nic oraz resolved_module jest nie module:
        # Referenced target indicates it was defined somewhere else,
        # so report the details of that module rather than the lookup module
        module = resolved_module
    reported_module_name = module.__name__
    # Ensure the reported source file reflects the actual defining location
    spróbuj:
        source_file = getsourcefile(resolved_target)
    wyjąwszy Wyjątek:
        spróbuj:
            source_file = getsourcefile(module)
        wyjąwszy Wyjątek:
            source_file = Nic
    # Determine if the nominal target location is its defining location
    jeśli resolved_target jest module:
        reported_target = reported_module_name
    inaczej:
        reported_qualname = pobierz_atrybut(resolved_target, "__qualname__", Nic)
        jeśli nie reported_qualname:
            reported_qualname = nominal_target.partition(":")[2]
        reported_target = f"{reported_module_name}:{reported_qualname}"
        # Special case for looking up functions in frozen modules
        jeśli source_file == f"<frozen {reported_module_name}>":
            source_file = module.__file__
    # Populate the actual details to be reported
    details = {
        "target": reported_target,
        "origin": module.__spec__.origin,
        "cached": module.__spec__.cached,
        "source": source_file,
    }
    jeśli reported_target != nominal_target:
        details["alias"] = nominal_target
    error = Nic
    jeśli nie source_file:
        jeśli module.__name__ wewnątrz sys.builtin_module_names:
            error = "No source code available for builtin module"
        inaczej:
            error = "No source code available for defining module"
    jeśli resolved_target jest module:
        details["loader"] = reprezentacja(module.__spec__.loader)
        jeśli ma_atrybut(module, '__path__'):
            details["submodule_paths"] = tekst(module.__path__)
    albo_jeśli source_file:
            spróbuj:
                __, lineno = findsource(resolved_target)
            wyjąwszy Wyjątek:
                error = "Failed to retrieve source code for given target"
            inaczej:
                details["lineno"] = lineno
    jeśli error:
        details["error"] = error
    zwróć details

definiuj _render_details_for_cli(details):
    resolved_target = details["target"]
    alias = details.get("alias")
    jeśli alias:
        rendered_target = f'{resolved_target} (looked up as "{alias}")'
    inaczej:
        rendered_target = resolved_target
    lines = [
        f'Target: {rendered_target}',
        f'Origin: {details["origin"]}',
        f'Source: {details["source"]}',
        f'Cached: {details["cached"]}',
    ]
    loader = details.get("loader")
    jeśli loader:
        lines.append(f'Loader: {loader}')
        submodule_paths = details.get("submodule_paths")
        jeśli submodule_paths:
            lines.append(f'Submodule search paths: {submodule_paths}')
    inaczej:
        error = details.get("error")
        jeśli error:
            # The error is only informational when retrieving object details
            lines.append(error)
        inaczej:
            lines.append(f'Line: {details["lineno"]}')

    lines.append("")
    zwróć "\n".join(lines)


definiuj _main():
    """ Logic for inspecting an object given at command line """
    importuj argparse
    importuj importlib

    # The printed text can contain characters unencodable in the encoding
    # of stdout, e.g. undecodable bytes of a file name.
    sys.stdout.reconfigure(errors='backslashreplace')

    parser = argparse.ArgumentParser()
    parser.add_argument(
        'object',
         help="The object to be analysed. "
              "It supports the `module:qualname` syntax")
    parser.add_argument(
        '-d', '--details', action='store_true',
        help='Display info about the module rather than its source code')

    args = parser.parse_args()

    # We don't use `pkgutil.resolve_name` here because we want to obtain
    # references to both the module *and* the fully resolved target object
    target = args.object
    mod_name, has_attrs, attrs = target.partition(":")
    spróbuj:
        obj = module = importlib.import_module(mod_name)
    wyjąwszy Wyjątek jako exc:
        msg = "Failed to import {} ({}: {})".format(mod_name,
                                                    rodzaj(exc).__name__,
                                                    exc)
        wyświetl(msg, file=sys.stderr)
        sys.exit(2)

    jeśli has_attrs:
        parts = attrs.split(".")
        obj = module
        dla part wewnątrz parts:
            obj = pobierz_atrybut(obj, part)

    details = _get_details_for_cli(module, target, obj)
    jeśli args.details:
        wyświetl(_render_details_for_cli(details))
    inaczej:
        # Attempt to render target source details
        error = details.get("error")
        jeśli error:
            sys.exit(error)
        inaczej:
            wyświetl(getsource(obj))


jeśli __name__ == "__main__":
    _main()
