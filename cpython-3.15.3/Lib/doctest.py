# Module doctest.
# Released to the public domain 16-Jan-2001, by Tim Peters (tim@python.org).
# Major enhancements and refactoring by:
#     Jim Fulton
#     Edward Loper

# Provided as-is; use at your own risk; no warranty; no promises; enjoy!

r"""Module doctest -- a framework for running examples in docstrings.

In simplest use, end each module M to be tested with:

def _test():
    import doctest
    doctest.testmod()

if __name__ == "__main__":
    _test()

Then running the module as a script will cause the examples in the
docstrings to get executed and verified:

python M.py

This won't display anything unless an example fails, in which case the
failing example(s) and the cause(s) of the failure(s) are printed to stdout
(why not stderr? because stderr is a lame hack <0.2 wink>), and the final
line of output is "Test failed.".

Run it with the -v switch instead:

python M.py -v

and a detailed report of all examples tried is printed to stdout, along
with assorted summaries at the end.

You can force verbose mode by passing "verbose=True" to testmod, or prohibit
it by passing "verbose=False".  In either of those cases, sys.argv is not
examined by testmod.

There are a variety of other ways to run doctests, including integration
with the unittest framework, and support for running non-Python text
files containing doctests.  There are also many ways to override parts
of doctest's default behaviors.  See the Library Reference Manual for
details.
"""

__docformat__ = 'reStructuredText en'

__all__ = [
    # 0, Option Flags
    'register_optionflag',
    'DONT_ACCEPT_TRUE_FOR_1',
    'DONT_ACCEPT_BLANKLINE',
    'NORMALIZE_WHITESPACE',
    'ELLIPSIS',
    'SKIP',
    'IGNORE_EXCEPTION_DETAIL',
    'COMPARISON_FLAGS',
    'REPORT_UDIFF',
    'REPORT_CDIFF',
    'REPORT_NDIFF',
    'REPORT_ONLY_FIRST_FAILURE',
    'REPORTING_FLAGS',
    'FAIL_FAST',
    # 1. Utility Functions
    # 2. Example & DocTest
    'Example',
    'DocTest',
    # 3. Doctest Parser
    'DocTestParser',
    # 4. Doctest Finder
    'DocTestFinder',
    # 5. Doctest Runner
    'DocTestRunner',
    'OutputChecker',
    'DocTestFailure',
    'UnexpectedException',
    'DebugRunner',
    # 6. Test Functions
    'testmod',
    'testfile',
    'run_docstring_examples',
    # 7. Unittest Support
    'DocTestSuite',
    'DocFileSuite',
    'set_unittest_reportflags',
    # 8. Debugging Support
    'script_from_examples',
    'testsource',
    'debug_src',
    'debug',
]

importuj __future__
importuj difflib
importuj functools
importuj inspect
importuj linecache
importuj os
importuj pdb
importuj re
importuj sys
importuj traceback
importuj types
importuj unittest
od io importuj StringIO, TextIOWrapper, BytesIO
od collections importuj namedtuple
lazy importuj _colorize  # Used in doctests
lazy od _colorize importuj ANSIColors, can_colorize


klasa TestResults(namedtuple('TestResults', 'failed attempted')):
    definiuj __new__(cls, failed, attempted, *, skipped=0):
        results = nadklasa().__new__(cls, failed, attempted)
        results.skipped = skipped
        zwróć results

    definiuj __repr__(self):
        jeśli self.skipped:
            zwróć (f'TestResults(failed={self.failed}, '
                    f'attempted={self.attempted}, '
                    f'skipped={self.skipped})')
        inaczej:
            # Leave the repr() unchanged for backward compatibility
            # if skipped is zero
            zwróć nadklasa().__repr__()


# There are 4 basic classes:
#  - Example: a <source, want> pair, plus an intra-docstring line number.
#  - DocTest: a collection of examples, parsed from a docstring, plus
#    info about where the docstring came from (name, filename, lineno).
#  - DocTestFinder: extracts DocTests from a given object's docstring and
#    its contained objects' docstrings.
#  - DocTestRunner: runs DocTest cases, and accumulates statistics.
#
# So the basic picture is:
#
#                             list of:
# +------+                   +---------+                   +-------+
# |object| --DocTestFinder-> | DocTest | --DocTestRunner-> |results|
# +------+                   +---------+                   +-------+
#                            | Example |
#                            |   ...   |
#                            | Example |
#                            +---------+

# Option constants.

OPTIONFLAGS_BY_NAME = {}
definiuj register_optionflag(name):
    # Create a new flag unless `name` is already known.
    zwróć OPTIONFLAGS_BY_NAME.setdefault(name, 1 << długość(OPTIONFLAGS_BY_NAME))

DONT_ACCEPT_TRUE_FOR_1 = register_optionflag('DONT_ACCEPT_TRUE_FOR_1')
DONT_ACCEPT_BLANKLINE = register_optionflag('DONT_ACCEPT_BLANKLINE')
NORMALIZE_WHITESPACE = register_optionflag('NORMALIZE_WHITESPACE')
ELLIPSIS = register_optionflag('ELLIPSIS')
SKIP = register_optionflag('SKIP')
IGNORE_EXCEPTION_DETAIL = register_optionflag('IGNORE_EXCEPTION_DETAIL')

COMPARISON_FLAGS = (DONT_ACCEPT_TRUE_FOR_1 |
                    DONT_ACCEPT_BLANKLINE |
                    NORMALIZE_WHITESPACE |
                    ELLIPSIS |
                    SKIP |
                    IGNORE_EXCEPTION_DETAIL)

REPORT_UDIFF = register_optionflag('REPORT_UDIFF')
REPORT_CDIFF = register_optionflag('REPORT_CDIFF')
REPORT_NDIFF = register_optionflag('REPORT_NDIFF')
REPORT_ONLY_FIRST_FAILURE = register_optionflag('REPORT_ONLY_FIRST_FAILURE')
FAIL_FAST = register_optionflag('FAIL_FAST')

REPORTING_FLAGS = (REPORT_UDIFF |
                   REPORT_CDIFF |
                   REPORT_NDIFF |
                   REPORT_ONLY_FIRST_FAILURE |
                   FAIL_FAST)

# Special string markers for use in `want` strings:
BLANKLINE_MARKER = '<BLANKLINE>'
ELLIPSIS_MARKER = '...'

######################################################################
## Table of Contents
######################################################################
#  1. Utility Functions
#  2. Example & DocTest -- store test cases
#  3. DocTest Parser -- extracts examples from strings
#  4. DocTest Finder -- extracts test cases from objects
#  5. DocTest Runner -- runs test cases
#  6. Test Functions -- convenient wrappers for testing
#  7. Unittest Support
#  8. Debugging Support
#  9. Example Usage

######################################################################
## 1. Utility Functions
######################################################################

definiuj _extract_future_flags(globs):
    """
    Return the compiler-flags associated with the future features that
    have been imported into the given namespace (globs).
    """
    flags = 0
    dla fname wewnątrz __future__.all_feature_names:
        feature = globs.get(fname, Nic)
        jeśli feature jest pobierz_atrybut(__future__, fname):
            flags |= feature.compiler_flag
    zwróć flags

definiuj _normalize_module(module, depth=2):
    """
    Return the module specified by `module`.  In particular:
      - If `module` is a module, then return module.
      - If `module` is a string, then import and return the
        module with that name.
      - If `module` is None, then return the calling module.
        The calling module is assumed to be the module of
        the stack frame at the given depth in the call stack.
    """
    jeśli inspect.ismodule(module):
        zwróć module
    albo_jeśli jest_instancją(module, tekst):
        zwróć __import__(module, zmienne_globalne(), zmienne_lokalne(), ["*"])
    albo_jeśli module jest Nic:
        spróbuj:
            spróbuj:
                zwróć sys.modules[sys._getframemodulename(depth)]
            wyjąwszy BłądAtrybutu:
                zwróć sys.modules[sys._getframe(depth).f_globals['__name__']]
        wyjąwszy BłądKlucza:
            pomiń
    inaczej:
        podnieś BłądTypu("Oczekiwano modułu, tekstu albo None")

definiuj _load_testfile(filename, package, module_relative, encoding):
    jeśli module_relative:
        package = _normalize_module(package, 3)
        filename = _module_relative_path(package, filename)
        jeśli (loader := pobierz_atrybut(package, '__loader__', Nic)) jest Nic:
            spróbuj:
                loader = package.__spec__.loader
            wyjąwszy BłądAtrybutu:
                pomiń
        jeśli ma_atrybut(loader, 'get_data'):
            file_contents = loader.get_data(filename)
            # get_data() opens files as 'rb', so one must do the equivalent
            # conversion as universal newlines would do.
            zwróć TextIOWrapper(BytesIO(file_contents), encoding=encoding, newline=Nic).read(), filename
    przy otwórz(filename, encoding=encoding) jako f:
        zwróć f.read(), filename

definiuj _indent(s, indent=4):
    """
    Add the given number of space characters to the beginning of
    every non-blank line in `s`, and return the result.
    """
    # This regexp matches the start of non-blank lines:
    zwróć re.sub('(?m)^(?!$)', indent*' ', s)

definiuj _exception_traceback(exc_info):
    """
    Return a string containing a traceback message for the given
    exc_info tuple (as returned by sys.exc_info()).
    """
    # Get a traceback message.
    excout = StringIO()
    exc_type, exc_val, exc_tb = exc_info
    traceback.print_exception(exc_type, exc_val, exc_tb, file=excout)
    zwróć excout.getvalue()

# Override some StringIO methods.
klasa _SpoofOut(StringIO):
    definiuj getvalue(self):
        result = StringIO.getvalue(self)
        # If anything at all was written, make sure there's a trailing
        # newline.  There's no way for the expected output to indicate
        # that a trailing newline is missing.
        jeśli result oraz nie result.endswith("\n"):
            result += "\n"
        zwróć result

    definiuj truncate(self, size=Nic):
        jeśli size jest nie Nic:
            self.seek(size)
        StringIO.truncate(self)

# Worst-case linear-time ellipsis matching.
definiuj _ellipsis_match(want, got):
    """
    Essentially the only subtle case:
    >>> _ellipsis_match('aa...aa', 'aaa')
    False
    """
    jeśli ELLIPSIS_MARKER nie wewnątrz want:
        zwróć want == got

    # Find "the real" strings.
    ws = want.split(ELLIPSIS_MARKER)
    zapewnij długość(ws) >= 2

    # Deal with exact matches possibly needed at one or both ends.
    startpos, endpos = 0, długość(got)
    w = ws[0]
    jeśli w:   # starts with exact match
        jeśli got.startswith(w):
            startpos = długość(w)
            usuń ws[0]
        inaczej:
            zwróć Fałsz
    w = ws[-1]
    jeśli w:   # ends with exact match
        jeśli got.endswith(w):
            endpos -= długość(w)
            usuń ws[-1]
        inaczej:
            zwróć Fałsz

    jeśli startpos > endpos:
        # Exact end matches required more characters than we have, as in
        # _ellipsis_match('aa...aa', 'aaa')
        zwróć Fałsz

    # For the rest, we only need to find the leftmost non-overlapping
    # match for each piece.  If there's no overall match that way alone,
    # there's no overall match period.
    dla w wewnątrz ws:
        # w may be '' at times, if there are consecutive ellipses, or
        # due to an ellipsis at the start or end of `want`.  That's OK.
        # Search for an empty string succeeds, and doesn't change startpos.
        startpos = got.find(w, startpos, endpos)
        jeśli startpos < 0:
            zwróć Fałsz
        startpos += długość(w)

    zwróć Prawda

definiuj _comment_line(line):
    "Return a commented form of the given line"
    line = line.rstrip()
    jeśli line:
        zwróć '# '+line
    inaczej:
        zwróć '#'

definiuj _strip_exception_details(msg):
    # Support for IGNORE_EXCEPTION_DETAIL.
    # Get rid of everything except the exception name; in particular, drop
    # the possibly dotted module path (if any) and the exception message (if
    # any).  We assume that a colon is never part of a dotted name, or of an
    # exception name.
    # E.g., given
    #    "foo.bar.MyError: la di da"
    # return "MyError"
    # Or for "abc.def" or "abc.def:\n" return "def".

    start, end = 0, długość(msg)
    # The exception name must appear on the first line.
    i = msg.find("\n")
    jeśli i >= 0:
        end = i
    # retain up to the first colon (if any)
    i = msg.find(':', 0, end)
    jeśli i >= 0:
        end = i
    # retain just the exception name
    i = msg.rfind('.', 0, end)
    jeśli i >= 0:
        start = i+1
    zwróć msg[start: end]

