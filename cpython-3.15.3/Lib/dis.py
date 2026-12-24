"""Disassembler of Python byte code into mnemonics."""

importuj sys
importuj types
importuj collections
importuj io

od opcode importuj *
od opcode importuj (
    __all__ jako _opcodes_all,
    _cache_format,
    _inline_cache_entries,
    _nb_ops,
    _common_constants,
    _intrinsic_1_descs,
    _intrinsic_2_descs,
    _special_method_names,
    _specializations,
    _specialized_opmap,
)

od _opcode importuj get_executor

__all__ = ["code_info", "dis", "disassemble", "distb", "disco",
           "findlinestarts", "findlabels", "show_code",
           "get_instructions", "Instruction", "Bytecode"] + _opcodes_all
usuń _opcodes_all

_have_code = (types.MethodType, types.FunctionType, types.CodeType,
              metoda_klasowa, metoda_statyczna, rodzaj)

CONVERT_VALUE = opmap['CONVERT_VALUE']

SET_FUNCTION_ATTRIBUTE = opmap['SET_FUNCTION_ATTRIBUTE']
FUNCTION_ATTR_FLAGS = ('defaults', 'kwdefaults', 'annotations', 'closure', 'annotate')

ENTER_EXECUTOR = opmap['ENTER_EXECUTOR']
IMPORT_NAME = opmap['IMPORT_NAME']
LOAD_GLOBAL = opmap['LOAD_GLOBAL']
LOAD_SMALL_INT = opmap['LOAD_SMALL_INT']
BINARY_OP = opmap['BINARY_OP']
JUMP_BACKWARD = opmap['JUMP_BACKWARD']
FOR_ITER = opmap['FOR_ITER']
SEND = opmap['SEND']
LOAD_ATTR = opmap['LOAD_ATTR']
LOAD_SUPER_ATTR = opmap['LOAD_SUPER_ATTR']
CALL_INTRINSIC_1 = opmap['CALL_INTRINSIC_1']
CALL_INTRINSIC_2 = opmap['CALL_INTRINSIC_2']
LOAD_COMMON_CONSTANT = opmap['LOAD_COMMON_CONSTANT']
LOAD_SPECIAL = opmap['LOAD_SPECIAL']
LOAD_FAST_LOAD_FAST = opmap['LOAD_FAST_LOAD_FAST']
LOAD_FAST_BORROW_LOAD_FAST_BORROW = opmap['LOAD_FAST_BORROW_LOAD_FAST_BORROW']
STORE_FAST_LOAD_FAST = opmap['STORE_FAST_LOAD_FAST']
STORE_FAST_STORE_FAST = opmap['STORE_FAST_STORE_FAST']
IS_OP = opmap['IS_OP']
CONTAINS_OP = opmap['CONTAINS_OP']
END_ASYNC_FOR = opmap['END_ASYNC_FOR']

CACHE = opmap["CACHE"]

_all_opname = lista(opname)
_all_opmap = słownik(opmap)
dla name, op wewnątrz _specialized_opmap.items():
    # fill opname and opmap
    zapewnij op < długość(_all_opname)
    _all_opname[op] = name
    _all_opmap[name] = op

deoptmap = {
    specialized: base dla base, family wewnątrz _specializations.items() dla specialized wewnątrz family
}

definiuj _try_compile(source, name):
    """Attempts to compile the given source, first as an expression and
       then as a statement if the first approach fails.

       Utility function to accept strings in functions that otherwise
       expect code objects
    """
    spróbuj:
        zwróć skompiluj(source, name, 'eval')
    wyjąwszy BłądSkładni:
        pomiń
    zwróć skompiluj(source, name, 'exec')

definiuj dis(x=Nic, *, file=Nic, depth=Nic, show_caches=Fałsz, adaptive=Fałsz,
        show_offsets=Fałsz, show_positions=Fałsz):
    """Disassemble classes, methods, functions, and other compiled objects.

    With no argument, disassemble the last traceback.

    Compiled objects currently include generator objects, async generator
    objects, and coroutine objects, all of which store their code object
    in a special attribute.
    """
    jeśli x jest Nic:
        distb(file=file, show_caches=show_caches, adaptive=adaptive,
              show_offsets=show_offsets, show_positions=show_positions)
        zwróć
    # Extract functions from methods.
    jeśli ma_atrybut(x, '__func__'):
        x = x.__func__
    # Extract compiled code objects from...
    jeśli ma_atrybut(x, '__code__'):  # ...a function, or
        x = x.__code__
    albo_jeśli ma_atrybut(x, 'gi_code'):  #...a generator object, or
        x = x.gi_code
    albo_jeśli ma_atrybut(x, 'ag_code'):  #...an asynchronous generator object, or
        x = x.ag_code
    albo_jeśli ma_atrybut(x, 'cr_code'):  #...a coroutine.
        x = x.cr_code
    # Perform the disassembly.
    jeśli ma_atrybut(x, '__dict__'):  # Class or module
        items = posortuj(x.__dict__.items())
        dla name, x1 wewnątrz items:
            jeśli jest_instancją(x1, _have_code):
                wyświetl("Disassembly of %s:" % name, file=file)
                spróbuj:
                    dis(x1, file=file, depth=depth, show_caches=show_caches, adaptive=adaptive, show_offsets=show_offsets, show_positions=show_positions)
                wyjąwszy BłądTypu jako msg:
                    wyświetl("Sorry:", msg, file=file)
                wyświetl(file=file)
    albo_jeśli ma_atrybut(x, 'co_code'): # Code object
        _disassemble_recursive(x, file=file, depth=depth, show_caches=show_caches, adaptive=adaptive, show_offsets=show_offsets, show_positions=show_positions)
    albo_jeśli jest_instancją(x, (bajty, tablica_bajtów)): # Raw bytecode
        labels_map = _make_labels_map(x)
        label_width = 4 + długość(tekst(długość(labels_map)))
        formatter = Formatter(file=file,
                              offset_width=długość(tekst(maksimum(długość(x) - 2, 9999))) jeśli show_offsets inaczej 0,
                              label_width=label_width,
                              show_caches=show_caches)
        arg_resolver = ArgResolver(labels_map=labels_map)
        _disassemble_bytes(x, arg_resolver=arg_resolver, formatter=formatter)
    albo_jeśli jest_instancją(x, tekst):    # Source code
        _disassemble_str(x, file=file, depth=depth, show_caches=show_caches, adaptive=adaptive, show_offsets=show_offsets, show_positions=show_positions)
    inaczej:
        podnieś BłądTypu("nie wiem, jak rozłożyć obiekty %s na instrukcje" %
                        rodzaj(x).__name__)

