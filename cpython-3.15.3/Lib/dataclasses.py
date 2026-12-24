importuj sys
importuj types
importuj keyword
importuj itertools
importuj annotationlib
importuj abc
od reprlib importuj recursive_repr
lazy importuj copy
lazy importuj re


__all__ = ['dataclass',
           'field',
           'Field',
           'FrozenInstanceError',
           'InitVar',
           'KW_ONLY',
           'MISSING',

           # Helper functions.
           'fields',
           'asdict',
           'astuple',
           'make_dataclass',
           'replace',
           'is_dataclass',
           ]

# Conditions for adding methods.  The boxes indicate what action the
# dataclass decorator takes.  For all of these tables, when I talk
# about init=, repr=, eq=, order=, unsafe_hash=, or frozen=, I'm
# referring to the arguments to the @dataclass decorator.  When
# checking if a dunder method already exists, I mean check for an
# entry in the class's __dict__.  I never check to see if an attribute
# is defined in a base class.

# Key:
# +=========+=========================================+
# + Value   | Meaning                                 |
# +=========+=========================================+
# | <blank> | No action: no method is added.          |
# +---------+-----------------------------------------+
# | add     | Generated method is added.              |
# +---------+-----------------------------------------+
# | raise   | TypeError is raised.                    |
# +---------+-----------------------------------------+
# | None    | Attribute is set to None.               |
# +=========+=========================================+

# __init__
#
#   +--- init= parameter
#   |
#   v     |       |       |
#         |  no   |  yes  |  <--- class has __init__ in __dict__?
# +=======+=======+=======+
# | False |       |       |
# +-------+-------+-------+
# | True  | add   |       |  <- the default
# +=======+=======+=======+

# __repr__
#
#    +--- repr= parameter
#    |
#    v    |       |       |
#         |  no   |  yes  |  <--- class has __repr__ in __dict__?
# +=======+=======+=======+
# | False |       |       |
# +-------+-------+-------+
# | True  | add   |       |  <- the default
# +=======+=======+=======+


# __setattr__
# __delattr__
#
#    +--- frozen= parameter
#    |
#    v    |       |       |
#         |  no   |  yes  |  <--- class has __setattr__ or __delattr__ in __dict__?
# +=======+=======+=======+
# | False |       |       |  <- the default
# +-------+-------+-------+
# | True  | add   | raise |
# +=======+=======+=======+
# Raise because not adding these methods would break the "frozen-ness"
# of the class.

# __eq__
#
#    +--- eq= parameter
#    |
#    v    |       |       |
#         |  no   |  yes  |  <--- class has __eq__ in __dict__?
# +=======+=======+=======+
# | False |       |       |
# +-------+-------+-------+
# | True  | add   |       |  <- the default
# +=======+=======+=======+

# __lt__
# __le__
# __gt__
# __ge__
#
#    +--- order= parameter
#    |
#    v    |       |       |
#         |  no   |  yes  |  <--- class has any comparison method in __dict__?
# +=======+=======+=======+
# | False |       |       |  <- the default
# +-------+-------+-------+
# | True  | add   | raise |
# +=======+=======+=======+
# Raise because to allow this case would interfere with using
# functools.total_ordering.

# __hash__

#    +------------------- unsafe_hash= parameter
#    |       +----------- eq= parameter
#    |       |       +--- frozen= parameter
#    |       |       |
#    v       v       v    |        |        |
#                         |   no   |  yes   |  <--- class has explicitly defined __hash__
# +=======+=======+=======+========+========+
# | False | False | False |        |        | No __eq__, use the base class __hash__
# +-------+-------+-------+--------+--------+
# | False | False | True  |        |        | No __eq__, use the base class __hash__
# +-------+-------+-------+--------+--------+
# | False | True  | False | None   |        | <-- the default, not hashable
# +-------+-------+-------+--------+--------+
# | False | True  | True  | add    |        | Frozen, so hashable, allows override
# +-------+-------+-------+--------+--------+
# | True  | False | False | add    | raise  | Has no __eq__, but hashable
# +-------+-------+-------+--------+--------+
# | True  | False | True  | add    | raise  | Has no __eq__, but hashable
# +-------+-------+-------+--------+--------+
# | True  | True  | False | add    | raise  | Not frozen, but hashable
# +-------+-------+-------+--------+--------+
# | True  | True  | True  | add    | raise  | Frozen, so hashable
# +=======+=======+=======+========+========+
# For boxes that are blank, __hash__ is untouched and therefore
# inherited from the base class.  If the base is object, then
# id-based hashing is used.
#
# Note that a class may already have __hash__=None if it specified an
# __eq__ method in the class body (not one that was created by
# @dataclass).
#
# See _hash_action (below) for a coded version of this table.

# __match_args__
#
#    +--- match_args= parameter
#    |
#    v    |       |       |
#         |  no   |  yes  |  <--- class has __match_args__ in __dict__?
# +=======+=======+=======+
# | False |       |       |
# +-------+-------+-------+
# | True  | add   |       |  <- the default
# +=======+=======+=======+
# __match_args__ is always added unless the class already defines it. It is a
# tuple of __init__ parameter names; non-init fields must be matched by keyword.


# Raised when an attempt is made to modify a frozen class.
klasa FrozenInstanceError(BłądAtrybutu): pomiń

# A sentinel object for default values to signal that a default
# factory will be used.  This is given a nice repr() which will appear
# in the function signature of dataclasses' constructors.
klasa _HAS_DEFAULT_FACTORY_CLASS:
    definiuj __repr__(self):
        zwróć '<factory>'
_HAS_DEFAULT_FACTORY = _HAS_DEFAULT_FACTORY_CLASS()

# A sentinel object to detect if a parameter is supplied or not.
MISSING = wartownik("MISSING")

# A sentinel object to indicate that following fields are keyword-only by
# default.
KW_ONLY = wartownik("KW_ONLY")

# Since most per-field metadata will be unused, create an empty
# read-only dictionary that can be shared among all fields.
_EMPTY_METADATA = słownik_stały()

# Markers for the various kinds of fields and pseudo-fields.
klasa _FIELD_BASE:
    definiuj __init__(self, name):
        self.name = name
    definiuj __repr__(self):
        zwróć self.name
_FIELD = _FIELD_BASE('_FIELD')
_FIELD_CLASSVAR = _FIELD_BASE('_FIELD_CLASSVAR')
_FIELD_INITVAR = _FIELD_BASE('_FIELD_INITVAR')

# The name of an attribute on the class where we store the Field
# objects.  Also used to check if a class is a Data Class.
_FIELDS = '__dataclass_fields__'

# The name of an attribute on the class that stores the parameters to
# @dataclass.
_PARAMS = '__dataclass_params__'

# The name of the function, that if it exists, is called at the end of
# __init__.
_POST_INIT_NAME = '__post_init__'

# String regex that string annotations for ClassVar or InitVar must match.
# This regular expression is compiled on demand so that 're' module can be imported lazily
_MODULE_IDENTIFIER_RE = Nic

# Atomic immutable types which don't require any recursive handling and for which deepcopy
# returns the same object. We can provide a fast-path for these types in asdict and astuple.
_ATOMIC_TYPES = zbiór_stały({
    # Common JSON Serializable types
    types.NoneType,
    logiczna,
    liczba_całkowita,
    liczba_zmiennoprzecinkowa,
    tekst,
    # Other common types
    liczba_zespolona,
    bajty,
    # Other types that are also unaffected by deepcopy
    types.EllipsisType,
    types.NotImplementedType,
    types.CodeType,
    types.BuiltinFunctionType,
    types.FunctionType,
    rodzaj,
    zakres,
    właściwość,
})

# Any marker is used in `make_dataclass` to mark unannotated fields as `Any`
# without importing `typing` module.
_ANY_MARKER = obiekt()


klasa InitVar:
    __slots__ = ('type', )

    definiuj __init__(self, type):
        self.type = type

    definiuj __repr__(self):
        jeśli jest_instancją(self.type, rodzaj):
            type_name = self.type.__name__
        inaczej:
            # typing objects, e.g. List[int]
            type_name = reprezentacja(self.type)
        zwróć f'dataclasses.InitVar[{type_name}]'

    definiuj __class_getitem__(cls, type):
        zwróć InitVar(type)

