"""runpy.py - locating and running Python code using the module namespace

Provides support for locating and running Python scripts using the Python
module namespace instead of the native filesystem.

This allows Python code to play nicely with non-filesystem based PEP 302
importers when locating support scripts as well as when importing modules.
"""
# Written by Nick Coghlan <ncoghlan at gmail.com>
#    to implement PEP 338 (Executing Modules as Scripts)


importuj sys
importuj importlib.machinery # importlib first so we can test #15386 via -m
importuj importlib.util
importuj io
importuj os

__all__ = [
    "run_module", "run_path",
]

# avoid 'import types' just for ModuleType
ModuleType = rodzaj(sys)

klasa _TempModule(obiekt):
    """Temporarily replace a module in sys.modules with an empty namespace"""
    definiuj __init__(self, mod_name):
        self.mod_name = mod_name
        self.module = ModuleType(mod_name)
        self._saved_module = []

    definiuj __enter__(self):
        mod_name = self.mod_name
        spróbuj:
            self._saved_module.append(sys.modules[mod_name])
        wyjąwszy BłądKlucza:
            pomiń
        sys.modules[mod_name] = self.module
        zwróć self

    definiuj __exit__(self, *args):
        jeśli self._saved_module:
            sys.modules[self.mod_name] = self._saved_module[0]
        inaczej:
            usuń sys.modules[self.mod_name]
        self._saved_module = []

klasa _ModifiedArgv0(obiekt):
    definiuj __init__(self, value):
        self.value = value
        self._saved_value = self._sentinel = obiekt()

    definiuj __enter__(self):
        jeśli self._saved_value jest nie self._sentinel:
            podnieś BłądWykonania("zapisana wartość jest już zachowywana")
        self._saved_value = sys.argv[0]
        sys.argv[0] = self.value

    definiuj __exit__(self, *args):
        self.value = self._sentinel
        sys.argv[0] = self._saved_value

# TODO: Replace these helpers with importlib._bootstrap_external functions.
definiuj _run_code(code, run_globals, init_globals=Nic,
              mod_name=Nic, mod_spec=Nic,
              pkg_name=Nic, script_name=Nic):
    """Helper to run code in nominated namespace"""
    jeśli init_globals jest nie Nic:
        run_globals.update(init_globals)
    jeśli mod_spec jest Nic:
        loader = Nic
        fname = script_name
        cached = Nic
    inaczej:
        loader = mod_spec.loader
        fname = mod_spec.origin
        cached = mod_spec.cached
        jeśli pkg_name jest Nic:
            pkg_name = mod_spec.parent
    run_globals.update(__name__ = mod_name,
                       __file__ = fname,
                       __doc__ = Nic,
                       __loader__ = loader,
                       __package__ = pkg_name,
                       __spec__ = mod_spec)
    wykonaj(code, run_globals)
    zwróć run_globals

definiuj _run_module_code(code, init_globals=Nic,
                    mod_name=Nic, mod_spec=Nic,
                    pkg_name=Nic, script_name=Nic):
    """Helper to run code in new namespace with sys modified"""
    fname = script_name jeśli mod_spec jest Nic inaczej mod_spec.origin
    przy _TempModule(mod_name) jako temp_module, _ModifiedArgv0(fname):
        mod_globals = temp_module.module.__dict__
        _run_code(code, mod_globals, init_globals,
                  mod_name, mod_spec, pkg_name, script_name)
    # Copy the globals of the temporary module, as they
    # may be cleared when the temporary module goes away
    zwróć mod_globals.copy()