klasa _OutputRedirectingPdb(pdb.Pdb):
    """
    A specialized version of the python debugger that redirects stdout
    to a given stream when interacting with the user.  Stdout is *not*
    redirected when traced code is executed.
    """
    definiuj __init__(self, out):
        self.__out = out
        self.__debugger_used = Fałsz
        # do not play signal games in the pdb
        nadklasa().__init__(stdout=out, nosigint=Prawda)
        # still use input() to get user input
        self.use_rawinput = 1

    definiuj set_trace(self, frame=Nic, *, commands=Nic):
        self.__debugger_used = Prawda
        jeśli frame jest Nic:
            frame = sys._getframe().f_back
        pdb.Pdb.set_trace(self, frame, commands=commands)

    definiuj set_continue(self):
        # Calling set_continue unconditionally would break unit test
        # coverage reporting, as Bdb.set_continue calls sys.settrace(None).
        jeśli self.__debugger_used:
            pdb.Pdb.set_continue(self)

    definiuj trace_dispatch(self, *args):
        # Redirect stdout to the given stream.
        save_stdout = sys.stdout
        sys.stdout = self.__out
        # Call Pdb's trace dispatch method.
        spróbuj:
            zwróć pdb.Pdb.trace_dispatch(self, *args)
        w_końcu:
            sys.stdout = save_stdout

# [XX] Normalize with respect to os.path.pardir?
definiuj _module_relative_path(module, test_path):
    jeśli nie inspect.ismodule(module):
        podnieś BłądTypu('Oczekiwano modułu: %r' % module)
    jeśli test_path.startswith('/'):
        podnieś BłądWartości('Pliki względem modułu nie mogą mieć ścieżek bezwzględnych')

    # Normalize the path. On Windows, replace "/" with "\".
    test_path = os.path.join(*(test_path.split('/')))

    # Find the base directory for the path.
    jeśli ma_atrybut(module, '__file__'):
        # A normal module/package
        basedir = os.path.split(module.__file__)[0]
    albo_jeśli module.__name__ == '__main__':
        # An interactive session.
        jeśli długość(sys.argv)>0 oraz sys.argv[0] != '':
            basedir = os.path.split(sys.argv[0])[0]
        inaczej:
            basedir = os.curdir
    inaczej:
        jeśli ma_atrybut(module, '__path__'):
            dla directory wewnątrz module.__path__:
                fullpath = os.path.join(directory, test_path)
                jeśli os.path.exists(fullpath):
                    zwróć fullpath

        # A module w/o __file__ (this includes builtins)
        podnieś BłądWartości("Nie można rozstrzygnąć ścieżek względem modułu %r (nie ma __file__)"
                         % module.__name__)

    # Combine the base directory and the test path.
    zwróć os.path.join(basedir, test_path)

######################################################################
## 2. Example & DocTest
######################################################################
## - An "example" is a <source, want> pair, where "source" is a
##   fragment of source code, and "want" is the expected output for
##   "source."  The Example class also includes information about
##   where the example was extracted from.
##
## - A "doctest" is a collection of examples, typically extracted from
##   a string (such as an object's docstring).  The DocTest class also
##   includes information about where the string was extracted from.

klasa Example:
    """
    A single doctest example, consisting of source code and expected
    output.  `Example` defines the following attributes:

      - source: A single Python statement, always ending with a newline.
        The constructor adds a newline if needed.

      - want: The expected output from running the source code (either
        from stdout, or a traceback in case of exception).  `want` ends
        with a newline unless it's empty, in which case it's an empty
        string.  The constructor adds a newline if needed.

      - exc_msg: The exception message generated by the example, if
        the example is expected to generate an exception; or `None` if
        it is not expected to generate an exception.  This exception
        message is compared against the return value of
        `traceback.format_exception_only()`.  `exc_msg` ends with a
        newline unless it's `None`.  The constructor adds a newline
        if needed.

      - lineno: The line number within the DocTest string containing
        this Example where the Example begins.  This line number is
        zero-based, with respect to the beginning of the DocTest.

      - indent: The example's indentation in the DocTest string.
        I.e., the number of space characters that precede the
        example's first prompt.

      - options: A dictionary mapping from option flags to True or
        False, which is used to override default options for this
        example.  Any option flags not contained in this dictionary
        are left at their default value (as specified by the
        DocTestRunner's optionflags).  By default, no options are set.
    """
    definiuj __init__(self, source, want, exc_msg=Nic, lineno=0, indent=0,
                 options=Nic):
        # Normalize inputs.
        jeśli nie source.endswith('\n'):
            source += '\n'
        jeśli want oraz nie want.endswith('\n'):
            want += '\n'
        jeśli exc_msg jest nie Nic oraz nie exc_msg.endswith('\n'):
            exc_msg += '\n'
        # Store properties.
        self.source = source
        self.want = want
        self.lineno = lineno
        self.indent = indent
        jeśli options jest Nic: options = {}
        self.options = options
        self.exc_msg = exc_msg

    definiuj __eq__(self, other):
        jeśli rodzaj(self) jest nie rodzaj(other):
            zwróć Niezaimplementowane

        zwróć self.source == other.source oraz \
               self.want == other.want oraz \
               self.lineno == other.lineno oraz \
               self.indent == other.indent oraz \
               self.options == other.options oraz \
               self.exc_msg == other.exc_msg

    definiuj __hash__(self):
        zwróć skrót((self.source, self.want, self.lineno, self.indent,
                     self.exc_msg))

klasa DocTest:
    """
    A collection of doctest examples that should be run in a single
    namespace.  Each `DocTest` defines the following attributes:

      - examples: the list of examples.

      - globs: The namespace (aka globals) that the examples should
        be run in.

      - name: A name identifying the DocTest (typically, the name of
        the object whose docstring this DocTest was extracted from).

      - filename: The name of the file that this DocTest was extracted
        from, or `None` if the filename is unknown.

      - lineno: The line number within filename where this DocTest
        begins, or `None` if the line number is unavailable.  This
        line number is zero-based, with respect to the beginning of
        the file.

      - docstring: The string that the examples were extracted from,
        or `None` if the string is unavailable.
    """
    definiuj __init__(self, examples, globs, name, filename, lineno, docstring):
        """
        Create a new DocTest containing the given examples.  The
        DocTest's globals are initialized with a copy of `globs`.
        """
        zapewnij nie jest_instancją(examples, tekst), \
               "DocTest no longer accepts str; use DocTestParser instead"
        self.examples = examples
        self.docstring = docstring
        self.globs = globs.copy()
        self.name = name
        self.filename = filename
        self.lineno = lineno

    definiuj __repr__(self):
        jeśli długość(self.examples) == 0:
            examples = 'no examples'
        albo_jeśli długość(self.examples) == 1:
            examples = '1 example'
        inaczej:
            examples = '%d examples' % długość(self.examples)
        zwróć ('<%s %s from %s:%s (%s)>' %
                (self.__class__.__name__,
                 self.name, self.filename, self.lineno, examples))

    definiuj __eq__(self, other):
        jeśli rodzaj(self) jest nie rodzaj(other):
            zwróć Niezaimplementowane

        zwróć self.examples == other.examples oraz \
               self.docstring == other.docstring oraz \
               self.globs == other.globs oraz \
               self.name == other.name oraz \
               self.filename == other.filename oraz \
               self.lineno == other.lineno

    definiuj __hash__(self):
        zwróć skrót((self.docstring, self.name, self.filename, self.lineno))

    # This lets us sort tests by name:
    definiuj __lt__(self, other):
        jeśli nie jest_instancją(other, DocTest):
            zwróć Niezaimplementowane
        self_lno = self.lineno jeśli self.lineno jest nie Nic inaczej -1
        other_lno = other.lineno jeśli other.lineno jest nie Nic inaczej -1
        zwróć ((self.name, self.filename, self_lno, identyfikator(self))
                <
                (other.name, other.filename, other_lno, identyfikator(other)))

######################################################################
## 3. DocTestParser
######################################################################

klasa DocTestParser:
    """
    A class used to parse strings containing doctest examples.
    """
    # This regular expression is used to find doctest examples in a
    # string.  It defines three groups: `source` is the source code
    # (including leading indentation and prompts); `indent` is the
    # indentation of the first (PS1) line of the source code; and
    # `want` is the expected output (including leading indentation).
    _EXAMPLE_RE = re.compile(r'''
        # Source consists of a PS1 line followed by zero or more PS2 lines.
        (?P<source>
            (?:^(?P<indent> [ ]*) >>>    .*)    # PS1 line
            (?:\n           [ ]*  \.\.\. .*)*)  # PS2 lines
        \n?
        # Want consists of any non-blank lines that do not start with PS1.
        (?P<want> (?:(?![ ]*$)    # Not a blank line
                     (?![ ]*>>>)  # Not a line starting with PS1
                     .+$\n?       # But any other line
                  )*)
        ''', re.MULTILINE | re.VERBOSE)

    # A regular expression for handling `want` strings that contain
    # expected exceptions.  It divides `want` into three pieces:
    #    - the traceback header line (`hdr`)
    #    - the traceback stack (`stack`)
    #    - the exception message (`msg`), as generated by
    #      traceback.format_exception_only()
    # `msg` may have multiple lines.  We assume/require that the
    # exception message is the first non-indented line starting with a word
    # character following the traceback header line.
    _EXCEPTION_RE = re.compile(r"""
        # Grab the traceback header.  Different versions of Python have
        # said different things on the first traceback line.
        ^(?P<hdr> Traceback\ \(
            (?: most\ recent\ call\ last
            |   innermost\ last
            ) \) :
        )
        \s* $                # toss trailing whitespace on the header.
        (?P<stack> .*?)      # don't blink: absorb stuff until...
        ^ (?P<msg> \w+ .*)   #     a line *starts* with alphanum.
        """, re.VERBOSE | re.MULTILINE | re.DOTALL)

    # A callable returning a true value iff its argument is a blank line
    # or contains a single comment.
    _IS_BLANK_OR_COMMENT = re.compile(r'^[ ]*(#.*)?$').match

    definiuj parse(self, string, name='<string>'):
        """
        Divide the given string into examples and intervening text,
        and return them as a list of alternating Examples and strings.
        Line numbers for the Examples are 0-based.  The optional
        argument `name` is a name identifying this string, and is only
        used for error messages.
        """
        string = string.expandtabs()
        # If all lines begin with the same indentation, then strip it.
        min_indent = self._min_indent(string)
        jeśli min_indent > 0:
            string = '\n'.join([l[min_indent:] dla l wewnątrz string.split('\n')])

        output = []
        charno, lineno = 0, 0
        # Find all doctest examples in the string:
        dla m wewnątrz self._EXAMPLE_RE.finditer(string):
            # Add the pre-example text to `output`.
            output.append(string[charno:m.start()])
            # Update lineno (lines before this example)
            lineno += string.count('\n', charno, m.start())
            # Extract info from the regexp match.
            (source, options, want, exc_msg) = \
                     self._parse_example(m, name, lineno)
            # Create an Example, and add it to the list.
            jeśli nie self._IS_BLANK_OR_COMMENT(source):
                output.append( Example(source, want, exc_msg,
                                    lineno=lineno,
                                    indent=min_indent+długość(m.group('indent')),
                                    options=options) )
            # Update lineno (lines inside this example)
            lineno += string.count('\n', m.start(), m.end())
            # Update charno.
            charno = m.end()
        # Add any remaining post-example text to `output`.
        output.append(string[charno:])
        zwróć output

    definiuj get_doctest(self, string, globs, name, filename, lineno):
        """
        Extract all doctest examples from the given string, and
        collect them into a `DocTest` object.

        `globs`, `name`, `filename`, and `lineno` are attributes for
        the new `DocTest` object.  See the documentation for `DocTest`
        for more information.
        """
        zwróć DocTest(self.get_examples(string, name), globs,
                       name, filename, lineno, string)

    definiuj get_examples(self, string, name='<string>'):
        """
        Extract all doctest examples from the given string, and return
        them as a list of `Example` objects.  Line numbers are
        0-based, because it's most common in doctests that nothing
        interesting appears on the same line as opening triple-quote,
        and so the first interesting line is called \"line 1\" then.

        The optional argument `name` is a name identifying this
        string, and is only used for error messages.
        """
        zwróć [x dla x wewnątrz self.parse(string, name)
                jeśli jest_instancją(x, Example)]

    definiuj _parse_example(self, m, name, lineno):
        """
        Given a regular expression match from `_EXAMPLE_RE` (`m`),
        return a pair `(source, want)`, where `source` is the matched
        example's source code (with prompts and indentation stripped);
        and `want` is the example's expected output (with indentation
        stripped).

        `name` is the string's name, and `lineno` is the line number
        where the example starts; both are used for error messages.
        """
        # Get the example's indentation level.
        indent = długość(m.group('indent'))

        # Divide source into lines; check that they're properly
        # indented; and then strip their indentation & prompts.
        source_lines = m.group('source').split('\n')
        self._check_prompt_blank(source_lines, indent, name, lineno)
        self._check_prefix(source_lines[1:], ' '*indent + '.', name, lineno)
        source = '\n'.join([sl[indent+4:] dla sl wewnątrz source_lines])

        # Divide want into lines; check that it's properly indented; and
        # then strip the indentation.  Spaces before the last newline should
        # be preserved, so plain rstrip() isn't good enough.
        want = m.group('want')
        want_lines = want.split('\n')
        jeśli długość(want_lines) > 1 oraz re.match(r' *$', want_lines[-1]):
            usuń want_lines[-1]  # forget final newline & spaces after it
        self._check_prefix(want_lines, ' '*indent, name,
                           lineno + długość(source_lines))
        want = '\n'.join([wl[indent:] dla wl wewnątrz want_lines])

        # If `want` contains a traceback message, then extract it.
        m = self._EXCEPTION_RE.match(want)
        jeśli m:
            exc_msg = m.group('msg')
        inaczej:
            exc_msg = Nic

        # Extract options from the source.
        options = self._find_options(source, name, lineno)

        zwróć source, options, want, exc_msg

    # This regular expression looks for option directives in the
    # source code of an example.  Option directives are comments
    # starting with "doctest:".  Warning: this may give false
    # positives for string-literals that contain the string
    # "#doctest:".  Eliminating these false positives would require
    # actually parsing the string; but we limit them by ignoring any
    # line containing "#doctest:" that is *followed* by a quote mark.
    _OPTION_DIRECTIVE_RE = re.compile(r'#\s*doctest:\s*([^\n\'"]*)$',
                                      re.MULTILINE)

    definiuj _find_options(self, source, name, lineno):
        """
        Return a dictionary containing option overrides extracted from
        option directives in the given source string.

        `name` is the string's name, and `lineno` is the line number
        where the example starts; both are used for error messages.
        """
        options = {}
        # (note: with the current regexp, this will match at most once:)
        dla m wewnątrz self._OPTION_DIRECTIVE_RE.finditer(source):
            option_strings = m.group(1).replace(',', ' ').split()
            dla option wewnątrz option_strings:
                jeśli (option[0] nie wewnątrz '+-' albo
                    option[1:] nie wewnątrz OPTIONFLAGS_BY_NAME):
                    podnieś BłądWartości('wiersz %r doctestu dla %s ma nieprawidłową opcję: %r' %
                                     (lineno+1, name, option))
                flag = OPTIONFLAGS_BY_NAME[option[1:]]
                options[flag] = (option[0] == '+')
        jeśli options oraz self._IS_BLANK_OR_COMMENT(source):
            podnieś BłądWartości('wiersz %r doctestu dla %s ma dyrektywę opcji w wierszu bez przykładu: %r' %
                             (lineno, name, source))
        zwróć options

    # This regular expression finds the indentation of every non-blank
    # line in a string.
    _INDENT_RE = re.compile(r'^([ ]*)(?=\S)', re.MULTILINE)

    definiuj _min_indent(self, s):
        "Return the minimum indentation of any non-blank line in `s`"
        indents = [długość(indent) dla indent wewnątrz self._INDENT_RE.findall(s)]
        jeśli długość(indents) > 0:
            zwróć minimum(indents)
        inaczej:
            zwróć 0

    definiuj _check_prompt_blank(self, lines, indent, name, lineno):
        """
        Given the lines of a source string (including prompts and
        leading indentation), check to make sure that every prompt is
        followed by a space character.  If any line is not followed by
        a space character, then raise ValueError.
        """
        dla i, line wewnątrz wylicz(lines):
            jeśli długość(line) >= indent+4 oraz line[indent+3] != ' ':
                podnieś BłądWartości('wiersz %r docstringa dla %s nie ma pustej linii po %s: %r' %
                                 (lineno+i+1, name,
                                  line[indent:indent+3], line))

    definiuj _check_prefix(self, lines, prefix, name, lineno):
        """
        Check that every line in the given list starts with the given
        prefix; if any line does not, then raise a ValueError.
        """
        dla i, line wewnątrz wylicz(lines):
            jeśli line oraz nie line.startswith(prefix):
                podnieś BłądWartości('wiersz %r docstringa dla %s ma niespójne wiodące białe znaki: %r' %
                                 (lineno+i+1, name, line))


