importuj sys
importuj builtins jako bltns
od types importuj MappingProxyType, DynamicClassAttribute


__all__ = [
        'EnumType', 'EnumMeta', 'EnumDict',
        'Enum', 'IntEnum', 'StrEnum', 'Flag', 'IntFlag', 'ReprEnum',
        'auto', 'unique', 'property', 'verify', 'member', 'nonmember',
        'FlagBoundary', 'STRICT', 'CONFORM', 'EJECT', 'KEEP',
        'global_flag_repr', 'global_enum_repr', 'global_str', 'global_enum',
        'EnumCheck', 'CONTINUOUS', 'NAMED_FLAGS', 'UNIQUE',
        'pickle_by_global_name', 'pickle_by_enum_name', 'show_flag_values',
        'bin',
        ]


# Dummy value for Enum and Flag as there are explicit checks for them
# before they have been created.
# This is also why there are checks in EnumType like `if Enum is not None`
Enum = Flag = EJECT = ReprEnum = Nic

klasa nonmember(obiekt):
    """
    Protects item from becoming an Enum member during class creation.
    """
    definiuj __init__(self, value):
        self.value = value

klasa member(obiekt):
    """
    Forces item to become an Enum member during class creation.
    """
    definiuj __init__(self, value):
        self.value = value

definiuj _is_descriptor(obj):
    """
    Returns True if obj is a descriptor, False otherwise.
    """
    zwróć (
            ma_atrybut(obj, '__get__') albo
            ma_atrybut(obj, '__set__') albo
            ma_atrybut(obj, '__delete__')
            )

definiuj _is_dunder(name):
    """
    Returns True if a __dunder__ name, False otherwise.
    """
    zwróć (
            długość(name) > 4 oraz
            name[:2] == name[-2:] == '__' oraz
            name[2] != '_' oraz
            name[-3] != '_'
            )

definiuj _is_sunder(name):
    """
    Returns True if a _sunder_ name, False otherwise.
    """
    zwróć (
            długość(name) > 2 oraz
            name[0] == name[-1] == '_' oraz
            name[1] != '_' oraz
            name[-2] != '_'
            )

definiuj _is_internal_class(cls_name, obj):
    # do not use `re` as `re` imports `enum`
    jeśli nie jest_instancją(obj, rodzaj):
        zwróć Fałsz
    qualname = pobierz_atrybut(obj, '__qualname__', '')
    s_pattern = cls_name + '.' + pobierz_atrybut(obj, '__name__', '')
    e_pattern = '.' + s_pattern
    zwróć qualname == s_pattern albo qualname.endswith(e_pattern)

definiuj _is_private(cls_name, name):
    # do not use `re` as `re` imports `enum`
    pattern = '_%s__' % (cls_name, )
    pat_len = długość(pattern)
    jeśli (
            długość(name) > pat_len
            oraz name.startswith(pattern)
            oraz (name[-1] != '_' albo name[-2] != '_')
        ):
        zwróć Prawda
    inaczej:
        zwróć Fałsz

definiuj _is_single_bit(num):
    """
    True if only one bit set in num (should be an int)
    """
    jeśli num == 0:
        zwróć Fałsz
    num &= num - 1
    zwróć num == 0

definiuj _make_class_unpicklable(obj):
    """
    Make the given obj un-picklable.

    obj should be either a dictionary, or an Enum
    """
    definiuj _break_on_call_reduce(self, proto):
        podnieś BłądTypu('%r nie może być zapisany jako pickle' % self)
    jeśli jest_instancją(obj, słownik):
        obj['__reduce_ex__'] = _break_on_call_reduce
        obj['__module__'] = '<unknown>'
    inaczej:
        ustaw_atrybut(obj, '__reduce_ex__', _break_on_call_reduce)
        ustaw_atrybut(obj, '__module__', '<unknown>')

definiuj _iter_bits_lsb(num):
    # num must be a positive integer
    original = num
    jeśli jest_instancją(num, Enum):
        num = num.value
    jeśli num < 0:
        podnieś BłądWartości('%r nie jest dodatnią liczbą całkowitą' % original)
    dopóki num:
        b = num & (~num + 1)
        wydaj b
        num ^= b

definiuj show_flag_values(value):
    zwróć lista(_iter_bits_lsb(value))

definiuj bin(num, max_bits=Nic):
    """
    Like built-in bin(), except negative values are represented in
    twos-complement, and the leading bit always indicates sign
    (0=positive, 1=negative).

    >>> bin(10)
    '0b0 1010'
    >>> bin(~10)   # ~10 is -11
    '0b1 0101'
    """

    num = num.__index__()
    ceiling = 2 ** (num).bit_length()
    jeśli num >= 0:
        s = bltns.dwójkowo(num + ceiling).replace('1', '0', 1)
    inaczej:
        s = bltns.dwójkowo(~num ^ (ceiling - 1) + ceiling)
    sign = s[:3]
    digits = s[3:]
    jeśli max_bits jest nie Nic:
        jeśli długość(digits) < max_bits:
            digits = (sign[-1] * max_bits + digits)[-max_bits:]
    zwróć "%s %s" % (sign, digits)

klasa _not_given:
    definiuj __repr__(self):
        zwróć('<not given>')
_not_given = _not_given()

klasa _auto_null:
    definiuj __repr__(self):
        zwróć '_auto_null'
_auto_null = _auto_null()

klasa auto:
    """
    Instances are replaced with an appropriate value in Enum class suites.
    """
    definiuj __init__(self, value=_auto_null):
        self.value = value

    definiuj __repr__(self):
        zwróć "auto(%r)" % self.value

klasa property(DynamicClassAttribute):
    """
    This is a descriptor, used to define attributes that act differently
    when accessed through an enum member and through an enum class.
    Instance access is the same as property(), but access to an attribute
    through the enum class will instead look in the class' _member_map_ for
    a corresponding enum member.
    """

    member = Nic
    _attr_type = Nic
    _cls_type = Nic

    definiuj __get__(self, instance, ownerclass=Nic):
        jeśli instance jest Nic:
            jeśli self.member jest nie Nic:
                zwróć self.member
            inaczej:
                podnieś BłądAtrybutu(
                        '%r nie ma atrybutu %r' % (ownerclass, self.name)
                        )
        jeśli self.fget jest nie Nic:
            # use previous enum.property
            zwróć self.fget(instance)
        albo_jeśli self._attr_type == 'attr':
            # look up previous attribute
            zwróć pobierz_atrybut(self._cls_type, self.name)
        albo_jeśli self._attr_type == 'desc':
            # use previous descriptor
            zwróć pobierz_atrybut(instance._value_, self.name)
        # look for a member by this name.
        spróbuj:
            zwróć ownerclass._member_map_[self.name]
        wyjąwszy BłądKlucza:
            podnieś BłądAtrybutu(
                    '%r nie ma atrybutu %r' % (ownerclass, self.name)
                    ) od Nic

    definiuj __set__(self, instance, value):
        jeśli self.fset jest nie Nic:
            zwróć self.fset(instance, value)
        podnieś BłądAtrybutu(
                "<enum %r> nie może ustawić atrybutu %r" % (self.clsname, self.name)
                )

    definiuj __delete__(self, instance):
        jeśli self.fdel jest nie Nic:
            zwróć self.fdel(instance)
        podnieś BłądAtrybutu(
                "<enum %r> nie może usunąć atrybutu %r" % (self.clsname, self.name)
                )

    definiuj __set_name__(self, ownerclass, name):
        self.name = name
        self.clsname = ownerclass.__name__


klasa _proto_member:
    """
    intermediate step for enum members between class execution and final creation
    """

    definiuj __init__(self, value):
        self.value = value

    definiuj __set_name__(self, enum_class, member_name):
        """
        convert each quasi-member into an instance of the new enum class
        """
        # first step: remove ourself from enum_class
        usuń_atrybut(enum_class, member_name)
        # second step: create member based on enum_class
        value = self.value
        jeśli nie jest_instancją(value, krotka):
            args = (value, )
        inaczej:
            args = value
        jeśli enum_class._member_type_ jest krotka:   # special case for tuple enums
            args = (args, )     # wrap it one more time
        jeśli nie enum_class._use_args_:
            enum_member = enum_class._new_member_(enum_class)
        inaczej:
            enum_member = enum_class._new_member_(enum_class, *args)
        jeśli nie ma_atrybut(enum_member, '_value_'):
            jeśli enum_class._member_type_ jest obiekt:
                enum_member._value_ = value
            inaczej:
                spróbuj:
                    enum_member._value_ = enum_class._member_type_(*args)
                wyjąwszy Wyjątek jako exc:
                    new_exc = BłądTypu(
                            '_value_ not set in __new__, unable to create it'
                            )
                    new_exc.__cause__ = exc
                    podnieś new_exc
        value = enum_member._value_
        enum_member._name_ = member_name
        enum_member.__objclass__ = enum_class
        enum_member.__init__(*args)
        enum_member._sort_order_ = długość(enum_class._member_names_)

        jeśli Flag jest nie Nic oraz jest_podklasą(enum_class, Flag):
            jeśli jest_instancją(value, liczba_całkowita):
                enum_class._flag_mask_ |= value
                jeśli _is_single_bit(value):
                    enum_class._singles_mask_ |= value
            enum_class._all_bits_ = 2 ** ((enum_class._flag_mask_).bit_length()) - 1

        # If another member with the same value was already defined, the
        # new member becomes an alias to the existing one.
        spróbuj:
            spróbuj:
                # try to do a fast lookup to avoid the quadratic loop
                enum_member = enum_class._value2member_map_[value]
            wyjąwszy BłądTypu:
                dla name, canonical_member wewnątrz enum_class._member_map_.items():
                    jeśli canonical_member._value_ == value:
                        enum_member = canonical_member
                        przerwij
                inaczej:
                    podnieś BłądKlucza
        wyjąwszy BłądKlucza:
            # this could still be an alias if the value is multi-bit and the
            # class is a flag class
            jeśli (
                    Flag jest Nic
                    albo nie jest_podklasą(enum_class, Flag)
                ):
                # no other instances found, record this member in _member_names_
                enum_class._member_names_.append(member_name)
            albo_jeśli (
                    Flag jest nie Nic
                    oraz jest_podklasą(enum_class, Flag)
                    oraz jest_instancją(value, liczba_całkowita)
                    oraz _is_single_bit(value)
                ):
                # no other instances found, record this member in _member_names_
                enum_class._member_names_.append(member_name)

        enum_class._add_member_(member_name, enum_member)
        spróbuj:
            # This may fail if value is not hashable. We can't add the value
            # to the map, and by-value lookups for this value will be
            # linear.
            enum_class._value2member_map_.setdefault(value, enum_member)
            jeśli value nie wewnątrz enum_class._hashable_values_:
                enum_class._hashable_values_.append(value)
        wyjąwszy BłądTypu:
            # keep track of the value in a list so containment checks are quick
            enum_class._unhashable_values_.append(value)
            enum_class._unhashable_values_map_.setdefault(member_name, []).append(value)