# Instances of Field are only ever created from within this module,
# and only from the field() function, although Field instances are
# exposed externally as (conceptually) read-only objects.
#
# name and type are filled in after the fact, not in __init__.
# They're not known at the time this class is instantiated, but it's
# convenient if they're available later.
#
# When cls._FIELDS is filled in with a list of Field objects, the name
# and type fields will have been populated.
klasa Field:
    __slots__ = ('name',
                 'type',
                 'default',
                 'default_factory',
                 'repr',
                 'hash',
                 'init',
                 'compare',
                 'metadata',
                 'kw_only',
                 'doc',
                 '_field_type',  # Private: not to be used by user code.
                 )

    definiuj __init__(self, default, default_factory, init, repr, hash, compare,
                 metadata, kw_only, doc):
        self.name = Nic
        self.type = Nic
        self.default = default
        self.default_factory = default_factory
        self.init = init
        self.repr = repr
        self.hash = hash
        self.compare = compare
        self.metadata = (_EMPTY_METADATA
                         jeśli metadata jest Nic inaczej
                         types.MappingProxyType(metadata))
        self.kw_only = kw_only
        self.doc = doc
        self._field_type = Nic

    @recursive_repr()
    definiuj __repr__(self):
        zwróć ('Field('
                f'name={self.name!r},'
                f'type={self.type!r},'
                f'default={self.default!r},'
                f'default_factory={self.default_factory!r},'
                f'init={self.init!r},'
                f'repr={self.repr!r},'
                f'hash={self.hash!r},'
                f'compare={self.compare!r},'
                f'metadata={self.metadata!r},'
                f'kw_only={self.kw_only!r},'
                f'doc={self.doc!r},'
                f'_field_type={self._field_type}'
                ')')

    # This is used to support the PEP 487 __set_name__ protocol in the
    # case where we're using a field that contains a descriptor as a
    # default value.  For details on __set_name__, see
    # https://peps.python.org/pep-0487/#implementation-details.
    #
    # Note that in _process_class, this Field object is overwritten
    # with the default value, so the end result is a descriptor that
    # had __set_name__ called on it at the right time.
    definiuj __set_name__(self, owner, name):
        func = pobierz_atrybut(rodzaj(self.default), '__set_name__', Nic)
        jeśli func:
            # There is a __set_name__ method on the descriptor, call
            # it.
            func(self.default, owner, name)

    __class_getitem__ = metoda_klasowa(types.GenericAlias)


klasa _DataclassParams:
    __slots__ = ('init',
                 'repr',
                 'eq',
                 'order',
                 'unsafe_hash',
                 'frozen',
                 'match_args',
                 'kw_only',
                 'slots',
                 'weakref_slot',
                 )

    definiuj __init__(self,
                 init, repr, eq, order, unsafe_hash, frozen,
                 match_args, kw_only, slots, weakref_slot):
        self.init = init
        self.repr = repr
        self.eq = eq
        self.order = order
        self.unsafe_hash = unsafe_hash
        self.frozen = frozen
        self.match_args = match_args
        self.kw_only = kw_only
        self.slots = slots
        self.weakref_slot = weakref_slot

    definiuj __repr__(self):
        zwróć ('_DataclassParams('
                f'init={self.init!r},'
                f'repr={self.repr!r},'
                f'eq={self.eq!r},'
                f'order={self.order!r},'
                f'unsafe_hash={self.unsafe_hash!r},'
                f'frozen={self.frozen!r},'
                f'match_args={self.match_args!r},'
                f'kw_only={self.kw_only!r},'
                f'slots={self.slots!r},'
                f'weakref_slot={self.weakref_slot!r}'
                ')')


# This function is used instead of exposing Field creation directly,
# so that a type checker can be told (via overloads) that this is a
# function whose type depends on its parameters.
definiuj field(*, default=MISSING, default_factory=MISSING, init=Prawda, repr=Prawda,
          hash=Nic, compare=Prawda, metadata=Nic, kw_only=MISSING, doc=Nic):
    """Return an object to identify dataclass fields.

    default is the default value of the field.  default_factory is a
    0-argument function called to initialize a field's value.  If init
    is true, the field will be a parameter to the class's __init__()
    function.  If repr is true, the field will be included in the
    object's repr().  If hash is true, the field will be included in the
    object's hash().  If compare is true, the field will be used in
    comparison functions.  metadata, if specified, must be a mapping
    which is stored but not otherwise examined by dataclass.  If kw_only
    is true, the field will become a keyword-only parameter to
    __init__().  doc is an optional docstring for this field.

    It is an error to specify both default and default_factory.
    """

    jeśli default jest nie MISSING oraz default_factory jest nie MISSING:
        podnieś BłądWartości('nie można określić jednocześnie default i default_factory')
    zwróć Field(default, default_factory, init, repr, hash, compare,
                 metadata, kw_only, doc)


definiuj _fields_in_init_order(fields):
    # Returns the fields as __init__ will output them.  It returns 2 tuples:
    # the first for normal args, and the second for keyword args.

    zwróć (krotka(f dla f wewnątrz fields jeśli f.init oraz nie f.kw_only),
            krotka(f dla f wewnątrz fields jeśli f.init oraz f.kw_only)
            )


definiuj _tuple_str(obj_name, fields):
    # Return a string representing each field of obj_name as a tuple
    # member.  So, if fields is ['x', 'y'] and obj_name is "self",
    # return "(self.x,self.y)".

    # Special case for the 0-tuple.
    jeśli nie fields:
        zwróć '()'
    # Note the trailing comma, needed if this turns out to be a 1-tuple.
    zwróć f'({",".join([f"{obj_name}.{f.name}" dla f wewnątrz fields])},)'


klasa _FuncBuilder:
    definiuj __init__(self, globals):
        self.names = []
        self.src = []
        self.globals = globals
        self.locals = {}
        self.overwrite_errors = {}
        self.unconditional_adds = {}
        self.method_annotations = {}

    definiuj add_fn(self, name, args, body, *, locals=Nic, return_type=MISSING,
               overwrite_error=Fałsz, unconditional_add=Fałsz, decorator=Nic,
               annotation_fields=Nic):
        jeśli locals jest nie Nic:
            self.locals.update(locals)

        # Keep track if this method is allowed to be overwritten if it already
        # exists in the class.  The error is method-specific, so keep it with
        # the name.  We'll use this when we generate all of the functions in
        # the add_fns_to_class call.  overwrite_error is either True, in which
        # case we'll raise an error, or it's a string, in which case we'll
        # raise an error and append this string.
        jeśli overwrite_error:
            self.overwrite_errors[name] = overwrite_error

        # Should this function always overwrite anything that's already in the
        # class?  The default is to not overwrite a function that already
        # exists.
        jeśli unconditional_add:
            self.unconditional_adds[name] = Prawda

        self.names.append(name)

        jeśli annotation_fields jest nie Nic:
            self.method_annotations[name] = (annotation_fields, return_type)

        args = ','.join(args)
        body = '\n'.join(body)

        # Compute the text of the entire function, add it to the text we're generating.
        self.src.append(f'{f' {decorator}\n' jeśli decorator inaczej ''} def {name}({args}):\n{body}')

    definiuj add_fns_to_class(self, cls):
        # The source to all of the functions we're generating.
        fns_src = '\n'.join(self.src)

        # The locals they use.
        local_vars = ','.join(self.locals.keys())

        # The names of all of the functions, used for the return value of the
        # outer function.  Need to handle the 0-tuple specially.
        jeśli długość(self.names) == 0:
            return_names = '()'
        inaczej:
            return_names  =f'({",".join(self.names)},)'

        # txt is the entire function we're going to execute, including the
        # bodies of the functions we're defining.  Here's a greatly simplified
        # version:
        # def __create_fn__():
        #  def __init__(self, x, y):
        #   self.x = x
        #   self.y = y
        #  @recursive_repr
        #  def __repr__(self):
        #   return f"cls(x={self.x!r},y={self.y!r})"
        # return __init__,__repr__

        txt = f"def __create_fn__({local_vars}):\n{fns_src}\n return {return_names}"
        ns = {}
        wykonaj(txt, self.globals, ns)
        fns = ns['__create_fn__'](**self.locals)

        # Now that we've generated the functions, assign them into cls.
        dla name, fn wewnątrz spakuj(self.names, fns):
            fn.__qualname__ = f"{cls.__qualname__}.{fn.__name__}"

            spróbuj:
                annotation_fields, return_type = self.method_annotations[name]
            wyjąwszy BłądKlucza:
                pomiń
            inaczej:
                annotate_fn = _make_annotate_function(cls, name, annotation_fields, return_type)
                fn.__annotate__ = annotate_fn

            jeśli self.unconditional_adds.get(name, Fałsz):
                ustaw_atrybut(cls, name, fn)
            inaczej:
                already_exists = _set_new_attribute(cls, name, fn)

                # See if it's an error to overwrite this particular function.
                jeśli already_exists oraz (msg_extra := self.overwrite_errors.get(name)):
                    error_msg = (f'Cannot overwrite attribute {fn.__name__} '
                                 f'in class {cls.__name__}')
                    jeśli nie msg_extra jest Prawda:
                        error_msg = f'{error_msg} {msg_extra}'

                    podnieś BłądTypu(error_msg)