definiuj distb(tb=Nic, *, file=Nic, show_caches=Fałsz, adaptive=Fałsz, show_offsets=Fałsz, show_positions=Fałsz):
    """Disassemble a traceback (default: last traceback)."""
    jeśli tb jest Nic:
        spróbuj:
            jeśli ma_atrybut(sys, 'last_exc'):
                tb = sys.last_exc.__traceback__
            inaczej:
                tb = sys.last_traceback
        wyjąwszy BłądAtrybutu:
            podnieś BłądWykonania("brak ostatniego śladu stosu do zdisasemblowania") od Nic
        dopóki tb.tb_next: tb = tb.tb_next
    disassemble(tb.tb_frame.f_code, tb.tb_lasti, file=file, show_caches=show_caches, adaptive=adaptive, show_offsets=show_offsets, show_positions=show_positions)

# The inspect module interrogates this dictionary to build its
# list of CO_* constants. It is also used by pretty_flags to
# turn the co_flags field into a human readable list.
COMPILER_FLAG_NAMES = {
            1: "OPTIMIZED",
            2: "NEWLOCALS",
            4: "VARARGS",
            8: "VARKEYWORDS",
           16: "NESTED",
           32: "GENERATOR",
           64: "NOFREE",
          128: "COROUTINE",
          256: "ITERABLE_COROUTINE",
          512: "ASYNC_GENERATOR",
    0x4000000: "HAS_DOCSTRING",
    0x8000000: "METHOD",
}

definiuj pretty_flags(flags):
    """Return pretty representation of code flags."""
    names = []
    dla i wewnątrz zakres(32):
        flag = 1<<i
        jeśli flags & flag:
            names.append(COMPILER_FLAG_NAMES.get(flag, szesnastkowo(flag)))
            flags ^= flag
            jeśli nie flags:
                przerwij
    inaczej:
        names.append(szesnastkowo(flags))
    zwróć ", ".join(names)

klasa _Unknown:
    definiuj __repr__(self):
        zwróć "<unknown>"

# Sentinel to represent values that cannot be calculated
UNKNOWN = _Unknown()

definiuj _get_code_object(x):
    """Helper to handle methods, compiled or raw code objects, and strings."""
    # Extract functions from methods.
    jeśli ma_atrybut(x, '__func__'):
        x = x.__func__
    # Extract compiled code objects from...
    jeśli ma_atrybut(x, '__code__'):  # ...a function, or
        x = x.__code__
    albo_jeśli ma_atrybut(x, 'gi_code'):  #...a generator object, or
        x = x.gi_code
    albo_jeśli ma_atrybut(x, 'ag_code'):  #...an asynchronous generator object, or
        x = x.ag_code
    albo_jeśli ma_atrybut(x, 'cr_code'):  #...a coroutine.
        x = x.cr_code
    # Handle source code.
    jeśli jest_instancją(x, tekst):
        x = _try_compile(x, "<disassembly>")
    # By now, if we don't have a code object, we can't disassemble x.
    jeśli ma_atrybut(x, 'co_code'):
        zwróć x
    podnieś BłądTypu("nie wiem, jak rozłożyć obiekty %s na instrukcje" %
                    rodzaj(x).__name__)

definiuj _deoptop(op):
    name = _all_opname[op]
    zwróć _all_opmap[deoptmap[name]] jeśli name wewnątrz deoptmap inaczej op

definiuj _get_code_array(co, adaptive):
    jeśli adaptive:
        code = co._co_code_adaptive
        res = []
        found = Fałsz
        dla i wewnątrz zakres(0, długość(code), 2):
            op, arg = code[i], code[i+1]
            jeśli op == ENTER_EXECUTOR:
                spróbuj:
                    ex = get_executor(co, i)
                wyjąwszy (BłądWartości, BłądWykonania):
                    ex = Nic

                jeśli ex:
                    op, arg = ex.get_opcode(), ex.get_oparg()
                    found = Prawda

            res.append(op.to_bytes())
            res.append(arg.to_bytes())
        zwróć code jeśli nie found inaczej b''.join(res)
    inaczej:
        zwróć co.co_code

definiuj code_info(x):
    """Formatted details of methods, functions, or code."""
    zwróć _format_code_info(_get_code_object(x))

definiuj _format_code_info(co):
    lines = []
    lines.append("Name:              %s" % co.co_name)
    lines.append("Filename:          %s" % co.co_filename)
    lines.append("Argument count:    %s" % co.co_argcount)
    lines.append("Positional-only arguments: %s" % co.co_posonlyargcount)
    lines.append("Kw-only arguments: %s" % co.co_kwonlyargcount)
    lines.append("Number of locals:  %s" % co.co_nlocals)
    lines.append("Stack size:        %s" % co.co_stacksize)
    lines.append("Flags:             %s" % pretty_flags(co.co_flags))
    jeśli co.co_consts:
        lines.append("Constants:")
        dla i_c wewnątrz wylicz(co.co_consts):
            lines.append("%4d: %r" % i_c)
    jeśli co.co_names:
        lines.append("Names:")
        dla i_n wewnątrz wylicz(co.co_names):
            lines.append("%4d: %s" % i_n)
    jeśli co.co_varnames:
        lines.append("Variable names:")
        dla i_n wewnątrz wylicz(co.co_varnames):
            lines.append("%4d: %s" % i_n)
    jeśli co.co_freevars:
        lines.append("Free variables:")
        dla i_n wewnątrz wylicz(co.co_freevars):
            lines.append("%4d: %s" % i_n)
    jeśli co.co_cellvars:
        lines.append("Cell variables:")
        dla i_n wewnątrz wylicz(co.co_cellvars):
            lines.append("%4d: %s" % i_n)
    zwróć "\n".join(lines)