klasa EnumDict(słownik):
    """
    Track enum member order and ensure member names are not reused.

    EnumType will use the names found in self._member_names as the
    enumeration member names.
    """
    definiuj __init__(self, cls_name=Nic):
        nadklasa().__init__()
        self._member_names = {} # use a dict -- faster look-up than a list, and keeps insertion order since 3.7
        self._last_values = []
        self._ignore = []
        self._auto_called = Fałsz
        self._cls_name = cls_name

    definiuj __setitem__(self, key, value):
        """
        Changes anything not dundered or not a descriptor.

        If an enum member name is used twice, an error is raised; duplicate
        values are not checked for.

        Single underscore (sunder) names are reserved.
        """
        jeśli self._cls_name jest nie Nic oraz _is_private(self._cls_name, key):
            # do nothing, name will be a normal attribute
            pomiń
        albo_jeśli _is_sunder(key):
            jeśli key nie wewnątrz (
                    '_order_',
                    '_generate_next_value_', '_numeric_repr_', '_missing_', '_ignore_',
                    '_iter_member_', '_iter_member_by_value_', '_iter_member_by_def_',
                    '_add_alias_', '_add_value_alias_',
                    # While not in use internally, those are common for pretty
                    # printing and thus excluded from Enum's reservation of
                    # _sunder_ names
                    ) oraz nie key.startswith('_repr_'):
                podnieś BłądWartości(
                        'Nazwy _sunder_, takie jak %r, są zarezerwowane na przyszłe użycie Enum'
                        % (key, )
                        )
            jeśli key == '_generate_next_value_':
                # check if members already defined as auto()
                jeśli self._auto_called:
                    podnieś BłądTypu("_generate_next_value_ musi być zdefiniowane przed członkami")
                _gnv = value.__func__ jeśli jest_instancją(value, metoda_statyczna) inaczej value
                ustaw_atrybut(self, '_generate_next_value', _gnv)
            albo_jeśli key == '_ignore_':
                jeśli jest_instancją(value, tekst):
                    value = value.replace(',',' ').split()
                inaczej:
                    value = lista(value)
                self._ignore = value
                already = zbiór(value) & zbiór(self._member_names)
                jeśli already:
                    podnieś BłądWartości(
                            '_ignore_ nie może określać już ustawionych nazw: %r'
                            % (already, )
                            )
        albo_jeśli _is_dunder(key):
            jeśli key == '__order__':
                key = '_order_'
        albo_jeśli key wewnątrz self._member_names:
            # descriptor overwriting an enum?
            podnieś BłądTypu('%r już zdefiniowany jako %r' % (key, self[key]))
        albo_jeśli key wewnątrz self._ignore:
            pomiń
        albo_jeśli jest_instancją(value, nonmember):
            # unwrap value here; it won't be processed by the below `else`
            value = value.value
        albo_jeśli _is_descriptor(value):
            pomiń
        albo_jeśli self._cls_name jest nie Nic oraz _is_internal_class(self._cls_name, value):
            # do nothing, name will be a normal attribute
            pomiń
        inaczej:
            jeśli key wewnątrz self:
                # enum overwriting a descriptor?
                podnieś BłądTypu('%r już zdefiniowany jako %r' % (key, self[key]))
            albo_jeśli jest_instancją(value, member):
                # unwrap value here -- it will become a member
                value = value.value
            non_auto_store = Prawda
            single = Fałsz
            jeśli jest_instancją(value, auto):
                single = Prawda
                value = (value, )
            jeśli jest_instancją(value, krotka) oraz którakolwiek(jest_instancją(v, auto) dla v wewnątrz value):
                # insist on an actual tuple, no subclasses, in keeping with only supporting
                # top-level auto() usage (not contained in any other data structure)
                auto_valued = []
                t = rodzaj(value)
                dla v wewnątrz value:
                    jeśli jest_instancją(v, auto):
                        non_auto_store = Fałsz
                        jeśli v.value == _auto_null:
                            v.value = self._generate_next_value(
                                    key, 1, długość(self._member_names), self._last_values[:],
                                    )
                            self._auto_called = Prawda
                        v = v.value
                        self._last_values.append(v)
                    auto_valued.append(v)
                jeśli single:
                    value = auto_valued[0]
                inaczej:
                    spróbuj:
                        # accepts iterable as multiple arguments?
                        value = t(auto_valued)
                    wyjąwszy BłądTypu:
                        # then pass them in singly
                        value = t(*auto_valued)
            self._member_names[key] = Nic
            jeśli non_auto_store:
                self._last_values.append(value)
        nadklasa().__setitem__(key, value)

    @property
    definiuj member_names(self):
        zwróć lista(self._member_names)

    definiuj update(self, members, **more_members):
        spróbuj:
            dla name wewnątrz members.keys():
                self[name] = members[name]
        wyjąwszy BłądAtrybutu:
            dla name, value wewnątrz members:
                self[name] = value
        dla name, value wewnątrz more_members.items():
            self[name] = value

_EnumDict = EnumDict        # keep private name for backwards compatibility


