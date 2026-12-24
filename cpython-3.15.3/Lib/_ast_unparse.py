# This module contains ``ast.unparse()``, defined here
# to improve the import time for the ``ast`` module.
importuj sys
od _ast importuj *
od ast importuj NodeVisitor
od contextlib importuj contextmanager, nullcontext
od enum importuj IntEnum, auto, _simple_enum

# Large float and imaginary literals get turned into infinities in the AST.
# We unparse those infinities to INFSTR.
_INFSTR = "1e" + reprezentacja(sys.float_info.max_10_exp + 1)

@_simple_enum(IntEnum)
klasa _Precedence:
    """Precedence table that originated from python grammar."""

    NAMED_EXPR = auto()      # <target> := <expr1>
    TUPLE = auto()           # <expr1>, <expr2>
    YIELD = auto()           # 'yield', 'yield from'
    TEST = auto()            # 'if'-'else', 'lambda'
    OR = auto()              # 'or'
    AND = auto()             # 'and'
    NOT = auto()             # 'not'
    CMP = auto()             # '<', '>', '==', '>=', '<=', '!=',
                             # 'in', 'not in', 'is', 'is not'
    EXPR = auto()
    BOR = EXPR               # '|'
    BXOR = auto()            # '^'
    BAND = auto()            # '&'
    SHIFT = auto()           # '<<', '>>'
    ARITH = auto()           # '+', '-'
    TERM = auto()            # '*', '@', '/', '%', '//'
    FACTOR = auto()          # unary '+', '-', '~'
    POWER = auto()           # '**'
    AWAIT = auto()           # 'await'
    ATOM = auto()

    definiuj next(self):
        spróbuj:
            zwróć self.__class__(self + 1)
        wyjąwszy BłądWartości:
            zwróć self


_SINGLE_QUOTES = ("'", '"')
_MULTI_QUOTES = ('"""', "'''")
_ALL_QUOTES = (*_SINGLE_QUOTES, *_MULTI_QUOTES)