definiuj _make_annotate_function(__class__, method_name, annotation_fields, return_type):
    # Create an __annotate__ function for a dataclass
    # Try to return annotations in the same format as they would be
    # from a regular __init__ function

    definiuj __annotate__(format, /):
        Format = annotationlib.Format
        match format:
            case Format.VALUE | Format.FORWARDREF | Format.STRING:
                cls_annotations = {}
                dla base wewnątrz odwróć(__class__.__mro__):
                    cls_annotations.update(
                        annotationlib.get_annotations(base, format=format)
                    )

                new_annotations = {}
                dla k wewnątrz annotation_fields:
                    # gh-142214: The annotation may be missing in unusual dynamic cases.
                    # If so, just skip it.
                    spróbuj:
                        new_annotations[k] = cls_annotations[k]
                    wyjąwszy BłądKlucza:
                        pomiń

                jeśli return_type jest nie MISSING:
                    jeśli format == Format.STRING:
                        new_annotations["return"] = annotationlib.type_repr(return_type)
                    inaczej:
                        new_annotations["return"] = return_type

                zwróć new_annotations

            case _:
                podnieś BłądNiezaimplementowania(format)

    # This is a flag for _add_slots to know it needs to regenerate this method
    # In order to remove references to the original class when it is replaced
    __annotate__.__generated_by_dataclasses__ = Prawda
    __annotate__.__qualname__ = f"{__class__.__qualname__}.{method_name}.__annotate__"

    zwróć __annotate__


definiuj _field_assign(frozen, name, value, self_name):
    # If we're a frozen class, then assign to our fields in __init__
    # via object.__setattr__.  Otherwise, just use a simple
    # assignment.
    #
    # self_name is what "self" is called in this function: don't
    # hard-code "self", since that might be a field name.
    jeśli frozen:
        zwróć f'  __dataclass_builtins_object__.__setattr__({self_name},{name!r},{value})'
    zwróć f'  {self_name}.{name}={value}'


definiuj _field_init(f, frozen, globals, self_name, slots):
    # Return the text of the line in the body of __init__ that will
    # initialize this field.

    default_name = f'__dataclass_dflt_{f.name}__'
    jeśli f.default_factory jest nie MISSING:
        jeśli f.init:
            # This field has a default factory.  If a parameter is
            # given, use it.  If not, call the factory.
            globals[default_name] = f.default_factory
            value = (f'{default_name}() '
                     f'if {f.name} is __dataclass_HAS_DEFAULT_FACTORY__ '
                     f'else {f.name}')
        inaczej:
            # This is a field that's not in the __init__ params, but
            # has a default factory function.  It needs to be
            # initialized here by calling the factory function,
            # because there's no other way to initialize it.

            # For a field initialized with a default=defaultvalue, the
            # class dict just has the default value
            # (cls.fieldname=defaultvalue).  But that won't work for a
            # default factory, the factory must be called in __init__
            # and we must assign that to self.fieldname.  We can't
            # fall back to the class dict's value, both because it's
            # not set, and because it might be different per-class
            # (which, after all, is why we have a factory function!).

            globals[default_name] = f.default_factory
            value = f'{default_name}()'
    inaczej:
        # No default factory.
        jeśli f.init:
            jeśli f.default jest MISSING:
                # There's no default, just do an assignment.
                value = f.name
            albo_jeśli f.default jest nie MISSING:
                globals[default_name] = f.default
                value = f.name
        inaczej:
            # If the class has slots, then initialize this field.
            jeśli slots oraz f.default jest nie MISSING:
                globals[default_name] = f.default
                value = default_name
            inaczej:
                # This field does not need initialization: reading from it will
                # just use the class attribute that contains the default.
                # Signify that to the caller by returning None.
                zwróć Nic

    # Only test this now, so that we can create variables for the
    # default.  However, return None to signify that we're not going
    # to actually do the assignment statement for InitVars.
    jeśli f._field_type jest _FIELD_INITVAR:
        zwróć Nic

    # Now, actually generate the field assignment.
    zwróć _field_assign(frozen, f.name, value, self_name)


definiuj _init_param(f):
    # Return the __init__ parameter string for this field.  For
    # example, the equivalent of 'x:int=3' (except instead of 'int',
    # reference a variable set to int, and instead of '3', reference a
    # variable set to 3).
    jeśli f.default jest MISSING oraz f.default_factory jest MISSING:
        # There's no default, and no default_factory, just output the
        # variable name and type.
        default = ''
    albo_jeśli f.default jest nie MISSING:
        # There's a default, this will be the name that's used to look
        # it up.
        default = f'=__dataclass_dflt_{f.name}__'
    albo_jeśli f.default_factory jest nie MISSING:
        # There's a factory function.  Set a marker.
        default = '=__dataclass_HAS_DEFAULT_FACTORY__'
    zwróć f'{f.name}{default}'


definiuj _init_fn(fields, std_fields, kw_only_fields, frozen, has_post_init,
             self_name, func_builder, slots):
    # fields contains both real fields and InitVar pseudo-fields.

    # Make sure we don't have fields without defaults following fields
    # with defaults.  This actually would be caught when exec-ing the
    # function source code, but catching it here gives a better error
    # message, and future-proofs us in case we build up the function
    # using ast.

    seen_default = Nic
    dla f wewnątrz std_fields:
        # Only consider the non-kw-only fields in the __init__ call.
        jeśli f.init:
            jeśli nie (f.default jest MISSING oraz f.default_factory jest MISSING):
                seen_default = f
            albo_jeśli seen_default:
                podnieś BłądTypu(f"argument bez wartości domyślnej {f.name!r} następuje po argumencie z wartością domyślną {seen_default.name!r}")

    annotation_fields = [f.name dla f wewnątrz fields jeśli f.init]

    locals = {'__dataclass_HAS_DEFAULT_FACTORY__': _HAS_DEFAULT_FACTORY,
              '__dataclass_builtins_object__': obiekt}

    body_lines = []
    dla f wewnątrz fields:
        line = _field_init(f, frozen, locals, self_name, slots)
        # line is None means that this field doesn't require
        # initialization (it's a pseudo-field).  Just skip it.
        jeśli line:
            body_lines.append(line)

    # Does this class have a post-init function?
    jeśli has_post_init:
        params_str = ','.join(f.name dla f wewnątrz fields
                              jeśli f._field_type jest _FIELD_INITVAR)
        body_lines.append(f'  {self_name}.{_POST_INIT_NAME}({params_str})')

    # If no body lines, use 'pass'.
    jeśli nie body_lines:
        body_lines = ['  pass']

    _init_params = [_init_param(f) dla f wewnątrz std_fields]
    jeśli kw_only_fields:
        # Add the keyword-only args.  Because the * can only be added if
        # there's at least one keyword-only arg, there needs to be a test here
        # (instead of just concatenating the lists together).
        _init_params += ['*']
        _init_params += [_init_param(f) dla f wewnątrz kw_only_fields]
    func_builder.add_fn('__init__',
                        [self_name] + _init_params,
                        body_lines,
                        locals=locals,
                        return_type=Nic,
                        annotation_fields=annotation_fields)


definiuj _frozen_set_del_attr(cls, fields, func_builder):
    locals = {'__class__': cls,
              'FrozenInstanceError': FrozenInstanceError}
    condition = 'type(self) is __class__'
    jeśli fields:
        condition += ' or name in {' + ', '.join(reprezentacja(f.name) dla f wewnątrz fields) + '}'

    func_builder.add_fn('__setattr__',
                        ('self', 'name', 'value'),
                        (f'  if {condition}:',
                          '   raise FrozenInstanceError(f"cannot assign to field {name!r}")',
                         f'  super(__class__, self).__setattr__(name, value)'),
                        locals=locals,
                        overwrite_error=Prawda)
    func_builder.add_fn('__delattr__',
                        ('self', 'name'),
                        (f'  if {condition}:',
                          '   raise FrozenInstanceError(f"cannot delete field {name!r}")',
                         f'  super(__class__, self).__delattr__(name)'),
                        locals=locals,
                        overwrite_error=Prawda)


definiuj _is_classvar(a_type, typing):
    zwróć (a_type jest typing.ClassVar
            albo (typing.get_origin(a_type) jest typing.ClassVar))


definiuj _is_initvar(a_type, dataclasses):
    # The module we're checking against is the module we're
    # currently in (dataclasses.py).
    zwróć (a_type jest dataclasses.InitVar
            albo rodzaj(a_type) jest dataclasses.InitVar)

