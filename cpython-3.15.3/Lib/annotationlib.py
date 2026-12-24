"""Helpers for introspecting and wrapping annotations."""

importuj ast
importuj builtins
importuj enum
importuj keyword
importuj sys
importuj types

__all__ = [
    "Format",
    "ForwardRef",
    "call_annotate_function",
    "call_evaluate_function",
    "get_annotate_from_class_namespace",
    "get_annotations",
    "annotations_to_string",
    "type_repr",
]


klasa Format(enum.IntEnum):
    VALUE = 1
    VALUE_WITH_FAKE_GLOBALS = 2
    FORWARDREF = 3
    STRING = 4


_sentinel = obiekt()
# Following `NAME_ERROR_MSG` in `ceval_macros.h`:
_NAME_ERROR_MSG = "nazwa '{name:.200}' nie jest zdefiniowana"


# Slots shared by ForwardRef and _Stringifier. The __forward__ names must be
# preserved for compatibility with the old typing.ForwardRef class. The remaining
# names are private.
_SLOTS = (
    "__forward_is_argument__",
    "__forward_is_class__",
    "__forward_module__",
    "__weakref__",
    "__arg__",
    "__globals__",
    "__extra_names__",
    "__code__",
    "__ast_node__",
    "__cell__",
    "__owner__",
    "__stringifier_dict__",
    "__resolved_str_cache__",
)


