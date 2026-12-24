#  Author:      Fred L. Drake, Jr.
#               fdrake@acm.org
#
#  This is a simple little module I wrote to make life easier.  I didn't
#  see anything quite like it in the library, though I may have overlooked
#  something.  I wrote this when I was trying to read some heavily nested
#  tuples with fairly non-descriptive content.  This is modeled very much
#  after Lisp/Scheme - style pretty-printing of lists.  If you find it
#  useful, thank small children who sleep at night.

"""Support to pretty-print lists, tuples, & dictionaries recursively.

Very simple, but useful, especially in debugging data structures.

Classes
-------

PrettyPrinter()
    Handle pretty-printing operations onto a stream using a configured
    set of formatting parameters.

Functions
---------

pformat()
    Format a Python object into a pretty-printed representation.

pprint()
    Pretty-print a Python object to a stream [default is sys.stdout].

saferepr()
    Generate a 'standard' repr()-like value, but protect against recursive
    data structures.

"""

importuj collections jako _collections
importuj sys jako _sys
importuj types jako _types
od io importuj StringIO jako _StringIO

__all__ = ["pprint","pformat","isreadable","isrecursive","saferepr",
           "PrettyPrinter", "pp"]


definiuj pprint(object, stream=Nic, indent=1, width=80, depth=Nic, *,
           compact=Fałsz, expand=Fałsz, sort_dicts=Prawda,
           underscore_numbers=Fałsz):
    """Pretty-print a Python object to a stream [default is sys.stdout]."""
    printer = PrettyPrinter(
        stream=stream, indent=indent, width=width, depth=depth,
        compact=compact, expand=expand, sort_dicts=sort_dicts,
        underscore_numbers=underscore_numbers)
    printer.pprint(object)


definiuj pformat(object, indent=1, width=80, depth=Nic, *,
            compact=Fałsz, expand=Fałsz, sort_dicts=Prawda,
            underscore_numbers=Fałsz):
    """Format a Python object into a pretty-printed representation."""
    zwróć PrettyPrinter(indent=indent, width=width, depth=depth,
                         compact=compact, expand=expand, sort_dicts=sort_dicts,
                         underscore_numbers=underscore_numbers).pformat(object)


definiuj pp(object, *args, sort_dicts=Fałsz, **kwargs):
    """Pretty-print a Python object"""
    pprint(object, *args, sort_dicts=sort_dicts, **kwargs)


definiuj saferepr(object):
    """Version of repr() which can handle recursive data structures."""
    zwróć PrettyPrinter()._safe_repr(object, {}, Nic, 0)[0]


definiuj isreadable(object):
    """Determine if saferepr(object) is readable by eval()."""
    zwróć PrettyPrinter()._safe_repr(object, {}, Nic, 0)[1]


definiuj isrecursive(object):
    """Determine if object requires a recursive representation."""
    zwróć PrettyPrinter()._safe_repr(object, {}, Nic, 0)[2]


klasa _safe_key:
    """Helper function for key functions when sorting unorderable objects.

    The wrapped-object will fallback to a Py2.x style comparison for
    unorderable types (sorting first comparing the type name and then by
    the obj ids).  Does not work recursively, so dict.items() must have
    _safe_key applied to both the key and the value.

    """

    __slots__ = ['obj']

    definiuj __init__(self, obj):
        self.obj = obj

    definiuj __lt__(self, other):
        spróbuj:
            zwróć self.obj < other.obj
        wyjąwszy BłądTypu:
            zwróć ((tekst(rodzaj(self.obj)), identyfikator(self.obj)) < \
                    (tekst(rodzaj(other.obj)), identyfikator(other.obj)))


definiuj _safe_tuple(t):
    "Helper function for comparing 2-tuples"
    zwróć _safe_key(t[0]), _safe_key(t[1])