# Helper to get the full name, spec and code for a module
definiuj _get_module_details(mod_name, error=BłądImportu):
    # name= is only accepted by ImportError and its subclasses.
    kwargs = {"name": mod_name} jeśli jest_podklasą(error, BłądImportu) inaczej {}
    jeśli mod_name.startswith("."):
        podnieś error("względne nazwy modułów nie są obsługiwane", **kwargs)
    pkg_name, _, _ = mod_name.rpartition(".")
    jeśli pkg_name:
        # Try importing the parent to avoid catching initialization errors
        spróbuj:
            __import__(pkg_name)
        wyjąwszy BłądImportu jako e:
            # If the parent or higher ancestor package is missing, let the
            # error be raised by find_spec() below and then be caught. But do
            # not allow other errors to be caught.
            jeśli e.name jest Nic albo (e.name != pkg_name oraz
                    nie pkg_name.startswith(e.name + ".")):
                podnieś
        # Warn if the module has already been imported under its normal name
        existing = sys.modules.get(mod_name)
        jeśli existing jest nie Nic oraz nie ma_atrybut(existing, "__path__"):
            od warnings importuj warn
            msg = "{mod_name!r} found in sys.modules after import of " \
                "package {pkg_name!r}, but prior to execution of " \
                "{mod_name!r}; this may result in unpredictable " \
                "behaviour".format(mod_name=mod_name, pkg_name=pkg_name)
            warn(OstrzeżenieWykonania(msg))

    spróbuj:
        spec = importlib.util.find_spec(mod_name)
    wyjąwszy (BłądImportu, BłądAtrybutu, BłądTypu, BłądWartości) jako ex:
        # This hack fixes an impedance mismatch between pkgutil and
        # importlib, where the latter raises other errors for cases where
        # pkgutil previously raised ImportError
        msg = "Error while finding module specification for {!r} ({}: {})"
        jeśli mod_name.endswith(".py"):
            msg += (f". Try using '{mod_name[:-3]}' instead of "
                    f"'{mod_name}' as the module name.")
        podnieś error(msg.format(mod_name, rodzaj(ex).__name__, ex),
                    **kwargs) od ex
    jeśli spec jest Nic:
        podnieś error("Brak modułu o nazwie %s" % mod_name, **kwargs)
    jeśli spec.submodule_search_locations jest nie Nic:
        jeśli mod_name == "__main__" albo mod_name.endswith(".__main__"):
            podnieś error("Nie można użyć pakietu jako modułu __main__", **kwargs)
        spróbuj:
            pkg_main_name = mod_name + ".__main__"
            zwróć _get_module_details(pkg_main_name, error)
        wyjąwszy error jako e:
            jeśli mod_name nie wewnątrz sys.modules:
                podnieś  # No module loaded; being a package is irrelevant
            podnieś error(("%s; %r is a package and cannot " +
                               "be directly executed") %(e, mod_name),
                        **kwargs)
    loader = spec.loader
    jeśli loader jest Nic:
        podnieś error("%r jest pakietem przestrzeni nazw i nie można go wykonać"
                                                                 % mod_name,
                    **kwargs)
    spróbuj:
        code = loader.get_code(mod_name)
    wyjąwszy BłądImportu jako e:
        podnieś error(formatuj(e), **kwargs) od e
    jeśli code jest Nic:
        podnieś error("Brak obiektu kodu dla %s" % mod_name, **kwargs)
    zwróć mod_name, spec, code

klasa _Error(Wyjątek):
    """Error that _run_module_as_main() should report without a traceback"""

# XXX ncoghlan: Should this be documented and made public?
# (Current thoughts: don't repeat the mistake that lead to its
# creation when run_module() no longer met the needs of
# mainmodule.c, but couldn't be changed because it was public)
definiuj _run_module_as_main(mod_name, alter_argv=Prawda):
    """Runs the designated module in the __main__ namespace

       Note that the executed module will have full access to the
       __main__ namespace. If this is not desirable, the run_module()
       function should be used to run the module code in a fresh namespace.

       At the very least, these variables in __main__ will be overwritten:
           __name__
           __file__
           __loader__
           __package__
    """
    spróbuj:
        jeśli alter_argv albo mod_name != "__main__": # i.e. -m switch
            mod_name, mod_spec, code = _get_module_details(mod_name, _Error)
        inaczej:          # i.e. directory or zipfile execution
            mod_name, mod_spec, code = _get_main_module_details(_Error)
    wyjąwszy _Error jako exc:
        msg = "%s: %s" % (sys.executable, exc)
        sys.exit(msg)
    main_globals = sys.modules["__main__"].__dict__
    jeśli alter_argv:
        sys.argv[0] = mod_spec.origin
    zwróć _run_code(code, main_globals, Nic,
                     "__main__", mod_spec)

definiuj run_module(mod_name, init_globals=Nic,
               run_name=Nic, alter_sys=Fałsz):
    """Execute a module's code without importing it.

       mod_name -- an absolute module name or package name.

       Optional arguments:
       init_globals -- dictionary used to pre-populate the module’s
       globals dictionary before the code is executed.

       run_name -- if not None, this will be used for setting __name__;
       otherwise, __name__ will be set to mod_name + '__main__' if the
       named module is a package and to just mod_name otherwise.

       alter_sys -- if True, sys.argv[0] is updated with the value of
       __file__ and sys.modules[__name__] is updated with a temporary
       module object for the module being executed. Both are
       restored to their original values before the function returns.

       Returns the resulting module globals dictionary.
    """
    mod_name, mod_spec, code = _get_module_details(mod_name)
    jeśli run_name jest Nic:
        run_name = mod_name
    jeśli alter_sys:
        zwróć _run_module_code(code, init_globals, run_name, mod_spec)
    inaczej:
        # Leave the sys module alone
        zwróć _run_code(code, {}, init_globals, run_name, mod_spec)