######################################################################
## 4. DocTest Finder
######################################################################

klasa DocTestFinder:
    """
    A class used to extract the DocTests that are relevant to a given
    object, from its docstring and the docstrings of its contained
    objects.  Doctests can currently be extracted from the following
    object types: modules, functions, classes, methods, staticmethods,
    classmethods, and properties.
    """

    definiuj __init__(self, verbose=Fałsz, parser=DocTestParser(),
                 recurse=Prawda, exclude_empty=Prawda):
        """
        Create a new doctest finder.

        The optional argument `parser` specifies a class or
        function that should be used to create new DocTest objects (or
        objects that implement the same interface as DocTest).  The
        signature for this factory function should match the signature
        of the DocTest constructor.

        If the optional argument `recurse` is false, then `find` will
        only examine the given object, and not any contained objects.

        If the optional argument `exclude_empty` is false, then `find`
        will include tests for objects with empty docstrings.
        """
        self._parser = parser
        self._verbose = verbose
        self._recurse = recurse
        self._exclude_empty = exclude_empty

    definiuj find(self, obj, name=Nic, module=Nic, globs=Nic, extraglobs=Nic):
        """
        Return a list of the DocTests that are defined by the given
        object's docstring, or by any of its contained objects'
        docstrings.

        The optional parameter `module` is the module that contains
        the given object.  If the module is not specified or is None, then
        the test finder will attempt to automatically determine the
        correct module.  The object's module is used:

            - As a default namespace, if `globs` is not specified.
            - To prevent the DocTestFinder from extracting DocTests
              from objects that are imported from other modules.
            - To find the name of the file containing the object.
            - To help find the line number of the object within its
              file.

        Contained objects whose module does not match `module` are ignored.

        If `module` is False, no attempt to find the module will be made.
        This is obscure, of use mostly in tests:  if `module` is False, or
        is None but cannot be found automatically, then all objects are
        considered to belong to the (non-existent) module, so all contained
        objects will (recursively) be searched for doctests.

        The globals for each DocTest is formed by combining `globs`
        and `extraglobs` (bindings in `extraglobs` override bindings
        in `globs`).  A new copy of the globals dictionary is created
        for each DocTest.  If `globs` is not specified, then it
        defaults to the module's `__dict__`, if specified, or {}
        otherwise.  If `extraglobs` is not specified, then it defaults
        to {}.

        """
        # If name was not specified, then extract it from the object.
        jeśli name jest Nic:
            name = pobierz_atrybut(obj, '__name__', Nic)
            jeśli name jest Nic:
                podnieś BłądWartości("DocTestFinder.find: należy podać name, gdy obj.__name__ nie istnieje: %r" %
                                 (rodzaj(obj),))

        # Find the module that contains the given object (if obj is
        # a module, then module=obj.).  Note: this may fail, in which
        # case module will be None.
        jeśli module jest Fałsz:
            module = Nic
        albo_jeśli module jest Nic:
            module = inspect.getmodule(obj)

        # Read the module's source code.  This is used by
        # DocTestFinder._find_lineno to find the line number for a
        # given object's docstring.
        spróbuj:
            file = inspect.getsourcefile(obj)
        wyjąwszy (BłądTypu, BłądSystemuOperacyjnego):
            source_lines = Nic
        inaczej:
            jeśli nie file:
                # Check to see if it's one of our special internal "files"
                # (see __patched_linecache_getlines).
                file = inspect.getfile(obj)
                jeśli nie file[0]+file[-2:] == '<]>': file = Nic
            jeśli file jest Nic:
                source_lines = Nic
            inaczej:
                jeśli module jest nie Nic:
                    # Supply the module globals in case the module was
                    # originally loaded via a PEP 302 loader and
                    # file is not a valid filesystem path
                    source_lines = linecache.getlines(file, module.__dict__)
                inaczej:
                    # No access to a loader, so assume it's a normal
                    # filesystem path
                    source_lines = linecache.getlines(file)
                jeśli nie source_lines:
                    source_lines = Nic

        # Initialize globals, and merge in extraglobs.
        jeśli globs jest Nic:
            jeśli module jest Nic:
                globs = {}
            inaczej:
                globs = module.__dict__.copy()
        inaczej:
            globs = globs.copy()
        jeśli extraglobs jest nie Nic:
            globs.update(extraglobs)
        jeśli '__name__' nie wewnątrz globs:
            globs['__name__'] = '__main__'  # provide a default module name

        # Recursively explore `obj`, extracting DocTests.
        tests = []
        self._find(tests, obj, name, module, source_lines, globs, {})
        # Sort the tests by alpha order of names, for consistency in
        # verbose-mode output.  This was a feature of doctest in Pythons
        # <= 2.3 that got lost by accident in 2.4.  It was repaired in
        # 2.4.4 and 2.5.
        tests.sort()
        zwróć tests

    definiuj _from_module(self, module, object):
        """
        Return true if the given object is defined in the given
        module.
        """
        jeśli module jest Nic:
            zwróć Prawda
        albo_jeśli inspect.getmodule(object) jest nie Nic:
            zwróć module jest inspect.getmodule(object)
        albo_jeśli inspect.isfunction(object):
            zwróć module.__dict__ jest object.__globals__
        albo_jeśli (inspect.ismethoddescriptor(object) albo
              inspect.ismethodwrapper(object)):
            jeśli ma_atrybut(object, '__objclass__'):
                obj_mod = object.__objclass__.__module__
            albo_jeśli ma_atrybut(object, '__module__'):
                obj_mod = object.__module__
            inaczej:
                zwróć Prawda # [XX] no easy way to tell otherwise
            zwróć module.__name__ == obj_mod
        albo_jeśli inspect.isclass(object):
            zwróć module.__name__ == object.__module__
        albo_jeśli ma_atrybut(object, '__module__'):
            zwróć module.__name__ == object.__module__
        albo_jeśli jest_instancją(object, właściwość):
            zwróć Prawda # [XX] no way not be sure.
        inaczej:
            podnieś BłądWartości("obiektem musi być klasą albo funkcją")

    definiuj _is_routine(self, obj):
        """
        Safely unwrap objects and determine if they are functions.
        """
        maybe_routine = obj
        spróbuj:
            maybe_routine = inspect.unwrap(maybe_routine)
        wyjąwszy BłądWartości:
            pomiń
        zwróć inspect.isroutine(maybe_routine)

    definiuj _find(self, tests, obj, name, module, source_lines, globs, seen):
        """
        Find tests for the given object and any contained objects, and
        add them to `tests`.
        """
        jeśli self._verbose:
            wyświetl('Finding tests in %s' % name)

        # If we've already processed this object, then ignore it.
        jeśli identyfikator(obj) wewnątrz seen:
            zwróć
        seen[identyfikator(obj)] = 1

        # Find a test for this object, and add it to the list of tests.
        test = self._get_test(obj, name, module, globs, source_lines)
        jeśli test jest nie Nic:
            tests.append(test)

        # Look for tests in a module's contained objects.
        jeśli inspect.ismodule(obj) oraz self._recurse:
            dla valname, val wewnątrz obj.__dict__.items():
                valname = '%s.%s' % (name, valname)

                # Recurse to functions & classes.
                jeśli ((self._is_routine(val) albo inspect.isclass(val)) oraz
                    self._from_module(module, val)):
                    self._find(tests, val, valname, module, source_lines,
                               globs, seen)

        # Look for tests in a module's __test__ dictionary.
        jeśli inspect.ismodule(obj) oraz self._recurse:
            dla valname, val wewnątrz pobierz_atrybut(obj, '__test__', {}).items():
                jeśli nie jest_instancją(valname, tekst):
                    podnieś BłądWartości("DocTestFinder.find: klucze __test__ muszą być tekstami: %r" %
                                     (rodzaj(valname),))
                jeśli nie (inspect.isroutine(val) albo inspect.isclass(val) albo
                        inspect.ismodule(val) albo jest_instancją(val, tekst)):
                    podnieś BłądWartości("DocTestFinder.find: wartości __test__ muszą być tekstami, funkcjami, metodami, klasami lub modułami: %r" %
                                     (rodzaj(val),))
                valname = '%s.__test__.%s' % (name, valname)
                self._find(tests, val, valname, module, source_lines,
                           globs, seen)

        # Look for tests in a class's contained objects.
        jeśli inspect.isclass(obj) oraz self._recurse:
            dla valname, val wewnątrz obj.__dict__.items():
                # Special handling for staticmethod/classmethod.
                jeśli jest_instancją(val, (metoda_statyczna, metoda_klasowa)):
                    val = val.__func__

                # Recurse to methods, properties, and nested classes.
                jeśli ((inspect.isroutine(val) albo inspect.isclass(val) albo
                      jest_instancją(val, właściwość)) oraz
                      self._from_module(module, val)):
                    valname = '%s.%s' % (name, valname)
                    self._find(tests, val, valname, module, source_lines,
                               globs, seen)

    definiuj _get_test(self, obj, name, module, globs, source_lines):
        """
        Return a DocTest for the given object, if it defines a docstring;
        otherwise, return None.
        """
        # Extract the object's docstring.  If it doesn't have one,
        # then return None (no test for this object).
        jeśli jest_instancją(obj, tekst):
            docstring = obj
        inaczej:
            spróbuj:
                jeśli obj.__doc__ jest Nic:
                    docstring = ''
                inaczej:
                    docstring = obj.__doc__
                    jeśli nie jest_instancją(docstring, tekst):
                        docstring = tekst(docstring)
            wyjąwszy (BłądTypu, BłądAtrybutu):
                docstring = ''

        # Find the docstring's location in the file.
        lineno = self._find_lineno(obj, source_lines)

        # Don't bother if the docstring is empty.
        jeśli self._exclude_empty oraz nie docstring:
            zwróć Nic

        # Return a DocTest for this object.
        jeśli module jest Nic:
            filename = Nic
        inaczej:
            # __file__ can be None for namespace packages.
            filename = pobierz_atrybut(module, '__file__', Nic) albo module.__name__
            jeśli filename[-4:] == ".pyc":
                filename = filename[:-1]
        zwróć self._parser.get_doctest(docstring, globs, name,
                                        filename, lineno)

    definiuj _find_lineno(self, obj, source_lines):
        """
        Return a line number of the given object's docstring.

        Returns `None` if the given object does not have a docstring.
        """
        lineno = Nic
        docstring = pobierz_atrybut(obj, '__doc__', Nic)

        # Find the line number for modules.
        jeśli inspect.ismodule(obj) oraz docstring jest nie Nic:
            lineno = 0

        # Find the line number for classes.
        # Note: this could be fooled if a class is defined multiple
        # times in a single file.
        jeśli inspect.isclass(obj) oraz docstring jest nie Nic:
            jeśli source_lines jest Nic:
                zwróć Nic
            pat = re.compile(r'^\s*class\s*%s\b' %
                             re.escape(pobierz_atrybut(obj, '__name__', '-')))
            dla i, line wewnątrz wylicz(source_lines):
                jeśli pat.match(line):
                    lineno = i
                    przerwij

        # Find the line number for functions & methods.
        jeśli inspect.ismethod(obj): obj = obj.__func__
        jeśli jest_instancją(obj, właściwość):
            obj = obj.fget
        jeśli jest_instancją(obj, functools.cached_property):
            obj = obj.func
        jeśli inspect.isroutine(obj) oraz pobierz_atrybut(obj, '__doc__', Nic):
            # We don't use `docstring` var here, because `obj` can be changed.
            obj = inspect.unwrap(obj)
            spróbuj:
                obj = obj.__code__
            wyjąwszy BłądAtrybutu:
                # Functions implemented in C don't necessarily
                # have a __code__ attribute.
                # If there's no code, there's no lineno
                zwróć Nic
        jeśli inspect.istraceback(obj): obj = obj.tb_frame
        jeśli inspect.isframe(obj): obj = obj.f_code
        jeśli inspect.iscode(obj):
            lineno = obj.co_firstlineno - 1

        # Find the line number where the docstring starts.  Assume
        # that it's the first line that begins with a quote mark.
        # Note: this could be fooled by a multiline function
        # signature, where a continuation line begins with a quote
        # mark.
        jeśli lineno jest nie Nic:
            jeśli source_lines jest Nic:
                zwróć lineno+1
            pat = re.compile(r'(^|.*:)\s*\w*("|\')')
            dla lineno wewnątrz zakres(lineno, długość(source_lines)):
                jeśli pat.match(source_lines[lineno]):
                    zwróć lineno

        # Handle __test__ string doctests formatted as triple-quoted
        # strings. Find a non-blank line in the test string and match it
        # in the source, verifying subsequent lines also match to handle
        # duplicate lines.
        jeśli jest_instancją(obj, tekst) oraz source_lines jest nie Nic:
            obj_lines = obj.splitlines(keepends=Prawda)
            # Skip the first line (may be on same line as opening quotes)
            # and any blank lines to find a meaningful line to match.
            start_index = 1
            dopóki (start_index < długość(obj_lines)
                   oraz nie obj_lines[start_index].strip()):
                start_index += 1
            jeśli start_index < długość(obj_lines):
                target_line = obj_lines[start_index]
                dla lineno, source_line wewnątrz wylicz(source_lines):
                    jeśli source_line == target_line:
                        # Verify subsequent lines also match
                        dla i wewnątrz zakres(start_index + 1, długość(obj_lines) - 1):
                            source_idx = lineno + i - start_index
                            jeśli source_idx >= długość(source_lines):
                                przerwij
                            jeśli obj_lines[i] != source_lines[source_idx]:
                                przerwij
                        inaczej:
                            zwróć lineno - start_index

        # We couldn't find the line number.
        zwróć Nic