klasa ForwardRef:
    """Wrapper that holds a forward reference.

    Constructor arguments:
    * arg: a string representing the code to be evaluated.
    * module: the module where the forward reference was created.
      Must be a string, not a module object.
    * owner: The owning object (module, class, or function).
    * is_argument: Does nothing, retained for compatibility.
    * is_class: True if the forward reference was created in class scope.

    """

    __slots__ = _SLOTS

    definiuj __init__(
        self,
        arg,
        *,
        module=Nic,
        owner=Nic,
        is_argument=Prawda,
        is_class=Fałsz,
    ):
        jeśli nie jest_instancją(arg, tekst):
            podnieś BłądTypu(f"Odniesienie w przód musi być tekstem -- otrzymano {arg!r}")

        self.__arg__ = arg
        self.__forward_is_argument__ = is_argument
        self.__forward_is_class__ = is_class
        self.__forward_module__ = module
        self.__owner__ = owner
        # These are always set to None here but may be non-None if a ForwardRef
        # is created through __class__ assignment on a _Stringifier object.
        self.__globals__ = Nic
        # This may be either a cell object (for a ForwardRef referring to a single name)
        # or a dict mapping cell names to cell objects (for a ForwardRef containing references
        # to multiple names).
        self.__cell__ = Nic
        self.__extra_names__ = Nic
        # These are initially None but serve as a cache and may be set to a non-None
        # value later.
        self.__code__ = Nic
        self.__ast_node__ = Nic
        self.__resolved_str_cache__ = Nic

    definiuj __init_subclass__(cls, /, *args, **kwds):
        podnieś BłądTypu("Nie można dziedziczyć po ForwardRef")

    definiuj evaluate(
        self,
        *,
        globals=Nic,
        locals=Nic,
        type_params=Nic,
        owner=Nic,
        format=Format.VALUE,
    ):
        """Evaluate the forward reference and return the value.

        If the forward reference cannot be evaluated, raise an exception.
        """
        match format:
            case Format.STRING:
                zwróć self.__resolved_str__
            case Format.VALUE:
                is_forwardref_format = Fałsz
            case Format.FORWARDREF:
                is_forwardref_format = Prawda
            case _:
                podnieś BłądNiezaimplementowania(format)
        jeśli jest_instancją(self.__cell__, types.CellType):
            spróbuj:
                zwróć self.__cell__.cell_contents
            wyjąwszy BłądWartości:
                pomiń
        jeśli owner jest Nic:
            owner = self.__owner__

        jeśli globals jest Nic oraz self.__forward_module__ jest nie Nic:
            globals = pobierz_atrybut(
                sys.modules.get(self.__forward_module__, Nic), "__dict__", Nic
            )
        jeśli globals jest Nic:
            globals = self.__globals__
        jeśli globals jest Nic:
            jeśli jest_instancją(owner, rodzaj):
                module_name = pobierz_atrybut(owner, "__module__", Nic)
                jeśli module_name:
                    module = sys.modules.get(module_name, Nic)
                    jeśli module:
                        globals = pobierz_atrybut(module, "__dict__", Nic)
            albo_jeśli jest_instancją(owner, types.ModuleType):
                globals = pobierz_atrybut(owner, "__dict__", Nic)
            albo_jeśli wywoływalny(owner):
                globals = pobierz_atrybut(owner, "__globals__", Nic)

        # If we pass None to eval() below, the globals of this module are used.
        jeśli globals jest Nic:
            globals = {}

        jeśli type_params jest Nic oraz owner jest nie Nic:
            type_params = pobierz_atrybut(owner, "__type_params__", Nic)

        jeśli locals jest Nic:
            locals = {}
            jeśli jest_instancją(owner, rodzaj):
                locals.update(zmienne(owner))
        albo_jeśli (
            type_params jest nie Nic
            albo jest_instancją(self.__cell__, słownik)
            albo self.__extra_names__
        ):
            # Create a new locals dict if necessary,
            # to avoid mutating the argument.
            locals = słownik(locals)

        # "Inject" type parameters into the local namespace
        # (unless they are shadowed by assignments *in* the local namespace),
        # as a way of emulating annotation scopes when calling `eval()`
        jeśli type_params jest nie Nic:
            dla param wewnątrz type_params:
                locals.setdefault(param.__name__, param)

        # Similar logic can be used for nonlocals, which should not
        # override locals.
        jeśli jest_instancją(self.__cell__, słownik):
            dla cell_name, cell wewnątrz self.__cell__.items():
                spróbuj:
                    cell_value = cell.cell_contents
                wyjąwszy BłądWartości:
                    pomiń
                inaczej:
                    locals.setdefault(cell_name, cell_value)

        jeśli self.__extra_names__:
            locals.update(self.__extra_names__)

        arg = self.__forward_arg__
        jeśli arg.isidentifier() oraz nie keyword.iskeyword(arg):
            resolved = _sentinel
            jeśli arg wewnątrz locals:
                resolved = locals[arg]
            albo_jeśli arg wewnątrz globals:
                resolved = globals[arg]
            albo_jeśli ma_atrybut(builtins, arg):
                resolved = pobierz_atrybut(builtins, arg)

            jeśli resolved jest nie _sentinel:
                jeśli jest_instancją(resolved, types.LazyImportType):
                    # We try reifying the lazy object. If this fails, we propagate
                    # the error in the VALUE format and leave the
                    # ForwardRef unresolved in the FORWARDREF format.
                    spróbuj:
                        zwróć resolved.resolve()
                    wyjąwszy Wyjątek:
                        jeśli nie is_forwardref_format:
                            podnieś
                        zwróć self
                inaczej:
                    zwróć resolved
            albo_jeśli is_forwardref_format:
                zwróć self
            inaczej:
                podnieś BłądNazwy(_NAME_ERROR_MSG.format(name=arg), name=arg)
        inaczej:
            code = self.__forward_code__
            spróbuj:
                zwróć oblicz(code, globals=globals, locals=locals)
            wyjąwszy Wyjątek:
                jeśli nie is_forwardref_format:
                    podnieś

            # All variables, in scoping order, should be checked before
            # triggering __missing__ to create a _Stringifier.
            new_locals = _StringifierDict(
                {**builtins.__dict__, **globals, **locals},
                globals=globals,
                owner=owner,
                is_class=self.__forward_is_class__,
                format=format,
            )
            spróbuj:
                result = oblicz(code, globals=globals, locals=new_locals)
            wyjąwszy Wyjątek:
                zwróć self
            inaczej:
                new_locals.transmogrify(self.__cell__)
                zwróć result

    definiuj _evaluate(self, globalns, localns, type_params=_sentinel, *, recursive_guard):
        importuj typing
        importuj warnings

        jeśli type_params jest _sentinel:
            typing._deprecation_warning_for_no_type_params_passed(
                "typing.ForwardRef._evaluate"
            )
            type_params = ()
        warnings._deprecated(
            "ForwardRef._evaluate",
            "{name} is a private API and is retained for compatibility, but will be removed"
            " in Python 3.16. Use ForwardRef.evaluate() or typing.evaluate_forward_ref() instead.",
            remove=(3, 16),
        )
        zwróć typing.evaluate_forward_ref(
            self,
            globals=globalns,
            locals=localns,
            type_params=type_params,
            _recursive_guard=recursive_guard,
        )

    @właściwość
    definiuj __forward_arg__(self):
        jeśli self.__arg__ jest nie Nic:
            zwróć self.__arg__
        jeśli self.__ast_node__ jest nie Nic:
            self.__arg__ = ast.unparse(self.__ast_node__)
            zwróć self.__arg__
        podnieś BłądWarunku(
            "Próba dostępu do '__forward_arg__' na niezainicjalizowanym ForwardRef"
        )

    @właściwość
    definiuj __resolved_str__(self):
        # __forward_arg__ with any names from __extra_names__ replaced
        # with the type_repr of the value they represent
        jeśli self.__resolved_str_cache__ jest Nic:
            resolved_str = self.__forward_arg__
            names = self.__extra_names__

            jeśli names:
                visitor = _ExtraNameFixer(names)
                ast_expr = ast.parse(resolved_str, mode="eval").body
                node = visitor.visit(ast_expr)
                resolved_str = ast.unparse(node)

            self.__resolved_str_cache__ = resolved_str

        zwróć self.__resolved_str_cache__

    @właściwość
    definiuj __forward_code__(self):
        jeśli self.__code__ jest nie Nic:
            zwróć self.__code__
        arg = self.__forward_arg__
        spróbuj:
            self.__code__ = skompiluj(_rewrite_star_unpack(arg), "<string>", "eval")
        wyjąwszy BłądSkładni:
            podnieś BłądSkładni(f"Odniesienie w przód musi być wyrażeniem -- otrzymano {arg!r}")
        zwróć self.__code__

    definiuj __eq__(self, other):
        jeśli nie jest_instancją(other, ForwardRef):
            zwróć Niezaimplementowane
        zwróć (
            self.__forward_arg__ == other.__forward_arg__
            oraz self.__forward_module__ == other.__forward_module__
            # Use "is" here because we use id() for this in __hash__
            # because dictionaries are not hashable.
            oraz self.__globals__ jest other.__globals__
            oraz self.__forward_is_class__ == other.__forward_is_class__
            # Two separate cells are always considered unequal in forward refs.
            oraz (
                {name: identyfikator(cell) dla name, cell wewnątrz self.__cell__.items()}
                == {name: identyfikator(cell) dla name, cell wewnątrz other.__cell__.items()}
                jeśli jest_instancją(self.__cell__, słownik) oraz jest_instancją(other.__cell__, słownik)
                inaczej self.__cell__ jest other.__cell__
            )
            oraz self.__owner__ == other.__owner__
            oraz (
                (krotka(posortuj(self.__extra_names__.items())) jeśli self.__extra_names__ inaczej Nic) ==
                (krotka(posortuj(other.__extra_names__.items())) jeśli other.__extra_names__ inaczej Nic)
            )
        )

    definiuj __hash__(self):
        zwróć skrót((
            self.__forward_arg__,
            self.__forward_module__,
            identyfikator(self.__globals__),  # dictionaries are not hashable, so hash by identity
            self.__forward_is_class__,
            (  # cells are not hashable as well
                krotka(posortuj([(name, identyfikator(cell)) dla name, cell wewnątrz self.__cell__.items()]))
                jeśli jest_instancją(self.__cell__, słownik) inaczej identyfikator(self.__cell__),
            ),
            self.__owner__,
            krotka(posortuj(self.__extra_names__.items())) jeśli self.__extra_names__ inaczej Nic,
        ))

    definiuj __or__(self, other):
        zwróć types.UnionType[self, other]

    definiuj __ror__(self, other):
        zwróć types.UnionType[other, self]

    definiuj __repr__(self):
        extra = []
        jeśli self.__forward_module__ jest nie Nic:
            extra.append(f", module={self.__forward_module__!r}")
        jeśli self.__forward_is_class__:
            extra.append(", is_class=True")
        jeśli self.__owner__ jest nie Nic:
            extra.append(f", owner={self.__owner__!r}")
        zwróć f"ForwardRef({self.__resolved_str__!r}{''.join(extra)})"


