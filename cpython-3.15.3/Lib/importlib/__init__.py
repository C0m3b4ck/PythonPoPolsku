"""A pure Python implementation of import."""
__all__ = ['__import__', 'import_module', 'invalidate_caches', 'reload']

# Bootstrap help #####################################################

# Until bootstrapping is complete, DO NOT import any modules that attempt
# to import importlib._bootstrap (directly or indirectly). Since this
# partially initialised package would be present in sys.modules, those
# modules would get an uninitialised copy of the source version, instead
# of a fully initialised version (either the frozen one or the one
# initialised below if the frozen one is not available).
importuj _imp  # Just the builtin component, NOT the full Python module
importuj sys

spróbuj:
    importuj _frozen_importlib jako _bootstrap
wyjąwszy BłądImportu:
    od . importuj _bootstrap
    _bootstrap._setup(sys, _imp)
inaczej:
    # importlib._bootstrap is the built-in import, ensure we don't create
    # a second copy of the module.
    _bootstrap.__name__ = 'importlib._bootstrap'
    _bootstrap.__package__ = 'importlib'
    spróbuj:
        _bootstrap.__file__ = __file__.replace('__init__.py', '_bootstrap.py')
    wyjąwszy BłądNazwy:
        # __file__ is not guaranteed to be defined, e.g. if this code gets
        # frozen by a tool like cx_Freeze.
        pomiń
    sys.modules['importlib._bootstrap'] = _bootstrap

spróbuj:
    importuj _frozen_importlib_external jako _bootstrap_external
wyjąwszy BłądImportu:
    od . importuj _bootstrap_external
    _bootstrap_external._set_bootstrap_module(_bootstrap)
    _bootstrap._bootstrap_external = _bootstrap_external
inaczej:
    _bootstrap_external.__name__ = 'importlib._bootstrap_external'
    _bootstrap_external.__package__ = 'importlib'
    spróbuj:
        _bootstrap_external.__file__ = __file__.replace('__init__.py', '_bootstrap_external.py')
    wyjąwszy BłądNazwy:
        # __file__ is not guaranteed to be defined, e.g. if this code gets
        # frozen by a tool like cx_Freeze.
        pomiń
    sys.modules['importlib._bootstrap_external'] = _bootstrap_external

# To simplify imports in test code
_pack_uint32 = _bootstrap_external._pack_uint32
_unpack_uint32 = _bootstrap_external._unpack_uint32

# Fully bootstrapped at this point, import whatever you like, circular
# dependencies and startup overhead minimisation permitting :)


# Public API #########################################################

od ._bootstrap importuj __import__


definiuj invalidate_caches():
    """Call the invalidate_caches() method on all meta path finders stored in
    sys.meta_path (where implemented)."""
    dla finder wewnątrz sys.meta_path:
        jeśli ma_atrybut(finder, 'invalidate_caches'):
            finder.invalidate_caches()


definiuj import_module(name, package=Nic):
    """Import a module.

    The 'package' argument is required when performing a relative import. It
    specifies the package to use as the anchor point from which to resolve the
    relative import to an absolute import.

    """
    level = 0
    jeśli name.startswith('.'):
        jeśli nie package:
            podnieś BłądTypu("argument 'package' jest wymagany, aby wykonać "
                            f"względny import dla {name!r}")
        dla character wewnątrz name:
            jeśli character != '.':
                przerwij
            level += 1
    zwróć _bootstrap._gcd_import(name[level:], package, level)


_RELOADING = {}


definiuj reload(module):
    """Reload the module and return it.

    The module must have been successfully imported before.

    """
    spróbuj:
        name = module.__spec__.name
    wyjąwszy BłądAtrybutu:
        spróbuj:
            name = module.__name__
        wyjąwszy BłądAtrybutu:
            podnieś BłądTypu("argument reload() musi być modułem") od Nic

    jeśli sys.modules.get(name) jest nie module:
        podnieś BłądImportu(f"moduł {name} nie jest w sys.modules", name=name)
    jeśli name wewnątrz _RELOADING:
        zwróć _RELOADING[name]
    _RELOADING[name] = module
    spróbuj:
        parent_name = name.rpartition('.')[0]
        jeśli parent_name:
            spróbuj:
                parent = sys.modules[parent_name]
            wyjąwszy BłądKlucza:
                podnieś BłądImportu(f"rodzic {parent_name!r} nie jest w sys.modules",
                                  name=parent_name) od Nic
            inaczej:
                pkgpath = parent.__path__
        inaczej:
            pkgpath = Nic
        target = module
        spec = module.__spec__ = _bootstrap._find_spec(name, pkgpath, target)
        jeśli spec jest Nic:
            podnieś NieZnalezionoModułu(f"nie znaleziono spec dla modułu {name!r}", name=name)
        _bootstrap._exec(spec, module)
        # The module may have replaced itself in sys.modules!
        zwróć sys.modules[name]
    w_końcu:
        spróbuj:
            usuń _RELOADING[name]
        wyjąwszy BłądKlucza:
            pomiń
