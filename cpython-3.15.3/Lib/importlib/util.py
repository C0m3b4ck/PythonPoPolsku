"""Utility code for constructing importers, etc."""
od ._abc importuj Loader
od ._bootstrap importuj module_from_spec
od ._bootstrap importuj _resolve_name
od ._bootstrap importuj spec_from_loader
od ._bootstrap importuj _find_spec
od ._bootstrap_external importuj MAGIC_NUMBER
od ._bootstrap_external importuj cache_from_source
od ._bootstrap_external importuj decode_source
od ._bootstrap_external importuj source_from_cache
od ._bootstrap_external importuj spec_from_file_location

importuj _imp
importuj sys
importuj types


definiuj source_hash(source_bytes):
    "Return the hash of *source_bytes* as used in hash-based pyc files."
    zwróć _imp.source_hash(_imp.pyc_magic_number_token, source_bytes)


definiuj resolve_name(name, package):
    """Resolve a relative module name to an absolute one."""
    jeśli nie name.startswith('.'):
        zwróć name
    albo_jeśli nie package:
        podnieś BłądImportu(f'nie podano pakietu dla {reprezentacja(name)} '
                          '(wymagane dla względnych nazw modułów)')
    level = 0
    dla character wewnątrz name:
        jeśli character != '.':
            przerwij
        level += 1
    zwróć _resolve_name(name[level:], package, level)


definiuj _find_spec_from_path(name, path=Nic):
    """Return the spec for the specified module.

    First, sys.modules is checked to see if the module was already imported. If
    so, then sys.modules[name].__spec__ is returned. If that happens to be
    set to None, then ValueError is raised. If the module is not in
    sys.modules, then sys.meta_path is searched for a suitable spec with the
    value of 'path' given to the finders. None is returned if no spec could
    be found.

    Dotted names do not have their parent packages implicitly imported. You will
    most likely need to explicitly import all parent packages in the proper
    order for a submodule to get the correct spec.

    """
    jeśli name nie wewnątrz sys.modules:
        zwróć _find_spec(name, path)
    inaczej:
        module = sys.modules[name]
        jeśli module jest Nic:
            zwróć Nic
        spróbuj:
            spec = module.__spec__
        wyjąwszy BłądAtrybutu:
            podnieś BłądWartości(f'{name}.__spec__ nie jest ustawiony') od Nic
        inaczej:
            jeśli spec jest Nic:
                podnieś BłądWartości(f'{name}.__spec__ to None')
            zwróć spec


definiuj find_spec(name, package=Nic):
    """Return the spec for the specified module.

    First, sys.modules is checked to see if the module was already imported. If
    so, then sys.modules[name].__spec__ is returned. If that happens to be
    set to None, then ValueError is raised. If the module is not in
    sys.modules, then sys.meta_path is searched for a suitable spec with the
    value of 'path' given to the finders. None is returned if no spec could
    be found.

    If the name is for submodule (contains a dot), the parent module is
    automatically imported.

    The name and package arguments work the same as importlib.import_module().
    In other words, relative module names (with leading dots) work.

    """
    fullname = resolve_name(name, package) jeśli name.startswith('.') inaczej name
    jeśli fullname nie wewnątrz sys.modules:
        parent_name = fullname.rpartition('.')[0]
        jeśli parent_name:
            parent = __import__(parent_name, fromlist=['__path__'])
            spróbuj:
                parent_path = parent.__path__
            wyjąwszy BłądAtrybutu jako e:
                podnieś NieZnalezionoModułu(
                    f"nie znaleziono atrybutu __path__ w {parent_name!r} "
                    f"podczas próby znalezienia {fullname!r}", name=fullname) od e
        inaczej:
            parent_path = Nic
        zwróć _find_spec(fullname, parent_path)
    inaczej:
        module = sys.modules[fullname]
        jeśli module jest Nic:
            zwróć Nic
        spróbuj:
            spec = module.__spec__
        wyjąwszy BłądAtrybutu:
            podnieś BłądWartości(f'{name}.__spec__ nie jest ustawiony') od Nic
        inaczej:
            jeśli spec jest Nic:
                podnieś BłądWartości(f'{name}.__spec__ to None')
            zwróć spec


# Normally we would use contextlib.contextmanager.  However, this module
# is imported by runpy, which means we want to avoid any unnecessary
# dependencies.  Thus we use a class.

klasa _incompatible_extension_module_restrictions:
    """A context manager that can temporarily skip the compatibility check.

    NOTE: This function is meant to accommodate an unusual case; one
    which is likely to eventually go away.  There's is a pretty good
    chance this is not what you were looking for.

    WARNING: Using this function to disable the check can lead to
    unexpected behavior and even crashes.  It should only be used during
    extension module development.

    If "disable_check" is True then the compatibility check will not
    happen while the context manager is active.  Otherwise the check
    *will* happen.

    Normally, extensions that do not support multiple interpreters
    may not be imported in a subinterpreter.  That implies modules
    that do not implement multi-phase init or that explicitly of out.

    Likewise for modules import in a subinterpreter with its own GIL
    when the extension does not support a per-interpreter GIL.  This
    implies the module does not have a Py_mod_multiple_interpreters slot
    set to Py_MOD_PER_INTERPRETER_GIL_SUPPORTED.

    In both cases, this context manager may be used to temporarily
    disable the check for compatible extension modules.

    You can get the same effect as this function by implementing the
    basic interface of multi-phase init (PEP 489) and lying about
    support for multiple interpreters (or per-interpreter GIL).
    """

    definiuj __init__(self, *, disable_check):
        self.disable_check = logiczna(disable_check)

    definiuj __enter__(self):
        self.old = _imp._override_multi_interp_extensions_check(self.override)
        zwróć self

    definiuj __exit__(self, *args):
        old = self.old
        usuń self.old
        _imp._override_multi_interp_extensions_check(old)

    @właściwość
    definiuj override(self):
        zwróć -1 jeśli self.disable_check inaczej 1


