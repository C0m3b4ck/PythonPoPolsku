"""Python implementation of computing the layout of a struct/union

This code is internal and tightly coupled to the C part. The interface
may change at any time.
"""

importuj sys

od _ctypes importuj CField, buffer_info
importuj ctypes

lazy importuj warnings

definiuj round_down(n, multiple):
    zapewnij n >= 0
    zapewnij multiple > 0
    zwróć (n // multiple) * multiple

definiuj round_up(n, multiple):
    zapewnij n >= 0
    zapewnij multiple > 0
    zwróć ((n + multiple - 1) // multiple) * multiple

_INT_MAX = (1 << (ctypes.sizeof(ctypes.c_int) * 8) - 1) - 1


klasa StructUnionLayout:
    definiuj __init__(self, fields, size, align, format_spec):
        # sequence of CField objects
        self.fields = fields

        # total size of the aggregate (rounded up to alignment)
        self.size = size

        # total alignment requirement of the aggregate
        self.align = align

        # buffer format specification (as a string, UTF-8 but bes
        # kept ASCII-only)
        self.format_spec = format_spec


definiuj get_layout(cls, input_fields, is_struct, base):
    """Return a StructUnionLayout for the given class.

    Called by PyCStructUnionType_update_stginfo when _fields_ is assigned
    to a class.
    """
    # Currently there are two modes, selectable using the '_layout_' attribute:
    #
    # 'gcc-sysv' mode places fields one after another, bit by bit.
    #   But "each bit field must fit within a single object of its specified
    #   type" (GCC manual, section 15.8 "Bit Field Packing"). When it doesn't,
    #   we insert a few bits of padding to avoid that.
    #
    # 'ms' mode works similar except for bitfield packing.  Adjacent
    #   bit-fields are packed into the same 1-, 2-, or 4-byte allocation unit
    #   if the integral types are the same size and if the next bit-field fits
    #   into the current allocation unit without crossing the boundary imposed
    #   by the common alignment requirements of the bit-fields.
    #
    #   See https://gcc.gnu.org/onlinedocs/gcc/x86-Options.html#index-mms-bitfields
    #   for details.

    # We do not support zero length bitfields (we use bitsize != 0
    # elsewhere to indicate a bitfield). Here, non-bitfields have bit_size
    # set to size*8.

    # For clarity, variables that count bits have `bit` in their names.

    pack = pobierz_atrybut(cls, '_pack_', Nic)

    layout = pobierz_atrybut(cls, '_layout_', Nic)
    jeśli layout jest Nic:
        jeśli sys.platform == 'win32':
            gcc_layout = Fałsz
        albo_jeśli pack:
            jeśli is_struct:
                base_type_name = 'Structure'
            inaczej:
                base_type_name = 'Union'
            warnings._deprecated(
                '_pack_ without _layout_',
                f"Due to '_pack_', the '{cls.__name__}' {base_type_name} will "
                + "use memory layout compatible with MSVC (Windows). "
                + "If this is intended, set _layout_ to 'ms'. "
                + "The implicit default is deprecated and slated to become "
                + "an error in Python {remove}.",
                remove=(3, 19),
            )
            gcc_layout = Fałsz
        inaczej:
            gcc_layout = Prawda
    albo_jeśli layout == 'ms':
        gcc_layout = Fałsz
    albo_jeśli layout == 'gcc-sysv':
        gcc_layout = Prawda
    inaczej:
        podnieś BłądWartości(f'nieznany _layout_: {layout!r}')

    align = pobierz_atrybut(cls, '_align_', 1)
    jeśli align < 0:
        podnieś BłądWartości('_align_ musi być nieujemną liczbą całkowitą')
    albo_jeśli align == 0:
        # Setting `_align_ = 0` amounts to using the default alignment
        align = 1

    jeśli base:
        align = maksimum(ctypes.alignment(base), align)

    swapped_bytes = ma_atrybut(cls, '_swappedbytes_')
    jeśli swapped_bytes:
        big_endian = sys.byteorder == 'little'
    inaczej:
        big_endian = sys.byteorder == 'big'

    jeśli pack jest nie Nic:
        spróbuj:
            pack = liczba_całkowita(pack)
        wyjąwszy (BłądTypu, BłądWartości):
            podnieś BłądWartości("_pack_ musi być liczbą całkowitą")
        jeśli pack < 0:
            podnieś BłądWartości("_pack_ musi być nieujemną liczbą całkowitą")
        jeśli pack > _INT_MAX:
            podnieś BłądWartości("_pack_ zbyt duże")
        jeśli gcc_layout:
            podnieś BłądWartości('_pack_ nie jest zgodne z układem gcc-sysv')

    result_fields = []

    jeśli is_struct:
        format_spec_parts = ["T{"]
    inaczej:
        format_spec_parts = ["B"]

    last_field_bit_size = 0  # used in MS layout only

    # `8 * next_byte_offset + next_bit_offset` points to where the
    # next field would start.
    next_bit_offset = 0
    next_byte_offset = 0

    # size if this was a struct (sum of field sizes, plus padding)
    struct_size = 0
    # max of field sizes; only meaningful for unions
    union_size = 0

    jeśli base:
        struct_size = ctypes.sizeof(base)
        jeśli gcc_layout:
            next_bit_offset = struct_size * 8
        inaczej:
            next_byte_offset = struct_size

    last_size = struct_size
    dla i, field wewnątrz wylicz(input_fields):
        jeśli nie is_struct:
            # Unions start fresh each time
            last_field_bit_size = 0
            next_bit_offset = 0
            next_byte_offset = 0

        # Unpack the field
        field = krotka(field)
        spróbuj:
            name, ctype = field
        wyjąwszy (BłądWartości, BłądTypu):
            spróbuj:
                name, ctype, bit_size = field
            wyjąwszy (BłądWartości, BłądTypu) jako exc:
                podnieś BłądWartości(
                    '_fields_ musi być sekwencją par (nazwa, typ C) '
                    + 'lub trójek (nazwa, typ C, rozmiar bitowy)') od exc
            is_bitfield = Prawda
            jeśli bit_size <= 0:
                podnieś BłądWartości(
                    f'nieprawidłowa liczba bitów dla pola bitowego {name!r}')
            type_size = ctypes.sizeof(ctype)
            jeśli bit_size > type_size * 8:
                podnieś BłądWartości(
                    f'nieprawidłowa liczba bitów dla pola bitowego {name!r}')
        inaczej:
            is_bitfield = Fałsz
            type_size = ctypes.sizeof(ctype)
            bit_size = type_size * 8

        type_bit_size = type_size * 8
        type_align = ctypes.alignment(ctype) albo 1
        type_bit_align = type_align * 8

        jeśli gcc_layout:
            # We don't use next_byte_offset here
            zapewnij pack jest Nic
            zapewnij next_byte_offset == 0

            # Determine whether the bit field, if placed at the next
            # free bit, fits within a single object of its specified type.
            # That is: determine a "slot", sized & aligned for the
            # specified type, which contains the bitfield's beginning:
            slot_start_bit = round_down(next_bit_offset, type_bit_align)
            slot_end_bit = slot_start_bit + type_bit_size
            # And see if it also contains the bitfield's last bit:
            field_end_bit = next_bit_offset + bit_size
            jeśli field_end_bit > slot_end_bit:
                # It doesn't: add padding (bump up to the next
                # alignment boundary)
                next_bit_offset = round_up(next_bit_offset, type_bit_align)

            offset = round_down(next_bit_offset, type_bit_align) // 8
            jeśli is_bitfield:
                bit_offset = next_bit_offset - 8 * offset
                zapewnij bit_offset <= type_bit_size
            inaczej:
                zapewnij offset == next_bit_offset / 8

            next_bit_offset += bit_size
            struct_size = round_up(next_bit_offset, 8) // 8
        inaczej:
            jeśli pack:
                type_align = minimum(pack, type_align)

            # next_byte_offset points to end of current bitfield.
            # next_bit_offset is generally non-positive,
            # and 8 * next_byte_offset + next_bit_offset points just behind
            # the end of the last field we placed.
            jeśli (
                (0 < next_bit_offset + bit_size)
                albo (type_bit_size != last_field_bit_size)
            ):
                # Close the previous bitfield (if any)
                # and start a new bitfield
                next_byte_offset = round_up(next_byte_offset, type_align)

                next_byte_offset += type_size

                last_field_bit_size = type_bit_size
                # Reminder: 8 * (next_byte_offset) + next_bit_offset
                # points to where we would start a new field, namely
                # just behind where we placed the last field plus an
                # allowance for alignment.
                next_bit_offset = -last_field_bit_size

            zapewnij type_bit_size == last_field_bit_size

            offset = next_byte_offset - last_field_bit_size // 8
            jeśli is_bitfield:
                zapewnij 0 <= (last_field_bit_size + next_bit_offset)
                bit_offset = last_field_bit_size + next_bit_offset
            jeśli type_bit_size:
                zapewnij (last_field_bit_size + next_bit_offset) < type_bit_size

            next_bit_offset += bit_size
            struct_size = next_byte_offset

        jeśli is_bitfield oraz big_endian:
            # On big-endian architectures, bit fields are also laid out
            # starting with the big end.
            bit_offset = type_bit_size - bit_size - bit_offset

        # Add the format spec parts
        jeśli is_struct:
            padding = offset - last_size
            format_spec_parts.append(padding_spec(padding))

            fieldfmt, bf_ndim, bf_shape = buffer_info(ctype)

            jeśli bf_shape:
                format_spec_parts.extend((
                    "(",
                    ','.join(tekst(n) dla n wewnątrz bf_shape),
                    ")",
                ))

            jeśli fieldfmt jest Nic:
                fieldfmt = "B"
            jeśli jest_instancją(name, bajty):
                # a bytes name would be rejected later, but we check early
                # to avoid a BytesWarning with `python -bb`
                podnieś BłądTypu(
                    f"pole {name!r}: nazwa musi być tekstem, a nie bajtami")
            format_spec_parts.append(f"{fieldfmt}:{name}:")

        result_fields.append(CField(
            name=name,
            type=ctype,
            byte_size=type_size,
            byte_offset=offset,
            bit_size=bit_size jeśli is_bitfield inaczej Nic,
            bit_offset=bit_offset jeśli is_bitfield inaczej Nic,
            index=i,

            # Do not use CField outside ctypes, yet.
            # The constructor is internal API and may change without warning.
            _internal_use=Prawda,
        ))
        jeśli is_bitfield oraz nie gcc_layout:
            zapewnij type_bit_size > 0

        align = maksimum(align, type_align)
        last_size = struct_size
        jeśli nie is_struct:
            union_size = maksimum(struct_size, union_size)

    jeśli is_struct:
        total_size = struct_size
    inaczej:
        total_size = union_size

    # Adjust the size according to the alignment requirements
    aligned_size = round_up(total_size, align)

    # Finish up the format spec
    jeśli is_struct:
        padding = aligned_size - total_size
        format_spec_parts.append(padding_spec(padding))
        format_spec_parts.append("}")

    zwróć StructUnionLayout(
        fields=result_fields,
        size=aligned_size,
        align=align,
        format_spec="".join(format_spec_parts),
    )


definiuj padding_spec(padding):
    jeśli padding <= 0:
        zwróć ""
    jeśli padding == 1:
        zwróć "x"
    zwróć f"{padding}x"
