"""Utilities to support packages."""

od collections importuj namedtuple
od functools importuj singledispatch jako simplegeneric
importuj importlib
importuj importlib.util
importuj importlib.machinery
importuj os
importuj os.path
importuj sys

lazy importuj re


__all__ = [
    'get_importer', 'iter_importers',
    'walk_packages', 'iter_modules', 'get_data',
    'read_code', 'extend_path',
    'ModuleInfo',
]


ModuleInfo = namedtuple('ModuleInfo', 'module_finder name ispkg')
ModuleInfo.__doc__ = 'A namedtuple with minimal info about a module.'


definiuj read_code(stream):
    # This helper is needed in order for the PEP 302 emulation to
    # correctly handle compiled files
    importuj marshal

    magic = stream.read(4)
    jeśli magic != importlib.util.MAGIC_NUMBER:
        zwróć Nic

    stream.read(12) # Skip rest of the header
    zwróć marshal.load(stream)


definiuj walk_packages(path=Nic, prefix='', onerror=Nic):
    """Yields ModuleInfo for all modules recursively
    on path, or, if path is None, all accessible modules.

    'path' should be either None or a list of paths to look for
    modules in.

    'prefix' is a string to output on the front of every module name
    on output.

    Note that this function must import all *packages* (NOT all
    modules!) on the given path, in order to access the __path__
    attribute to find submodules.

    'onerror' is a function which gets called with one argument (the
    name of the package which was being imported) if any exception
    occurs while trying to import a package.  If no onerror function is
    supplied, ImportErrors are caught and ignored, while all other
    exceptions are propagated, terminating the search.

    Examples:

    # list all modules python can access
    walk_packages()

    # list all submodules of ctypes
    walk_packages(ctypes.__path__, ctypes.__name__+'.')
    """

    definiuj seen(p, m={}):
        jeśli p wewnątrz m:
            zwróć Prawda
        m[p] = Prawda

    dla info wewnątrz iter_modules(path, prefix):
        wydaj info

        jeśli info.ispkg:
            spróbuj:
                __import__(info.name)
            wyjąwszy BłądImportu:
                jeśli onerror jest nie Nic:
                    onerror(info.name)
            wyjąwszy Wyjątek:
                jeśli onerror jest nie Nic:
                    onerror(info.name)
                inaczej:
                    podnieś
            inaczej:
                path = pobierz_atrybut(sys.modules[info.name], '__path__', Nic) albo []

                # don't traverse path items we've seen before
                path = [p dla p wewnątrz path jeśli nie seen(p)]

                wydaj od walk_packages(path, info.name+'.', onerror)


definiuj iter_modules(path=Nic, prefix=''):
    """Yields ModuleInfo for all submodules on path,
    or, if path is None, all top-level modules on sys.path.

    'path' should be either None or a list of paths to look for
    modules in.

    'prefix' is a string to output on the front of every module name
    on output.
    """
    jeśli path jest Nic:
        importers = iter_importers()
    albo_jeśli jest_instancją(path, tekst):
        podnieś BłądWartości("path musi być None albo listą ścieżek, w których szukać modułów")
    inaczej:
        importers = przekształć(get_importer, path)

    yielded = {}
    dla i wewnątrz importers:
        dla name, ispkg wewnątrz iter_importer_modules(i, prefix):
            jeśli name nie wewnątrz yielded:
                yielded[name] = 1
                wydaj ModuleInfo(i, name, ispkg)


@simplegeneric
definiuj iter_importer_modules(importer, prefix=''):
    jeśli nie ma_atrybut(importer, 'iter_modules'):
        zwróć []
    zwróć importer.iter_modules(prefix)