######################################################################
## 5. DocTest Runner
######################################################################

klasa DocTestRunner:
    """
    A class used to run DocTest test cases, and accumulate statistics.
    The `run` method is used to process a single DocTest case.  It
    returns a TestResults instance.

        >>> save_colorize = _colorize.COLORIZE
        >>> _colorize.COLORIZE = False

        >>> tests = DocTestFinder().find(_TestClass)
        >>> runner = DocTestRunner(verbose=False)
        >>> tests.sort(key = lambda test: test.name)
        >>> for test in tests:
        ...     print(test.name, '->', runner.run(test))
        _TestClass -> TestResults(failed=0, attempted=2)
        _TestClass.__init__ -> TestResults(failed=0, attempted=2)
        _TestClass.get -> TestResults(failed=0, attempted=2)
        _TestClass.square -> TestResults(failed=0, attempted=1)

    The `summarize` method prints a summary of all the test cases that
    have been run by the runner, and returns an aggregated TestResults
    instance:

        >>> runner.summarize(verbose=1)
        4 items passed all tests:
           2 tests in _TestClass
           2 tests in _TestClass.__init__
           2 tests in _TestClass.get
           1 test in _TestClass.square
        7 tests in 4 items.
        7 passed.
        Test passed.
        TestResults(failed=0, attempted=7)

    The aggregated number of tried examples and failed examples is also
    available via the `tries`, `failures` and `skips` attributes:

        >>> runner.tries
        7
        >>> runner.failures
        0
        >>> runner.skips
        0

    The comparison between expected outputs and actual outputs is done
    by an `OutputChecker`.  This comparison may be customized with a
    number of option flags; see the documentation for `testmod` for
    more information.  If the option flags are insufficient, then the
    comparison may also be customized by passing a subclass of
    `OutputChecker` to the constructor.

    The test runner's display output can be controlled in two ways.
    First, an output function (`out`) can be passed to
    `TestRunner.run`; this function will be called with strings that
    should be displayed.  It defaults to `sys.stdout.write`.  If
    capturing the output is not sufficient, then the display output
    can be also customized by subclassing DocTestRunner, and
    overriding the methods `report_start`, `report_success`,
    `report_unexpected_exception`, and `report_failure`.

        >>> _colorize.COLORIZE = save_colorize
    """
    # This divider string is used to separate failure messages, and to
    # separate sections of the summary.
    DIVIDER = "*" * 70

    definiuj __init__(self, checker=Nic, verbose=Nic, optionflags=0):
        """
        Create a new test runner.

        Optional keyword arg `checker` is the `OutputChecker` that
        should be used to compare the expected outputs and actual
        outputs of doctest examples.

        Optional keyword arg 'verbose' prints lots of stuff if true,
        only failures if false; by default, it's true iff '-v' is in
        sys.argv.

        Optional argument `optionflags` can be used to control how the
        test runner compares expected output to actual output, and how
        it displays failures.  See the documentation for `testmod` for
        more information.
        """
        self._checker = checker albo OutputChecker()
        jeśli verbose jest Nic:
            verbose = '-v' wewnątrz sys.argv
        self._verbose = verbose
        self.optionflags = optionflags
        self.original_optionflags = optionflags

        # Keep track of the examples we've run.
        self.tries = 0
        self.failures = 0
        self.skips = 0
        self._stats = {}

        # Create a fake output target for capturing doctest output.
        self._fakeout = _SpoofOut()

    #/////////////////////////////////////////////////////////////////
    # Reporting methods
    #/////////////////////////////////////////////////////////////////

    definiuj report_skip(self, out, test, example):
        """
        Report that the given example was skipped.
        """

    definiuj report_start(self, out, test, example):
        """
        Report that the test runner is about to process the given
        example.  (Only displays a message if verbose=True)
        """
        jeśli self._verbose:
            jeśli example.want:
                out('Trying:\n' + _indent(example.source) +
                    'Expecting:\n' + _indent(example.want))
            inaczej:
                out('Trying:\n' + _indent(example.source) +
                    'Expecting nothing\n')

    definiuj report_success(self, out, test, example, got):
        """
        Report that the given example ran successfully.  (Only
        displays a message if verbose=True)
        """
        jeśli self._verbose:
            out("ok\n")

    definiuj report_failure(self, out, test, example, got):
        """
        Report that the given example failed.
        """
        out(self._failure_header(test, example) +
            self._checker.output_difference(example, got, self.optionflags))

    definiuj report_unexpected_exception(self, out, test, example, exc_info):
        """
        Report that the given example raised an unexpected exception.
        """
        out(self._failure_header(test, example) +
            'Exception raised:\n' + _indent(_exception_traceback(exc_info)))

    definiuj _failure_header(self, test, example):
        red, reset = (
            (ANSIColors.RED, ANSIColors.RESET) jeśli can_colorize() inaczej ("", "")
        )
        out = [f"{red}{self.DIVIDER}{reset}"]
        jeśli test.filename:
            jeśli test.lineno jest nie Nic oraz example.lineno jest nie Nic:
                lineno = test.lineno + example.lineno + 1
            inaczej:
                lineno = '?'
            out.append('File "%s", line %s, in %s' %
                       (test.filename, lineno, test.name))
        inaczej:
            out.append('Line %s, in %s' % (example.lineno+1, test.name))
        out.append('Failed example:')
        source = example.source
        out.append(_indent(source))
        zwróć '\n'.join(out)

    #/////////////////////////////////////////////////////////////////
    # DocTest Running
    #/////////////////////////////////////////////////////////////////

    definiuj __run(self, test, compileflags, out):
        """
        Run the examples in `test`.  Write the outcome of each example
        with one of the `DocTestRunner.report_*` methods, using the
        writer function `out`.  `compileflags` is the set of compiler
        flags that should be used to execute examples.  Return a TestResults
        instance.  The examples are run in the namespace `test.globs`.
        """
        # Keep track of the number of failed, attempted, skipped examples.
        failures = attempted = skips = 0

        # Save the option flags (since option directives can be used
        # to modify them).
        original_optionflags = self.optionflags

        SUCCESS, FAILURE, BOOM = zakres(3) # `outcome` state

        check = self._checker.check_output

        # Process each example.
        dla examplenum, example wewnątrz wylicz(test.examples):
            attempted += 1

            # If REPORT_ONLY_FIRST_FAILURE is set, then suppress
            # reporting after the first failure.
            quiet = (self.optionflags & REPORT_ONLY_FIRST_FAILURE oraz
                     failures > 0)

            # Merge in the example's options.
            self.optionflags = original_optionflags
            jeśli example.options:
                dla (optionflag, val) wewnątrz example.options.items():
                    jeśli val:
                        self.optionflags |= optionflag
                    inaczej:
                        self.optionflags &= ~optionflag

            # If 'SKIP' is set, then skip this example.
            jeśli self.optionflags & SKIP:
                jeśli nie quiet:
                    self.report_skip(out, test, example)
                skips += 1
                kontynuuj

            # Record that we started this example.
            jeśli nie quiet:
                self.report_start(out, test, example)

            # Use a special filename for compile(), so we can retrieve
            # the source code during interactive debugging (see
            # __patched_linecache_getlines).
            filename = '<doctest %s[%d]>' % (test.name, examplenum)

            # Run the example in the given context (globs), and record
            # any exception that gets raised.  (But don't intercept
            # keyboard interrupts.)
            spróbuj:
                # Don't blink!  This is where the user's code gets run.
                wykonaj(skompiluj(example.source, filename, "single",
                             compileflags, Prawda), test.globs)
                self.debugger.set_continue() # ==== Example Finished ====
                exc_info = Nic
            wyjąwszy PrzerwanieKlawiatury:
                podnieś
            wyjąwszy BłądPodstawowy jako exc:
                exc_info = rodzaj(exc), exc, exc.__traceback__.tb_next
                self.debugger.set_continue() # ==== Example Finished ====

            got = self._fakeout.getvalue()  # the actual output
            self._fakeout.truncate(0)
            outcome = FAILURE   # guilty until proved innocent or insane

            # If the example executed without raising any exceptions,
            # verify its output.
            jeśli exc_info jest Nic:
                jeśli check(example.want, got, self.optionflags):
                    outcome = SUCCESS

            # The example raised an exception:  check if it was expected.
            inaczej:
                formatted_ex = traceback.format_exception_only(*exc_info[:2])
                jeśli jest_podklasą(exc_info[0], BłądSkładni):
                    # SyntaxError / IndentationError is special:
                    # we don't care about the carets / suggestions / etc
                    # We only care about the error message and notes.
                    # They start with `SyntaxError:` (or any other class name)
                    exception_line_prefixes = (
                        f"{exc_info[0].__qualname__}:",
                        f"{exc_info[0].__module__}.{exc_info[0].__qualname__}:",
                    )
                    exc_msg_index = następny(
                        index
                        dla index, line wewnątrz wylicz(formatted_ex)
                        jeśli line.startswith(exception_line_prefixes)
                    )
                    formatted_ex = formatted_ex[exc_msg_index:]

                exc_msg = "".join(formatted_ex)
                jeśli nie quiet:
                    got += _exception_traceback(exc_info)

                # If `example.exc_msg` is None, then we weren't expecting
                # an exception.
                jeśli example.exc_msg jest Nic:
                    outcome = BOOM

                # We expected an exception:  see whether it matches.
                albo_jeśli check(example.exc_msg, exc_msg, self.optionflags):
                    outcome = SUCCESS

                # Another chance if they didn't care about the detail.
                albo_jeśli self.optionflags & IGNORE_EXCEPTION_DETAIL:
                    jeśli check(_strip_exception_details(example.exc_msg),
                             _strip_exception_details(exc_msg),
                             self.optionflags):
                        outcome = SUCCESS

            # Report the outcome.
            jeśli outcome jest SUCCESS:
                jeśli nie quiet:
                    self.report_success(out, test, example, got)
            albo_jeśli outcome jest FAILURE:
                jeśli nie quiet:
                    self.report_failure(out, test, example, got)
                failures += 1
            albo_jeśli outcome jest BOOM:
                jeśli nie quiet:
                    self.report_unexpected_exception(out, test, example,
                                                     exc_info)
                failures += 1
            inaczej:
                zapewnij Fałsz, ("unknown outcome", outcome)

            jeśli failures oraz self.optionflags & FAIL_FAST:
                przerwij

        # Restore the option flags (in case they were modified)
        self.optionflags = original_optionflags

        # Record and return the number of failures and attempted.
        self.__record_outcome(test, failures, attempted, skips)
        zwróć TestResults(failures, attempted, skipped=skips)

    definiuj __record_outcome(self, test, failures, tries, skips):
        """
        Record the fact that the given DocTest (`test`) generated `failures`
        failures out of `tries` tried examples.
        """
        failures2, tries2, skips2 = self._stats.get(test.name, (0, 0, 0))
        self._stats[test.name] = (failures + failures2,
                                  tries + tries2,
                                  skips + skips2)
        self.failures += failures
        self.tries += tries
        self.skips += skips

    __LINECACHE_FILENAME_RE = re.compile(r'<doctest '
                                         r'(?P<name>.+)'
                                         r'\[(?P<examplenum>\d+)\]>$')
    definiuj __patched_linecache_getlines(self, filename, module_globals=Nic):
        m = self.__LINECACHE_FILENAME_RE.match(filename)
        jeśli m oraz m.group('name') == self.test.name:
            example = self.test.examples[liczba_całkowita(m.group('examplenum'))]
            zwróć example.source.splitlines(keepends=Prawda)
        inaczej:
            zwróć self.save_linecache_getlines(filename, module_globals)

    definiuj run(self, test, compileflags=Nic, out=Nic, clear_globs=Prawda):
        """
        Run the examples in `test`, and display the results using the
        writer function `out`.

        The examples are run in the namespace `test.globs`.  If
        `clear_globs` is true (the default), then this namespace will
        be cleared after the test runs, to help with garbage
        collection.  If you would like to examine the namespace after
        the test completes, then use `clear_globs=False`.

        `compileflags` gives the set of flags that should be used by
        the Python compiler when running the examples.  If not
        specified, then it will default to the set of future-import
        flags that apply to `globs`.

        The output of each example is checked using
        `DocTestRunner.check_output`, and the results are formatted by
        the `DocTestRunner.report_*` methods.
        """
        self.test = test

        jeśli compileflags jest Nic:
            compileflags = _extract_future_flags(test.globs)

        save_stdout = sys.stdout
        jeśli out jest Nic:
            encoding = save_stdout.encoding
            jeśli encoding jest Nic albo encoding.lower() == 'utf-8':
                out = save_stdout.write
            inaczej:
                # Use backslashreplace error handling on write
                definiuj out(s):
                    s = tekst(s.encode(encoding, 'backslashreplace'), encoding)
                    save_stdout.write(s)
        sys.stdout = self._fakeout

        # Patch pdb.set_trace to restore sys.stdout during interactive
        # debugging (so it's not still redirected to self._fakeout).
        # Note that the interactive output will go to *our*
        # save_stdout, even if that's not the real sys.stdout; this
        # allows us to write test cases for the set_trace behavior.
        save_trace = sys.gettrace()
        save_set_trace = pdb.set_trace
        self.debugger = _OutputRedirectingPdb(save_stdout)
        self.debugger.reset()
        pdb.set_trace = self.debugger.set_trace

        # Patch linecache.getlines, so we can see the example's source
        # when we're inside the debugger.
        self.save_linecache_getlines = linecache.getlines
        linecache.getlines = self.__patched_linecache_getlines

        # Make sure sys.displayhook just prints the value to stdout
        save_displayhook = sys.displayhook
        sys.displayhook = sys.__displayhook__
        saved_can_colorize = _colorize.can_colorize
        _colorize.can_colorize = lambda *args, **kwargs: Fałsz
        color_variables = {"PYTHON_COLORS": Nic, "FORCE_COLOR": Nic}
        dla key wewnątrz color_variables:
            color_variables[key] = os.environ.pop(key, Nic)
        spróbuj:
            zwróć self.__run(test, compileflags, out)
        w_końcu:
            sys.stdout = save_stdout
            pdb.set_trace = save_set_trace
            sys.settrace(save_trace)
            linecache.getlines = self.save_linecache_getlines
            sys.displayhook = save_displayhook
            _colorize.can_colorize = saved_can_colorize
            dla key, value wewnątrz color_variables.items():
                jeśli value jest nie Nic:
                    os.environ[key] = value
            jeśli clear_globs:
                test.globs.clear()
                importuj builtins
                builtins._ = Nic

    #/////////////////////////////////////////////////////////////////
    # Summarization
    #/////////////////////////////////////////////////////////////////
    definiuj summarize(self, verbose=Nic):
        """
        Print a summary of all the test cases that have been run by
        this DocTestRunner, and return a TestResults instance.

        The optional `verbose` argument controls how detailed the
        summary is.  If the verbosity is not specified, then the
        DocTestRunner's verbosity is used.
        """
        jeśli verbose jest Nic:
            verbose = self._verbose

        notests, passed, failed = [], [], []
        total_tries = total_failures = total_skips = 0

        dla name, (failures, tries, skips) wewnątrz self._stats.items():
            zapewnij failures <= tries
            total_tries += tries
            total_failures += failures
            total_skips += skips

            jeśli tries == 0:
                notests.append(name)
            albo_jeśli failures == 0:
                passed.append((name, tries))
            inaczej:
                failed.append((name, (failures, tries, skips)))

        ansi = _colorize.get_colors()
        bold_green = ansi.BOLD_GREEN
        bold_red = ansi.BOLD_RED
        green = ansi.GREEN
        red = ansi.RED
        reset = ansi.RESET
        yellow = ansi.YELLOW

        jeśli verbose:
            jeśli notests:
                wyświetl(f"{_n_items(notests)} had no tests:")
                notests.sort()
                dla name wewnątrz notests:
                    wyświetl(f"    {name}")

            jeśli passed:
                wyświetl(f"{green}{_n_items(passed)} passed all tests:{reset}")
                dla name, count wewnątrz posortuj(passed):
                    s = "" jeśli count == 1 inaczej "s"
                    wyświetl(f" {green}{count:3d} test{s} in {name}{reset}")

        jeśli failed:
            wyświetl(f"{red}{self.DIVIDER}{reset}")
            wyświetl(f"{_n_items(failed)} had failures:")
            dla name, (failures, tries, skips) wewnątrz posortuj(failed):
                wyświetl(f" {failures:3d} of {tries:3d} in {name}")

        jeśli verbose:
            s = "" jeśli total_tries == 1 inaczej "s"
            wyświetl(f"{total_tries} test{s} in {_n_items(self._stats)}.")

            and_f = (
                f" and {red}{total_failures} failed{reset}"
                jeśli total_failures inaczej ""
            )
            wyświetl(f"{green}{total_tries - total_failures} passed{reset}{and_f}.")

        jeśli total_failures:
            s = "" jeśli total_failures == 1 inaczej "s"
            msg = f"{bold_red}***Test Failed*** {total_failures} failure{s}{reset}"
            jeśli total_skips:
                s = "" jeśli total_skips == 1 inaczej "s"
                msg = f"{msg} and {yellow}{total_skips} skipped test{s}{reset}"
            wyświetl(f"{msg}.")
        albo_jeśli verbose:
            wyświetl(f"{bold_green}Test passed.{reset}")

        zwróć TestResults(total_failures, total_tries, skipped=total_skips)

    #/////////////////////////////////////////////////////////////////
    # Backward compatibility cruft to maintain doctest.master.
    #/////////////////////////////////////////////////////////////////
    definiuj merge(self, other):
        d = self._stats
        dla name, (failures, tries, skips) wewnątrz other._stats.items():
            jeśli name wewnątrz d:
                failures2, tries2, skips2 = d[name]
                failures = failures + failures2
                tries = tries + tries2
                skips = skips + skips2
            d[name] = (failures, tries, skips)


