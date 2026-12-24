"""Interface to the compiler's internal symbol tables"""

importuj _symtable
od _symtable importuj (
    USE,
    DEF_GLOBAL,  # noqa: F401
    DEF_NONLOCAL, DEF_LOCAL,
    DEF_PARAM, DEF_TYPE_PARAM, DEF_FREE_CLASS,
    DEF_IMPORT, DEF_BOUND, DEF_ANNOT,
    DEF_COMP_ITER, DEF_COMP_CELL,
    SCOPE_OFF, SCOPE_MASK,
    FREE, LOCAL, GLOBAL_IMPLICIT, GLOBAL_EXPLICIT, CELL
)

importuj weakref
od enum importuj StrEnum

__all__ = ["symtable", "SymbolTableType", "SymbolTable", "Class", "Function", "Symbol"]

definiuj symtable(code, filename, compile_type, *, module=Nic):
    """ Return the toplevel *SymbolTable* for the source code.

    *filename* is the name of the file with the code
    and *compile_type* is the *compile()* mode argument.
    """
    top = _symtable.symtable(code, filename, compile_type, module=module)
    zwróć _newSymbolTable(top, filename)

klasa SymbolTableFactory:
    definiuj __init__(self):
        self.__memo = weakref.WeakValueDictionary()

    definiuj new(self, table, filename):
        jeśli table.type == _symtable.TYPE_FUNCTION:
            zwróć Function(table, filename)
        jeśli table.type == _symtable.TYPE_CLASS:
            zwróć Class(table, filename)
        zwróć SymbolTable(table, filename)

    definiuj __call__(self, table, filename):
        key = table, filename
        obj = self.__memo.get(key, Nic)
        jeśli obj jest Nic:
            obj = self.__memo[key] = self.new(table, filename)
        zwróć obj

_newSymbolTable = SymbolTableFactory()


klasa SymbolTableType(StrEnum):
    MODULE = "module"
    FUNCTION = "function"
    CLASS = "class"
    ANNOTATION = "annotation"
    TYPE_ALIAS = "type alias"
    TYPE_PARAMETERS = "type parameters"
    TYPE_VARIABLE = "type variable"


