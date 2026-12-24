#
# Module which supports allocation of ctypes objects from shared memory
#
# multiprocessing/sharedctypes.py
#
# Copyright (c) 2006-2008, R Oudkerk
# Licensed to PSF under a Contributor Agreement.
#

importuj ctypes
importuj weakref

od . importuj heap
od . importuj get_context

od .context importuj reduction, assert_spawning
_ForkingPickler = reduction.ForkingPickler

__all__ = ['RawValue', 'RawArray', 'Value', 'Array', 'copy', 'synchronized']

#
#
#

typecode_to_type = {
    'c': ctypes.c_char,     'u': ctypes.c_wchar,
    'b': ctypes.c_byte,     'B': ctypes.c_ubyte,
    'h': ctypes.c_short,    'H': ctypes.c_ushort,
    'i': ctypes.c_int,      'I': ctypes.c_uint,
    'l': ctypes.c_long,     'L': ctypes.c_ulong,
    'q': ctypes.c_longlong, 'Q': ctypes.c_ulonglong,
    'f': ctypes.c_float,    'd': ctypes.c_double
    }

#
#
#

definiuj _new_value(type_):
    spróbuj:
        size = ctypes.sizeof(type_)
    wyjąwszy BłądTypu jako e:
        podnieś BłądTypu("nieprawidłowy typecode (musi być typem ctypes lub jednym z c, b, B, u, h, H, i, I, l, L, q, Q, f lub d)") od e

    wrapper = heap.BufferWrapper(size)
    zwróć rebuild_ctype(type_, wrapper, Nic)

definiuj RawValue(typecode_or_type, *args):
    '''
    Returns a ctypes object allocated from shared memory
    '''
    type_ = typecode_to_type.get(typecode_or_type, typecode_or_type)
    obj = _new_value(type_)
    ctypes.memset(ctypes.addressof(obj), 0, ctypes.sizeof(obj))
    obj.__init__(*args)
    zwróć obj

definiuj RawArray(typecode_or_type, size_or_initializer):
    '''
    Returns a ctypes array allocated from shared memory
    '''
    type_ = typecode_to_type.get(typecode_or_type, typecode_or_type)
    jeśli jest_instancją(size_or_initializer, liczba_całkowita):
        type_ = type_ * size_or_initializer
        obj = _new_value(type_)
        ctypes.memset(ctypes.addressof(obj), 0, ctypes.sizeof(obj))
        zwróć obj
    inaczej:
        type_ = type_ * długość(size_or_initializer)
        result = _new_value(type_)
        result.__init__(*size_or_initializer)
        zwróć result

definiuj Value(typecode_or_type, *args, lock=Prawda, ctx=Nic):
    '''
    Return a synchronization wrapper for a Value
    '''
    obj = RawValue(typecode_or_type, *args)
    jeśli lock jest Fałsz:
        zwróć obj
    jeśli lock wewnątrz (Prawda, Nic):
        ctx = ctx albo get_context()
        lock = ctx.RLock()
    jeśli nie ma_atrybut(lock, 'acquire'):
        podnieś BłądAtrybutu("%r nie ma metody 'acquire'" % lock)
    zwróć synchronized(obj, lock, ctx=ctx)

definiuj Array(typecode_or_type, size_or_initializer, *, lock=Prawda, ctx=Nic):
    '''
    Return a synchronization wrapper for a RawArray
    '''
    obj = RawArray(typecode_or_type, size_or_initializer)
    jeśli lock jest Fałsz:
        zwróć obj
    jeśli lock wewnątrz (Prawda, Nic):
        ctx = ctx albo get_context()
        lock = ctx.RLock()
    jeśli nie ma_atrybut(lock, 'acquire'):
        podnieś BłądAtrybutu("%r nie ma metody 'acquire'" % lock)
    zwróć synchronized(obj, lock, ctx=ctx)

definiuj copy(obj):
    new_obj = _new_value(rodzaj(obj))
    ctypes.pointer(new_obj)[0] = obj
    zwróć new_obj