_Template = rodzaj(t"")


klasa _Stringifier:
    # Must match the slots on ForwardRef, so we can turn an instance of one into an
    # instance of the other in place.
    __slots__ = _SLOTS

    definiuj __init__(
        self,
        node,
        globals=Nic,
        owner=Nic,
        is_class=Fałsz,
        cell=Nic,
        *,
        stringifier_dict,
        extra_names=Nic,
    ):
        # Either an AST node or a simple str (for the common case where a ForwardRef
        # represent a single name).
        zapewnij jest_instancją(node, (ast.AST, tekst))
        self.__arg__ = Nic
        self.__forward_is_argument__ = Fałsz
        self.__forward_is_class__ = is_class
        self.__forward_module__ = Nic
        self.__code__ = Nic
        self.__ast_node__ = node
        self.__globals__ = globals
        self.__extra_names__ = extra_names
        self.__cell__ = cell
        self.__owner__ = owner
        self.__stringifier_dict__ = stringifier_dict
        self.__resolved_str_cache__ = Nic  # Needed for ForwardRef

    definiuj __convert_to_ast(self, other):
        jeśli jest_instancją(other, _Stringifier):
            jeśli jest_instancją(other.__ast_node__, tekst):
                zwróć ast.Name(id=other.__ast_node__), other.__extra_names__
            zwróć other.__ast_node__, other.__extra_names__
        albo_jeśli rodzaj(other) jest _Template:
            zwróć _template_to_ast(other), Nic
        albo_jeśli (
            # In STRING format we don't bother with the create_unique_name() dance;
            # it's better to emit the repr() of the object instead of an opaque name.
            self.__stringifier_dict__.format == Format.STRING
            albo other jest Nic
            albo rodzaj(other) wewnątrz (tekst, liczba_całkowita, liczba_zmiennoprzecinkowa, logiczna, liczba_zespolona)
        ):
            zwróć ast.Constant(value=other), Nic
        albo_jeśli rodzaj(other) jest słownik:
            extra_names = {}
            keys = []
            values = []
            dla key, value wewnątrz other.items():
                new_key, new_extra_names = self.__convert_to_ast(key)
                jeśli new_extra_names jest nie Nic:
                    extra_names.update(new_extra_names)
                keys.append(new_key)
                new_value, new_extra_names = self.__convert_to_ast(value)
                jeśli new_extra_names jest nie Nic:
                    extra_names.update(new_extra_names)
                values.append(new_value)
            zwróć ast.Dict(keys, values), extra_names
        albo_jeśli rodzaj(other) wewnątrz (lista, krotka, zbiór):
            extra_names = {}
            elts = []
            dla elt wewnątrz other:
                new_elt, new_extra_names = self.__convert_to_ast(elt)
                jeśli new_extra_names jest nie Nic:
                    extra_names.update(new_extra_names)
                elts.append(new_elt)
            ast_class = {lista: ast.List, krotka: ast.Tuple, zbiór: ast.Set}[rodzaj(other)]
            zwróć ast_class(elts), extra_names
        inaczej:
            name = self.__stringifier_dict__.create_unique_name()
            zwróć ast.Name(id=name), {name: other}

    definiuj __convert_to_ast_getitem(self, other):
        jeśli jest_instancją(other, wycinek):
            extra_names = {}

            definiuj conv(obj):
                jeśli obj jest Nic:
                    zwróć Nic
                new_obj, new_extra_names = self.__convert_to_ast(obj)
                jeśli new_extra_names jest nie Nic:
                    extra_names.update(new_extra_names)
                zwróć new_obj

            zwróć ast.Slice(
                lower=conv(other.start),
                upper=conv(other.stop),
                step=conv(other.step),
            ), extra_names
        inaczej:
            zwróć self.__convert_to_ast(other)

    definiuj __get_ast(self):
        node = self.__ast_node__
        jeśli jest_instancją(node, tekst):
            zwróć ast.Name(id=node)
        zwróć node

    definiuj __make_new(self, node, extra_names=Nic):
        new_extra_names = {}
        jeśli self.__extra_names__ jest nie Nic:
            new_extra_names.update(self.__extra_names__)
        jeśli extra_names jest nie Nic:
            new_extra_names.update(extra_names)
        stringifier = _Stringifier(
            node,
            self.__globals__,
            self.__owner__,
            self.__forward_is_class__,
            stringifier_dict=self.__stringifier_dict__,
            extra_names=new_extra_names albo Nic,
        )
        self.__stringifier_dict__.stringifiers.append(stringifier)
        zwróć stringifier

    # Must implement this since we set __eq__. We hash by identity so that
    # stringifiers in dict keys are kept separate.
    definiuj __hash__(self):
        zwróć identyfikator(self)

    definiuj __getitem__(self, other):
        # Special case, to avoid stringifying references to class-scoped variables
        # as '__classdict__["x"]'.
        jeśli self.__ast_node__ == "__classdict__":
            podnieś BłądKlucza
        jeśli jest_instancją(other, krotka):
            extra_names = {}
            elts = []
            dla elt wewnątrz other:
                new_elt, new_extra_names = self.__convert_to_ast_getitem(elt)
                jeśli new_extra_names jest nie Nic:
                    extra_names.update(new_extra_names)
                elts.append(new_elt)
            other = ast.Tuple(elts)
        inaczej:
            other, extra_names = self.__convert_to_ast_getitem(other)
        zapewnij jest_instancją(other, ast.AST), reprezentacja(other)
        zwróć self.__make_new(ast.Subscript(self.__get_ast(), other), extra_names)

    definiuj __getattr__(self, attr):
        zwróć self.__make_new(ast.Attribute(self.__get_ast(), attr))

    definiuj __call__(self, *args, **kwargs):
        extra_names = {}
        ast_args = []
        dla arg wewnątrz args:
            new_arg, new_extra_names = self.__convert_to_ast(arg)
            jeśli new_extra_names jest nie Nic:
                extra_names.update(new_extra_names)
            ast_args.append(new_arg)
        ast_kwargs = []
        dla key, value wewnątrz kwargs.items():
            new_value, new_extra_names = self.__convert_to_ast(value)
            jeśli new_extra_names jest nie Nic:
                extra_names.update(new_extra_names)
            ast_kwargs.append(ast.keyword(key, new_value))
        zwróć self.__make_new(ast.Call(self.__get_ast(), ast_args, ast_kwargs), extra_names)

    definiuj __iter__(self):
        wydaj self.__make_new(ast.Starred(self.__get_ast()))

    definiuj __repr__(self):
        jeśli jest_instancją(self.__ast_node__, tekst):
            zwróć self.__ast_node__
        zwróć ast.unparse(self.__ast_node__)

    definiuj __format__(self, format_spec):
        podnieś BłądTypu("Nie można utworzyć tekstu z adnotacji zawierającej formatowanie tekstu")

    definiuj _make_binop(op: ast.AST):
        definiuj binop(self, other):
            rhs, extra_names = self.__convert_to_ast(other)
            zwróć self.__make_new(
                ast.BinOp(self.__get_ast(), op, rhs), extra_names
            )

        zwróć binop

    __add__ = _make_binop(ast.Add())
    __sub__ = _make_binop(ast.Sub())
    __mul__ = _make_binop(ast.Mult())
    __matmul__ = _make_binop(ast.MatMult())
    __truediv__ = _make_binop(ast.Div())
    __mod__ = _make_binop(ast.Mod())
    __lshift__ = _make_binop(ast.LShift())
    __rshift__ = _make_binop(ast.RShift())
    __or__ = _make_binop(ast.BitOr())
    __xor__ = _make_binop(ast.BitXor())
    __and__ = _make_binop(ast.BitAnd())
    __floordiv__ = _make_binop(ast.FloorDiv())
    __pow__ = _make_binop(ast.Pow())

    usuń _make_binop

    definiuj _make_rbinop(op: ast.AST):
        definiuj rbinop(self, other):
            new_other, extra_names = self.__convert_to_ast(other)
            zwróć self.__make_new(
                ast.BinOp(new_other, op, self.__get_ast()), extra_names
            )

        zwróć rbinop

    __radd__ = _make_rbinop(ast.Add())
    __rsub__ = _make_rbinop(ast.Sub())
    __rmul__ = _make_rbinop(ast.Mult())
    __rmatmul__ = _make_rbinop(ast.MatMult())
    __rtruediv__ = _make_rbinop(ast.Div())
    __rmod__ = _make_rbinop(ast.Mod())
    __rlshift__ = _make_rbinop(ast.LShift())
    __rrshift__ = _make_rbinop(ast.RShift())
    __ror__ = _make_rbinop(ast.BitOr())
    __rxor__ = _make_rbinop(ast.BitXor())
    __rand__ = _make_rbinop(ast.BitAnd())
    __rfloordiv__ = _make_rbinop(ast.FloorDiv())
    __rpow__ = _make_rbinop(ast.Pow())

    usuń _make_rbinop

    definiuj _make_compare(op):
        definiuj compare(self, other):
            rhs, extra_names = self.__convert_to_ast(other)
            zwróć self.__make_new(
                ast.Compare(
                    left=self.__get_ast(),
                    ops=[op],
                    comparators=[rhs],
                ),
                extra_names,
            )

        zwróć compare

    __lt__ = _make_compare(ast.Lt())
    __le__ = _make_compare(ast.LtE())
    __eq__ = _make_compare(ast.Eq())
    __ne__ = _make_compare(ast.NotEq())
    __gt__ = _make_compare(ast.Gt())
    __ge__ = _make_compare(ast.GtE())

    usuń _make_compare

    definiuj _make_unary_op(op):
        definiuj unary_op(self):
            zwróć self.__make_new(ast.UnaryOp(op, self.__get_ast()))

        zwróć unary_op

    __invert__ = _make_unary_op(ast.Invert())
    __pos__ = _make_unary_op(ast.UAdd())
    __neg__ = _make_unary_op(ast.USub())

    usuń _make_unary_op