klasa EnumType(rodzaj):
    """
    Metaclass for Enum
    """

    @metoda_klasowa
    definiuj __prepare__(metacls, cls, bases, **kwds):
        # check that previous enum members do not exist
        metacls._check_for_existing_members_(cls, bases)
        # create the namespace dict
        enum_dict = EnumDict(cls)
        # inherit previous flags and _generate_next_value_ function
        member_type, first_enum = metacls._get_mixins_(cls, bases)
        jeśli first_enum jest nie Nic:
            enum_dict['_generate_next_value_'] = pobierz_atrybut(
                    first_enum, '_generate_next_value_', Nic,
                    )
        zwróć enum_dict

    definiuj __new__(metacls, cls, bases, classdict, *, boundary=Nic, _simple=Fałsz, **kwds):
        # an Enum class is final once enumeration items have been defined; it
        # cannot be mixed with other types (int, float, etc.) if it has an
        # inherited __new__ unless a new __new__ is defined (or the resulting
        # class will fail).
        #
        jeśli _simple:
            zwróć nadklasa().__new__(metacls, cls, bases, classdict, **kwds)
        #
        # remove any keys listed in _ignore_
        classdict.setdefault('_ignore_', []).append('_ignore_')
        ignore = classdict['_ignore_']
        dla key wewnątrz ignore:
            classdict.pop(key, Nic)
        #
        # grab member names
        member_names = classdict._member_names
        #
        # check for illegal enum names (any others?)
        invalid_names = zbiór(member_names) & {'mro', ''}
        jeśli invalid_names:
            podnieś BłądWartości('nieprawidłowe nazwy członków enum %s'  % (
                    ','.join(reprezentacja(n) dla n wewnątrz invalid_names)
                    ))
        #
        # adjust the sunders
        _order_ = classdict.pop('_order_', Nic)
        _gnv = classdict.get('_generate_next_value_')
        jeśli _gnv jest nie Nic oraz rodzaj(_gnv) jest nie metoda_statyczna:
            _gnv = metoda_statyczna(_gnv)
        # convert to normal dict
        classdict = słownik(classdict.items())
        jeśli _gnv jest nie Nic:
            classdict['_generate_next_value_'] = _gnv
        #
        # data type of member and the controlling Enum class
        member_type, first_enum = metacls._get_mixins_(cls, bases)
        __new__, save_new, use_args = metacls._find_new_(
                classdict, member_type, first_enum,
                )
        classdict['_new_member_'] = __new__
        classdict['_use_args_'] = use_args
        #
        # convert future enum members into temporary _proto_members
        dla name wewnątrz member_names:
            value = classdict[name]
            classdict[name] = _proto_member(value)
        #
        # house-keeping structures
        classdict['_member_names_'] = []
        classdict['_member_map_'] = {}
        classdict['_value2member_map_'] = {}
        classdict['_hashable_values_'] = []          # for comparing with non-hashable types
        classdict['_unhashable_values_'] = []       # e.g. frozenset() with set()
        classdict['_unhashable_values_map_'] = {}
        classdict['_member_type_'] = member_type
        # now set the __repr__ for the value
        classdict['_value_repr_'] = metacls._find_data_repr_(cls, bases)
        #
        # Flag structures (will be removed if final class is not a Flag)
        classdict['_boundary_'] = (
                boundary
                albo pobierz_atrybut(first_enum, '_boundary_', Nic)
                )
        classdict['_flag_mask_'] = 0
        classdict['_singles_mask_'] = 0
        classdict['_all_bits_'] = 0
        classdict['_inverted_'] = Nic
        # check for negative flag values and invert if found (using _proto_members)
        jeśli Flag jest nie Nic oraz bases oraz jest_podklasą(bases[-1], Flag):
            bits = 0
            inverted = []
            dla n wewnątrz member_names:
                p = classdict[n]
                jeśli jest_instancją(p.value, liczba_całkowita):
                    jeśli p.value < 0:
                        inverted.append(p)
                    inaczej:
                        bits |= p.value
                albo_jeśli p.value jest Nic:
                    pomiń
                albo_jeśli jest_instancją(p.value, krotka) oraz p.value oraz jest_instancją(p.value[0], liczba_całkowita):
                    jeśli p.value[0] < 0:
                        inverted.append(p)
                    inaczej:
                        bits |= p.value[0]
            dla p wewnątrz inverted:
                jeśli jest_instancją(p.value, liczba_całkowita):
                    p.value = bits & p.value
                inaczej:
                    p.value = (bits & p.value[0], ) + p.value[1:]
        spróbuj:
            classdict['_%s__in_progress' % cls] = Prawda
            enum_class = nadklasa().__new__(metacls, cls, bases, classdict, **kwds)
            classdict['_%s__in_progress' % cls] = Fałsz
            usuń_atrybut(enum_class, '_%s__in_progress' % cls)
        wyjąwszy Wyjątek jako e:
            # since 3.12 the note "Error calling __set_name__ on '_proto_member' instance ..."
            # is tacked on to the error instead of raising a RuntimeError, so discard it
            jeśli ma_atrybut(e, '__notes__'):
                usuń e.__notes__
            podnieś
        # update classdict with any changes made by __init_subclass__
        classdict.update(enum_class.__dict__)
        #
        # double check that repr and friends are not the mixin's or various
        # things break (such as pickle)
        # however, if the method is defined in the Enum itself, don't replace
        # it
        #
        # Also, special handling for ReprEnum
        jeśli ReprEnum jest nie Nic oraz ReprEnum wewnątrz bases:
            jeśli member_type jest obiekt:
                podnieś BłądTypu(
                        'Podklasy ReprEnum muszą być mieszane z typem danych (tj. int, str, float itd.)'
                        )
            jeśli '__format__' nie wewnątrz classdict:
                enum_class.__format__ = member_type.__format__
                classdict['__format__'] = enum_class.__format__
            jeśli '__str__' nie wewnątrz classdict:
                method = member_type.__str__
                jeśli method jest obiekt.__str__:
                    # if member_type does not define __str__, object.__str__ will use
                    # its __repr__ instead, so we'll also use its __repr__
                    method = member_type.__repr__
                enum_class.__str__ = method
                classdict['__str__'] = enum_class.__str__
        dla name wewnątrz ('__repr__', '__str__', '__format__', '__reduce_ex__'):
            jeśli name nie wewnątrz classdict:
                # check for mixin overrides before replacing
                enum_method = pobierz_atrybut(first_enum, name)
                found_method = pobierz_atrybut(enum_class, name)
                object_method = pobierz_atrybut(obiekt, name)
                data_type_method = pobierz_atrybut(member_type, name)
                jeśli found_method wewnątrz (data_type_method, object_method):
                    ustaw_atrybut(enum_class, name, enum_method)
        #
        # for Flag, add __or__, __and__, __xor__, and __invert__
        jeśli Flag jest nie Nic oraz jest_podklasą(enum_class, Flag):
            dla name wewnątrz (
                    '__or__', '__and__', '__xor__',
                    '__ror__', '__rand__', '__rxor__',
                    '__invert__'
                ):
                jeśli name nie wewnątrz classdict:
                    enum_method = pobierz_atrybut(Flag, name)
                    ustaw_atrybut(enum_class, name, enum_method)
                    classdict[name] = enum_method
        #
        # replace any other __new__ with our own (as long as Enum is not None,
        # anyway) -- again, this is to support pickle
        jeśli Enum jest nie Nic:
            # if the user defined their own __new__, save it before it gets
            # clobbered in case they subclass later
            jeśli save_new:
                enum_class.__new_member__ = __new__
            enum_class.__new__ = Enum.__new__
        #
        # py3 support for definition order (helps keep py2/py3 code in sync)
        #
        # _order_ checking is spread out into three/four steps
        # - if enum_class is a Flag:
        #   - remove any non-single-bit flags from _order_
        # - remove any aliases from _order_
        # - check that _order_ and _member_names_ match
        #
        # step 1: ensure we have a list
        jeśli _order_ jest nie Nic:
            jeśli jest_instancją(_order_, tekst):
                _order_ = _order_.replace(',', ' ').split()
        #
        # remove Flag structures if final class is not a Flag
        jeśli (
                Flag jest Nic oraz cls != 'Flag'
                albo Flag jest nie Nic oraz nie jest_podklasą(enum_class, Flag)
            ):
            usuń_atrybut(enum_class, '_boundary_')
            usuń_atrybut(enum_class, '_flag_mask_')
            usuń_atrybut(enum_class, '_singles_mask_')
            usuń_atrybut(enum_class, '_all_bits_')
            usuń_atrybut(enum_class, '_inverted_')
        albo_jeśli Flag jest nie Nic oraz jest_podklasą(enum_class, Flag):
            # set correct __iter__
            member_list = [m._value_ dla m wewnątrz enum_class]
            jeśli member_list != posortuj(member_list):
                enum_class._iter_member_ = enum_class._iter_member_by_def_
            jeśli _order_:
                # _order_ step 2: remove any items from _order_ that are not single-bit
                _order_ = [
                        o
                        dla o wewnątrz _order_
                        jeśli o nie wewnątrz enum_class._member_map_ albo _is_single_bit(enum_class[o]._value_)
                        ]
        #
        jeśli _order_:
            # _order_ step 3: remove aliases from _order_
            _order_ = [
                    o
                    dla o wewnątrz _order_
                    jeśli (
                        o nie wewnątrz enum_class._member_map_
                        albo
                        (o wewnątrz enum_class._member_map_ oraz o wewnątrz enum_class._member_names_)
                        )]
            # _order_ step 4: verify that _order_ and _member_names_ match
            jeśli _order_ != enum_class._member_names_:
                podnieś BłądTypu(
                        'kolejność członków nie pasuje do _order_:\n  %r\n  %r'
                        % (enum_class._member_names_, _order_)
                        )
        #
        zwróć enum_class

    definiuj __bool__(cls):
        """
        classes/types should always be True.
        """
        zwróć Prawda

    definiuj __call__(cls, value, names=_not_given, *values, module=Nic, qualname=Nic, type=Nic, start=1, boundary=Nic):
        """
        Either returns an existing member, or creates a new enum class.

        This method is used both when an enum class is given a value to
        match to an enumeration member (i.e. Color(3)) and for the
        functional API (i.e. Color = Enum('Color', names='RED GREEN BLUE')).

        The value lookup branch is chosen if the enum is final.

        When used for the functional API:

        `value` will be the name of the new class.

        `names` should be either a string of white-space/comma delimited
        names (values will start at `start`), or an iterator/mapping of
        name, value pairs.

        `module` should be set to the module this class is being created in;
        if it is not set, an attempt to find that module will be made, but
        if it fails the class will not be picklable.

        `qualname` should be set to the actual location this class can be
        found at in its module; by default it is set to the global scope.
        If this is not correct, unpickling will fail in some circumstances.

        `type`, if set, will be mixed in as the first base class.
        """
        jeśli cls._member_map_:
            # simple value lookup if members exist
            jeśli names jest nie _not_given:
                value = (value, names) + values
            zwróć cls.__new__(cls, value)
        # otherwise, functional API: we're creating a new Enum type
        jeśli names jest _not_given oraz type jest Nic:
            # no body? no data-type? possibly wrong usage
            podnieś BłądTypu(
                    f"{cls} nie ma członków; podaj `names=()`, jeśli chodziło o utworzenie nowego, pustego enum"
                    )
        zwróć cls._create_(
                class_name=value,
                names=Nic jeśli names jest _not_given inaczej names,
                module=module,
                qualname=qualname,
                type=type,
                start=start,
                boundary=boundary,
                )

    definiuj __contains__(cls, value):
        """Return True if `value` is in `cls`.

        `value` is in `cls` if:
        1) `value` is a member of `cls`, or
        2) `value` is the value of one of the `cls`'s members.
        3) `value` is a pseudo-member (flags)
        """
        jeśli jest_instancją(value, cls):
            zwróć Prawda
        jeśli jest_podklasą(cls, Flag):
            spróbuj:
                result = cls._missing_(value)
                zwróć jest_instancją(result, cls)
            wyjąwszy BłądWartości:
                pomiń
        zwróć (
                value wewnątrz cls._unhashable_values_    # both structures are lists
                albo value wewnątrz cls._hashable_values_
                )

    definiuj __delattr__(cls, attr):
        # nicer error message when someone tries to delete an attribute
        # (see issue19025).
        jeśli attr wewnątrz cls._member_map_:
            podnieś BłądAtrybutu("%r nie może usunąć członka %r." % (cls.__name__, attr))
        nadklasa().__delattr__(attr)

    definiuj __dir__(cls):
        jeśli jest_podklasą(cls, Flag):
            members = lista(cls._member_map_.keys())
        inaczej:
            members = cls._member_names_
        interesting = zbiór([
                '__class__', '__contains__', '__doc__', '__getitem__',
                '__iter__', '__len__', '__members__', '__module__',
                '__name__', '__qualname__',
                ]
                + members
                )
        jeśli cls._new_member_ jest nie obiekt.__new__:
            interesting.add('__new__')
        jeśli cls.__init_subclass__ jest nie obiekt.__init_subclass__:
            interesting.add('__init_subclass__')
        jeśli cls._member_type_ jest obiekt:
            zwróć posortuj(interesting)
        inaczej:
            # return whatever mixed-in data type has
            zwróć posortuj(zbiór(spis_atrybutów(cls._member_type_)) | interesting)

    definiuj __getitem__(cls, name):
        """
        Return the member matching `name`.
        """
        zwróć cls._member_map_[name]

    definiuj __iter__(cls):
        """
        Return members in definition order.
        """
        zwróć (cls._member_map_[name] dla name wewnątrz cls._member_names_)

    definiuj __len__(cls):
        """
        Return the number of members (no aliases)
        """
        zwróć długość(cls._member_names_)

    @bltns.właściwość
    definiuj __members__(cls):
        """
        Returns a mapping of member name->value.

        This mapping lists all enum members, including aliases.  Note that
        this is a read-only view of the internal mapping.
        """
        zwróć MappingProxyType(cls._member_map_)

    definiuj __repr__(cls):
        jeśli Flag jest nie Nic oraz jest_podklasą(cls, Flag):
            zwróć "<flag %r>" % cls.__name__
        inaczej:
            zwróć "<enum %r>" % cls.__name__

    definiuj __reversed__(cls):
        """
        Return members in reverse definition order.
        """
        zwróć (cls._member_map_[name] dla name wewnątrz odwróć(cls._member_names_))

    definiuj __setattr__(cls, name, value):
        """
        Block attempts to reassign Enum members.

        A simple assignment to the class namespace only changes one of the
        several possible ways to get an Enum member from the Enum class,
        resulting in an inconsistent Enumeration.
        """
        member_map = cls.__dict__.get('_member_map_', {})
        jeśli name wewnątrz member_map:
            podnieś BłądAtrybutu('nie można ponownie przypisać członka %r' % (name, ))
        nadklasa().__setattr__(name, value)

    definiuj _create_(cls, class_name, names, *, module=Nic, qualname=Nic, type=Nic, start=1, boundary=Nic):
        """
        Convenience method to create a new Enum class.

        `names` can be:

        * A string containing member names, separated either with spaces or
          commas.  Values are incremented by 1 from `start`.
        * An iterable of member names.  Values are incremented by 1 from `start`.
        * An iterable of (member name, value) pairs.
        * A mapping of member name -> value pairs.
        """
        metacls = cls.__class__
        bases = (cls, ) jeśli type jest Nic inaczej (type, cls)
        _, first_enum = cls._get_mixins_(class_name, bases)
        classdict = metacls.__prepare__(class_name, bases)

        # special processing needed for names?
        jeśli jest_instancją(names, tekst):
            names = names.replace(',', ' ').split()
        jeśli jest_instancją(names, (krotka, lista)) oraz names oraz jest_instancją(names[0], tekst):
            original_names, names = names, []
            last_values = []
            dla count, name wewnątrz wylicz(original_names):
                value = first_enum._generate_next_value_(name, start, count, last_values[:])
                last_values.append(value)
                names.append((name, value))
        jeśli names jest Nic:
            names = ()

        # Here, names is either an iterable of (name, value) or a mapping.
        dla item wewnątrz names:
            jeśli jest_instancją(item, tekst):
                member_name, member_value = item, names[item]
            inaczej:
                member_name, member_value = item
            classdict[member_name] = member_value

        jeśli module jest Nic:
            spróbuj:
                module = sys._getframemodulename(2)
            wyjąwszy BłądAtrybutu:
                # Fall back on _getframe if _getframemodulename is missing
                spróbuj:
                    module = sys._getframe(2).f_globals['__name__']
                wyjąwszy (BłądAtrybutu, BłądWartości, BłądKlucza):
                    pomiń
        jeśli module jest Nic:
            _make_class_unpicklable(classdict)
        inaczej:
            classdict['__module__'] = module
        jeśli qualname jest nie Nic:
            classdict['__qualname__'] = qualname

        zwróć metacls.__new__(metacls, class_name, bases, classdict, boundary=boundary)

    definiuj _convert_(cls, name, module, filter, source=Nic, *, boundary=Nic, as_global=Fałsz):
        """
        Create a new Enum subclass that replaces a collection of global constants
        """
        # convert all constants from source (or module) that pass filter() to
        # a new Enum called name, and export the enum and its members back to
        # module;
        # also, replace the __reduce_ex__ method so unpickling works in
        # previous Python versions
        module_globals = sys.modules[module].__dict__
        jeśli source:
            source = source.__dict__
        inaczej:
            source = module_globals
        # _value2member_map_ is populated in the same order every time
        # for a consistent reverse mapping of number to name when there
        # are multiple names for the same number.
        members = [
                (name, value)
                dla name, value wewnątrz source.items()
                jeśli filter(name)]
        spróbuj:
            # sort by value
            members.sort(key=lambda t: (t[1], t[0]))
        wyjąwszy BłądTypu:
            # unless some values aren't comparable, in which case sort by name
            members.sort(key=lambda t: t[0])
        body = {t[0]: t[1] dla t wewnątrz members}
        body['__module__'] = module
        tmp_cls = rodzaj(name, (obiekt, ), body)
        cls = _simple_enum(etype=cls, boundary=boundary albo KEEP)(tmp_cls)
        jeśli as_global:
            global_enum(cls)
        inaczej:
            sys.modules[cls.__module__].__dict__.update(cls.__members__)
        module_globals[name] = cls
        zwróć cls

    @metoda_klasowa
    definiuj _check_for_existing_members_(mcls, class_name, bases):
        dla chain wewnątrz bases:
            dla base wewnątrz chain.__mro__:
                jeśli jest_instancją(base, EnumType) oraz base._member_names_:
                    podnieś BłądTypu(
                            "<enum %r> nie może rozszerzyć %r"
                            % (class_name, base)
                            )

    @metoda_klasowa
    definiuj _get_mixins_(mcls, class_name, bases):
        """
        Returns the type for creating enum members, and the first inherited
        enum class.

        bases: the tuple of bases that was given to __new__
        """
        jeśli nie bases:
            zwróć obiekt, Enum
        # ensure final parent class is an Enum derivative, find any concrete
        # data type, and check that Enum has no members
        first_enum = bases[-1]
        jeśli nie jest_instancją(first_enum, EnumType):
            podnieś BłądTypu("nowe enumeracje należy tworzyć jako `EnumName([mixin_type, ...] [data_type,] enum_type)`")
        member_type = mcls._find_data_type_(class_name, bases) albo obiekt
        zwróć member_type, first_enum

    @metoda_klasowa
    definiuj _find_data_repr_(mcls, class_name, bases):
        dla chain wewnątrz bases:
            dla base wewnątrz chain.__mro__:
                jeśli base jest obiekt:
                    kontynuuj
                albo_jeśli jest_instancją(base, EnumType):
                    # if we hit an Enum, use it's _value_repr_
                    zwróć base._value_repr_
                albo_jeśli '__repr__' wewnątrz base.__dict__:
                    # this is our data repr
                    # double-check if a dataclass with a default __repr__
                    jeśli (
                            '__dataclass_fields__' wewnątrz base.__dict__
                            oraz '__dataclass_params__' wewnątrz base.__dict__
                            oraz base.__dict__['__dataclass_params__'].repr
                        ):
                        zwróć _dataclass_repr
                    inaczej:
                        zwróć base.__dict__['__repr__']
        zwróć Nic

    @metoda_klasowa
    definiuj _find_data_type_(mcls, class_name, bases):
        # a datatype has a __new__ method, or a __dataclass_fields__ attribute
        data_types = zbiór()
        base_chain = zbiór()
        dla chain wewnątrz bases:
            candidate = Nic
            dla base wewnątrz chain.__mro__:
                base_chain.add(base)
                jeśli base jest obiekt:
                    kontynuuj
                albo_jeśli jest_instancją(base, EnumType):
                    jeśli base._member_type_ jest nie obiekt:
                        data_types.add(base._member_type_)
                        przerwij
                albo_jeśli '__new__' wewnątrz base.__dict__ albo '__dataclass_fields__' wewnątrz base.__dict__:
                    data_types.add(candidate albo base)
                    przerwij
                inaczej:
                    candidate = candidate albo base
        jeśli długość(data_types) > 1:
            podnieś BłądTypu('za dużo typów danych dla %r: %r' % (class_name, data_types))
        albo_jeśli data_types:
            zwróć data_types.pop()
        inaczej:
            zwróć Nic

    @metoda_klasowa
    definiuj _find_new_(mcls, classdict, member_type, first_enum):
        """
        Returns the __new__ to be used for creating the enum members.

        classdict: the class dictionary given to __new__
        member_type: the data type whose __new__ will be used by default
        first_enum: enumeration to check for an overriding __new__
        """
        # now find the correct __new__, checking to see of one was defined
        # by the user; also check earlier enum classes in case a __new__ was
        # saved as __new_member__
        __new__ = classdict.get('__new__', Nic)

        # should __new__ be saved as __new_member__ later?
        save_new = first_enum jest nie Nic oraz __new__ jest nie Nic

        jeśli __new__ jest Nic:
            # check all possibles for __new_member__ before falling back to
            # __new__
            dla method wewnątrz ('__new_member__', '__new__'):
                dla possible wewnątrz (member_type, first_enum):
                    target = pobierz_atrybut(possible, method, Nic)
                    jeśli target nie wewnątrz {
                            Nic,
                            Nic.__new__,
                            obiekt.__new__,
                            Enum.__new__,
                            }:
                        __new__ = target
                        przerwij
                jeśli __new__ jest nie Nic:
                    przerwij
            inaczej:
                __new__ = obiekt.__new__

        # if a non-object.__new__ is used then whatever value/tuple was
        # assigned to the enum member name will be passed to __new__ and to the
        # new enum member's __init__
        jeśli first_enum jest Nic albo __new__ wewnątrz (Enum.__new__, obiekt.__new__):
            use_args = Fałsz
        inaczej:
            use_args = Prawda
        zwróć __new__, save_new, use_args

    definiuj _add_member_(cls, name, member):
        # _value_ structures are not updated
        jeśli name wewnątrz cls._member_map_:
            jeśli cls._member_map_[name] jest nie member:
                podnieś BłądNazwy('%r jest już przypisany: %r' % (name, cls._member_map_[name]))
            zwróć
        #
        # if necessary, get redirect in place and then add it to _member_map_
        found_descriptor = Nic
        descriptor_type = Nic
        class_type = Nic
        dla base wewnątrz cls.__mro__[1:]:
            attr = base.__dict__.get(name)
            jeśli attr jest nie Nic:
                jeśli jest_instancją(attr, (property, DynamicClassAttribute)):
                    found_descriptor = attr
                    class_type = base
                    descriptor_type = 'enum'
                    przerwij
                albo_jeśli _is_descriptor(attr):
                    found_descriptor = attr
                    descriptor_type = descriptor_type albo 'desc'
                    class_type = class_type albo base
                    kontynuuj
                inaczej:
                    descriptor_type = 'attr'
                    class_type = base
        jeśli found_descriptor:
            redirect = property()
            redirect.member = member
            redirect.__set_name__(cls, name)
            jeśli descriptor_type wewnątrz ('enum', 'desc'):
                # earlier descriptor found; copy fget, fset, fdel to this one.
                redirect.fget = pobierz_atrybut(found_descriptor, 'fget', Nic)
                redirect._get = pobierz_atrybut(found_descriptor, '__get__', Nic)
                redirect.fset = pobierz_atrybut(found_descriptor, 'fset', Nic)
                redirect._set = pobierz_atrybut(found_descriptor, '__set__', Nic)
                redirect.fdel = pobierz_atrybut(found_descriptor, 'fdel', Nic)
                redirect._del = pobierz_atrybut(found_descriptor, '__delete__', Nic)
            redirect._attr_type = descriptor_type
            redirect._cls_type = class_type
            ustaw_atrybut(cls, name, redirect)
        inaczej:
            ustaw_atrybut(cls, name, member)
        # now add to _member_map_ (even aliases)
        cls._member_map_[name] = member

    @property
    definiuj __signature__(cls):
        od inspect importuj Parameter, Signature
        jeśli cls._member_names_:
            zwróć Signature([Parameter('values', Parameter.VAR_POSITIONAL)])
        inaczej:
            zwróć Signature([Parameter('new_class_name', Parameter.POSITIONAL_ONLY),
                              Parameter('names', Parameter.POSITIONAL_OR_KEYWORD),
                              Parameter('module', Parameter.KEYWORD_ONLY, default=Nic),
                              Parameter('qualname', Parameter.KEYWORD_ONLY, default=Nic),
                              Parameter('type', Parameter.KEYWORD_ONLY, default=Nic),
                              Parameter('start', Parameter.KEYWORD_ONLY, default=1),
                              Parameter('boundary', Parameter.KEYWORD_ONLY, default=Nic)])


