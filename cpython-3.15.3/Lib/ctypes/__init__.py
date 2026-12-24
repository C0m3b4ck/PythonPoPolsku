"""create and manipulate C data types in Python"""

importuj os jako _os
importuj sys jako _sys
importuj types jako _types

lazy importuj sysconfig jako _sysconfig

od _ctypes importuj Union, Structure, Array
od _ctypes importuj _Pointer
od _ctypes importuj CFuncPtr jako _CFuncPtr
od _ctypes importuj RTLD_LOCAL, RTLD_GLOBAL
od _ctypes importuj ArgumentError
od _ctypes importuj SIZEOF_TIME_T
od _ctypes importuj CField

od struct importuj calcsize jako _calcsize

jeśli _os.name == "nt":
    od _ctypes importuj COMError, CopyComPointer, FormatError

DEFAULT_MODE = RTLD_LOCAL
jeśli _os.name == "posix" oraz _sys.platform == "darwin":
    # On OS X 10.3, we use RTLD_GLOBAL as default mode
    # because RTLD_LOCAL does not work at least on some
    # libraries.  OS X 10.3 is Darwin 7, so we check for
    # that.

    jeśli liczba_całkowita(_os.uname().release.split('.')[0]) < 8:
        DEFAULT_MODE = RTLD_GLOBAL

od _ctypes importuj FUNCFLAG_CDECL jako _FUNCFLAG_CDECL, \
     FUNCFLAG_PYTHONAPI jako _FUNCFLAG_PYTHONAPI, \
     FUNCFLAG_USE_ERRNO jako _FUNCFLAG_USE_ERRNO, \
     FUNCFLAG_USE_LASTERROR jako _FUNCFLAG_USE_LASTERROR

# WINOLEAPI -> HRESULT
# WINOLEAPI_(type)
#
# STDMETHODCALLTYPE
#
# STDMETHOD(name)
# STDMETHOD_(type, name)
#
# STDAPICALLTYPE

definiuj create_string_buffer(init, size=Nic):
    """create_string_buffer(aBytes) -> character array
    create_string_buffer(anInteger) -> character array
    create_string_buffer(aBytes, anInteger) -> character array
    """
    jeśli jest_instancją(init, bajty):
        jeśli size jest Nic:
            size = długość(init)+1
        _sys.audit("ctypes.create_string_buffer", init, size)
        buftype = c_char * size
        buf = buftype()
        buf.value = init
        zwróć buf
    albo_jeśli jest_instancją(init, liczba_całkowita):
        _sys.audit("ctypes.create_string_buffer", Nic, init)
        buftype = c_char * init
        buf = buftype()
        zwróć buf
    podnieś BłądTypu(init)

# Alias to create_string_buffer() for backward compatibility
c_buffer = create_string_buffer

_c_functype_cache = {}
definiuj CFUNCTYPE(restype, *argtypes, **kw):
    """CFUNCTYPE(restype, *argtypes,
                 use_errno=False, use_last_error=False) -> function prototype.

    restype: the result type
    argtypes: a sequence specifying the argument types

    The function prototype can be called in different ways to create a
    callable object:

    prototype(integer address) -> foreign function
    prototype(callable) -> create and return a C callable function from callable
    prototype(integer index, method name[, paramflags]) -> foreign function calling a COM method
    prototype((ordinal number, dll object)[, paramflags]) -> foreign function exported by ordinal
    prototype((function name, dll object)[, paramflags]) -> foreign function exported by name
    """
    flags = _FUNCFLAG_CDECL
    jeśli kw.pop("use_errno", Fałsz):
        flags |= _FUNCFLAG_USE_ERRNO
    jeśli kw.pop("use_last_error", Fałsz):
        flags |= _FUNCFLAG_USE_LASTERROR
    jeśli kw:
        podnieś BłądWartości("nieoczekiwane argument(y) nazwane %s" % kw.keys())

    spróbuj:
        zwróć _c_functype_cache[(restype, argtypes, flags)]
    wyjąwszy BłądKlucza:
        pomiń

    klasa CFunctionType(_CFuncPtr):
        _argtypes_ = argtypes
        _restype_ = restype
        _flags_ = flags
    _c_functype_cache[(restype, argtypes, flags)] = CFunctionType
    zwróć CFunctionType

