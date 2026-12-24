"""Create portable serialized representations of Python objects.

See module copyreg for a mechanism for registering custom picklers.
See module pickletools source for extensive comments.

Classes:

    Pickler
    Unpickler

Functions:

    dump(object, file)
    dumps(object) -> string
    load(file) -> object
    loads(bytes) -> object

Misc variables:

    format_version
    compatible_formats

"""

od types importuj FunctionType
od copyreg importuj dispatch_table
od copyreg importuj _extension_registry, _inverted_registry, _extension_cache
od itertools importuj batched
od functools importuj partial
importuj sys
od sys importuj maxsize
od struct importuj pack, unpack
importuj io
importuj codecs
importuj _compat_pickle

__all__ = ["PickleError", "PicklingError", "UnpicklingError", "Pickler",
           "Unpickler", "dump", "dumps", "load", "loads"]

spróbuj:
    od _pickle importuj PickleBuffer
    __all__.append("PickleBuffer")
    _HAVE_PICKLE_BUFFER = Prawda
wyjąwszy BłądImportu:
    _HAVE_PICKLE_BUFFER = Fałsz


# Shortcut for use in isinstance testing
bytes_types = (bajty, tablica_bajtów)

# These are purely informational; no code uses these.
format_version = "5.0"                  # File format version we write
compatible_formats = ["1.0",            # Original protocol 0
                      "1.1",            # Protocol 0 with INST added
                      "1.2",            # Original protocol 1
                      "1.3",            # Protocol 1 with BINFLOAT added
                      "2.0",            # Protocol 2
                      "3.0",            # Protocol 3
                      "4.0",            # Protocol 4
                      "5.0",            # Protocol 5
                      ]                 # Old format versions we can read

# This is the highest protocol number we know how to read.
HIGHEST_PROTOCOL = 5

# The protocol we write by default.  May be less than HIGHEST_PROTOCOL.
# Only bump this if the oldest still supported version of Python already
# includes it.
DEFAULT_PROTOCOL = 5

klasa PickleError(Wyjątek):
    """A common base class for the other pickling exceptions."""
    pomiń

klasa PicklingError(PickleError):
    """This exception is raised when an unpicklable object is passed to the
    dump() method.

    """
    pomiń

klasa UnpicklingError(PickleError):
    """This exception is raised when there is a problem unpickling an object,
    such as a security violation.

    Note that other exceptions may also be raised during unpickling, including
    (but not necessarily limited to) AttributeError, EOFError, ImportError,
    and IndexError.

    """
    pomiń

# An instance of _Stop is raised by Unpickler.load_stop() in response to
# the STOP opcode, passing the object that is the result of unpickling.
klasa _Stop(Wyjątek):
    definiuj __init__(self, value):
        self.value = value

# Pickle opcodes.  See pickletools.py for extensive docs.  The listing
# here is in kind-of alphabetical order of 1-character pickle code.
# pickletools groups them by purpose.

MARK           = b'('   # push special markobject on stack
STOP           = b'.'   # every pickle ends with STOP
POP            = b'0'   # discard topmost stack item
POP_MARK       = b'1'   # discard stack top through topmost markobject
DUP            = b'2'   # duplicate top stack item
FLOAT          = b'F'   # push float object; decimal string argument
INT            = b'I'   # push integer or bool; decimal string argument
BININT         = b'J'   # push four-byte signed int
BININT1        = b'K'   # push 1-byte unsigned int
LONG           = b'L'   # push long; decimal string argument
BININT2        = b'M'   # push 2-byte unsigned int
NONE           = b'N'   # push None
PERSID         = b'P'   # push persistent object; id is taken from string arg
BINPERSID      = b'Q'   #  "       "         "  ;  "  "   "     "  stack
REDUCE         = b'R'   # apply callable to argtuple, both on stack
STRING         = b'S'   # push string; NL-terminated string argument
BINSTRING      = b'T'   # push string; counted binary string argument
SHORT_BINSTRING= b'U'   #  "     "   ;    "      "       "      " < 256 bytes
UNICODE        = b'V'   # push Unicode string; raw-unicode-escaped'd argument
BINUNICODE     = b'X'   #   "     "       "  ; counted UTF-8 string argument
APPEND         = b'a'   # append stack top to list below it
BUILD          = b'b'   # call __setstate__ or __dict__.update()
GLOBAL         = b'c'   # push self.find_class(modname, name); 2 string args
DICT           = b'd'   # build a dict from stack items
EMPTY_DICT     = b'}'   # push empty dict
APPENDS        = b'e'   # extend list on stack by topmost stack slice
GET            = b'g'   # push item from memo on stack; index is string arg
BINGET         = b'h'   #   "    "    "    "   "   "  ;   "    " 1-byte arg
INST           = b'i'   # build & push class instance
LONG_BINGET    = b'j'   # push item from memo on stack; index is 4-byte arg
LIST           = b'l'   # build list from topmost stack items
EMPTY_LIST     = b']'   # push empty list
OBJ            = b'o'   # build & push class instance
PUT            = b'p'   # store stack top in memo; index is string arg
BINPUT         = b'q'   #   "     "    "   "   " ;   "    " 1-byte arg
LONG_BINPUT    = b'r'   #   "     "    "   "   " ;   "    " 4-byte arg
SETITEM        = b's'   # add key+value pair to dict
TUPLE          = b't'   # build tuple from topmost stack items
EMPTY_TUPLE    = b')'   # push empty tuple
SETITEMS       = b'u'   # modify dict by adding topmost key+value pairs
BINFLOAT       = b'G'   # push float; arg is 8-byte float encoding

TRUE           = b'I01\n'  # not an opcode; see INT docs in pickletools.py
FALSE          = b'I00\n'  # not an opcode; see INT docs in pickletools.py

# Protocol 2

PROTO          = b'\x80'  # identify pickle protocol
NEWOBJ         = b'\x81'  # build object by applying cls.__new__ to argtuple
EXT1           = b'\x82'  # push object from extension registry; 1-byte index
EXT2           = b'\x83'  # ditto, but 2-byte index
EXT4           = b'\x84'  # ditto, but 4-byte index
TUPLE1         = b'\x85'  # build 1-tuple from stack top
TUPLE2         = b'\x86'  # build 2-tuple from two topmost stack items
TUPLE3         = b'\x87'  # build 3-tuple from three topmost stack items
NEWTRUE        = b'\x88'  # push True
NEWFALSE       = b'\x89'  # push False
LONG1          = b'\x8a'  # push long from < 256 bytes
LONG4          = b'\x8b'  # push really big long

_tuplesize2code = [EMPTY_TUPLE, TUPLE1, TUPLE2, TUPLE3]

# Protocol 3 (Python 3.x)

BINBYTES       = b'B'   # push bytes; counted binary string argument
SHORT_BINBYTES = b'C'   #  "     "   ;    "      "       "      " < 256 bytes

# Protocol 4

SHORT_BINUNICODE = b'\x8c'  # push short string; UTF-8 length < 256 bytes
BINUNICODE8      = b'\x8d'  # push very long string
BINBYTES8        = b'\x8e'  # push very long bytes string
EMPTY_SET        = b'\x8f'  # push empty set on the stack
ADDITEMS         = b'\x90'  # modify set by adding topmost stack items
FROZENSET        = b'\x91'  # build frozenset from topmost stack items
NEWOBJ_EX        = b'\x92'  # like NEWOBJ but work with keyword only arguments
STACK_GLOBAL     = b'\x93'  # same as GLOBAL but using names on the stacks
MEMOIZE          = b'\x94'  # store top of the stack in memo
FRAME            = b'\x95'  # indicate the beginning of a new frame

# Protocol 5

BYTEARRAY8       = b'\x96'  # push bytearray
NEXT_BUFFER      = b'\x97'  # push next out-of-band buffer
READONLY_BUFFER  = b'\x98'  # make top of stack readonly

__all__.extend(x dla x wewnątrz spis_atrybutów() jeśli x.isupper() oraz nie x.startswith('_'))


# Data larger than this will be read in chunks, to prevent extreme
# overallocation.
_MIN_READ_BUF_SIZE = (1 << 20)