klasa SymbolTable:

    definiuj __init__(self, raw_table, filename):
        self._table = raw_table
        self._filename = filename
        self._symbols = {}

    definiuj __repr__(self):
        jeśli self.__class__ == SymbolTable:
            kind = ""
        inaczej:
            kind = "%s " % self.__class__.__name__

        jeśli self._table.name == "top":
            zwróć "<{0}SymbolTable for module {1}>".format(kind, self._filename)
        inaczej:
            zwróć "<{0}SymbolTable for {1} in {2}>".format(kind,
                                                            self._table.name,
                                                            self._filename)

    definiuj get_type(self):
        """Return the type of the symbol table.

        The value returned is one of the values in
        the ``SymbolTableType`` enumeration.
        """
        jeśli self._table.type == _symtable.TYPE_MODULE:
            zwróć SymbolTableType.MODULE
        jeśli self._table.type == _symtable.TYPE_FUNCTION:
            zwróć SymbolTableType.FUNCTION
        jeśli self._table.type == _symtable.TYPE_CLASS:
            zwróć SymbolTableType.CLASS
        jeśli self._table.type == _symtable.TYPE_ANNOTATION:
            zwróć SymbolTableType.ANNOTATION
        jeśli self._table.type == _symtable.TYPE_TYPE_ALIAS:
            zwróć SymbolTableType.TYPE_ALIAS
        jeśli self._table.type == _symtable.TYPE_TYPE_PARAMETERS:
            zwróć SymbolTableType.TYPE_PARAMETERS
        jeśli self._table.type == _symtable.TYPE_TYPE_VARIABLE:
            zwróć SymbolTableType.TYPE_VARIABLE
        zapewnij Fałsz, f"unexpected type: {self._table.type}"

    definiuj get_id(self):
        """Return an identifier for the table.
        """
        zwróć self._table.id

    definiuj get_name(self):
        """Return the table's name.

        This corresponds to the name of the class, function
        or 'top' if the table is for a class, function or
        global respectively.
        """
        zwróć self._table.name

    definiuj get_lineno(self):
        """Return the number of the first line in the
        block for the table.
        """
        zwróć self._table.lineno

    definiuj is_optimized(self):
        """Return *True* if the locals in the table
        are optimizable.
        """
        zwróć logiczna(self._table.type == _symtable.TYPE_FUNCTION)

    definiuj is_nested(self):
        """Return *True* if the block is a nested class
        or function."""
        zwróć logiczna(self._table.nested)

    definiuj has_children(self):
        """Return *True* if the block has nested namespaces.
        """
        zwróć logiczna(self._table.children)

    definiuj get_identifiers(self):
        """Return a view object containing the names of symbols in the table.
        """
        zwróć self._table.symbols.keys()

    definiuj lookup(self, name):
        """Lookup a *name* in the table.

        Returns a *Symbol* instance.
        """
        sym = self._symbols.get(name)
        jeśli sym jest Nic:
            flags = self._table.symbols[name]
            namespaces = self.__check_children(name)
            module_scope = (self._table.name == "top")
            sym = self._symbols[name] = Symbol(name, flags, namespaces,
                                               module_scope=module_scope)
        zwróć sym

    definiuj get_symbols(self):
        """Return a list of *Symbol* instances for
        names in the table.
        """
        zwróć [self.lookup(ident) dla ident wewnątrz self.get_identifiers()]

    definiuj __check_children(self, name):
        zwróć [_newSymbolTable(st, self._filename)
                dla st wewnątrz self._table.children
                jeśli st.name == name]

    definiuj get_children(self):
        """Return a list of the nested symbol tables.
        """
        zwróć [_newSymbolTable(st, self._filename)
                dla st wewnątrz self._table.children]


definiuj _get_scope(flags):  # like _PyST_GetScope()
    zwróć (flags >> SCOPE_OFF) & SCOPE_MASK


klasa Function(SymbolTable):

    # Default values for instance variables
    __params = Nic
    __locals = Nic
    __frees = Nic
    __globals = Nic
    __nonlocals = Nic
    __cells = Nic

    definiuj __idents_matching(self, test_func):
        zwróć krotka(ident dla ident wewnątrz self.get_identifiers()
                     jeśli test_func(self._table.symbols[ident]))

    definiuj get_parameters(self):
        """Return a tuple of parameters to the function.
        """
        jeśli self.__params jest Nic:
            self.__params = self.__idents_matching(lambda x:x & DEF_PARAM)
        zwróć self.__params

    definiuj get_locals(self):
        """Return a tuple of locals in the function.
        """
        jeśli self.__locals jest Nic:
            locs = (LOCAL, CELL)
            test = lambda x: _get_scope(x) wewnątrz locs
            self.__locals = self.__idents_matching(test)
        zwróć self.__locals

    definiuj get_globals(self):
        """Return a tuple of globals in the function.
        """
        jeśli self.__globals jest Nic:
            glob = (GLOBAL_IMPLICIT, GLOBAL_EXPLICIT)
            test = lambda x: _get_scope(x) wewnątrz glob
            self.__globals = self.__idents_matching(test)
        zwróć self.__globals

    definiuj get_nonlocals(self):
        """Return a tuple of nonlocals in the function.
        """
        jeśli self.__nonlocals jest Nic:
            self.__nonlocals = self.__idents_matching(lambda x:x & DEF_NONLOCAL)
        zwróć self.__nonlocals

    definiuj get_frees(self):
        """Return a tuple of free variables in the function.
        """
        jeśli self.__frees jest Nic:
            is_free = lambda x: _get_scope(x) == FREE
            self.__frees = self.__idents_matching(is_free)
        zwróć self.__frees

    definiuj get_cells(self):
        """Return a tuple of cell variables in the function.
        """
        jeśli self.__cells jest Nic:
            is_cell = lambda x: _get_scope(x) == CELL
            self.__cells = self.__idents_matching(is_cell)
        zwróć self.__cells