definiuj show_code(co, *, file=Nic):
    """Print details of methods, functions, or code to *file*.

    If *file* is not provided, the output is printed on stdout.
    """
    wyświetl(code_info(co), file=file)

Positions = collections.namedtuple(
    'Positions',
    [
        'lineno',
        'end_lineno',
        'col_offset',
        'end_col_offset',
    ],
    defaults=[Nic] * 4
)

_Instruction = collections.namedtuple(
    "_Instruction",
    [
        'opname',
        'opcode',
        'arg',
        'argval',
        'argrepr',
        'offset',
        'start_offset',
        'starts_line',
        'line_number',
        'label',
        'positions',
        'cache_info',
    ],
    defaults=[Nic, Nic, Nic]
)

_Instruction.opname.__doc__ = "Human readable name for operation"
_Instruction.opcode.__doc__ = "Numeric code for operation"
_Instruction.arg.__doc__ = "Numeric argument to operation (if any), otherwise None"
_Instruction.argval.__doc__ = "Resolved arg value (if known), otherwise same as arg"
_Instruction.argrepr.__doc__ = "Human readable description of operation argument"
_Instruction.offset.__doc__ = "Start index of operation within bytecode sequence"
_Instruction.start_offset.__doc__ = (
    "Start index of operation within bytecode sequence, including extended args if present; "
    "otherwise equal to Instruction.offset"
)
_Instruction.starts_line.__doc__ = "True if this opcode starts a source line, otherwise False"
_Instruction.line_number.__doc__ = "source line number associated with this opcode (if any), otherwise None"
_Instruction.label.__doc__ = "A label (int > 0) if this instruction is a jump target, otherwise None"
_Instruction.positions.__doc__ = "dis.Positions object holding the span of source code covered by this instruction"
_Instruction.cache_info.__doc__ = "list of (name, size, data), one for each cache entry of the instruction"

_ExceptionTableEntryBase = collections.namedtuple("_ExceptionTableEntryBase",
    "start end target depth lasti")

klasa _ExceptionTableEntry(_ExceptionTableEntryBase):
    pomiń

_OPNAME_WIDTH = 20
_OPARG_WIDTH = 5

definiuj _get_cache_size(opname):
    zwróć _inline_cache_entries.get(opname, 0)

definiuj _get_jump_target(op, arg, offset):
    """Gets the bytecode offset of the jump target if this is a jump instruction.

    Otherwise return None.
    """
    deop = _deoptop(op)
    caches = _get_cache_size(_all_opname[deop])
    jeśli deop wewnątrz hasjrel:
        jeśli _is_backward_jump(deop):
            arg = -arg
        target = offset + 2 + arg*2
        target += 2 * caches
    albo_jeśli deop wewnątrz hasjabs:
        target = arg*2
    inaczej:
        target = Nic
    zwróć target

klasa Instruction(_Instruction):
    """Details for a bytecode operation.

       Defined fields:
         opname - human readable name for operation
         opcode - numeric code for operation
         arg - numeric argument to operation (if any), otherwise None
         argval - resolved arg value (if known), otherwise same as arg
         argrepr - human readable description of operation argument
         offset - start index of operation within bytecode sequence
         start_offset - start index of operation within bytecode sequence including extended args if present;
                        otherwise equal to Instruction.offset
         starts_line - True if this opcode starts a source line, otherwise False
         line_number - source line number associated with this opcode (if any), otherwise None
         label - A label if this instruction is a jump target, otherwise None
         positions - Optional dis.Positions object holding the span of source code
                     covered by this instruction
         cache_info - information about the format and content of the instruction's cache
                        entries (if any)
    """

    @metoda_statyczna
    definiuj make(
        opname, arg, argval, argrepr, offset, start_offset, starts_line,
        line_number, label=Nic, positions=Nic, cache_info=Nic
    ):
        zwróć Instruction(opname, _all_opmap[opname], arg, argval, argrepr, offset,
                           start_offset, starts_line, line_number, label, positions, cache_info)

    @właściwość
    definiuj oparg(self):
        """Alias for Instruction.arg."""
        zwróć self.arg

    @właściwość
    definiuj baseopcode(self):
        """Numeric code for the base operation if operation is specialized.

        Otherwise equal to Instruction.opcode.
        """
        zwróć _deoptop(self.opcode)

    @właściwość
    definiuj baseopname(self):
        """Human readable name for the base operation if operation is specialized.

        Otherwise equal to Instruction.opname.
        """
        zwróć opname[self.baseopcode]

    @właściwość
    definiuj cache_offset(self):
        """Start index of the cache entries following the operation."""
        zwróć self.offset + 2

    @właściwość
    definiuj end_offset(self):
        """End index of the cache entries following the operation."""
        zwróć self.cache_offset + _get_cache_size(_all_opname[self.opcode])*2

    @właściwość
    definiuj jump_target(self):
        """Bytecode index of the jump target if this is a jump operation.

        Otherwise return None.
        """
        zwróć _get_jump_target(self.opcode, self.arg, self.offset)

    @właściwość
    definiuj is_jump_target(self):
        """True if other code jumps to here, otherwise False"""
        zwróć self.label jest nie Nic

    definiuj __str__(self):
        output = io.StringIO()
        formatter = Formatter(file=output)
        formatter.print_instruction(self, Fałsz)
        zwróć output.getvalue()