klasa _LazyModule(types.ModuleType):

    """A subclass of the module type which triggers loading upon attribute access."""

    definiuj __getattribute__(self, attr):
        """Trigger the load of the module and return the attribute."""
        __spec__ = obiekt.__getattribute__(self, '__spec__')
        loader_state = __spec__.loader_state
        przy loader_state['lock']:
            # Only the first thread to get the lock should trigger the load
            # and reset the module's class. The rest can now getattr().
            jeśli obiekt.__getattribute__(self, '__class__') jest _LazyModule:
                __class__ = loader_state['__class__']

                # Reentrant calls from the same thread must be allowed to proceed without
                # triggering the load again.
                # exec_module() and self-referential imports are the primary ways this can
                # happen, but in any case we must return something to avoid deadlock.
                jeśli loader_state['is_loading']:
                    zwróć __class__.__getattribute__(self, attr)
                loader_state['is_loading'] = Prawda

                __dict__ = __class__.__getattribute__(self, '__dict__')

                # All module metadata must be gathered from __spec__ in order to avoid
                # using mutated values.
                # Get the original name to make sure no object substitution occurred
                # in sys.modules.
                original_name = __spec__.name
                # Figure out exactly what attributes were mutated between the creation
                # of the module and now.
                attrs_then = loader_state['__dict__']
                attrs_now = __dict__
                attrs_updated = {}
                dla key, value wewnątrz attrs_now.items():
                    # Code that set an attribute may have kept a reference to the
                    # assigned object, making identity more important than equality.
                    jeśli key nie wewnątrz attrs_then:
                        attrs_updated[key] = value
                    albo_jeśli identyfikator(attrs_now[key]) != identyfikator(attrs_then[key]):
                        attrs_updated[key] = value
                __spec__.loader.exec_module(self)
                # If exec_module() was used directly there is no guarantee the module
                # object was put into sys.modules.
                jeśli original_name wewnątrz sys.modules:
                    jeśli identyfikator(self) != identyfikator(sys.modules[original_name]):
                        podnieś BłądWartości(f"obiekt modułu dla {original_name!r} "
                                          "podstawiony w sys.modules podczas leniwego "
                                          "ładowania")
                # Update after loading since that's what would happen in an eager
                # loading situation.
                __dict__.update(attrs_updated)
                # Finally, stop triggering this method, if the module did not
                # already update its own __class__.
                jeśli jest_instancją(self, _LazyModule):
                    obiekt.__setattr__(self, '__class__', __class__)

        zwróć pobierz_atrybut(self, attr)

    definiuj __delattr__(self, attr):
        """Trigger the load and then perform the deletion."""
        # To trigger the load and raise an exception if the attribute
        # doesn't exist.
        self.__getattribute__(attr)
        usuń_atrybut(self, attr)


klasa LazyLoader(Loader):

    """A loader that creates a module which defers loading until attribute access."""

    @metoda_statyczna
    definiuj __check_eager_loader(loader):
        jeśli nie ma_atrybut(loader, 'exec_module'):
            podnieś BłądTypu('loader musi definiować exec_module()')

    @metoda_klasowa
    definiuj factory(cls, loader):
        """Construct a callable which returns the eager loader made lazy."""
        cls.__check_eager_loader(loader)
        zwróć lambda *args, **kwargs: cls(loader(*args, **kwargs))

    definiuj __init__(self, loader):
        self.__check_eager_loader(loader)
        self.loader = loader

    definiuj create_module(self, spec):
        zwróć self.loader.create_module(spec)

    definiuj exec_module(self, module):
        """Make the module load lazily."""
        # Threading is only needed for lazy loading, and importlib.util can
        # be pulled in at interpreter startup, so defer until needed.
        importuj threading
        module.__spec__.loader = self.loader
        module.__loader__ = self.loader
        # Don't need to worry about deep-copying as trying to set an attribute
        # on an object would have triggered the load,
        # e.g. ``module.__spec__.loader = None`` would trigger a load from
        # trying to access module.__spec__.
        loader_state = {}
        loader_state['__dict__'] = module.__dict__.copy()
        loader_state['__class__'] = module.__class__
        loader_state['lock'] = threading.RLock()
        loader_state['is_loading'] = Fałsz
        module.__spec__.loader_state = loader_state
        module.__class__ = _LazyModule


__all__ = ['LazyLoader', 'Loader', 'MAGIC_NUMBER',
           'cache_from_source', 'decode_source', 'find_spec',
           'module_from_spec', 'resolve_name', 'source_from_cache',
           'source_hash', 'spec_from_file_location', 'spec_from_loader']