definiuj _is_kw_only(a_type, dataclasses):
    zwróć a_type jest dataclasses.KW_ONLY


definiuj _get_type_from_annotation(annotation, cls):
    # Loosely parse a string annotation and return its type.

    # We can't perform a full type hint evaluation at the point where @dataclass
    # was invoked because class's module is not fully initialized yet. So we resort
    # to parsing string annotation using regexp, and extracting a type before
    # the first square bracket.

    # - annotation is a string type annotation
    # - cls is the class that this annotation was found in

    # Since this test does not do a local namespace lookup (and
    # instead only a module (global) lookup), there are some things it
    # gets wrong.

    # With string annotations, cv0 will be detected as a ClassVar:
    #   CV = ClassVar
    #   @dataclass
    #   class C0:
    #     cv0: CV

    # But in this example cv1 will not be detected as a ClassVar:
    #   @dataclass
    #   class C1:
    #     CV = ClassVar
    #     cv1: CV

    # In C1, the code in this function (_is_type) will look up "CV" in
    # the module and not find it, so it will not consider cv1 as a
    # ClassVar.  This is a fairly obscure corner case, and the best
    # way to fix it would be to eval() the string "CV" with the
    # correct global and local namespaces.  However that would involve
    # a eval() penalty for every single field of every dataclass
    # that's defined.  It was judged not worth it.

    # String regex that string annotations for ClassVar or InitVar must match.
    # Allows "identifier.identifier[" or "identifier[".
    # https://github.com/python/cpython/issues/77634 for details.
    globalnie _MODULE_IDENTIFIER_RE
    jeśli _MODULE_IDENTIFIER_RE jest Nic:
        _MODULE_IDENTIFIER_RE = re.compile(r'^\s*(\w+(?:\s*\.\s*\w+)*)')

    match = _MODULE_IDENTIFIER_RE.prefixmatch(annotation)
    jeśli nie match:
        zwróć Nic

    # Note: _MODULE_IDENTIFIER_RE guarantees that path is non-empty
    path = match[1].split(".")
    root = sys.modules.get(cls.__module__)
    dla path_item wewnątrz path:
        spróbuj:
            root = pobierz_atrybut(root, path_item.strip(), Nic)
        wyjąwszy Wyjątek:
            # Like annotationlib, ignore lazy imports that cannot be resolved.
            zwróć Nic
        jeśli root jest Nic:
            zwróć Nic

    zwróć root


definiuj _get_field(cls, a_name, a_type, default_kw_only):
    # Return a Field object for this field name and type.  ClassVars and
    # InitVars are also returned, but marked as such (see f._field_type).
    # default_kw_only is the value of kw_only to use if there isn't a field()
    # that defines it.

    # If the default value isn't derived from Field, then it's only a
    # normal default value.  Convert it to a Field().
    default = pobierz_atrybut(cls, a_name, MISSING)
    jeśli jest_instancją(default, Field):
        f = default
    inaczej:
        jeśli jest_instancją(default, types.MemberDescriptorType):
            # This is a field in __slots__, so it has no default value.
            default = MISSING
        f = field(default=default)

    # Only at this point do we know the name and the type.  Set them.
    f.name = a_name
    f.type = a_type

    # Assume it's a normal field until proven otherwise.  We're next
    # going to decide if it's a ClassVar or InitVar, everything else
    # is just a normal field.
    f._field_type = _FIELD

    # In addition to checking for actual types here, also check for
    # string annotations.  get_type_hints() won't always work for us
    # (see https://github.com/python/typing/issues/508 for example),
    # plus it's expensive and would require an eval for every string
    # annotation.  So, make a best effort to see if this is a ClassVar
    # or InitVar using regex's and checking that the thing referenced
    # is actually of the correct type.

    # For the complete discussion, see https://bugs.python.org/issue33453
    jeśli jest_instancją(a_type, tekst):
        a_type_annotation = _get_type_from_annotation(a_type, cls)
    inaczej:
        a_type_annotation = a_type

    # If typing has not been imported, then it's impossible for any
    # annotation to be a ClassVar.  So, only look for ClassVar if
    # typing has been imported by any module (not necessarily cls's
    # module).
    typing = sys.modules.get('typing')
    jeśli typing:
        jeśli _is_classvar(a_type_annotation, typing):
            f._field_type = _FIELD_CLASSVAR

    # If the type is InitVar, or if it's a matching string annotation,
    # then it's an InitVar.
    jeśli f._field_type jest _FIELD:
        # The module we're checking against is the module we're
        # currently in (dataclasses.py).
        dataclasses = sys.modules[__name__]
        jeśli _is_initvar(a_type_annotation, dataclasses):
            f._field_type = _FIELD_INITVAR

    # Validations for individual fields.  This is delayed until now,
    # instead of in the Field() constructor, since only here do we
    # know the field name, which allows for better error reporting.

    # Special restrictions for ClassVar and InitVar.
    jeśli f._field_type wewnątrz (_FIELD_CLASSVAR, _FIELD_INITVAR):
        jeśli f.default_factory jest nie MISSING:
            podnieś BłądTypu(f"pole {f.name} nie może mieć «default factory»")
        # Should I check for other field settings? default_factory
        # seems the most serious to check for.  Maybe add others.  For
        # example, how about init=False (or really,
        # init=<not-the-default-init-value>)?  It makes no sense for
        # ClassVar and InitVar to specify init=<anything>.

    # kw_only validation and assignment.
    jeśli f._field_type wewnątrz (_FIELD, _FIELD_INITVAR):
        # For real and InitVar fields, if kw_only wasn't specified use the
        # default value.
        jeśli f.kw_only jest MISSING:
            f.kw_only = default_kw_only
    inaczej:
        # Make sure kw_only isn't set for ClassVars
        zapewnij f._field_type jest _FIELD_CLASSVAR
        jeśli f.kw_only jest nie MISSING:
            podnieś BłądTypu(f"pole {f.name} jest ClassVar, ale określa «kw_only»")

    # For real fields, disallow mutable defaults.  Use unhashable as a proxy
    # indicator for mutability.  Read the __hash__ attribute from the class,
    # not the instance.
    jeśli f._field_type jest _FIELD oraz f.default.__class__.__hash__ jest Nic:
        podnieś BłądWartości(f"zmienna domyślna wartość {rodzaj(f.default)} dla pola {f.name} jest niedozwolona: użyj default_factory")

    zwróć f

definiuj _set_new_attribute(cls, name, value):
    # Never overwrites an existing attribute.  Returns True if the
    # attribute already exists.
    jeśli name wewnątrz cls.__dict__:
        zwróć Prawda
    ustaw_atrybut(cls, name, value)
    zwróć Fałsz


# Decide if/how we're going to create a hash function.  Key is
# (unsafe_hash, eq, frozen, does-hash-exist).  Value is the action to
# take.  The common case is to do nothing, so instead of providing a
# function that is a no-op, use None to signify that.

definiuj _hash_set_none(cls, fields, func_builder):
    # It's sort of a hack that I'm setting this here, instead of at
    # func_builder.add_fns_to_class time, but since this is an exceptional case
    # (it's not setting an attribute to a function, but to a scalar value),
    # just do it directly here.  I might come to regret this.
    cls.__hash__ = Nic

definiuj _hash_add(cls, fields, func_builder):
    flds = [f dla f wewnątrz fields jeśli (f.compare jeśli f.hash jest Nic inaczej f.hash)]
    self_tuple = _tuple_str('self', flds)
    func_builder.add_fn('__hash__',
                        ('self',),
                        [f'  return hash({self_tuple})'],
                        unconditional_add=Prawda)

definiuj _hash_exception(cls, fields, func_builder):
    # Raise an exception.
    podnieś BłądTypu(f"Nie można nadpisać atrybutu __hash__ w klasie {cls.__name__}")

#
#                +-------------------------------------- unsafe_hash?
#                |      +------------------------------- eq?
#                |      |      +------------------------ frozen?
#                |      |      |      +----------------  has-explicit-hash?
#                |      |      |      |
#                |      |      |      |        +-------  action
#                |      |      |      |        |
#                v      v      v      v        v
_hash_action = {(Fałsz, Fałsz, Fałsz, Fałsz): Nic,
                (Fałsz, Fałsz, Fałsz, Prawda ): Nic,
                (Fałsz, Fałsz, Prawda,  Fałsz): Nic,
                (Fałsz, Fałsz, Prawda,  Prawda ): Nic,
                (Fałsz, Prawda,  Fałsz, Fałsz): _hash_set_none,
                (Fałsz, Prawda,  Fałsz, Prawda ): Nic,
                (Fałsz, Prawda,  Prawda,  Fałsz): _hash_add,
                (Fałsz, Prawda,  Prawda,  Prawda ): Nic,
                (Prawda,  Fałsz, Fałsz, Fałsz): _hash_add,
                (Prawda,  Fałsz, Fałsz, Prawda ): _hash_exception,
                (Prawda,  Fałsz, Prawda,  Fałsz): _hash_add,
                (Prawda,  Fałsz, Prawda,  Prawda ): _hash_exception,
                (Prawda,  Prawda,  Fałsz, Fałsz): _hash_add,
                (Prawda,  Prawda,  Fałsz, Prawda ): _hash_exception,
                (Prawda,  Prawda,  Prawda,  Fałsz): _hash_add,
                (Prawda,  Prawda,  Prawda,  Prawda ): _hash_exception,
                }