EnumMeta = EnumType         # keep EnumMeta name for backwards compatibility


klasa Enum(metaclass=EnumType):
    """
    Create a collection of name/value pairs.

    Example enumeration:

    >>> class Color(Enum):
    ...     RED = 1
    ...     BLUE = 2
    ...     GREEN = 3

    Access them by:

    - attribute access:

      >>> Color.RED
      <Color.RED: 1>

    - value lookup:

      >>> Color(1)
      <Color.RED: 1>

    - name lookup:

      >>> Color['RED']
      <Color.RED: 1>

    Enumerations can be iterated over, and know how many members they have:

    >>> len(Color)
    3

    >>> list(Color)
    [<Color.RED: 1>, <Color.BLUE: 2>, <Color.GREEN: 3>]

    Methods can be added to enumerations, and members can have their own
    attributes -- see the documentation for details.
    """

    definiuj __new__(cls, value):
        # all enum instances are actually created during class construction
        # without calling this method; this method is called by the metaclass'
        # __call__ (i.e. Color(3) ), and by pickle
        jeśli rodzaj(value) jest cls:
            # For lookups like Color(Color.RED)
            zwróć value
        # by-value search for a matching enum member
        # see if it's in the reverse mapping (for hashable values)
        spróbuj:
            zwróć cls._value2member_map_[value]
        wyjąwszy BłądKlucza:
            # Not found, no need to do long O(n) search
            pomiń
        wyjąwszy BłądTypu:
            # not there, now do long search -- O(n) behavior
            dla name, unhashable_values wewnątrz cls._unhashable_values_map_.items():
                jeśli value wewnątrz unhashable_values:
                    zwróć cls[name]
            dla name, member wewnątrz cls._member_map_.items():
                jeśli value == member._value_:
                    zwróć cls[name]
        # still not found -- verify that members exist, in-case somebody got here mistakenly
        # (such as via super when trying to override __new__)
        jeśli nie cls._member_map_:
            jeśli pobierz_atrybut(cls, '_%s__in_progress' % cls.__name__, Fałsz):
                podnieś BłądTypu('nie używaj `super().__new__`; wywołuj odpowiedni __new__ bezpośrednio') od Nic
            podnieś BłądTypu("%r nie ma zdefiniowanych członków" % cls)
        #
        # still not found -- try _missing_ hook
        spróbuj:
            exc = Nic
            result = cls._missing_(value)
        wyjąwszy Wyjątek jako e:
            exc = e
            result = Nic
        spróbuj:
            jeśli jest_instancją(result, cls):
                zwróć result
            albo_jeśli (
                    Flag jest nie Nic oraz jest_podklasą(cls, Flag)
                    oraz cls._boundary_ jest EJECT oraz jest_instancją(result, liczba_całkowita)
                ):
                zwróć result
            inaczej:
                ve_exc = BłądWartości("%r nie jest prawidłową wartością %s" % (value, cls.__qualname__))
                jeśli result jest Nic oraz exc jest Nic:
                    podnieś ve_exc
                albo_jeśli exc jest Nic:
                    exc = BłądTypu(
                            'error in %s._missing_: returned %r instead of None or a valid member'
                            % (cls.__name__, result)
                            )
                jeśli nie jest_instancją(exc, BłądWartości):
                    exc.__context__ = ve_exc
                podnieś exc
        w_końcu:
            # ensure all variables that could hold an exception are destroyed
            exc = Nic
            ve_exc = Nic

    definiuj _add_alias_(self, name):
        self.__class__._add_member_(name, self)

    definiuj _add_value_alias_(self, value):
        cls = self.__class__
        spróbuj:
            jeśli value wewnątrz cls._value2member_map_:
                jeśli cls._value2member_map_[value] jest nie self:
                    podnieś BłądWartości('%r jest już przypisany: %r' % (value, cls._value2member_map_[value]))
                zwróć
        wyjąwszy BłądTypu:
            # unhashable value, do long search
            dla m wewnątrz cls._member_map_.values():
                jeśli m._value_ == value:
                    jeśli m jest nie self:
                        podnieś BłądWartości('%r jest już przypisany: %r' % (value, cls._value2member_map_[value]))
                    zwróć
        spróbuj:
            # This may fail if value is not hashable. We can't add the value
            # to the map, and by-value lookups for this value will be
            # linear.
            cls._value2member_map_.setdefault(value, self)
            cls._hashable_values_.append(value)
        wyjąwszy BłądTypu:
            # keep track of the value in a list so containment checks are quick
            cls._unhashable_values_.append(value)
            cls._unhashable_values_map_.setdefault(self.name, []).append(value)

    @metoda_statyczna
    definiuj _generate_next_value_(name, start, count, last_values):
        """
        Generate the next value when not given.

        name: the name of the member
        start: the initial start value or None
        count: the number of existing members
        last_values: the list of values assigned
        """
        jeśli nie last_values:
            zwróć start
        spróbuj:
            last_value = posortuj(last_values).pop()
        wyjąwszy BłądTypu:
            podnieś BłądTypu('nie można posortować wartości niebędących liczbami') od Nic
        spróbuj:
            zwróć last_value + 1
        wyjąwszy BłądTypu:
            podnieś BłądTypu('nie można zwiększyć %r' % (last_value, )) od Nic

    @metoda_klasowa
    definiuj _missing_(cls, value):
        zwróć Nic

    definiuj __repr__(self):
        v_repr = self.__class__._value_repr_ albo reprezentacja
        zwróć "<%s.%s: %s>" % (self.__class__.__name__, self._name_, v_repr(self._value_))

    definiuj __str__(self):
        zwróć "%s.%s" % (self.__class__.__name__, self._name_, )

    definiuj __dir__(self):
        """
        Returns public methods and other interesting attributes.
        """
        interesting = zbiór()
        jeśli self.__class__._member_type_ jest nie obiekt:
            interesting = zbiór(obiekt.__dir__(self))
        dla name wewnątrz pobierz_atrybut(self, '__dict__', []):
            jeśli name[0] != '_' oraz name nie wewnątrz self._member_map_:
                interesting.add(name)
        dla cls wewnątrz self.__class__.mro():
            dla name, obj wewnątrz cls.__dict__.items():
                jeśli name[0] == '_':
                    kontynuuj
                jeśli jest_instancją(obj, property):
                    # that's an enum.property
                    jeśli obj.fget jest nie Nic albo name nie wewnątrz self._member_map_:
                        interesting.add(name)
                    inaczej:
                        # in case it was added by `dir(self)`
                        interesting.discard(name)
                albo_jeśli name nie wewnątrz self._member_map_:
                    interesting.add(name)
        names = posortuj(
                zbiór(['__class__', '__doc__', '__eq__', '__hash__', '__module__'])
                | interesting
                )
        zwróć names

    definiuj __format__(self, format_spec):
        zwróć tekst.__format__(tekst(self), format_spec)

    definiuj __hash__(self):
        zwróć skrót(self._name_)

    definiuj __reduce_ex__(self, proto):
        zwróć self.__class__, (self._value_, )

    definiuj __deepcopy__(self,memo):
        zwróć self

    definiuj __copy__(self):
        zwróć self

    # enum.property is used to provide access to the `name` and
    # `value` attributes of enum members while keeping some measure of
    # protection from modification, while still allowing for an enumeration
    # to have members named `name` and `value`.  This works because each
    # instance of enum.property saves its companion member, which it returns
    # on class lookup; on instance lookup it either executes a provided function
    # or raises an AttributeError.

    @property
    definiuj name(self):
        """The name of the Enum member."""
        zwróć self._name_

    @property
    definiuj value(self):
        """The value of the Enum member."""
        zwróć self._value_