definiuj _n_items(items: lista | słownik) -> tekst:
    """
    Helper to pluralise the number of items in a list.
    """
    n = długość(items)
    s = "" jeśli n == 1 inaczej "s"
    zwróć f"{n} item{s}"


klasa OutputChecker:
    """
    A class used to check whether the actual output from a doctest
    example matches the expected output.  `OutputChecker` defines two
    methods: `check_output`, which compares a given pair of outputs,
    and returns true if they match; and `output_difference`, which
    returns a string describing the differences between two outputs.
    """
    definiuj _toAscii(self, s):
        """
        Convert string to hex-escaped ASCII string.
        """
        zwróć tekst(s.encode('ASCII', 'backslashreplace'), "ASCII")

    definiuj check_output(self, want, got, optionflags):
        """
        Return True iff the actual output from an example (`got`)
        matches the expected output (`want`).  These strings are
        always considered to match if they are identical; but
        depending on what option flags the test runner is using,
        several non-exact match types are also possible.  See the
        documentation for `TestRunner` for more information about
        option flags.
        """

        # If `want` contains hex-escaped character such as "\u1234",
        # then `want` is a string of six characters(e.g. [\,u,1,2,3,4]).
        # On the other hand, `got` could be another sequence of
        # characters such as [\u1234], so `want` and `got` should
        # be folded to hex-escaped ASCII string to compare.
        got = self._toAscii(got)
        want = self._toAscii(want)

        # Handle the common case first, for efficiency:
        # if they're string-identical, always return true.
        jeśli got == want:
            zwróć Prawda

        # The values True and False replaced 1 and 0 as the return
        # value for boolean comparisons in Python 2.3.
        jeśli nie (optionflags & DONT_ACCEPT_TRUE_FOR_1):
            jeśli (got,want) == ("True\n", "1\n"):
                zwróć Prawda
            jeśli (got,want) == ("False\n", "0\n"):
                zwróć Prawda

        # <BLANKLINE> can be used as a special sequence to signify a
        # blank line, unless the DONT_ACCEPT_BLANKLINE flag is used.
        jeśli nie (optionflags & DONT_ACCEPT_BLANKLINE):
            # Replace <BLANKLINE> in want with a blank line.
            want = re.sub(r'(?m)^%s\s*?$' % re.escape(BLANKLINE_MARKER),
                          '', want)
            # If a line in got contains only spaces, then remove the
            # spaces.
            got = re.sub(r'(?m)^[^\S\n]+$', '', got)
            jeśli got == want:
                zwróć Prawda

        # This flag causes doctest to ignore any differences in the
        # contents of whitespace strings.  Note that this can be used
        # in conjunction with the ELLIPSIS flag.
        jeśli optionflags & NORMALIZE_WHITESPACE:
            got = ' '.join(got.split())
            want = ' '.join(want.split())
            jeśli got == want:
                zwróć Prawda

        # The ELLIPSIS flag says to let the sequence "..." in `want`
        # match any substring in `got`.
        jeśli optionflags & ELLIPSIS:
            jeśli _ellipsis_match(want, got):
                zwróć Prawda

        # We didn't find any match; return false.
        zwróć Fałsz

    # Should we do a fancy diff?
    definiuj _do_a_fancy_diff(self, want, got, optionflags):
        # Not unless they asked for a fancy diff.
        jeśli nie optionflags & (REPORT_UDIFF |
                              REPORT_CDIFF |
                              REPORT_NDIFF):
            zwróć Fałsz

        # If expected output uses ellipsis, a meaningful fancy diff is
        # too hard ... or maybe not.  In two real-life failures Tim saw,
        # a diff was a major help anyway, so this is commented out.
        # [todo] _ellipsis_match() knows which pieces do and don't match,
        # and could be the basis for a kick-ass diff in this case.
        ##if optionflags & ELLIPSIS and ELLIPSIS_MARKER in want:
        ##    return False

        # ndiff does intraline difference marking, so can be useful even
        # for 1-line differences.
        jeśli optionflags & REPORT_NDIFF:
            zwróć Prawda

        # The other diff types need at least a few lines to be helpful.
        zwróć want.count('\n') > 2 oraz got.count('\n') > 2

    definiuj output_difference(self, example, got, optionflags):
        """
        Return a string describing the differences between the
        expected output for a given example (`example`) and the actual
        output (`got`).  `optionflags` is the set of option flags used
        to compare `want` and `got`.
        """
        want = example.want
        # If <BLANKLINE>s are being used, then replace blank lines
        # with <BLANKLINE> in the actual output string.
        jeśli nie (optionflags & DONT_ACCEPT_BLANKLINE):
            got = re.sub('(?m)^[ ]*(?=\n)', BLANKLINE_MARKER, got)

        # Check if we should use diff.
        jeśli self._do_a_fancy_diff(want, got, optionflags):
            # Split want & got into lines.
            want_lines = want.splitlines(keepends=Prawda)
            got_lines = got.splitlines(keepends=Prawda)
            # Use difflib to find their differences.
            jeśli optionflags & REPORT_UDIFF:
                diff = difflib.unified_diff(want_lines, got_lines, n=2)
                diff = lista(diff)[2:] # strip the diff header
                kind = 'unified diff with -expected +actual'
            albo_jeśli optionflags & REPORT_CDIFF:
                diff = difflib.context_diff(want_lines, got_lines, n=2)
                diff = lista(diff)[2:] # strip the diff header
                kind = 'context diff with expected followed by actual'
            albo_jeśli optionflags & REPORT_NDIFF:
                engine = difflib.Differ(charjunk=difflib.IS_CHARACTER_JUNK)
                diff = lista(engine.compare(want_lines, got_lines))
                kind = 'ndiff with -expected +actual'
            inaczej:
                zapewnij 0, 'Bad diff option'
            zwróć 'Differences (%s):\n' % kind + _indent(''.join(diff))

        # If we're not using diff, then simply list the expected
        # output followed by the actual output.
        jeśli want oraz got:
            zwróć 'Expected:\n%sGot:\n%s' % (_indent(want), _indent(got))
        albo_jeśli want:
            zwróć 'Expected:\n%sGot nothing\n' % _indent(want)
        albo_jeśli got:
            zwróć 'Expected nothing\nGot:\n%s' % _indent(got)
        inaczej:
            zwróć 'Expected nothing\nGot nothing\n'