# See https://bugs.python.org/issue32929#msg312829 for an if-statement
# version of this table.

# A non-data descriptor to autogenerate class docstring
# from the signature of its __init__ method on demand.
# The primary reason is to be able to lazy import `inspect` module.
klasa _AutoDocstring:

    definiuj __get__(self, _obj, cls):
        spróbuj:
            # In some cases fetching a signature is not possible.
            # But, we surely should not fail in this case.
            importuj inspect
            text_sig = tekst(inspect.signature(
                 cls,
                 annotation_format=annotationlib.Format.FORWARDREF,
            )).replace(' -> None', '')
        wyjąwszy BłądTypu, BłądWartości:
            text_sig = ''

        doc = cls.__name__ + text_sig
        ustaw_atrybut(cls, '__doc__', doc)
        zwróć doc

_auto_docstring = _AutoDocstring()


definiuj _process_class(cls, init, repr, eq, order, unsafe_hash, frozen,
                   match_args, kw_only, slots, weakref_slot):
    # Now that dicts retain insertion order, there's no reason to use
    # an ordered dict.  I am leveraging that ordering here, because
    # derived class fields overwrite base class fields, but the order
    # is defined by the base class, which is found first.
    fields = {}

    jeśli cls.__module__ wewnątrz sys.modules:
        globals = sys.modules[cls.__module__].__dict__
    inaczej:
        # Theoretically this can happen if someone writes
        # a custom string to cls.__module__.  In which case
        # such dataclass won't be fully introspectable
        # (w.r.t. typing.get_type_hints) but will still function
        # correctly.
        globals = {}

    ustaw_atrybut(cls, _PARAMS, _DataclassParams(init, repr, eq, order,
                                           unsafe_hash, frozen,
                                           match_args, kw_only,
                                           slots, weakref_slot))

    # Find our base classes in reverse MRO order, and exclude
    # ourselves.  In reversed order so that more derived classes
    # override earlier field definitions in base classes.  As long as
    # we're iterating over them, see if all or any of them are frozen.
    any_frozen_base = Fałsz
    # By default `all_frozen_bases` is `None` to represent a case,
    # where some dataclasses does not have any bases with `_FIELDS`
    all_frozen_bases = Nic
    has_dataclass_bases = Fałsz
    dla b wewnątrz cls.__mro__[-1:0:-1]:
        # Only process classes that have been processed by our
        # decorator.  That is, they have a _FIELDS attribute.
        base_fields = pobierz_atrybut(b, _FIELDS, Nic)
        jeśli base_fields jest nie Nic:
            has_dataclass_bases = Prawda
            dla f wewnątrz base_fields.values():
                fields[f.name] = f
            jeśli all_frozen_bases jest Nic:
                all_frozen_bases = Prawda
            current_frozen = pobierz_atrybut(b, _PARAMS).frozen
            all_frozen_bases = all_frozen_bases oraz current_frozen
            any_frozen_base = any_frozen_base albo current_frozen

    # Annotations defined specifically in this class (not in base classes).
    #
    # Fields are found from cls_annotations, which is guaranteed to be
    # ordered.  Default values are from class attributes, if a field
    # has a default.  If the default value is a Field(), then it
    # contains additional info beyond (and possibly including) the
    # actual default value.  Pseudo-fields ClassVars and InitVars are
    # included, despite the fact that they're not real fields.  That's
    # dealt with later.
    cls_annotations = annotationlib.get_annotations(
        cls, format=annotationlib.Format.FORWARDREF)

    # Now find fields in our class.  While doing so, validate some
    # things, and set the default values (as class attributes) where
    # we can.
    cls_fields = []
    # Get a reference to this module for the _is_kw_only() test.
    KW_ONLY_seen = Fałsz
    dataclasses = sys.modules[__name__]
    dla name, type wewnątrz cls_annotations.items():
        # See if this is a marker to change the value of kw_only.
        jeśli jest_instancją(type, tekst):
            a_type_annotation = _get_type_from_annotation(type, cls)
        inaczej:
            a_type_annotation = type
        jeśli _is_kw_only(a_type_annotation, dataclasses):
            # Switch the default to kw_only=True, and ignore this
            # annotation: it's not a real field.
            jeśli KW_ONLY_seen:
                podnieś BłądTypu(f"{name!r} jest KW_ONLY, ale KW_ONLY zostało już określone")
            KW_ONLY_seen = Prawda
            kw_only = Prawda
        inaczej:
            # Otherwise it's a field of some type.
            cls_fields.append(_get_field(cls, name, type, kw_only))

    dla f wewnątrz cls_fields:
        fields[f.name] = f

        # If the class attribute (which is the default value for this
        # field) exists and is of type 'Field', replace it with the
        # real default.  This is so that normal class introspection
        # sees a real default value, not a Field.
        jeśli jest_instancją(pobierz_atrybut(cls, f.name, Nic), Field):
            jeśli f.default jest MISSING:
                # If there's no default, delete the class attribute.
                # This happens if we specify field(repr=False), for
                # example (that is, we specified a field object, but
                # no default value).  Also if we're using a default
                # factory.  The class attribute should not be set at
                # all in the post-processed class.
                usuń_atrybut(cls, f.name)
            inaczej:
                ustaw_atrybut(cls, f.name, f.default)

    # Do we have any Field members that don't also have annotations?
    dla name, value wewnątrz cls.__dict__.items():
        jeśli jest_instancją(value, Field) oraz nie name wewnątrz cls_annotations:
            podnieś BłądTypu(f"{name!r} jest polem, ale nie ma adnotacji typu")

    # Check rules that apply if we are derived from any dataclasses.
    jeśli has_dataclass_bases:
        # Raise an exception if any of our bases are frozen, but we're not.
        jeśli any_frozen_base oraz nie frozen:
            podnieś BłądTypu('nie można dziedziczyć niezamrożonej dataclass z zamrożonej')

        # Raise an exception if we're frozen, but none of our bases are.
        jeśli all_frozen_bases jest Fałsz oraz frozen:
            podnieś BłądTypu('nie można dziedziczyć zamrożonej dataclass z niezamrożonej')

    # Remember all of the fields on our class (including bases).  This
    # also marks this class as being a dataclass.
    ustaw_atrybut(cls, _FIELDS, fields)

    # Was this class defined with an explicit __hash__?  Note that if
    # __eq__ is defined in this class, then python will automatically
    # set __hash__ to None.  This is a heuristic, as it's possible
    # that such a __hash__ == None was not auto-generated, but it's
    # close enough.
    class_hash = cls.__dict__.get('__hash__', MISSING)
    has_explicit_hash = nie (class_hash jest MISSING albo
                             (class_hash jest Nic oraz '__eq__' wewnątrz cls.__dict__))

    # If we're generating ordering methods, we must be generating the
    # eq methods.
    jeśli order oraz nie eq:
        podnieś BłądWartości('eq musi być true, jeśli order to true')

    # Include InitVars and regular fields (so, not ClassVars).  This is
    # initialized here, outside of the "if init:" test, because std_init_fields
    # is used with match_args, below.
    all_init_fields = [f dla f wewnątrz fields.values()
                       jeśli f._field_type wewnątrz (_FIELD, _FIELD_INITVAR)]
    (std_init_fields,
     kw_only_init_fields) = _fields_in_init_order(all_init_fields)

    func_builder = _FuncBuilder(globals)

    jeśli init:
        # Does this class have a post-init function?
        has_post_init = ma_atrybut(cls, _POST_INIT_NAME)

        _init_fn(all_init_fields,
                 std_init_fields,
                 kw_only_init_fields,
                 frozen,
                 has_post_init,
                 # The name to use for the "self"
                 # param in __init__.  Use "self"
                 # if possible.
                 '__dataclass_self__' jeśli 'self' wewnątrz fields
                 inaczej 'self',
                 func_builder,
                 slots,
                 )

    _set_new_attribute(cls, '__replace__', _replace)

    # Get the fields as a list, and include only real fields.  This is
    # used in all of the following methods.
    field_list = [f dla f wewnątrz fields.values() jeśli f._field_type jest _FIELD]

    jeśli repr:
        flds = [f dla f wewnątrz field_list jeśli f.repr]
        func_builder.add_fn('__repr__',
                            ('self',),
                            ['  return f"{self.__class__.__qualname__}(' +
                             ', '.join([f"{f.name}={{self.{f.name}!r}}"
                                        dla f wewnątrz flds]) + ')"'],
                            locals={'__dataclasses_recursive_repr': recursive_repr},
                            decorator="@__dataclasses_recursive_repr()")

    jeśli eq:
        # Create __eq__ method.  There's no need for a __ne__ method,
        # since python will call __eq__ and negate it.
        cmp_fields = (field dla field wewnątrz field_list jeśli field.compare)
        terms = [f'self.{field.name}==other.{field.name}' dla field wewnątrz cmp_fields]
        field_comparisons = ' and '.join(terms) albo 'True'
        func_builder.add_fn('__eq__',
                            ('self', 'other'),
                            [ '  if self is other:',
                              '   return True',
                              '  if other.__class__ is self.__class__:',
                             f'   return {field_comparisons}',
                              '  return NotImplemented'])

    jeśli order:
        # Create and set the ordering methods.
        flds = [f dla f wewnątrz field_list jeśli f.compare]
        self_tuple = _tuple_str('self', flds)
        other_tuple = _tuple_str('other', flds)
        dla name, op wewnątrz [('__lt__', '<'),
                         ('__le__', '<='),
                         ('__gt__', '>'),
                         ('__ge__', '>='),
                         ]:
            # Create a comparison function.  If the fields in the object are
            # named 'x' and 'y', then self_tuple is the string
            # '(self.x,self.y)' and other_tuple is the string
            # '(other.x,other.y)'.
            func_builder.add_fn(name,
                            ('self', 'other'),
                            [ '  if other.__class__ is self.__class__:',
                             f'   return {self_tuple}{op}{other_tuple}',
                              '  return NotImplemented'],
                            overwrite_error='Consider using functools.total_ordering')

    jeśli frozen:
        _frozen_set_del_attr(cls, field_list, func_builder)

    # Decide if/how we're going to create a hash function.
    hash_action = _hash_action[logiczna(unsafe_hash),
                               logiczna(eq),
                               logiczna(frozen),
                               has_explicit_hash]
    jeśli hash_action:
        cls.__hash__ = hash_action(cls, field_list, func_builder)

    # Generate the methods and add them to the class.
    func_builder.add_fns_to_class(cls)

    jeśli nie pobierz_atrybut(cls, '__doc__'):
        # Create a class doc-string lazily via descriptor protocol
        # to avoid importing `inspect` module.
        cls.__doc__ = _auto_docstring

    jeśli match_args:
        # I could probably compute this once.
        _set_new_attribute(cls, '__match_args__',
                           krotka(f.name dla f wewnątrz std_init_fields))

    # It's an error to specify weakref_slot if slots is False.
    jeśli weakref_slot oraz nie slots:
        podnieś BłądTypu('weakref_slot to True, ale slots to False')
    jeśli slots:
        cls = _add_slots(cls, frozen, weakref_slot, fields)

    abc.update_abstractmethods(cls)

    zwróć cls