klasa _Framer:

    _FRAME_SIZE_MIN = 4
    _FRAME_SIZE_TARGET = 64 * 1024

    definiuj __init__(self, file_write):
        self.file_write = file_write
        self.current_frame = Nic

    definiuj start_framing(self):
        self.current_frame = io.BytesIO()

    definiuj end_framing(self):
        jeśli self.current_frame oraz self.current_frame.tell() > 0:
            self.commit_frame(force=Prawda)
            self.current_frame = Nic

    definiuj commit_frame(self, force=Fałsz):
        jeśli self.current_frame:
            f = self.current_frame
            jeśli f.tell() >= self._FRAME_SIZE_TARGET albo force:
                data = f.getbuffer()
                write = self.file_write
                jeśli długość(data) >= self._FRAME_SIZE_MIN:
                    # Issue a single call to the write method of the underlying
                    # file object for the frame opcode with the size of the
                    # frame. The concatenation is expected to be less expensive
                    # than issuing an additional call to write.
                    write(FRAME + pack("<Q", długość(data)))

                # Issue a separate call to write to append the frame
                # contents without concatenation to the above to avoid a
                # memory copy.
                write(data)

                # Start the new frame with a new io.BytesIO instance so that
                # the file object can have delayed access to the previous frame
                # contents via an unreleased memoryview of the previous
                # io.BytesIO instance.
                self.current_frame = io.BytesIO()

    definiuj write(self, data):
        jeśli self.current_frame:
            zwróć self.current_frame.write(data)
        inaczej:
            zwróć self.file_write(data)

    definiuj write_large_bytes(self, header, payload):
        write = self.file_write
        jeśli self.current_frame:
            # Terminate the current frame and flush it to the file.
            self.commit_frame(force=Prawda)

        # Perform direct write of the header and payload of the large binary
        # object. Be careful not to concatenate the header and the payload
        # prior to calling 'write' as we do not want to allocate a large
        # temporary bytes object.
        # We intentionally do not insert a protocol 4 frame opcode to make
        # it possible to optimize file.read calls in the loader.
        write(header)
        write(payload)


klasa _Unframer:

    definiuj __init__(self, file_read, file_readline, file_tell=Nic):
        self.file_read = file_read
        self.file_readline = file_readline
        self.current_frame = Nic

    definiuj readinto(self, buf):
        jeśli self.current_frame:
            n = self.current_frame.readinto(buf)
            jeśli n == 0 oraz długość(buf) != 0:
                self.current_frame = Nic
                n = długość(buf)
                buf[:] = self.file_read(n)
                zwróć n
            jeśli n < długość(buf):
                podnieś UnpicklingError(
                    "pickle wyczerpany przed końcem ramki")
            zwróć n
        inaczej:
            n = długość(buf)
            buf[:] = self.file_read(n)
            zwróć n

    definiuj read(self, n):
        jeśli self.current_frame:
            data = self.current_frame.read(n)
            jeśli nie data oraz n != 0:
                self.current_frame = Nic
                zwróć self.file_read(n)
            jeśli długość(data) < n:
                podnieś UnpicklingError(
                    "pickle wyczerpany przed końcem ramki")
            zwróć data
        inaczej:
            zwróć self._chunked_file_read(n)

    definiuj readline(self):
        jeśli self.current_frame:
            data = self.current_frame.readline()
            jeśli nie data:
                self.current_frame = Nic
                zwróć self.file_readline()
            jeśli data[-1] != b'\n'[0]:
                podnieś UnpicklingError(
                    "pickle wyczerpany przed końcem ramki")
            zwróć data
        inaczej:
            zwróć self.file_readline()

    definiuj _chunked_file_read(self, size):
        cursize = minimum(size, _MIN_READ_BUF_SIZE)
        b = self.file_read(cursize)
        dopóki cursize < size oraz długość(b) == cursize:
            delta = minimum(cursize, size - cursize)
            b += self.file_read(delta)
            cursize += delta
        zwróć b

    definiuj load_frame(self, frame_size):
        jeśli self.current_frame oraz self.current_frame.read() != b'':
            podnieś UnpicklingError(
                "początek nowej ramki przed końcem bieżącej ramki")
        data = self._chunked_file_read(frame_size)
        jeśli długość(data) < frame_size:
            podnieś BłądKońcaPliku
        self.current_frame = io.BytesIO(data)


# Tools used for pickling.

definiuj _getattribute(obj, dotted_path):
    dla subpath wewnątrz dotted_path:
        obj = pobierz_atrybut(obj, subpath)
    zwróć obj

definiuj whichmodule(obj, name):
    """Find the module an object belong to."""
    dotted_path = name.split('.')
    module_name = pobierz_atrybut(obj, '__module__', Nic)
    jeśli '<locals>' wewnątrz dotted_path:
        podnieś PicklingError(f"Nie można zserializować lokalnego obiektu {obj!r}")
    jeśli module_name jest Nic:
        # Protect the iteration by using a list copy of sys.modules against dynamic
        # modules that trigger imports of other modules upon calls to getattr.
        dla module_name, module wewnątrz sys.modules.copy().items():
            jeśli (module_name == '__main__'
                albo module_name == '__mp_main__'  # bpo-42406
                albo module jest Nic):
                kontynuuj
            spróbuj:
                jeśli _getattribute(module, dotted_path) jest obj:
                    zwróć module_name
            wyjąwszy BłądAtrybutu:
                pomiń
        module_name = '__main__'

    spróbuj:
        __import__(module_name, level=0)
        module = sys.modules[module_name]
    wyjąwszy (BłądImportu, BłądWartości, BłądKlucza) jako exc:
        podnieś PicklingError(f"Nie można zserializować {obj!r}: {exc!s}")
    spróbuj:
        jeśli _getattribute(module, dotted_path) jest obj:
            zwróć module_name
    wyjąwszy BłądAtrybutu:
        podnieś PicklingError(f"Nie można zserializować {obj!r}: nie znaleziono go jako {module_name}.{name}")

    podnieś PicklingError(
        f"Nie można zserializować {obj!r}: to nie jest ten sam obiekt co {module_name}.{name}")

definiuj encode_long(x):
    r"""Encode a long to a two's complement little-endian binary string.
    Note that 0 is a special case, returning an empty string, to save a
    byte in the LONG1 pickling context.

    >>> encode_long(0)
    b''
    >>> encode_long(255)
    b'\xff\x00'
    >>> encode_long(32767)
    b'\xff\x7f'
    >>> encode_long(-256)
    b'\x00\xff'
    >>> encode_long(-32768)
    b'\x00\x80'
    >>> encode_long(-128)
    b'\x80'
    >>> encode_long(127)
    b'\x7f'
    >>>
    """
    jeśli x == 0:
        zwróć b''
    nbytes = (x.bit_length() >> 3) + 1
    result = x.to_bytes(nbytes, byteorder='little', signed=Prawda)
    jeśli x < 0 oraz nbytes > 1:
        jeśli result[-1] == 0xff oraz (result[-2] & 0x80) != 0:
            result = result[:-1]
    zwróć result

definiuj decode_long(data):
    r"""Decode a long from a two's complement little-endian binary string.

    >>> decode_long(b'')
    0
    >>> decode_long(b"\xff\x00")
    255
    >>> decode_long(b"\xff\x7f")
    32767
    >>> decode_long(b"\x00\xff")
    -256
    >>> decode_long(b"\x00\x80")
    -32768
    >>> decode_long(b"\x80")
    -128
    >>> decode_long(b"\x7f")
    127
    """
    zwróć liczba_całkowita.from_bytes(data, byteorder='little', signed=Prawda)

definiuj _T(obj):
    cls = rodzaj(obj)
    module = cls.__module__
    jeśli module wewnątrz (Nic, 'builtins', '__main__'):
        zwróć cls.__qualname__
    zwróć f'{module}.{cls.__qualname__}'


_NoValue = obiekt()

# Pickling machinery