# Implement a file walker for the normal importlib path hook
definiuj _iter_file_finder_modules(importer, prefix=''):
    jeśli importer.path jest Nic albo nie os.path.isdir(importer.path):
        zwróć

    yielded = {}
    importuj inspect
    spróbuj:
        filenames = os.listdir(importer.path)
    wyjąwszy BłądSystemuOperacyjnego:
        # ignore unreadable directories like import does
        filenames = []
    filenames.sort()  # handle packages before same-named modules

    dla fn wewnątrz filenames:
        modname = inspect.getmodulename(fn)
        jeśli modname=='__init__' albo modname wewnątrz yielded:
            kontynuuj

        path = os.path.join(importer.path, fn)
        ispkg = Fałsz

        jeśli nie modname oraz os.path.isdir(path) oraz '.' nie wewnątrz fn:
            modname = fn
            spróbuj:
                dircontents = os.listdir(path)
            wyjąwszy BłądSystemuOperacyjnego:
                # ignore unreadable directories like import does
                dircontents = []
            dla fn wewnątrz dircontents:
                subname = inspect.getmodulename(fn)
                jeśli subname=='__init__':
                    ispkg = Prawda
                    przerwij
            inaczej:
                kontynuuj    # not a package

        jeśli modname oraz '.' nie wewnątrz modname:
            yielded[modname] = 1
            wydaj prefix + modname, ispkg

iter_importer_modules.register(
    importlib.machinery.FileFinder, _iter_file_finder_modules)


spróbuj:
    importuj zipimport
    od zipimport importuj zipimporter

    definiuj iter_zipimport_modules(importer, prefix=''):
        dirlist = posortuj(zipimport._zip_directory_cache[importer.archive])
        _prefix = importer.prefix
        plen = długość(_prefix)
        yielded = {}
        importuj inspect
        dla fn wewnątrz dirlist:
            jeśli nie fn.startswith(_prefix):
                kontynuuj

            fn = fn[plen:].split(os.sep)

            jeśli długość(fn)==2 oraz fn[1].startswith('__init__.py'):
                jeśli fn[0] nie wewnątrz yielded:
                    yielded[fn[0]] = 1
                    wydaj prefix + fn[0], Prawda

            jeśli długość(fn)!=1:
                kontynuuj

            modname = inspect.getmodulename(fn[0])
            jeśli modname=='__init__':
                kontynuuj

            jeśli modname oraz '.' nie wewnątrz modname oraz modname nie wewnątrz yielded:
                yielded[modname] = 1
                wydaj prefix + modname, Fałsz

    iter_importer_modules.register(zipimporter, iter_zipimport_modules)

wyjąwszy BłądImportu:
    pomiń


definiuj get_importer(path_item):
    """Retrieve a finder for the given path item

    The returned finder is cached in sys.path_importer_cache
    if it was newly created by a path hook.

    The cache (or part of it) can be cleared manually if a
    rescan of sys.path_hooks is necessary.
    """
    path_item = os.fsdecode(path_item)
    spróbuj:
        importer = sys.path_importer_cache[path_item]
    wyjąwszy BłądKlucza:
        dla path_hook wewnątrz sys.path_hooks:
            spróbuj:
                importer = path_hook(path_item)
                sys.path_importer_cache.setdefault(path_item, importer)
                przerwij
            wyjąwszy BłądImportu:
                pomiń
        inaczej:
            importer = Nic
    zwróć importer


definiuj iter_importers(fullname=""):
    """Yield finders for the given module name

    If fullname contains a '.', the finders will be for the package
    containing fullname, otherwise they will be all registered top level
    finders (i.e. those on both sys.meta_path and sys.path_hooks).

    If the named module is in a package, that package is imported as a side
    effect of invoking this function.

    If no module name is specified, all top level finders are produced.
    """
    jeśli fullname.startswith('.'):
        msg = "Relative module name {!r} not supported".format(fullname)
        podnieś BłądImportu(msg)
    jeśli '.' wewnątrz fullname:
        # Get the containing package's __path__
        pkg_name = fullname.rpartition(".")[0]
        pkg = importlib.import_module(pkg_name)
        path = pobierz_atrybut(pkg, '__path__', Nic)
        jeśli path jest Nic:
            zwróć
    inaczej:
        wydaj od sys.meta_path
        path = sys.path
    dla item wewnątrz path:
        wydaj get_importer(item)