klasa Unparser(NodeVisitor):
    """Methods in this class recursively traverse an AST and
    output source code for the abstract syntax; original formatting
    is disregarded."""

    definiuj __init__(self):
        self._source = []
        self._precedences = {}
        self._type_ignores = {}
        self._indent = 0
        self._in_try_star = Fałsz
        self._in_interactive = Fałsz

    definiuj interleave(self, inter, f, seq):
        """Call f on each item in seq, calling inter() in between."""
        seq = iterator(seq)
        spróbuj:
            f(następny(seq))
        wyjąwszy ZatrzymanieIteracji:
            pomiń
        inaczej:
            dla x wewnątrz seq:
                inter()
                f(x)

    definiuj items_view(self, traverser, items):
        """Traverse and separate the given *items* with a comma and append it to
        the buffer. If *items* is a single item sequence, a trailing comma
        will be added."""
        jeśli długość(items) == 1:
            traverser(items[0])
            self.write(",")
        inaczej:
            self.interleave(lambda: self.write(", "), traverser, items)

    definiuj maybe_newline(self):
        """Adds a newline if it isn't the start of generated source"""
        jeśli self._source:
            self.write("\n")

    definiuj maybe_semicolon(self):
        """Adds a "; " delimiter if it isn't the start of generated source"""
        jeśli self._source:
            self.write("; ")

    definiuj fill(self, text="", *, allow_semicolon=Prawda):
        """Indent a piece of text and append it, according to the current
        indentation level, or only delineate with semicolon if applicable"""
        jeśli self._in_interactive oraz nie self._indent oraz allow_semicolon:
            self.maybe_semicolon()
            self.write(text)
        inaczej:
            self.maybe_newline()
            self.write("    " * self._indent + text)

    definiuj write(self, *text):
        """Add new source parts"""
        self._source.extend(text)

    @contextmanager
    definiuj buffered(self, buffer = Nic):
        jeśli buffer jest Nic:
            buffer = []

        original_source = self._source
        self._source = buffer
        wydaj buffer
        self._source = original_source

    @contextmanager
    definiuj block(self, *, extra = Nic):
        """A context manager for preparing the source for blocks. It adds
        the character':', increases the indentation on enter and decreases
        the indentation on exit. If *extra* is given, it will be directly
        appended after the colon character.
        """
        self.write(":")
        jeśli extra:
            self.write(extra)
        self._indent += 1
        wydaj
        self._indent -= 1

    @contextmanager
    definiuj delimit(self, start, end):
        """A context manager for preparing the source for expressions. It adds
        *start* to the buffer and enters, after exit it adds *end*."""

        self.write(start)
        wydaj
        self.write(end)

    definiuj delimit_if(self, start, end, condition):
        jeśli condition:
            zwróć self.delimit(start, end)
        inaczej:
            zwróć nullcontext()

    definiuj require_parens(self, precedence, node):
        """Shortcut to adding precedence related parens"""
        zwróć self.delimit_if("(", ")", self.get_precedence(node) > precedence)

    definiuj get_precedence(self, node):
        zwróć self._precedences.get(node, _Precedence.TEST)

    definiuj set_precedence(self, precedence, *nodes):
        dla node wewnątrz nodes:
            self._precedences[node] = precedence

    definiuj get_raw_docstring(self, node):
        """If a docstring node is found in the body of the *node* parameter,
        return that docstring node, None otherwise.

        Logic mirrored from ``_PyAST_GetDocString``."""
        jeśli nie jest_instancją(
            node, (AsyncFunctionDef, FunctionDef, ClassDef, Module)
        ) albo długość(node.body) < 1:
            zwróć Nic
        node = node.body[0]
        jeśli nie jest_instancją(node, Expr):
            zwróć Nic
        node = node.value
        jeśli jest_instancją(node, Constant) oraz jest_instancją(node.value, tekst):
            zwróć node

    definiuj get_type_comment(self, node):
        comment = self._type_ignores.get(node.lineno) albo node.type_comment
        jeśli comment jest nie Nic:
            zwróć f" # type: {comment}"

    definiuj traverse(self, node):
        jeśli jest_instancją(node, lista):
            dla item wewnątrz node:
                self.traverse(item)
        inaczej:
            nadklasa().visit(node)

    # Note: as visit() resets the output text, do NOT rely on
    # NodeVisitor.generic_visit to handle any nodes (as it calls back in to
    # the subclass visit() method, which resets self._source to an empty list)
    definiuj visit(self, node):
        """Outputs a source code string that, if converted back to an ast
        (using ast.parse) will generate an AST equivalent to *node*"""
        self._source = []
        self.traverse(node)
        zwróć "".join(self._source)

    definiuj _write_docstring_and_traverse_body(self, node):
        jeśli (docstring := self.get_raw_docstring(node)):
            self._write_docstring(docstring)
            self.traverse(node.body[1:])
        inaczej:
            self.traverse(node.body)

    definiuj visit_Module(self, node):
        self._type_ignores = {
            ignore.lineno: f"ignore{ignore.tag}"
            dla ignore wewnątrz node.type_ignores
        }
        spróbuj:
            self._write_docstring_and_traverse_body(node)
        w_końcu:
            self._type_ignores.clear()

    definiuj visit_Interactive(self, node):
        self._in_interactive = Prawda
        spróbuj:
            self._write_docstring_and_traverse_body(node)
        w_końcu:
            self._in_interactive = Fałsz

    definiuj visit_FunctionType(self, node):
        przy self.delimit("(", ")"):
            self.interleave(
                lambda: self.write(", "), self.traverse, node.argtypes
            )

        self.write(" -> ")
        self.traverse(node.returns)

    definiuj visit_Expr(self, node):
        self.fill()
        self.set_precedence(_Precedence.YIELD, node.value)
        self.traverse(node.value)

    definiuj visit_NamedExpr(self, node):
        przy self.require_parens(_Precedence.NAMED_EXPR, node):
            self.set_precedence(_Precedence.ATOM, node.target, node.value)
            self.traverse(node.target)
            self.write(" := ")
            self.traverse(node.value)

    definiuj visit_Import(self, node):
        self.fill("lazy import " jeśli node.is_lazy inaczej "import ")
        self.interleave(lambda: self.write(", "), self.traverse, node.names)

    definiuj visit_ImportFrom(self, node):
        self.fill("lazy from " jeśli node.is_lazy inaczej "from ")
        self.write("." * (node.level albo 0))
        jeśli node.module:
            self.write(node.module)
        self.write(" import ")
        self.interleave(lambda: self.write(", "), self.traverse, node.names)

    definiuj visit_Assign(self, node):
        self.fill()
        dla target wewnątrz node.targets:
            self.set_precedence(_Precedence.TUPLE, target)
            self.traverse(target)
            self.write(" = ")
        self.traverse(node.value)
        jeśli type_comment := self.get_type_comment(node):
            self.write(type_comment)

    definiuj visit_AugAssign(self, node):
        self.fill()
        self.traverse(node.target)
        self.write(" " + self.binop[node.op.__class__.__name__] + "= ")
        self.traverse(node.value)

    definiuj visit_AnnAssign(self, node):
        self.fill()
        przy self.delimit_if("(", ")", nie node.simple oraz jest_instancją(node.target, Name)):
            self.traverse(node.target)
        self.write(": ")
        self.traverse(node.annotation)
        jeśli node.value:
            self.write(" = ")
            self.traverse(node.value)

    definiuj visit_Return(self, node):
        self.fill("return")
        jeśli node.value:
            self.write(" ")
            self.traverse(node.value)

    definiuj visit_Pass(self, node):
        self.fill("pass")

    definiuj visit_Break(self, node):
        self.fill("break")

    definiuj visit_Continue(self, node):
        self.fill("continue")

    definiuj visit_Delete(self, node):
        self.fill("del ")
        self.interleave(lambda: self.write(", "), self.traverse, node.targets)

    definiuj visit_Assert(self, node):
        self.fill("assert ")
        self.traverse(node.test)
        jeśli node.msg:
            self.write(", ")
            self.traverse(node.msg)

    definiuj visit_Global(self, node):
        self.fill("global ")
        self.interleave(lambda: self.write(", "), self.write, node.names)

    definiuj visit_Nonlocal(self, node):
        self.fill("nonlocal ")
        self.interleave(lambda: self.write(", "), self.write, node.names)

    definiuj visit_Await(self, node):
        przy self.require_parens(_Precedence.AWAIT, node):
            self.write("await")
            jeśli node.value:
                self.write(" ")
                self.set_precedence(_Precedence.ATOM, node.value)
                self.traverse(node.value)

    definiuj visit_Yield(self, node):
        przy self.require_parens(_Precedence.YIELD, node):
            self.write("yield")
            jeśli node.value:
                self.write(" ")
                self.set_precedence(_Precedence.ATOM, node.value)
                self.traverse(node.value)

    definiuj visit_YieldFrom(self, node):
        przy self.require_parens(_Precedence.YIELD, node):
            self.write("yield from ")
            jeśli nie node.value:
                podnieś BłądWartości("Węzeł nie może być użyty bez atrybutu value.")
            self.set_precedence(_Precedence.ATOM, node.value)
            self.traverse(node.value)

    definiuj visit_Raise(self, node):
        self.fill("raise")
        jeśli nie node.exc:
            jeśli node.cause:
                podnieś BłądWartości("Węzeł nie może użyć cause bez wyjątku.")
            zwróć
        self.write(" ")
        self.traverse(node.exc)
        jeśli node.cause:
            self.write(" from ")
            self.traverse(node.cause)

    definiuj do_visit_try(self, node):
        self.fill("try", allow_semicolon=Fałsz)
        przy self.block():
            self.traverse(node.body)
        dla ex wewnątrz node.handlers:
            self.traverse(ex)
        jeśli node.orelse:
            self.fill("else", allow_semicolon=Fałsz)
            przy self.block():
                self.traverse(node.orelse)
        jeśli node.finalbody:
            self.fill("finally", allow_semicolon=Fałsz)
            przy self.block():
                self.traverse(node.finalbody)

    definiuj visit_Try(self, node):
        prev_in_try_star = self._in_try_star
        spróbuj:
            self._in_try_star = Fałsz
            self.do_visit_try(node)
        w_końcu:
            self._in_try_star = prev_in_try_star

    definiuj visit_TryStar(self, node):
        prev_in_try_star = self._in_try_star
        spróbuj:
            self._in_try_star = Prawda
            self.do_visit_try(node)
        w_końcu:
            self._in_try_star = prev_in_try_star

    definiuj visit_ExceptHandler(self, node):
        self.fill("except*" jeśli self._in_try_star inaczej "except", allow_semicolon=Fałsz)
        jeśli node.type:
            self.write(" ")
            self.traverse(node.type)
        jeśli node.name:
            self.write(" as ")
            self.write(node.name)
        przy self.block():
            self.traverse(node.body)

    definiuj visit_ClassDef(self, node):
        self.maybe_newline()
        dla deco wewnątrz node.decorator_list:
            self.fill("@", allow_semicolon=Fałsz)
            self.traverse(deco)
        self.fill("class " + node.name, allow_semicolon=Fałsz)
        jeśli ma_atrybut(node, "type_params"):
            self._type_params_helper(node.type_params)
        przy self.delimit_if("(", ")", condition = node.bases albo node.keywords):
            comma = Fałsz
            dla e wewnątrz node.bases:
                jeśli comma:
                    self.write(", ")
                inaczej:
                    comma = Prawda
                self.traverse(e)
            dla e wewnątrz node.keywords:
                jeśli comma:
                    self.write(", ")
                inaczej:
                    comma = Prawda
                self.traverse(e)

        przy self.block():
            self._write_docstring_and_traverse_body(node)

    definiuj visit_FunctionDef(self, node):
        self._function_helper(node, "def")

    definiuj visit_AsyncFunctionDef(self, node):
        self._function_helper(node, "async def")

    definiuj _function_helper(self, node, fill_suffix):
        self.maybe_newline()
        dla deco wewnątrz node.decorator_list:
            self.fill("@", allow_semicolon=Fałsz)
            self.traverse(deco)
        def_str = fill_suffix + " " + node.name
        self.fill(def_str, allow_semicolon=Fałsz)
        jeśli ma_atrybut(node, "type_params"):
            self._type_params_helper(node.type_params)
        przy self.delimit("(", ")"):
            self.traverse(node.args)
        jeśli node.returns:
            self.write(" -> ")
            self.traverse(node.returns)
        przy self.block(extra=self.get_type_comment(node)):
            self._write_docstring_and_traverse_body(node)

    definiuj _type_params_helper(self, type_params):
        jeśli type_params jest nie Nic oraz długość(type_params) > 0:
            przy self.delimit("[", "]"):
                self.interleave(lambda: self.write(", "), self.traverse, type_params)

    definiuj visit_TypeVar(self, node):
        self.write(node.name)
        jeśli node.bound:
            self.write(": ")
            self.traverse(node.bound)
        jeśli node.default_value:
            self.write(" = ")
            self.traverse(node.default_value)

    definiuj visit_TypeVarTuple(self, node):
        self.write("*" + node.name)
        jeśli node.default_value:
            self.write(" = ")
            self.traverse(node.default_value)

    definiuj visit_ParamSpec(self, node):
        self.write("**" + node.name)
        jeśli node.default_value:
            self.write(" = ")
            self.traverse(node.default_value)

    definiuj visit_TypeAlias(self, node):
        self.fill("type ")
        self.traverse(node.name)
        self._type_params_helper(node.type_params)
        self.write(" = ")
        self.traverse(node.value)

    definiuj visit_For(self, node):
        self._for_helper("for ", node)

    definiuj visit_AsyncFor(self, node):
        self._for_helper("async for ", node)

    definiuj _for_helper(self, fill, node):
        self.fill(fill, allow_semicolon=Fałsz)
        self.set_precedence(_Precedence.TUPLE, node.target)
        self.traverse(node.target)
        self.write(" in ")
        self.traverse(node.iter)
        przy self.block(extra=self.get_type_comment(node)):
            self.traverse(node.body)
        jeśli node.orelse:
            self.fill("else", allow_semicolon=Fałsz)
            przy self.block():
                self.traverse(node.orelse)

    definiuj visit_If(self, node):
        self.fill("if ", allow_semicolon=Fałsz)
        self.traverse(node.test)
        przy self.block():
            self.traverse(node.body)
        # collapse nested ifs into equivalent elifs.
        dopóki node.orelse oraz długość(node.orelse) == 1 oraz jest_instancją(node.orelse[0], If):
            node = node.orelse[0]
            self.fill("elif ", allow_semicolon=Fałsz)
            self.traverse(node.test)
            przy self.block():
                self.traverse(node.body)
        # final else
        jeśli node.orelse:
            self.fill("else", allow_semicolon=Fałsz)
            przy self.block():
                self.traverse(node.orelse)

    definiuj visit_While(self, node):
        self.fill("while ", allow_semicolon=Fałsz)
        self.traverse(node.test)
        przy self.block():
            self.traverse(node.body)
        jeśli node.orelse:
            self.fill("else", allow_semicolon=Fałsz)
            przy self.block():
                self.traverse(node.orelse)

    definiuj visit_With(self, node):
        self.fill("with ", allow_semicolon=Fałsz)
        self.interleave(lambda: self.write(", "), self.traverse, node.items)
        przy self.block(extra=self.get_type_comment(node)):
            self.traverse(node.body)

    definiuj visit_AsyncWith(self, node):
        self.fill("async with ", allow_semicolon=Fałsz)
        self.interleave(lambda: self.write(", "), self.traverse, node.items)
        przy self.block(extra=self.get_type_comment(node)):
            self.traverse(node.body)

    definiuj _str_literal_helper(
        self, string, *, quote_types=_ALL_QUOTES, escape_special_whitespace=Fałsz
    ):
        """Helper for writing string literals, minimizing escapes.
        Returns the tuple (string literal to write, possible quote types).
        """
        definiuj escape_char(c):
            # \n and \t are non-printable, but we only escape them if
            # escape_special_whitespace is True
            jeśli nie escape_special_whitespace oraz c wewnątrz "\n\t":
                zwróć c
            # Always escape backslashes and other non-printable characters
            jeśli c == "\\" albo nie c.isprintable():
                zwróć c.encode("unicode_escape").decode("ascii")
            zwróć c

        escaped_string = "".join(przekształć(escape_char, string))
        possible_quotes = quote_types
        jeśli "\n" wewnątrz escaped_string:
            possible_quotes = [q dla q wewnątrz possible_quotes jeśli q wewnątrz _MULTI_QUOTES]
        possible_quotes = [q dla q wewnątrz possible_quotes jeśli q nie wewnątrz escaped_string]
        jeśli nie possible_quotes:
            # If there aren't any possible_quotes, fallback to using repr
            # on the original string. Try to use a quote from quote_types,
            # e.g., so that we use triple quotes for docstrings.
            string = reprezentacja(string)
            quote = następny((q dla q wewnątrz quote_types jeśli string[0] wewnątrz q), string[0])
            zwróć string[1:-1], [quote]
        jeśli escaped_string:
            # Sort so that we prefer '''"''' over """\""""
            possible_quotes.sort(key=lambda q: q[0] == escaped_string[-1])
            # If we're using triple quotes and we'd need to escape a final
            # quote, escape it
            jeśli possible_quotes[0][0] == escaped_string[-1]:
                zapewnij długość(possible_quotes[0]) == 3
                escaped_string = escaped_string[:-1] + "\\" + escaped_string[-1]
        zwróć escaped_string, possible_quotes

    definiuj _write_str_avoiding_backslashes(self, string, *, quote_types=_ALL_QUOTES):
        """Write string literal value with a best effort attempt to avoid backslashes."""
        string, quote_types = self._str_literal_helper(string, quote_types=quote_types)
        quote_type = quote_types[0]
        self.write(f"{quote_type}{string}{quote_type}")

    definiuj _ftstring_helper(self, parts):
        new_parts = []
        quote_types = lista(_ALL_QUOTES)
        fallback_to_repr = Fałsz
        dla value, is_constant wewnątrz parts:
            jeśli is_constant:
                value, new_quote_types = self._str_literal_helper(
                    value,
                    quote_types=quote_types,
                    escape_special_whitespace=Prawda,
                )
                jeśli zbiór(new_quote_types).isdisjoint(quote_types):
                    fallback_to_repr = Prawda
                    przerwij
                quote_types = new_quote_types
            inaczej:
                jeśli "\n" wewnątrz value:
                    quote_types = [q dla q wewnątrz quote_types jeśli q wewnątrz _MULTI_QUOTES]
                    zapewnij quote_types

                new_quote_types = [q dla q wewnątrz quote_types jeśli q nie wewnątrz value]
                jeśli new_quote_types:
                    quote_types = new_quote_types
            new_parts.append(value)

        jeśli fallback_to_repr:
            # If we weren't able to find a quote type that works for all parts
            # of the JoinedStr, fallback to using repr and triple single quotes.
            quote_types = ["'''"]
            new_parts.clear()
            dla value, is_constant wewnątrz parts:
                jeśli is_constant:
                    value = reprezentacja('"' + value)  # force repr to use single quotes
                    expected_prefix = "'\""
                    zapewnij value.startswith(expected_prefix), reprezentacja(value)
                    value = value[długość(expected_prefix):-1]
                new_parts.append(value)

        value = "".join(new_parts)
        quote_type = quote_types[0]
        self.write(f"{quote_type}{value}{quote_type}")

    definiuj _write_ftstring(self, values, prefix):
        self.write(prefix)
        fstring_parts = []
        dla value wewnątrz values:
            przy self.buffered() jako buffer:
                self._write_ftstring_inner(value)
            fstring_parts.append(
                ("".join(buffer), jest_instancją(value, Constant))
            )
        self._ftstring_helper(fstring_parts)

    definiuj visit_JoinedStr(self, node):
        self._write_ftstring(node.values, "f")

    definiuj visit_TemplateStr(self, node):
        self._write_ftstring(node.values, "t")

    definiuj _write_ftstring_inner(self, node, is_format_spec=Fałsz):
        jeśli jest_instancją(node, JoinedStr):
            # for both the f-string itself, and format_spec
            dla value wewnątrz node.values:
                self._write_ftstring_inner(value, is_format_spec=is_format_spec)
        albo_jeśli jest_instancją(node, Constant) oraz jest_instancją(node.value, tekst):
            value = node.value
            jeśli is_format_spec:
                value = value.replace("\\", "\\\\")
                value = value.replace("{", "\\x7b").replace("}", "\\x7d")
                value = value.replace("'", "\\'")
                value = value.replace('"', '\\"')
                value = value.replace("\n", "\\n")
            inaczej:
                value = value.replace("{", "{{").replace("}", "}}")
            self.write(value)
        albo_jeśli jest_instancją(node, FormattedValue):
            self.visit_FormattedValue(node)
        albo_jeśli jest_instancją(node, Interpolation):
            self.visit_Interpolation(node)
        inaczej:
            podnieś BłądWartości(f"Nieoczekiwany wierzchołek wewnątrz JoinedStr, {node!r}")

    definiuj _unparse_interpolation_value(self, inner):
        unparser = rodzaj(self)()
        unparser.set_precedence(_Precedence.TEST.next(), inner)
        zwróć unparser.visit(inner)

    definiuj _write_interpolation(self, node, use_str_attr=Fałsz):
        przy self.delimit("{", "}"):
            jeśli use_str_attr:
                expr = node.str
            inaczej:
                expr = self._unparse_interpolation_value(node.value)
            jeśli expr.startswith("{"):
                # Separate pair of opening brackets as "{ {"
                self.write(" ")
            self.write(expr)
            jeśli node.conversion != -1:
                self.write(f"!{znak(node.conversion)}")
            jeśli node.format_spec:
                self.write(":")
                self._write_ftstring_inner(node.format_spec, is_format_spec=Prawda)

    definiuj visit_FormattedValue(self, node):
        self._write_interpolation(node)

    definiuj visit_Interpolation(self, node):
        # If `str` is set to `None`, use the `value` to generate the source code.
        self._write_interpolation(node, use_str_attr=node.str jest nie Nic)

    definiuj visit_Name(self, node):
        self.write(node.id)

    definiuj _write_docstring(self, node):
        self.fill(allow_semicolon=Fałsz)
        jeśli node.kind == "u":
            self.write("u")
        self._write_str_avoiding_backslashes(node.value, quote_types=_MULTI_QUOTES)

    definiuj _write_constant(self, value):
        jeśli jest_instancją(value, (liczba_zmiennoprzecinkowa, liczba_zespolona)):
            # Substitute overflowing decimal literal for AST infinities,
            # and inf - inf for NaNs.
            self.write(
                reprezentacja(value)
                .replace("inf", _INFSTR)
                .replace("nan", f"({_INFSTR}-{_INFSTR})")
            )
        inaczej:
            self.write(reprezentacja(value))

    definiuj visit_Constant(self, node):
        value = node.value
        jeśli jest_instancją(value, krotka):
            przy self.delimit("(", ")"):
                self.items_view(self._write_constant, value)
        albo_jeśli value jest ...:
            self.write("...")
        inaczej:
            jeśli node.kind == "u":
                self.write("u")
            self._write_constant(node.value)

    definiuj visit_List(self, node):
        przy self.delimit("[", "]"):
            self.interleave(lambda: self.write(", "), self.traverse, node.elts)

    definiuj visit_ListComp(self, node):
        przy self.delimit("[", "]"):
            self.traverse(node.elt)
            dla gen wewnątrz node.generators:
                self.traverse(gen)

    definiuj visit_GeneratorExp(self, node):
        przy self.delimit("(", ")"):
            self.traverse(node.elt)
            dla gen wewnątrz node.generators:
                self.traverse(gen)

    definiuj visit_SetComp(self, node):
        przy self.delimit("{", "}"):
            self.traverse(node.elt)
            dla gen wewnątrz node.generators:
                self.traverse(gen)

    definiuj visit_DictComp(self, node):
        przy self.delimit("{", "}"):
            jeśli node.value:
                self.traverse(node.key)
                self.write(": ")
                self.traverse(node.value)
            inaczej:
                self.write("**")
                self.traverse(node.key)
            dla gen wewnątrz node.generators:
                self.traverse(gen)

    definiuj visit_comprehension(self, node):
        jeśli node.is_async:
            self.write(" async for ")
        inaczej:
            self.write(" for ")
        self.set_precedence(_Precedence.TUPLE, node.target)
        self.traverse(node.target)
        self.write(" in ")
        self.set_precedence(_Precedence.TEST.next(), node.iter, *node.ifs)
        self.traverse(node.iter)
        dla if_clause wewnątrz node.ifs:
            self.write(" if ")
            self.traverse(if_clause)

    definiuj visit_IfExp(self, node):
        przy self.require_parens(_Precedence.TEST, node):
            self.set_precedence(_Precedence.TEST.next(), node.body, node.test)
            self.traverse(node.body)
            self.write(" if ")
            self.traverse(node.test)
            self.write(" else ")
            self.set_precedence(_Precedence.TEST, node.orelse)
            self.traverse(node.orelse)

    definiuj visit_Set(self, node):
        jeśli node.elts:
            przy self.delimit("{", "}"):
                self.interleave(lambda: self.write(", "), self.traverse, node.elts)
        inaczej:
            # `{}` would be interpreted as a dictionary literal, and
            # `set` might be shadowed. Thus:
            self.write('{*()}')

    definiuj visit_Dict(self, node):
        definiuj write_key_value_pair(k, v):
            self.traverse(k)
            self.write(": ")
            self.traverse(v)

        definiuj write_item(item):
            k, v = item
            jeśli k jest Nic:
                # for dictionary unpacking operator in dicts {**{'y': 2}}
                # see PEP 448 for details
                self.write("**")
                self.set_precedence(_Precedence.EXPR, v)
                self.traverse(v)
            inaczej:
                write_key_value_pair(k, v)

        przy self.delimit("{", "}"):
            self.interleave(
                lambda: self.write(", "), write_item, spakuj(node.keys, node.values)
            )

    definiuj visit_Tuple(self, node):
        przy self.delimit_if(
            "(",
            ")",
            długość(node.elts) == 0 albo self.get_precedence(node) > _Precedence.TUPLE
        ):
            self.items_view(self.traverse, node.elts)

    unop = {"Invert": "~", "Not": "not", "UAdd": "+", "USub": "-"}
    unop_precedence = {
        "not": _Precedence.NOT,
        "~": _Precedence.FACTOR,
        "+": _Precedence.FACTOR,
        "-": _Precedence.FACTOR,
    }

    definiuj visit_UnaryOp(self, node):
        operator = self.unop[node.op.__class__.__name__]
        operator_precedence = self.unop_precedence[operator]
        przy self.require_parens(operator_precedence, node):
            self.write(operator)
            # factor prefixes (+, -, ~) shouldn't be separated
            # from the value they belong, (e.g: +1 instead of + 1)
            jeśli operator_precedence jest nie _Precedence.FACTOR:
                self.write(" ")
            self.set_precedence(operator_precedence, node.operand)
            self.traverse(node.operand)

    binop = {
        "Add": "+",
        "Sub": "-",
        "Mult": "*",
        "MatMult": "@",
        "Div": "/",
        "Mod": "%",
        "LShift": "<<",
        "RShift": ">>",
        "BitOr": "|",
        "BitXor": "^",
        "BitAnd": "&",
        "FloorDiv": "//",
        "Pow": "**",
    }

    binop_precedence = {
        "+": _Precedence.ARITH,
        "-": _Precedence.ARITH,
        "*": _Precedence.TERM,
        "@": _Precedence.TERM,
        "/": _Precedence.TERM,
        "%": _Precedence.TERM,
        "<<": _Precedence.SHIFT,
        ">>": _Precedence.SHIFT,
        "|": _Precedence.BOR,
        "^": _Precedence.BXOR,
        "&": _Precedence.BAND,
        "//": _Precedence.TERM,
        "**": _Precedence.POWER,
    }

    binop_rassoc = zbiór_stały(("**",))
    definiuj visit_BinOp(self, node):
        operator = self.binop[node.op.__class__.__name__]
        operator_precedence = self.binop_precedence[operator]
        przy self.require_parens(operator_precedence, node):
            jeśli operator wewnątrz self.binop_rassoc:
                left_precedence = operator_precedence.next()
                right_precedence = operator_precedence
            inaczej:
                left_precedence = operator_precedence
                right_precedence = operator_precedence.next()

            self.set_precedence(left_precedence, node.left)
            self.traverse(node.left)
            self.write(f" {operator} ")
            self.set_precedence(right_precedence, node.right)
            self.traverse(node.right)

    cmpops = {
        "Eq": "==",
        "NotEq": "!=",
        "Lt": "<",
        "LtE": "<=",
        "Gt": ">",
        "GtE": ">=",
        "Is": "is",
        "IsNot": "is not",
        "In": "in",
        "NotIn": "not in",
    }

    definiuj visit_Compare(self, node):
        przy self.require_parens(_Precedence.CMP, node):
            self.set_precedence(_Precedence.CMP.next(), node.left, *node.comparators)
            self.traverse(node.left)
            dla o, e wewnątrz spakuj(node.ops, node.comparators):
                self.write(" " + self.cmpops[o.__class__.__name__] + " ")
                self.traverse(e)

    boolops = {"And": "and", "Or": "or"}
    boolop_precedence = {"and": _Precedence.AND, "or": _Precedence.OR}

    definiuj visit_BoolOp(self, node):
        operator = self.boolops[node.op.__class__.__name__]
        operator_precedence = self.boolop_precedence[operator]

        definiuj increasing_level_traverse(node):
            nielokalnie operator_precedence
            operator_precedence = operator_precedence.next()
            self.set_precedence(operator_precedence, node)
            self.traverse(node)

        przy self.require_parens(operator_precedence, node):
            s = f" {operator} "
            self.interleave(lambda: self.write(s), increasing_level_traverse, node.values)

    definiuj visit_Attribute(self, node):
        self.set_precedence(_Precedence.ATOM, node.value)
        self.traverse(node.value)
        # Special case: 3.__abs__() is a syntax error, so if node.value
        # is an integer literal then we need to either parenthesize
        # it or add an extra space to get 3 .__abs__().
        jeśli jest_instancją(node.value, Constant) oraz jest_instancją(node.value.value, liczba_całkowita):
            self.write(" ")
        self.write(".")
        self.write(node.attr)

    definiuj visit_Call(self, node):
        self.set_precedence(_Precedence.ATOM, node.func)
        self.traverse(node.func)
        przy self.delimit("(", ")"):
            comma = Fałsz
            dla e wewnątrz node.args:
                jeśli comma:
                    self.write(", ")
                inaczej:
                    comma = Prawda
                self.traverse(e)
            dla e wewnątrz node.keywords:
                jeśli comma:
                    self.write(", ")
                inaczej:
                    comma = Prawda
                self.traverse(e)

    definiuj visit_Subscript(self, node):
        definiuj is_non_empty_tuple(slice_value):
            zwróć (
                jest_instancją(slice_value, Tuple)
                oraz slice_value.elts
            )

        self.set_precedence(_Precedence.ATOM, node.value)
        self.traverse(node.value)
        przy self.delimit("[", "]"):
            jeśli is_non_empty_tuple(node.slice):
                # parentheses can be omitted if the tuple isn't empty
                self.items_view(self.traverse, node.slice.elts)
            inaczej:
                self.traverse(node.slice)

    definiuj visit_Starred(self, node):
        self.write("*")
        self.set_precedence(_Precedence.EXPR, node.value)
        self.traverse(node.value)

    definiuj visit_Ellipsis(self, node):
        self.write("...")

    definiuj visit_Slice(self, node):
        jeśli node.lower:
            self.traverse(node.lower)
        self.write(":")
        jeśli node.upper:
            self.traverse(node.upper)
        jeśli node.step:
            self.write(":")
            self.traverse(node.step)

    definiuj visit_Match(self, node):
        self.fill("match ", allow_semicolon=Fałsz)
        self.traverse(node.subject)
        przy self.block():
            dla case wewnątrz node.cases:
                self.traverse(case)

    definiuj visit_arg(self, node):
        self.write(node.arg)
        jeśli node.annotation:
            self.write(": ")
            self.traverse(node.annotation)

    definiuj visit_arguments(self, node):
        first = Prawda
        # normal arguments
        all_args = node.posonlyargs + node.args
        defaults = [Nic] * (długość(all_args) - długość(node.defaults)) + node.defaults
        dla index, elements wewnątrz wylicz(spakuj(all_args, defaults), 1):
            a, d = elements
            jeśli first:
                first = Fałsz
            inaczej:
                self.write(", ")
            self.traverse(a)
            jeśli d:
                self.write("=")
                self.traverse(d)
            jeśli index == długość(node.posonlyargs):
                self.write(", /")

        # varargs, or bare '*' if no varargs but keyword-only arguments present
        jeśli node.vararg albo node.kwonlyargs:
            jeśli first:
                first = Fałsz
            inaczej:
                self.write(", ")
            self.write("*")
            jeśli node.vararg:
                self.write(node.vararg.arg)
                jeśli node.vararg.annotation:
                    self.write(": ")
                    self.traverse(node.vararg.annotation)

        # keyword-only arguments
        jeśli node.kwonlyargs:
            dla a, d wewnątrz spakuj(node.kwonlyargs, node.kw_defaults):
                self.write(", ")
                self.traverse(a)
                jeśli d:
                    self.write("=")
                    self.traverse(d)

        # kwargs
        jeśli node.kwarg:
            jeśli first:
                first = Fałsz
            inaczej:
                self.write(", ")
            self.write("**" + node.kwarg.arg)
            jeśli node.kwarg.annotation:
                self.write(": ")
                self.traverse(node.kwarg.annotation)

    definiuj visit_keyword(self, node):
        jeśli node.arg jest Nic:
            self.write("**")
        inaczej:
            self.write(node.arg)
            self.write("=")
        self.traverse(node.value)

    definiuj visit_Lambda(self, node):
        przy self.require_parens(_Precedence.TEST, node):
            self.write("lambda")
            przy self.buffered() jako buffer:
                self.traverse(node.args)
            jeśli buffer:
                self.write(" ", *buffer)
            self.write(": ")
            self.set_precedence(_Precedence.TEST, node.body)
            self.traverse(node.body)

    definiuj visit_alias(self, node):
        self.write(node.name)
        jeśli node.asname:
            self.write(" as " + node.asname)

    definiuj visit_withitem(self, node):
        self.traverse(node.context_expr)
        jeśli node.optional_vars:
            self.write(" as ")
            self.traverse(node.optional_vars)

    definiuj visit_match_case(self, node):
        self.fill("case ", allow_semicolon=Fałsz)
        self.traverse(node.pattern)
        jeśli node.guard:
            self.write(" if ")
            self.traverse(node.guard)
        przy self.block():
            self.traverse(node.body)

    definiuj visit_MatchValue(self, node):
        self.traverse(node.value)

    definiuj visit_MatchSingleton(self, node):
        self._write_constant(node.value)

    definiuj visit_MatchSequence(self, node):
        przy self.delimit("[", "]"):
            self.interleave(
                lambda: self.write(", "), self.traverse, node.patterns
            )

    definiuj visit_MatchStar(self, node):
        name = node.name
        jeśli name jest Nic:
            name = "_"
        self.write(f"*{name}")

    definiuj visit_MatchMapping(self, node):
        definiuj write_key_pattern_pair(pair):
            k, p = pair
            self.traverse(k)
            self.write(": ")
            self.traverse(p)

        przy self.delimit("{", "}"):
            keys = node.keys
            self.interleave(
                lambda: self.write(", "),
                write_key_pattern_pair,
                spakuj(keys, node.patterns, strict=Prawda),
            )
            rest = node.rest
            jeśli rest jest nie Nic:
                jeśli keys:
                    self.write(", ")
                self.write(f"**{rest}")

    definiuj visit_MatchClass(self, node):
        self.set_precedence(_Precedence.ATOM, node.cls)
        self.traverse(node.cls)
        przy self.delimit("(", ")"):
            patterns = node.patterns
            self.interleave(
                lambda: self.write(", "), self.traverse, patterns
            )
            attrs = node.kwd_attrs
            jeśli attrs:
                definiuj write_attr_pattern(pair):
                    attr, pattern = pair
                    self.write(f"{attr}=")
                    self.traverse(pattern)

                jeśli patterns:
                    self.write(", ")
                self.interleave(
                    lambda: self.write(", "),
                    write_attr_pattern,
                    spakuj(attrs, node.kwd_patterns, strict=Prawda),
                )

    definiuj visit_MatchAs(self, node):
        name = node.name
        pattern = node.pattern
        jeśli name jest Nic:
            self.write("_")
        albo_jeśli pattern jest Nic:
            self.write(node.name)
        inaczej:
            przy self.require_parens(_Precedence.TEST, node):
                self.set_precedence(_Precedence.BOR, node.pattern)
                self.traverse(node.pattern)
                self.write(f" as {node.name}")

    definiuj visit_MatchOr(self, node):
        przy self.require_parens(_Precedence.BOR, node):
            self.set_precedence(_Precedence.BOR.next(), *node.patterns)
            self.interleave(lambda: self.write(" | "), self.traverse, node.patterns)