definiuj synchronized(obj, lock=Nic, ctx=Nic):
    zapewnij nie jest_instancją(obj, SynchronizedBase), 'object already synchronized'
    ctx = ctx albo get_context()

    jeśli jest_instancją(obj, ctypes._SimpleCData):
        zwróć Synchronized(obj, lock, ctx)
    albo_jeśli jest_instancją(obj, ctypes.Array):
        jeśli obj._type_ jest ctypes.c_char:
            zwróć SynchronizedString(obj, lock, ctx)
        zwróć SynchronizedArray(obj, lock, ctx)
    inaczej:
        cls = rodzaj(obj)
        spróbuj:
            scls = class_cache[cls]
        wyjąwszy BłądKlucza:
            names = [field[0] dla field wewnątrz cls._fields_]
            d = {name: make_property(name) dla name wewnątrz names}
            classname = 'Synchronized' + cls.__name__
            scls = class_cache[cls] = rodzaj(classname, (SynchronizedBase,), d)
        zwróć scls(obj, lock, ctx)

#
# Functions for pickling/unpickling
#

definiuj reduce_ctype(obj):
    assert_spawning(obj)
    jeśli jest_instancją(obj, ctypes.Array):
        zwróć rebuild_ctype, (obj._type_, obj._wrapper, obj._length_)
    inaczej:
        zwróć rebuild_ctype, (rodzaj(obj), obj._wrapper, Nic)

definiuj rebuild_ctype(type_, wrapper, length):
    jeśli length jest nie Nic:
        type_ = type_ * length
    _ForkingPickler.register(type_, reduce_ctype)
    buf = wrapper.create_memoryview()
    obj = type_.from_buffer(buf)
    obj._wrapper = wrapper
    zwróć obj

#
# Function to create properties
#

definiuj make_property(name):
    spróbuj:
        zwróć prop_cache[name]
    wyjąwszy BłądKlucza:
        d = {}
        wykonaj(template % ((name,)*7), d)
        prop_cache[name] = d[name]
        zwróć d[name]

template = '''
def get%s(self):
    self.acquire()
    try:
        return self._obj.%s
    finally:
        self.release()
def set%s(self, value):
    self.acquire()
    try:
        self._obj.%s = value
    finally:
        self.release()
%s = właściwość(get%s, set%s)
'''

prop_cache = {}
class_cache = weakref.WeakKeyDictionary()

#
# Synchronized wrappers
#

klasa SynchronizedBase(obiekt):

    definiuj __init__(self, obj, lock=Nic, ctx=Nic):
        self._obj = obj
        jeśli lock:
            self._lock = lock
        inaczej:
            ctx = ctx albo get_context(force=Prawda)
            self._lock = ctx.RLock()
        self.acquire = self._lock.acquire
        self.release = self._lock.release

    definiuj __enter__(self):
        zwróć self._lock.__enter__()

    definiuj __exit__(self, *args):
        zwróć self._lock.__exit__(*args)

    definiuj __reduce__(self):
        assert_spawning(self)
        zwróć synchronized, (self._obj, self._lock)

    definiuj get_obj(self):
        zwróć self._obj

    definiuj get_lock(self):
        zwróć self._lock

    definiuj __repr__(self):
        zwróć '<%s wrapper for %s>' % (rodzaj(self).__name__, self._obj)


klasa Synchronized(SynchronizedBase):
    value = make_property('value')


klasa SynchronizedArray(SynchronizedBase):

    definiuj __len__(self):
        zwróć długość(self._obj)

    definiuj __getitem__(self, i):
        przy self:
            zwróć self._obj[i]

    definiuj __setitem__(self, i, value):
        przy self:
            self._obj[i] = value

    definiuj __getslice__(self, start, stop):
        przy self:
            zwróć self._obj[start:stop]

    definiuj __setslice__(self, start, stop, values):
        przy self:
            self._obj[start:stop] = values


klasa SynchronizedString(SynchronizedArray):
    value = make_property('value')
    raw = make_property('raw')
