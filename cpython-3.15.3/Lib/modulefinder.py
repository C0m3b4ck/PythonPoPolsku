"""Find modules used by a script, using introspection."""

importuj dis
importuj importlib._bootstrap_external
importuj importlib.machinery
importuj marshal
importuj os
importuj io
importuj sys

# Old imp constants:

_SEARCH_ERROR = 0
_PY_SOURCE = 1
_PY_COMPILED = 2
_C_EXTENSION = 3
_PKG_DIRECTORY = 5
_C_BUILTIN = 6
_PY_FROZEN = 7

# Modulefinder does a good job at simulating Python's, but it can not
# handle __path__ modifications packages make at runtime.  Therefore there
# is a mechanism whereby you can register extra paths in this map for a
# package, and it will be honored.

# Note this is a mapping is lists of paths.
packagePathMap = {}

# A Public interface
definiuj AddPackagePath(packagename, path):
    packagePathMap.setdefault(packagename, []).append(path)

replacePackageMap = {}

# This ReplacePackage mechanism allows modulefinder to work around
# situations in which a package injects itself under the name
# of another package into sys.modules at runtime by calling
# ReplacePackage("real_package_name", "faked_package_name")
# before running ModuleFinder.

definiuj ReplacePackage(oldname, newname):
    replacePackageMap[oldname] = newname


definiuj _find_module(name, path=Nic):
    """An importlib reimplementation of imp.find_module (for our purposes)."""

    # It's necessary to clear the caches for our Finder first, in case any
    # modules are being added/deleted/modified at runtime. In particular,
    # test_modulefinder.py changes file tree contents in a cache-breaking way:

    importlib.machinery.PathFinder.invalidate_caches()

    spec = importlib.machinery.PathFinder.find_spec(name, path)

    jeśli spec jest Nic:
        podnieś BłądImportu("Brak modułu o nazwie {name!r}".format(name=name), name=name)

    # Some special cases:

    jeśli spec.loader jest importlib.machinery.BuiltinImporter:
        zwróć Nic, Nic, ("", "", _C_BUILTIN)

    jeśli spec.loader jest importlib.machinery.FrozenImporter:
        zwróć Nic, Nic, ("", "", _PY_FROZEN)

    file_path = spec.origin

    # On namespace packages, spec.loader might be None, but
    # spec.submodule_search_locations should always be set — check it instead.
    jeśli jest_instancją(spec.submodule_search_locations, importlib.machinery.NamespacePath):
        zwróć Nic, spec.submodule_search_locations, ("", "", _PKG_DIRECTORY)

    jeśli spec.loader.is_package(name):  # non-namespace package
        zwróć Nic, os.path.dirname(file_path), ("", "", _PKG_DIRECTORY)

    jeśli jest_instancją(spec.loader, importlib.machinery.SourceFileLoader):
        kind = _PY_SOURCE

    albo_jeśli jest_instancją(
        spec.loader, (
            importlib.machinery.ExtensionFileLoader,
            importlib.machinery.AppleFrameworkLoader,
        )
    ):
        kind = _C_EXTENSION

    albo_jeśli jest_instancją(spec.loader, importlib.machinery.SourcelessFileLoader):
        kind = _PY_COMPILED

    inaczej:  # Should never happen.
        zwróć Nic, Nic, ("", "", _SEARCH_ERROR)

    file = io.open_code(file_path)
    suffix = os.path.splitext(file_path)[-1]

    zwróć file, file_path, (suffix, "rb", kind)


klasa Module:

    definiuj __init__(self, name, file=Nic, path=Nic):
        self.__name__ = name
        self.__file__ = file
        self.__path__ = path
        self.__code__ = Nic
        # The set of global names that are assigned to in the module.
        # This includes those names imported through starimports of
        # Python modules.
        self.globalnames = {}
        # The set of starimports this module did that could not be
        # resolved, ie. a starimport from a non-Python module.
        self.starimports = {}

    definiuj __repr__(self):
        s = "Module(%r" % (self.__name__,)
        jeśli self.__file__ jest nie Nic:
            s = s + ", %r" % (self.__file__,)
        jeśli self.__path__ jest nie Nic:
            s = s + ", %r" % (self.__path__,)
        s = s + ")"
        zwróć s