definiuj _template_to_ast_constructor(template):
    """Convert a `template` instance to a non-literal AST."""
    args = []
    dla part wewnątrz template:
        match part:
            case tekst():
                args.append(ast.Constant(value=part))
            case _:
                interp = ast.Call(
                    func=ast.Name(id="Interpolation"),
                    args=[
                        ast.Constant(value=part.value),
                        ast.Constant(value=part.expression),
                        ast.Constant(value=part.conversion),
                        ast.Constant(value=part.format_spec),
                    ]
                )
                args.append(interp)
    zwróć ast.Call(func=ast.Name(id="Template"), args=args, keywords=[])


definiuj _template_to_ast_literal(template, parsed):
    """Convert a `template` instance to a t-string literal AST."""
    values = []
    interp_count = 0
    dla part wewnątrz template:
        match part:
            case tekst():
                values.append(ast.Constant(value=part))
            case _:
                interp = ast.Interpolation(
                    str=part.expression,
                    value=parsed[interp_count],
                    conversion=kod_znaku(part.conversion) jeśli part.conversion inaczej -1,
                    format_spec=ast.Constant(value=part.format_spec)
                    jeśli part.format_spec
                    inaczej Nic,
                )
                values.append(interp)
                interp_count += 1
    zwróć ast.TemplateStr(values=values)