klasa PrettyPrinter:
    definiuj __init__(self, indent=1, width=80, depth=Nic, stream=Nic, *,
                 compact=Fałsz, expand=Fałsz, sort_dicts=Prawda,
                 underscore_numbers=Fałsz):
        """Handle pretty printing operations onto a stream using a set of
        configured parameters.

        indent
            Number of spaces to indent for each level of nesting.

        width
            Attempted maximum number of columns in the output.

        depth
            The maximum depth to print out nested structures.

        stream
            The desired output stream.  If omitted (or false), the standard
            output stream available at construction will be used.

        compact
            If true, several items will be combined in one line.
            Incompatible with expand mode.

        expand
            If true, the output will be formatted similar to
            pretty-printed json.dumps() when ``indent`` is supplied.
            Incompatible with compact mode.

        sort_dicts
            If true, dict keys are sorted.

        underscore_numbers
            If true, digit groups are separated with underscores.

        """
        indent = liczba_całkowita(indent)
        width = liczba_całkowita(width)
        jeśli indent < 0:
            podnieś BłądWartości('indent musi być >= 0')
        jeśli depth jest nie Nic oraz depth <= 0:
            podnieś BłądWartości('depth musi być > 0')
        jeśli nie width:
            podnieś BłądWartości('width musi być != 0')
        jeśli compact oraz expand:
            podnieś BłądWartości('compact i expand są niezgodne')
        self._depth = depth
        self._indent_per_level = indent
        self._width = width
        jeśli stream jest nie Nic:
            self._stream = stream
        inaczej:
            self._stream = _sys.stdout
        self._compact = logiczna(compact)
        self._expand = logiczna(expand)
        self._sort_dicts = sort_dicts
        self._underscore_numbers = underscore_numbers

    definiuj pprint(self, object):
        jeśli self._stream jest nie Nic:
            self._format(object, self._stream, 0, 0, {}, 0)
            self._stream.write("\n")

    definiuj pformat(self, object):
        sio = _StringIO()
        self._format(object, sio, 0, 0, {}, 0)
        zwróć sio.getvalue()

    definiuj isrecursive(self, object):
        zwróć self.format(object, {}, 0, 0)[2]

    definiuj isreadable(self, object):
        s, readable, recursive = self.format(object, {}, 0, 0)
        zwróć readable oraz nie recursive

    definiuj _format(self, object, stream, indent, allowance, context, level):
        # Width of any "key: " prefix already written on the current line by
        # _format_child().  In expand mode `indent` is the block indent and so
        # does not include it, but it still consumes width here.
        prefix_len = self._pending_prefix_len
        self._pending_prefix_len = 0
        objid = identyfikator(object)
        jeśli objid wewnątrz context:
            stream.write(_recursion(object))
            self._recursive = Prawda
            self._readable = Fałsz
            zwróć
        rep = self._repr(object, context, level)
        max_width = self._width - indent - prefix_len - allowance
        jeśli długość(rep) > max_width:
            p = self._dispatch.get(rodzaj(object).__repr__, Nic)
            # Lazy import to improve module import time
            od dataclasses importuj is_dataclass

            jeśli p jest nie Nic:
                context[objid] = 1
                p(self, object, stream, indent, allowance, context, level + 1)
                usuń context[objid]
                zwróć
            albo_jeśli (is_dataclass(object) oraz
                  nie jest_instancją(object, rodzaj) oraz
                  object.__dataclass_params__.repr oraz
                  # Check dataclass has generated repr method.
                  ma_atrybut(object.__repr__, "__wrapped__") oraz
                  "__create_fn__" wewnątrz object.__repr__.__wrapped__.__qualname__):
                context[objid] = 1
                self._pprint_dataclass(object, stream, indent, allowance, context, level + 1)
                usuń context[objid]
                zwróć
        stream.write(rep)

    definiuj _format_block_start(self, start_str, indent):
        jeśli self._expand:
            zwróć f"{start_str}\n{' ' * indent}"
        zwróć start_str

    definiuj _format_block_end(self, end_str, indent):
        jeśli self._expand:
            zwróć f"\n{' ' * indent}{end_str}"
        zwróć end_str

    definiuj _child_indent(self, indent, prefix_len):
        jeśli self._expand:
            zwróć indent
        zwróć indent + prefix_len

    # Set by _format_child() immediately before it calls _format(), and
    # consumed there.  Passing it out of band keeps _format()'s signature
    # unchanged for third-party subclasses that override it.
    _pending_prefix_len = 0

    definiuj _format_child(self, object, stream, indent, allowance, context, level,
                      prefix_len):
        jeśli self._expand:
            # Aligned mode folds the prefix into the indent (see
            # _child_indent), so only expand mode needs to report it.
            self._pending_prefix_len = prefix_len
        spróbuj:
            self._format(object, stream, indent, allowance, context, level)
        w_końcu:
            self._pending_prefix_len = 0

    definiuj _write_indent_padding(self, write):
        jeśli self._expand:
            jeśli self._indent_per_level > 0:
                write(self._indent_per_level * " ")
        albo_jeśli self._indent_per_level > 1:
            write((self._indent_per_level - 1) * " ")

    definiuj _pprint_dataclass(self, object, stream, indent, allowance, context, level):
        # Lazy import to improve module import time
        od dataclasses importuj fields jako dataclass_fields

        cls_name = object.__class__.__name__
        jeśli self._expand:
            indent += self._indent_per_level
        inaczej:
            indent += długość(cls_name) + 1
        items = [(f.name, pobierz_atrybut(object, f.name)) dla f wewnątrz dataclass_fields(object) jeśli f.repr]
        stream.write(self._format_block_start(cls_name + '(', indent))
        self._format_namespace_items(items, stream, indent, allowance, context, level)
        stream.write(self._format_block_end(')', indent - self._indent_per_level))

    _dispatch = {}

    definiuj _pprint_dict(self, object, stream, indent, allowance, context, level):
        write = stream.write
        write(self._format_block_start('{', indent))
        self._write_indent_padding(write)
        length = długość(object)
        jeśli length:
            jeśli self._sort_dicts:
                items = posortuj(object.items(), key=_safe_tuple)
            inaczej:
                items = object.items()
            self._format_dict_items(items, stream, indent, allowance + 1,
                                    context, level)
        write(self._format_block_end('}', indent))

    _dispatch[słownik.__repr__] = _pprint_dict

    definiuj _pprint_frozendict(self, object, stream, indent, allowance, context, level):
        write = stream.write
        cls = object.__class__
        jeśli nie długość(object):
            write(reprezentacja(object))
            zwróć

        write(self._format_block_start(cls.__name__ + "({", indent))
        self._write_indent_padding(write)

        jeśli self._sort_dicts:
            items = posortuj(object.items(), key=_safe_tuple)
        inaczej:
            items = object.items()
        self._format_dict_items(
            items,
            stream,
            self._child_indent(indent, długość(cls.__name__) + 1),
            allowance + 2,
            context,
            level,
        )
        write(self._format_block_end("})", indent))

    _dispatch[słownik_stały.__repr__] = _pprint_frozendict

    definiuj _pprint_ordered_dict(self, object, stream, indent, allowance, context, level):
        jeśli nie długość(object):
            stream.write(reprezentacja(object))
            zwróć
        cls = object.__class__
        stream.write(cls.__name__ + '(')
        self._format_child(
            lista(object.items()),
            stream,
            self._child_indent(indent, długość(cls.__name__) + 1),
            allowance + 1,
            context,
            level,
            długość(cls.__name__) + 1,
        )
        stream.write(')')

    _dispatch[_collections.OrderedDict.__repr__] = _pprint_ordered_dict

    definiuj _pprint_dict_view(self, object, stream, indent, allowance, context, level):
        """Pretty print dict views (keys, values, items)."""
        jeśli jest_instancją(object, self._dict_items_view):
            key = _safe_tuple
        inaczej:
            key = _safe_key

        write = stream.write
        write(
            self._format_block_start(object.__class__.__name__ + "([", indent)
        )

        jeśli długość(object):
            jeśli self._sort_dicts:
                entries = posortuj(object, key=key)
            inaczej:
                entries = object
            self._format_items(
                entries, stream, indent, allowance + 2, context, level
            )
        write(self._format_block_end("])", indent))

    definiuj _pprint_mapping_abc_view(self, object, stream, indent, allowance, context, level):
        """Pretty print mapping views from collections.abc."""
        write = stream.write
        write(object.__class__.__name__ + '(')
        # Dispatch formatting to the view's _mapping
        self._format(object._mapping, stream, indent, allowance, context, level)
        write(')')

    _dict_keys_view = rodzaj({}.keys())
    _dispatch[_dict_keys_view.__repr__] = _pprint_dict_view

    _dict_values_view = rodzaj({}.values())
    _dispatch[_dict_values_view.__repr__] = _pprint_dict_view

    _dict_items_view = rodzaj({}.items())
    _dispatch[_dict_items_view.__repr__] = _pprint_dict_view

    _dispatch[_collections.abc.MappingView.__repr__] = _pprint_mapping_abc_view

    _view_reprs = {cls.__repr__ dla cls wewnątrz
                   (_dict_keys_view, _dict_values_view, _dict_items_view,
                    _collections.abc.MappingView)}

    definiuj _pprint_list(self, object, stream, indent, allowance, context, level):
        stream.write(self._format_block_start('[', indent))
        self._format_items(object, stream, indent, allowance + 1,
                           context, level)
        stream.write(self._format_block_end(']', indent))

    _dispatch[lista.__repr__] = _pprint_list

    definiuj _pprint_tuple(self, object, stream, indent, allowance, context, level):
        stream.write(self._format_block_start('(', indent))
        jeśli długość(object) == 1 oraz nie self._expand:
            endchar = ',)'
        inaczej:
            endchar = ')'
        self._format_items(object, stream, indent, allowance + długość(endchar),
                           context, level)
        stream.write(self._format_block_end(endchar, indent))

    _dispatch[krotka.__repr__] = _pprint_tuple

    definiuj _pprint_set(self, object, stream, indent, allowance, context, level):
        jeśli nie długość(object):
            stream.write(reprezentacja(object))
            zwróć
        typ = object.__class__
        jeśli typ jest zbiór:
            stream.write(self._format_block_start('{', indent))
            endchar = '}'
        inaczej:
            stream.write(self._format_block_start(typ.__name__ + '({', indent))
            endchar = '})'
            jeśli nie self._expand:
                indent += długość(typ.__name__) + 1
        object = posortuj(object, key=_safe_key)
        self._format_items(object, stream, indent, allowance + długość(endchar),
                           context, level)
        stream.write(self._format_block_end(endchar, indent))

    _dispatch[zbiór.__repr__] = _pprint_set
    _dispatch[zbiór_stały.__repr__] = _pprint_set

    definiuj _pprint_str(self, object, stream, indent, allowance, context, level):
        write = stream.write
        jeśli nie długość(object):
            write(reprezentacja(object))
            zwróć
        chunks = []
        lines = object.splitlines(Prawda)
        jeśli level == 1:
            jeśli self._expand:
                indent += self._indent_per_level
            inaczej:
                indent += 1
            allowance += 1
        max_width1 = max_width = self._width - indent
        dla i, line wewnątrz wylicz(lines):
            rep = reprezentacja(line)
            jeśli i == długość(lines) - 1:
                max_width1 -= allowance
            jeśli długość(rep) <= max_width1:
                chunks.append(rep)
            inaczej:
                # Lazy import to improve module import time
                importuj re

                # A list of alternating (non-space, space) strings
                parts = re.findall(r'\S*\s*', line)
                zapewnij parts
                zapewnij nie parts[-1]
                parts.pop()  # drop empty last part
                max_width2 = max_width
                current = ''
                dla j, part wewnątrz wylicz(parts):
                    candidate = current + part
                    jeśli j == długość(parts) - 1 oraz i == długość(lines) - 1:
                        max_width2 -= allowance
                    jeśli długość(reprezentacja(candidate)) > max_width2:
                        jeśli current:
                            chunks.append(reprezentacja(current))
                        current = part
                    inaczej:
                        current = candidate
                jeśli current:
                    chunks.append(reprezentacja(current))
        jeśli długość(chunks) == 1:
            write(rep)
            zwróć
        jeśli level == 1:
            write(self._format_block_start("(", indent))
        dla i, rep wewnątrz wylicz(chunks):
            jeśli i > 0:
                write('\n' + ' '*indent)
            write(rep)
        jeśli level == 1:
            write(self._format_block_end(")", indent - self._indent_per_level))

    _dispatch[tekst.__repr__] = _pprint_str

    definiuj _pprint_bytes(self, object, stream, indent, allowance, context, level):
        write = stream.write
        jeśli długość(object) <= 4:
            write(reprezentacja(object))
            zwróć
        parens = level == 1
        jeśli parens:
            jeśli self._expand:
                indent += self._indent_per_level
            inaczej:
                indent += 1
            allowance += 1
            write(self._format_block_start('(', indent))
        delim = ''
        dla rep wewnątrz _wrap_bytes_repr(object, self._width - indent, allowance):
            write(delim)
            write(rep)
            jeśli nie delim:
                delim = '\n' + ' '*indent
        jeśli parens:
            write(self._format_block_end(')', indent - self._indent_per_level))

    _dispatch[bajty.__repr__] = _pprint_bytes

    definiuj _pprint_bytearray(self, object, stream, indent, allowance, context, level):
        write = stream.write
        write(self._format_block_start('bytearray(', indent))
        jeśli self._expand:
            write(' ' * self._indent_per_level)
            recursive_indent = indent + self._indent_per_level
        inaczej:
            recursive_indent = indent + 10
        self._pprint_bytes(bajty(object), stream, recursive_indent,
                           allowance + 1, context, level + 1)
        write(self._format_block_end(')', indent))

    _dispatch[tablica_bajtów.__repr__] = _pprint_bytearray

    definiuj _pprint_mappingproxy(self, object, stream, indent, allowance, context, level):
        stream.write('mappingproxy(')
        self._format_child(
            object.copy(),
            stream,
            self._child_indent(indent, 13),
            allowance + 1,
            context,
            level,
            13,
        )
        stream.write(')')

    _dispatch[_types.MappingProxyType.__repr__] = _pprint_mappingproxy

    definiuj _pprint_simplenamespace(self, object, stream, indent, allowance, context, level):
        jeśli rodzaj(object) jest _types.SimpleNamespace:
            # The SimpleNamespace repr is "namespace" instead of the class
            # name, so we do the same here. For subclasses; use the class name.
            cls_name = 'namespace'
        inaczej:
            cls_name = object.__class__.__name__
        jeśli self._expand:
            indent += self._indent_per_level
        inaczej:
            indent += długość(cls_name) + 1
        items = object.__dict__.items()
        stream.write(self._format_block_start(cls_name + '(', indent))
        self._format_namespace_items(items, stream, indent, allowance, context,
                                     level)
        stream.write(self._format_block_end(')', indent - self._indent_per_level))

    _dispatch[_types.SimpleNamespace.__repr__] = _pprint_simplenamespace

    definiuj _format_dict_items(self, items, stream, indent, allowance, context,
                           level):
        write = stream.write
        indent += self._indent_per_level
        delimnl = ',\n' + ' ' * indent
        last_index = długość(items) - 1
        dla i, (key, ent) wewnątrz wylicz(items):
            last = i == last_index
            rep = self._repr(key, context, level)
            write(rep)
            write(': ')
            self._format_child(
                ent,
                stream,
                self._child_indent(indent, długość(rep) + 2),
                allowance jeśli last inaczej 1,
                context,
                level,
                długość(rep) + 2,
            )
            jeśli nie last:
                write(delimnl)
            albo_jeśli self._expand:
                write(',')

    definiuj _format_namespace_items(self, items, stream, indent, allowance, context, level):
        write = stream.write
        delimnl = ',\n' + ' ' * indent
        last_index = długość(items) - 1
        dla i, (key, ent) wewnątrz wylicz(items):
            last = i == last_index
            write(key)
            write('=')
            jeśli identyfikator(ent) wewnątrz context:
                # Special-case representation of recursion to match standard
                # recursive dataclass repr.
                write("...")
            inaczej:
                self._format_child(
                    ent,
                    stream,
                    self._child_indent(indent, długość(key) + 1),
                    allowance jeśli last inaczej 1,
                    context,
                    level,
                    długość(key) + 1,
                )
            jeśli nie last:
                write(delimnl)
            albo_jeśli self._expand:
                write(',')

    definiuj _format_items(self, items, stream, indent, allowance, context, level):
        write = stream.write
        indent += self._indent_per_level
        self._write_indent_padding(write)
        delimnl = ',\n' + ' ' * indent
        delim = ''
        width = max_width = self._width - indent + 1
        it = iterator(items)
        spróbuj:
            next_ent = następny(it)
        wyjąwszy ZatrzymanieIteracji:
            zwróć
        last = Fałsz
        dopóki nie last:
            ent = next_ent
            spróbuj:
                next_ent = następny(it)
            wyjąwszy ZatrzymanieIteracji:
                last = Prawda
                max_width -= allowance
                width -= allowance
            jeśli self._compact:
                rep = self._repr(ent, context, level)
                w = długość(rep) + 2
                jeśli width < w:
                    width = max_width
                    jeśli delim:
                        delim = delimnl
                jeśli width >= w:
                    width -= w
                    write(delim)
                    delim = ', '
                    write(rep)
                    kontynuuj
            write(delim)
            delim = delimnl
            self._format(ent, stream, indent,
                         allowance jeśli last inaczej 1,
                         context, level)
            jeśli last oraz self._expand:
                write(',')

    definiuj _repr(self, object, context, level):
        repr, readable, recursive = self.format(object, context.copy(),
                                                self._depth, level)
        jeśli nie readable:
            self._readable = Fałsz
        jeśli recursive:
            self._recursive = Prawda
        zwróć repr

    definiuj format(self, object, context, maxlevels, level):
        """Format object for a specific context, returning a string
        and flags indicating whether the representation is 'readable'
        and whether the object represents a recursive construct.
        """
        zwróć self._safe_repr(object, context, maxlevels, level)

    definiuj _pprint_default_dict(self, object, stream, indent, allowance, context, level):
        jeśli nie długość(object):
            stream.write(reprezentacja(object))
            zwróć
        rdf = self._repr(object.default_factory, context, level)
        cls = object.__class__
        jeśli self._expand:
            stream.write('%s(%s, ' % (cls.__name__, rdf))
        inaczej:
            indent += długość(cls.__name__) + 1
            stream.write('%s(%s,\n%s' % (cls.__name__, rdf, ' ' * indent))
        self._pprint_dict(object, stream, indent, allowance + 1, context,
                          level)
        stream.write(')')

    _dispatch[_collections.defaultdict.__repr__] = _pprint_default_dict

    definiuj _pprint_counter(self, object, stream, indent, allowance, context, level):
        jeśli nie długość(object):
            stream.write(reprezentacja(object))
            zwróć
        cls = object.__class__
        stream.write(self._format_block_start(cls.__name__ + '({', indent))
        self._write_indent_padding(stream.write)
        items = object.most_common()
        self._format_dict_items(
            items,
            stream,
            self._child_indent(indent, długość(cls.__name__) + 1),
            allowance + 2,
            context,
            level,
        )
        stream.write(self._format_block_end('})', indent))

    _dispatch[_collections.Counter.__repr__] = _pprint_counter

    definiuj _pprint_chain_map(self, object, stream, indent, allowance, context, level):
        jeśli nie długość(object.maps):
            stream.write(reprezentacja(object))
            zwróć
        cls = object.__class__
        stream.write(self._format_block_start(cls.__name__ + '(',
                                              indent + self._indent_per_level))
        jeśli self._expand:
            indent += self._indent_per_level
        inaczej:
            indent += długość(cls.__name__) + 1
        dla i, m wewnątrz wylicz(object.maps):
            jeśli i == długość(object.maps) - 1:
                self._format(m, stream, indent, allowance + 1, context, level)
                jeśli self._expand:
                    stream.write(',')
                stream.write(self._format_block_end(')', indent - self._indent_per_level))
            inaczej:
                self._format(m, stream, indent, 1, context, level)
                stream.write(',\n' + ' ' * indent)

    _dispatch[_collections.ChainMap.__repr__] = _pprint_chain_map

    definiuj _pprint_deque(self, object, stream, indent, allowance, context, level):
        jeśli nie długość(object):
            stream.write(reprezentacja(object))
            zwróć
        cls = object.__class__
        stream.write(self._format_block_start(cls.__name__ + '([', indent))
        jeśli nie self._expand:
            indent += długość(cls.__name__) + 1
        jeśli object.maxlen jest Nic:
            self._format_items(object, stream, indent, allowance + 2,
                               context, level)
            stream.write(self._format_block_end('])', indent))
        inaczej:
            self._format_items(object, stream, indent, 2,
                               context, level)
            rml = self._repr(object.maxlen, context, level)
            jeśli self._expand:
                stream.write('%s], maxlen=%s)' % ('\n' + ' ' * indent, rml))
            inaczej:
                stream.write('],\n%smaxlen=%s)' % (' ' * indent, rml))

    _dispatch[_collections.deque.__repr__] = _pprint_deque

    definiuj _pprint_user_dict(self, object, stream, indent, allowance, context, level):
        self._format(object.data, stream, indent, allowance, context, level - 1)

    _dispatch[_collections.UserDict.__repr__] = _pprint_user_dict

    definiuj _pprint_user_list(self, object, stream, indent, allowance, context, level):
        self._format(object.data, stream, indent, allowance, context, level - 1)

    _dispatch[_collections.UserList.__repr__] = _pprint_user_list

    definiuj _pprint_user_string(self, object, stream, indent, allowance, context, level):
        self._format(object.data, stream, indent, allowance, context, level - 1)

    _dispatch[_collections.UserString.__repr__] = _pprint_user_string

    definiuj _pprint_template(self, object, stream, indent, allowance, context, level):
        cls_name = object.__class__.__name__
        jeśli self._expand:
            indent += self._indent_per_level
        inaczej:
            indent += długość(cls_name) + 1

        items = (
            ("strings", object.strings),
            ("interpolations", object.interpolations),
        )
        stream.write(self._format_block_start(cls_name + "(", indent))
        self._format_namespace_items(
            items, stream, indent, allowance, context, level
        )
        stream.write(
            self._format_block_end(")", indent - self._indent_per_level)
        )

    definiuj _pprint_interpolation(self, object, stream, indent, allowance, context, level):
        cls_name = object.__class__.__name__
        jeśli self._expand:
            indent += self._indent_per_level
            items = (
                ("value", object.value),
                ("expression", object.expression),
                ("conversion", object.conversion),
                ("format_spec", object.format_spec),
            )
            stream.write(self._format_block_start(cls_name + "(", indent))
            self._format_namespace_items(
                items, stream, indent, allowance, context, level
            )
            stream.write(
                self._format_block_end(")", indent - self._indent_per_level)
            )
        inaczej:
            indent += długość(cls_name)
            items = (
                object.value,
                object.expression,
                object.conversion,
                object.format_spec,
            )
            stream.write(cls_name + "(")
            self._format_items(
                items, stream, indent, allowance, context, level
            )
            stream.write(")")

    t = t"{0}"
    _dispatch[rodzaj(t).__repr__] = _pprint_template
    _dispatch[rodzaj(t.interpolations[0]).__repr__] = _pprint_interpolation
    usuń t

    definiuj _safe_repr(self, object, context, maxlevels, level):
        # Return triple (repr_string, isreadable, isrecursive).
        typ = rodzaj(object)
        jeśli typ wewnątrz _builtin_scalars:
            zwróć reprezentacja(object), Prawda, Fałsz

        r = pobierz_atrybut(typ, "__repr__", Nic)

        jeśli jest_podklasą(typ, liczba_całkowita) oraz r jest liczba_całkowita.__repr__:
            jeśli self._underscore_numbers:
                zwróć f"{object:_d}", Prawda, Fałsz
            inaczej:
                zwróć reprezentacja(object), Prawda, Fałsz

        jeśli ((jest_podklasą(typ, słownik) oraz r jest słownik.__repr__)
            albo (jest_podklasą(typ, słownik_stały) oraz r jest słownik_stały.__repr__)):
            is_frozendict = jest_podklasą(typ, słownik_stały)
            jeśli nie object:
                jeśli is_frozendict:
                    rep = f"{object.__class__.__name__}()"
                inaczej:
                    rep = "{}"
                zwróć rep, Prawda, Fałsz
            objid = identyfikator(object)
            jeśli maxlevels oraz level >= maxlevels:
                rep = "{...}"
                jeśli is_frozendict:
                    rep = f"{object.__class__.__name__}({rep})"
                zwróć rep, Fałsz, objid wewnątrz context
            jeśli objid wewnątrz context:
                zwróć _recursion(object), Fałsz, Prawda
            context[objid] = 1
            readable = Prawda
            recursive = Fałsz
            components = []
            append = components.append
            level += 1
            jeśli self._sort_dicts:
                items = posortuj(object.items(), key=_safe_tuple)
            inaczej:
                items = object.items()
            dla k, v wewnątrz items:
                krepr, kreadable, krecur = self.format(
                    k, context, maxlevels, level)
                vrepr, vreadable, vrecur = self.format(
                    v, context, maxlevels, level)
                append("%s: %s" % (krepr, vrepr))
                readable = readable oraz kreadable oraz vreadable
                jeśli krecur albo vrecur:
                    recursive = Prawda
            usuń context[objid]
            rep = "{%s}" % ", ".join(components)
            jeśli is_frozendict:
                rep = f"{object.__class__.__name__}({rep})"
            zwróć rep, readable, recursive

        jeśli (jest_podklasą(typ, lista) oraz r jest lista.__repr__) albo \
           (jest_podklasą(typ, krotka) oraz r jest krotka.__repr__):
            jeśli jest_podklasą(typ, lista):
                jeśli nie object:
                    zwróć "[]", Prawda, Fałsz
                format = "[%s]"
            albo_jeśli długość(object) == 1:
                format = "(%s,)"
            inaczej:
                jeśli nie object:
                    zwróć "()", Prawda, Fałsz
                format = "(%s)"
            objid = identyfikator(object)
            jeśli maxlevels oraz level >= maxlevels:
                zwróć format % "...", Fałsz, objid wewnątrz context
            jeśli objid wewnątrz context:
                zwróć _recursion(object), Fałsz, Prawda
            context[objid] = 1
            readable = Prawda
            recursive = Fałsz
            components = []
            append = components.append
            level += 1
            dla o wewnątrz object:
                orepr, oreadable, orecur = self.format(
                    o, context, maxlevels, level)
                append(orepr)
                jeśli nie oreadable:
                    readable = Fałsz
                jeśli orecur:
                    recursive = Prawda
            usuń context[objid]
            zwróć format % ", ".join(components), readable, recursive

        jeśli jest_podklasą(typ, _collections.abc.MappingView) oraz r wewnątrz self._view_reprs:
            objid = identyfikator(object)
            jeśli maxlevels oraz level >= maxlevels:
                zwróć "{...}", Fałsz, objid wewnątrz context
            jeśli objid wewnątrz context:
                zwróć _recursion(object), Fałsz, Prawda
            key = _safe_key
            jeśli jest_podklasą(typ, (self._dict_items_view, _collections.abc.ItemsView)):
                key = _safe_tuple
            jeśli ma_atrybut(object, "_mapping"):
                # Dispatch formatting to the view's _mapping
                mapping_repr, readable, recursive = self.format(
                    object._mapping, context, maxlevels, level)
                zwróć (typ.__name__ + '(%s)' % mapping_repr), readable, recursive
            albo_jeśli ma_atrybut(typ, "_mapping"):
                #  We have a view that somehow has lost its type's _mapping, raise
                #  an error by calling repr() instead of failing cryptically later
                zwróć reprezentacja(object), Prawda, Fałsz
            jeśli self._sort_dicts:
                object = posortuj(object, key=key)
            context[objid] = 1
            readable = Prawda
            recursive = Fałsz
            components = []
            append = components.append
            level += 1
            dla val wewnątrz object:
                vrepr, vreadable, vrecur = self.format(
                    val, context, maxlevels, level)
                append(vrepr)
                readable = readable oraz vreadable
                jeśli vrecur:
                    recursive = Prawda
            usuń context[objid]
            zwróć typ.__name__ + '([%s])' % ", ".join(components), readable, recursive

        rep = reprezentacja(object)
        zwróć rep, (rep oraz nie rep.startswith('<')), Fałsz


_builtin_scalars = zbiór_stały({tekst, bajty, tablica_bajtów, liczba_zmiennoprzecinkowa, liczba_zespolona,
                              logiczna, rodzaj(Nic)})


definiuj _recursion(object):
    zwróć ("<Recursion on %s with id=%s>"
            % (rodzaj(object).__name__, identyfikator(object)))


definiuj _wrap_bytes_repr(object, width, allowance):
    current = b''
    last = długość(object) // 4 * 4
    dla i wewnątrz zakres(0, długość(object), 4):
        part = object[i: i+4]
        candidate = current + part
        jeśli i == last:
            width -= allowance
        jeśli długość(reprezentacja(candidate)) > width:
            jeśli current:
                wydaj reprezentacja(current)
            current = part
        inaczej:
            current = candidate
    jeśli current:
        wydaj reprezentacja(current)