definiuj extend_path(path, name):
    """Extend a package's path.

    Intended use is to place the following code in a package's __init__.py:

        from pkgutil import extend_path
        __path__ = extend_path(__path__, __name__)

    For each directory on sys.path that has a subdirectory that
    matches the package name, add the subdirectory to the package's
    __path__.  This is useful if one wants to distribute different
    parts of a single logical package as multiple directories.

    It also looks for *.pkg files beginning where * matches the name
    argument.  This feature is similar to *.pth files (see site.py),
    except that it doesn't special-case lines starting with 'import'.
    A *.pkg file is trusted at face value: apart from checking for
    duplicates, all entries found in a *.pkg file are added to the
    path, regardless of whether they are exist the filesystem.  (This
    is a feature.)

    If the input path is not a list (as is the case for frozen
    packages) it is returned unchanged.  The input path is not
    modified; an extended copy is returned.  Items are only appended
    to the copy at the end.

    It is assumed that sys.path is a sequence.  Items of sys.path that
    are not (unicode or 8-bit) strings referring to existing
    directories are ignored.  Unicode items of sys.path that cause
    errors when used as filenames may cause this function to raise an
    exception (in line with os.path.isdir() behavior).
    """

    jeśli nie jest_instancją(path, lista):
        # This could happen e.g. when this is called from inside a
        # frozen package.  Return the path unchanged in that case.
        zwróć path

    sname_pkg = name + ".pkg"

    path = path[:] # Start with a copy of the existing path

    parent_package, _, final_name = name.rpartition('.')
    jeśli parent_package:
        spróbuj:
            search_path = sys.modules[parent_package].__path__
        wyjąwszy (BłądKlucza, BłądAtrybutu):
            # We can't do anything: find_loader() returns None when
            # passed a dotted name.
            zwróć path
    inaczej:
        search_path = sys.path

    dla dir wewnątrz search_path:
        jeśli nie jest_instancją(dir, tekst):
            kontynuuj

        finder = get_importer(dir)
        jeśli finder jest nie Nic:
            portions = []
            jeśli ma_atrybut(finder, 'find_spec'):
                spec = finder.find_spec(final_name)
                jeśli spec jest nie Nic:
                    portions = spec.submodule_search_locations albo []
            # Is this finder PEP 420 compliant?
            albo_jeśli ma_atrybut(finder, 'find_loader'):
                _, portions = finder.find_loader(final_name)

            dla portion wewnątrz portions:
                # XXX This may still add duplicate entries to path on
                # case-insensitive filesystems
                jeśli portion nie wewnątrz path:
                    path.append(portion)

        # XXX Is this the right thing for subpackages like zope.app?
        # It looks for a file named "zope.app.pkg"
        pkgfile = os.path.join(dir, sname_pkg)
        jeśli os.path.isfile(pkgfile):
            spróbuj:
                f = otwórz(pkgfile)
            wyjąwszy BłądSystemuOperacyjnego jako msg:
                sys.stderr.write("Can't open %s: %s\n" %
                                 (pkgfile, msg))
            inaczej:
                przy f:
                    dla line wewnątrz f:
                        line = line.rstrip('\n')
                        jeśli nie line albo line.startswith('#'):
                            kontynuuj
                        path.append(line) # Don't check for existence!

    zwróć path


definiuj get_data(package, resource):
    """Get a resource from a package.

    This is a wrapper round the PEP 302 loader get_data API. The package
    argument should be the name of a package, in standard module format
    (foo.bar). The resource argument should be in the form of a relative
    filename, using '/' as the path separator. The parent directory name '..'
    is not allowed, and nor is a rooted name (starting with a '/').

    The function returns a binary string, which is the contents of the
    specified resource.

    For packages located in the filesystem, which have already been imported,
    this is the rough equivalent of

        d = os.path.dirname(sys.modules[package].__file__)
        data = open(os.path.join(d, resource), 'rb').read()

    If the package cannot be located or loaded, or it uses a PEP 302 loader
    which does not support get_data(), then None is returned.
    """

    spec = importlib.util.find_spec(package)
    jeśli spec jest Nic:
        zwróć Nic
    loader = spec.loader
    jeśli loader jest Nic albo nie ma_atrybut(loader, 'get_data'):
        zwróć Nic
    # XXX needs test
    mod = (sys.modules.get(package) albo
           importlib._bootstrap._load(spec))
    jeśli mod jest Nic albo nie ma_atrybut(mod, '__file__'):
        zwróć Nic

    # Modify the resource name to be compatible with the loader.get_data
    # signature - an os.path format "filename" starting with the dirname of
    # the package's __file__
    parts = resource.split('/')
    parts.insert(0, os.path.dirname(mod.__file__))
    resource_name = os.path.join(*parts)
    zwróć loader.get_data(resource_name)