klasa _Pickler:

    definiuj __init__(self, file, protocol=Nic, *, fix_imports=Prawda,
                 buffer_callback=Nic):
        """This takes a binary file for writing a pickle data stream.

        The optional *protocol* argument tells the pickler to use the
        given protocol; supported protocols are 0, 1, 2, 3, 4 and 5.
        The default protocol is 5. It was introduced in Python 3.8, and
        is incompatible with previous versions.

        Specifying a negative protocol version selects the highest
        protocol version supported.  The higher the protocol used, the
        more recent the version of Python needed to read the pickle
        produced.

        The *file* argument must have a write() method that accepts a
        single bytes argument. It can thus be a file object opened for
        binary writing, an io.BytesIO instance, or any other custom
        object that meets this interface.

        If *fix_imports* is True and *protocol* is less than 3, pickle
        will try to map the new Python 3 names to the old module names
        used in Python 2, so that the pickle data stream is readable
        with Python 2.

        If *buffer_callback* is None (the default), buffer views are
        serialized into *file* as part of the pickle stream.

        If *buffer_callback* is not None, then it can be called any number
        of times with a buffer view.  If the callback returns a false value
        (such as None), the given buffer is out-of-band; otherwise the
        buffer is serialized in-band, i.e. inside the pickle stream.

        It is an error if *buffer_callback* is not None and *protocol*
        is None or smaller than 5.
        """
        jeśli protocol jest Nic:
            protocol = DEFAULT_PROTOCOL
        jeśli protocol < 0:
            protocol = HIGHEST_PROTOCOL
        albo_jeśli nie 0 <= protocol <= HIGHEST_PROTOCOL:
            podnieś BłądWartości("protokół pickle musi być <= %d" % HIGHEST_PROTOCOL)
        jeśli buffer_callback jest nie Nic oraz protocol < 5:
            podnieś BłądWartości("buffer_callback wymaga protokołu >= 5")
        self._buffer_callback = buffer_callback
        spróbuj:
            self._file_write = file.write
        wyjąwszy BłądAtrybutu:
            podnieś BłądTypu("plik musi mieć atrybut 'write'")
        self.framer = _Framer(self._file_write)
        self.write = self.framer.write
        self._write_large_bytes = self.framer.write_large_bytes
        self.memo = {}
        self.proto = liczba_całkowita(protocol)
        self.bin = protocol >= 1
        self.fast = 0
        self.fix_imports = fix_imports oraz protocol < 3

    definiuj clear_memo(self):
        """Clears the pickler's "memo".

        The memo is the data structure that remembers which objects the
        pickler has already seen, so that shared or recursive objects
        are pickled by reference and not by value.  This method is
        useful when re-using picklers.
        """
        self.memo.clear()

    definiuj dump(self, obj):
        """Write a pickled representation of obj to the open file."""
        # Check whether Pickler was initialized correctly. This is
        # only needed to mimic the behavior of _pickle.Pickler.dump().
        jeśli nie ma_atrybut(self, "_file_write"):
            podnieś PicklingError("Pickler.__init__() nie został wywołany przez %s.__init__()" % (self.__class__.__name__,))
        jeśli self.proto >= 2:
            self.write(PROTO + pack("<B", self.proto))
        jeśli self.proto >= 4:
            self.framer.start_framing()
        self.save(obj)
        self.write(STOP)
        self.framer.end_framing()

    definiuj memoize(self, obj):
        """Store an object in the memo."""

        # The Pickler memo is a dictionary mapping object ids to 2-tuples
        # that contain the Unpickler memo key and the object being memoized.
        # The memo key is written to the pickle and will become
        # the key in the Unpickler's memo.  The object is stored in the
        # Pickler memo so that transient objects are kept alive during
        # pickling.

        # The use of the Unpickler memo length as the memo key is just a
        # convention.  The only requirement is that the memo values be unique.
        # But there appears no advantage to any other scheme, and this
        # scheme allows the Unpickler memo to be implemented as a plain (but
        # growable) array, indexed by memo key.
        jeśli self.fast:
            zwróć
        zapewnij identyfikator(obj) nie wewnątrz self.memo
        idx = długość(self.memo)
        self.write(self.put(idx))
        self.memo[identyfikator(obj)] = idx, obj

    # Return a PUT (BINPUT, LONG_BINPUT) opcode string, with argument i.
    definiuj put(self, idx):
        jeśli self.proto >= 4:
            zwróć MEMOIZE
        albo_jeśli self.bin:
            jeśli idx < 256:
                zwróć BINPUT + pack("<B", idx)
            inaczej:
                zwróć LONG_BINPUT + pack("<I", idx)
        inaczej:
            zwróć PUT + reprezentacja(idx).encode("ascii") + b'\n'

    # Return a GET (BINGET, LONG_BINGET) opcode string, with argument i.
    definiuj get(self, i):
        jeśli self.bin:
            jeśli i < 256:
                zwróć BINGET + pack("<B", i)
            inaczej:
                zwróć LONG_BINGET + pack("<I", i)

        zwróć GET + reprezentacja(i).encode("ascii") + b'\n'

    definiuj save(self, obj, save_persistent_id=Prawda):
        self.framer.commit_frame()

        # Check for persistent id (defined by a subclass)
        jeśli save_persistent_id:
            pid = self.persistent_id(obj)
            jeśli pid jest nie Nic:
                self.save_pers(pid)
                zwróć

        # Check the memo
        x = self.memo.get(identyfikator(obj))
        jeśli x jest nie Nic:
            self.write(self.get(x[0]))
            zwróć

        rv = Niezaimplementowane
        reduce = pobierz_atrybut(self, "reducer_override", _NoValue)
        jeśli reduce jest nie _NoValue:
            rv = reduce(obj)

        jeśli rv jest Niezaimplementowane:
            # Check the type dispatch table
            t = rodzaj(obj)
            f = self.dispatch.get(t)
            jeśli f jest nie Nic:
                f(self, obj)  # Call unbound method with explicit self
                zwróć

            # Check private dispatch table if any, or else
            # copyreg.dispatch_table
            reduce = pobierz_atrybut(self, 'dispatch_table', dispatch_table).get(t, _NoValue)
            jeśli reduce jest nie _NoValue:
                rv = reduce(obj)
            inaczej:
                # Check for a class with a custom metaclass; treat as regular
                # class
                jeśli jest_podklasą(t, rodzaj):
                    self.save_global(obj)
                    zwróć

                # Check for a __reduce_ex__ method, fall back to __reduce__
                reduce = pobierz_atrybut(obj, "__reduce_ex__", _NoValue)
                jeśli reduce jest nie _NoValue:
                    rv = reduce(self.proto)
                inaczej:
                    reduce = pobierz_atrybut(obj, "__reduce__", _NoValue)
                    jeśli reduce jest nie _NoValue:
                        rv = reduce()
                    inaczej:
                        podnieś PicklingError(f"Nie można zserializować obiektu {_T(t)}")

        # Check for string returned by reduce(), meaning "save as global"
        jeśli jest_instancją(rv, tekst):
            self.save_global(obj, rv)
            zwróć

        spróbuj:
            # Assert that reduce() returned a tuple
            jeśli nie jest_instancją(rv, krotka):
                podnieś PicklingError(f'__reduce__ musi zwrócić łańcuch lub krotkę, a nie {_T(rv)}')

            # Assert that it returned an appropriately sized tuple
            l = długość(rv)
            jeśli nie (2 <= l <= 6):
                podnieś PicklingError("krotka zwrócona przez __reduce__ musi zawierać od 2 do 6 elementów")

            # Save the reduce() output and finally memoize the object
            self.save_reduce(obj=obj, *rv)
        wyjąwszy BłądPodstawowy jako exc:
            exc.add_note(f'when serializing {_T(obj)} object')
            podnieś

    definiuj persistent_id(self, obj):
        # This exists so a subclass can override it
        zwróć Nic

    definiuj save_pers(self, pid):
        # Save a persistent id reference
        jeśli self.bin:
            self.save(pid, save_persistent_id=Fałsz)
            self.write(BINPERSID)
        inaczej:
            spróbuj:
                self.write(PERSID + tekst(pid).encode("ascii") + b'\n')
            wyjąwszy BłądKodowaniaUnicode:
                podnieś PicklingError(
                    "identyfikatory persistent w protokole 0 muszą być tekstami ASCII")

    definiuj save_reduce(self, func, args, state=Nic, listitems=Nic,
                    dictitems=Nic, state_setter=Nic, *, obj=Nic):
        # This API is called by some subclasses

        jeśli nie wywoływalny(func):
            podnieś PicklingError(f"pierwszy element krotki zwróconej przez __reduce__ musi być wywoływalny, a nie {_T(func)}")
        jeśli nie jest_instancją(args, krotka):
            podnieś PicklingError(f"drugi element krotki zwróconej przez __reduce__ musi być krotką, a nie {_T(args)}")

        save = self.save
        write = self.write

        func_name = pobierz_atrybut(func, "__name__", "")
        jeśli self.proto >= 2 oraz func_name == "__newobj_ex__":
            cls, args, kwargs = args
            jeśli nie ma_atrybut(cls, "__new__"):
                podnieś PicklingError("pierwszy argument __newobj_ex__() nie ma __new__")
            jeśli obj jest nie Nic oraz cls jest nie obj.__class__:
                podnieś PicklingError(f"pierwszy argument __newobj_ex__() musi być {obj.__class__!r}, a nie {cls!r}")
            jeśli self.proto >= 4:
                spróbuj:
                    save(cls)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} class')
                    podnieś
                spróbuj:
                    save(args)
                    save(kwargs)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} __new__ arguments')
                    podnieś
                write(NEWOBJ_EX)
            inaczej:
                func = partial(cls.__new__, cls, *args, **kwargs)
                spróbuj:
                    save(func)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} reconstructor')
                    podnieś
                save(())
                write(REDUCE)
        albo_jeśli self.proto >= 2 oraz func_name == "__newobj__":
            # A __reduce__ implementation can direct protocol 2 or newer to
            # use the more efficient NEWOBJ opcode, while still
            # allowing protocol 0 and 1 to work normally.  For this to
            # work, the function returned by __reduce__ should be
            # called __newobj__, and its first argument should be a
            # class.  The implementation for __newobj__
            # should be as follows, although pickle has no way to
            # verify this:
            #
            # def __newobj__(cls, *args):
            #     return cls.__new__(cls, *args)
            #
            # Protocols 0 and 1 will pickle a reference to __newobj__,
            # while protocol 2 (and above) will pickle a reference to
            # cls, the remaining args tuple, and the NEWOBJ code,
            # which calls cls.__new__(cls, *args) at unpickling time
            # (see load_newobj below).  If __reduce__ returns a
            # three-tuple, the state from the third tuple item will be
            # pickled regardless of the protocol, calling __setstate__
            # at unpickling time (see load_build below).
            #
            # Note that no standard __newobj__ implementation exists;
            # you have to provide your own.  This is to enforce
            # compatibility with Python 2.2 (pickles written using
            # protocol 0 or 1 in Python 2.3 should be unpicklable by
            # Python 2.2).
            cls = args[0]
            jeśli nie ma_atrybut(cls, "__new__"):
                podnieś PicklingError("pierwszy argument __newobj__() nie ma __new__")
            jeśli obj jest nie Nic oraz cls jest nie obj.__class__:
                podnieś PicklingError(f"pierwszy argument __newobj__() musi być {obj.__class__!r}, a nie {cls!r}")
            args = args[1:]
            spróbuj:
                save(cls)
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {_T(obj)} class')
                podnieś
            spróbuj:
                save(args)
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {_T(obj)} __new__ arguments')
                podnieś
            write(NEWOBJ)
        inaczej:
            spróbuj:
                save(func)
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {_T(obj)} reconstructor')
                podnieś
            spróbuj:
                save(args)
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {_T(obj)} reconstructor arguments')
                podnieś
            write(REDUCE)

        jeśli obj jest nie Nic:
            # If the object is already in the memo, this means it is
            # recursive. In this case, throw away everything we put on the
            # stack, and fetch the object back from the memo.
            jeśli identyfikator(obj) wewnątrz self.memo:
                write(POP + self.get(self.memo[identyfikator(obj)][0]))
            inaczej:
                self.memoize(obj)

        # More new special cases (that work with older protocols as
        # well): when __reduce__ returns a tuple with 4 or 5 items,
        # the 4th and 5th item should be iterators that provide list
        # items and dict items (as (key, value) tuples), or None.

        jeśli listitems jest nie Nic:
            self._batch_appends(listitems, obj)

        jeśli dictitems jest nie Nic:
            self._batch_setitems(dictitems, obj)

        jeśli state jest nie Nic:
            jeśli state_setter jest Nic:
                spróbuj:
                    save(state)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} state')
                    podnieś
                write(BUILD)
            inaczej:
                # If a state_setter is specified, call it instead of load_build
                # to update obj's with its previous state.
                # First, push state_setter and its tuple of expected arguments
                # (obj, state) onto the stack.
                spróbuj:
                    save(state_setter)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} state setter')
                    podnieś
                save(obj)  # simple BINGET opcode as obj is already memoized.
                spróbuj:
                    save(state)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} state')
                    podnieś
                write(TUPLE2)
                # Trigger a state_setter(obj, state) function call.
                write(REDUCE)
                # The purpose of state_setter is to carry-out an
                # inplace modification of obj. We do not care about what the
                # method might return, so its output is eventually removed from
                # the stack.
                write(POP)

    # Methods below this point are dispatched through the dispatch table

    dispatch = {}

    definiuj save_none(self, obj):
        self.write(NONE)
    dispatch[rodzaj(Nic)] = save_none

    definiuj save_bool(self, obj):
        jeśli self.proto >= 2:
            self.write(NEWTRUE jeśli obj inaczej NEWFALSE)
        inaczej:
            self.write(TRUE jeśli obj inaczej FALSE)
    dispatch[logiczna] = save_bool

    definiuj save_long(self, obj):
        jeśli self.bin:
            # If the int is small enough to fit in a signed 4-byte 2's-comp
            # format, we can store it more efficiently than the general
            # case.
            # First one- and two-byte unsigned ints:
            jeśli obj >= 0:
                jeśli obj <= 0xff:
                    self.write(BININT1 + pack("<B", obj))
                    zwróć
                jeśli obj <= 0xffff:
                    self.write(BININT2 + pack("<H", obj))
                    zwróć
            # Next check for 4-byte signed ints:
            jeśli -0x80000000 <= obj <= 0x7fffffff:
                self.write(BININT + pack("<i", obj))
                zwróć
        jeśli self.proto >= 2:
            encoded = encode_long(obj)
            n = długość(encoded)
            jeśli n < 256:
                self.write(LONG1 + pack("<B", n) + encoded)
            inaczej:
                self.write(LONG4 + pack("<i", n) + encoded)
            zwróć
        jeśli -0x80000000 <= obj <= 0x7fffffff:
            self.write(INT + reprezentacja(obj).encode("ascii") + b'\n')
        inaczej:
            self.write(LONG + reprezentacja(obj).encode("ascii") + b'L\n')
    dispatch[liczba_całkowita] = save_long

    definiuj save_float(self, obj):
        jeśli self.bin:
            self.write(BINFLOAT + pack('>d', obj))
        inaczej:
            self.write(FLOAT + reprezentacja(obj).encode("ascii") + b'\n')
    dispatch[liczba_zmiennoprzecinkowa] = save_float

    definiuj _save_bytes_no_memo(self, obj):
        # helper for writing bytes objects for protocol >= 3
        # without memoizing them
        zapewnij self.proto >= 3
        n = długość(obj)
        jeśli n <= 0xff:
            self.write(SHORT_BINBYTES + pack("<B", n) + obj)
        albo_jeśli n > 0xffffffff oraz self.proto >= 4:
            self._write_large_bytes(BINBYTES8 + pack("<Q", n), obj)
        albo_jeśli n >= self.framer._FRAME_SIZE_TARGET:
            self._write_large_bytes(BINBYTES + pack("<I", n), obj)
        inaczej:
            self.write(BINBYTES + pack("<I", n) + obj)

    definiuj save_bytes(self, obj):
        jeśli self.proto < 3:
            jeśli nie obj: # bytes object is empty
                self.save_reduce(bajty, (), obj=obj)
            inaczej:
                self.save_reduce(codecs.encode,
                                 (tekst(obj, 'latin1'), 'latin1'), obj=obj)
            zwróć
        self._save_bytes_no_memo(obj)
        self.memoize(obj)
    dispatch[bajty] = save_bytes

    definiuj _save_bytearray_no_memo(self, obj):
        # helper for writing bytearray objects for protocol >= 5
        # without memoizing them
        zapewnij self.proto >= 5
        n = długość(obj)
        jeśli n >= self.framer._FRAME_SIZE_TARGET:
            self._write_large_bytes(BYTEARRAY8 + pack("<Q", n), obj)
        inaczej:
            self.write(BYTEARRAY8 + pack("<Q", n) + obj)

    definiuj save_bytearray(self, obj):
        jeśli self.proto < 5:
            jeśli nie obj:  # bytearray is empty
                self.save_reduce(tablica_bajtów, (), obj=obj)
            inaczej:
                self.save_reduce(tablica_bajtów, (bajty(obj),), obj=obj)
            zwróć
        self._save_bytearray_no_memo(obj)
        self.memoize(obj)
    dispatch[tablica_bajtów] = save_bytearray

    jeśli _HAVE_PICKLE_BUFFER:
        definiuj save_picklebuffer(self, obj):
            jeśli self.proto < 5:
                podnieś PicklingError("PickleBuffer może być zapisywany jako pickle tylko w protokole >= 5")
            przy obj.raw() jako m:
                jeśli nie m.contiguous:
                    podnieś PicklingError("PickleBuffer nie może być zapisany jako pickle, gdy wskazuje na bufor nieciągły")
                in_band = Prawda
                jeśli self._buffer_callback jest nie Nic:
                    in_band = logiczna(self._buffer_callback(obj))
                jeśli in_band:
                    # Write data in-band
                    # XXX The C implementation avoids a copy here
                    buf = m.tobytes()
                    jeśli m.readonly:
                        self._save_bytes_no_memo(buf)
                    inaczej:
                        self._save_bytearray_no_memo(buf)
                    self.memoize(obj)
                inaczej:
                    # Write data out-of-band
                    self.write(NEXT_BUFFER)
                    jeśli m.readonly:
                        self.write(READONLY_BUFFER)

        dispatch[PickleBuffer] = save_picklebuffer

    definiuj save_str(self, obj):
        jeśli self.bin:
            encoded = obj.encode('utf-8', 'surrogatepass')
            n = długość(encoded)
            jeśli n <= 0xff oraz self.proto >= 4:
                self.write(SHORT_BINUNICODE + pack("<B", n) + encoded)
            albo_jeśli n > 0xffffffff oraz self.proto >= 4:
                self._write_large_bytes(BINUNICODE8 + pack("<Q", n), encoded)
            albo_jeśli n >= self.framer._FRAME_SIZE_TARGET:
                self._write_large_bytes(BINUNICODE + pack("<I", n), encoded)
            inaczej:
                self.write(BINUNICODE + pack("<I", n) + encoded)
        inaczej:
            # Escape what raw-unicode-escape doesn't, but memoize the original.
            tmp = obj.replace("\\", "\\u005c")
            tmp = tmp.replace("\0", "\\u0000")
            tmp = tmp.replace("\n", "\\u000a")
            tmp = tmp.replace("\r", "\\u000d")
            tmp = tmp.replace("\x1a", "\\u001a")  # EOF on DOS
            self.write(UNICODE + tmp.encode('raw-unicode-escape') + b'\n')
        self.memoize(obj)
    dispatch[tekst] = save_str

    definiuj save_tuple(self, obj):
        jeśli nie obj: # tuple is empty
            jeśli self.bin:
                self.write(EMPTY_TUPLE)
            inaczej:
                self.write(MARK + TUPLE)
            zwróć

        n = długość(obj)
        save = self.save
        memo = self.memo
        jeśli n <= 3 oraz self.proto >= 2:
            dla i, element wewnątrz wylicz(obj):
                spróbuj:
                    save(element)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} item {i}')
                    podnieś
            # Subtle.  Same as in the big comment below.
            jeśli identyfikator(obj) wewnątrz memo:
                get = self.get(memo[identyfikator(obj)][0])
                self.write(POP * n + get)
            inaczej:
                self.write(_tuplesize2code[n])
                self.memoize(obj)
            zwróć

        # proto 0 or proto 1 and tuple isn't empty, or proto > 1 and tuple
        # has more than 3 elements.
        write = self.write
        write(MARK)
        dla i, element wewnątrz wylicz(obj):
            spróbuj:
                save(element)
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {_T(obj)} item {i}')
                podnieś

        jeśli identyfikator(obj) wewnątrz memo:
            # Subtle.  d was not in memo when we entered save_tuple(), so
            # the process of saving the tuple's elements must have saved
            # the tuple itself:  the tuple is recursive.  The proper action
            # now is to throw away everything we put on the stack, and
            # simply GET the tuple (it's already constructed).  This check
            # could have been done in the "for element" loop instead, but
            # recursive tuples are a rare thing.
            get = self.get(memo[identyfikator(obj)][0])
            jeśli self.bin:
                write(POP_MARK + get)
            inaczej:   # proto 0 -- POP_MARK not available
                write(POP * (n+1) + get)
            zwróć

        # No recursion.
        write(TUPLE)
        self.memoize(obj)

    dispatch[krotka] = save_tuple

    definiuj save_list(self, obj):
        jeśli self.bin:
            self.write(EMPTY_LIST)
        inaczej:   # proto 0 -- can't use EMPTY_LIST
            self.write(MARK + LIST)

        self.memoize(obj)
        self._batch_appends(obj, obj)

    dispatch[lista] = save_list

    _BATCHSIZE = 1000

    definiuj _batch_appends(self, items, obj):
        # Helper to batch up APPENDS sequences
        save = self.save
        write = self.write

        jeśli nie self.bin:
            dla i, x wewnątrz wylicz(items):
                spróbuj:
                    save(x)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} item {i}')
                    podnieś
                write(APPEND)
            zwróć

        start = 0
        dla batch wewnątrz batched(items, self._BATCHSIZE):
            batch_len = długość(batch)
            jeśli batch_len != 1:
                write(MARK)
                dla i, x wewnątrz wylicz(batch, start):
                    spróbuj:
                        save(x)
                    wyjąwszy BłądPodstawowy jako exc:
                        exc.add_note(f'when serializing {_T(obj)} item {i}')
                        podnieś
                write(APPENDS)
            inaczej:
                spróbuj:
                    save(batch[0])
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} item {start}')
                    podnieś
                write(APPEND)
            start += batch_len

    definiuj save_dict(self, obj):
        jeśli self.bin:
            self.write(EMPTY_DICT)
        inaczej:   # proto 0 -- can't use EMPTY_DICT
            self.write(MARK + DICT)

        self.memoize(obj)
        self._batch_setitems(obj.items(), obj)

    dispatch[słownik] = save_dict

    definiuj _batch_setitems(self, items, obj):
        # Helper to batch up SETITEMS sequences; proto >= 1 only
        save = self.save
        write = self.write

        jeśli nie self.bin:
            dla k, v wewnątrz items:
                save(k)
                spróbuj:
                    save(v)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} item {k!r}')
                    podnieś
                write(SETITEM)
            zwróć

        dla batch wewnątrz batched(items, self._BATCHSIZE):
            jeśli długość(batch) != 1:
                write(MARK)
                dla k, v wewnątrz batch:
                    save(k)
                    spróbuj:
                        save(v)
                    wyjąwszy BłądPodstawowy jako exc:
                        exc.add_note(f'when serializing {_T(obj)} item {k!r}')
                        podnieś
                write(SETITEMS)
            inaczej:
                k, v = batch[0]
                save(k)
                spróbuj:
                    save(v)
                wyjąwszy BłądPodstawowy jako exc:
                    exc.add_note(f'when serializing {_T(obj)} item {k!r}')
                    podnieś
                write(SETITEM)

    definiuj save_set(self, obj):
        save = self.save
        write = self.write

        jeśli self.proto < 4:
            self.save_reduce(zbiór, (lista(obj),), obj=obj)
            zwróć

        write(EMPTY_SET)
        self.memoize(obj)

        dla batch wewnątrz batched(obj, self._BATCHSIZE):
            write(MARK)
            spróbuj:
                dla item wewnątrz batch:
                    save(item)
            wyjąwszy BłądPodstawowy jako exc:
                exc.add_note(f'when serializing {_T(obj)} element')
                podnieś
            write(ADDITEMS)
    dispatch[zbiór] = save_set

    definiuj save_frozenset(self, obj):
        save = self.save
        write = self.write

        jeśli self.proto < 4:
            self.save_reduce(zbiór_stały, (lista(obj),), obj=obj)
            zwróć

        write(MARK)
        spróbuj:
            dla item wewnątrz obj:
                save(item)
        wyjąwszy BłądPodstawowy jako exc:
            exc.add_note(f'when serializing {_T(obj)} element')
            podnieś

        jeśli identyfikator(obj) wewnątrz self.memo:
            # If the object is already in the memo, this means it is
            # recursive. In this case, throw away everything we put on the
            # stack, and fetch the object back from the memo.
            write(POP_MARK + self.get(self.memo[identyfikator(obj)][0]))
            zwróć

        write(FROZENSET)
        self.memoize(obj)
    dispatch[zbiór_stały] = save_frozenset

    definiuj save_global(self, obj, name=Nic):
        write = self.write

        jeśli name jest Nic:
            name = pobierz_atrybut(obj, '__qualname__', Nic)
            jeśli name jest Nic:
                name = obj.__name__

        jeśli '.__' wewnątrz name:
            # Mangle names of private attributes.
            dotted_path = name.split('.')
            dla i, subpath wewnątrz wylicz(dotted_path):
                jeśli i oraz subpath.startswith('__') oraz nie subpath.endswith('__'):
                    prev = prev.lstrip('_')
                    jeśli prev:
                        dotted_path[i] = f"_{prev.lstrip('_')}{subpath}"
                prev = subpath
            name = '.'.join(dotted_path)

        module_name = whichmodule(obj, name)
        jeśli self.proto >= 2:
            code = _extension_registry.get((module_name, name), _NoValue)
            jeśli code jest nie _NoValue:
                jeśli code <= 0xff:
                    data = pack("<B", code)
                    jeśli data == b'\0':
                        # Should never happen in normal circumstances,
                        # since the type and the value of the code are
                        # checked in copyreg.add_extension().
                        podnieś BłądWykonania("kod rozszerzenia 0 jest poza zakresem")
                    write(EXT1 + data)
                albo_jeśli code <= 0xffff:
                    write(EXT2 + pack("<H", code))
                inaczej:
                    write(EXT4 + pack("<i", code))
                zwróć

        jeśli self.proto >= 4:
            self.save(module_name)
            self.save(name)
            write(STACK_GLOBAL)
        albo_jeśli '.' wewnątrz name:
            # In protocol < 4, objects with multi-part __qualname__
            # are represented as
            # getattr(getattr(..., attrname1), attrname2).
            dotted_path = name.split('.')
            name = dotted_path.pop(0)
            save = self.save
            dla attrname wewnątrz dotted_path:
                save(pobierz_atrybut)
                jeśli self.proto < 2:
                    write(MARK)
            self._save_toplevel_by_name(module_name, name)
            dla attrname wewnątrz dotted_path:
                save(attrname)
                jeśli self.proto < 2:
                    write(TUPLE)
                inaczej:
                    write(TUPLE2)
                write(REDUCE)
        inaczej:
            self._save_toplevel_by_name(module_name, name)

        self.memoize(obj)

    definiuj _save_toplevel_by_name(self, module_name, name):
        jeśli self.proto >= 3:
            # Non-ASCII identifiers are supported only with protocols >= 3.
            encoding = "utf-8"
        inaczej:
            jeśli self.fix_imports:
                r_name_mapping = _compat_pickle.REVERSE_NAME_MAPPING
                r_import_mapping = _compat_pickle.REVERSE_IMPORT_MAPPING
                jeśli (module_name, name) wewnątrz r_name_mapping:
                    module_name, name = r_name_mapping[(module_name, name)]
                albo_jeśli module_name wewnątrz r_import_mapping:
                    module_name = r_import_mapping[module_name]
            encoding = "ascii"
        spróbuj:
            self.write(GLOBAL + bajty(module_name, encoding) + b'\n')
        wyjąwszy BłądKodowaniaUnicode:
            podnieś PicklingError(
                f"nie można zserializować identyfikatora modułu {module_name!r} przy użyciu protokołu pickle {self.proto}")
        spróbuj:
            self.write(bajty(name, encoding) + b'\n')
        wyjąwszy BłądKodowaniaUnicode:
            podnieś PicklingError(
                f"nie można zserializować globalnego identyfikatora {name!r} przy użyciu protokołu pickle {self.proto}")

    definiuj save_type(self, obj):
        jeśli obj jest rodzaj(Nic):
            zwróć self.save_reduce(rodzaj, (Nic,), obj=obj)
        albo_jeśli obj jest rodzaj(Niezaimplementowane):
            zwróć self.save_reduce(rodzaj, (Niezaimplementowane,), obj=obj)
        albo_jeśli obj jest rodzaj(...):
            zwróć self.save_reduce(rodzaj, (...,), obj=obj)
        zwróć self.save_global(obj)

    dispatch[FunctionType] = save_global
    dispatch[rodzaj] = save_type