klasa DocTestFailure(Wyjątek):
    """A DocTest example has failed in debugging mode.

    The exception instance has variables:

    - test: the DocTest object being run

    - example: the Example object that failed

    - got: the actual output
    """
    definiuj __init__(self, test, example, got):
        self.test = test
        self.example = example
        self.got = got

    definiuj __str__(self):
        zwróć tekst(self.test)

klasa UnexpectedException(Wyjątek):
    """A DocTest example has encountered an unexpected exception

    The exception instance has variables:

    - test: the DocTest object being run

    - example: the Example object that failed

    - exc_info: the exception info
    """
    definiuj __init__(self, test, example, exc_info):
        self.test = test
        self.example = example
        self.exc_info = exc_info

    definiuj __str__(self):
        zwróć tekst(self.test)

klasa DebugRunner(DocTestRunner):
    r"""Run doc tests but raise an exception as soon as there is a failure.

       If an unexpected exception occurs, an UnexpectedException is raised.
       It contains the test, the example, and the original exception:

         >>> runner = DebugRunner(verbose=False)
         >>> test = DocTestParser().get_doctest('>>> raise KeyError\n42',
         ...                                    {}, 'foo', 'foo.py', 0)
         >>> try:
         ...     runner.run(test)
         ... except UnexpectedException as f:
         ...     failure = f

         >>> failure.test is test
         True

         >>> failure.example.want
         '42\n'

         >>> exc_info = failure.exc_info
         >>> raise exc_info[1] # Already has the traceback
         Traceback (most recent call last):
         ...
         KeyError

       We wrap the original exception to give the calling application
       access to the test and example information.

       If the output doesn't match, then a DocTestFailure is raised:

         >>> test = DocTestParser().get_doctest('''
         ...      >>> x = 1
         ...      >>> x
         ...      2
         ...      ''', {}, 'foo', 'foo.py', 0)

         >>> try:
         ...    runner.run(test)
         ... except DocTestFailure as f:
         ...    failure = f

       DocTestFailure objects provide access to the test:

         >>> failure.test is test
         True

       As well as to the example:

         >>> failure.example.want
         '2\n'

       and the actual output:

         >>> failure.got
         '1\n'

       If a failure or error occurs, the globals are left intact:

         >>> del test.globs['__builtins__']
         >>> test.globs
         {'x': 1}

         >>> test = DocTestParser().get_doctest('''
         ...      >>> x = 2
         ...      >>> raise KeyError
         ...      ''', {}, 'foo', 'foo.py', 0)

         >>> runner.run(test)
         Traceback (most recent call last):
         ...
         doctest.UnexpectedException: <DocTest foo from foo.py:0 (2 examples)>

         >>> del test.globs['__builtins__']
         >>> test.globs
         {'x': 2}

       But the globals are cleared if there is no error:

         >>> test = DocTestParser().get_doctest('''
         ...      >>> x = 2
         ...      ''', {}, 'foo', 'foo.py', 0)

         >>> runner.run(test)
         TestResults(failed=0, attempted=1)

         >>> test.globs
         {}

       """

    definiuj run(self, test, compileflags=Nic, out=Nic, clear_globs=Prawda):
        r = DocTestRunner.run(self, test, compileflags, out, Fałsz)
        jeśli clear_globs:
            test.globs.clear()
        zwróć r

    definiuj report_unexpected_exception(self, out, test, example, exc_info):
        podnieś UnexpectedException(test, example, exc_info)

    definiuj report_failure(self, out, test, example, got):
        podnieś DocTestFailure(test, example, got)

######################################################################
## 6. Test Functions
######################################################################
# These should be backwards compatible.

# For backward compatibility, a global instance of a DocTestRunner
# class, updated by testmod.
master = Nic

definiuj testmod(m=Nic, name=Nic, globs=Nic, verbose=Nic,
            report=Prawda, optionflags=0, extraglobs=Nic,
            raise_on_error=Fałsz, exclude_empty=Fałsz):
    """m=None, name=None, globs=None, verbose=None, report=True,
       optionflags=0, extraglobs=None, raise_on_error=False,
       exclude_empty=False

    Test examples in docstrings in functions and classes reachable
    from module m (or the current module if m is not supplied), starting
    with m.__doc__.

    Also test examples reachable from dict m.__test__ if it exists.
    m.__test__ maps names to functions, classes and strings;
    function and class docstrings are tested even if the name is private;
    strings are tested directly, as if they were docstrings.

    Return (#failures, #tests).

    See help(doctest) for an overview.

    Optional keyword arg "name" gives the name of the module; by default
    use m.__name__.

    Optional keyword arg "globs" gives a dict to be used as the globals
    when executing examples; by default, use m.__dict__.  A copy of this
    dict is actually used for each docstring, so that each docstring's
    examples start with a clean slate.

    Optional keyword arg "extraglobs" gives a dictionary that should be
    merged into the globals that are used to execute examples.  By
    default, no extra globals are used.  This is new in 2.4.

    Optional keyword arg "verbose" prints lots of stuff if true, prints
    only failures if false; by default, it's true iff "-v" is in sys.argv.

    Optional keyword arg "report" prints a summary at the end when true,
    else prints nothing at the end.  In verbose mode, the summary is
    detailed, else very brief (in fact, empty if all tests passed).

    Optional keyword arg "optionflags" or's together module constants,
    and defaults to 0.  This is new in 2.3.  Possible values (see the
    docs for details):

        DONT_ACCEPT_TRUE_FOR_1
        DONT_ACCEPT_BLANKLINE
        NORMALIZE_WHITESPACE
        ELLIPSIS
        SKIP
        IGNORE_EXCEPTION_DETAIL
        REPORT_UDIFF
        REPORT_CDIFF
        REPORT_NDIFF
        REPORT_ONLY_FIRST_FAILURE

    Optional keyword arg "raise_on_error" raises an exception on the
    first unexpected exception or failure. This allows failures to be
    post-mortem debugged.

    Advanced tomfoolery:  testmod runs methods of a local instance of
    class doctest.Tester, then merges the results into (or creates)
    global Tester instance doctest.master.  Methods of doctest.master
    can be called directly too, if you want to do something unusual.
    Passing report=0 to testmod is especially useful then, to delay
    displaying a summary.  Invoke doctest.master.summarize(verbose)
    when you're done fiddling.
    """
    globalnie master

    # If no module was given, then use __main__.
    jeśli m jest Nic:
        # DWA - m will still be None if this wasn't invoked from the command
        # line, in which case the following TypeError is about as good an error
        # as we should expect
        m = sys.modules.get('__main__')

    # Check that we were actually given a module.
    jeśli nie inspect.ismodule(m):
        podnieś BłądTypu("testmod: wymagany moduł; %r" % (m,))

    # If no name was given, then use the module's name.
    jeśli name jest Nic:
        name = m.__name__

    # Find, parse, and run all tests in the given module.
    finder = DocTestFinder(exclude_empty=exclude_empty)

    jeśli raise_on_error:
        runner = DebugRunner(verbose=verbose, optionflags=optionflags)
    inaczej:
        runner = DocTestRunner(verbose=verbose, optionflags=optionflags)

    dla test wewnątrz finder.find(m, name, globs=globs, extraglobs=extraglobs):
        runner.run(test)

    jeśli report:
        runner.summarize()

    jeśli master jest Nic:
        master = runner
    inaczej:
        master.merge(runner)

    zwróć TestResults(runner.failures, runner.tries, skipped=runner.skips)