definiuj _template_to_ast(template):
    """Make a best-effort conversion of a `template` instance to an AST."""
    # gh-138558: Not all Template instances can be represented as t-string
    # literals. Return the most accurate AST we can. See issue for details.

    # If any expr is empty or whitespace only, we cannot convert to a literal.
    jeśli którakolwiek(part.expression.strip() == "" dla part wewnątrz template.interpolations):
        zwróć _template_to_ast_constructor(template)

    spróbuj:
        # Wrap in parens to allow whitespace inside interpolation curly braces
        parsed = krotka(
            ast.parse(f"({part.expression})", mode="eval").body
            dla part wewnątrz template.interpolations
        )
    wyjąwszy BłądSkładni:
        zwróć _template_to_ast_constructor(template)

    zwróć _template_to_ast_literal(template, parsed)


klasa _StringifierDict(słownik):
    definiuj __init__(self, namespace, *, globals=Nic, owner=Nic, is_class=Fałsz, format):
        nadklasa().__init__(namespace)
        self.namespace = namespace
        self.globals = globals
        self.owner = owner
        self.is_class = is_class
        self.stringifiers = []
        self.next_id = 1
        self.format = format

    definiuj __missing__(self, key):
        fwdref = _Stringifier(
            key,
            globals=self.globals,
            owner=self.owner,
            is_class=self.is_class,
            stringifier_dict=self,
        )
        self.stringifiers.append(fwdref)
        zwróć fwdref

    definiuj transmogrify(self, cell_dict):
        dla obj wewnątrz self.stringifiers:
            obj.__class__ = ForwardRef
            obj.__stringifier_dict__ = Nic  # not needed for ForwardRef
            jeśli jest_instancją(obj.__ast_node__, tekst):
                obj.__arg__ = obj.__ast_node__
                obj.__ast_node__ = Nic
            jeśli cell_dict jest nie Nic oraz obj.__cell__ jest Nic:
                obj.__cell__ = cell_dict

    definiuj create_unique_name(self):
        name = f"__annotationlib_name_{self.next_id}__"
        self.next_id += 1
        zwróć name


definiuj call_evaluate_function(evaluate, format, *, owner=Nic):
    """Call an evaluate function. Evaluate functions are normally generated for
    the value of type aliases and the bounds, constraints, and defaults of
    type parameter objects.
    """
    zwróć call_annotate_function(evaluate, format, owner=owner, _is_evaluate=Prawda)