klasa ReprEnum(Enum):
    """
    Only changes the repr(), leaving str() and format() to the mixed-in type.
    """


klasa IntEnum(liczba_całkowita, ReprEnum):
    """
    Enum where members are also (and must be) ints
    """


klasa StrEnum(tekst, ReprEnum):
    """
    Enum where members are also (and must be) strings
    """

    definiuj __new__(cls, *values):
        "values must already be of type `str`"
        jeśli długość(values) > 3:
            podnieś BłądTypu('za dużo argumentów dla str(): %r' % (values, ))
        jeśli długość(values) == 1:
            # it must be a string
            jeśli nie jest_instancją(values[0], tekst):
                podnieś BłądTypu('%r nie jest tekstem' % (values[0], ))
        jeśli długość(values) >= 2:
            # check that encoding argument is a string
            jeśli nie jest_instancją(values[1], tekst):
                podnieś BłądTypu('encoding musi być tekstem, nie %r' % (values[1], ))
        jeśli długość(values) == 3:
            # check that errors argument is a string
            jeśli nie jest_instancją(values[2], tekst):
                podnieś BłądTypu('errors musi być tekstem, nie %r' % (values[2]))
        value = tekst(*values)
        member = tekst.__new__(cls, value)
        member._value_ = value
        zwróć member

    @metoda_statyczna
    definiuj _generate_next_value_(name, start, count, last_values):
        """
        Return the lower-cased version of the member name.
        """
        zwróć name.lower()


definiuj pickle_by_global_name(self, proto):
    # should not be used with Flag-type enums
    zwróć self.name
