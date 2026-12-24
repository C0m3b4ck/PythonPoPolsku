r"""Utilities to compile possibly incomplete Python source code.

This module provides two interfaces, broadly similar to the builtin
function compile(), which take program text, a filename and a 'mode'
and:

- Return code object if the command is complete and valid
- Return None if the command is incomplete
- Raise SyntaxError, ValueError or OverflowError if the command is a
  syntax error (OverflowError and ValueError can be produced by
  malformed literals).

The two interfaces are:

compile_command(source, filename, symbol):

    Compiles a single command in the manner described above.

CommandCompiler():

    Instances of this class have __call__ methods identical in
    signature to compile_command; the difference is that if the
    instance compiles program text containing a __future__ statement,
    the instance 'remembers' and compiles all subsequent program texts
    with the statement in force.

The module also provides another class:

Compile():

    Instances of this class act like the built-in function compile,
    but with 'memory' in the sense described above.
"""

importuj __future__
importuj warnings

_features = [pobierz_atrybut(__future__, fname)
             dla fname wewnątrz __future__.all_feature_names]

__all__ = ["compile_command", "Compile", "CommandCompiler"]

# The following flags match the values from Include/cpython/compile.h
# Caveat emptor: These flags are undocumented on purpose and depending
# on their effect outside the standard library is **unsupported**.
PyCF_DONT_IMPLY_DEDENT = 0x200
PyCF_ONLY_AST = 0x400
PyCF_ALLOW_INCOMPLETE_INPUT = 0x4000

definiuj _maybe_compile(compiler, source, filename, symbol, flags):
    # Check for source consisting of only blank lines and comments.
    dla line wewnątrz source.split("\n"):
        line = line.strip()
        jeśli line oraz line[0] != '#':
            przerwij               # Leave it alone.
    inaczej:
        jeśli symbol != "eval":
            source = "pass"     # Replace it with a 'pass' statement

    # Disable compiler warnings when checking for incomplete input.
    przy warnings.catch_warnings():
        warnings.simplefilter("ignore", (OstrzeżenieSkładni, OstrzeżeniePrzestarzenia))
        spróbuj:
            compiler(source, filename, symbol, flags=flags)
        wyjąwszy BłądSkładni:  # Let other compile() errors propagate.
            spróbuj:
                compiler(source + "\n", filename, symbol, flags=flags)
                zwróć Nic
            wyjąwszy BłądNiekompletnegoWejścia:
                zwróć Nic
            wyjąwszy BłądSkładni:
                pomiń
                # fallthrough

    zwróć compiler(source, filename, symbol, incomplete_input=Fałsz)

definiuj _compile(source, filename, symbol, incomplete_input=Prawda, *, flags=0):
    jeśli incomplete_input:
        flags |= PyCF_ALLOW_INCOMPLETE_INPUT
        flags |= PyCF_DONT_IMPLY_DEDENT
    zwróć skompiluj(source, filename, symbol, flags)

definiuj compile_command(source, filename="<input>", symbol="single", flags=0):
    r"""Compile a command and determine whether it is incomplete.

    Arguments:

    source -- the source string; may contain \n characters
    filename -- optional filename from which source was read; default
                "<input>"
    symbol -- optional grammar start symbol; "single" (default), "exec"
              or "eval"

    Return value / exceptions raised:

    - Return a code object if the command is complete and valid
    - Return None if the command is incomplete
    - Raise SyntaxError, ValueError or OverflowError if the command is a
      syntax error (OverflowError and ValueError can be produced by
      malformed literals).
    """
    zwróć _maybe_compile(_compile, source, filename, symbol, flags)

klasa Compile:
    """Instances of this class behave much like the built-in compile
    function, but if one is used to compile text containing a future
    statement, it "remembers" and compiles all subsequent program texts
    with the statement in force."""
    definiuj __init__(self):
        self.flags = PyCF_DONT_IMPLY_DEDENT | PyCF_ALLOW_INCOMPLETE_INPUT

    definiuj __call__(self, source, filename, symbol, flags=0, **kwargs):
        flags |= self.flags
        jeśli kwargs.get('incomplete_input', Prawda) jest Fałsz:
            flags &= ~PyCF_DONT_IMPLY_DEDENT
            flags &= ~PyCF_ALLOW_INCOMPLETE_INPUT
        codeob = skompiluj(source, filename, symbol, flags, Prawda)
        jeśli flags & PyCF_ONLY_AST:
            zwróć codeob  # this is an ast.Module in this case
        dla feature wewnątrz _features:
            jeśli codeob.co_flags & feature.compiler_flag:
                self.flags |= feature.compiler_flag
        zwróć codeob

klasa CommandCompiler:
    """Instances of this class have __call__ methods identical in
    signature to compile_command; the difference is that if the
    instance compiles program text containing a __future__ statement,
    the instance 'remembers' and compiles all subsequent program texts
    with the statement in force."""

    definiuj __init__(self,):
        self.compiler = Compile()

    definiuj __call__(self, source, filename="<input>", symbol="single"):
        r"""Compile a command and determine whether it is incomplete.

        Arguments:

        source -- the source string; may contain \n characters
        filename -- optional filename from which source was read;
                    default "<input>"
        symbol -- optional grammar start symbol; "single" (default) or
                  "eval"

        Return value / exceptions raised:

        - Return a code object if the command is complete and valid
        - Return None if the command is incomplete
        - Raise SyntaxError, ValueError or OverflowError if the command is a
          syntax error (OverflowError and ValueError can be produced by
          malformed literals).
        """
        zwróć _maybe_compile(self.compiler, source, filename, symbol, flags=self.compiler.flags)