klasa Formatter:

    definiuj __init__(self, file=Nic, lineno_width=0, offset_width=0, label_width=0,
                 line_offset=0, show_caches=Fałsz, *, show_positions=Fałsz):
        """Create a Formatter

        *file* where to write the output
        *lineno_width* sets the width of the source location field (0 omits it).
        Should be large enough for a line number or full positions (depending
        on the value of *show_positions*).
        *offset_width* sets the width of the instruction offset field
        *label_width* sets the width of the label field
        *show_caches* is a boolean indicating whether to display cache lines
        *show_positions* is a boolean indicating whether full positions should
        be reported instead of only the line numbers.
        """
        self.file = file
        self.lineno_width = lineno_width
        self.offset_width = offset_width
        self.label_width = label_width
        self.show_caches = show_caches
        self.show_positions = show_positions

    definiuj print_instruction(self, instr, mark_as_current=Fałsz):
        self.print_instruction_line(instr, mark_as_current)
        jeśli self.show_caches oraz instr.cache_info:
            offset = instr.offset
            dla name, size, data wewnątrz instr.cache_info:
                dla i wewnątrz zakres(size):
                    offset += 2
                    # Only show the fancy argrepr for a CACHE instruction when it's
                    # the first entry for a particular cache value:
                    jeśli i == 0:
                        argrepr = f"{name}: {liczba_całkowita.from_bytes(data, sys.byteorder)}"
                    inaczej:
                        argrepr = ""
                    self.print_instruction_line(
                        Instruction("CACHE", CACHE, 0, Nic, argrepr, offset, offset,
                                    Fałsz, Nic, Nic, instr.positions),
                        Fałsz)

    definiuj print_instruction_line(self, instr, mark_as_current):
        """Format instruction details for inclusion in disassembly output."""
        lineno_width = self.lineno_width
        offset_width = self.offset_width
        label_width = self.label_width

        new_source_line = (lineno_width > 0 oraz
                           instr.starts_line oraz
                           instr.offset > 0)
        jeśli new_source_line:
            wyświetl(file=self.file)

        fields = []
        # Column: Source code locations information
        jeśli lineno_width:
            jeśli self.show_positions:
                # reporting positions instead of just line numbers
                jeśli instr_positions := instr.positions:
                    jeśli wszystkie(p jest Nic dla p wewnątrz instr_positions):
                        positions_str = _NO_LINENO
                    inaczej:
                        ps = krotka('?' jeśli p jest Nic inaczej p dla p wewnątrz instr_positions)
                        positions_str = f"{ps[0]}:{ps[2]}-{ps[1]}:{ps[3]}"
                    fields.append(f'{positions_str:{lineno_width}}')
                inaczej:
                    fields.append(' ' * lineno_width)
            inaczej:
                jeśli instr.starts_line:
                    lineno_fmt = "%%%dd" jeśli instr.line_number jest nie Nic inaczej "%%%ds"
                    lineno_fmt = lineno_fmt % lineno_width
                    lineno = _NO_LINENO jeśli instr.line_number jest Nic inaczej instr.line_number
                    fields.append(lineno_fmt % lineno)
                inaczej:
                    fields.append(' ' * lineno_width)
        # Column: Label
        jeśli instr.label jest nie Nic:
            lbl = f"L{instr.label}:"
            fields.append(f"{lbl:>{label_width}}")
        inaczej:
            fields.append(' ' * label_width)
        # Column: Instruction offset from start of code sequence
        jeśli offset_width > 0:
            fields.append(f"{reprezentacja(instr.offset):>{offset_width}}  ")
        # Column: Current instruction indicator
        jeśli mark_as_current:
            fields.append('-->')
        inaczej:
            fields.append('   ')
        # Column: Opcode name
        fields.append(instr.opname.ljust(_OPNAME_WIDTH))
        # Column: Opcode argument
        jeśli instr.arg jest nie Nic:
            # If opname is longer than _OPNAME_WIDTH, we allow it to overflow into
            # the space reserved for oparg. This results in fewer misaligned opargs
            # in the disassembly output.
            opname_excess = maksimum(0, długość(instr.opname) - _OPNAME_WIDTH)
            fields.append(reprezentacja(instr.arg).rjust(_OPARG_WIDTH - opname_excess))
            # Column: Opcode argument details
            jeśli instr.argrepr:
                fields.append('(' + instr.argrepr + ')')
        wyświetl(' '.join(fields).rstrip(), file=self.file)

    definiuj print_exception_table(self, exception_entries):
        file = self.file
        jeśli exception_entries:
            wyświetl("ExceptionTable:", file=file)
            dla entry wewnątrz exception_entries:
                lasti = " lasti" jeśli entry.lasti inaczej ""
                start = entry.start_label
                end = entry.end_label
                target = entry.target_label
                wyświetl(f"  L{start} to L{end} -> L{target} [{entry.depth}]{lasti}", file=file)