# Unpickling machinery

klasa _Unpickler:

    definiuj __init__(self, file, *, fix_imports=Prawda,
                 encoding="ASCII", errors="strict", buffers=Nic):
        """This takes a binary file for reading a pickle data stream.

        The protocol version of the pickle is detected automatically, so
        no proto argument is needed.

        The argument *file* must have two methods, a read() method that
        takes an integer argument, and a readline() method that requires
        no arguments.  Both methods should return bytes.  Thus *file*
        can be a binary file object opened for reading, an io.BytesIO
        object, or any other custom object that meets this interface.

        The file-like object must have two methods, a read() method
        that takes an integer argument, and a readline() method that
        requires no arguments.  Both methods should return bytes.
        Thus file-like object can be a binary file object opened for
        reading, a BytesIO object, or any other custom object that
        meets this interface.

        If *buffers* is not None, it should be an iterable of buffer-enabled
        objects that is consumed each time the pickle stream references
        an out-of-band buffer view.  Such buffers have been given in order
        to the *buffer_callback* of a Pickler object.

        If *buffers* is None (the default), then the buffers are taken
        from the pickle stream, assuming they are serialized there.
        It is an error for *buffers* to be None if the pickle stream
        was produced with a non-None *buffer_callback*.

        Other optional arguments are *fix_imports*, *encoding* and
        *errors*, which are used to control compatibility support for
        pickle stream generated by Python 2.  If *fix_imports* is True,
        pickle will try to map the old Python 2 names to the new names
        used in Python 3.  The *encoding* and *errors* tell pickle how
        to decode 8-bit string instances pickled by Python 2; these
        default to 'ASCII' and 'strict', respectively. *encoding* can be
        'bytes' to read these 8-bit string instances as bytes objects.
        """
        self._buffers = iterator(buffers) jeśli buffers jest nie Nic inaczej Nic
        self._file_readline = file.readline
        self._file_read = file.read
        self.memo = {}
        self.encoding = encoding
        self.errors = errors
        self.proto = 0
        self.fix_imports = fix_imports

    definiuj load(self):
        """Read a pickled object representation from the open file.

        Return the reconstituted object hierarchy specified in the file.
        """
        # Check whether Unpickler was initialized correctly. This is
        # only needed to mimic the behavior of _pickle.Unpickler.dump().
        jeśli nie ma_atrybut(self, "_file_read"):
            podnieś UnpicklingError("Unpickler.__init__() nie został wywołany przez %s.__init__()" % (self.__class__.__name__,))
        self._unframer = _Unframer(self._file_read, self._file_readline)
        self.read = self._unframer.read
        self.readinto = self._unframer.readinto
        self.readline = self._unframer.readline
        self.metastack = []
        self.stack = []
        self.append = self.stack.append
        self.proto = 0
        read = self.read
        dispatch = self.dispatch
        spróbuj:
            dopóki Prawda:
                key = read(1)
                jeśli nie key:
                    podnieś BłądKońcaPliku
                zapewnij jest_instancją(key, bytes_types)
                dispatch[key[0]](self)
        wyjąwszy _Stop jako stopinst:
            zwróć stopinst.value

    # Return a list of items pushed in the stack after last MARK instruction.
    definiuj pop_mark(self):
        items = self.stack
        self.stack = self.metastack.pop()
        self.append = self.stack.append
        zwróć items

    definiuj persistent_load(self, pid):
        podnieś UnpicklingError("napotkano nieobsługiwany identyfikator persistent")

    dispatch = {}

    definiuj load_proto(self):
        proto = self.read(1)[0]
        jeśli nie 0 <= proto <= HIGHEST_PROTOCOL:
            podnieś BłądWartości("nieobsługiwany protokół pickle: %d" % proto)
        self.proto = proto
    dispatch[PROTO[0]] = load_proto

    definiuj load_frame(self):
        frame_size, = unpack('<Q', self.read(8))
        jeśli frame_size > sys.maxsize:
            podnieś BłądWartości("rozmiar ramki > sys.maxsize: %d" % frame_size)
        self._unframer.load_frame(frame_size)
    dispatch[FRAME[0]] = load_frame

    definiuj load_persid(self):
        spróbuj:
            pid = self.readline()[:-1].decode("ascii")
        wyjąwszy BłądDekodowaniaUnicode:
            podnieś UnpicklingError(
                "identyfikatory persistent w protokole 0 muszą być tekstami ASCII")
        self.append(self.persistent_load(pid))
    dispatch[PERSID[0]] = load_persid

    definiuj load_binpersid(self):
        pid = self.stack.pop()
        self.append(self.persistent_load(pid))
    dispatch[BINPERSID[0]] = load_binpersid

    definiuj load_none(self):
        self.append(Nic)
    dispatch[NONE[0]] = load_none

    definiuj load_false(self):
        self.append(Fałsz)
    dispatch[NEWFALSE[0]] = load_false

    definiuj load_true(self):
        self.append(Prawda)
    dispatch[NEWTRUE[0]] = load_true

    definiuj load_int(self):
        data = self.readline()
        jeśli data == FALSE[1:]:
            val = Fałsz
        albo_jeśli data == TRUE[1:]:
            val = Prawda
        inaczej:
            val = liczba_całkowita(data)
        self.append(val)
    dispatch[INT[0]] = load_int

    definiuj load_binint(self):
        self.append(unpack('<i', self.read(4))[0])
    dispatch[BININT[0]] = load_binint

    definiuj load_binint1(self):
        self.append(self.read(1)[0])
    dispatch[BININT1[0]] = load_binint1

    definiuj load_binint2(self):
        self.append(unpack('<H', self.read(2))[0])
    dispatch[BININT2[0]] = load_binint2

    definiuj load_long(self):
        val = self.readline()[:-1]
        jeśli val oraz val[-1] == b'L'[0]:
            val = val[:-1]
        self.append(liczba_całkowita(val))
    dispatch[LONG[0]] = load_long

    definiuj load_long1(self):
        n = self.read(1)[0]
        data = self.read(n)
        self.append(decode_long(data))
    dispatch[LONG1[0]] = load_long1

    definiuj load_long4(self):
        n, = unpack('<i', self.read(4))
        jeśli n < 0:
            # Corrupt or hostile pickle -- we never write one like this
            podnieś UnpicklingError("pickle LONG ma ujemną liczbę bajtów")
        data = self.read(n)
        self.append(decode_long(data))
    dispatch[LONG4[0]] = load_long4

    definiuj load_float(self):
        self.append(liczba_zmiennoprzecinkowa(self.readline()[:-1]))
    dispatch[FLOAT[0]] = load_float

    definiuj load_binfloat(self):
        self.append(unpack('>d', self.read(8))[0])
    dispatch[BINFLOAT[0]] = load_binfloat

    definiuj _decode_string(self, value):
        # Used to allow strings from Python 2 to be decoded either as
        # bytes or Unicode strings.  This should be used only with the
        # STRING, BINSTRING and SHORT_BINSTRING opcodes.
        jeśli self.encoding == "bytes":
            zwróć value
        inaczej:
            zwróć value.decode(self.encoding, self.errors)

    definiuj load_string(self):
        data = self.readline()[:-1]
        # Strip outermost quotes
        jeśli długość(data) >= 2 oraz data[0] == data[-1] oraz data[0] wewnątrz b'"\'':
            data = data[1:-1]
        inaczej:
            podnieś UnpicklingError("argument opcode STRING musi być w cudzysłowie")
        self.append(self._decode_string(codecs.escape_decode(data)[0]))
    dispatch[STRING[0]] = load_string

    definiuj load_binstring(self):
        # Deprecated BINSTRING uses signed 32-bit length
        len, = unpack('<i', self.read(4))
        jeśli len < 0:
            podnieś UnpicklingError("pickle BINSTRING ma ujemną liczbę bajtów")
        data = self.read(len)
        self.append(self._decode_string(data))
    dispatch[BINSTRING[0]] = load_binstring

    definiuj load_binbytes(self):
        len, = unpack('<I', self.read(4))
        jeśli len > maxsize:
            podnieś UnpicklingError("BINBYTES przekracza systemowy maksymalny rozmiar %d bajtów" % maxsize)
        self.append(self.read(len))
    dispatch[BINBYTES[0]] = load_binbytes

    definiuj load_unicode(self):
        self.append(tekst(self.readline()[:-1], 'raw-unicode-escape'))
    dispatch[UNICODE[0]] = load_unicode

    definiuj load_binunicode(self):
        len, = unpack('<I', self.read(4))
        jeśli len > maxsize:
            podnieś UnpicklingError("BINUNICODE przekracza systemowy maksymalny rozmiar %d bajtów" % maxsize)
        self.append(tekst(self.read(len), 'utf-8', 'surrogatepass'))
    dispatch[BINUNICODE[0]] = load_binunicode

    definiuj load_binunicode8(self):
        len, = unpack('<Q', self.read(8))
        jeśli len > maxsize:
            podnieś UnpicklingError("BINUNICODE8 przekracza systemowy maksymalny rozmiar %d bajtów" % maxsize)
        self.append(tekst(self.read(len), 'utf-8', 'surrogatepass'))
    dispatch[BINUNICODE8[0]] = load_binunicode8

    definiuj load_binbytes8(self):
        len, = unpack('<Q', self.read(8))
        jeśli len > maxsize:
            podnieś UnpicklingError("BINBYTES8 przekracza systemowy maksymalny rozmiar %d bajtów" % maxsize)
        self.append(self.read(len))
    dispatch[BINBYTES8[0]] = load_binbytes8

    definiuj load_bytearray8(self):
        size, = unpack('<Q', self.read(8))
        jeśli size > maxsize:
            podnieś UnpicklingError("BYTEARRAY8 przekracza systemowy maksymalny rozmiar %d bajtów" % maxsize)
        cursize = minimum(size, _MIN_READ_BUF_SIZE)
        b = tablica_bajtów(cursize)
        jeśli self.readinto(b) == cursize:
            dopóki cursize < size oraz długość(b) == cursize:
                delta = minimum(cursize, size - cursize)
                b += self.read(delta)
                cursize += delta
        self.append(b)
    dispatch[BYTEARRAY8[0]] = load_bytearray8

    definiuj load_next_buffer(self):
        jeśli self._buffers jest Nic:
            podnieś UnpicklingError("strumień pickle odnosi się do danych out-of-band, ale nie podano argumentu *buffers*")
        spróbuj:
            buf = następny(self._buffers)
        wyjąwszy ZatrzymanieIteracji:
            podnieś UnpicklingError("za mało buforów out-of-band")
        self.append(buf)
    dispatch[NEXT_BUFFER[0]] = load_next_buffer

    definiuj load_readonly_buffer(self):
        buf = self.stack[-1]
        przy widok_pamięci(buf) jako m:
            jeśli nie m.readonly:
                self.stack[-1] = m.toreadonly()
    dispatch[READONLY_BUFFER[0]] = load_readonly_buffer

    definiuj load_short_binstring(self):
        len = self.read(1)[0]
        data = self.read(len)
        self.append(self._decode_string(data))
    dispatch[SHORT_BINSTRING[0]] = load_short_binstring

    definiuj load_short_binbytes(self):
        len = self.read(1)[0]
        self.append(self.read(len))
    dispatch[SHORT_BINBYTES[0]] = load_short_binbytes

    definiuj load_short_binunicode(self):
        len = self.read(1)[0]
        self.append(tekst(self.read(len), 'utf-8', 'surrogatepass'))
    dispatch[SHORT_BINUNICODE[0]] = load_short_binunicode

    definiuj load_tuple(self):
        items = self.pop_mark()
        self.append(krotka(items))
    dispatch[TUPLE[0]] = load_tuple

    definiuj load_empty_tuple(self):
        self.append(())
    dispatch[EMPTY_TUPLE[0]] = load_empty_tuple

    definiuj load_tuple1(self):
        self.stack[-1] = (self.stack[-1],)
    dispatch[TUPLE1[0]] = load_tuple1

    definiuj load_tuple2(self):
        self.stack[-2:] = [(self.stack[-2], self.stack[-1])]
    dispatch[TUPLE2[0]] = load_tuple2

    definiuj load_tuple3(self):
        self.stack[-3:] = [(self.stack[-3], self.stack[-2], self.stack[-1])]
    dispatch[TUPLE3[0]] = load_tuple3

    definiuj load_empty_list(self):
        self.append([])
    dispatch[EMPTY_LIST[0]] = load_empty_list

    definiuj load_empty_dictionary(self):
        self.append({})
    dispatch[EMPTY_DICT[0]] = load_empty_dictionary

    definiuj load_empty_set(self):
        self.append(zbiór())
    dispatch[EMPTY_SET[0]] = load_empty_set

    definiuj load_frozenset(self):
        items = self.pop_mark()
        self.append(zbiór_stały(items))
    dispatch[FROZENSET[0]] = load_frozenset

    definiuj load_list(self):
        items = self.pop_mark()
        self.append(items)
    dispatch[LIST[0]] = load_list

    definiuj load_dict(self):
        items = self.pop_mark()
        d = {items[i]: items[i+1]
             dla i wewnątrz zakres(0, długość(items), 2)}
        self.append(d)
    dispatch[DICT[0]] = load_dict

    # INST and OBJ differ only in how they get a class object.  It's not
    # only sensible to do the rest in a common routine, the two routines
    # previously diverged and grew different bugs.
    # klass is the class to instantiate, and k points to the topmost mark
    # object, following which are the arguments for klass.__init__.
    definiuj _instantiate(self, klass, args):
        jeśli (args albo nie jest_instancją(klass, rodzaj) albo
            ma_atrybut(klass, "__getinitargs__")):
            spróbuj:
                value = klass(*args)
            wyjąwszy BłądTypu jako err:
                podnieś BłądTypu("w konstruktorze dla %s: %s" %
                                (klass.__name__, tekst(err)), err.__traceback__)
        inaczej:
            value = klass.__new__(klass)
        self.append(value)

    definiuj load_inst(self):
        module = self.readline()[:-1].decode("ascii")
        name = self.readline()[:-1].decode("ascii")
        klass = self.find_class(module, name)
        self._instantiate(klass, self.pop_mark())
    dispatch[INST[0]] = load_inst

    definiuj load_obj(self):
        # Stack is ... markobject classobject arg1 arg2 ...
        args = self.pop_mark()
        cls = args.pop(0)
        self._instantiate(cls, args)
    dispatch[OBJ[0]] = load_obj

    definiuj load_newobj(self):
        args = self.stack.pop()
        cls = self.stack.pop()
        obj = cls.__new__(cls, *args)
        self.append(obj)
    dispatch[NEWOBJ[0]] = load_newobj

    definiuj load_newobj_ex(self):
        kwargs = self.stack.pop()
        args = self.stack.pop()
        cls = self.stack.pop()
        obj = cls.__new__(cls, *args, **kwargs)
        self.append(obj)
    dispatch[NEWOBJ_EX[0]] = load_newobj_ex

    definiuj load_global(self):
        module = self.readline()[:-1].decode("utf-8")
        name = self.readline()[:-1].decode("utf-8")
        klass = self.find_class(module, name)
        self.append(klass)
    dispatch[GLOBAL[0]] = load_global

    definiuj load_stack_global(self):
        name = self.stack.pop()
        module = self.stack.pop()
        jeśli rodzaj(name) jest nie tekst albo rodzaj(module) jest nie tekst:
            podnieś UnpicklingError("STACK_GLOBAL wymaga tekstu")
        self.append(self.find_class(module, name))
    dispatch[STACK_GLOBAL[0]] = load_stack_global

    definiuj load_ext1(self):
        code = self.read(1)[0]
        self.get_extension(code)
    dispatch[EXT1[0]] = load_ext1

    definiuj load_ext2(self):
        code, = unpack('<H', self.read(2))
        self.get_extension(code)
    dispatch[EXT2[0]] = load_ext2

    definiuj load_ext4(self):
        code, = unpack('<i', self.read(4))
        self.get_extension(code)
    dispatch[EXT4[0]] = load_ext4

    definiuj get_extension(self, code):
        obj = _extension_cache.get(code, _NoValue)
        jeśli obj jest nie _NoValue:
            self.append(obj)
            zwróć
        key = _inverted_registry.get(code)
        jeśli nie key:
            jeśli code <= 0: # note that 0 is forbidden
                # Corrupt or hostile pickle.
                podnieś UnpicklingError("EXT określa kod <= 0")
            podnieś BłądWartości("niezarejestrowany kod rozszerzenia %d" % code)
        obj = self.find_class(*key)
        _extension_cache[code] = obj
        self.append(obj)

    definiuj find_class(self, module, name):
        # Subclasses may override this.
        sys.audit('pickle.find_class', module, name)
        jeśli self.proto < 3 oraz self.fix_imports:
            jeśli (module, name) wewnątrz _compat_pickle.NAME_MAPPING:
                module, name = _compat_pickle.NAME_MAPPING[(module, name)]
            albo_jeśli module wewnątrz _compat_pickle.IMPORT_MAPPING:
                module = _compat_pickle.IMPORT_MAPPING[module]
        __import__(module, level=0)
        jeśli self.proto >= 4 oraz '.' wewnątrz name:
            dotted_path = name.split('.')
            spróbuj:
                zwróć _getattribute(sys.modules[module], dotted_path)
            wyjąwszy BłądAtrybutu:
                podnieś BłądAtrybutu(
                    f"Nie można rozpoznać ścieżki {name!r} w module {module!r}")
        inaczej:
            zwróć pobierz_atrybut(sys.modules[module], name)

    definiuj load_reduce(self):
        stack = self.stack
        args = stack.pop()
        func = stack[-1]
        stack[-1] = func(*args)
    dispatch[REDUCE[0]] = load_reduce

    definiuj load_pop(self):
        jeśli self.stack:
            usuń self.stack[-1]
        inaczej:
            self.pop_mark()
    dispatch[POP[0]] = load_pop

    definiuj load_pop_mark(self):
        self.pop_mark()
    dispatch[POP_MARK[0]] = load_pop_mark

    definiuj load_dup(self):
        self.append(self.stack[-1])
    dispatch[DUP[0]] = load_dup

    definiuj load_get(self):
        i = liczba_całkowita(self.readline()[:-1])
        spróbuj:
            self.append(self.memo[i])
        wyjąwszy BłądKlucza:
            msg = f'Memo value not found at index {i}'
            podnieś UnpicklingError(msg) od Nic
    dispatch[GET[0]] = load_get

    definiuj load_binget(self):
        i = self.read(1)[0]
        spróbuj:
            self.append(self.memo[i])
        wyjąwszy BłądKlucza:
            msg = f'Memo value not found at index {i}'
            podnieś UnpicklingError(msg) od Nic
    dispatch[BINGET[0]] = load_binget

    definiuj load_long_binget(self):
        i, = unpack('<I', self.read(4))
        spróbuj:
            self.append(self.memo[i])
        wyjąwszy BłądKlucza:
            msg = f'Memo value not found at index {i}'
            podnieś UnpicklingError(msg) od Nic
    dispatch[LONG_BINGET[0]] = load_long_binget

    definiuj load_put(self):
        i = liczba_całkowita(self.readline()[:-1])
        jeśli i < 0:
            podnieś BłądWartości("ujemny argument PUT")
        self.memo[i] = self.stack[-1]
    dispatch[PUT[0]] = load_put

    definiuj load_binput(self):
        i = self.read(1)[0]
        jeśli i < 0:
            podnieś BłądWartości("ujemny argument BINPUT")
        self.memo[i] = self.stack[-1]
    dispatch[BINPUT[0]] = load_binput

    definiuj load_long_binput(self):
        i, = unpack('<I', self.read(4))
        jeśli i > maxsize:
            podnieś BłądWartości("ujemny argument LONG_BINPUT")
        self.memo[i] = self.stack[-1]
    dispatch[LONG_BINPUT[0]] = load_long_binput

    definiuj load_memoize(self):
        memo = self.memo
        memo[długość(memo)] = self.stack[-1]
    dispatch[MEMOIZE[0]] = load_memoize

    definiuj load_append(self):
        stack = self.stack
        value = stack.pop()
        list = stack[-1]
        list.append(value)
    dispatch[APPEND[0]] = load_append

    definiuj load_appends(self):
        items = self.pop_mark()
        list_obj = self.stack[-1]
        spróbuj:
            extend = list_obj.extend
        wyjąwszy BłądAtrybutu:
            pomiń
        inaczej:
            extend(items)
            zwróć
        # Even if the PEP 307 requires extend() and append() methods,
        # fall back on append() if the object has no extend() method
        # for backward compatibility.
        append = list_obj.append
        dla item wewnątrz items:
            append(item)
    dispatch[APPENDS[0]] = load_appends

    definiuj load_setitem(self):
        stack = self.stack
        value = stack.pop()
        key = stack.pop()
        dict = stack[-1]
        dict[key] = value
    dispatch[SETITEM[0]] = load_setitem

    definiuj load_setitems(self):
        items = self.pop_mark()
        dict = self.stack[-1]
        dla i wewnątrz zakres(0, długość(items), 2):
            dict[items[i]] = items[i + 1]
    dispatch[SETITEMS[0]] = load_setitems

    definiuj load_additems(self):
        items = self.pop_mark()
        set_obj = self.stack[-1]
        jeśli jest_instancją(set_obj, zbiór):
            set_obj.update(items)
        inaczej:
            add = set_obj.add
            dla item wewnątrz items:
                add(item)
    dispatch[ADDITEMS[0]] = load_additems

    definiuj load_build(self):
        stack = self.stack
        state = stack.pop()
        inst = stack[-1]
        setstate = pobierz_atrybut(inst, "__setstate__", _NoValue)
        jeśli setstate jest nie _NoValue:
            setstate(state)
            zwróć
        slotstate = Nic
        jeśli jest_instancją(state, krotka) oraz długość(state) == 2:
            state, slotstate = state
        jeśli state:
            inst_dict = inst.__dict__
            intern = sys.intern
            dla k, v wewnątrz state.items():
                jeśli rodzaj(k) jest tekst:
                    inst_dict[intern(k)] = v
                inaczej:
                    inst_dict[k] = v
        jeśli slotstate:
            dla k, v wewnątrz slotstate.items():
                ustaw_atrybut(inst, k, v)
    dispatch[BUILD[0]] = load_build

    definiuj load_mark(self):
        self.metastack.append(self.stack)
        self.stack = []
        self.append = self.stack.append
    dispatch[MARK[0]] = load_mark

    definiuj load_stop(self):
        value = self.stack.pop()
        podnieś _Stop(value)
    dispatch[STOP[0]] = load_stop


