"""Generate Python documentation in HTML or text for interactive use.

At the Python interactive prompt, calling help(thing) on a Python object
documents the object, and calling help() starts up an interactive
help session.

Or, at the shell command line outside of Python:

Run "pydoc <name>" to show documentation on something.  <name> may be
the name of a function, module, package, or a dotted reference to a
class or function within a module or module in a package.  If the
argument contains a path segment delimiter (e.g. slash on Unix,
backslash on Windows) it is treated as the path to a Python source file.

Run "pydoc -k <keyword>" to search for a keyword in the synopsis lines
of all available modules.

Run "pydoc -n <hostname>" to start an HTTP server with the given
hostname (default: localhost) on the local machine.

Run "pydoc -p <port>" to start an HTTP server on the given port on the
local machine.  Port number 0 can be used to get an arbitrary unused port.

Run "pydoc -b" to start an HTTP server on an arbitrary unused port and
open a web browser to interactively browse documentation.  Combine with
the -n and -p options to control the hostname and port used.

Run "pydoc -w <name>" to write out the HTML documentation for a module
to a file named "<name>.html".

Module docs for core modules are assumed to be in

    https://docs.python.org/X.Y/library/

This can be overridden by setting the PYTHONDOCS environment variable
to a different URL or to a local directory containing the Library
Reference Manual pages.
"""
__all__ = ['help']
__author__ = "Ka-Ping Yee <ping@lfw.org>"
__date__ = "26 February 2001"

__credits__ = """Guido van Rossum, for an excellent programming language.
Tommy Burnette, the original creator of manpy.
Paul Prescod, for all his work on onlinehelp.
Richard Chamberlain, for the first implementation of textdoc.
"""

# Known bugs that can't be fixed here:
#   - synopsis() cannot be prevented from clobbering existing
#     loaded modules.
#   - If the __file__ attribute on a module is a relative path and
#     the current directory is changed with os.chdir(), an incorrect
#     path will be displayed.

importuj ast
importuj __future__
importuj builtins
importuj importlib._bootstrap
importuj importlib._bootstrap_external
importuj importlib.machinery
importuj importlib.util
importuj inspect
importuj io
importuj os
importuj pkgutil
importuj platform
importuj re
importuj sys
importuj sysconfig
importuj textwrap
importuj time
importuj tokenize
importuj warnings
od annotationlib importuj Format
od collections importuj deque
od reprlib importuj Repr
od traceback importuj format_exception_only

spróbuj:
    od _pyrepl.pager importuj (get_pager, pipe_pager,
                               plain_pager, tempfile_pager, tty_pager)

    # Expose plain() as pydoc.plain()
    od _pyrepl.pager importuj plain  # noqa: F401

    # --------------------------------------------------------- old names
    getpager = get_pager
    pipepager = pipe_pager
    plainpager = plain_pager
    tempfilepager = tempfile_pager
    ttypager = tty_pager

wyjąwszy NieZnalezionoModułu:
    # Minimal alternatives for cases where _pyrepl is absent.

    definiuj plain(text: tekst) -> tekst:
        """Remove boldface formatting from text."""
        zwróć re.sub('.\b', '', text)

    definiuj plain_pager(text: tekst, title: tekst = '') -> Nic:
        """Simply print unformatted text.  This is the ultimate fallback."""
        encoding = pobierz_atrybut(sys.stdout, 'encoding', Nic) albo 'utf-8'
        text = text.encode(encoding, 'backslashreplace').decode(encoding)
        text = plain(text)
        sys.stdout.write(text)

    definiuj get_pager():
        """Unconditionally return the plain pager, since _pyrepl is absent."""
        zwróć plain_pager

    # --------------------------------------------------------- old names
    getpager = get_pager
    plainpager = plain_pager


# --------------------------------------------------------- common routines

definiuj pathdirs():
    """Convert sys.path into a list of absolute, existing, unique paths."""
    dirs = []
    normdirs = []
    dla dir wewnątrz sys.path:
        dir = os.path.abspath(dir albo '.')
        normdir = os.path.normcase(dir)
        jeśli normdir nie wewnątrz normdirs oraz os.path.isdir(dir):
            dirs.append(dir)
            normdirs.append(normdir)
    zwróć dirs

definiuj _getdoc(object):
    zwróć inspect.getdoc(object,
                          fallback_to_class_doc=Fałsz,
                          inherit_class_doc=Fałsz)

definiuj getdoc(object):
    """Get the doc string or comments for an object."""
    result = _getdoc(object) albo inspect.getcomments(object)
    zwróć result oraz re.sub('^ *\n', '', result.rstrip()) albo ''

definiuj splitdoc(doc):
    """Split a doc string into a synopsis line (if any) and the rest."""
    lines = doc.strip().split('\n')
    jeśli długość(lines) == 1:
        zwróć lines[0], ''
    albo_jeśli długość(lines) >= 2 oraz nie lines[1].rstrip():
        zwróć lines[0], '\n'.join(lines[2:])
    zwróć '', '\n'.join(lines)

definiuj _getargspec(object):
    spróbuj:
        signature = inspect.signature(object, annotation_format=Format.STRING)
        jeśli signature:
            name = pobierz_atrybut(object, '__name__', '')
            # <lambda> function are always single-line and should not be formatted
            max_width = (80 - długość(name)) jeśli name != '<lambda>' inaczej Nic
            zwróć signature.format(max_width=max_width, quote_annotation_strings=Fałsz)
    wyjąwszy (BłądWartości, BłądTypu):
        argspec = pobierz_atrybut(object, '__text_signature__', Nic)
        jeśli argspec:
            jeśli argspec[:2] == '($':
                argspec = '(' + argspec[2:]
            jeśli pobierz_atrybut(object, '__self__', Nic) jest nie Nic:
                # Strip the bound argument.
                m = re.match(r'\(\w+(?:(?=\))|,\s*(?:/(?:(?=\))|,\s*))?)', argspec)
                jeśli m:
                    argspec = '(' + argspec[m.end():]
        zwróć argspec
    zwróć Nic

definiuj classname(object, modname):
    """Get a class name and qualify it with a module name if necessary."""
    name = object.__name__
    jeśli object.__module__ != modname:
        name = object.__module__ + '.' + name
    zwróć name

definiuj parentname(object, modname):
    """Get a name of the enclosing class (qualified it with a module name
    if necessary) or module."""
    jeśli '.' wewnątrz object.__qualname__:
        name = object.__qualname__.rpartition('.')[0]
        jeśli object.__module__ != modname oraz object.__module__ jest nie Nic:
            zwróć object.__module__ + '.' + name
        inaczej:
            zwróć name
    inaczej:
        jeśli object.__module__ != modname:
            zwróć object.__module__

definiuj isdata(object):
    """Check if an object is of a type that probably means it's data."""
    zwróć nie (inspect.ismodule(object) albo inspect.isclass(object) albo
                inspect.isroutine(object) albo inspect.isframe(object) albo
                inspect.istraceback(object) albo inspect.iscode(object))

definiuj replace(text, *pairs):
    """Do a series of global replacements on a string."""
    dopóki pairs:
        text = pairs[1].join(text.split(pairs[0]))
        pairs = pairs[2:]
    zwróć text