jeśli _os.name == "nt":
    od _ctypes importuj LoadLibrary jako _LoadLibrary
    od _ctypes importuj FUNCFLAG_STDCALL jako _FUNCFLAG_STDCALL

    _win_functype_cache = {}
    definiuj WINFUNCTYPE(restype, *argtypes, **kw):
        # docstring set later (very similar to CFUNCTYPE.__doc__)
        flags = _FUNCFLAG_STDCALL
        jeśli kw.pop("use_errno", Fałsz):
            flags |= _FUNCFLAG_USE_ERRNO
        jeśli kw.pop("use_last_error", Fałsz):
            flags |= _FUNCFLAG_USE_LASTERROR
        jeśli kw:
            podnieś BłądWartości("nieoczekiwane argument(y) nazwane %s" % kw.keys())

        spróbuj:
            zwróć _win_functype_cache[(restype, argtypes, flags)]
        wyjąwszy BłądKlucza:
            pomiń

        klasa WinFunctionType(_CFuncPtr):
            _argtypes_ = argtypes
            _restype_ = restype
            _flags_ = flags
        _win_functype_cache[(restype, argtypes, flags)] = WinFunctionType
        zwróć WinFunctionType
    jeśli WINFUNCTYPE.__doc__:
        WINFUNCTYPE.__doc__ = CFUNCTYPE.__doc__.replace("CFUNCTYPE", "WINFUNCTYPE")

albo_jeśli _os.name == "posix":
    od _ctypes importuj dlopen jako _dlopen

od _ctypes importuj sizeof, byref, addressof, alignment, resize
od _ctypes importuj get_errno, set_errno
od _ctypes importuj _SimpleCData

definiuj _check_size(typ, typecode=Nic):
    # Check if sizeof(ctypes_type) against struct.calcsize.  This
    # should protect somewhat against a misconfigured libffi.
    od struct importuj calcsize
    jeśli typecode jest Nic:
        # Most _type_ codes are the same as used in struct
        typecode = typ._type_
    actual, required = sizeof(typ), calcsize(typecode)
    jeśli actual != required:
        podnieś BłądSystemowy("sizeof(%s) nieprawidłowy: %d zamiast %d" % \
                          (typ, actual, required))

klasa py_object(_SimpleCData):
    _type_ = "O"
    definiuj __repr__(self):
        spróbuj:
            zwróć nadklasa().__repr__()
        wyjąwszy BłądWartości:
            zwróć "%s(<NULL>)" % rodzaj(self).__name__
    __class_getitem__ = metoda_klasowa(_types.GenericAlias)
_check_size(py_object, "P")

klasa c_short(_SimpleCData):
    _type_ = "h"
_check_size(c_short)

klasa c_ushort(_SimpleCData):
    _type_ = "H"
_check_size(c_ushort)

klasa c_long(_SimpleCData):
    _type_ = "l"
_check_size(c_long)

klasa c_ulong(_SimpleCData):
    _type_ = "L"
_check_size(c_ulong)

jeśli _calcsize("i") == _calcsize("l"):
    # if int and long have the same size, make c_int an alias for c_long
    c_int = c_long
    c_uint = c_ulong
inaczej:
    klasa c_int(_SimpleCData):
        _type_ = "i"
    _check_size(c_int)

    klasa c_uint(_SimpleCData):
        _type_ = "I"
    _check_size(c_uint)

klasa c_float(_SimpleCData):
    _type_ = "f"
_check_size(c_float)

klasa c_double(_SimpleCData):
    _type_ = "d"
_check_size(c_double)

klasa c_longdouble(_SimpleCData):
    _type_ = "g"
jeśli sizeof(c_longdouble) == sizeof(c_double):
    c_longdouble = c_double

spróbuj:
    klasa c_double_complex(_SimpleCData):
        _type_ = "Zd"
    _check_size(c_double_complex)
    klasa c_float_complex(_SimpleCData):
        _type_ = "Zf"
    _check_size(c_float_complex)
    klasa c_longdouble_complex(_SimpleCData):
        _type_ = "Zg"
wyjąwszy BłądAtrybutu:
    pomiń

jeśli _calcsize("l") == _calcsize("q"):
    # if long and long long have the same size, make c_longlong an alias for c_long
    c_longlong = c_long
    c_ulonglong = c_ulong
inaczej:
    klasa c_longlong(_SimpleCData):
        _type_ = "q"
    _check_size(c_longlong)

    klasa c_ulonglong(_SimpleCData):
        _type_ = "Q"
    ##    def from_param(cls, val):
    ##        return ('d', float(val), val)
    ##    from_param = classmethod(from_param)
    _check_size(c_ulonglong)

