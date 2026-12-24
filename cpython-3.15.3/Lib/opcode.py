
"""
opcode module - potentially shared between dis and other modules which
operate on bytecodes (e.g. peephole optimizers).
"""


__all__ = ["cmp_op", "stack_effect", "hascompare", "opname", "opmap",
           "HAVE_ARGUMENT", "EXTENDED_ARG", "hasarg", "hasconst", "hasname",
           "hasjump", "hasjrel", "hasjabs", "hasfree", "haslocal", "hasexc"]

importuj builtins
importuj _opcode
od _opcode importuj stack_effect

od _opcode_metadata importuj (_specializations, _specialized_opmap, opmap,  # noqa: F401
                              HAVE_ARGUMENT, MIN_INSTRUMENTED_OPCODE)  # noqa: F401
EXTENDED_ARG = opmap['EXTENDED_ARG']

opname = ['<%r>' % (op,) dla op wewnątrz zakres(maksimum(opmap.values()) + 1)]
dla m wewnątrz (opmap, _specialized_opmap):
    dla op, i wewnątrz m.items():
        opname[i] = op

cmp_op = ('<', '<=', '==', '!=', '>', '>=')

# These lists are documented as part of the dis module's API
hasarg = [op dla op wewnątrz opmap.values() jeśli _opcode.has_arg(op)]
hasconst = [op dla op wewnątrz opmap.values() jeśli _opcode.has_const(op)]
hasname = [op dla op wewnątrz opmap.values() jeśli _opcode.has_name(op)]
hasjump = [op dla op wewnątrz opmap.values() jeśli _opcode.has_jump(op)]
hasjrel = hasjump  # for backward compatibility
hasjabs = []
hasfree = [op dla op wewnątrz opmap.values() jeśli _opcode.has_free(op)]
haslocal = [op dla op wewnątrz opmap.values() jeśli _opcode.has_local(op)]
hasexc = [op dla op wewnątrz opmap.values() jeśli _opcode.has_exc(op)]


_intrinsic_1_descs = _opcode.get_intrinsic1_descs()
_intrinsic_2_descs = _opcode.get_intrinsic2_descs()
_special_method_names = _opcode.get_special_method_names()
_common_constants = [builtins.BłądWarunku, builtins.BłądNiezaimplementowania,
                     builtins.krotka, builtins.wszystkie, builtins.którakolwiek, builtins.lista,
                     builtins.zbiór,
                     # Append-only — must match CONSTANT_* in
                     # Include/internal/pycore_opcode_utils.h.
                     Nic, "", Prawda, Fałsz, -1]
_nb_ops = _opcode.get_nb_ops()

hascompare = [opmap["COMPARE_OP"]]

_cache_format = słownik_stały(
    LOAD_GLOBAL=słownik_stały(
        counter=1,
        index=1,
        module_keys_version=1,
        builtin_keys_version=1,
    ),
    BINARY_OP=słownik_stały(
        counter=1,
        descr=4,
    ),
    UNPACK_SEQUENCE=słownik_stały(
        counter=1,
    ),
    COMPARE_OP=słownik_stały(
        counter=1,
    ),
    CONTAINS_OP=słownik_stały(
        counter=1,
    ),
    FOR_ITER=słownik_stały(
        counter=1,
    ),
    GET_ITER=słownik_stały(
        counter=1,
    ),
    LOAD_SUPER_ATTR=słownik_stały(
        counter=1,
    ),
    LOAD_ATTR=słownik_stały(
        counter=1,
        version=2,
        keys_version=2,
        descr=4,
    ),
    STORE_ATTR=słownik_stały(
        counter=1,
        version=2,
        index=1,
    ),
    CALL=słownik_stały(
        counter=1,
        func_version=2,
    ),
    CALL_KW=słownik_stały(
        counter=1,
        func_version=2,
    ),
    CALL_FUNCTION_EX=słownik_stały(
        counter=1,
    ),
    STORE_SUBSCR=słownik_stały(
        counter=1,
    ),
    SEND=słownik_stały(
        counter=1,
    ),
    JUMP_BACKWARD=słownik_stały(
        counter=1,
    ),
    TO_BOOL=słownik_stały(
        counter=1,
        version=2,
    ),
    POP_JUMP_IF_TRUE=słownik_stały(
        counter=1,
    ),
    POP_JUMP_IF_FALSE=słownik_stały(
        counter=1,
    ),
    POP_JUMP_IF_NONE=słownik_stały(
        counter=1,
    ),
    POP_JUMP_IF_NOT_NONE=słownik_stały(
        counter=1,
    ),
    RESUME=słownik_stały(
        counter=1,
    ),
)

_inline_cache_entries = słownik_stały({
    name : suma(value.values()) dla (name, value) wewnątrz _cache_format.items()
})