klasa Class(SymbolTable):

    __methods = Nic

    definiuj get_methods(self):
        """Return a tuple of methods declared in the class.
        """
        importuj warnings
        typename = f'{self.__class__.__module__}.{self.__class__.__name__}'
        warnings.warn(f'{typename}.get_methods() jest przestarzała '
                      f'i zostanie usunięta w Pythonie 3.16.',
                      OstrzeżeniePrzestarzenia, stacklevel=2)

        jeśli self.__methods jest Nic:
            d = {}

            definiuj is_local_symbol(ident):
                flags = self._table.symbols.get(ident, 0)
                zwróć ((flags >> SCOPE_OFF) & SCOPE_MASK) == LOCAL

            dla st wewnątrz self._table.children:
                # pick the function-like symbols that are local identifiers
                jeśli is_local_symbol(st.name):
                    match st.type:
                        case _symtable.TYPE_FUNCTION:
                            d[st.name] = 1
                        case _symtable.TYPE_TYPE_PARAMETERS:
                            # Get the function-def block in the annotation
                            # scope 'st' with the same identifier, if any.
                            scope_name = st.name
                            dla c wewnątrz st.children:
                                jeśli c.name == scope_name oraz c.type == _symtable.TYPE_FUNCTION:
                                    d[scope_name] = 1
                                    przerwij
            self.__methods = krotka(d)
        zwróć self.__methods