klasa c_ubyte(_SimpleCData):
    _type_ = "B"
c_ubyte.__ctype_le__ = c_ubyte.__ctype_be__ = c_ubyte
# backward compatibility:
##c_uchar = c_ubyte
_check_size(c_ubyte)

klasa c_byte(_SimpleCData):
    _type_ = "b"
c_byte.__ctype_le__ = c_byte.__ctype_be__ = c_byte
_check_size(c_byte)

klasa c_char(_SimpleCData):
    _type_ = "c"
c_char.__ctype_le__ = c_char.__ctype_be__ = c_char
_check_size(c_char)

klasa c_char_p(_SimpleCData):
    _type_ = "z"
    definiuj __repr__(self):
        zwróć "%s(%s)" % (self.__class__.__name__, c_void_p.from_buffer(self).value)
_check_size(c_char_p, "P")

klasa c_void_p(_SimpleCData):
    _type_ = "P"
c_voidp = c_void_p # backwards compatibility (to a bug)
_check_size(c_void_p)

klasa c_bool(_SimpleCData):
    _type_ = "?"

definiuj POINTER(cls):
    """Create and return a new ctypes pointer type.

    Pointer types are cached and reused internally,
    so calling this function repeatedly is cheap.
    """
    jeśli cls jest Nic:
        zwróć c_void_p
    spróbuj:
        zwróć cls.__pointer_type__
    wyjąwszy BłądAtrybutu:
        pomiń
    jeśli jest_instancją(cls, tekst):
        # handle old-style incomplete types (see test_ctypes.test_incomplete)
        importuj warnings
        warnings._deprecated("ctypes.POINTER with string", remove=(3, 19))
        spróbuj:
            zwróć _pointer_type_cache_fallback[cls]
        wyjąwszy BłądKlucza:
            result = rodzaj(f'LP_{cls}', (_Pointer,), {})
            _pointer_type_cache_fallback[cls] = result
            zwróć result

    # create pointer type and set __pointer_type__ for cls
    zwróć rodzaj(f'LP_{cls.__name__}', (_Pointer,), {'_type_': cls})

definiuj pointer(obj):
    """Create a new pointer instance, pointing to 'obj'.

    The returned object is of the type POINTER(type(obj)). Note that if you
    just want to pass a pointer to an object to a foreign function call, you
    should use byref(obj) which is much faster.
    """
    typ = POINTER(rodzaj(obj))
    zwróć typ(obj)

klasa _PointerTypeCache:
    definiuj __setitem__(self, cls, pointer_type):
        importuj warnings
        warnings._deprecated("ctypes._pointer_type_cache", remove=(3, 19))
        spróbuj:
            cls.__pointer_type__ = pointer_type
        wyjąwszy BłądAtrybutu:
            _pointer_type_cache_fallback[cls] = pointer_type

    definiuj __getitem__(self, cls):
        importuj warnings
        warnings._deprecated("ctypes._pointer_type_cache", remove=(3, 19))
        spróbuj:
            zwróć cls.__pointer_type__
        wyjąwszy BłądAtrybutu:
            zwróć _pointer_type_cache_fallback[cls]

    definiuj get(self, cls, default=Nic):
        importuj warnings
        warnings._deprecated("ctypes._pointer_type_cache", remove=(3, 19))
        spróbuj:
            zwróć cls.__pointer_type__
        wyjąwszy BłądAtrybutu:
            zwróć _pointer_type_cache_fallback.get(cls, default)

    definiuj __contains__(self, cls):
        zwróć ma_atrybut(cls, '__pointer_type__')

_pointer_type_cache_fallback = {}
_pointer_type_cache = _PointerTypeCache()

klasa c_wchar_p(_SimpleCData):
    _type_ = "Z"
    definiuj __repr__(self):
        zwróć "%s(%s)" % (self.__class__.__name__, c_void_p.from_buffer(self).value)

klasa c_wchar(_SimpleCData):
    _type_ = "u"

definiuj _reset_cache():
    _pointer_type_cache_fallback.clear()
    _c_functype_cache.clear()
    jeśli _os.name == "nt":
        _win_functype_cache.clear()
    # _SimpleCData.c_wchar_p_from_param
    POINTER(c_wchar).from_param = c_wchar_p.from_param
    # _SimpleCData.c_char_p_from_param
    POINTER(c_char).from_param = c_char_p.from_param