# Shorthands

definiuj _dump(obj, file, protocol=Nic, *, fix_imports=Prawda, buffer_callback=Nic):
    _Pickler(file, protocol, fix_imports=fix_imports,
             buffer_callback=buffer_callback).dump(obj)

definiuj _dumps(obj, protocol=Nic, *, fix_imports=Prawda, buffer_callback=Nic):
    f = io.BytesIO()
    _Pickler(f, protocol, fix_imports=fix_imports,
             buffer_callback=buffer_callback).dump(obj)
    res = f.getvalue()
    zapewnij jest_instancją(res, bytes_types)
    zwróć res

definiuj _load(file, *, fix_imports=Prawda, encoding="ASCII", errors="strict",
          buffers=Nic):
    zwróć _Unpickler(file, fix_imports=fix_imports, buffers=buffers,
                     encoding=encoding, errors=errors).load()

definiuj _loads(s, /, *, fix_imports=Prawda, encoding="ASCII", errors="strict",
           buffers=Nic):
    jeśli jest_instancją(s, tekst):
        podnieś BłądTypu("nie można wczytać pickle z łańcucha unicode")
    file = io.BytesIO(s)
    zwróć _Unpickler(file, fix_imports=fix_imports, buffers=buffers,
                      encoding=encoding, errors=errors).load()

# Use the faster _pickle if possible
spróbuj:
    od _pickle importuj (
        PickleError,
        PicklingError,
        UnpicklingError,
        Pickler,
        Unpickler,
        dump,
        dumps,
        load,
        loads
    )
wyjąwszy BłądImportu:
    Pickler, Unpickler = _Pickler, _Unpickler
    dump, dumps, load, loads = _dump, _dumps, _load, _loads


definiuj _main(args=Nic):
    importuj argparse
    importuj pprint
    parser = argparse.ArgumentParser(
        description='display contents of the pickle files',
    )
    parser.add_argument(
        'pickle_file',
        nargs='+', help='the pickle file')
    args = parser.parse_args(args)
    dla fn wewnątrz args.pickle_file:
        jeśli fn == '-':
            obj = load(sys.stdin.buffer)
        inaczej:
            przy otwórz(fn, 'rb') jako f:
                obj = load(f)
        pprint.pprint(obj)


jeśli __name__ == "__main__":
    _main()