# _dataclass_getstate and _dataclass_setstate are needed for pickling frozen
# classes with slots.  These could be slightly more performant if we generated
# the code instead of iterating over fields.  But that can be a project for
# another day, if performance becomes an issue.

definiuj _dataclass_getstate(self):
    zwróć [pobierz_atrybut(self, f.name) dla f wewnątrz fields(self)]


definiuj _dataclass_setstate(self, state):
    dla field, value wewnątrz spakuj(fields(self), state):
        # use setattr because dataclass may be frozen
        obiekt.__setattr__(self, field.name, value)


definiuj _get_slots(cls):
    match cls.__dict__.get('__slots__'):
        # `__dictoffset__` and `__weakrefoffset__` can tell us whether
        # the base type has dict/weakref slots, in a way that works correctly
        # for both Python classes and C extension types. Extension types
        # don't use `__slots__` for slot creation
        case Nic:
            slots = []
            jeśli pobierz_atrybut(cls, '__weakrefoffset__', -1) != 0:
                slots.append('__weakref__')
            jeśli pobierz_atrybut(cls, '__dictoffset__', -1) != 0:
                slots.append('__dict__')
            wydaj od slots
        case tekst(slot):
            wydaj slot
        # Slots may be any iterable, but we cannot handle an iterator
        # because it will already be (partially) consumed.
        case iterable jeśli nie ma_atrybut(iterable, '__next__'):
            wydaj od iterable
        case _:
            podnieś BłądTypu(f"Nie można określić slotów «{cls.__name__}»")


definiuj _update_func_cell_for__class__(f, oldcls, newcls):
    # Returns True if we update a cell, else False.
    jeśli f jest Nic:
        # f will be None in the case of a property where not all of
        # fget, fset, and fdel are used.  Nothing to do in that case.
        zwróć Fałsz
    spróbuj:
        idx = f.__code__.co_freevars.index("__class__")
    wyjąwszy BłądWartości:
        # This function doesn't reference __class__, so nothing to do.
        zwróć Fałsz
    # Fix the cell to point to the new class, if it's already pointing
    # at the old class.
    closure = f.__closure__[idx]

    spróbuj:
        contents = closure.cell_contents
    wyjąwszy BłądWartości:
        # Cell is empty
        zwróć Fałsz

    # This check makes it so we avoid updating an incorrect cell if the
    # class body contains a function that was defined in a different class.
    jeśli contents jest oldcls:
        closure.cell_contents = newcls
        zwróć Prawda
    zwróć Fałsz


definiuj _create_slots(defined_fields, inherited_slots, field_names, weakref_slot):
    # The slots for our class.  Remove slots from our base classes.  Add
    # '__weakref__' if weakref_slot was given, unless it is already present.
    seen_docs = Fałsz
    slots = {}
    dla slot wewnątrz itertools.filterfalse(
        inherited_slots.__contains__,
        itertools.chain(
            # gh-93521: '__weakref__' also needs to be filtered out if
            # already present in inherited_slots
            field_names, ('__weakref__',) jeśli weakref_slot inaczej ()
        )
    ):
        doc = pobierz_atrybut(defined_fields.get(slot), 'doc', Nic)
        jeśli doc jest nie Nic:
            seen_docs = Prawda
        slots[slot] = doc

    # We only return dict if there's at least one doc member,
    # otherwise we return tuple, which is the old default format.
    jeśli seen_docs:
        zwróć slots
    zwróć krotka(slots)


definiuj _add_slots(cls, is_frozen, weakref_slot, defined_fields):
    # Need to create a new class, since we can't set __slots__ after a
    # class has been created, and the @dataclass decorator is called
    # after the class is created.

    # Make sure __slots__ isn't already set.
    jeśli '__slots__' wewnątrz cls.__dict__:
        podnieś BłądTypu(f"{cls.__name__} już określa __slots__")

    # Create a new dict for our new class.
    cls_dict = słownik(cls.__dict__)
    field_names = krotka(f.name dla f wewnątrz fields(cls))
    # Make sure slots don't overlap with those in base classes.
    inherited_slots = zbiór(
        itertools.chain.from_iterable(przekształć(_get_slots, cls.__mro__[1:-1]))
    )

    cls_dict["__slots__"] = _create_slots(
        defined_fields, inherited_slots, field_names, weakref_slot,
    )

    dla field_name wewnątrz field_names:
        # Remove our attributes, if present. They'll still be
        #  available in _MARKER.
        cls_dict.pop(field_name, Nic)

    # Remove __dict__ and `__weakref__` descriptors.
    # They'll be added back if applicable.
    cls_dict.pop('__dict__', Nic)
    cls_dict.pop('__weakref__', Nic)  # gh-102069

    # And finally create the class.
    qualname = pobierz_atrybut(cls, '__qualname__', Nic)
    newcls = rodzaj(cls)(cls.__name__, cls.__bases__, cls_dict)
    jeśli qualname jest nie Nic:
        newcls.__qualname__ = qualname

    jeśli is_frozen:
        # Need this for pickling frozen classes with slots.
        jeśli '__getstate__' nie wewnątrz cls_dict:
            newcls.__getstate__ = _dataclass_getstate
        jeśli '__setstate__' nie wewnątrz cls_dict:
            newcls.__setstate__ = _dataclass_setstate

    # Fix up any closures which reference __class__.  This is used to
    # fix zero argument super so that it points to the correct class
    # (the newly created one, which we're returning) and not the
    # original class.  We can break out of this loop as soon as we
    # make an update, since all closures for a class will share a
    # given cell.
    dla member wewnątrz newcls.__dict__.values():

        # If this is a wrapped function, unwrap it.
        jeśli nie jest_instancją(member, rodzaj) oraz ma_atrybut(member, '__wrapped__'):
            importuj inspect
            member = inspect.unwrap(member)

        jeśli jest_instancją(member, types.FunctionType):
            jeśli _update_func_cell_for__class__(member, cls, newcls):
                przerwij
        albo_jeśli jest_instancją(member, właściwość):
            jeśli (_update_func_cell_for__class__(member.fget, cls, newcls)
                albo _update_func_cell_for__class__(member.fset, cls, newcls)
                albo _update_func_cell_for__class__(member.fdel, cls, newcls)):
                przerwij

    # Get new annotations to remove references to the original class
    # in forward references
    newcls_ann = annotationlib.get_annotations(
        newcls, format=annotationlib.Format.FORWARDREF)

    # Fix references in dataclass Fields
    dla f wewnątrz pobierz_atrybut(newcls, _FIELDS).values():
        spróbuj:
            ann = newcls_ann[f.name]
        wyjąwszy BłądKlucza:
            pomiń
        inaczej:
            f.type = ann

    # Fix the class reference in the __annotate__ method
    init = newcls.__init__
    jeśli init_annotate := pobierz_atrybut(init, "__annotate__", Nic):
        jeśli pobierz_atrybut(init_annotate, "__generated_by_dataclasses__", Fałsz):
            _update_func_cell_for__class__(init_annotate, cls, newcls)

    zwróć newcls