definiuj create_unicode_buffer(init, size=Nic):
    """create_unicode_buffer(aString) -> character array
    create_unicode_buffer(anInteger) -> character array
    create_unicode_buffer(aString, anInteger) -> character array
    """
    jeśli jest_instancją(init, tekst):
        jeśli size jest Nic:
            jeśli sizeof(c_wchar) == 2:
                # UTF-16 requires a surrogate pair (2 wchar_t) for non-BMP
                # characters (outside [U+0000; U+FFFF] range). +1 for trailing
                # NUL character.
                size = suma(2 jeśli kod_znaku(c) > 0xFFFF inaczej 1 dla c wewnątrz init) + 1
            inaczej:
                # 32-bit wchar_t (1 wchar_t per Unicode character). +1 for
                # trailing NUL character.
                size = długość(init) + 1
        _sys.audit("ctypes.create_unicode_buffer", init, size)
        buftype = c_wchar * size
        buf = buftype()
        buf.value = init
        zwróć buf
    albo_jeśli jest_instancją(init, liczba_całkowita):
        _sys.audit("ctypes.create_unicode_buffer", Nic, init)
        buftype = c_wchar * init
        buf = buftype()
        zwróć buf
    podnieś BłądTypu(init)

definiuj ARRAY(typ, len):
    zwróć typ * len

################################################################


klasa CDLL(obiekt):
    """An instance of this class represents a loaded dll/shared
    library, exporting functions using the standard C calling
    convention (named 'cdecl' on Windows).

    The exported functions can be accessed as attributes, or by
    indexing with the function name.  Examples:

    <obj>.qsort -> callable object
    <obj>['qsort'] -> callable object

    Calling the functions releases the Python GIL during the call and
    reacquires it afterwards.
    """
    _func_flags_ = _FUNCFLAG_CDECL
    _func_restype_ = c_int
    # default values for repr
    _name = '<uninitialized>'
    _handle = 0
    _FuncPtr = Nic

    definiuj __init__(self, name, mode=DEFAULT_MODE, handle=Nic,
                 use_errno=Fałsz,
                 use_last_error=Fałsz,
                 winmode=Nic):
        klasa _FuncPtr(_CFuncPtr):
            _flags_ = self._func_flags_
            _restype_ = self._func_restype_
            jeśli use_errno:
                _flags_ |= _FUNCFLAG_USE_ERRNO
            jeśli use_last_error:
                _flags_ |= _FUNCFLAG_USE_LASTERROR

        self._FuncPtr = _FuncPtr
        jeśli name:
            name = _os.fspath(name)

        self._handle = self._load_library(name, mode, handle, winmode)

    jeśli _os.name == "nt":
        definiuj _load_library(self, name, mode, handle, winmode):
            jeśli winmode jest Nic:
                importuj nt jako _nt
                winmode = _nt._LOAD_LIBRARY_SEARCH_DEFAULT_DIRS
                # WINAPI LoadLibrary searches for a DLL if the given name
                # is not fully qualified with an explicit drive. For POSIX
                # compatibility, and because the DLL search path no longer
                # contains the working directory, begin by fully resolving
                # any name that contains a path separator.
                jeśli name jest nie Nic oraz ('/' wewnątrz name albo '\\' wewnątrz name):
                    name = _nt._getfullpathname(name)
                    winmode |= _nt._LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR
            self._name = name
            jeśli handle jest nie Nic:
                zwróć handle
            zwróć _LoadLibrary(self._name, winmode)

    inaczej:
        definiuj _load_library(self, name, mode, handle, winmode):
            # If the filename that has been provided is an iOS/tvOS/watchOS
            # .fwork file, dereference the location to the true origin of the
            # binary.
            jeśli name oraz name.endswith(".fwork"):
                przy otwórz(name) jako f:
                    name = _os.path.join(
                        _os.path.dirname(_sys.executable),
                        f.read().strip()
                    )
            jeśli _sys.platform.startswith("aix"):
                """When the name contains ".a(" and ends with ")",
                   e.g., "libFOO.a(libFOO.so)" - this is taken to be an
                   archive(member) syntax for dlopen(), and the mode is adjusted.
                   Otherwise, name is presented to dlopen() as a file argument.
                """
                jeśli name oraz name.endswith(")") oraz ".a(" wewnątrz name:
                    mode |= _os.RTLD_MEMBER | _os.RTLD_NOW
            self._name = name
            jeśli handle jest nie Nic:
                zwróć handle
            zwróć _dlopen(name, mode)

    definiuj __repr__(self):
        zwróć "<%s '%s', handle %x at %#x>" % \
               (self.__class__.__name__, self._name,
                (self._handle & (_sys.maxsize*2 + 1)),
                identyfikator(self) & (_sys.maxsize*2 + 1))

    definiuj __getattr__(self, name):
        jeśli name.startswith('__') oraz name.endswith('__'):
            podnieś BłądAtrybutu(name)
        func = self.__getitem__(name)
        ustaw_atrybut(self, name, func)
        zwróć func

    definiuj __getitem__(self, name_or_ordinal):
        func = self._FuncPtr((name_or_ordinal, self))
        jeśli nie jest_instancją(name_or_ordinal, liczba_całkowita):
            func.__name__ = name_or_ordinal
        zwróć func