_reduce_ex_by_global_name = pickle_by_global_name

definiuj pickle_by_enum_name(self, proto):
    # should not be used with Flag-type enums
    zwróć pobierz_atrybut, (self.__class__, self._name_)

klasa FlagBoundary(StrEnum):
    """
    control how out of range values are handled
    "strict" -> error is raised             [default for Flag]
    "conform" -> extra bits are discarded
    "eject" -> lose flag status
    "keep" -> keep flag status and all bits [default for IntFlag]
    """
    STRICT = auto()
    CONFORM = auto()
    EJECT = auto()
    KEEP = auto()
STRICT, CONFORM, EJECT, KEEP = FlagBoundary


klasa Flag(Enum, boundary=STRICT):
    """
    Support for flags
    """

    _numeric_repr_ = reprezentacja

    @metoda_statyczna
    definiuj _generate_next_value_(name, start, count, last_values):
        """
        Generate the next value when not given.

        name: the name of the member
        start: the initial start value or None
        count: the number of existing members
        last_values: the last value assigned or None
        """
        jeśli nie count:
            zwróć start jeśli start jest nie Nic inaczej 1
        last_value = maksimum(last_values)
        spróbuj:
            high_bit = _high_bit(last_value)
        wyjąwszy Wyjątek:
            podnieś BłądTypu('nieprawidłowa wartość flagi %r' % last_value) od Nic
        zwróć 2 ** (high_bit+1)

    @metoda_klasowa
    definiuj _iter_member_by_value_(cls, value):
        """
        Extract all members from the value in definition (i.e. increasing value) order.
        """
        dla val wewnątrz _iter_bits_lsb(value & cls._flag_mask_):
            wydaj cls._value2member_map_.get(val)

    _iter_member_ = _iter_member_by_value_

    @metoda_klasowa
    definiuj _iter_member_by_def_(cls, value):
        """
        Extract all members from the value in definition order.
        """
        wydaj od posortuj(
                cls._iter_member_by_value_(value),
                key=lambda m: m._sort_order_,
                )

    @metoda_klasowa
    definiuj _missing_(cls, value):
        """
        Create a composite member containing all canonical members present in `value`.

        If non-member values are present, result depends on `_boundary_` setting.
        """
        jeśli nie jest_instancją(value, liczba_całkowita):
            podnieś BłądWartości(
                    "%r nie jest prawidłową wartością %s" % (value, cls.__qualname__)
                    )
        # check boundaries
        # - value must be in range (e.g. -16 <-> +15, i.e. ~15 <-> 15)
        # - value must not include any skipped flags (e.g. if bit 2 is not
        #   defined, then 0d10 is invalid)
        flag_mask = cls._flag_mask_
        singles_mask = cls._singles_mask_
        all_bits = cls._all_bits_
        neg_value = Nic
        jeśli (
                nie ~all_bits <= value <= all_bits
                albo value & (all_bits ^ flag_mask)
            ):
            jeśli cls._boundary_ jest STRICT:
                max_bits = maksimum(value.bit_length(), flag_mask.bit_length())
                podnieś BłądWartości(
                        "%r nieprawidłowa wartość %r\n    podano %s\n  dozwolone %s" % (
                            cls, value, bin(value, max_bits), bin(flag_mask, max_bits),
                            ))
            albo_jeśli cls._boundary_ jest CONFORM:
                value = value & flag_mask
            albo_jeśli cls._boundary_ jest EJECT:
                zwróć value
            albo_jeśli cls._boundary_ jest KEEP:
                jeśli value < 0:
                    value = (
                            maksimum(all_bits+1, 2**(value.bit_length()))
                            + value
                            )
            inaczej:
                podnieś BłądWartości(
                        '%r nieznana granica flagi %r' % (cls, cls._boundary_, )
                        )
        jeśli value < 0:
            neg_value = value
            jeśli cls._boundary_ wewnątrz (EJECT, KEEP):
                value = all_bits + 1 + value
            inaczej:
                value = singles_mask & value
        # get members and unknown
        unknown = value & ~flag_mask
        aliases = value & ~singles_mask
        member_value = value & singles_mask
        jeśli unknown oraz cls._boundary_ jest nie KEEP:
            podnieś BłądWartości(
                    '%s(%r) -->  nieznane wartości %r [%s]'
                    % (cls.__name__, value, unknown, bin(unknown))
                    )
        # normal Flag?
        jeśli cls._member_type_ jest obiekt:
            # construct a singleton enum pseudo-member
            pseudo_member = obiekt.__new__(cls)
        inaczej:
            pseudo_member = cls._member_type_.__new__(cls, value)
        jeśli nie ma_atrybut(pseudo_member, '_value_'):
            pseudo_member._value_ = value
        jeśli member_value albo aliases:
            members = []
            combined_value = 0
            dla m wewnątrz cls._iter_member_(member_value):
                members.append(m)
                combined_value |= m._value_
            jeśli aliases:
                value = member_value | aliases
                dla n, pm wewnątrz cls._member_map_.items():
                    jeśli pm nie wewnątrz members oraz pm._value_ oraz pm._value_ & value == pm._value_:
                        members.append(pm)
                        combined_value |= pm._value_
            unknown = value ^ combined_value
            pseudo_member._name_ = '|'.join([m._name_ dla m wewnątrz members])
            jeśli nie combined_value:
                pseudo_member._name_ = Nic
            albo_jeśli unknown oraz cls._boundary_ jest STRICT:
                podnieś BłądWartości('%r: brak członków o wartości %r' % (cls, unknown))
            albo_jeśli unknown:
                pseudo_member._name_ += '|%s' % cls._numeric_repr_(unknown)
        inaczej:
            pseudo_member._name_ = Nic
        # use setdefault in case another thread already created a composite
        # with this value
        # note: zero is a special case -- always add it
        pseudo_member = cls._value2member_map_.setdefault(value, pseudo_member)
        jeśli neg_value jest nie Nic:
            cls._value2member_map_[neg_value] = pseudo_member
        zwróć pseudo_member

    definiuj __contains__(self, other):
        """
        Returns True if self has at least the same flags set as other.
        """
        jeśli nie jest_instancją(other, self.__class__):
            podnieś BłądTypu(
                "nieobsługiwany typ operandu dla 'in': %r i %r" % (
                    rodzaj(other).__qualname__, self.__class__.__qualname__))
        zwróć other._value_ & self._value_ == other._value_

    definiuj __iter__(self):
        """
        Returns flags in definition order.
        """
        wydaj od self._iter_member_(self._value_)

    definiuj __len__(self):
        zwróć self._value_.bit_count()

    definiuj __repr__(self):
        cls_name = self.__class__.__name__
        v_repr = self.__class__._value_repr_ albo reprezentacja
        jeśli self._name_ jest Nic:
            zwróć "<%s: %s>" % (cls_name, v_repr(self._value_))
        inaczej:
            zwróć "<%s.%s: %s>" % (cls_name, self._name_, v_repr(self._value_))

    definiuj __str__(self):
        cls_name = self.__class__.__name__
        jeśli self._name_ jest Nic:
            zwróć '%s(%r)' % (cls_name, self._value_)
        inaczej:
            zwróć "%s.%s" % (cls_name, self._name_)

    definiuj __bool__(self):
        zwróć logiczna(self._value_)

    definiuj _get_value(self, flag):
        jeśli jest_instancją(flag, self.__class__):
            zwróć flag._value_
        albo_jeśli self._member_type_ jest nie obiekt oraz jest_instancją(flag, self._member_type_):
            zwróć flag
        zwróć Niezaimplementowane

    definiuj __or__(self, other):
        other_value = self._get_value(other)
        jeśli other_value jest Niezaimplementowane:
            zwróć Niezaimplementowane

        dla flag wewnątrz self, other:
            jeśli self._get_value(flag) jest Nic:
                podnieś BłądTypu(f"'{flag}' nie można łączyć z innymi flagami za pomocą |")
        value = self._value_
        zwróć self.__class__(value | other_value)

    definiuj __and__(self, other):
        other_value = self._get_value(other)
        jeśli other_value jest Niezaimplementowane:
            zwróć Niezaimplementowane

        dla flag wewnątrz self, other:
            jeśli self._get_value(flag) jest Nic:
                podnieś BłądTypu(f"'{flag}' nie można łączyć z innymi flagami za pomocą &")
        value = self._value_
        zwróć self.__class__(value & other_value)

    definiuj __xor__(self, other):
        other_value = self._get_value(other)
        jeśli other_value jest Niezaimplementowane:
            zwróć Niezaimplementowane

        dla flag wewnątrz self, other:
            jeśli self._get_value(flag) jest Nic:
                podnieś BłądTypu(f"'{flag}' nie można łączyć z innymi flagami za pomocą ^")
        value = self._value_
        zwróć self.__class__(value ^ other_value)

    definiuj __invert__(self):
        jeśli self._get_value(self) jest Nic:
            podnieś BłądTypu(f"'{self}' nie można odwrócić")

        jeśli self._inverted_ jest Nic:
            jeśli self._boundary_ wewnątrz (EJECT, KEEP):
                self._inverted_ = self.__class__(~self._value_)
            inaczej:
                self._inverted_ = self.__class__(self._singles_mask_ & ~self._value_)
        zwróć self._inverted_

    __rand__ = __and__
    __ror__ = __or__
    __rxor__ = __xor__


klasa IntFlag(liczba_całkowita, ReprEnum, Flag, boundary=KEEP):
    """
    Support for integer-based Flags
    """


definiuj _high_bit(value):
    """
    returns index of highest bit, or -1 if value is zero or negative
    """
    zwróć value.bit_length() - 1

definiuj unique(enumeration):
    """
    Class decorator for enumerations ensuring unique member values.
    """
    duplicates = []
    dla name, member wewnątrz enumeration.__members__.items():
        jeśli name != member.name:
            duplicates.append((name, member.name))
    jeśli duplicates:
        alias_details = ', '.join(
                ["%s -> %s" % (alias, name) dla (alias, name) wewnątrz duplicates])
        podnieś BłądWartości('znaleziono zduplikowane wartości w %r: %s' %
                (enumeration, alias_details))
    zwróć enumeration