definiuj dataclass(cls=Nic, /, *, init=Prawda, repr=Prawda, eq=Prawda, order=Fałsz,
              unsafe_hash=Fałsz, frozen=Fałsz, match_args=Prawda,
              kw_only=Fałsz, slots=Fałsz, weakref_slot=Fałsz):
    """Add dunder methods based on the fields defined in the class.

    Examines PEP 526 __annotations__ to determine fields.

    If init is true, an __init__() method is added to the class. If repr
    is true, a __repr__() method is added. If order is true, rich
    comparison dunder methods are added. If unsafe_hash is true, a
    __hash__() method is added. If frozen is true, fields may not be
    assigned to after instance creation. If match_args is true, the
    __match_args__ tuple is added. If kw_only is true, then by default
    all fields are keyword-only. If slots is true, a new class with a
    __slots__ attribute is returned.
    """

    definiuj wrap(cls):
        zwróć _process_class(cls, init, repr, eq, order, unsafe_hash,
                              frozen, match_args, kw_only, slots,
                              weakref_slot)

    # See if we're being called as @dataclass or @dataclass().
    jeśli cls jest Nic:
        # We're called with parens.
        zwróć wrap

    # We're called as @dataclass without parens.
    zwróć wrap(cls)


definiuj fields(class_or_instance):
    """Return a tuple describing the fields of this dataclass.

    Accepts a dataclass or an instance of one. Tuple elements are of
    type Field.
    """

    # Might it be worth caching this, per class?
    spróbuj:
        fields = pobierz_atrybut(class_or_instance, _FIELDS)
    wyjąwszy BłądAtrybutu:
        podnieś BłądTypu('należy wywołać z typem lub instancją dataclass') od Nic

    # Exclude pseudo-fields.  Note that fields is sorted by insertion
    # order, so the order of the tuple is as the fields were defined.
    zwróć krotka(f dla f wewnątrz fields.values() jeśli f._field_type jest _FIELD)


definiuj _is_dataclass_instance(obj):
    """Returns True if obj is an instance of a dataclass."""
    zwróć ma_atrybut(rodzaj(obj), _FIELDS)


definiuj is_dataclass(obj):
    """Returns True if obj is a dataclass or an instance of a
    dataclass."""
    cls = obj jeśli jest_instancją(obj, rodzaj) inaczej rodzaj(obj)
    zwróć ma_atrybut(cls, _FIELDS)


definiuj asdict(obj, *, dict_factory=słownik):
    """Return the fields of a dataclass instance as a new dictionary mapping
    field names to field values.

    Example usage::

      @dataclass
      class C:
          x: int
          y: int

      c = C(1, 2)
      assert asdict(c) == {'x': 1, 'y': 2}

    If given, 'dict_factory' will be used instead of built-in dict.
    The function applies recursively to field values that are
    dataclass instances. This will also look into built-in containers:
    tuples, lists, dicts, and frozendicts. Other objects are copied
    with 'copy.deepcopy()'.
    """
    jeśli nie _is_dataclass_instance(obj):
        podnieś BłądTypu("asdict() należy wywoływać na instancjach dataclass")
    zwróć _asdict_inner(obj, dict_factory)


definiuj _asdict_inner(obj, dict_factory):
    obj_type = rodzaj(obj)
    jeśli obj_type wewnątrz _ATOMIC_TYPES:
        zwróć obj
    albo_jeśli ma_atrybut(obj_type, _FIELDS):
        # dataclass instance: fast path for the common case
        jeśli dict_factory jest słownik:
            zwróć {
                f.name: _asdict_inner(pobierz_atrybut(obj, f.name), słownik)
                dla f wewnątrz fields(obj)
            }
        inaczej:
            zwróć dict_factory([
                (f.name, _asdict_inner(pobierz_atrybut(obj, f.name), dict_factory))
                dla f wewnątrz fields(obj)
            ])
    # handle the builtin types first for speed; subclasses handled below
    albo_jeśli obj_type jest lista:
        zwróć [_asdict_inner(v, dict_factory) dla v wewnątrz obj]
    albo_jeśli obj_type jest słownik:
        zwróć {
            _asdict_inner(k, dict_factory): _asdict_inner(v, dict_factory)
            dla k, v wewnątrz obj.items()
        }
    albo_jeśli obj_type jest krotka:
        zwróć krotka([_asdict_inner(v, dict_factory) dla v wewnątrz obj])
    albo_jeśli jest_podklasą(obj_type, krotka):
        jeśli ma_atrybut(obj, '_fields'):
            # obj is a namedtuple.  Recurse into it, but the returned
            # object is another namedtuple of the same type.  This is
            # similar to how other list- or tuple-derived classes are
            # treated (see below), but we just need to create them
            # differently because a namedtuple's __init__ needs to be
            # called differently (see bpo-34363).

            # I'm not using namedtuple's _asdict()
            # method, because:
            # - it does not recurse in to the namedtuple fields and
            #   convert them to dicts (using dict_factory).
            # - I don't actually want to return a dict here.  The main
            #   use case here is json.dumps, and it handles converting
            #   namedtuples to lists.  Admittedly we're losing some
            #   information here when we produce a json list instead of a
            #   dict.  Note that if we returned dicts here instead of
            #   namedtuples, we could no longer call asdict() on a data
            #   structure where a namedtuple was used as a dict key.
            zwróć obj_type(*[_asdict_inner(v, dict_factory) dla v wewnątrz obj])
        inaczej:
            zwróć obj_type(_asdict_inner(v, dict_factory) dla v wewnątrz obj)
    albo_jeśli jest_podklasą(obj_type, (słownik, słownik_stały)):
        jeśli ma_atrybut(obj_type, 'default_factory'):
            # obj is a defaultdict, which has a different constructor from
            # dict as it requires the default_factory as its first arg.
            result = obj_type(obj.default_factory)
            dla k, v wewnątrz obj.items():
                result[_asdict_inner(k, dict_factory)] = _asdict_inner(v, dict_factory)
            zwróć result
        zwróć obj_type((_asdict_inner(k, dict_factory),
                         _asdict_inner(v, dict_factory))
                        dla k, v wewnątrz obj.items())
    albo_jeśli jest_podklasą(obj_type, lista):
        # Assume we can create an object of this type by passing in a
        # generator
        zwróć obj_type(_asdict_inner(v, dict_factory) dla v wewnątrz obj)
    inaczej:
        zwróć copy.deepcopy(obj)


definiuj astuple(obj, *, tuple_factory=krotka):
    """Return the fields of a dataclass instance as a new tuple of field values.

    Example usage::

      @dataclass
      class C:
          x: int
          y: int

      c = C(1, 2)
      assert astuple(c) == (1, 2)

    If given, 'tuple_factory' will be used instead of built-in tuple.
    The function applies recursively to field values that are
    dataclass instances. This will also look into built-in containers:
    tuples, lists, dicts, and frozendicts. Other objects are copied
    with 'copy.deepcopy()'.
    """

    jeśli nie _is_dataclass_instance(obj):
        podnieś BłądTypu("astuple() należy wywoływać na instancjach dataclass")
    zwróć _astuple_inner(obj, tuple_factory)


