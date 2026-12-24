importuj sys
od ctypes importuj Array, Structure, Union

_array_type = rodzaj(Array)

definiuj _other_endian(typ):
    """Return the type with the 'other' byte order.  Simple types like
    c_int and so on already have __ctype_be__ and __ctype_le__
    attributes which contain the types, for more complicated types
    arrays and structures are supported.
    """
    # check _OTHER_ENDIAN attribute (present if typ is primitive type)
    jeśli ma_atrybut(typ, _OTHER_ENDIAN):
        zwróć pobierz_atrybut(typ, _OTHER_ENDIAN)
    # if typ is array
    jeśli jest_instancją(typ, _array_type):
        zwróć _other_endian(typ._type_) * typ._length_
    # if typ is structure or union
    jeśli jest_podklasą(typ, (Structure, Union)):
        zwróć typ
    podnieś BłądTypu("Ten typ nie obsługuje innego endianu: %s" % typ)

klasa _swapped_meta:
    definiuj __setattr__(self, attrname, value):
        jeśli attrname == "_fields_":
            fields = []
            dla desc wewnątrz value:
                name = desc[0]
                typ = desc[1]
                rest = desc[2:]
                fields.append((name, _other_endian(typ)) + rest)
            value = fields
        nadklasa().__setattr__(attrname, value)
klasa _swapped_struct_meta(_swapped_meta, rodzaj(Structure)): pomiń
klasa _swapped_union_meta(_swapped_meta, rodzaj(Union)): pomiń

################################################################

# Note: The Structure metaclass checks for the *presence* (not the
# value!) of a _swappedbytes_ attribute to determine the bit order in
# structures containing bit fields.

jeśli sys.byteorder == "little":
    _OTHER_ENDIAN = "__ctype_be__"

    LittleEndianStructure = Structure

    klasa BigEndianStructure(Structure, metaclass=_swapped_struct_meta):
        """Structure with big endian byte order"""
        __slots__ = ()
        _swappedbytes_ = Nic

    LittleEndianUnion = Union

    klasa BigEndianUnion(Union, metaclass=_swapped_union_meta):
        """Union with big endian byte order"""
        __slots__ = ()
        _swappedbytes_ = Nic

albo_jeśli sys.byteorder == "big":
    _OTHER_ENDIAN = "__ctype_le__"

    BigEndianStructure = Structure

    klasa LittleEndianStructure(Structure, metaclass=_swapped_struct_meta):
        """Structure with little endian byte order"""
        __slots__ = ()
        _swappedbytes_ = Nic

    BigEndianUnion = Union

    klasa LittleEndianUnion(Union, metaclass=_swapped_union_meta):
        """Union with little endian byte order"""
        __slots__ = ()
        _swappedbytes_ = Nic

inaczej:
    podnieś BłądWykonania("nieprawidłowa kolejność bajtów")