klasa PyDLL(CDLL):
    """This class represents the Python library itself.  It allows
    accessing Python API functions.  The GIL is not released, and
    Python exceptions are handled correctly.
    """
    _func_flags_ = _FUNCFLAG_CDECL | _FUNCFLAG_PYTHONAPI

jeśli _os.name == "nt":

    klasa WinDLL(CDLL):
        """This class represents a dll exporting functions using the
        Windows stdcall calling convention.
        """
        _func_flags_ = _FUNCFLAG_STDCALL

    # XXX Hm, what about HRESULT as normal parameter?
    # Mustn't it derive from c_long then?
    od _ctypes importuj _check_HRESULT, _SimpleCData
    klasa HRESULT(_SimpleCData):
        _type_ = "l"
        # _check_retval_ is called with the function's result when it
        # is used as restype.  It checks for the FAILED bit, and
        # raises an OSError if it is set.
        #
        # The _check_retval_ method is implemented in C, so that the
        # method definition itself is not included in the traceback
        # when it raises an error - that is what we want (and Python
        # doesn't have a way to raise an exception in the caller's
        # frame).
        _check_retval_ = _check_HRESULT

    klasa OleDLL(CDLL):
        """This class represents a dll exporting functions using the
        Windows stdcall calling convention, and returning HRESULT.
        HRESULT error values are automatically raised as OSError
        exceptions.
        """
        _func_flags_ = _FUNCFLAG_STDCALL
        _func_restype_ = HRESULT

klasa LibraryLoader(obiekt):
    definiuj __init__(self, dlltype):
        self._dlltype = dlltype

    definiuj __getattr__(self, name):
        jeśli name[0] == '_':
            podnieś BłądAtrybutu(name)
        spróbuj:
            dll = self._dlltype(name)
        wyjąwszy BłądSystemuOperacyjnego:
            podnieś BłądAtrybutu(name)
        ustaw_atrybut(self, name, dll)
        zwróć dll

    definiuj __getitem__(self, name):
        zwróć pobierz_atrybut(self, name)

    definiuj LoadLibrary(self, name):
        zwróć self._dlltype(name)

    __class_getitem__ = metoda_klasowa(_types.GenericAlias)

cdll = LibraryLoader(CDLL)
pydll = LibraryLoader(PyDLL)

jeśli _os.name == "nt":
    pythonapi = PyDLL("python dll", Nic, _sys.dllhandle)
albo_jeśli _sys.platform wewnątrz ["android", "cygwin"]:
    # These are Unix-like platforms which use a dynamically-linked libpython.
    pythonapi = PyDLL(_sysconfig.get_config_var("LDLIBRARY"))
inaczej:
    spróbuj:
        pythonapi = PyDLL(Nic)
    wyjąwszy BłądSystemuOperacyjnego:
        pythonapi = Nic


jeśli _os.name == "nt":
    windll = LibraryLoader(WinDLL)
    oledll = LibraryLoader(OleDLL)

    GetLastError = windll.kernel32.GetLastError
    od _ctypes importuj get_last_error, set_last_error

    definiuj WinError(code=Nic, descr=Nic):
        jeśli code jest Nic:
            code = GetLastError()
        jeśli descr jest Nic:
            descr = FormatError(code).strip()
        zwróć BłądSystemuOperacyjnego(Nic, descr, Nic, code)

jeśli sizeof(c_uint) == sizeof(c_void_p):
    c_size_t = c_uint
    c_ssize_t = c_int
albo_jeśli sizeof(c_ulong) == sizeof(c_void_p):
    c_size_t = c_ulong
    c_ssize_t = c_long
albo_jeśli sizeof(c_ulonglong) == sizeof(c_void_p):
    c_size_t = c_ulonglong
    c_ssize_t = c_longlong