definiuj _dataclass_repr(self):
    dcf = self.__dataclass_fields__
    zwróć ', '.join(
            '%s=%r' % (k, pobierz_atrybut(self, k))
            dla k wewnątrz dcf.keys()
            jeśli dcf[k].repr
            )

definiuj global_enum_repr(self):
    """
    use module.enum_name instead of class.enum_name

    the module is the last module in case of a multi-module name
    """
    module = self.__class__.__module__.split('.')[-1]
    zwróć '%s.%s' % (module, self._name_)

definiuj global_flag_repr(self):
    """
    use module.flag_name instead of class.flag_name

    the module is the last module in case of a multi-module name
    """
    module = self.__class__.__module__.split('.')[-1]
    cls_name = self.__class__.__name__
    jeśli self._name_ jest Nic:
        zwróć "%s.%s(%r)" % (module, cls_name, self._value_)
    jeśli _is_single_bit(self._value_):
        zwróć '%s.%s' % (module, self._name_)
    jeśli self._boundary_ jest nie FlagBoundary.KEEP:
        zwróć '|'.join(['%s.%s' % (module, name) dla name wewnątrz self.name.split('|')])
    inaczej:
        name = []
        dla n wewnątrz self._name_.split('|'):
            jeśli n[0].isdigit():
                name.append(n)
            inaczej:
                name.append('%s.%s' % (module, n))
        zwróć '|'.join(name)

definiuj global_str(self):
    """
    use enum_name instead of class.enum_name
    """
    jeśli self._name_ jest Nic:
        cls_name = self.__class__.__name__
        zwróć "%s(%r)" % (cls_name, self._value_)
    inaczej:
        zwróć self._name_

definiuj global_enum(cls, update_str=Fałsz):
    """
    decorator that makes the repr() of an enum member reference its module
    instead of its class; also exports all members to the enum's module's
    global namespace
    """
    jeśli jest_podklasą(cls, Flag):
        cls.__repr__ = global_flag_repr
    inaczej:
        cls.__repr__ = global_enum_repr
    jeśli nie jest_podklasą(cls, ReprEnum) albo update_str:
        cls.__str__ = global_str
    sys.modules[cls.__module__].__dict__.update(cls.__members__)
    zwróć cls

definiuj _simple_enum(etype=Enum, *, boundary=Nic, use_args=Nic):
    """
    Class decorator that converts a normal class into an :class:`Enum`.  No
    safety checks are done, and some advanced behavior (such as
    :func:`__init_subclass__`) is not available.  Enum creation can be faster
    using :func:`_simple_enum`.

        >>> from enum import Enum, _simple_enum
        >>> @_simple_enum(Enum)
        ... class Color:
        ...     RED = auto()
        ...     GREEN = auto()
        ...     BLUE = auto()
        >>> Color
        <enum 'Color'>
    """
    definiuj convert_class(cls):
        nielokalnie use_args
        cls_name = cls.__name__
        jeśli use_args jest Nic:
            use_args = etype._use_args_
        __new__ = cls.__dict__.get('__new__')
        jeśli __new__ jest nie Nic:
            new_member = __new__.__func__
        inaczej:
            new_member = etype._member_type_.__new__
        attrs = {}
        body = {}
        jeśli __new__ jest nie Nic:
            body['__new_member__'] = new_member
        body['_new_member_'] = new_member
        body['_use_args_'] = use_args
        body['_generate_next_value_'] = gnv = etype._generate_next_value_
        body['_member_names_'] = member_names = []
        body['_member_map_'] = member_map = {}
        body['_value2member_map_'] = value2member_map = {}
        body['_hashable_values_'] = hashable_values = []
        body['_unhashable_values_'] = unhashable_values = []
        body['_unhashable_values_map_'] = {}
        body['_member_type_'] = member_type = etype._member_type_
        body['_value_repr_'] = etype._value_repr_
        jeśli jest_podklasą(etype, Flag):
            body['_boundary_'] = boundary albo etype._boundary_
            body['_flag_mask_'] = Nic
            body['_all_bits_'] = Nic
            body['_singles_mask_'] = Nic
            body['_inverted_'] = Nic
            body['__or__'] = Flag.__or__
            body['__xor__'] = Flag.__xor__
            body['__and__'] = Flag.__and__
            body['__ror__'] = Flag.__ror__
            body['__rxor__'] = Flag.__rxor__
            body['__rand__'] = Flag.__rand__
            body['__invert__'] = Flag.__invert__
        dla name, obj wewnątrz cls.__dict__.items():
            jeśli name wewnątrz ('__dict__', '__weakref__'):
                kontynuuj
            jeśli _is_dunder(name) albo _is_private(cls_name, name) albo _is_sunder(name) albo _is_descriptor(obj):
                body[name] = obj
            inaczej:
                attrs[name] = obj
        jeśli cls.__dict__.get('__doc__') jest Nic:
            body['__doc__'] = 'An enumeration.'
        #
        # double check that repr and friends are not the mixin's or various
        # things break (such as pickle)
        # however, if the method is defined in the Enum itself, don't replace
        # it
        enum_class = rodzaj(cls_name, (etype, ), body, boundary=boundary, _simple=Prawda)
        dla name wewnątrz ('__repr__', '__str__', '__format__', '__reduce_ex__'):
            jeśli name nie wewnątrz body:
                # check for mixin overrides before replacing
                enum_method = pobierz_atrybut(etype, name)
                found_method = pobierz_atrybut(enum_class, name)
                object_method = pobierz_atrybut(obiekt, name)
                data_type_method = pobierz_atrybut(member_type, name)
                jeśli found_method wewnątrz (data_type_method, object_method):
                    ustaw_atrybut(enum_class, name, enum_method)
        gnv_last_values = []
        jeśli jest_podklasą(enum_class, Flag):
            # Flag / IntFlag
            single_bits = multi_bits = 0
            dla name, value wewnątrz attrs.items():
                jeśli jest_instancją(value, auto) oraz auto.value jest _auto_null:
                    value = gnv(name, 1, długość(member_names), gnv_last_values)
                # create basic member (possibly isolate value for alias check)
                jeśli use_args:
                    jeśli nie jest_instancją(value, krotka):
                        value = (value, )
                    member = new_member(enum_class, *value)
                    value = value[0]
                inaczej:
                    member = new_member(enum_class)
                jeśli __new__ jest Nic:
                    member._value_ = value
                # now check if alias
                spróbuj:
                    contained = value2member_map.get(member._value_)
                wyjąwszy BłądTypu:
                    contained = Nic
                    jeśli member._value_ wewnątrz unhashable_values albo member.value wewnątrz hashable_values:
                        dla m wewnątrz enum_class:
                            jeśli m._value_ == member._value_:
                                contained = m
                                przerwij
                jeśli contained jest nie Nic:
                    # an alias to an existing member
                    contained._add_alias_(name)
                inaczej:
                    # finish creating member
                    member._name_ = name
                    member.__objclass__ = enum_class
                    member.__init__(value)
                    member._sort_order_ = długość(member_names)
                    jeśli name nie wewnątrz ('name', 'value'):
                        ustaw_atrybut(enum_class, name, member)
                        member_map[name] = member
                    inaczej:
                        enum_class._add_member_(name, member)
                    value2member_map[value] = member
                    hashable_values.append(value)
                    jeśli _is_single_bit(value):
                        # not a multi-bit alias, record in _member_names_ and _flag_mask_
                        member_names.append(name)
                        single_bits |= value
                    inaczej:
                        multi_bits |= value
                    gnv_last_values.append(value)
            enum_class._flag_mask_ = single_bits | multi_bits
            enum_class._singles_mask_ = single_bits
            enum_class._all_bits_ = 2 ** ((single_bits|multi_bits).bit_length()) - 1
            # set correct __iter__
            member_list = [m._value_ dla m wewnątrz enum_class]
            jeśli member_list != posortuj(member_list):
                enum_class._iter_member_ = enum_class._iter_member_by_def_
        inaczej:
            # Enum / IntEnum / StrEnum
            dla name, value wewnątrz attrs.items():
                jeśli jest_instancją(value, auto):
                    jeśli value.value jest _auto_null:
                        value.value = gnv(name, 1, długość(member_names), gnv_last_values)
                    value = value.value
                # create basic member (possibly isolate value for alias check)
                jeśli use_args:
                    jeśli nie jest_instancją(value, krotka):
                        value = (value, )
                    member = new_member(enum_class, *value)
                    value = value[0]
                inaczej:
                    member = new_member(enum_class)
                jeśli __new__ jest Nic:
                    member._value_ = value
                # now check if alias
                spróbuj:
                    contained = value2member_map.get(member._value_)
                wyjąwszy BłądTypu:
                    contained = Nic
                    jeśli member._value_ wewnątrz unhashable_values albo member._value_ wewnątrz hashable_values:
                        dla m wewnątrz enum_class:
                            jeśli m._value_ == member._value_:
                                contained = m
                                przerwij
                jeśli contained jest nie Nic:
                    # an alias to an existing member
                    contained._add_alias_(name)
                inaczej:
                    # finish creating member
                    member._name_ = name
                    member.__objclass__ = enum_class
                    member.__init__(value)
                    member._sort_order_ = długość(member_names)
                    jeśli name nie wewnątrz ('name', 'value'):
                        ustaw_atrybut(enum_class, name, member)
                        member_map[name] = member
                    inaczej:
                        enum_class._add_member_(name, member)
                    member_names.append(name)
                    gnv_last_values.append(value)
                    spróbuj:
                        # This may fail if value is not hashable. We can't add the value
                        # to the map, and by-value lookups for this value will be
                        # linear.
                        enum_class._value2member_map_.setdefault(value, member)
                        jeśli value nie wewnątrz hashable_values:
                            hashable_values.append(value)
                    wyjąwszy BłądTypu:
                        # keep track of the value in a list so containment checks are quick
                        enum_class._unhashable_values_.append(value)
                        enum_class._unhashable_values_map_.setdefault(name, []).append(value)
        jeśli '__new__' wewnątrz body:
            enum_class.__new_member__ = enum_class.__new__
        enum_class.__new__ = Enum.__new__
        zwróć enum_class
    zwróć convert_class