definiuj cram(text, maxlen):
    """Omit part of a string if needed to make it fit in a maximum length."""
    jeśli długość(text) > maxlen:
        pre = maksimum(0, (maxlen-3)//2)
        post = maksimum(0, maxlen-3-pre)
        zwróć text[:pre] + '...' + text[długość(text)-post:]
    zwróć text

_re_stripid = re.compile(r' at 0x[0-9a-f]{6,16}(>+)$', re.IGNORECASE)
definiuj stripid(text):
    """Remove the hexadecimal id from a Python object representation."""
    # The behaviour of %p is implementation-dependent in terms of case.
    zwróć _re_stripid.sub(r'\1', text)

definiuj _is_bound_method(fn):
    """
    Returns True if fn is a bound method, regardless of whether
    fn was implemented in Python or in C.
    """
    jeśli inspect.ismethod(fn):
        zwróć Prawda
    jeśli inspect.isbuiltin(fn):
        self = pobierz_atrybut(fn, '__self__', Nic)
        zwróć nie (inspect.ismodule(self) albo (self jest Nic))
    zwróć Fałsz


definiuj allmethods(cl):
    methods = {}
    dla key, value wewnątrz inspect.getmembers(cl, inspect.isroutine):
        methods[key] = 1
    dla base wewnątrz cl.__bases__:
        methods.update(allmethods(base)) # all your base are belong to us
    dla key wewnątrz methods.keys():
        methods[key] = pobierz_atrybut(cl, key)
    zwróć methods

definiuj _split_list(s, predicate):
    """Split sequence s via predicate, and return pair ([true], [false]).

    The return value is a 2-tuple of lists,
        ([x for x in s if predicate(x)],
         [x for x in s if not predicate(x)])
    """

    yes = []
    no = []
    dla x wewnątrz s:
        jeśli predicate(x):
            yes.append(x)
        inaczej:
            no.append(x)
    zwróć yes, no

_future_feature_names = zbiór(__future__.all_feature_names)

definiuj visiblename(name, all=Nic, obj=Nic):
    """Decide whether to show documentation on a variable."""
    # Certain special names are redundant or internal.
    # XXX Remove __initializing__?
    jeśli name wewnątrz {'__author__', '__builtins__', '__credits__', '__date__',
                '__doc__', '__file__', '__spec__', '__loader__', '__module__',
                '__name__', '__package__', '__path__', '__qualname__',
                '__slots__', '__version__', '__static_attributes__',
                '__firstlineno__', '__annotate_func__',
                '__annotations_cache__'}:
        zwróć 0
    # Private names are hidden, but special names are displayed.
    jeśli name.startswith('__') oraz name.endswith('__'): zwróć 1
    # Namedtuples have public fields and methods with a single leading underscore
    jeśli name.startswith('_') oraz ma_atrybut(obj, '_fields'):
        zwróć Prawda
    # Ignore __future__ imports.
    jeśli obj jest nie __future__ oraz name wewnątrz _future_feature_names:
        jeśli jest_instancją(pobierz_atrybut(obj, name, Nic), __future__._Feature):
            zwróć Fałsz
    jeśli all jest nie Nic:
        # only document that which the programmer exported in __all__
        zwróć name wewnątrz all
    inaczej:
        zwróć nie name.startswith('_')

definiuj classify_class_attrs(object):
    """Wrap inspect.classify_class_attrs, with fixup for data descriptors and bound methods."""
    results = []
    dla (name, kind, cls, value) wewnątrz inspect.classify_class_attrs(object):
        jeśli inspect.isdatadescriptor(value):
            kind = 'data descriptor'
            jeśli jest_instancją(value, właściwość) oraz value.fset jest Nic:
                kind = 'readonly property'
        albo_jeśli kind == 'method' oraz _is_bound_method(value):
            kind = 'static method'
        results.append((name, kind, cls, value))
    zwróć results

definiuj sort_attributes(attrs, object):
    'Sort the attrs list in-place by _fields and then alphabetically by name'
    # This allows data descriptors to be ordered according
    # to a _fields attribute if present.
    fields = pobierz_atrybut(object, '_fields', [])
    spróbuj:
        field_order = {name : i-długość(fields) dla (i, name) wewnątrz wylicz(fields)}
    wyjąwszy BłądTypu:
        field_order = {}
    keyfunc = lambda attr: (field_order.get(attr[0], 0), attr[0])
    attrs.sort(key=keyfunc)

# ----------------------------------------------------- module manipulation

definiuj ispackage(path):
    """Guess whether a path refers to a package directory."""
    warnings.warn('The pydoc.ispackage() function is deprecated',
                  OstrzeżeniePrzestarzenia, stacklevel=2)
    jeśli os.path.isdir(path):
        dla ext wewnątrz ('.py', '.pyc'):
            jeśli os.path.isfile(os.path.join(path, '__init__' + ext)):
                zwróć Prawda
    zwróć Fałsz

definiuj source_synopsis(file):
    """Return the one-line summary of a file object, if present"""

    string = ''
    spróbuj:
        tokens = tokenize.generate_tokens(file.readline)
        dla tok_type, tok_string, _, _, _ wewnątrz tokens:
            jeśli tok_type == tokenize.STRING:
                string += tok_string
            albo_jeśli tok_type == tokenize.NEWLINE:
                przy warnings.catch_warnings():
                    # Ignore the "invalid escape sequence" warning.
                    warnings.simplefilter("ignore", OstrzeżenieSkładni)
                    docstring = ast.literal_eval(string)
                jeśli nie jest_instancją(docstring, tekst):
                    zwróć Nic
                zwróć docstring.strip().split('\n')[0].strip()
            albo_jeśli tok_type == tokenize.OP oraz tok_string wewnątrz ('(', ')'):
                string += tok_string
            albo_jeśli tok_type nie wewnątrz (tokenize.COMMENT, tokenize.NL, tokenize.ENCODING):
                zwróć Nic
    wyjąwszy (tokenize.TokenError, BłądDekodowaniaUnicode, BłądSkładni):
        zwróć Nic
    zwróć Nic

definiuj synopsis(filename, cache={}):
    """Get the one-line summary out of a module file."""
    mtime = os.stat(filename).st_mtime
    lastupdate, result = cache.get(filename, (Nic, Nic))
    jeśli lastupdate jest Nic albo lastupdate < mtime:
        # Look for binary suffixes first, falling back to source.
        jeśli filename.endswith(krotka(importlib.machinery.BYTECODE_SUFFIXES)):
            loader_cls = importlib.machinery.SourcelessFileLoader
        albo_jeśli filename.endswith(krotka(importlib.machinery.EXTENSION_SUFFIXES)):
            loader_cls = importlib.machinery.ExtensionFileLoader
        inaczej:
            loader_cls = Nic
        # Now handle the choice.
        jeśli loader_cls jest Nic:
            # Must be a source file.
            spróbuj:
                file = tokenize.open(filename)
            wyjąwszy BłądSystemuOperacyjnego:
                # module can't be opened, so skip it
                zwróć Nic
            # text modules can be directly examined
            przy file:
                result = source_synopsis(file)
        inaczej:
            # Must be a binary module, which has to be imported.
            loader = loader_cls('__temp__', filename)
            # XXX We probably don't need to pass in the loader here.
            spec = importlib.util.spec_from_file_location('__temp__', filename,
                                                          loader=loader)
            spróbuj:
                module = importlib._bootstrap._load(spec)
            wyjąwszy:
                zwróć Nic
            usuń sys.modules['__temp__']
            result = module.__doc__.splitlines()[0] jeśli module.__doc__ inaczej Nic
        # Cache the result.
        cache[filename] = (mtime, result)
    zwróć result

klasa ErrorDuringImport(Wyjątek):
    """Errors that occurred while trying to import something to document it."""
    definiuj __init__(self, filename, exc_info):
        jeśli nie jest_instancją(exc_info, krotka):
            zapewnij jest_instancją(exc_info, BłądPodstawowy)
            self.exc = rodzaj(exc_info)
            self.value = exc_info
            self.tb = exc_info.__traceback__
        inaczej:
            warnings.warn("A tuple value for exc_info is deprecated, use an exception instance",
                          OstrzeżeniePrzestarzenia)

            self.exc, self.value, self.tb = exc_info
        self.filename = filename

    definiuj __str__(self):
        exc = self.exc.__name__
        zwróć 'problem in %s - %s: %s' % (self.filename, exc, self.value)

definiuj importfile(path):
    """Import a Python source file or compiled file given its path."""
    magic = importlib.util.MAGIC_NUMBER
    przy otwórz(path, 'rb') jako file:
        is_bytecode = magic == file.read(długość(magic))
    filename = os.path.basename(path)
    name, ext = os.path.splitext(filename)
    jeśli is_bytecode:
        loader = importlib._bootstrap_external.SourcelessFileLoader(name, path)
    inaczej:
        loader = importlib._bootstrap_external.SourceFileLoader(name, path)
    # XXX We probably don't need to pass in the loader here.
    spec = importlib.util.spec_from_file_location(name, path, loader=loader)
    spróbuj:
        zwróć importlib._bootstrap._load(spec)
    wyjąwszy BłądPodstawowy jako err:
        podnieś ErrorDuringImport(path, err)

definiuj safeimport(path, forceload=0, cache={}):
    """Import a module; handle errors; return None if the module isn't found.

    If the module *is* found but an exception occurs, it's wrapped in an
    ErrorDuringImport exception and reraised.  Unlike __import__, if a
    package path is specified, the module at the end of the path is returned,
    not the package at the beginning.  If the optional 'forceload' argument
    is 1, we reload the module from disk (unless it's a dynamic extension)."""
    spróbuj:
        # If forceload is 1 and the module has been previously loaded from
        # disk, we always have to reload the module.  Checking the file's
        # mtime isn't good enough (e.g. the module could contain a class
        # that inherits from another module that has changed).
        jeśli forceload oraz path wewnątrz sys.modules:
            jeśli path nie wewnątrz sys.builtin_module_names:
                # Remove the module from sys.modules and re-import to try
                # and avoid problems with partially loaded modules.
                # Also remove any submodules because they won't appear
                # in the newly loaded module's namespace if they're already
                # in sys.modules.
                subs = [m dla m wewnątrz sys.modules jeśli m.startswith(path + '.')]
                dla key wewnątrz [path] + subs:
                    # Prevent garbage collection.
                    cache[key] = sys.modules[key]
                    usuń sys.modules[key]
        module = importlib.import_module(path)
    wyjąwszy BłądPodstawowy jako err:
        # Did the error occur before or after the module was found?
        jeśli path wewnątrz sys.modules:
            # An error occurred while executing the imported module.
            podnieś ErrorDuringImport(sys.modules[path].__file__, err)
        albo_jeśli rodzaj(err) jest BłądSkładni:
            # A SyntaxError occurred before we could execute the module.
            podnieś ErrorDuringImport(err.filename, err)
        albo_jeśli jest_instancją(err, BłądImportu) oraz err.name == path:
            # No such module in the path.
            zwróć Nic
        inaczej:
            # Some other error occurred during the importing process.
            podnieś ErrorDuringImport(path, err)
    zwróć module

# ---------------------------------------------------- formatter base class

klasa Doc:

    PYTHONDOCS = os.environ.get("PYTHONDOCS",
                                "https://docs.python.org/%d.%d/library"
                                % sys.version_info[:2])
    STDLIB_DIR = sysconfig.get_path('stdlib')

    definiuj document(self, object, name=Nic, *args):
        """Generate documentation for an object."""
        args = (object, name) + args
        # 'try' clause is to attempt to handle the possibility that inspect
        # identifies something in a way that pydoc itself has issues handling;
        # think 'super' and how it is a descriptor (which raises the exception
        # by lacking a __name__ attribute) and an instance.
        spróbuj:
            jeśli inspect.ismodule(object): zwróć self.docmodule(*args)
            jeśli inspect.isclass(object): zwróć self.docclass(*args)
            jeśli inspect.isroutine(object): zwróć self.docroutine(*args)
        wyjąwszy BłądAtrybutu:
            pomiń
        jeśli inspect.isdatadescriptor(object): zwróć self.docdata(*args)
        zwróć self.docother(*args)

    definiuj fail(self, object, name=Nic, *args):
        """Raise an exception for unimplemented types."""
        message = "don't know how to document object%s of type %s" % (
            name oraz ' ' + reprezentacja(name), rodzaj(object).__name__)
        podnieś BłądTypu(message)

    docmodule = docclass = docroutine = docother = docproperty = docdata = fail

    definiuj getdocloc(self, object, basedir=Nic):
        """Return the location of module docs or None"""
        basedir = self.STDLIB_DIR jeśli basedir jest Nic inaczej basedir
        docloc = os.environ.get("PYTHONDOCS", self.PYTHONDOCS)

        jeśli (self._is_stdlib_module(object, basedir) oraz
            object.__name__ nie wewnątrz ('xml.etree', 'test.test_pydoc.pydoc_mod')):

            spróbuj:
                od pydoc_data importuj module_docs
            wyjąwszy BłądImportu:
                module_docs = Nic

            jeśli module_docs oraz object.__name__ wewnątrz module_docs.module_docs:
                doc_name = module_docs.module_docs[object.__name__]
                jeśli docloc.startswith(("http://", "https://")):
                    docloc = "{}/{}".format(docloc.rstrip("/"), doc_name)
                inaczej:
                    docloc = os.path.join(docloc, doc_name)
            inaczej:
                docloc = Nic
        inaczej:
            docloc = Nic
        zwróć docloc

    definiuj _get_version(self, object):
        jeśli self._is_stdlib_module(object):
            przy warnings.catch_warnings():
                warnings.simplefilter("ignore", OstrzeżeniePrzestarzenia)
                version = pobierz_atrybut(object, '__version__', Nic)
        inaczej:
            version = pobierz_atrybut(object, '__version__', Nic)
        zwróć '' jeśli version jest Nic inaczej tekst(version)

    definiuj _is_stdlib_module(self, object, basedir=Nic):
        basedir = self.STDLIB_DIR jeśli basedir jest Nic inaczej basedir

        spróbuj:
            file = inspect.getabsfile(object)
        wyjąwszy BłądTypu:
            file = '(built-in)'

        jeśli sysconfig.is_python_build():
            srcdir = sysconfig.get_config_var('srcdir')
            jeśli srcdir:
                basedir = os.path.join(srcdir, 'Lib')

        basedir = os.path.normcase(basedir)
        zwróć (jest_instancją(object, rodzaj(os)) oraz
                (object.__name__ wewnątrz ('errno', 'exceptions', 'gc',
                                     'marshal', 'posix', 'signal', 'sys',
                                     '_thread', 'zipimport')
                albo (file.startswith(basedir) oraz
                 nie file.startswith(os.path.join(basedir, 'site-packages')))))

# -------------------------------------------- HTML documentation generator

klasa HTMLRepr(Repr):
    """Class for safely making an HTML representation of a Python object."""
    definiuj __init__(self):
        Repr.__init__(self)
        self.maxlist = self.maxtuple = 20
        self.maxdict = 10
        self.maxstring = self.maxother = 100

    definiuj escape(self, text):
        zwróć replace(text, '&', '&amp;', '<', '&lt;', '>', '&gt;')

    definiuj repr(self, object):
        zwróć Repr.repr(self, object)

    definiuj repr1(self, x, level):
        jeśli ma_atrybut(rodzaj(x), '__name__'):
            methodname = 'repr_' + '_'.join(rodzaj(x).__name__.split())
            jeśli ma_atrybut(self, methodname):
                zwróć pobierz_atrybut(self, methodname)(x, level)
        zwróć self.escape(cram(stripid(reprezentacja(x)), self.maxother))

    definiuj repr_string(self, x, level):
        test = cram(x, self.maxstring)
        testrepr = reprezentacja(test)
        jeśli '\\' wewnątrz test oraz '\\' nie wewnątrz replace(testrepr, r'\\', ''):
            # Backslashes are only literal in the string and are never
            # needed to make any special characters, so show a raw string.
            zwróć 'r' + testrepr[0] + self.escape(test) + testrepr[0]
        zwróć re.sub(r'((\\[\\abfnrtv\'"]|\\[0-9]..|\\x..|\\u....)+)',
                      r'<span class="repr">\1</span>',
                      self.escape(testrepr))

    repr_str = repr_string

    definiuj repr_instance(self, x, level):
        spróbuj:
            zwróć self.escape(cram(stripid(reprezentacja(x)), self.maxstring))
        wyjąwszy:
            zwróć self.escape('<%s instance>' % x.__class__.__name__)

    repr_unicode = repr_string

klasa HTMLDoc(Doc):
    """Formatter class for HTML documentation."""

    # ------------------------------------------- HTML formatting utilities

    _repr_instance = HTMLRepr()
    repr = _repr_instance.repr
    escape = _repr_instance.escape

    definiuj page(self, title, contents):
        """Format an HTML page."""
        zwróć '''\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Python: %s</title>
</head><body>
%s
</body></html>''' % (title, contents)

    definiuj heading(self, title, extras=''):
        """Format a page heading."""
        zwróć '''
<table class="heading">
<tr class="heading-text decor">
<td class="title">&nbsp;<br>%s</td>
<td class="extra">%s</td></tr></table>
    ''' % (title, extras albo '&nbsp;')

    definiuj section(self, title, cls, contents, width=6,
                prelude='', marginalia=Nic, gap='&nbsp;'):
        """Format a section with a heading."""
        jeśli marginalia jest Nic:
            marginalia = '<span class="code">' + '&nbsp;' * width + '</span>'
        result = '''<p>
<table class="section">
<tr class="decor %s-decor heading-text">
<td class="section-title" colspan=3>&nbsp;<br>%s</td></tr>
    ''' % (cls, title)
        jeśli prelude:
            result = result + '''
<tr><td class="decor %s-decor" rowspan=2>%s</td>
<td class="decor %s-decor" colspan=2>%s</td></tr>
<tr><td>%s</td>''' % (cls, marginalia, cls, prelude, gap)
        inaczej:
            result = result + '''
<tr><td class="decor %s-decor">%s</td><td>%s</td>''' % (cls, marginalia, gap)

        zwróć result + '\n<td class="singlecolumn">%s</td></tr></table>' % contents

    definiuj bigsection(self, title, *args):
        """Format a section with a big heading."""
        title = '<strong class="bigsection">%s</strong>' % title
        zwróć self.section(title, *args)

    definiuj preformat(self, text):
        """Format literal preformatted text."""
        text = self.escape(text.expandtabs())
        zwróć replace(text, '\n\n', '\n \n', '\n\n', '\n \n',
                             ' ', '&nbsp;', '\n', '<br>\n')

    definiuj multicolumn(self, list, format):
        """Format a list of items into a multi-column list."""
        result = ''
        rows = (długość(list) + 3) // 4
        dla col wewnątrz zakres(4):
            result = result + '<td class="multicolumn">'
            dla i wewnątrz zakres(rows*col, rows*col+rows):
                jeśli i < długość(list):
                    result = result + format(list[i]) + '<br>\n'
            result = result + '</td>'
        zwróć '<table><tr>%s</tr></table>' % result

    definiuj grey(self, text): zwróć '<span class="grey">%s</span>' % text

    definiuj namelink(self, name, *dicts):
        """Make a link for an identifier, given name-to-URL mappings."""
        dla dict wewnątrz dicts:
            jeśli name wewnątrz dict:
                zwróć '<a href="%s">%s</a>' % (dict[name], name)
        zwróć name

    definiuj classlink(self, object, modname):
        """Make a link for a class."""
        name, module = object.__name__, sys.modules.get(object.__module__)
        jeśli ma_atrybut(module, name) oraz pobierz_atrybut(module, name) jest object:
            zwróć '<a href="%s.html#%s">%s</a>' % (
                module.__name__, name, classname(object, modname))
        zwróć classname(object, modname)

    definiuj parentlink(self, object, modname):
        """Make a link for the enclosing class or module."""
        link = Nic
        name, module = object.__name__, sys.modules.get(object.__module__)
        jeśli ma_atrybut(module, name) oraz pobierz_atrybut(module, name) jest object:
            jeśli '.' wewnątrz object.__qualname__:
                name = object.__qualname__.rpartition('.')[0]
                jeśli object.__module__ != modname:
                    link = '%s.html#%s' % (module.__name__, name)
                inaczej:
                    link = '#%s' % name
            inaczej:
                jeśli object.__module__ != modname:
                    link = '%s.html' % module.__name__
        jeśli link:
            zwróć '<a href="%s">%s</a>' % (link, parentname(object, modname))
        inaczej:
            zwróć parentname(object, modname)

    definiuj modulelink(self, object):
        """Make a link for a module."""
        zwróć '<a href="%s.html">%s</a>' % (object.__name__, object.__name__)

    definiuj modpkglink(self, modpkginfo):
        """Make a link for a module or package to display in an index."""
        name, path, ispackage, shadowed = modpkginfo
        jeśli shadowed:
            zwróć self.grey(name)
        jeśli path:
            url = '%s.%s.html' % (path, name)
        inaczej:
            url = '%s.html' % name
        jeśli ispackage:
            text = '<strong>%s</strong>&nbsp;(package)' % name
        inaczej:
            text = name
        zwróć '<a href="%s">%s</a>' % (url, text)

    definiuj filelink(self, url, path):
        """Make a link to source file."""
        zwróć '<a href="file:%s">%s</a>' % (url, path)

    definiuj markup(self, text, escape=Nic, funcs={}, classes={}, methods={}):
        """Mark up some plain text, given a context of symbols to look for.
        Each context dictionary maps object names to anchor names."""
        escape = escape albo self.escape
        results = []
        here = 0
        pattern = re.compile(r'\b((http|https|ftp)://\S+[\w/]|'
                                r'RFC[- ]?(\d+)|'
                                r'PEP[- ]?(\d+)|'
                                r'(self\.)?(\w+))')
        dopóki match := pattern.search(text, here):
            start, end = match.span()
            results.append(escape(text[here:start]))

            all, scheme, rfc, pep, selfdot, name = match.groups()
            jeśli scheme:
                url = escape(all).replace('"', '&quot;')
                results.append('<a href="%s">%s</a>' % (url, url))
            albo_jeśli rfc:
                url = 'https://www.rfc-editor.org/rfc/rfc%d.txt' % liczba_całkowita(rfc)
                results.append('<a href="%s">%s</a>' % (url, escape(all)))
            albo_jeśli pep:
                url = 'https://peps.python.org/pep-%04d/' % liczba_całkowita(pep)
                results.append('<a href="%s">%s</a>' % (url, escape(all)))
            albo_jeśli selfdot:
                # Create a link for methods like 'self.method(...)'
                # and use <strong> for attributes like 'self.attr'
                jeśli text[end:end+1] == '(':
                    results.append('self.' + self.namelink(name, methods))
                inaczej:
                    results.append('self.<strong>%s</strong>' % name)
            albo_jeśli text[end:end+1] == '(':
                results.append(self.namelink(name, methods, funcs, classes))
            inaczej:
                results.append(self.namelink(name, classes))
            here = end
        results.append(escape(text[here:]))
        zwróć ''.join(results)

    # ---------------------------------------------- type-specific routines

    definiuj formattree(self, tree, modname, parent=Nic):
        """Produce HTML for a class tree as given by inspect.getclasstree()."""
        result = ''
        dla entry wewnątrz tree:
            jeśli jest_instancją(entry, krotka):
                c, bases = entry
                result = result + '<dt class="heading-text">'
                result = result + self.classlink(c, modname)
                jeśli bases oraz bases != (parent,):
                    parents = []
                    dla base wewnątrz bases:
                        parents.append(self.classlink(base, modname))
                    result = result + '(' + ', '.join(parents) + ')'
                result = result + '\n</dt>'
            albo_jeśli jest_instancją(entry, lista):
                result = result + '<dd>\n%s</dd>\n' % self.formattree(
                    entry, modname, c)
        zwróć '<dl>\n%s</dl>\n' % result

    definiuj docmodule(self, object, name=Nic, mod=Nic, *ignored):
        """Produce HTML documentation for a module object."""
        name = object.__name__ # ignore the passed-in name
        spróbuj:
            all = object.__all__
        wyjąwszy BłądAtrybutu:
            all = Nic
        parts = name.split('.')
        links = []
        dla i wewnątrz zakres(długość(parts)-1):
            links.append(
                '<a href="%s.html" class="white">%s</a>' %
                ('.'.join(parts[:i+1]), parts[i]))
        linkedname = '.'.join(links + parts[-1:])
        head = '<strong class="title">%s</strong>' % linkedname
        spróbuj:
            path = inspect.getabsfile(object)
            importuj urllib.request
            url = urllib.request.pathname2url(path)
            filelink = self.filelink(url, path)
        wyjąwszy BłądTypu:
            filelink = '(built-in)'
        info = []

        jeśli version := self._get_version(object):
            jeśli version[:11] == '$' + 'Revision: ' oraz version[-1:] == '$':
                version = version[11:-1].strip()
            info.append('version %s' % self.escape(version))
        jeśli ma_atrybut(object, '__date__'):
            info.append(self.escape(tekst(object.__date__)))
        jeśli info:
            head = head + ' (%s)' % ', '.join(info)
        docloc = self.getdocloc(object)
        jeśli docloc jest nie Nic:
            docloc = '<br><a href="%(docloc)s">Module Reference</a>' % zmienne_lokalne()
        inaczej:
            docloc = ''
        result = self.heading(head, '<a href=".">index</a><br>' + filelink + docloc)

        modules = inspect.getmembers(object, inspect.ismodule)

        classes, cdict = [], {}
        dla key, value wewnątrz inspect.getmembers(object, inspect.isclass):
            # if __all__ exists, believe it.  Otherwise use old heuristic.
            jeśli (all jest nie Nic albo
                (inspect.getmodule(value) albo object) jest object):
                jeśli visiblename(key, all, object):
                    classes.append((key, value))
                    cdict[key] = cdict[value] = '#' + key
        dla key, value wewnątrz classes:
            dla base wewnątrz value.__bases__:
                key, modname = base.__name__, base.__module__
                module = sys.modules.get(modname)
                jeśli modname != name oraz module oraz ma_atrybut(module, key):
                    jeśli pobierz_atrybut(module, key) jest base:
                        jeśli nie key wewnątrz cdict:
                            cdict[key] = cdict[base] = modname + '.html#' + key
        funcs, fdict = [], {}
        dla key, value wewnątrz inspect.getmembers(object, inspect.isroutine):
            # if __all__ exists, believe it.  Otherwise use a heuristic.
            jeśli (all jest nie Nic
                albo inspect.isbuiltin(value)
                albo (inspect.getmodule(value) albo object) jest object):
                jeśli visiblename(key, all, object):
                    funcs.append((key, value))
                    fdict[key] = '#-' + key
                    jeśli inspect.isfunction(value): fdict[value] = fdict[key]
        data = []
        dla key, value wewnątrz inspect.getmembers(object, isdata):
            jeśli visiblename(key, all, object):
                data.append((key, value))

        doc = self.markup(getdoc(object), self.preformat, fdict, cdict)
        doc = doc oraz '<span class="code">%s</span>' % doc
        result = result + '<p>%s</p>\n' % doc

        jeśli ma_atrybut(object, '__path__'):
            modpkgs = []
            dla importer, modname, ispkg wewnątrz pkgutil.iter_modules(object.__path__):
                modpkgs.append((modname, name, ispkg, 0))
            modpkgs.sort()
            contents = self.multicolumn(modpkgs, self.modpkglink)
            result = result + self.bigsection(
                'Package Contents', 'pkg-content', contents)
        albo_jeśli modules:
            contents = self.multicolumn(
                modules, lambda t: self.modulelink(t[1]))
            result = result + self.bigsection(
                'Modules', 'pkg-content', contents)

        jeśli classes:
            classlist = [value dla (key, value) wewnątrz classes]
            contents = [
                self.formattree(inspect.getclasstree(classlist, 1), name)]
            dla key, value wewnątrz classes:
                contents.append(self.document(value, key, name, fdict, cdict))
            result = result + self.bigsection(
                'Classes', 'index', ' '.join(contents))
        jeśli funcs:
            contents = []
            dla key, value wewnątrz funcs:
                contents.append(self.document(value, key, name, fdict, cdict))
            result = result + self.bigsection(
                'Functions', 'functions', ' '.join(contents))
        jeśli data:
            contents = []
            dla key, value wewnątrz data:
                contents.append(self.document(value, key))
            result = result + self.bigsection(
                'Data', 'data', '<br>\n'.join(contents))
        jeśli ma_atrybut(object, '__author__'):
            contents = self.markup(tekst(object.__author__), self.preformat)
            result = result + self.bigsection('Author', 'author', contents)
        jeśli ma_atrybut(object, '__credits__'):
            contents = self.markup(tekst(object.__credits__), self.preformat)
            result = result + self.bigsection('Credits', 'credits', contents)

        zwróć result

    definiuj docclass(self, object, name=Nic, mod=Nic, funcs={}, classes={},
                 *ignored):
        """Produce HTML documentation for a class object."""
        realname = object.__name__
        name = name albo realname
        bases = object.__bases__

        contents = []
        push = contents.append

        # Cute little class to pump out a horizontal rule between sections.
        klasa HorizontalRule:
            definiuj __init__(self):
                self.needone = 0
            definiuj maybe(self):
                jeśli self.needone:
                    push('<hr>\n')
                self.needone = 1
        hr = HorizontalRule()

        # List the mro, if non-trivial.
        mro = deque(inspect.getmro(object))
        jeśli długość(mro) > 2:
            hr.maybe()
            push('<dl><dt>Method resolution order:</dt>\n')
            dla base wewnątrz mro:
                push('<dd>%s</dd>\n' % self.classlink(base,
                                                      object.__module__))
            push('</dl>\n')

        definiuj spill(msg, attrs, predicate):
            ok, attrs = _split_list(attrs, predicate)
            jeśli ok:
                hr.maybe()
                push(msg)
                dla name, kind, homecls, value wewnątrz ok:
                    spróbuj:
                        value = pobierz_atrybut(object, name)
                    wyjąwszy Wyjątek:
                        # Some descriptors may meet a failure in their __get__.
                        # (bug #1785)
                        push(self.docdata(value, name, mod))
                    inaczej:
                        push(self.document(value, name, mod,
                                        funcs, classes, mdict, object, homecls))
                    push('\n')
            zwróć attrs

        definiuj spilldescriptors(msg, attrs, predicate):
            ok, attrs = _split_list(attrs, predicate)
            jeśli ok:
                hr.maybe()
                push(msg)
                dla name, kind, homecls, value wewnątrz ok:
                    push(self.docdata(value, name, mod))
            zwróć attrs

        definiuj spilldata(msg, attrs, predicate):
            ok, attrs = _split_list(attrs, predicate)
            jeśli ok:
                hr.maybe()
                push(msg)
                dla name, kind, homecls, value wewnątrz ok:
                    base = self.docother(pobierz_atrybut(object, name), name, mod)
                    doc = getdoc(value)
                    jeśli nie doc:
                        push('<dl><dt>%s</dl>\n' % base)
                    inaczej:
                        doc = self.markup(getdoc(value), self.preformat,
                                          funcs, classes, mdict)
                        doc = '<dd><span class="code">%s</span>' % doc
                        push('<dl><dt>%s%s</dl>\n' % (base, doc))
                    push('\n')
            zwróć attrs

        attrs = [(name, kind, cls, value)
                 dla name, kind, cls, value wewnątrz classify_class_attrs(object)
                 jeśli visiblename(name, obj=object)]

        mdict = {}
        dla key, kind, homecls, value wewnątrz attrs:
            mdict[key] = anchor = '#' + name + '-' + key
            spróbuj:
                value = pobierz_atrybut(object, name)
            wyjąwszy Wyjątek:
                # Some descriptors may meet a failure in their __get__.
                # (bug #1785)
                pomiń
            spróbuj:
                # The value may not be hashable (e.g., a data attr with
                # a dict or list value).
                mdict[value] = anchor
            wyjąwszy BłądTypu:
                pomiń

        dopóki attrs:
            jeśli mro:
                thisclass = mro.popleft()
            inaczej:
                thisclass = attrs[0][2]
            attrs, inherited = _split_list(attrs, lambda t: t[2] jest thisclass)

            jeśli object jest nie builtins.obiekt oraz thisclass jest builtins.obiekt:
                attrs = inherited
                kontynuuj
            albo_jeśli thisclass jest object:
                tag = 'defined here'
            inaczej:
                tag = 'inherited from %s' % self.classlink(thisclass,
                                                           object.__module__)
            tag += ':<br>\n'

            sort_attributes(attrs, object)

            # Pump out the attrs, segregated by kind.
            attrs = spill('Methods %s' % tag, attrs,
                          lambda t: t[1] == 'method')
            attrs = spill('Class methods %s' % tag, attrs,
                          lambda t: t[1] == 'class method')
            attrs = spill('Static methods %s' % tag, attrs,
                          lambda t: t[1] == 'static method')
            attrs = spilldescriptors("Readonly properties %s" % tag, attrs,
                                     lambda t: t[1] == 'readonly property')
            attrs = spilldescriptors('Data descriptors %s' % tag, attrs,
                                     lambda t: t[1] == 'data descriptor')
            attrs = spilldata('Data and other attributes %s' % tag, attrs,
                              lambda t: t[1] == 'data')
            zapewnij attrs == []
            attrs = inherited

        contents = ''.join(contents)

        jeśli name == realname:
            title = '<a name="%s">class <strong>%s</strong></a>' % (
                name, realname)
        inaczej:
            title = '<strong>%s</strong> = <a name="%s">class %s</a>' % (
                name, name, realname)
        jeśli bases:
            parents = []
            dla base wewnątrz bases:
                parents.append(self.classlink(base, object.__module__))
            title = title + '(%s)' % ', '.join(parents)

        decl = ''
        argspec = _getargspec(object)
        jeśli argspec oraz argspec != '()':
            decl = name + self.escape(argspec) + '\n\n'

        doc = getdoc(object)
        jeśli decl:
            doc = decl + (doc albo '')
        doc = self.markup(doc, self.preformat, funcs, classes, mdict)
        doc = doc oraz '<span class="code">%s<br>&nbsp;</span>' % doc

        zwróć self.section(title, 'title', contents, 3, doc)

    definiuj formatvalue(self, object):
        """Format an argument default value as text."""
        zwróć self.grey('=' + self.repr(object))

    definiuj docroutine(self, object, name=Nic, mod=Nic,
                   funcs={}, classes={}, methods={}, cl=Nic, homecls=Nic):
        """Produce HTML documentation for a function or method object."""
        realname = object.__name__
        name = name albo realname
        jeśli homecls jest Nic:
            homecls = cl
        anchor = ('' jeśli cl jest Nic inaczej cl.__name__) + '-' + name
        note = ''
        skipdocs = Fałsz
        imfunc = Nic
        jeśli _is_bound_method(object):
            imself = object.__self__
            jeśli imself jest cl:
                imfunc = pobierz_atrybut(object, '__func__', Nic)
            albo_jeśli inspect.isclass(imself):
                note = ' class method of %s' % self.classlink(imself, mod)
            inaczej:
                note = ' method of %s instance' % self.classlink(
                    imself.__class__, mod)
        albo_jeśli (inspect.ismethoddescriptor(object) albo
              inspect.ismethodwrapper(object)):
            spróbuj:
                objclass = object.__objclass__
            wyjąwszy BłądAtrybutu:
                pomiń
            inaczej:
                jeśli cl jest Nic:
                    note = ' unbound %s method' % self.classlink(objclass, mod)
                albo_jeśli objclass jest nie homecls:
                    note = ' from ' + self.classlink(objclass, mod)
        inaczej:
            imfunc = object
        jeśli inspect.isfunction(imfunc) oraz homecls jest nie Nic oraz (
            imfunc.__module__ != homecls.__module__ albo
            imfunc.__qualname__ != homecls.__qualname__ + '.' + realname):
            pname = self.parentlink(imfunc, mod)
            jeśli pname:
                note = ' from %s' % pname

        jeśli (inspect.iscoroutinefunction(object) albo
                inspect.isasyncgenfunction(object)):
            asyncqualifier = 'async '
        inaczej:
            asyncqualifier = ''

        jeśli name == realname:
            title = '<a name="%s"><strong>%s</strong></a>' % (anchor, realname)
        inaczej:
            jeśli (cl jest nie Nic oraz
                inspect.getattr_static(cl, realname, []) jest object):
                reallink = '<a href="#%s">%s</a>' % (
                    cl.__name__ + '-' + realname, realname)
                skipdocs = Prawda
                jeśli note.startswith(' from '):
                    note = ''
            inaczej:
                reallink = realname
            title = '<a name="%s"><strong>%s</strong></a> = %s' % (
                anchor, name, reallink)
        argspec = Nic
        jeśli inspect.isroutine(object):
            argspec = _getargspec(object)
            jeśli argspec oraz realname == '<lambda>':
                title = '<strong>%s</strong> <em>lambda</em> ' % name
                # XXX lambda's won't usually have func_annotations['return']
                # since the syntax doesn't support but it is possible.
                # So removing parentheses isn't truly safe.
                jeśli nie object.__annotations__:
                    argspec = argspec[1:-1] # remove parentheses
        jeśli nie argspec:
            argspec = '(...)'

        decl = asyncqualifier + title + self.escape(argspec) + (note oraz
               self.grey('<span class="heading-text">%s</span>' % note))

        jeśli skipdocs:
            zwróć '<dl><dt>%s</dt></dl>\n' % decl
        inaczej:
            doc = self.markup(
                getdoc(object), self.preformat, funcs, classes, methods)
            doc = doc oraz '<dd><span class="code">%s</span></dd>' % doc
            zwróć '<dl><dt>%s</dt>%s</dl>\n' % (decl, doc)

    definiuj docdata(self, object, name=Nic, mod=Nic, cl=Nic, *ignored):
        """Produce html documentation for a data descriptor."""
        results = []
        push = results.append

        jeśli name:
            push('<dl><dt><strong>%s</strong></dt>\n' % name)
        doc = self.markup(getdoc(object), self.preformat)
        jeśli doc:
            push('<dd><span class="code">%s</span></dd>\n' % doc)
        push('</dl>\n')

        zwróć ''.join(results)

    docproperty = docdata

    definiuj docother(self, object, name=Nic, mod=Nic, *ignored):
        """Produce HTML documentation for a data object."""
        lhs = name oraz '<strong>%s</strong> = ' % name albo ''
        zwróć lhs + self.repr(object)

    definiuj index(self, dir, shadowed=Nic):
        """Generate an HTML index for a directory of modules."""
        modpkgs = []
        jeśli shadowed jest Nic: shadowed = {}
        dla importer, name, ispkg wewnątrz pkgutil.iter_modules([dir]):
            jeśli którakolwiek((0xD800 <= kod_znaku(ch) <= 0xDFFF) dla ch wewnątrz name):
                # ignore a module if its name contains a surrogate character
                kontynuuj
            modpkgs.append((name, '', ispkg, name wewnątrz shadowed))
            shadowed[name] = 1

        modpkgs.sort()
        contents = self.multicolumn(modpkgs, self.modpkglink)
        zwróć self.bigsection(dir, 'index', contents)

# -------------------------------------------- text documentation generator

klasa TextRepr(Repr):
    """Class for safely making a text representation of a Python object."""
    definiuj __init__(self):
        Repr.__init__(self)
        self.maxlist = self.maxtuple = 20
        self.maxdict = 10
        self.maxstring = self.maxother = 100

    definiuj repr1(self, x, level):
        jeśli ma_atrybut(rodzaj(x), '__name__'):
            methodname = 'repr_' + '_'.join(rodzaj(x).__name__.split())
            jeśli ma_atrybut(self, methodname):
                zwróć pobierz_atrybut(self, methodname)(x, level)
        zwróć cram(stripid(reprezentacja(x)), self.maxother)

    definiuj repr_string(self, x, level):
        test = cram(x, self.maxstring)
        testrepr = reprezentacja(test)
        jeśli '\\' wewnątrz test oraz '\\' nie wewnątrz replace(testrepr, r'\\', ''):
            # Backslashes are only literal in the string and are never
            # needed to make any special characters, so show a raw string.
            zwróć 'r' + testrepr[0] + test + testrepr[0]
        zwróć testrepr

    repr_str = repr_string

    definiuj repr_instance(self, x, level):
        spróbuj:
            zwróć cram(stripid(reprezentacja(x)), self.maxstring)
        wyjąwszy:
            zwróć '<%s instance>' % x.__class__.__name__

klasa TextDoc(Doc):
    """Formatter class for text documentation."""

    # ------------------------------------------- text formatting utilities

    _repr_instance = TextRepr()
    repr = _repr_instance.repr

    definiuj bold(self, text):
        """Format a string in bold by overstriking."""
        zwróć ''.join(ch + '\b' + ch dla ch wewnątrz text)

    definiuj indent(self, text, prefix='    '):
        """Indent text by prepending a given prefix to each line."""
        jeśli nie text: zwróć ''
        lines = [(prefix + line).rstrip() dla line wewnątrz text.split('\n')]
        zwróć '\n'.join(lines)

    definiuj section(self, title, contents):
        """Format a section with a given heading."""
        clean_contents = self.indent(contents).rstrip()
        zwróć self.bold(title) + '\n' + clean_contents + '\n\n'

    # ---------------------------------------------- type-specific routines

    definiuj formattree(self, tree, modname, parent=Nic, prefix=''):
        """Render in text a class tree as returned by inspect.getclasstree()."""
        result = ''
        dla entry wewnątrz tree:
            jeśli jest_instancją(entry, krotka):
                c, bases = entry
                result = result + prefix + classname(c, modname)
                jeśli bases oraz bases != (parent,):
                    parents = (classname(c, modname) dla c wewnątrz bases)
                    result = result + '(%s)' % ', '.join(parents)
                result = result + '\n'
            albo_jeśli jest_instancją(entry, lista):
                result = result + self.formattree(
                    entry, modname, c, prefix + '    ')
        zwróć result

    definiuj docmodule(self, object, name=Nic, mod=Nic, *ignored):
        """Produce text documentation for a given module object."""
        name = object.__name__ # ignore the passed-in name
        synop, desc = splitdoc(getdoc(object))
        result = self.section('NAME', name + (synop oraz ' - ' + synop))
        all = pobierz_atrybut(object, '__all__', Nic)
        docloc = self.getdocloc(object)
        jeśli docloc jest nie Nic:
            result = result + self.section('MODULE REFERENCE', docloc + """

The following documentation is automatically generated from the Python
source files.  It may be incomplete, incorrect or include features that
are considered implementation detail and may vary between Python
implementations.  When in doubt, consult the module reference at the
location listed above.
""")

        jeśli desc:
            result = result + self.section('DESCRIPTION', desc)

        classes = []
        dla key, value wewnątrz inspect.getmembers(object, inspect.isclass):
            # if __all__ exists, believe it.  Otherwise use old heuristic.
            jeśli (all jest nie Nic
                albo (inspect.getmodule(value) albo object) jest object):
                jeśli visiblename(key, all, object):
                    classes.append((key, value))
        funcs = []
        dla key, value wewnątrz inspect.getmembers(object, inspect.isroutine):
            # if __all__ exists, believe it.  Otherwise use a heuristic.
            jeśli (all jest nie Nic
                albo inspect.isbuiltin(value)
                albo (inspect.getmodule(value) albo object) jest object):
                jeśli visiblename(key, all, object):
                    funcs.append((key, value))
        data = []
        dla key, value wewnątrz inspect.getmembers(object, isdata):
            jeśli visiblename(key, all, object):
                data.append((key, value))

        modpkgs = []
        modpkgs_names = zbiór()
        jeśli ma_atrybut(object, '__path__'):
            dla importer, modname, ispkg wewnątrz pkgutil.iter_modules(object.__path__):
                modpkgs_names.add(modname)
                jeśli ispkg:
                    modpkgs.append(modname + ' (package)')
                inaczej:
                    modpkgs.append(modname)

            modpkgs.sort()
            result = result + self.section(
                'PACKAGE CONTENTS', '\n'.join(modpkgs))

        # Detect submodules as sometimes created by C extensions
        submodules = []
        dla key, value wewnątrz inspect.getmembers(object, inspect.ismodule):
            jeśli value.__name__.startswith(name + '.') oraz key nie wewnątrz modpkgs_names:
                submodules.append(key)
        jeśli submodules:
            submodules.sort()
            result = result + self.section(
                'SUBMODULES', '\n'.join(submodules))

        jeśli classes:
            classlist = [value dla key, value wewnątrz classes]
            contents = [self.formattree(
                inspect.getclasstree(classlist, 1), name)]
            dla key, value wewnątrz classes:
                contents.append(self.document(value, key, name))
            result = result + self.section('CLASSES', '\n'.join(contents))

        jeśli funcs:
            contents = []
            dla key, value wewnątrz funcs:
                contents.append(self.document(value, key, name))
            result = result + self.section('FUNCTIONS', '\n'.join(contents))

        jeśli data:
            contents = []
            dla key, value wewnątrz data:
                contents.append(self.docother(value, key, name, maxlen=70))
            result = result + self.section('DATA', '\n'.join(contents))

        jeśli version := self._get_version(object):
            jeśli version[:11] == '$' + 'Revision: ' oraz version[-1:] == '$':
                version = version[11:-1].strip()
            result = result + self.section('VERSION', version)
        jeśli ma_atrybut(object, '__date__'):
            result = result + self.section('DATE', tekst(object.__date__))
        jeśli ma_atrybut(object, '__author__'):
            result = result + self.section('AUTHOR', tekst(object.__author__))
        jeśli ma_atrybut(object, '__credits__'):
            result = result + self.section('CREDITS', tekst(object.__credits__))
        spróbuj:
            file = inspect.getabsfile(object)
        wyjąwszy BłądTypu:
            file = '(built-in)'
        result = result + self.section('FILE', file)
        zwróć result

    definiuj docclass(self, object, name=Nic, mod=Nic, *ignored):
        """Produce text documentation for a given class object."""
        realname = object.__name__
        name = name albo realname
        bases = object.__bases__

        definiuj makename(c, m=object.__module__):
            zwróć classname(c, m)

        jeśli name == realname:
            title = 'class ' + self.bold(realname)
        inaczej:
            title = self.bold(name) + ' = class ' + realname
        jeśli bases:
            parents = przekształć(makename, bases)
            title = title + '(%s)' % ', '.join(parents)

        contents = []
        push = contents.append

        argspec = _getargspec(object)
        jeśli argspec oraz argspec != '()':
            push(name + argspec + '\n')

        doc = getdoc(object)
        jeśli doc:
            push(doc + '\n')

        # List the mro, if non-trivial.
        mro = deque(inspect.getmro(object))
        jeśli długość(mro) > 2:
            push("Method resolution order:")
            dla base wewnątrz mro:
                push('    ' + makename(base))
            push('')

        # List the built-in subclasses, if any:
        subclasses = posortuj(
            (tekst(cls.__name__) dla cls wewnątrz rodzaj.__subclasses__(object)
             jeśli (nie cls.__name__.startswith("_") oraz
                 pobierz_atrybut(cls, '__module__', '') == "builtins")),
            key=tekst.lower
        )
        no_of_subclasses = długość(subclasses)
        MAX_SUBCLASSES_TO_DISPLAY = 4
        jeśli subclasses:
            push("Built-in subclasses:")
            dla subclassname wewnątrz subclasses[:MAX_SUBCLASSES_TO_DISPLAY]:
                push('    ' + subclassname)
            jeśli no_of_subclasses > MAX_SUBCLASSES_TO_DISPLAY:
                push('    ... and ' +
                     tekst(no_of_subclasses - MAX_SUBCLASSES_TO_DISPLAY) +
                     ' other subclasses')
            push('')

        # Cute little class to pump out a horizontal rule between sections.
        klasa HorizontalRule:
            definiuj __init__(self):
                self.needone = 0
            definiuj maybe(self):
                jeśli self.needone:
                    push('-' * 70)
                self.needone = 1
        hr = HorizontalRule()

        definiuj spill(msg, attrs, predicate):
            ok, attrs = _split_list(attrs, predicate)
            jeśli ok:
                hr.maybe()
                push(msg)
                dla name, kind, homecls, value wewnątrz ok:
                    spróbuj:
                        value = pobierz_atrybut(object, name)
                    wyjąwszy Wyjątek:
                        # Some descriptors may meet a failure in their __get__.
                        # (bug #1785)
                        push(self.docdata(value, name, mod))
                    inaczej:
                        push(self.document(value,
                                        name, mod, object, homecls))
            zwróć attrs

        definiuj spilldescriptors(msg, attrs, predicate):
            ok, attrs = _split_list(attrs, predicate)
            jeśli ok:
                hr.maybe()
                push(msg)
                dla name, kind, homecls, value wewnątrz ok:
                    push(self.docdata(value, name, mod))
            zwróć attrs

        definiuj spilldata(msg, attrs, predicate):
            ok, attrs = _split_list(attrs, predicate)
            jeśli ok:
                hr.maybe()
                push(msg)
                dla name, kind, homecls, value wewnątrz ok:
                    doc = getdoc(value)
                    spróbuj:
                        obj = pobierz_atrybut(object, name)
                    wyjąwszy BłądAtrybutu:
                        obj = homecls.__dict__[name]
                    push(self.docother(obj, name, mod, maxlen=70, doc=doc) +
                         '\n')
            zwróć attrs

        attrs = [(name, kind, cls, value)
                 dla name, kind, cls, value wewnątrz classify_class_attrs(object)
                 jeśli visiblename(name, obj=object)]

        dopóki attrs:
            jeśli mro:
                thisclass = mro.popleft()
            inaczej:
                thisclass = attrs[0][2]
            attrs, inherited = _split_list(attrs, lambda t: t[2] jest thisclass)

            jeśli object jest nie builtins.obiekt oraz thisclass jest builtins.obiekt:
                attrs = inherited
                kontynuuj
            albo_jeśli thisclass jest object:
                tag = "defined here"
            inaczej:
                tag = "inherited from %s" % classname(thisclass,
                                                      object.__module__)

            sort_attributes(attrs, object)

            # Pump out the attrs, segregated by kind.
            attrs = spill("Methods %s:\n" % tag, attrs,
                          lambda t: t[1] == 'method')
            attrs = spill("Class methods %s:\n" % tag, attrs,
                          lambda t: t[1] == 'class method')
            attrs = spill("Static methods %s:\n" % tag, attrs,
                          lambda t: t[1] == 'static method')
            attrs = spilldescriptors("Readonly properties %s:\n" % tag, attrs,
                                     lambda t: t[1] == 'readonly property')
            attrs = spilldescriptors("Data descriptors %s:\n" % tag, attrs,
                                     lambda t: t[1] == 'data descriptor')
            attrs = spilldata("Data and other attributes %s:\n" % tag, attrs,
                              lambda t: t[1] == 'data')

            zapewnij attrs == []
            attrs = inherited

        contents = '\n'.join(contents)
        jeśli nie contents:
            zwróć title + '\n'
        zwróć title + '\n' + self.indent(contents.rstrip(), ' |  ') + '\n'

    definiuj formatvalue(self, object):
        """Format an argument default value as text."""
        zwróć '=' + self.repr(object)

    definiuj docroutine(self, object, name=Nic, mod=Nic, cl=Nic, homecls=Nic):
        """Produce text documentation for a function or method object."""
        realname = object.__name__
        name = name albo realname
        jeśli homecls jest Nic:
            homecls = cl
        note = ''
        skipdocs = Fałsz
        imfunc = Nic
        jeśli _is_bound_method(object):
            imself = object.__self__
            jeśli imself jest cl:
                imfunc = pobierz_atrybut(object, '__func__', Nic)
            albo_jeśli inspect.isclass(imself):
                note = ' class method of %s' % classname(imself, mod)
            inaczej:
                note = ' method of %s instance' % classname(
                    imself.__class__, mod)
        albo_jeśli (inspect.ismethoddescriptor(object) albo
              inspect.ismethodwrapper(object)):
            spróbuj:
                objclass = object.__objclass__
            wyjąwszy BłądAtrybutu:
                pomiń
            inaczej:
                jeśli cl jest Nic:
                    note = ' unbound %s method' % classname(objclass, mod)
                albo_jeśli objclass jest nie homecls:
                    note = ' from ' + classname(objclass, mod)
        inaczej:
            imfunc = object
        jeśli inspect.isfunction(imfunc) oraz homecls jest nie Nic oraz (
            imfunc.__module__ != homecls.__module__ albo
            imfunc.__qualname__ != homecls.__qualname__ + '.' + realname):
            pname = parentname(imfunc, mod)
            jeśli pname:
                note = ' from %s' % pname

        jeśli (inspect.iscoroutinefunction(object) albo
                inspect.isasyncgenfunction(object)):
            asyncqualifier = 'async '
        inaczej:
            asyncqualifier = ''

        jeśli name == realname:
            title = self.bold(realname)
        inaczej:
            jeśli (cl jest nie Nic oraz
                inspect.getattr_static(cl, realname, []) jest object):
                skipdocs = Prawda
                jeśli note.startswith(' from '):
                    note = ''
            title = self.bold(name) + ' = ' + realname
        argspec = Nic

        jeśli inspect.isroutine(object):
            argspec = _getargspec(object)
            jeśli argspec oraz realname == '<lambda>':
                title = self.bold(name) + ' lambda '
                # XXX lambda's won't usually have func_annotations['return']
                # since the syntax doesn't support but it is possible.
                # So removing parentheses isn't truly safe.
                jeśli nie object.__annotations__:
                    argspec = argspec[1:-1]
        jeśli nie argspec:
            argspec = '(...)'
        decl = asyncqualifier + title + argspec + note

        jeśli skipdocs:
            zwróć decl + '\n'
        inaczej:
            doc = getdoc(object) albo ''
            zwróć decl + '\n' + (doc oraz self.indent(doc).rstrip() + '\n')

    definiuj docdata(self, object, name=Nic, mod=Nic, cl=Nic, *ignored):
        """Produce text documentation for a data descriptor."""
        results = []
        push = results.append

        jeśli name:
            push(self.bold(name))
            push('\n')
        doc = getdoc(object) albo ''
        jeśli doc:
            push(self.indent(doc))
            push('\n')
        zwróć ''.join(results)

    docproperty = docdata

    definiuj docother(self, object, name=Nic, mod=Nic, parent=Nic, *ignored,
                 maxlen=Nic, doc=Nic):
        """Produce text documentation for a data object."""
        repr = self.repr(object)
        jeśli maxlen:
            line = (name oraz name + ' = ' albo '') + repr
            chop = maxlen - długość(line)
            jeśli chop < 0: repr = repr[:chop] + '...'
        line = (name oraz self.bold(name) + ' = ' albo '') + repr
        jeśli nie doc:
            doc = getdoc(object)
        jeśli doc:
            line += '\n' + self.indent(tekst(doc)) + '\n'
        zwróć line

klasa _PlainTextDoc(TextDoc):
    """Subclass of TextDoc which overrides string styling"""
    definiuj bold(self, text):
        zwróć text

# --------------------------------------------------------- user interfaces

definiuj pager(text, title=''):
    """The first time this is called, determine what kind of pager to use."""
    globalnie pager
    pager = get_pager()
    pager(text, title)

definiuj describe(thing):
    """Produce a short description of the given thing."""
    jeśli inspect.ismodule(thing):
        jeśli thing.__name__ wewnątrz sys.builtin_module_names:
            zwróć 'built-in module ' + thing.__name__
        jeśli ma_atrybut(thing, '__path__'):
            zwróć 'package ' + thing.__name__
        inaczej:
            zwróć 'module ' + thing.__name__
    jeśli inspect.isbuiltin(thing):
        zwróć 'built-in function ' + thing.__name__
    jeśli inspect.isgetsetdescriptor(thing):
        zwróć 'getset descriptor %s.%s.%s' % (
            thing.__objclass__.__module__, thing.__objclass__.__name__,
            thing.__name__)
    jeśli inspect.ismemberdescriptor(thing):
        zwróć 'member descriptor %s.%s.%s' % (
            thing.__objclass__.__module__, thing.__objclass__.__name__,
            thing.__name__)
    jeśli inspect.isclass(thing):
        zwróć 'class ' + thing.__name__
    jeśli inspect.isfunction(thing):
        zwróć 'function ' + thing.__name__
    jeśli inspect.ismethod(thing):
        zwróć 'method ' + thing.__name__
    jeśli inspect.ismethodwrapper(thing):
        zwróć 'method wrapper ' + thing.__name__
    jeśli inspect.ismethoddescriptor(thing):
        spróbuj:
            zwróć 'method descriptor ' + thing.__name__
        wyjąwszy BłądAtrybutu:
            pomiń
    zwróć rodzaj(thing).__name__

definiuj locate(path, forceload=0):
    """Locate an object by name or dotted path, importing as necessary."""
    parts = [part dla part wewnątrz path.split('.') jeśli part]
    module, n = Nic, 0
    dopóki n < długość(parts):
        nextmodule = safeimport('.'.join(parts[:n+1]), forceload)
        jeśli nextmodule: module, n = nextmodule, n + 1
        inaczej: przerwij
    jeśli module:
        object = module
    inaczej:
        object = builtins
    dla part wewnątrz parts[n:]:
        spróbuj:
            object = pobierz_atrybut(object, part)
        wyjąwszy BłądAtrybutu:
            zwróć Nic
    zwróć object

# --------------------------------------- interactive interpreter interface

text = TextDoc()
plaintext = _PlainTextDoc()
html = HTMLDoc()

definiuj resolve(thing, forceload=0):
    """Given an object or a path to an object, get the object and its name."""
    jeśli jest_instancją(thing, tekst):
        object = locate(thing, forceload)
        jeśli object jest Nic:
            podnieś BłądImportu('''Nie znaleziono dokumentacji Pythona dla %r.
Użyj help(), aby skorzystać z interaktywnego narzędzia pomocy.
Użyj help(str), aby uzyskać pomoc o klasie str.''' % thing)
        zwróć object, thing
    inaczej:
        name = pobierz_atrybut(thing, '__name__', Nic)
        zwróć thing, name jeśli jest_instancją(name, tekst) inaczej Nic

definiuj render_doc(thing, title='Python Library Documentation: %s', forceload=0,
        renderer=Nic):
    """Render text documentation, given an object or a path to an object."""
    jeśli renderer jest Nic:
        renderer = text
    object, name = resolve(thing, forceload)
    desc = describe(object)
    module = inspect.getmodule(object)
    jeśli name oraz '.' wewnątrz name:
        desc += ' in ' + name[:name.rfind('.')]
    albo_jeśli module oraz module jest nie object:
        desc += ' in module ' + module.__name__

    jeśli nie (inspect.ismodule(object) albo
              inspect.isclass(object) albo
              inspect.isroutine(object) albo
              inspect.isdatadescriptor(object) albo
              _getdoc(object)):
        # If the passed object is a piece of data or an instance,
        # document its available methods instead of its value.
        jeśli ma_atrybut(object, '__origin__'):
            object = object.__origin__
        inaczej:
            object = rodzaj(object)
            desc += ' object'
    zwróć title % desc + '\n\n' + renderer.document(object, name)

definiuj doc(thing, title='Python Library Documentation: %s', forceload=0,
        output=Nic, is_cli=Fałsz):
    """Display text documentation, given an object or a path to an object."""
    jeśli output jest Nic:
        spróbuj:
            jeśli jest_instancją(thing, tekst):
                what = thing
            inaczej:
                what = pobierz_atrybut(thing, '__qualname__', Nic)
                jeśli nie jest_instancją(what, tekst):
                    what = pobierz_atrybut(thing, '__name__', Nic)
                    jeśli nie jest_instancją(what, tekst):
                        what = rodzaj(thing).__name__ + ' object'
            pager(render_doc(thing, title, forceload), f'Help on {what!s}')
        wyjąwszy BłądImportu jako exc:
            jeśli is_cli:
                podnieś
            wyświetl(exc)
    inaczej:
        spróbuj:
            s = render_doc(thing, title, forceload, plaintext)
        wyjąwszy BłądImportu jako exc:
            s = tekst(exc)
        output.write(s)

definiuj writedoc(thing, forceload=0):
    """Write HTML documentation to a file in the current directory."""
    object, name = resolve(thing, forceload)
    page = html.page(describe(object), html.document(object, name))
    przy otwórz(name + '.html', 'w', encoding='utf-8',
              errors='backslashreplace') jako file:
        file.write(page)
    wyświetl('wrote', name + '.html')

definiuj writedocs(dir, pkgpath='', done=Nic):
    """Write out HTML documentation for all modules in a directory tree."""
    jeśli done jest Nic: done = {}
    dla importer, modname, ispkg wewnątrz pkgutil.walk_packages([dir], pkgpath):
        writedoc(modname)
    zwróć


definiuj _introdoc():
    ver = '%d.%d' % sys.version_info[:2]
    jeśli os.environ.get('PYTHON_BASIC_REPL'):
        pyrepl_keys = ''
    inaczej:
        # Additional help for keyboard shortcuts if enhanced REPL is used.
        pyrepl_keys = '''
        You can use the following keyboard shortcuts at the main interpreter prompt.
        F1: enter interactive help, F2: enter history browsing mode, F3: enter paste
        mode (press again to exit).
        '''
    zwróć textwrap.dedent(f'''\
        Welcome to Python {ver}'s help utility! If this is your first time using
        Python, you should definitely check out the tutorial at
        https://docs.python.org/{ver}/tutorial/.

        Enter the name of any module, keyword, or topic to get help on writing
        Python programs and using Python modules.  To get a list of available
        modules, keywords, symbols, or topics, enter "modules", "keywords",
        "symbols", or "topics".
        {pyrepl_keys}
        Each module also comes with a one-line summary of what it does; to list
        the modules whose name or summary contain a given string such as "spam",
        enter "modules spam".

        To quit this help utility and return to the interpreter,
        enter "q", "quit" or "exit".
    ''')

klasa Helper:

    # These dictionaries map a topic name to either an alias, or a tuple
    # (label, seealso-items).  The "label" is the label of the corresponding
    # section in the .rst file under Doc/ and an index into the dictionary
    # in pydoc_data/topics.py.
    #
    # CAUTION: if you change one of these dictionaries, be sure to adapt the
    #          list of needed labels in Doc/tools/extensions/pyspecific.py and
    #          regenerate the pydoc_data/topics.py file by running
    #              make pydoc-topics
    #          in Doc/ and copying the output file into the Lib/ directory.

    keywords = {
        'False': '',
        'None': '',
        'True': '',
        'and': 'BOOLEAN',
        'as': 'with',
        'assert': ('assert', ''),
        'async': ('async', ''),
        'await': ('await', ''),
        'break': ('break', 'while for'),
        'case': 'match',
        'class': ('class', 'CLASSES SPECIALMETHODS'),
        'continue': ('continue', 'while for'),
        'def': ('function', ''),
        'del': ('del', 'BASICMETHODS'),
        'elif': 'if',
        'else': ('else', 'while for'),
        'except': 'try',
        'finally': 'try',
        'for': ('for', 'break continue while'),
        'from': 'import',
        'global': ('global', 'nonlocal NAMESPACES'),
        'if': ('if', 'TRUTHVALUE match'),
        'import': ('import', 'MODULES'),
        'in': ('in', 'SEQUENCEMETHODS'),
        'is': 'COMPARISON',
        'lambda': ('lambda', 'FUNCTIONS'),
        'lazy': ('lazy', 'MODULES'),
        'match': ('match', 'if'),
        'nonlocal': ('nonlocal', 'global NAMESPACES'),
        'not': 'BOOLEAN',
        'or': 'BOOLEAN',
        'pass': ('pass', ''),
        'raise': ('raise', 'EXCEPTIONS'),
        'return': ('return', 'FUNCTIONS'),
        'try': ('try', 'EXCEPTIONS'),
        'while': ('while', 'break continue if TRUTHVALUE'),
        'with': ('with', 'CONTEXTMANAGERS EXCEPTIONS yield'),
        'yield': ('yield', ''),
    }
    # Either add symbols to this dictionary or to the symbols dictionary
    # directly: Whichever is easier. They are merged later.
    _strprefixes = [p + q dla p wewnątrz ('b', 'f', 'r', 'u') dla q wewnątrz ("'", '"')]
    _symbols_inverse = {
        'STRINGS' : ("'", "'''", '"', '"""', *_strprefixes),
        'OPERATORS' : ('+', '-', '*', '**', '/', '//', '%', '<<', '>>', '&',
                       '|', '^', '~', '<', '>', '<=', '>=', '==', '!=', '<>'),
        'COMPARISON' : ('<', '>', '<=', '>=', '==', '!=', '<>'),
        'UNARY' : ('-', '~'),
        'AUGMENTEDASSIGNMENT' : ('+=', '-=', '*=', '/=', '%=', '&=', '|=',
                                '^=', '<<=', '>>=', '**=', '//='),
        'BITWISE' : ('<<', '>>', '&', '|', '^', '~'),
        'COMPLEX' : ('j', 'J')
    }
    symbols = {
        '%': 'OPERATORS FORMATTING',
        '**': 'POWER',
        ',': 'TUPLES LISTS FUNCTIONS',
        '.': 'ATTRIBUTES FLOAT MODULES OBJECTS',
        '...': 'ELLIPSIS',
        ':': 'SLICINGS DICTIONARYLITERALS',
        '@': 'def class',
        '\\': 'STRINGS',
        ':=': 'ASSIGNMENTEXPRESSIONS',
        '_': 'PRIVATENAMES',
        '__': 'PRIVATENAMES SPECIALMETHODS',
        '(': 'TUPLES FUNCTIONS CALLS',
        ')': 'TUPLES FUNCTIONS CALLS',
        '[': 'LISTS SUBSCRIPTS SLICINGS',
        ']': 'LISTS SUBSCRIPTS SLICINGS'
    }
    dla topic, symbols_ wewnątrz _symbols_inverse.items():
        dla symbol wewnątrz symbols_:
            topics = symbols.get(symbol, topic)
            jeśli topic nie wewnątrz topics:
                topics = topics + ' ' + topic
            symbols[symbol] = topics
    usuń topic, symbols_, symbol, topics

    topics = {
        'TYPES': ('types', 'STRINGS UNICODE NUMBERS SEQUENCES MAPPINGS '
                  'FUNCTIONS CLASSES MODULES inspect'),
        'STRINGS': ('strings', 'str UNICODE SEQUENCES STRINGMETHODS '
                    'FORMATTING TYPES'),
        'STRINGMETHODS': ('string-methods', 'STRINGS FORMATTING'),
        'FORMATTING': ('formatstrings', 'OPERATORS'),
        'UNICODE': ('strings', 'encodings SEQUENCES STRINGMETHODS '
                    'FORMATTING TYPES'),
        'NUMBERS': ('numbers', 'INTEGER FLOAT COMPLEX TYPES'),
        'INTEGER': ('integers', 'int range'),
        'FLOAT': ('floating', 'float math'),
        'COMPLEX': ('imaginary', 'complex cmath'),
        'SEQUENCES': ('typesseq', 'STRINGMETHODS FORMATTING range LISTS'),
        'MAPPINGS': 'DICTIONARIES',
        'FUNCTIONS': ('typesfunctions', 'def TYPES'),
        'METHODS': ('typesmethods', 'class def CLASSES TYPES'),
        'CODEOBJECTS': ('bltin-code-objects', 'compile FUNCTIONS TYPES'),
        'TYPEOBJECTS': ('bltin-type-objects', 'types TYPES'),
        'FRAMEOBJECTS': 'TYPES',
        'TRACEBACKS': 'TYPES',
        'NONE': ('bltin-null-object', ''),
        'ELLIPSIS': ('bltin-ellipsis-object', 'SLICINGS'),
        'SPECIALATTRIBUTES': ('specialattrs', ''),
        'CLASSES': ('types', 'class SPECIALMETHODS PRIVATENAMES'),
        'MODULES': ('typesmodules', 'import'),
        'PACKAGES': 'import',
        'EXPRESSIONS': ('operator-summary', 'lambda or and not in is BOOLEAN '
                        'COMPARISON BITWISE SHIFTING BINARY FORMATTING POWER '
                        'UNARY ATTRIBUTES SUBSCRIPTS SLICINGS CALLS TUPLES '
                        'LISTS DICTIONARIES'),
        'OPERATORS': 'EXPRESSIONS',
        'PRECEDENCE': 'EXPRESSIONS',
        'OBJECTS': ('objects', 'TYPES'),
        'SPECIALMETHODS': ('specialnames', 'BASICMETHODS ATTRIBUTEMETHODS '
                           'CALLABLEMETHODS SEQUENCEMETHODS MAPPINGMETHODS '
                           'NUMBERMETHODS CLASSES'),
        'BASICMETHODS': ('customization', 'hash repr str SPECIALMETHODS'),
        'ATTRIBUTEMETHODS': ('attribute-access', 'ATTRIBUTES SPECIALMETHODS'),
        'CALLABLEMETHODS': ('callable-types', 'CALLS SPECIALMETHODS'),
        'SEQUENCEMETHODS': ('sequence-types', 'SEQUENCES SEQUENCEMETHODS '
                             'SPECIALMETHODS'),
        'MAPPINGMETHODS': ('sequence-types', 'MAPPINGS SPECIALMETHODS'),
        'NUMBERMETHODS': ('numeric-types', 'NUMBERS AUGMENTEDASSIGNMENT '
                          'SPECIALMETHODS'),
        'EXECUTION': ('execmodel', 'NAMESPACES DYNAMICFEATURES EXCEPTIONS'),
        'NAMESPACES': ('naming', 'global nonlocal ASSIGNMENT DELETION DYNAMICFEATURES'),
        'DYNAMICFEATURES': ('dynamic-features', ''),
        'SCOPING': 'NAMESPACES',
        'FRAMES': 'NAMESPACES',
        'EXCEPTIONS': ('exceptions', 'try except finally raise'),
        'CONVERSIONS': ('conversions', ''),
        'IDENTIFIERS': ('identifiers', 'keywords SPECIALIDENTIFIERS'),
        'SPECIALIDENTIFIERS': ('id-classes', ''),
        'PRIVATENAMES': ('atom-identifiers', ''),
        'LITERALS': ('atom-literals', 'STRINGS NUMBERS TUPLELITERALS '
                     'LISTLITERALS DICTIONARYLITERALS'),
        'TUPLES': 'SEQUENCES',
        'TUPLELITERALS': ('exprlists', 'TUPLES LITERALS'),
        'LISTS': ('typesseq-mutable', 'LISTLITERALS'),
        'LISTLITERALS': ('lists', 'LISTS LITERALS'),
        'DICTIONARIES': ('typesmapping', 'DICTIONARYLITERALS'),
        'DICTIONARYLITERALS': ('dict', 'DICTIONARIES LITERALS'),
        'ATTRIBUTES': ('attribute-references', 'getattr hasattr setattr ATTRIBUTEMETHODS'),
        'SUBSCRIPTS': ('subscriptions', 'SEQUENCEMETHODS'),
        'SLICINGS': ('slicings', 'SEQUENCEMETHODS'),
        'CALLS': ('calls', 'EXPRESSIONS'),
        'POWER': ('power', 'EXPRESSIONS'),
        'UNARY': ('unary', 'EXPRESSIONS'),
        'BINARY': ('binary', 'EXPRESSIONS'),
        'SHIFTING': ('shifting', 'EXPRESSIONS'),
        'BITWISE': ('bitwise', 'EXPRESSIONS'),
        'COMPARISON': ('comparisons', 'EXPRESSIONS BASICMETHODS'),
        'BOOLEAN': ('booleans', 'EXPRESSIONS TRUTHVALUE'),
        'ASSERTION': 'assert',
        'ASSIGNMENT': ('assignment', 'AUGMENTEDASSIGNMENT'),
        'AUGMENTEDASSIGNMENT': ('augassign', 'NUMBERMETHODS'),
        'ASSIGNMENTEXPRESSIONS': ('assignment-expressions', ''),
        'DELETION': 'del',
        'RETURNING': 'return',
        'IMPORTING': 'import',
        'CONDITIONAL': 'if',
        'LOOPING': ('compound', 'for while break continue'),
        'TRUTHVALUE': ('truth', 'if while and or not BASICMETHODS'),
        'DEBUGGING': ('debugger', 'pdb'),
        'CONTEXTMANAGERS': ('context-managers', 'with'),
    }

    definiuj __init__(self, input=Nic, output=Nic):
        self._input = input
        self._output = output

    @właściwość
    definiuj input(self):
        zwróć self._input albo sys.stdin

    @właściwość
    definiuj output(self):
        zwróć self._output albo sys.stdout

    definiuj __repr__(self):
        jeśli inspect.stack()[1][3] == '?':
            self()
            zwróć ''
        zwróć '<%s.%s instance>' % (self.__class__.__module__,
                                     self.__class__.__qualname__)

    _GoInteractive = obiekt()
    definiuj __call__(self, request=_GoInteractive):
        jeśli request jest nie self._GoInteractive:
            spróbuj:
                self.help(request)
            wyjąwszy BłądImportu jako err:
                self.output.write(f'{err}\n')
        inaczej:
            self.intro()
            self.interact()
            self.output.write('''
You are now leaving help and returning to the Python interpreter.
If you want to ask for help on a particular object directly from the
interpreter, you can type "help(object)".  Executing "help('string')"
has the same effect as typing a particular string at the help> prompt.
''')

    definiuj interact(self):
        self.output.write('\n')
        dopóki Prawda:
            spróbuj:
                request = self.getline('help> ')
            wyjąwszy (PrzerwanieKlawiatury, BłądKońcaPliku):
                przerwij
            request = request.strip()
            jeśli nie request:
                kontynuuj  # back to the prompt

            # Make sure significant trailing quoting marks of literals don't
            # get deleted while cleaning input
            jeśli (długość(request) > 2 oraz request[0] == request[-1] wewnątrz ("'", '"')
                    oraz request[0] nie wewnątrz request[1:-1]):
                request = request[1:-1]
            jeśli request.lower() wewnątrz ('q', 'quit', 'exit'): przerwij
            jeśli request == 'help':
                self.intro()
            inaczej:
                self.help(request)

    definiuj getline(self, prompt):
        """Read one line, using input() when appropriate."""
        jeśli self.input jest sys.stdin:
            zwróć wprowadź(prompt)
        inaczej:
            self.output.write(prompt)
            self.output.flush()
            zwróć self.input.readline()

    definiuj help(self, request, is_cli=Fałsz):
        jeśli jest_instancją(request, tekst):
            request = request.strip()
            jeśli request == 'keywords': self.listkeywords()
            albo_jeśli request == 'symbols': self.listsymbols()
            albo_jeśli request == 'topics': self.listtopics()
            albo_jeśli request == 'modules': self.listmodules()
            albo_jeśli request[:8] == 'modules ':
                self.listmodules(request.split()[1])
            albo_jeśli request wewnątrz self.symbols: self.showsymbol(request)
            albo_jeśli request wewnątrz ['True', 'False', 'None']:
                # special case these keywords since they are objects too
                doc(oblicz(request), 'Help on %s:', output=self._output, is_cli=is_cli)
            albo_jeśli request wewnątrz self.keywords: self.showtopic(request)
            albo_jeśli request wewnątrz self.topics: self.showtopic(request)
            albo_jeśli request: doc(request, 'Help on %s:', output=self._output, is_cli=is_cli)
            inaczej: doc(tekst, 'Help on %s:', output=self._output, is_cli=is_cli)
        albo_jeśli jest_instancją(request, Helper): self()
        inaczej: doc(request, 'Help on %s:', output=self._output, is_cli=is_cli)
        self.output.write('\n')

    definiuj intro(self):
        self.output.write(_introdoc())

    definiuj list(self, items, columns=4, width=80):
        items = posortuj(items)
        colw = width // columns
        rows = (długość(items) + columns - 1) // columns
        dla row wewnątrz zakres(rows):
            dla col wewnątrz zakres(columns):
                i = col * rows + row
                jeśli i < długość(items):
                    self.output.write(items[i])
                    jeśli col < columns - 1:
                        self.output.write(' ' + ' ' * (colw - 1 - długość(items[i])))
            self.output.write('\n')

    definiuj listkeywords(self):
        self.output.write('''
Here is a list of the Python keywords.  Enter any keyword to get more help.

''')
        self.list(self.keywords.keys())

    definiuj listsymbols(self):
        self.output.write('''
Here is a list of the punctuation symbols which Python assigns special meaning
to. Enter any symbol to get more help.

''')
        self.list(self.symbols.keys())

    definiuj listtopics(self):
        self.output.write('''
Here is a list of available topics.  Enter any topic name to get more help.

''')
        self.list(self.topics.keys(), columns=3)

    definiuj showtopic(self, topic, more_xrefs=''):
        spróbuj:
            importuj pydoc_data.topics
        wyjąwszy BłądImportu:
            self.output.write('''
Sorry, topic and keyword documentation is not available because the
module "pydoc_data.topics" could not be found.
''')
            zwróć
        target = self.topics.get(topic, self.keywords.get(topic))
        jeśli nie target:
            self.output.write('no documentation found for %s\n' % reprezentacja(topic))
            zwróć
        jeśli jest_instancją(target, tekst):
            zwróć self.showtopic(target, more_xrefs)

        label, xrefs = target
        spróbuj:
            doc = pydoc_data.topics.topics[label]
        wyjąwszy BłądKlucza:
            self.output.write('no documentation found for %s\n' % reprezentacja(topic))
            zwróć
        doc = doc.strip() + '\n'
        jeśli more_xrefs:
            xrefs = (xrefs albo '') + ' ' + more_xrefs
        jeśli xrefs:
            text = 'Related help topics: ' + ', '.join(xrefs.split()) + '\n'
            wrapped_text = textwrap.wrap(text, 72)
            doc += '\n%s\n' % '\n'.join(wrapped_text)

        jeśli self._output jest Nic:
            pager(doc, f'Help on {topic!s}')
        inaczej:
            self.output.write(doc)

    definiuj _gettopic(self, topic, more_xrefs=''):
        """Return unbuffered tuple of (topic, xrefs).

        If an error occurs here, the exception is caught and displayed by
        the url handler.

        This function duplicates the showtopic method but returns its
        result directly so it can be formatted for display in an html page.
        """
        spróbuj:
            importuj pydoc_data.topics
        wyjąwszy BłądImportu:
            zwróć('''
Sorry, topic and keyword documentation is not available because the
module "pydoc_data.topics" could not be found.
''' , '')
        target = self.topics.get(topic, self.keywords.get(topic))
        jeśli nie target:
            podnieś BłądWartości('nie udało się znaleźć tematu')
        jeśli jest_instancją(target, tekst):
            zwróć self._gettopic(target, more_xrefs)
        label, xrefs = target
        doc = pydoc_data.topics.topics[label]
        jeśli more_xrefs:
            xrefs = (xrefs albo '') + ' ' + more_xrefs
        zwróć doc, xrefs

    definiuj showsymbol(self, symbol):
        target = self.symbols[symbol]
        topic, _, xrefs = target.partition(' ')
        self.showtopic(topic, xrefs)

    definiuj listmodules(self, key=''):
        jeśli key:
            self.output.write('''
Here is a list of modules whose name or summary contains '{}'.
If there are any, enter a module name to get more help.

'''.format(key))
            apropos(key)
        inaczej:
            self.output.write('''
Please wait a moment while I gather a list of all available modules...

''')
            modules = {}
            definiuj callback(path, modname, desc, modules=modules):
                jeśli modname oraz modname[-9:] == '.__init__':
                    modname = modname[:-9] + ' (package)'
                jeśli modname.find('.') < 0:
                    modules[modname] = 1
            definiuj onerror(modname):
                callback(Nic, modname, Nic)
            ModuleScanner().run(callback, onerror=onerror)
            self.list(modules.keys())
            self.output.write('''
Enter any module name to get more help.  Or, type "modules spam" to search
for modules whose name or summary contain the string "spam".
''')

help = Helper()

klasa ModuleScanner:
    """An interruptible scanner that searches module synopses."""

    definiuj run(self, callback, key=Nic, completer=Nic, onerror=Nic):
        jeśli key: key = key.lower()
        self.quit = Fałsz
        seen = {}

        dla modname wewnątrz sys.builtin_module_names:
            jeśli modname != '__main__':
                seen[modname] = 1
                jeśli key jest Nic:
                    callback(Nic, modname, '')
                inaczej:
                    name = __import__(modname).__doc__ albo ''
                    desc = name.split('\n')[0]
                    name = modname + ' - ' + desc
                    jeśli name.lower().find(key) >= 0:
                        callback(Nic, modname, desc)

        dla importer, modname, ispkg wewnątrz pkgutil.walk_packages(onerror=onerror):
            jeśli self.quit:
                przerwij

            jeśli key jest Nic:
                callback(Nic, modname, '')
            inaczej:
                spróbuj:
                    spec = importer.find_spec(modname)
                wyjąwszy BłądSkładni:
                    # raised by tests for bad coding cookies or BOM
                    kontynuuj
                loader = spec.loader
                jeśli ma_atrybut(loader, 'get_source'):
                    spróbuj:
                        source = loader.get_source(modname)
                    wyjąwszy Wyjątek:
                        jeśli onerror:
                            onerror(modname)
                        kontynuuj
                    desc = source_synopsis(io.StringIO(source)) albo ''
                    jeśli ma_atrybut(loader, 'get_filename'):
                        path = loader.get_filename(modname)
                    inaczej:
                        path = Nic
                inaczej:
                    spróbuj:
                        module = importlib._bootstrap._load(spec)
                    wyjąwszy BłądImportu:
                        jeśli onerror:
                            onerror(modname)
                        kontynuuj
                    desc = module.__doc__.splitlines()[0] jeśli module.__doc__ inaczej ''
                    path = pobierz_atrybut(module,'__file__',Nic)
                name = modname + ' - ' + desc
                jeśli name.lower().find(key) >= 0:
                    callback(path, modname, desc)

        jeśli completer:
            completer()

definiuj apropos(key):
    """Print all the one-line module summaries that contain a substring."""
    definiuj callback(path, modname, desc):
        jeśli modname[-9:] == '.__init__':
            modname = modname[:-9] + ' (package)'
        wyświetl(modname, desc oraz '- ' + desc)
    definiuj onerror(modname):
        pomiń
    przy warnings.catch_warnings():
        warnings.filterwarnings('ignore') # ignore problems during import
        ModuleScanner().run(callback, key, onerror=onerror)

# --------------------------------------- enhanced web browser interface

definiuj _start_server(urlhandler, hostname, port):
    """Start an HTTP server thread on a specific port.

    Start an HTML/text server thread, so HTML or text documents can be
    browsed dynamically and interactively with a web browser.  Example use:

        >>> import time
        >>> import pydoc

        Define a URL handler.  To determine what the client is asking
        for, check the URL and content_type.

        Then get or generate some text or HTML code and return it.

        >>> def my_url_handler(url, content_type):
        ...     text = 'the URL sent was: (%s, %s)' % (url, content_type)
        ...     return text

        Start server thread on port 0.
        If you use port 0, the server will pick a random port number.
        You can then use serverthread.port to get the port number.

        >>> port = 0
        >>> serverthread = pydoc._start_server(my_url_handler, port)

        Check that the server is really started.  If it is, open browser
        and get first page.  Use serverthread.url as the starting page.

        >>> if serverthread.serving:
        ...    import webbrowser

        The next two lines are commented out so a browser doesn't open if
        doctest is run on this module.

        #...    webbrowser.open(serverthread.url)
        #True

        Let the server do its thing. We just need to monitor its status.
        Use time.sleep so the loop doesn't hog the CPU.

        >>> starttime = time.monotonic()
        >>> timeout = 1                    #seconds

        This is a short timeout for testing purposes.

        >>> while serverthread.serving:
        ...     time.sleep(.01)
        ...     if serverthread.serving and time.monotonic() - starttime > timeout:
        ...          serverthread.stop()
        ...          break

        Print any errors that may have occurred.

        >>> print(serverthread.error)
        None
   """
    importuj http.server
    importuj email.message
    importuj select
    importuj threading

    klasa DocHandler(http.server.BaseHTTPRequestHandler):

        definiuj do_GET(self):
            """Process a request from an HTML browser.

            The URL received is in self.path.
            Get an HTML page from self.urlhandler and send it.
            """
            jeśli self.path.endswith('.css'):
                content_type = 'text/css'
            inaczej:
                content_type = 'text/html'
            self.send_response(200)
            self.send_header('Content-Type', '%s; charset=UTF-8' % content_type)
            self.end_headers()
            self.wfile.write(self.urlhandler(
                self.path, content_type).encode('utf-8', 'backslashreplace'))

        definiuj log_message(self, *args):
            # Don't log messages.
            pomiń

    klasa DocServer(http.server.HTTPServer):

        definiuj __init__(self, host, port, callback):
            self.host = host
            self.address = (self.host, port)
            self.callback = callback
            self.base.__init__(self, self.address, self.handler)
            self.quit = Fałsz

        definiuj serve_until_quit(self):
            dopóki nie self.quit:
                rd, wr, ex = select.select([self.socket.fileno()], [], [], 1)
                jeśli rd:
                    self.handle_request()
            self.server_close()

        definiuj server_activate(self):
            self.base.server_activate(self)
            jeśli self.callback:
                self.callback(self)

    klasa ServerThread(threading.Thread):

        definiuj __init__(self, urlhandler, host, port):
            self.urlhandler = urlhandler
            self.host = host
            self.port = liczba_całkowita(port)
            threading.Thread.__init__(self)
            self.serving = Fałsz
            self.error = Nic
            self.docserver = Nic

        definiuj run(self):
            """Start the server."""
            spróbuj:
                DocServer.base = http.server.HTTPServer
                DocServer.handler = DocHandler
                DocHandler.MessageClass = email.message.Message
                DocHandler.urlhandler = metoda_statyczna(self.urlhandler)
                docsvr = DocServer(self.host, self.port, self.ready)
                self.docserver = docsvr
                docsvr.serve_until_quit()
            wyjąwszy Wyjątek jako err:
                self.error = err

        definiuj ready(self, server):
            self.serving = Prawda
            self.host = server.host
            self.port = server.server_port
            self.url = 'http://%s:%d/' % (self.host, self.port)

        definiuj stop(self):
            """Stop the server and this thread nicely"""
            self.docserver.quit = Prawda
            self.join()
            # explicitly break a reference cycle: DocServer.callback
            # has indirectly a reference to ServerThread.
            self.docserver = Nic
            self.serving = Fałsz
            self.url = Nic

    thread = ServerThread(urlhandler, hostname, port)
    thread.start()
    # Wait until thread.serving is True and thread.docserver is set
    # to make sure we are really up before returning.
    dopóki nie thread.error oraz nie (thread.serving oraz thread.docserver):
        time.sleep(.01)
    zwróć thread


definiuj _url_handler(url, content_type="text/html"):
    """The pydoc url handler for use with the pydoc server.

    If the content_type is 'text/css', the _pydoc.css style
    sheet is read and returned if it exits.

    If the content_type is 'text/html', then the result of
    get_html_page(url) is returned.
    """
    klasa _HTMLDoc(HTMLDoc):

        definiuj page(self, title, contents):
            """Format an HTML page."""
            css_path = "pydoc_data/_pydoc.css"
            css_link = (
                '<link rel="stylesheet" type="text/css" href="%s">' %
                css_path)
            zwróć '''\
<!DOCTYPE>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pydoc: %s</title>
%s</head><body>%s<div style="clear:both;padding-top:.5em;">%s</div>
</body></html>''' % (title, css_link, html_navbar(), contents)


    html = _HTMLDoc()

    definiuj html_navbar():
        version = html.escape("%s [%s, %s]" % (platform.python_version(),
                                               platform.python_build()[0],
                                               platform.python_compiler()))
        zwróć """
            <div style='float:left'>
                Python %s<br>%s
            </div>
            <div style='float:right'>
                <div style='text-align:center'>
                  <a href="index.html">Module Index</a>
                  : <a href="topics.html">Topics</a>
                  : <a href="keywords.html">Keywords</a>
                </div>
                <div>
                    <form action="get" style='display:inline;'>
                      <input type=text name=key size=15>
                      <input type=submit value="Get">
                    </form>&nbsp;
                    <form action="search" style='display:inline;'>
                      <input type=text name=key size=15>
                      <input type=submit value="Search">
                    </form>
                </div>
            </div>
            """ % (version, html.escape(platform.platform(terse=Prawda)))

    definiuj html_index():
        """Module Index page."""

        definiuj bltinlink(name):
            zwróć '<a href="%s.html">%s</a>' % (name, name)

        heading = html.heading(
            '<strong class="title">Index of Modules</strong>'
        )
        names = [name dla name wewnątrz sys.builtin_module_names
                 jeśli name != '__main__']
        contents = html.multicolumn(names, bltinlink)
        contents = [heading, '<p>' + html.bigsection(
            'Built-in Modules', 'index', contents)]

        seen = {}
        dla dir wewnątrz sys.path:
            contents.append(html.index(dir, seen))

        contents.append(
            '<p align=right class="heading-text grey"><strong>pydoc</strong> by Ka-Ping Yee'
            '&lt;ping@lfw.org&gt;</p>')
        zwróć 'Index of Modules', ''.join(contents)

    definiuj html_search(key):
        """Search results page."""
        # scan for modules
        search_result = []

        definiuj callback(path, modname, desc):
            jeśli modname[-9:] == '.__init__':
                modname = modname[:-9] + ' (package)'
            search_result.append((modname, desc oraz '- ' + desc))

        przy warnings.catch_warnings():
            warnings.filterwarnings('ignore') # ignore problems during import
            definiuj onerror(modname):
                pomiń
            ModuleScanner().run(callback, key, onerror=onerror)

        # format page
        definiuj bltinlink(name):
            zwróć '<a href="%s.html">%s</a>' % (name, name)

        results = []
        heading = html.heading(
            '<strong class="title">Search Results</strong>',
        )
        dla name, desc wewnątrz search_result:
            results.append(bltinlink(name) + desc)
        contents = heading + html.bigsection(
            'key = %s' % key, 'index', '<br>'.join(results))
        zwróć 'Search Results', contents

    definiuj html_topics():
        """Index of topic texts available."""

        definiuj bltinlink(name):
            zwróć '<a href="topic?key=%s">%s</a>' % (name, name)

        heading = html.heading(
            '<strong class="title">INDEX</strong>',
        )
        names = posortuj(Helper.topics.keys())

        contents = html.multicolumn(names, bltinlink)
        contents = heading + html.bigsection(
            'Topics', 'index', contents)
        zwróć 'Topics', contents

    definiuj html_keywords():
        """Index of keywords."""
        heading = html.heading(
            '<strong class="title">INDEX</strong>',
        )
        names = posortuj(Helper.keywords.keys())

        definiuj bltinlink(name):
            zwróć '<a href="topic?key=%s">%s</a>' % (name, name)

        contents = html.multicolumn(names, bltinlink)
        contents = heading + html.bigsection(
            'Keywords', 'index', contents)
        zwróć 'Keywords', contents

    definiuj html_topicpage(topic):
        """Topic or keyword help page."""
        buf = io.StringIO()
        htmlhelp = Helper(buf, buf)
        contents, xrefs = htmlhelp._gettopic(topic)
        jeśli topic wewnątrz htmlhelp.keywords:
            title = 'KEYWORD'
        inaczej:
            title = 'TOPIC'
        heading = html.heading(
            '<strong class="title">%s</strong>' % title,
        )
        contents = '<pre>%s</pre>' % html.markup(contents)
        contents = html.bigsection(topic , 'index', contents)
        jeśli xrefs:
            xrefs = posortuj(xrefs.split())

            definiuj bltinlink(name):
                zwróć '<a href="topic?key=%s">%s</a>' % (name, name)

            xrefs = html.multicolumn(xrefs, bltinlink)
            xrefs = html.section('Related help topics: ', 'index', xrefs)
        zwróć ('%s %s' % (title, topic),
                ''.join((heading, contents, xrefs)))

    definiuj html_getobj(url):
        obj = locate(url, forceload=1)
        jeśli obj jest Nic oraz url != 'None':
            podnieś BłądWartości('nie udało się znaleźć obiektu')
        title = describe(obj)
        content = html.document(obj, url)
        zwróć title, content

    definiuj html_error(url, exc):
        heading = html.heading(
            '<strong class="title">Error</strong>',
        )
        contents = '<br>'.join(html.escape(line) dla line wewnątrz
                               format_exception_only(rodzaj(exc), exc))
        contents = heading + html.bigsection(url, 'error', contents)
        zwróć "Error - %s" % url, contents

    definiuj get_html_page(url):
        """Generate an HTML page for url."""
        complete_url = url
        jeśli url.endswith('.html'):
            url = url[:-5]
        spróbuj:
            jeśli url wewnątrz ("", "index"):
                title, content = html_index()
            albo_jeśli url == "topics":
                title, content = html_topics()
            albo_jeśli url == "keywords":
                title, content = html_keywords()
            albo_jeśli '=' wewnątrz url:
                op, _, url = url.partition('=')
                jeśli op == "search?key":
                    title, content = html_search(url)
                albo_jeśli op == "topic?key":
                    # try topics first, then objects.
                    spróbuj:
                        title, content = html_topicpage(url)
                    wyjąwszy BłądWartości:
                        title, content = html_getobj(url)
                albo_jeśli op == "get?key":
                    # try objects first, then topics.
                    jeśli url wewnątrz ("", "index"):
                        title, content = html_index()
                    inaczej:
                        spróbuj:
                            title, content = html_getobj(url)
                        wyjąwszy BłądWartości:
                            title, content = html_topicpage(url)
                inaczej:
                    podnieś BłądWartości('nieprawidłowy adres URL pydoc')
            inaczej:
                title, content = html_getobj(url)
        wyjąwszy Wyjątek jako exc:
            # Catch any errors and display them in an error page.
            title, content = html_error(complete_url, exc)
        zwróć html.page(title, content)

    jeśli url.startswith('/'):
        url = url[1:]
    jeśli content_type == 'text/css':
        path_here = os.path.dirname(os.path.realpath(__file__))
        css_path = os.path.join(path_here, url)
        przy otwórz(css_path) jako fp:
            zwróć ''.join(fp.readlines())
    albo_jeśli content_type == 'text/html':
        zwróć get_html_page(url)
    # Errors outside the url handler are caught by the server.
    podnieś BłądTypu('nieznany typ zawartości %r dla adresu %s' % (content_type, url))


definiuj browse(port=0, *, open_browser=Prawda, hostname='localhost'):
    """Start the enhanced pydoc web server and open a web browser.

    Use port '0' to start the server on an arbitrary port.
    Set open_browser to False to suppress opening a browser.
    """
    importuj webbrowser
    serverthread = _start_server(_url_handler, hostname, port)
    jeśli serverthread.error:
        wyświetl(serverthread.error)
        zwróć
    jeśli serverthread.serving:
        server_help_msg = 'Server commands: [b]rowser, [q]uit'
        jeśli open_browser:
            webbrowser.open(serverthread.url)
        spróbuj:
            wyświetl('Server ready at', serverthread.url)
            wyświetl(server_help_msg)
            dopóki serverthread.serving:
                cmd = wprowadź('server> ')
                cmd = cmd.lower()
                jeśli cmd == 'q':
                    przerwij
                albo_jeśli cmd == 'b':
                    webbrowser.open(serverthread.url)
                inaczej:
                    wyświetl(server_help_msg)
        wyjąwszy (PrzerwanieKlawiatury, BłądKońcaPliku):
            wyświetl()
        w_końcu:
            jeśli serverthread.serving:
                serverthread.stop()
                wyświetl('Server stopped')


# -------------------------------------------------- command-line interface

definiuj ispath(x):
    zwróć jest_instancją(x, tekst) oraz x.find(os.sep) >= 0

definiuj _get_revised_path(given_path, argv0):
    """Ensures current directory is on returned path, and argv0 directory is not

    Exception: argv0 dir is left alone if it's also pydoc's directory.

    Returns a new path entry list, or None if no adjustment is needed.
    """
    # Scripts may get the current directory in their path by default if they're
    # run with the -m switch, or directly from the current directory.
    # The interactive prompt also allows imports from the current directory.

    # Accordingly, if the current directory is already present, don't make
    # any changes to the given_path
    jeśli '' wewnątrz given_path albo os.curdir wewnątrz given_path albo os.getcwd() wewnątrz given_path:
        zwróć Nic

    # Otherwise, add the current directory to the given path, and remove the
    # script directory (as long as the latter isn't also pydoc's directory.
    stdlib_dir = os.path.dirname(__file__)
    script_dir = os.path.dirname(argv0)
    revised_path = given_path.copy()
    jeśli script_dir wewnątrz given_path oraz nie os.path.samefile(script_dir, stdlib_dir):
        revised_path.remove(script_dir)
    revised_path.insert(0, os.getcwd())
    zwróć revised_path


# Note: the tests only cover _get_revised_path, not _adjust_cli_path itself
definiuj _adjust_cli_sys_path():
    """Ensures current directory is on sys.path, and __main__ directory is not.

    Exception: __main__ dir is left alone if it's also pydoc's directory.
    """
    revised_path = _get_revised_path(sys.path, sys.argv[0])
    jeśli revised_path jest nie Nic:
        sys.path[:] = revised_path


definiuj cli():
    """Command-line interface (looks at sys.argv to decide what to do)."""
    importuj getopt
    klasa BadUsage(Wyjątek): pomiń

    _adjust_cli_sys_path()

    spróbuj:
        opts, args = getopt.getopt(sys.argv[1:], 'bk:n:p:w')
        writing = Fałsz
        start_server = Fałsz
        open_browser = Fałsz
        port = 0
        hostname = 'localhost'
        dla opt, val wewnątrz opts:
            jeśli opt == '-b':
                start_server = Prawda
                open_browser = Prawda
            jeśli opt == '-k':
                apropos(val)
                zwróć
            jeśli opt == '-p':
                start_server = Prawda
                port = val
            jeśli opt == '-w':
                writing = Prawda
            jeśli opt == '-n':
                start_server = Prawda
                hostname = val

        jeśli start_server:
            browse(port, hostname=hostname, open_browser=open_browser)
            zwróć

        jeśli nie args: podnieś BadUsage
        dla arg wewnątrz args:
            jeśli ispath(arg) oraz nie os.path.exists(arg):
                wyświetl('file %r does not exist' % arg)
                sys.exit(1)
            spróbuj:
                jeśli ispath(arg) oraz os.path.isfile(arg):
                    arg = importfile(arg)
                jeśli writing:
                    jeśli ispath(arg) oraz os.path.isdir(arg):
                        writedocs(arg)
                    inaczej:
                        writedoc(arg)
                inaczej:
                    help.help(arg, is_cli=Prawda)
            wyjąwszy (BłądImportu, ErrorDuringImport) jako value:
                wyświetl(value)
                sys.exit(1)

    wyjąwszy (getopt.error, BadUsage):
        cmd = os.path.splitext(os.path.basename(sys.argv[0]))[0]
        wyświetl("""pydoc - the Python documentation tool

{cmd} <name> ...
    Show text documentation on something.  <name> may be the name of a
    Python keyword, topic, function, module, or package, or a dotted
    reference to a class or function within a module or module in a
    package.  If <name> contains a '{sep}', it is used as the path to a
    Python source file to document. If name is 'keywords', 'topics',
    or 'modules', a listing of these things is displayed.

{cmd} -k <keyword>
    Search for a keyword in the synopsis lines of all available modules.

{cmd} -n <hostname>
    Start an HTTP server with the given hostname (default: localhost).

{cmd} -p <port>
    Start an HTTP server on the given port on the local machine.  Port
    number 0 can be used to get an arbitrary unused port.

{cmd} -b
    Start an HTTP server on an arbitrary unused port and open a web browser
    to interactively browse documentation.  This option can be used in
    combination with -n and/or -p.

{cmd} -w <name> ...
    Write out the HTML documentation for a module to a file in the current
    directory.  If <name> contains a '{sep}', it is treated as a filename; if
    it names a directory, documentation is written for all the contents.
""".format(cmd=cmd, sep=os.sep))

jeśli __name__ == '__main__':
    cli()