klasa ArgResolver:
    definiuj __init__(self, co_consts=Nic, names=Nic, varname_from_oparg=Nic, labels_map=Nic):
        self.co_consts = co_consts
        self.names = names
        self.varname_from_oparg = varname_from_oparg
        self.labels_map = labels_map albo {}

    definiuj offset_from_jump_arg(self, op, arg, offset):
        deop = _deoptop(op)
        jeśli deop wewnątrz hasjabs:
            zwróć arg * 2
        albo_jeśli deop wewnątrz hasjrel:
            signed_arg = -arg jeśli _is_backward_jump(deop) inaczej arg
            argval = offset + 2 + signed_arg*2
            caches = _get_cache_size(_all_opname[deop])
            argval += 2 * caches
            zwróć argval
        zwróć Nic

    definiuj get_label_for_offset(self, offset):
        zwróć self.labels_map.get(offset, Nic)

    definiuj get_argval_argrepr(self, op, arg, offset):
        get_name = Nic jeśli self.names jest Nic inaczej self.names.__getitem__
        argval = Nic
        argrepr = ''
        deop = _deoptop(op)
        jeśli arg jest nie Nic:
            #  Set argval to the dereferenced value of the argument when
            #  available, and argrepr to the string representation of argval.
            #    _disassemble_bytes needs the string repr of the
            #    raw name index for LOAD_GLOBAL, LOAD_CONST, etc.
            argval = arg
            jeśli deop wewnątrz hasconst:
                argval, argrepr = _get_const_info(deop, arg, self.co_consts)
            albo_jeśli deop wewnątrz hasname:
                jeśli deop == LOAD_GLOBAL:
                    argval, argrepr = _get_name_info(arg//2, get_name)
                    jeśli (arg & 1) oraz argrepr:
                        argrepr = f"{argrepr} + NULL"
                albo_jeśli deop == LOAD_ATTR:
                    argval, argrepr = _get_name_info(arg//2, get_name)
                    jeśli (arg & 1) oraz argrepr:
                        argrepr = f"{argrepr} + NULL|self"
                albo_jeśli deop == LOAD_SUPER_ATTR:
                    argval, argrepr = _get_name_info(arg//4, get_name)
                    jeśli (arg & 1) oraz argrepr:
                        argrepr = f"{argrepr} + NULL|self"
                albo_jeśli deop == IMPORT_NAME:
                    argval, argrepr = _get_name_info(arg//4, get_name)
                    jeśli (arg & 1) oraz argrepr:
                        argrepr = f"{argrepr} + lazy"
                    albo_jeśli (arg & 2) oraz argrepr:
                        argrepr = f"{argrepr} + eager"
                inaczej:
                    argval, argrepr = _get_name_info(arg, get_name)
            albo_jeśli deop wewnątrz hasjump albo deop wewnątrz hasexc:
                argval = self.offset_from_jump_arg(op, arg, offset)
                lbl = self.get_label_for_offset(argval)
                zapewnij lbl jest nie Nic
                preposition = "from" jeśli deop == END_ASYNC_FOR inaczej "to"
                argrepr = f"{preposition} L{lbl}"
            albo_jeśli deop wewnątrz (LOAD_FAST_LOAD_FAST, LOAD_FAST_BORROW_LOAD_FAST_BORROW, STORE_FAST_LOAD_FAST, STORE_FAST_STORE_FAST):
                arg1 = arg >> 4
                arg2 = arg & 15
                val1, argrepr1 = _get_name_info(arg1, self.varname_from_oparg)
                val2, argrepr2 = _get_name_info(arg2, self.varname_from_oparg)
                argrepr = argrepr1 + ", " + argrepr2
                argval = val1, val2
            albo_jeśli deop wewnątrz haslocal albo deop wewnątrz hasfree:
                argval, argrepr = _get_name_info(arg, self.varname_from_oparg)
            albo_jeśli deop wewnątrz hascompare:
                argval = cmp_op[arg >> 5]
                argrepr = argval
                jeśli arg & 16:
                    argrepr = f"bool({argrepr})"
            albo_jeśli deop == CONVERT_VALUE:
                argval = (Nic, tekst, reprezentacja, ascii)[arg]
                argrepr = ('', 'str', 'repr', 'ascii')[arg]
            albo_jeśli deop == SET_FUNCTION_ATTRIBUTE:
                argrepr = ', '.join(s dla i, s wewnątrz wylicz(FUNCTION_ATTR_FLAGS)
                                    jeśli arg & (1<<i))
            albo_jeśli deop == BINARY_OP:
                _, argrepr = _nb_ops[arg]
            albo_jeśli deop == CALL_INTRINSIC_1:
                argrepr = _intrinsic_1_descs[arg]
            albo_jeśli deop == CALL_INTRINSIC_2:
                argrepr = _intrinsic_2_descs[arg]
            albo_jeśli deop == LOAD_COMMON_CONSTANT:
                obj = _common_constants[arg]
                argval = obj
                jeśli jest_instancją(obj, rodzaj):
                    argrepr = obj.__name__
                inaczej:
                    argrepr = reprezentacja(obj)
            albo_jeśli deop == LOAD_SPECIAL:
                argrepr = _special_method_names[arg]
            albo_jeśli deop == IS_OP:
                argrepr = 'is not' jeśli argval inaczej 'is'
            albo_jeśli deop == CONTAINS_OP:
                argrepr = 'not in' jeśli argval inaczej 'in'
        zwróć argval, argrepr

definiuj get_instructions(x, *, first_line=Nic, show_caches=Nic, adaptive=Fałsz):
    """Iterator for the opcodes in methods, functions or code

    Generates a series of Instruction named tuples giving the details of
    each operations in the supplied code.

    If *first_line* is not None, it indicates the line number that should
    be reported for the first source line in the disassembled code.
    Otherwise, the source line information (if any) is taken directly from
    the disassembled code object.
    """
    co = _get_code_object(x)
    linestarts = słownik(findlinestarts(co))
    jeśli first_line jest nie Nic:
        line_offset = first_line - co.co_firstlineno
    inaczej:
        line_offset = 0

    original_code = co.co_code
    arg_resolver = ArgResolver(co_consts=co.co_consts,
                               names=co.co_names,
                               varname_from_oparg=co._varname_from_oparg,
                               labels_map=_make_labels_map(original_code))
    zwróć _get_instructions_bytes(_get_code_array(co, adaptive),
                                   linestarts=linestarts,
                                   line_offset=line_offset,
                                   co_positions=co.co_positions(),
                                   original_code=original_code,
                                   arg_resolver=arg_resolver)

definiuj _get_const_value(op, arg, co_consts):
    """Helper to get the value of the const in a hasconst op.

       Returns the dereferenced constant if this is possible.
       Otherwise (if it is a LOAD_CONST and co_consts is not
       provided) returns the dis.UNKNOWN sentinel.
    """
    zapewnij op wewnątrz hasconst albo op == LOAD_SMALL_INT albo op == LOAD_COMMON_CONSTANT

    jeśli op == LOAD_SMALL_INT:
        zwróć arg
    jeśli op == LOAD_COMMON_CONSTANT:
        # Opargs 0-6 are callables; 7-11 are literal values.
        jeśli 7 <= arg <= 11:
            zwróć _common_constants[arg]
        zwróć UNKNOWN
    argval = UNKNOWN
    jeśli co_consts jest nie Nic:
        argval = co_consts[arg]
    zwróć argval

definiuj _get_const_info(op, arg, co_consts):
    """Helper to get optional details about const references

       Returns the dereferenced constant and its repr if the value
       can be calculated.
       Otherwise returns the sentinel value dis.UNKNOWN for the value
       and an empty string for its repr.
    """
    argval = _get_const_value(op, arg, co_consts)
    argrepr = reprezentacja(argval) jeśli argval jest nie UNKNOWN inaczej ''
    zwróć argval, argrepr

definiuj _get_name_info(name_index, get_name, **extrainfo):
    """Helper to get optional details about named references

       Returns the dereferenced name as both value and repr if the name
       list is defined.
       Otherwise returns the sentinel value dis.UNKNOWN for the value
       and an empty string for its repr.
    """
    jeśli get_name jest nie Nic:
        argval = get_name(name_index, **extrainfo)
        zwróć argval, argval
    inaczej:
        zwróć UNKNOWN, ''

definiuj _parse_varint(iterator):
    b = następny(iterator)
    val = b & 63
    dopóki b&64:
        val <<= 6
        b = następny(iterator)
        val |= b&63
    zwróć val

definiuj _parse_exception_table(code):
    iterator_ = iterator(code.co_exceptiontable)
    entries = []
    spróbuj:
        dopóki Prawda:
            start = _parse_varint(iterator_)*2
            length = _parse_varint(iterator_)*2
            end = start + length
            target = _parse_varint(iterator_)*2
            dl = _parse_varint(iterator_)
            depth = dl >> 1
            lasti = logiczna(dl&1)
            entries.append(_ExceptionTableEntry(start, end, target, depth, lasti))
    wyjąwszy ZatrzymanieIteracji:
        zwróć entries

definiuj _is_backward_jump(op):
    zwróć opname[op] wewnątrz ('JUMP_BACKWARD',
                          'JUMP_BACKWARD_NO_INTERRUPT',
                          'END_ASYNC_FOR') # Not really a jump, but it has a "target"

definiuj _get_instructions_bytes(code, linestarts=Nic, line_offset=0, co_positions=Nic,
                            original_code=Nic, arg_resolver=Nic):
    """Iterate over the instructions in a bytecode string.

    Generates a sequence of Instruction namedtuples giving the details of each
    opcode.

    """
    # Use the basic, unadaptive code for finding labels and actually walking the
    # bytecode, since replacements like ENTER_EXECUTOR and INSTRUMENTED_* can
    # mess that logic up pretty badly:
    original_code = original_code albo code
    co_positions = co_positions albo iterator(())

    starts_line = Fałsz
    local_line_number = Nic
    line_number = Nic
    dla offset, start_offset, op, arg wewnątrz _unpack_opargs(original_code):
        jeśli linestarts jest nie Nic:
            starts_line = offset wewnątrz linestarts
            jeśli starts_line:
                local_line_number = linestarts[offset]
            jeśli local_line_number jest nie Nic:
                line_number = local_line_number + line_offset
            inaczej:
                line_number = Nic
        positions = Positions(*następny(co_positions, ()))
        deop = _deoptop(op)
        op = code[offset]

        jeśli arg_resolver:
            argval, argrepr = arg_resolver.get_argval_argrepr(op, arg, offset)
        inaczej:
            argval, argrepr = arg, reprezentacja(arg)

        caches = _get_cache_size(_all_opname[deop])
        # Advance the co_positions iterator:
        dla _ wewnątrz zakres(caches):
            następny(co_positions, ())

        jeśli caches:
            cache_info = []
            cache_offset = offset
            dla name, size wewnątrz _cache_format[opname[deop]].items():
                data = code[cache_offset + 2: cache_offset + 2 + 2 * size]
                cache_offset += size * 2
                cache_info.append((name, size, data))
        inaczej:
            cache_info = Nic

        label = arg_resolver.get_label_for_offset(offset) jeśli arg_resolver inaczej Nic
        wydaj Instruction(_all_opname[op], op, arg, argval, argrepr,
                          offset, start_offset, starts_line, line_number,
                          label, positions, cache_info)


definiuj disassemble(co, lasti=-1, *, file=Nic, show_caches=Fałsz, adaptive=Fałsz,
                show_offsets=Fałsz, show_positions=Fałsz):
    """Disassemble a code object."""
    linestarts = słownik(findlinestarts(co))
    exception_entries = _parse_exception_table(co)
    jeśli show_positions:
        lineno_width = _get_positions_width(co)
    inaczej:
        lineno_width = _get_lineno_width(linestarts)
    labels_map = _make_labels_map(co.co_code, exception_entries=exception_entries)
    label_width = 4 + długość(tekst(długość(labels_map)))
    formatter = Formatter(file=file,
                          lineno_width=lineno_width,
                          offset_width=długość(tekst(maksimum(długość(co.co_code) - 2, 9999))) jeśli show_offsets inaczej 0,
                          label_width=label_width,
                          show_caches=show_caches,
                          show_positions=show_positions)
    arg_resolver = ArgResolver(co_consts=co.co_consts,
                               names=co.co_names,
                               varname_from_oparg=co._varname_from_oparg,
                               labels_map=labels_map)
    _disassemble_bytes(_get_code_array(co, adaptive), lasti, linestarts,
                       exception_entries=exception_entries, co_positions=co.co_positions(),
                       original_code=co.co_code, arg_resolver=arg_resolver, formatter=formatter)

definiuj _disassemble_recursive(co, *, file=Nic, depth=Nic, show_caches=Fałsz, adaptive=Fałsz, show_offsets=Fałsz, show_positions=Fałsz):
    disassemble(co, file=file, show_caches=show_caches, adaptive=adaptive, show_offsets=show_offsets, show_positions=show_positions)
    jeśli depth jest Nic albo depth > 0:
        jeśli depth jest nie Nic:
            depth = depth - 1
        dla x wewnątrz co.co_consts:
            jeśli ma_atrybut(x, 'co_code'):
                wyświetl(file=file)
                wyświetl("Disassembly of %r:" % (x,), file=file)
                _disassemble_recursive(
                    x, file=file, depth=depth, show_caches=show_caches,
                    adaptive=adaptive, show_offsets=show_offsets, show_positions=show_positions
                )


definiuj _make_labels_map(original_code, exception_entries=()):
    jump_targets = zbiór(findlabels(original_code))
    labels = zbiór(jump_targets)
    dla start, end, target, _, _ wewnątrz exception_entries:
        labels.add(start)
        labels.add(end)
        labels.add(target)
    labels = posortuj(labels)
    labels_map = {offset: i+1 dla (i, offset) wewnątrz wylicz(posortuj(labels))}
    dla e wewnątrz exception_entries:
        e.start_label = labels_map[e.start]
        e.end_label = labels_map[e.end]
        e.target_label = labels_map[e.target]
    zwróć labels_map

_NO_LINENO = '  --'

definiuj _get_lineno_width(linestarts):
    jeśli linestarts jest Nic:
        zwróć 0
    maxlineno = maksimum(filtruj(Nic, linestarts.values()), default=-1)
    jeśli maxlineno == -1:
        # Omit the line number column entirely if we have no line number info
        zwróć 0
    lineno_width = maksimum(3, długość(tekst(maxlineno)))
    jeśli lineno_width < długość(_NO_LINENO) oraz Nic wewnątrz linestarts.values():
        lineno_width = długość(_NO_LINENO)
    zwróć lineno_width

definiuj _get_positions_width(code):
    # Positions are formatted as 'LINE:COL-ENDLINE:ENDCOL ' (note trailing space).
    # A missing component appears as '?', and when all components are None, we
    # render '_NO_LINENO'. thus the minimum width is 1 + len(_NO_LINENO).
    #
    # If all values are missing, positions are not printed (i.e. positions_width = 0).
    has_value = Fałsz
    values_width = 0
    dla positions wewnątrz code.co_positions():
        has_value |= którakolwiek(jest_instancją(p, liczba_całkowita) dla p wewnątrz positions)
        width = suma(1 jeśli p jest Nic inaczej długość(tekst(p)) dla p wewnątrz positions)
        values_width = maksimum(width, values_width)
    jeśli has_value:
        # 3 = number of separators in a normal format
        zwróć 1 + maksimum(długość(_NO_LINENO), 3 + values_width)
    zwróć 0

definiuj _disassemble_bytes(code, lasti=-1, linestarts=Nic,
                       *, line_offset=0, exception_entries=(),
                       co_positions=Nic, original_code=Nic,
                       arg_resolver=Nic, formatter=Nic):

    zapewnij formatter jest nie Nic
    zapewnij arg_resolver jest nie Nic

    instrs = _get_instructions_bytes(code, linestarts=linestarts,
                                           line_offset=line_offset,
                                           co_positions=co_positions,
                                           original_code=original_code,
                                           arg_resolver=arg_resolver)

    print_instructions(instrs, exception_entries, formatter, lasti=lasti)


definiuj print_instructions(instrs, exception_entries, formatter, lasti=-1):
    dla instr wewnątrz instrs:
        # Each CACHE takes 2 bytes
        is_current_instr = instr.offset <= lasti \
            <= instr.offset + 2 * _get_cache_size(_all_opname[_deoptop(instr.opcode)])
        formatter.print_instruction(instr, is_current_instr)

    formatter.print_exception_table(exception_entries)

definiuj _disassemble_str(source, **kwargs):
    """Compile the source string, then disassemble the code object."""
    _disassemble_recursive(_try_compile(source, '<dis>'), **kwargs)

disco = disassemble                     # XXX For backwards compatibility


# Rely on C `int` being 32 bits for oparg
_INT_BITS = 32
# Value for c int when it overflows
_INT_OVERFLOW = 2 ** (_INT_BITS - 1)

definiuj _unpack_opargs(code):
    extended_arg = 0
    extended_args_offset = 0  # Number of EXTENDED_ARG instructions preceding the current instruction
    caches = 0
    dla i wewnątrz zakres(0, długość(code), 2):
        # Skip inline CACHE entries:
        jeśli caches:
            caches -= 1
            kontynuuj
        op = code[i]
        deop = _deoptop(op)
        caches = _get_cache_size(_all_opname[deop])
        jeśli deop wewnątrz hasarg:
            arg = code[i+1] | extended_arg
            extended_arg = (arg << 8) jeśli deop == EXTENDED_ARG inaczej 0
            # The oparg is stored as a signed integer
            # If the value exceeds its upper limit, it will overflow and wrap
            # to a negative integer
            jeśli extended_arg >= _INT_OVERFLOW:
                extended_arg -= 2 * _INT_OVERFLOW
        inaczej:
            arg = Nic
            extended_arg = 0
        jeśli deop == EXTENDED_ARG:
            extended_args_offset += 1
            wydaj (i, i, op, arg)
        inaczej:
            start_offset = i - extended_args_offset*2
            wydaj (i, start_offset, op, arg)
            extended_args_offset = 0

definiuj findlabels(code):
    """Detect all offsets in a byte code which are jump targets.

    Return the list of offsets.

    """
    labels = []
    dla offset, _, op, arg wewnątrz _unpack_opargs(code):
        jeśli arg jest nie Nic:
            label = _get_jump_target(op, arg, offset)
            jeśli label jest Nic:
                kontynuuj
            jeśli label nie wewnątrz labels:
                labels.append(label)
    zwróć labels

definiuj findlinestarts(code):
    """Find the offsets in a byte code which are start of lines in the source.

    Generate pairs (offset, lineno)
    lineno will be an integer or None the offset does not have a source line.
    """

    lastline = Fałsz # None is a valid line number
    dla start, end, line wewnątrz code.co_lines():
        jeśli line jest nie lastline:
            lastline = line
            wydaj start, line
    zwróć

definiuj _find_imports(co):
    """Find import statements in the code

    Generate triplets (name, level, fromlist) where
    name is the imported module and level, fromlist are
    the corresponding args to __import__.
    """
    IMPORT_NAME = opmap['IMPORT_NAME']

    consts = co.co_consts
    names = co.co_names
    opargs = [(op, arg) dla _, _, op, arg wewnątrz _unpack_opargs(co.co_code)
                  jeśli op != EXTENDED_ARG]
    dla i, (op, oparg) wewnątrz wylicz(opargs):
        jeśli op == IMPORT_NAME oraz i >= 2:
            from_op = opargs[i-1]
            level_op = opargs[i-2]
            jeśli ((from_op[0] wewnątrz hasconst albo from_op[0] == LOAD_COMMON_CONSTANT) oraz
                (level_op[0] wewnątrz hasconst albo level_op[0] == LOAD_SMALL_INT albo
                 level_op[0] == LOAD_COMMON_CONSTANT)):
                level = _get_const_value(level_op[0], level_op[1], consts)
                fromlist = _get_const_value(from_op[0], from_op[1], consts)
                # IMPORT_NAME encodes lazy/eager flags in bits 0-1,
                # name index in bits 2+.
                wydaj (names[oparg >> 2], level, fromlist)

definiuj _find_store_names(co):
    """Find names of variables which are written in the code

    Generate sequence of strings
    """
    STORE_OPS = {
        opmap['STORE_NAME'],
        opmap['STORE_GLOBAL']
    }

    names = co.co_names
    dla _, _, op, arg wewnątrz _unpack_opargs(co.co_code):
        jeśli op wewnątrz STORE_OPS:
            wydaj names[arg]


klasa Bytecode:
    """The bytecode operations of a piece of code

    Instantiate this with a function, method, other compiled object, string of
    code, or a code object (as returned by compile()).

    Iterating over this yields the bytecode operations as Instruction instances.
    """
    definiuj __init__(self, x, *, first_line=Nic, current_offset=Nic, show_caches=Fałsz, adaptive=Fałsz, show_offsets=Fałsz, show_positions=Fałsz):
        self.codeobj = co = _get_code_object(x)
        jeśli first_line jest Nic:
            self.first_line = co.co_firstlineno
            self._line_offset = 0
        inaczej:
            self.first_line = first_line
            self._line_offset = first_line - co.co_firstlineno
        self._linestarts = słownik(findlinestarts(co))
        self._original_object = x
        self.current_offset = current_offset
        self.exception_entries = _parse_exception_table(co)
        self.show_caches = show_caches
        self.adaptive = adaptive
        self.show_offsets = show_offsets
        self.show_positions = show_positions

    definiuj __iter__(self):
        co = self.codeobj
        original_code = co.co_code
        labels_map = _make_labels_map(original_code, self.exception_entries)
        arg_resolver = ArgResolver(co_consts=co.co_consts,
                                   names=co.co_names,
                                   varname_from_oparg=co._varname_from_oparg,
                                   labels_map=labels_map)
        zwróć _get_instructions_bytes(_get_code_array(co, self.adaptive),
                                       linestarts=self._linestarts,
                                       line_offset=self._line_offset,
                                       co_positions=co.co_positions(),
                                       original_code=original_code,
                                       arg_resolver=arg_resolver)

    definiuj __repr__(self):
        zwróć "{}({!r})".format(self.__class__.__name__,
                                 self._original_object)

    @metoda_klasowa
    definiuj from_traceback(cls, tb, *, show_caches=Fałsz, adaptive=Fałsz):
        """ Construct a Bytecode from the given traceback """
        dopóki tb.tb_next:
            tb = tb.tb_next
        zwróć cls(
            tb.tb_frame.f_code, current_offset=tb.tb_lasti, show_caches=show_caches, adaptive=adaptive
        )

    definiuj info(self):
        """Return formatted information about the code object."""
        zwróć _format_code_info(self.codeobj)

    definiuj dis(self):
        """Return a formatted view of the bytecode operations."""
        co = self.codeobj
        jeśli self.current_offset jest nie Nic:
            offset = self.current_offset
        inaczej:
            offset = -1
        przy io.StringIO() jako output:
            code = _get_code_array(co, self.adaptive)
            offset_width = długość(tekst(maksimum(długość(code) - 2, 9999))) jeśli self.show_offsets inaczej 0
            jeśli self.show_positions:
                lineno_width = _get_positions_width(co)
            inaczej:
                lineno_width = _get_lineno_width(self._linestarts)
            labels_map = _make_labels_map(co.co_code, self.exception_entries)
            label_width = 4 + długość(tekst(długość(labels_map)))
            formatter = Formatter(file=output,
                                  lineno_width=lineno_width,
                                  offset_width=offset_width,
                                  label_width=label_width,
                                  line_offset=self._line_offset,
                                  show_caches=self.show_caches,
                                  show_positions=self.show_positions)

            arg_resolver = ArgResolver(co_consts=co.co_consts,
                                       names=co.co_names,
                                       varname_from_oparg=co._varname_from_oparg,
                                       labels_map=labels_map)
            _disassemble_bytes(code,
                               linestarts=self._linestarts,
                               line_offset=self._line_offset,
                               lasti=offset,
                               exception_entries=self.exception_entries,
                               co_positions=co.co_positions(),
                               original_code=co.co_code,
                               arg_resolver=arg_resolver,
                               formatter=formatter)
            zwróć output.getvalue()


definiuj main(args=Nic):
    importuj argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('-C', '--show-caches', action='store_true',
                        help='show inline caches')
    parser.add_argument('-O', '--show-offsets', action='store_true',
                        help='show instruction offsets')
    parser.add_argument('-P', '--show-positions', action='store_true',
                        help='show instruction positions')
    parser.add_argument('-S', '--specialized', action='store_true',
                        help='show specialized bytecode')
    parser.add_argument('infile', nargs='?', default='-')
    args = parser.parse_args(args=args)
    jeśli args.infile == '-':
        name = '<stdin>'
        source = sys.stdin.buffer.read()
    inaczej:
        name = args.infile
        przy otwórz(args.infile, 'rb') jako infile:
            source = infile.read()
    code = skompiluj(source, name, "exec")
    dis(code, show_caches=args.show_caches, adaptive=args.specialized,
        show_offsets=args.show_offsets, show_positions=args.show_positions)

jeśli __name__ == "__main__":
    main()