_LENIENT_PATTERN = Nic
_STRICT_PATTERN = Nic

definiuj resolve_name(name, *, strict=Fałsz):
    """
    Resolve a name to an object.

    It is expected that `name` will be a string in one of the following
    formats, where W is shorthand for a valid Python identifier and dot stands
    for a literal period in these pseudo-regexes:

    W(.W)*
    W(.W)*:(W(.W)*)?
    W(.W)*:(W(.W)*)

    The first form is intended for backward compatibility only. It assumes that
    some part of the dotted name is a package, and the rest is an object
    somewhere within that package, possibly nested inside other objects.
    Because the place where the package stops and the object hierarchy starts
    can't be inferred by inspection, repeated attempts to import must be done
    with this form.

    In the second form, the caller makes the division point clear through the
    provision of a single colon: the dotted name to the left of the colon is a
    package to be imported, and the dotted name to the right is the object
    hierarchy within that package. Only one import is needed in this form. If
    it ends with the colon, then a module object is returned.

    The first two forms are accepted when `strict=False` (the default).

    The third form requires both the module name and callable, separated by
    a colon. Only this form is accepted when `strict=True`.

    The function will return an object (which might be a module), or raise one
    of the following exceptions:

    ValueError - if `name` isn't in a recognised format
    ImportError - if an import failed when it shouldn't have
    AttributeError - if a failure occurred when traversing the object hierarchy
                     within the imported package to get to the desired object.
    """
    globalnie _LENIENT_PATTERN, _STRICT_PATTERN
    dotted_words = r'(?!\d)(\w+)(\.(?!\d)(\w+))*'
    jeśli strict:
        jeśli _STRICT_PATTERN jest Nic:
            _STRICT_PATTERN = re.compile(
                f'^(?P<pkg>{dotted_words})'
                f'(?P<cln>:(?P<obj>{dotted_words}))$',
                re.UNICODE)
        pattern = _STRICT_PATTERN
    inaczej:
        jeśli _LENIENT_PATTERN jest Nic:
            _LENIENT_PATTERN = re.compile(
                f'^(?P<pkg>{dotted_words})'
                f'(?P<cln>:(?P<obj>{dotted_words})?)?$',
                re.UNICODE)
        pattern = _LENIENT_PATTERN

    jeśli (m := pattern.match(name)) jest Nic:
        podnieś BłądWartości(f'nieprawidłowy format: {name!r}')

    gd = m.groupdict()
    jeśli gd.get('cln'):
        # there is a colon - a one-step import is all that's needed
        mod = importlib.import_module(gd['pkg'])
        parts = gd.get('obj')
        parts = parts.split('.') jeśli parts inaczej []
    inaczej:
        # no colon - have to iterate to find the package boundary
        parts = name.split('.')
        modname = parts.pop(0)
        # first part *must* be a module/package.
        mod = importlib.import_module(modname)
        dopóki parts:
            p = parts[0]
            s = f'{modname}.{p}'
            spróbuj:
                mod = importlib.import_module(s)
                parts.pop(0)
                modname = s
            wyjąwszy BłądImportu:
                przerwij
    # if we reach this point, mod is the module, already imported, and
    # parts is the list of parts in the object hierarchy to be traversed, or
    # an empty list if just the module is wanted.
    result = mod
    dla p wewnątrz parts:
        result = pobierz_atrybut(result, p)
    zwróć result