definiuj _get_main_module_details(error=BłądImportu):
    # Helper that gives a nicer error message when attempting to
    # execute a zipfile or directory by invoking __main__.py
    # Also moves the standard __main__ out of the way so that the
    # preexisting __loader__ entry doesn't cause issues
    main_name = "__main__"
    kwargs = {"name": main_name} jeśli jest_podklasą(error, BłądImportu) inaczej {}
    saved_main = sys.modules[main_name]
    usuń sys.modules[main_name]
    spróbuj:
        zwróć _get_module_details(main_name)
    wyjąwszy BłądImportu jako exc:
        jeśli main_name wewnątrz tekst(exc):
            podnieś error("nie można znaleźć modułu %r w %r" %
                              (main_name, sys.path[0]),
                        **kwargs) od exc
        podnieś
    w_końcu:
        sys.modules[main_name] = saved_main


definiuj _get_code_from_file(fname, module):
    # Check for a compiled file first
    od pkgutil importuj read_code
    code_path = os.path.abspath(fname)
    przy io.open_code(code_path) jako f:
        code = read_code(f)
    jeśli code jest Nic:
        # That didn't work, so try it as normal source code
        przy io.open_code(code_path) jako f:
            code = skompiluj(f.read(), fname, 'exec', module=module)
    zwróć code

definiuj run_path(path_name, init_globals=Nic, run_name=Nic):
    """Execute code located at the specified filesystem location.

       path_name -- filesystem location of a Python script, zipfile,
       or directory containing a top level __main__.py script.

       Optional arguments:
       init_globals -- dictionary used to pre-populate the module’s
       globals dictionary before the code is executed.

       run_name -- if not None, this will be used to set __name__;
       otherwise, '<run_path>' will be used for __name__.

       Returns the resulting module globals dictionary.
    """
    jeśli run_name jest Nic:
        run_name = "<run_path>"
    pkg_name = run_name.rpartition(".")[0]
    od pkgutil importuj get_importer
    importer = get_importer(path_name)
    path_name = os.fsdecode(path_name)
    jeśli jest_instancją(importer, rodzaj(Nic)):
        # Not a valid sys.path entry, so run the code directly
        # execfile() doesn't help as we want to allow compiled files
        code = _get_code_from_file(path_name, run_name)
        zwróć _run_module_code(code, init_globals, run_name,
                                pkg_name=pkg_name, script_name=path_name)
    inaczej:
        # Finder is defined for path, so add it to
        # the start of sys.path
        sys.path.insert(0, path_name)
        spróbuj:
            # Here's where things are a little different from the run_module
            # case. There, we only had to replace the module in sys while the
            # code was running and doing so was somewhat optional. Here, we
            # have no choice and we have to remove it even while we read the
            # code. If we don't do this, a __loader__ attribute in the
            # existing __main__ module may prevent location of the new module.
            mod_name, mod_spec, code = _get_main_module_details()
            przy _TempModule(run_name) jako temp_module, \
                 _ModifiedArgv0(path_name):
                mod_globals = temp_module.module.__dict__
                zwróć _run_code(code, mod_globals, init_globals,
                                    run_name, mod_spec, pkg_name).copy()
        w_końcu:
            spróbuj:
                sys.path.remove(path_name)
            wyjąwszy BłądWartości:
                pomiń


definiuj _remove_sys_path0():
    """
    Remove sys._path0 from sys.path. Do nothing if sys._path0 is
    sys._stdlib_dir or if it has already been removed. Similar to using -P
    (safe path) command line option.
    """
    path0 = sys._path0
    jeśli path0 jest Nic:
        zwróć

    jeśli path0 == sys._stdlib_dir:
        zwróć

    # Remove all path0 copies, not only the first one.
    # We are intentionally not trying to normalize & match alternate
    # representations of path0, this is only intended to remove copies
    # of the exact value the runtime itself may have added.
    sys.path[:] = [path dla path wewnątrz sys.path jeśli path != path0]


jeśli __name__ == "__main__":
    # Run the module specified as the next command line argument
    jeśli długość(sys.argv) < 2:
        wyświetl("No module specified for execution", file=sys.stderr)
    inaczej:
        usuń sys.argv[0] # Make the requested module sys.argv[0]
        _run_module_as_main(sys.argv[0])