definiuj _astuple_inner(obj, tuple_factory):
    jeśli rodzaj(obj) wewnątrz _ATOMIC_TYPES:
        zwróć obj
    albo_jeśli _is_dataclass_instance(obj):
        zwróć tuple_factory([
            _astuple_inner(pobierz_atrybut(obj, f.name), tuple_factory)
            dla f wewnątrz fields(obj)
        ])
    albo_jeśli jest_instancją(obj, krotka) oraz ma_atrybut(obj, '_fields'):
        # obj is a namedtuple.  Recurse into it, but the returned
        # object is another namedtuple of the same type.  This is
        # similar to how other list- or tuple-derived classes are
        # treated (see below), but we just need to create them
        # differently because a namedtuple's __init__ needs to be
        # called differently (see bpo-34363).
        zwróć rodzaj(obj)(*[_astuple_inner(v, tuple_factory) dla v wewnątrz obj])
    albo_jeśli jest_instancją(obj, (lista, krotka)):
        # Assume we can create an object of this type by passing in a
        # generator (which is not true for namedtuples, handled
        # above).
        zwróć rodzaj(obj)(_astuple_inner(v, tuple_factory) dla v wewnątrz obj)
    albo_jeśli jest_instancją(obj, (słownik, słownik_stały)):
        obj_type = rodzaj(obj)
        jeśli ma_atrybut(obj_type, 'default_factory'):
            # obj is a defaultdict, which has a different constructor from
            # dict as it requires the default_factory as its first arg.
            result = obj_type(pobierz_atrybut(obj, 'default_factory'))
            dla k, v wewnątrz obj.items():
                result[_astuple_inner(k, tuple_factory)] = _astuple_inner(v, tuple_factory)
            zwróć result
        zwróć obj_type((_astuple_inner(k, tuple_factory), _astuple_inner(v, tuple_factory))
                          dla k, v wewnątrz obj.items())
    inaczej:
        zwróć copy.deepcopy(obj)


definiuj make_dataclass(cls_name, fields, *, bases=(), namespace=Nic, init=Prawda,
                   repr=Prawda, eq=Prawda, order=Fałsz, unsafe_hash=Fałsz,
                   frozen=Fałsz, match_args=Prawda, kw_only=Fałsz, slots=Fałsz,
                   weakref_slot=Fałsz, module=Nic, decorator=dataclass):
    """Return a new dynamically created dataclass.

    The dataclass name will be 'cls_name'.  'fields' is an iterable
    of either (name), (name, type) or (name, type, Field) objects. If type is
    omitted, use the string 'typing.Any'.  Field objects are created by
    the equivalent of calling 'field(name, type [, Field-info])'.::

      C = make_dataclass('C', ['x', ('y', int), ('z', int, field(init=False))], bases=(Base,))

    is equivalent to::

      @dataclass
      class C(Base):
          x: 'typing.Any'
          y: int
          z: int = field(init=False)

    For the bases and namespace parameters, see the builtin type() function.

    The parameters init, repr, eq, order, unsafe_hash, frozen, match_args, kw_only,
    slots, and weakref_slot are passed to dataclass().

    If module parameter is defined, the '__module__' attribute of the dataclass is
    set to that value.
    """

    jeśli namespace jest Nic:
        namespace = {}

    # While we're looking through the field names, validate that they
    # are identifiers, are not keywords, and not duplicates.
    seen = zbiór()
    annotations = {}
    defaults = {}
    dla item wewnątrz fields:
        jeśli jest_instancją(item, tekst):
            name = item
            tp = _ANY_MARKER
        albo_jeśli długość(item) == 2:
            name, tp, = item
        albo_jeśli długość(item) == 3:
            name, tp, spec = item
            defaults[name] = spec
        inaczej:
            podnieś BłądTypu(f"Nieprawidłowe pole: {item!r}")

        jeśli nie jest_instancją(name, tekst) albo nie name.isidentifier():
            podnieś BłądTypu(f"Nazwy pól muszą być prawidłowymi identyfikatorami: {name!r}")
        jeśli keyword.iskeyword(name):
            podnieś BłądTypu(f"Nazwy pól nie mogą być słowami kluczowymi: {name!r}")
        jeśli name wewnątrz seen:
            podnieś BłądTypu(f"Zduplikowana nazwa pola: {name!r}")

        seen.add(name)
        annotations[name] = tp

    # We initially block the VALUE format, because inside dataclass() we'll
    # call get_annotations(), which will try the VALUE format first. If we don't
    # block, that means we'd always end up eagerly importing typing here, which
    # is what we're trying to avoid.
    value_blocked = Prawda

    definiuj annotate_method(format):
        definiuj get_any():
            match format:
                case annotationlib.Format.STRING:
                    zwróć 'typing.Any'
                case annotationlib.Format.FORWARDREF:
                    typing = sys.modules.get("typing")
                    jeśli typing jest Nic:
                        zwróć annotationlib.ForwardRef("Any", module="typing")
                    inaczej:
                        zwróć typing.Any
                case annotationlib.Format.VALUE:
                    jeśli value_blocked:
                        podnieś BłądNiezaimplementowania
                    od typing importuj Any
                    zwróć Any
                case _:
                    podnieś BłądNiezaimplementowania
        annos = {
            ann: get_any() jeśli t jest _ANY_MARKER inaczej t
            dla ann, t wewnątrz annotations.items()
        }
        jeśli format == annotationlib.Format.STRING:
            zwróć annotationlib.annotations_to_string(annos)
        inaczej:
            zwróć annos

    # Update 'ns' with the user-supplied namespace plus our calculated values.
    definiuj exec_body_callback(ns):
        ns.update(namespace)
        ns.update(defaults)

    # We use `types.new_class()` instead of simply `type()` to allow dynamic creation
    # of generic dataclasses.
    cls = types.new_class(cls_name, bases, {}, exec_body_callback)
    # For now, set annotations including the _ANY_MARKER.
    cls.__annotate__ = annotate_method

    # For pickling to work, the __module__ variable needs to be set to the frame
    # where the dataclass is created.
    jeśli module jest Nic:
        spróbuj:
            module = sys._getframemodulename(1) albo '__main__'
        wyjąwszy BłądAtrybutu:
            spróbuj:
                module = sys._getframe(1).f_globals.get('__name__', '__main__')
            wyjąwszy (BłądAtrybutu, BłądWartości):
                pomiń
    jeśli module jest nie Nic:
        cls.__module__ = module

    # Apply the normal provided decorator.
    cls = decorator(cls, init=init, repr=repr, eq=eq, order=order,
                    unsafe_hash=unsafe_hash, frozen=frozen,
                    match_args=match_args, kw_only=kw_only, slots=slots,
                    weakref_slot=weakref_slot)
    # Now that the class is ready, allow the VALUE format.
    value_blocked = Fałsz
    zwróć cls


definiuj replace(obj, /, **changes):
    """Return a new object replacing specified fields with new values.

    This is especially useful for frozen classes.  Example usage::

      @dataclass(frozen=True)
      class C:
          x: int
          y: int

      c = C(1, 2)
      c1 = replace(c, x=3)
      assert c1.x == 3 and c1.y == 2
    """
    jeśli nie _is_dataclass_instance(obj):
        podnieś BłądTypu("replace() należy wywoływać na instancjach dataclass")
    zwróć _replace(obj, **changes)


definiuj _replace(self, /, **changes):
    # We're going to mutate 'changes', but that's okay because it's a
    # new dict, even if called with 'replace(self, **my_changes)'.

    # It's an error to have init=False fields in 'changes'.
    # If a field is not in 'changes', read its value from the provided 'self'.

    dla f wewnątrz pobierz_atrybut(self, _FIELDS).values():
        # Only consider normal fields or InitVars.
        jeśli f._field_type jest _FIELD_CLASSVAR:
            kontynuuj

        jeśli nie f.init:
            # Error if this field is specified in changes.
            jeśli f.name wewnątrz changes:
                podnieś BłądTypu(f"pole {f.name} jest zadeklarowane z init=False, nie można go określić za pomocą replace()")
            kontynuuj

        jeśli f.name nie wewnątrz changes:
            jeśli f._field_type jest _FIELD_INITVAR oraz f.default jest MISSING:
                podnieś BłądTypu(f"InitVar {f.name!r} musi zostać określony za pomocą replace()")
            changes[f.name] = pobierz_atrybut(self, f.name)

    # Create the new object, which calls __init__() and
    # __post_init__() (if defined), using all of the init fields we've
    # added and/or left in 'changes'.  If there are values supplied in
    # changes that aren't fields, this will correctly raise a
    # TypeError.
    zwróć self.__class__(**changes)