klasa ModuleFinder:

    definiuj __init__(self, path=Nic, debug=0, excludes=Nic, replace_paths=Nic):
        jeśli path jest Nic:
            path = sys.path
        self.path = path
        self.modules = {}
        self.badmodules = {}
        self.debug = debug
        self.indent = 0
        self.excludes = excludes jeśli excludes jest nie Nic inaczej []
        self.replace_paths = replace_paths jeśli replace_paths jest nie Nic inaczej []
        self.processed_paths = []   # Used in debugging only

    definiuj msg(self, level, str, *args):
        jeśli level <= self.debug:
            dla i wewnątrz zakres(self.indent):
                wyświetl("   ", end=' ')
            wyświetl(str, end=' ')
            dla arg wewnątrz args:
                wyświetl(reprezentacja(arg), end=' ')
            wyświetl()

    definiuj msgin(self, *args):
        level = args[0]
        jeśli level <= self.debug:
            self.indent = self.indent + 1
            self.msg(*args)

    definiuj msgout(self, *args):
        level = args[0]
        jeśli level <= self.debug:
            self.indent = self.indent - 1
            self.msg(*args)

    definiuj run_script(self, pathname):
        self.msg(2, "run_script", pathname)
        przy io.open_code(pathname) jako fp:
            stuff = ("", "rb", _PY_SOURCE)
            self.load_module('__main__', fp, pathname, stuff)

    definiuj load_file(self, pathname):
        dir, name = os.path.split(pathname)
        name, ext = os.path.splitext(name)
        przy io.open_code(pathname) jako fp:
            stuff = (ext, "rb", _PY_SOURCE)
            self.load_module(name, fp, pathname, stuff)

    definiuj import_hook(self, name, caller=Nic, fromlist=Nic, level=-1):
        self.msg(3, "import_hook", name, caller, fromlist, level)
        parent = self.determine_parent(caller, level=level)
        q, tail = self.find_head_package(parent, name)
        m = self.load_tail(q, tail)
        jeśli nie fromlist:
            zwróć q
        jeśli m.__path__:
            self.ensure_fromlist(m, fromlist)
        zwróć Nic

    definiuj determine_parent(self, caller, level=-1):
        self.msgin(4, "determine_parent", caller, level)
        jeśli nie caller albo level == 0:
            self.msgout(4, "determine_parent -> None")
            zwróć Nic
        pname = caller.__name__
        jeśli level >= 1: # relative import
            jeśli caller.__path__:
                level -= 1
            jeśli level == 0:
                parent = self.modules[pname]
                zapewnij parent jest caller
                self.msgout(4, "determine_parent ->", parent)
                zwróć parent
            jeśli pname.count(".") < level:
                podnieś BłądImportu("względna ścieżka importu zbyt głęboka")
            pname = ".".join(pname.split(".")[:-level])
            parent = self.modules[pname]
            self.msgout(4, "determine_parent ->", parent)
            zwróć parent
        jeśli caller.__path__:
            parent = self.modules[pname]
            zapewnij caller jest parent
            self.msgout(4, "determine_parent ->", parent)
            zwróć parent
        jeśli '.' wewnątrz pname:
            i = pname.rfind('.')
            pname = pname[:i]
            parent = self.modules[pname]
            zapewnij parent.__name__ == pname
            self.msgout(4, "determine_parent ->", parent)
            zwróć parent
        self.msgout(4, "determine_parent -> None")
        zwróć Nic

    definiuj find_head_package(self, parent, name):
        self.msgin(4, "find_head_package", parent, name)
        jeśli '.' wewnątrz name:
            i = name.find('.')
            head = name[:i]
            tail = name[i+1:]
        inaczej:
            head = name
            tail = ""
        jeśli parent:
            qname = "%s.%s" % (parent.__name__, head)
        inaczej:
            qname = head
        q = self.import_module(head, qname, parent)
        jeśli q:
            self.msgout(4, "find_head_package ->", (q, tail))
            zwróć q, tail
        jeśli parent:
            qname = head
            parent = Nic
            q = self.import_module(head, qname, parent)
            jeśli q:
                self.msgout(4, "find_head_package ->", (q, tail))
                zwróć q, tail
        self.msgout(4, "raise ImportError: No module named", qname)
        podnieś BłądImportu("Brak modułu o nazwie " + qname)

    definiuj load_tail(self, q, tail):
        self.msgin(4, "load_tail", q, tail)
        m = q
        dopóki tail:
            i = tail.find('.')
            jeśli i < 0: i = długość(tail)
            head, tail = tail[:i], tail[i+1:]
            mname = "%s.%s" % (m.__name__, head)
            m = self.import_module(head, mname, m)
            jeśli nie m:
                self.msgout(4, "raise ImportError: No module named", mname)
                podnieś BłądImportu("Brak modułu o nazwie " + mname)
        self.msgout(4, "load_tail ->", m)
        zwróć m

    definiuj ensure_fromlist(self, m, fromlist, recursive=0):
        self.msg(4, "ensure_fromlist", m, fromlist, recursive)
        dla sub wewnątrz fromlist:
            jeśli sub == "*":
                jeśli nie recursive:
                    all = self.find_all_submodules(m)
                    jeśli all:
                        self.ensure_fromlist(m, all, 1)
            albo_jeśli nie ma_atrybut(m, sub):
                subname = "%s.%s" % (m.__name__, sub)
                submod = self.import_module(sub, subname, m)
                jeśli nie submod:
                    podnieś BłądImportu("Brak modułu o nazwie " + subname)

    definiuj find_all_submodules(self, m):
        jeśli nie m.__path__:
            zwróć
        modules = {}
        # 'suffixes' used to be a list hardcoded to [".py", ".pyc"].
        # But we must also collect Python extension modules - although
        # we cannot separate normal dlls from Python extensions.
        suffixes = []
        suffixes += importlib.machinery.EXTENSION_SUFFIXES[:]
        suffixes += importlib.machinery.SOURCE_SUFFIXES[:]
        suffixes += importlib.machinery.BYTECODE_SUFFIXES[:]
        dla dir wewnątrz m.__path__:
            spróbuj:
                names = os.listdir(dir)
            wyjąwszy BłądSystemuOperacyjnego:
                self.msg(2, "can't list directory", dir)
                kontynuuj
            dla name wewnątrz names:
                mod = Nic
                dla suff wewnątrz suffixes:
                    n = długość(suff)
                    jeśli name[-n:] == suff:
                        mod = name[:-n]
                        przerwij
                jeśli mod oraz mod != "__init__":
                    modules[mod] = mod
        zwróć modules.keys()

    definiuj import_module(self, partname, fqname, parent):
        self.msgin(3, "import_module", partname, fqname, parent)
        spróbuj:
            m = self.modules[fqname]
        wyjąwszy BłądKlucza:
            pomiń
        inaczej:
            self.msgout(3, "import_module ->", m)
            zwróć m
        jeśli fqname wewnątrz self.badmodules:
            self.msgout(3, "import_module -> None")
            zwróć Nic
        jeśli parent oraz parent.__path__ jest Nic:
            self.msgout(3, "import_module -> None")
            zwróć Nic
        spróbuj:
            fp, pathname, stuff = self.find_module(partname,
                                                   parent oraz parent.__path__, parent)
        wyjąwszy BłądImportu:
            self.msgout(3, "import_module ->", Nic)
            zwróć Nic

        spróbuj:
            m = self.load_module(fqname, fp, pathname, stuff)
        w_końcu:
            jeśli fp:
                fp.close()
        jeśli parent:
            ustaw_atrybut(parent, partname, m)
        self.msgout(3, "import_module ->", m)
        zwróć m

    definiuj load_module(self, fqname, fp, pathname, file_info):
        suffix, mode, type = file_info
        self.msgin(2, "load_module", fqname, fp oraz "fp", pathname)
        jeśli type == _PKG_DIRECTORY:
            m = self.load_package(fqname, pathname)
            self.msgout(2, "load_module ->", m)
            zwróć m
        jeśli type == _PY_SOURCE:
            co = skompiluj(fp.read(), pathname, 'exec', module=fqname)
        albo_jeśli type == _PY_COMPILED:
            spróbuj:
                data = fp.read()
                importlib._bootstrap_external._classify_pyc(data, fqname, {})
            wyjąwszy BłądImportu jako exc:
                self.msgout(2, "raise ImportError: " + tekst(exc), pathname)
                podnieś
            co = marshal.loads(widok_pamięci(data)[16:])
        inaczej:
            co = Nic
        m = self.add_module(fqname)
        m.__file__ = pathname
        jeśli co:
            jeśli self.replace_paths:
                co = self.replace_paths_in_code(co)
            m.__code__ = co
            self.scan_code(co, m)
        self.msgout(2, "load_module ->", m)
        zwróć m

    definiuj _add_badmodule(self, name, caller):
        jeśli name nie wewnątrz self.badmodules:
            self.badmodules[name] = {}
        jeśli caller:
            self.badmodules[name][caller.__name__] = 1
        inaczej:
            self.badmodules[name]["-"] = 1

    definiuj _safe_import_hook(self, name, caller, fromlist, level=-1):
        # wrapper for self.import_hook() that won't raise ImportError
        jeśli name wewnątrz self.badmodules:
            self._add_badmodule(name, caller)
            zwróć
        spróbuj:
            self.import_hook(name, caller, level=level)
        wyjąwszy BłądImportu jako msg:
            self.msg(2, "ImportError:", tekst(msg))
            self._add_badmodule(name, caller)
        wyjąwszy BłądSkładni jako msg:
            self.msg(2, "SyntaxError:", tekst(msg))
            self._add_badmodule(name, caller)
        inaczej:
            jeśli fromlist:
                dla sub wewnątrz fromlist:
                    fullname = name + "." + sub
                    jeśli fullname wewnątrz self.badmodules:
                        self._add_badmodule(fullname, caller)
                        kontynuuj
                    spróbuj:
                        self.import_hook(name, caller, [sub], level=level)
                    wyjąwszy BłądImportu jako msg:
                        self.msg(2, "ImportError:", tekst(msg))
                        self._add_badmodule(fullname, caller)

    definiuj scan_opcodes(self, co):
        # Scan the code, and yield 'interesting' opcode combinations
        dla name wewnątrz dis._find_store_names(co):
            wydaj "store", (name,)
        dla name, level, fromlist wewnątrz dis._find_imports(co):
            jeśli level == 0:  # absolute import
                wydaj "absolute_import", (fromlist, name)
            inaczej:  # relative import
                wydaj "relative_import", (level, fromlist, name)

    definiuj scan_code(self, co, m):
        scanner = self.scan_opcodes
        dla what, args wewnątrz scanner(co):
            jeśli what == "store":
                name, = args
                m.globalnames[name] = 1
            albo_jeśli what == "absolute_import":
                fromlist, name = args
                have_star = 0
                jeśli fromlist jest nie Nic:
                    jeśli "*" wewnątrz fromlist:
                        have_star = 1
                    fromlist = [f dla f wewnątrz fromlist jeśli f != "*"]
                self._safe_import_hook(name, m, fromlist, level=0)
                jeśli have_star:
                    # We've encountered an "import *". If it is a Python module,
                    # the code has already been parsed and we can suck out the
                    # global names.
                    mm = Nic
                    jeśli m.__path__:
                        # At this point we don't know whether 'name' is a
                        # submodule of 'm' or a global module. Let's just try
                        # the full name first.
                        mm = self.modules.get(m.__name__ + "." + name)
                    jeśli mm jest Nic:
                        mm = self.modules.get(name)
                    jeśli mm jest nie Nic:
                        m.globalnames.update(mm.globalnames)
                        m.starimports.update(mm.starimports)
                        jeśli mm.__code__ jest Nic:
                            m.starimports[name] = 1
                    inaczej:
                        m.starimports[name] = 1
            albo_jeśli what == "relative_import":
                level, fromlist, name = args
                jeśli name:
                    self._safe_import_hook(name, m, fromlist, level=level)
                inaczej:
                    parent = self.determine_parent(m, level=level)
                    self._safe_import_hook(parent.__name__, Nic, fromlist, level=0)
            inaczej:
                # We don't expect anything else from the generator.
                podnieś BłądWykonania(what)

        dla c wewnątrz co.co_consts:
            jeśli jest_instancją(c, rodzaj(co)):
                self.scan_code(c, m)

    definiuj load_package(self, fqname, pathname):
        self.msgin(2, "load_package", fqname, pathname)
        newname = replacePackageMap.get(fqname)
        jeśli newname:
            fqname = newname
        m = self.add_module(fqname)

        jeśli jest_instancją(pathname, importlib.machinery.NamespacePath):
            m.__path__ = pathname
            zwróć m

        m.__file__ = pathname
        m.__path__ = [pathname]

        # As per comment at top of file, simulate runtime __path__ additions.
        m.__path__ = m.__path__ + packagePathMap.get(fqname, [])

        fp, buf, stuff = self.find_module("__init__", m.__path__)
        spróbuj:
            self.load_module(fqname, fp, buf, stuff)
            self.msgout(2, "load_package ->", m)
            zwróć m
        w_końcu:
            jeśli fp:
                fp.close()

    definiuj add_module(self, fqname):
        jeśli fqname wewnątrz self.modules:
            zwróć self.modules[fqname]
        self.modules[fqname] = m = Module(fqname)
        zwróć m

    definiuj find_module(self, name, path, parent=Nic):
        jeśli parent jest nie Nic:
            # assert path is not None
            fullname = parent.__name__+'.'+name
        inaczej:
            fullname = name
        jeśli fullname wewnątrz self.excludes:
            self.msgout(3, "find_module -> Excluded", fullname)
            podnieś BłądImportu(name)

        jeśli path jest Nic:
            jeśli name wewnątrz sys.builtin_module_names:
                zwróć (Nic, Nic, ("", "", _C_BUILTIN))

            path = self.path

        zwróć _find_module(name, path)

    definiuj report(self):
        """Print a report to stdout, listing the found modules with their
        paths, as well as modules that are missing, or seem to be missing.
        """
        wyświetl()
        wyświetl("  %-25s %s" % ("Name", "File"))
        wyświetl("  %-25s %s" % ("----", "----"))
        # Print modules found
        keys = posortuj(self.modules.keys())
        dla key wewnątrz keys:
            m = self.modules[key]
            jeśli m.__path__:
                wyświetl("P", end=' ')
            inaczej:
                wyświetl("m", end=' ')
            wyświetl("%-25s" % key, m.__file__ albo "")

        # Print missing modules
        missing, maybe = self.any_missing_maybe()
        jeśli missing:
            wyświetl()
            wyświetl("Missing modules:")
            dla name wewnątrz missing:
                mods = posortuj(self.badmodules[name].keys())
                wyświetl("?", name, "imported from", ', '.join(mods))
        # Print modules that may be missing, but then again, maybe not...
        jeśli maybe:
            wyświetl()
            wyświetl("Submodules that appear to be missing, but could also be", end=' ')
            wyświetl("global names in the parent package:")
            dla name wewnątrz maybe:
                mods = posortuj(self.badmodules[name].keys())
                wyświetl("?", name, "imported from", ', '.join(mods))

    definiuj any_missing(self):
        """Return a list of modules that appear to be missing. Use
        any_missing_maybe() if you want to know which modules are
        certain to be missing, and which *may* be missing.
        """
        missing, maybe = self.any_missing_maybe()
        zwróć missing + maybe

    definiuj any_missing_maybe(self):
        """Return two lists, one with modules that are certainly missing
        and one with modules that *may* be missing. The latter names could
        either be submodules *or* just global names in the package.

        The reason it can't always be determined is that it's impossible to
        tell which names are imported when "from module import *" is done
        with an extension module, short of actually importing it.
        """
        missing = []
        maybe = []
        dla name wewnątrz self.badmodules:
            jeśli name wewnątrz self.excludes:
                kontynuuj
            i = name.rfind(".")
            jeśli i < 0:
                missing.append(name)
                kontynuuj
            subname = name[i+1:]
            pkgname = name[:i]
            pkg = self.modules.get(pkgname)
            jeśli pkg jest nie Nic:
                jeśli pkgname wewnątrz self.badmodules[name]:
                    # The package tried to import this module itself and
                    # failed. It's definitely missing.
                    missing.append(name)
                albo_jeśli subname wewnątrz pkg.globalnames:
                    # It's a global in the package: definitely not missing.
                    pomiń
                albo_jeśli pkg.starimports:
                    # It could be missing, but the package did an "import *"
                    # from a non-Python module, so we simply can't be sure.
                    maybe.append(name)
                inaczej:
                    # It's not a global in the package, the package didn't
                    # do funny star imports, it's very likely to be missing.
                    # The symbol could be inserted into the package from the
                    # outside, but since that's not good style we simply list
                    # it missing.
                    missing.append(name)
            inaczej:
                missing.append(name)
        missing.sort()
        maybe.sort()
        zwróć missing, maybe

    definiuj replace_paths_in_code(self, co):
        new_filename = original_filename = os.path.normpath(co.co_filename)
        dla f, r wewnątrz self.replace_paths:
            jeśli original_filename.startswith(f):
                new_filename = r + original_filename[długość(f):]
                przerwij

        jeśli self.debug oraz original_filename nie wewnątrz self.processed_paths:
            jeśli new_filename != original_filename:
                self.msgout(2, "co_filename %r changed to %r" \
                                    % (original_filename,new_filename,))
            inaczej:
                self.msgout(2, "co_filename %r remains unchanged" \
                                    % (original_filename,))
            self.processed_paths.append(original_filename)

        consts = lista(co.co_consts)
        dla i wewnątrz zakres(długość(consts)):
            jeśli jest_instancją(consts[i], rodzaj(co)):
                consts[i] = self.replace_paths_in_code(consts[i])

        zwróć co.replace(co_consts=krotka(consts), co_filename=new_filename)