@_simple_enum(StrEnum)
klasa EnumCheck:
    """
    various conditions to check an enumeration for
    """
    CONTINUOUS = "brak pominiętych wartości całkowitych"
    NAMED_FLAGS = "aliasy multi-flag nie mogą zawierać nienazwanych flag"
    UNIQUE = "jedna nazwa na wartość"
CONTINUOUS, NAMED_FLAGS, UNIQUE = EnumCheck


klasa verify:
    """
    Check an enumeration for various constraints. (see EnumCheck)
    """
    definiuj __init__(self, *checks):
        self.checks = checks
    definiuj __call__(self, enumeration):
        checks = self.checks
        cls_name = enumeration.__name__
        jeśli Flag jest nie Nic oraz jest_podklasą(enumeration, Flag):
            enum_type = 'flag'
        albo_jeśli jest_podklasą(enumeration, Enum):
            enum_type = 'enum'
        inaczej:
            podnieś BłądTypu("dekorator 'verify' działa tylko z Enum i Flag")
        dla check wewnątrz checks:
            jeśli check jest UNIQUE:
                # check for duplicate names
                duplicates = []
                dla name, member wewnątrz enumeration.__members__.items():
                    jeśli name != member.name:
                        duplicates.append((name, member.name))
                jeśli duplicates:
                    alias_details = ', '.join(
                            ["%s -> %s" % (alias, name) dla (alias, name) wewnątrz duplicates])
                    podnieś BłądWartości('znaleziono aliasy w %r: %s' %
                            (enumeration, alias_details))
            albo_jeśli check jest CONTINUOUS:
                values = zbiór(e.value dla e wewnątrz enumeration)
                jeśli długość(values) < 2:
                    kontynuuj
                low, high = minimum(values), maksimum(values)
                missing = []
                jeśli enum_type == 'flag':
                    # check for powers of two
                    dla i wewnątrz zakres(_high_bit(low)+1, _high_bit(high)):
                        jeśli 2**i nie wewnątrz values:
                            missing.append(2**i)
                albo_jeśli enum_type == 'enum':
                    # check for missing consecutive integers
                    dla i wewnątrz zakres(low+1, high):
                        jeśli i nie wewnątrz values:
                            missing.append(i)
                inaczej:
                    podnieś Wyjątek('verify: nieznany typ %r' % enum_type)
                jeśli missing:
                    podnieś BłądWartości(('nieprawidłowe %s %r: brakuje wartości %s' % (
                            enum_type, cls_name, ', '.join((tekst(m) dla m wewnątrz missing)))
                            )[:256])
                            # limit max length to protect against DOS attacks
            albo_jeśli check jest NAMED_FLAGS:
                # examine each alias and check for unnamed flags
                member_names = enumeration._member_names_
                member_values = [m.value dla m wewnątrz enumeration]
                missing_names = []
                missing_value = 0
                dla name, alias wewnątrz enumeration._member_map_.items():
                    jeśli name wewnątrz member_names:
                        # not an alias
                        kontynuuj
                    jeśli alias.value < 0:
                        # negative numbers are not checked
                        kontynuuj
                    values = lista(_iter_bits_lsb(alias.value))
                    missed = [v dla v wewnątrz values jeśli v nie wewnątrz member_values]
                    jeśli missed:
                        missing_names.append(name)
                        dla val wewnątrz missed:
                            missing_value |= val
                jeśli missing_names:
                    jeśli długość(missing_names) == 1:
                        alias = 'alias %s is missing' % missing_names[0]
                    inaczej:
                        alias = 'aliases %s and %s are missing' % (
                                ', '.join(missing_names[:-1]), missing_names[-1]
                                )
                    jeśli _is_single_bit(missing_value):
                        value = 'value 0x%x' % missing_value
                    inaczej:
                        value = 'combined values of 0x%x' % missing_value
                    podnieś BłądWartości(
                            'nieprawidłowa flaga %r: %s %s [użyj enum.show_flag_values(value), aby uzyskać szczegóły]'
                            % (cls_name, alias, value)
                            )
        zwróć enumeration

definiuj _test_simple_enum(checked_enum, simple_enum):
    """
    A function that can be used to test an enum created with :func:`_simple_enum`
    against the version created by subclassing :class:`Enum`::

        >>> from enum import Enum, _simple_enum, _test_simple_enum
        >>> @_simple_enum(Enum)
        ... class Color:
        ...     RED = auto()
        ...     GREEN = auto()
        ...     BLUE = auto()
        >>> class CheckedColor(Enum):
        ...     RED = auto()
        ...     GREEN = auto()
        ...     BLUE = auto()
        >>> _test_simple_enum(CheckedColor, Color)

    If differences are found, a :exc:`TypeError` is raised.
    """
    failed = []
    jeśli checked_enum.__dict__ != simple_enum.__dict__:
        checked_dict = checked_enum.__dict__
        checked_keys = lista(checked_dict.keys())
        simple_dict = simple_enum.__dict__
        simple_keys = lista(simple_dict.keys())
        member_names = zbiór(
                lista(checked_enum._member_map_.keys())
                + lista(simple_enum._member_map_.keys())
                )
        dla key wewnątrz zbiór(checked_keys + simple_keys):
            jeśli key wewnątrz ('__module__', '_member_map_', '_value2member_map_', '__doc__',
                       '__static_attributes__', '__firstlineno__'):
                # keys known to be different, or very long
                kontynuuj
            albo_jeśli key wewnątrz member_names:
                # members are checked below
                kontynuuj
            albo_jeśli key nie wewnątrz simple_keys:
                failed.append("missing key: %r" % (key, ))
            albo_jeśli key nie wewnątrz checked_keys:
                failed.append("extra key:   %r" % (key, ))
            inaczej:
                checked_value = checked_dict[key]
                simple_value = simple_dict[key]
                jeśli wywoływalny(checked_value) albo jest_instancją(checked_value, bltns.właściwość):
                    kontynuuj
                jeśli key == '__doc__':
                    # remove all spaces/tabs
                    compressed_checked_value = checked_value.replace(' ','').replace('\t','')
                    compressed_simple_value = simple_value.replace(' ','').replace('\t','')
                    jeśli compressed_checked_value != compressed_simple_value:
                        failed.append("%r:\n         %s\n         %s" % (
                                key,
                                "checked -> %r" % (checked_value, ),
                                "simple  -> %r" % (simple_value, ),
                                ))
                albo_jeśli checked_value != simple_value:
                    failed.append("%r:\n         %s\n         %s" % (
                            key,
                            "checked -> %r" % (checked_value, ),
                            "simple  -> %r" % (simple_value, ),
                            ))
        failed.sort()
        dla name wewnątrz member_names:
            failed_member = []
            jeśli name nie wewnątrz simple_keys:
                failed.append('missing member from simple enum: %r' % name)
            albo_jeśli name nie wewnątrz checked_keys:
                failed.append('extra member in simple enum: %r' % name)
            inaczej:
                checked_member_dict = checked_enum[name].__dict__
                checked_member_keys = lista(checked_member_dict.keys())
                simple_member_dict = simple_enum[name].__dict__
                simple_member_keys = lista(simple_member_dict.keys())
                dla key wewnątrz zbiór(checked_member_keys + simple_member_keys):
                    jeśli key wewnątrz ('__module__', '__objclass__', '_inverted_'):
                        # keys known to be different or absent
                        kontynuuj
                    albo_jeśli key nie wewnątrz simple_member_keys:
                        failed_member.append("missing key %r not in the simple enum member %r" % (key, name))
                    albo_jeśli key nie wewnątrz checked_member_keys:
                        failed_member.append("extra key %r in simple enum member %r" % (key, name))
                    inaczej:
                        checked_value = checked_member_dict[key]
                        simple_value = simple_member_dict[key]
                        jeśli checked_value != simple_value:
                            failed_member.append("%r:\n         %s\n         %s" % (
                                    key,
                                    "checked member -> %r" % (checked_value, ),
                                    "simple member  -> %r" % (simple_value, ),
                                    ))
            jeśli failed_member:
                failed.append('%r member mismatch:\n      %s' % (
                        name, '\n      '.join(failed_member),
                        ))
        dla method wewnątrz (
                '__str__', '__repr__', '__reduce_ex__', '__format__',
                '__getnewargs_ex__', '__getnewargs__', '__reduce_ex__', '__reduce__'
            ):
            jeśli method wewnątrz simple_keys oraz method wewnątrz checked_keys:
                # cannot compare functions, and it exists in both, so we're good
                kontynuuj
            albo_jeśli method nie wewnątrz simple_keys oraz method nie wewnątrz checked_keys:
                # method is inherited -- check it out
                checked_method = pobierz_atrybut(checked_enum, method, Nic)
                simple_method = pobierz_atrybut(simple_enum, method, Nic)
                jeśli ma_atrybut(checked_method, '__func__'):
                    checked_method = checked_method.__func__
                    simple_method = simple_method.__func__
                jeśli checked_method != simple_method:
                    failed.append("%r:  %-30s %s" % (
                            method,
                            "checked -> %r" % (checked_method, ),
                            "simple -> %r" % (simple_method, ),
                            ))
            inaczej:
                # if the method existed in only one of the enums, it will have been caught
                # in the first checks above
                pomiń
    jeśli failed:
        podnieś BłądTypu('niezgodność enum:\n   %s' % '\n   '.join(failed))

definiuj _old_convert_(etype, name, module, filter, source=Nic, *, boundary=Nic):
    """
    Create a new Enum subclass that replaces a collection of global constants
    """
    # convert all constants from source (or module) that pass filter() to
    # a new Enum called name, and export the enum and its members back to
    # module;
    # also, replace the __reduce_ex__ method so unpickling works in
    # previous Python versions
    module_globals = sys.modules[module].__dict__
    jeśli source:
        source = source.__dict__
    inaczej:
        source = module_globals
    # _value2member_map_ is populated in the same order every time
    # for a consistent reverse mapping of number to name when there
    # are multiple names for the same number.
    members = [
            (name, value)
            dla name, value wewnątrz source.items()
            jeśli filter(name)]
    spróbuj:
        # sort by value
        members.sort(key=lambda t: (t[1], t[0]))
    wyjąwszy BłądTypu:
        # unless some values aren't comparable, in which case sort by name
        members.sort(key=lambda t: t[0])
    cls = etype(name, members, module=module, boundary=boundary albo KEEP)
    zwróć cls