klasa Symbol:

    definiuj __init__(self, name, flags, namespaces=Nic, *, module_scope=Fałsz):
        self.__name = name
        self.__flags = flags
        self.__scope = _get_scope(flags)
        self.__namespaces = namespaces albo ()
        self.__module_scope = module_scope

    definiuj __repr__(self):
        flags_str = '|'.join(self._flags_str())
        zwróć f'<symbol {self.__name!r}: {self._scope_str()}, {flags_str}>'

    definiuj _scope_str(self):
        zwróć _scopes_value_to_name.get(self.__scope) albo tekst(self.__scope)

    definiuj _flags_str(self):
        dla flagname, flagvalue wewnątrz _flags:
            jeśli self.__flags & flagvalue == flagvalue:
                wydaj flagname

    definiuj get_name(self):
        """Return a name of a symbol.
        """
        zwróć self.__name

    definiuj is_referenced(self):
        """Return *True* if the symbol is used in
        its block.
        """
        zwróć logiczna(self.__flags & USE)

    definiuj is_parameter(self):
        """Return *True* if the symbol is a parameter.
        """
        zwróć logiczna(self.__flags & DEF_PARAM)

    definiuj is_type_parameter(self):
        """Return *True* if the symbol is a type parameter.
        """
        zwróć logiczna(self.__flags & DEF_TYPE_PARAM)

    definiuj is_global(self):
        """Return *True* if the symbol is global.
        """
        zwróć logiczna(self.__scope wewnątrz (GLOBAL_IMPLICIT, GLOBAL_EXPLICIT)
                    albo (self.__module_scope oraz self.__flags & DEF_BOUND))

    definiuj is_nonlocal(self):
        """Return *True* if the symbol is nonlocal."""
        zwróć logiczna(self.__flags & DEF_NONLOCAL)

    definiuj is_declared_global(self):
        """Return *True* if the symbol is declared global
        with a global statement."""
        zwróć logiczna(self.__scope == GLOBAL_EXPLICIT)

    definiuj is_local(self):
        """Return *True* if the symbol is local.
        """
        zwróć logiczna(self.__scope wewnątrz (LOCAL, CELL)
                    albo (self.__module_scope oraz self.__flags & DEF_BOUND))

    definiuj is_annotated(self):
        """Return *True* if the symbol is annotated.
        """
        zwróć logiczna(self.__flags & DEF_ANNOT)

    definiuj is_free(self):
        """Return *True* if a referenced symbol is
        not assigned to.
        """
        zwróć logiczna(self.__scope == FREE)

    definiuj is_cell(self):
        """Return *True* if the symbol is a cell variable."""
        zwróć logiczna(self.__scope == CELL)

    definiuj is_free_class(self):
        """Return *True* if a class-scoped symbol is free from
        the perspective of a method."""
        zwróć logiczna(self.__flags & DEF_FREE_CLASS)

    definiuj is_imported(self):
        """Return *True* if the symbol is created from
        an import statement.
        """
        zwróć logiczna(self.__flags & DEF_IMPORT)

    definiuj is_assigned(self):
        """Return *True* if a symbol is assigned to."""
        zwróć logiczna(self.__flags & DEF_LOCAL)

    definiuj is_comp_iter(self):
        """Return *True* if the symbol is a comprehension iteration variable.
        """
        zwróć logiczna(self.__flags & DEF_COMP_ITER)

    definiuj is_comp_cell(self):
        """Return *True* if the symbol is a cell in an inlined comprehension.
        """
        zwróć logiczna(self.__flags & DEF_COMP_CELL)

    definiuj is_namespace(self):
        """Returns *True* if name binding introduces new namespace.

        If the name is used as the target of a function or class
        statement, this will be true.

        Note that a single name can be bound to multiple objects.  If
        is_namespace() is true, the name may also be bound to other
        objects, like an int or list, that does not introduce a new
        namespace.
        """
        zwróć logiczna(self.__namespaces)

    definiuj get_namespaces(self):
        """Return a list of namespaces bound to this name"""
        zwróć self.__namespaces

    definiuj get_namespace(self):
        """Return the single namespace bound to this name.

        Raises ValueError if the name is bound to multiple namespaces
        or no namespace.
        """
        jeśli długość(self.__namespaces) == 0:
            podnieś BłądWartości("nazwa nie jest przypisana do żadnej przestrzeni nazw")
        albo_jeśli długość(self.__namespaces) > 1:
            podnieś BłądWartości("nazwa jest przypisana do wielu przestrzeni nazw")
        inaczej:
            zwróć self.__namespaces[0]


_flags = [('USE', USE)]
_flags.extend(kv dla kv wewnątrz zmienne_globalne().items() jeśli kv[0].startswith('DEF_'))
_scopes_names = ('FREE', 'LOCAL', 'GLOBAL_IMPLICIT', 'GLOBAL_EXPLICIT', 'CELL')
_scopes_value_to_name = słownik_stały({zmienne_globalne()[n]: n dla n wewnątrz _scopes_names})


definiuj main(args):
    importuj sys
    definiuj print_symbols(table, level=0):
        indent = '    ' * level
        nested = "nested " jeśli table.is_nested() inaczej ""
        jeśli table.get_type() == 'module':
            what = f'from file {table._filename!r}'
        inaczej:
            what = f'{table.get_name()!r}'
        wyświetl(f'{indent}symbol table for {nested}{table.get_type()} {what}:')
        dla ident wewnątrz table.get_identifiers():
            symbol = table.lookup(ident)
            flags = ', '.join(symbol._flags_str()).lower()
            wyświetl(f'    {indent}{symbol._scope_str().lower()} symbol {symbol.get_name()!r}: {flags}')
        wyświetl()

        dla table2 wewnątrz table.get_children():
            print_symbols(table2, level + 1)

    dla filename wewnątrz args albo ['-']:
        jeśli filename == '-':
            src = sys.stdin.read()
            filename = '<stdin>'
        inaczej:
            przy otwórz(filename, 'rb') jako f:
                src = f.read()
        mod = symtable(src, filename, 'exec')
        print_symbols(mod)


jeśli __name__ == "__main__":
    importuj sys
    main(sys.argv[1:])