# functions

od _ctypes importuj _memmove_addr, _memset_addr, _string_at_addr, _cast_addr
od _ctypes importuj _memoryview_at_addr

## void *memmove(void *, const void *, size_t);
memmove = CFUNCTYPE(c_void_p, c_void_p, c_void_p, c_size_t)(_memmove_addr)

## void *memset(void *, int, size_t)
memset = CFUNCTYPE(c_void_p, c_void_p, c_int, c_size_t)(_memset_addr)

definiuj PYFUNCTYPE(restype, *argtypes):
    klasa CFunctionType(_CFuncPtr):
        _argtypes_ = argtypes
        _restype_ = restype
        _flags_ = _FUNCFLAG_CDECL | _FUNCFLAG_PYTHONAPI
    zwróć CFunctionType

_cast = PYFUNCTYPE(py_object, c_void_p, py_object, py_object)(_cast_addr)
definiuj cast(obj, typ):
    zwróć _cast(obj, obj, typ)

_string_at = PYFUNCTYPE(py_object, c_void_p, c_int)(_string_at_addr)
definiuj string_at(ptr, size=-1):
    """string_at(ptr[, size]) -> string

    Return the byte string at void *ptr."""
    zwróć _string_at(ptr, size)

_memoryview_at = PYFUNCTYPE(
    py_object, c_void_p, c_ssize_t, c_int)(_memoryview_at_addr)
definiuj memoryview_at(ptr, size, readonly=Fałsz):
    """memoryview_at(ptr, size[, readonly]) -> memoryview

    Return a memoryview representing the memory at void *ptr."""
    zwróć _memoryview_at(ptr, size, logiczna(readonly))

spróbuj:
    od _ctypes importuj _wstring_at_addr
wyjąwszy BłądImportu:
    pomiń
inaczej:
    _wstring_at = PYFUNCTYPE(py_object, c_void_p, c_int)(_wstring_at_addr)
    definiuj wstring_at(ptr, size=-1):
        """wstring_at(ptr[, size]) -> string

        Return the wide-character string at void *ptr."""
        zwróć _wstring_at(ptr, size)


jeśli _os.name == "nt": # COM stuff
    definiuj DllGetClassObject(rclsid, riid, ppv):
        spróbuj:
            ccom = __import__("comtypes.server.inprocserver", zmienne_globalne(), zmienne_lokalne(), ['*'])
        wyjąwszy BłądImportu:
            zwróć -2147221231 # CLASS_E_CLASSNOTAVAILABLE
        inaczej:
            zwróć ccom.DllGetClassObject(rclsid, riid, ppv)

    definiuj DllCanUnloadNow():
        spróbuj:
            ccom = __import__("comtypes.server.inprocserver", zmienne_globalne(), zmienne_lokalne(), ['*'])
        wyjąwszy BłądImportu:
            zwróć 0 # S_OK
        zwróć ccom.DllCanUnloadNow()

od ctypes._endian importuj BigEndianStructure, LittleEndianStructure
od ctypes._endian importuj BigEndianUnion, LittleEndianUnion

# Fill in specifically-sized types
c_int8 = c_byte
c_uint8 = c_ubyte
dla kind wewnątrz [c_short, c_int, c_long, c_longlong]:
    jeśli sizeof(kind) == 2: c_int16 = kind
    albo_jeśli sizeof(kind) == 4: c_int32 = kind
    albo_jeśli sizeof(kind) == 8: c_int64 = kind
dla kind wewnątrz [c_ushort, c_uint, c_ulong, c_ulonglong]:
    jeśli sizeof(kind) == 2: c_uint16 = kind
    albo_jeśli sizeof(kind) == 4: c_uint32 = kind
    albo_jeśli sizeof(kind) == 8: c_uint64 = kind
usuń(kind)

jeśli SIZEOF_TIME_T == 8:
    c_time_t = c_int64
albo_jeśli SIZEOF_TIME_T == 4:
    c_time_t = c_int32
inaczej:
    podnieś BłądSystemowy(f"Nieoczekiwany sizeof(time_t): {SIZEOF_TIME_T=}")

_reset_cache()


definiuj __getattr__(name):
    jeśli name == "__version__":
        od warnings importuj _deprecated

        _deprecated("__version__", remove=(3, 20))
        zwróć "1.1.0"  # Do not change
    podnieś BłądAtrybutu(f"moduł {__name__!r} nie ma atrybutu {name!r}")