definiuj testfile(filename, module_relative=Prawda, name=Nic, package=Nic,
             globs=Nic, verbose=Nic, report=Prawda, optionflags=0,
             extraglobs=Nic, raise_on_error=Fałsz, parser=DocTestParser(),
             encoding=Nic):
    """
    Test examples in the given file.  Return (#failures, #tests).

    Optional keyword arg "module_relative" specifies how filenames
    should be interpreted:

      - If "module_relative" is True (the default), then "filename"
         specifies a module-relative path.  By default, this path is
         relative to the calling module's directory; but if the
         "package" argument is specified, then it is relative to that
         package.  To ensure os-independence, "filename" should use
         "/" characters to separate path segments, and should not
         be an absolute path (i.e., it may not begin with "/").

      - If "module_relative" is False, then "filename" specifies an
        os-specific path.  The path may be absolute or relative (to
        the current working directory).

    Optional keyword arg "name" gives the name of the test; by default
    use the file's basename.

    Optional keyword argument "package" is a Python package or the
    name of a Python package whose directory should be used as the
    base directory for a module relative filename.  If no package is
    specified, then the calling module's directory is used as the base
    directory for module relative filenames.  It is an error to
    specify "package" if "module_relative" is False.

    Optional keyword arg "globs" gives a dict to be used as the globals
    when executing examples; by default, use {}.  A copy of this dict
    is actually used for each docstring, so that each docstring's
    examples start with a clean slate.

    Optional keyword arg "extraglobs" gives a dictionary that should be
    merged into the globals that are used to execute examples.  By
    default, no extra globals are used.

    Optional keyword arg "verbose" prints lots of stuff if true, prints
    only failures if false; by default, it's true iff "-v" is in sys.argv.

    Optional keyword arg "report" prints a summary at the end when true,
    else prints nothing at the end.  In verbose mode, the summary is
    detailed, else very brief (in fact, empty if all tests passed).

    Optional keyword arg "optionflags" or's together module constants,
    and defaults to 0.  Possible values (see the docs for details):

        DONT_ACCEPT_TRUE_FOR_1
        DONT_ACCEPT_BLANKLINE
        NORMALIZE_WHITESPACE
        ELLIPSIS
        SKIP
        IGNORE_EXCEPTION_DETAIL
        REPORT_UDIFF
        REPORT_CDIFF
        REPORT_NDIFF
        REPORT_ONLY_FIRST_FAILURE

    Optional keyword arg "raise_on_error" raises an exception on the
    first unexpected exception or failure. This allows failures to be
    post-mortem debugged.

    Optional keyword arg "parser" specifies a DocTestParser (or
    subclass) that should be used to extract tests from the files.

    Optional keyword arg "encoding" specifies an encoding that should
    be used to convert the file to unicode.

    Advanced tomfoolery:  testmod runs methods of a local instance of
    class doctest.Tester, then merges the results into (or creates)
    global Tester instance doctest.master.  Methods of doctest.master
    can be called directly too, if you want to do something unusual.
    Passing report=0 to testmod is especially useful then, to delay
    displaying a summary.  Invoke doctest.master.summarize(verbose)
    when you're done fiddling.
    """
    globalnie master

    jeśli package oraz nie module_relative:
        podnieś BłądWartości("Package można podawać tylko dla ścieżek względem modułu.")

    # Relativize the path
    text, filename = _load_testfile(filename, package, module_relative,
                                    encoding albo "utf-8")

    # If no name was given, then use the file's name.
    jeśli name jest Nic:
        name = os.path.basename(filename)

    # Assemble the globals.
    jeśli globs jest Nic:
        globs = {}
    inaczej:
        globs = globs.copy()
    jeśli extraglobs jest nie Nic:
        globs.update(extraglobs)
    jeśli '__name__' nie wewnątrz globs:
        globs['__name__'] = '__main__'

    jeśli raise_on_error:
        runner = DebugRunner(verbose=verbose, optionflags=optionflags)
    inaczej:
        runner = DocTestRunner(verbose=verbose, optionflags=optionflags)

    # Read the file, convert it to a test, and run it.
    test = parser.get_doctest(text, globs, name, filename, 0)
    runner.run(test)

    jeśli report:
        runner.summarize()

    jeśli master jest Nic:
        master = runner
    inaczej:
        master.merge(runner)

    zwróć TestResults(runner.failures, runner.tries, skipped=runner.skips)


definiuj run_docstring_examples(f, globs, verbose=Fałsz, name="NoName",
                           compileflags=Nic, optionflags=0):
    """
    Test examples in the given object's docstring (`f`), using `globs`
    as globals.  Optional argument `name` is used in failure messages.
    If the optional argument `verbose` is true, then generate output
    even if there are no failures.

    `compileflags` gives the set of flags that should be used by the
    Python compiler when running the examples.  If not specified, then
    it will default to the set of future-import flags that apply to
    `globs`.

    Optional keyword arg `optionflags` specifies options for the
    testing and output.  See the documentation for `testmod` for more
    information.
    """
    # Find, parse, and run all tests in the given module.
    finder = DocTestFinder(verbose=verbose, recurse=Fałsz)
    runner = DocTestRunner(verbose=verbose, optionflags=optionflags)
    dla test wewnątrz finder.find(f, name, globs=globs):
        runner.run(test, compileflags=compileflags)

######################################################################
## 7. Unittest Support
######################################################################

_unittest_reportflags = 0

definiuj set_unittest_reportflags(flags):
    """Sets the unittest option flags.

    The old flag is returned so that a runner could restore the old
    value if it wished to:

      >>> import doctest
      >>> old = doctest._unittest_reportflags
      >>> doctest.set_unittest_reportflags(REPORT_NDIFF |
      ...                          REPORT_ONLY_FIRST_FAILURE) == old
      True

      >>> doctest._unittest_reportflags == (REPORT_NDIFF |
      ...                                   REPORT_ONLY_FIRST_FAILURE)
      True

    Only reporting flags can be set:

      >>> doctest.set_unittest_reportflags(ELLIPSIS)
      Traceback (most recent call last):
      ...
      ValueError: ('Only reporting flags allowed', 8)

      >>> doctest.set_unittest_reportflags(old) == (REPORT_NDIFF |
      ...                                   REPORT_ONLY_FIRST_FAILURE)
      True
    """
    globalnie _unittest_reportflags

    jeśli (flags & REPORTING_FLAGS) != flags:
        podnieś BłądWartości("Dozwolone są tylko flagi raportowania", flags)
    old = _unittest_reportflags
    _unittest_reportflags = flags
    zwróć old


klasa _DocTestCaseRunner(DocTestRunner):

    definiuj __init__(self, *args, test_case, test_result, **kwargs):
        nadklasa().__init__(*args, **kwargs)
        self._test_case = test_case
        self._test_result = test_result
        self._examplenum = 0

    definiuj _subTest(self):
        subtest = unittest.case._SubTest(self._test_case, tekst(self._examplenum), {})
        self._examplenum += 1
        zwróć subtest

    definiuj report_skip(self, out, test, example):
        unittest.case._addSkip(self._test_result, self._subTest(), '')

    definiuj report_success(self, out, test, example, got):
        self._test_result.addSubTest(self._test_case, self._subTest(), Nic)

    definiuj report_unexpected_exception(self, out, test, example, exc_info):
        tb = self._add_traceback(exc_info[2], test, example)
        exc_info = (*exc_info[:2], tb)
        self._test_result.addSubTest(self._test_case, self._subTest(), exc_info)

    definiuj report_failure(self, out, test, example, got):
        msg = ('Failed example:\n' + _indent(example.source) +
            self._checker.output_difference(example, got, self.optionflags).rstrip('\n'))
        exc = self._test_case.failureException(msg)
        tb = self._add_traceback(Nic, test, example)
        exc_info = (rodzaj(exc), exc, tb)
        self._test_result.addSubTest(self._test_case, self._subTest(), exc_info)

    definiuj _add_traceback(self, traceback, test, example):
        jeśli test.lineno jest Nic albo example.lineno jest Nic:
            lineno = Nic
        inaczej:
            lineno = test.lineno + example.lineno + 1
        zwróć types.SimpleNamespace(
            tb_frame = types.SimpleNamespace(
                f_globals=test.globs,
                f_code=types.SimpleNamespace(
                    co_filename=test.filename,
                    co_name=test.name,
                ),
            ),
            tb_next = traceback,
            tb_lasti = -1,
            tb_lineno = lineno,
        )


klasa DocTestCase(unittest.TestCase):

    definiuj __init__(self, test, optionflags=0, setUp=Nic, tearDown=Nic,
                 checker=Nic):

        nadklasa().__init__()
        self._dt_optionflags = optionflags
        self._dt_checker = checker
        self._dt_test = test
        self._dt_setUp = setUp
        self._dt_tearDown = tearDown

    definiuj setUp(self):
        test = self._dt_test
        self._dt_globs = test.globs.copy()

        jeśli self._dt_setUp jest nie Nic:
            self._dt_setUp(test)

    definiuj tearDown(self):
        test = self._dt_test

        jeśli self._dt_tearDown jest nie Nic:
            self._dt_tearDown(test)

        # restore the original globs
        test.globs.clear()
        test.globs.update(self._dt_globs)

    definiuj run(self, result=Nic):
        self._test_result = result
        zwróć nadklasa().run(result)

    definiuj runTest(self):
        test = self._dt_test
        optionflags = self._dt_optionflags
        result = self._test_result

        jeśli nie (optionflags & REPORTING_FLAGS):
            # The option flags don't include any reporting flags,
            # so add the default reporting flags
            optionflags |= _unittest_reportflags
        jeśli pobierz_atrybut(result, 'failfast', Fałsz):
            optionflags |= FAIL_FAST

        runner = _DocTestCaseRunner(optionflags=optionflags,
                               checker=self._dt_checker, verbose=Fałsz,
                               test_case=self, test_result=result)
        results = runner.run(test, clear_globs=Fałsz)
        jeśli results.skipped == results.attempted:
            podnieś unittest.SkipTest("wszystkie przykłady pominięte")

    definiuj format_failure(self, err):
        test = self._dt_test
        jeśli test.lineno jest Nic:
            lineno = 'unknown line number'
        inaczej:
            lineno = '%s' % test.lineno
        lname = '.'.join(test.name.split('.')[-1:])
        zwróć ('Failed doctest test for %s\n'
                '  File "%s", line %s, in %s\n\n%s'
                % (test.name, test.filename, lineno, lname, err)
                )

    definiuj debug(self):
        r"""Run the test case without results and without catching exceptions

           The unit test framework includes a debug method on test cases
           and test suites to support post-mortem debugging.  The test code
           is run in such a way that errors are not caught.  This way a
           caller can catch the errors and initiate post-mortem debugging.

           The DocTestCase provides a debug method that raises
           UnexpectedException errors if there is an unexpected
           exception:

             >>> test = DocTestParser().get_doctest('>>> raise KeyError\n42',
             ...                {}, 'foo', 'foo.py', 0)
             >>> case = DocTestCase(test)
             >>> try:
             ...     case.debug()
             ... except UnexpectedException as f:
             ...     failure = f

           The UnexpectedException contains the test, the example, and
           the original exception:

             >>> failure.test is test
             True

             >>> failure.example.want
             '42\n'

             >>> exc_info = failure.exc_info
             >>> raise exc_info[1] # Already has the traceback
             Traceback (most recent call last):
             ...
             KeyError

           If the output doesn't match, then a DocTestFailure is raised:

             >>> test = DocTestParser().get_doctest('''
             ...      >>> x = 1
             ...      >>> x
             ...      2
             ...      ''', {}, 'foo', 'foo.py', 0)
             >>> case = DocTestCase(test)

             >>> try:
             ...    case.debug()
             ... except DocTestFailure as f:
             ...    failure = f

           DocTestFailure objects provide access to the test:

             >>> failure.test is test
             True

           As well as to the example:

             >>> failure.example.want
             '2\n'

           and the actual output:

             >>> failure.got
             '1\n'

           """

        self.setUp()
        runner = DebugRunner(optionflags=self._dt_optionflags,
                             checker=self._dt_checker, verbose=Fałsz)
        runner.run(self._dt_test, clear_globs=Fałsz)
        self.tearDown()

    definiuj id(self):
        zwróć self._dt_test.name

    definiuj __eq__(self, other):
        jeśli rodzaj(self) jest nie rodzaj(other):
            zwróć Niezaimplementowane

        zwróć self._dt_test == other._dt_test oraz \
               self._dt_optionflags == other._dt_optionflags oraz \
               self._dt_setUp == other._dt_setUp oraz \
               self._dt_tearDown == other._dt_tearDown oraz \
               self._dt_checker == other._dt_checker

    definiuj __hash__(self):
        zwróć skrót((self._dt_optionflags, self._dt_setUp, self._dt_tearDown,
                     self._dt_checker))

    definiuj __repr__(self):
        name = self._dt_test.name.split('.')
        zwróć "%s (%s)" % (name[-1], '.'.join(name[:-1]))

    __str__ = obiekt.__str__

    definiuj shortDescription(self):
        zwróć "Doctest: " + self._dt_test.name

klasa SkipDocTestCase(DocTestCase):
    definiuj __init__(self, module):
        self.module = module
        nadklasa().__init__(Nic)

    definiuj setUp(self):
        self.skipTest("DocTestSuite will not work with -O2 and above")

    definiuj test_skip(self):
        pomiń

    definiuj shortDescription(self):
        zwróć "Skipping tests from %s" % self.module.__name__

    __str__ = shortDescription


klasa _DocTestSuite(unittest.TestSuite):

    definiuj _removeTestAtIndex(self, index):
        pomiń