definiuj test():
    # Parse command line
    importuj getopt
    spróbuj:
        opts, args = getopt.getopt(sys.argv[1:], "dmp:qx:")
    wyjąwszy getopt.error jako msg:
        wyświetl(msg)
        zwróć

    # Process options
    debug = 1
    domods = 0
    addpath = []
    exclude = []
    dla o, a wewnątrz opts:
        jeśli o == '-d':
            debug = debug + 1
        jeśli o == '-m':
            domods = 1
        jeśli o == '-p':
            addpath = addpath + a.split(os.pathsep)
        jeśli o == '-q':
            debug = 0
        jeśli o == '-x':
            exclude.append(a)

    # Provide default arguments
    jeśli nie args:
        script = "hello.py"
    inaczej:
        script = args[0]

    # Set the path based on sys.path and the script directory
    path = sys.path[:]
    path[0] = os.path.dirname(script)
    path = addpath + path
    jeśli debug > 1:
        wyświetl("path:")
        dla item wewnątrz path:
            wyświetl("   ", reprezentacja(item))

    # Create the module finder and turn its crank
    mf = ModuleFinder(path, debug, exclude)
    dla arg wewnątrz args[1:]:
        jeśli arg == '-m':
            domods = 1
            kontynuuj
        jeśli domods:
            jeśli arg[-2:] == '.*':
                mf.import_hook(arg[:-2], Nic, ["*"])
            inaczej:
                mf.import_hook(arg)
        inaczej:
            mf.load_file(arg)
    mf.run_script(script)
    mf.report()
    zwróć mf  # for -i debugging


jeśli __name__ == '__main__':
    spróbuj:
        mf = test()
    wyjąwszy PrzerwanieKlawiatury:
        wyświetl("\n[interrupted]")