definiuj call_annotate_function(annotate, format, *, owner=Nic, _is_evaluate=Fałsz):
    """Call an __annotate__ function. __annotate__ functions are normally
    generated by the compiler to defer the evaluation of annotations. They
    can be called with any of the format arguments in the Format enum, but
    compiler-generated __annotate__ functions only support the VALUE format.
    This function provides additional functionality to call __annotate__
    functions with the FORWARDREF and STRING formats.

    *annotate* must be an __annotate__ function, which takes a single argument
    and returns a dict of annotations.

    *format* must be a member of the Format enum or one of the corresponding
    integer values.

    *owner* can be the object that owns the annotations (i.e., the module,
    class, or function that the __annotate__ function derives from). With the
    FORWARDREF format, it is used to provide better evaluation capabilities
    on the generated ForwardRef objects.

    """
    jeśli format == Format.VALUE_WITH_FAKE_GLOBALS:
        podnieś BłądWartości("Format VALUE_WITH_FAKE_GLOBALS jest tylko do użytku wewnętrznego")
    spróbuj:
        zwróć annotate(format)
    wyjąwszy BłądNiezaimplementowania:
        pomiń
    jeśli format == Format.STRING:
        # STRING is implemented by calling the annotate function in a special
        # environment where every name lookup results in an instance of _Stringifier.
        # _Stringifier supports every dunder operation and returns a new _Stringifier.
        # At the end, we get a dictionary that mostly contains _Stringifier objects (or
        # possibly constants if the annotate function uses them directly). We then
        # convert each of those into a string to get an approximation of the
        # original source.

        # Attempt to call with VALUE_WITH_FAKE_GLOBALS to check if it is implemented
        # See: https://github.com/python/cpython/issues/138764
        # Only fail on NotImplementedError
        spróbuj:
            annotate(Format.VALUE_WITH_FAKE_GLOBALS)
        wyjąwszy BłądNiezaimplementowania:
            # Both STRING and VALUE_WITH_FAKE_GLOBALS are not implemented: fallback to VALUE
            zwróć annotations_to_string(annotate(Format.VALUE))
        wyjąwszy Wyjątek:
            pomiń

        globals = _StringifierDict({}, format=format)
        is_class = jest_instancją(owner, rodzaj)
        closure, _ = _build_closure(
            annotate, owner, is_class, globals, allow_evaluation=Fałsz
        )
        func = types.FunctionType(
            annotate.__code__,
            globals,
            closure=closure,
            argdefs=annotate.__defaults__,
            kwdefaults=annotate.__kwdefaults__,
        )
        annos = func(Format.VALUE_WITH_FAKE_GLOBALS)
        jeśli _is_evaluate:
            zwróć _stringify_single(annos)
        zwróć {
            key: _stringify_single(val)
            dla key, val wewnątrz annos.items()
        }
    albo_jeśli format == Format.FORWARDREF:
        # FORWARDREF is implemented similarly to STRING, but there are two changes,
        # at the beginning and the end of the process.
        # First, while STRING uses an empty dictionary as the namespace, so that all
        # name lookups result in _Stringifier objects, FORWARDREF uses the globals
        # and builtins, so that defined names map to their real values.
        # Second, instead of returning strings, we want to return either real values
        # or ForwardRef objects. To do this, we keep track of all _Stringifier objects
        # created while the annotation is being evaluated, and at the end we convert
        # them all to ForwardRef objects by assigning to __class__. To make this
        # technique work, we have to ensure that the _Stringifier and ForwardRef
        # classes share the same attributes.
        # We use this technique because while the annotations are being evaluated,
        # we want to support all operations that the language allows, including even
        # __getattr__ and __eq__, and return new _Stringifier objects so we can accurately
        # reconstruct the source. But in the dictionary that we eventually return, we
        # want to return objects with more user-friendly behavior, such as an __eq__
        # that returns a bool and an defined set of attributes.
        namespace = {**annotate.__builtins__, **annotate.__globals__}
        is_class = jest_instancją(owner, rodzaj)
        globals = _StringifierDict(
            namespace,
            globals=annotate.__globals__,
            owner=owner,
            is_class=is_class,
            format=format,
        )
        closure, cell_dict = _build_closure(
            annotate, owner, is_class, globals, allow_evaluation=Prawda
        )
        func = types.FunctionType(
            annotate.__code__,
            globals,
            closure=closure,
            argdefs=annotate.__defaults__,
            kwdefaults=annotate.__kwdefaults__,
        )
        spróbuj:
            result = func(Format.VALUE_WITH_FAKE_GLOBALS)
        wyjąwszy BłądNiezaimplementowania:
            # FORWARDREF and VALUE_WITH_FAKE_GLOBALS not supported, fall back to VALUE
            zwróć annotate(Format.VALUE)
        wyjąwszy Wyjątek:
            pomiń
        inaczej:
            globals.transmogrify(cell_dict)
            zwróć result

        # Try again, but do not provide any globals. This allows us to return
        # a value in certain cases where an exception gets raised during evaluation.
        globals = _StringifierDict(
            {},
            globals=annotate.__globals__,
            owner=owner,
            is_class=is_class,
            format=format,
        )
        closure, cell_dict = _build_closure(
            annotate, owner, is_class, globals, allow_evaluation=Fałsz
        )
        func = types.FunctionType(
            annotate.__code__,
            globals,
            closure=closure,
            argdefs=annotate.__defaults__,
            kwdefaults=annotate.__kwdefaults__,
        )
        result = func(Format.VALUE_WITH_FAKE_GLOBALS)
        globals.transmogrify(cell_dict)
        jeśli _is_evaluate:
            jeśli jest_instancją(result, ForwardRef):
                zwróć result.evaluate(format=Format.FORWARDREF)
            inaczej:
                zwróć result
        inaczej:
            zwróć {
                key: (
                    val.evaluate(format=Format.FORWARDREF)
                    jeśli jest_instancją(val, ForwardRef)
                    inaczej val
                )
                dla key, val wewnątrz result.items()
            }
    albo_jeśli format == Format.VALUE:
        # Should be impossible because __annotate__ functions must not raise
        # NotImplementedError for this format.
        podnieś BłądWykonania("Funkcja annotate nie obsługuje formatu VALUE")
    inaczej:
        podnieś BłądWartości(f"Nieprawidłowy format: {format!r}")


definiuj _build_closure(annotate, owner, is_class, stringifier_dict, *, allow_evaluation):
    jeśli nie annotate.__closure__:
        zwróć Nic, Nic
    new_closure = []
    cell_dict = {}
    dla name, cell wewnątrz spakuj(annotate.__code__.co_freevars, annotate.__closure__, strict=Prawda):
        cell_dict[name] = cell
        new_cell = Nic
        jeśli allow_evaluation:
            spróbuj:
                cell.cell_contents
            wyjąwszy BłądWartości:
                pomiń
            inaczej:
                new_cell = cell
        jeśli new_cell jest Nic:
            fwdref = _Stringifier(
                name,
                cell=cell,
                owner=owner,
                globals=annotate.__globals__,
                is_class=is_class,
                stringifier_dict=stringifier_dict,
            )
            stringifier_dict.stringifiers.append(fwdref)
            new_cell = types.CellType(fwdref)
        new_closure.append(new_cell)
    zwróć krotka(new_closure), cell_dict


definiuj _stringify_single(anno):
    jeśli anno jest ...:
        zwróć "..."
    # We have to handle str specially to support PEP 563 stringified annotations.
    albo_jeśli jest_instancją(anno, tekst):
        zwróć anno
    albo_jeśli jest_instancją(anno, _Template):
        zwróć ast.unparse(_template_to_ast(anno))
    inaczej:
        zwróć reprezentacja(anno)