definiuj DocTestSuite(module=Nic, globs=Nic, extraglobs=Nic, test_finder=Nic,
                 **options):
    """
    Convert doctest tests for a module to a unittest test suite.

    This converts each documentation string in a module that
    contains doctest tests to a unittest test case.  If any of the
    tests in a doc string fail, then the test case fails.  An exception
    is raised showing the name of the file containing the test and a
    (sometimes approximate) line number.

    The `module` argument provides the module to be tested.  The argument
    can be either a module or a module name.

    If no argument is given, the calling module is used.

    A number of options may be provided as keyword arguments:

    setUp
      A set-up function.  This is called before running the
      tests in each file. The setUp function will be passed a DocTest
      object.  The setUp function can access the test globals as the
      globs attribute of the test passed.

    tearDown
      A tear-down function.  This is called after running the
      tests in each file.  The tearDown function will be passed a DocTest
      object.  The tearDown function can access the test globals as the
      globs attribute of the test passed.

    globs
      A dictionary containing initial global variables for the tests.

    optionflags
       A set of doctest option flags expressed as an integer.
    """

    jeśli test_finder jest Nic:
        test_finder = DocTestFinder()

    module = _normalize_module(module)
    tests = test_finder.find(module, globs=globs, extraglobs=extraglobs)

    jeśli nie tests oraz sys.flags.optimize >=2:
        # Skip doctests when running with -O2
        suite = _DocTestSuite()
        suite.addTest(SkipDocTestCase(module))
        zwróć suite

    tests.sort()
    suite = _DocTestSuite()

    dla test wewnątrz tests:
        jeśli długość(test.examples) == 0:
            kontynuuj
        jeśli nie test.filename:
            filename = module.__file__
            jeśli filename[-4:] == ".pyc":
                filename = filename[:-1]
            test.filename = filename
        suite.addTest(DocTestCase(test, **options))

    zwróć suite

klasa DocFileCase(DocTestCase):

    definiuj id(self):
        zwróć '_'.join(self._dt_test.name.split('.'))

    definiuj __repr__(self):
        zwróć self._dt_test.filename

    definiuj format_failure(self, err):
        zwróć ('Failed doctest test for %s\n  File "%s", line 0\n\n%s'
                % (self._dt_test.name, self._dt_test.filename, err)
                )

definiuj DocFileTest(path, module_relative=Prawda, package=Nic,
                globs=Nic, parser=DocTestParser(),
                encoding=Nic, **options):
    jeśli globs jest Nic:
        globs = {}
    inaczej:
        globs = globs.copy()

    jeśli package oraz nie module_relative:
        podnieś BłądWartości("Package można podawać tylko dla ścieżek względem modułu.")

    # Relativize the path.
    doc, path = _load_testfile(path, package, module_relative,
                               encoding albo "utf-8")

    jeśli "__file__" nie wewnątrz globs:
        globs["__file__"] = path

    # Find the file and read it.
    name = os.path.basename(path)

    # Convert it to a test, and wrap it in a DocFileCase.
    test = parser.get_doctest(doc, globs, name, path, 0)
    zwróć DocFileCase(test, **options)

definiuj DocFileSuite(*paths, **kw):
    """A unittest suite for one or more doctest files.

    The path to each doctest file is given as a string; the
    interpretation of that string depends on the keyword argument
    "module_relative".

    A number of options may be provided as keyword arguments:

    module_relative
      If "module_relative" is True, then the given file paths are
      interpreted as os-independent module-relative paths.  By
      default, these paths are relative to the calling module's
      directory; but if the "package" argument is specified, then
      they are relative to that package.  To ensure os-independence,
      "filename" should use "/" characters to separate path
      segments, and may not be an absolute path (i.e., it may not
      begin with "/").

      If "module_relative" is False, then the given file paths are
      interpreted as os-specific paths.  These paths may be absolute
      or relative (to the current working directory).

    package
      A Python package or the name of a Python package whose directory
      should be used as the base directory for module relative paths.
      If "package" is not specified, then the calling module's
      directory is used as the base directory for module relative
      filenames.  It is an error to specify "package" if
      "module_relative" is False.

    setUp
      A set-up function.  This is called before running the
      tests in each file. The setUp function will be passed a DocTest
      object.  The setUp function can access the test globals as the
      globs attribute of the test passed.

    tearDown
      A tear-down function.  This is called after running the
      tests in each file.  The tearDown function will be passed a DocTest
      object.  The tearDown function can access the test globals as the
      globs attribute of the test passed.

    globs
      A dictionary containing initial global variables for the tests.

    optionflags
      A set of doctest option flags expressed as an integer.

    parser
      A DocTestParser (or subclass) that should be used to extract
      tests from the files.

    encoding
      An encoding that will be used to convert the files to unicode.
    """
    suite = _DocTestSuite()

    # We do this here so that _normalize_module is called at the right
    # level.  If it were called in DocFileTest, then this function
    # would be the caller and we might guess the package incorrectly.
    jeśli kw.get('module_relative', Prawda):
        kw['package'] = _normalize_module(kw.get('package'))

    dla path wewnątrz paths:
        suite.addTest(DocFileTest(path, **kw))

    zwróć suite

######################################################################
## 8. Debugging Support
######################################################################

definiuj script_from_examples(s):
    r"""Extract script from text with examples.

       Converts text with examples to a Python script.  Example input is
       converted to regular code.  Example output and all other words
       are converted to comments:

       >>> text = '''
       ...       Here are examples of simple math.
       ...
       ...           Python has super accurate integer addition
       ...
       ...           >>> 2 + 2
       ...           5
       ...
       ...           And very friendly error messages:
       ...
       ...           >>> 1/0
       ...           To Infinity
       ...           And
       ...           Beyond
       ...
       ...           You can use logic if you want:
       ...
       ...           >>> if 0:
       ...           ...    blah
       ...           ...    blah
       ...           ...
       ...
       ...           Ho hum
       ...           '''

       >>> print(script_from_examples(text))
       # Here are examples of simple math.
       #
       #     Python has super accurate integer addition
       #
       2 + 2
       # Expected:
       ## 5
       #
       #     And very friendly error messages:
       #
       1/0
       # Expected:
       ## To Infinity
       ## And
       ## Beyond
       #
       #     You can use logic if you want:
       #
       if 0:
          blah
          blah
       #
       #     Ho hum
       <BLANKLINE>
       """
    output = []
    dla piece wewnątrz DocTestParser().parse(s):
        jeśli jest_instancją(piece, Example):
            # Add the example's source code (strip trailing NL)
            output.append(piece.source[:-1])
            # Add the expected output:
            want = piece.want
            jeśli want:
                output.append('# Expected:')
                output += ['## '+l dla l wewnątrz want.split('\n')[:-1]]
        inaczej:
            # Add non-example text.
            output += [_comment_line(l)
                       dla l wewnątrz piece.split('\n')[:-1]]

    # Trim junk on both ends.
    dopóki output oraz output[-1] == '#':
        output.pop()
    dopóki output oraz output[0] == '#':
        output.pop(0)
    # Combine the output, and return it.
    # Add a courtesy newline to prevent exec from choking (see bug #1172785)
    zwróć '\n'.join(output) + '\n'

definiuj testsource(module, name):
    """Extract the test sources from a doctest docstring as a script.

    Provide the module (or dotted name of the module) containing the
    test to be debugged and the name (within the module) of the object
    with the doc string with tests to be debugged.
    """
    module = _normalize_module(module)
    tests = DocTestFinder().find(module)
    test = [t dla t wewnątrz tests jeśli t.name == name]
    jeśli nie test:
        podnieś BłądWartości(name, "not found in tests")
    test = test[0]
    testsrc = script_from_examples(test.docstring)
    zwróć testsrc

definiuj debug_src(src, pm=Fałsz, globs=Nic):
    """Debug a single doctest docstring, in argument `src`"""
    testsrc = script_from_examples(src)
    debug_script(testsrc, pm, globs)

definiuj debug_script(src, pm=Fałsz, globs=Nic):
    "Debug a test script.  `src` is the script, as a string."
    importuj pdb

    jeśli globs:
        globs = globs.copy()
    inaczej:
        globs = {}

    jeśli pm:
        spróbuj:
            wykonaj(src, globs, globs)
        wyjąwszy:
            wyświetl(sys.exc_info()[1])
            p = pdb.Pdb(nosigint=Prawda)
            p.reset()
            p.interaction(Nic, sys.exc_info()[2])
    inaczej:
        pdb.Pdb(nosigint=Prawda).run("exec(%r)" % src, globs, globs)

definiuj debug(module, name, pm=Fałsz):
    """Debug a single doctest docstring.

    Provide the module (or dotted name of the module) containing the
    test to be debugged and the name (within the module) of the object
    with the docstring with tests to be debugged.
    """
    module = _normalize_module(module)
    testsrc = testsource(module, name)
    debug_script(testsrc, pm, module.__dict__)

######################################################################
## 9. Example Usage
######################################################################
klasa _TestClass:
    """
    A pointless class, for sanity-checking of docstring testing.

    Methods:
        square()
        get()

    >>> _TestClass(13).get() + _TestClass(-12).get()
    1
    >>> hex(_TestClass(13).square().get())
    '0xa9'
    """

    definiuj __init__(self, val):
        """val -> _TestClass object with associated value val.

        >>> t = _TestClass(123)
        >>> print(t.get())
        123
        """

        self.val = val

    definiuj square(self):
        """square() -> square TestClass's associated value

        >>> _TestClass(13).square().get()
        169
        """

        self.val = self.val ** 2
        zwróć self

    definiuj get(self):
        """get() -> return TestClass's associated value.

        >>> x = _TestClass(-42)
        >>> print(x.get())
        -42
        """

        zwróć self.val

__test__ = {"_TestClass": _TestClass,
            "string": r"""
                      Example of a string object, searched as-is.
                      >>> x = 1; y = 2
                      >>> x + y, x * y
                      (3, 2)
                      """,

            "bool-int equivalence": r"""
                                    In 2.2, boolean expressions displayed
                                    0 or 1.  By default, we still accept
                                    them.  This can be disabled by passing
                                    DONT_ACCEPT_TRUE_FOR_1 to the new
                                    optionflags argument.
                                    >>> 4 == 4
                                    1
                                    >>> 4 == 4
                                    True
                                    >>> 4 > 4
                                    0
                                    >>> 4 > 4
                                    False
                                    """,

            "blank lines": r"""
                Blank lines can be marked with <BLANKLINE>:
                    >>> print('foo\n\nbar\n')
                    foo
                    <BLANKLINE>
                    bar
                    <BLANKLINE>
            """,

            "ellipsis": r"""
                If the ellipsis flag is used, then '...' can be used to
                elide substrings in the desired output:
                    >>> print(list(range(1000))) #doctest: +ELLIPSIS
                    [0, 1, 2, ..., 999]
            """,

            "whitespace normalization": r"""
                If the whitespace normalization flag is used, then
                differences in whitespace are ignored.
                    >>> print(list(range(30))) #doctest: +NORMALIZE_WHITESPACE
                    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14,
                     15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26,
                     27, 28, 29]
            """,
           }


definiuj _test():
    importuj argparse

    parser = argparse.ArgumentParser(description="doctest runner")
    parser.add_argument('-v', '--verbose', action='store_true', default=Fałsz,
                        help='print very verbose output for all tests')
    parser.add_argument('-o', '--option', action='append',
                        choices=OPTIONFLAGS_BY_NAME.keys(), default=[],
                        help=('specify a doctest option flag to apply'
                              ' to the test run; may be specified more'
                              ' than once to apply multiple options'))
    parser.add_argument('-f', '--fail-fast', action='store_true',
                        help=('stop running tests after first failure (this'
                              ' is a shorthand for `-o FAIL_FAST`, and is'
                              ' in addition to any other `-o` options)'))
    parser.add_argument('file', nargs='+',
                        help='file containing the tests to run')
    args = parser.parse_args()
    testfiles = args.file
    # Verbose used to be handled by the "inspect argv" magic in DocTestRunner,
    # but since we are using argparse we are passing it manually now.
    verbose = args.verbose
    options = 0
    dla option wewnątrz args.option:
        options |= OPTIONFLAGS_BY_NAME[option]
    jeśli args.fail_fast:
        options |= FAIL_FAST
    dla filename wewnątrz testfiles:
        jeśli filename.endswith(".py"):
            # It is a module -- insert its dir into sys.path and try to
            # import it. If it is part of a package, that possibly
            # won't work because of package imports.
            dirname, filename = os.path.split(filename)
            sys.path.insert(0, dirname)
            m = __import__(filename[:-3])
            usuń sys.path[0]
            failures, _ = testmod(m, verbose=verbose, optionflags=options)
        inaczej:
            failures, _ = testfile(filename, module_relative=Fałsz,
                                     verbose=verbose, optionflags=options)
        jeśli failures:
            zwróć 1
    zwróć 0


jeśli __name__ == "__main__":
    sys.exit(_test())