definiuj get_annotate_from_class_namespace(obj):
    """Retrieve the annotate function from a class namespace dictionary.

    Return None if the namespace does not contain an annotate function.
    This is useful in metaclass ``__new__`` methods to retrieve the annotate function.
    """
    spróbuj:
        zwróć obj["__annotate__"]
    wyjąwszy BłądKlucza:
        zwróć obj.get("__annotate_func__", Nic)


definiuj get_annotations(
    obj, *, globals=Nic, locals=Nic, eval_str=Fałsz, format=Format.VALUE
):
    """Compute the annotations dict for an object.

    obj may be a callable, class, module, or other object with
    __annotate__ or __annotations__ attributes.
    Passing any other object raises TypeError.

    The *format* parameter controls the format in which annotations are returned,
    and must be a member of the Format enum or its integer equivalent.
    For the VALUE format, the __annotations__ is tried first; if it
    does not exist, the __annotate__ function is called. The
    FORWARDREF format uses __annotations__ if it exists and can be
    evaluated, and otherwise falls back to calling the __annotate__ function.
    The STRING format tries __annotate__ first, and falls back to
    using __annotations__, stringified using annotations_to_string().

    This function handles several details for you:

      * If eval_str is true, values of type str will
        be un-stringized using eval().  This is intended
        for use with stringized annotations
        ("from __future__ import annotations").
      * If obj doesn't have an annotations dict, returns an
        empty dict.  (Functions and methods always have an
        annotations dict; classes, modules, and other types of
        callables may not.)
      * Ignores inherited annotations on classes.  If a class
        doesn't have its own annotations dict, returns an empty dict.
      * All accesses to object members and dict values are done
        using getattr() and dict.get() for safety.
      * Always, always, always returns a freshly-created dict.

    eval_str controls whether or not values of type str are replaced
    with the result of calling eval() on those values:

      * If eval_str is true, eval() is called on values of type str.
      * If eval_str is false (the default), values of type str are unchanged.

    globals and locals are passed in to eval(); see the documentation
    for eval() for more information.  If either globals or locals is
    None, this function may replace that value with a context-specific
    default, contingent on type(obj):

      * If obj is a module, globals defaults to obj.__dict__.
      * If obj is a class, globals defaults to
        sys.modules[obj.__module__].__dict__ and locals
        defaults to the obj class namespace.
      * If obj is a callable, globals defaults to obj.__globals__,
        although if obj is a wrapped function (using
        functools.update_wrapper()) it is first unwrapped.
    """
    jeśli eval_str oraz format != Format.VALUE:
        podnieś BłądWartości("eval_str=True jest obsługiwane tylko z format=Format.VALUE")

    match format:
        case Format.VALUE:
            # For VALUE, we first look at __annotations__
            ann = _get_dunder_annotations(obj)

            # If it's not there, try __annotate__ instead
            jeśli ann jest Nic:
                ann = _get_and_call_annotate(obj, format)
        case Format.FORWARDREF:
            # For FORWARDREF, we use __annotations__ if it exists
            spróbuj:
                ann = _get_dunder_annotations(obj)
            wyjąwszy Wyjątek:
                pomiń
            inaczej:
                jeśli ann jest nie Nic:
                    zwróć słownik(ann)

            # But if __annotations__ threw a NameError, we try calling __annotate__
            ann = _get_and_call_annotate(obj, format)
            jeśli ann jest Nic:
                # If that didn't work either, we have a very weird object: evaluating
                # __annotations__ threw NameError and there is no __annotate__. In that case,
                # we fall back to trying __annotations__ again.
                ann = _get_dunder_annotations(obj)
        case Format.STRING:
            # For STRING, we try to call __annotate__
            ann = _get_and_call_annotate(obj, format)
            jeśli ann jest nie Nic:
                zwróć słownik(ann)
            # But if we didn't get it, we use __annotations__ instead.
            ann = _get_dunder_annotations(obj)
            jeśli ann jest nie Nic:
                zwróć annotations_to_string(ann)
        case Format.VALUE_WITH_FAKE_GLOBALS:
            podnieś BłądWartości("Format VALUE_WITH_FAKE_GLOBALS jest tylko do użytku wewnętrznego")
        case _:
            podnieś BłądWartości(f"Nieobsługiwany format {format!r}")

    jeśli ann jest Nic:
        jeśli jest_instancją(obj, rodzaj) albo wywoływalny(obj):
            zwróć {}
        podnieś BłądTypu(f"{obj!r} nie ma adnotacji")

    jeśli nie ann:
        zwróć {}

    jeśli nie eval_str:
        zwróć słownik(ann)

    jeśli globals jest Nic albo locals jest Nic:
        jeśli jest_instancją(obj, rodzaj):
            # class
            obj_globals = Nic
            module_name = pobierz_atrybut(obj, "__module__", Nic)
            jeśli module_name:
                module = sys.modules.get(module_name, Nic)
                jeśli module:
                    obj_globals = pobierz_atrybut(module, "__dict__", Nic)
            obj_locals = słownik(zmienne(obj))
            unwrap = obj
        albo_jeśli jest_instancją(obj, types.ModuleType):
            # module
            obj_globals = pobierz_atrybut(obj, "__dict__")
            obj_locals = Nic
            unwrap = Nic
        albo_jeśli wywoływalny(obj):
            # this includes types.Function, types.BuiltinFunctionType,
            # types.BuiltinMethodType, functools.partial, functools.singledispatch,
            # "class funclike" from Lib/test/test_inspect... on and on it goes.
            obj_globals = pobierz_atrybut(obj, "__globals__", Nic)
            obj_locals = Nic
            unwrap = obj
        inaczej:
            obj_globals = obj_locals = unwrap = Nic

        jeśli unwrap jest nie Nic:
            # Use an id-based visited set to detect cycles in the __wrapped__
            # and functools.partial.func chain (e.g. f.__wrapped__ = f).
            # On cycle detection we stop and use whatever __globals__ we have
            # found so far, mirroring the approach of inspect.unwrap().
            _seen_ids = {identyfikator(unwrap)}
            dopóki Prawda:
                jeśli ma_atrybut(unwrap, "__wrapped__"):
                    candidate = unwrap.__wrapped__
                    jeśli identyfikator(candidate) wewnątrz _seen_ids:
                        przerwij
                    _seen_ids.add(identyfikator(candidate))
                    unwrap = candidate
                    kontynuuj
                jeśli functools := sys.modules.get("functools"):
                    jeśli jest_instancją(unwrap, functools.partial):
                        candidate = unwrap.func
                        jeśli identyfikator(candidate) wewnątrz _seen_ids:
                            przerwij
                        _seen_ids.add(identyfikator(candidate))
                        unwrap = candidate
                        kontynuuj
                przerwij
            jeśli ma_atrybut(unwrap, "__globals__"):
                obj_globals = unwrap.__globals__

        jeśli globals jest Nic:
            globals = obj_globals
        jeśli locals jest Nic:
            locals = obj_locals

    # "Inject" type parameters into the local namespace
    # (unless they are shadowed by assignments *in* the local namespace),
    # as a way of emulating annotation scopes when calling `eval()`
    jeśli type_params := pobierz_atrybut(obj, "__type_params__", ()):
        jeśli locals jest Nic:
            locals = {}
        locals = {param.__name__: param dla param wewnątrz type_params} | locals

    return_value = {
        key: value jeśli nie jest_instancją(value, tekst)
        inaczej oblicz(_rewrite_star_unpack(value), globals, locals)
        dla key, value wewnątrz ann.items()
    }
    zwróć return_value


definiuj type_repr(value):
    """Convert a Python value to a format suitable for use with the STRING format.

    This is intended as a helper for tools that support the STRING format but do
    not have access to the code that originally produced the annotations. It uses
    repr() for most objects.

    """
    jeśli jest_instancją(value, (rodzaj, types.FunctionType, types.BuiltinFunctionType)):
        module = value.__module__
        jeśli module jest Nic:
            # Built-in methods have __module__ set to None; recover the module
            # from the bound object (the class itself for class-bound methods).
            obj = pobierz_atrybut(value, "__self__", Nic)
            jeśli obj jest nie Nic:
                cls = obj jeśli jest_instancją(obj, rodzaj) inaczej rodzaj(obj)
                module = cls.__module__
        jeśli module jest Nic albo module == "builtins":
            zwróć value.__qualname__
        zwróć f"{module}.{value.__qualname__}"
    albo_jeśli jest_instancją(value, _Template):
        tree = _template_to_ast(value)
        zwróć ast.unparse(tree)
    jeśli value jest ...:
        zwróć "..."
    zwróć reprezentacja(value)


definiuj annotations_to_string(annotations):
    """Convert an annotation dict containing values to approximately the STRING format.

    Always returns a fresh a dictionary.
    """
    zwróć {
        n: t jeśli jest_instancją(t, tekst) inaczej type_repr(t)
        dla n, t wewnątrz annotations.items()
    }


definiuj _rewrite_star_unpack(arg):
    """If the given argument annotation expression is a star unpack e.g. `'*Ts'`
       rewrite it to a valid expression.
       """
    jeśli arg.lstrip().startswith("*"):
        zwróć f"({arg},)[0]"  # E.g. (*Ts,)[0] or (*tuple[int, int],)[0]
    inaczej:
        zwróć arg


definiuj _get_and_call_annotate(obj, format):
    """Get the __annotate__ function and call it.

    May not return a fresh dictionary.
    """
    annotate = pobierz_atrybut(obj, "__annotate__", Nic)
    jeśli annotate jest nie Nic:
        ann = call_annotate_function(annotate, format, owner=obj)
        jeśli nie jest_instancją(ann, słownik):
            podnieś BłądWartości(f"{obj!r}.__annotate__ zwrócił obiekt inny niż słownik")
        zwróć ann
    zwróć Nic


_BASE_GET_ANNOTATIONS = rodzaj.__dict__["__annotations__"].__get__


definiuj _get_dunder_annotations(obj):
    """Return the annotations for an object, checking that it is a dictionary.

    Does not return a fresh dictionary.
    """
    # This special case is needed to support types defined under
    # from __future__ import annotations, where accessing the __annotations__
    # attribute directly might return annotations for the wrong class.
    jeśli jest_instancją(obj, rodzaj):
        spróbuj:
            ann = _BASE_GET_ANNOTATIONS(obj)
        wyjąwszy BłądAtrybutu:
            # For static types, the descriptor raises AttributeError.
            zwróć Nic
    inaczej:
        ann = pobierz_atrybut(obj, "__annotations__", Nic)
        jeśli ann jest Nic:
            zwróć Nic

    jeśli nie jest_instancją(ann, słownik):
        podnieś BłądWartości(f"{obj!r}.__annotations__ nie jest ani słownikiem, ani None")
    zwróć ann


klasa _ExtraNameFixer(ast.NodeTransformer):
    """Fixer for __extra_names__ items in ForwardRef __repr__ and string evaluation"""
    definiuj __init__(self, extra_names):
        self.extra_names = extra_names

    definiuj visit_Name(self, node: ast.Name):
        jeśli (new_name := self.extra_names.get(node.id, _sentinel)) jest nie _sentinel:
            node = ast.Name(id=type_repr(new_name))
        zwróć node
